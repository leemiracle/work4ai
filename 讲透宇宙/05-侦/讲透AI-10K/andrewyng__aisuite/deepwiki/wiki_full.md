# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [aisuite/providers/xai_provider.py](aisuite/providers/xai_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [guides/README.md](guides/README.md)
- [guides/deepseek.md](guides/deepseek.md)
- [guides/mistral.md](guides/mistral.md)
- [guides/xai.md](guides/xai.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/client/test_client.py](tests/client/test_client.py)

</details>



This page guides you through setting up aisuite and making your first API calls. It covers the essential steps to install the library, configure provider credentials, and execute your first chat completion request across multiple LLM providers.

**Scope**: This page provides an overview of the initial setup workflow. For detailed installation instructions, see [Installation](#2.1). For comprehensive configuration options, see [Configuration](#2.2). For complete usage examples, see [Quick Start](#2.3).

---

## Setup Workflow Overview

The following diagram illustrates the complete setup process from installation through your first API call:

```mermaid
graph TB
    Start["User starts setup"]
    Install["Install aisuite package<br/>(pip install)"]
    ChooseProviders{"Select provider<br/>dependencies"}
    InstallBase["pip install aisuite"]
    InstallProvider["pip install 'aisuite[provider]'"]
    InstallAll["pip install 'aisuite[all]'"]
    
    SetupCreds["Configure API Keys<br/>(environment variables)"]
    CreateEnv["Create .env file<br/>or export variables"]
    
    InitClient["Initialize Client<br/>client = ai.Client()"]
    
    FirstCall["Make first API call<br/>client.chat.completions.create()"]
    
    ProviderString["Specify model<br/>\"provider:model\""]
    
    Response["Receive response<br/>response.choices[0].message.content"]
    
    Start --> Install
    Install --> ChooseProviders
    ChooseProviders -->|"Base only"| InstallBase
    ChooseProviders -->|"Specific provider"| InstallProvider
    ChooseProviders -->|"All providers"| InstallAll
    
    InstallBase --> SetupCreds
    InstallProvider --> SetupCreds
    InstallAll --> SetupCreds
    
    SetupCreds --> CreateEnv
    CreateEnv --> InitClient
    InitClient --> FirstCall
    FirstCall --> ProviderString
    ProviderString --> Response
```

**Sources**: [README.md:49-96](), [pyproject.toml:1-53]()

---

## Installation Overview

The aisuite library requires Python 3.10 or higher and can be installed with varying levels of provider support using `pip` extras:

| Installation Type | Command | Use Case |
|------------------|---------|----------|
| **Base Package** | `pip install aisuite` | Core library only, no provider SDKs [README.md:56]() |
| **Single Provider** | `pip install 'aisuite[anthropic]'` | Include specific provider dependencies [README.md:57]() |
| **All Providers** | `pip install 'aisuite[all]'` | Include all 13+ provider SDKs [README.md:58]() |
| **MCP Support** | `pip install 'aisuite[mcp]'` | Add Model Context Protocol integration [pyproject.toml:50]() |

### Provider-Specific Extras

The following extras are available for individual provider installation:

| Extra Name | Provider | Required Dependencies |
|------------|----------|----------------------|
| `anthropic` | Anthropic Claude | `anthropic` [pyproject.toml:35]() |
| `aws` | AWS Bedrock | `boto3` [pyproject.toml:36]() |
| `google` | Google Vertex AI | `vertexai`, `google-cloud-speech` [pyproject.toml:42]() |
| `openai` | OpenAI | `openai` [pyproject.toml:48]() |
| `deepgram` | Deepgram ASR | `deepgram-sdk`, `soundfile`, `scipy`, `numpy` [pyproject.toml:40]() |
| `mistral` | Mistral AI | `mistralai` [pyproject.toml:45]() |
| `groq` | Groq | `groq` [pyproject.toml:43]() |
| `cerebras` | Cerebras | `cerebras_cloud_sdk` [pyproject.toml:38]() |

**Detailed Installation**: See [Installation](#2.1) for step-by-step instructions and dependency details.

**Sources**: [pyproject.toml:10-52](), [README.md:49-59]()

---

## Configuration Architecture

The configuration system uses environment variables to store provider credentials. The following diagram shows how configuration flows from sources to the `Client`:

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>OPENAI_API_KEY=..."]
        SysEnv["System Environment<br/>export OPENAI_API_KEY=..."]
        RuntimeConfig["Runtime Config<br/>ai.Client({'openai': {...}})"]
    end
    
    subgraph "Loading Mechanism"
        DotEnv["python-dotenv<br/>load_dotenv()"]
        EnvParse["Environment parsing<br/>os.getenv()"]
    end
    
    subgraph "aisuite.Client"
        ClientInit["Client.__init__()<br/>aisuite/client.py"]
        ConfigDict["config: dict"]
    end
    
    subgraph "Provider Initialization"
        ProviderFactory["ProviderFactory<br/>aisuite/provider.py"]
        LazyLoad["Lazy initialization<br/>on first use"]
    end
    
    EnvFile --> DotEnv
    SysEnv --> EnvParse
    RuntimeConfig --> ClientInit
    
    DotEnv --> EnvParse
    EnvParse --> ClientInit
    
    ClientInit --> ConfigDict
    ConfigDict --> ProviderFactory
    ProviderFactory --> LazyLoad
```

### Required Credentials by Provider

| Provider | Environment Variables | Notes |
|----------|----------------------|-------|
| OpenAI | `OPENAI_API_KEY` | [.env.sample:2]() |
| Anthropic | `ANTHROPIC_API_KEY` | [.env.sample:5]() |
| AWS Bedrock | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` | [.env.sample:8-10]() |
| Google Vertex AI | `GOOGLE_APPLICATION_CREDENTIALS`, `GOOGLE_PROJECT_ID`, `GOOGLE_REGION` | [.env.sample:19-21]() |
| Deepgram | `DEEPGRAM_API_KEY` | [examples/asr_example.ipynb:33]() |
| xAI | `XAI_API_KEY` | [aisuite/providers/xai_provider.py:28]() |

**Configuration Setup**: See [Configuration](#2.2) for detailed credential setup and `.env` file examples.

**Sources**: [.env.sample:1-51](), [aisuite/providers/xai_provider.py:23-32](), [examples/asr_example.ipynb:31-39]()

---

## Client Initialization

The `aisuite.Client` class is the primary interface. It maps to namespaces for chat and audio.

```mermaid
graph TB
    subgraph "User Code"
        Import["import aisuite as ai"]
        Create["client = ai.Client()"]
        CreateConfig["client = ai.Client(config_dict)"]
    end
    
    subgraph "aisuite.Client [aisuite/client.py]"
        Init["__init__(config=None)"]
        Chat["chat.completions"]
        Audio["audio.transcriptions"]
    end
    
    subgraph "API Namespaces"
        ChatNS["ChatCompletions"]
        AudioNS["AudioTranscriptions"]
    end
    
    subgraph "Provider Layer"
        PFactory["ProviderFactory [aisuite/provider.py]"]
        GetProvider["create_provider(name)"]
    end
    
    Import --> Create
    Import --> CreateConfig
    Create --> Init
    CreateConfig --> Init
    
    Init --> Chat
    Init --> Audio
    
    Chat --> ChatNS
    Audio --> AudioNS
    
    ChatNS --> PFactory
    AudioNS --> PFactory
    PFactory --> GetProvider
```

### Initialization Patterns

**Without Configuration** (uses environment variables):
```python
import aisuite as ai
client = ai.Client() # [README.md:80]()
```

**With Runtime Configuration**:
```python
import aisuite as ai
client = ai.Client({
    "openai": {"api_key": "sk-..."},
    "anthropic": {"api_key": "sk-ant-..."}
}) # [docs/chat-completions-quickstart.md:27]()
```

**Sources**: [README.md:79-82](), [docs/chat-completions-quickstart.md:24-28](), [tests/client/test_client.py:75-76]()

---

## First API Call

Once the client is initialized, use `chat.completions.create()`. The critical component is the `provider:model` format.

### Provider:Model String Format

The model parameter uses the format `"provider:model-name"` [README.md:76]().
- `provider`: Maps to a provider implementation (e.g., `openai`, `anthropic`, `ollama`) [tests/client/test_client.py:54-67]().
- `model-name`: The specific model identifier for that provider.

**Examples**:
- `"openai:gpt-4o"` [README.md:82]()
- `"anthropic:claude-3-5-sonnet-20240620"` [README.md:82]()
- `"ollama:llama3.3"` [docs/chat-completions-quickstart.md:62]()

### Basic Chat Completion

```python
import aisuite as ai
client = ai.Client()

messages = [
    {"role": "system", "content": "Respond in Pirate English."},
    {"role": "user", "content": "Tell me a joke."},
]

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=messages,
    temperature=0.75
)
print(response.choices[0].message.content)
```

**Complete Examples**: See [Quick Start](#2.3) for comprehensive usage patterns.

**Sources**: [README.md:78-96](), [docs/chat-completions-quickstart.md:35-52]()

---

## Request/Response Flow

The following diagram shows how a request flows through the aisuite system:

```mermaid
sequenceDiagram
    participant User
    participant Client["ai.Client"]
    participant ChatAPI["ChatCompletions"]
    participant Factory["ProviderFactory"]
    participant Provider["XaiProvider [providers/xai_provider.py]"]
    participant API["xAI API"]
    
    User->>Client: client = ai.Client()
    User->>ChatAPI: create(model="xai:grok-beta", messages=[...])
    
    ChatAPI->>ChatAPI: Parse "xai:grok-beta"<br/>→ provider="xai"<br/>→ model="grok-beta"
    
    ChatAPI->>Factory: create_provider("xai", config)
    Factory->>Provider: Instantiate XaiProvider
    Factory-->>ChatAPI: Return provider instance
    
    ChatAPI->>Provider: chat_completions_create(model="grok-beta", messages=[...])
    Provider->>API: httpx.post(BASE_URL, ...)
    API-->>Provider: Response JSON
    Provider-->>ChatAPI: ChatCompletionResponse
    ChatAPI-->>User: response.choices[0].message.content
```

**Sources**: [aisuite/providers/xai_provider.py:16-67](), [tests/client/test_client.py:68-89]()

---

## Next Steps

After completing the setup:

1. **Explore Chat Completions**: See [Chat Completions](#4) for streaming and advanced parameters.
2. **Try Audio Transcription**: See [Audio Transcription](#5) for ASR functionality using `client.audio.transcriptions.create` [examples/asr_example.ipynb:55]().
3. **Use Tool Calling**: See [Tool Calling](#6) for function calling with `max_turns` [README.md:109-131]().
4. **MCP Integration**: See [MCP Integration](#7) for connecting external tools via `MCPClient` [docs/agents-quickstart.md:118]().
5. **Agents API**: See [Agents API](#8) for multi-turn execution using `Agent` and `Runner` [README.md:141-154]().

**Sources**: [README.md:1-160](), [docs/agents-quickstart.md:1-140]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/client/test_client.py](tests/client/test_client.py)

</details>



This page provides comprehensive instructions for installing the `aisuite` library, which offers a unified interface for interacting with multiple Large Language Model (LLM) and Automatic Speech Recognition (ASR) providers.

## Prerequisites

Before installing `aisuite`, ensure your system meets the following requirements:

- **Python**: version 3.10 or higher [pyproject.toml:11]()
- **Package Manager**: `pip` or `poetry` [pyproject.toml:1-85]()

## Installation Options

`aisuite` uses Python "extras" to manage dependencies. This allows users to install only the libraries required for the specific providers they intend to use, keeping the environment lightweight.

### Installation Flow and Dependency Mapping

The following diagram maps the installation "extras" to the underlying code entities and external SDKs they pull in.

**Provider Dependency Mapping**
```mermaid
graph TD
    subgraph "aisuite Installation"
        Base["Base Package"]
        Extras["Optional Extras"]
    end

    subgraph "Code Entities (aisuite.providers)"
        OAI["OpenAIProvider"]
        ANT["AnthropicProvider"]
        GGL["GoogleProvider"]
        DGM["DeepgramProvider"]
        AWS["BedrockProvider"]
        MCP["MCPClient"]
    end

    subgraph "External SDKs"
        SDK_OAI["openai SDK"]
        SDK_ANT["anthropic SDK"]
        SDK_GGL["vertexai / google-cloud-speech"]
        SDK_DGM["deepgram-sdk"]
        SDK_AWS["boto3"]
        SDK_MCP["mcp / nest-asyncio"]
    end

    Base --> OAI
    Extras -- "aisuite[openai]" --> SDK_OAI
    Extras -- "aisuite[anthropic]" --> SDK_ANT
    Extras -- "aisuite[google]" --> SDK_GGL
    Extras -- "aisuite[deepgram]" --> SDK_DGM
    Extras -- "aisuite[aws]" --> SDK_AWS
    Extras -- "aisuite[mcp]" --> SDK_MCP

    OAI -.-> SDK_OAI
    ANT -.-> SDK_ANT
    GGL -.-> SDK_GGL
    DGM -.-> SDK_DGM
    AWS -.-> SDK_AWS
    MCP -.-> SDK_MCP
```
Sources: [pyproject.toml:10-30](), [pyproject.toml:34-52]()

## Basic Installation

To install the core library with minimal dependencies (includes `pydantic` and `docstring-parser`):

```bash
pip install aisuite
```
Sources: [pyproject.toml:24-25]()

## Provider-Specific Installation

You can install support for specific providers using the bracket syntax. This is the recommended approach for production environments.

| Provider | Extra Name | Key Dependencies |
| :--- | :--- | :--- |
| **OpenAI** | `openai` | `openai` (≥1.107.0) |
| **Anthropic** | `anthropic` | `anthropic` (≥0.30.1) |
| **Google** | `google` | `vertexai`, `google-cloud-speech` |
| **AWS (Bedrock)** | `aws` | `boto3` |
| **Deepgram** | `deepgram` | `deepgram-sdk`, `soundfile`, `scipy`, `numpy` |
| **Groq** | `groq` | `groq` |
| **Mistral** | `mistral` | `mistralai` |
| **Cerebras** | `cerebras` | `cerebras_cloud_sdk` |
| **Cohere** | `cohere` | `cohere` |
| **WatsonX** | `watsonx` | `ibm-watsonx-ai` |
| **MCP** | `mcp` | `mcp`, `nest-asyncio` |
| **Postgres** | `postgres` | `psycopg` (for state storage) |

**Example: Installing for OpenAI and Anthropic**
```bash
pip install "aisuite[openai,anthropic]"
```
Sources: [pyproject.toml:34-52]()

## Complete Installation

To install all supported providers and features (LLM, ASR, MCP, and Database support) at once:

```bash
pip install "aisuite[all]"
```
Sources: [pyproject.toml:52]()

## Development Installation

If you are contributing to the codebase, install the project using `poetry` to include development and test dependencies.

```bash
git clone https://github.com/andrewyng/aisuite.git
cd aisuite
poetry install --all-extras --with dev,test
```

### Pre-commit Hooks
The project uses `black` for code formatting. It is recommended to install the pre-commit hooks:
```bash
pre-commit install
```
Sources: [pyproject.toml:54-82](), [.pre-commit-config.yaml:1-12]()

## Implementation Detail: Lazy Loading

The `aisuite.Client` is designed to be lightweight. It does not import provider SDKs until a request is actually made to that specific provider.

**Data Flow: From Installation to Provider Creation**
```mermaid
sequenceDiagram
    participant User as User Code
    participant Client as aisuite.Client
    participant Factory as aisuite.provider.ProviderFactory
    participant Provider as aisuite.providers.XProvider

    User->>Client: chat.completions.create("openai:gpt-4o", messages)
    Client->>Factory: create_provider("openai", config)
    Note over Factory: Factory checks if 'openai' SDK is installed
    Factory->>Provider: Instantiate OpenAIProvider
    Provider-->>Factory: provider_instance
    Factory-->>Client: provider_instance
    Client->>Provider: chat_completions_create(model, messages)
```
Sources: [tests/client/test_client.py:68-89](), [tests/client/test_client.py:91-111]()

## Troubleshooting

### Missing Dependencies
If you attempt to use a provider without having installed its extra, `aisuite` will raise an `ImportError` at runtime when the `ProviderFactory` attempts to load the provider class.

### Version Conflicts
The project specifies minimum versions for provider SDKs (e.g., `openai >= 1.107.0`) to ensure compatibility with features like tool calling and ASR. If you have older versions installed, `pip` may fail to resolve dependencies unless you upgrade.

Sources: [pyproject.toml:12-30]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [aisuite/framework/__init__.py](aisuite/framework/__init__.py)
- [aisuite/providers/azure_provider.py](aisuite/providers/azure_provider.py)
- [aisuite/providers/xai_provider.py](aisuite/providers/xai_provider.py)
- [guides/README.md](guides/README.md)
- [guides/anthropic.md](guides/anthropic.md)
- [guides/aws.md](guides/aws.md)
- [guides/azure.md](guides/azure.md)
- [guides/deepseek.md](guides/deepseek.md)
- [guides/google.md](guides/google.md)
- [guides/huggingface.md](guides/huggingface.md)
- [guides/mistral.md](guides/mistral.md)
- [guides/openai.md](guides/openai.md)
- [guides/xai.md](guides/xai.md)

</details>



This page documents how to configure the `aisuite` library with provider-specific credentials and settings. The configuration process connects your application to different Large Language Model (LLM) and Automatic Speech Recognition (ASR) providers through a consistent interface.

## Overview

`aisuite` supports two primary methods for configuring provider credentials:

1.  **Environment Variables**: Set provider API keys and other settings through system environment variables or `.env` files.
2.  **Explicit Configuration**: Pass configuration dictionaries directly to the `Client` constructor.

The following diagram illustrates the relationship between configuration sources and the internal code entities that consume them:

### Configuration to Code Entity Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Env["Environment Variables"]
        Dict["Configuration Dictionary"]
        DotEnv[".env file"]
    end

    subgraph "Code Entity Space"
        Client["aisuite.Client"]
        ProviderFactory["aisuite.provider_factory.ProviderFactory"]
        BaseProvider["aisuite.provider.Provider"]
        
        subgraph "Implementations"
            AzureP["aisuite.providers.azure_provider.AzureProvider"]
            XaiP["aisuite.providers.xai_provider.XaiProvider"]
            OpenAIP["aisuite.providers.openai_provider.OpenAIProvider"]
        end
    end

    Env -->|Read by os.getenv| Client
    DotEnv -->|Loaded into| Env
    Dict -->|Passed to| Client
    Client -->|Delegates to| ProviderFactory
    ProviderFactory -->|Instantiates| AzureP
    ProviderFactory -->|Instantiates| XaiP
    ProviderFactory -->|Instantiates| OpenAIP
    AzureP --|> BaseProvider
    XaiP --|> BaseProvider
    OpenAIP --|> BaseProvider
```
Sources: [aisuite/providers/azure_provider.py:81-82](), [aisuite/providers/xai_provider.py:16-17](), [aisuite/provider.py:5-5]()

## Environment Variables Configuration

The simplest way to configure `aisuite` is through environment variables. The library provides a `.env.sample` file as a template for these values [[.env.sample:1-51]]().

### Common Provider Environment Variables

| Provider | Variable Name | Notes |
| :--- | :--- | :--- |
| **OpenAI** | `OPENAI_API_KEY` | [[.env.sample:2-2]]() |
| **Anthropic** | `ANTHROPIC_API_KEY` | [[.env.sample:5-5]]() |
| **AWS Bedrock** | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` | [[.env.sample:8-10]]() |
| **Azure** | `AZURE_API_KEY`, `AZURE_BASE_URL`, `AZURE_API_VERSION` | [[aisuite/providers/azure_provider.py:83-85]]() |
| **Google** | `GOOGLE_APPLICATION_CREDENTIALS`, `GOOGLE_REGION`, `GOOGLE_PROJECT_ID` | [[.env.sample:19-21]]() |
| **Mistral** | `MISTRAL_API_KEY` | [[.env.sample:30-30]]() |
| **xAI** | `XAI_API_KEY` | [[aisuite/providers/xai_provider.py:28-28]]() |
| **WatsonX** | `WATSONX_SERVICE_URL`, `WATSONX_API_KEY`, `WATSONX_PROJECT_ID` | [[.env.sample:36-38]]() |

### Implementation Details: xAI and Azure
The `XaiProvider` class initializes by checking the `config` dictionary first, falling back to `os.getenv("XAI_API_KEY")` if the key is not explicitly provided [[aisuite/providers/xai_provider.py:28-28]](). 

Similarly, the `AzureProvider` looks for `AZURE_BASE_URL`, `AZURE_API_KEY`, and `AZURE_API_VERSION` [[aisuite/providers/azure_provider.py:83-85]](). Note that for Azure, the `base_url` is mandatory and typically follows the format `https://<model-deployment-name>.<region>.models.ai.azure.com` [[aisuite/providers/azure_provider.py:89-91]]().

## Explicit Configuration

You can pass configuration directly to the `Client` constructor. This overrides any values set in environment variables.

```python
import aisuite as ai
import os

client = ai.Client(
    config={
        "openai": {"api_key": "your-key"},
        "azure": {
            "api_key": "your-azure-key",
            "base_url": "https://my-deployment.eastus.models.ai.azure.com",
            "api_version": "2024-08-01-preview"
        }
    }
)
```
Sources: [aisuite/providers/azure_provider.py:82-91](), [guides/azure.md:41-45]()

## Provider-Specific Requirements

### AWS Bedrock
AWS requires the `boto3` library to be installed [[guides/aws.md:32-42]](). Users must enable model access in the AWS Console before the API will accept requests [[guides/aws.md:13-15]](). Credentials can be exported as:
* `AWS_ACCESS_KEY`
* `AWS_SECRET_KEY`
* `AWS_REGION` (Defaults to `us-west-2` if not set) [[guides/aws.md:23-28]]()

### Google Vertex AI
Google uses Application Default Credentials (ADC). You must set `GOOGLE_APPLICATION_CREDENTIALS` to the path of your service account JSON file [[guides/google.md:27-29]](). Additionally, `GOOGLE_PROJECT_ID` and `GOOGLE_REGION` are required [[guides/google.md:45-49]]().

### Azure AI Model Inference
Azure configuration is unique because it often requires a deployment-specific URL. The `AzureProvider` class constructs the final endpoint by appending `/chat/completions` to the `base_url` [[aisuite/providers/azure_provider.py:94-95]](). If an `api_version` is provided, it is appended as a query parameter [[aisuite/providers/azure_provider.py:97-98]]().

## Data Flow for Configuration

The following sequence diagram shows how configuration is handled from initialization to the first API call.

### Configuration and Request Flow
```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Client as "aisuite.Client"
    participant Factory as "ProviderFactory"
    participant AzureP as "AzureProvider"
    participant AzureAPI as "Azure Inference API"

    App->>Client: Client(config={"azure": {...}})
    Client->>Factory: get_provider("azure", config)
    Factory->>AzureP: __init__(**config)
    AzureP->>AzureP: Set self.api_key, self.base_url
    
    Note over App, AzureAPI: Making a Request
    App->>Client: chat.completions.create(model="azure:my-model", messages=[...])
    Client->>AzureP: chat_completions_create(model, messages)
    AzureP->>AzureP: transformer.convert_request(messages)
    AzureP->>AzureAPI: HTTP POST self.base_url/chat/completions
    AzureAPI-->>AzureP: JSON Response
    AzureP->>AzureP: transformer.convert_response(resp_json)
    AzureP-->>Client: ChatCompletionResponse
    Client-->>App: Response
```
Sources: [aisuite/providers/azure_provider.py:81-130](), [guides/azure.md:37-61]()

## Configuration Best Practices

1.  **Security**: Never hardcode API keys. Use `.env` files and ensure they are added to `.gitignore`.
2.  **Azure Deployment**: For Azure, ensure the `model` string used in `client.chat.completions.create` matches the deployment name specified in your `base_url` [[guides/azure.md:47-48]]().
3.  **Local Models**: For `Ollama` or `LM Studio`, ensure the local server is running before initializing the client [[guides/README.md:18-20]]().
4.  **Hugging Face**: Use the model's unique identifier (e.g., `mistralai/Mistral-7B-Instruct-v0.3`) as the model name after the `huggingface:` prefix [[guides/huggingface.md:10-10]]().

Sources: [guides/README.md:1-26](), [guides/huggingface.md:1-57](), [guides/azure.md:1-63]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aisuite/providers/nebius_provider.py](aisuite/providers/nebius_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [examples/client.ipynb](examples/client.ipynb)
- [examples/llm_reasoning.ipynb](examples/llm_reasoning.ipynb)
- [tests/providers/test_nebius_provider.py](tests/providers/test_nebius_provider.py)

</details>



This guide shows you how to make your first request with aisuite in under 5 minutes. It demonstrates the core concept: using a single unified interface to access multiple LLM providers and the simple `provider:model` string format.

## Prerequisites

Before starting, ensure you have:
1. Installed aisuite: `pip install aisuite` (see [Installation](#2.1)) [README.md:53-59]()
2. Set up API keys for at least one provider (see [Configuration](#2.2)) [README.md:61-62]()

For this Quick Start, you'll need at minimum:
```bash
export OPENAI_API_KEY="your-openai-api-key"
```
Sources: [README.md:53-62](), [docs/chat-completions-quickstart.md:7-22]()

## Your First Request

Here's the simplest possible example using aisuite with OpenAI. The `ai.Client` class is the primary entry point for interacting with the library [README.md:80]().

```python
import aisuite as ai

# Create a client
client = ai.Client()

# Define your messages using the standard role/content format
messages = [
    {"role": "user", "content": "Say hello!"}
]

# Make a request using the unified chat completions interface
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=messages
)

# Print the response content
print(response.choices[0].message.content)
```

Sources: [README.md:78-96](), [examples/client.ipynb:83-90](), [docs/chat-completions-quickstart.md:34-52]()

## Understanding the `provider:model` Format

The key to aisuite's unified interface is the `provider:model` format used in the `model` parameter. This string allows the internal `ProviderFactory` to dynamically route the request to the correct implementation [README.md:76-77]().

```text
model = "provider:model_name"
         ^^^^^^^^ ^^^^^^^^^^
         |        |
         |        +-- Specific model identifier (e.g., 'gpt-4o')
         +----------- Provider prefix (e.g., 'openai')
```

### Natural Language to Code Entity Mapping: Model Routing

The following diagram bridges the user's intent (Natural Language Space) to the internal code entities (Code Entity Space) responsible for routing.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User specifies 'openai:gpt-4o'"]
    end

    subgraph "Code Entity Space"
        Client["aisuite.Client"]
        Factory["aisuite.framework.factory.ProviderFactory"]
        Provider["aisuite.providers.openai_provider.OpenaiProvider"]
        
        Input -->|passes string to| Client
        Client -->|calls| Factory
        Factory -->|instantiates| Provider
    end
```
Sources: [README.md:76-82](), [aisuite/providers/nebius_provider.py:9-25]()

### Common Examples

| Provider | Prefix | Example String |
|----------|--------|---------|
| OpenAI | `openai` | `openai:gpt-4o` |
| Anthropic | `anthropic` | `anthropic:claude-3-5-sonnet-20240620` |
| Google | `google` | `google:gemini-1.5-flash` |
| AWS Bedrock | `aws` | `aws:meta.llama3-1-8b-instruct-v1:0` |
| Mistral | `mistral` | `mistral:open-mistral-7b` |
| Ollama (Local) | `ollama` | `ollama:llama3.3` |

Sources: [README.md:43](), [examples/client.ipynb:100-207](), [docs/chat-completions-quickstart.md:38-65]()

## The Power of Unified Interface: Switching Providers

One of aisuite's core features is the ability to switch between providers by changing only the model string while keeping the rest of the logic identical [README.md:43]().

```python
import aisuite as ai
client = ai.Client()

models = ["openai:gpt-4o", "anthropic:claude-3-5-sonnet-20240620"]
messages = [{"role": "user", "content": "Tell me a joke."}]

for model in models:
    # The call structure is identical for both providers
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.75
    )
    print(f"Response from {model}: {response.choices[0].message.content}")
```

Sources: [README.md:82-96](), [examples/llm_reasoning.ipynb:79-99]()

## Request Structure and Flow

When you call `client.chat.completions.create`, aisuite normalizes the request, routes it to the specific provider, and standardizes the response [README.md:74]().

### Request Processing Sequence

```mermaid
sequenceDiagram
    participant User
    participant Client as aisuite.Client
    participant Factory as ProviderFactory
    participant Provider as Provider Implementation
    
    User->>Client: create(model="openai:gpt-4o", messages=...)
    Client->>Factory: get_provider("openai")
    Factory-->>Client: returns OpenaiProvider instance
    Client->>Provider: chat_completions_create(model="gpt-4o", ...)
    Note over Provider: Maps parameters to OpenAI SDK format
    Provider->>Provider: Executes API Call
    Provider-->>Client: Returns standardized ChatCompletionResponse
    Client-->>User: Final Response
```
Sources: [README.md:76-80](), [aisuite/providers/nebius_provider.py:26-31]()

### Data Flow: From Request to Response

The diagram below shows how data entities defined in the code move through the system.

```mermaid
graph TB
    subgraph "Input Data"
        Messages["messages: list[dict]"]
        ModelStr["model: str ('provider:model')"]
    end

    subgraph "aisuite.Client.chat.completions"
        Create["create() method"]
    end

    subgraph "Standardized Output"
        Resp["ChatCompletionResponse"]
        Choice["Choice"]
        Msg["Message.content"]
    end

    Messages --> Create
    ModelStr --> Create
    Create --> Resp
    Resp --> Choice
    Choice --> Msg
```
Sources: [README.md:90-96](), [examples/client.ipynb:101-102](), [aisuite/providers/nebius_provider.py:26-31]()

## Automatic Tool Execution with `max_turns`

AISuite can automatically handle multi-turn tool execution loops. By passing a Python function and setting `max_turns`, the library handles the back-and-forth between the model and your code [README.md:105]().

```python
def get_weather(location: str):
    """Get the current weather for a location."""
    return "Sunny"

client = ai.Client()
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "What is the weather in London?"}],
    tools=[get_weather],
    max_turns=2  # Automatically executes get_weather and returns results to model
)
print(response.choices[0].message.content)
```

Sources: [README.md:109-131](), [docs/agents-quickstart.md:9-35]()

## Summary of Core Parameters

AISuite maps standard parameters to provider-specific SDKs [docs/chat-completions-quickstart.md:54]().

| Parameter | Description |
|-----------|-------------|
| `model` | The `provider:model` string. |
| `messages` | List of role/content dictionaries. |
| `temperature` | Controls randomness (0.0 to 1.0). |
| `max_tokens` | Limits the length of the generated response. |
| `tools` | List of Python functions or JSON tool specs. |
| `max_turns` | Number of iterations for automatic tool calling. |

Sources: [README.md:74, 128](), [examples/client.ipynb:179, 196](), [docs/chat-completions-quickstart.md:49, 54]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/aws_provider.py](aisuite/providers/aws_provider.py)
- [aisuite/providers/cerebras_provider.py](aisuite/providers/cerebras_provider.py)
- [aisuite/providers/deepseek_provider.py](aisuite/providers/deepseek_provider.py)
- [aisuite/providers/message_converter.py](aisuite/providers/message_converter.py)
- [aisuite/providers/mistral_provider.py](aisuite/providers/mistral_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [aisuite/utils/utils.py](aisuite/utils/utils.py)

</details>



## Purpose

This document details the core architectural components of the AISuite library. It explains how the system abstracts provider-specific implementations behind a uniform interface, allowing users to interact with multiple Large Language Model (LLM) providers and Automatic Speech Recognition (ASR) services through consistent API calls.

For details on the primary user-facing API, see [Client API](#3.1). For details on the provider interface and dynamic loading, see [Provider System](#3.2). For details on how messages are transformed between formats, see [Message Handling](#3.3).

## System Architecture Overview

The AISuite architecture follows an adapter pattern with a factory method to enable consistent interaction with different LLM and ASR providers. The system is composed of several key components that work together to process requests and responses.

**Diagram: Core Architecture Class Structure**

```mermaid
classDiagram
    class Client["Client"] {
        -providers: Dict
        -provider_configs: Dict
        -extra_param_mode: str
        -param_validator: ParamValidator
        -_chat: Chat
        -_audio: Audio
        +__init__(provider_configs, extra_param_mode)
        +configure(provider_configs)
        +chat: property
        +audio: property
        -_initialize_providers()
        -_validate_provider_key(provider_key)
    }
    
    class Chat["Chat"] {
        -client: Client
        -_completions: Completions
        +completions: property
    }
    
    class Completions["Completions"] {
        -client: Client
        +create(model, messages, **kwargs)
        -_extract_thinking_content(response)
        -_tool_runner(provider, model_name, messages, tools, max_turns, **kwargs)
        -_process_mcp_configs(tools)
    }
    
    class Audio["Audio"] {
        -client: Client
        -_transcriptions: Transcriptions
        +transcriptions: property
    }
    
    class Transcriptions["Transcriptions"] {
        -client: Client
        +create(model, file, **kwargs)
    }
    
    class Provider["Provider (ABC)"] {
        <<abstract>>
        +audio: Optional[Audio]
        +chat_completions_create(model, messages)*
    }
    
    class ProviderFactory["ProviderFactory"] {
        +PROVIDERS_DIR: Path
        +create_provider(provider_key, config)$
        +get_supported_providers()$
    }
    
    class AudioBase["Audio (Base)"] {
        +transcriptions: Optional[Transcription]
    }
    
    class AudioTranscription["Audio.Transcription (ABC)"] {
        <<abstract>>
        +create(model, file, **kwargs)
        +create_stream_output(model, file, **kwargs)
    }
    
    class ParamValidator["ParamValidator"] {
        -extra_param_mode: str
        +validate_and_map(provider_key, params)
    }
    
    Client "1" -- "1" Chat
    Client "1" -- "1" Audio
    Chat "1" -- "1" Completions
    Audio "1" -- "1" Transcriptions
    Client "1" -- "1" ParamValidator
    Client ..> ProviderFactory : uses
    ProviderFactory ..> Provider : creates
    Provider "1" -- "0..1" AudioBase
    AudioBase "1" -- "0..1" AudioTranscription
```

Sources: [aisuite/client.py:23-102](), [aisuite/provider.py:23-98]()

## Key Components

### Client

The `Client` class is the primary entry point for users of AISuite. It manages provider configurations and provides access to both chat and audio functionality.

Key responsibilities:
- Managing provider configurations via `provider_configs` dictionary [aisuite/client.py:26-52]().
- Lazy initialization of provider instances through `ProviderFactory` [aisuite/client.py:88-89]().
- Providing access to chat interface via `client.chat.completions` [aisuite/client.py:90-95]().
- Providing access to audio interface via `client.audio.transcriptions` [aisuite/client.py:97-102]().
- Parameter validation through `ParamValidator` with configurable modes (`strict`, `warn`, `permissive`) [aisuite/client.py:46-54]().

For details, see [Client API](#3.1).

Sources: [aisuite/client.py:23-102](), [aisuite/framework/asr_params.py:9-10]()

### Provider Interface

The `Provider` abstract base class defines the contract that all provider implementations must implement. It serves as the foundation for the adapter pattern. Providers may optionally support audio transcription through the `Audio` interface.

**Diagram: Provider Hierarchy with Chat and Audio Support**

```mermaid
classDiagram
    class Provider["Provider (ABC)"] {
        <<abstract>>
        +audio: Optional[Audio]
        +chat_completions_create(model, messages)*
    }
    
    class Audio["Audio (Base)"] {
        +transcriptions: Optional[Transcription]
    }
    
    class AudioTranscription["Audio.Transcription (ABC)"] {
        <<abstract>>
        +create(model, file, **kwargs)
        +create_stream_output(model, file, **kwargs)
    }
    
    class LLMError["LLMError"] {
        +__init__(message)
    }
    
    class ASRError["ASRError"] {
        +__init__(message)
    }
    
    class OpenaiProvider["OpenaiProvider"] {
        +client: OpenAI
        +transformer: OpenAICompliantMessageConverter
        +audio: OpenAIAudio
        +chat_completions_create(model, messages, **kwargs)
    }
    
    class MistralProvider["MistralProvider"] {
        +client: Mistral
        +transformer: MistralMessageConverter
        +chat_completions_create(model, messages, **kwargs)
    }
    
    class BedrockProvider["AwsProvider"] {
        +client: boto3.client
        +transformer: BedrockMessageConverter
        +chat_completions_create(model, messages, **kwargs)
    }
    
    Provider <|-- OpenaiProvider
    Provider <|-- MistralProvider
    Provider <|-- BedrockProvider
    Audio <|-- OpenaiProvider
    Audio "1" -- "1" AudioTranscription
    Exception <|-- LLMError
    Exception <|-- ASRError
```

The abstract method `chat_completions_create()` is implemented by each provider to convert requests, call specific SDKs, and normalize responses into the `ChatCompletionResponse` format [aisuite/provider.py:29-31]().

For details, see [Provider System](#3.2).

Sources: [aisuite/provider.py:9-31](), [aisuite/provider.py:68-98](), [aisuite/providers/openai_provider.py:14-38](), [aisuite/providers/mistral_provider.py:39-57]()

### Provider Factory

The `ProviderFactory` class dynamically loads and instantiates provider implementations based on naming conventions. This enables a plugin-style architecture where new providers can be added without modifying core code.

**Diagram: ProviderFactory Dynamic Loading Flow**

```mermaid
graph TD
    A["ProviderFactory.create_provider('openai', config)"] --> B["provider_key = 'openai'"]
    B --> C["module_name = 'openai_provider'"]
    C --> D["class_name = 'OpenaiProvider'"]
    D --> E["module_path = 'aisuite.providers.openai_provider'"]
    E --> F["importlib.import_module(module_path)"]
    F --> G["getattr(module, 'OpenaiProvider')"]
    G --> H["OpenaiProvider(**config)"]
    H --> I["Return provider instance"]
```

The factory scans the `aisuite/providers/` directory for files matching the `*_provider.py` pattern and caches the result for efficiency [aisuite/provider.py:34-65]().

Sources: [aisuite/provider.py:34-65](), [aisuite/client.py:58-64]()

### Chat and Completions

The `Chat` and `Completions` classes handle the processing of chat completion requests. The `Audio` and `Transcriptions` classes handle audio transcription requests. Both follow a similar architectural pattern where the high-level API routes to specific provider implementations.

**Chat Completions Flow:**
The `Completions.create()` method implements core logic including model string parsing (e.g., `"openai:gpt-4"`), provider validation, and multi-turn tool execution [aisuite/client.py:293-356]().

**Audio Transcriptions Flow:**
The `Transcriptions.create()` method handles audio transcription, supporting both batch and streaming modes via `create_stream_output()` [aisuite/client.py:378-502]().

For details, see [Client API](#3.1).

Sources: [aisuite/client.py:105-115](), [aisuite/client.py:116-357](), [aisuite/client.py:359-502]()

## Request Processing Flow

### Chat Completions Request Flow

**Diagram: Chat Completion Request Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Completions["Completions.create()"]
    participant ProviderFactory["ProviderFactory"]
    participant OpenaiProvider["OpenaiProvider"]
    participant OpenAICompliantMessageConverter["OpenAICompliantMessageConverter"]
    participant OpenAISDK["openai.OpenAI"]
    
    User->>Completions: create("openai:gpt-4", messages)
    
    Note over Completions: Parse model string at<br/>client.py:305
    Completions->>Completions: provider_key="openai"<br/>model_name="gpt-4"
    
    Note over Completions: Validate provider at<br/>client.py:308-313
    Completions->>ProviderFactory: get_supported_providers()
    ProviderFactory-->>Completions: {"openai", "mistral", ...}
    
    alt Provider not in cache
        Completions->>ProviderFactory: create_provider("openai", config)
        ProviderFactory->>ProviderFactory: Import aisuite.providers.openai_provider
        ProviderFactory->>OpenaiProvider: __init__(**config)
        OpenaiProvider-->>ProviderFactory: provider instance
        ProviderFactory-->>Completions: provider instance
    end
    
    Completions->>OpenaiProvider: chat_completions_create("gpt-4", messages, **kwargs)
    
    Note over OpenaiProvider: Convert request at<br/>openai_provider.py:43
    OpenaiProvider->>OpenAICompliantMessageConverter: convert_request(messages)
    OpenAICompliantMessageConverter-->>OpenaiProvider: transformed_messages
    
    OpenaiProvider->>OpenAISDK: chat.completions.create(...)
    OpenAISDK-->>OpenaiProvider: OpenAI response object
    
    OpenaiProvider-->>Completions: response (OpenAI format)
    
    Note over Completions: Extract thinking content at<br/>client.py:252
    Completions->>Completions: _extract_thinking_content(response)
    
    Completions-->>User: ChatCompletionResponse
```

Sources: [aisuite/client.py:293-356](), [aisuite/providers/openai_provider.py:39-51](), [aisuite/providers/message_converter.py:19-42]()

## Tool Execution Flow

AISuite supports automatic multi-turn tool execution with support for both Python functions and MCP (Model Context Protocol) servers. The `_tool_runner` method manages the loop between the LLM and the local tool execution environment [aisuite/client.py:211-291]().

**Tool Processing Pipeline:**
- **MCP Config Detection**: Detects if a tool is an MCP configuration dictionary [aisuite/client.py:144-181]().
- **Multi-Turn Execution**: Invokes the `_tool_runner()` if `max_turns` and `tools` are provided [aisuite/client.py:343-351]().
- **Context Management**: Uses `ExitStack` to ensure MCP client resources are cleaned up [aisuite/client.py:333-356]().

For details, see [Tool Calling](#6).

Sources: [aisuite/client.py:144-181](), [aisuite/client.py:211-291](), [aisuite/client.py:333-356]()

## Message Handling

Message handling is the process of translating between AISuite's unified message format and the specific formats required by different providers.

- **OpenAI-Compliant Providers**: Use `OpenAICompliantMessageConverter` for providers like OpenAI, Mistral, and Deepseek [aisuite/providers/message_converter.py:11-81]().
- **AWS Bedrock**: Uses `BedrockMessageConverter` to handle unique structural requirements like separate system messages and specific tool result formats [aisuite/providers/aws_provider.py:35-209]().

For details, see [Message Handling](#3.3).

Sources: [aisuite/providers/message_converter.py:11-81](), [aisuite/providers/aws_provider.py:35-209](), [aisuite/framework/message.py:26-34]()

## Summary

The core architecture of AISuite is designed around clean separation of concerns and provider abstraction:

1. The `Client` provides the main entry point and configuration management.
2. The `Provider` interface defines the contract for provider implementations.
3. The `ProviderFactory` handles dynamic loading of provider implementations.
4. The `Chat` and `Audio` API surfaces provide high-level access to LLM and ASR features.
5. Tool execution is supported through a multi-turn conversation loop with integrated MCP support.

---

# Page: Client API

# Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/client/test_client.py](tests/client/test_client.py)

</details>



## Purpose and Scope

This document describes the `Client` class and its API surface, which serves as the primary entry point for all aisuite functionality. The `Client` provides unified access to chat completions and audio transcription across multiple AI providers through a consistent OpenAI-compatible interface.

**Related Documentation:**
- For provider loading and management details, see [Provider System](#3.2)
- For message format conversion, see [Message Handling](#3.3)
- For chat completion usage patterns, see [Chat Completions](#4)
- For audio transcription usage, see [Audio Transcription](#5)
- For tool calling features, see [Tool Calling](#6)
- For MCP integration, see [MCP Integration](#7)

---

## Client Class Architecture

The `Client` class uses a nested structure to organize its API surface around functional domains. The hierarchy follows the OpenAI API design pattern with `client.chat.completions.create()` and `client.audio.transcriptions.create()`.

```mermaid
graph TB
    Client["Client<br/>(aisuite/client.py:24-103)"]
    Chat["Chat<br/>(aisuite/client.py:106-115)"]
    Completions["Completions<br/>(aisuite/client.py:117-372)"]
    Audio["Audio<br/>(aisuite/client.py:374-385)"]
    Transcriptions["Transcriptions<br/>(aisuite/client.py:387-518)"]
    
    ProviderFactory["ProviderFactory<br/>(aisuite/provider.py:34-66)"]
    ParamValidator["ParamValidator<br/>(aisuite/framework/asr_params.py)"]
    Tools["Tools<br/>(aisuite/utils/tools.py)"]
    MCPClient["MCPClient<br/>(aisuite/mcp/client.py)"]
    
    Client -->|"@property chat"| Chat
    Client -->|"@property audio"| Audio
    Chat -->|"@property completions"| Completions
    Audio -->|"@property transcriptions"| Transcriptions
    
    Client -.->|"providers: dict"| ProviderFactory
    Client -.->|"param_validator"| ParamValidator
    
    Completions -->|"_process_mcp_configs()"| MCPClient
    Completions -->|"_tool_runner()"| Tools
    
    Transcriptions -->|"validate_and_map()"| ParamValidator
```

**Diagram: Client Class Structure and Dependencies**

Sources: [aisuite/client.py:24-518](), [aisuite/provider.py:34-66]()

---

## Client Initialization

### Constructor Signature

The `Client` constructor accepts two optional parameters for configuration:

```python
Client(
    provider_configs: dict = {},
    extra_param_mode: Literal["strict", "warn", "permissive"] = "warn"
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `provider_configs` | `dict` | `{}` | Provider-specific configuration dictionaries keyed by provider name [aisuite/client.py:34-45]() |
| `extra_param_mode` | `Literal["strict", "warn", "permissive"]` | `"warn"` | How to handle unknown ASR parameters [aisuite/client.py:46-50]() |

### Initialization Behavior

The `Client` uses **lazy initialization** for providers and API interfaces. It stores the provided configuration and initializes the `ParamValidator` but does not instantiate provider objects immediately [aisuite/client.py:51-56]().

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant ProviderFactory
    participant Provider
    
    User->>Client: Client(provider_configs)
    Note over Client: Store configs<br/>Initialize empty providers dict<br/>Create ParamValidator
    
    User->>Client: client.chat.completions.create(model="openai:gpt-4", ...)
    Note over Client: Parse "openai:gpt-4"<br/>provider_key = "openai"
    
    alt Provider not initialized
        Client->>ProviderFactory: create_provider("openai", config)
        ProviderFactory->>Provider: __init__(**config)
        Provider-->>ProviderFactory: provider instance
        ProviderFactory-->>Client: provider instance
        Note over Client: Cache in providers dict
    end
    
    Client->>Provider: chat_completions_create(...)
```

**Diagram: Lazy Provider Initialization Flow**

The `Client` does not instantiate any providers until they are first used. This reduces startup overhead and allows applications to configure only the providers they need.

Sources: [aisuite/client.py:24-65](), [aisuite/client.py:330-342]()

### Configuration Examples

**Basic initialization with environment variables:**
```python
import aisuite as ai

# Providers will look for environment variables like OPENAI_API_KEY
client = ai.Client()
```

**Explicit configuration:**
```python
client = ai.Client({
    "openai": {"api_key": "sk-..."},
    "anthropic": {"api_key": "sk-ant-..."},
    "aws": {
        "aws_access_key": "AKIA...",
        "aws_secret_key": "...",
        "aws_region": "us-west-2"
    }
})
```

**ASR parameter validation mode:**
```python
# Strict mode: raise ValueError on unknown parameters
client = ai.Client(extra_param_mode="strict")
```

Sources: [aisuite/client.py:24-50](), [tests/client/test_client.py:14-50]()

---

## Configuration Methods

### configure()

Runtime configuration method for updating provider settings after initialization:

```python
client.configure(provider_configs: Optional[dict] = None)
```

This method **updates** the existing `provider_configs` dictionary [aisuite/client.py:87](). Already initialized providers are **not affected**; the new configuration applies only to providers initialized after the `configure()` call, as they are lazily loaded [aisuite/client.py:88]().

Sources: [aisuite/client.py:80-88]()

---

## API Surface Overview

The `Client` exposes two primary API namespaces accessed via properties:

```mermaid
graph LR
    Client["client = ai.Client()"]
    
    subgraph "Chat API"
        ChatProp["client.chat"]
        CompProp["client.chat.completions"]
        CreateChat["client.chat.completions.create()"]
    end
    
    subgraph "Audio API"
        AudioProp["client.audio"]
        TransProp["client.audio.transcriptions"]
        CreateTrans["client.audio.transcriptions.create()"]
    end
    
    Client --> ChatProp
    ChatProp --> CompProp
    CompProp --> CreateChat
    
    Client --> AudioProp
    AudioProp --> TransProp
    TransProp --> CreateTrans
```

**Diagram: API Namespace Structure**

Both APIs follow the OpenAI pattern where properties return interface objects rather than methods directly [aisuite/client.py:90-102]().

Sources: [aisuite/client.py:90-102]()

---

## Chat API Interface

### Property Chain

The chat API uses three levels of property access:

1. `client.chat` → Returns `Chat` instance [aisuite/client.py:91-95]()
2. `client.chat.completions` → Returns `Completions` instance [aisuite/client.py:111-113]()
3. `client.chat.completions.create()` → Creates chat completion [aisuite/client.py:308-372]()

### create() Method Signature

```python
def create(
    self,
    model: str,           # Format: "provider:model-name"
    messages: list,       # List of message dicts
    **kwargs              # Provider-specific parameters
) -> Response
```

### Model String Format

The `model` parameter uses the format `"provider:model"` [aisuite/client.py:313]():

| Provider | Model String Example |
|----------|---------------------|
| OpenAI | `"openai:gpt-4o"` |
| Anthropic | `"anthropic:claude-3-5-sonnet"` |
| AWS | `"aws:anthropic.claude-v3"` |
| Google | `"google:gemini-1.5-pro"` |
| Azure | `"azure:gpt-4o"` |

**Validation:** The `create()` method validates the model format and provider key before attempting to load the provider [aisuite/client.py:313-328]().

### Tool Execution Features

The `Completions.create()` method includes special handling for tool calling and Model Context Protocol (MCP) integration:

```mermaid
graph TB
    CreateCall["create(model, messages, tools, max_turns, **kwargs)"]
    ParseTools["_process_mcp_configs(tools)"]
    MCPCheck{"Contains MCP<br/>config dicts?"}
    MCPConvert["Convert MCP configs<br/>to MCPClient instances"]
    ExtractCallable["Extract callable tools<br/>from MCPClient"]
    
    ToolRunner["_tool_runner()"]
    DirectCall["Direct provider call"]
    
    CreateCall --> ParseTools
    ParseTools --> MCPCheck
    
    MCPCheck -->|Yes| MCPConvert
    MCPCheck -->|No| DirectCall
    MCPConvert --> ExtractCallable
    ExtractCallable --> ToolRunner
    
    ParseTools -->|"max_turns is None"| DirectCall
    ParseTools -->|"max_turns > 0"| ToolRunner
```

**Diagram: Tool Processing and Execution Decision Flow**

**MCP Config Processing:**
When `tools` contains MCP configuration dictionaries (identified by `is_mcp_config`), the client automatically creates `MCPClient` instances and extracts callable tools [aisuite/client.py:144-209]().

**Automatic Tool Execution:**
When `max_turns` is specified, the `_tool_runner()` method handles the execution loop, iteratively calling the LLM and executing tool calls until a final response is reached or the turn limit is hit [aisuite/client.py:226-306]().

Sources: [aisuite/client.py:144-209](), [aisuite/client.py:226-306](), [aisuite/client.py:344-366]()

### Thinking Content Extraction

The client includes a mechanism to extract "thinking" or "reasoning" content from model responses if it is enclosed in `<thinking>` tags. This content is moved to a `reasoning_content` field in the message object [aisuite/client.py:211-224]().

Sources: [aisuite/client.py:211-224]()

---

## Audio API Interface

### Property Chain

The audio API mirrors the chat API structure:

1. `client.audio` → Returns `Audio` instance [aisuite/client.py:98-102]()
2. `client.audio.transcriptions` → Returns `Transcriptions` instance [aisuite/client.py:381-384]()
3. `client.audio.transcriptions.create()` → Creates transcription [aisuite/client.py:393-517]()

### create() Method Signature

```python
def create(
    self,
    *,                                  # Keyword-only arguments
    model: str,                         # Format: "provider:model-name"
    file: Union[str, BinaryIO],        # Audio file path or file object
    **kwargs                            # Transcription parameters
) -> TranscriptionResponse
```

### Parameter Validation and Mapping

The audio API uses `ParamValidator` to map OpenAI-standard parameters to provider-specific keys and validate support [aisuite/client.py:453-463]().

**Validation Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Transcriptions
    participant ParamValidator
    participant Provider
    
    User->>Transcriptions: create(model="deepgram:nova-2", file="audio.mp3", language="en")
    
    Transcriptions->>Transcriptions: Validate model format
    Transcriptions->>ParamValidator: validate_and_map("deepgram", kwargs)
    
    Note over ParamValidator: Map parameters to<br/>Deepgram-specific keys
    
    Transcriptions->>Provider: audio.transcriptions.create(model, file, **validated_params)
```

**Diagram: Audio Transcription Parameter Validation Flow**

Sources: [aisuite/client.py:393-517](), [aisuite/client.py:461-463]()

### Streaming Support

The `Transcriptions.create()` method routes to `create_stream_output()` on the provider if the `stream` parameter is set to `True` [aisuite/client.py:486-501]().

Sources: [aisuite/client.py:486-501]()

---

## Error Handling

### Model and Provider Validation
The client raises `ValueError` for invalid model formats (missing colon) or unsupported provider keys [aisuite/client.py:313-317](), [aisuite/client.py:323-328]().

### LLM and ASR Errors
Providers wrap underlying SDK exceptions into `LLMError` or `ASRError` for consistent error handling across different backends [aisuite/provider.py:9-22](), [aisuite/providers/openai_provider.py:50-51]().

Sources: [aisuite/provider.py:9-22](), [aisuite/client.py:313-328](), [aisuite/providers/openai_provider.py:50-51]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/aws_provider.py](aisuite/providers/aws_provider.py)
- [aisuite/providers/cerebras_provider.py](aisuite/providers/cerebras_provider.py)
- [aisuite/providers/deepseek_provider.py](aisuite/providers/deepseek_provider.py)
- [aisuite/providers/message_converter.py](aisuite/providers/message_converter.py)
- [aisuite/providers/mistral_provider.py](aisuite/providers/mistral_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [aisuite/providers/xai_provider.py](aisuite/providers/xai_provider.py)
- [aisuite/utils/utils.py](aisuite/utils/utils.py)
- [guides/README.md](guides/README.md)
- [guides/deepseek.md](guides/deepseek.md)
- [guides/mistral.md](guides/mistral.md)
- [guides/xai.md](guides/xai.md)

</details>



## Overview

The Provider System is the core abstraction layer in aisuite that enables uniform access to 13+ LLM providers and 3+ ASR providers through a single interface. The system uses a **plugin architecture** with dynamic loading, allowing new providers to be added by simply creating a new file following the naming convention `<provider>_provider.py`, with no changes to core code.

The Provider System consists of three key components:
1. **Abstract Base Classes**: Define contracts that all providers must implement in [aisuite/provider.py:23-31]().
2. **ProviderFactory**: Dynamically discovers and loads provider implementations based on naming conventions [aisuite/provider.py:34-65]().
3. **Message Converters**: Transform between aisuite's common format and provider-specific APIs [aisuite/providers/message_converter.py:11-81]().

Sources: [aisuite/provider.py:1-65](), [aisuite/providers/message_converter.py:11-81]()

## Core Components

The Provider System consists of several abstract base classes and utilities located in `aisuite/provider.py`.

### Component Architecture

```mermaid
classDiagram
    class Provider {
        <<abstract>>
        +audio: Optional[Audio]
        +__init__()
        +chat_completions_create(model, messages, **kwargs)*
    }
    
    class Audio {
        +transcriptions: Optional[Audio.Transcription]
        +__init__()
    }
    
    class AudioTranscription {
        <<abstract>>
        +create(model, file, options, **kwargs)
        +create_stream_output(model, file, options, **kwargs)
    }
    
    class LLMError {
        +__init__(message)
    }
    
    class ASRError {
        +__init__(message)
    }
    
    class ProviderFactory {
        +PROVIDERS_DIR: Path
        +create_provider(provider_key, config)$ 
        +get_supported_providers()$
    }
    
    Provider o-- Audio : "contains"
    Audio o-- AudioTranscription : "contains"
    ProviderFactory ..> Provider : "creates"
    
    note for ProviderFactory "Uses naming convention:\n*_provider.py files\n*Provider classes"
```

Sources: [aisuite/provider.py:1-98]()

### Provider Abstract Base Class

The `Provider` ABC ([aisuite/provider.py:23-31]()) defines the interface for all LLM provider implementations:

| Component | Type | Description |
|-----------|------|-------------|
| `audio` | `Optional[Audio]` | Container for audio functionality (if supported) |
| `chat_completions_create()` | Abstract method | Must be implemented by all providers |

The abstract method signature:
`chat_completions_create(self, model, messages, **kwargs)` [aisuite/provider.py:29-31]()

Providers that support audio transcription set `self.audio` to an `Audio` instance during initialization [aisuite/provider.py:24-26]().

Sources: [aisuite/provider.py:23-31]()

### Audio and Audio.Transcription Classes

The `Audio` class ([aisuite/provider.py:68-73]()) and nested `Audio.Transcription` ABC ([aisuite/provider.py:74-97]()) define the interface for ASR providers:

| Class | Methods | Description |
|-------|---------|-------------|
| `Audio` | `__init__()` | Container holding `transcriptions` attribute |
| `Audio.Transcription` | `create(model, file, options, **kwargs)` | Synchronous transcription |
| `Audio.Transcription` | `create_stream_output(model, file, options, **kwargs)` | Async streaming transcription |

Both methods raise `NotImplementedError` by default, allowing providers to selectively implement only batch or streaming transcription [aisuite/provider.py:85-97]().

Sources: [aisuite/provider.py:68-97]()

### Exception Classes

Two custom exceptions standardize error handling:

| Exception | Purpose | Usage |
|-----------|---------|-------|
| `LLMError` | LLM operation failures | Wrap provider-specific errors for chat completions [aisuite/provider.py:9-14]() |
| `ASRError` | ASR operation failures | Wrap provider-specific errors for audio transcription [aisuite/provider.py:16-21]() |

Sources: [aisuite/provider.py:9-21]()

### ProviderFactory

The `ProviderFactory` class ([aisuite/provider.py:34-65]()) provides static methods for provider discovery and instantiation:

| Method | Type | Description |
|--------|------|-------------|
| `PROVIDERS_DIR` | Class variable | Path to `aisuite/providers/` directory [aisuite/provider.py:37]() |
| `create_provider(provider_key, config)` | `@classmethod` | Dynamically imports and instantiates a provider [aisuite/provider.py:40-58]() |
| `get_supported_providers()` | `@classmethod @functools.cache` | Returns set of available provider names [aisuite/provider.py:60-65]() |

The factory enables **lazy loading** - providers are only imported when first used, reducing startup time.

Sources: [aisuite/provider.py:34-65]()

## Dynamic Provider Loading

### Discovery and Instantiation Flow

The `ProviderFactory` uses Python's `importlib` to dynamically load providers at runtime based on a strict naming convention.

**Dynamic Loading Sequence:**

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant ProviderFactory as "ProviderFactory"
    participant importlib as "importlib"
    participant ModuleFile as "cerebras_provider.py"
    participant Class as "CerebrasProvider"
    
    Client->>ProviderFactory: create_provider("cerebras", config)
    
    Note over ProviderFactory: Construct names from provider_key
    ProviderFactory->>ProviderFactory: provider_module_name = "cerebras_provider"
    ProviderFactory->>ProviderFactory: provider_class_name = "CerebrasProvider"
    ProviderFactory->>ProviderFactory: module_path = "aisuite.providers.cerebras_provider"
    
    ProviderFactory->>importlib: import_module(module_path)
    importlib->>ModuleFile: Load module
    ModuleFile-->>importlib: module object
    importlib-->>ProviderFactory: module
    
    ProviderFactory->>ProviderFactory: getattr(module, "CerebrasProvider")
    ProviderFactory->>Class: CerebrasProvider(**config)
    Class-->>ProviderFactory: provider instance
    
    ProviderFactory-->>Client: provider instance
```

Sources: [aisuite/provider.py:40-58]()

### Naming Convention

The factory transforms `provider_key` strings to module and class names using a strict convention defined in [aisuite/provider.py:42-46]():

```
provider_key → module_name → class_name
───────────────────────────────────────
"cerebras"   → "cerebras_provider" → "CerebrasProvider"
"openai"     → "openai_provider"   → "OpenaiProvider"
"aws"        → "aws_provider"      → "AwsProvider"
"deepseek"   → "deepseek_provider" → "DeepseekProvider"
```

**Pattern:**
- Module: `f"{provider_key}_provider"` [aisuite/provider.py:44]()
- Class: `f"{provider_key.capitalize()}Provider"` [aisuite/provider.py:43]()
- Path: `f"aisuite.providers.{module_name}"` [aisuite/provider.py:46]()

Sources: [aisuite/provider.py:40-58]()

### Provider Discovery

The `get_supported_providers()` method ([aisuite/provider.py:60-65]()) scans the filesystem to discover available providers:

```
ProviderFactory.get_supported_providers()
│
├─> Path(PROVIDERS_DIR).glob("*_provider.py")
├─> Extract stems: "openai_provider.py" → "openai_provider"
├─> Remove suffix: "openai_provider" → "openai"
└─> Return set: {"openai", "anthropic", "aws", ...}
```

The method is decorated with `@functools.cache`, so provider discovery happens only once per process [aisuite/provider.py:61]().

Sources: [aisuite/provider.py:60-65]()

## Message Converters

Message converters transform between aisuite's common message format and provider-specific APIs.

### OpenAI-Compliant Providers

Most providers use `OpenAICompliantMessageConverter` ([aisuite/providers/message_converter.py:11-81]()):

**Converter Structure:**

```mermaid
classDiagram
    class OpenAICompliantMessageConverter {
        +tool_results_as_strings: bool
        +convert_request(messages)$ 
        +convert_response(response_data)
        +get_completion_usage(usage_data)
    }
    
    class MistralMessageConverter {
        +convert_response(response_data)
    }
    
    class CerebrasMessageConverter {
    }
    
    OpenAICompliantMessageConverter <|-- MistralMessageConverter
    OpenAICompliantMessageConverter <|-- CerebrasMessageConverter
    
    note for OpenAICompliantMessageConverter "Used by:\n- OpenAI\n- Mistral\n- Cerebras\n- Deepseek\n- Groq\n- 8+ others"
```

Sources: [aisuite/providers/message_converter.py:11-81](), [aisuite/providers/mistral_provider.py:16-26](), [aisuite/providers/cerebras_provider.py:8-12]()

### Provider-Specific Converters

Providers with unique APIs require custom converters:

| Provider | Converter Class | Location | Key Differences |
|----------|----------------|----------|-----------------|
| AWS Bedrock | `BedrockMessageConverter` | [aisuite/providers/aws_provider.py:35-209]() | Tool calls use `toolUse`/`toolResult`, system messages separate |
| Mistral | `MistralMessageConverter` | [aisuite/providers/mistral_provider.py:16-26]() | Normalizes response by calling `model_dump()` before base conversion |

**BedrockMessageConverter Methods:**

```mermaid
graph LR
    subgraph "Request Conversion"
        A["convert_request()"] --> B["Separate system messages"]
        B --> C["Convert tool results"]
        C --> D["Convert assistant messages"]
        D --> E["Format user messages"]
    end
    
    subgraph "Response Conversion"
        F["convert_response()"] --> G["Check stopReason"]
        G -->|"tool_use"| H["convert_response_tool_call()"]
        G -->|"complete"| I["Extract text content"]
    end
    
    subgraph "Tool Handling"
        J["convert_tool_result()"] --> K["Format as toolResult"]
        L["convert_assistant()"] --> M["Format as toolUse"]
    end
```

Sources: [aisuite/providers/aws_provider.py:35-209]()

## Provider Implementation Patterns

### Chat Provider Pattern

Most chat providers follow a common structure. Example from `DeepseekProvider` ([aisuite/providers/deepseek_provider.py:10-50]()):

**Provider Implementation Structure:**

```mermaid
graph TB
    subgraph "DeepseekProvider Class"
        Init["__init__(**config)"]
        Chat["chat_completions_create(model, messages, **kwargs)"]
    end
    
    subgraph "Initialization"
        Init --> A1["Set api_key from config or env"]
        A1 --> A2["Set base_url to provider endpoint"]
        A2 --> A3["Create provider SDK client"]
        A3 --> A4["Initialize message converter"]
    end
    
    subgraph "Request Processing"
        Chat --> B1["Call client.chat.completions.create()"]
        B1 --> B2["Convert response with transformer"]
        B2 --> B3["Return ChatCompletionResponse"]
        
        B1 -.->|"Exception"| B4["Catch and wrap in LLMError"]
        B4 --> B5["Re-raise as LLMError"]
    end
    
    A4 -.->|"Uses"| B2
```

Sources: [aisuite/providers/deepseek_provider.py:10-50]()

### Audio Provider Pattern

Audio providers implement the `Audio.Transcription` interface. Example structure from `OpenaiProvider` ([aisuite/providers/openai_provider.py:55-173]()):

```mermaid
graph TB
    subgraph "Provider with Audio Support"
        Init["__init__(**config)"]
        Audio["self.audio = OpenAIAudio(client)"]
        Trans["self.audio.transcriptions = Transcriptions(client)"]
    end
    
    subgraph "Audio.Transcription Implementation"
        Create["create(model, file, **kwargs)"]
        Stream["create_stream_output(model, file, **kwargs)"]
    end
    
    Init --> Audio
    Audio --> Trans
    Trans -.->|"Implements"| Create
    Trans -.->|"Implements"| Stream
```

Sources: [aisuite/providers/openai_provider.py:37](), [aisuite/providers/openai_provider.py:55-116]()

### Error Handling Pattern

Providers follow a consistent error handling strategy demonstrated in [aisuite/providers/cerebras_provider.py:22-44]():

```python
try:
    response = self.client.chat.completions.create(...)
    return self.transformer.convert_response(response.model_dump())
    
except cerebras.PermissionDeniedError:
    raise  # Pass through provider-specific errors
except Exception as e:
    raise LLMError(f"An error occurred: {e}") from e
```

Sources: [aisuite/providers/cerebras_provider.py:34-44](), [aisuite/providers/deepseek_provider.py:38-49]()

## Adding a New Provider

To add a new provider, follow these steps:

1. **Create Provider File**: Create `aisuite/providers/<name>_provider.py` following the naming convention [aisuite/provider.py:42-46]().
2. **Implement Provider Class**: Inherit from `Provider` and implement `chat_completions_create` [aisuite/provider.py:23-31]().
3. **Choose Message Converter**: Use `OpenAICompliantMessageConverter` or implement a custom one [aisuite/providers/message_converter.py:11-14]().
4. **Initialization**: In `__init__`, handle API keys from `config` or environment variables and initialize the SDK client [aisuite/providers/openai_provider.py:15-32]().
5. **No Registration Required**: The `ProviderFactory` automatically discovers the new provider via filesystem scanning [aisuite/provider.py:60-65]().

Sources: [aisuite/provider.py:34-65](), [aisuite/providers/deepseek_provider.py:10-50](), [aisuite/providers/cerebras_provider.py:15-44]()

---

# Page: Message Handling

# Message Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/framework/chat_completion_response.py](aisuite/framework/chat_completion_response.py)
- [aisuite/framework/choice.py](aisuite/framework/choice.py)
- [aisuite/framework/provider_interface.py](aisuite/framework/provider_interface.py)
- [aisuite/providers/aws_provider.py](aisuite/providers/aws_provider.py)
- [aisuite/providers/cerebras_provider.py](aisuite/providers/cerebras_provider.py)
- [aisuite/providers/deepseek_provider.py](aisuite/providers/deepseek_provider.py)
- [aisuite/providers/message_converter.py](aisuite/providers/message_converter.py)
- [aisuite/providers/mistral_provider.py](aisuite/providers/mistral_provider.py)
- [aisuite/utils/utils.py](aisuite/utils/utils.py)
- [examples/DeepseekPost.ipynb](examples/DeepseekPost.ipynb)
- [examples/aisuite_tool_abstraction.ipynb](examples/aisuite_tool_abstraction.ipynb)
- [tests/providers/test_azure_provider.py](tests/providers/test_azure_provider.py)
- [tests/utils/test_tool_manager.py](tests/utils/test_tool_manager.py)

</details>



This document details the implementation and flow of message processing within aisuite. It covers the standardization of message formats, the role of message converters, and the specific transformations required for various LLM providers.

## Message Data Structures

aisuite defines a unified set of data structures to represent messages and responses across all supported providers.

### Core Message Structure

The `Message` class is the primary container for chat information. It is designed to be compatible with the OpenAI message format while providing flexibility for other providers.

```mermaid
classDiagram
    class Message {
        +role: Optional[Literal["user", "assistant", "system", "tool"]]
        +content: Optional[str]
        +reasoning_content: Optional[str]
        +tool_calls: Optional[List[ChatCompletionMessageToolCall]]
        +refusal: Optional[str]
    }
    
    class ChatCompletionMessageToolCall {
        +id: str
        +type: Literal["function"]
        +function: Function
    }
    
    class Function {
        +name: str
        +arguments: str
    }
    
    Message --> ChatCompletionMessageToolCall : "contains"
    ChatCompletionMessageToolCall --> Function : "contains"
```

Sources: [aisuite/framework/message.py:18-24](), [aisuite/framework/message.py:12-15](), [aisuite/framework/message.py:7-9]()

### Response and Choice Structures

Provider responses are normalized into a `ChatCompletionResponse` object, which contains a list of `Choice` objects.

```mermaid
classDiagram
    class ChatCompletionResponse {
        +choices: List[Choice]
        +usage: Optional[CompletionUsage]
    }

    class Choice {
        +finish_reason: Optional[Literal["stop", "tool_calls"]]
        +message: Message
        +intermediate_messages: List[Message]
    }

    class CompletionUsage {
        +completion_tokens: int
        +prompt_tokens: int
        +total_tokens: int
    }
    
    ChatCompletionResponse --> Choice : "contains"
    ChatCompletionResponse --> CompletionUsage : "contains"
    Choice --> Message : "contains"
```

Sources: [aisuite/framework/chat_completion_response.py:10-17](), [aisuite/framework/choice.py:5-16](), [aisuite/framework/message.py:34-40]()

## Message Converters

Message converters are responsible for the bidirectional transformation of data between the aisuite internal format and the specific requirements of each provider's API.

### OpenAICompliantMessageConverter

The `OpenAICompliantMessageConverter` serves as the base class for providers that follow the OpenAI API specification (e.g., OpenAI, DeepSeek, Groq).

*   **`convert_request(messages)`**: Transforms a list of `Message` objects or dictionaries into a format acceptable by OpenAI-compatible endpoints. It handles the removal of internal fields like `refusal` [aisuite/providers/message_converter.py:20-42]().
*   **`convert_response(response_data)`**: Normalizes the raw dictionary response from the provider into a `ChatCompletionResponse` object, including the extraction of `usage` statistics and `tool_calls` [aisuite/providers/message_converter.py:44-70]().
*   **`tool_results_as_strings`**: A class-level flag that, when set to `True`, ensures that tool outputs are cast to strings before being sent to the provider [aisuite/providers/message_converter.py:17-17]().

### Provider-Specific Converters

When a provider's API deviates significantly from OpenAI, a custom converter is implemented.

#### AWS Bedrock Transformation
The `BedrockMessageConverter` handles the distinct structure of the AWS Bedrock Converse API.

*   **System Messages**: Bedrock requires system messages to be passed separately from the main message list [aisuite/providers/aws_provider.py:49-53]().
*   **Content Blocks**: Unlike the flat string content in OpenAI, Bedrock uses a list of content blocks (e.g., `{"text": "..."}` or `{"toolUse": "..."}`) [aisuite/providers/aws_provider.py:73-75]().
*   **Tool Results**: Tool results in Bedrock are wrapped in a `toolResult` block and must include a `toolUseId` [aisuite/providers/aws_provider.py:113-133]().

#### Mistral and Cerebras
These providers use thin wrappers around the `OpenAICompliantMessageConverter`. For example, `MistralMessageConverter` simply ensures the Mistral SDK's response object is dumped to a dictionary before standard normalization [aisuite/providers/mistral_provider.py:16-25]().

## Message Flow through Code Entities

The following diagram bridges the natural language request flow to the specific code entities involved in processing messages.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Provider as "Provider (e.g., DeepseekProvider)"
    participant Conv as "OpenAICompliantMessageConverter"
    participant SDK as "Provider SDK (e.g., openai.OpenAI)"

    App->>Provider: chat_completions_create(model, messages)
    Note right of Provider: messages may be List[Message] or List[dict]
    
    Provider->>Conv: convert_request(messages)
    Conv-->>Provider: transformed_messages (List[dict])
    
    Provider->>SDK: chat.completions.create(messages=transformed_messages)
    SDK-->>Provider: raw_response (model_dump)
    
    Provider->>Conv: convert_response(raw_response)
    Note over Conv: Maps fields to ChatCompletionResponse
    Conv-->>Provider: standardized_response
    
    Provider-->>App: standardized_response
```

Sources: [aisuite/providers/deepseek_provider.py:38-49](), [aisuite/providers/message_converter.py:19-70](), [aisuite/providers/mistral_provider.py:59-73]()

## Summary of Provider Compatibility

The internal `transformer` attribute in each `Provider` class determines how messages are handled.

| Provider Class | Message Converter Used | Key Transformation Logic |
| :--- | :--- | :--- |
| `DeepseekProvider` | `OpenAICompliantMessageConverter` | Uses standard OpenAI formatting. [aisuite/providers/deepseek_provider.py:36-36]() |
| `MistralProvider` | `MistralMessageConverter` | Inherits from OpenAI converter, handles SDK object dumping. [aisuite/providers/mistral_provider.py:16-25]() |
| `CerebrasProvider` | `CerebrasMessageConverter` | Standard OpenAI formatting. [aisuite/providers/cerebras_provider.py:8-12]() |
| `BedrockProvider` | `BedrockMessageConverter` | Complex mapping of roles and tool blocks. [aisuite/providers/aws_provider.py:35-192]() |

Sources: [aisuite/providers/deepseek_provider.py:36-36](), [aisuite/providers/mistral_provider.py:16-25](), [aisuite/providers/aws_provider.py:35-192]()

---

# Page: Chat Completions

# Chat Completions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/nebius_provider.py](aisuite/providers/nebius_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [examples/client.ipynb](examples/client.ipynb)
- [examples/llm_reasoning.ipynb](examples/llm_reasoning.ipynb)
- [tests/providers/test_nebius_provider.py](tests/providers/test_nebius_provider.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the chat completions API in `aisuite`, which enables unified interaction with Large Language Models (LLMs) across multiple providers. Chat completions are the primary interface for sending messages to LLMs and receiving generated responses.

This page covers the core API structure, provider system, message handling, and common usage patterns. For specific topics:
- Basic usage examples: see [Basic Chat Usage](#4.1)
- Streaming responses: see [Streaming Responses](#4.2)
- Advanced parameters: see [Advanced Parameters](#4.3)
- Tool calling and function execution: see [Tool Calling](#6)
- Provider-specific details: see [Providers](#9)

---

## Chat Completions API Overview

The chat completions API provides a unified interface for interacting with LLMs across 13+ providers. The API design follows OpenAI's format, making it familiar and easy to adopt. The key abstraction is the `client.chat.completions.create()` method, which is implemented in the `Completions` class [aisuite/client.py:116-118]().

```python
import aisuite as ai
client = ai.Client()

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "Hello!"}],
    temperature=0.75
)
```

The system abstracts away provider-specific SDKs, authentication mechanisms, and parameter differences, allowing you to switch between providers by changing a single string parameter.

**Sources:** [aisuite/client.py:91-118](), [examples/client.ipynb:83-90]()

---

## Provider-Model Format

Models are specified using a `"provider:model"` string format that uniquely identifies both the provider and the specific model to use. The `Client` validates these keys using the `ProviderFactory` [aisuite/client.py:66-78]().

| Format | Example | Description |
|--------|---------|-------------|
| `provider:model` | `openai:gpt-4o` | Standard format for most providers [examples/client.ipynb:207-208]() |
| `provider:model` | `anthropic:claude-3-5-sonnet-20240620` | Provider with versioned model [examples/client.ipynb:100-101]() |
| `provider:deployment` | `azure:aisuite-mistral-large-2407` | Azure uses deployment names [examples/client.ipynb:124-133]() |
| `provider:namespace/model` | `huggingface:mistralai/Mistral-7B-Instruct-v0.3` | Namespaced models [examples/client.ipynb:148-149]() |

**Sources:** [aisuite/client.py:66-78](), [examples/client.ipynb:100-258]()

---

## Request Flow Architecture

The following diagram illustrates the path from a user's `create` call to the external provider API.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Client as "aisuite.client.Client"
    participant Factory as "aisuite.provider.ProviderFactory"
    participant Provider as "OpenaiProvider<br/>(aisuite.providers.openai_provider)"
    participant Converter as "OpenAICompliantMessageConverter"
    participant API as "Provider API<br/>(e.g., OpenAI SDK/REST)"
    
    User->>Client: "client.chat.completions.create(<br/>model='openai:gpt-4o',<br/>messages=[...])"
    
    Client->>Client: "Parse 'openai:gpt-4o'<br/>→ provider='openai'<br/>→ model='gpt-4o'"
    
    Client->>Factory: "create_provider('openai', config)"
    
    Factory->>Factory: "Import aisuite.providers.openai_provider"
    Factory->>Factory: "Instantiate OpenaiProvider"
    Factory-->>Client: "Return provider instance"
    
    Client->>Provider: "chat_completions_create(<br/>model='gpt-4o',<br/>messages=[...])"
    
    Provider->>Converter: "convert_request(messages)"
    Converter-->>Provider: "Normalized messages"
    
    Provider->>API: "client.chat.completions.create(...)"
    API-->>Provider: "Provider-specific response"
    
    Provider-->>Client: "Standardized response"
    
    Client-->>User: "Response object"
```

**Request Flow Diagram** - Shows the sequence of calls through the `aisuite` internals.

**Sources:** [aisuite/client.py:18-201](), [aisuite/provider.py:34-58](), [aisuite/providers/openai_provider.py:39-49]()

---

## Message Format

Messages follow a structure defined by the `Message` Pydantic model [aisuite/framework/message.py:26-34]().

### Standard Message Structure

```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is the capital of France?"},
    {"role": "assistant", "content": "The capital of France is Paris."},
]
```

### Supported Roles

The `role` field is restricted to specific literals [aisuite/framework/message.py:32]():

| Role | Purpose |
|------|---------|
| `system` | Sets behavior/context for the assistant |
| `user` | Messages from the end user |
| `assistant` | Previous responses from the model |
| `tool` | Results from tool/function calls |

**Sources:** [aisuite/framework/message.py:26-34](), [examples/client.ipynb:86-89]()

---

## Provider System Architecture

The architecture relies on dynamic discovery of provider classes within the `aisuite.providers` package.

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client<br/>(aisuite.client.Client)"]
        Completions["Completions<br/>(aisuite.client.Completions)"]
    end
    
    subgraph "Provider Discovery"
        Factory["ProviderFactory<br/>(aisuite.provider.ProviderFactory)"]
        FileSystem["providers/<br/>*_provider.py files"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenaiProvider<br/>(openai_provider.py)"]
        Nebius["NebiusProvider<br/>(nebius_provider.py)"]
        Others["...Other Providers"]
    end
    
    subgraph "Normalization"
        Converter["OpenAICompliantMessageConverter<br/>(message_converter.py)"]
    end
    
    subgraph "Base Classes"
        ProviderABC["Provider ABC<br/>(aisuite.provider.Provider)"]
    end
    
    Client --> Completions
    Completions --> Factory
    Factory --> FileSystem
    
    FileSystem --> OpenAI
    FileSystem --> Nebius
    FileSystem --> Others
    
    ProviderABC -.implements.-> OpenAI
    ProviderABC -.implements.-> Nebius
    
    OpenAI --> Converter
```

**Provider System Architecture** - Maps the relationships between the `Client`, `ProviderFactory`, and specific `Provider` implementations.

### Provider Loading Mechanism

The `ProviderFactory` uses a naming convention for automatic provider discovery [aisuite/provider.py:34-66]():

1. **Discovery**: Scans the `providers/` directory for files matching `*_provider.py` [aisuite/provider.py:64-65]().
2. **Class Naming**: Expects a class named `<Provider_key.capitalize()>Provider` [aisuite/provider.py:43]().
3. **Dynamic Import**: Loads the module via `importlib.import_module` [aisuite/provider.py:50]().

**Sources:** [aisuite/provider.py:34-66](), [aisuite/providers/openai_provider.py:14-15]()

---

## Common Parameters

The `chat.completions.create()` method accepts standard LLM parameters and passes them to the provider implementation via `**kwargs` [aisuite/providers/openai_provider.py:39-47]().

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Provider-qualified model identifier |
| `messages` | `list` | Conversation history |
| `temperature` | `float` | Randomness (e.g., `0.75`) |
| `stream` | `bool` | Enable streaming responses |
| `tools` | `list` | List of callables or MCP configs [aisuite/client.py:144-171]() |

**Sources:** [aisuite/client.py:144-171](), [aisuite/providers/openai_provider.py:39-47](), [examples/client.ipynb:179-196]()

---

## Response Structure

The system aims to return objects compatible with the OpenAI response format. For providers that do not conform, `aisuite` uses standardized models defined in `aisuite/framework/message.py`.

### Response Content

```python
response = client.chat.completions.create(
    model="openai:gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Hello"}]
)

# Accessing content
print(response.choices[0].message.content)
```

### Usage Information

The `CompletionUsage` model tracks token consumption [aisuite/framework/message.py:73-90]():
- `prompt_tokens`: Tokens in the input.
- `completion_tokens`: Tokens in the output.
- `total_tokens`: Sum of prompt and completion tokens.

**Sources:** [aisuite/framework/message.py:73-90](), [examples/client.ipynb:102-114]()

---

## Tool Calling Integration

The `Client` includes specialized logic for processing tools, including support for the Model Context Protocol (MCP) [aisuite/client.py:144-171]().

### Automatic Tool Execution

When `tools` are provided, the `Completions` class can handle an automatic execution loop if `max_turns` is specified (detailed in [Tool Calling](#6)). It processes MCP configuration dictionaries and converts them into callable tools [aisuite/client.py:184-194]().

**Sources:** [aisuite/client.py:144-194]()

---

## Error Handling

`aisuite` defines specific exception classes for different failure modes:
- `LLMError`: For general LLM/Chat completion failures [aisuite/provider.py:9-10]().
- `ASRError`: For audio transcription failures [aisuite/provider.py:16-17]().

Providers like `OpenaiProvider` wrap internal SDK exceptions in these standardized errors [aisuite/providers/openai_provider.py:50-51]().

**Sources:** [aisuite/provider.py:9-20](), [aisuite/providers/openai_provider.py:50-51]()

---

## Configuration

The `Client` can be initialized with `provider_configs` [aisuite/client.py:24-34](). This dictionary allows setting API keys and other provider-specific settings without relying solely on environment variables.

```python
client = ai.Client(provider_configs={
    "openai": {"api_key": "sk-..."},
    "azure": {"api_key": "...", "base_url": "..."}
})
```

**Sources:** [aisuite/client.py:24-52](), [examples/client.ipynb:128-131]()

---

# Page: Basic Chat Usage

# Basic Chat Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aisuite/providers/nebius_provider.py](aisuite/providers/nebius_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [examples/client.ipynb](examples/client.ipynb)
- [examples/llm_reasoning.ipynb](examples/llm_reasoning.ipynb)
- [tests/providers/test_nebius_provider.py](tests/providers/test_nebius_provider.py)

</details>



This page covers the fundamental usage of aisuite's chat completions API, including message structure, model specification, request creation, and response handling. For streaming responses, see [Streaming Responses](#4.2). For advanced parameters like `top_k`, `presence_penalty`, and provider-specific options, see [Advanced Parameters](#4.3). For tool calling functionality, see [Tool Calling Overview](#6.1).

## Overview

The chat completions API is accessed through the `Client` class's `chat.completions.create()` method, which provides a unified OpenAI-compatible interface for interacting with multiple LLM providers. The key abstraction is the `"provider:model"` format for model specification, which routes requests to the appropriate provider implementation.

Sources: [README.md:71-77](), [examples/client.ipynb:12-16]()

## Request Flow Architecture

```mermaid
graph TB
    UserCode["User Code"]
    Client["aisuite.Client"]
    ChatAPI["client.chat.completions"]
    CreateMethod["create()"]
    ProviderFactory["ProviderFactory"]
    Provider["Provider Instance<br/>(e.g., OpenaiProvider)"]
    LLMAPI["LLM API Endpoint"]
    
    UserCode -->|"create(model='openai:gpt-4o', messages=[...])"| ChatAPI
    ChatAPI --> CreateMethod
    CreateMethod -->|"Parse 'openai:gpt-4o'"| ProviderFactory
    ProviderFactory -->|"Load OpenaiProvider"| Provider
    Provider -->|"chat_completions_create()"| LLMAPI
    LLMAPI -->|"Response"| Provider
    Provider -->|"Normalized Response"| CreateMethod
    CreateMethod -->|"ChatCompletion object"| UserCode
    
    Note1["provider='openai'<br/>model='gpt-4o'"]
    CreateMethod -.-> Note1
```

**Request Flow**: The `create()` method parses the `"provider:model"` string to extract the provider name and model identifier, then uses `ProviderFactory` to dynamically load the appropriate provider implementation (e.g., `OpenaiProvider`, `AnthropicProvider`). The provider's `chat_completions_create()` method handles the API call and returns a normalized response.

Sources: [README.md:76-96](), [aisuite/providers/nebius_provider.py:26-31]()

## Client Initialization

The `Client` class is initialized without arguments if API keys are set as environment variables:

```python
import aisuite as ai
client = ai.Client()
```

Alternatively, provider configurations can be passed directly to the constructor:

```python
client = ai.Client({
    "openai": {"api_key": "your-key"},
    "anthropic": {"api_key": "your-key"}
})
```

Runtime configuration is also supported via the `configure()` method, which is particularly useful for providers like Azure that require specific base URLs:

```python
client.configure({
    "azure": {
        "api_key": os.environ["AZURE_API_KEY"],
        "base_url": "https://aisuite-mistral-large-2407.westus3.models.ai.azure.com/v1/"
    }
})
```

Sources: [docs/chat-completions-quickstart.md:24-28](), [examples/client.ipynb:128-131](), [examples/asr_example.ipynb:31-39]()

## Message Structure

```mermaid
graph LR
    subgraph "Message List"
        Msg1["Message 1"]
        Msg2["Message 2"]
        Msg3["Message 3"]
    end
    
    subgraph "Message Dict Structure"
        Role["'role': str"]
        Content["'content': str"]
    end
    
    subgraph "Valid Roles"
        System["'system'"]
        User["'user'"]
        Assistant["'assistant'"]
    end
    
    Msg1 --> Role
    Msg1 --> Content
    Role --> System
    Role --> User
    Role --> Assistant
```

**Message Format**: Messages follow the OpenAI format as a list of dictionaries. Each dictionary must contain:

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `role` | `str` | Message role: `"system"`, `"user"`, or `"assistant"` | Yes |
| `content` | `str` | Message content text | Yes |

**Example message list**:

```python
messages = [
    {"role": "system", "content": "Respond in Pirate English."},
    {"role": "user", "content": "Tell me a joke."}
]
```

Sources: [README.md:84-87](), [examples/client.ipynb:86-89]()

## Model Specification Format

The model is specified using the format `"<provider>:<model-name>"`. aisuite routes the call to the correct provider and maps the parameters accordingly.

| Component | Description | Examples |
|-----------|-------------|----------|
| `provider` | Provider identifier matching the filename pattern `{provider}_provider.py` in `aisuite/providers/` | `openai`, `anthropic`, `aws`, `google`, `mistral`, `groq`, `ollama` |
| `model-name` | Provider-specific model identifier | `gpt-4o`, `claude-3-5-sonnet-20240620`, `llama3.3` |

**Common Model Specifications**:

| Provider | Model String | Model Description |
|----------|--------------|-------------------|
| OpenAI | `"openai:gpt-4o"` | GPT-4 Optimized |
| Anthropic | `"anthropic:claude-3-5-sonnet-20240620"` | Claude 3.5 Sonnet |
| AWS Bedrock | `"aws:meta.llama3-1-8b-instruct-v1:0"` | Llama 3.1 8B on AWS |
| Google | `"google:gemini-1.5-flash"` | Gemini 1.5 Flash |
| Ollama | `"ollama:llama3.3"` | Local Llama 3.3 |
| Groq | `"groq:llama3-8b-8192"` | Llama 3 8B on Groq |

Sources: [README.md:76-82](), [docs/chat-completions-quickstart.md:32-38](), [docs/chat-completions-quickstart.md:60-64]()

## Making a Basic Request

The `chat.completions.create()` method is the primary interface for chat completions:

```python
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is the capital of France?"}
    ]
)
```

**Method Signature** (conceptual):
```python
client.chat.completions.create(
    model: str,              # "provider:model" format
    messages: List[Dict],    # List of message dictionaries
    **kwargs                 # Additional parameters like temperature
) -> ChatCompletion
```

Sources: [README.md:89-94](), [docs/chat-completions-quickstart.md:46-50]()

## Response Structure

```mermaid
graph TB
    Response["ChatCompletion"]
    Choices["choices: List"]
    Choice0["choices[0]"]
    Message["message"]
    Content["content: str"]
    Role["role: str"]
    
    Response --> Choices
    Choices --> Choice0
    Choice0 --> Message
    Message --> Content
    Message --> Role
    
    Usage["usage"]
    Model["model: str"]
    
    Response --> Usage
    Response --> Model
    
    Content -->|"Access via"| ContentAccess["response.choices[0].message.content"]
```

**Response Object Structure**:

The response follows OpenAI's structure. When using the Agents API or `max_turns`, additional fields like `intermediate_messages` may be available.

| Path | Type | Description |
|------|------|-------------|
| `response.choices` | `List` | List of completion choices (usually length 1) |
| `response.choices[0].message` | `Object` | Message object with role and content |
| `response.choices[0].message.content` | `str` | The actual text response |
| `response.choices[0].intermediate_messages` | `List` | (Optional) History of tool calls and results |

**Extracting Response Text**:

```python
# Standard way to access response text
print(response.choices[0].message.content)
```

Sources: [README.md:95](), [docs/chat-completions-quickstart.md:51](), [docs/agents-quickstart.md:37]()

## Basic Parameters

The `create()` method accepts several common parameters that work provider-agnostically:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temperature` | `float` | Provider-specific | Controls randomness (0.0 = deterministic, 2.0 = very random) |
| `max_tokens` | `int` | Provider-specific | Maximum tokens in the response |
| `max_turns` | `int` | `None` | Enables automatic tool-calling execution loop |

**Example with temperature**:

```python
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=messages,
    temperature=0.75
)
```

Sources: [README.md:73-74](), [README.md:93](), [docs/agents-quickstart.md:32]()

## Multi-Provider Example

A key feature of aisuite is the ability to compare responses across providers by simply changing the model string:

```python
import aisuite as ai
client = ai.Client()

models = ["openai:gpt-4o", "anthropic:claude-3-5-sonnet-20240620"]
messages = [
    {"role": "system", "content": "Respond in Pirate English."},
    {"role": "user", "content": "Tell me a joke."},
]

for model in models:
    response = client.chat.completions.create(
        model=model,
        messages=messages,
    )
    print(f"{model}: {response.choices[0].message.content}")
```

Sources: [README.md:82-96](), [examples/llm_reasoning.ipynb:79-99]()

## Error Handling

Providers are expected to raise clear errors when configuration is missing. For example, the `NebiusProvider` checks for the API key during initialization.

```python
# aisuite/providers/nebius_provider.py
if not config["api_key"]:
    raise ValueError(
        "Nebius AI Studio API key is missing. Please provide it in the config or set the NEBIUS_API_KEY environment variable."
    )
```

Common error scenarios:
- **ValueError**: Missing API keys or invalid provider configuration.
- **Provider Errors**: API errors returned by the underlying LLM provider SDK.

Sources: [aisuite/providers/nebius_provider.py:17-20](), [tests/providers/test_nebius_provider.py:33-45]()

## Summary

The basic chat completion workflow consists of:

1. **Initialize** the `Client` (optionally passing config).
2. **Construct** a list of messages with `role` and `content`.
3. **Specify** the model using `"provider:model"` format.
4. **Call** `client.chat.completions.create()`.
5. **Extract** the response text from `response.choices[0].message.content`.

Sources: [README.md:79-96](), [docs/chat-completions-quickstart.md:34-52]()

---

# Page: Streaming Responses

# Streaming Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite-js/package.json](aisuite-js/package.json)
- [aisuite-js/src/client.ts](aisuite-js/src/client.ts)
- [aisuite-js/src/index.ts](aisuite-js/src/index.ts)
- [aisuite-js/src/providers/index.ts](aisuite-js/src/providers/index.ts)
- [aisuite-js/src/types/providers.ts](aisuite-js/src/types/providers.ts)
- [aisuite-js/tests/client.test.ts](aisuite-js/tests/client.test.ts)
- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)

</details>



## Purpose and Scope

This page describes how to enable and process streaming responses for chat completions in `aisuite`. Streaming allows you to receive partial responses from language models incrementally as they are generated, rather than waiting for the complete response.

For audio transcription streaming, see [Streaming Transcription](#5.3). For basic non-streaming chat usage, see [Basic Chat Usage](#4.1).

---

## Overview

Streaming responses enable real-time user experiences by delivering text tokens as the language model generates them. Instead of waiting for the complete response, your application receives progressive updates through an iterator that yields response chunks.

**Key benefits:**
- Lower perceived latency for end users.
- Ability to display partial responses immediately.
- Support for long-form content generation with real-time feedback.
- Compatible with the standard OpenAI streaming API format.

**Sources:** [aisuite/client.py:293-356](), [aisuite-js/src/client.ts:81-85]()

---

## Streaming Architecture

The following diagram shows how streaming requests flow through the `aisuite` system:

### Request Flow Diagram
```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Client as "Client.chat.completions"
    participant Provider as "Provider Implementation"
    participant API as "External LLM API"
    
    App->>Client: create(model="openai:gpt-4",<br/>messages=[...],<br/>stream=True)
    
    Note over Client: Parse "openai:gpt-4"<br/>Extract provider & model
    
    Client->>Client: Initialize provider if needed<br/>[aisuite/client.py:60-64]
    
    Client->>Provider: chat_completions_create(<br/>model="gpt-4",<br/>messages=[...],<br/>stream=True)
    
    Provider->>API: HTTP POST with streaming enabled
    
    loop Stream Chunks
        API-->>Provider: Chunk with delta content
        Provider-->>Client: Pass through chunk
        Client-->>App: Yield chunk to iterator
        App->>App: Process and display partial text
    end
    
    API-->>Provider: Stream end signal
    Provider-->>Client: Close stream
    Client-->>App: Iterator exhausted
```

**Sources:** [aisuite/client.py:293-356](), [aisuite/providers/openai_provider.py:39-51](), [aisuite/client.py:60-64]()

---

## Enabling Streaming

To enable streaming, pass `stream=True` as a parameter to the `create()` method. In the Python client, this is handled via `**kwargs` passed to the provider's completion method.

### Python Example
```python
import aisuite as ai

client = ai.Client()

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[
        {"role": "user", "content": "Write a short story about a robot."}
    ],
    stream=True  # Enable streaming
)
```

### TypeScript Example
In the TypeScript client, the `chat.completions.create` method detects the `stream` property in the `ChatCompletionRequest` and routes the call to `streamChatCompletion`.

```typescript
import { Client } from 'aisuite';

const client = new Client({
  openai: { apiKey: process.env.OPENAI_API_KEY }
});

const stream = await client.chat.completions.create({
  model: "openai:gpt-4",
  messages: [{ role: "user", content: "Write a haiku." }],
  stream: true
});

for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.delta?.content || "");
}
```

**Sources:** [aisuite/client.py:354-356](), [aisuite/providers/openai_provider.py:39-51](), [aisuite-js/src/client.ts:81-85]()

---

## Response Format

When `stream=True` is specified, the response is an **iterator** (Python `Generator` or TypeScript `AsyncIterable`) that yields response chunks. Each chunk represents a partial response from the model.

### Data Model Mapping
The following diagram maps the logical response components to the code entities defined in the framework.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Token["Partial Text Token"]
        Reason["Finish Reason"]
        Call["Tool Call Fragment"]
    end

    subgraph "Code Entity Space (aisuite/framework/message.py)"
        MessageObj["Message Class"]
        ToolCallObj["ChatCompletionMessageToolCall"]
        UsageObj["CompletionUsage"]
    end

    Token -->|contained in| MessageObj
    Reason -->|finish_reason property| MessageObj
    Call -->|incremental| ToolCallObj
    MessageObj -->|links to| ToolCallObj
```

### Chunk Structure
Each chunk typically follows the OpenAI streaming response format, even when using other providers, as `aisuite` aims for a unified interface.

| Field | Type | Description |
|-------|------|-------------|
| `choices` | `list` | Array containing delta information. |
| `choices[0].delta` | `Message` | Incremental content object. |
| `choices[0].finish_reason` | `str` | Reason for completion (e.g., "stop", "length"). |

**Sources:** [aisuite/framework/message.py:26-34](), [aisuite/framework/message.py:18-24]()

---

## Processing Stream Chunks

### Basic Iteration Example (Python)

```python
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "Explain quantum computing."}],
    stream=True
)

# Iterate over chunks
for chunk in response:
    # Extract delta content
    if chunk.choices[0].delta.content is not None:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

### Checking Stream Completion
The final chunk in the stream contains the `finish_reason` field.

```python
for chunk in response:
    choice = chunk.choices[0]
    
    # Process delta content
    if choice.delta.content:
        print(choice.delta.content, end="")
    
    # Check if stream is complete
    if choice.finish_reason:
        print(f"\n\nStream ended: {choice.finish_reason}")
```

**Sources:** [aisuite/client.py:354-356](), [aisuite/framework/message.py:26-34]()

---

## Provider Compatibility

Most providers in `aisuite` support streaming by passing the `stream` parameter to their respective underlying SDKs.

| Provider | Streaming Support | Implementation Detail |
|----------|------------------|-----------------------|
| OpenAI | ✅ Yes | Native via `openai.OpenAI` [aisuite/providers/openai_provider.py:44-48]() |
| Anthropic | ✅ Yes | Supported in Python and JS [aisuite-js/src/client.ts:36-39]() |
| Mistral | ✅ Yes | Supported via `MistralProvider` [aisuite-js/src/client.ts:42-44]() |
| Groq | ✅ Yes | Supported via `GroqProvider` [aisuite-js/src/client.ts:46-48]() |
| AWS Bedrock | ✅ Yes | Supported via Bedrock runtime. |
| Google Vertex | ✅ Yes | Supported via Vertex AI SDK. |

**Sources:** [aisuite/providers/openai_provider.py:39-51](), [aisuite-js/src/client.ts:28-56]()

---

## Streaming with Tool Calls

When using streaming with tool calling enabled, the stream includes tool call information incrementally. The `ChatCompletionMessageToolCall` class is used to represent these fragments.

```python
# aisuite/framework/message.py:18-24
class ChatCompletionMessageToolCall(BaseModel):
    id: str
    function: Function
    type: Literal["function"]
```

**Important:** When streaming with `max_turns` for automatic tool execution, streaming is handled differently. The `_tool_runner` method [aisuite/client.py:211-291]() performs synchronous tool execution and does not stream intermediate tool execution steps. Only the final response supports streaming if the underlying model supports it.

**Sources:** [aisuite/client.py:211-291](), [aisuite/framework/message.py:18-24]()

---

## Error Handling

Errors during streaming can occur at the connection level or mid-stream.

### Python Error Handling
The `LLMError` exception is the standard way providers report issues.

```python
from aisuite.provider import LLMError

try:
    response = client.chat.completions.create(
        model="openai:gpt-4",
        messages=[{"role": "user", "content": "Hello"}],
        stream=True
    )
    for chunk in response:
        print(chunk.choices[0].delta.content, end="")
except LLMError as e:
    print(f"Provider error: {e}")
except Exception as e:
    print(f"General error: {e}")
```

**Sources:** [aisuite/provider.py:9-14](), [aisuite/providers/openai_provider.py:50-51]()

---

## Best Practices

1. **Buffer Management:** When displaying content in a UI, consider buffering small chunks to avoid "flickering" if the tokens arrive too rapidly or sporadically.
2. **Explicit Termination:** Always check for `finish_reason` to ensure the model completed the response as expected (e.g., didn't hit a length limit).
3. **Async Support:** In TypeScript/JavaScript, use `for await...of` loops to process the `AsyncIterable<ChatCompletionChunk>` returned by the client [aisuite-js/src/client.ts:64]().

**Sources:** [aisuite-js/src/client.ts:60-92](), [aisuite/framework/message.py:32-34]()

---

# Page: Advanced Parameters

# Advanced Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_pytest.yml](.github/workflows/run_pytest.yml)
- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/asr_params.py](aisuite/framework/asr_params.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/inception_provider.py](aisuite/providers/inception_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [tests/client/test_prerelease.py](tests/client/test_prerelease.py)
- [tests/providers/test_huggingface_provider.py](tests/providers/test_huggingface_provider.py)
- [tests/providers/test_inception_provider.py](tests/providers/test_inception_provider.py)
- [tests/test-data/test_audio.mp3](tests/test-data/test_audio.mp3)

</details>



## Purpose and Scope

This page documents the advanced parameters available when making chat completion requests through `aisuite.Client.chat.completions.create()`. These parameters control model behavior such as randomness, token selection, and response length.

Advanced parameters primarily control:
- **Response randomness and creativity** (`temperature`, `top_p`, `top_k`)
- **Response length** (`max_tokens`)
- **Token repetition penalties** (`presence_penalty`, `frequency_penalty`)
- **Provider-specific features** (passed through via `**kwargs`)

For ASR-specific parameters (e.g., `punctuate`, `diarize`), see [Audio Transcription](5.1).

---

## Common Advanced Parameters

The following parameters are widely supported across LLM providers, following the OpenAI API standard:

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `temperature` | float | 0.0 - 2.0 | Controls randomness. Lower values make output more focused and deterministic. |
| `top_p` | float | 0.0 - 1.0 | Nucleus sampling threshold. Only tokens with cumulative probability up to this value are considered. |
| `top_k` | int | > 0 | Limits sampling to the K most probable tokens. |
| `max_tokens` | int | > 0 | Maximum number of tokens to generate in the response. |
| `presence_penalty` | float | -2.0 - 2.0 | Penalizes tokens that have already appeared in the text. |
| `frequency_penalty` | float | -2.0 - 2.0 | Penalizes tokens based on their frequency in the text so far. |

**Sources:** [aisuite/providers/openai_provider.py:39-49](), [aisuite/providers/inception_provider.py:23-32]()

---

## Parameter Flow and Implementation

In `aisuite`, the `Client` acts as a pass-through for parameters. When `chat.completions.create` is called, all extra keyword arguments are collected and forwarded to the specific provider implementation.

### Natural Language Space to Code Entity Space

The following diagram maps how user-provided parameters flow from the high-level `Client` call into the provider-specific logic.

**Chat Parameter Data Flow**
```mermaid
graph TD
    UserCall["User: client.chat.completions.create(model='openai:gpt-4', temperature=0.7)"]
    CompletionsClass["Completions.create()<br/>[aisuite/client.py]"]
    ProviderFactory["ProviderFactory.create_provider()<br/>[aisuite/provider.py]"]
    OpenAIProv["OpenaiProvider.chat_completions_create()<br/>[aisuite/providers/openai_provider.py]"]
    SDKCall["openai.resources.chat.Completions.create()"]

    UserCall --> CompletionsClass
    CompletionsClass --> ProviderFactory
    CompletionsClass -- "**kwargs (temperature=0.7)" --> OpenAIProv
    OpenAIProv -- "**kwargs" --> SDKCall
```
**Sources:** [aisuite/client.py:116-142](), [aisuite/provider.py:34-58](), [aisuite/providers/openai_provider.py:39-49]()

### Provider Implementation Details

All providers implement the `Provider` abstract base class [aisuite/provider.py:23-31](). The implementation of `chat_completions_create` typically looks like this:

```python
# Example from aisuite/providers/openai_provider.py
def chat_completions_create(self, model, messages, **kwargs):
    try:
        transformed_messages = self.transformer.convert_request(messages)
        response = self.client.chat.completions.create(
            model=model,
            messages=transformed_messages,
            **kwargs,  # Forwarding all advanced parameters
        )
        return response
    except Exception as e:
        raise LLMError(f"An error occurred: {e}")
```
**Sources:** [aisuite/providers/openai_provider.py:39-51](), [aisuite/providers/inception_provider.py:23-34]()

---

## Parameter Validation (ASR Focus)

While Chat parameters are currently passed through directly to the underlying SDKs, the ASR (Audio Speech Recognition) system implements a more structured validation layer via the `ParamValidator` class.

### Validation Architecture

The `Client` can be initialized with an `extra_param_mode` (`strict`, `warn`, or `permissive`) which dictates how unknown parameters are handled [aisuite/client.py:24-50]().

**ASR Parameter Validation Mapping**
```mermaid
graph TD
    InputParams["Input Params<br/>(e.g. language='en')"]
    ParamValidator["ParamValidator.validate_and_map()<br/>[aisuite/framework/asr_params.py]"]
    CommonParams["COMMON_PARAMS Registry"]
    ProviderParams["PROVIDER_PARAMS Registry"]
    MappedParams["Mapped Provider Params<br/>(e.g. language_code='en-US' for Google)"]

    InputParams --> ParamValidator
    ParamValidator --> CommonParams
    ParamValidator --> ProviderParams
    ParamValidator --> MappedParams
```
**Sources:** [aisuite/framework/asr_params.py:158-203](), [aisuite/client.py:53-54]()

### Parameter Mapping Examples (ASR)
The `COMMON_PARAMS` registry [aisuite/framework/asr_params.py:19-38]() allows users to use OpenAI-style keys which are automatically translated for other providers:

- **`language`**: Becomes `language_code` for Google [aisuite/framework/asr_params.py:23]().
- **`prompt`**: Becomes `keywords` for Deepgram or `speech_contexts` for Google [aisuite/framework/asr_params.py:26-31]().

---

## Provider-Specific Support

### OpenAI & Inception
Both use the `openai` Python library. Advanced parameters like `temperature`, `max_tokens`, and `top_p` are passed directly to the `client.chat.completions.create` method [aisuite/providers/openai_provider.py:44-48](), [aisuite/providers/inception_provider.py:27-31]().

### Hugging Face (ASR)
The Hugging Face provider supports specific generation parameters for transcription:
- `top_k`
- `top_p`
- `temperature`
- `do_sample`

**Sources:** [aisuite/framework/asr_params.py:115-128]()

### Google Vertex AI (ASR)
Supports deep configuration including:
- `enable_speaker_diarization`
- `diarization_speaker_count`
- `speech_contexts` (for boosting specific phrases)

**Sources:** [aisuite/framework/asr_params.py:87-114]()

---

## Usage Examples

### Combining Temperature and Max Tokens
```python
import aisuite as ai
client = ai.Client()

# Higher temperature for creative output, limited by max_tokens
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "Write a short story about a robot."}],
    temperature=0.9,
    max_tokens=150
)
```

### Provider-Specific Pass-through
If a provider supports a unique parameter (e.g., `candidate_count` for Google), simply include it in the `create` call:
```python
response = client.chat.completions.create(
    model="google:gemini-1.5-pro",
    messages=messages,
    candidate_count=3
)
```
**Sources:** [aisuite/providers/openai_provider.py:47](), [aisuite/providers/inception_provider.py:30]()

---

# Page: Audio Transcription

# Audio Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



Audio transcription in aisuite provides Automatic Speech Recognition (ASR) capabilities through a unified interface that abstracts multiple provider implementations. This system allows applications to transcribe audio files to text using OpenAI Whisper, Deepgram, Google Speech, or Hugging Face models without changing code when switching providers.

This document covers the overall audio transcription architecture and capabilities. For detailed information on specific aspects:
- **Transcription Overview**: Introduce audio transcription capabilities, supported providers, and API surface. See [Transcription Overview](#5.1)
- **Batch Transcription**: Explain synchronous audio transcription with file uploads and parameter options. See [Batch Transcription](#5.2)
- **Streaming Transcription**: Document real-time streaming transcription with audio chunking and interim results. See [Streaming Transcription](#5.3)
- **Provider-Specific Features**: Detail ASR parameter mapping, provider-specific options (punctuate, diarize), and TranscriptionResult structure. See [Provider-Specific Features](#5.4)

For chat completion functionality, see [Chat Completions](#4). For general provider architecture, see [Provider System](#3.2).

---

## Architecture Overview

The audio transcription system follows the same provider abstraction pattern as chat completions, using a hierarchical class structure where the `Client` exposes an `audio.transcriptions` API that routes requests to provider-specific implementations.

**Diagram: Audio Transcription Class Hierarchy**

```mermaid
graph TB
    Client["Client<br/>(aisuite/client.py)"]
    Audio["Audio<br/>Abstract Base Class<br/>(aisuite/provider.py)"]
    Transcription["Audio.Transcription<br/>Abstract Base Class"]
    
    subgraph "Provider Implementations"
        DeepgramAudio["DeepgramAudio<br/>(aisuite/providers/deepgram_provider.py)"]
        OpenAIAudio["OpenaiAudio<br/>(aisuite/providers/openai_provider.py)"]
        GoogleAudio["GoogleAudio<br/>(aisuite/providers/google_provider.py)"]
    end
    
    subgraph "Provider Transcription Classes"
        DGTrans["DeepgramAudio.Transcriptions<br/>create()<br/>create_stream_output()"]
        OAITrans["OpenaiAudio.Transcriptions<br/>create()<br/>create_stream_output()"]
        GoogleTrans["GoogleAudio.Transcriptions<br/>create()"]
    end
    
    TranscriptionResult["TranscriptionResult<br/>(aisuite/framework/message.py)<br/>text, language, confidence<br/>segments, words, channels"]
    StreamChunk["StreamingTranscriptionChunk<br/>text, is_final, confidence"]
    
    Client --> Audio
    Audio --> Transcription
    
    Transcription --> DGTrans
    Transcription --> OAITrans
    Transcription --> GoogleTrans
    
    DeepgramAudio --> DGTrans
    OpenAIAudio --> OAITrans
    GoogleAudio --> GoogleTrans
    
    DGTrans --> TranscriptionResult
    OAITrans --> TranscriptionResult
    GoogleTrans --> TranscriptionResult
    
    DGTrans -.streaming.-> StreamChunk
    OAITrans -.streaming.-> StreamChunk
```

Sources: [aisuite/providers/deepgram_provider.py:55-63](), [aisuite/providers/openai_provider.py:48-50](), [aisuite/framework/message.py:9-24]()

---

## Supported Providers

The audio transcription system currently supports multiple provider families, each with different model options and capabilities. Providers are identified using the `provider:model` string format.

| Provider | Model Example | Batch Support | Streaming Support | Key Features |
|----------|--------------|---------------|-------------------|--------------|
| **OpenAI** | `openai:whisper-1` | ✓ [tests/providers/test_openai_provider.py:66-68]() | ✓ [aisuite/providers/openai_provider.py:127-130]() | Industry-standard Whisper, word timestamps |
| **Deepgram** | `deepgram:nova-2` | ✓ [aisuite/providers/deepgram_provider.py:68-73]() | ✓ [aisuite/providers/deepgram_provider.py:111-117]() | Real-time streaming, punctuation, diarization |
| **Google** | `google:latest_long` | ✓ [aisuite/providers/google_provider.py:18-26]() | ✗ | Multi-language support, BCP-47 codes |

Sources: [pyproject.toml:12-17](), [aisuite/framework/parameter_mapper.py:15-72]()

---

## API Surface

The audio transcription API is accessed through the `Client` instance via the `audio.transcriptions` namespace, following OpenAI's API design pattern.

**Diagram: API Call Flow**

```mermaid
graph LR
    UserCode["User Code"]
    Client["client.audio.transcriptions<br/>.create()"]
    ProviderFactory["ProviderFactory<br/>create_provider()"]
    Provider["Provider Instance<br/>(e.g., DeepgramProvider)"]
    ProviderAudio["provider.audio<br/>.transcriptions"]
    TranscriptionImpl["Transcriptions<br/>.create()"]
    SDK["Provider SDK<br/>(e.g., DeepgramClient)"]
    
    UserCode -->|"model='deepgram:nova-2'<br/>file=audio_file"| Client
    Client -->|"Parse 'deepgram:nova-2'"| ProviderFactory
    ProviderFactory -->|"Load deepgram_provider.py"| Provider
    Provider -->|"Access .audio attribute"| ProviderAudio
    ProviderAudio -->|"Call .transcriptions.create()"| TranscriptionImpl
    TranscriptionImpl -->|"Map parameters<br/>Execute request"| SDK
    SDK -->|"TranscriptionResult"| UserCode
```

Sources: [aisuite/providers/deepgram_provider.py:44-46](), [tests/client/test_client.py:73-88]()

---

## Transcription Result Structure

All providers return a standardized `TranscriptionResult` object defined in the framework, ensuring portability across different ASR backends.

**Diagram: TranscriptionResult Data Model**

```mermaid
graph TB
    TranscriptionResult["TranscriptionResult<br/>(aisuite/framework/message.py)"]
    
    subgraph "Core Fields"
        text["text: str<br/>Full transcription"]
        language["language: str | None<br/>Detected/specified language"]
        confidence["confidence: float | None<br/>Overall confidence score"]
    end
    
    subgraph "Detailed Components"
        segments["segments: List[Segment] | None<br/>Time-segmented chunks"]
        words["words: List[Word] | None<br/>Word-level timestamps"]
    end
    
    subgraph "Provider-Specific Data"
        channels["channels: List[Channel] | None<br/>Alternative channels"]
        metadata["metadata: dict | None<br/>Raw provider metadata"]
    end
    
    TranscriptionResult --> text
    TranscriptionResult --> language
    TranscriptionResult --> confidence
    TranscriptionResult --> segments
    TranscriptionResult --> words
    TranscriptionResult --> channels
    TranscriptionResult --> metadata
```

Sources: [aisuite/framework/message.py:9-24](), [aisuite/providers/deepgram_provider.py:336-423]()

---

## Parameter Mapping

The `ParameterMapper` class handles the conversion of unified `TranscriptionOptions` into provider-specific API parameters. This allows users to use consistent names like `enable_automatic_punctuation` which map to `punctuate` for Deepgram or `enable_automatic_punctuation` for Google.

| Unified Parameter | OpenAI Mapping | Deepgram Mapping | Google Mapping |
|-----------|--------|----------|--------|
| `language` | `language` | `language` | `language_code` |
| `enable_automatic_punctuation` | N/A | `punctuate` | `enable_automatic_punctuation` |
| `include_word_timestamps` | `timestamp_granularities` | `utterances` | `enable_word_time_offsets` |
| `enable_speaker_diarization` | N/A | `diarize` | `enable_speaker_diarization` |

Sources: [aisuite/framework/parameter_mapper.py:12-72]()

---

## Streaming Transcription

Streaming is primarily supported by the Deepgram provider using the `create_stream_output()` method. This implementation handles audio chunking, WebSocket connection management, and yielding `StreamingTranscriptionChunk` objects.

**Diagram: Streaming Transcription Flow**

```mermaid
sequenceDiagram
    participant User
    participant Transcriptions["DeepgramAudio.Transcriptions<br/>.create_stream_output()"]
    participant Loader["_load_and_prepare_audio()"]
    participant WS["Deepgram WebSocket<br/>Connection"]
    
    User->>Transcriptions: create_stream_output(model, file)
    Transcriptions->>Loader: Load and resample audio
    Loader-->>Transcriptions: 16kHz Mono PCM16 data
    
    Transcriptions->>WS: Open Connection
    loop For each 3-minute chunk
        Transcriptions->>WS: Send audio samples
        WS-->>User: yield StreamingTranscriptionChunk
    end
    Transcriptions->>WS: Close Connection
```

Sources: [aisuite/providers/deepgram_provider.py:111-243](), [aisuite/providers/deepgram_provider.py:261-318]()

---

## Error Handling

Audio transcription uses the `ASRError` exception for all provider-related failures, such as API errors, network issues, or unsupported audio formats.

```python
from aisuite.provider import ASRError

try:
    result = client.audio.transcriptions.create(
        model="openai:whisper-1", 
        file="audio.mp3"
    )
except ASRError as e:
    print(f"Transcription failed: {e}")
```

Sources: [aisuite/provider.py:9-10](), [aisuite/providers/openai_provider.py:156-159](), [aisuite/providers/deepgram_provider.py:108-109]()

---

## Summary

The audio transcription system in aisuite provides:

1.  **Unified API**: Single interface for OpenAI, Deepgram, and Google ASR backends.
2.  **Standardized Results**: All providers return `TranscriptionResult` with consistent field names.
3.  **Intelligent Mapping**: `ParameterMapper` handles provider-specific parameter names.
4.  **Streaming Capabilities**: Support for real-time transcription with interim results.
5.  **Audio Preprocessing**: Automatic resampling and mono conversion for streaming providers.

For detailed guides on each topic, refer to the child pages:
- [Transcription Overview](#5.1)
- [Batch Transcription](#5.2)
- [Streaming Transcription](#5.3)
- [Provider-Specific Features](#5.4)

---

# Page: Transcription Overview

# Transcription Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



## Purpose and Scope

This page introduces the audio transcription capabilities in aisuite, which provides Automatic Speech Recognition (ASR) functionality through a unified interface. aisuite supports multiple ASR providers (OpenAI Whisper, Deepgram, Google Speech-to-Text) through a consistent API modeled after the OpenAI Whisper format.

For detailed information about specific aspects of transcription:
- Batch (synchronous) transcription: see **5.2 Batch Transcription**
- Streaming (real-time) transcription: see **5.3 Streaming Transcription**
- Provider-specific parameters and features: see **5.4 Provider-Specific Features**

Sources: [aisuite/client.py:359-503](), [aisuite/provider.py:9-10]()

## Supported Providers

aisuite currently supports three ASR providers with the following capabilities:

| Provider | Model Identifier | Batch Transcription | Streaming Transcription | Special Features |
|----------|-----------------|---------------------|------------------------|------------------|
| **OpenAI Whisper** | `openai:whisper-1` | ✓ | ✓ | Segments, word timestamps, translation |
| **Deepgram** | `deepgram:nova-2` | ✓ | ✓ | Punctuation, diarization, smart formatting |
| **Google Speech** | `google:chirp` | ✓ | ✓ | Multi-channel, speaker diarization |

Each provider is accessed using the same `"provider:model"` format used throughout aisuite. Note that some providers (like Deepgram) only support audio transcription and will raise `NotImplementedError` for chat completions [aisuite/providers/deepgram_provider.py:47-51]().

Sources: [aisuite/client.py:438-443](), [aisuite/providers/deepgram_provider.py:20-51](), [aisuite/providers/openai_provider.py:8-10](), [aisuite/providers/google_provider.py:1-26]()

## API Structure

The audio transcription API is accessed through a hierarchical structure from the `Client` class:

Title: Audio Transcription API Hierarchy
```mermaid
graph TB
    Client["Client<br/>(aisuite/client.py:21)"]
    Audio["Audio<br/>(aisuite/client.py:359)"]
    Transcriptions["Transcriptions<br/>(aisuite/client.py:372)"]
    create["create()<br/>(aisuite/client.py:378)"]
    
    Client -->|"audio property<br/>(line 96)"| Audio
    Audio -->|"transcriptions property<br/>(line 367)"| Transcriptions
    Transcriptions -->|"synchronous/streaming"| create
    
    create --> OpenAIProvider["OpenaiProvider<br/>(aisuite/providers/openai_provider.py)"]
    create --> DeepgramProvider["DeepgramProvider<br/>(aisuite/providers/deepgram_provider.py)"]
    create --> GoogleProvider["GoogleProvider<br/>(aisuite/providers/google_provider.py)"]
```

The API is accessed via:
```python
client = ai.Client()
result = client.audio.transcriptions.create(...)
```

Sources: [aisuite/client.py:95-100](), [aisuite/client.py:359-370](), [aisuite/client.py:372-503]()

## Request Flow Architecture

The following diagram illustrates how a transcription request flows through the aisuite system:

Title: Transcription Request Flow from User to Provider
```mermaid
sequenceDiagram
    participant User
    participant Client["Client<br/>(aisuite/client.py)"]
    participant Transcriptions["Transcriptions<br/>(aisuite/client.py:372)"]
    participant ParameterMapper["ParameterMapper<br/>(aisuite/framework/parameter_mapper.py)"]
    participant ProviderFactory["ProviderFactory<br/>(aisuite/provider.py)"]
    participant Provider["Provider.audio.transcriptions<br/>(e.g. deepgram_provider.py)"]
    participant ASR_API["External ASR API"]
    
    User->>Client: audio.transcriptions.create(<br/>model="openai:whisper-1",<br/>file="audio.mp3")
    
    Client->>Transcriptions: create(model, file, **kwargs)
    
    Transcriptions->>Transcriptions: Split model string<br/>→ provider="openai", model="whisper-1"
    
    Note over Transcriptions: Parameter mapping is handled<br/>internally or via provider logic
    
    Transcriptions->>ProviderFactory: create_provider(<br/>provider_key, config)
    ProviderFactory-->>Transcriptions: provider instance
    
    Transcriptions->>Provider: audio.transcriptions.create(<br/>model_name, file, **kwargs)
    
    Provider->>ASR_API: Provider-specific API call
    ASR_API-->>Provider: Raw API response
    
    Provider->>Provider: Parse to TranscriptionResult
    
    Provider-->>Transcriptions: TranscriptionResult
    Transcriptions-->>User: TranscriptionResult
```

Sources: [aisuite/client.py:378-503](), [aisuite/framework/parameter_mapper.py:12-14](), [aisuite/providers/deepgram_provider.py:68-109]()

## Response Format Classes

aisuite uses a unified response format defined in the framework layer to ensure consistency across providers.

Title: Transcription Response Entity Space
```mermaid
classDiagram
    class TranscriptionResult {
        +str text
        +str language
        +float confidence
        +str task
        +float duration
        +List~Segment~ segments
        +List~Word~ words
        +List~Channel~ channels
        +List~Alternative~ alternatives
        +dict metadata
    }
    
    class StreamingTranscriptionChunk {
        +str text
        +bool is_final
        +float confidence
        +float start_time
        +float end_time
        +int speaker_id
        +List~Word~ words
    }
    
    class Word {
        +str word
        +float start
        +float end
        +float confidence
        +int speaker
    }
    
    class Segment {
        +int id
        +float start
        +float end
        +str text
        +List~Word~ words
    }
    
    class Alternative {
        +str transcript
        +float confidence
        +List~Word~ words
    }
    
    TranscriptionResult --> Segment : contains
    TranscriptionResult --> Word : contains
    TranscriptionResult --> Alternative : contains
    Segment --> Word : contains
    Alternative --> Word : contains
```

### Core Response Types

*   **`TranscriptionResult`** [aisuite/framework/message.py:140-172](): Used for batch (synchronous) transcription responses. It includes fields for text, language, confidence, and granular timing data like segments and words.
*   **`StreamingTranscriptionChunk`** [aisuite/framework/message.py:174-188](): Used for streaming (real-time) responses. Includes an `is_final` flag to distinguish interim results from finalized text.
*   **`Word`** [aisuite/framework/message.py:101-110](): Represents a single transcribed word with start/end times and optional speaker identification.
*   **`Segment`** [aisuite/framework/message.py:112-123](): Represents a larger chunk of audio (a sentence or phrase) containing multiple words.

Sources: [aisuite/framework/message.py:101-188]()

## Provider Initialization and Routing

Providers are initialized lazily when first called. The `Client` manages a registry of provider instances to avoid redundant setup.

Title: Provider Initialization and Mode Routing
```mermaid
graph TB
    create_call["transcriptions.create()<br/>(aisuite/client.py:378)"]
    validate["Split model format<br/>(aisuite/client.py:429)"]
    check_provider["Check if provider initialized<br/>(aisuite/client.py:451)"]
    init_provider["ProviderFactory.create_provider()<br/>(aisuite/client.py:454)"]
    determine_mode["Check stream parameter<br/>(aisuite/client.py:471)"]
    batch["provider.audio.transcriptions.create()<br/>(aisuite/client.py:492)"]
    stream["provider.audio.transcriptions.create_stream_output()<br/>(aisuite/client.py:480)"]
    
    create_call --> validate
    validate --> check_provider
    check_provider -->|No| init_provider
    check_provider -->|Yes| determine_mode
    init_provider --> determine_mode
    determine_mode -->|"stream=False"| batch
    determine_mode -->|"stream=True"| stream
```

Sources: [aisuite/client.py:450-502]()

## Parameter Mapping

The `ParameterMapper` class [aisuite/framework/parameter_mapper.py:12-14]() provides a centralized way to map unified `TranscriptionOptions` to provider-specific keys.

| Unified Parameter | OpenAI Mapping | Deepgram Mapping | Google Mapping |
|-------------------|----------------|------------------|----------------|
| `language` | `language` | `language` | `language_code` |
| `enable_automatic_punctuation` | - | `punctuate` | `enable_automatic_punctuation` |
| `enable_speaker_diarization` | - | `diarize` | `enable_speaker_diarization` |
| `include_word_timestamps` | `timestamp_granularities` | `utterances` | `enable_word_time_offsets` |
| `sample_rate` | - | `sample_rate` | `sample_rate_hertz` |

Sources: [aisuite/framework/parameter_mapper.py:15-72]()

## Error Handling

The transcription system utilizes specific error classes and standard Python exceptions to communicate failures:

1.  **`ASRError`** [aisuite/provider.py:10](): A base exception for ASR-related failures. Providers wrap underlying SDK errors in this class (e.g., [aisuite/providers/openai_provider.py:108-109]()).
2.  **`ValueError`**: Raised by the `Client` if the model format is incorrect [aisuite/client.py:431]() or if a provider is missing its API key [aisuite/providers/deepgram_provider.py:29-32]().
3.  **`ImportError`**: Raised if the required provider SDK (like `deepgram-sdk`) is not installed [aisuite/providers/deepgram_provider.py:39-42]().

Sources: [aisuite/provider.py:10](), [aisuite/client.py:431](), [aisuite/providers/openai_provider.py:108-109](), [aisuite/providers/deepgram_provider.py:29-42]()

---

# Page: Batch Transcription

# Batch Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [tests/framework/test_asr_params.py](tests/framework/test_asr_params.py)
- [tests/providers/test_asr_parameter_passthrough.py](tests/providers/test_asr_parameter_passthrough.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



## Purpose and Scope

This page covers **synchronous (batch) audio transcription** using the `client.audio.transcriptions.create()` method. Batch transcription processes an entire audio file at once and returns the complete transcription result synchronously. This is suitable for pre-recorded audio files where real-time processing is not required.

For **real-time audio transcription** with streaming support, see [Streaming Transcription](5.3). For provider-specific features like punctuation, diarization, and advanced parameters, see [Provider-Specific Features](5.4).

---

## API Overview

The batch transcription API follows a unified interface across all ASR providers. Requests are handled by the `Client` which routes them to the appropriate `Provider` implementation.

```python
result = client.audio.transcriptions.create(
    model="provider:model-name",
    file=audio_file,
    **parameters
)
```

**Method Signature:**
The core interface for batch transcription is defined in the `Transcription` base class and implemented by providers like `DeepgramAudio.Transcriptions` and `GoogleAudio.Transcriptions`.

```python
def create(
    self,
    model: str,
    file: Union[str, BinaryIO],
    **kwargs,
) -> TranscriptionResult:
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Provider and model in format `"provider:model"` (e.g., `"openai:whisper-1"`) |
| `file` | `Union[str, BinaryIO]` | Audio file path or file-like object |
| `**kwargs` | `dict` | Additional provider-specific or common parameters |

**Sources:** [aisuite/providers/deepgram_provider.py:68-73](), [aisuite/providers/google_provider.py:347-352]()

---

## Request Flow Diagram

The following diagram illustrates how a batch transcription request flows from the `aisuite.Client` through the `ProviderFactory` to specific provider implementations like `DeepgramProvider`.

```mermaid
sequenceDiagram
    participant User
    participant Client["aisuite.Client"]
    participant ProviderFactory["aisuite.ProviderFactory"]
    participant Provider["DeepgramProvider<br/>GoogleProvider<br/>OpenaiProvider"]
    participant ASR_API["ASR API<br/>(Deepgram/Google/OpenAI)"]
    
    User->>Client: audio.transcriptions.create(model="deepgram:nova-2",<br/>file="audio.mp3",<br/>language="en")
    
    Note over Client: Parse "deepgram:nova-2"<br/>→ provider="deepgram"<br/>→ model="nova-2"
    
    Client->>ProviderFactory: get_provider("deepgram")
    ProviderFactory-->>Client: DeepgramProvider instance
    
    Client->>Provider: audio.transcriptions.create(<br/>model="nova-2",<br/>file="audio.mp3",<br/>language="en")
    
    Provider->>Provider: _prepare_audio_payload(file)
    Note over Provider: Read file to bytes<br/>or read from BinaryIO
    
    Provider->>ASR_API: POST /transcription<br/>with audio bytes<br/>and parameters
    
    ASR_API-->>Provider: Provider-specific response
    
    Provider->>Provider: _parse_deepgram_response() / _parse_google_response()
    Note over Provider: Convert to unified<br/>TranscriptionResult
    
    Provider-->>Client: TranscriptionResult
    Client-->>User: TranscriptionResult
```

**Sources:** [aisuite/providers/deepgram_provider.py:68-109](), [aisuite/providers/google_provider.py:347-382]()

---

## File Input Methods

The API accepts two types of file input. Providers use internal helper methods like `_prepare_audio_payload` to handle the conversion of these inputs into raw bytes for API transmission.

### File Path (String)
When a string is provided, the provider opens the file in binary read mode.

```python
# Relative path
result = client.audio.transcriptions.create(
    model="deepgram:nova-2",
    file="./recordings/meeting.wav"
)
```

### File-Like Object (BinaryIO)
Providers also support `io.BytesIO` or standard file handles.

```python
import io
audio_data = io.BytesIO(b"...audio bytes...")
result = client.audio.transcriptions.create(
    model="openai:whisper-1",
    file=audio_data
)
```

**Implementation Logic:**
The mapping from input to bytes is handled in `Audio._prepare_audio_payload`.

```mermaid
flowchart TB
    Input["file: Union[str, BinaryIO]"]
    CheckType{"isinstance(file, str)?"}
    ReadPath["open(file, 'rb')<br/>audio_bytes = f.read()"]
    ReadObject["hasattr(file, 'read')?"]
    ReadBinary["audio_bytes = file.read()"]
    Error["ValueError:<br/>'File must be path or file-like'"]
    Return["return audio_bytes"]
    
    Input --> CheckType
    CheckType -->|Yes| ReadPath
    CheckType -->|No| ReadObject
    ReadPath --> Return
    ReadObject -->|Yes| ReadBinary
    ReadObject -->|No| Error
    ReadBinary --> Return
```

**Sources:** [aisuite/providers/deepgram_provider.py:88](), [aisuite/providers/google_provider.py:436-442]()

---

## TranscriptionResult Structure

All providers return a unified `TranscriptionResult` object, defined in `aisuite/framework/message.py`. This ensures code portability across different ASR backends.

```mermaid
classDiagram
    class TranscriptionResult {
        +str text
        +Optional[str] language
        +Optional[float] confidence
        +str task
        +Optional[float] duration
        +Optional[List[Segment]] segments
        +Optional[List[Word]] words
    }
    
    class Word {
        +str word
        +Optional[float] start
        +Optional[float] end
        +Optional[float] confidence
    }
    
    class Segment {
        +int id
        +Optional[float] start
        +Optional[float] end
        +str text
    }
    
    TranscriptionResult "1" --> "*" Word : contains
    TranscriptionResult "1" --> "*" Segment : contains
```

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `text` | `str` | Full transcription text [aisuite/framework/message.py:205]() |
| `language` | `Optional[str]` | Detected language code [aisuite/framework/message.py:206]() |
| `confidence` | `Optional[float]` | Overall confidence score (0-1) [aisuite/framework/message.py:207]() |
| `task` | `str` | Defaults to `"transcribe"` [aisuite/framework/message.py:208]() |

**Sources:** [aisuite/framework/message.py:204-222](), [aisuite/providers/deepgram_provider.py:106]()

---

## Parameter Validation and Mapping

A key feature of `aisuite` is the `ParamValidator` and `ParameterMapper`, which translate common parameters into provider-specific keys.

### Common Parameter Mapping
The `ParameterMapper` handles the translation of unified options to specific API requirements.

| Common Parameter | OpenAI Key | Deepgram Key | Google Key |
|------------------|------------|--------------|------------|
| `language` | `language` | `language` | `language_code` |
| `enable_automatic_punctuation` | N/A | `punctuate` | `enable_automatic_punctuation` |
| `include_word_timestamps` | `timestamp_granularities` | `utterances` | `enable_word_time_offsets` |

**Sources:** [aisuite/framework/parameter_mapper.py:16-72](), [aisuite/framework/asr_params.py:16-33]()

### Google Language Expansion
For the Google provider, the `ParamValidator` automatically expands 2-letter ISO codes (like "en") to the BCP-47 locales (like "en-US") required by Vertex AI.

**Sources:** [aisuite/framework/asr_params.py:74-92](), [aisuite/framework/parameter_mapper.py:146-166]()

---

## Provider-Specific Implementations

### OpenAI (Whisper)
The `OpenaiProvider` uses the official OpenAI SDK. It supports `response_format` and `temperature` directly.

**Sources:** [tests/providers/test_openai_provider.py:55-115](), [tests/providers/test_asr_parameter_passthrough.py:26-67]()

### Deepgram (Nova-2)
The `DeepgramProvider` maps `prompt` to `keywords` and enables `smart_format` and `punctuate` by default.

```python
# Deepgram implementation defaults
kwargs.setdefault("smart_format", True)
kwargs.setdefault("punctuate", True)
kwargs.setdefault("language", "en")
```

**Sources:** [aisuite/providers/deepgram_provider.py:81-85](), [tests/framework/test_asr_params.py:40-45]()

### Google (Vertex AI / Speech-to-Text)
The `GoogleProvider` requires environment variables like `GOOGLE_PROJECT_ID` and `GOOGLE_REGION`. It converts `prompt` into `speech_contexts`.

**Sources:** [aisuite/providers/google_provider.py:347-382](), [tests/framework/test_asr_params.py:46-50]()

---

## Error Handling

All ASR providers wrap underlying SDK exceptions into an `ASRError`.

```python
try:
    result = client.audio.transcriptions.create(
        model="openai:whisper-1",
        file="audio.mp3"
    )
except ASRError as e:
    print(f"Transcription failed: {e}")
```

**Sources:** [aisuite/providers/deepgram_provider.py:108-109](), [aisuite/providers/google_provider.py:381-382](), [tests/providers/test_openai_provider.py:147-160]()

---

# Page: Streaming Transcription

# Streaming Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/design-notes/asr-parameter-design-motivation.md](aisuite/design-notes/asr-parameter-design-motivation.md)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



This page documents real-time streaming audio transcription functionality in aisuite, which processes audio files with progressive results and interim transcripts. Streaming transcription enables receiving transcription output incrementally as audio is processed, rather than waiting for the entire file to complete.

For batch transcription (full file processing with single result), see [Batch Transcription](#5.2). For provider-specific parameters and result structures, see [Provider-Specific Features](#5.4).

---

## Overview

Streaming transcription uses an asynchronous generator pattern to yield `StreamingTranscriptionChunk` objects as audio is processed. This enables:

- **Progressive output**: Receive transcription text before audio processing completes.
- **Interim results**: Get preliminary transcripts marked with `is_final=False`.
- **Long audio handling**: Process lengthy audio files without timeout issues through chunking.
- **Real-time feedback**: Display transcription progress to users.

The streaming API is designed for scenarios where immediate feedback is valuable, such as live transcription displays or processing very long audio files that exceed batch API limits.

**Sources**: [aisuite/providers/deepgram_provider.py:111-242](), [aisuite/framework/message.py:24-25]()

---

## API Reference

### `create_stream_output` Method

The core interface for streaming is defined in the `Audio.Transcription` base class and implemented by providers supporting real-time output.

```python
async def create_stream_output(
    self,
    model: str,
    file: Union[str, BinaryIO],
    chunk_size_minutes: float = 3.0,
    **kwargs,
) -> AsyncGenerator[StreamingTranscriptionChunk, None]:
```

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | Required | Provider-specific model (e.g., `"deepgram:nova-2"`) |
| `file` | `Union[str, BinaryIO]` | Required | Path to audio file or file-like object |
| `chunk_size_minutes` | `float` | `3.0` | Duration in minutes for audio chunking |
| `**kwargs` | `dict` | `{}` | Provider-specific parameters (e.g., `language`, `punctuate`) |

**Returns**: Async generator yielding `StreamingTranscriptionChunk` objects with fields:
- `text` (str): Transcribed text segment.
- `is_final` (bool): Whether this is a final (not interim) result.
- `confidence` (float, optional): Confidence score if provided.

**Sources**: [aisuite/providers/deepgram_provider.py:111-117](), [aisuite/framework/message.py:24-25]()

---

## Usage Example

### Basic Streaming Transcription

```python
import aisuite as ai
import asyncio

async def transcribe_stream():
    client = ai.Client()
    
    async for chunk in client.audio.transcriptions.create_stream_output(
        model="deepgram:nova-2",
        file="long_audio.mp3",
        chunk_size_minutes=3.0,
        language="en"
    ):
        # Process each chunk as it arrives
        if chunk.is_final:
            print(f"[FINAL] {chunk.text}")
        else:
            print(f"[INTERIM] {chunk.text}")

asyncio.run(transcribe_stream())
```

### Collecting Complete Transcript

```python
async def get_complete_transcript():
    client = ai.Client()
    final_transcript = []
    
    async for chunk in client.audio.transcriptions.create_stream_output(
        model="deepgram:nova-2",
        file="audio.wav",
        punctuate=True,
        smart_format=True
    ):
        if chunk.is_final:
            final_transcript.append(chunk.text)
    
    return " ".join(final_transcript)
```

**Sources**: [aisuite/providers/deepgram_provider.py:111-242]()

---

## Audio Chunking Strategy

To handle large files over WebSocket connections, `aisuite` implements a chunking strategy that splits audio into manageable segments before transmission.

**Audio Chunking Flow**
```mermaid
graph TB
    subgraph "Input Audio"
        AudioFile["Audio File<br/>(e.g., 15 minutes)"]
    end
    
    subgraph "Chunking Logic [DeepgramAudio.Transcriptions]"
        LoadAudio["_load_and_prepare_audio()"]
        CalcDuration["Calculate Duration<br/>duration_seconds = len(audio_data) / sample_rate"]
        CompareChunk{"duration_seconds <=<br/>chunk_duration_seconds?"}
        SingleChunk["chunks = [audio_data]"]
        MultiChunk["Split into chunks<br/>num_chunks = ceil(duration / chunk_duration)"]
    end
    
    subgraph "Chunk Processing"
        Chunk1["Chunk 1<br/>(0-3 min)"]
        Chunk2["Chunk 2<br/>(3-6 min)"]
        ChunkN["Chunk N<br/>(Remaining)"]
    end
    
    subgraph "Streaming Output"
        SendChunks["_send_audio_chunk()"]
        ReceiveResults["Receive results via<br/>on_message handler"]
        YieldChunks["Yield StreamingTranscriptionChunk"]
    end
    
    AudioFile --> LoadAudio
    LoadAudio --> CalcDuration
    CalcDuration --> CompareChunk
    CompareChunk -->|Yes| SingleChunk
    CompareChunk -->|No| MultiChunk
    
    MultiChunk --> Chunk1
    MultiChunk --> Chunk2
    MultiChunk --> ChunkN
    
    Chunk1 --> SendChunks
    Chunk2 --> SendChunks
    ChunkN --> SendChunks
    
    SendChunks --> ReceiveResults
    ReceiveResults --> YieldChunks
```

### Chunking Implementation

The chunking logic is implemented in [aisuite/providers/deepgram_provider.py:126-143]():

1. **Load audio**: Read file and convert to numpy array at 16kHz mono.
2. **Calculate duration**: Determine total audio length in seconds.
3. **Decide chunking**: If duration ≤ `chunk_size_minutes * 60`, use a single chunk.
4. **Split if needed**: Divide audio into segments of specified duration.

**Sources**: [aisuite/providers/deepgram_provider.py:126-143]()

---

## Event-Driven Architecture

The streaming implementation uses a multi-threaded approach where a background thread handles WebSocket events and pushes results into a thread-safe queue.

**Streaming Sequence Diagram**
```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Provider as "DeepgramAudio.Transcriptions"
    participant Queue as "transcript_queue (queue.Queue)"
    participant Connection as "Deepgram Connection (v5 SDK)"
    participant API as "Deepgram API"
    
    Client->>Provider: create_stream_output()
    Provider->>Provider: _load_and_prepare_audio()
    Provider->>Connection: client.listen.v1.connect()
    
    Note over Provider, Connection: Register on_message, on_error, on_close
    
    loop For each audio chunk
        Provider->>Connection: connection.send(pcm16_bytes)
        Connection->>API: Send audio data
        API-->>Connection: Transcript event
        Connection->>Provider: on_message(result)
        Provider->>Queue: put(StreamingTranscriptionChunk)
        Queue-->>Provider: get()
        Provider-->>Client: yield chunk
    end
    
    Provider->>Connection: Send CloseStream message
    API-->>Connection: Final results
    Connection->>Provider: on_close()
```

### Event Handler Implementation

Three event handlers manage the streaming connection lifecycle:

#### `on_message` Handler
Processes transcript events from the provider API [aisuite/providers/deepgram_provider.py:166-185]():

```python
def on_message(*args, **message_kwargs):
    """Handle transcript events"""
    # ... result extraction ...
    if hasattr(result, "channel") and result.channel.alternatives:
        alt = result.channel.alternatives[0]
        if alt.transcript:
            chunk = StreamingTranscriptionChunk(
                text=alt.transcript,
                is_final=getattr(result, "is_final", False),
                confidence=getattr(alt, "confidence", None),
            )
            transcript_queue.put(chunk)
```

#### `on_error` and `on_close`
The `on_error` handler captures exceptions and propagates them through the queue to be raised in the main async generator [aisuite/providers/deepgram_provider.py:187-198](). The `on_close` handler sets a `threading.Event` to signal the end of the stream [aisuite/providers/deepgram_provider.py:200-202]().

**Sources**: [aisuite/providers/deepgram_provider.py:166-202]()

---

## Audio Preprocessing

Before streaming, audio is normalized to a standard format compatible with real-time ASR engines.

**Preprocessing Pipeline**
```mermaid
graph LR
    subgraph "Input"
        Raw["Raw Audio File"]
    end
    
    subgraph "Preprocessing [_load_and_prepare_audio]"
        SF["soundfile.read()"]
        Mono["Convert to Mono<br/>np.mean(axis=1)"]
        Resample["Resample to 16kHz<br/>scipy.signal.resample()"]
    end
    
    subgraph "Output"
        PCM["Linear16 (PCM16)<br/>16kHz Mono"]
    end
    
    Raw --> SF
    SF --> Mono
    Mono --> Resample
    Resample --> PCM
```

### Implementation Details

| Step | Condition | Implementation |
|------|-----------|----------------|
| **Mono Conversion** | `channels > 1` | `np.mean(audio_data, axis=1)` [aisuite/providers/deepgram_provider.py:284-285]() |
| **Resampling** | `rate != 16000` | `scipy.signal.resample()` [aisuite/providers/deepgram_provider.py:291-300]() |
| **PCM Conversion** | Always | `(piece * 32767).astype(np.int16)` [aisuite/providers/deepgram_provider.py:328]() |

**Sources**: [aisuite/providers/deepgram_provider.py:261-334]()

---

## Provider Support

### Deepgram
Deepgram provides full support for streaming via its WebSocket API. It supports `interim_results`, allowing the client to see transcripts change as the model gains more context [aisuite/providers/deepgram_provider.py:150-152]().

### OpenAI and Google
- **OpenAI**: Currently does not support streaming transcription in `aisuite`. The Whisper API is batch-only [tests/providers/test_openai_provider.py:162-182]().
- **Google**: While the Google Speech-to-Text API supports streaming, the current `GoogleProvider` implementation focuses on batch transcription [aisuite/providers/google_provider.py:24]().

**Sources**: [aisuite/providers/deepgram_provider.py:20-46](), [aisuite/providers/google_provider.py:1-25](), [tests/providers/test_openai_provider.py:162-182]()

---

## Error Handling

Errors during streaming are handled gracefully by wrapping exceptions and passing them through the `transcript_queue` [aisuite/providers/deepgram_provider.py:196-198]().

1. **Connection Errors**: Caught in `on_error` and yielded as an `ASRError`.
2. **Import Errors**: If required libraries like `deepgram-sdk`, `soundfile`, or `scipy` are missing, the provider raises a descriptive error [aisuite/providers/deepgram_provider.py:40-42](), [aisuite/providers/deepgram_provider.py:305-310]().
3. **Queue Timeouts**: The generator polls the queue with a timeout to allow checking the `connection_closed` status [aisuite/providers/deepgram_provider.py:221]().

**Sources**: [aisuite/providers/deepgram_provider.py:187-198](), [aisuite/providers/deepgram_provider.py:221-226](), [aisuite/provider.py:9]()

---

# Page: Provider-Specific Features

# Provider-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_pytest.yml](.github/workflows/run_pytest.yml)
- [aisuite/framework/asr_params.py](aisuite/framework/asr_params.py)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [aisuite/providers/inception_provider.py](aisuite/providers/inception_provider.py)
- [tests/client/test_prerelease.py](tests/client/test_prerelease.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_huggingface_provider.py](tests/providers/test_huggingface_provider.py)
- [tests/providers/test_inception_provider.py](tests/providers/test_inception_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)
- [tests/test-data/test_audio.mp3](tests/test-data/test_audio.mp3)

</details>



This page documents provider-specific features for audio transcription, including parameter validation modes, common parameter mapping, provider-specific parameters, and the `TranscriptionResult` structure. For general information about audio transcription capabilities, see [Transcription Overview](#5.1). For basic batch transcription usage, see [Batch Transcription](#5.2). For streaming transcription, see [Streaming Transcription](#5.3).

## Overview

The `aisuite` Client provides a unified interface for audio transcription across multiple providers (OpenAI, Deepgram, Google, HuggingFace), while allowing provider-specific features to be used when needed. The system handles three types of parameters:

1.  **Common parameters** - Work across all providers with automatic mapping (e.g., `language`).
2.  **Provider-specific parameters** - Only supported by specific providers (e.g., `punctuate` for Deepgram).
3.  **Validation modes** - Control how unknown parameters are handled via the `ParamValidator`.

**Sources:** [aisuite/framework/asr_params.py:17-38](), [aisuite/framework/asr_params.py:158-166](), [aisuite/provider.py:9-17]()

## Parameter Validation Modes

The Client supports three validation modes for handling parameters, configurable via the `extra_param_mode` parameter during initialization. These modes are enforced by the `ParamValidator` class [aisuite/framework/asr_params.py:158-178]().

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| `"strict"` | Raises `ValueError` for unknown parameters | Production environments, catch typos early |
| `"warn"` (default) | Issues warning but continues execution | Development, balance between safety and flexibility |
| `"permissive"` | Allows all parameters, no warnings | Experimental features, new provider APIs |

### Validation Implementation

The `ParamValidator.validate_and_map` function performs the following steps:
1.  Identifies the provider's allowed parameter set from `PROVIDER_PARAMS` [aisuite/framework/asr_params.py:43-129]().
2.  Maps common parameters (like `language`) to provider-specific keys (like `language_code` for Google) using `COMMON_PARAMS` [aisuite/framework/asr_params.py:19-38]().
3.  Checks for any remaining parameters that are not in the provider's specific list and applies the `extra_param_mode` logic [aisuite/framework/asr_params.py:180-210]().

**Sources:** [aisuite/framework/asr_params.py:158-210]()

## Parameter Validation Flow

The following diagram illustrates how parameters flow from the user call through the validation logic to the provider SDK.

### ASR Parameter Data Flow
```mermaid
graph TB
    UserCall["Client.audio.transcriptions.create()"]
    Validator["ParamValidator.validate_and_map()"]
    StrictCheck{"extra_param_mode?"}
    CommonMap["Common Parameter Mapping<br/>(COMMON_PARAMS)"]
    ProviderParams["Provider-Specific Filter<br/>(PROVIDER_PARAMS)"]
    ProviderSDK["Provider.audio.transcriptions.create()"]
    
    UserCall --> Validator
    Validator --> StrictCheck
    
    StrictCheck -->|"strict"| Reject["Raise ValueError<br/>if not in PROVIDER_PARAMS"]
    StrictCheck -->|"warn"| Warn["Log Warning<br/>continue execution"]
    StrictCheck -->|"permissive"| Pass["Pass all params"]
    
    Reject --> CommonMap
    Warn --> CommonMap
    Pass --> CommonMap
    
    CommonMap --> ProviderParams
    ProviderParams --> ProviderSDK
```

**Sources:** [aisuite/framework/asr_params.py:158-210](), [aisuite/framework/parameter_mapper.py:12-14]()

## Common Parameter Mapping

Common parameters provide a consistent API across providers. The `ParameterMapper` and `ParamValidator` automatically map these to provider-specific equivalents:

| Common Parameter | OpenAI | Deepgram | Google | HuggingFace |
| :--- | :--- | :--- | :--- | :--- |
| `language` | `language` | `language` | `language_code` | `None` |
| `prompt` | `prompt` | `keywords` | `speech_contexts` | `None` |
| `temperature` | `temperature` | `None` | `None` | `temperature` |

### Language Code Expansion for Google
Google requires BCP-47 language codes (e.g., `en-US`). The `ParameterMapper` automatically expands 2-letter codes using `GOOGLE_LANGUAGE_MAP` [aisuite/framework/asr_params.py:133-155]().

```python
# Mapped in ParameterMapper.map_to_google
if len(value) == 2:  # e.g., "en" -> "en-US"
    # Logic in aisuite/framework/parameter_mapper.py:146-168
```

**Sources:** [aisuite/framework/asr_params.py:19-38](), [aisuite/framework/parameter_mapper.py:131-168]()

## Provider-Specific Parameters

Each provider supports unique features accessible via provider-specific parameters. These are defined in the `PROVIDER_PARAMS` registry [aisuite/framework/asr_params.py:43-129]().

### Deepgram-Specific Features
Deepgram provides extensive audio intelligence features [aisuite/framework/asr_params.py:55-86]():
*   **Text Enhancement**: `punctuate`, `diarize`, `smart_format`, `paragraphs`.
*   **AI Features**: `sentiment`, `topics`, `intents`, `summarize`.
*   **Audio Controls**: `encoding`, `sample_rate`, `channels`.

### Google-Specific Features
Google Speech-to-Text features include [aisuite/framework/asr_params.py:87-114]():
*   **Formatting**: `enable_automatic_punctuation`, `enable_spoken_punctuation`, `enable_spoken_emojis`.
*   **Diarization**: `enable_speaker_diarization`, `diarization_speaker_count`.
*   **Metadata**: `enable_word_time_offsets`, `enable_word_confidence`.

### OpenAI-Specific Features
OpenAI Whisper supports [aisuite/framework/asr_params.py:44-54]():
*   **Output**: `response_format` (json, text, srt, verbose_json, vtt).
*   **Timestamps**: `timestamp_granularities` (word, segment).

**Sources:** [aisuite/framework/asr_params.py:43-129]()

## TranscriptionResult Structure

All providers return a unified `TranscriptionResult` object defined in `aisuite.framework.message`.

### Transcription Entity Mapping
```mermaid
classDiagram
    class TranscriptionResult {
        +str text
        +str language
        +float confidence
        +List~Segment~ segments
        +List~Word~ words
        +dict metadata
    }
    class Segment {
        +int id
        +float start
        +float end
        +str text
    }
    class Word {
        +str word
        +float start
        +float end
        +float confidence
    }
    TranscriptionResult *-- Segment
    TranscriptionResult *-- Word
```

### Provider Implementation Details

*   **Deepgram**: Parses complex nested JSON from the `v5` SDK into the unified structure, including `alternatives` and `channels` [aisuite/providers/deepgram_provider.py:92-106]().
*   **Google**: Maps `vertexai` speech results. It extracts `transcript` and `confidence` from the first alternative of each result [aisuite/providers/google_provider.py:27-48]().
*   **HuggingFace**: Handles raw JSON responses from the Inference API, converting `chunks` into the `Word` list [tests/providers/test_huggingface_provider.py:26-38]().

**Sources:** [aisuite/framework/message.py:20-25](), [aisuite/providers/deepgram_provider.py:10-17](), [aisuite/providers/google_provider.py:19-25]()

## Usage Example: Provider-Specific Options

The following example demonstrates using Deepgram-specific features while the Client is in `strict` mode.

```python
import aisuite as ai
client = ai.Client(extra_param_mode="strict")

# punctuate and diarize are valid provider-specific params for deepgram
# as defined in aisuite/framework/asr_params.py:60-61
result = client.audio.transcriptions.create(
    model="deepgram:nova-2",
    file="audio.mp3",
    language="en",      # Common param (auto-mapped)
    punctuate=True,     # Provider-specific
    diarize=True        # Provider-specific
)

print(result.text)
```

**Sources:** [tests/client/test_prerelease.py:145-175](), [aisuite/framework/asr_params.py:55-86]()

---

# Page: Tool Calling

# Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/mcp/__init__.py](aisuite/mcp/__init__.py)
- [aisuite/mcp/tool_wrapper.py](aisuite/mcp/tool_wrapper.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [aisuite/utils/tools.py](aisuite/utils/tools.py)
- [tests/utils/test_mcp_memory_integration.py](tests/utils/test_mcp_memory_integration.py)
- [tests/utils/test_tools_mcp_schema.py](tests/utils/test_tools_mcp_schema.py)

</details>



This page documents aisuite's tool calling system, which enables LLMs to invoke Python functions and external MCP tools during conversations. The system provides two modes of operation: manual tool handling where developers control execution flow, and automatic multi-turn execution where the library manages tool calls iteratively until completion or a maximum turn limit is reached.

For MCP-specific integration details including stdio/HTTP transports and server configuration, see [MCP Integration](#7). For provider-specific tool calling capabilities, see [Providers](#9).

---

## Overview

Tool calling enables LLMs to request execution of functions during a conversation. The system converts Python functions into OpenAI-compatible tool specifications through automatic introspection of function signatures, type annotations, and docstrings. The `Tools` class manages tool registration, schema generation, validation, and execution.

**Key Components:**

| Component | Purpose | File Path |
|-----------|---------|-----------|
| `Tools` | Registry and executor for all tools | [aisuite/utils/tools.py:39]() |
| `MCPToolWrapper` | Wraps MCP tools as Python callables | [aisuite/mcp/tool_wrapper.py:19]() |
| `chat.completions.create()` | Entry point accepting `tools` and `max_turns` parameters | [aisuite/client.py:105]() |

**Sources:** [aisuite/utils/tools.py:39-109](), [aisuite/client.py:105-116]()

---

## Tool Calling Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Intent<br/>'Read README.md'"]
        LLMResponse["LLM Response<br/>tool_calls: [{name: 'read_file', ...}]"]
    end

    subgraph "Code Entity Space (aisuite)"
        subgraph "Registration"
            PythonFunc["Python Function<br/>def my_tool(...)"]
            MCPConfig["MCP Config Dict<br/>{'type': 'mcp', ...}"]
            ToolsClass["aisuite.utils.tools.Tools"]
            AddTool["Tools._add_tool()"]
        end
        
        subgraph "Processing"
            Infer["Tools.__infer_from_signature()"]
            PydanticGen["pydantic.create_model()"]
            SchemaConv["Tools._convert_to_tool_spec()"]
        end
        
        subgraph "Execution"
            Execute["Tools.execute_tool()"]
            Validate["Pydantic Validation"]
            Invoke["Function Invocation"]
        end
    end
    
    UserIntent --> LLMResponse
    PythonFunc --> AddTool
    MCPConfig --> AddTool
    AddTool --> Infer
    Infer --> PydanticGen
    PydanticGen --> SchemaConv
    
    LLMResponse --> Execute
    Execute --> Validate
    Validate --> Invoke
```

**Diagram: Tool Registration and Execution Flow**

The `Tools` class accepts Python functions, MCP configuration dicts, or OpenAI JSON schemas. Python functions are introspected to generate Pydantic models and OpenAI-compatible schemas. All tools are stored in a unified registry accessible via the `tools()` method [aisuite/utils/tools.py:111-115]().

**Sources:** [aisuite/utils/tools.py:39-115](), [aisuite/utils/tools.py:191-238]()

---

## Manual vs Automatic Tool Calling Modes

The system supports two distinct modes controlled by the presence of the `max_turns` parameter:

### Manual Mode (Default)

When `max_turns` is **not specified**, the library returns tool call requests in the response without executing them. Developers handle tool execution and result formatting. The `Message` object in the response will contain `tool_calls` if the model requested them [aisuite/framework/message.py:26-35]().

**Use cases:**
- Custom validation logic before execution
- Selective tool execution based on business rules
- Integration with existing tool execution pipelines

**Sources:** [aisuite/framework/message.py:26-35](), [aisuite/client.py:144-180]()

### Automatic Mode

When `max_turns` is **specified**, the library automatically executes tool calls in a loop. The `Completions` class handles the conversion of MCP configurations into callable tools via `_process_mcp_configs` [aisuite/client.py:144-171]() and manages the execution loop.

The loop continues until:
1. The LLM stops requesting tools (conversation complete)
2. `max_turns` limit is reached
3. An error occurs

**Sources:** [aisuite/client.py:144-171](), [aisuite/utils/tools.py:316-370]()

---

## The Tools Class

The `Tools` class at [aisuite/utils/tools.py:39]() serves as the central registry and executor for all tools.

### Core Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `_add_tool(func, param_model)` | Register a tool with optional Pydantic model | None |
| `tools(format="openai")` | Get tool specifications in specified format | List of tool specs |
| `execute_tool(tool_calls)` | Execute tool calls with validation | Tuple of (results, messages) |
| `_convert_to_tool_spec(func, model)`| Converts function/model to JSON schema | Dict[str, Any] |

### Internal Data Structure

Tools are stored in the `_tools` dictionary [aisuite/utils/tools.py:41]():

```python
self._tools[func.__name__] = {
    "function": func,           # Callable
    "param_model": param_model, # Pydantic model for validation
    "spec": tool_spec           # OpenAI-compatible schema
}
```

**Sources:** [aisuite/utils/tools.py:39-47](), [aisuite/utils/tools.py:84-109]()

---

## Python Function Introspection

When a Python function is added without an explicit Pydantic model, the `Tools` class performs automatic introspection using `inspect.signature` and `docstring_parser` [aisuite/utils/tools.py:3-5]().

```mermaid
graph LR
    subgraph "Input Code"
        Func["Python def my_func(...)"]
    end

    subgraph "Introspection Engine"
        Sig["inspect.signature()"]
        Doc["docstring_parser.parse()"]
        Types["Type Annotations"]
    end

    subgraph "Output Schema"
        Model["Pydantic Model"]
        JSON["OpenAI JSON Schema"]
    end

    Func --> Sig
    Func --> Doc
    Sig --> Types
    Types --> Model
    Doc --> JSON
    Model --> JSON
```

**Diagram: Function to Tool Schema Conversion**

### Required Function Attributes

1. **Type Annotations**: All parameters must have type annotations [aisuite/utils/tools.py:210-214]().
2. **Docstring**: Function docstring becomes tool description [aisuite/utils/tools.py:216-217]().
3. **Parameter Descriptions**: Extracted from docstring Args section [aisuite/utils/tools.py:219-224]().

**Sources:** [aisuite/utils/tools.py:191-238](), [aisuite/utils/tools.py:116-132]()

---

## Tool Execution and Validation

### Argument Validation

The `execute_tool()` method performs validation using the registered Pydantic model. If arguments are provided as a JSON string, they are parsed before validation [aisuite/utils/tools.py:334-340]().

1. **Parse Arguments**: Converts string JSON to dict.
2. **Validate**: Passes arguments through the generated `param_model` [aisuite/utils/tools.py:344]().
3. **Execute**: Calls the function with validated arguments [aisuite/utils/tools.py:346]().
4. **Format Results**: Creates tool result messages with `tool_call_id` [aisuite/utils/tools.py:356-361]().

**Sources:** [aisuite/utils/tools.py:316-370]()

---

## MCP Tool Integration

MCP tools are wrapped by `MCPToolWrapper` to appear as standard Python callables [aisuite/mcp/tool_wrapper.py:19](). The wrapper preserves the original MCP JSON Schema in the `__mcp_input_schema__` attribute to prevent information loss during schema conversion [aisuite/mcp/tool_wrapper.py:75]().

### MCP Tool Detection

The `Tools` class detects MCP tools via the `__mcp_input_schema__` attribute [aisuite/utils/tools.py:89]():

```python
if hasattr(func, "__mcp_input_schema__") and func.__mcp_input_schema__:
    # Use original MCP schema directly to preserve all JSON Schema details
    tool_spec = self._convert_mcp_schema_to_tool_spec(func)
    # Create Pydantic model from MCP schema for validation
    param_model = self._create_pydantic_model_from_mcp_schema(func)
```

This handling preserves complex JSON Schema features like arrays of objects and nested structures that are common in MCP servers like the memory server [tests/utils/test_mcp_memory_integration.py:20-49]().

**Sources:** [aisuite/utils/tools.py:88-93](), [aisuite/mcp/tool_wrapper.py:19-76](), [tests/utils/test_mcp_memory_integration.py:20-49]()

---

## Type Mapping

The `_convert_to_tool_spec()` method maps Python types to JSON Schema types [aisuite/utils/tools.py:141]():

| Python Type | JSON Schema Type | Notes |
|-------------|------------------|-------|
| `str` | `"string"` | Basic string type |
| `int` | `"integer"` | Integer numbers |
| `float` | `"number"` | Floating point |
| `bool` | `"boolean"` | True/False |
| `Optional[T]` | Type `T` | Unwrapped via `_unwrap_optional` |
| `Enum` | `"string"` | Enum values extracted to `"enum"` field |

**Sources:** [aisuite/utils/tools.py:117-134](), [aisuite/utils/tools.py:141-168]()

---

## Sub-pages

For detailed guides on specific aspects of tool calling, refer to the following:

- **[Tool Calling Overview](#6.1)**: Conceptual guide to manual vs automatic modes and the `max_turns` execution loop.
- **[Python Functions as Tools](#6.2)**: Detailed requirements for docstrings, type annotations, and Pydantic integration.
- **[Automatic Multi-Turn Execution](#6.3)**: Deep dive into the tool runner loop and `intermediate_messages` management.
- **[Manual Tool Handling](#6.4)**: Guide for developers implementing custom tool execution logic.

---

# Page: Tool Calling Overview

# Tool Calling Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This page introduces the tool calling system in aisuite, explaining what tool calling is, how to use it, and the two execution modes available. Tool calling allows Large Language Models (LLMs) to invoke functions and external services during conversation, enabling agentic behavior and access to real-time data.

The system is designed to provide a unified interface across multiple providers (OpenAI, Anthropic, Google, etc.), abstracting away provider-specific schema requirements and execution loops.

---

## What is Tool Calling

Tool calling (also known as function calling) enables LLMs to request the execution of external functions during a conversation. When an LLM determines it needs capabilities beyond its internal parameters, it generates a structured request to invoke a tool with specific arguments.

The tool calling flow in aisuite consists of:

1.  **Tool Definition**: Specifying available tools using Python functions or JSON schemas.
2.  **LLM Request**: The model analyzes the user's message and decides which tools to call.
3.  **Tool Execution**: The requested functions are executed with provided arguments.
4.  **Result Integration**: Tool results are sent back to the LLM to continue the conversation.

**Sources**: [README.md:103-136](), [aisuite/client.py:116-171]()

---

## Tool Input Formats

aisuite supports three primary formats for specifying tools in the `tools` parameter of `client.chat.completions.create()`:

| Format | Description | Use Case |
| :--- | :--- | :--- |
| **Python Callable** | Regular Python functions with type annotations and docstrings. | Local functions, simple logic. |
| **OpenAI JSON Schema** | Standard tool specification format (JSON). | Manual control, custom schemas. |
| **MCP Configuration** | Model Context Protocol server configuration dictionaries. | External services, remote tools. |

### Python Functions
Python functions are automatically introspected to generate tool schemas. aisuite uses the function's signature for parameters and the docstring for descriptions.

```python
def will_it_rain(location: str, time_of_day: str):
    """Check if it will rain in a location at a given time today.

    Args:
        location (str): Name of the city
        time_of_day (str): Time of the day in HH:MM format.
    """
    return "YES"
```

**Sources**: [README.md:109-117](), [docs/agents-quickstart.md:14-21]()

### MCP Configuration Dictionary
A specialized dictionary format that allows aisuite to dynamically initialize Model Context Protocol clients and extract their tools.

```python
tools = [{
    "type": "mcp",
    "name": "filesystem",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"]
}]
```

**Sources**: [aisuite/client.py:164-171](), [docs/agents-quickstart.md:105-113]()

---

## Manual vs Automatic Modes

aisuite provides two distinct modes for tool calling, controlled by the presence of the `max_turns` parameter in the `create()` call.

### Natural Language to Code Entity Mapping

The following diagram illustrates how the natural language request flows into the code entities responsible for execution.

**Tool Execution Data Flow**
```mermaid
graph TD
    User["User Natural Language Prompt"] --> Client["aisuite.Client.chat.completions.create()"]
    Client -->|Check max_turns| Router{"max_turns present?"}
    
    Router -->|No| Manual["Manual Mode"]
    Router -->|Yes| Auto["Automatic Mode"]
    
    subgraph "Code Entity Space"
        Manual --> Provider["aisuite.providers.openai_provider.OpenaiProvider"]
        Provider -->|Returns| ToolCalls["ChatCompletionMessageToolCall"]
        
        Auto --> ToolsUtil["aisuite.utils.tools.Tools"]
        ToolsUtil -->|Executes| PyFunc["Python Callable"]
        ToolsUtil -->|Executes| MCP["aisuite.mcp.client.MCPClient"]
        
        PyFunc --> Loop["Multi-turn Loop"]
        MCP --> Loop
        Loop --> Provider
    end
```
**Sources**: [aisuite/client.py:116-200](), [aisuite/framework/message.py:18-24](), [README.md:135-136]()

### Manual Mode (Default)
**When**: `max_turns` is omitted.

In manual mode, aisuite performs a single request-response cycle. If the model wants to call a tool, the response contains a list of `tool_calls` in the message object. The developer is responsible for executing the tools and sending the results back in a subsequent call.

**Sources**: [docs/agents-quickstart.md:39-67]()

### Automatic Mode
**When**: `max_turns` is an integer (e.g., `max_turns=3`).

In automatic mode, aisuite manages the multi-turn loop. It sends the message, executes any tool calls the model requests, appends the results to the message history, and re-calls the model. This continues until the model provides a final answer or `max_turns` is reached.

**Sources**: [README.md:120-133](), [docs/agents-quickstart.md:7-35]()

---

## The max_turns Parameter

The `max_turns` parameter is the primary toggle for agentic behavior in the `chat.completions.create` method.

| Feature | `max_turns=None` (Manual) | `max_turns=N` (Automatic) |
| :--- | :--- | :--- |
| **Execution** | Developer must call the function. | aisuite calls the function. |
| **Looping** | Single turn per API call. | Up to N turns automatically. |
| **History** | Developer manages message list. | aisuite tracks `intermediate_messages`. |
| **Response** | Contains `tool_calls`. | Contains final text and `intermediate_messages`. |

**Sources**: [README.md:128-133](), [aisuite/client.py:202-212]()

---

## Tool Calling Architecture

The `Client` class handles the heavy lifting of tool processing, especially when MCP tools are involved.

**System Component Interaction**
```mermaid
sequenceDiagram
    participant U as User Code
    participant C as aisuite.Client
    participant M as aisuite.mcp.client.MCPClient
    participant P as aisuite.provider.Provider
    
    U->>C: chat.completions.create(tools=[mcp_config, py_func], max_turns=2)
    C->>C: _process_mcp_configs(tools)
    C->>M: from_config(mcp_config)
    M-->>C: mcp_client
    C->>M: get_callable_tools()
    M-->>C: [wrapped_tools]
    
    loop max_turns
        C->>P: chat_completions_create(messages, tools)
        P-->>C: response (tool_calls)
        C->>C: Execute tools
        C->>C: Append results to messages
    end
    
    C-->>U: Final Response
```
**Sources**: [aisuite/client.py:144-180](), [aisuite/provider.py:23-33](), [aisuite/providers/openai_provider.py:39-51]()

### Key Classes and Functions
*   **`aisuite.Client.chat.completions.create`**: The entry point for all tool-calling requests. It handles the `max_turns` logic and coordinates tool execution. [aisuite/client.py:198-212]()
*   **`aisuite.client.Completions._process_mcp_configs`**: Detects MCP configuration dictionaries in the `tools` list and converts them into callable tools by instantiating `MCPClient` objects. [aisuite/client.py:144-171]()
*   **`aisuite.framework.message.ChatCompletionMessageToolCall`**: The data structure representing a tool call request from the LLM, containing the function name and arguments. [aisuite/framework/message.py:18-24]()
*   **`aisuite.providers.message_converter.OpenAICompliantMessageConverter`**: Used by providers like OpenAI to ensure the tool definitions and results are formatted correctly for the underlying SDK. [aisuite/providers/openai_provider.py:33-43]()

**Sources**: [aisuite/client.py:1-212](), [aisuite/framework/message.py:1-35](), [aisuite/providers/openai_provider.py:1-51]()

---

# Page: Python Functions as Tools

# Python Functions as Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/mcp/__init__.py](aisuite/mcp/__init__.py)
- [aisuite/mcp/tool_wrapper.py](aisuite/mcp/tool_wrapper.py)
- [aisuite/utils/tools.py](aisuite/utils/tools.py)
- [examples/tool_calling_abstraction.ipynb](examples/tool_calling_abstraction.ipynb)
- [tests/utils/test_mcp_memory_integration.py](tests/utils/test_mcp_memory_integration.py)
- [tests/utils/test_tools_mcp_schema.py](tests/utils/test_tools_mcp_schema.py)

</details>



**Purpose**: This document explains how to define tools for LLM function calling using Python functions with type annotations and docstrings. It covers the requirements for function signatures, how the `Tools` class introspects functions to generate schemas, and the validation/execution flow.

**Scope**: This page focuses on defining tools as Python functions. For using these tools with automatic multi-turn execution, see [Automatic Multi-Turn Execution](#6.3). For manual tool handling, see [Manual Tool Handling](#6.4). For MCP-based tools, see [MCP Integration](#7).

---

## Overview

The `aisuite` tool system allows developers to pass Python functions directly to the `tools` parameter instead of manually writing OpenAI function schemas. The `Tools` class automatically introspects function signatures, extracts type annotations and docstrings, and generates the necessary JSON schemas for LLM function calling.

**Key Benefits**:
- No manual JSON schema writing.
- Type-safe parameter validation via Pydantic.
- Automatic parameter description extraction from docstrings.
- Support for required and optional parameters.

Sources: [aisuite/utils/tools.py:39-371](), [examples/tool_calling_abstraction.ipynb:239-245]()

---

## Function Definition Requirements

To use a Python function as a tool, it must meet these requirements:

| Requirement | Description | Why Needed |
|------------|-------------|------------|
| **Type annotations** | All parameters must have type hints | Required for schema generation |
| **Docstring** | Function docstring (optional but recommended) | Becomes the tool description shown to the LLM |
| **Parameter descriptions** | In docstring (optional) | Provides context to the LLM about each parameter |
| **No `*args` or `**kwargs`** | Parameters must be explicit | Cannot introspect variable arguments |

### Type Annotation Requirement

All parameters **must** have type annotations. The introspection process will raise a `TypeError` if annotations are missing:

```python
# ❌ This will fail - no type annotation
def bad_tool(location):
    return "Weather data"

# ✅ This works - has type annotation
def good_tool(location: str):
    return "Weather data"
```

The check is performed during signature inference at [aisuite/utils/tools.py:210-214]().

Sources: [aisuite/utils/tools.py:191-238]()

---

## Basic Function Definition

Here's a minimal example of a function that can be used as a tool:

```python
def will_it_rain(location: str, time_of_day: str):
    """Check if it will rain in a location at a given time today.
    
    Args:
        location (str): Name of the city
        time_of_day (str): Time of the day in HH:MM format.
    """
    return "YES"
```

This function demonstrates:
1. **Function name** (`will_it_rain`) - becomes the tool name.
2. **Type annotations** (`str`) - used for schema generation.
3. **Docstring** - becomes the tool description.
4. **Parameter descriptions** - parsed from the `Args` section.

Sources: [examples/tool_calling_abstraction.ipynb:47-54]()

---

## Supported Type Annotations

The following Python types are supported and mapped to JSON Schema types:

| Python Type | JSON Schema Type | Example |
|------------|------------------|---------|
| `str` | `"string"` | `name: str` |
| `int` | `"integer"` | `age: int` |
| `float` | `"number"` | `temperature: float` |
| `bool` | `"boolean"` | `active: bool` |
| `Enum` | `"string"` with `enum` | `status: Status` |
| `Optional[T]` | Type `T` (not required) | `count: Optional[int]` |

The basic type mapping is defined at [aisuite/utils/tools.py:141]().

### Enum Support

Enum types are automatically detected and converted to JSON Schema enums. The `Tools` class checks for the `__members__` attribute to identify enums and extracts their values.

The enum handling logic is located at [aisuite/utils/tools.py:151-167]().

Sources: [aisuite/utils/tools.py:141-172]()

---

## Docstring Parsing

The `Tools` class uses the `docstring_parser` library to extract function and parameter descriptions. It supports standard docstring formats (Google, NumPy, reStructuredText).

### Function Description

The main function docstring becomes the tool description shown to the LLM. The parsed description is extracted at [aisuite/utils/tools.py:203-207]().

### Parameter Descriptions

Parameter descriptions are extracted from the `Args:` section of the docstring. The parameter extraction is handled at [aisuite/utils/tools.py:116-132]().

Sources: [aisuite/utils/tools.py:116-132](), [aisuite/utils/tools.py:191-238]()

---

## Required vs Optional Parameters

Parameters with default values are treated as optional, while parameters without defaults are required.

```python
def create_user(name: str, age: int = 25, email: Optional[str] = None):
    """Create a new user.
    
    Args:
        name: User's full name (required)
        age: User's age (optional, defaults to 25)
        email: User's email address (optional)
    """
    return {"name": name, "age": age, "email": email}
```

The required field determination logic is at [aisuite/utils/tools.py:108-112]().

Sources: [aisuite/utils/tools.py:108-112](), [aisuite/utils/tools.py:191-238]()

---

## Introspection and Schema Generation Flow

The following diagram shows how a Python function is transformed into an OpenAI function schema:

**Title: Function to Tool Specification Data Flow**
```mermaid
graph TB
    subgraph "Input_Space"
        PyFunc["Python Function<br/>(with type hints & docstring)"]
    end
    
    subgraph "aisuite.utils.tools.Tools"
        AddTool["_add_tool()"]
        InferSig["__infer_from_signature()"]
        InspectSig["inspect.signature()"]
        ParseDoc["docstring_parser.parse()"]
        ExtractDesc["__extract_param_descriptions()"]
        CreateModel["create_model()<br/>(Pydantic)"]
        ConvertSpec["_convert_to_tool_spec()"]
    end
    
    subgraph "Code_Entities"
        Signature["inspect.Signature"]
        ParamDesc["Dict[str, str]"]
        PydanticModel["pydantic.BaseModel"]
        ToolSpec["Dict[str, Any]"]
    end
    
    subgraph "Output_Space"
        OpenAIFormat["OpenAI Tool Schema<br/>{type: 'function', ...}"]
    end
    
    PyFunc --> AddTool
    AddTool --> InferSig
    
    InferSig --> InspectSig
    InferSig --> ExtractDesc
    
    InspectSig --> Signature
    ExtractDesc --> ParseDoc
    ParseDoc --> ParamDesc
    
    Signature --> CreateModel
    ParamDesc --> CreateModel
    CreateModel --> PydanticModel
    
    PydanticModel --> ConvertSpec
    ConvertSpec --> ToolSpec
    
    ToolSpec --> OpenAIFormat
```

**Process Steps**:

1. **`_add_tool()`**: Registers the function and metadata at [aisuite/utils/tools.py:84-109]().
2. **`__infer_from_signature()`**: Extracts signature information and docstrings at [aisuite/utils/tools.py:191-238]().
3. **`inspect.signature()`**: Python's built-in introspection to get parameters.
4. **`docstring_parser.parse()`**: Parses docstring for descriptions.
5. **`create_model()`**: Creates a Pydantic model dynamically for validation at [aisuite/utils/tools.py:230]().
6. **`_convert_to_tool_spec()`**: Converts the Pydantic model to a unified tool specification at [aisuite/utils/tools.py:137-189]().
7. **`__convert_to_openai_format()`**: Wraps the spec in the format expected by OpenAI at [aisuite/utils/tools.py:240-245]().

Sources: [aisuite/utils/tools.py:84-245]()

---

## Type Mapping and Schema Conversion

This diagram shows the detailed type mapping from Python annotations to JSON Schema:

**Title: Type Annotation Conversion Mapping**
```mermaid
graph LR
    subgraph "Python_Types"
        StrType["str"]
        IntType["int"]
        FloatType["float"]
        BoolType["bool"]
        EnumType["enum.Enum"]
        OptionalType["typing.Optional[T]"]
    end
    
    subgraph "aisuite.utils.tools.Tools_Methods"
        TypeMapping["type_mapping dict"]
        UnwrapOpt["_unwrap_optional()"]
        EnumCheck["hasattr(__members__)"]
    end
    
    subgraph "JSON_Schema_Space"
        StringSchema["{type: 'string'}"]
        IntegerSchema["{type: 'integer'}"]
        NumberSchema["{type: 'number'}"]
        BooleanSchema["{type: 'boolean'}"]
        EnumSchema["{type: 'string', enum: [...]}"]
        OptionalSchema["Not in 'required' array"]
    end
    
    StrType --> TypeMapping --> StringSchema
    IntType --> TypeMapping --> IntegerSchema
    FloatType --> TypeMapping --> NumberSchema
    BoolType --> TypeMapping --> BooleanSchema
    
    EnumType --> EnumCheck --> EnumSchema
    OptionalType --> UnwrapOpt --> OptionalSchema
```

**Key Processing Functions**:

- **`type_mapping`**: Maps basic Python types to JSON Schema types at [aisuite/utils/tools.py:141]().
- **`_unwrap_optional()`**: Extracts the base type from `Optional[T]` at [aisuite/utils/tools.py:117-134]().
- **Enum detection**: Checks for the `__members__` attribute to handle enumeration values at [aisuite/utils/tools.py:151-167]().

Sources: [aisuite/utils/tools.py:117-189]()

---

## Tool Registration and Storage

The `Tools` class maintains an internal registry of tools. Each registered tool entry contains the original function, the generated Pydantic model, and the tool specification.

This structure is created during registration at [aisuite/utils/tools.py:103-108]().

Sources: [aisuite/utils/tools.py:103-108]()

---

## Tool Execution with Validation

When the LLM calls a tool, the execution flow includes Pydantic validation to ensure the arguments match the expected types.

**Title: Tool Execution and Validation Sequence**
```mermaid
sequenceDiagram
    participant LLM as "LLM Response"
    participant Execute as "execute_tool()"
    participant ToolsDict as "_tools Registry"
    participant Pydantic as "Pydantic Model"
    participant Function as "Python Function"
    
    LLM->>Execute: tool_calls list
    Execute->>Execute: Parse tool_name & arguments
    Execute->>ToolsDict: Get tool by name
    ToolsDict-->>Execute: {function, param_model, spec}
    
    Execute->>Pydantic: Validate arguments
    alt Validation Success
        Pydantic-->>Execute: Validated args
        Execute->>Function: Call with validated args
        Function-->>Execute: Result
        Execute-->>LLM: Formatted result message
    else Validation Error
        Pydantic-->>Execute: ValidationError
        Execute-->>LLM: ValueError with error details
    end
```

The execution implementation is located at [aisuite/utils/tools.py:316-370]().

Sources: [aisuite/utils/tools.py:316-370]()

---

## MCP Schema Preservation

For tools originating from the Model Context Protocol (MCP), `aisuite` provides specialized handling to prevent lossy conversion. If a function has a `__mcp_input_schema__` attribute (provided by `MCPToolWrapper`), the `Tools` class uses it directly.

- **`_convert_mcp_schema_to_tool_spec()`**: Maps MCP schemas directly to the internal spec at [aisuite/utils/tools.py:247-269]().
- **`_create_pydantic_model_from_mcp_schema()`**: Generates validation models from raw JSON schemas at [aisuite/utils/tools.py:271-314]().

This ensures that complex nested objects and arrays from MCP servers (like the memory server) are correctly represented in the LLM tool call.

Sources: [aisuite/utils/tools.py:89-93](), [aisuite/mcp/tool_wrapper.py:72-75](), [tests/utils/test_mcp_memory_integration.py:20-48]()

---

## Best Practices

1.  **Always Use Type Annotations**: Essential for the introspection engine at [aisuite/utils/tools.py:210-214]().
2.  **Descriptive Docstrings**: Used as the primary source of context for the LLM [aisuite/utils/tools.py:203-207]().
3.  **Use Enums for Constraints**: Helps the LLM choose from valid options [aisuite/utils/tools.py:151-167]().
4.  **Handle Optional Parameters**: Use default values to signal optionality to the schema generator [aisuite/utils/tools.py:108-112]().

Sources: [aisuite/utils/tools.py:1-371]()

---

# Page: Automatic Multi-Turn Execution

# Automatic Multi-Turn Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [tests/client/test_manual_tool_calling.py](tests/client/test_manual_tool_calling.py)

</details>



This document details the automatic tool execution loop enabled by the `max_turns` parameter in aisuite's chat completions API. When `max_turns` is specified, aisuite automatically handles the iterative process of executing LLM-requested tools and sending results back to the model, eliminating the need for manual tool execution management.

For information about defining tools using Python functions, see [Python Functions as Tools](6.2). For manual tool handling without automatic execution, see [Manual Tool Handling](6.4). For a general overview of tool calling concepts, see [Tool Calling Overview](6.1).

---

## Overview

Automatic multi-turn execution transforms a single `chat.completions.create()` call into an agentic loop that continues until the LLM completes its task or the turn limit is reached. This mode is activated when both the `tools` parameter (containing callable Python functions or MCP tools) and the `max_turns` parameter are provided.

The system handles:
- Validating and converting callable tools to OpenAI function schemas.
- Detecting tool calls in LLM responses.
- Executing tools (Python functions or MCP calls).
- Formatting tool results.
- Appending tool interactions to conversation history.
- Iterating until completion or turn limit.

Sources: [aisuite/client.py:211-291](), [aisuite/client.py:329-351]()

---

## Activation and Entry Point

When both `tools` and `max_turns` are present in a call to `Completions.create()`, the method routes execution to `_tool_runner()` instead of making a single provider API call.

```python
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "Check weather and plan picnic"}],
    tools=[will_it_rain, send_email],  # Callable functions
    max_turns=5  # Enables automatic execution
)
```

### Routing Logic in Code

The `Completions.create` method performs the following check to decide between manual and automatic execution:

```python
# aisuite/client.py:343-351
if max_turns is not None and tools is not None:
    # Use tool runner for automatic execution
    return self._tool_runner(
        provider,
        model_name,
        messages,
        tools,
        max_turns,
        **kwargs,
    )
```

Sources: [aisuite/client.py:343-351]()

---

## Execution Flow Architecture

The following diagram bridges the high-level logic to the specific code entities involved in the execution loop.

### System Logic to Code Entity Mapping
```mermaid
graph TB
    create["Completions.create()"]
    check_params{"max_turns != None<br/>AND<br/>tools != None?"}
    tool_runner["Completions._tool_runner()"]
    single_call["provider.chat_completions_create()"]
    
    create --> check_params
    check_params -->|"Yes"| tool_runner
    check_params -->|"No"| single_call
    
    subgraph "aisuite/client.py: _tool_runner Loop"
        init["Initialize:<br/>turns = 0<br/>intermediate_responses = []<br/>intermediate_messages = []"]
        loop_check{"turns < max_turns?"}
        api_call["provider.chat_completions_create()"]
        store_response["Store response in<br/>intermediate_responses"]
        check_tools{"tool_calls present<br/>in response?"}
        execute["Tools.execute_tool()"]
        append["Append tool messages<br/>to messages list"]
        increment["turns += 1"]
        finalize["Set intermediate data<br/>on final response"]
        
        tool_runner --> init
        init --> loop_check
        loop_check -->|"Yes"| api_call
        loop_check -->|"No"| finalize
        api_call --> store_response
        store_response --> check_tools
        check_tools -->|"Yes"| execute
        check_tools -->|"No"| finalize
        execute --> append
        append --> increment
        increment --> loop_check
    end
    
    finalize --> return_response["Return Message object"]
    single_call --> return_single["Return Message object"]
```

Sources: [aisuite/client.py:211-291](), [aisuite/client.py:329-351]()

---

## The _tool_runner Method

The `_tool_runner()` method at `[aisuite/client.py:211-291]()` implements the core execution loop.

### Tool Validation and Conversion
Before starting the loop, the method converts the provided `tools` (which can be a list of callables or an MCP configuration) into a `Tools` instance.

```python
# aisuite/client.py:235-243
if isinstance(tools, Tools):
    tools_instance = tools
    kwargs["tools"] = tools_instance.tools()
else:
    # Check if passed tools are callable
    if not all(callable(tool) for tool in tools):
        raise ValueError("One or more tools is not callable")
    tools_instance = Tools(tools)
    kwargs["tools"] = tools_instance.tools()
```

### State Tracking
The loop maintains internal state to provide a complete audit trail of the execution:

| Variable | Type | Purpose |
|----------|------|---------|
| `intermediate_responses` | `list` | Every raw response from the provider during the loop. |
| `intermediate_messages` | `list` | A flat list of all messages exchanged (system, user, assistant, tool). |
| `turns` | `int` | Current iteration count against `max_turns`. |

Sources: [aisuite/client.py:245-247](), [aisuite/client.py:211-291]()

---

## Iterative Loop Mechanics

### Sequential Interaction Diagram
This diagram illustrates the data flow between the `Client`, the `Provider` implementation, and the `Tools` execution utility.

```mermaid
sequenceDiagram
    participant TR as Completions._tool_runner
    participant P as Provider (e.g., OpenaiProvider)
    participant T as Tools (aisuite/utils/tools.py)
    participant F as Python Function / MCP
    
    Note over TR: Start Loop (turns=0)
    
    loop while turns < max_turns
        TR->>P: chat_completions_create(model, messages, tools=...)
        P-->>TR: Return response (with tool_calls)
        
        TR->>TR: Store response in intermediate_responses
        TR->>TR: Append assistant message to messages
        
        alt tool_calls present
            TR->>T: execute_tool(tool_calls)
            T->>F: Call target function
            F-->>T: Return result
            T-->>TR: Return tool_messages
            TR->>TR: Append tool_messages to messages
            TR->>TR: turns += 1
        else No tool_calls
            Note over TR: Task Complete
            TR->>TR: break loop
        end
    end
    
    TR->>TR: Attach intermediate_responses to final response
    TR-->>TR: Return final response
```

Sources: [aisuite/client.py:249-291](), [aisuite/providers/openai_provider.py:39-51](), [aisuite/utils/tools.py:108-144]()

### Thinking Content Extraction
Inside the loop, `aisuite` processes the response content to separate reasoning from output. It looks for `<thinking>` tags (often used by models like Claude or specialized reasoning models).

```python
# aisuite/client.py:252
# Process <thinking> tags if present
message = response.choices[0].message
content = message.content or ""
if "<thinking>" in content and "</thinking>" in content:
    thinking = content.split("<thinking>")[1].split("</thinking>")[0].strip()
    message.reasoning_content = thinking
    message.content = content.replace(f"<thinking>{thinking}</thinking>", "").strip()
```

Sources: [aisuite/client.py:252](), [aisuite/client.py:183-209]()

---

## Accessing Intermediate Data

When the loop finishes, the final `Message` object returned by `create()` contains additional attributes that allow inspection of the multi-turn process.

| Attribute | Description |
|-----------|-------------|
| `response.choices[0].message.intermediate_responses` | The list of all provider responses during the turns. |
| `response.choices[0].message.intermediate_messages` | The full history of the conversation including tool outputs. |

### Example: Inspecting Tool History

```python
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=messages,
    tools=[get_weather],
    max_turns=5
)

# Access the audit trail
for msg in response.choices[0].message.intermediate_messages:
    if msg.role == "tool":
        print(f"Tool {msg.name} returned: {msg.content}")
```

Sources: [aisuite/client.py:289-291](), [aisuite/framework/message.py:26-34]()

---

## Error Handling

If a tool execution fails (e.g., a Python function raises an exception), the exception propagates out of the `_tool_runner` loop. Developers should wrap the `create` call in a try-except block to handle tool-level errors.

```python
try:
    response = client.chat.completions.create(
        model="openai:gpt-4o",
        messages=messages,
        tools=[risky_function],
        max_turns=3
    )
except Exception as e:
    # This catches errors from risky_function or provider API failures
    print(f"Execution failed: {e}")
```

Sources: [aisuite/client.py:211-291](), [aisuite/providers/openai_provider.py:50-51]()

---

# Page: Manual Tool Handling

# Manual Tool Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/framework/choice.py](aisuite/framework/choice.py)
- [aisuite/framework/provider_interface.py](aisuite/framework/provider_interface.py)
- [examples/DeepseekPost.ipynb](examples/DeepseekPost.ipynb)
- [examples/aisuite_tool_abstraction.ipynb](examples/aisuite_tool_abstraction.ipynb)
- [tests/client/test_manual_tool_calling.py](tests/client/test_manual_tool_calling.py)
- [tests/providers/test_azure_provider.py](tests/providers/test_azure_provider.py)
- [tests/utils/test_tool_manager.py](tests/utils/test_tool_manager.py)

</details>



## Purpose and Scope

This document explains how to use **manual tool handling mode** in aisuite, where the user maintains complete control over the tool execution flow. In this mode, tools are passed as JSON schemas, the LLM provides tool call requests, and the user manually executes these tools and sends results back to the model.

For automatic tool execution where aisuite handles the execution loop, see [6.3 Automatic Multi-Turn Execution](). For defining tools using Python functions, see [6.2 Python Functions as Tools]().

---

## Overview

Manual tool handling is the **default behavior** when the `max_turns` parameter is **not specified** in `client.chat.completions.create()`. This mode is critical for applications that require fine-grained control over tool execution, such as custom validation, human-in-the-loop approvals, or complex error recovery.

The high-level flow consists of:
1. Providing tool specifications (JSON schemas) to the `create` method.
2. Checking the `finish_reason` or the presence of `tool_calls` in the response.
3. Parsing the tool arguments and executing the corresponding logic.
4. Appending the tool result messages to the conversation history.
5. Making a follow-up request to the LLM with the results.

**Sources:** [tests/client/test_manual_tool_calling.py:1-7](), [tests/client/test_manual_tool_calling.py:37-45]()

---

## Implementation and Data Flow

In manual mode, the `Client` ensures that tool definitions are passed directly to the provider. A key distinction from automatic mode is that when `max_turns` is absent, the `tools` parameter is preserved in the `kwargs` passed to the provider's `chat_completions_create` method.

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant App [User Application]
    participant Client [aisuite.Client]
    participant Provider [Provider Implementation]
    participant LLM [Model Service]
    
    App->>Client: "chat.completions.create(model, messages, tools=[...])"
    Note over Client: No max_turns detected
    Client->>Provider: "chat_completions_create(messages, tools=tools, ...)"
    Provider->>LLM: "API Request with Tools"
    LLM-->>Provider: "Response (finish_reason='tool_calls')"
    Provider-->>Client: "ChatCompletionResponse"
    Client-->>App: "response.choices[0].message.tool_calls"
    
    Note over App: App parses tool_calls and executes local code
    
    App->>App: "result = my_local_function(**args)"
    
    App->>Client: "chat.completions.create(model, messages + tool_results)"
    Client->>Provider: "chat_completions_create(...)"
    Provider->>LLM: "API Request with Results"
    LLM-->>App: "Final Assistant Response"
```

**Sources:** [tests/client/test_manual_tool_calling.py:37-89](), [aisuite/framework/choice.py:5-16]()

---

## Tool Specification and Conversion

While manual mode often uses raw JSON schemas (OpenAI format), `aisuite` also supports passing Python callables in manual mode. When a callable is passed without `max_turns`, the framework automatically converts the function signature into an OpenAI-compliant schema before sending it to the provider.

### System Mapping: Natural Language to Code Entity

The following diagram bridges the conceptual "Tool" to the specific code entities involved in schema generation and response handling.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Desc["Function Description: 'Get current time'"]
        NL_Params["Parameter: 'location' (string)"]
    end

    subgraph "Code Entity Space"
        Func["Python function: get_current_time()"]
        ToolMgr["aisuite.utils.tools.Tools"]
        Spec["OpenAI Tool Spec (Dict)"]
        TC["ChatCompletionMessageToolCall"]
    end

    NL_Desc -.->|Docstring| Func
    NL_Params -.->|Type Annotation| Func
    Func -->|Signature Inference| ToolMgr
    ToolMgr -->|Generates| Spec
    Spec -->|Passed to Provider| TC
```

**Sources:** [tests/client/test_manual_tool_calling.py:141-167](), [tests/utils/test_tool_manager.py:82-118]()

---

## Handling the Response

When the LLM triggers a tool, the `aisuite` framework returns a `ChatCompletionResponse` where the `Choice` object contains the `tool_calls`.

### Choice and Message Structure

| Code Entity | Property | Role |
| :--- | :--- | :--- |
| `Choice` | `finish_reason` | Set to `"tool_calls"` when tools are requested. |
| `Message` | `tool_calls` | A list of `ChatCompletionMessageToolCall` objects. |
| `ChatCompletionMessageToolCall` | `id` | Unique identifier used to link the result back to the call. |
| `ChatCompletionMessageToolCall` | `function.name` | The name of the function the LLM wants to execute. |
| `ChatCompletionMessageToolCall` | `function.arguments` | A JSON string of arguments generated by the LLM. |

**Sources:** [aisuite/framework/choice.py:5-16](), [tests/providers/test_azure_provider.py:54-89]()

---

## Manual Execution Example

In manual mode, the user is responsible for the execution logic. This involves iterating through the `tool_calls` and constructing new messages with the `role: "tool"`.

### Implementation Detail: The Tools Utility
The `Tools` class in `aisuite.utils.tools` can be used manually to validate and execute calls if the user has registered their functions with it.

```python
from aisuite.utils.tools import Tools

# 1. Setup tool manager
tool_manager = Tools()
tool_manager._add_tool(get_current_temperature)

# 2. Get response from LLM
response = client.chat.completions.create(model="...", messages=messages, tools=tool_manager.tools())

# 3. Manual Loop
if response.choices[0].finish_reason == "tool_calls":
    for tool_call in response.choices[0].message.tool_calls:
        # execute_tool handles JSON parsing and parameter validation
        result, result_message = tool_manager.execute_tool(tool_call)
        messages.append(result_message)
```

**Sources:** [tests/utils/test_tool_manager.py:124-143](), [tests/client/test_manual_tool_calling.py:18-33]()

---

## Key Differences in Framework Behavior

The framework's internal routing changes based on the presence of `max_turns`.

| Feature | Manual Mode (`max_turns=None`) | Auto Mode (`max_turns > 0`) |
| :--- | :--- | :--- |
| **Tool Parameter** | Passed to provider `kwargs`. | Popped from `kwargs`; handled by `_tool_runner`. |
| **Response Type** | Returns immediate response from Provider. | Returns final response after N turns. |
| **Tool Execution** | Responsibility of the User. | Responsibility of `aisuite.Client`. |
| **Tool Definitions** | Can be JSON Dicts or Callables. | Usually Callables (to allow execution). |

**Sources:** [tests/client/test_manual_tool_calling.py:37-89](), [tests/client/test_manual_tool_calling.py:90-140]()

---

## Summary Table: Manual Tool Handling Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| `Client` | `aisuite/client.py` | Entry point for chat completion requests. |
| `Choice` | `aisuite/framework/choice.py` | Holds `finish_reason` and the assistant `Message`. |
| `Tools` | `aisuite/utils/tools.py` | Utility for converting functions to schemas and executing them. |
| `Provider` | `aisuite/framework/provider_interface.py` | Interface implemented by specific backends (OpenAI, Azure, etc.). |

**Sources:** [aisuite/framework/choice.py:1-16](), [aisuite/framework/provider_interface.py:5-27](), [tests/utils/test_tool_manager.py:4-43]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/mcp/__init__.py](aisuite/mcp/__init__.py)
- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [aisuite/mcp/tool_wrapper.py](aisuite/mcp/tool_wrapper.py)
- [aisuite/utils/tools.py](aisuite/utils/tools.py)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)
- [tests/utils/test_mcp_memory_integration.py](tests/utils/test_mcp_memory_integration.py)
- [tests/utils/test_tools_mcp_schema.py](tests/utils/test_tools_mcp_schema.py)

</details>



## Purpose and Scope

This page documents aisuite's integration with the Model Context Protocol (MCP), which enables AI models to access external tools and data sources through standardized MCP servers. It covers the `MCPClient` class, transport mechanisms (stdio and HTTP), configuration patterns, and integration with aisuite's tool system.

For general tool calling concepts and automatic execution, see [Tool Calling](#6). For provider-specific details, see [Providers](#9).

---

## What is MCP

The Model Context Protocol (MCP) is a standardized protocol that allows AI applications to connect to external tools, data sources, and services. MCP servers expose tools with JSON Schema definitions that can be called by AI models during conversations.

**Key Benefits:**
- **Standardized Interface**: All MCP servers follow the same protocol, regardless of implementation.
- **Language Agnostic**: MCP servers can be written in any language (Node.js, Python, Go, etc.).
- **Multiple Transports**: Supports both stdio (subprocess) and HTTP transports.
- **Rich Ecosystem**: Community-maintained servers for filesystems, databases, APIs, and more.

Sources: [aisuite/mcp/client.py:4-6](), [tests/mcp/README.md:3-4]()

---

## Architecture Overview

The following diagram shows how MCP integration bridges the gap between high-level user requests and low-level protocol communication.

### System Flow: Natural Language to Code Execution

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Read test.txt using filesystem'"]
    end

    subgraph "aisuite Code Entity Space"
        Client["aisuite.Client"]
        ToolsClass["aisuite.utils.tools.Tools"]
        MCPClientClass["aisuite.mcp.client.MCPClient"]
        Wrapper["aisuite.mcp.tool_wrapper.MCPToolWrapper"]
    end

    subgraph "Transport & External Space"
        Stdio["mcp.client.stdio.stdio_client"]
        HTTP["httpx.AsyncClient"]
        Server["MCP Server (e.g. server-filesystem)"]
    end

    UserQuery --> Client
    Client --> ToolsClass
    ToolsClass --> Wrapper
    Wrapper -- "call_tool()" --> MCPClientClass
    MCPClientClass -- "stdio" --> Stdio
    MCPClientClass -- "http" --> HTTP
    Stdio --> Server
    HTTP --> Server
```

**Key Components:**
- **`MCPClient`**: Main class for connecting to MCP servers and managing tools [aisuite/mcp/client.py:34]().
- **`MCPToolWrapper`**: Wraps MCP tools as Python callables with preserved JSON Schema [aisuite/mcp/tool_wrapper.py:19]().
- **Transport Layer**: Handles stdio (subprocess) or HTTP (JSON-RPC + SSE) communication [aisuite/mcp/client.py:97-104]().

Sources: [aisuite/mcp/client.py:34-65](), [aisuite/mcp/tool_wrapper.py:19-36](), [aisuite/utils/tools.py:39-46]()

---

## MCPClient Class

The `MCPClient` class is the primary interface for MCP integration. It manages connections, discovers tools, and executes tool calls.

### Basic Usage

```python
from aisuite.mcp import MCPClient
import aisuite as ai

# Connect to MCP server via stdio
mcp = MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/path"]
)

# Use with aisuite
client = ai.Client()
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "List files"}],
    tools=mcp.get_callable_tools(),
    max_turns=2
)
mcp.close()
```

### Key Methods

| Method | Description | File Reference |
|--------|-------------|----------------|
| `__init__` | Connect to stdio or HTTP MCP server | [aisuite/mcp/client.py:67-96]() |
| `from_config` | Create client from configuration dictionary | [aisuite/mcp/client.py:137-190]() |
| `get_callable_tools` | Get tools as Python callables | [aisuite/mcp/client.py:545-593]() |
| `call_tool` | Execute tool call via the protocol | [aisuite/mcp/client.py:616-649]() |
| `close` | Close connection and cleanup resources | [aisuite/mcp/client.py:715-737]() |

Sources: [aisuite/mcp/client.py:34-789]()

---

## Transport Types

### stdio Transport (Subprocess)

The stdio transport launches an MCP server as a subprocess and communicates via standard input/output.

```mermaid
graph LR
    subgraph "aisuite Process"
        MCPClient["MCPClient"]
        Params["StdioServerParameters"]
    end
    subgraph "OS Level"
        PipeIn["stdin"]
        PipeOut["stdout"]
    end
    subgraph "Server Process"
        Server["MCP Server Subprocess"]
    end

    MCPClient --> Params
    Params -- "spawn" --> Server
    MCPClient -- "JSON-RPC" --> PipeIn
    PipeIn --> Server
    Server --> PipeOut
    PipeOut -- "JSON-RPC" --> MCPClient
```

**Configuration:**
The `command` and `args` parameters are used for stdio transport [aisuite/mcp/client.py:108-113]().

### HTTP Transport (JSON-RPC + SSE)

The HTTP transport connects to remote MCP servers via HTTP, supporting JSON-RPC 2.0 for requests and Server-Sent Events (SSE) for streaming responses.

**Key Features:**
- **`server_url`**: The base URL of the MCP server [aisuite/mcp/client.py:120]().
- **`headers`**: Optional headers for authentication (e.g., Bearer tokens) [aisuite/mcp/client.py:121]().
- **SSE Support**: Handles `text/event-stream` for protocol responses [aisuite/mcp/client.py:426-445]().

Sources: [aisuite/mcp/client.py:119-128](), [aisuite/mcp/client.py:374-456](), [tests/mcp/test_http_transport.py:16-132]()

---

## Configuration Methods

### Config Dictionary Format

Users can pass raw dictionaries to the `tools` parameter. aisuite validates these using `validate_mcp_config` [aisuite/mcp/config.py:49]().

| Field | Type | Description |
|-------|------|-------------|
| `type` | `"mcp"` | Identifies the tool as MCP [aisuite/mcp/config.py:15]() |
| `name` | `str` | Name for the server/prefix [aisuite/mcp/config.py:16]() |
| `command` | `str` | stdio command [aisuite/mcp/config.py:19]() |
| `server_url`| `str` | HTTP endpoint [aisuite/mcp/config.py:25]() |

Sources: [aisuite/mcp/config.py:11-40](), [aisuite/mcp/client.py:137-170]()

---

## Tool Discovery and Execution

### MCP Schema Preservation

A critical feature of the integration is preserving the original JSON Schema from the MCP server. The `MCPToolWrapper` stores this in `__mcp_input_schema__` [aisuite/mcp/tool_wrapper.py:75]().

The `Tools` class in `aisuite/utils/tools.py` checks for this attribute to avoid lossy conversion when sending schemas to LLM providers like OpenAI [aisuite/utils/tools.py:89-93]().

### Complex Schema Support
The system correctly handles nested objects and arrays (e.g., `List[dict]`) which are common in MCP servers like the Knowledge Graph memory server [tests/mcp/test_mcp_memory_integration.py:20-48]().

Sources: [aisuite/mcp/tool_wrapper.py:38-76](), [aisuite/utils/tools.py:84-108](), [tests/utils/test_tools_mcp_schema.py:26-49]()

---

## Error Handling and Lifecycle

- **Automatic Cleanup**: Using the `MCPClient` as a context manager ensures the server process is terminated [aisuite/mcp/client.py:764-778]().
- **Import Errors**: The client provides helpful messages if the `mcp` or `httpx` packages are missing [aisuite/mcp/client.py:18-28]().
- **Validation**: The `validate_mcp_config` function ensures that either `command` or `server_url` is provided, but not both [aisuite/mcp/config.py:99-103]().

Sources: [aisuite/mcp/client.py:715-778](), [aisuite/mcp/config.py:49-150]()

---

## Child Pages

- [MCP Overview](#7.1) — Detailed introduction to MCP concepts and aisuite's role.
- [MCP Configuration](#7.2) — Deep dive into the `MCPConfig` TypedDict and client instantiation.
- [stdio Transport](#7.3) — Subprocess management, `StdioServerParameters`, and local server examples.
- [HTTP Transport](#7.4) — SSE streaming, JSON-RPC implementation, and `httpx` integration.
- [Using MCP Tools](#7.5) — Tool prefixing, filtering, and mixing with Python functions.

---

# Page: MCP Overview

# MCP Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)

</details>



## Purpose and Scope

This page introduces the Model Context Protocol (MCP) and explains how aisuite integrates with it to enable LLMs to access external tools and data sources. MCP provides a standardized interface for connecting AI applications to external capabilities, from filesystem operations to web search and database access.

For implementation details, see [MCP Configuration](#7.2), [stdio Transport](#7.3), and [HTTP Transport](#7.4). For usage patterns, see [Using MCP Tools](#7.5).

---

## What is MCP?

**Model Context Protocol (MCP)** is a standardized protocol that allows AI applications to securely connect to external data sources and tools. It defines how clients (AI applications) communicate with servers (tool providers) to:

- **Discover available tools**: Query what capabilities a server provides.
- **Execute tool calls**: Send requests with arguments and receive results.
- **Access resources**: Read files, query databases, fetch web content.
- **Receive prompts**: Use server-provided prompt templates.

MCP servers expose tools through a JSON-RPC-based protocol, which aisuite wraps into Python callables that work seamlessly with its existing tool system. The protocol specification is maintained at https://modelcontextprotocol.io.

**Sources:** [README.md:211-214](), [aisuite/mcp/client.py:34-65]()

---

## Why MCP with aisuite?

MCP integration in aisuite provides several key benefits:

| Benefit | Description |
|---------|-------------|
| **Standardized Access** | Single protocol to connect to diverse tools (filesystems, APIs, databases). |
| **No Boilerplate** | MCP tools work like Python functions—no manual schema writing required. |
| **Provider Agnostic** | Same MCP tools work across OpenAI, Anthropic, Google, and other providers. |
| **Composability** | Mix MCP tools with Python functions in the same tool list. |
| **Production Ready** | Supports both `stdio` (local) and `HTTP` (remote) transports for different deployment scenarios. |

Instead of writing custom integrations for each external service, developers connect to MCP servers and aisuite handles schema conversion, validation, and execution automatically.

**Sources:** [README.md:43-45](), [docs/agents-quickstart.md:95-98](), [aisuite/mcp/client.py:42-57]()

---

## Architecture Overview

### MCP Client Integration

The following diagram bridges the Natural Language space (User requests) to the Code Entity space by showing how `MCPClient` and `MCPToolWrapper` interact with the core `aisuite.Client`.

**Title: MCP Integration Flow**
```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Code"]
        AisuiteClient["aisuite.Client"]
        Messages["messages list"]
        ToolsParam["tools parameter"]
    end
    
    subgraph "MCP Integration Layer"
        MCPClient["MCPClient<br/>(aisuite/mcp/client.py)"]
        GetCallableTools["get_callable_tools()"]
        MCPToolWrapper["create_mcp_tool_wrapper<br/>(aisuite/mcp/tool_wrapper.py)"]
        ListTools["list_tools()"]
        CallTool["call_tool()"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["stdio_client<br/>(mcp.client.stdio)"]
        HTTPTransport["httpx.AsyncClient"]
        SendHTTPRequest["_send_http_request()"]
    end
    
    subgraph "MCP Server"
        LocalServer["Local MCP Server<br/>(subprocess)"]
        RemoteServer["Remote MCP Server<br/>(HTTP endpoint)"]
    end
    
    UserCode --> AisuiteClient
    UserCode --> MCPClient
    
    MCPClient --> GetCallableTools
    GetCallableTools --> MCPToolWrapper
    MCPClient --> ListTools
    MCPClient --> CallTool
    
    MCPClient --> StdioTransport
    MCPClient --> HTTPTransport
    
    HTTPTransport --> SendHTTPRequest
    
    StdioTransport --> LocalServer
    SendHTTPRequest --> RemoteServer
    
    MCPToolWrapper --> ToolsParam
    ToolsParam --> AisuiteClient
```

The `MCPClient` class [aisuite/mcp/client.py:34-134]() serves as the bridge between aisuite's tool system and MCP servers. It handles:

1. **Connection Management**: Establishes and maintains connections to MCP servers via `stdio` or `HTTP` transport [aisuite/mcp/client.py:97-134]().
2. **Tool Discovery**: Queries servers for available tools via `list_tools()` [aisuite/mcp/client.py:181-185]().
3. **Wrapper Generation**: Creates Python callables from MCP tool schemas via `get_callable_tools()` [aisuite/mcp/client.py:192-194]().
4. **Configuration Validation**: Uses `validate_mcp_config` to ensure transport-specific fields are present [aisuite/mcp/config.py:49-103]().

**Sources:** [aisuite/mcp/client.py:1-134](), [aisuite/mcp/config.py:1-210]()

---

## Transport Types

MCP supports two transport mechanisms, each suited to different deployment scenarios.

### Transport Comparison

**Title: Transport Layer Entity Mapping**
```mermaid
graph LR
    subgraph "stdio Transport"
        StdioMCPClient["MCPClient<br/>(command='npx')"]
        ServerParams["StdioServerParameters<br/>(mcp.ClientSession)"]
        StdioClientFunc["stdio_client()"]
        Subprocess["subprocess<br/>(command + args)"]
    end
    
    subgraph "HTTP Transport"
        HTTPMCPClient["MCPClient<br/>(server_url='http://...')"]
        HTTPClient["httpx.AsyncClient"]
        JSONRPCReq["JSON-RPC Request<br/>(method: tools/call)"]
        RemoteEndpoint["Remote MCP Server<br/>(https://mcp.exa.ai/mcp)"]
    end
    
    StdioMCPClient --> ServerParams
    ServerParams --> StdioClientFunc
    StdioClientFunc --> Subprocess
    
    HTTPMCPClient --> HTTPClient
    HTTPClient --> JSONRPCReq
    JSONRPCReq --> RemoteEndpoint
```

### stdio Transport

**Use Case**: Local tools and servers running on the same machine.

- **Setup**: Spawns a subprocess with `command` and `args` [aisuite/mcp/client.py:108-113]().
- **Communication**: JSON-RPC over stdin/stdout using `stdio_client` [aisuite/mcp/client.py:15]().
- **Example**: `@modelcontextprotocol/server-filesystem` for local file operations [docs/agents-quickstart.md:109]().
- **Pros**: Low latency, no network overhead, simple local authentication.

**Sources:** [aisuite/mcp/client.py:107-118](), [docs/agents-quickstart.md:105-113]()

### HTTP Transport

**Use Case**: Remote services and cloud-hosted MCP servers.

- **Setup**: Connects to a `server_url` endpoint [aisuite/mcp/client.py:120-128]().
- **Communication**: JSON-RPC over HTTP using `httpx.AsyncClient` [aisuite/mcp/client.py:16]().
- **Authentication**: Supports custom `headers` (e.g., `Authorization: Bearer <token>`) [aisuite/mcp/client.py:121-122]().
- **Example**: Context7 (`https://mcp.context7.com/mcp`) for library documentation [tests/mcp/test_http_llm_e2e.py:14-17]().
- **Pros**: Remote access, scalable, no local installation required.

**Sources:** [aisuite/mcp/client.py:119-128](), [tests/mcp/test_http_llm_e2e.py:13-28](), [examples/mcp_http_example.py:91-123]()

---

## Integration with aisuite Tool System

### Key Components

| Component | Role | Location |
|-----------|------|----------|
| `MCPClient` | Manages connection and session with MCP server | [aisuite/mcp/client.py:34]() |
| `MCPConfig` | Typed definition for MCP tool configuration | [aisuite/mcp/config.py:11]() |
| `validate_mcp_config` | Validates required fields and auto-detects transport | [aisuite/mcp/config.py:49]() |
| `create_mcp_tool_wrapper` | Converts MCP tool schema into a Python callable | [aisuite/mcp/client.py:30]() |
| `get_callable_tools` | Convenience method to retrieve all tools from a client | [aisuite/mcp/client.py:192]() |

### Schema Conversion

MCP tools use JSON Schema for their input specifications. `aisuite` handles the conversion between these schemas and the formats required by different LLM providers (like OpenAI's tool format). This is managed internally during the `client.chat.completions.create` call when `tools` are provided.

**Sources:** [aisuite/mcp/client.py:1-65](), [aisuite/mcp/config.py:49-103]()

---

## Supported MCP Servers

`aisuite` has been tested with various MCP servers demonstrating different use cases:

### stdio-based Servers

| Server | Purpose | Tools |
|--------|---------|-------|
| `@modelcontextprotocol/server-filesystem` | Local file access | `read_file`, `write_file`, `list_directory` |

**Example Usage:**
```python
response = client.chat.completions.create(
    model="openai:gpt-4o",
    tools=[{
        "type": "mcp",
        "name": "filesystem",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"]
    }],
    max_turns=3
)
```

**Sources:** [docs/agents-quickstart.md:105-113](), [tests/mcp/test_llm_e2e.py:95-101]()

### HTTP-based Servers

| Server | Purpose | Endpoint |
|--------|---------|----------|
| **Context7** | Library documentation | `https://mcp.context7.com/mcp` |
| **Exa** | Web and code search | `https://mcp.exa.ai/mcp` |

**Sources:** [tests/mcp/test_http_llm_e2e.py:13-22](), [examples/mcp_http_example.py:45-47]()

---

## Configuration Approaches

`aisuite` supports two ways to use MCP tools:

### 1. Config Dict Format (Inline)
Pass the MCP server configuration directly in the `tools` list. This is useful for simple scripts where `aisuite` handles the client lifecycle.

```python
tools=[{
    "type": "mcp",
    "name": "weather-api",
    "server_url": "http://localhost:8000/mcp/v1",
    "timeout": 30.0
}]
```
**Sources:** [examples/mcp_http_example.py:33-50](), [aisuite/mcp/config.py:49-82]()

### 2. Explicit MCPClient
Create an `MCPClient` instance for more control, such as listing tools before calling the LLM or reusing the connection.

```python
from aisuite.mcp import MCPClient
mcp = MCPClient(server_url="http://localhost:8000/mcp/v1", name="api")
tools = mcp.get_callable_tools()
# ... use tools in client.chat.completions.create ...
mcp.close()
```
**Sources:** [aisuite/mcp/client.py:42-57](), [examples/mcp_http_example.py:62-88]()

---

# Page: MCP Configuration

# MCP Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)

</details>



This page explains how to configure MCP (Model Context Protocol) servers for use with aisuite. Configuration determines how aisuite connects to MCP servers (stdio or HTTP), which tools are exposed, and how tools are named.

For an introduction to MCP and its purpose, see [MCP Overview](#7.1). For implementation details of stdio transport, see [stdio Transport](#7.3). For HTTP transport details, see [HTTP Transport](#7.4). For examples of using MCP tools with LLMs, see [Using MCP Tools](#7.5).

---

## Configuration Approaches

aisuite provides two ways to configure MCP servers:

| Approach | Use Case | Configuration Location |
|----------|----------|----------------------|
| **Config Dictionary** | Simple, inline usage | Passed directly in `tools` parameter |
| **Explicit MCPClient** | Reusable connections, advanced control | Created separately, tools extracted |

Both approaches support identical configuration parameters and transports (stdio and HTTP).

**Sources:** [aisuite/mcp/client.py:34-65](), [examples/mcp_config_dict_example.py:153-172]()

---

## Configuration Parameters

### Transport Selection

MCP servers are accessed via one of two transports. The parameters you provide determine which transport is used. The `validate_mcp_config` function enforces that exactly one transport method is specified.

```mermaid
graph TD
    Config["MCP Configuration"]
    
    StdioCheck{"Has 'command'\nparameter?"}
    HttpCheck{"Has 'server_url'\nparameter?"}
    
    StdioTransport["stdio Transport"]
    HttpTransport["HTTP Transport"]
    Error["ValueError:\nMust provide exactly\none transport"]
    
    Config --> StdioCheck
    StdioCheck -->|Yes| StdioTransport
    StdioCheck -->|No| HttpCheck
    HttpCheck -->|Yes| HttpTransport
    HttpCheck -->|No| Error
    
    StdioParams["command: str\nargs: List[str]\nenv: Dict[str, str]"]
    HttpParams["server_url: str\nheaders: Dict[str, str]\ntimeout: float"]
    
    StdioParams -.-> StdioTransport
    HttpParams -.-> HttpTransport
```

**Sources:** [aisuite/mcp/client.py:67-104](), [aisuite/mcp/config.py:95-103]()

### Stdio Transport Parameters

For local MCP servers running as subprocesses:

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `command` | `str` | Yes | Executable to run | `"npx"`, `"python"` |
| `args` | `List[str]` | No | Command arguments | `["-y", "@modelcontextprotocol/server-filesystem", "/path"]` |
| `env` | `Dict[str, str]` | No | Environment variables for subprocess | `{"API_KEY": "secret"}` |
| `cwd` | `str` | No | Working directory for the process | `"/home/user/project"` |

**Sources:** [aisuite/mcp/client.py:84-86](), [aisuite/mcp/config.py:18-22]()

### HTTP Transport Parameters

For remote MCP servers accessed via HTTP:

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `server_url` | `str` | Yes | Base URL of MCP server | `"https://mcp.context7.com/mcp"` |
| `headers` | `Dict[str, str]` | No | HTTP headers (authentication, etc.) | `{"Authorization": "Bearer token"}` |
| `timeout` | `float` | No | Request timeout in seconds (default: 30.0) | `60.0` |

**Sources:** [aisuite/mcp/client.py:87-89](), [aisuite/mcp/config.py:24-26]()

### Common Parameters

These parameters work with both transports and control how tools are presented to the LLM:

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `name` | `str` | No | Identifier for the MCP server (used in logging and tool prefixing) | `"filesystem"`, `"context7"` |
| `allowed_tools` | `List[str]` | No | Whitelist of tool names to expose (filters all other tools) | `["read_file", "write_file"]` |
| `use_tool_prefix` | `bool` | No | Whether to prefix tool names with `{name}__` (default: False) | `True` → `"filesystem__read_file"` |
| `lazy_connect` | `bool` | No | Delay connection until first tool call | `True` |

**Sources:** [aisuite/mcp/client.py:90](), [aisuite/mcp/config.py:28-40]()

---

## Config Dictionary Format

The config dictionary format allows you to specify MCP server configuration inline within the `tools` parameter of `chat.completions.create()`.

### Structure

The dictionary must include `"type": "mcp"` to be correctly identified by the aisuite client.

```python
{
    "type": "mcp",           # Required: identifies this as an MCP config
    "name": "server-name",   # Required: identifier for the server
    
    # EITHER stdio parameters:
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path"],
    "env": {"VAR": "value"},
    
    # OR HTTP parameters:
    "server_url": "https://mcp.example.com",
    "headers": {"Authorization": "Bearer token"},
    "timeout": 60.0,
    
    # Optional filtering and naming:
    "allowed_tools": ["tool1", "tool2"],
    "use_tool_prefix": True
}
```

**Sources:** [aisuite/mcp/config.py:49-79](), [examples/mcp_config_dict_example.py:24-38]()

### Configuration Flow

When a dictionary is passed to the `tools` parameter, aisuite internally validates it and instantiates an `MCPClient`.

```mermaid
graph TB
    UserConfig["Config Dictionary\n{type: 'mcp', ...}"]
    ToolsParam["tools parameter in\nchat.completions.create()"]
    ValidateConfig["validate_mcp_config()"]
    GetTransport["get_transport_type()"]
    CreateClient["MCPClient.from_config()"]
    GetTools["MCPClient.get_callable_tools()"]
    FilterTools["Filter by allowed_tools"]
    PrefixTools["Apply use_tool_prefix"]
    CallableTools["List[Callable]\nReady for LLM"]
    
    UserConfig --> ToolsParam
    ToolsParam --> ValidateConfig
    ValidateConfig --> GetTransport
    GetTransport --> CreateClient
    CreateClient --> GetTools
    GetTools --> FilterTools
    FilterTools --> PrefixTools
    PrefixTools --> CallableTools
```

**Sources:** [aisuite/mcp/client.py:136-190](), [aisuite/mcp/client.py:192-231](), [aisuite/mcp/config.py:49-79]()

---

## MCPClient Instantiation

For reusable connections or advanced control, create an `MCPClient` instance explicitly.

### Direct Instantiation

#### Stdio Transport
```python
from aisuite.mcp import MCPClient

mcp = MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/path/to/directory"],
    name="filesystem"
)
tools = mcp.get_callable_tools()
mcp.close()
```
**Sources:** [aisuite/mcp/client.py:67-76](), [tests/mcp/test_client.py:23-29]()

#### HTTP Transport
```python
mcp = MCPClient(
    server_url="https://mcp.context7.com/mcp",
    headers={"Authorization": "Bearer token"},
    name="context7"
)
tools = mcp.get_callable_tools()
mcp.close()
```
**Sources:** [aisuite/mcp/client.py:119-128](), [tests/mcp/test_http_transport.py:110-120]()

### Using Context Manager

The recommended approach for automatic cleanup:

```python
with MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/docs"]
) as mcp:
    tools = mcp.get_callable_tools()
    # ... use tools ...
# Connection automatically closed
```
**Sources:** [aisuite/mcp/client.py:771-778](), [tests/mcp/test_client.py:74-85]()

### Helper Methods

The `MCPClient` class provides static and class methods to simplify tool loading from configurations.

| Method | Role | Source |
|--------|------|--------|
| `from_config(config)` | Creates an `MCPClient` from a validated dictionary. | [aisuite/mcp/client.py:137-190]() |
| `get_tools_from_config(config)` | Creates a client and returns callable tools in one step. | [aisuite/mcp/client.py:192-231]() |

---

## Tool Filtering and Prefixing

### allowed_tools Parameter

The `allowed_tools` parameter whitelists specific tools from an MCP server. This is critical for security and reducing the context window size by hiding irrelevant tools.

```mermaid
graph LR
    MCPServer["MCP Server Tools\n[read_file, write_file,\ndelete_file, list_directory]"]
    
    AllowedTools["allowed_tools:\n['read_file', 'list_directory']"]
    
    FilteredTools["Filtered Tools\n[read_file, list_directory]"]
    
    LLM["LLM\nOnly sees filtered tools"]
    
    MCPServer --> AllowedTools
    AllowedTools --> FilteredTools
    FilteredTools --> LLM
```

**Sources:** [aisuite/mcp/client.py:545-593](), [aisuite/mcp/config.py:152-159]()

### use_tool_prefix Parameter

When using multiple MCP servers, tool name collisions can occur (e.g., two servers both providing a `read_file` tool). Setting `use_tool_prefix: True` prefixes tool names with `{name}__`.

```python
# tools = mcp.get_callable_tools(use_tool_prefix=True)
# Resulting names: "filesystem__read_file", "filesystem__list_directory"
```

**Sources:** [aisuite/mcp/client.py:545-593](), [examples/mcp_config_dict_example.py:82-97]()

---

## Schema Conversion

MCP tools define their inputs using JSON Schema. aisuite converts these schemas into Python type annotations using `aisuite/mcp/schema_converter.py` so they can be treated as standard Python functions.

| JSON Schema Type | Python Type |
|------------------|-------------|
| `string`         | `str`       |
| `integer`        | `int`       |
| `number`         | `float`     |
| `boolean`        | `bool`      |
| `array`          | `list`      |
| `object`         | `dict`      |

**Sources:** [aisuite/mcp/schema_converter.py:12-57](), [aisuite/mcp/schema_converter.py:60-104]()

---

## Configuration Validation

The `validate_mcp_config` function in `aisuite/mcp/config.py` ensures that the provided dictionary adheres to the required structure:

1.  **Type Check**: Must have `"type": "mcp"`. [aisuite/mcp/config.py:81-82]()
2.  **Name Check**: Must have a non-empty string `"name"`. [aisuite/mcp/config.py:85-93]()
3.  **Transport Check**: Must have exactly one of `"command"` or `"server_url"`. [aisuite/mcp/config.py:95-103]()
4.  **HTTP URL Check**: `"server_url"` must start with `http://` or `https://`. [aisuite/mcp/config.py:128-132]()
5.  **Defaults**: Sets `timeout_seconds` (30), `response_bytes_cap` (10MB), and `use_tool_prefix` (False) if not provided. [aisuite/mcp/config.py:42-46]()

**Sources:** [aisuite/mcp/config.py:49-222]()

---

# Page: stdio Transport

# stdio Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [examples/mcp_tools_example.ipynb](examples/mcp_tools_example.ipynb)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/__init__.py](tests/mcp/__init__.py)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_e2e.py](tests/mcp/test_e2e.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)

</details>



This page documents the stdio (standard input/output) transport mechanism for MCP (Model Context Protocol) integration in aisuite. The stdio transport enables communication with local MCP servers running as subprocesses through stdin/stdout streams.

For general MCP concepts and configuration, see [MCP Overview](#7.1) and [MCP Configuration](#7.2). For HTTP-based MCP servers, see [HTTP Transport](#7.4).

---

## Purpose and Scope

The stdio transport is one of two transport mechanisms supported by `MCPClient` for connecting to MCP servers. It is designed for **local MCP servers** that run as subprocesses and communicate via standard input/output streams. This is the most common transport for MCP servers that:

- Run locally on the same machine as your application
- Are launched as separate processes (e.g., Node.js scripts, Python scripts)
- Communicate through JSON-RPC messages over stdin/stdout

The stdio transport handles subprocess lifecycle management, stream communication, and protocol handshaking automatically.

Sources: [aisuite/mcp/client.py:1-789]()

---

## Architecture Overview

### stdio Transport Components

The stdio transport consists of four primary components working together:

**Code Entity Mapping Diagram**
```mermaid
graph TB
    subgraph "aisuite Code Entities"
        MCPClient["MCPClient<br/>(aisuite/mcp/client.py)"]
        ToolWrapper["create_mcp_tool_wrapper<br/>(aisuite/mcp/tool_wrapper.py)"]
        SchemaConv["mcp_schema_to_annotations<br/>(aisuite/mcp/schema_converter.py)"]
    end

    subgraph "MCP SDK Components"
        Params["StdioServerParameters<br/>(mcp.StdioServerParameters)"]
        Context["stdio_client<br/>(mcp.client.stdio.stdio_client)"]
        Session["ClientSession<br/>(mcp.ClientSession)"]
    end
    
    subgraph "OS Subprocess Space"
        Process["MCP Server Process<br/>(e.g. npx, python)"]
        Streams["stdin / stdout"]
    end
    
    MCPClient --> Params
    MCPClient --> Context
    Context --> Process
    Process --> Streams
    Streams --> Session
    MCPClient --> ToolWrapper
    ToolWrapper --> SchemaConv
    
    style MCPClient fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Session fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Component Responsibilities:**

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **StdioServerParameters** | `mcp.StdioServerParameters` | Configuration object holding command, args, env for subprocess [aisuite/mcp/client.py:108-112]() |
| **stdio_client** | `mcp.client.stdio.stdio_client` | Context manager that launches subprocess and manages streams [aisuite/mcp/client.py:15]() |
| **Read/Write Streams** | `self._read, self._write` | Async streams for JSON-RPC communication [aisuite/mcp/client.py:116-117]() |
| **ClientSession** | `mcp.ClientSession` | MCP protocol layer handling handshake and tool operations [aisuite/mcp/client.py:14]() |

Sources: [aisuite/mcp/client.py:107-118](), [aisuite/mcp/client.py:274-305](), [aisuite/mcp/client.py:13-16]()

---

## Initialization and Connection Flow

### Creating an stdio MCPClient

The `MCPClient` constructor accepts stdio-specific parameters:

```python
from aisuite.mcp.client import MCPClient

# Direct instantiation
mcp = MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"],
    env={"DEBUG": "true"},  # Optional environment variables
    name="filesystem"  # Optional name for prefixing
)

# From config dictionary
config = {
    "type": "mcp",
    "name": "filesystem",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path"]
}
mcp = MCPClient.from_config(config)
```

**Parameter Details:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `command` | `str` | Yes* | Executable command (e.g., `"npx"`, `"python"`) [aisuite/mcp/client.py:84]() |
| `args` | `List[str]` | No | Arguments passed to command [aisuite/mcp/client.py:85]() |
| `env` | `Dict[str, str]` | No | Environment variables for subprocess [aisuite/mcp/client.py:86]() |
| `name` | `str` | No | Client name (defaults to command) [aisuite/mcp/client.py:90]() |

*Required for stdio transport. Cannot be combined with `server_url` (HTTP transport) [aisuite/mcp/client.py:101-104]().

Sources: [aisuite/mcp/client.py:67-135](), [aisuite/mcp/client.py:136-190](), [aisuite/mcp/config.py:105-119]()

---

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant MCPClient
    participant EventLoop as "asyncio.AbstractEventLoop"
    participant StdioContext as "mcp.client.stdio.stdio_client"
    participant Subprocess as "OS Subprocess"
    participant ClientSession as "mcp.ClientSession"
    
    User->>MCPClient: __init__(command, args)
    MCPClient->>MCPClient: _connect()
    
    MCPClient->>EventLoop: get_event_loop()
    
    Note over MCPClient: _async_connect()
    
    MCPClient->>StdioContext: Enter Context
    StdioContext->>Subprocess: Popen(command, args)
    Subprocess-->>StdioContext: Streams (stdin/stdout)
    
    MCPClient->>ClientSession: Initialize(read, write)
    ClientSession->>Subprocess: Handshake (JSON-RPC)
    Subprocess-->>ClientSession: protocolVersion, serverInfo
    
    ClientSession->>Subprocess: list_tools()
    Subprocess-->>ClientSession: Tool Definitions
    
    ClientSession-->>MCPClient: tools_result
    MCPClient->>MCPClient: Update _tools_cache
```

**Key Implementation Details:**

1. **Event Loop Management** - The client creates or reuses an asyncio event loop [aisuite/mcp/client.py:247-252]()
2. **Jupyter Compatibility** - Applies `nest_asyncio` if available to support nested loops [aisuite/mcp/client.py:257-264]()
3. **Context Manager Lifecycle** - The `stdio_client` context manager is stored in `self._stdio_context` to ensure proper cleanup [aisuite/mcp/client.py:277-278]()
4. **Tool Caching** - Tools are discovered once during connection and cached in `self._tools_cache` [aisuite/mcp/client.py:288-305]()

Sources: [aisuite/mcp/client.py:233-305]()

---

## Subprocess Management

### Subprocess Creation

The stdio transport delegates subprocess creation to the MCP SDK's `stdio_client` context manager. The configuration is validated and normalized by `validate_mcp_config` [aisuite/mcp/config.py:49-79]() before being used to instantiate the client.

The `StdioServerParameters` object encapsulates the subprocess configuration:

```python
# Created in MCPClient.__init__
self.server_params = StdioServerParameters(
    command=command,      # e.g., "npx"
    args=args or [],      # e.g., ["-y", "@mcp/server-filesystem", "/docs"]
    env=env,              # Optional: {"DEBUG": "1"}
)
```

Sources: [aisuite/mcp/client.py:108-112](), [aisuite/mcp/client.py:277-278](), [aisuite/mcp/config.py:105-119]()

---

### Cleanup and Resource Management

The stdio transport requires careful cleanup to avoid orphaned subprocesses. The `close()` method [aisuite/mcp/client.py:715-738]() handles this by calling `_async_close()` [aisuite/mcp/client.py:740-769]().

**Implementation Notes:**

- **Context Manager Pattern**: The client implements `__enter__` and `__exit__` for automatic cleanup [aisuite/mcp/client.py:771-778]().
- **Error Suppression**: Cleanup suppresses `anyio` cancel scope errors that can occur during shutdown in nested loop environments [aisuite/mcp/client.py:742-762]().
- **Manual Cleanup**: If not using a context manager, call `close()` explicitly to terminate the server process [aisuite/mcp/client.py:715-738]().

Sources: [aisuite/mcp/client.py:715-778]()

---

## Tool Discovery and Schema Conversion

### Schema Mapping

When tools are discovered via `list_tools()`, their JSON Schema definitions are converted to Python types to be compatible with aisuite's tool calling system.

**Natural Language to Code Entity Space**
```mermaid
graph LR
    subgraph "MCP JSON Schema"
        JSON["{'type': 'string'}<br/>{'type': 'integer'}<br/>{'type': 'array'}"]
    end

    subgraph "aisuite/mcp/schema_converter.py"
        Func1["json_schema_to_python_type"]
        Func2["mcp_schema_to_annotations"]
    end

    subgraph "Python Code Space"
        PY["str<br/>int<br/>List[Any]"]
    end

    JSON --> Func1
    Func1 --> PY
    PY --> Func2
```

| MCP Schema Type | Python Type | Logic Site |
|-----------------|-------------|------------|
| `string` | `str` | [aisuite/mcp/schema_converter.py:30]() |
| `integer` | `int` | [aisuite/mcp/schema_converter.py:32]() |
| `number` | `float` | [aisuite/mcp/schema_converter.py:31]() |
| `array` | `List[T]` | [aisuite/mcp/schema_converter.py:42-44]() |
| `anyOf`/`oneOf` | `Union[...]` | [aisuite/mcp/schema_converter.py:49-54]() |

Sources: [aisuite/mcp/schema_converter.py:12-58](), [aisuite/mcp/schema_converter.py:60-104]()

---

## stdio Transport vs HTTP Transport

### Configuration Validation

The `validate_mcp_config` function in `aisuite/mcp/config.py` ensures that transport parameters are mutually exclusive.

```python
# aisuite/mcp/config.py:96-103
has_stdio = "command" in config
has_http = "server_url" in config

if not (has_stdio ^ has_http):
    raise ValueError(
        "MCP config must have either 'command' or 'server_url'."
        "Use one or the other to specify transport type."
    )
```

### Key Differences

| Feature | stdio Transport | HTTP Transport |
|---------|-----------------|----------------|
| **Primary Identifier** | `command` [aisuite/mcp/config.py:19]() | `server_url` [aisuite/mcp/config.py:25]() |
| **Process Ownership** | Managed by `MCPClient` | External to `MCPClient` |
| **Communication** | `stdin`/`stdout` streams | `httpx.AsyncClient` [aisuite/mcp/client.py:125]() |
| **State** | `_stdio_context` [aisuite/mcp/client.py:118]() | `_session_id` [aisuite/mcp/client.py:127]() |

Sources: [aisuite/mcp/client.py:107-134](), [aisuite/mcp/config.py:95-150]()

---

## Integration Examples

### Filesystem Server (stdio)
The most common use case is the Anthropic filesystem server.

```python
# examples/mcp_config_dict_example.py:30-35
tools=[
    {
        "type": "mcp",
        "name": "filesystem",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", os.getcwd()],
    }
]
```

### Tool Prefixing
To avoid collisions between multiple local servers, use `use_tool_prefix`.

```python
# examples/mcp_config_dict_example.py:88-89
"name": "current_dir",
"use_tool_prefix": True,  # Tools named "current_dir__list_directory"
```

Sources: [examples/mcp_config_dict_example.py:23-101](), [tests/mcp/test_llm_e2e.py:51-104]()

---

## Error Handling and Debugging

The `MCPClient` provides a descriptive `__repr__` for debugging transport state:

```python
# aisuite/mcp/client.py:780-788
def __repr__(self) -> str:
    num_tools = len(self._tools_cache) if self._tools_cache else 0
    if hasattr(self, "server_url"):
        return f"MCPClient(server_url={self.server_url!r}, tools={num_tools})"
    else:
        return f"MCPClient(command={self.server_params.command!r}, tools={num_tools})"
```

Common failures include:
1. **Missing Node.js**: If `npx` is not found, the `stdio_client` will fail to launch [tests/mcp/conftest.py:61-78]().
2. **Import Errors**: Missing `mcp` or `httpx` optional dependencies [aisuite/mcp/client.py:13-28]().
3. **Subprocess Crashes**: Handled by the `_async_close` logic which cleans up the session and context [aisuite/mcp/client.py:740-769]().

Sources: [aisuite/mcp/client.py:780-788](), [aisuite/mcp/client.py:13-28](), [tests/mcp/conftest.py:61-78]()

---

# Page: HTTP Transport

# HTTP Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)

</details>



This document explains how the `MCPClient` uses HTTP transport to connect to remote MCP (Model Context Protocol) servers. HTTP transport enables connecting to MCP servers hosted as web services, as opposed to local subprocess-based servers accessed via stdio transport.

For information about stdio transport (local MCP servers), see [stdio Transport](#7.3). For general MCP configuration concepts, see [MCP Configuration](#7.2).

---

## Purpose and Scope

HTTP transport allows the `MCPClient` to communicate with MCP servers over HTTP/HTTPS using JSON-RPC 2.0 protocol. This enables:

- **Remote MCP servers**: Connect to hosted services like Context7, Exa, or custom HTTP servers.
- **Scalable architectures**: Multiple clients can connect to a shared MCP server.
- **Authentication**: Support for API keys and custom headers.
- **Streaming responses**: Server-Sent Events (SSE) for long-running tool calls.

The HTTP transport is implemented in the same `MCPClient` class that handles stdio transport, with automatic detection and routing based on initialization parameters.

**Sources**: [aisuite/mcp/client.py:1-28](), [aisuite/mcp/client.py:34-65]()

---

## HTTP vs stdio Transport

The `MCPClient` supports two mutually exclusive transport mechanisms. The transport type is determined by the initialization parameters provided.

| Feature | stdio Transport | HTTP Transport |
|---------|----------------|----------------|
| **Initialization** | `command="npx"` + `args=["..."]` | `server_url="https://..."` |
| **Connection** | Subprocess via stdin/stdout | HTTP client via `httpx` |
| **Protocol** | JSON-RPC over stdio streams | JSON-RPC over HTTP POST |
| **Response Format** | Direct JSON-RPC responses | JSON or SSE streams |
| **Authentication** | Environment variables in subprocess | Headers (e.g., `Authorization`) |
| **Session Management** | N/A (single process) | `Mcp-Session-Id` header |
| **Use Case** | Local MCP servers (filesystem, etc.) | Remote services (Context7, Exa) |
| **Code Path** | `_async_connect()` → `stdio_client()` | `_async_connect_http()` → `httpx.AsyncClient` |

**Validation Logic**: The `__init__` method enforces that exactly one transport type is provided using XOR logic at [aisuite/mcp/client.py:98-104]().

**Sources**: [aisuite/mcp/client.py:67-128](), [tests/mcp/test_http_transport.py:122-131](), [aisuite/mcp/config.py:95-103]()

---

## Configuration

### Direct Instantiation

Create an HTTP `MCPClient` by providing `server_url` and optional parameters:

```python
from aisuite.mcp import MCPClient

# Basic HTTP connection
mcp = MCPClient(
    server_url="https://mcp.context7.com/mcp",
    name="context7"  # Optional name for logging/prefixing
)

# With authentication and timeout
mcp = MCPClient(
    server_url="https://mcp.exa.ai/mcp",
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    timeout=60.0,  # Request timeout in seconds
    name="exa"
)
```

### Configuration Dictionary

Use `MCPClient.from_config()` to create clients from configuration dictionaries. This method utilizes `validate_mcp_config` to normalize the input.

```python
config = {
    "type": "mcp",
    "name": "my-http-server",
    "server_url": "https://api.example.com/mcp",
    "headers": {
        "Authorization": "Bearer secret-token",
        "User-Agent": "aisuite-client"
    },
    "timeout": 90.0,
    "allowed_tools": ["tool1", "tool2"],  # Optional filtering
    "use_tool_prefix": True  # Prefix tools with "{name}__"
}

mcp = MCPClient.from_config(config)
```

### Tool Loading from Config

Use `MCPClient.get_tools_from_config()` for one-step tool retrieval:

```python
tools = MCPClient.get_tools_from_config(config)
# Returns filtered, prefixed callable tools ready for LLM use
```

### Parameter Details

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `server_url` | `str` | Yes (HTTP) | N/A | Base URL of MCP server (e.g., `https://host/mcp`) |
| `headers` | `Dict[str, str]` | No | `{}` | HTTP headers for authentication/customization |
| `timeout` | `float` | No | `30.0` | Request timeout in seconds |
| `name` | `str` | No | `server_url` | Client name for logging and tool prefixing |

**URL Handling**: Trailing slashes are automatically stripped at [aisuite/mcp/client.py:404](). The exact URL provided is used without path modifications.

**Sources**: [aisuite/mcp/client.py:67-96](), [aisuite/mcp/client.py:136-190](), [aisuite/mcp/config.py:121-150](), [tests/mcp/test_http_transport.py:19-80]()

---

## JSON-RPC Protocol

HTTP transport uses JSON-RPC 2.0 for all client-server communication. All requests are sent via HTTP POST to the server URL.

### Request Format

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {...},
    "clientInfo": {...}
  }
}
```

### Response Formats

**JSON Response** (simple operations):
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {...}
}
```

**SSE Response** (streaming operations):
```
data: {"jsonrpc": "2.0", "id": 1, "result": {...}}

```

**Implementation**: Request sending is handled by `_send_http_request()` at [aisuite/mcp/client.py:374-455](), and notifications are sent via `_send_notification()` at [aisuite/mcp/client.py:457-497]().

**Sources**: [aisuite/mcp/client.py:374-497](), [tests/mcp/test_http_transport.py:414-433]()

---

## Request/Response Flow

### HTTP Connection Sequence

The sequence below illustrates the initial handshake and tool discovery using code-level entities.

```mermaid
sequenceDiagram
    participant Client as MCPClient
    participant HTTP as httpx.AsyncClient
    participant Server as MCP HTTP Server
    
    Note over Client: User creates MCPClient<br/>with server_url
    
    Client->>Client: "_connect()"
    Client->>Client: "detect transport = HTTP"
    Client->>Client: "_async_connect_http()"
    
    Client->>HTTP: "Create AsyncClient"
    HTTP-->>Client: "client instance"
    
    Client->>HTTP: "POST /mcp<br/>method: initialize"
    HTTP->>Server: "HTTP POST"
    Server-->>HTTP: "Content-Type: application/json"
    HTTP-->>Client: "result + Mcp-Session-Id"
    
    Note over Client: Store session_id
    
    Client->>HTTP: "POST /mcp<br/>method: notifications/initialized"
    HTTP->>Server: "HTTP POST (notification)"
    Note over Server: No response expected
    
    Client->>HTTP: "POST /mcp<br/>method: tools/list<br/>Header: Mcp-Session-Id"
    HTTP->>Server: "HTTP POST"
    Server-->>HTTP: "Content-Type: application/json"
    HTTP-->>Client: "tools array"
    
    Note over Client: Cache tools<br/>Client ready
```

**Sources**: [aisuite/mcp/client.py:233-272](), [aisuite/mcp/client.py:499-527](), [aisuite/mcp/client.py:532-564]()

### Tool Call Flow

This diagram bridges the natural language "Call a tool" to the specific code functions involved in the HTTP transport stack.

```mermaid
sequenceDiagram
    participant User
    participant MCP as MCPClient
    participant AT as _async_call_tool_http
    participant HR as _send_http_request
    participant Server as MCP Server
    
    User->>MCP: "call_tool(name, args)"
    MCP->>MCP: "detect HTTP transport"
    MCP->>AT: "_async_call_tool_http()"
    
    Note over AT: Increment _request_id<br/>Build JSON-RPC request
    
    AT->>HR: "_send_http_request()"
    
    Note over HR: Build headers:<br/>- Accept: application/json, text/event-stream<br/>- Mcp-Session-Id
    
    HR->>Server: "POST /mcp<br/>method: tools/call"
    
    alt JSON Response
        Server-->>HR: "Content-Type: application/json"
        HR->>HR: "response.json()"
        HR->>AT: "result['content']"
    else SSE Response
        Server-->>HR: "Content-Type: text/event-stream"
        HR->>HR: "_parse_sse_response()"
        HR->>AT: "parsed result"
    end
    
    AT->>MCP: "Extract text from content"
    MCP->>User: "Return result string"
```

**Sources**: [aisuite/mcp/client.py:616-713](), [tests/mcp/test_http_transport.py:188-249]()

---

## Server-Sent Events (SSE)

MCP servers can respond with SSE streams for long-running operations. The client automatically detects and parses SSE responses based on the `Content-Type` header.

### SSE Parsing Logic

The `_parse_sse_response` method iterates through the stream to find the matching response ID.

```mermaid
graph TB
    Start["_parse_sse_response()"] --> IterLines["async for line in<br/>response.aiter_lines()"]
    IterLines --> CheckEmpty{"line empty or<br/>starts with ':'?"}
    CheckEmpty -->|Yes| IterLines
    CheckEmpty -->|No| CheckData{"starts with<br/>'data: '?"}
    
    CheckData -->|No| IterLines
    CheckData -->|Yes| Parse["Strip 'data: ' prefix<br/>json.loads(data)"]
    
    Parse --> CheckID{"message['id']<br/>== request_id?"}
    CheckID -->|No| IterLines
    CheckID -->|Yes| CheckError{"has 'error'<br/>field?"}
    
    CheckError -->|Yes| RaiseError["raise RuntimeError"]
    CheckError -->|No| Extract["result = message['result']"]
    Extract --> Break["break loop"]
    Break --> Return["return result"]
    
    IterLines -->|End of stream| NoResult{"result is None?"}
    NoResult -->|Yes| RaiseNoResponse["raise RuntimeError<br/>'No response received'"]
    NoResult -->|No| Return
```

**Implementation**: The SSE parser at [aisuite/mcp/client.py:307-372]() streams lines, extracts JSON messages, and returns the result matching the request ID while ignoring other events.

**Sources**: [aisuite/mcp/client.py:307-372](), [tests/mcp/test_http_transport.py:545-607]()

---

## Session Management

HTTP MCP servers can maintain sessions across requests using the `Mcp-Session-Id` header.

### Session ID Flow

1. **Capture**: The client checks for `Mcp-Session-Id` in response headers at [aisuite/mcp/client.py:422-424]().
2. **Include**: All subsequent requests include the session ID in the headers at [aisuite/mcp/client.py:411-414]().
3. **State**: The `_session_id` attribute is initialized to `None` at [aisuite/mcp/client.py:127]().

**Sources**: [aisuite/mcp/client.py:127](), [aisuite/mcp/client.py:411-424](), [tests/mcp/test_http_transport.py:608-658]()

---

## Error Handling

The HTTP transport handles three categories of errors:

### 1. HTTP Errors
Network failures or non-200 status codes are caught in `_send_http_request` at [aisuite/mcp/client.py:452-455]().

### 2. JSON-RPC Errors
Server-returned errors inside the JSON body are checked in both standard JSON responses [aisuite/mcp/client.py:434-439]() and SSE streams [aisuite/mcp/client.py:350-355]().

### 3. Content-Type Errors
The client validates that the server responds with either `application/json` or `text/event-stream` at [aisuite/mcp/client.py:426-450]().

**Sources**: [aisuite/mcp/client.py:350-355](), [aisuite/mcp/client.py:426-455](), [tests/mcp/test_http_transport.py:397-451]()

---

## Real-World Examples

### Context7: Library Documentation
Context7 provides documentation lookup for popular libraries without requiring local installation.

```python
tools=[{
    "type": "mcp",
    "name": "context7",
    "server_url": "https://mcp.context7.com/mcp",
    "allowed_tools": ["resolve-library-id", "get-library-docs"],
    "timeout": 90.0
}]
```

**Sources**: [tests/mcp/test_http_llm_e2e.py:62-128](), [examples/mcp_http_example.py:25-54]()

### Exa: Web and Code Search
Exa requires authentication via custom headers.

```python
tools=[{
    "type": "mcp",
    "name": "exa",
    "server_url": "https://mcp.exa.ai/mcp",
    "headers": {"Authorization": f"Bearer {os.getenv('EXA_API_KEY')}"},
    "allowed_tools": ["web_search_exa"]
}]
```

**Sources**: [tests/mcp/test_http_llm_e2e.py:364-439](), [examples/mcp_http_example.py:91-122]()

---

## Transport Detection and Routing

The `MCPClient` automatically detects transport type and routes operations to the appropriate implementation based on the presence of `server_url`.

```mermaid
graph TB
    Init["MCPClient.__init__()"] --> ValidateParams["Validate parameters"]
    ValidateParams --> CheckStdio{"command<br/>is not None?"}
    CheckStdio -->|Yes| SetStdio["has_stdio = True"]
    CheckStdio -->|No| SetStdioFalse["has_stdio = False"]
    
    SetStdio --> CheckHTTP{"server_url<br/>is not None?"}
    SetStdioFalse --> CheckHTTP
    CheckHTTP -->|Yes| SetHTTP["has_http = True"]
    CheckHTTP -->|No| SetHTTPFalse["has_http = False"]
    
    SetHTTP --> Validate{"has_stdio XOR<br/>has_http?"}
    SetHTTPFalse --> Validate
    
    Validate -->|No| RaiseError["ValueError"]
    Validate -->|Yes| RouteTransport{"has_stdio?"}
    
    RouteTransport -->|Yes| InitStdio["Store Stdio Params"]
    RouteTransport -->|No| InitHTTP["Store server_url, headers"]
    
    InitStdio --> Connect["_connect()"]
    InitHTTP --> Connect
    
    Connect --> DetectType{"hasattr(self, 'server_url')?"}
    DetectType -->|Yes| CallHTTP["_async_connect_http()"]
    DetectType -->|No| CallStdio["_async_connect()"]
```

**Sources**: [aisuite/mcp/client.py:98-128](), [aisuite/mcp/client.py:233-272](), [aisuite/mcp/client.py:616-649]()

---

# Page: Using MCP Tools

# Using MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/mcp/__init__.py](aisuite/mcp/__init__.py)
- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [aisuite/mcp/tool_wrapper.py](aisuite/mcp/tool_wrapper.py)
- [aisuite/utils/tools.py](aisuite/utils/tools.py)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)
- [tests/utils/test_mcp_memory_integration.py](tests/utils/test_mcp_memory_integration.py)
- [tests/utils/test_tools_mcp_schema.py](tests/utils/test_tools_mcp_schema.py)

</details>



This page explains how to use MCP tools with aisuite's LLM providers. It covers retrieving callable tools from MCP servers, passing them to chat completions, filtering and prefixing tools, and mixing MCP tools with Python functions.

For information about connecting to MCP servers, see [MCP Configuration](7.2). For details about transport protocols, see [stdio Transport](7.3) and [HTTP Transport](7.4).

---

## Getting Callable Tools

Once an `MCPClient` is connected to an MCP server, retrieve tools as Python callables using `get_callable_tools()`. These callables work seamlessly with aisuite's tool execution system.

### Basic Tool Retrieval

The `get_callable_tools()` method returns all available tools from the connected MCP server:

```python
from aisuite.mcp import MCPClient

# Connect to MCP server
mcp = MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/path/to/docs"]
)

# Get all available tools
tools = mcp.get_callable_tools()

# Each tool is a callable with proper name and docstring
for tool in tools:
    print(f"{tool.__name__}: {tool.__doc__}")
```

**Sources:** [aisuite/mcp/client.py:545-593]()

### Tool Retrieval Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_callable_tools()` | Get all tools as callables | `List[Callable]` |
| `get_tool(name)` | Get a specific tool by name | `Optional[Callable]` |
| `get_tools_from_config(config)` | Create client and get tools from config dict | `List[Callable]` |
| `list_tools()` | Get raw tool schemas | `List[Dict[str, Any]]` |

**Sources:** [aisuite/mcp/client.py:529-614]()

### Getting a Specific Tool

Use `get_tool()` to retrieve a single tool by name:

```python
# Get only the read_file tool
read_file = mcp.get_tool("read_file")
write_file = mcp.get_tool("write_file")

tools = [read_file, write_file]
```

**Sources:** [aisuite/mcp/client.py:595-614]()

---

## Using MCP Tools with LLMs

Pass MCP tools directly to `chat.completions.create()` alongside the `tools` parameter. The LLM can then call these tools during multi-turn execution.

### Basic Usage Pattern

```python
from aisuite import Client
from aisuite.mcp import MCPClient

# Connect to MCP server
mcp = MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/docs"]
)

# Create aisuite client
client = Client()

# Use MCP tools with any LLM provider
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[
        {"role": "user", "content": "Read the README.md file"}
    ],
    tools=mcp.get_callable_tools(),
    max_turns=3
)

print(response.choices[0].message.content)
```

**Sources:** [aisuite/mcp/client.py:42-57](), [tests/mcp/test_http_llm_e2e.py:66-96]()

### Tool Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Client["aisuite.Client"]
    participant Provider["LLM Provider"]
    participant Tools["aisuite.utils.tools.Tools"]
    participant MCPWrapper["aisuite.mcp.tool_wrapper.MCPToolWrapper"]
    participant MCPClient["aisuite.mcp.client.MCPClient"]
    participant MCPServer["MCP Server"]

    User->>Client: chat.completions.create(<br/>messages, tools=mcp_tools, max_turns=3)
    Client->>Tools: Register MCP tools
    Note over Tools: Detects __mcp_input_schema__<br/>Creates Pydantic models
    
    Client->>Provider: Send request with tool schemas
    Provider-->>Client: Response with tool_calls
    
    Client->>Tools: execute_tool(tool_calls)
    Tools->>MCPWrapper: __call__(**kwargs)
    Note over MCPWrapper: Filters None values<br/>Prepares arguments
    
    MCPWrapper->>MCPClient: call_tool(name, arguments)
    MCPClient->>MCPServer: JSON-RPC request
    MCPServer-->>MCPClient: Tool result
    MCPClient-->>MCPWrapper: Parsed result
    MCPWrapper-->>Tools: Tool output
    Tools-->>Client: Formatted messages
    
    Client->>Provider: Continue with tool results
    Provider-->>Client: Final response
    Client-->>User: Complete response
```

**Diagram: MCP Tool Execution Flow**

When the LLM requests an MCP tool, the `MCPToolWrapper` intercepts the call, validates arguments using the Pydantic model generated from the MCP schema, then routes the request to `MCPClient.call_tool()`, which handles the MCP protocol communication.

**Sources:** [aisuite/mcp/tool_wrapper.py:19-130](), [aisuite/utils/tools.py:84-108](), [aisuite/mcp/client.py:616-649]()

---

## Tool Filtering with allowed_tools

Filter which tools are exposed to the LLM using the `allowed_tools` parameter. This restricts the LLM to only specific tools from the MCP server.

### Filtering Example

```python
# MCP server provides: read_file, write_file, list_directory, etc.
# Only expose read_file and list_directory to the LLM
tools = mcp.get_callable_tools(
    allowed_tools=["read_file", "list_directory"]
)

response = client.chat.completions.create(
    model="anthropic:claude-sonnet-4-5",
    messages=[{"role": "user", "content": "What files are in /docs?"}],
    tools=tools,
    max_turns=2
)
```

### With Config Dict Format

```python
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "Search for Python tutorials"}],
    tools=[{
        "type": "mcp",
        "name": "exa",
        "server_url": "https://mcp.exa.ai/mcp",
        "headers": {"Authorization": f"Bearer {api_key}"},
        "allowed_tools": ["web_search_exa"]  # Filter in config
    }],
    max_turns=3
)
```

**Sources:** [aisuite/mcp/client.py:545-593](), [tests/mcp/test_http_llm_e2e.py:78-96](), [aisuite/mcp/config.py:29-30]()

### Filtering Logic

```mermaid
graph TB
    MCPServer["MCP Server<br/>(10 available tools)"]
    ListTools["MCPClient.list_tools()"]
    FilterCheck{"allowed_tools<br/>specified?"}
    FilterTools["Filter: keep only<br/>allowed tools"]
    CreateWrappers["Create MCPToolWrapper<br/>for each tool"]
    OutputTools["Return List[Callable]"]
    
    MCPServer-->ListTools
    ListTools-->FilterCheck
    FilterCheck-->|"Yes"|FilterTools
    FilterCheck-->|"No"|CreateWrappers
    FilterTools-->CreateWrappers
    CreateWrappers-->OutputTools
```

**Diagram: Tool Filtering Logic**

The `allowed_tools` parameter filters the tool list before creating wrappers. If `None`, all tools are included. If provided, only tools whose names appear in the list are returned.

**Sources:** [aisuite/mcp/client.py:575-593]()

---

## Tool Name Prefixing

Use `use_tool_prefix=True` to prefix MCP tool names with the client name. This prevents name collisions when using multiple MCP servers or mixing with Python functions.

### Prefixing Example

```python
# Without prefixing (default)
mcp = MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/docs"],
    name="docs"
)
tools = mcp.get_callable_tools()
# Tool names: read_file, write_file, list_directory

# With prefixing
tools = mcp.get_callable_tools(use_tool_prefix=True)
# Tool names: docs__read_file, docs__write_file, docs__list_directory
```

**Sources:** [aisuite/mcp/client.py:545-593]()

### When to Use Prefixes

| Scenario | Use Prefix? | Reason |
|----------|-------------|--------|
| Single MCP server | No | No name collisions possible |
| Multiple MCP servers with same tools | Yes | Avoid tool name conflicts |
| Mixing with Python functions | Optional | Depends on naming conventions |
| Config dict with explicit names | Yes | Makes tool origin clear to LLM |

### Prefix Application Logic

The prefix is applied at wrapper creation time by modifying `__name__`:

```python
# From MCPClient.get_callable_tools()
if use_tool_prefix:
    original_name = wrapper.__name__
    wrapper.__name__ = f"{self.name}__{original_name}"
```

**Sources:** [aisuite/mcp/client.py:586-590]()

---

## Mixing MCP Tools with Python Functions

Combine MCP tools with regular Python functions in the same `tools` list. The `Tools` class handles both types uniformly.

### Mixed Tools Example

```python
from datetime import datetime

# Define a Python function
def get_current_time() -> str:
    """Get the current timestamp."""
    return datetime.now().isoformat()

# Connect to MCP server
mcp = MCPClient(
    server_url="https://mcp.context7.com/mcp",
    name="context7"
)

# Mix both tool types
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{
        "role": "user",
        "content": "What time is it? Then search for Python documentation."
    }],
    tools=[
        get_current_time,              # Python function
        *mcp.get_callable_tools()      # MCP tools
    ],
    max_turns=4
)
```

**Sources:** [tests/mcp/test_http_llm_e2e.py:131-173]()

### Tool Type Detection

```mermaid
graph TB
    ToolInput["Tool Input"]
    CheckType{"Check type"}
    CheckMCP{"Has __mcp_input_schema__?"}
    CheckPydantic{"Has Pydantic model?"}
    InferSignature["Infer from<br/>function signature"]
    UseMCPSchema["Use MCP schema<br/>directly"]
    UsePydantic["Use Pydantic<br/>model"]
    RegisterTool["Register in<br/>Tools._tools"]
    
    ToolInput-->CheckType
    CheckType-->|"Callable"|CheckMCP
    CheckType-->|"Dict (MCP config)"|MCPClient["Create MCPClient<br/>from config"]
    
    CheckMCP-->|"Yes"|UseMCPSchema
    CheckMCP-->|"No"|CheckPydantic
    CheckPydantic-->|"Yes"|UsePydantic
    CheckPydantic-->|"No"|InferSignature
    
    UseMCPSchema-->RegisterTool
    UsePydantic-->RegisterTool
    InferSignature-->RegisterTool
    MCPClient-->UseMCPSchema
```

**Diagram: Tool Type Detection and Registration**

The `Tools` class detects MCP tools via the `__mcp_input_schema__` attribute. MCP schemas are preserved directly to avoid lossy round-trip conversion through Python type annotations.

**Sources:** [aisuite/utils/tools.py:84-108](), [aisuite/mcp/tool_wrapper.py:75]()

### Tool Registration Flow

```mermaid
graph LR
    PythonFunc["Python Function<br/>(type hints + docstring)"]
    MCPTool["MCP Tool<br/>(__mcp_input_schema__)"]
    ToolsClass["aisuite.utils.tools.Tools"]
    Introspect["inspect.signature()<br/>docstring_parser"]
    MCPSchema["Use original<br/>JSON Schema"]
    PydanticModel["Generate Pydantic<br/>model for validation"]
    ToolSpec["OpenAI Function<br/>Tool Spec"]
    
    PythonFunc-->ToolsClass
    MCPTool-->ToolsClass
    ToolsClass-->Introspect
    ToolsClass-->MCPSchema
    Introspect-->PydanticModel
    MCPSchema-->PydanticModel
    PydanticModel-->ToolSpec
```

**Diagram: Tool Registration for Different Types**

Python functions are introspected to generate schemas, while MCP tools preserve their original JSON Schema. Both generate Pydantic models for parameter validation during execution.

**Sources:** [aisuite/utils/tools.py:84-108](), [aisuite/utils/tools.py:137-189]()

---

## Using Multiple MCP Servers

Use multiple MCP servers simultaneously by providing multiple config dicts or `MCPClient` instances. Enable prefixing to avoid tool name collisions.

### Multiple Servers with Config Dicts

```python
import os

response = client.chat.completions.create(
    model="anthropic:claude-sonnet-4-5",
    messages=[{
        "role": "user",
        "content": "Search Context7 for Python docs and Exa for recent news."
    }],
    tools=[
        {
            "type": "mcp",
            "name": "context7",
            "server_url": "https://mcp.context7.com/mcp",
            "use_tool_prefix": True
        },
        {
            "type": "mcp",
            "name": "exa",
            "server_url": "https://mcp.exa.ai/mcp",
            "headers": {"Authorization": f"Bearer {os.getenv('EXA_API_KEY')}"},
            "use_tool_prefix": True
        }
    ],
    max_turns=5
)
```

**Sources:** [tests/mcp/test_http_llm_e2e.py:19-22](), [examples/mcp_http_example.py:212-243]()

### Multiple Server Architecture

```mermaid
graph TB
    subgraph "aisuite Client"
        ChatAPI["chat.completions.create()"]
        ToolsManager["aisuite.utils.tools.Tools"]
    end
    
    subgraph "MCP Clients"
        MCP1["MCPClient<br/>(name='context7')"]
        MCP2["MCPClient<br/>(name='exa')"]
        MCP3["MCPClient<br/>(name='docs')"]
    end
    
    subgraph "MCP Servers"
        Server1["Context7 HTTP Server<br/>https://mcp.context7.com/mcp"]
        Server2["Exa HTTP Server<br/>https://mcp.exa.ai/mcp"]
        Server3["Filesystem stdio Server<br/>npx @mcp/server-filesystem"]
    end
    
    subgraph "Tool Namespace"
        Tools1["context7__resolve-library-id<br/>context7__get-library-docs"]
        Tools2["exa__web_search_exa<br/>exa__get_code_context_exa"]
        Tools3["docs__read_file<br/>docs__write_file<br/>docs__list_directory"]
    end
    
    ChatAPI-->ToolsManager
    ToolsManager-->MCP1
    ToolsManager-->MCP2
    ToolsManager-->MCP3
    
    MCP1-->Server1
    MCP2-->Server2
    MCP3-->Server3
    
    MCP1-.provides.->Tools1
    MCP2-.provides.->Tools2
    MCP3-.provides.->Tools3
```

**Diagram: Multiple MCP Server Architecture**

Each `MCPClient` connects to a different MCP server. With `use_tool_prefix=True`, tools are prefixed with their client name (e.g., `context7__resolve-library-id`), preventing name collisions.

**Sources:** [examples/mcp_http_example.py:212-243](), [aisuite/mcp/client.py:586-590]()

---

## Config Dict Format

The config dict format provides a convenient way to specify MCP tools inline without creating `MCPClient` instances explicitly.

### Config Dict Structure

```python
# Config dict for stdio transport
{
    "type": "mcp",
    "name": "filesystem",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path"],
    "env": {"VAR": "value"},           # Optional
    "allowed_tools": ["read_file"],    # Optional
    "use_tool_prefix": True            # Optional
}

# Config dict for HTTP transport
{
    "type": "mcp",
    "name": "context7",
    "server_url": "https://mcp.context7.com/mcp",
    "headers": {"Authorization": "Bearer token"},  # Optional
    "timeout": 60.0,                               # Optional
    "allowed_tools": ["resolve-library-id"],       # Optional
    "use_tool_prefix": False                       # Optional
}
```

**Sources:** [aisuite/mcp/config.py:11-40]()

### Config Dict Validation

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `type` | Yes | `"mcp"` | Identifies this as an MCP config |
| `name` | Yes | `str` | Client name (used for prefixing) |
| **stdio transport** |
| `command` | Yes* | `str` | Command to start MCP server |
| `args` | No | `List[str]` | Command arguments |
| `env` | No | `Dict[str, str]` | Environment variables |
| **HTTP transport** |
| `server_url` | Yes* | `str` | Base URL of HTTP MCP server |
| `headers` | No | `Dict[str, str]` | HTTP headers (e.g., auth) |
| `timeout` | No | `float` | Request timeout in seconds |
| **Common** |
| `allowed_tools` | No | `List[str]` | Filter which tools to expose |
| `use_tool_prefix` | No | `bool` | Prefix tool names with client name |

*Either `command` (stdio) or `server_url` (HTTP) is required, but not both.

**Sources:** [aisuite/mcp/config.py:49-215]()

---

## Tool Schema Preservation

MCP tools preserve their original JSON Schema when passed to LLMs. This avoids lossy conversion through Python type annotations and ensures complex schemas (arrays of objects, nested structures, enums) work correctly.

### Schema Handling Flow

```mermaid
graph TB
    MCPServer["MCP Server<br/>tools/list response"]
    ToolSchema["Original JSON Schema<br/>(inputSchema)"]
    MCPWrapper["aisuite.mcp.tool_wrapper.MCPToolWrapper"]
    StoreSchema["__mcp_input_schema__<br/>attribute"]
    ToolsClass["aisuite.utils.tools.Tools"]
    CheckAttr{"Has __mcp_input_schema__?"}
    UseOriginal["Use original schema<br/>for OpenAI format"]
    CreatePydantic["Create Pydantic model<br/>for validation only"]
    Execute["Tool execution<br/>with validation"]
    
    MCPServer-->ToolSchema
    ToolSchema-->MCPWrapper
    MCPWrapper-->StoreSchema
    StoreSchema-->ToolsClass
    ToolsClass-->CheckAttr
    CheckAttr-->|"Yes"|UseOriginal
    CheckAttr-->|"Yes"|CreatePydantic
    UseOriginal-->LLM["Send to LLM<br/>(no information loss)"]
    CreatePydantic-->Execute
```

**Diagram: MCP Schema Preservation Flow**

The `MCPToolWrapper` stores the original JSON Schema in `__mcp_input_schema__`. The `Tools` class detects this attribute and uses the original schema directly for OpenAI format, while generating a Pydantic model for validation.

**Sources:** [aisuite/mcp/tool_wrapper.py:75](), [aisuite/utils/tools.py:89-93](), [tests/utils/test_tools_mcp_schema.py:26-49]()

### Example: Complex Schema Preservation

```python
# MCP server provides a tool with array of objects:
# {
#   "name": "create_entities",
#   "inputSchema": {
#     "type": "object",
#     "properties": {
#       "entities": {
#         "type": "array",
#         "items": {
#           "type": "object",
#           "properties": {
#             "name": {"type": "string"},
#             "type": {"type": "string"}
#           }
#         }
#       }
#     }
#   }
# }

# This schema is preserved exactly and sent to OpenAI API
# No conversion to "typing.List[dict]" that would cause errors
```

**Sources:** [tests/utils/test_mcp_memory_integration.py:20-48](), [tests/utils/test_mcp_memory_integration.py:58-85]()

### Why Schema Preservation Matters

Without preservation, complex MCP schemas would be converted to Python type hints (e.g., `List[dict]`), then back to JSON Schema. This round-trip loses information like:
- Array item schemas (objects become generic `dict`)
- Nested object structures
- JSON Schema keywords (`enum`, `format`, `minimum`, `maximum`)

By preserving the original schema, aisuite ensures MCP tools work correctly with LLM providers without schema degradation.

**Sources:** [aisuite/utils/tools.py:89-93](), [tests/utils/test_mcp_memory_integration.py:88-111]()

---

## Summary

Using MCP tools with aisuite involves:

1. **Connect** to MCP server via `MCPClient` or config dict.
2. **Retrieve** tools using `get_callable_tools()`.
3. **Filter** tools with `allowed_tools` parameter.
4. **Prefix** tool names with `use_tool_prefix=True` when needed.
5. **Mix** with Python functions in the same `tools` list.
6. **Pass** to `chat.completions.create()` with `max_turns` for automatic execution.

The system handles schema preservation, parameter validation, and protocol communication transparently.

**Sources:** [aisuite/mcp/client.py:34-65](), [aisuite/mcp/tool_wrapper.py:19-36](), [aisuite/utils/tools.py:39-116]()

---

# Page: Agents API

# Agents API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/__init__.py](aisuite/__init__.py)
- [aisuite/agents/artifact_store.py](aisuite/agents/artifact_store.py)
- [aisuite/agents/artifacts.py](aisuite/agents/artifacts.py)
- [aisuite/agents/context.py](aisuite/agents/context.py)
- [aisuite/agents/policies.py](aisuite/agents/policies.py)
- [aisuite/agents/postgres_state_store.py](aisuite/agents/postgres_state_store.py)
- [aisuite/agents/runner.py](aisuite/agents/runner.py)
- [aisuite/agents/state_store.py](aisuite/agents/state_store.py)
- [aisuite/agents/tools.py](aisuite/agents/tools.py)
- [aisuite/agents/types.py](aisuite/agents/types.py)
- [examples/agents/simple_agent.py](examples/agents/simple_agent.py)
- [tests/agents/test_agent_integration_flows.py](tests/agents/test_agent_integration_flows.py)
- [tests/agents/test_trace_output.py](tests/agents/test_trace_output.py)

</details>



The `aisuite` Agents API provides a high-level framework for building autonomous, multi-turn AI agents. It extends the core chat completion capabilities with structured state management, tool execution policies, and comprehensive tracing.

The system is built around a declarative `Agent` definition and a `Runner` that manages the execution loop, including automatic tool calling and message history persistence.

### Agent Architecture Overview

The following diagram illustrates the relationship between the high-level Agent concepts and their implementation in the codebase.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent / Prompt"]
        AgentConcept["Autonomous Agent"]
        ExecutionLoop["Multi-turn Loop"]
        Persistence["Memory / Threads"]
    end

    subgraph "Code Entity Space"
        Runner["Runner.run_sync()"]
        AgentClass["Agent (dataclass)"]
        RunState["RunState"]
        StateStore["StateStore (Protocol)"]
    end

    UserIntent --> Runner
    AgentConcept --> AgentClass
    ExecutionLoop --> Runner
    Persistence --> StateStore
    
    Runner -.->|manages| RunState
    AgentClass -.->|defines| Runner
    RunState -.->|persisted via| StateStore
```
Sources: [aisuite/agents/types.py:34-45](), [aisuite/agents/runner.py:33-92](), [aisuite/agents/state_store.py:53-66]()

---

## Agent and Runner

The core of the Agents API is the separation between the agent's definition and its execution.

*   **`Agent`**: A declarative dataclass that defines the agent's identity, the underlying model (e.g., `openai:gpt-4o`), system instructions, and available tools. [aisuite/agents/types.py:34-45]()
*   **`Runner`**: The execution engine. The `Runner.run_sync()` method orchestrates the interaction between the LLM and the tools. It handles the message loop until the agent completes its task or reaches the `max_turns` limit. [aisuite/agents/runner.py:74-130]()
*   **`RunResult`**: The object returned after execution, containing the `final_output`, the full message history, and a list of `RunStep` objects for observability. [aisuite/agents/types.py:198-215]()

For details, see [Agent and Runner](#8.1).

---

## Tool Policies and State Stores

To build production-ready agents, `aisuite` provides mechanisms for safety and persistence.

### Tool Policies
Tool policies allow developers to intercept tool calls before they are executed. This is critical for security and human-in-the-loop workflows.
*   **`AllowAllToolPolicy`**: Default policy allowing all tools. [aisuite/agents/policies.py:17-19]()
*   **`DenyAllToolPolicy`**: Blocks all tool execution. [aisuite/agents/policies.py:22-27]()
*   **`RequireApprovalPolicy`**: Triggers a callback (e.g., for UI approval) before execution. [aisuite/agents/policies.py:43-61]()

### State and Artifact Stores
Agents often need to maintain state across different sessions or handle large data payloads (artifacts) that shouldn't clutter the LLM's context window.
*   **`StateStore`**: Interfaces like `InMemoryStateStore`, `FileStateStore`, and `PostgresStateStore` allow persisting `RunState` (message threads) across restarts. [aisuite/agents/state_store.py:53-123]()
*   **`ArtifactStore`**: Manages large strings or binary data. The `ArtifactStore` (e.g., `FileArtifactStore`) "dehydrates" large messages into references, saving tokens and context space. [aisuite/agents/artifact_store.py:54-147]()

For details, see [Tool Policies and State Stores](#8.2).

---

## Toolkits

The `aisuite.toolkits` module provides pre-built collections of tools that agents can use to interact with the environment. These include:
*   **`files()`**: Tools for reading, writing, and searching the local filesystem.
*   **`git()`**: Tools for repository management and version control.
*   **`shell()`**: Capability to execute shell commands (usually combined with strict `ToolPolicy` for safety).

For details, see [Toolkits](#8.3).

---

## Tracing and Observability

Every agent run is automatically instrumented. The tracing system captures every model interaction, tool call, and state change.

**Tracing Data Flow**
```mermaid
graph LR
    subgraph "Execution"
        Runner["Runner"]
        Tools["Tools"]
    end

    subgraph "Observability System"
        Sink["TraceSink"]
        Store["TraceStore"]
        Viewer["Viewer UI"]
    end

    Runner -->|Emit TraceEvent| Sink
    Tools -->|Emit TraceEvent| Sink
    Sink -->|Persist| Store
    Store -->|Query| Viewer
```
Sources: [aisuite/agents/runner.py:163-179](), [aisuite/agents/types.py:48-68]()

*   **`TraceSink`**: Forwards events to different destinations (Memory, Local File, or HTTP). [aisuite/agents/runner.py:8-11]()
*   **`RunStep`**: Granular records of what happened during a run, including timing and data payloads. [aisuite/agents/types.py:48-68]()
*   **Viewer**: A built-in UI for inspecting agent traces, useful for debugging complex multi-turn logic.

For details, see [Tracing and Observability](#8.4).

---

## Summary Table of Key Classes

| Class | Purpose | File Reference |
| :--- | :--- | :--- |
| `Agent` | Defines model, instructions, and tools. | [aisuite/agents/types.py:35]() |
| `Runner` | Orchestrates the agent execution loop. | [aisuite/agents/runner.py:33]() |
| `RunState` | Holds the current status and message history. | [aisuite/agents/types.py:147]() |
| `ToolPolicy` | Protocol for authorizing tool calls. | [aisuite/agents/types.py:142]() |
| `StateStore` | Protocol for persisting thread history. | [aisuite/agents/state_store.py:53]() |
| `ArtifactStore` | Manages large data out-of-band from LLM context. | [aisuite/agents/artifact_store.py:54]() |

Sources: [aisuite/agents/types.py](), [aisuite/agents/runner.py](), [aisuite/agents/state_store.py](), [aisuite/agents/artifact_store.py]()

---

# Page: Agent and Runner

# Agent and Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/__init__.py](aisuite/__init__.py)
- [aisuite/agents/context.py](aisuite/agents/context.py)
- [aisuite/agents/runner.py](aisuite/agents/runner.py)
- [aisuite/agents/types.py](aisuite/agents/types.py)
- [examples/agents/simple_agent.py](examples/agents/simple_agent.py)
- [tests/agents/test_agent.py](tests/agents/test_agent.py)
- [tests/agents/test_agent_integration_flows.py](tests/agents/test_agent_integration_flows.py)
- [tests/agents/test_runner.py](tests/agents/test_runner.py)
- [tests/agents/test_trace_output.py](tests/agents/test_trace_output.py)

</details>



The Agents API provides a declarative way to define autonomous entities and a runtime loop to execute them. The core of this system is the `Agent` dataclass, which defines the model and capabilities, and the `Runner`, which manages the execution lifecycle, including multi-turn tool calling and state persistence.

## Agent Dataclass

The `Agent` class is a declarative definition of an AI agent's identity and configuration. It encapsulates everything required for the `Runner` to initiate a conversation.

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | Unique identifier for the agent, used in tracing and tool handoffs. |
| `model` | `str` | The provider:model string (e.g., `openai:gpt-4o`). |
| `instructions` | `Optional[str]` | System prompt instructions for the agent. |
| `tools` | `list[Callable]` | Python functions or sub-agents available for the model to call. |
| `model_settings` | `dict[str, Any]` | Provider-specific parameters like `temperature` or `top_p`. |
| `tags` | `list[str]` | Metadata tags for categorization in traces. |
| `metadata` | `dict[str, Any]` | Arbitrary key-value pairs for application-specific data. |

Sources: `[aisuite/agents/types.py:34-45]()`, `[tests/agents/test_agent.py:9-25]()`

## Runner Execution Loop

The `Runner` class provides the entry point for executing agents. It supports both asynchronous (`run`) and synchronous (`run_sync`) execution. The `Runner` handles message hydration, trace initialization, and interfacing with the `Client` to perform the actual model calls.

### The Run Cycle
1.  **Initialization**: The `Runner` generates a unique `trace_id` and prepares the initial message list. If `instructions` are provided in the `Agent` definition and no system message exists in the input, a system message is prepended `[aisuite/agents/runner.py:123-130]()`, `[tests/agents/test_runner.py:30-44]()`.
2.  **Context Management**: It sets up an `ActiveRunContext` to store the `Client`, `trace_id`, and `tool_policy` for the duration of the run `[aisuite/agents/context.py:15-28]()`.
3.  **Client Execution**: It calls `Client.chat.completions.create`. If the agent has `tools`, the `Client` takes over the multi-turn execution loop internally `[aisuite/agents/runner.py:134-136]()`, `[aisuite/agents/runner.py:180-181]()`.
4.  **Tracing**: Throughout the process, the `Runner` emits `TraceEvent` objects to configured `trace_sinks` (e.g., `run.started`, `model.send`, `run.completed`) `[aisuite/agents/runner.py:163-179]()`.

### Multi-Turn Logic and max_turns
The `max_turns` parameter (defaulting to 5) controls the maximum number of tool-calling iterations allowed in a single `run` call `[aisuite/agents/types.py:158]()`. When tools are present, this value is passed directly to the underlying `Client` to prevent infinite loops in autonomous execution `[aisuite/agents/runner.py:136]()`.

Sources: `[aisuite/agents/runner.py:74-181]()`, `[aisuite/agents/types.py:158-159]()`

## RunResult and RunState

The execution of an agent produces a `RunResult`, which contains the final output and the entire history of the execution.

### RunResult Structure
The `RunResult` object is a comprehensive record of the agent's performance during a specific run.

*   **final_output**: The content of the last message in the conversation `[aisuite/agents/types.py:200]()`.
*   **status**: A `RunStatus` literal: `"completed"`, `"requires_input"`, `"max_turns_exceeded"`, or `"failed"` `[aisuite/agents/types.py:12]()`.
*   **messages**: The full list of messages (input + assistant responses + tool results) `[aisuite/agents/types.py:205]()`.
*   **steps**: A list of `RunStep` objects detailing every internal action (model responses, tool calls, handoffs) `[aisuite/agents/types.py:214]()`.

### State Persistence
A `RunResult` can be converted into a `RunState` via `to_state()`. This state can be persisted using a `StateStore` and later passed back into `Runner.run` or `Runner.continue_sync` to resume a conversation while maintaining the original `trace_id` and `group_id` `[aisuite/agents/types.py:218-232]()`, `[aisuite/agents/runner.py:107-121]()`.

Sources: `[aisuite/agents/types.py:12-21]()`, `[aisuite/agents/types.py:199-216]()`, `[aisuite/agents/types.py:218-232]()`

## Architecture Diagrams

### Execution Flow: Natural Language to Code
This diagram shows how a user's natural language request flows through the code entities to produce a result.

```mermaid
graph TD
    User["User Request (String/Messages)"] --> Runner_run["Runner.run_sync()"]
    subgraph Code_Entity_Space ["Code Entity Space"]
        Runner_run --> Agent_Obj["Agent (dataclass)"]
        Agent_Obj --> Client_Call["Client.chat.completions.create()"]
        Client_Call --> Tool_Loop["Tool Execution Loop (max_turns)"]
        Tool_Loop --> Trace_Sinks["TraceSink (emit_event)"]
    end
    Trace_Sinks --> RunResult["RunResult (final_output)"]
    RunResult --> User
```
Sources: `[aisuite/agents/runner.py:74-92]()`, `[aisuite/agents/runner.py:134-136]()`, `[aisuite/agents/runner.py:163-166]()`

### Agent State and Step Tracking
This diagram illustrates the relationship between the `Runner`, the `RunState` it manages, and the `RunStep` objects generated.

```mermaid
graph TD
    subgraph "aisuite.agents.types"
        RunState["RunState"]
        RunStep["RunStep"]
        RunResult["RunResult"]
    end

    subgraph "aisuite.agents.runner"
        Runner["Runner.run_sync"]
    end

    Runner -- "initializes" --> RunState
    Runner -- "appends" --> RunStep
    RunStep -- "stored in" --> RunState
    RunState -- "captured in" --> RunResult
    
    RunStep --> StepType["type: 'agent' | 'model_response' | 'tool_call'"]
```
Sources: `[aisuite/agents/types.py:48-57]()`, `[aisuite/agents/types.py:147-159]()`, `[aisuite/agents/types.py:199-215]()`, `[aisuite/agents/runner.py:150-161]()`

---

# Page: Tool Policies and State Stores

# Tool Policies and State Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/agents/__init__.py](aisuite/agents/__init__.py)
- [aisuite/agents/artifact_store.py](aisuite/agents/artifact_store.py)
- [aisuite/agents/artifacts.py](aisuite/agents/artifacts.py)
- [aisuite/agents/policies.py](aisuite/agents/policies.py)
- [aisuite/agents/postgres_state_store.py](aisuite/agents/postgres_state_store.py)
- [aisuite/agents/state_store.py](aisuite/agents/state_store.py)
- [aisuite/agents/tools.py](aisuite/agents/tools.py)
- [aisuite/agents/utils.py](aisuite/agents/utils.py)
- [tests/agents/__init__.py](tests/agents/__init__.py)
- [tests/agents/test_continuation.py](tests/agents/test_continuation.py)
- [tests/agents/test_tool_policy.py](tests/agents/test_tool_policy.py)

</details>



This page documents the mechanisms for governing tool execution and persisting agent session data within the `aisuite` Agents API. Tool Policies provide a security and control layer over LLM-driven tool calls, while State Stores and Artifact Stores handle the persistence of multi-turn conversation history and large binary data.

## Tool Policies

Tool policies are responsible for evaluating whether a specific tool call initiated by an LLM should be executed. Policies are invoked by the `Runner` during the execution loop before any Python function or MCP tool is called [aisuite/agents/runner.py]().

### Policy Types

The framework provides several built-in policy implementations in `aisuite.agents.policies`:

| Class | Description |
| :--- | :--- |
| `AllowAllToolPolicy` | Default policy. Permits all tool calls without restriction [aisuite/agents/policies.py:17-19](). |
| `DenyAllToolPolicy` | Blocks every tool call. Useful for "read-only" agent modes [aisuite/agents/policies.py:22-27](). |
| `AllowToolsPolicy` | An allowlist policy that only permits tools whose names are in a provided list [aisuite/agents/policies.py:30-40](). |
| `RequireApprovalPolicy` | Wraps a custom callback function that can implement complex logic or human-in-the-loop approvals [aisuite/agents/policies.py:43-61](). |

### Tool Execution Flow and Policy Enforcement

The following diagram illustrates how a `ToolPolicy` interacts with the `Runner` and the `Agent` during a turn.

**Diagram: Tool Policy Decision Flow**
```mermaid
sequenceDiagram
    participant R as Runner
    participant P as ToolPolicy
    participant T as ToolFunction
    participant TS as TraceSink

    R->>R: Receive tool_calls from LLM
    loop For each tool_call
        R->>P: evaluate(ToolPolicyContext)
        Note over P: Context includes agent_name,<br/>tool_name, and arguments
        P-->>R: ToolPolicyDecision(allowed, reason)
        R->>TS: emit "tool.allowed" event
        
        alt allowed is True
            R->>TS: emit "tool.started"
            R->>T: Execute Python Function
            T-->>R: Return Result
            R->>TS: emit "tool.completed"
        else allowed is False
            R->>R: Append Deny Message to History
            Note over R: "Tool call denied by policy"
        end
    end
```
Sources: [aisuite/agents/policies.py:1-61](), [tests/agents/test_tool_policy.py:18-74](), [tests/agents/test_tool_policy.py:146-177]()

## State Stores

`StateStore` implementations manage the persistence of `RunState` objects, which contain the message history, execution steps, and metadata for a specific `thread_id` [aisuite/agents/state_store.py:53-61]().

### Implementations

1.  **`InMemoryStateStore`**: Stores states in a Python dictionary. Data is lost when the process terminates. Ideal for testing and ephemeral sessions [aisuite/agents/state_store.py:68-98]().
2.  **`FileStateStore`**: Persists states as JSON files in a local directory (default: `.aisuite/state`). It uses atomic writes via temporary files to prevent corruption [aisuite/agents/state_store.py:101-148]().
3.  **`PostgresStateStore`**: A production-grade store using PostgreSQL. It stores the "head" of a thread in `agent_thread_heads` and individual messages in `agent_messages` to allow for efficient history management and compaction [aisuite/agents/postgres_state_store.py:95-131]().

### Optimistic Concurrency
All state stores support optimistic concurrency control via a `revision` counter. If a `save_state` call provides an expected revision that does not match the current stored revision, a `StateConflictError` is raised [aisuite/agents/state_store.py:15-16](), [aisuite/agents/state_store.py:171-182]().

**Diagram: State Persistence Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Context)"
        UserMsg["'User: What is the weather?'"]
        AsstMsg["'Assistant: It is sunny.'"]
    end

    subgraph "Code Entity Space (aisuite.agents)"
        RS["RunState (class)"]
        SRS["StoredRunState (dataclass)"]
        SS["StateStore (Protocol)"]
        
        subgraph "Implementations"
            IM["InMemoryStateStore"]
            FS["FileStateStore"]
            PS["PostgresStateStore"]
        end
    end

    UserMsg --> RS
    AsstMsg --> RS
    RS -->|wrapped in| SRS
    SRS --> SS
    SS --> IM
    SS --> FS
    SS --> PS
    
    PS --> DB_T1[("Table: agent_thread_heads")]
    PS --> DB_T2[("Table: agent_messages")]
```
Sources: [aisuite/agents/state_store.py:19-50](), [aisuite/agents/state_store.py:53-61](), [aisuite/agents/postgres_state_store.py:12-26]()

## Artifact Store

The `ArtifactStore` is designed to handle large data payloads (e.g., long tool outputs, file contents) that would otherwise bloat the LLM context or the primary state database [aisuite/agents/artifact_store.py:54-65]().

### Dehydration and Hydration
*   **Dehydration**: When a message or tool result exceeds a character threshold (default 20,000), the `ArtifactStore` saves the full content and replaces it in the message history with an `ArtifactRef`. This reference includes a small preview and a URI [aisuite/agents/artifacts.py:16-33](), [aisuite/agents/artifacts.py:101-114]().
*   **Hydration**: Before sending messages to the LLM or returning them to the user, the system can "re-hydrate" these references by fetching the full content from the store [aisuite/agents/artifacts.py:36-42]().

### Implementations
*   **`InMemoryArtifactStore`**: Ephemeral storage using `memory://` URIs [aisuite/agents/artifact_store.py:68-93]().
*   **`FileArtifactStore`**: Persists binary data to disk (default: `.aisuite/artifacts`) using `artifact://` URIs [aisuite/agents/artifact_store.py:111-147]().

### Artifact Structure
An `ArtifactRef` contains:
*   `artifact_id`: Unique identifier [aisuite/agents/artifact_store.py:16]().
*   `uri`: Location of the data [aisuite/agents/artifact_store.py:17]().
*   `media_type`: e.g., `text/plain` [aisuite/agents/artifact_store.py:18]().
*   `size_bytes`: Length of the payload [aisuite/agents/artifact_store.py:19]().
*   `metadata`: Includes a SHA-256 hash of the content [aisuite/agents/artifact_store.py:20](), [aisuite/agents/artifact_store.py:198-207]().

Sources: [aisuite/agents/artifact_store.py:14-31](), [aisuite/agents/artifacts.py:8-13](), [aisuite/agents/artifacts.py:45-70]()

---

# Page: Toolkits

# Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/__init__.py](aisuite/__init__.py)
- [aisuite/agents/context.py](aisuite/agents/context.py)
- [aisuite/agents/runner.py](aisuite/agents/runner.py)
- [aisuite/agents/types.py](aisuite/agents/types.py)
- [aisuite/toolkits/files.py](aisuite/toolkits/files.py)
- [examples/agents/simple_agent.py](examples/agents/simple_agent.py)
- [platform/coworker/agents/base.py](platform/coworker/agents/base.py)
- [platform/coworker/automation/tools.py](platform/coworker/automation/tools.py)
- [platform/coworker/conversations.py](platform/coworker/conversations.py)
- [platform/coworker/providers/openai_provider.py](platform/coworker/providers/openai_provider.py)
- [tests/agents/test_agent_integration_flows.py](tests/agents/test_agent_integration_flows.py)
- [tests/agents/test_trace_output.py](tests/agents/test_trace_output.py)

</details>



The `aisuite.toolkits` module provides collections of pre-built, domain-specific tools designed for use with the Agents API. These toolkits abstract complex system operations—such as filesystem manipulation, git repository management, and shell execution—into standard Python functions that can be passed directly to an `Agent` [aisuite/agents/types.py:35-41]().

By using these toolkits, developers can equip agents with "capabilities" that include built-in safety features, such as path-scoping for file operations and approval requirements for high-risk actions [aisuite/toolkits/files.py:94-127]().

## Filesystem Toolkit (`files`)

The `files()` toolkit provides a suite of tools for interacting with the local filesystem. It supports multi-root configurations and enforces read/write permissions at the tool level [aisuite/toolkits/files.py:22-39]().

### Implementation and Security
The toolkit is implemented via the `FileToolkit` class, which manages the underlying logic for path resolution and safety checks [aisuite/toolkits/files.py:228-238](). 

*   **Scoping:** Operations are restricted to a defined `root` or a list of `roots`. Relative paths provided by the LLM are resolved against the primary root [aisuite/toolkits/files.py:33-36]().
*   **Permissions:** Write-access tools (e.g., `write_file`, `apply_patch`) are only included in the returned tool list if `allow_write` is enabled or a root is marked as writable [aisuite/toolkits/files.py:128-160]().
*   **Risk Levels:** Tools are annotated with `ToolMetadata`. Read operations are marked as `low` risk, while write operations are marked as `medium` risk and typically set `requires_approval=True` [aisuite/toolkits/files.py:163-208]().

### Data Flow: File Read Operation

The following diagram illustrates how a natural language request to read a file flows through the agent into the `FileToolkit` entity space.

**NL to Code Entity Mapping: File Reading**

```mermaid
sequenceDiagram
    participant U as "User (Natural Language)"
    participant R as "Runner.run_sync()"
    participant A as "Agent Entity"
    participant FT as "FileToolkit.read_file()"
    
    U->>R: "What is in config.py?"
    R->>A: "Process message with tools"
    A-->>R: "Call read_file(path='config.py')"
    R->>FT: "read_file('config.py')"
    Note over FT: [aisuite/toolkits/files.py:64-66]
    FT-->>R: "UTF-8 Content String"
    R-->>U: "The config.py file contains..."
```

**Sources:** [aisuite/toolkits/files.py:22-209](), [aisuite/agents/runner.py:74-150](), [aisuite/agents/types.py:92-112]()

### Available Tools

| Tool Name | Capability | Risk Level | Description |
| :--- | :--- | :--- | :--- |
| `list_files` | `list_files` | Low | Lists files under roots with pattern matching [aisuite/toolkits/files.py:50-62](). |
| `read_file` | `read_file` | Low | Reads full UTF-8 content of a file [aisuite/toolkits/files.py:64-66](). |
| `read_file_lines` | `read_file_lines` | Low | Reads specific line ranges to save context [aisuite/toolkits/files.py:68-78](). |
| `search_files` | `search_files` | Low | Performs text search across files [aisuite/toolkits/files.py:80-92](). |
| `write_file` | `write_file` | Medium | Creates or overwrites a file (Gated) [aisuite/toolkits/files.py:130-136](). |
| `replace_in_file`| `edit_file` | Medium | Exact string replacement in a file (Gated) [aisuite/toolkits/files.py:146-158](). |
| `apply_patch` | `apply_patch` | Medium | Applies Codex-style patch envelopes (Gated) [aisuite/toolkits/files.py:142-144](). |

**Sources:** [aisuite/toolkits/files.py:94-208]()

## Integration with Agents

Toolkits are integrated into an agent by adding the function calls to the `Agent.tools` list. When using `Runner.run()`, these tools are automatically converted into JSON schemas for the LLM and executed locally when the LLM generates a `tool_call` [aisuite/agents/runner.py:134-148]().

### Architecture: Tool Execution and Tracing

The diagram below shows how toolkit functions (Code Entity Space) are associated with the execution loop and tracing system.

**Tool Execution and Trace Association**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Prompt"]
    end

    subgraph "Code Entity Space"
        Runner["Runner.run_sync()"]
        AgentObj["Agent(tools=[files(...)])"]
        T_Meta["ToolMetadata(risk_level, requires_approval)"]
        Policy["ToolPolicy.evaluate()"]
        ToolkitFn["FileToolkit.write_file()"]
        Trace["TraceSink.emit_event('tool.call')"]
    end

    Input --> Runner
    Runner --> AgentObj
    AgentObj --> T_Meta
    Runner --> Policy
    Policy -- "If Allowed" --> ToolkitFn
    ToolkitFn --> Trace
```

**Sources:** [aisuite/agents/runner.py:74-180](), [aisuite/agents/types.py:35-41](), [aisuite/agents/types.py:92-112](), [aisuite/toolkits/files.py:161-170]()

## Automation Toolkits

Beyond standard system tools, `aisuite` provides patterns for "Gated" automation tools, as seen in the `scheduling_tools` implementation [platform/coworker/automation/tools.py:119-124]().

### Gated Execution Pattern
The `_gated` helper function is used to wrap toolkit functions with specific metadata that the `Runner` uses to determine if a tool requires user intervention before execution [platform/coworker/automation/tools.py:105-117]().

*   **Metadata Injection:** Sets `__aisuite_tool_metadata__` with `requires_approval=True` [platform/coworker/automation/tools.py:108-114]().
*   **Risk Categorization:** Groups tools into categories like "automation" or "filesystem" for policy-based filtering [platform/coworker/automation/tools.py:110]().

**Sources:** [platform/coworker/automation/tools.py:105-117](), [aisuite/agents/types.py:92-112]()

---

# Page: Tracing and Observability

# Tracing and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/agents/viewer.py](aisuite/agents/viewer.py)
- [aisuite/tracing/__init__.py](aisuite/tracing/__init__.py)
- [aisuite/tracing/sinks.py](aisuite/tracing/sinks.py)
- [aisuite/tracing/static/viewer/assets/index-C29aAR1d.js](aisuite/tracing/static/viewer/assets/index-C29aAR1d.js)
- [aisuite/tracing/static/viewer/assets/index-C2bMCWqj.css](aisuite/tracing/static/viewer/assets/index-C2bMCWqj.css)
- [aisuite/tracing/static/viewer/index.html](aisuite/tracing/static/viewer/index.html)
- [aisuite/tracing/store.py](aisuite/tracing/store.py)
- [aisuite/tracing/viewer.py](aisuite/tracing/viewer.py)
- [cli/py/aisuite-code-cli/README.md](cli/py/aisuite-code-cli/README.md)
- [cli/py/aisuite-code-cli/TRY_IT.md](cli/py/aisuite-code-cli/TRY_IT.md)
- [cli/py/aisuite-code-cli/aisuite_code_cli/__init__.py](cli/py/aisuite-code-cli/aisuite_code_cli/__init__.py)
- [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py](cli/py/aisuite-code-cli/aisuite_code_cli/agent.py)
- [tests/agents/test_trace_sinks.py](tests/agents/test_trace_sinks.py)
- [tests/agents/test_viewer.py](tests/agents/test_viewer.py)

</details>



The `aisuite` tracing system provides a structured way to record, store, and visualize the execution of AI agents. It captures granular events such as model requests, tool invocations, and run lifecycle changes, allowing developers to inspect agent behavior through a web-based viewer.

## Architecture Overview

The tracing system is built around four primary components:
1.  **TraceEvent**: The standardized data structure for all telemetry.
2.  **TraceSink**: The transport layer that determines where events are sent.
3.  **TraceStore**: The storage layer that persists and reconstructs traces into coherent "runs".
4.  **ViewerServer**: A lightweight HTTP server that serves a React-based UI for inspecting traces.

### Data Flow

The following diagram illustrates how telemetry moves from the `Runner` to the end-user's browser.

**Telemetry Pipeline**
```mermaid
graph TD
    subgraph "Execution Space"
        A["Runner.run_sync()"] -- "emits" --> B["TraceEvent"]
    end

    subgraph "Transport Space"
        B --> C{"TraceSink"}
        C -- "InMemoryTraceSink" --> D["List[TraceEvent]"]
        C -- "LocalTraceSink" --> E["JsonlTraceStore"]
        C -- "HttpTraceSink" --> F["Remote API"]
        C -- "TraceStoreSink" --> G["TraceStore Implementation"]
    end

    subgraph "Storage Space"
        E --> H[".aisuite/events.jsonl"]
        G --> I["InMemoryTraceStore"]
    end

    subgraph "Visualization Space"
        H --> J["ViewerServer"]
        I --> J
        J -- "JSON API" --> K["viewer-ui (React)"]
    end
```
Sources: [aisuite/tracing/sinks.py:77-142](), [aisuite/tracing/store.py:9-34](), [aisuite/tracing/viewer.py:330-360]()

---

## Trace Events

All tracing data is encapsulated in the `TraceEvent` dataclass. Every event is associated with a `trace_id` (representing a single run) and an `event_type`.

Key event types defined in `aisuite/tracing/sinks.py` [18-30]():
- `run.started`, `run.completed`, `run.failed`: Lifecycle of an agent execution.
- `model.send`, `model.response`, `model.error`: Interactions with the LLM provider.
- `tool.started`, `tool.completed`, `tool.failed`: Execution of individual tools.
- `tool.allowed`, `tool.denied`: Permission checks for gated tools.

The `TraceEvent` also supports `span_id` and `parent_span_id` for hierarchical execution tracking [aisuite/tracing/sinks.py:48-49]().

---

## Trace Sinks

A `TraceSink` is a protocol [aisuite/tracing/sinks.py:77-78]() that defines a single method: `emit(event: TraceEvent)`.

| Sink Type | Class Name | Description |
| :--- | :--- | :--- |
| **In-Memory** | `InMemoryTraceSink` | Stores events in a local list; useful for testing [aisuite/tracing/sinks.py:135-142](). |
| **Local File** | `LocalTraceSink` | Appends events to a JSONL file (default: `.aisuite/events.jsonl`) [aisuite/tracing/sinks.py:81-88](). |
| **HTTP** | `HttpTraceSink` | POSTs events to a remote endpoint. Can fail silently if configured [aisuite/tracing/sinks.py:98-133](). |
| **Store Proxy** | `TraceStoreSink` | Forwards events directly to a `TraceStore` implementation [aisuite/tracing/sinks.py:90-95](). |

### Global Configuration
Sinks can be configured globally using `ai.tracing.configure(*sinks)` [aisuite/tracing/sinks.py:146-149](). When a `Runner` executes, it automatically fetches these sinks via `get_configured_sinks()` unless specific sinks are passed to the `run` method.

---

## Trace Stores

`TraceStore` is the protocol [aisuite/tracing/store.py:9-34]() responsible for persisting records and reconstructing them into "Runs" for the viewer.

### Implementation Classes
1.  **`JsonlTraceStore`**: Manages persistence to a local file. It uses `append_records` to perform efficient write-ahead logging [aisuite/tracing/store.py:36-102]().
2.  **`InMemoryTraceStore`**: Stores records in a Python list. Ideal for short-lived sessions or ephemeral viewer instances [aisuite/tracing/store.py:104-145]().

### Run Reconstruction
Because the storage is event-based, the `reconstruct_runs` function [aisuite/tracing/store.py:162-214]() processes raw records to build a unified view of a run. It merges fields from `run.started` and `run.completed` events, counts messages, and aggregates steps into a structured dictionary used by the UI.

---

## Viewer and UI

The `ViewerServer` provides a web interface to inspect traces. It can be started programmatically or via the CLI.

### Code Entity Mapping
The following diagram maps the Viewer's logical components to their Python implementation.

**Viewer System Components**
```mermaid
classDiagram
    class ViewerServer {
        +ThreadingHTTPServer server
        +TraceStore store
        +ArtifactStore artifact_store
        +start()
        +stop()
    }
    class ViewerTraceState {
        +TraceStore store
        +get_run(trace_id)
        +list_runs()
    }
    class BaseHTTPRequestHandler {
        <<System>>
    }

    ViewerServer *-- ViewerTraceState : manages
    ViewerServer --|> BaseHTTPRequestHandler : implements routes
    ViewerTraceState o-- TraceStore : queries
```
Sources: [aisuite/tracing/viewer.py:330-410](), [aisuite/tracing/viewer.py:284-327]()

### Key Functions
- **`start_viewer()`**: The primary entry point. It initializes a `ViewerServer` on a background thread and returns the instance [aisuite/tracing/viewer.py:448-471]().
- **`ViewerServer.do_GET()`**: Handles API routes including `/api/runs`, `/api/runs/{trace_id}`, and `/api/artifacts/{id}` [aisuite/tracing/viewer.py:350-385]().
- **`prepare_viewer_run_summaries()`**: Optimizes run data for the sidebar list by stripping heavy fields like full message histories [aisuite/tracing/viewer.py:236-258]().

### Viewer UI
The UI is a single-page React application. By default, the `ViewerServer` looks for the UI assets in:
1.  The package's static directory: `aisuite/tracing/static/viewer` [aisuite/tracing/viewer.py:18]().
2.  The repository source: `viewer-ui/dist` [aisuite/tracing/viewer.py:19]().

If no pre-built UI is found, it serves a fallback `VIEWER_HTML` string containing a basic embedded viewer [aisuite/tracing/viewer.py:23-160]().

---

## Usage Example

To trace an agent run and view it locally:

```python
import aisuite as ai

# 1. Setup a local sink
sink = ai.tracing.LocalTraceSink("my_traces.jsonl")
ai.tracing.configure(sink)

# 2. Run the agent
agent = ai.Agent(name="researcher", model="openai:gpt-4o")
ai.Runner.run_sync(agent, "What is the capital of France?")

# 3. Launch the viewer
ai.tracing.start_viewer("my_traces.jsonl")
```
Sources: [tests/agents/test_viewer.py:18-36](), [aisuite/tracing/sinks.py:146-149]()

---

# Page: Providers

# Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [aisuite/framework/__init__.py](aisuite/framework/__init__.py)
- [aisuite/providers/azure_provider.py](aisuite/providers/azure_provider.py)
- [aisuite/providers/xai_provider.py](aisuite/providers/xai_provider.py)
- [guides/README.md](guides/README.md)
- [guides/anthropic.md](guides/anthropic.md)
- [guides/aws.md](guides/aws.md)
- [guides/azure.md](guides/azure.md)
- [guides/deepseek.md](guides/deepseek.md)
- [guides/google.md](guides/google.md)
- [guides/huggingface.md](guides/huggingface.md)
- [guides/mistral.md](guides/mistral.md)
- [guides/openai.md](guides/openai.md)
- [guides/xai.md](guides/xai.md)

</details>



Providers are the core abstraction layer in aisuite that enables a unified interface to 13+ LLM services and 3+ ASR (Automatic Speech Recognition) services. Each provider implements the `Provider` abstract base class for chat completions or the `Audio.Transcription` abstract base class for audio transcription, translating between aisuite's standardized API and provider-specific APIs.

This page documents the provider system architecture, supported providers, and implementation patterns. For provider-specific setup and features, see subsections [Provider Overview](#9.1) through [Other Providers](#9.8). For configuration details, see [Configuration](#2.2).

## Provider Architecture

Providers implement an adapter pattern, translating between aisuite's standardized API and provider-specific APIs. The system supports two types of providers:

1.  **Chat Completion Providers** - Implement `Provider` ABC with `chat_completions_create()` method.
2.  **Audio Transcription Providers** - Implement `Audio.Transcription` ABC with `create()` and `create_stream_output()` methods.

### Provider Class Hierarchy

**Title: Provider Abstract Base Classes and Implementations**

```mermaid
classDiagram
    class Provider {
        <<abstract>>
        +chat_completions_create(model, messages, **kwargs) ChatCompletionResponse
    }
    
    class Audio_Transcription {
        <<abstract>>
        +create(model, file, **kwargs) TranscriptionResult
        +create_stream_output(model, audio_stream, **kwargs) Iterator
    }
    
    Provider <|-- OpenaiProvider
    Provider <|-- AnthropicProvider
    Provider <|-- AwsProvider
    Provider <|-- AzureProvider
    Provider <|-- GoogleProvider
    Provider <|-- MistralProvider
    Provider <|-- GroqProvider
    Provider <|-- CerebrasProvider
    Provider <|-- DeepseekProvider
    Provider <|-- CohereProvider
    Provider <|-- NebiusProvider
    Provider <|-- OllamaProvider
    Provider <|-- FireworksProvider
    Provider <|-- TogetherProvider
    Provider <|-- HuggingfaceProvider
    Provider <|-- InceptionProvider
    Provider <|-- XaiProvider
    
    Audio_Transcription <|-- OpenaiAudioProvider
    Audio_Transcription <|-- DeepgramProvider
    Audio_Transcription <|-- GoogleAudioProvider
```

Sources: [aisuite/provider.py:1-20](), [aisuite/providers/azure_provider.py:81](), [aisuite/providers/xai_provider.py:16](), [aisuite/providers/mistral_provider.py:40]()

### Dynamic Provider Loading via ProviderFactory

Providers are loaded dynamically using `ProviderFactory`, which uses Python's `importlib` to discover and instantiate providers based on naming conventions.

**Title: ProviderFactory Dynamic Loading Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Client as "Client"
    participant Factory as "ProviderFactory"
    participant importlib
    participant ProviderModule as "*_provider.py"
    participant ProviderClass as "*Provider"
    participant API as "External API"

    User->>Client: "chat.completions.create(<br/>model='openai:gpt-4')"
    Client->>Client: "parse_model_id()<br/>→ provider='openai', model='gpt-4'"
    Client->>Factory: "get_provider('openai')"
    
    alt "Provider cached"
        Factory-->>Client: "Return cached instance"
    else "Provider not cached"
        Factory->>importlib: "import_module(<br/>'aisuite.providers.openai_provider')"
        importlib->>ProviderModule: "Load module"
        ProviderModule-->>importlib: "Module loaded"
        Factory->>ProviderClass: "getattr(module, 'OpenaiProvider')"
        Factory->>ProviderClass: "__init__(**config)"
        ProviderClass-->>Factory: "Provider instance"
        Factory->>Factory: "Cache instance"
        Factory-->>Client: "Return provider instance"
    end
    
    Client->>ProviderClass: "chat_completions_create(<br/>model='gpt-4', messages=[...])"
    ProviderClass->>API: "HTTP POST with provider-specific format"
    API-->>ProviderClass: "Provider-specific response"
    ProviderClass->>ProviderClass: "transformer.convert_response()"
    ProviderClass-->>Client: "ChatCompletionResponse"
    Client-->>User: "Standardized response"
```

Sources: [aisuite/provider_factory.py:1-40]()

## Supported Providers

### Chat Completion Providers

Aisuite supports a wide range of LLM providers. For details, see [Provider Overview](#9.1).

| Provider | Model Format | Environment Variable | Implementation File |
| :--- | :--- | :--- | :--- |
| OpenAI | `openai:model` | `OPENAI_API_KEY` | [aisuite/providers/openai_provider.py]() |
| Anthropic | `anthropic:model` | `ANTHROPIC_API_KEY` | [aisuite/providers/anthropic_provider.py]() |
| AWS Bedrock | `aws:model` | `AWS_ACCESS_KEY_ID` | [aisuite/providers/aws_provider.py]() |
| Google Vertex | `google:model` | `GOOGLE_PROJECT_ID` | [aisuite/providers/google_provider.py]() |
| Azure OpenAI | `azure:model` | `AZURE_API_KEY` | [aisuite/providers/azure_provider.py]() |
| xAI | `xai:model` | `XAI_API_KEY` | [aisuite/providers/xai_provider.py]() |
| Mistral | `mistral:model` | `MISTRAL_API_KEY` | [aisuite/providers/mistral_provider.py]() |
| DeepSeek | `deepseek:model` | `DEEPSEEK_API_KEY` | [aisuite/providers/deepseek_provider.py]() |

Sources: [.env.sample:1-51](), [guides/README.md:1-21](), [aisuite/providers/azure_provider.py:81-92](), [aisuite/providers/xai_provider.py:21-36]()

## Provider Implementation Patterns

### Pattern 1: OpenAI-Compliant Providers

Many providers (e.g., DeepSeek, Cerebras, xAI) use the OpenAI API format or leverage `OpenAICompliantMessageConverter` for response normalization.

**Title: xAI Provider Pattern (HTTPX Direct Call)**

```mermaid
graph TB
    ProviderClass["XaiProvider<br/>(xai_provider.py:16)"]
    
    ProviderClass --> Init["__init__(**config)<br/>(lines 23-36)"]
    ProviderClass --> ChatMethod["chat_completions_create()<br/>(lines 38-66)"]
    
    Init --> SetAPIKey["config.get('api_key',<br/>os.getenv('XAI_API_KEY'))<br/>(line 28)"]
    Init --> CreateTransformer["self.transformer =<br/>XaiMessageConverter()<br/>(line 36)"]
    
    ChatMethod --> Transform["transformer.convert_request(messages)<br/>(line 43)"]
    ChatMethod --> CallAPI["httpx.post(BASE_URL)<br/>(line 58)"]
    ChatMethod --> ConvertResponse["transformer.convert_response(json)<br/>(line 62)"]
```

Sources: [aisuite/providers/xai_provider.py:16-67](), [aisuite/providers/message_converter.py:11-80]()

### Pattern 2: Custom Message Conversion

Providers like AWS Bedrock and Azure require custom converters to handle specific message formats and tool-calling structures.

**Title: Azure Provider Custom Converter Architecture**

```mermaid
graph TB
    AzureProvider["AzureProvider<br/>(azure_provider.py:81)"]
    AzureConverter["AzureMessageConverter<br/>(azure_provider.py:40)"]
    
    AzureProvider --> Init["__init__(**config)<br/>(lines 82-92)"]
    AzureProvider --> ChatMethod["chat_completions_create()<br/>(lines 94-136)"]
    
    Init --> SetBaseURL["self.base_url = ...<br/>(line 83)"]
    Init --> SetTransformer["self.transformer =<br/>AzureMessageConverter()<br/>(line 92)"]
    
    ChatMethod --> ConvertReq["transformer.convert_request(messages)<br/>(line 104)"]
    ChatMethod --> Request["urllib.request.Request(url, body)<br/>(line 126)"]
    ChatMethod --> ConvertResp["transformer.convert_response(resp_json)<br/>(line 130)"]
    
    AzureConverter --> RespLogic["convert_response()<br/>(lines 53-78)"]
    RespLogic --> ToolHandle["Handle tool_calls<br/>(lines 64-76)"]
```

Sources: [aisuite/providers/azure_provider.py:40-136]()

## Provider Details (Child Pages)

### [Provider Overview](#9.1)
A comprehensive list of all supported providers, their primary use cases (Chat vs. ASR), and model string formats. For details, see [Provider Overview](#9.1).

### [OpenAI](#9.2)
Documentation for OpenAI models (GPT-4, GPT-3.5) and Whisper ASR. Requires `OPENAI_API_KEY`. For details, see [OpenAI](#9.2).
Sources: [guides/openai.md:1-45](), [.env.sample:1-2]()

### [Anthropic](#9.3)
Support for Claude models. Includes documentation on tool calling and system message handling. For details, see [Anthropic](#9.3).
Sources: [guides/anthropic.md:1-48](), [.env.sample:4-5]()

### [AWS Bedrock](#9.4)
Details on configuring AWS Bedrock, including IAM credentials (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`) and model access. For details, see [AWS Bedrock](#9.4).
Sources: [guides/aws.md:1-72](), [.env.sample:7-10]()

### [Google Vertex AI](#9.5)
Setup for Gemini models and Google Speech. Requires `GOOGLE_APPLICATION_CREDENTIALS` (JSON key path). For details, see [Google Vertex AI](#9.5).
Sources: [guides/google.md:1-93](), [.env.sample:18-21]()

### [Deepgram](#9.6)
Specialized ASR provider supporting batch and streaming transcription. For details, see [Deepgram](#9.6).

### [Azure OpenAI](#9.7)
Deployment-based configuration for Azure AI Foundry models. Requires `AZURE_BASE_URL` and `AZURE_API_KEY`. For details, see [Azure OpenAI](#9.7).
Sources: [aisuite/providers/azure_provider.py:9-37](), [guides/azure.md:1-63]()

### [Other Providers](#9.8)
Quick start guides for Mistral, Groq, Cerebras, Cohere, Hugging Face, xAI, DeepSeek, and local providers like Ollama or LM Studio. For details, see [Other Providers](#9.8).
Sources: [guides/README.md:1-21](), [guides/mistral.md:1-50](), [guides/huggingface.md:1-57](), [guides/deepseek.md:1-47]()

---

# Page: Provider Overview

# Provider Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [README.md](README.md)
- [aisuite/providers/xai_provider.py](aisuite/providers/xai_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [guides/README.md](guides/README.md)
- [guides/deepseek.md](guides/deepseek.md)
- [guides/mistral.md](guides/mistral.md)
- [guides/xai.md](guides/xai.md)

</details>



This document lists all AI providers supported by aisuite, their capabilities (LLM chat completions and/or audio transcription), and guidance on selecting the appropriate provider for your use case.

---

## Purpose and Scope

This page provides:
- A comprehensive catalog of all supported providers
- Capability matrix (chat completions vs. audio transcription)
- Provider selection criteria
- Installation requirements for each provider
- Model specification format (`provider:model`)

**Related pages:**
- **Core Architecture** - How the provider system works internally
- **Provider System** - Technical details on `ProviderFactory` and dynamic loading
- **Installation** - General installation instructions

---

## Supported Providers Matrix

The following table lists all providers currently supported by aisuite:

| Provider | Chat Completions | Audio Transcription | Optional Dependency | Requires API Key | Special Setup |
|----------|-----------------|---------------------|---------------------|------------------|---------------|
| **OpenAI** | ✓ | ✓ (Whisper) | `openai` | ✓ | None |
| **Anthropic** | ✓ | ✗ | `anthropic` | ✓ | None |
| **AWS Bedrock** | ✓ | ✗ | `boto3` | ✓ (IAM) | Region configuration |
| **Azure OpenAI** | ✓ | ✗ | `openai` | ✓ | Deployment name |
| **Google Vertex AI** | ✓ | ✓ (Speech) | `vertexai`, `google-cloud-speech` | ✗ | Service account, project ID |
| **Deepgram** | ✗ | ✓ | `deepgram-sdk`, `soundfile`, `scipy`, `numpy` | ✓ | None |
| **Mistral** | ✓ | ✗ | `mistralai` | ✓ | None |
| **Groq** | ✓ | ✗ | `groq` | ✓ | None |
| **Cerebras** | ✓ | ✗ | `cerebras_cloud_sdk` | ✓ | None |
| **DeepSeek** | ✓ | ✗ | `openai` | ✓ | Custom base URL |
| **Cohere** | ✓ | ✗ | `cohere` | ✓ | None |
| **Fireworks** | ✓ | ✗ | None | ✓ | None |
| **Together AI** | ✓ | ✗ | None | ✓ | None |
| **Hugging Face** | ✓ | ✗ | None | ✓ (token) | None |
| **WatsonX** | ✓ | ✗ | `ibm-watsonx-ai` | ✓ | Service URL, project ID |
| **xAI** | ✓ | ✗ | None | ✓ | None |
| **Sambanova** | ✓ | ✗ | None | ✓ | None |
| **Inception Labs** | ✓ | ✗ | None | ✓ | None |
| **Nebius** | ✓ | ✗ | None | ✓ | None |
| **Ollama** | ✓ | ✗ | None | ✗ | Local installation |
| **OpenRouter** | ✓ | ✗ | None | ✓ | None |
| **LM Studio** | ✓ | ✗ | None | ✗ | Local installation |

**Sources:**
- [README.md:43-45]()
- [.env.sample:1-51]()
- [guides/README.md:6-20]()

---

## Provider Architecture Map

The diagram below bridges the natural language model selection to the specific code entities that handle the request.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Request: 'openai:gpt-4o'"]
        AudioReq["Audio Request: 'deepgram:nova-2'"]
    end

    subgraph "Code Entity Space: Client Layer"
        Client["aisuite.Client"]
        ChatCompletions["Client.chat.completions.create()"]
        AudioTranscriptions["Client.audio.transcriptions.create()"]
    end
    
    subgraph "Code Entity Space: Provider Factory"
        ProviderFactory["ProviderFactory<br/>aisuite/framework/provider_factory.py"]
        Discovery["importlib.import_module()"]
    end
    
    subgraph "Code Entity Space: Provider Implementations"
        Provider["Provider (ABC)<br/>aisuite/provider.py"]
        
        OpenAI["OpenaiProvider<br/>aisuite/providers/openai_provider.py"]
        Anthropic["AnthropicProvider<br/>aisuite/providers/anthropic_provider.py"]
        XAI["XaiProvider<br/>aisuite/providers/xai_provider.py"]
        Deepgram["DeepgramProvider<br/>aisuite/providers/deepgram_provider.py"]
        Mistral["MistralProvider<br/>aisuite/providers/mistral_provider.py"]
    end
    
    UserReq --> ChatCompletions
    AudioReq --> AudioTranscriptions
    
    ChatCompletions --> ProviderFactory
    AudioTranscriptions --> ProviderFactory
    
    ProviderFactory --> Discovery
    Discovery --> OpenAI
    Discovery --> Anthropic
    Discovery --> XAI
    Discovery --> Deepgram
    Discovery --> Mistral
    
    Provider --> OpenAI
    Provider --> Anthropic
    Provider --> XAI
    Provider --> Deepgram
    Provider --> Mistral
```

**Sources:**
- [README.md:78-96]()
- [aisuite/providers/xai_provider.py:16-19]()
- [examples/asr_example.ipynb:55-82]()

---

## Provider Model String Format

All providers use a unified format for specifying models:

```
"provider:model"
```

**Examples:**

| Provider | Model String Example | Description |
|----------|---------------------|-------------|
| OpenAI | `"openai:gpt-4o"` | GPT-4o model [README.md:82]() |
| Anthropic | `"anthropic:claude-3-5-sonnet-20240620"` | Claude 3.5 Sonnet [README.md:82]() |
| xAI | `"xai:grok-beta"` | Grok Beta model [guides/xai.md:16]() |
| DeepSeek | `"deepseek:deepseek-chat"` | DeepSeek Chat [guides/deepseek.md:31]() |
| Mistral | `"mistral:mistral-large-latest"` | Mistral Large [guides/mistral.md:34]() |
| Ollama | `"ollama:llama3.3"` | Local Llama 3.3 [docs/chat-completions-quickstart.md:62]() |
| Deepgram | `"deepgram:nova-2"` | Nova-2 ASR model [examples/asr_example.ipynb:72]() |

---

## Provider Selection Criteria

```mermaid
graph TD
    Start["Need to choose a provider?"]
    
    Start --> UseCase{"What's your<br/>use case?"}
    
    UseCase -->|"Chat"| ChatDecision{"Key<br/>requirements?"}
    UseCase -->|"Audio transcription"| ASRDecision{"Model<br/>preference?"}
    
    ChatDecision -->|"Speed"| Speed["Groq, Cerebras, Sambanova"]
    ChatDecision -->|"Local/Privacy"| Local["Ollama, LM Studio"]
    ChatDecision -->|"Enterprise"| Enterprise["Azure, AWS Bedrock, WatsonX"]
    ChatDecision -->|"Open Source"| OpenSource["Hugging Face, Together AI, Fireworks"]
    
    ASRDecision -->|"Whisper"| OpenAIWhisper["OpenAI"]
    ASRDecision -->|"Nova-2"| DG["Deepgram"]
    ASRDecision -->|"Google Speech"| GoogleASR["Google Vertex"]
    
    Local --> PrivacyNote["No API keys required<br/>Data stays local"]
    Enterprise --> ComplianceNote["SLA and VPC support"]
```

### Key Decision Factors

| Factor | Considerations |
|--------|---------------|
| **Latency** | Groq and Cerebras are optimized for high-speed inference. |
| **Cost** | DeepSeek and Mistral offer competitive pricing for high-quality models. |
| **Privacy** | Ollama and LM Studio run models locally on your hardware [guides/README.md:18-20](). |
| **Compliance** | Azure OpenAI and AWS Bedrock provide enterprise-grade security and VPC integration [guides/README.md:7-8](). |
| **Transcription** | Deepgram supports `punctuate` and `diarize` parameters [examples/asr_example.ipynb:75](). |

---

## Installation and Dependencies

### Core Installation

```bash
# Minimal installation (no providers)
pip install aisuite
```

### Provider-Specific Installation

You can install provider SDKs as extras:

```bash
# Single provider
pip install 'aisuite[anthropic]'

# All providers
pip install 'aisuite[all]'
```

**Sources:**
- [README.md:55-59]()
- [docs/chat-completions-quickstart.md:7-11]()

---

## Configuration Requirements

Each provider requires specific environment variables or configuration passed to the `Client`.

### Environment Variable Reference

```mermaid
graph TB
    subgraph "API Key Variables"
        OPENAI_API_KEY["OPENAI_API_KEY"]
        ANTHROPIC_API_KEY["ANTHROPIC_API_KEY"]
        XAI_API_KEY["XAI_API_KEY"]
        MISTRAL_API_KEY["MISTRAL_API_KEY"]
        DEEPGRAM_API_KEY["DEEPGRAM_API_KEY"]
    end
    
    subgraph "Complex Config: AWS Bedrock"
        AWS_ACCESS_KEY_ID["AWS_ACCESS_KEY_ID"]
        AWS_SECRET_ACCESS_KEY["AWS_SECRET_ACCESS_KEY"]
        AWS_REGION["AWS_REGION"]
    end
    
    subgraph "Complex Config: Google Vertex"
        G_CRED["GOOGLE_APPLICATION_CREDENTIALS"]
        G_PROJ["GOOGLE_PROJECT_ID"]
        G_REG["GOOGLE_REGION"]
    end

    subgraph "Code Implementation"
        XaiProvider["XaiProvider<br/>aisuite/providers/xai_provider.py"]
        ClientInit["ai.Client(config={...})"]
    end

    XAI_API_KEY --> XaiProvider
    ClientInit -.->|"Overrides Env"| OPENAI_API_KEY
```

### Configuration Mapping

| Provider | Required Variables | Sources |
|----------|-------------------|---------|
| **OpenAI** | `OPENAI_API_KEY` | [.env.sample:2]() |
| **Anthropic** | `ANTHROPIC_API_KEY` | [.env.sample:5]() |
| **AWS Bedrock** | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` | [.env.sample:8-10]() |
| **Google** | `GOOGLE_APPLICATION_CREDENTIALS`, `GOOGLE_PROJECT_ID`, `GOOGLE_REGION` | [.env.sample:19-21]() |
| **xAI** | `XAI_API_KEY` | [aisuite/providers/xai_provider.py:28]() |
| **WatsonX** | `WATSONX_SERVICE_URL`, `WATSONX_API_KEY`, `WATSONX_PROJECT_ID` | [.env.sample:36-38]() |
| **Azure** | `AZURE_API_KEY` | [.env.sample:13]() |

**Programmatic Configuration:**
Keys can also be passed directly to the `Client` constructor:
```python
client = ai.Client({
    "openai": {"api_key": "sk-..."},
    "deepgram": {"api_key": "..."}
})
```
**Sources:**
- [docs/chat-completions-quickstart.md:27]()
- [examples/asr_example.ipynb:31-39]()

---

# Page: OpenAI

# OpenAI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/__init__.py](aisuite/framework/__init__.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/azure_provider.py](aisuite/providers/azure_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [guides/anthropic.md](guides/anthropic.md)
- [guides/aws.md](guides/aws.md)
- [guides/azure.md](guides/azure.md)
- [guides/google.md](guides/google.md)
- [guides/huggingface.md](guides/huggingface.md)
- [guides/openai.md](guides/openai.md)

</details>



This document provides technical documentation for the OpenAI Provider in `aisuite`. The OpenAI Provider enables communication with OpenAI's language models (GPT) and audio models (Whisper) through a unified interface, handling authentication, message transformation, and API communication.

## Architecture

The OpenAI Provider integrates into the `aisuite` ecosystem by implementing the `Provider` and `Audio` interfaces. It acts as a bridge between the `aisuite.Client` and the official `openai` Python SDK.

### System Overview and Request Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Audio File"]
    end

    subgraph "Code Entity Space: aisuite.Client"
        Client["Client (aisuite/client.py)"]
        Chat["Chat (aisuite/client.py)"]
        Audio["Audio (aisuite/client.py)"]
    end

    subgraph "Code Entity Space: OpenAI Provider"
        OpenaiProvider["OpenaiProvider (aisuite/providers/openai_provider.py)"]
        OpenAIAudio["OpenAIAudio (aisuite/providers/openai_provider.py)"]
        Transcriptions["Transcriptions (aisuite/providers/openai_provider.py)"]
        Converter["OpenAICompliantMessageConverter (aisuite/providers/message_converter.py)"]
    end

    subgraph "External SDK & API"
        OpenAISDK["openai.OpenAI SDK"]
        OpenAIAPI["OpenAI API Endpoints"]
    end

    UserPrompt --> Client
    Client --> Chat
    Client --> Audio
    Chat --> OpenaiProvider
    Audio --> OpenAIAudio
    OpenaiProvider --> Converter
    OpenaiProvider --> OpenAISDK
    OpenAIAudio --> Transcriptions
    Transcriptions --> OpenAISDK
    OpenAISDK --> OpenAIAPI
```

Sources: [aisuite/client.py:23-102](), [aisuite/providers/openai_provider.py:14-38]()

## Implementation Details

### Class Structure

The `OpenaiProvider` class inherits from the base `Provider` and initializes the official `openai.OpenAI` client.

```mermaid
classDiagram
    class Provider {
        <<abstract>>
        +chat_completions_create(model, messages)
    }
    class Audio {
        +transcriptions
    }
    class OpenaiProvider {
        +client: openai.OpenAI
        +transformer: OpenAICompliantMessageConverter
        +audio: OpenAIAudio
        +chat_completions_create(model, messages, **kwargs)
    }
    class OpenAIAudio {
        +transcriptions: Transcriptions
    }
    Provider <|-- OpenaiProvider
    Audio <|-- OpenAIAudio
    OpenaiProvider *-- OpenAIAudio
```

1.  **Chat Completions**: The `chat_completions_create` method uses `OpenAICompliantMessageConverter` to ensure messages are in the format expected by the SDK [aisuite/providers/openai_provider.py:39-51]().
2.  **Audio Integration**: The provider instantiates `OpenAIAudio` during its own initialization, which provides access to Whisper models [aisuite/providers/openai_provider.py:37-38]().

Sources: [aisuite/provider.py:23-32](), [aisuite/providers/openai_provider.py:14-40]()

## Setup and Configuration

### API Key Setup
The provider requires an `api_key`. It checks the following locations in order:
1.  The `provider_configs` dictionary passed to `ai.Client()` [aisuite/providers/openai_provider.py:15-21]().
2.  The `OPENAI_API_KEY` environment variable [aisuite/providers/openai_provider.py:21-22]().

### Installation
The `openai` library must be installed as a dependency:
```bash
pip install openai
```
Sources: [guides/openai.md:11-21](), [aisuite/providers/openai_provider.py:21-25]()

## Chat Completions (LLM)

The provider supports all GPT models (e.g., `gpt-4o`, `gpt-4-turbo`, `gpt-3.5-turbo`).

### Usage
```python
import aisuite as ai
client = ai.Client()

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "Hello!"}],
    temperature=0.7
)
```

### Supported Parameters
All keyword arguments (`**kwargs`) passed to `create()` are forwarded directly to the OpenAI SDK [aisuite/providers/openai_provider.py:47-48](). Common parameters include:
*   `temperature`, `top_p`, `n`, `stream`, `stop`, `max_tokens`, `presence_penalty`, `frequency_penalty`.
*   `tools` and `tool_choice` for function calling.

Sources: [aisuite/providers/openai_provider.py:39-49](), [guides/openai.md:23-42]()

## Audio Transcription (ASR)

The OpenAI provider implements the `aisuite` Audio API for the Whisper models (`whisper-1`).

### Batch Transcription
Synchronous transcription is handled by `OpenAIAudio.Transcriptions.create`. It supports both file paths (strings) and binary file-like objects [aisuite/providers/openai_provider.py:96-104]().

### Streaming Transcription
The provider supports streaming output via `create_stream_output`, which returns an `AsyncGenerator` of `StreamingTranscriptionChunk` objects [aisuite/providers/openai_provider.py:111-116]().

### Transcription Options
Special handling is provided for `timestamp_granularities`. If this parameter is present, the provider automatically sets the `response_format` to `verbose_json` as required by the OpenAI API [aisuite/providers/openai_provider.py:91-93]().

| Feature | Support | Note |
| :--- | :--- | :--- |
| Model | `whisper-1` | Primary ASR model |
| Timestamps | Word & Segment | Requires `verbose_json` |
| Formats | `json`, `text`, `srt`, `vtt`, `verbose_json` | Configurable via `response_format` |

Sources: [aisuite/providers/openai_provider.py:62-109](), [aisuite/framework/message.py:140-195]()

## Error Handling

The provider maps external SDK exceptions to internal `aisuite` exceptions:
*   **LLM Errors**: Caught during chat completion and raised as `aisuite.provider.LLMError` [aisuite/providers/openai_provider.py:51]().
*   **ASR Errors**: Caught during transcription and raised as `aisuite.provider.ASRError` [aisuite/providers/openai_provider.py:109]().

Sources: [aisuite/providers/openai_provider.py:4-11](), [aisuite/provider.py:9-21]()

---

# Page: Anthropic

# Anthropic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/providers/anthropic_provider.py](aisuite/providers/anthropic_provider.py)
- [aisuite/providers/groq_provider.py](aisuite/providers/groq_provider.py)
- [aisuite/providers/sambanova_provider.py](aisuite/providers/sambanova_provider.py)
- [examples/agents/stock_market_dashboard.html](examples/agents/stock_market_dashboard.html)
- [examples/agents/stock_market_tracker.ipynb](examples/agents/stock_market_tracker.ipynb)
- [guides/sambanova.md](guides/sambanova.md)
- [tests/providers/test_anthropic_converter.py](tests/providers/test_anthropic_converter.py)
- [tests/providers/test_mistral_provider.py](tests/providers/test_mistral_provider.py)
- [tests/providers/test_sambanova_provider.py](tests/providers/test_sambanova_provider.py)

</details>



The Anthropic Provider enables `aisuite` to interface with Anthropic's Claude models through the standard `Provider` abstraction. This provider implements message format conversion between `aisuite`'s OpenAI-compatible format and Anthropic's API requirements, including native support for tool calling and usage tracking.

**Provider Identifier**: `anthropic`  
**Model String Format**: `anthropic:claude-3-5-sonnet-20241022`

Sources: [aisuite/providers/anthropic_provider.py:1-7](), [examples/agents/stock_market_tracker.ipynb:71-75]()

## Architecture

The Anthropic Provider implementation is contained within `aisuite/providers/anthropic_provider.py` and relies on the official `anthropic` Python SDK.

### Class Structure

```mermaid
classDiagram
    class Provider {
        <<abstract>>
        +chat_completions_create(model, messages, **kwargs)
    }

    class AnthropicProvider {
        -client: anthropic.Anthropic
        -transformer: AnthropicMessageConverter
        +__init__(**config)
        +chat_completions_create(model, messages, **kwargs)
    }

    class AnthropicMessageConverter {
        +ROLE_USER: str
        +ROLE_ASSISTANT: str
        +ROLE_TOOL: str
        +ROLE_SYSTEM: str
        +convert_request(messages)
        +convert_response(response)
        +convert_tool_spec(openai_tools)
        -_convert_single_message(msg)
        -_create_tool_result_message(tool_call_id, content)
        -_create_assistant_tool_message(content, tool_calls)
        -_extract_system_message(messages)
    }

    Provider <|-- AnthropicProvider
    AnthropicProvider *-- AnthropicMessageConverter : uses
```

Sources: [aisuite/providers/anthropic_provider.py:21-204](), [aisuite/provider.py:1-15]()

## Message Format Conversion

The `AnthropicMessageConverter` handles the translation between the OpenAI-style message list used by `aisuite` and the specific format required by Anthropic's Messages API.

### Role Mapping and Constants
The converter defines standard roles to ensure consistency during transformation:
*   `ROLE_USER`: "user" [aisuite/providers/anthropic_provider.py:23]()
*   `ROLE_ASSISTANT`: "assistant" [aisuite/providers/anthropic_provider.py:24]()
*   `ROLE_TOOL`: "tool" [aisuite/providers/anthropic_provider.py:25]()
*   `ROLE_SYSTEM`: "system" [aisuite/providers/anthropic_provider.py:26]()

### Request Transformation
Anthropic requires system prompts to be passed as a top-level parameter rather than a message in the array. 

1.  **System Message Extraction**: `_extract_system_message` pops the first message if its role is "system" [aisuite/providers/anthropic_provider.py:115-124]().
2.  **Tool Result Conversion**: Messages with `role: "tool"` are converted into a `user` role message containing a `tool_result` content block [aisuite/providers/anthropic_provider.py:73-84]().
3.  **Assistant Tool Call Conversion**: Assistant messages with tool calls are transformed into content blocks of type `tool_use` [aisuite/providers/anthropic_provider.py:86-113]().

### Response Normalization
The provider maps Anthropic's response fields back to the `ChatCompletionResponse` framework:
*   **Finish Reasons**: `end_turn` maps to `stop`, `max_tokens` to `length`, and `tool_use` to `tool_calls` [aisuite/providers/anthropic_provider.py:29-33]().
*   **Usage**: Maps `output_tokens` to `completion_tokens` and `input_tokens` to `prompt_tokens`. It also captures `cache_read_input_tokens` in `prompt_tokens_details` [aisuite/providers/anthropic_provider.py:130-139]().

Sources: [aisuite/providers/anthropic_provider.py:21-162](), [tests/providers/test_anthropic_converter.py:16-61]()

## Tool Calling Support

Anthropic models support sophisticated tool use. The provider translates OpenAI-format tool definitions into Anthropic's `input_schema` format.

### Tool Specification Mapping
When tools are provided in the `chat_completions_create` call, they are converted via `convert_tool_spec`:

| OpenAI Field | Anthropic Field |
| :--- | :--- |
| `function.name` | `name` |
| `function.description` | `description` |
| `function.parameters` | `input_schema` |

Sources: [tests/providers/test_anthropic_converter.py:126-160](), [aisuite/providers/anthropic_provider.py:189-204]()

### Tool Call Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Provider as "AnthropicProvider"
    participant Converter as "AnthropicMessageConverter"
    participant Anthropic as "Anthropic API"

    App->>Provider: chat_completions_create(messages, tools)
    Provider->>Converter: convert_tool_spec(tools)
    Provider->>Converter: convert_request(messages)
    Provider->>Anthropic: messages.create(system, messages, tools)
    Anthropic-->>Provider: response (type: tool_use)
    Provider->>Converter: convert_response(response)
    Converter-->>App: ChatCompletionResponse (finish_reason: tool_calls)
```

Sources: [aisuite/providers/anthropic_provider.py:164-187](), [tests/providers/test_anthropic_converter.py:85-125]()

## Implementation Details

### Initialization
The `AnthropicProvider` constructor expects an `api_key`. If not provided in the `config` dictionary, it attempts to retrieve it from the `ANTHROPIC_API_KEY` environment variable [aisuite/providers/anthropic_provider.py:206-213]().

### Default Parameters
The provider sets a `DEFAULT_MAX_TOKENS` of `4096` to ensure requests satisfy Anthropic's requirement for a `max_tokens` value [aisuite/providers/anthropic_provider.py:18]().

### Usage Example

```python
import aisuite as ai
client = ai.Client()

# The model string uses the 'anthropic:' prefix
response = client.chat.completions.create(
    model="anthropic:claude-3-5-sonnet-20241022",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is the capital of France?"}
    ],
    temperature=0.5
)

print(response.choices[0].message.content)
```

Sources: [aisuite/providers/anthropic_provider.py:205-220](), [examples/agents/stock_market_tracker.ipynb:187-191]()

## Technical Summary Table

| Feature | Implementation Note |
| :--- | :--- |
| **SDK** | `anthropic` |
| **System Messages** | Extracted and passed as `system` parameter to `messages.create` |
| **Tool Calling** | Supported; uses `tool_use` and `tool_result` content blocks |
| **Token Tracking** | Full support for input, output, and cached tokens |
| **Default Max Tokens** | 4096 |

Sources: [aisuite/providers/anthropic_provider.py:18, 115, 130, 214]()

---

# Page: AWS Bedrock

# AWS Bedrock

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/framework/__init__.py](aisuite/framework/__init__.py)
- [aisuite/providers/aws_provider.py](aisuite/providers/aws_provider.py)
- [aisuite/providers/azure_provider.py](aisuite/providers/azure_provider.py)
- [aisuite/providers/cerebras_provider.py](aisuite/providers/cerebras_provider.py)
- [aisuite/providers/deepseek_provider.py](aisuite/providers/deepseek_provider.py)
- [aisuite/providers/message_converter.py](aisuite/providers/message_converter.py)
- [aisuite/providers/mistral_provider.py](aisuite/providers/mistral_provider.py)
- [aisuite/utils/utils.py](aisuite/utils/utils.py)
- [guides/anthropic.md](guides/anthropic.md)
- [guides/aws.md](guides/aws.md)
- [guides/azure.md](guides/azure.md)
- [guides/google.md](guides/google.md)
- [guides/huggingface.md](guides/huggingface.md)
- [guides/openai.md](guides/openai.md)

</details>



This document covers the AWS Bedrock provider implementation in aisuite, including configuration, message conversion, and tool calling support. The AWS Bedrock provider enables access to foundation models hosted on Amazon Bedrock, including Claude, Llama, Mistral, and other models available through the AWS Bedrock service.

---

## Overview

The AWS Bedrock provider (`AwsProvider`) integrates with Amazon Bedrock's runtime API using the `boto3` SDK [aisuite/providers/aws_provider.py:7-10](). Unlike most other providers in aisuite that use `OpenAICompliantMessageConverter` [aisuite/providers/message_converter.py:11-14](), AWS Bedrock requires a custom `BedrockMessageConverter` [aisuite/providers/aws_provider.py:35-37]() due to its unique message format and API structure.

The provider uses the Bedrock Converse API, which provides a unified interface across different models available on Bedrock.

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `AwsProvider` | Main provider class implementing the `Provider` interface [aisuite/providers/aws_provider.py:211-212]() |
| `BedrockConfig` | Configuration management for region and client initialization [aisuite/providers/aws_provider.py:16-17]() |
| `BedrockMessageConverter` | Converts between OpenAI and Bedrock message formats [aisuite/providers/aws_provider.py:35-36]() |
| `boto3` client | AWS SDK client for `bedrock-runtime` service [aisuite/providers/aws_provider.py:27-29]() |

Sources: [aisuite/providers/aws_provider.py:1-292](), [guides/aws.md:1-43]()

---

## Configuration

### Required Credentials

AWS Bedrock requires environment variables for authentication and region selection [guides/aws.md:21-27]():

```shell
export AWS_ACCESS_KEY="your-access-key"
export AWS_SECRET_KEY="your-secret-key"
export AWS_REGION="region-name" 
```

### Configuration Flow

```mermaid
graph TB
    EnvVars["Environment Variables<br/>AWS_ACCESS_KEY<br/>AWS_SECRET_KEY<br/>AWS_REGION"]
    BedrockConfig["BedrockConfig<br/>__init__(**config)"]
    DefaultRegion["Default Region<br/>os.getenv('AWS_REGION', 'us-west-2')"]
    CreateClient["create_client()<br/>boto3.client('bedrock-runtime')"]
    AwsProvider["AwsProvider<br/>self.client"]
    
    EnvVars --> BedrockConfig
    BedrockConfig --> DefaultRegion
    BedrockConfig --> CreateClient
    CreateClient --> AwsProvider
    
    Note1["Line 23-25:<br/>self.region_name = config.get()<br/>or os.getenv('AWS_REGION')<br/>or 'us-west-2'"]
    Note2["Line 28-29:<br/>boto3.client('bedrock-runtime',<br/>region_name=self.region_name)"]
    
    BedrockConfig -.-> Note1
    CreateClient -.-> Note2
```

**Configuration Details:**

- **Region Name**: Retrieved from `config.get("region_name")` or environment variable `AWS_REGION`, defaulting to `"us-west-2"` [aisuite/providers/aws_provider.py:23-25]().
- **Client Creation**: Creates a `boto3` client for the `"bedrock-runtime"` service [aisuite/providers/aws_provider.py:29]().
- **Provider Initialization**: `AwsProvider` stores both the config and the initialized client [aisuite/providers/aws_provider.py:214-218]().

Sources: [aisuite/providers/aws_provider.py:16-30](), [guides/aws.md:21-29]()

---

## Provider Architecture

```mermaid
graph TB
    Client["aisuite.Client"]
    ProviderFactory["ProviderFactory"]
    AwsProvider["aisuite.providers.aws_provider.AwsProvider"]
    BedrockConfig["aisuite.providers.aws_provider.BedrockConfig"]
    BedrockMessageConverter["aisuite.providers.aws_provider.BedrockMessageConverter"]
    Boto3Client["boto3.client<br/>bedrock-runtime"]
    BedrockAPI["AWS Bedrock<br/>Converse API"]
    
    Client -->|"aws:model-id"| ProviderFactory
    ProviderFactory -->|"instantiate"| AwsProvider
    AwsProvider -->|"creates"| BedrockConfig
    AwsProvider -->|"instantiates"| BedrockMessageConverter
    BedrockConfig -->|"create_client()"| Boto3Client
    AwsProvider -->|"self.client"| Boto3Client
    AwsProvider -->|"self.transformer"| BedrockMessageConverter
    Boto3Client -->|"converse()"| BedrockAPI
    
    Note1["Line 214-218:<br/>__init__(**config)<br/>self.config = BedrockConfig()<br/>self.client = self.config.create_client()<br/>self.transformer = BedrockMessageConverter()"]
    
    AwsProvider -.-> Note1
```

Sources: [aisuite/providers/aws_provider.py:211-218](), [guides/aws.md:45-51]()

---

## Message Conversion

AWS Bedrock uses a message format that differs from OpenAI's flat format. The `BedrockMessageConverter` handles bidirectional conversion [aisuite/providers/aws_provider.py:35-36]().

### Request Conversion

**OpenAI Format:**
```json
{
  "role": "user",
  "content": "Hello, world!"
}
```

**Bedrock Format:**
```json
{
  "role": "user",
  "content": [{"text": "Hello, world!"}]
}
```

### Conversion Flow

```mermaid
graph TB
    OpenAIMessages["OpenAI Messages<br/>[{'role': 'system', 'content': '...'}, {...}]"]
    ConvertRequest["convert_request(messages)<br/>Line 39-77"]
    
    subgraph "Message Processing"
        ExtractSystem["Extract System Message<br/>if messages[0]['role'] == 'system'"]
        SystemFormat["Format as<br/>[{'text': content}]"]
        LoopMessages["Loop Remaining Messages"]
        CheckRole{"message['role']"}
        
        ConvertTool["convert_tool_result()<br/>Line 113-133"]
        ConvertAssistant["convert_assistant()<br/>Line 136-164"]
        FormatUser["Format User Message<br/>{'role': 'user',<br/>'content': [{'text': ...}]}"]
    end
    
    BedrockMessages["Bedrock Messages<br/>(system_message, formatted_messages)"]
    
    OpenAIMessages --> ConvertRequest
    ConvertRequest --> ExtractSystem
    ExtractSystem --> SystemFormat
    ExtractSystem --> LoopMessages
    LoopMessages --> CheckRole
    CheckRole -->|"tool"| ConvertTool
    CheckRole -->|"assistant"| ConvertAssistant
    CheckRole -->|"user"| FormatUser
    ConvertTool --> BedrockMessages
    ConvertAssistant --> BedrockMessages
    FormatUser --> BedrockMessages
```

### Key Conversion Details

**System Messages:**
- Extracted from the message array and formatted separately [aisuite/providers/aws_provider.py:51-53]().
- Bedrock expects system messages as a separate parameter in the `converse` call [aisuite/providers/aws_provider.py:284]().

**User Messages:**
- Content wrapped in an array with a `"text"` key [aisuite/providers/aws_provider.py:73]().

**Assistant Messages:**
- May contain both text content and tool calls [aisuite/providers/aws_provider.py:141-162]().
- Tool calls are converted to `toolUse` objects [aisuite/providers/aws_provider.py:156-161]().

**Tool Results:**
- Converted from OpenAI's `tool` role to Bedrock's `user` role with `toolResult` [aisuite/providers/aws_provider.py:129-132]().

Sources: [aisuite/providers/aws_provider.py:35-164]()

---

## Tool Calling Support

AWS Bedrock supports tool calling via a `toolConfig` structure [aisuite/providers/aws_provider.py:224-241]().

### Tool Specification Conversion

```mermaid
graph TB
    OpenAITools["OpenAI Tool Format<br/>{'type': 'function',<br/>'function': {<br/>'name': '...',<br/>'description': '...',<br/>'parameters': {...}}}"]
    
    ConvertToolSpec["_convert_tool_spec(kwargs)<br/>Line 224-241"]
    
    BedrockTools["Bedrock Tool Config<br/>{'tools': [<br/>{'toolSpec': {<br/>'name': '...',<br/>'description': '...',<br/>'inputSchema': {'json': {...}}}}]}"]
    
    PrepareRequest["_prepare_request_config(kwargs)<br/>Line 243-269"]
    
    RequestConfig["Request Config<br/>{'inferenceConfig': {...},<br/>'toolConfig': {...},<br/>'additionalModelRequestFields': {...}}"]
    
    OpenAITools --> ConvertToolSpec
    ConvertToolSpec --> BedrockTools
    BedrockTools --> PrepareRequest
    PrepareRequest --> RequestConfig
```

**Tool Call Mapping:**

| OpenAI Field | Bedrock Field | Notes |
|--------------|---------------|-------|
| `function.name` | `toolSpec.name` | [aisuite/providers/aws_provider.py:233]() |
| `function.description` | `toolSpec.description` | Defaults to `" "` if missing [aisuite/providers/aws_provider.py:234]() |
| `function.parameters` | `toolSpec.inputSchema.json` | JSON schema wrapped [aisuite/providers/aws_provider.py:235]() |

Sources: [aisuite/providers/aws_provider.py:79-164](), [aisuite/providers/aws_provider.py:224-241]()

---

## Response Conversion

### Response Normalization Flow

```mermaid
graph TB
    BedrockResponse["Bedrock Response<br/>{<br/>'stopReason': '...',<br/>'output': {...},<br/>'usage': {...}}"]
    
    ConvertResponse["convert_response(response)<br/>Line 167-199"]
    
    CheckToolUse{"stopReason ==<br/>'tool_use'"}
    
    ConvertToolCall["convert_response_tool_call()<br/>Line 80-110<br/>Extract toolUse content"]
    
    ExtractText["Extract Text Content<br/>response['output']['message']<br/>['content'][0]['text']"]
    
    MapStopReason["Map stopReason<br/>to finish_reason"]
    
    ParseUsage["Parse Usage Data<br/>get_completion_usage()<br/>Line 202-208"]
    
    ChatCompletionResponse["ChatCompletionResponse<br/>OpenAI-compatible format"]
    
    BedrockResponse --> ConvertResponse
    ConvertResponse --> CheckToolUse
    CheckToolUse -->|"Yes"| ConvertToolCall
    CheckToolUse -->|"No"| ExtractText
    ConvertToolCall --> ChatCompletionResponse
    ExtractText --> MapStopReason
    MapStopReason --> ParseUsage
    ParseUsage --> ChatCompletionResponse
```

### Finish Reason Mapping

| Bedrock `stopReason` | OpenAI `finish_reason` |
|----------------------|------------------------|
| `"complete"` | `"stop"` [aisuite/providers/aws_provider.py:187]() |
| `"max_tokens"` | `"length"` [aisuite/providers/aws_provider.py:189]() |
| `"tool_use"` | `"tool_calls"` [aisuite/providers/aws_provider.py:176]() |

Sources: [aisuite/providers/aws_provider.py:167-208]()

---

## Usage Examples

### Basic Chat Completion

```python
import aisuite as ai
client = ai.Client()

provider = "aws"
model_id = "meta.llama3-1-405b-instruct-v1:0" 

messages = [
    {"role": "system", "content": "Respond in Pirate English."},
    {"role": "user", "content": "Tell me a joke."},
]

response = client.chat.completions.create(
    model=f"{provider}:{model_id}",
    messages=messages,
)

print(response.choices[0].message.content)
```

Sources: [guides/aws.md:45-64]()

---

## Error Handling

The provider wraps AWS-specific exceptions into a unified `LLMError` [aisuite/providers/aws_provider.py:10]().

```python
try:
    response = self.client.converse(...)
except botocore.exceptions.ClientError as e:
    if e.response["Error"]["Code"] == "ValidationException":
        error_message = e.response["Error"]["Message"]
        raise LLMError(error_message) from e
    raise
```

Sources: [aisuite/providers/aws_provider.py:278-291]()

---

# Page: Google Vertex AI

# Google Vertex AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/framework/__init__.py](aisuite/framework/__init__.py)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/azure_provider.py](aisuite/providers/azure_provider.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [guides/anthropic.md](guides/anthropic.md)
- [guides/aws.md](guides/aws.md)
- [guides/azure.md](guides/azure.md)
- [guides/google.md](guides/google.md)
- [guides/huggingface.md](guides/huggingface.md)
- [guides/openai.md](guides/openai.md)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



This documentation covers the Google Provider component in `aisuite`, which enables interaction with Google's Vertex AI generative model services (including Gemini models) and Google Cloud Speech-to-Text for audio transcription. The Google Provider implements the common provider interface to allow seamless access to Google's AI services through the consistent `aisuite` client API.

## 1. Overview

The Google Provider connects `aisuite` with Google's Vertex AI platform. It handles authentication via service accounts, message formatting, and communication with Google's API while abstracting away the provider-specific implementation details for both LLM chat and ASR (Automatic Speech Recognition) tasks.

### Architecture and Data Flow

```mermaid
flowchart TD
    subgraph "aisuite Client Space"
        Client["aisuite.Client"]
    end
    
    subgraph "Google Provider Entity Space"
        GoogleProvider["aisuite.providers.google_provider.GoogleProvider"]
        MessageConverter["aisuite.providers.google_provider.GoogleMessageConverter"]
        GoogleAudio["aisuite.providers.google_provider.GoogleAudio"]
        GoogleTranscriptions["aisuite.providers.google_provider.GoogleAudio.Transcriptions"]
    end
    
    subgraph "External SDK / API"
        VertexAI["vertexai (SDK)"]
        SpeechAPI["google.cloud.speech (API)"]
    end
    
    Client -->|"chat_completions_create()"| GoogleProvider
    GoogleProvider -->|"convert_request()"| MessageConverter
    GoogleProvider -->|"GenerativeModel"| VertexAI
    
    Client -->|"audio.transcriptions.create()"| GoogleAudio
    GoogleAudio --> GoogleTranscriptions
    GoogleTranscriptions -->|"SpeechClient"| SpeechAPI
```

Sources: [aisuite/providers/google_provider.py:192-300](), [aisuite/providers/google_provider.py:302-320](), [aisuite/providers/google_provider.py:322-450]()

## 2. Setup and Configuration

### 2.1 Required Environment Variables

The Google Provider requires specific environment variables for authentication and project routing. These are checked during the `GoogleProvider` initialization [aisuite/providers/google_provider.py:195-213]().

| Environment Variable | Description |
|---|---|
| `GOOGLE_PROJECT_ID` | The ID of your Google Cloud Project. |
| `GOOGLE_REGION` | The region where Vertex AI is deployed (e.g., "us-central1"). |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to the service account JSON key file. |

Sources: [aisuite/providers/google_provider.py:195-208](), [guides/google.md:43-51]()

### 2.2 Service Account Setup

To access Vertex AI, you must create a service account in the Google Cloud Console, grant it necessary IAM roles (like `Vertex AI User`), and download a JSON key.
1. Visit the Service Accounts page [guides/google.md:33-33]().
2. Create a key of type JSON [guides/google.md:38-39]().
3. Set the path to this file in `GOOGLE_APPLICATION_CREDENTIALS` [guides/google.md:41-41]().

## 3. Chat Completions Implementation

### 3.1 Provider Class Structure

The `GoogleProvider` class inherits from `Provider` [aisuite/providers/google_provider.py:192-192]() and implements the chat completion interface.

```mermaid
classDiagram
    class Provider {
        <<abstract>>
        +chat_completions_create()
    }
    
    class GoogleProvider {
        -transformer: GoogleMessageConverter
        -audio: GoogleAudio
        +__init__(**config)
        +chat_completions_create(model, messages, **kwargs)
    }
    
    class GoogleMessageConverter {
        +convert_request(messages)
        +convert_response(response)
        +convert_user_role_message(message)
        +convert_assistant_role_message(message)
        +convert_tool_role_message(message)
    }
    
    Provider <|-- GoogleProvider
    GoogleProvider o-- GoogleMessageConverter
```

Sources: [aisuite/providers/google_provider.py:192-213](), [aisuite/providers/google_provider.py:36-114]()

### 3.2 Message Conversion logic

The `GoogleMessageConverter` translates between `aisuite`'s OpenAI-compatible format and Vertex AI's `Content` and `Part` objects.

*   **Role Mapping**: 
    *   `user` and `system` roles are mapped to Vertex AI `user` role [aisuite/providers/google_provider.py:109-112]().
    *   `assistant` is mapped to `model` [aisuite/providers/google_provider.py:105-108]().
    *   `tool` is mapped to `function` [aisuite/providers/google_provider.py:99-104]().
*   **System Messages**: Since Vertex AI (Gemini) traditionally handles system instructions differently, `aisuite` converts them to user-role parts in the request [aisuite/providers/google_provider.py:40-41]().

Sources: [aisuite/providers/google_provider.py:36-114](), [tests/providers/test_google_provider.py:164-187]()

## 4. Audio Transcription (ASR)

Google Provider supports synchronous audio transcription using the Google Cloud Speech-to-Text API.

### 4.1 Implementation Classes

The ASR functionality is encapsulated in `GoogleAudio` and its inner class `Transcriptions`.

*   **`GoogleAudio`**: Container for audio features, initialized within `GoogleProvider` [aisuite/providers/google_provider.py:302-306]().
*   **`Transcriptions.create()`**: The primary method for batch transcription. It handles file preparation, configures `RecognitionConfig`, and calls the `SpeechClient` [aisuite/providers/google_provider.py:322-378]().

### 4.2 Transcription Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant GT as GoogleAudio.Transcriptions
    participant SC as google.cloud.speech.SpeechClient
    
    C->>GT: create(model, file, **kwargs)
    GT->>GT: _prepare_audio_payload(file)
    GT->>SC: recognize(config, audio)
    SC-->>GT: SpeechRecognitionResults
    GT->>GT: _parse_google_speech_response()
    GT-->>C: TranscriptionResult
```

Sources: [aisuite/providers/google_provider.py:322-378](), [aisuite/providers/google_provider.py:380-428]()

## 5. Tool Calling Support

The Google Provider supports function calling by converting OpenAI-style tool definitions into Vertex AI `Tool` and `FunctionDeclaration` objects.

1.  **Request**: Tools provided in `kwargs` are processed and passed to the `GenerativeModel` initialization [aisuite/providers/google_provider.py:236-258]().
2.  **Response**: The `GoogleMessageConverter.convert_response` method checks for the presence of a `function_call` in the first part of the response candidates [aisuite/providers/google_provider.py:154-157]().
3.  **Normalization**: If a function call is detected, it is normalized into a `ChatCompletionResponse` with a `finish_reason` of `"tool_calls"` [aisuite/providers/google_provider.py:185-188]().

Sources: [aisuite/providers/google_provider.py:154-189](), [aisuite/providers/google_provider.py:236-270]()

## 6. Usage Example

### Chat Completion
```python
import aisuite as ai
client = ai.Client()

# Model format is provider:model_name
model = "google:gemini-1.5-pro"

response = client.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": "Explain quantum computing."}]
)
print(response.choices[0].message.content)
```
Sources: [guides/google.md:73-90]()

### Audio Transcription
```python
import aisuite as ai
client = ai.Client()

result = client.audio.transcriptions.create(
    model="google:default", # Maps to Google Speech-to-Text
    file="path/to/audio.wav"
)
print(result.text)
```
Sources: [aisuite/providers/google_provider.py:322-330](), [tests/providers/test_google_provider.py:28-48]()

## 7. Technical Notes

*   **Library Dependencies**: Requires `vertexai` for chat and `google-cloud-speech` for audio transcription [aisuite/providers/google_provider.py:7-15](), [aisuite/providers/google_provider.py:313-317]().
*   **Response Parsing**: The provider currently handles the first part of a response for function calls. If a model returns both text and a function call in separate parts, only the function call logic is triggered in the current implementation [aisuite/providers/google_provider.py:125-157]().
*   **Error Handling**: ASR errors are wrapped in `ASRError` [aisuite/providers/google_provider.py:378-378]().

Sources: [aisuite/providers/google_provider.py:1-26](), [aisuite/providers/google_provider.py:125-157]()

---

# Page: Deepgram

# Deepgram

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



## Purpose and Scope

This page documents the Deepgram provider for automatic speech recognition (ASR) in `aisuite`. Deepgram is a specialized ASR provider supported alongside OpenAI Whisper and Google Speech-to-Text. 

For general audio transcription concepts and the unified API interface, see **5. Audio Transcription**. For chat completion providers (LLMs), see the other sections under **9. Providers**.

---

## Overview

Deepgram offers real-time and batch transcription with advanced features like speaker diarization, punctuation, and topic detection. The `aisuite` Deepgram provider wraps the Deepgram SDK v5.0+ and provides both batch and streaming transcription capabilities.

**Key Capabilities:**
- Batch audio transcription with rich metadata.
- Streaming transcription with interim results via WebSockets.
- Automatic audio preprocessing (resampling to 16kHz, mono conversion).
- Advanced features: punctuation, diarization, sentiment analysis, topic detection.

**Supported Models:**
- `nova-2` - Latest Deepgram model with improved accuracy.
- `nova` - Previous generation model.

**Sources:** [aisuite/providers/deepgram_provider.py:20-46](), [aisuite/framework/parameter_mapper.py:26-48]()

---

## Provider Architecture

The Deepgram provider follows the standard `aisuite` provider pattern but implements the `Audio` interface rather than `chat_completions`.

### Code Entity Space to System Space Mapping

The following diagram maps internal class structures to their functional roles in the transcription lifecycle.

```mermaid
graph TB
    subgraph "aisuite Client Space"
        Client["Client.audio.transcriptions"]
    end

    subgraph "Deepgram Provider Space"
        DeepgramProvider["DeepgramProvider (provider.py)"]
        DeepgramAudio["DeepgramAudio (provider.py)"]
        Transcriptions["Transcriptions (provider.py)"]
    end

    subgraph "Deepgram SDK Space"
        DeepgramClient["DeepgramClient (SDK v5+)"]
        ListenMedia["listen.v1.media.transcribe_file"]
        ListenLive["listen.v1.websocket"]
    end

    Client --> DeepgramProvider
    DeepgramProvider --> DeepgramAudio
    DeepgramAudio --> Transcriptions
    
    Transcriptions -- "Batch Request" --> ListenMedia
    Transcriptions -- "Streaming Request" --> ListenLive
    
    ListenMedia --> Parse["_parse_deepgram_response"]
    Parse --> Result["TranscriptionResult (message.py)"]
```

**Sources:** [aisuite/providers/deepgram_provider.py:20-61](), [aisuite/provider.py:9-10]()

---

## Setup and Configuration

### API Key Configuration

The provider checks for the API key in the following order:
1. The `api_key` parameter in the `config` dictionary passed to the `Client`.
2. The `DEEPGRAM_API_KEY` environment variable.

**Sources:** [aisuite/providers/deepgram_provider.py:28-32]()

### Initialization

The `DeepgramProvider` initializes the `DeepgramClient` from the official SDK and sets up a `DeepgramAudio` container.

```python
# aisuite/providers/deepgram_provider.py:38-45
self.client = DeepgramClient(api_key=self.api_key)
self.audio = DeepgramAudio(self.client)
```

**Sources:** [aisuite/providers/deepgram_provider.py:38-45]()

---

## Parameter Mapping

`aisuite` uses a `ParameterMapper` to translate unified `TranscriptionOptions` into Deepgram-specific API keys.

| Unified Option | Deepgram API Parameter |
|----------------|-----------------------|
| `enable_automatic_punctuation` | `punctuate` |
| `enable_smart_formatting` | `smart_format` |
| `enable_speaker_diarization` | `diarize` |
| `include_word_timestamps` | `utterances` |
| `include_segment_timestamps` | `paragraphs` |
| `context_phrases` | `keywords` |
| `enable_sentiment_analysis` | `sentiment` |
| `stream` | `interim_results` |

**Sources:** [aisuite/framework/parameter_mapper.py:26-48](), [aisuite/providers/deepgram_provider.py:82-85]()

---

## Batch Transcription

The `create` method handles file-based transcription. It prepares the audio payload and calls the Deepgram v5 `transcribe_file` method.

### Request Flow

```mermaid
sequenceDiagram
    participant U as User
    participant T as Transcriptions.create
    participant P as _prepare_audio_payload
    participant SDK as Deepgram SDK
    participant M as _parse_deepgram_response

    U->>T: create(model, file, **kwargs)
    T->>P: _prepare_audio_payload(file)
    P-->>T: bytes
    T->>SDK: listen.v1.media.transcribe_file(request=bytes, **kwargs)
    SDK-->>T: Pydantic Response
    T->>M: _parse_deepgram_response(response_dict)
    M-->>U: TranscriptionResult
```

**Sources:** [aisuite/providers/deepgram_provider.py:68-109]()

---

## Streaming Transcription

Deepgram supports real-time transcription via `create_stream_output`. This implementation handles audio chunking and uses a thread-safe queue to manage WebSocket events.

### Audio Preprocessing

Before streaming, audio is normalized to ensure compatibility with Deepgram's real-time engine:
1. **Format:** Converted to Linear16 (PCM16).
2. **Sample Rate:** Resampled to 16,000 Hz using `scipy.signal.resample` if necessary.
3. **Channels:** Stereo audio is converted to mono by averaging channels.

**Sources:** [aisuite/providers/deepgram_provider.py:261-317]()

### Streaming Execution Loop

```mermaid
graph TD
    Start["create_stream_output()"] --> Load["_load_and_prepare_audio()"]
    Load --> Connect["client.listen.v1.websocket.connect()"]
    
    subgraph "Thread 1: Audio Feeding"
        Connect --> Chunk["_send_audio_chunk()"]
        Chunk --> Delay["time.sleep(chunk_duration)"]
    end

    subgraph "Thread 2: Event Handling"
        OnMsg["on_message()"] --> Queue["transcript_queue.put()"]
    end

    Queue --> Yield["Async Generator Yields StreamingTranscriptionChunk"]
```

**Sources:** [aisuite/providers/deepgram_provider.py:111-242](), [aisuite/providers/deepgram_provider.py:319-334]()

---

## Response Parsing

The `_parse_deepgram_response` function maps the complex Deepgram JSON structure into the unified `TranscriptionResult`.

| Deepgram Result Path | TranscriptionResult Field |
|----------------------|---------------------------|
| `results.channels[0].alternatives[0].transcript` | `text` |
| `results.channels[0].alternatives[0].confidence` | `confidence` |
| `results.channels[0].alternatives[0].words` | `words` (List of `Word`) |
| `results.paragraphs.paragraphs[].sentences` | `segments` (List of `Segment`) |
| `results.summary` | `summary` |

**Sources:** [aisuite/providers/deepgram_provider.py:336-423]()

---

## Error Handling

The provider wraps all underlying SDK or network errors into an `ASRError`. 

- **Missing Dependencies:** If `soundfile` or `scipy` (required for resampling) are missing, a descriptive `ASRError` is raised with installation instructions.
- **API Errors:** Exceptions from the `DeepgramClient` are caught and re-raised as `ASRError` with the prefix "Deepgram transcription error".

**Sources:** [aisuite/providers/deepgram_provider.py:108-109](), [aisuite/providers/deepgram_provider.py:274-310]()

---

# Page: Azure OpenAI

# Azure OpenAI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/framework/__init__.py](aisuite/framework/__init__.py)
- [aisuite/framework/choice.py](aisuite/framework/choice.py)
- [aisuite/framework/provider_interface.py](aisuite/framework/provider_interface.py)
- [aisuite/providers/azure_provider.py](aisuite/providers/azure_provider.py)
- [examples/DeepseekPost.ipynb](examples/DeepseekPost.ipynb)
- [examples/aisuite_tool_abstraction.ipynb](examples/aisuite_tool_abstraction.ipynb)
- [guides/anthropic.md](guides/anthropic.md)
- [guides/aws.md](guides/aws.md)
- [guides/azure.md](guides/azure.md)
- [guides/google.md](guides/google.md)
- [guides/huggingface.md](guides/huggingface.md)
- [guides/openai.md](guides/openai.md)
- [tests/providers/test_azure_provider.py](tests/providers/test_azure_provider.py)
- [tests/utils/test_tool_manager.py](tests/utils/test_tool_manager.py)

</details>



## Purpose and Scope

This document describes the Azure OpenAI provider integration in `aisuite`. It covers the configuration of deployment-based endpoints, API versioning, and the internal message conversion logic used to interface with the Azure AI Model Inference API.

For information about the standard OpenAI provider (for models hosted directly by OpenAI), see [OpenAI](#9.2). For general provider architecture concepts, see [Provider System](#3.2).

---

## Overview

The Azure OpenAI provider in `aisuite` is designed to interact with models deployed via the **Azure AI Foundry** (formerly Azure AI Studio) or **Azure OpenAI Service**. It utilizes the Azure AI Model Inference API, which provides a uniform interface for a diverse set of models including GPT-4, Llama 3, Mistral, and Phi-3 families [aisuite/providers/azure_provider.py:9-37]().

### Key Characteristics

| Characteristic | Details |
|----------------|---------|
| **Provider Identifier** | `azure` |
| **Model Format** | `azure:<deployment_name>` |
| **Configuration** | Environment variables or `ai.Client(config=...)` |
| **Underlying API** | Azure AI Model Inference API (REST-based) |
| **Key Class** | `AzureProvider` [aisuite/providers/azure_provider.py:81]() |

---

## Configuration

The Azure provider requires specific endpoint details obtained from the Azure portal. Unlike standard providers that only require an API key, Azure requires a `base_url` specific to your model deployment [aisuite/providers/azure_provider.py:88-91]().

### Environment Variables

| Variable | Description |
|----------|-------------|
| `AZURE_API_KEY` | Your Azure API key found in "Keys and Endpoint" [guides/azure.md:19](). |
| `AZURE_BASE_URL` | The Target URI from the Endpoint panel (e.g., `https://<name>.<region>.models.ai.azure.com/v1`) [guides/azure.md:20](). |
| `AZURE_API_VERSION` | Optional. Adds `api-version` query parameter to the request [aisuite/providers/azure_provider.py:97-98](). |

### Setup Example

```python
import aisuite as ai
import os

client = ai.Client()

# Configuration can be passed during initialization or via environment variables
# The base_url MUST point to your specific deployment endpoint
client = ai.Client(
    base_url=os.environ["AZURE_BASE_URL"],
    api_key=os.environ["AZURE_API_KEY"],
    api_version="2024-08-01-preview"
)
```
**Sources:** [guides/azure.md:27-45](), [aisuite/providers/azure_provider.py:82-85]()

---

## Architecture and Data Flow

The `AzureProvider` does not use the `openai` Python SDK. Instead, it performs direct HTTP requests using `urllib.request` to communicate with the Azure REST endpoints [aisuite/providers/azure_provider.py:1-127]().

### Entity Mapping: Natural Language to Code

The following diagram maps the Azure configuration concepts to the specific code entities in `aisuite/providers/azure_provider.py`.

```mermaid
graph TD
    subgraph "Azure Portal Concepts"
        A["Target URI / Endpoint"]
        B["API Key"]
        C["Deployment Name"]
        D["API Version"]
    end

    subgraph "Code Entities (AzureProvider)"
        direction LR
        E["self.base_url"]
        F["self.api_key"]
        G["model (parameter)"]
        H["self.api_version"]
    end

    A --- E
    B --- F
    C --- G
    D --- H

    E --> URL["url = f'{self.base_url}/chat/completions'"]
    F --> HEAD["headers = {'Authorization': self.api_key}"]
    G --> REQ["data = {'messages': ...}"]
    H --> QUERY["url + '?api-version=' + self.api_version"]
```
**Sources:** [aisuite/providers/azure_provider.py:82-100](), [aisuite/providers/azure_provider.py:123]()

### Request Lifecycle

When `client.chat.completions.create` is called with an `azure:` prefix:

1.  **Initialization**: `AzureProvider` is instantiated, loading config from environment variables or the `config` dict [aisuite/providers/azure_provider.py:82-92]().
2.  **Conversion**: `AzureMessageConverter.convert_request` transforms `aisuite.framework.Message` objects into raw JSON dictionaries [aisuite/providers/azure_provider.py:42-50]().
3.  **Execution**: `chat_completions_create` builds the URL and payload, including `tools` and `tool_choice` if provided [aisuite/providers/azure_provider.py:94-121]().
4.  **Network**: A POST request is sent via `urllib.request.urlopen` [aisuite/providers/azure_provider.py:126-127]().
5.  **Normalization**: `AzureMessageConverter.convert_response` parses the JSON and returns a standardized `ChatCompletionResponse` [aisuite/providers/azure_provider.py:52-78]().

---

## Message Conversion

Azure uses a specialized converter to ensure compatibility between `aisuite`'s internal message format and the Azure AI Model Inference API.

### AzureMessageConverter Logic

| Method | Role | Logic |
|--------|------|-------|
| `convert_request` | Prepares payload | Dumps `Message` objects to JSON or passes dicts through [aisuite/providers/azure_provider.py:42-50](). |
| `convert_response` | Normalizes output | Maps Azure's response `choices` to `ChatCompletionResponse` [aisuite/providers/azure_provider.py:53-56](). |

### Tool Call Handling
The converter explicitly handles `tool_calls` by mapping Azure's tool call structure to `ChatCompletionMessageToolCall` and `Function` objects [aisuite/providers/azure_provider.py:64-76]().

```mermaid
graph TD
    subgraph "Azure API Response JSON"
        JSON["choice['message']['tool_calls']"]
    end

    subgraph "aisuite Framework Entities"
        TC["ChatCompletionMessageToolCall"]
        FN["Function"]
        CR["ChatCompletionResponse"]
    end

    JSON -->|"Iteration"| TC
    TC -->|"Contains"| FN
    TC -->|"Stored in"| CR
```
**Sources:** [aisuite/providers/azure_provider.py:64-78](), [aisuite/framework/message.py:7]()

---

## Usage Example

The following example demonstrates a complete chat completion request using a Mistral model deployed on Azure.

```python
import aisuite as ai

client = ai.Client()

# The model name MUST match the deployment name in Azure
model = "azure:aisuite-Mistral-large-2407"

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is the capital of France?"},
]

response = client.chat.completions.create(
    model=model,
    messages=messages,
    temperature=0.7
)

print(response.choices[0].message.content)
```
**Sources:** [guides/azure.md:47-60](), [aisuite/providers/azure_provider.py:94]()

---

## Technical Notes

*   **Streaming**: The current implementation explicitly removes the `stream` parameter from `kwargs` before sending the request [aisuite/providers/azure_provider.py:101]().
*   **Error Handling**: The provider catches `urllib.error.HTTPError` and raises a `RuntimeError` containing the status code, headers, and decoded error body for debugging [aisuite/providers/azure_provider.py:132-136]().
*   **Base URL Requirement**: The `base_url` is mandatory. If missing, the provider raises a `ValueError` explaining that the URL usually follows the pattern `https://<model-deployment-name>.<region>.models.ai.azure.com` [aisuite/providers/azure_provider.py:88-91]().

**Sources:** [aisuite/providers/azure_provider.py:81-137]()

---

# Page: Other Providers

# Other Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [aisuite/providers/cohere_provider.py](aisuite/providers/cohere_provider.py)
- [aisuite/providers/fireworks_provider.py](aisuite/providers/fireworks_provider.py)
- [aisuite/providers/lmstudio_provider.py](aisuite/providers/lmstudio_provider.py)
- [aisuite/providers/ollama_provider.py](aisuite/providers/ollama_provider.py)
- [aisuite/providers/together_provider.py](aisuite/providers/together_provider.py)
- [aisuite/providers/watsonx_provider.py](aisuite/providers/watsonx_provider.py)
- [aisuite/providers/xai_provider.py](aisuite/providers/xai_provider.py)
- [guides/README.md](guides/README.md)
- [guides/cohere.md](guides/cohere.md)
- [guides/deepseek.md](guides/deepseek.md)
- [guides/lmstudio.md](guides/lmstudio.md)
- [guides/mistral.md](guides/mistral.md)
- [guides/ollama.md](guides/ollama.md)
- [guides/watsonx.md](guides/watsonx.md)
- [guides/xai.md](guides/xai.md)
- [tests/providers/test_cerebras_provider.py](tests/providers/test_cerebras_provider.py)
- [tests/providers/test_deepseek_provider.py](tests/providers/test_deepseek_provider.py)
- [tests/providers/test_groq_provider.py](tests/providers/test_groq_provider.py)
- [tests/providers/test_lmstudio_provider.py](tests/providers/test_lmstudio_provider.py)
- [tests/providers/test_ollama_provider.py](tests/providers/test_ollama_provider.py)
- [tests/providers/test_watsonx_provider.py](tests/providers/test_watsonx_provider.py)

</details>



## Purpose and Scope

This document covers additional Language Learning Model (LLM) providers supported by `aisuite` beyond the primary providers. These providers extend the library's capability to interface with a diverse range of LLM services—from local hosting solutions like Ollama and LM Studio to specialized cloud providers like Groq, Cerebras, and xAI—while maintaining a consistent API.

## Core Implementation Architecture

The "Other Providers" typically fall into two categories: those that wrap the `OpenaiProvider` because they offer an OpenAI-compatible `/v1` endpoint, and those that implement the `Provider` interface directly using their own SDKs.

### Code Entity Space to Natural Language Space

The following diagram maps the code entities (classes and methods) to the providers they represent.

**Provider Implementation Mapping**
```mermaid
graph TD
    subgraph "aisuite.providers"
        OP["OpenaiProvider"]
        P["Provider (Abstract)"]
        
        OL["OllamaProvider"]
        LM["LmstudioProvider"]
        DS["DeepseekProvider"]
        GR["GroqProvider"]
        
        CH["CohereProvider"]
        WX["WatsonxProvider"]
        XA["XaiProvider"]
        
        OL -- "inherits" --> OP
        LM -- "inherits" --> OP
        DS -- "inherits" --> OP
        GR -- "inherits" --> OP
        
        CH -- "implements" --> P
        WX -- "implements" --> P
        XA -- "implements" --> P
    end

    subgraph "Natural Language / Services"
        Ollama["Ollama (Local)"]
        LMS["LM Studio (Local)"]
        DeepSeek["DeepSeek Cloud"]
        Groq["Groq Cloud"]
        Cohere["Cohere API"]
        IBM["IBM WatsonX"]
        xAI["xAI (Grok)"]
    end

    OL -.-> Ollama
    LM -.-> LMS
    DS -.-> DeepSeek
    GR -.-> Groq
    CH -.-> Cohere
    WX -.-> IBM
    XA -.-> xAI
```
Sources: [aisuite/providers/ollama_provider.py:21-21](), [aisuite/providers/lmstudio_provider.py:6-6](), [aisuite/providers/cohere_provider.py:133-133](), [aisuite/providers/watsonx_provider.py:12-12]()

## Local Model Providers

### Ollama Provider
The `OllamaProvider` enables access to locally hosted models. It inherits from `OpenaiProvider` and targets the `/v1` compatibility layer of Ollama to ensure features like tool calling work out of the box.

- **Endpoint Resolution**: Uses `_parse_base_url` to resolve the host from `base_url`, `api_url`, or the `OLLAMA_API_URL` environment variable, defaulting to `http://localhost:11434/v1` [aisuite/providers/ollama_provider.py:6-18]().
- **Authentication**: Sets a default `api_key` to `"ollama"` because the OpenAI SDK requires a non-null key even if the local service ignores it [aisuite/providers/ollama_provider.py:37-39]().

### LM Studio Provider
Similar to Ollama, `LmstudioProvider` wraps `OpenaiProvider` to talk to LM Studio's local server.
- **Default Host**: `http://localhost:1234/v1` [aisuite/providers/lmstudio_provider.py:20-26]().
- **Config**: Honors `LMSTUDIO_API_URL` and defaults the API key to `"lmstudio"` [aisuite/providers/lmstudio_provider.py:23-28]().

Sources: [aisuite/providers/ollama_provider.py:1-43](), [aisuite/providers/lmstudio_provider.py:1-30](), [guides/ollama.md:1-48]()

## Cloud Provider Details

### Cohere Provider
Unlike the OpenAI-compatible wrappers, the `CohereProvider` uses the `cohere.ClientV2` and a dedicated message converter.

**Cohere Data Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant CP as CohereProvider
    participant MC as CohereMessageConverter
    participant API as Cohere API V2

    C->>CP: chat_completions_create(model, messages)
    CP->>MC: convert_request(messages)
    MC-->>CP: Cohere-formatted JSON
    CP->>API: client.chat(model, transformed_messages)
    API-->>CP: response_data
    CP->>MC: convert_response(response_data)
    MC-->>CP: ChatCompletionResponse
    CP-->>C: normalized_response
```
- **Message Conversion**: `CohereMessageConverter` handles the translation of `tool` roles and `tool_calls`. It specifically converts tool response content into Cohere's expected list-of-documents format [aisuite/providers/cohere_provider.py:9-94]().
- **Usage Tracking**: Normalizes Cohere's token usage into the standard `usage` dictionary [aisuite/providers/cohere_provider.py:99-105]().

Sources: [aisuite/providers/cohere_provider.py:1-164](), [guides/cohere.md:1-45]()

### WatsonX Provider
Integrates with IBM WatsonX AI using the `ibm-watsonx-ai` library.
- **Configuration**: Requires `WATSONX_API_KEY`, `WATSONX_SERVICE_URL`, and `WATSONX_PROJECT_ID` [.env.sample:35-38]().
- **Implementation**: Uses `ModelInference` to execute chat requests and maps parameters like `temperature` using `GenChatParams` [aisuite/providers/watsonx_provider.py:12-40]().

### OpenAI-Compatible Cloud Providers
Several providers are implemented by simply pointing the `OpenaiProvider` at a different base URL and using specific environment variables for keys.

| Provider | Environment Variable | Default Base URL |
| :--- | :--- | :--- |
| **DeepSeek** | `DEEPSEEK_API_KEY` | `https://api.deepseek.com` |
| **Groq** | `GROQ_API_KEY` | `https://api.groq.com/openai/v1` |
| **Cerebras** | `CEREBRAS_API_KEY` | `https://api.cerebras.ai/v1` |
| **xAI** | `XAI_API_KEY` | `https://api.x.ai/v1` |
| **Together** | `TOGETHER_API_KEY` | `https://api.together.xyz/v1` |
| **Fireworks** | `FIREWORKS_API_KEY` | `https://api.fireworks.ai/inference/v1` |
| **SambaNova** | `SAMBANOVA_API_KEY` | `https://api.sambanova.ai/v1` |

Sources: [.env.sample:1-51](), [tests/providers/test_deepseek_provider.py:11-13](), [tests/providers/test_groq_provider.py:11-13](), [aisuite/providers/xai_provider.py:1-15]()

## Summary of Provider Configuration

Most providers can be configured via environment variables or the `provider_configs` dictionary passed to the `ai.Client`.

```python
import aisuite as ai

client = ai.Client(
    provider_configs={
        "ollama": {
            "base_url": "http://10.168.0.177:11434",
            "timeout": 300,
        },
        "watsonx": {
            "api_key": "...",
            "project_id": "...",
            "service_url": "..."
        }
    }
)
```

Sources: [guides/ollama.md:14-21](), [aisuite/providers/watsonx_provider.py:13-19]()

---

# Page: TypeScript/JavaScript Client

# TypeScript/JavaScript Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite-js/README.md](aisuite-js/README.md)
- [aisuite-js/examples/deepgram.ts](aisuite-js/examples/deepgram.ts)
- [aisuite-js/package.json](aisuite-js/package.json)
- [aisuite-js/src/client.ts](aisuite-js/src/client.ts)
- [aisuite-js/src/core/base-asr-provider.ts](aisuite-js/src/core/base-asr-provider.ts)
- [aisuite-js/src/index.ts](aisuite-js/src/index.ts)
- [aisuite-js/src/providers/index.ts](aisuite-js/src/providers/index.ts)
- [aisuite-js/src/types/providers.ts](aisuite-js/src/types/providers.ts)
- [aisuite-js/tests/client.test.ts](aisuite-js/tests/client.test.ts)

</details>



## Purpose and Scope

This document covers the **aisuite-js** TypeScript/JavaScript client library, a parallel implementation of the aisuite unified AI provider interface for Node.js and TypeScript environments. It provides chat completions and audio transcription capabilities across multiple LLM and ASR providers with strong static typing [aisuite-js/package.json:1-6]().

For Python implementation details, see [Overview](#1). For provider-specific documentation, see [Providers](#9). For general concepts like the `"provider:model"` format, refer to [Core Architecture](#3).

**Note**: The TypeScript client currently supports a **subset** of Python features. Specifically, it lacks:
- MCP (Model Context Protocol) integration
- Automatic multi-turn tool execution
- Advanced tool calling features
- Several providers available in Python (AWS Bedrock, Azure, Google Vertex AI, etc.)

## Installation and Setup

### Package Installation

The aisuite-js library is published to NPM as `aisuite` [aisuite-js/package.json:2]():

```bash
npm install aisuite
```

The package requires Node.js version 16.0.0 or higher and TypeScript 4.5.0 or higher as a peer dependency [aisuite-js/package.json:29-31](), [aisuite-js/package.json:55-57]().

### Basic Configuration

The `Client` class is initialized with a `ProviderConfigs` object that specifies which providers to enable [aisuite-js/src/client.ts:24-26]():

```typescript
import { Client } from 'aisuite';

const client = new Client({
  openai: {
    apiKey: process.env.OPENAI_API_KEY!,
  },
  anthropic: {
    apiKey: process.env.ANTHROPIC_API_KEY!,
  },
  deepgram: {
    apiKey: process.env.DEEPGRAM_API_KEY!,
  }
});
```

Each provider configuration accepts an `apiKey` and optional `baseURL` [aisuite-js/src/types/providers.ts:1-34]().

**Sources:** [aisuite-js/src/client.ts:20-56](), [aisuite-js/src/types/providers.ts:1-34](), [aisuite-js/package.json:1-72]()

## Client Architecture

The `Client` class maintains separate provider registries for chat and ASR capabilities [aisuite-js/src/client.ts:21-22]().

### Code Entity Relationship Diagram

This diagram maps the internal architecture of the TypeScript client.

```mermaid
graph TB
    subgraph "Client Initialization"
        Client["Client<br/>(src/client.ts:20)"]
        ProviderConfigs["ProviderConfigs<br/>(src/types/providers.ts:1)"]
    end
    
    subgraph "Provider Registries"
        ChatProviders["chatProviders<br/>Map&lt;string, Provider&gt;<br/>(src/client.ts:21)"]
        ASRProviders["asrProviders<br/>Map&lt;string, ASRProvider&gt;<br/>(src/client.ts:22)"]
    end
    
    subgraph "Chat Providers"
        OpenAI["OpenAIProvider<br/>(src/providers/openai.ts)"]
        Anthropic["AnthropicProvider<br/>(src/providers/anthropic.ts)"]
        Mistral["MistralProvider<br/>(src/providers/mistral.ts)"]
        Groq["GroqProvider<br/>(src/providers/groq.ts)"]
    end
    
    subgraph "ASR Providers"
        OpenAIASR["OpenAIProvider<br/>(src/providers/openai.ts)"]
        Deepgram["DeepgramASRProvider<br/>(src/asr-providers/deepgram.ts)"]
    end
    
    subgraph "API Surface"
        ChatAPI["chat.completions.create<br/>(src/client.ts:58)"]
        AudioAPI["audio.transcriptions.create<br/>(src/client.ts:96)"]
    end
    
    ProviderConfigs --> Client
    Client --> ChatProviders
    Client --> ASRProviders
    
    ChatProviders --> OpenAI
    ChatProviders --> Anthropic
    ChatProviders --> Mistral
    ChatProviders --> Groq
    
    ASRProviders --> OpenAIASR
    ASRProviders --> Deepgram
    
    Client --> ChatAPI
    Client --> AudioAPI
    
    ChatAPI --> ChatProviders
    AudioAPI --> ASRProviders
```

**Sources:** [aisuite-js/src/client.ts:20-56](), [aisuite-js/src/types/providers.ts:1-7]()

## Chat Completions API

The `chat.completions.create` method handles both streaming and non-streaming requests by parsing the model string via `parseModel` and routing to the appropriate provider [aisuite-js/src/client.ts:58-94]().

### Request Execution Diagram

```mermaid
sequenceDiagram
    participant User
    participant Client["Client<br/>(src/client.ts)"]
    participant Parser["parseModel<br/>(src/core/model-parser.ts)"]
    participant Provider["Provider Instance"]
    
    User->>Client: chat.completions.create({model: "openai:gpt-4", ...})
    
    Client->>Parser: parseModel("openai:gpt-4")
    Parser-->>Client: {provider: "openai", model: "gpt-4"}
    
    Client->>Client: chatProviders.get("openai")
    
    alt stream: false
        Client->>Provider: chatCompletion({model: "gpt-4", ...})
        Provider-->>Client: ChatCompletionResponse
        Client-->>User: ChatCompletionResponse
    else stream: true
        Client->>Provider: streamChatCompletion({model: "gpt-4", ...})
        Provider-->>Client: AsyncIterable&lt;ChatCompletionChunk&gt;
        Client-->>User: AsyncIterable&lt;ChatCompletionChunk&gt;
    end
```

**Sources:** [aisuite-js/src/client.ts:60-92](), [aisuite-js/src/core/model-parser.ts:1-20]()

### Usage Examples

- **Non-Streaming**: Returns a `ChatCompletionResponse` containing the model output and token usage [aisuite-js/tests/client.test.ts:174-198]().
- **Streaming**: Returns an `AsyncIterable<ChatCompletionChunk>` when `stream: true` is passed in the request [aisuite-js/tests/client.test.ts:200-226]().
- **Tool Calling**: Supports the standard OpenAI `tools` format, though users must manually process `tool_calls` in the response [aisuite-js/examples/tool-calling.ts:1-108]().

## Audio Transcriptions API

The `audio.transcriptions.create` method provides a unified interface for ASR providers like OpenAI Whisper and Deepgram [aisuite-js/src/client.ts:96-120]().

### Transcription Workflow

Providers implement the `ASRProvider` interface, which requires a `transcribe` method [aisuite-js/src/core/base-asr-provider.ts:7-22](). Providers normalize their specific API outputs into a standard `TranscriptionResult` containing `text`, `language`, and optional `words` or `segments` [aisuite-js/src/types/index.ts:1-250]().

**Supported File Inputs:**
- `Buffer`: In-memory audio data [aisuite-js/examples/deepgram.ts:31-34]().
- `Uint8Array`: Typed array audio data.
- `string`: File path (automatically read by providers).

**Sources:** [aisuite-js/src/client.ts:96-120](), [aisuite-js/src/core/base-asr-provider.ts:7-22](), [aisuite-js/examples/deepgram.ts:31-41]()

## Type Definitions

The library provides comprehensive TypeScript interfaces for all requests and responses.

| Interface | Purpose | Source |
|-----------|---------|--------|
| `ChatCompletionRequest` | Parameters for LLM chat requests | [src/types/index.ts]() |
| `ChatCompletionResponse` | Unified LLM response format | [src/types/index.ts]() |
| `TranscriptionRequest` | Parameters for ASR requests | [src/types/index.ts]() |
| `TranscriptionResult` | Unified ASR response format | [src/types/index.ts]() |
| `ProviderConfigs` | Configuration for all enabled providers | [src/types/providers.ts:1-7]() |

**Sources:** [aisuite-js/src/types/index.ts](), [aisuite-js/src/types/providers.ts:1-34]()

## Comparison with Python Version

The TypeScript client is designed for high-performance Node.js environments but currently tracks a subset of the Python library's features.

| Feature | TypeScript | Python |
|---------|-----------|--------|
| Chat Providers | OpenAI, Anthropic, Mistral, Groq | 13+ Providers |
| ASR Providers | OpenAI, Deepgram | OpenAI, Deepgram, Google |
| Streaming | ✅ | ✅ |
| Tool Calling | Manual | Automatic Multi-turn |
| MCP Support | ❌ | ✅ |
| Strong Typing | ✅ (Native) | ⚠️ (Type Hints) |

**Sources:** [aisuite-js/package.json:22-28](), [aisuite-js/src/client.ts:28-56]()

---

# Page: JS Client Overview

# JS Client Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite-js/README.md](aisuite-js/README.md)
- [aisuite-js/examples/deepgram.ts](aisuite-js/examples/deepgram.ts)
- [aisuite-js/package.json](aisuite-js/package.json)
- [aisuite-js/src/client.ts](aisuite-js/src/client.ts)
- [aisuite-js/src/core/base-asr-provider.ts](aisuite-js/src/core/base-asr-provider.ts)
- [aisuite-js/src/index.ts](aisuite-js/src/index.ts)
- [aisuite-js/src/providers/index.ts](aisuite-js/src/providers/index.ts)
- [aisuite-js/src/types/providers.ts](aisuite-js/src/types/providers.ts)
- [aisuite-js/tests/client.test.ts](aisuite-js/tests/client.test.ts)

</details>



## Purpose and Scope

This document introduces **aisuite-js**, the TypeScript/JavaScript implementation of aisuite. It explains the package's architecture, its relationship to the Python version, and key differences between the two implementations.

For installation instructions and environment setup, see **10.2 Installation and Setup**. For detailed API documentation, see **10.3 Chat and Audio APIs**. For type definitions and TypeScript-specific features, see **10.4 Type Definitions**.

---

## What is aisuite-js

**aisuite-js** is a unified TypeScript library that provides a single interface for interacting with multiple LLM and ASR (Automatic Speech Recognition) providers. It follows the same core design principles as the Python implementation: a consistent API surface using the `"provider:model"` string format and OpenAI-compatible request/response structures.

The package is distributed via NPM as `aisuite` (version 0.1.1) and supports both Node.js (≥16.0.0) and browser environments through TypeScript compilation.

**Sources:** [aisuite-js/package.json:1-72](), [aisuite-js/README.md:1-16]()

---

## Core Architecture

The TypeScript implementation mirrors the Python version's architecture but with a simplified provider system and strong static typing.

### Client and Provider System

The following diagram bridges the high-level architecture to the specific code entities found in the `src` directory.

**Diagram: Code Entity Mapping**
```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Application<br/>(TypeScript/JavaScript)"]
    end
    
    subgraph "Client Layer [aisuite-js/src/client.ts]"
        Client["class Client"]
        ChatAPI["chat.completions.create()"]
        AudioAPI["audio.transcriptions.create()"]
        ModelParser["parseModel()"]
    end
    
    subgraph "Internal State"
        ChatProviders["chatProviders: Map<string, Provider>"]
        ASRProviders["asrProviders: Map<string, ASRProvider>"]
    end
    
    subgraph "Chat Providers [aisuite-js/src/providers]"
        OpenAIProvider["class OpenAIProvider"]
        AnthropicProvider["class AnthropicProvider"]
        MistralProvider["class MistralProvider"]
        GroqProvider["class GroqProvider"]
    end
    
    subgraph "ASR Providers [aisuite-js/src/asr-providers]"
        OpenAIASR["class OpenAIProvider<br/>(implements ASRProvider)"]
        DeepgramASR["class DeepgramASRProvider"]
    end
    
    subgraph "External SDKs [package.json]"
        OpenAISDK["openai"]
        AnthropicSDK["@anthropic-ai/sdk"]
        MistralSDK["@mistralai/mistralai"]
        GroqSDK["groq-sdk"]
        DeepgramSDK["@deepgram/sdk"]
    end
    
    UserCode --> Client
    Client --> ChatAPI
    Client --> AudioAPI
    Client --> ModelParser
    
    ChatAPI --> ChatProviders
    AudioAPI --> ASRProviders
    
    ChatProviders --> OpenAIProvider
    ChatProviders --> AnthropicProvider
    ChatProviders --> MistralProvider
    ChatProviders --> GroqProvider
    
    ASRProviders --> OpenAIASR
    ASRProviders --> DeepgramASR
    
    OpenAIProvider --> OpenAISDK
    AnthropicProvider --> AnthropicSDK
    MistralProvider --> MistralSDK
    GroqProvider --> GroqSDK
    DeepgramASR --> DeepgramSDK
```

**Sources:** [aisuite-js/src/client.ts:1-138](), [aisuite-js/src/index.ts:1-15](), [aisuite-js/package.json:22-28]()

### Client Class Structure

The `Client` class [aisuite-js/src/client.ts:20-137]() is the main entry point. It maintains two internal `Map` structures to manage providers:

| Property | Type | Purpose |
|----------|------|---------|
| `chatProviders` | `Map<string, Provider>` | Maps provider names to chat completion provider instances [aisuite-js/src/client.ts:21]() |
| `asrProviders` | `Map<string, ASRProvider>` | Maps provider names to audio transcription provider instances [aisuite-js/src/client.ts:22]() |

The client initializes providers eagerly in the `initializeProviders` private method [aisuite-js/src/client.ts:28-56](), which is called by the constructor [aisuite-js/src/client.ts:24-26](). This differs from the Python version, which typically uses lazy loading.

**Sources:** [aisuite-js/src/client.ts:20-56]()

### Request Flow

The following sequence diagram illustrates the data flow from an application request to the underlying provider SDK.

**Diagram: Request Execution Flow**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Client as "Client"
    participant Parser as "parseModel()"
    participant ProviderMap as "chatProviders Map"
    participant Provider as "OpenAIProvider"
    
    App->>Client: chat.completions.create({<br/>model: "openai:gpt-4o",<br/>messages: [...]})
    
    Client->>Parser: parseModel("openai:gpt-4o")
    Parser-->>Client: {provider: "openai", model: "gpt-4o"}
    
    Client->>ProviderMap: get("openai")
    ProviderMap-->>Client: OpenAIProvider instance
    
    alt Provider not configured
        Client-->>App: throw ProviderNotConfiguredError
    end
    
    Client->>Provider: chatCompletion({model: "gpt-4o", ...})
    
    Provider-->>Client: ChatCompletionResponse
    Client-->>App: ChatCompletionResponse
```

**Sources:** [aisuite-js/src/client.ts:58-94](), [aisuite-js/tests/client.test.ts:174-198]()

---

## Supported Providers

### Chat Completion Providers

The TypeScript client supports **4 primary chat providers** in its current release [aisuite-js/src/client.ts:28-49](). Each provider requires specific configuration via the `ProviderConfigs` interface [aisuite-js/src/types/providers.ts:1-7]().

| Provider | Configuration Interface | SDK Dependency | Implementation |
|----------|------------------------|----------------|----------------|
| `openai` | `OpenAIConfig` | `openai` | [aisuite-js/src/client.ts:29-33]() |
| `anthropic` | `AnthropicConfig` | `@anthropic-ai/sdk` | [aisuite-js/src/client.ts:35-40]() |
| `mistral` | `MistralConfig` | `@mistralai/mistralai` | [aisuite-js/src/client.ts:42-44]() |
| `groq` | `GroqConfig` | `groq-sdk` | [aisuite-js/src/client.ts:46-48]() |

### ASR (Audio Transcription) Providers

The TypeScript client supports **2 ASR providers**:

| Provider | Configuration Interface | SDK Dependency | Implementation |
|----------|------------------------|----------------|----------------|
| `openai` | `OpenAIConfig` | `openai` | [aisuite-js/src/client.ts:32]() |
| `deepgram` | `DeepgramConfig` | `@deepgram/sdk` | [aisuite-js/src/client.ts:50-55]() |

Note that the `OpenAIProvider` is versatile, implementing both the `Provider` (chat) and `ASRProvider` (audio) interfaces [aisuite-js/src/client.ts:31-32]().

**Sources:** [aisuite-js/src/types/providers.ts:1-34](), [aisuite-js/package.json:22-28](), [aisuite-js/src/client.ts:28-56]()

---

## Relationship to Python Implementation

### Shared Design Principles

Both implementations maintain strict parity in their external interface concepts:

1.  **Unified Model String**: Both use the `"provider:model"` format (e.g., `openai:gpt-4o`) [aisuite-js/src/client.ts:66]().
2.  **OpenAI-Compatible API**: The `ChatCompletionRequest` and `ChatCompletionResponse` types mirror OpenAI's API design [aisuite-js/README.md:9]().
3.  **Standardized Messages**: Both use identical message structures with `role` and `content` fields [aisuite-js/README.md:40-43]().
4.  **Streaming Support**: Both support `AsyncIterable` streaming for chat completions [aisuite-js/src/client.ts:64-65]().

**Sources:** [aisuite-js/src/client.ts:58-94](), [aisuite-js/README.md:1-15]()

### API Surface Comparison

| Feature | Python `aisuite` | TypeScript `aisuite-js` |
|---------|------------------|-------------------------|
| **Primary Entry** | `aisuite.Client` | `aisuite.Client` [aisuite-js/src/client.ts:20]() |
| **Chat API** | `client.chat.completions.create` | `client.chat.completions.create` [aisuite-js/src/client.ts:58]() |
| **Audio API** | `client.audio.transcriptions.create` | `client.audio.transcriptions.create` [aisuite-js/src/client.ts:96]() |
| **Model Parsing** | `parse_model` | `parseModel` [aisuite-js/src/core/model-parser.ts]() |

---

## Key Differences from Python Version

### Provider Coverage and Loading

*   **Coverage**: The Python version supports a wider array of providers (13+). The JS version currently focuses on the most common SDK-based providers (OpenAI, Anthropic, Mistral, Groq, Deepgram) [aisuite-js/src/client.ts:28-56]().
*   **Discovery**: Python uses a dynamic `ProviderFactory` with lazy imports. The JS version uses static imports and eager instantiation in the constructor [aisuite-js/src/client.ts:14-18]().

### Missing Features in TypeScript

The JS client is currently a more focused implementation and lacks some of the advanced features found in the Python repository:

| Feature | Python | TypeScript |
|---------|--------|------------|
| **MCP Integration** | Full support (stdio/HTTP) | Not implemented |
| **Automatic Tool Loop** | `max_turns` support | Manual handling only [aisuite-js/README.md:105-108]() |
| **Agents API** | Full Agent/Runner system | Not implemented |
| **Tracing/Observability** | TraceSink/Viewer support | Not implemented |

**Sources:** [aisuite-js/src/index.ts:1-15](), [aisuite-js/README.md:77-108]()

### TypeScript-Specific Features

#### Strong Static Typing

The TypeScript implementation provides comprehensive type definitions for all requests and responses, allowing for compile-time validation of provider configurations and request parameters.

**Diagram: Type Hierarchy**
```mermaid
graph TB
    subgraph "Configuration Types"
        ProviderConfigs["interface ProviderConfigs"]
        OpenAIConfig["interface OpenAIConfig"]
        DeepgramConfig["interface DeepgramConfig"]
    end
    
    subgraph "Request/Response Types"
        ChatReq["interface ChatCompletionRequest"]
        ChatRes["interface ChatCompletionResponse"]
        TransReq["interface TranscriptionRequest"]
        TransRes["interface TranscriptionResult"]
    end
    
    ProviderConfigs --> OpenAIConfig
    ProviderConfigs --> DeepgramConfig
    
    Client["class Client"] -- uses --> ProviderConfigs
    Client -- returns --> ChatRes
    Client -- returns --> TransRes
```

**Sources:** [aisuite-js/src/types/providers.ts:1-34](), [aisuite-js/src/types/index.ts]()

#### Error Handling

The JS client uses a custom error hierarchy. The `ProviderNotConfiguredError` [aisuite-js/src/core/errors.ts]() is thrown if a user attempts to call a provider that wasn't initialized in the constructor.

**Sources:** [aisuite-js/src/client.ts:69-74](), [aisuite-js/README.md:188-204]()

---

## Package Information

### Build and Distribution

*   **Main Entry**: `dist/index.js` [aisuite-js/package.json:5]()
*   **Type Definitions**: `dist/index.d.ts` [aisuite-js/package.json:6]()
*   **Module Type**: `module` (ESM) [aisuite-js/package.json:71]()
*   **License**: MIT [aisuite-js/package.json:54]()

The package includes scripts for building (`tsc`), testing (`jest`), and running examples for various providers [aisuite-js/package.json:7-21]().

**Sources:** [aisuite-js/package.json:1-72]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite-js/jest.config.ts](aisuite-js/jest.config.ts)
- [aisuite-js/package.json](aisuite-js/package.json)
- [aisuite-js/src/client.ts](aisuite-js/src/client.ts)
- [aisuite-js/src/index.ts](aisuite-js/src/index.ts)
- [aisuite-js/src/providers/index.ts](aisuite-js/src/providers/index.ts)
- [aisuite-js/src/types/providers.ts](aisuite-js/src/types/providers.ts)
- [aisuite-js/tests/client.test.ts](aisuite-js/tests/client.test.ts)
- [aisuite-js/tests/providers/anthropic-provider.test.ts](aisuite-js/tests/providers/anthropic-provider.test.ts)
- [aisuite-js/tests/providers/groq-provider.test.ts](aisuite-js/tests/providers/groq-provider.test.ts)
- [aisuite-js/tests/providers/mistral-provider.test.ts](aisuite-js/tests/providers/mistral-provider.test.ts)
- [aisuite-js/tests/providers/openai-provider.test.ts](aisuite-js/tests/providers/openai-provider.test.ts)
- [aisuite-js/tests/utils/streaming.test.ts](aisuite-js/tests/utils/streaming.test.ts)
- [aisuite-js/tsconfig.json](aisuite-js/tsconfig.json)

</details>



This document covers installing the `aisuite-js` TypeScript/JavaScript client and configuring it with provider credentials. For information about the Python client installation, see [Installation](#2.1). For usage examples after setup, see [Chat and Audio APIs](#10.3).

---

## Overview

The `aisuite-js` package provides a unified TypeScript/JavaScript interface for multiple LLM and ASR providers. Installation involves adding the npm package and configuring provider credentials through a configuration object passed to the `Client` constructor.

**Key Components:**
- **Package**: Published as `aisuite` on npm (v0.1.1) [[aisuite-js/package.json:2-3]()]
- **Providers**: OpenAI, Anthropic, Mistral, Groq (chat); OpenAI, Deepgram (ASR) [[aisuite-js/src/client.ts:28-56]()]
- **Configuration**: Provider configs passed to `Client` constructor [[aisuite-js/src/client.ts:24-26]()]
- **Environment**: Node.js >=16.0.0, TypeScript >=4.5.0 [[aisuite-js/package.json:55-57]()]

---

## Installation

### Using npm

```bash
npm install aisuite
```

### Using yarn

```bash
yarn add aisuite
```

### Using pnpm

```bash
pnpm add aisuite
```

The package includes TypeScript type definitions and works in both Node.js and modern JavaScript environments.

**Sources:** [aisuite-js/package.json:1-72]()

---

### Dependencies

The package automatically installs provider SDKs as direct dependencies:

| Provider SDK | Version | Purpose |
|--------------|---------|---------|
| `openai` | ^4.0.0 | OpenAI chat (GPT models) and ASR (Whisper) |
| `@anthropic-ai/sdk` | ^0.56.0 | Anthropic chat (Claude models) |
| `@mistralai/mistralai` | ^0.1.3 | Mistral chat models |
| `groq-sdk` | ^0.29.0 | Groq chat models |
| `@deepgram/sdk` | ^4.11.2 | Deepgram ASR |

Additional development dependencies include `dotenv` for environment variable management.

**Sources:** [aisuite-js/package.json:22-43]()

---

### System Requirements

```mermaid
graph TB
    subgraph "Runtime Requirements"
        Node["Node.js >= 16.0.0"]
        TS["TypeScript >= 4.5.0<br/>(peer dependency)"]
    end
    
    subgraph "Package Installation"
        NPM["npm install aisuite"]
        Files["dist/**/*<br/>index.js<br/>index.d.ts"]
    end
    
    subgraph "Provider SDKs"
        OpenAISDK["openai@^4.0.0"]
        AnthropicSDK["@anthropic-ai/sdk@^0.56.0"]
        MistralSDK["@mistralai/mistralai@^0.1.3"]
        GroqSDK["groq-sdk@^0.29.0"]
        DeepgramSDK["@deepgram/sdk@^4.11.2"]
    end
    
    Node --> NPM
    TS --> NPM
    NPM --> Files
    NPM --> OpenAISDK
    NPM --> AnthropicSDK
    NPM --> MistralSDK
    NPM --> GroqSDK
    NPM --> DeepgramSDK
```

**Sources:** [aisuite-js/package.json:29-31](), [aisuite-js/package.json:55-57](), [aisuite-js/package.json:58-62]()

---

## Provider Configuration

### Configuration Object Structure

The `Client` constructor accepts a `ProviderConfigs` object containing credentials for each provider you want to use. All provider configurations are optional—only configure the providers you need.

```typescript
import { Client, ProviderConfigs } from 'aisuite';

const config: ProviderConfigs = {
  openai: {
    apiKey: 'your-openai-api-key',
    baseURL: 'https://api.openai.com/v1',  // optional
    organization: 'your-org-id'             // optional
  },
  anthropic: {
    apiKey: 'your-anthropic-api-key',
    baseURL: 'https://api.anthropic.com'   // optional
  },
  mistral: {
    apiKey: 'your-mistral-api-key',
    baseURL: 'https://api.mistral.ai'      // optional
  },
  groq: {
    apiKey: 'your-groq-api-key',
    baseURL: 'https://api.groq.com'        // optional
  },
  deepgram: {
    apiKey: 'your-deepgram-api-key',
    baseURL: 'https://api.deepgram.com'    // optional
  }
};

const client = new Client(config);
```

**Sources:** [aisuite-js/src/types/providers.ts:1-34](), [aisuite-js/src/client.ts:24-26]()

---

### Provider Configuration Interfaces

The `ProviderConfigs` interface and individual provider configs are defined in [aisuite-js/src/types/providers.ts:1-34]():

| Interface | Required Fields | Optional Fields | Purpose |
|-----------|----------------|-----------------|---------|
| `OpenAIConfig` | `apiKey` | `baseURL`, `organization` | Configure OpenAI for chat and ASR |
| `AnthropicConfig` | `apiKey` | `baseURL` | Configure Anthropic for chat |
| `MistralConfig` | `apiKey` | `baseURL` | Configure Mistral for chat |
| `GroqConfig` | `apiKey` | `baseURL` | Configure Groq for chat |
| `DeepgramConfig` | `apiKey` | `baseURL` | Configure Deepgram for ASR |

The `baseURL` field allows overriding the default API endpoint for each provider, useful for proxies or custom deployments.

**Sources:** [aisuite-js/src/types/providers.ts:1-34]()

---

### Using Environment Variables

For security, avoid hardcoding API keys. Use environment variables with the `dotenv` package:

**1. Install dotenv (if not already installed):**

```bash
npm install dotenv
```

**2. Create a `.env` file:**

```bash
# .env file
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
MISTRAL_API_KEY=...
GROQ_API_KEY=gsk_...
DEEPGRAM_API_KEY=...
```

**3. Load environment variables in your code:**

```typescript
import 'dotenv/config';
import { Client } from 'aisuite';

const client = new Client({
  openai: {
    apiKey: process.env.OPENAI_API_KEY!
  },
  anthropic: {
    apiKey: process.env.ANTHROPIC_API_KEY!
  }
});
```

**Sources:** [aisuite-js/package.json:37]()

---

## Client Initialization

### Creating a Client Instance

The `Client` class is the main entry point for `aisuite-js`. It initializes providers based on the configuration object and exposes `chat.completions` and `audio.transcriptions` APIs.

```mermaid
graph LR
    subgraph "Configuration"
        Config["ProviderConfigs"]
        OpenAICfg["openai?: OpenAIConfig"]
        AnthropicCfg["anthropic?: AnthropicConfig"]
        MistralCfg["mistral?: MistralConfig"]
        GroqCfg["groq?: GroqConfig"]
        DeepgramCfg["deepgram?: DeepgramConfig"]
    end
    
    subgraph "Client Constructor"
        ClientClass["Client(config)"]
        InitProviders["initializeProviders()"]
    end
    
    subgraph "Provider Instances"
        ChatProviders["Map<string, Provider>"]
        ASRProviders["Map<string, ASRProvider>"]
        OpenAIProvider["OpenAIProvider"]
        AnthropicProvider["AnthropicProvider"]
        MistralProvider["MistralProvider"]
        GroqProvider["GroqProvider"]
        DeepgramProvider["DeepgramASRProvider"]
    end
    
    Config --> ClientClass
    OpenAICfg --> Config
    AnthropicCfg --> Config
    MistralCfg --> Config
    GroqCfg --> Config
    DeepgramCfg --> Config
    
    ClientClass --> InitProviders
    InitProviders --> ChatProviders
    InitProviders --> ASRProviders
    
    OpenAICfg --> OpenAIProvider
    AnthropicCfg --> AnthropicProvider
    MistralCfg --> MistralProvider
    GroqCfg --> GroqProvider
    DeepgramCfg --> DeepgramProvider
    
    OpenAIProvider --> ChatProviders
    OpenAIProvider --> ASRProviders
    AnthropicProvider --> ChatProviders
    MistralProvider --> ChatProviders
    GroqProvider --> ChatProviders
    DeepgramProvider --> ASRProviders
```

**Sources:** [aisuite-js/src/client.ts:20-56](), [aisuite-js/src/types/providers.ts:1-7]()

---

### Initialization Flow

The `Client` constructor performs the following initialization steps:

**1. Provider Instantiation** - The `initializeProviders()` method [[aisuite-js/src/client.ts:28-56]()] checks each provider config and instantiates the corresponding provider class:

```typescript
private initializeProviders(config: ProviderConfigs): void {
  if (config.openai) {
    const openaiProvider = new OpenAIProvider(config.openai);
    this.chatProviders.set("openai", openaiProvider);
    this.asrProviders.set("openai", openaiProvider);
  }

  if (config.anthropic) {
    this.chatProviders.set(
      "anthropic",
      new AnthropicProvider(config.anthropic)
    );
  }
  
  // ... similar for mistral, groq, deepgram
}
```

**2. Provider Storage** - Providers are stored in two internal `Map` collections:
- `chatProviders: Map<string, Provider>` for LLM providers [[aisuite-js/src/client.ts:21]()]
- `asrProviders: Map<string, ASRProvider>` for audio transcription providers [[aisuite-js/src/client.ts:22]()]

Note that `OpenAIProvider` implements both interfaces and is registered in both maps [[aisuite-js/src/client.ts:31-32]()].

**Sources:** [aisuite-js/src/client.ts:21-22](), [aisuite-js/src/client.ts:28-56]()

---

### Verifying Configuration

The `Client` provides methods to check which providers are configured:

```typescript
import { Client } from 'aisuite';

const client = new Client({
  openai: { apiKey: process.env.OPENAI_API_KEY! },
  anthropic: { apiKey: process.env.ANTHROPIC_API_KEY! }
});

// List all configured chat providers
const chatProviders = client.listProviders();
console.log(chatProviders); // ['openai', 'anthropic']

// List all configured ASR providers
const asrProviders = client.listASRProviders();
console.log(asrProviders); // ['openai']

// Check specific provider
if (client.isProviderConfigured('openai')) {
  console.log('OpenAI is ready');
}

if (client.isASRProviderConfigured('deepgram')) {
  console.log('Deepgram is ready');
} else {
  console.log('Deepgram not configured');
}
```

| Method | Returns | Purpose |
|--------|---------|---------|
| `listProviders()` | `string[]` | Array of configured chat provider names |
| `listASRProviders()` | `string[]` | Array of configured ASR provider names |
| `isProviderConfigured(name)` | `boolean` | Check if chat provider is configured |
| `isASRProviderConfigured(name)` | `boolean` | Check if ASR provider is configured |

**Sources:** [aisuite-js/src/client.ts:122-136](), [aisuite-js/tests/client.test.ts:116-127]()

---

## Configuration Patterns

### Minimal Configuration

Configure only the providers you need:

```typescript
import { Client } from 'aisuite';

// Only OpenAI
const client = new Client({
  openai: { apiKey: process.env.OPENAI_API_KEY! }
});
```

**Sources:** [aisuite-js/tests/client.test.ts:130-148]()

---

### Full Configuration

Configure all available providers:

```typescript
import { Client } from 'aisuite';

const client = new Client({
  openai: {
    apiKey: process.env.OPENAI_API_KEY!,
    organization: process.env.OPENAI_ORG_ID
  },
  anthropic: {
    apiKey: process.env.ANTHROPIC_API_KEY!
  },
  mistral: {
    apiKey: process.env.MISTRAL_API_KEY!
  },
  groq: {
    apiKey: process.env.GROQ_API_KEY!
  },
  deepgram: {
    apiKey: process.env.DEEPGRAM_API_KEY!
  }
});
```

**Sources:** [aisuite-js/tests/client.test.ts:105-128]()

---

### Custom Base URLs

Override default API endpoints for proxies or custom deployments:

```typescript
import { Client } from 'aisuite';

const client = new Client({
  openai: {
    apiKey: process.env.OPENAI_API_KEY!,
    baseURL: 'https://your-proxy.example.com/openai'
  },
  anthropic: {
    apiKey: process.env.ANTHROPIC_API_KEY!,
    baseURL: 'https://your-proxy.example.com/anthropic'
  }
});
```

All provider configs support the optional `baseURL` field for endpoint customization.

**Sources:** [aisuite-js/src/types/providers.ts:9-33]()

---

## Error Handling

### ProviderNotConfiguredError

When using a provider that wasn't configured during initialization, the client throws a `ProviderNotConfiguredError` [[aisuite-js/src/client.ts:69-74]()]:

```typescript
import { Client, ProviderNotConfiguredError } from 'aisuite';

const client = new Client({
  openai: { apiKey: 'sk-...' }
});

try {
  // Anthropic not configured
  await client.chat.completions.create({
    model: 'anthropic:claude-3-sonnet',
    messages: [{ role: 'user', content: 'Hello' }]
  });
} catch (error) {
  if (error instanceof ProviderNotConfiguredError) {
    console.error(`Provider not configured: ${error.provider}`);
    console.log('Available providers:', error.availableProviders);
  }
}
```

The error includes:
- `provider`: The requested provider name
- `availableProviders`: Array of configured provider names

**Sources:** [aisuite-js/src/client.ts:69-74](), [aisuite-js/src/core/errors.ts:1-20]() (referenced by import)

---

## Import Patterns

### Standard Import

```typescript
import { Client } from 'aisuite';

const client = new Client({
  openai: { apiKey: 'sk-...' }
});
```

### Import with Types

```typescript
import {
  Client,
  ProviderConfigs,
  ChatCompletionRequest,
  ChatCompletionResponse
} from 'aisuite';

const config: ProviderConfigs = {
  openai: { apiKey: 'sk-...' }
};

const client = new Client(config);
```

### Advanced: Direct Provider Access

For advanced use cases, provider classes can be imported directly:

```typescript
import {
  OpenAIProvider,
  AnthropicProvider,
  MistralProvider,
  GroqProvider,
  DeepgramASRProvider
} from 'aisuite';

// Use providers directly without Client wrapper
const openai = new OpenAIProvider({ apiKey: 'sk-...' });
```

**Sources:** [aisuite-js/src/index.ts:1-14]()

---

## TypeScript Configuration

The package includes full TypeScript type definitions [[aisuite-js/package.json:6]()]. Ensure your `tsconfig.json` includes appropriate module settings:

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "module": "ESNext",
    "lib": ["ES2020"],
    "strict": true,
    "esModuleInterop": true,
    "moduleResolution": "node"
  }
}
```

The package uses ES modules (`"type": "module"` in package.json), so your project should be configured accordingly.

**Sources:** [aisuite-js/package.json:71](), [aisuite-js/tsconfig.json:1-20]()

---

## Next Steps

After installation and configuration:

- **Basic Usage**: See [Chat and Audio APIs](#10.3) for making chat and transcription requests
- **Type Definitions**: See [Type Definitions](#10.4) for detailed TypeScript interfaces
- **Examples**: See `examples` directory in the repository for working code samples [[aisuite-js/package.json:10-17]()]

**Sources:** [aisuite-js/package.json:7-20]()

---

# Page: Chat and Audio APIs

# Chat and Audio APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite-js/examples/openai-asr.ts](aisuite-js/examples/openai-asr.ts)
- [aisuite-js/package.json](aisuite-js/package.json)
- [aisuite-js/src/client.ts](aisuite-js/src/client.ts)
- [aisuite-js/src/index.ts](aisuite-js/src/index.ts)
- [aisuite-js/src/providers/index.ts](aisuite-js/src/providers/index.ts)
- [aisuite-js/src/providers/openai/index.ts](aisuite-js/src/providers/openai/index.ts)
- [aisuite-js/src/types/providers.ts](aisuite-js/src/types/providers.ts)
- [aisuite-js/tests/client.test.ts](aisuite-js/tests/client.test.ts)
- [aisuite-js/tests/providers/deepgram-provider.test.ts](aisuite-js/tests/providers/deepgram-provider.test.ts)
- [aisuite-js/tests/providers/openai_asr_provider.test.ts](aisuite-js/tests/providers/openai_asr_provider.test.ts)

</details>



This page documents the TypeScript/JavaScript API surface for chat completions and audio transcription in `aisuite-js`. It covers the `client.chat.completions` and `client.audio.transcriptions` interfaces, request/response structures, streaming capabilities, and provider routing.

For installation and configuration of the TypeScript client, see [Installation and Setup](). For TypeScript type definitions, see [Type Definitions]().

## Overview

The `aisuite-js` client provides two primary API surfaces that mirror OpenAI's API design:

- **`client.chat.completions.create()`** - Chat completion requests across multiple LLM providers. [aisuite-js/src/client.ts:58-94]()
- **`client.audio.transcriptions.create()`** - Audio transcription requests across ASR providers. [aisuite-js/src/client.ts:96-120]()

Both APIs use the `"provider:model"` string format to route requests to the appropriate provider while maintaining a unified interface. [aisuite-js/src/core/model-parser.ts:1-10]()

**Sources:** [aisuite-js/src/client.ts:58-120](), [aisuite-js/src/index.ts:1-15]()

## Chat Completions API

### API Structure

The chat completions API is accessed via `client.chat.completions.create()` and supports both synchronous and streaming responses. [aisuite-js/src/client.ts:58-94]()

**Natural Language Space to Code Entity Space: Chat Routing**
```mermaid
graph TB
    subgraph "Client API Layer"
        ChatAPI["Client.chat.completions.create()"]
        ModelParser["parseModel()"]
    end
    
    subgraph "Request Processing"
        ParseModel["Parse 'provider:model'"]
        GetProvider["Retrieve from chatProviders Map"]
        ValidateProvider["Validate provider configuration"]
    end
    
    subgraph "Routing Logic"
        CheckStream{"request.stream?"}
        SyncCall["Provider.chatCompletion()"]
        StreamCall["Provider.streamChatCompletion()"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        Mistral["MistralProvider"]
        Groq["GroqProvider"]
    end
    
    ChatAPI --> ParseModel
    ParseModel --> ModelParser
    ModelParser --> GetProvider
    GetProvider --> ValidateProvider
    ValidateProvider --> CheckStream
    
    CheckStream -->|Yes| StreamCall
    CheckStream -->|No| SyncCall
    
    SyncCall --> OpenAI
    SyncCall --> Anthropic
    SyncCall --> Mistral
    SyncCall --> Groq
    
    StreamCall --> OpenAI
    StreamCall --> Anthropic
    StreamCall --> Mistral
    StreamCall --> Groq
```

**Sources:** [aisuite-js/src/client.ts:58-94](), [aisuite-js/src/core/model-parser.ts:1-10](), [aisuite-js/src/providers/index.ts:1-12]()

### Request Structure

A `ChatCompletionRequest` requires a `model` string in `"provider:model"` format and an array of messages. [aisuite-js/src/types/index.ts]()

```typescript
const request: ChatCompletionRequest = {
  model: "openai:gpt-4",
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Hello!" }
  ],
  temperature: 0.7,
  max_tokens: 100,
  stream: false
};
```

**Model String Parsing:**
The `parseModel` utility splits the string at the first colon. [aisuite-js/src/core/model-parser.ts:1-10]()
- `"openai:gpt-4"` → provider: `"openai"`, model: `"gpt-4"`
- `"anthropic:claude-3-sonnet"` → provider: `"anthropic"`, model: `"claude-3-sonnet"`

**Sources:** [aisuite-js/src/client.ts:66-79](), [aisuite-js/tests/client.test.ts:239-263]()

### Synchronous and Streaming Responses

When `stream` is `false`, the API returns a `ChatCompletionResponse`. When `true`, it returns an `AsyncIterable<ChatCompletionChunk>`. [aisuite-js/src/client.ts:60-65]()

**Streaming Example:**
```typescript
const stream = await client.chat.completions.create({
  model: "anthropic:claude-3-sonnet",
  messages: [{ role: "user", content: "Tell me a story" }],
  stream: true
});

for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.delta?.content || "");
}
```

**Sources:** [aisuite-js/tests/client.test.ts:200-226](), [aisuite-js/package.json:13]()

## Audio Transcriptions API

### API Structure

The audio transcriptions API is accessed via `client.audio.transcriptions.create()` and routes requests to ASR providers such as OpenAI (Whisper) or Deepgram. [aisuite-js/src/client.ts:96-120]()

**Natural Language Space to Code Entity Space: Audio Transcription Flow**
```mermaid
graph TB
    subgraph "Client API Layer"
        AudioAPI["Client.audio.transcriptions.create()"]
    end
    
    subgraph "Request Processing"
        ParseModel["parseModel()"]
        GetASRProvider["Retrieve from asrProviders Map"]
        ValidateASR["Validate ASR configuration"]
    end
    
    subgraph "ASR Provider Implementations"
        OpenAIASR["OpenAIProvider (Whisper)"]
        DeepgramASR["DeepgramASRProvider"]
    end
    
    subgraph "Provider Lifecycle"
        ValidateParams["ASRProvider.validateParams()"]
        TranslateParams["ASRProvider.translateParams()"]
        Transcribe["ASRProvider.transcribe()"]
    end
    
    AudioAPI --> ParseModel
    ParseModel --> GetASRProvider
    GetASRProvider --> ValidateASR
    ValidateASR --> ValidateParams
    ValidateParams --> TranslateParams
    TranslateParams --> Transcribe
    
    Transcribe --> OpenAIASR
    Transcribe --> DeepgramASR
```

**Sources:** [aisuite-js/src/client.ts:96-120](), [aisuite-js/src/asr-providers/deepgram/provider.ts](), [aisuite-js/tests/providers/deepgram-provider.test.ts:206-250]()

### Request and Response Structure

A `TranscriptionRequest` accepts audio data as a `Buffer`, `Uint8Array`, or file path. [aisuite-js/examples/openai-asr.ts:29-39]()

```typescript
const result = await client.audio.transcriptions.create({
  model: "openai:whisper-1",
  file: fs.readFileSync("test-audio.wav"),
  language: "en",
  response_format: "verbose_json",
  timestamps: true,
});

console.log(result.text); // "Hello world"
```

**Normalized Response (`TranscriptionResult`):**
| Field | Description |
|-------|-------------|
| `text` | The full transcribed text. |
| `language` | The detected or specified language. |
| `confidence` | Transcription confidence score (0-1). |
| `words` | Array of word objects with `start`, `end`, and `confidence`. |
| `segments` | Array of segment objects for sentence-level timestamps. |

**Sources:** [aisuite-js/examples/openai-asr.ts:41-62](), [aisuite-js/tests/providers/deepgram-provider.test.ts:212-248]()

### Provider-Specific Features

#### Deepgram ASR
The `DeepgramASRProvider` supports advanced features like diarization and smart formatting. [aisuite-js/tests/providers/deepgram-provider.test.ts:79-94]()
- **Parameter Translation:** The provider maps `timestamps: true` to Deepgram's `utterances: true`. [aisuite-js/tests/providers/deepgram-provider.test.ts:139-144]()
- **Diarization:** Supports `speaker_labels` and `diarize` flags. [aisuite-js/tests/providers/deepgram-provider.test.ts:154-159]()

#### OpenAI ASR (Whisper)
The `OpenAIProvider` handles Whisper transcription via the same `transcribe` interface. [aisuite-js/tests/providers/openai_asr_provider.test.ts:76-85]()
- **Parameters:** Supports `prompt`, `response_format`, and `temperature`. [aisuite-js/tests/providers/openai_asr_provider.test.ts:41-60]()

**Sources:** [aisuite-js/tests/providers/deepgram-provider.test.ts:131-204](), [aisuite-js/tests/providers/openai_asr_provider.test.ts:14-38]()

## Provider Management

The `Client` class manages the lifecycle and selection of providers based on the `ProviderConfigs` passed during instantiation. [aisuite-js/src/client.ts:20-56]()

### Configuration
```typescript
const client = new Client({
  openai: { apiKey: "sk-..." },
  deepgram: { apiKey: "..." }
});
```

### Utility Methods
- `listProviders()`: Returns an array of configured chat provider names. [aisuite-js/src/client.ts:122-124]()
- `listASRProviders()`: Returns an array of configured ASR provider names. [aisuite-js/src/client.ts:126-128]()
- `isProviderConfigured(name)`: Checks if a specific chat provider is available. [aisuite-js/src/client.ts:130-132]()

**Sources:** [aisuite-js/src/client.ts:122-137](), [aisuite-js/src/types/providers.ts:1-7]()

---

# Page: Type Definitions

# Type Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite-js/examples/.env.example](aisuite-js/examples/.env.example)
- [aisuite-js/examples/groq.ts](aisuite-js/examples/groq.ts)
- [aisuite-js/examples/mistral.ts](aisuite-js/examples/mistral.ts)
- [aisuite-js/src/core/errors.ts](aisuite-js/src/core/errors.ts)
- [aisuite-js/src/providers/groq/adapters.ts](aisuite-js/src/providers/groq/adapters.ts)
- [aisuite-js/src/providers/groq/index.ts](aisuite-js/src/providers/groq/index.ts)
- [aisuite-js/src/types/chat.ts](aisuite-js/src/types/chat.ts)
- [aisuite-js/src/types/common.ts](aisuite-js/src/types/common.ts)
- [aisuite-js/src/types/index.ts](aisuite-js/src/types/index.ts)
- [aisuite-js/src/types/transcription.ts](aisuite-js/src/types/transcription.ts)

</details>



This page documents the TypeScript type definitions and interfaces used throughout the `aisuite-js` library. These types provide compile-time type safety for chat completions, audio transcription, provider configurations, and request/response handling.

## Overview of Type System

The `aisuite-js` library exports a comprehensive set of TypeScript types that define the contract between client code, the unified API surface, and individual provider implementations. The type system is organized into several categories:

*   **Provider Configuration Types**: Define how to initialize and configure different AI providers (OpenAI, Anthropic, Mistral, Groq, Deepgram).
*   **Request/Response Types**: Specify the structure of chat completion and audio transcription requests and their corresponding responses.
*   **Error Types**: Custom error classes for handling provider-specific and configuration errors.
*   **Utility Types**: Helper types for model parsing, request options, and audio buffers.

All types are exported via the main types entry point [aisuite-js/src/types/index.ts:1-5]().

### Type Export Structure

```mermaid
graph TB
    IndexTS["index.ts<br/>Main Export Point"]
    TypesModule["types/index.ts<br/>Type Hub"]
    
    ChatTypes["chat.ts<br/>ChatCompletionRequest<br/>ChatCompletionResponse"]
    ToolTypes["tools.ts<br/>Tool<br/>ToolCall<br/>ToolChoice"]
    CommonTypes["common.ts<br/>RequestOptions<br/>AudioInput"]
    ProviderTypes["providers.ts<br/>ProviderConfigs"]
    AudioTypes["transcription.ts<br/>TranscriptionRequest<br/>TranscriptionResult"]
    
    IndexTS --> TypesModule
    TypesModule --> ChatTypes
    TypesModule --> ToolTypes
    TypesModule --> CommonTypes
    TypesModule --> ProviderTypes
    TypesModule --> AudioTypes
    
    ChatTypes -.-> ToolTypes
```

**Sources**: [aisuite-js/src/types/index.ts:1-5](), [aisuite-js/src/types/chat.ts:64]()

## Core Request & Response Types

### Chat Completion
The `ChatCompletionRequest` [aisuite-js/src/types/chat.ts:9-22]() and `ChatCompletionResponse` [aisuite-js/src/types/chat.ts:24-32]() interfaces follow an OpenAI-compatible structure to ensure interoperability across providers.

| Interface | Key Fields | Description |
|-----------|------------|-------------|
| `ChatMessage` | `role`, `content`, `tool_calls?`, `tool_call_id?` | Represents a single turn in a conversation [aisuite-js/src/types/chat.ts:1-7](). |
| `ChatCompletionRequest` | `model`, `messages`, `tools?`, `stream?`, `temperature?` | The full payload sent to the chat API [aisuite-js/src/types/chat.ts:9-22](). |
| `ChatCompletionResponse` | `id`, `choices`, `usage` | The response returned for non-streaming requests [aisuite-js/src/types/chat.ts:24-32](). |
| `ChatCompletionChunk` | `id`, `choices` (with `delta`) | The structure for streaming updates [aisuite-js/src/types/chat.ts:34-49](). |

**Sources**: [aisuite-js/src/types/chat.ts:1-61]()

### Audio Transcription
The transcription system handles both the request parameters and the rich metadata returned by providers like Deepgram or OpenAI.

| Interface | Description |
|-----------|-------------|
| `TranscriptionRequest` | Includes `model`, `file` (AudioInput), and provider-specific flags like `speaker_labels` [aisuite-js/src/types/transcription.ts:24-34](). |
| `TranscriptionResult` | Contains the full `text`, `language`, and arrays of `Word` and `Segment` objects [aisuite-js/src/types/transcription.ts:16-22](). |
| `Word` | Individual word timing (`start`, `end`) and `confidence` [aisuite-js/src/types/transcription.ts:1-7](). |

**Sources**: [aisuite-js/src/types/transcription.ts:1-34]()

## Code Entity Space Mapping

The following diagrams bridge the gap between natural language concepts and the specific TypeScript entities used in the codebase.

### Chat Completion Flow
This diagram maps the request/response lifecycle to specific interfaces defined in the types directory.

```mermaid
graph LR
    User["User Code"]
    Req["ChatCompletionRequest<br/>(chat.ts:9)"]
    Msg["ChatMessage<br/>(chat.ts:1)"]
    Tools["Tool<br/>(tools.ts)"]
    Res["ChatCompletionResponse<br/>(chat.ts:24)"]
    Usage["Usage<br/>(chat.ts:57)"]

    User -- "provides" --> Req
    Req -- "contains" --> Msg
    Req -- "optional" --> Tools
    Req -- "returns" --> Res
    Res -- "includes" --> Usage
```

**Sources**: [aisuite-js/src/types/chat.ts:1-61](), [aisuite-js/src/types/tools.ts:1-64]()

### Transcription Metadata
This diagram illustrates how the complex response from an ASR (Automatic Speech Recognition) provider is structured into typed entities.

```mermaid
graph TD
    TR["TranscriptionResult<br/>(transcription.ts:16)"]
    W["Word[]<br/>(transcription.ts:1)"]
    S["Segment[]<br/>(transcription.ts:9)"]
    
    TR -- "has many" --> W
    TR -- "has many" --> S
    
    W -- "properties" --> W_text["text: string"]
    W -- "properties" --> W_time["start/end: number"]
    
    S -- "properties" --> S_text["text: string"]
    S -- "properties" --> S_speaker["speaker?: string"]
```

**Sources**: [aisuite-js/src/types/transcription.ts:1-22]()

## Error Handling Types

The library uses a hierarchy of custom error classes derived from `AISuiteError` to provide specific context for failures.

| Class Name | Purpose |
|------------|---------|
| `AISuiteError` | Base class containing `provider`, `code`, and `statusCode` [aisuite-js/src/core/errors.ts:1-11](). |
| `ProviderNotConfiguredError` | Thrown when a requested provider key is missing from the Client config [aisuite-js/src/core/errors.ts:13-23](). |
| `InvalidModelFormatError` | Thrown when the model string does not follow `provider:model` [aisuite-js/src/core/errors.ts:25-33](). |
| `AudioProcessingError` | Thrown during transcription failures [aisuite-js/src/core/errors.ts:41-46](). |
| `UnsupportedParameterError`| Thrown when a provider receives a parameter it cannot handle [aisuite-js/src/core/errors.ts:48-57](). |

**Sources**: [aisuite-js/src/core/errors.ts:1-57]()

## Provider Adapters and Mapping

Each provider (e.g., Groq) implements an adapter pattern to map these internal types to their specific SDK requirements.

For example, the Groq adapter performs the following mappings:
1.  **Request Adaptation**: Strips the `groq:` prefix from the model name and maps standard parameters [aisuite-js/src/providers/groq/adapters.ts:9-19]().
2.  **Response Adaptation**: Wraps the Groq-specific response into the standard `ChatCompletionResponse` interface [aisuite-js/src/providers/groq/adapters.ts:21-40]().
3.  **Stream Adaptation**: Converts Groq stream chunks into `AISuiteChatCompletionChunk` [aisuite-js/src/providers/groq/adapters.ts:42-57]().

**Sources**: [aisuite-js/src/providers/groq/adapters.ts:1-57]()

## Utility Types

*   **RequestOptions**: Standard configuration for the HTTP request layer, including `signal` for aborting requests, `timeout`, and `retries` [aisuite-js/src/types/common.ts:1-6]().
*   **AudioInput**: A union type allowing audio to be provided as a `string` (file path/URL), `Buffer`, or `Uint8Array` [aisuite-js/src/types/common.ts:8]().

**Sources**: [aisuite-js/src/types/common.ts:1-8]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aisuite/providers/nebius_provider.py](aisuite/providers/nebius_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [examples/client.ipynb](examples/client.ipynb)
- [examples/llm_reasoning.ipynb](examples/llm_reasoning.ipynb)
- [tests/providers/test_nebius_provider.py](tests/providers/test_nebius_provider.py)

</details>



This page provides an overview of practical examples demonstrating aisuite capabilities. The examples are organized into separate subsections covering different use cases, from basic chat completions to autonomous agents and MCP integration. All examples follow consistent patterns using the `aisuite.Client` interface.

For detailed walkthroughs of specific scenarios, refer to the subsections:
- **[Multi-Provider Chat Comparison](#11.1)** — Show how to compare responses from multiple LLM providers using the same prompt
- **[Tool Calling Examples](#11.2)** — Demonstrate various tool calling patterns including weather API, calculator, and custom functions
- **[MCP Server Integration](#11.3)** — Show real-world MCP integration examples with filesystem, Context7, and Exa servers
- **[Audio Transcription Examples](#11.4)** — Demonstrate audio transcription across different providers with various audio formats
- **[Agent Examples](#11.5)** — Show agent-based examples including stock market tracker, recipe assistant, and world weather dashboard using the Agents API
- **[RAG Applications](#11.6)** — Show document Q&A and RAG patterns using aisuite with embeddings and vector databases

## Basic Usage Pattern

All aisuite examples follow a standard workflow that abstracts away provider-specific details:

**Standard Example Flow**
```mermaid
graph LR
    Import["import aisuite"] --> CreateClient["client = ai.Client()"]
    CreateClient --> PrepareMessages["messages = [...]"]
    PrepareMessages --> SelectModel["model = 'provider:model'"]
    SelectModel --> CallAPI["client.chat.completions.create()"]
    CallAPI --> ProcessResponse["response.choices[0].message.content"]
```

Sources: [examples/client.ipynb:31-90](), [examples/llm_reasoning.ipynb:42-99]()

## Example Notebooks Overview

The repository includes several Jupyter notebooks and scripts demonstrating different capabilities. Each example includes environment setup, API configuration, and executable code.

**Example Files in Repository**
```mermaid
graph TB
    subgraph "examples/"
        ClientNB["client.ipynb<br/>Basic chat with 13+ providers"]
        ReasoningNB["llm_reasoning.ipynb<br/>Multi-provider comparison"]
        ASRNB["asr_example.ipynb<br/>Audio Transcription"]
        ToolsNB["tool_calling_abstraction.ipynb<br/>Function calling & max_turns"]
        MCPNB["mcp_tools_example.ipynb<br/>MCP Server usage"]
    end
    
    subgraph "Capabilities"
        ClientNB --> ChatBasics["Chat completions<br/>Provider formats"]
        ReasoningNB --> Comparison["Side-by-side evaluation<br/>Execution timing"]
        ASRNB --> Transcription["Speech-to-Text<br/>OpenAI/Deepgram/Google"]
        ToolsNB --> Automation["Automatic tool loops<br/>max_turns parameter"]
        MCPNB --> Protocol["Model Context Protocol<br/>External tool servers"]
    end
```

Sources: [examples/client.ipynb:11-17](), [examples/llm_reasoning.ipynb:8-14](), [examples/asr_example.ipynb:8-13](), [docs/agents-quickstart.md:7-35]()

### Supported Provider Formats

All examples use the `"provider:model"` string format for model specification. The table below shows the format for each provider:

| Provider | Model Format | Example from client.ipynb |
|----------|--------------|---------------------------|
| Anthropic | `anthropic:model-name` | `anthropic:claude-3-5-sonnet-20240620` |
| AWS Bedrock | `aws:model-name:version` | `aws:meta.llama3-1-8b-instruct-v1:0` |
| Azure | `azure:deployment-name` | `azure:aisuite-mistral-large-2407` |
| HuggingFace | `huggingface:model-path` | `huggingface:mistralai/Mistral-7B-Instruct-v0.3` |
| Groq | `groq:model-name` | `groq:llama3-8b-8192` |
| Ollama | `ollama:model-name` | `ollama:phi3:mini` |
| Mistral | `mistral:model-name` | `mistral:open-mistral-7b` |
| OpenAI | `openai:model-name` | `openai:gpt-3.5-turbo` |
| Google | `google:model-name` | `google:gemini-1.5-flash` |
| Deepgram | `deepgram:model-name` | `deepgram:nova-2` |

Sources: [examples/client.ipynb:92-257](), [examples/asr_example.ipynb:71-76]()

## Common Patterns Across Examples

### Environment Configuration Pattern

Examples use a standard environment configuration function to load API keys from `.env` files or apply them at runtime:

**Environment Setup Flow**
```mermaid
graph LR
    LoadDotenv["load_dotenv(find_dotenv())"] --> CheckEnv["Check environment variables"]
    CheckEnv --> SetAdditional["Set additional keys if needed"]
    SetAdditional --> InitClient["Initialize aisuite.Client()"]
```

The pattern from [examples/client.ipynb:44-68]() shows:
- Line 51: Call `load_dotenv(find_dotenv())` to load `.env` file.
- Lines 54-56: Apply additional environment variables from dictionary.
- Lines 59-65: Define provider API keys (`GROQ_API_KEY`, `AWS_ACCESS_KEY_ID`, etc.).

Sources: [examples/client.ipynb:44-68](), [examples/llm_reasoning.ipynb:42-47](), [examples/asr_example.ipynb:27-39]()

### Agent and Tooling Patterns

For more complex tasks, aisuite provides a `Runner` and `Agent` abstraction to handle multi-turn interactions and tool execution automatically.

**Agent Execution Pattern**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'What changed in the last commit?'"]
    end

    subgraph "Code Entity Space"
        AgentObj["aisuite.Agent"]
        RunnerObj["aisuite.Runner"]
        FileToolkit["aisuite.toolkits.files()"]
        GitToolkit["aisuite.toolkits.git()"]
    end

    UserPrompt --> RunnerObj
    AgentObj --> RunnerObj
    FileToolkit --> AgentObj
    GitToolkit --> AgentObj
    RunnerObj --> FinalOutput["result.final_output"]
```

The implementation in [README.md:141-154]() demonstrates:
- Lines 145-150: Defining an `Agent` with specific `instructions` and `tools`.
- Line 149: Using built-in toolkits like `ai.toolkits.files()` and `ai.toolkits.git()`.
- Line 152: Executing the agent via `Runner.run(agent, prompt)`.

Sources: [README.md:141-154](), [docs/agents-quickstart.md:69-86]()

### Audio Transcription Pattern

Audio examples demonstrate a unified interface for speech-to-text across OpenAI, Deepgram, and Google.

**ASR Code Pattern**
```mermaid
graph LR
    AudioFile["'speech.mp3'"] --> CreateCall["client.audio.transcriptions.create()"]
    CreateCall --> ModelParam["model='deepgram:nova-2'"]
    ModelParam --> ResultObj["aisuite.framework.message.TranscriptionResult"]
    ResultObj --> TextOutput["result.text"]
```

The code from [examples/asr_example.ipynb:55-82]() shows:
- Lines 55-59: Transcribing using `openai:whisper-1`.
- Lines 71-76: Transcribing the same file using `deepgram:nova-2` with identical syntax.
- Line 60: Checking if the result is an instance of `TranscriptionResult`.

Sources: [examples/asr_example.ipynb:55-82](), [examples/asr_example.ipynb:23-23]()

## Conclusion

The examples provided in aisuite demonstrate how to use the library to interact with multiple LLM and ASR providers through a consistent interface. These examples cover basic usage, multi-provider comparisons, tool calling, and autonomous agents.

By following these examples, you can:
1. Quickly integrate any supported provider into your application.
2. Build complex agentic workflows with automatic tool execution.
3. Compare model performance and reasoning capabilities side-by-side.
4. Implement cross-provider audio transcription.

For more details, see the specific child pages for [Multi-Provider Chat Comparison](#11.1), [Tool Calling Examples](#11.2), [MCP Server Integration](#11.3), [Audio Transcription Examples](#11.4), [Agent Examples](#11.5), and [RAG Applications](#11.6).

Sources: [README.md:29-45](), [docs/agents-quickstart.md:1-20](), [examples/client.ipynb:11-17]()

---

# Page: Multi-Provider Chat Comparison

# Multi-Provider Chat Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/providers/nebius_provider.py](aisuite/providers/nebius_provider.py)
- [examples/AISuiteDemo.ipynb](examples/AISuiteDemo.ipynb)
- [examples/client.ipynb](examples/client.ipynb)
- [examples/llm_reasoning.ipynb](examples/llm_reasoning.ipynb)
- [tests/providers/test_nebius_provider.py](tests/providers/test_nebius_provider.py)

</details>



## Purpose and Scope

This document demonstrates how to compare responses from multiple LLM providers using the same prompt. `aisuite`'s unified interface makes it straightforward to query multiple providers in parallel, collect their responses, measure execution times, and analyze differences in output quality, speed, and reasoning capabilities.

This comparison pattern is useful for:
- Evaluating model performance across providers.
- Identifying the best model for specific tasks.
- Benchmarking response quality and latency.
- Understanding differences in reasoning capabilities and tokenization quirks.

For general chat completions usage, see page 4. For tool calling functionality, see page 6.

## Multi-Provider Comparison Pattern

The key pattern for comparing multiple providers is to iterate through a list of model identifiers, calling each with the same messages and collecting results.

### Comparison Logic Flow

The following diagram illustrates how the comparison logic bridges high-level requirements to the `aisuite.Client` [aisuite/client.py:10-12]() and the underlying `Provider` [aisuite/provider.py:5-7]() implementations.

**Comparison Logic to Code Entity Mapping**
```mermaid
sequenceDiagram
    participant App as "Comparison Script"
    participant Client as "aisuite.Client"
    participant Factory as "ProviderFactory"
    participant Provider as "BaseProvider (e.g. NebiusProvider)"
    
    App->>App: Define model list (e.g., "groq:llama3-8b-8192")
    App->>App: Prepare shared messages list
    
    loop For each model_string
        App->>Client: chat.completions.create(model=model_string, messages=messages)
        Client->>Factory: get_provider(provider_name)
        Factory-->>Client: provider_instance
        Client->>Provider: chat_completions_create(model, messages)
        Provider-->>Client: <OpenAI Compliant Response>
        Client-->>App: response.choices[0].message.content
        App->>App: Calculate execution_time
    end
```
Sources: [aisuite/providers/nebius_provider.py:9-31](), [examples/llm_reasoning.ipynb:77-99]()

### Basic Comparison Setup

Initialize the client and define the list of providers to compare. Note that models are specified using the `provider:model` format.

```python
import aisuite as ai
import time
import os

client = ai.Client()

# Define models to compare
llms = [
    "anthropic:claude-3-5-sonnet-20240620",
    "aws:meta.llama3-1-8b-instruct-v1:0",
    "groq:llama3-8b-8192",
    "groq:llama3-70b-8192",
    "huggingface:mistralai/Mistral-7B-Instruct-v0.3",
    "openai:gpt-3.5-turbo",
    "nebius:meta-llama/Meta-Llama-3.1-70B-Instruct" # Example of a provider using the OpenAI-compatible bridge
]

# Single set of messages used for all providers
messages = [
    {"role": "user", "content": "Tell me a joke about Captain Jack Sparrow"},
]
```
Sources: [examples/llm_reasoning.ipynb:59-86](), [aisuite/providers/nebius_provider.py:26-31]()

### Comparison Function Implementation

The `compare_llm` function iterates through providers, measures execution time using `time.time()`, and collects responses from the `response.choices[0].message.content` attribute.

```python
def compare_llm(messages):
    execution_times = []
    responses = []
    
    for llm in llms:
        start_time = time.time()
        # The Client handles routing to the correct provider implementation
        response = client.chat.completions.create(model=llm, messages=messages)
        end_time = time.time()
        
        execution_time = end_time - start_time
        responses.append(response.choices[0].message.content.strip())
        execution_times.append(execution_time)
        
        print(f"{llm} - {execution_time:.2f} seconds: {response.choices[0].message.content.strip()}")
    
    return responses, execution_times
```
Sources: [examples/llm_reasoning.ipynb:88-99](), [aisuite/providers/nebius_provider.py:26-31]()

## Displaying Comparison Results

Format the collected data into a readable table using `pandas` for easy analysis.

```python
import pandas as pd

def display_results(llms, execution_times, responses):
    data = {
        'Provider:Model Name': llms,
        'Execution Time (s)': execution_times,
        'Model Response': responses
    }
    
    df = pd.DataFrame(data)
    df.index = df.index + 1
    # Center alignment for better readability in notebooks
    styled_df = df.style.set_table_styles(
        [{'selector': 'th', 'props': [('text-align', 'center')]}, 
         {'selector': 'td', 'props': [('text-align', 'center')]}]
    ).set_properties(**{'text-align': 'center'})
    
    return styled_df
```
Sources: [examples/llm_reasoning.ipynb:131-148]()

## Example Comparison Tasks

### Reasoning Challenge: The Reversal Curse
Tests if models can reverse relationships (e.g., if A is B's mother, who is A's son?).
```python
# Forward query
res1, times1 = compare_llm([{"role": "user", "content": "Who is Tom Cruise's mother?"}])
# Reverse query
res2, times2 = compare_llm([{"role": "user", "content": "Who is Mary Lee Pfeiffer's son?"}])
```
Sources: [examples/llm_reasoning.ipynb:117-121](), [examples/llm_reasoning.ipynb:167-171]()

### Tokenization Challenge: Character Counting
Tests character-level awareness, which is often difficult for subword tokenizers.
```python
messages = [{"role": "user", "content": "How many r's in the word strawberry?"}]
responses, times = compare_llm(messages)
```
Sources: [examples/llm_reasoning.ipynb:199-203]()

### Numerical Reasoning: Decimal Comparison
Tests if models treat decimals as numbers or version strings (e.g., 9.11 vs 9.9).
```python
messages = [{"role": "user", "content": "Which number is bigger, 9.11 or 9.9?"}]
responses, times = compare_llm(messages)
```
Sources: [examples/llm_reasoning.ipynb:231-235]()

## Implementation Architecture

The comparison relies on the `Client`'s ability to dynamically load providers and normalize their outputs.

**Data Flow: From Comparison Loop to Provider Response**
```mermaid
graph TD
    subgraph "Application Space"
        Loop["compare_llm loop"]
    end

    subgraph "Code Entity Space (aisuite)"
        Client["Client.chat.completions.create()"]
        Provider["NebiusProvider / AnthropicProvider / etc."]
        Response["OpenAI-like Response Object"]
    end

    subgraph "External API Space"
        API["Provider REST API"]
    end

    Loop -->|model='provider:model'| Client
    Client -->|chat_completions_create| Provider
    Provider -->|HTTP Request| API
    API -->|JSON Response| Provider
    Provider -->|Normalize| Response
    Response -->|content| Loop
```
Sources: [aisuite/providers/nebius_provider.py:9-31](), [examples/client.ipynb:14-16]()

## Provider Comparison Matrix

| Provider | Typical Model String | Configuration Requirement |
|----------|----------------------|---------------------------|
| **Anthropic** | `anthropic:claude-3-5-sonnet-20240620` | `ANTHROPIC_API_KEY` |
| **AWS Bedrock** | `aws:meta.llama3-1-8b-instruct-v1:0` | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` |
| **Groq** | `groq:llama3-8b-8192` | `GROQ_API_KEY` |
| **Nebius** | `nebius:meta-llama/Meta-Llama-3.1-70B` | `NEBIUS_API_KEY` |
| **OpenAI** | `openai:gpt-3.5-turbo` | `OPENAI_API_KEY` |
| **Azure** | `azure:<deployment_name>` | `AZURE_API_KEY`, `base_url` via `client.configure()` |

Sources: [examples/client.ipynb:59-65](), [examples/client.ipynb:128-132](), [aisuite/providers/nebius_provider.py:16-24]()

## Best Practices for Comparison

1.  **Environment Isolation**: Use `dotenv` to manage keys for multiple providers simultaneously [examples/llm_reasoning.ipynb:45-47]().
2.  **Temperature Consistency**: When comparing reasoning, set `temperature=0` to reduce variance [examples/client.ipynb:196]().
3.  **Error Handling**: Wrap `client.chat.completions.create` in try-except blocks as different providers have different rate limits and uptime.
4.  **Provider Specific Config**: Use `client.configure()` for providers like Azure that require specific base URLs or API versions [examples/client.ipynb:128-131]().

---

# Page: Tool Calling Examples

# Tool Calling Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/framework/choice.py](aisuite/framework/choice.py)
- [aisuite/framework/provider_interface.py](aisuite/framework/provider_interface.py)
- [examples/DeepseekPost.ipynb](examples/DeepseekPost.ipynb)
- [examples/aisuite_tool_abstraction.ipynb](examples/aisuite_tool_abstraction.ipynb)
- [examples/tool_calling_abstraction.ipynb](examples/tool_calling_abstraction.ipynb)
- [tests/providers/test_azure_provider.py](tests/providers/test_azure_provider.py)
- [tests/utils/test_tool_manager.py](tests/utils/test_tool_manager.py)

</details>



This page provides practical examples and technical details for implementing tool calling using `aisuite`. Tool calling allows Large Language Models (LLMs) to interact with external code, APIs, and data sources by generating structured arguments for predefined functions.

## 1. Overview

`aisuite` provides a unified interface for tool calling across multiple providers (OpenAI, Anthropic, etc.). It supports two primary modes:
1.  **Automatic Multi-Turn**: The client automatically executes the tool functions and feeds the results back to the LLM until a final answer is reached or a turn limit is hit.
2.  **Manual Handling**: The developer receives the tool call request from the LLM and manually manages execution and subsequent model calls.

### Tool Calling Architecture

The diagram below illustrates how `aisuite` bridges the gap between natural language requests and Python function execution.

**Natural Language to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., 'Will it rain?')"]
        LLMOutput["Final Assistant Response"]
    end
    
    subgraph "aisuite.Client Logic"
        ChatCreate["Client.chat.completions.create()"]
        ToolManager["aisuite.utils.tools.Tools"]
        TurnLoop["Multi-turn Loop (max_turns)"]
    end
    
    subgraph "Code Entity Space"
        PythonFunc["Python Function (e.g., will_it_rain)"]
        TypeHints["Type Annotations & Docstrings"]
        PydanticModel["Pydantic BaseModel (optional)"]
    end
    
    UserPrompt --> ChatCreate
    ChatCreate --> ToolManager
    ToolManager -.->|"Infers Schema"| TypeHints
    ToolManager -.->|"Validates Args"| PydanticModel
    TurnLoop -->|"Executes"| PythonFunc
    PythonFunc -->|"Returns result"| TurnLoop
    TurnLoop --> LLMOutput
```
Sources: [aisuite/utils/tools.py:4-10](), [examples/aisuite_tool_abstraction.ipynb:98-100]()

---

## 2. Automatic Tool Calling Example

The most common pattern in `aisuite` is passing Python functions directly to the `tools` parameter. `aisuite` uses reflection to inspect the function's signature and docstring to generate the JSON schema required by LLM providers.

### 2.1 Implementation

In this example, we define two tools: `get_current_temperature` and `is_it_raining`.

```python
import aisuite as ai
import os

# Enable multi-turn execution
os.environ['ALLOW_MULTI_TURN'] = 'true'
client = ai.Client()

def get_current_temperature(location: str, unit: str = "Fahrenheit"):
    """Get the current temperature for a location."""
    return "70"

def is_it_raining(location: str):
    """Check if it's raining at a location."""
    return "yes"

messages = [{"role": "user", "content": "Plan a picnic in SF. Check weather."}]

# aisuite handles the back-and-forth automatically
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=messages,
    tools=[get_current_temperature, is_it_raining],
    max_turns=4
)

print(response.choices[0].message.content)
```
Sources: [examples/aisuite_tool_abstraction.ipynb:34-48](), [examples/aisuite_tool_abstraction.ipynb:98-100](), [examples/aisuite_tool_abstraction.ipynb:17-17]()

### 2.2 Data Flow for Multi-Turn Execution

The following sequence diagram shows the internal data flow during an automatic multi-turn request.

**Multi-Turn Execution Flow**
```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Client as "aisuite.Client"
    participant TM as "aisuite.utils.tools.Tools"
    participant LLM as "LLM Provider (e.g., OpenAI)"

    App->>Client: create(tools=[func], max_turns=4)
    Client->>TM: tools() -> generate JSON schema
    Client->>LLM: Send prompt + tool schemas
    LLM-->>Client: finish_reason="tool_calls"
    
    loop until finish_reason="stop" OR max_turns reached
        Client->>TM: execute_tool(tool_call)
        TM->>TM: Validate arguments via Pydantic
        TM->>TM: Call Python Function
        TM-->>Client: Return tool result message
        Client->>LLM: Send tool results
        LLM-->>Client: Next response (more calls or final text)
    end
    
    Client-->>App: Final ChatCompletionResponse
```
Sources: [aisuite/framework/choice.py:7-15](), [tests/utils/test_tool_manager.py:124-134](), [examples/aisuite_tool_abstraction.ipynb:81-93]()

---

## 3. Manual Tool Calling Example

For developers who need granular control over the execution flow (e.g., for human-in-the-loop approvals), `aisuite` allows manual processing of tool calls.

### 3.1 Processing Tool Calls Manually

This pattern mimics the standard OpenAI SDK flow but remains provider-agnostic via `aisuite`.

```python
import json
from aisuite import Client

client = Client()
tools_spec = [{
    "type": "function",
    "function": {
        "name": "will_it_rain",
        "parameters": {
            "type": "object",
            "properties": {"location": {"type": "string"}},
            "required": ["location"]
        }
    }
}]

messages = [{"role": "user", "content": "Will it rain in London?"}]
response = client.chat.completions.create(
    model="openai:gpt-4o", 
    messages=messages, 
    tools=tools_spec
)

if response.choices[0].message.tool_calls:
    tool_call = response.choices[0].message.tool_calls[0]
    # Execute logic manually
    result = "YES" 
    
    # Append the assistant's tool call message
    messages.append(response.choices[0].message)
    # Append the tool result message
    messages.append({
        "role": "tool", 
        "tool_call_id": tool_call.id, 
        "content": result
    })
    
    # Call the model again with the results
    final_response = client.chat.completions.create(
        model="gpt-4o", 
        messages=messages
    )
```
Sources: [examples/tool_calling_abstraction.ipynb:162-175](), [examples/tool_calling_abstraction.ipynb:88-108]()

---

## 4. Advanced Tool Management

### 4.1 Schema Inference and Validation
The `Tools` manager class (found in `aisuite/utils/tools.py`) is responsible for converting Python functions into LLM-readable schemas. It supports:
- **Type Annotations**: Mandatory for parameter inference. [tests/utils/test_tool_manager.py:119-122]()
- **Pydantic Models**: For complex validation. [tests/utils/test_tool_manager.py:14-21]()
- **Enums**: Supported for restricted string options. [tests/utils/test_tool_manager.py:9-11]()

### 4.2 Tracking Intermediate Messages
In automatic mode, `aisuite` stores all intermediate tool calls and responses in the `intermediate_messages` list of the `Choice` object. This is essential for debugging or logging the chain of thought.

```python
# Accessing the history of the turn
for msg in response.choices[0].intermediate_messages:
    print(f"Role: {msg.role}, Tool Calls: {msg.tool_calls}")
```
Sources: [aisuite/framework/choice.py:15-15](), [examples/aisuite_tool_abstraction.ipynb:132-142]()

### 4.3 Provider Support Table

| Feature | OpenAI | Anthropic | Azure | DeepSeek |
| :--- | :--- | :--- | :--- | :--- |
| **Native Tool Calls** | Supported | Supported | Supported | Supported |
| **Message Conversion** | `OpenAICompliant` | `AnthropicConverter` | `AzureMessageConverter` | `OpenAICompliant` |
| **Multi-turn Support** | Yes | Yes | Yes | Yes |

Sources: [tests/providers/test_azure_provider.py:54-76](), [examples/DeepseekPost.ipynb:65-67]()

---
Sources:
- `aisuite/framework/choice.py`
- `aisuite/utils/tools.py`
- `examples/aisuite_tool_abstraction.ipynb`
- `examples/tool_calling_abstraction.ipynb`
- `tests/utils/test_tool_manager.py`
- `tests/providers/test_azure_provider.py`

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [examples/mcp_tools_example.ipynb](examples/mcp_tools_example.ipynb)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/__init__.py](tests/mcp/__init__.py)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_e2e.py](tests/mcp/test_e2e.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)

</details>



This page demonstrates real-world examples of integrating Model Context Protocol (MCP) servers with aisuite. It shows practical patterns for using both stdio-based and HTTP-based MCP servers, including filesystem operations, library documentation retrieval, web search, and code context search.

For conceptual information about MCP, see [MCP Overview](#7.1). For detailed configuration options, see [MCP Configuration](#7.2). For transport-specific details, see [stdio Transport](#7.3) and [HTTP Transport](#7.4).

---

## Overview

This page covers three real MCP servers that can be used immediately:

| Server | Transport | Purpose | Authentication |
|--------|-----------|---------|----------------|
| **Filesystem** | stdio | Local file operations (read, write, list) | None (local process) |
| **Context7** | HTTP | Library documentation lookup | Optional (higher rate limits) |
| **Exa** | HTTP | Web search and code context search | Required (`EXA_API_KEY`) |

All examples use the automatic multi-turn execution pattern with `max_turns` to allow the LLM to iteratively call tools until the task is complete.

Sources: [tests/mcp/test_http_llm_e2e.py:1-37](), [tests/mcp/README.md:135-149]()

---

## Example 1: Filesystem MCP Server (stdio)

The filesystem MCP server runs as a local subprocess and provides tools for reading, writing, and listing files.

### Basic Setup

```python
import aisuite as ai

# Initialize client
client = ai.Client()

# Define MCP configuration for filesystem access
filesystem_config = {
    "type": "mcp",
    "name": "filesystem",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/docs"],
    "allowed_tools": ["read_file", "list_directory"]  # Optional: restrict tools
}

# Use with LLM
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[
        {
            "role": "user",
            "content": "List all Python files in the current directory and summarize their contents."
        }
    ],
    tools=[filesystem_config],
    max_turns=5
)

print(response.choices[0].message.content)
```

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Client as "aisuite.Client"
    participant MCPClient as "aisuite.mcp.client.MCPClient"
    participant Process as "npx subprocess"
    participant LLM as "OpenAI API"

    User->>Client: "chat.completions.create()"<br/>with filesystem config
    Client->>MCPClient: "MCPClient.from_config()"
    MCPClient->>Process: "Start subprocess"<br/>npx @mcp/server-filesystem
    Process-->>MCPClient: "stdio connection"
    MCPClient->>Process: "MCP initialize handshake"
    Process-->>MCPClient: "list of tools"<br/>(read_file, write_file, etc.)
    
    Client->>LLM: "Initial request"<br/>with tool schemas
    LLM-->>Client: "tool_calls"<br/>[list_directory]
    Client->>MCPClient: "call_tool(list_directory)"
    MCPClient->>Process: "MCP tool call"
    Process-->>MCPClient: "file list"
    MCPClient-->>Client: "tool result"
    
    Client->>LLM: "Continue with result"<br/>file list included
    LLM-->>Client: "tool_calls"<br/>[read_file, read_file, ...]
    Client->>MCPClient: "call_tool(read_file)"
    MCPClient->>Process: "MCP tool call"
    Process-->>MCPClient: "file contents"
    MCPClient-->>Client: "tool result"
    
    Client->>LLM: "Continue with results"
    LLM-->>Client: "Final answer"<br/>with summary
    Client-->>User: "response"
```

Sources: [aisuite/mcp/client.py:42-57](), [aisuite/mcp/client.py:274-305](), [tests/mcp/test_llm_e2e.py:51-77]()

### Using MCPClient Directly

```python
from aisuite.mcp import MCPClient
import aisuite as ai

# Create MCP client explicitly for more control
mcp = MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/docs"],
    name="filesystem"
)

# Get tools
filesystem_tools = mcp.get_callable_tools(
    allowed_tools=["read_file", "list_directory"],
    use_tool_prefix=True  # Tools will be named "filesystem__read_file"
)

# Use with aisuite
client = ai.Client()
response = client.chat.completions.create(
    model="anthropic:claude-sonnet-4-5",
    messages=[{"role": "user", "content": "What's in README.md?"}],
    tools=filesystem_tools,
    max_turns=3
)

# Clean up
mcp.close()
```

Sources: [aisuite/mcp/client.py:67-135](), [aisuite/mcp/client.py:545-593](), [examples/mcp_config_dict_example.py:174-194]()

---

## Example 2: Context7 Library Documentation (HTTP)

Context7 provides an HTTP-based MCP server for accessing Python library documentation. It requires no authentication for basic usage.

### Basic Usage

```python
import aisuite as ai

client = ai.Client()

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[
        {
            "role": "user",
            "content": 'Look up the documentation for the "requests" library and tell me about its main features.'
        }
    ],
    tools=[
        {
            "type": "mcp",
            "name": "context7",
            "server_url": "https://mcp.context7.com/mcp",
            "allowed_tools": ["resolve-library-id", "get-library-docs"],
            "timeout": 90.0  # Documentation fetching can be slow
        }
    ],
    max_turns=5
)

print(response.choices[0].message.content)
```

### Multi-Step Tool Execution

Context7 requires two tool calls: first resolve the library name to an ID, then fetch documentation using that ID.

```mermaid
graph TB
    User["User Query:<br/>Get docs for 'requests'"]
    LLM1["LLM Turn 1:<br/>Calls resolve-library-id"]
    Tool1["resolve-library-id<br/>(requests)"]
    Result1["Library ID:<br/>'python-requests-2.31.0'"]
    
    LLM2["LLM Turn 2:<br/>Calls get-library-docs"]
    Tool2["get-library-docs<br/>(python-requests-2.31.0)"]
    Result2["Documentation content"]
    
    LLM3["LLM Turn 3:<br/>Synthesizes answer"]
    Output["Response:<br/>Summarized features"]
    
    User --> LLM1
    LLM1 --> Tool1
    Tool1 --> Result1
    Result1 --> LLM2
    LLM2 --> Tool2
    Tool2 --> Result2
    Result2 --> LLM3
    LLM3 --> Output
```

Sources: [tests/mcp/test_http_llm_e2e.py:62-129](), [tests/mcp/README.md:138-142]()

---

## Example 3: Exa Web Search (HTTP)

Exa provides web search and code context search capabilities via HTTP MCP. Requires authentication.

### Web Search

```python
import os
import aisuite as ai

client = ai.Client()
exa_api_key = os.getenv("EXA_API_KEY")  # Required

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[
        {
            "role": "user",
            "content": "Search for recent Python 3.12 features and summarize the top results."
        }
    ],
    tools=[
        {
            "type": "mcp",
            "name": "exa",
            "server_url": "https://mcp.exa.ai/mcp",
            "headers": {"Authorization": f"Bearer {exa_api_key}"},
            "allowed_tools": ["web_search_exa"],
            "timeout": 60.0
        }
    ],
    max_turns=3
)

print(response.choices[0].message.content)
```

### Available Exa Tools

| Tool Name | Purpose | Input Parameters |
|-----------|---------|------------------|
| `web_search_exa` | General web search | `query` (string), `num_results` (int, optional) |
| `get_code_context_exa` | Search code repositories and documentation | `query` (string), `language` (string, optional) |

Sources: [tests/mcp/test_http_llm_e2e.py:362-440](), [tests/mcp/README.md:144-148]()

---

## Example 4: Mixing MCP Tools with Python Functions

MCP tools can be combined seamlessly with regular Python functions in the same tool list.

### Combined Tool Usage

```python
import aisuite as ai
from datetime import datetime

# Define a Python function
def get_current_year() -> str:
    """Get the current year."""
    return str(datetime.now().year)

# Mix with MCP tools
client = ai.Client()
exa_api_key = os.getenv("EXA_API_KEY")

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[
        {
            "role": "user",
            "content": "Get the current year, then search for major tech events from that year."
        }
    ],
    tools=[
        get_current_year,  # Python function
        {
            "type": "mcp",
            "name": "exa",
            "server_url": "https://mcp.exa.ai/mcp",
            "headers": {"Authorization": f"Bearer {exa_api_key}"},
            "allowed_tools": ["web_search_exa"]
        }  # MCP server
    ],
    max_turns=4
)
```

### Execution Pattern

```mermaid
sequenceDiagram
    participant LLM
    participant Tools as "aisuite.mcp.tool_wrapper.create_mcp_tool_wrapper"
    participant PyFunc as "get_current_year()"
    participant MCP as "Exa MCP Server"

    LLM->>Tools: "Call get_current_year"
    Tools->>PyFunc: "Execute Python function"
    PyFunc-->>Tools: "2024"
    Tools-->>LLM: "Tool result: 2024"
    
    LLM->>Tools: "Call web_search_exa"<br/>query="tech events 2024"
    Tools->>MCP: "HTTP POST /mcp"<br/>tools/call
    MCP-->>Tools: "Search results"
    Tools-->>LLM: "Tool result: [articles]"
    
    LLM-->>LLM: "Synthesize final answer"
```

Sources: [tests/mcp/test_http_llm_e2e.py:441-488](), [tests/mcp/test_http_llm_e2e.py:130-173](), [aisuite/mcp/client.py:30]()

---

## Example 5: Multiple MCP Servers

Multiple MCP servers can be used simultaneously in a single chat completion request. Use `use_tool_prefix` to avoid name collisions.

### Tool Name Prefixing

```python
from aisuite.mcp import MCPClient
import aisuite as ai

client = ai.Client()

# Create MCP clients with prefixes
exa_mcp = MCPClient(
    server_url="https://mcp.exa.ai/mcp",
    headers={"Authorization": f"Bearer {os.getenv('EXA_API_KEY')}"},
    name="exa"
)

context7_mcp = MCPClient(
    server_url="https://mcp.context7.com/mcp",
    name="context7"
)

# Get tools with prefixes
exa_tools = exa_mcp.get_callable_tools(use_tool_prefix=True)
# Tools: "exa__web_search_exa", "exa__get_code_context_exa"

context7_tools = context7_mcp.get_callable_tools(use_tool_prefix=True)
# Tools: "context7__resolve-library-id", "context7__get-library-docs"

# Use together
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "Search for Python patterns and documentation."}],
    tools=exa_tools + context7_tools,
    max_turns=5
)

# Cleanup
exa_mcp.close()
context7_mcp.close()
```

Sources: [aisuite/mcp/client.py:545-593](), [examples/mcp_config_dict_example.py:65-101](), [aisuite/mcp/config.py:32]()

---

## Configuration Reference

### stdio MCP Configuration

```python
stdio_config = {
    "type": "mcp",                    # Required
    "name": "filesystem",             # Required
    "command": "npx",                 # Required
    "args": [                         # Required
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/path/to/directory"
    ],
    "env": { "NODE_ENV": "production" }, # Optional
    "allowed_tools": ["read_file"],      # Optional
    "use_tool_prefix": False             # Optional
}
```

### HTTP MCP Configuration

```python
http_config = {
    "type": "mcp",                    # Required
    "name": "exa",                    # Required
    "server_url": "https://mcp.exa.ai/mcp",  # Required
    "headers": {                      # Optional
        "Authorization": "Bearer token"
    },
    "timeout": 60.0,                  # Optional
    "allowed_tools": ["web_search_exa"], # Optional
    "use_tool_prefix": True           # Optional
}
```

Sources: [aisuite/mcp/config.py:11-40](), [aisuite/mcp/config.py:49-185](), [aisuite/mcp/client.py:137-191]()

---

## Complete Example: Research Assistant

Combining multiple MCP servers and Python functions for a research workflow:

```python
import os
import aisuite as ai
from datetime import datetime

def get_timestamp() -> str:
    """Get current timestamp."""
    return datetime.now().isoformat()

# Initialize
client = ai.Client()
exa_api_key = os.getenv("EXA_API_KEY")

# Research workflow
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[
        {
            "role": "user",
            "content": """
            Research async programming in Python:
            1. Search for recent articles about asyncio best practices
            2. Look up the official asyncio documentation
            3. Summarize findings with current timestamp
            """
        }
    ],
    tools=[
        get_timestamp,
        {
            "type": "mcp",
            "name": "exa",
            "server_url": "https://mcp.exa.ai/mcp",
            "headers": {"Authorization": f"Bearer {exa_api_key}"},
            "allowed_tools": ["web_search_exa"]
        },
        {
            "type": "mcp",
            "name": "context7",
            "server_url": "https://mcp.context7.com/mcp",
            "allowed_tools": ["resolve-library-id", "get-library-docs"],
            "timeout": 90.0
        }
    ],
    max_turns=10
)
```

Sources: [tests/mcp/test_http_llm_e2e.py:62-129](), [tests/mcp/test_http_llm_e2e.py:362-440](), [examples/mcp_config_dict_example.py:129-150]()

---

# Page: Audio Transcription Examples

# Audio Transcription Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



## Purpose and Scope

This page provides practical examples demonstrating audio transcription capabilities across different providers in the `aisuite` library. It shows how to transcribe audio files using OpenAI Whisper, Deepgram, and Google Speech providers with various configurations, including both batch and streaming modes.

The examples highlight the unified interface provided by the `Audio` class [aisuite/provider.py:55-60]() and its `Transcription` component [aisuite/provider.py:62-63]().

---

## Basic Transcription Workflow

The following diagram shows how transcription requests flow through the system, bridging the Natural Language Space to the Code Entity Space.

### ASR Request Flow

```mermaid
graph TB
    UserCode["User Application"]
    Client["aisuite.Client"]
    AudioSub["client.audio.transcriptions"]
    
    subgraph "Provider Implementations"
        OpenAIASR["OpenaiProvider<br/>(openai_provider.py)"]
        DeepgramASR["DeepgramProvider<br/>(deepgram_provider.py)"]
        GoogleASR["GoogleProvider<br/>(google_provider.py)"]
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI Whisper API"]
        DeepgramAPI["Deepgram Listen API"]
        GoogleAPI["Google Speech-to-Text"]
    end
    
    TranscriptionResult["TranscriptionResult<br/>(framework/message.py)"]
    
    UserCode -->|"transcriptions.create()"| AudioSub
    AudioSub --> Client
    Client -->|"Dynamic Loading"| OpenAIASR
    Client -->|"Dynamic Loading"| DeepgramASR
    Client -->|"Dynamic Loading"| GoogleASR
    
    OpenAIASR --> OpenAIAPI
    DeepgramASR --> DeepgramAPI
    GoogleASR --> GoogleAPI
    
    OpenAIAPI --> TranscriptionResult
    DeepgramAPI --> TranscriptionResult
    GoogleAPI --> TranscriptionResult
    
    TranscriptionResult --> UserCode
```

**Sources:** [aisuite/providers/openai_provider.py:48-50](), [aisuite/providers/deepgram_provider.py:20-45](), [aisuite/providers/google_provider.py:214-220](), [examples/asr_example.ipynb:55-63]()

---

## Single Provider Transcription

### OpenAI Whisper Example

The simplest transcription uses OpenAI's Whisper model. The `OpenaiProvider` maps these calls to the underlying OpenAI SDK [aisuite/providers/openai_provider.py:62-65]().

```python
# From examples/asr_example.ipynb
client = ai.Client({
    "openai": {"api_key": os.getenv("OPENAI_API_KEY")}
})

result = client.audio.transcriptions.create(
    model="openai:whisper-1",
    file="speech.mp3",
    language="en"
)
print(f"OpenAI: {result.text}")
```

### Deepgram Example with Provider-Specific Features

Deepgram supports additional parameters like `punctuate` and `smart_format` that are automatically handled by the `DeepgramAudio.Transcriptions` class [aisuite/providers/deepgram_provider.py:82-85]().

```python
# From examples/asr_example.ipynb
result = client.audio.transcriptions.create(
    model="deepgram:nova-2",
    file="speech.mp3",
    language="en",
    punctuate=True,
    smart_format=True
)
print(f"Deepgram: {result.text}")
```

**Sources:** [examples/asr_example.ipynb:71-82](), [aisuite/providers/deepgram_provider.py:68-94]()

---

## Multi-Provider Comparison and Mapping

The `ParameterMapper` utility standardizes options across different provider SDKs [aisuite/framework/parameter_mapper.py:12-13]().

### Unified Parameter Mapping

| Unified Option | OpenAI Map | Deepgram Map | Google Map |
|-----------|---------------|----------|---------------|
| `language` | `language` | `language` | `language_code` |
| `include_word_timestamps` | `word` (in granularities) | `utterances` | `enable_word_time_offsets` |
| `enable_automatic_punctuation` | - | `punctuate` | `enable_automatic_punctuation` |
| `enable_speaker_diarization` | - | `diarize` | `enable_speaker_diarization` |

**Sources:** [aisuite/framework/parameter_mapper.py:16-72]()

---

## Streaming Transcription Examples

`aisuite` supports real-time streaming transcription via `create_stream_output`.

### Deepgram Streaming Implementation
The `DeepgramProvider` implements streaming by chunking audio data and using a thread-safe queue to manage interim results [aisuite/providers/deepgram_provider.py:111-164]().

```python
# Asynchronous streaming example
async for chunk in client.audio.transcriptions.create_stream_output(
    model="deepgram:nova-2",
    file="long_audio.wav",
    chunk_size_minutes=1.0
):
    if chunk.is_final:
        print(f"Final: {chunk.text}")
    else:
        print(f"Interim: {chunk.text}")
```

### OpenAI Streaming (GPT-4o-Audio)
OpenAI streaming is handled by iterating over transcript delta events [aisuite/providers/openai_provider.py:180-200]().

**Sources:** [aisuite/providers/deepgram_provider.py:111-205](), [aisuite/providers/openai_provider.py:162-210]()

---

## Response Data Structure

All providers return a unified `TranscriptionResult` or `StreamingTranscriptionChunk` [aisuite/framework/message.py:141-196]().

### Transcription Entity Relationship

```mermaid
classDiagram
    class TranscriptionResult {
        +str text
        +str language
        +float confidence
        +List~Word~ words
        +List~Segment~ segments
    }
    class Word {
        +str word
        +float start
        +float end
        +float confidence
    }
    class Segment {
        +str text
        +float start
        +float end
        +str speaker
    }
    class StreamingTranscriptionChunk {
        +str text
        +bool is_final
        +float confidence
    }
    
    TranscriptionResult *-- Word
    TranscriptionResult *-- Segment
```

**Sources:** [aisuite/framework/message.py:141-218]()

---

## File Handling Patterns

`aisuite` providers support both file paths (strings) and binary stream objects [aisuite/provider.py:71]().

### Audio Payload Preparation
The providers use internal helpers like `_prepare_audio_payload` to ensure data is in the correct format before sending to the API [aisuite/providers/deepgram_provider.py:88](), [aisuite/providers/openai_provider.py:67]().

```python
# 1. Using a file path
result = client.audio.transcriptions.create(
    model="openai:whisper-1", file="path/to/audio.mp3"
)

# 2. Using a binary stream (io.BytesIO)
import io
audio_data = io.BytesIO(b"...") 
result = client.audio.transcriptions.create(
    model="deepgram:nova-2", file=audio_data
)
```

**Sources:** [aisuite/providers/openai_provider.py:74-91](), [aisuite/providers/deepgram_provider.py:106-123]()

---

## Error Handling

Transcription errors are wrapped in a unified `ASRError` [aisuite/provider.py:26]().

```python
from aisuite.provider import ASRError

try:
    result = client.audio.transcriptions.create(
        model="google:chirp",
        file="audio.raw"
    )
except ASRError as e:
    print(f"Transcription failed: {e}")
```

**Sources:** [aisuite/providers/openai_provider.py:156-159](), [aisuite/providers/deepgram_provider.py:108-109](), [aisuite/providers/google_provider.py:260-261]()

---

## Complete Configuration Example

```python
import aisuite as ai
import os

# Initialize client with multiple ASR credentials
client = ai.Client({
    "openai": {"api_key": os.getenv("OPENAI_API_KEY")},
    "deepgram": {"api_key": os.getenv("DEEPGRAM_API_KEY")},
    "google": {
        "project_id": os.getenv("GOOGLE_PROJECT_ID"),
        "region": os.getenv("GOOGLE_REGION"),
        "application_credentials": os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    }
})

# Compare results across providers
audio_file = "meeting_notes.m4a"
models = ["openai:whisper-1", "deepgram:nova-2"]

for model in models:
    res = client.audio.transcriptions.create(model=model, file=audio_file)
    print(f"[{model}] Transcription: {res.text}")
```

**Sources:** [examples/asr_example.ipynb:30-39](), [examples/asr_example.ipynb:55-82]()

---

# Page: Agent Examples

# Agent Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/__init__.py](aisuite/__init__.py)
- [aisuite/agents/context.py](aisuite/agents/context.py)
- [aisuite/agents/runner.py](aisuite/agents/runner.py)
- [aisuite/agents/types.py](aisuite/agents/types.py)
- [examples/agents/movie_buff_assistant.ipynb](examples/agents/movie_buff_assistant.ipynb)
- [examples/agents/simple_agent.py](examples/agents/simple_agent.py)
- [examples/agents/stock_dashboard.html](examples/agents/stock_dashboard.html)
- [examples/agents/stock_market_mini_tracker.ipynb](examples/agents/stock_market_mini_tracker.ipynb)
- [tests/agents/test_agent_integration_flows.py](tests/agents/test_agent_integration_flows.py)
- [tests/agents/test_trace_output.py](tests/agents/test_trace_output.py)

</details>



The `aisuite` Agents API provides a high-level framework for building autonomous, multi-turn AI agents. This page demonstrates how to implement practical agent-based solutions—such as stock trackers, movie assistants, and weather dashboards—using tools, state management, and the `Runner` execution loop.

## Architecture Overview

Agents in `aisuite` are defined declaratively using the `Agent` dataclass [aisuite/agents/types.py:35-45](). They are executed by the `Runner`, which manages the conversation loop, tool execution, and tracing [aisuite/agents/runner.py:33-53]().

### Data Flow and Entity Mapping

The following diagram bridges the gap between natural language tasks and the underlying code entities used to execute them.

**Agent Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'What is the weather in SF?'"]
        TaskGoal["Fetch data -> Analyze -> Save File"]
    end

    subgraph "Code Entity Space"
        AgentObj["Agent Class [aisuite/agents/types.py:35]"]
        RunnerRun["Runner.run_sync() [aisuite/agents/runner.py:74]"]
        ToolFunc["@tool or agent_tool [aisuite/__init__.py:29-30]"]
        MCP["MCPClient [examples/agents/stock_market_mini_tracker.ipynb:41]"]
        RunResult["RunResult [aisuite/agents/types.py:199]"]
    end

    UserPrompt --> RunnerRun
    TaskGoal --> AgentObj
    AgentObj --> RunnerRun
    RunnerRun --> ToolFunc
    ToolFunc --> MCP
    RunnerRun --> RunResult
```
Sources: [aisuite/agents/types.py:35-45](), [aisuite/agents/runner.py:74-92](), [aisuite/agents/types.py:199-216](), [examples/agents/stock_market_mini_tracker.ipynb:41-50]()

---

## 1. Stock Market Mini Tracker
This example demonstrates a multi-step agent that uses Model Context Protocol (MCP) tools to fetch live web data and generate a professional HTML dashboard.

### Implementation Details
The agent utilizes two MCP servers:
1.  **Fetch MCP**: Connects to `mcp-server-fetch` to retrieve stock gainers from Yahoo Finance [examples/agents/stock_market_mini_tracker.ipynb:46]().
2.  **Filesystem MCP**: Uses `@modelcontextprotocol/server-filesystem` to write the generated HTML to the local disk [examples/agents/stock_market_mini_tracker.ipynb:47-50]().

### Execution Logic
The agent is configured with a high `max_turns` (20) to allow for multiple tool iterations (fetching, then writing) [examples/agents/stock_market_mini_tracker.ipynb:151-156]().

| Component | Code Reference | Role |
| :--- | :--- | :--- |
| **Agent Setup** | `ai.Client()` | Initializes the aisuite client [examples/agents/stock_market_mini_tracker.ipynb:148](). |
| **Tool Loading** | `get_callable_tools()` | Imports tools from MCP servers [examples/agents/stock_market_mini_tracker.ipynb:149](). |
| **Execution** | `client.chat.completions.create` | Runs the loop with `max_turns=20` [examples/agents/stock_market_mini_tracker.ipynb:151-156](). |

Sources: [examples/agents/stock_market_mini_tracker.ipynb:41-162]()

---

## 2. Movie Buff Assistant
This example showcases an agent with long-term memory, using the `server-memory` MCP to store user preferences across sessions.

### Memory Integration
The assistant tracks movie preferences by writing to a JSONL file via the memory MCP server [examples/agents/movie_buff_assistant.ipynb:108-115]().

**Memory and Research Flow**
```mermaid
sequenceDiagram
    participant User
    participant Runner as Runner.run_sync()
    participant LLM as GPT-4o
    participant Fetch as MCP: Fetch
    participant Memory as MCP: Memory

    User->>Runner: "Research 'Inception' and save it to my likes"
    Runner->>LLM: Send prompt + tools
    LLM->>Runner: Call tool: fetch(url)
    Runner->>Fetch: Execute HTTP GET
    Fetch-->>Runner: HTML Content
    Runner->>LLM: Tool Result
    LLM->>Runner: Call tool: store_memory(entity='Inception', sentiment='loved')
    Runner->>Memory: Write to movie_memory.jsonl
    Memory-->>Runner: Success
    LLM->>Runner: Final conversational response
    Runner-->>User: "I've saved Inception to your favorites!"
```
Sources: [examples/agents/movie_buff_assistant.ipynb:101-182]()

---

## 3. World Weather Dashboard
A minimal implementation using local Python functions as tools and a `ToolPolicy` for security.

### Key Components
-   **Local Tool**: A standard Python function `get_weather(city: str)` [examples/agents/simple_agent.py:13-15]().
-   **Tool Policy**: A security filter `allow_safe_tools` that restricts the agent to specific functions [examples/agents/simple_agent.py:18-20]().
-   **Continuation**: Using `Runner.continue_sync` to maintain state across multiple user queries [examples/agents/simple_agent.py:47-51]().

### State Management
The `RunResult` object [aisuite/agents/types.py:199]() returned by the first run contains the full message history and tool outputs, which is then passed back into `continue_sync` to provide context for the next turn [examples/agents/simple_agent.py:47-51]().

Sources: [examples/agents/simple_agent.py:13-55](), [aisuite/agents/types.py:199-216]()

---

## 4. Observability and Tracing
All agent examples support tracing for debugging multi-turn interactions.

### Trace Output Formats
The `RunResult` provides several methods for inspecting the agent's work:
1.  **Human Readable**: `result.print_trace()` prints a formatted summary to the console [tests/agents/test_trace_output.py:54]().
2.  **JSONL Persistence**: `result.write_trace_jsonl(path)` saves the run for later inspection in the `viewer-ui` [examples/agents/simple_agent.py:45]().
3.  **Dictionary**: `result.trace_to_dict()` provides a structured representation including `trace_id`, `group_id`, and `steps` [tests/agents/test_trace_output.py:23]().

### Step Types
The agent execution is broken down into `RunStep` objects [aisuite/agents/types.py:48](), which categorize actions as:
-   `agent`: The overall agent execution [aisuite/agents/types.py:15]().
-   `model_response`: Raw LLM output [aisuite/agents/types.py:16]().
-   `tool_call` / `tool_result`: Individual tool interactions [aisuite/agents/types.py:17-18]().

Sources: [aisuite/agents/types.py:48-57](), [tests/agents/test_trace_output.py:8-37](), [aisuite/agents/runner.py:150-161]()

---

# Page: RAG Applications

# RAG Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [aisuite/providers/huggingface_provider.py](aisuite/providers/huggingface_provider.py)
- [aisuite/providers/nebius_provider.py](aisuite/providers/nebius_provider.py)
- [examples/QnA_with_pdf.ipynb](examples/QnA_with_pdf.ipynb)
- [examples/client.ipynb](examples/client.ipynb)
- [examples/llm_reasoning.ipynb](examples/llm_reasoning.ipynb)
- [tests/providers/test_nebius_provider.py](tests/providers/test_nebius_provider.py)

</details>



## Purpose and Scope

This page demonstrates how to build Retrieval-Augmented Generation (RAG) applications using `aisuite`. RAG combines document retrieval with LLM generation to answer questions based on specific knowledge sources. This page covers document Q&A patterns, multi-provider comparison for RAG tasks, and integration patterns with embeddings and vector databases.

For general chat completion usage, see **Section 4.1**. For tool calling patterns that complement RAG workflows, see **Section 6**. For multi-provider comparison in other contexts, see **Section 11.1**.

**Note**: `aisuite` provides the unified LLM interface layer for RAG applications but does not include built-in embedding or vector database functionality. External libraries (such as PyMuPDF for extraction or ChromaDB for storage) handle document chunking and retrieval, while `aisuite` provides provider-agnostic LLM access for the final generation step.

## Basic Document Q&A Pattern

The simplest RAG pattern involves extracting text from a document and including it directly in the LLM prompt context. This approach works for documents that fit within the model's context window.

### Implementation Flow: Document to LLM

The following diagram illustrates the flow from a raw PDF document to a structured LLM response using `aisuite`.

**Diagram: Basic Document Q&A Flow**
```mermaid
graph TB
    subgraph "Document Processing"
        PDF["PDF Document<br/>(arxiv.org/pdf/2104.04649)"]
        Download["requests.get()<br/>Download PDF"]
        Extract["fitz.open()<br/>PyMuPDF Extraction"]
        Text["pdf_text<br/>Full Document Text"]
    end
    
    subgraph "Query Construction"
        Question["User Question<br/>'Is organic avocado price higher?'"]
        System["System Prompt<br/>'Answer based on text'"]
        Messages["messages list<br/>[system, user]"]
    end
    
    subgraph "aisuite Processing"
        Client["ai.Client()"]
        ChatAPI["client.chat.completions.create()"]
        Provider["Provider Selection<br/>anthropic:claude-3-5-sonnet"]
    end
    
    subgraph "Response Generation"
        LLM["LLM API<br/>Anthropic Claude"]
        Answer["Response<br/>with Citations"]
    end
    
    PDF --> Download
    Download --> Extract
    Extract --> Text
    
    Question --> Messages
    System --> Messages
    Text --> Messages
    
    Messages --> Client
    Client --> ChatAPI
    ChatAPI --> Provider
    Provider --> LLM
    LLM --> Answer
```
Sources: [examples/QnA_with_pdf.ipynb:74-110]()

### Code Entities and Implementation

The implementation utilizes the `aisuite.Client` to process context extracted via external tools.

| Step | Code Entity | File Reference |
|------|-------------|----------------|
| **Initialization** | `ai.Client()` | [examples/QnA_with_pdf.ipynb:105-105]() |
| **Extraction** | `fitz.open(stream=pdf_data, filetype="pdf")` | [examples/QnA_with_pdf.ipynb:86-86]() |
| **Parsing** | `page.get_text("text")` | [examples/QnA_with_pdf.ipynb:90-90]() |
| **Prompting** | `messages` list with `pdf_text` | [examples/QnA_with_pdf.ipynb:106-109]() |
| **Execution** | `client.chat.completions.create()` | [examples/QnA_with_pdf.ipynb:135-135]() |

**Text Extraction Pattern**:
The notebook uses `PyMuPDF` (`fitz`) to iterate through pages and build a single context string.
[examples/QnA_with_pdf.ipynb:86-91]()

**Message Formatting**:
The context is injected into a `user` role message while the `system` role enforces grounding.
[examples/QnA_with_pdf.ipynb:106-109]()

## Multi-Provider Document Q&A

A key advantage of `aisuite` is the ability to compare answers from multiple LLM providers using the same document context and question. This enables quality assessment and provider selection based on response accuracy and reasoning capabilities.

### Cross-Provider Execution Flow

The following diagram shows how `aisuite` abstracts different provider implementations (`AnthropicProvider`, `HuggingfaceProvider`, etc.) to process the same RAG request.

**Diagram: Multi-Provider RAG Comparison**
```mermaid
sequenceDiagram
    participant Notebook as "Jupyter Notebook"
    participant Client as "aisuite.Client"
    participant Anthropic as "AnthropicProvider"
    participant HF as "HuggingfaceProvider"
    participant Nebius as "NebiusProvider"
    
    Note over Notebook: Single messages list<br/>with pdf_text + question
    
    Notebook->>Client: create(model="anthropic:...", messages)
    Client->>Anthropic: chat_completions_create()
    Anthropic-->>Client: Response (Detailed analysis)
    Client-->>Notebook: "Price 35-40% higher..."
    
    Notebook->>Client: create(model="huggingface:...", messages)
    Client->>HF: chat_completions_create()
    HF-->>Client: Response (Brief confirmation)
    Client-->>Notebook: "Yes, according to..."
    
    Notebook->>Client: create(model="nebius:...", messages)
    Client->>Nebius: chat_completions_create()
    Nebius-->>Client: Response (Concise factual)
    Client-->>Notebook: "35-40% higher than conventional"
```
Sources: [examples/QnA_with_pdf.ipynb:134-198](), [aisuite/providers/huggingface_provider.py:48-81](), [aisuite/providers/nebius_provider.py:26-31]()

### Provider-Specific Comparisons

The example notebook demonstrates querying four different providers with the same context:

| Provider | Model String | Parameters Used | Response Characteristics |
|----------|--------------|-----------------|-------------------------|
| **Anthropic** | `anthropic:claude-3-5-sonnet-20240620` | Default | Detailed analysis with figure references [examples/QnA_with_pdf.ipynb:134-136]() |
| **Hugging Face** | `huggingface:mistralai/Mistral-7B-Instruct-v0.3` | Default | Brief confirmation [examples/QnA_with_pdf.ipynb:154-156]() |
| **Fireworks** | `fireworks:accounts/fireworks/models/llama-v3p2-3b-instruct` | `temperature=0.75`, `presence_penalty=0.5` | Trend analysis included [examples/QnA_with_pdf.ipynb:177-179]() |
| **Nebius** | `nebius:meta-llama/Meta-Llama-3.1-8B-Instruct-fast` | `top_p=0.01` | Concise factual response [examples/QnA_with_pdf.ipynb:196-198]() |

Sources: [examples/QnA_with_pdf.ipynb:134-199]()

## Production RAG Architecture

For large-scale applications, `aisuite` serves as the generation component in a pipeline that includes a vector database for similarity search.

**Diagram: Production RAG Pipeline**
```mermaid
graph TB
    subgraph "Document Ingestion"
        Docs["Documents<br/>PDF, HTML, TXT"]
        Chunker["Chunking Logic"]
        Embedder["Embedding Model"]
        VectorDB["Vector Database<br/>(ChromaDB/Pinecone)"]
    end
    
    subgraph "Query Processing"
        UserQuery["User Query"]
        Retriever["Similarity Search"]
        Context["Retrieved Context"]
    end
    
    subgraph "aisuite Generation Layer"
        AISuite["ai.Client()"]
        ChatComplete["chat.completions.create()"]
        ProviderSelect["Provider Selection"]
    end
    
    Docs --> Chunker
    Chunker --> Embedder
    Embedder --> VectorDB
    
    UserQuery --> Retriever
    Retriever --> VectorDB
    VectorDB --> Context
    
    UserQuery --> AISuite
    Context --> AISuite
    AISuite --> ChatComplete
    ChatComplete --> ProviderSelect
```
Sources: Conceptual architecture based on [examples/QnA_with_pdf.ipynb:105-110]()

### Key Integration Points

1.  **Context Window Management**: Different providers support different context sizes. `aisuite` allows developers to switch to high-context models (like Claude or Gemini) when retrieved context is large.
2.  **Deterministic Responses**: For RAG, factual accuracy is critical. Providers like `NebiusProvider` allow passing `top_p` or `temperature` directly through `chat_completions_create` to control randomness. [aisuite/providers/nebius_provider.py:26-31]()
3.  **Streaming**: For long-form RAG answers, `aisuite` supports streaming chunks to the user interface to reduce perceived latency.

## Implementation Considerations

### Environment and Keys
RAG applications involving multiple providers require centralized key management. `aisuite` providers look for environment variables like `NEBIUS_API_KEY` or `HF_TOKEN`.
Sources: [aisuite/providers/nebius_provider.py:16-16](), [aisuite/providers/huggingface_provider.py:29-30]()

### Message Formatting Best Practices
To ensure the LLM stays grounded in the provided document, use a structured message list:

```python
# From examples/QnA_with_pdf.ipynb
messages = [
    {"role": "system", "content": "You are a helpful assistant. Answer the question only based on the below text."},
    {"role": "user", "content": f"Answer the question based on the following text:\n\n{pdf_text}\n\nQuestion: {question}\n"},
]
```
Sources: [examples/QnA_with_pdf.ipynb:106-109]()

### Error Handling
When building RAG systems, use provider-specific error classes like `LLMError` to handle API failures gracefully during the generation step.
Sources: [aisuite/providers/huggingface_provider.py:84-84]()

---

# Page: OpenCoworker Platform

# OpenCoworker Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [platform/coworker/server/app.py](platform/coworker/server/app.py)
- [platform/coworker/server/manager.py](platform/coworker/server/manager.py)
- [platform/surfaces/gui/src/App.tsx](platform/surfaces/gui/src/App.tsx)
- [platform/surfaces/gui/src/api.ts](platform/surfaces/gui/src/api.ts)
- [platform/surfaces/gui/src/components/PlanCard.tsx](platform/surfaces/gui/src/components/PlanCard.tsx)
- [platform/surfaces/gui/src/components/Transcript.tsx](platform/surfaces/gui/src/components/Transcript.tsx)
- [platform/surfaces/gui/src/styles.css](platform/surfaces/gui/src/styles.css)
- [platform/surfaces/gui/src/types.ts](platform/surfaces/gui/src/types.ts)
- [platform/tests/test_server.py](platform/tests/test_server.py)

</details>



OpenCoworker is a desktop AI agent platform built on top of `aisuite`. It provides a high-level agent harness capable of performing research, file manipulation, and automated tasks directly on a user's machine. The platform consists of a Python-based server (the "sidecar") and a cross-platform desktop shell.

## Platform Architecture

The OpenCoworker platform is structured as a multi-tier system that bridges the gap between high-level user intent and low-level system execution. It utilizes a sidecar deployment model where a local FastAPI server manages the agent's lifecycle and state, while a React-based GUI provides the user interface.

### System Components Diagram

The following diagram illustrates the relationship between the desktop shell, the server, and the core `aisuite` components.

```mermaid
graph TD
    subgraph "Desktop Shell (Tauri)"
        GUI["React GUI"]
        Tauri["Tauri v2 Shell"]
    end

    subgraph "Coworker Server (Python Sidecar)"
        App["FastAPI app.py"]
        Manager["SessionManager"]
        Engine["TurnEngine"]
        Store["ConversationStore"]
    end

    subgraph "aisuite Core"
        Client["aisuite.Client"]
        AgentsAPI["Agents API"]
    end

    GUI <-->|"WebSocket / REST"| App
    App --> Manager
    Manager --> Engine
    Engine --> AgentsAPI
    Manager --> Store
    AgentsAPI --> Client
```
Sources: [README.md:31-41](), [platform/coworker/server/app.py:1-6](), [platform/coworker/server/manager.py:68-120]()

## Core Platform Components

The platform's functionality is divided across several specialized modules that handle everything from session persistence to tool authorization.

### Session Management and Persistence
The `SessionManager` is the central orchestrator of the server. It owns the `TurnEngine` instances (one per session), manages `SecretStore` for API keys, and interacts with `ConversationStore` to persist message history and metadata.
*   **Session Lifecycle**: Each session is bound to a workspace and can be pinned or archived via the REST API [platform/coworker/server/app.py:86-95]().
*   **Storage**: Uses `SQLiteMemoryStore` for local memory and `ConversationStore` for session records [platform/coworker/server/manager.py:93-95]().

### TurnEngine and Agent Assembly
The `TurnEngine` manages the execution loop for a single "turn" of interaction. It handles model completion, tool calling, and user approvals.
*   **Permission Modes**: Supports various modes like `INTERACTIVE`, `AUTO`, and `PLAN` to govern how tools are executed [platform/coworker/server/manager.py:75-76]().
*   **Tool Authorization**: Risky actions like shell commands or file writes require explicit user approval [docs/opencoworker-quickstart.md:28-29]().
*   **For details, see [TurnEngine and Agent Assembly](#12.2)**.

### Server API and WebSocket Protocol
The server exposes a FastAPI interface that includes an OpenAI-compatible proxy and a custom WebSocket protocol for real-time agent events.
*   **REST Endpoints**: Manage workspaces, sessions, memory, and MCP servers [platform/coworker/server/app.py:52-177]().
*   **WebSocket Event Loop**: Carries the engine event stream (e.g., `turn_start`, `tool_proposed`, `assistant_delta`) to the GUI [platform/surfaces/gui/src/types.ts:1-17]().
*   **For details, see [Server API and WebSocket Protocol](#12.3)**.

### Connectors and Integrations
OpenCoworker can be extended via the Model Context Protocol (MCP) and third-party connectors.
*   **MCP Integration**: Supports adding stdio or HTTP MCP servers with per-tool approval controls [docs/opencoworker-quickstart.md:39-41]().
*   **Messaging**: Includes a `Gateway` and `SuperAgent` architecture for two-way messaging (e.g., Slack, Telegram) [platform/coworker/server/manager.py:25-37]().
*   **For details, see [Connectors and Integrations](#12.4)**.

### Desktop Shell and Release Pipeline
The user-facing application is built using Tauri v2, which packages the React frontend and the Python sidecar into a native executable.
*   **Cross-Platform**: Provides installers for macOS (Apple Silicon) and Windows (x64) [README.md:12-16]().
*   **Security**: Includes features for macOS notarization and Windows installer generation.
*   **For details, see [Desktop Shell and Release Pipeline](#12.5)**.

## Entity Mapping: Logic to Code

The following diagram maps the logical platform concepts to their specific implementation classes and files within the codebase.

```mermaid
classDiagram
    class "User Interface" {
        App.tsx
        Transcript.tsx
        api.ts
    }
    class "Orchestration" {
        SessionManager
        TurnEngine
    }
    class "Data Persistence" {
        ConversationStore
        SQLiteMemoryStore
        AuditStore
    }
    class "External Connectivity" {
        MCPManager
        Gateway
        ProviderRouter
    }

    App.tsx --> api.ts : "calls REST"
    api.ts --> SessionManager : "via FastAPI"
    SessionManager --> TurnEngine : "creates"
    SessionManager --> ConversationStore : "saves to coworker.db"
    SessionManager --> MCPManager : "manages tools"
    TurnEngine --> ProviderRouter : "routes LLM calls"
```
Sources: [platform/coworker/server/manager.py:68-120](), [platform/surfaces/gui/src/App.tsx:125-155](), [platform/surfaces/gui/src/api.ts:6-13]()

## Summary of Sub-Pages

| Page | Description |
| :--- | :--- |
| **[Platform Overview](#12.1)** | Deep dive into the sidecar architecture and component interaction. |
| **[TurnEngine and Agent Assembly](#12.2)** | Details on the agent execution loop and tool authorization logic. |
| **[Server API and WebSocket Protocol](#12.3)** | Documentation for the FastAPI endpoints and real-time event types. |
| **[Connectors and Integrations](#12.4)** | Guide to MCP servers, Slack/Telegram connectors, and the Gateway. |
| **[Desktop Shell and Release Pipeline](#12.5)** | Details on the Tauri build process and automated release workflows. |

Sources: [README.md:29-46](), [docs/opencoworker-quickstart.md:1-49](), [platform/coworker/server/manager.py:1-60]()

---

# Page: Platform Overview

# Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [platform/coworker/agent.py](platform/coworker/agent.py)
- [platform/coworker/engine.py](platform/coworker/engine.py)
- [platform/coworker/permissions.py](platform/coworker/permissions.py)
- [platform/coworker/server/app.py](platform/coworker/server/app.py)
- [platform/coworker/server/manager.py](platform/coworker/server/manager.py)
- [platform/surfaces/gui/src/App.tsx](platform/surfaces/gui/src/App.tsx)
- [platform/surfaces/gui/src/api.ts](platform/surfaces/gui/src/api.ts)
- [platform/surfaces/gui/src/components/Composer.tsx](platform/surfaces/gui/src/components/Composer.tsx)
- [platform/surfaces/gui/src/components/PlanCard.tsx](platform/surfaces/gui/src/components/PlanCard.tsx)
- [platform/surfaces/gui/src/components/Transcript.tsx](platform/surfaces/gui/src/components/Transcript.tsx)
- [platform/surfaces/gui/src/styles.css](platform/surfaces/gui/src/styles.css)
- [platform/surfaces/gui/src/types.ts](platform/surfaces/gui/src/types.ts)
- [platform/tests/test_plan_mode.py](platform/tests/test_plan_mode.py)
- [platform/tests/test_server.py](platform/tests/test_server.py)

</details>



OpenCoworker is a desktop AI agent platform built on the `aisuite` library [README.md:2-3](). It is designed to perform research, manage files, and execute complex tasks on a user's local machine [README.md:5-8](). The platform follows a "local-first" privacy model where API keys and data remain on the user's machine, and model calls are made directly to providers [docs/opencoworker-quickstart.md:42-44]().

## System Architecture

The OpenCoworker platform is composed of several layers that bridge the gap between a high-level React GUI and low-level system operations like file manipulation and shell execution.

### High-Level Architecture Diagram

This diagram illustrates the flow from the user interface through the control plane to the execution engine.

```mermaid
graph TD
    subgraph "Frontend (React + Tauri)"
        GUI["React GUI (App.tsx)"]
        API_C["API Client (api.ts)"]
    end

    subgraph "Control Plane (FastAPI Sidecar)"
        SRV["FastAPI Server (app.py)"]
        MGR["SessionManager (manager.py)"]
        CON["Connector Gateway (connectors/)"]
    end

    subgraph "Execution Engine"
        ENG["TurnEngine (engine.py)"]
        REG["ToolRegistry (tools/)"]
        PERM["PermissionEngine (permissions.py)"]
    end

    GUI -->|"HTTP/WS"| SRV
    SRV --> MGR
    MGR -->|"build_engine"| ENG
    ENG --> REG
    ENG --> PERM
    CON --> MGR
```
**Sources:** [platform/surfaces/gui/src/App.tsx:125-155](), [platform/coworker/server/app.py:27-50](), [platform/coworker/server/manager.py:68-120](), [platform/coworker/engine.py:49-70]()

## Key Components

### 1. SessionManager
The `SessionManager` class is the central orchestrator of the platform. It manages the lifecycle of `TurnEngine` instances (one per session), handles workspace resolution, and maintains persistent stores for conversations, memory, and audits [platform/coworker/server/manager.py:1-6, 68-105]().

*   **Workspace Management**: Resolves requested paths and provisions "scratch" directories for orphan sessions [platform/coworker/server/manager.py:155-167]().
*   **Provider Routing**: Uses a `ProviderRouter` to dispatch requests based on the `provider:model` string format [platform/coworker/server/manager.py:104-105]().
*   **Integration Management**: Owns the `MCPManager` for Model Context Protocol servers and the `Gateway` for external connectors like Slack or Telegram [platform/coworker/server/manager.py:106-108]().

### 2. TurnEngine
The `TurnEngine` implements the core agentic loop. It manages the iterative process of sending prompts to an LLM, receiving tool calls, and executing those tools until a final response is generated [platform/coworker/engine.py:1-5]().

*   **Streaming**: Bridges blocking provider streams to the async event loop using `asyncio.to_thread` and a queue [platform/coworker/engine.py:171-175]().
*   **Tool Execution**: Concurrently executes low-risk tools (reads) while strictly ordering high-risk tools (writes/shell) [platform/coworker/engine.py:6-8]().
*   **Interruption**: Supports `request_interrupt()` to stop a running agent turn safely [platform/coworker/engine.py:102-103]().

### 3. PermissionEngine & Modes
OpenCoworker uses a multi-modal permission system to govern what an agent can do [platform/coworker/permissions.py](). The `Mode` enum defines the current governance state [platform/coworker/agent.py:99]():

| Mode | Behavior |
| :--- | :--- |
| `DISCUSS` | Read-only; write and shell tools are disabled. No pressure to plan [platform/coworker/agent.py:40-43](). |
| `PLAN` | Read-only; agent must use `propose_plan` to describe changes for approval [platform/coworker/agent.py:47-52](). |
| `INTERACTIVE` | Asks for user approval before executing any write or shell command [platform/surfaces/gui/src/components/Composer.tsx:10](). |
| `AUTO` | Full access; runs everything without asking [platform/surfaces/gui/src/components/Composer.tsx:11](). |

### 4. FastAPI Server & WebSocket Protocol
The `coworker-server` is a FastAPI application that serves as the control plane [platform/coworker/server/app.py:1-6](). It provides:
*   **REST Endpoints**: For session management, workspace opening, and artifact reading [platform/coworker/server/app.py:60-140]().
*   **OpenAI Proxy**: A `/v1/chat/completions` endpoint that allows standard OpenAI clients to use the platform's tool-augmented runtime [platform/coworker/server/app.py:141-147]().
*   **WebSocket API**: Handles the real-time `TurnEngine` event stream and out-of-band approval requests [platform/coworker/server/app.py:3-5]().

### 5. React GUI & Sidecar Model
The user interface is a React application hosted within a Tauri shell [platform/surfaces/gui/src/App.tsx:1-30]().
*   **Sidecar Deployment**: The Python server is packaged as a "sidecar" binary. Tauri manages its lifecycle and injects the dynamic port into the GUI via `window.__COWORKER_HTTP__` [platform/surfaces/gui/src/api.ts:3-9]().
*   **Artifact Viewer**: A built-in viewer for documents, spreadsheets, and images [docs/opencoworker-quickstart.md:28-29]().

## Data Flow: Natural Language to Code Execution

This diagram traces how a user's natural language request is transformed into specific code entities and executed.

```mermaid
sequenceDiagram
    participant U as User (React GUI)
    participant S as app.py (FastAPI)
    participant M as manager.py (SessionManager)
    participant E as engine.py (TurnEngine)
    participant R as registry.py (ToolRegistry)
    participant P as providers/ (aisuite)

    U->>S: WebSocket "user_input"
    S->>M: get_engine(session_id)
    M->>M: build_engine(agent="code")
    M-->>E: Instance of TurnEngine
    S->>E: run(user_input)
    loop until finished
        E->>P: chat.completions.create(tools=registry.schemas())
        P-->>E: AssistantTurn (tool_calls=[{"name": "write_file", ...}])
        E->>R: call("write_file", args)
        R->>R: find tool function in registry
        R-->>E: Tool Result
    end
    E-->>S: EventType.TURN_END
    S-->>U: WS Message (Final Response)
```
**Sources:** [platform/coworker/server/app.py:141-148](), [platform/coworker/server/manager.py:180-200](), [platform/coworker/engine.py:109-160](), [platform/coworker/agent.py:94-115]()

## Component Relationship Table

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Agent Assembly** | `build_engine` | [platform/coworker/agent.py:94]() |
| **Tool Storage** | `ToolRegistry` | [platform/coworker/tools.py]() |
| **Session Persistence** | `ConversationStore` | [platform/coworker/conversations.py]() |
| **Approval Flow** | `Approver` (Callable) | [platform/coworker/engine.py:42]() |
| **MCP Management** | `MCPManager` | [platform/coworker/mcp.py]() |
| **GUI Entry Point** | `App` (Function) | [platform/surfaces/gui/src/App.tsx:125]() |

**Sources:** [platform/coworker/agent.py:94-115](), [platform/coworker/server/manager.py:93-95](), [platform/coworker/engine.py:42-49](), [platform/surfaces/gui/src/App.tsx:125]()

---

# Page: TurnEngine and Agent Assembly

# TurnEngine and Agent Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platform/coworker/agent.py](platform/coworker/agent.py)
- [platform/coworker/agents/code.py](platform/coworker/agents/code.py)
- [platform/coworker/engine.py](platform/coworker/engine.py)
- [platform/coworker/environment.py](platform/coworker/environment.py)
- [platform/coworker/events.py](platform/coworker/events.py)
- [platform/coworker/memory/base.py](platform/coworker/memory/base.py)
- [platform/coworker/memory/tools.py](platform/coworker/memory/tools.py)
- [platform/coworker/permissions.py](platform/coworker/permissions.py)
- [platform/coworker/tools/files.py](platform/coworker/tools/files.py)
- [platform/coworker/tools/plan.py](platform/coworker/tools/plan.py)
- [platform/coworker/tools/shell.py](platform/coworker/tools/shell.py)
- [platform/coworker/tools/subagent.py](platform/coworker/tools/subagent.py)
- [platform/surfaces/gui/src/components/Composer.tsx](platform/surfaces/gui/src/components/Composer.tsx)
- [platform/tests/test_code_tools.py](platform/tests/test_code_tools.py)
- [platform/tests/test_engine.py](platform/tests/test_engine.py)
- [platform/tests/test_environment.py](platform/tests/test_environment.py)
- [platform/tests/test_memory.py](platform/tests/test_memory.py)
- [platform/tests/test_plan_mode.py](platform/tests/test_plan_mode.py)
- [platform/tests/test_shell.py](platform/tests/test_shell.py)
- [platform/tests/test_subagent.py](platform/tests/test_subagent.py)

</details>



This page details the construction and execution of the **TurnEngine**, the core orchestration loop of the OpenCoworker platform. It explains how agents are assembled from tools and configurations, the mechanics of the multi-turn execution loop, and the permission systems that govern tool authorization.

## Overview

The **TurnEngine** [platform/coworker/engine.py:49]() is the primary execution environment for a single user interaction ("turn"). It manages the communication between the Large Language Model (LLM) and the available tools, ensuring that permissions are checked and user approvals are obtained when necessary. The assembly of this engine is handled by `build_engine` [platform/coworker/agent.py:94](), which wires together tools, memory, and environment context into a cohesive unit.

### Data Flow and Assembly
The following diagram illustrates how the `build_engine` function associates high-level agent definitions with low-level code entities to produce a functional `TurnEngine`.

**Diagram: Agent Assembly to Engine Runtime**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Request"]
        SystemPrompt["Agent Instructions"]
    end

    subgraph "Code Entity Space (Agent Assembly)"
        AgentObj["Agent (dataclass)"]
        build_engine["build_engine()"]
        ToolRegistry["ToolRegistry"]
        PermissionEngine["PermissionEngine"]
        LocalExecutor["LocalExecutor"]
    end

    subgraph "Code Entity Space (TurnEngine Loop)"
        TurnEngine["TurnEngine"]
        RunLoop["TurnEngine.run()"]
        HandleTools["_handle_tool_calls()"]
    end

    AgentObj -- "defines factory" --> build_engine
    build_engine -- "registers tools" --> ToolRegistry
    build_engine -- "sets Mode" --> PermissionEngine
    build_engine -- "manages shell" --> LocalExecutor
    
    build_engine -- "instantiates" --> TurnEngine
    UserIntent -- "input to" --> RunLoop
    SystemPrompt -- "prepended to" --> TurnEngine
    
    RunLoop -- "detects tool_calls" --> HandleTools
    HandleTools -- "queries" --> PermissionEngine
```
Sources: [platform/coworker/agent.py:94-115](), [platform/coworker/engine.py:49-70](), [platform/coworker/agents/code.py:69-99]()

---

## The build_engine Function

The `build_engine` function [platform/coworker/agent.py:94]() is the entry point for creating a session. It performs the following critical tasks:

1.  **Workspace Setup**: Resolves the `workspace` path and initializes a `LocalExecutor` [platform/coworker/agent.py:131]() for persistent shell access if the agent requires it.
2.  **Tool Registration**: Populates a `ToolRegistry` [platform/coworker/agent.py:139]() by calling the agent's `build_tools` method and adding platform-level tools (web search, connectors, memory tools).
3.  **Permission Initialization**: Configures a `PermissionEngine` [platform/coworker/agent.py:183]() with the specified `Mode` (e.g., `PLAN`, `INTERACTIVE`).
4.  **Context Injection**: Sets up a `context_provider` [platform/coworker/agent.py:193]() that appends dynamic information (like the current directory structure) to the last user message in each turn.
5.  **Memory Integration**: If a `memory_store` is provided, it registers `memory_tools` and injects `_MEMORY_GUIDANCE` [platform/coworker/agent.py:56-67]() into the system instructions.

Sources: [platform/coworker/agent.py:94-208]()

---

## TurnEngine Execution Loop

The `TurnEngine.run()` method [platform/coworker/engine.py:109]() implements an asynchronous loop that continues until the model finishes its task or reaches a safety rail.

### Execution Phases
1.  **Input Handling**: The user message is appended to the session history [platform/coworker/engine.py:111]().
2.  **Streaming Inference**: The engine calls `_astream()` [platform/coworker/engine.py:171](), bridging the provider's blocking stream to the async loop via `asyncio.to_thread`.
3.  **Tool Call Detection**: If the LLM response contains `tool_calls`, the engine transitions to `_handle_tool_calls()` [platform/coworker/engine.py:159]().
4.  **Permission Evaluation**: For each tool call, the engine consults the `PermissionEngine` [platform/coworker/engine.py:214]().
5.  **Execution & Feedback**: Tools are executed (concurrently if low-risk, sequentially if high-risk) and their outputs are fed back to the LLM [platform/coworker/engine.py:255]().

**Diagram: TurnEngine Execution and Tool Authorization**
```mermaid
sequenceDiagram
    participant U as User / GUI
    participant TE as TurnEngine
    participant PE as PermissionEngine
    participant TR as ToolRegistry
    participant P as Provider (LLM)

    U->>TE: run(user_input)
    loop Iteration (max_iterations)
        TE->>P: complete(messages, tools)
        P-->>TE: AssistantTurn (text + tool_calls)
        TE->>PE: evaluate(tool_name, args)
        alt Decision: Allowed
            TE->>TR: execute(tool_name, args)
            TR-->>TE: Tool Result
        else Decision: Needs User
            TE->>U: Event(PERMISSION_REQUIRED)
            U-->>TE: ApprovalOutcome
            TE->>TR: execute (if approved)
        else Decision: Denied
            TE-->>TE: Record "denied" in messages
        end
    end
    TE-->>U: Event(TURN_END)
```
Sources: [platform/coworker/engine.py:109-169](), [platform/coworker/permissions.py:75-120]()

---

## Permission Modes and Authorization

The `PermissionEngine` [platform/coworker/permissions.py:45]() uses `Mode` to determine the strictness of tool authorization.

| Mode | Description | Behavior |
| :--- | :--- | :--- |
| `DISCUSS` | Read-only conversation. | Blocks all `WRITE_TOOLS` and `SHELL_TOOL` [platform/coworker/permissions.py:86-89](). |
| `PLAN` | Read-only exploration. | Blocks writes; requires `propose_plan` to exit this mode [platform/coworker/agent.py:47-52](). |
| `INTERACTIVE` | Human-in-the-loop. | Auto-allows reads; requests approval for writes and shell commands [platform/coworker/permissions.py:120](). |
| `AUTO` | Full autonomous access. | Allows all tools within the defined workspace roots [platform/coworker/permissions.py:102-103](). |

### Tool Risk Classification
Tools are categorized to streamline the user experience:
*   **Low Risk**: Read-only operations (e.g., `read_file`, `grep`). These typically bypass approval in interactive modes [platform/coworker/permissions.py:98-99]().
*   **Consequential**: Write operations (e.g., `write_file`) and shell execution (`run_shell`). These trigger `needs_user` [platform/coworker/permissions.py:81-84]().

Sources: [platform/coworker/permissions.py:17-41](), [platform/coworker/permissions.py:75-120]()

---

## Planning Contract Lifecycle

The `PLAN` mode enforces a specific workflow designed for complex engineering tasks.

1.  **Exploration**: The agent uses read-only tools to understand the codebase. `_PLAN_MODE_CONTEXT` [platform/coworker/agent.py:47-52]() is injected to remind the agent it cannot make changes yet.
2.  **Proposal**: The agent must call `propose_plan(plan="...")` [platform/coworker/tools/plan.py:17]().
3.  **Approval Round-trip**:
    *   The `TurnEngine` intercepts the call and emits `PLAN_PROPOSED` [platform/coworker/engine.py:228]().
    *   It awaits the `plan_approver` callback [platform/coworker/engine.py:230]().
4.  **Mode Flip**: If the user approves, the result includes a new mode (typically `AUTO` or `INTERACTIVE`). The `TurnEngine` updates the `PermissionEngine.mode` [platform/coworker/engine.py:234](), allowing the agent to proceed with implementation in the same session.

Sources: [platform/coworker/tools/plan.py:1-43](), [platform/coworker/engine.py:220-240](), [platform/tests/test_plan_mode.py:85-110]()

---

## Shell Execution and Persistence

The `LocalExecutor` [platform/coworker/tools/shell.py:137]() maintains a long-lived shell process (`bash` or `powershell.exe`). This ensures that state—such as environment variables, directory changes (`cd`), and virtual environment activations—persists across multiple tool calls [platform/coworker/tools/shell.py:3-6]().

*   **Timeouts**: Commands are wrapped with a default timeout (120s) and a hard cap (600s) [platform/coworker/tools/shell.py:43-44]().
*   **Background Tasks**: Agents can run long-lived processes (e.g., dev servers) by setting `run_in_background=True` [platform/coworker/tools/shell.py:17-20](). These run in detached processes managed by `_BackgroundTask` [platform/coworker/tools/shell.py:75]().

Sources: [platform/coworker/tools/shell.py:1-21](), [platform/coworker/tools/shell.py:137-163]()

---

# Page: Server API and WebSocket Protocol

# Server API and WebSocket Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platform/coworker/server/app.py](platform/coworker/server/app.py)
- [platform/coworker/server/manager.py](platform/coworker/server/manager.py)
- [platform/coworker/server/run.py](platform/coworker/server/run.py)
- [platform/surfaces/gui/src-tauri/src/lib.rs](platform/surfaces/gui/src-tauri/src/lib.rs)
- [platform/surfaces/gui/src/App.tsx](platform/surfaces/gui/src/App.tsx)
- [platform/surfaces/gui/src/api.ts](platform/surfaces/gui/src/api.ts)
- [platform/surfaces/gui/src/components/Onboarding.tsx](platform/surfaces/gui/src/components/Onboarding.tsx)
- [platform/surfaces/gui/src/components/PlanCard.tsx](platform/surfaces/gui/src/components/PlanCard.tsx)
- [platform/surfaces/gui/src/components/Transcript.tsx](platform/surfaces/gui/src/components/Transcript.tsx)
- [platform/surfaces/gui/src/styles.css](platform/surfaces/gui/src/styles.css)
- [platform/surfaces/gui/src/types.ts](platform/surfaces/gui/src/types.ts)
- [platform/tests/test_server.py](platform/tests/test_server.py)

</details>



The OpenCoworker server is a FastAPI-based control plane that manages the lifecycle of AI agent sessions, handles tool approvals, and provides an OpenAI-compatible proxy for chat completions. It bridges the gap between various frontends (React GUI, CLI, or IDE extensions) and the underlying `TurnEngine` and `aisuite` providers.

## Overview

The server implementation is split into several key layers:
1.  **FastAPI Application**: Defines REST endpoints and the WebSocket entry point [platform/coworker/server/app.py:43-43]().
2.  **Session Manager**: The central orchestrator that manages `TurnEngine` instances, `ConversationStore`, and `MCPManager` [platform/coworker/server/manager.py:68-120]().
3.  **WebSocket Event Loop**: A bi-directional stream for real-time agent events (deltas, tool starts, approval requests) [platform/coworker/server/app.py:228-334]().
4.  **OpenAI Proxy**: A `/v1/chat/completions` endpoint that allows standard LLM clients to leverage the server's provider routing and secrets [platform/coworker/server/app.py:141-147]().

### System Architecture Diagram

This diagram maps the high-level server components to their specific code entities.

Title: Server Component Mapping
```mermaid
graph TD
    subgraph "External Space"
        "GUI_React"["React SPA (App.tsx)"]
        "OpenAI_Client"["OpenAI SDK Client"]
    end

    subgraph "Code Entity Space (FastAPI Server)"
        "App"["create_app() in app.py"]
        "Manager"["SessionManager in manager.py"]
        "WS_Handler"["session_ws() in app.py"]
        "REST_Chat"["chat_completions() in app.py"]
    end

    subgraph "Core Logic Space"
        "Engine"["TurnEngine in engine.py"]
        "Store"["ConversationStore in conversations.py"]
        "Router"["ProviderRouter in providers.py"]
    end

    "GUI_React" -- "WebSocket (WsEvent)" --> "WS_Handler"
    "OpenAI_Client" -- "POST /v1/chat/completions" --> "REST_Chat"
    "WS_Handler" --> "Manager"
    "REST_Chat" --> "Manager"
    "Manager" --> "Engine"
    "Manager" --> "Store"
    "Manager" --> "Router"
```
Sources: [platform/coworker/server/app.py:27-50](), [platform/coworker/server/manager.py:68-108](), [platform/surfaces/gui/src/App.tsx:125-155]()

---

## REST API Endpoints

The server exposes a comprehensive REST API for state management, configuration, and stateless chat.

### Session and Workspace Management
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/v1/workspaces/open` | POST | Resolves and touches a workspace path [platform/coworker/server/app.py:72-76](). |
| `/v1/sessions` | GET | Lists available sessions, filtered by workspace [platform/coworker/server/app.py:78-80](). |
| `/v1/sessions/{id}/messages` | GET | Retrieves the full message history for a session [platform/coworker/server/app.py:82-84](). |
| `/v1/sessions/{id}` | PATCH | Renames a session or sets flags like `pinned` [platform/coworker/server/app.py:86-96](). |
| `/v1/sessions/{id}` | DELETE | Removes a session and its history [platform/coworker/server/app.py:97-99](). |

### Artifacts and Memory
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/v1/sessions/{id}/artifacts` | GET | Lists files generated/modified in the session [platform/coworker/server/app.py:116-118](). |
| `/v1/sessions/{id}/artifacts/read`| GET | Reads artifact content with kind detection [platform/coworker/server/app.py:120-122](). |
| `/v1/memory` | GET/POST | Manages long-term memory across sessions [platform/coworker/server/app.py:131-140](). |

### MCP and Connectors
The server manages Model Context Protocol (MCP) servers and third-party connectors (Slack, Browser, etc.) via the following:
*   **MCP**: `/v1/mcp` (GET/POST/PATCH/DELETE) for managing tool servers [platform/coworker/server/app.py:150-176]().
*   **Connectors**: `/v1/connectors` for managing external integrations [platform/coworker/server/app.py:179-181]().

Sources: [platform/coworker/server/app.py:52-225](), [platform/coworker/server/manager.py:122-140]()

---

## WebSocket Protocol and Event Loop

The WebSocket endpoint `/v1/sessions/{session_id}/ws` is the primary interface for interactive agent execution. It manages a stateful loop that streams events from the `TurnEngine` to the client.

### Connection Lifecycle
1.  **Handshake**: Client connects with a `session_id`. The server initializes or retrieves the corresponding `TurnEngine` [platform/coworker/server/app.py:231-235]().
2.  **Ready State**: Server sends a `ready` event containing the session configuration [platform/coworker/server/app.py:241-250]().
3.  **Command Loop**: The server enters an `asyncio.gather` loop, simultaneously listening for client commands and engine events [platform/coworker/server/app.py:263-264]().

### WsEvent Types
Events are serialized as `WsEvent` objects with a `type` and `data` payload [platform/surfaces/gui/src/types.ts:19-22]().

| Event Type | Direction | Description |
| :--- | :--- | :--- |
| `inbound` | Client -> Server | User message or attachment [platform/surfaces/gui/src/types.ts:3]() |
| `assistant_delta` | Server -> Client | Token-by-token streaming of the assistant response [platform/surfaces/gui/src/types.ts:5]() |
| `tool_started` | Server -> Client | Notification that a tool execution has begun [platform/surfaces/gui/src/types.ts:11]() |
| `permission_required`| Server -> Client | Request for user approval for a tool or directory access [platform/surfaces/gui/src/types.ts:8]() |
| `turn_done` | Server -> Client | Signal that the agent has finished its turn [platform/surfaces/gui/src/types.ts:17]() |

### Approval Flow Data Flow

This diagram illustrates the "Human-in-the-loop" approval flow during tool execution.

Title: Tool Approval Protocol
```mermaid
sequenceDiagram
    participant C as Client (GUI)
    participant S as Server (app.py)
    participant E as TurnEngine
    participant T as Tool (MCP/Local)

    E->>S: Request Approval (Approver.verify)
    S->>C: WsEvent: "permission_required"
    Note over C: User clicks "Approve"
    C->>S: WsEvent: "approval" (Decision)
    S->>E: Resolve Future (ApprovalOutcome)
    E->>T: Execute Tool
    T-->>E: Result
    E->>S: Event: "tool_finished"
    S->>C: WsEvent: "tool_finished"
```
Sources: [platform/coworker/server/app.py:284-306](), [platform/surfaces/gui/src/components/ApprovalCard.tsx:11-20](), [platform/coworker/server/manager.py:186-200]()

---

## Session Lifecycle Management

The `SessionManager` is responsible for the persistence and instantiation of agent environments.

### Workspace Resolution
When a session starts, the manager determines the working directory:
*   **Code Agent**: Requires an explicit workspace folder [platform/surfaces/gui/src/App.tsx:72]().
*   **Cowork Agent**: Can start "orphan" and uses a provisioned scratch directory under `~/OpenCoworker/{session_id}` [platform/coworker/server/manager.py:150-159]().

### Engine Instantiation
The `get_engine` method [platform/coworker/server/manager.py:180-210]() performs the following:
1.  Loads the `SessionRecord` from the `ConversationStore`.
2.  Binds the `ProviderRouter` (configured with secrets).
3.  Loads MCP tools and local skills.
4.  Constructs the `TurnEngine` with the requested `Mode` (e.g., `interactive`, `auto`).

Sources: [platform/coworker/server/manager.py:68-118](), [platform/coworker/server/manager.py:180-220](), [platform/surfaces/gui/src/App.tsx:69-73]()

---

## Server Deployment and Lifecycle

The server is designed to run either as a standalone process or as a managed sidecar within the Tauri desktop shell.

### Sidecar Management (Tauri)
When running in the desktop app, the Rust-based shell manages the server:
*   **Port Selection**: Picks a free localhost port to avoid collisions [platform/surfaces/gui/src-tauri/src/lib.rs:39-44]().
*   **Orphan Protection**: The server monitors the parent PID and exits immediately if the GUI process terminates [platform/coworker/server/run.py:17-31]().
*   **Keep-Awake**: On macOS and Windows, the shell can inhibit system sleep to ensure scheduled tasks (managed by the server's `Scheduler`) continue to run [platform/surfaces/gui/src-tauri/src/lib.rs:115-138]().

### Launch Configuration
The server is launched via `uvicorn` [platform/coworker/server/run.py:129]() and accepts CLI arguments for the default model, host, and port [platform/coworker/server/run.py:113-123]().

Sources: [platform/coworker/server/run.py:111-130](), [platform/surfaces/gui/src-tauri/src/lib.rs:1-15]()

---

# Page: Connectors and Integrations

# Connectors and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platform/coworker/connectors/descriptors.py](platform/coworker/connectors/descriptors.py)
- [platform/coworker/connectors/email_tools.py](platform/coworker/connectors/email_tools.py)
- [platform/coworker/connectors/integration_tools.py](platform/coworker/connectors/integration_tools.py)
- [platform/coworker/connectors/tool_defs.py](platform/coworker/connectors/tool_defs.py)
- [platform/docs/email-connector-spec.md](platform/docs/email-connector-spec.md)
- [platform/tests/test_connectors.py](platform/tests/test_connectors.py)
- [platform/tests/test_email_tools.py](platform/tests/test_email_tools.py)

</details>



The `aisuite` platform provides a robust integration layer for connecting Large Language Models (LLMs) to external services, messaging platforms, and local tools. This system is designed to be "local-first," where credentials remain in a secure local store and are only accessed at execution time [platform/coworker/connectors/integration_tools.py:1-6]().

## Connector Registry and Descriptors

The integration system is driven by a data-centric registry of `ConnectorDescriptor` objects. This architecture allows the UI to dynamically generate setup wizards and validation logic without hard-coded frontend components [platform/coworker/connectors/descriptors.py:1-8]().

### Key Classes

*   **`Field`**: Defines a configuration input (e.g., API key, token) with metadata for UI rendering such as `secret`, `required`, and `help` text [platform/coworker/connectors/descriptors.py:17-34]().
*   **`ConnectorDescriptor`**: The central registry object. It defines the connector's identity (`name`, `title`, `icon`), its capabilities (`two_way` messaging), required configuration `fields`, and a `validate` function [platform/coworker/connectors/descriptors.py:46-62]().
*   **`ValidationResult`**: Returned by validator functions to indicate success and provide the identity of the connected account (e.g., a bot's username) [platform/coworker/connectors/descriptors.py:37-43]().

### Validation Logic
Validators are synchronous functions that perform a "whoami" check against the provider's API to confirm credentials are valid before saving.

| Connector | Validation Method | Identity Extracted |
| :--- | :--- | :--- |
| **Slack** | `POST https://slack.com/api/auth.test` | Team Name / Bot User [platform/coworker/connectors/descriptors.py:91-105]() |
| **Telegram** | `GET https://api.telegram.org/bot{token}/getMe` | Bot @username [platform/coworker/connectors/descriptors.py:65-79]() |
| **Linear** | GraphQL `viewer { name }` | User Name [platform/coworker/connectors/descriptors.py:137-147]() |
| **Email** | IMAP login + `SELECT INBOX` | Address + Message Count [platform/coworker/connectors/descriptors.py:82-86]() |

**Sources:** [platform/coworker/connectors/descriptors.py:16-157](), [platform/docs/email-connector-spec.md:70-73]()

---

## Integration Tool Factory

The `make_integration_tools` function is the primary factory for generating LLM-compatible tools from the connector registry. It injects a `SecretStore` into the tools so that credentials are never passed in the LLM's prompt context [platform/coworker/connectors/integration_tools.py:191-201]().

### Tool Definition Mapping
The system maps high-level connector definitions to specific Python functions.

**Natural Language to Code Entity Space: Integration Tools**
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["'Read this GitHub issue'"]
        N2["'Send an email to Bob'"]
        N3["'Search my Notion pages'"]
    end

    subgraph "Code Entity Space"
        C1["github_get_issue()"]
        C2["email_send()"]
        C3["notion_search()"]
        
        T1["ConnectorToolDef"]
        M1["make_integration_tools"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    
    C1 -.-> T1
    C2 -.-> T1
    C3 -.-> T1
    
    T1 --> M1
    M1 -->|Returns| L["list[Callable]"]
```
**Sources:** [platform/coworker/connectors/tool_defs.py:21-268](), [platform/coworker/connectors/integration_tools.py:191-201]()

### Tool Metadata and Schemas
Each tool function is decorated with metadata and an OpenAI-compliant schema via the `_attach` helper:
*   **`__coworker_schema__`**: The JSON schema for tool calling [platform/coworker/connectors/integration_tools.py:62]().
*   **`__aisuite_tool_metadata__`**: Metadata defining `risk_level` and `requires_approval` [platform/coworker/connectors/integration_tools.py:63-65]().

---

## Two-Way Messaging: Gateway Architecture

For platforms like Slack and Telegram, the `Gateway` class manages bidirectional communication. It handles inbound events (webhooks/polling) and provides a unified interface for the agent to send replies [platform/tests/test_connectors.py:145-166]().

### Data Flow: Inbound Message to Agent
1.  **Adapter**: A platform-specific adapter (e.g., `TelegramAdapter`) receives a message.
2.  **`MessageEvent`**: The adapter wraps the raw data into a `MessageEvent` containing a `SessionSource` [platform/tests/test_connectors.py:41-52]().
3.  **`Gateway`**: The Gateway receives the event and checks `is_authorized` against `ConnectorSettings` (e.g., checking `allowed_users` lists) [platform/tests/test_connectors.py:105-118]().
4.  **Handler**: If authorized, the event is passed to the agent's message handler [platform/tests/test_connectors.py:148-159]().

### Outbound Messaging: The `send_message` Tool
The agent replies using the `send_message` tool. This tool uses a `target` string (format `platform:chat_id[:thread_id]`) to route the message back through the Gateway to the correct adapter [platform/tests/test_connectors.py:27-31](), [platform/tests/test_connectors.py:72-78]().

**Natural Language to Code Entity Space: Messaging Flow**
```mermaid
graph LR
    subgraph "External Platforms"
        S["Slack API"]
        T["Telegram API"]
    end

    subgraph "Gateway Architecture"
        G["Gateway Class"]
        A["Adapter (e.g. FakeAdapter)"]
        ST["ConnectorSettings"]
    end

    subgraph "Agent Logic"
        SM["send_message tool"]
        EV["MessageEvent"]
    end

    S --> A
    T --> A
    A -->|inject| G
    G -->|is_authorized| ST
    G -->|dispatch| EV
    EV -->|handler| Agent["Agent Runner"]
    Agent --> SM
    SM -->|deliver| G
    G -->|send| A
    A --> S
```
**Sources:** [platform/tests/test_connectors.py:27-192](), [platform/coworker/connectors/base.py:22]()

---

## Email (IMAP/SMTP) Implementation

The email connector provides a standard interface for mailbox access using Python's `imaplib` and `smtplib`. It supports Gmail, iCloud, and Fastmail via pre-configured `EmailServers` presets [platform/coworker/connectors/email_tools.py:39-54]().

### Features and Safety
*   **Read-Only Operations**: Uses `BODY.PEEK` in IMAP to ensure that reading emails through the agent does not mark them as "Read" in the user's primary client [platform/docs/email-connector-spec.md:106-107]().
*   **Approval Gating**: Actions like `email_send` and `email_download_attachment` require explicit user approval because they involve external communication or writing files to the local disk [platform/docs/email-connector-spec.md:101-102]().
*   **HTML Stripping**: Automatically converts HTML email bodies to readable plain text for LLM consumption using a regex-based `_strip_html` helper [platform/coworker/connectors/email_tools.py:148-163]().

### Server Resolution Logic
The system resolves IMAP/SMTP hosts based on the user's email domain but allows overrides via advanced configuration fields [platform/coworker/connectors/email_tools.py:57-89]().

| Function | Role |
| :--- | :--- |
| `resolve_servers` | Maps domain (e.g., gmail.com) to hostnames and ports [platform/coworker/connectors/email_tools.py:57](). |
| `build_search_criteria` | Converts NL-style search params into IMAP `UID SEARCH` strings [platform/tests/test_email_tools.py:10-15](). |
| `extract_text_body` | Navigates MIME parts to find the best text representation [platform/coworker/connectors/email_tools.py:177-193](). |

**Sources:** [platform/coworker/connectors/email_tools.py:1-193](), [platform/docs/email-connector-spec.md:1-120]()

---

# Page: Desktop Shell and Release Pipeline

# Desktop Shell and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [platform/coworker/connectors/__init__.py](platform/coworker/connectors/__init__.py)
- [platform/coworker/connectors/experimental/__init__.py](platform/coworker/connectors/experimental/__init__.py)
- [platform/coworker/connectors/setup.py](platform/coworker/connectors/setup.py)
- [platform/coworker/server/run.py](platform/coworker/server/run.py)
- [platform/packaging/build_dmg.sh](platform/packaging/build_dmg.sh)
- [platform/packaging/build_windows.ps1](platform/packaging/build_windows.ps1)
- [platform/packaging/coworker-server.spec](platform/packaging/coworker-server.spec)
- [platform/surfaces/gui/index.html](platform/surfaces/gui/index.html)
- [platform/surfaces/gui/src-tauri/Cargo.toml](platform/surfaces/gui/src-tauri/Cargo.toml)
- [platform/surfaces/gui/src-tauri/entitlements.plist](platform/surfaces/gui/src-tauri/entitlements.plist)
- [platform/surfaces/gui/src-tauri/src/lib.rs](platform/surfaces/gui/src-tauri/src/lib.rs)
- [platform/surfaces/gui/src-tauri/tauri.conf.json](platform/surfaces/gui/src-tauri/tauri.conf.json)
- [platform/surfaces/gui/src/components/Onboarding.tsx](platform/surfaces/gui/src/components/Onboarding.tsx)

</details>



The OpenCoworker desktop application is built using **Tauri v2**, which provides a thin native shell over a React-based Single Page Application (SPA). The architecture follows a sidecar model where the shell manages a bundled Python server (`coworker-server`) to handle AI logic and local state [platform/surfaces/gui/src-tauri/src/lib.rs:1-11]().

## Desktop Shell Architecture

The Tauri shell is responsible for the lifecycle of the application, native system integrations, and managing the backend process.

### Managed Sidecar Lifecycle
The shell starts the Python `coworker-server` as a sidecar on a dynamically assigned free localhost port [platform/surfaces/gui/src-tauri/src/lib.rs:3-5](). To prevent port collisions, it uses `free_port()` to bind to `127.0.0.1:0` and retrieve the assigned port [platform/surfaces/gui/src-tauri/src/lib.rs:39-44]().

Key lifecycle behaviors include:
*   **Environment Injection**: Before the React SPA loads, Tauri injects `window.__COWORKER_HTTP__` and `window.__COWORKER_WS__` pointing to the sidecar's dynamic port [platform/surfaces/gui/src-tauri/src/lib.rs:6-7]().
*   **Orphan Prevention**: The sidecar is configured to exit if the parent process dies. This is handled by `_exit_when_orphaned` in the Python server, which polls the parent PID on POSIX or blocks on a process handle via `OpenProcess` on Windows [platform/coworker/server/run.py:17-31](), [platform/coworker/server/run.py:66-75]().
*   **System Tray**: Closing the main window merely hides it to keep background tasks running; the application only fully terminates via the "Quit" option in the system tray [platform/surfaces/gui/src-tauri/src/lib.rs:8-9]().

### Native Commands and Integration
Tauri exposes several native functions to the frontend via the `tauri.ts` bridge:
*   **Keep-Awake**: Prevents system sleep during long-running tasks. On macOS, this spawns `caffeinate`. On Windows, it uses a dedicated thread to call `SetThreadExecutionState` with `ES_CONTINUOUS | ES_SYSTEM_REQUIRED` [platform/surfaces/gui/src-tauri/src/lib.rs:121-185]().
*   **Autostart**: Manages opening the application at login using `tauri-plugin-autostart` [platform/surfaces/gui/src-tauri/src/lib.rs:31]().
*   **File System**: Provides a native `pickFolder` dialog for setting the scratch workspace [platform/surfaces/gui/src/components/Onboarding.tsx:86-89]().

### Desktop Shell Entity Map
The following diagram maps the Rust shell entities to the Python sidecar management logic.

Title: Desktop Shell to Sidecar Communication
```mermaid
graph TD
    subgraph "Rust (Tauri Shell)"
        A["src-tauri/src/lib.rs"] -- "spawns" --> B["ServerProcess"]
        C["server_bin()"] -- "locates" --> D["coworker-server binary"]
        E["free_port()"] -- "assigns" --> F["Sidecar Port"]
    end

    subgraph "Python (Sidecar Server)"
        G["coworker/server/run.py"] -- "calls" --> H["_exit_when_orphaned()"]
        H -- "watches" --> I["COWORKER_PARENT_PID"]
        J["main()"] -- "starts" --> K["uvicorn.run()"]
    end

    B -. "executes" .-> J
    F -. "injected into" .-> L["window.__COWORKER_HTTP__"]
```
Sources: [platform/surfaces/gui/src-tauri/src/lib.rs:33-77](), [platform/coworker/server/run.py:111-129](), [platform/coworker/server/run.py:17-40]()

## Build and Packaging Process

The release pipeline converts the Python source code into a standalone binary and bundles it within the native OS installer.

### Sidecar Bundling (PyInstaller)
The `coworker-server` is bundled into a single-file executable using PyInstaller. The `coworker-server.spec` file handles complex dependencies:
*   **Dynamic Imports**: Explicitly collects `uvicorn` protocols and `aisuite` submodules [platform/packaging/coworker-server.spec:42-55]().
*   **Resource Staging**: Includes `certifi` CA bundles for TLS and `tzdata` for Windows zoneinfo [platform/packaging/coworker-server.spec:50-64]().
*   **Experimental Features**: Excludes `coworker.connectors.experimental` by default unless `COWORKER_EXPERIMENTAL=1` is set [platform/packaging/coworker-server.spec:45-49]().
*   **Console Management**: The binary is built with `console=True` to ensure `stdout/stderr` are available for `uvicorn`. The Tauri shell hides the window on Windows using the `CREATE_NO_WINDOW` flag [platform/packaging/coworker-server.spec:96-98]().

### Installer Generation
1.  **macOS**: The `build_dmg.sh` script bundles the server, places it in Tauri's `externalBin` directory, runs `tauri build`, and wraps the resulting `.app` in a `.dmg` using `hdiutil` [platform/packaging/build_dmg.sh:27-47]().
2.  **Windows**: The `build_windows.ps1` script performs similar staging and generates both NSIS (`.exe`) and `.msi` installers [platform/packaging/build_windows.ps1:65-87]().

### Packaging Data Flow
Title: Source to Installer Transformation
```mermaid
graph LR
    subgraph "Source Space"
        A["Python Codebase"]
        B["React SPA (npm build)"]
    end

    subgraph "Build Space"
        C["PyInstaller (coworker-server.spec)"]
        D["Tauri CLI (tauri.conf.json)"]
    end

    subgraph "Artifact Space"
        E["coworker-server binary"]
        F["OpenCoworker.app / .exe"]
        G["DMG / MSI / NSIS"]
    end

    A --> C
    C --> E
    E -- "externalBin" --> D
    B -- "frontendDist" --> D
    D --> F
    F --> G
```
Sources: [platform/packaging/coworker-server.spec:72-100](), [platform/surfaces/gui/src-tauri/tauri.conf.json:6-30](), [platform/packaging/build_dmg.sh:27-47]()

## Release Pipeline (GitHub Actions)

The `.github/workflows/release.yml` workflow automates the creation of production-ready installers.

### CI/CD Workflow
*   **Triggers**: Runs on tag pushes matching `v*` or manual dispatch [.github/workflows/release.yml:31-34]().
*   **Provisioning**: Sets up Node 20, Rust stable, and a Python 3.12 virtual environment [.github/workflows/release.yml:57-71]().
*   **Matrix Build**: Executes parallel builds for `macos-latest` (Apple Silicon) and `windows-latest` [.github/workflows/release.yml:42-53]().

### macOS Notarization and Signing
For macOS, the pipeline performs full Apple notarization if secrets are present:
1.  **Signing**: Tauri signs the app and sidecar with a Developer ID Application certificate [.github/workflows/release.yml:17-22]().
2.  **Entitlements**: Applies `disable-library-validation` to allow the PyInstaller sidecar to load the Python shared library at runtime [platform/surfaces/gui/src-tauri/entitlements.plist:7-12]().
3.  **Notarization**: Submits the bundle to Apple via `notarytool` and staples the ticket [.github/workflows/release.yml:18-25]().

### Artifact Management
The workflow uploads installers with both versioned names and stable names (e.g., `OpenCoworker-macos-arm64.dmg`) to allow static download links from the project website [.github/workflows/release.yml:117-130](). Tagged runs create a **Draft GitHub Release** with generated release notes [.github/workflows/release.yml:138-155]().

Sources: [.github/workflows/release.yml:1-27](), [.github/workflows/release.yml:90-115](), [platform/surfaces/gui/src-tauri/entitlements.plist:1-13]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_pytest.yml](.github/workflows/run_pytest.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [aisuite/framework/asr_params.py](aisuite/framework/asr_params.py)
- [aisuite/providers/inception_provider.py](aisuite/providers/inception_provider.py)
- [tests/client/test_prerelease.py](tests/client/test_prerelease.py)
- [tests/providers/test_huggingface_provider.py](tests/providers/test_huggingface_provider.py)
- [tests/providers/test_inception_provider.py](tests/providers/test_inception_provider.py)
- [tests/test-data/test_audio.mp3](tests/test-data/test_audio.mp3)

</details>



This document provides information for developers who want to contribute to the aisuite library. It covers setting up a development environment, the contribution workflow, and testing procedures. For user-facing documentation about using aisuite, see [Getting Started](#2), and for information about specific features, refer to [Core Architecture](#3).

## Development Environment Setup

```mermaid
flowchart TD
    A["Prerequisites"] --> B["Fork Repository"]
    B --> C["Clone Locally"]
    C --> D["Create Branch"]
    D --> E["Install Poetry"]
    E --> F["poetry install --with dev,test"]
    F --> G["pre-commit install"]
    G --> H["Ready to Develop"]
```

To contribute to aisuite, you'll need to set up a proper development environment.

### Prerequisites

- **Python**: 3.10, 3.11, or 3.12 (as specified in `pyproject.toml`)
- **Git**: For version control
- **Poetry**: Dependency and package management

### Setting Up Your Environment

1. **Fork and Clone the Repository**

   First, [fork](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/fork-a-repo) the aisuite repository on GitHub, then clone your fork:

   ```bash
   git clone https://github.com/<YOUR_GITHUB_USER>/aisuite.git
   cd aisuite
   ```

2. **Create a Branch**

   Create a new branch for your changes:

   ```bash
   git checkout -B <username>/<description>
   ```

3. **Install Dependencies**

   Use Poetry to install development and test dependencies:

   ```bash
   poetry install --with dev,test
   ```

   This installs packages from the `[tool.poetry.group.dev.dependencies]` and `[tool.poetry.group.test.dependencies]` groups.

   To install optional provider dependencies:

   ```bash
   # Install all provider dependencies
   poetry install --all-extras
   
   # Or install specific provider dependencies
   poetry install -E openai -E anthropic -E deepgram
   ```

4. **Set Up Pre-commit Hooks**

   Install pre-commit hooks to ensure consistent code formatting with `black`:

   ```bash
   pre-commit install
   ```

   The pre-commit configuration automatically runs `black` on staged files before each commit.

Sources: [pyproject.toml:1-89](), [pyproject.toml:49-77]()

## Development Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Branch"]
    C --> D["Install Dependencies"]
    D --> E["Make Changes"]
    E --> F["Run Tests"]
    F --> G{Tests Pass?}
    G -- No --> E
    G -- Yes --> H["Commit Changes"]
    H --> I["Push to Fork"]
    I --> J["Create Pull Request"]
    J --> K["Code Review"]
    K --> L{Approved?}
    L -- No --> E
    L -- Yes --> M["Merge to Main"]
```

### Contribution Process

1. **Make Your Changes**
   - Follow the code style guidelines.
   - Add appropriate documentation.
   - Write tests for new functionality.

2. **Run Tests Locally**
   - Ensure all tests pass before submitting your changes.
   - Run pre-commit hooks to check code formatting.

3. **Commit and Push**
   - Make focused, atomic commits with clear messages.
   - Push your changes to your fork.

4. **Submit a Pull Request**
   - Provide a clear description of the changes.
   - Link to any related issues.

Sources: [CONTRIBUTING.md:195-205]()

## Code Style and Documentation

The project follows the [Google styleguide](https://github.com/google/styleguide/blob/gh-pages/pyguide.md#38-comments-and-docstrings) for code documentation. Code formatting is enforced using `black` (version 24.4.2+) via pre-commit hooks.

### Formatting Workflow

```mermaid
flowchart LR
    A["git add files"] --> B["git commit"]
    B --> C["pre-commit Hooks"]
    C --> D{"black Checks Pass?"}
    D -- No --> E["Auto-format Files"]
    E --> F["Commit Rejected"]
    F --> G["Review Changes"]
    G --> A
    D -- Yes --> H["Commit Succeeds"]
```

When you run `git commit`, pre-commit will:
1. Run `black` on staged Python files.
2. Apply automatic formatting corrections if needed.
3. Reject the commit if changes were made.
4. Require you to review, add, and re-commit the formatted files.

### Manual Formatting

Run formatters manually on all files:

```bash
pre-commit run --all-files
```

Run `black` directly on specific files:

```bash
poetry run black path/to/file.py
```

### Code Documentation Standards

Follow Google's docstring format. For example, the `transcriptions.create` method in `DeepgramProvider` uses this format: [aisuite/providers/deepgram_provider.py:68-79]().

Sources: [pyproject.toml:50-51](), [aisuite/providers/deepgram_provider.py:68-79]()

## Testing Framework

```mermaid
flowchart TD
    A["Tests"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["LLM Tests"]
    A --> E["MCP Server Tests"]
    
    B --> F["pytest -m 'not integration'"]
    C --> G["pytest -m integration"]
    D --> H["pytest -m llm"]
    E --> I["pytest -m mcp_server"]
    
    J["CI Pipeline"] --> K["GitHub Actions"]
    K --> L[".github/workflows/run_pytest.yml"]
    L --> M["Run Unit Tests Only"]
    M --> N["Python 3.10"]
    M --> O["Python 3.11"]
    M --> P["Python 3.12"]
```

The aisuite project uses `pytest` for testing. Tests are organized using pytest markers defined in `pyproject.toml` [pyproject.toml:82-88]():

| Marker | Purpose | API Keys Required | Cost |
|--------|---------|-------------------|------|
| (none) | Unit tests that don't interact with external services | No | Free |
| `integration` | Tests that interact with external services | Yes | May incur costs |
| `llm` | Tests that make real LLM API calls (subset of integration) | Yes | Incurs API costs |
| `mcp_server` | Tests requiring MCP server functionality (e.g., npx, external MCP servers) | Yes | Free/varies |

### Running Tests

To run all unit tests (excluding integration tests):

```bash
poetry run pytest -m "not integration"
```

This is what the CI pipeline runs automatically on every push [.github/workflows/run_pytest.yml:23]().

To run integration tests (requires API keys configured):

```bash
poetry run pytest -m integration
```

To run only LLM tests (subset of integration that makes API calls):

```bash
poetry run pytest -m llm
```

To run only MCP server tests:

```bash
poetry run pytest -m mcp_server
```

To run a specific test file:

```bash
poetry run pytest tests/path/to/test_file.py
```

To run tests with coverage reporting:

```bash
poetry run pytest --cov=aisuite --cov-report=html
```

Sources: [pyproject.toml:82-88](), [.github/workflows/run_pytest.yml:1-24](), [tests/client/test_prerelease.py:1-74]()

### Test Markers Usage

When writing tests, apply the appropriate markers:

```python
import pytest

# Unit test (no marker needed)
def test_provider_initialization():
    provider = SomeProvider(api_key="test")
    assert provider is not None

# Integration test
@pytest.mark.integration
def test_api_connection():
    client = ai.Client()
    # Tests that connect to external services

# LLM test (incurs costs)
@pytest.mark.llm
@pytest.mark.integration  # Also mark as integration
def test_model_response():
    client = ai.Client()
    response = client.chat.completions.create(
        model="openai:gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Hello"}]
    )
    assert response.choices[0].message.content
```

Sources: [pyproject.toml:82-88](), [tests/client/test_prerelease.py:41-42](), [tests/client/test_prerelease.py:84-85]()

### Writing Tests

When adding new functionality, include appropriate tests in the `tests/` directory. Tests should:

1. **Test both successful and error cases.**
2. **Mock external API calls in unit tests** - Use `unittest.mock.patch` to avoid real API calls [tests/providers/test_inception_provider.py:29-33]().
3. **Be isolated** - Tests should not depend on the results of other tests.
4. **Have clear assertions** - Verify expected behavior explicitly [tests/providers/test_inception_provider.py:46]().
5. **Use appropriate markers** - Apply `@pytest.mark.integration`, `@pytest.mark.llm`, or `@pytest.mark.mcp_server` as needed.

#### Example: Unit Test with Mocking

```python
from unittest.mock import MagicMock, patch
import pytest
from aisuite.providers.inception_provider import InceptionProvider

def test_inception_provider():
    """Test provider initialization and chat completion mocking."""
    provider = InceptionProvider()
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "mocked response"
    
    with patch.object(
        provider.client.chat.completions,
        "create",
        return_value=mock_response,
    ) as mock_create:
        response = provider.chat_completions_create(
            messages=[{"role": "user", "content": "Hello"}],
            model="mercury",
            temperature=0,
        )
        
        # Verify the mock was called correctly
        mock_create.assert_called_with(
            messages=[{"role": "user", "content": "Hello"}],
            model="mercury",
            temperature=0,
        )
        
        assert response.choices[0].message.content == "mocked response"
```

Sources: [tests/providers/test_inception_provider.py:1-47]()

#### Example: Integration Test with Parametrization

```python
@pytest.mark.integration
@pytest.mark.parametrize("model_id", [
    "openai:gpt-3.5-turbo",
    "anthropic:claude-3-5-sonnet-20240620",
    "mistral:open-mistral-7b"
])
def test_model_response(model_id: str):
    """Test that each model responds appropriately."""
    client = setup_client()
    messages = [{"role": "user", "content": "Hello"}]
    
    response = client.chat.completions.create(
        model=model_id,
        messages=messages,
        temperature=0.75
    )
    
    content = response.choices[0].message.content
    assert len(content) > 0
    assert isinstance(content, str)
```

Sources: [tests/client/test_prerelease.py:41-71]()

#### Example: Provider-Specific Integration Test

```python
@pytest.mark.integration
def test_deepgram_provider_specific_feature():
    """Test Deepgram-specific parameters are passed through correctly."""
    client = setup_client()
    
    result = client.audio.transcriptions.create(
        model="deepgram:nova-2",
        file="tests/test-data/test_audio.mp3",
        language="en",      # Common parameter
        punctuate=True,     # Deepgram-specific parameter
    )
    
    assert len(result.text) > 0
    # Verify provider-specific feature executed successfully
```

Sources: [tests/client/test_prerelease.py:145-174]()

## CI/CD Pipeline

```mermaid
flowchart LR
    A["Push/PR"] --> B["GitHub Actions Trigger"]
    B --> C["run_pytest.yml Workflow"]
    C --> D["Matrix Strategy"]
    D --> E["Python 3.10 Job"]
    D --> F["Python 3.11 Job"]
    D --> G["Python 3.12 Job"]
    
    E --> H["poetry install --all-extras --with test"]
    F --> H
    G --> H
    
    H --> I["poetry run pytest -m 'not integration'"]
    I --> J{Tests Pass?}
    J -- Yes --> K["Success ✓"]
    J -- No --> L["Failure ✗"]
```

The aisuite project uses GitHub Actions for continuous integration. The workflow is defined in `.github/workflows/run_pytest.yml` [.github/workflows/run_pytest.yml:1-24]().

### Pipeline Configuration

The CI pipeline runs on:
- **Triggers**: Every push and pull request.
- **Python versions**: 3.10, 3.11, 3.12 (matrix strategy).
- **Test scope**: Unit tests only (`-m "not integration"`) [.github/workflows/run_pytest.yml:23]().
- **Dependencies**: Installs all extras and test dependencies.

**Why Integration Tests Are Excluded:**
- Integration tests require API keys from multiple providers.
- Some tests incur API costs.
- External dependencies may cause flaky test results.
- Focus CI on fast, deterministic unit tests.

### Workflow Steps

```yaml
# From .github/workflows/run_pytest.yml
steps:
  - uses: actions/checkout@v4
  - name: Set up Python ${{ matrix.python-version }}
    uses: actions/setup-python@v5
  - name: Install dependencies
    run: |
      python -m pip install --upgrade pip
      pip install poetry
      poetry install --all-extras --with test
  - name: Test with pytest
    run: poetry run pytest -m "not integration"
```

Integration tests must be run manually by developers before submitting pull requests.

Sources: [.github/workflows/run_pytest.yml:1-24]()

## Pre-Release Testing

Before releasing a new version, run the pre-release tests to ensure compatibility with all supported providers:

```bash
poetry run pytest tests/client/test_prerelease.py -v
```

The pre-release test suite (`test_prerelease.py`) verifies:

**Chat Completions Testing:**
- Tests models: `anthropic:claude-3-5-sonnet-20240620`, `aws:meta.llama3-1-8b-instruct-v1:0`, `huggingface:mistralai/Mistral-7B-Instruct-v0.3`, `groq:llama3-8b-8192`, `mistral:open-mistral-7b`, `openai:gpt-3.5-turbo`, `cohere:command-r-plus-08-2024`, `inception:mercury` [tests/client/test_prerelease.py:18-27]().
- Sends a standardized pirate-themed prompt to each model [tests/client/test_prerelease.py:30-39]().
- Verifies responses contain expected content and are properly formatted [tests/client/test_prerelease.py:61-68]().

**ASR (Audio Transcription) Testing:**
- Tests models: `openai:whisper-1`, `deepgram:nova-2`, `google:latest_long`, `huggingface:openai/whisper-large-v3` [tests/client/test_prerelease.py:76-81]().
- Uses the test audio file at `tests/test-data/test_audio.mp3` [tests/client/test_prerelease.py:102]().
- Verifies portable parameter usage (e.g., `language="en"` works across all providers) [tests/client/test_prerelease.py:109]().
- Tests provider-specific features (e.g., `punctuate=True` for Deepgram) [tests/client/test_prerelease.py:162]().

You'll need valid API keys for all providers being tested. The test uses `python-dotenv` to load credentials from `.env` files [tests/client/test_prerelease.py:12]().

Sources: [tests/client/test_prerelease.py:1-243]()

## Complete Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Environment"
    participant GitHub as "GitHub"
    participant CI as "CI/CD Pipeline"
    
    Dev->>Local: 1. Fork & clone repo
    Dev->>Local: 2. git checkout -B username/feature
    Dev->>Local: 3. poetry install --with dev,test
    Dev->>Local: 4. pre-commit install
    Dev->>Local: 5. Make code changes
    Dev->>Local: 6. Write/update tests
    Dev->>Local: 7. poetry run pytest -m "not integration"
    Local-->>Dev: Unit tests result
    Dev->>Local: 8. poetry run pytest -m integration
    Local-->>Dev: Integration tests result
    Dev->>Local: 9. git commit (triggers pre-commit)
    Local-->>Dev: pre-commit checks (black formatting)
    Dev->>Local: 10. Fix formatting if needed
    Dev->>GitHub: 11. git push origin username/feature
    GitHub->>CI: 12. Trigger run_pytest.yml workflow
    CI->>CI: 13. Matrix build (Python 3.10, 3.11, 3.12)
    CI->>CI: 14. poetry run pytest -m "not integration"
    CI->>GitHub: 15. Report test results
    Dev->>GitHub: 16. Create Pull Request
    Note over GitHub: 17. Code review by maintainers
    GitHub->>Dev: 18. Request changes if needed
    Dev->>Local: 19. Address feedback
    Dev->>GitHub: 20. Push updates
    GitHub->>GitHub: 21. Approve & merge PR
```

### Key Checkpoints

Before pushing your changes, ensure:

1. **Unit tests pass**: `poetry run pytest -m "not integration"`.
2. **Integration tests pass** (if applicable): `poetry run pytest -m integration`.
3. **Code is formatted**: Pre-commit hooks run automatically, or run `pre-commit run --all-files`.
4. **Documentation is updated**: Add/update docstrings and wiki pages if needed.
5. **Examples work** (if applicable): Test any example code you've modified.

Sources: [.github/workflows/run_pytest.yml:1-24]()

## Child Pages

For more detailed information on specific development topics, see the following child pages:

- [Testing](#13.1) — Explain test structure, pytest markers (integration, llm, mcp_server), and running tests.
- [Adding New Providers](#13.2) — Step-by-step guide to implementing a new provider with the required interface and message conversion.
- [aisuite-code CLI](#13.3) — Document the aisuite-code command-line coding agent: installation, usage, /viewer command, approval-gated shell tools, and the reviewer subagent.
- [Contributing Guidelines](#13.4) — Development setup, code style (black, pre-commit), and contribution workflow.

## License

All contributions to aisuite must be compatible with the MIT License under which the project is distributed.

Sources: [LICENSE:1-19]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_pytest.yml](.github/workflows/run_pytest.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aisuite/framework/asr_params.py](aisuite/framework/asr_params.py)
- [aisuite/providers/inception_provider.py](aisuite/providers/inception_provider.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/client/test_prerelease.py](tests/client/test_prerelease.py)
- [tests/providers/test_huggingface_provider.py](tests/providers/test_huggingface_provider.py)
- [tests/providers/test_inception_provider.py](tests/providers/test_inception_provider.py)
- [tests/test-data/test_audio.mp3](tests/test-data/test_audio.mp3)

</details>



This document explains the testing infrastructure in aisuite, including test organization, test markers, running tests locally and in CI/CD, and common testing patterns. For information about contributing code changes, see [Contributing Guidelines](#13.4). For information about adding new providers with their tests, see [Adding New Providers](#13.2).

## Overview

The aisuite test suite uses `pytest` as the testing framework and is organized into multiple categories to support different testing scenarios:

- **Unit tests**: Fast, isolated tests with mocked dependencies that run in CI/CD.
- **Integration tests**: Tests that interact with real external services (LLM APIs, MCP servers).
- **Provider-specific tests**: Tests validating individual provider implementations.
- **Pre-release tests**: Comprehensive tests across all providers before version releases.

The test infrastructure supports testing across Python 3.10, 3.11, and 3.12 [pyproject.toml:11-11](), [.github/workflows/run_pytest.yml:9-10]().

**Sources:** [pyproject.toml:78-93](), [.github/workflows/run_pytest.yml:1-24]()

## Test Organization

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TestRoot["tests/"]
        ClientTests["tests/client/"]
        ProviderTests["tests/providers/"]
        TestData["tests/test-data/"]
        
        TestRoot --> ClientTests
        TestRoot --> ProviderTests
        TestRoot --> TestData
        
        PreRelease["test_prerelease.py<br/>Comprehensive pre-release tests"]
        InceptionTest["test_inception_provider.py<br/>Example provider unit test"]
        AudioFile["test_audio.mp3<br/>Audio file for ASR tests"]
        
        ClientTests --> PreRelease
        ProviderTests --> InceptionTest
        TestData --> AudioFile
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests<br/>Mocked, Fast"]
        IntegrationTests["Integration Tests<br/>@pytest.mark.integration"]
        LLMTests["LLM Tests<br/>@pytest.mark.llm"]
        MCPTests["MCP Server Tests<br/>@pytest.mark.mcp_server"]
        
        IntegrationTests --> LLMTests
        IntegrationTests --> MCPTests
    end
    
    PreRelease --> IntegrationTests
    InceptionTest --> UnitTests
```

### Test Categories and Markers

The test suite uses `pytest` markers defined in `pyproject.toml` to categorize tests by their requirements and resource usage [pyproject.toml:89-93]():

| Marker | Purpose | Resource Requirements | Run in CI |
|--------|---------|----------------------|-----------|
| (none) | Unit tests | None (mocked) | Yes |
| `integration` | Tests requiring external services | API keys, network access | No |
| `llm` | Tests making real LLM API calls | API keys, costs money | No |
| `mcp_server` | Tests requiring MCP servers | `npx`, external MCP servers | No |

**Sources:** [pyproject.toml:87-93]()

## Pytest Configuration

The `pytest` configuration is defined in `pyproject.toml` [pyproject.toml:87-93]():

```toml
[tool.pytest.ini_options]
testpaths="tests"
markers = [
    "integration: marks tests as integration tests that interact with external services",
    "llm: marks tests that make real LLM API calls and incur costs (subset of integration)",
    "mcp_server: marks tests that require MCP server functionality (e.g., npx, external MCP servers)",
]
```

This configuration:
- Sets the test discovery path to `tests/` [pyproject.toml:88-88]().
- Defines three custom markers for test categorization [pyproject.toml:89-93]().
- Allows selective test execution based on markers.

**Sources:** [pyproject.toml:87-93]()

## Running Tests

### Local Testing

```mermaid
graph LR
    subgraph "Test Execution Commands"
        AllTests["pytest<br/>Run all non-integration tests"]
        IntegTests["pytest -m integration<br/>Run integration tests only"]
        NoInteg["pytest -m 'not integration'<br/>Exclude integration tests"]
        Specific["pytest tests/providers/<br/>Run specific directory"]
    end
    
    subgraph "Prerequisites"
        Poetry["poetry install<br/>--all-extras --with test"]
        EnvVars[".env file<br/>API keys configured"]
        TestData["tests/test-data/<br/>Test audio files"]
    end
    
    Poetry --> AllTests
    Poetry --> IntegTests
    EnvVars --> IntegTests
    TestData --> IntegTests
```

**Basic Commands:**

```bash
# Install dependencies including test group
poetry install --all-extras --with test

# Run all unit tests (excludes integration tests by default)
poetry run pytest

# Run all tests including integration tests
poetry run pytest tests/

# Run only integration tests
poetry run pytest -m integration

# Run tests excluding integration tests (CI mode)
poetry run pytest -m "not integration"

# Run specific test file
poetry run pytest tests/client/test_prerelease.py
```

**Sources:** [pyproject.toml:75-81](), [.github/workflows/run_pytest.yml:21-23]()

### CI/CD Testing

```mermaid
sequenceDiagram
    participant Push as Code Push/PR
    participant GHA as GitHub Actions
    participant Matrix as Python Matrix
    participant Poetry as Poetry Install
    participant Pytest as Pytest Runner
    
    Push->>GHA: Trigger workflow
    GHA->>Matrix: Setup Python 3.10, 3.11, 3.12
    
    loop For each Python version
        Matrix->>Poetry: Install dependencies
        Poetry->>Poetry: poetry install --all-extras --with test
        Poetry->>Pytest: Run tests
        Pytest->>Pytest: pytest -m "not integration"
        Pytest->>Matrix: Report results
    end
    
    Matrix->>GHA: Aggregate results
    GHA->>Push: Pass/Fail status
```

The CI/CD pipeline runs on every push and pull request [.github/workflows/run_pytest.yml:3-3]():

1. **Matrix Testing**: Tests run on Python 3.10, 3.11, and 3.12 [.github/workflows/run_pytest.yml:10-10]().
2. **Dependency Installation**: Uses Poetry to install all extras and test dependencies [.github/workflows/run_pytest.yml:21-21]().
3. **Test Execution**: Runs only non-integration tests with `pytest -m "not integration"` [.github/workflows/run_pytest.yml:23-23]().

**Sources:** [.github/workflows/run_pytest.yml:1-24]()

## Test Patterns

### Unit Test Pattern with Mocking

```mermaid
graph LR
    subgraph "Unit Test Structure"
        Fixture["@pytest.fixture<br/>Set up environment"]
        MockSetup["Mock external dependencies<br/>patch(), MagicMock()"]
        TestFunc["Test function<br/>Assert behavior"]
        
        Fixture --> TestFunc
        MockSetup --> TestFunc
    end
    
    subgraph "Example: test_inception_provider.py"
        EnvFixture["set_api_key_env_var<br/>monkeypatch.setenv()"]
        ProviderMock["Mock OpenAI client<br/>patch.object()"]
        AssertResponse["Assert response content<br/>mock_create.assert_called_with()"]
        
        EnvFixture --> AssertResponse
        ProviderMock --> AssertResponse
    end
```

Unit tests use mocking to avoid external dependencies. For example, `test_inception_provider.py` mocks the underlying `openai.OpenAI` client [tests/providers/test_inception_provider.py:29-33]():

```python
# Fixture to set environment variables
@pytest.fixture(autouse=True)
def set_api_key_env_var(monkeypatch):
    monkeypatch.setenv("INCEPTION_API_KEY", "test-api-key")

# Test with mocked client
def test_inception_provider():
    provider = InceptionProvider()
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "mocked-text-response-from-model"
    
    with patch.object(
        provider.client.chat.completions, "create", 
        return_value=mock_response
    ) as mock_create:
        response = provider.chat_completions_create(
            messages=[{"role": "user", "content": "Hello!"}],
            model="mercury",
            temperature=0
        )
        
        mock_create.assert_called_with(...)
        assert response.choices[0].message.content == "mocked-text-response-from-model"
```

**Sources:** [tests/providers/test_inception_provider.py:1-47](), [aisuite/providers/inception_provider.py:6-35]()

### Integration Test Pattern

Integration tests interact with real services using the `Client` class [tests/client/test_prerelease.py:13-13]():

```python
def setup_client() -> ai.Client:
    """Initialize the AI client with environment variables."""
    load_dotenv(find_dotenv())
    return ai.Client()

@pytest.mark.integration
@pytest.mark.parametrize("model_id", [
    "anthropic:claude-3-5-sonnet-20240620",
    "openai:gpt-3.5-turbo",
    # ... more models
])
def test_model_pirate_response(model_id: str):
    client = setup_client()
    messages = get_test_messages()
    
    response = client.chat.completions.create(
        model=model_id, 
        messages=messages,
        temperature=0.75
    )
    
    content = response.choices[0].message.content.lower()
    assert "no rum no fun" in content or "no rum, no fun" in content
```

**Key characteristics:**
- Uses `@pytest.mark.integration` [tests/client/test_prerelease.py:41-41]().
- Uses `@pytest.mark.parametrize` to test multiple providers [tests/client/test_prerelease.py:42-42]().
- Loads real API keys from `.env` via `load_dotenv()` [tests/client/test_prerelease.py:12-12]().

**Sources:** [tests/client/test_prerelease.py:1-72]()

## Pre-Release Testing

The pre-release test suite (`test_prerelease.py`) provides comprehensive validation before releasing new versions [tests/client/test_prerelease.py:1-2]():

### LLM Provider Testing

Tests 8 different LLM providers with a standardized pirate-themed prompt [tests/client/test_prerelease.py:18-27]():

```python
def get_test_models() -> List[str]:
    return [
        "anthropic:claude-3-5-sonnet-20240620",
        "aws:meta.llama3-1-8b-instruct-v1:0",
        "huggingface:mistralai/Mistral-7B-Instruct-v0.3",
        "groq:llama3-8b-8192",
        "mistral:open-mistral-7b",
        "openai:gpt-3.5-turbo",
        "cohere:command-r-plus-08-2024",
        "inception:mercury",
    ]
```

**Sources:** [tests/client/test_prerelease.py:16-72]()

### ASR Provider Testing

Tests 4 ASR providers (`openai`, `deepgram`, `google`, `huggingface`) [tests/client/test_prerelease.py:76-81]():

```python
# Test portable code across providers
@pytest.mark.integration
@pytest.mark.parametrize("model_id", get_test_asr_models())
def test_asr_portable_transcription(model_id: str):
    result = client.audio.transcriptions.create(
        model=model_id,
        file="tests/test-data/test_audio.mp3",
        language="en",  # Common param auto-mapped for each provider
    )
    assert len(result.text) > 0
```

**Test Coverage:**
1. **Portability**: Same code works across all ASR providers [tests/client/test_prerelease.py:86-143]().
2. **Common parameters**: `language` parameter correctly mapped (e.g., auto-transformed to `language_code="en-US"` for Google) [tests/client/test_prerelease.py:178-200](), [aisuite/framework/asr_params.py:133-155]().
3. **Provider-specific features**: Deepgram's `punctuate` parameter [tests/client/test_prerelease.py:146-175]().
4. **Content validation**: Verifies transcription contains keywords from `tests/test-data/test_audio.mp3` [tests/client/test_prerelease.py:122-130]().

**Sources:** [tests/client/test_prerelease.py:74-200](), [aisuite/framework/asr_params.py:17-38]()

## Test Data

The repository includes test data files for integration testing:

| File | Purpose | Used By |
|------|---------|---------|
| `tests/test-data/test_audio.mp3` | Audio file for ASR testing | ASR integration tests |

The test audio contains a joke: "Why did the scarecrow win an award? Because he was outstanding in the field." [tests/client/test_prerelease.py:122-122]().

**Sources:** [tests/test-data/test_audio.mp3:1-33](), [tests/client/test_prerelease.py:102-102]()

## Test Dependencies

The project uses Poetry for dependency management. Test-specific dependencies are defined in the `test` group [pyproject.toml:75-81]():

- `pytest ^8.2.2` [pyproject.toml:79-79]()
- `pytest-cov ^6.0.0` [pyproject.toml:80-80]()
- `pytest-asyncio ^0.24.0` [pyproject.toml:81-81]()

**Sources:** [pyproject.toml:75-81]()

## Writing New Tests

### For New Providers

When adding a new provider, create a test file in `tests/providers/`. For instance, `test_huggingface_provider.py` demonstrates testing ASR functionality with mocked `requests.post` calls [tests/providers/test_huggingface_provider.py:66-68]():

```python
def test_audio_transcriptions_create_success(
    self, huggingface_provider, mock_huggingface_response
):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_huggingface_response

    with patch("builtins.open", mock_open(read_data=b"fake audio data")), patch(
        "requests.post", return_value=mock_response
    ) as mock_post:
        result = huggingface_provider.audio.transcriptions.create(
            model="huggingface:openai/whisper-large-v3", file="test_audio.wav"
        )
        assert isinstance(result, TranscriptionResult)
```

**Sources:** [tests/providers/test_huggingface_provider.py:58-93]()

### For Pre-Release Testing

Add new provider to the relevant test list in `tests/client/test_prerelease.py` to ensure it is validated before each release [tests/client/test_prerelease.py:16-28]().

**Sources:** [tests/client/test_prerelease.py:16-28]()

---

# Page: Adding New Providers

# Adding New Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/aws_provider.py](aisuite/providers/aws_provider.py)
- [aisuite/providers/cerebras_provider.py](aisuite/providers/cerebras_provider.py)
- [aisuite/providers/deepseek_provider.py](aisuite/providers/deepseek_provider.py)
- [aisuite/providers/message_converter.py](aisuite/providers/message_converter.py)
- [aisuite/providers/mistral_provider.py](aisuite/providers/mistral_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [aisuite/providers/xai_provider.py](aisuite/providers/xai_provider.py)
- [aisuite/utils/utils.py](aisuite/utils/utils.py)
- [guides/README.md](guides/README.md)
- [guides/deepseek.md](guides/deepseek.md)
- [guides/mistral.md](guides/mistral.md)
- [guides/xai.md](guides/xai.md)

</details>



This guide provides a step-by-step process for implementing new providers in aisuite. A provider is a wrapper around an AI service's SDK that implements aisuite's standardized interface, enabling seamless integration with the rest of the framework.

For information about how the existing provider system works architecturally, see [Provider System](#3.2). For documentation on specific providers, see [Providers](#9).

---

## Provider Architecture Requirements

New providers must implement the abstract base class defined in the framework and follow specific naming conventions to enable automatic discovery and loading.

### Required Base Classes and Methods

Title: Provider Class Hierarchy and Interface
```mermaid
graph TB
    subgraph "Abstract Base Classes"
        ProviderABC["Provider (ABC)<br/>aisuite/provider.py:23-31"]
        AudioABC["Audio (ABC)<br/>aisuite/provider.py:68-72"]
        TranscriptionABC["Audio.Transcription (ABC)<br/>aisuite/provider.py:74-97"]
    end
    
    subgraph "Required Implementation"
        ChatMethod["chat_completions_create()<br/>model, messages, **kwargs"]
        AudioCreate["transcriptions.create()<br/>Optional for ASR providers"]
        AudioStream["transcriptions.create_stream_output()<br/>Optional for streaming"]
    end
    
    subgraph "Discovery System"
        ProviderFactory["ProviderFactory.create_provider()<br/>aisuite/provider.py:40-58"]
        NamingConvention["File: provider_provider.py<br/>Class: ProviderProvider"]
        ProvidersDir["aisuite/providers/<br/>directory"]
    end
    
    subgraph "Your Implementation"
        YourFile["yourprovider_provider.py"]
        YourClass["YourproviderProvider(Provider)"]
        YourInit["__init__(**config)"]
        YourChat["chat_completions_create()"]
    end
    
    ProviderABC --> ChatMethod
    AudioABC --> TranscriptionABC
    TranscriptionABC --> AudioCreate
    TranscriptionABC --> AudioStream
    
    ProviderFactory --> NamingConvention
    NamingConvention --> ProvidersDir
    
    YourFile --> ProvidersDir
    YourClass --> ProviderABC
    YourInit --> YourClass
    YourChat --> ChatMethod
```
**Sources:** [aisuite/provider.py:23-98]()

---

## File Naming Convention

The `ProviderFactory` uses a strict naming convention to discover providers dynamically:

| Component | Pattern | Example |
|-----------|---------|---------|
| **File Name** | `{provider}_provider.py` | `deepseek_provider.py` |
| **Class Name** | `{Provider.capitalize()}Provider` | `DeepseekProvider` |
| **Location** | `aisuite/providers/` | `aisuite/providers/deepseek_provider.py` |
| **Provider Key** | Lowercase base name | `deepseek` |

The factory constructs the module path as `aisuite.providers.{provider}_provider` and looks for a class named `{Provider.capitalize()}Provider` [aisuite/provider.py:42-46](). The provider key used in model strings (e.g., `"deepseek:deepseek-chat"`) must match the file's base name [aisuite/provider.py:61-65]().

**Sources:** [aisuite/provider.py:40-65]()

---

## Minimal Chat Provider Implementation

Every provider follows this pattern:
1. **Import dependencies** - Provider SDK, base classes, converters.
2. **Define message converter** - Convert between aisuite and native formats.
3. **Implement provider class** - Inherit from `Provider` [aisuite/provider.py:23]().
4. **Initialize configuration** - Extract credentials, create client.
5. **Implement chat method** - Make API calls, handle responses.

Title: Provider Implementation Data Flow
```mermaid
graph LR
    subgraph "Implementation Components"
        Init["__init__(**config)<br/>- Extract API key<br/>- Initialize SDK client<br/>- Create message converter"]
        ChatMethod["chat_completions_create()<br/>- Convert request<br/>- Call provider SDK<br/>- Convert response<br/>- Handle errors"]
        Converter["MessageConverter<br/>- convert_request()<br/>- convert_response()"]
    end
    
    subgraph "Dependencies"
        ProviderSDK["Provider SDK<br/>e.g., openai, mistralai"]
        EnvVars["Environment Variables<br/>.env.sample"]
        BaseClass["Provider (ABC)"]
    end
    
    subgraph "Response Format"
        ResponseObj["ChatCompletionResponse<br/>aisuite/framework/__init__.py"]
        MessageObj["Message objects<br/>aisuite/framework/message.py"]
    end
    
    EnvVars --> Init
    ProviderSDK --> Init
    BaseClass --> Init
    
    Init --> ChatMethod
    Converter --> ChatMethod
    
    ChatMethod --> ResponseObj
    ResponseObj --> MessageObj
```
**Sources:** [aisuite/providers/deepseek_provider.py:10-50](), [aisuite/providers/cerebras_provider.py:15-45]()

---

## Step 1: File and Class Setup

Create a new file in `aisuite/providers/` following the naming convention:
`aisuite/providers/yourprovider_provider.py`

Define the basic structure:
```python
import os
from aisuite.provider import Provider, LLMError
from aisuite.providers.message_converter import OpenAICompliantMessageConverter

class YourproviderProvider(Provider):
    def __init__(self, **config):
        # Configuration setup (Step 2)
        pass

    def chat_completions_create(self, model, messages, **kwargs):
        # Implementation (Step 4)
        pass
```
**Sources:** [aisuite/providers/deepseek_provider.py:1-14](), [aisuite/providers/cerebras_provider.py:1-16]()

---

## Step 2: Configuration and Initialization

The `__init__` method must:
1. Extract API credentials from `**config` or environment variables [aisuite/providers/openai_provider.py:21]().
2. Validate required credentials [aisuite/providers/openai_provider.py:22-25]().
3. Initialize the provider's SDK client [aisuite/providers/openai_provider.py:32]().
4. Create a message converter instance [aisuite/providers/openai_provider.py:33]().

### Example: DeepSeek Provider Configuration
[aisuite/providers/deepseek_provider.py:13-36]() demonstrates:
- Extracting API key from config or `DEEPSEEK_API_KEY`.
- Setting a custom `base_url` for the provider [aisuite/providers/deepseek_provider.py:25]().
- Passing the config to the `openai.OpenAI` constructor.
- Initializing `OpenAICompliantMessageConverter`.

**Sources:** [aisuite/providers/deepseek_provider.py:13-36](), [aisuite/providers/openai_provider.py:15-38](), [aisuite/providers/mistral_provider.py:44-58]()

---

## Step 3: Message Conversion

Most providers require converting between aisuite's OpenAI-compatible format and their native format.

### Option A: Using OpenAICompliantMessageConverter
If your provider uses OpenAI-compatible message format:
- [aisuite/providers/deepseek_provider.py:36]() shows direct usage.
- [aisuite/providers/mistral_provider.py:16-25]() shows subclassing `OpenAICompliantMessageConverter` to handle specific response objects via `model_dump()`.

### Option B: Custom Message Converter
For providers with non-OpenAI formats (like AWS Bedrock), implement a custom converter:
- [aisuite/providers/aws_provider.py:35-166]() demonstrates `BedrockMessageConverter` with:
    - `convert_request()`: Transforms messages to Bedrock's structure (handling system messages and tool results) [aisuite/providers/aws_provider.py:39-77]().
    - `convert_response()`: Normalizes Bedrock responses to `ChatCompletionResponse` [aisuite/providers/aws_provider.py:167-209]().

**Sources:** [aisuite/providers/message_converter.py:11-81](), [aisuite/providers/aws_provider.py:35-209](), [aisuite/providers/mistral_provider.py:16-26]()

---

## Step 4: Implementing chat_completions_create

This method handles the actual API request.

### Implementation Pattern
1. **Transform Messages**: Use the converter's `convert_request` [aisuite/providers/openai_provider.py:43]().
2. **SDK Call**: Call the provider's completion method inside a `try` block [aisuite/providers/openai_provider.py:42-48]().
3. **Response Normalization**: Convert the SDK response using `convert_response` [aisuite/providers/deepseek_provider.py:47]().
4. **Error Handling**: Catch exceptions and raise `LLMError` [aisuite/providers/openai_provider.py:50-51]().

### Example: Cerebras Provider
[aisuite/providers/cerebras_provider.py:22-44]() shows how to catch specific provider exceptions (like `RateLimitError`) while wrapping others in `LLMError`.

**Sources:** [aisuite/providers/openai_provider.py:39-51](), [aisuite/providers/deepseek_provider.py:38-49](), [aisuite/providers/cerebras_provider.py:22-44]()

---

## Step 5: Adding Audio/ASR Support (Optional)

To add audio transcription, implement the `Audio.Transcription` interface [aisuite/provider.py:74-97]().

1. **Initialization**: In the provider's `__init__`, instantiate an `Audio` object and assign a `Transcription` subclass [aisuite/providers/openai_provider.py:36-37]().
2. **Implementation**: Implement `create()` for batch transcription [aisuite/providers/openai_provider.py:68-110]().
3. **Streaming**: Optionally implement `create_stream_output()` for real-time transcription [aisuite/providers/openai_provider.py:111-173]().

The response should be normalized into a `TranscriptionResult` [aisuite/framework/message.py:140-173]().

**Sources:** [aisuite/provider.py:68-97](), [aisuite/providers/openai_provider.py:55-173](), [aisuite/framework/message.py:140-173]()

---

## Dynamic Provider Discovery

The `ProviderFactory` automatically discovers your provider without requiring registration.

Title: Provider Discovery and Factory Process
```mermaid
graph TB
    Request["client.chat.completions.create<br/>'yourprovider:model-name', ...)"]
    
    subgraph "ProviderFactory Process"
        Parse["Parse model string<br/>provider_key = 'yourprovider'"]
        Construct["Construct paths:<br/>module = 'aisuite.providers.yourprovider_provider'<br/>class = 'YourproviderProvider'"]
        Import["importlib.import_module(module)<br/>aisuite/provider.py:50"]
        GetClass["getattr(module, class_name)<br/>aisuite/provider.py:57"]
        Instantiate["provider_class(**config)<br/>aisuite/provider.py:58"]
    end
    
    subgraph "Provider Instance"
        Cached["Cache provider instance<br/>in self.providers dict<br/>aisuite/client.py:62"]
        Execute["provider.chat_completions_create()"]
    end
    
    Request --> Parse
    Parse --> Construct
    Construct --> Import
    Import --> GetClass
    GetClass --> Instantiate
    Instantiate --> Cached
    Cached --> Execute
```

The factory construct module paths and class names dynamically [aisuite/provider.py:40-58](). This means adding a provider requires **only creating the file** in the `providers` directory—no manual registration is needed.

**Sources:** [aisuite/provider.py:34-65](), [aisuite/client.py:58-64]()

---

# Page: aisuite-code CLI

# aisuite-code CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/tracing/static/viewer/assets/index-C29aAR1d.js](aisuite/tracing/static/viewer/assets/index-C29aAR1d.js)
- [aisuite/tracing/static/viewer/assets/index-C2bMCWqj.css](aisuite/tracing/static/viewer/assets/index-C2bMCWqj.css)
- [aisuite/tracing/static/viewer/index.html](aisuite/tracing/static/viewer/index.html)
- [cli/py/aisuite-code-cli/README.md](cli/py/aisuite-code-cli/README.md)
- [cli/py/aisuite-code-cli/TRY_IT.md](cli/py/aisuite-code-cli/TRY_IT.md)
- [cli/py/aisuite-code-cli/aisuite_code_cli/__init__.py](cli/py/aisuite-code-cli/aisuite_code_cli/__init__.py)
- [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py](cli/py/aisuite-code-cli/aisuite_code_cli/agent.py)
- [tests/cli/test_aisuite_code_cli.py](tests/cli/test_aisuite_code_cli.py)

</details>



The `aisuite-code` CLI is a local coding agent built on the `aisuite` agent framework. It provides a command-line interface for interacting with LLMs to perform coding tasks such as file manipulation, git operations, and shell command execution within a specific project directory [cli/py/aisuite-code-cli/README.md:1-6]().

## Installation and Setup

The CLI is packaged as a standalone Python project within the `aisuite` repository.

### Prerequisites
The CLI depends on the `openai` provider by default, as it uses `openai:gpt-4o-mini` as the default model [cli/py/aisuite-code-cli/README.md:22-23](). Users must set the `OPENAI_API_KEY` environment variable or provide a `.env` file [cli/py/aisuite-code-cli/README.md:23-24]().

### Installation Steps
1. Navigate to the package directory: `cd cli/py/aisuite-code-cli` [cli/py/aisuite-code-cli/README.md:11]().
2. Install dependencies using Poetry: `python3 -m poetry install` [cli/py/aisuite-code-cli/README.md:12]().
3. Run the agent: `python3 -m poetry run aisuite-code --cwd /path/to/project` [cli/py/aisuite-code-cli/README.md:13]().

Alternatively, a convenience shim is provided at the repository root: `./scripts/aisuite-code --cwd /path/to/project` [cli/py/aisuite-code-cli/README.md:16-19]().

**Sources:** [cli/py/aisuite-code-cli/README.md:1-24](), [tests/cli/test_aisuite_code_cli.py:61-72]()

## CLI Usage and Configuration

The CLI behavior is governed by the `CliConfig` class, which handles arguments such as the target directory, model selection, and security policies.

### Command-Line Arguments
The `parse_args` function processes the following key configurations:
*   `--model`: Specifies the provider and model string (default: `openai:gpt-4o-mini`) [tests/cli/test_aisuite_code_cli.py:77-78]().
*   `--cwd`: The working directory the agent is allowed to access [tests/cli/test_aisuite_code_cli.py:79-80]().
*   `--read-only`: Disables file write operations [tests/cli/test_aisuite_code_cli.py:102]().
*   `--allow-shell-all`: Permits all shell commands without restriction [tests/cli/test_aisuite_code_cli.py:92]().
*   `--viewer`: Automatically starts the local trace viewer on launch [tests/cli/test_aisuite_code_cli.py:107]().
*   `--no-reviewer`: Disables the internal reviewer subagent [tests/cli/test_aisuite_code_cli.py:108]().

### Internal Commands
While inside the CLI loop, the following slash-commands are available:
*   `/status`: Displays current model, CWD, trace file location, and shell policy [cli/py/aisuite-code-cli/TRY_IT.md:49]().
*   `/viewer start`: Launches the local trace viewer [cli/py/aisuite-code-cli/TRY_IT.md:48]().
*   `/help`: Lists available commands [cli/py/aisuite-code-cli/README.md:29]().
*   `/clear`: Clears the conversation history [cli/py/aisuite-code-cli/README.md:33]().

**Sources:** [tests/cli/test_aisuite_code_cli.py:74-116](), [cli/py/aisuite-code-cli/README.md:26-35](), [cli/py/aisuite-code-cli/TRY_IT.md:44-50]()

## Agent Architecture

The CLI instantiates an `ai.Agent` named `aisuite_code` using the `build_agent` factory function [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:8-22]().

### Toolkits and Capabilities
The agent is equipped with three primary toolkits configured for the target `cwd`:
1.  **File Tools**: `write_file`, `replace_in_file`, and `apply_patch` for manipulating code [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:52-55]().
2.  **Git Tools**: `git_status` and `git_diff` for version control inspection [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:56]().
3.  **Shell Tools**: `run_shell` for executing builds, tests, or other CLI utilities [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:57-61]().

### Code-to-Natural-Language Mapping

| Code Entity | System Role | Description |
| :--- | :--- | :--- |
| `CodeCli` | CLI Application | Manages the main REPL loop and terminal I/O [cli/py/aisuite-code-cli/aisuite_code_cli/app.py:3]() |
| `build_agent` | Agent Factory | Constructs the primary `aisuite_code` agent with instructions and tools [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:8]() |
| `_coding_tools` | Tool Registry | Aggregates `files`, `git`, and `shell` toolkits [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:50]() |
| `ApprovalController` | Gatekeeper | Intercepts tool calls to prompt the user for permission [tests/cli/test_aisuite_code_cli.py:22]() |

**Sources:** [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:1-62](), [tests/cli/test_aisuite_code_cli.py:118-145]()

## Approval-Gated Tools

To ensure safety, the CLI implements an approval-gated policy for destructive or external actions.

### Approval Logic
*   **Read-only operations**: Tools like `git_status` or reading files do not require approval [cli/py/aisuite-code-cli/TRY_IT.md:45]().
*   **Write/Shell operations**: Operations that modify the filesystem or run shell commands prompt the user [cli/py/aisuite-code-cli/TRY_IT.md:46]().

### Approval Options
When a tool call is intercepted by the `ApprovalController`, the user is presented with several options:
1.  **Allow once**: Execute this specific call.
2.  **Deny**: Skip execution.
3.  **Always allow tool**: Allow all future calls to this specific tool (e.g., `write_file`) for the remainder of the session.
4.  **Always allow command**: Specifically for shell tools, allow this exact command string (e.g., `npm run build`) for the session [cli/py/aisuite-code-cli/TRY_IT.md:47]().

**Sources:** [cli/py/aisuite-code-cli/TRY_IT.md:44-47](), [tests/cli/test_aisuite_code_cli.py:22]()

## Reviewer Subagent

The CLI includes a specialized **Reviewer Subagent** to provide a second opinion on code changes.

### Implementation
The reviewer is built via `build_reviewer_agent` [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:31](). It is a read-only agent that can inspect files but cannot edit them or run shell commands [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:39-44]().

### Integration
The primary agent accesses the reviewer through the `review_changes` tool [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:11-20](). This tool is an `agent_tool`, which means calling it triggers a sub-turn where the reviewer agent executes its own logic and returns a summary to the main agent [tests/cli/test_aisuite_code_cli.py:194-211]().

### Data Flow: Reviewer Subagent Execution
The following diagram illustrates how the main agent delegates work to the reviewer.

```mermaid
graph TD
    subgraph "Main Agent: aisuite_code"
        A["User Prompt"] --> B["Main Agent Loop"]
        B --> C{"Decision: Need Review?"}
    end

    subgraph "Subagent: reviewer"
        C -- "Call review_changes()" --> D["Reviewer Agent"]
        D --> E["ai.toolkits.files (read-only)"]
        E --> D
        D -- "Return findings" --> B
    end

    B --> F["Final Response to User"]
```

**Sources:** [cli/py/aisuite-code-cli/aisuite_code_cli/agent.py:10-47](), [tests/cli/test_aisuite_code_cli.py:163-191]()

## Trace Viewer Integration

The CLI integrates with the `aisuite` tracing system to provide visibility into agent reasoning and tool execution.

### Trace Generation
Every turn in the CLI is recorded as a trace. By default, these are saved to `.aisuite/code.jsonl` within the configured CWD [tests/cli/test_aisuite_code_cli.py:88]().

### The /viewer Command
The CLI can launch a local web server to visualize these traces. The viewer UI is a React-based application [aisuite/tracing/static/viewer/index.html:1-14]().
*   `--viewer` flag: Starts the server on startup [tests/cli/test_aisuite_code_cli.py:107]().
*   `/viewer start`: Starts the server manually during a session [cli/py/aisuite-code-cli/TRY_IT.md:48]().

### Component Architecture

```mermaid
graph LR
    subgraph "CLI Process"
        CLI["CodeCli"] --> AS["ai.Agent"]
        AS --> TS["TraceSink"]
        TS --> JF[".aisuite/code.jsonl"]
    end

    subgraph "Viewer Process"
        VS["ViewerServer"] --> JF
        JF --> UI["React UI (index.html)"]
    end
```

**Sources:** [tests/cli/test_aisuite_code_cli.py:81-93](), [cli/py/aisuite-code-cli/README.md:4-6](), [aisuite/tracing/static/viewer/index.html:1-14]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document provides guidelines for developers contributing to the aisuite codebase. It covers development environment setup, code style standards, testing requirements, and the contribution workflow.

For guidance on implementing new providers specifically, see [13.2 Adding New Providers](). For information about the test structure and running tests, see [13.1 Testing]().

---

## Purpose and Scope

This page documents the development practices, tooling, and workflow required to contribute code to the aisuite repository. It includes:

- **Development Environment Setup**: Installing dependencies and preparing your local environment.
- **Code Formatting and Linting**: Automated tools (Black, pre-commit) for consistent code style.
- **Contribution Workflow**: Guidelines for reporting bugs, suggesting enhancements, and submitting pull requests.
- **Documentation Requirements**: Standards for code comments, docstrings, and wiki updates.

---

## Development Environment Setup

The aisuite project uses **Poetry** for dependency management and packaging [pyproject.toml:1-18](). The development workflow requires Python 3.10 or higher [pyproject.toml:17-17]().

### Initial Setup

1. **Clone the repository**:
```bash
git clone https://github.com/andrewyng/aisuite.git
cd aisuite
```

2. **Install Poetry** (if not already installed):
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

3. **Install development dependencies**:
```bash
poetry install --with dev,test
```

This installs all packages defined in the `[tool.poetry.group.dev.dependencies]` and `[tool.poetry.group.test.dependencies]` sections [pyproject.toml:34-47](), including testing frameworks, linters, and provider SDKs for development.

### Dependency Groups

The project organizes dependencies into several groups:

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| **Main** | Core runtime dependencies | `docstring-parser`, `httpx` [pyproject.toml:19-21]() |
| **Dev** | Development tools | `black`, `pre-commit`, `python-dotenv` [pyproject.toml:34-40]() |
| **Test** | Testing frameworks | `pytest`, `pytest-cov`, `pytest-asyncio` [pyproject.toml:42-47]() |
| **Provider Extras** | Optional provider-specific packages | `anthropic`, `boto3`, `openai`, `vertexai`, etc. [pyproject.toml:53-68]() |

### Installing Provider Dependencies

To work on specific providers, install their optional dependencies:

```bash
# Install all provider dependencies
poetry install --extras all

# Or install specific providers
poetry install --extras "openai anthropic google"
```

The available extras are defined in `[tool.poetry.extras]` [pyproject.toml:53-68]().

### Virtual Environment Activation

Poetry creates an isolated virtual environment. Activate it with:

```bash
poetry shell
```

**Diagram: Development Environment Setup Flow**

```mermaid
graph TB
    subgraph "Repository_Structure"
        Root["/aisuite/"]
        PyProject["pyproject.toml (Dependencies & Config)"]
        PreCommit[".pre-commit-config.yaml (Git Hooks)"]
        
        SrcDir["aisuite/ (source)"]
        TestDir["tests/"]
        ProviderDir["aisuite/providers/"]
    end
    
    subgraph "Development_Tools"
        Poetry["poetry (Dependency Manager)"]
        Black["black (Code Formatter)"]
        PreCommitTool["pre-commit (Git Hook Manager)"]
        Pytest["pytest (Test Runner)"]
    end
    
    subgraph "Installation_Commands"
        Install["poetry install --with dev,test"]
        Extras["poetry install --extras all"]
        Shell["poetry shell"]
    end
    
    Root --> PyProject
    Root --> PreCommit
    Root --> SrcDir
    Root --> TestDir
    SrcDir --> ProviderDir
    
    PyProject --> Poetry
    PreCommit --> PreCommitTool
    PyProject --> Black
    PyProject --> Pytest
    
    Poetry --> Install
    Poetry --> Extras
    Poetry --> Shell
    
    Install --> SrcDir
    Install --> TestDir
    Extras --> ProviderDir
```

**Sources**: [pyproject.toml:1-89]()

---

## Code Formatting and Style

The project enforces consistent code style using automated tools.

### Black Code Formatter

All Python code must be formatted with **Black**, the opinionated Python code formatter. Configuration is specified in `pyproject.toml` [pyproject.toml:49-51](). The project also uses a GitHub Action to enforce linting on every push and pull request [.github/workflows/black.yml:1-10]().

Run Black manually:
```bash
poetry run black .
```

### Pre-commit Hooks

The repository uses `pre-commit` to automatically enforce code style before commits.

#### Installing Pre-commit Hooks
After cloning and installing dependencies, set up the hooks:
```bash
poetry run pre-commit install
```

#### Pre-commit Hook Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant PreCommit as "pre-commit"
    participant Black as "black"
    
    Dev->>Git: git commit -m "feat: add provider"
    Git->>PreCommit: Trigger hooks
    
    PreCommit->>Black: Run black formatter
    
    alt "Code needs formatting"
        Black->>Black: Reformat files
        Black-->>PreCommit: Files modified
        PreCommit-->>Git: Commit blocked
        Git-->>Dev: "Files reformatted, stage and commit again"
    else "Code is clean"
        Black-->>PreCommit: All files formatted
        PreCommit-->>Git: Success
        Git-->>Dev: Commit successful
    end
```

**Sources**: [pyproject.toml:36-36](), [pyproject.toml:49-51](), [.github/workflows/black.yml:1-10]()

---

## Contribution Workflow

We welcome contributions of all types, from bug reports to new features [CONTRIBUTING.MD:4-9]().

### Reporting Bugs

Before submitting a bug report, please:
- Verify you are using the latest version [CONTRIBUTING.MD:66-66]().
- Search existing [Issues](https://github.com/andrewyng/aisuite/issues) to see if the bug has been reported [CONTRIBUTING.MD:70-71]().
- Collect technical context: Stack trace, OS, Python version, and reproduction steps [CONTRIBUTING.MD:74-81]().

**Security Note**: Never report security vulnerabilities in public issues. Send sensitive bugs to `joaquin.dominguez@proton.me` [CONTRIBUTING.MD:84-86]().

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues [CONTRIBUTING.MD:132-132]().
- Use a clear and descriptive title [CONTRIBUTING.MD:134-134]().
- Provide a step-by-step description of the suggested enhancement [CONTRIBUTING.MD:135-135]().

### Your First Code Contribution

1. **Fork the repository** and create a feature branch from `main`.
2. **Implement changes** following the style guidelines.
3. **Run tests** locally using `pytest`.
4. **Submit a Pull Request** with a clear description of the changes.

### Commit Messages

Use clear, descriptive commit messages. While not strictly enforced by a tool, imperative mood is preferred (e.g., "Add Mistral provider support" instead of "Added Mistral support") [CONTRIBUTING.MD:28-28]().

**Sources**: [CONTRIBUTING.MD:1-135]()

---

## Testing Requirements

All contributions must include appropriate test coverage. The test suite uses **pytest** with custom markers [pyproject.toml:70-89]().

| Marker | Purpose | Usage |
|--------|---------|-------|
| `@pytest.mark.integration` | Tests interacting with external services | `pytest -m integration` |
| `@pytest.mark.llm` | Tests making real LLM API calls (costs money) | `pytest -m llm` |
| `@pytest.mark.mcp_server` | Tests requiring MCP server functionality | `pytest -m mcp_server` |

Run tests excluding expensive LLM calls:
```bash
poetry run pytest -m "not llm"
```

**Sources**: [pyproject.toml:70-89]()

---

## Legal Notice

When contributing to this project, you must agree that you have authored 100% of the content, that you have the necessary rights, and that the content may be provided under the project's MIT License [CONTRIBUTING.MD:52-55](), [LICENSE:1-18]().

**Sources**: [CONTRIBUTING.MD:52-55](), [LICENSE:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aisuite/__init__.py](aisuite/__init__.py)
- [aisuite/agents/context.py](aisuite/agents/context.py)
- [aisuite/agents/runner.py](aisuite/agents/runner.py)
- [aisuite/agents/types.py](aisuite/agents/types.py)
- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/agents/simple_agent.py](examples/agents/simple_agent.py)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [platform/coworker/agent.py](platform/coworker/agent.py)
- [platform/coworker/engine.py](platform/coworker/engine.py)
- [platform/coworker/permissions.py](platform/coworker/permissions.py)
- [platform/surfaces/gui/src/components/Composer.tsx](platform/surfaces/gui/src/components/Composer.tsx)
- [platform/tests/test_plan_mode.py](platform/tests/test_plan_mode.py)
- [tests/agents/test_agent_integration_flows.py](tests/agents/test_agent_integration_flows.py)
- [tests/agents/test_trace_output.py](tests/agents/test_trace_output.py)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the `aisuite` repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core System Concepts

### Client
The primary entry point for users of the library. The `Client` class manages provider configurations and lazily initializes specific provider instances (e.g., OpenAI, Anthropic) as they are requested through the `chat` or `audio` properties [aisuite/client.py:23-56]().

### Provider
A concrete implementation of the `Provider` abstract base class that wraps a specific vendor's SDK (e.g., `OpenaiProvider`, `AnthropicProvider`) [aisuite/provider.py:23-32](). Each provider must implement `chat_completions_create` and optionally provide an `audio` interface for ASR [aisuite/provider.py:28-31]().

### ProviderFactory
A factory class that uses dynamic loading to instantiate providers based on a string key (e.g., "openai"). It maps a `provider_key` to a module in `aisuite/providers/` following the convention `<provider_key>_provider.py` [aisuite/provider.py:34-66]().

### Message Converter / Transformer
A utility class used by providers to translate between the unified `aisuite` message format (which follows OpenAI's schema) and the specific schema required by a provider's SDK [aisuite/providers/openai_provider.py:33](). For example, `GoogleMessageConverter` translates `assistant` roles to `model` and handles Vertex AI's specific `Content` and `Part` objects [aisuite/providers/google_provider.py:36-114]().

**Data Flow: Chat Completion Request**

```mermaid
graph TD
    User["User Code"] -- "client.chat.completions.create(model='provider:model', ...)" --> Client["aisuite.Client"]
    Client -- "get_supported_providers()" --> PF["ProviderFactory"]
    PF -- "importlib.import_module()" --> P["Specific Provider (e.g. OpenaiProvider)"]
    P -- "transformer.convert_request(messages)" --> Conv["MessageConverter"]
    Conv -- "Provider-specific Schema" --> SDK["Vendor SDK (e.g. openai-python)"]
    SDK -- "Raw API Response" --> P
    P -- "transformer.convert_response()" --> Client
    Client -- "ChatCompletionResponse" --> User
```
Sources: [aisuite/client.py:116-143](), [aisuite/provider.py:34-58](), [aisuite/providers/openai_provider.py:39-51]()

---

## Tooling and MCP

### MCP (Model Context Protocol)
An open protocol that enables LLMs to access external tools and data through a standardized interface. In `aisuite`, `MCPClient` manages connections to MCP servers via `stdio` or `http` transports [aisuite/mcp/client.py:34-65]().

### Tool Wrapper
A mechanism that takes an MCP tool definition and wraps it into a Python callable that `aisuite` can execute during a `max_turns` loop [aisuite/mcp/client.py:30]().

### max_turns
A parameter in `client.chat.completions.create` that enables automatic multi-turn execution. If the model returns `tool_calls`, `aisuite` will execute the tools and send the results back to the model automatically, up to the `max_turns` limit [README.md:107-133]().

---

## Agents API

### Agent
A high-level dataclass representing a configured AI entity with a specific `model`, `instructions`, and a set of `tools` [README.md:145-150]().

### Runner
The execution engine for the Agents API. `Runner.run()` manages the conversation state and the loop of interactions between the model and the tools [README.md:152-154]().

### Toolkit
A collection of related tools that can be attached to an Agent. Built-in toolkits include `files`, `git`, and `shell` [README.md:149]().

---

## OpenCoworker Platform

### TurnEngine
The core execution loop for the OpenCoworker desktop application. It handles asynchronous event emission, tool execution concurrency (reads vs. writes), and integrates with the `PermissionEngine` for user approvals [platform/coworker/engine.py:1-11]().

### PermissionEngine / Mode
A system that governs what an agent is allowed to do. It supports different `Modes`:
*   **Discuss**: Read-only exploration [platform/coworker/agent.py:40-43]().
*   **Plan**: The agent must propose a plan using `propose_plan` before execution [platform/coworker/agent.py:47-52]().
*   **Interactive**: Standard mode requiring per-action approval for risky tools.

### Approver
A callback function used by the `TurnEngine` to request user permission for a specific tool execution [platform/coworker/engine.py:42]().

**Entity Mapping: Agent to Code Space**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Summarize this git repo'"]
        AgentConcept["'The Repo Assistant'"]
    end

    subgraph "Code Entity Space"
        A["Agent(name='repo-helper')"] -- "uses" --> T["aisuite.toolkits.git()"]
        R["Runner.run(agent, UserReq)"] -- "drives" --> C["aisuite.Client"]
        C -- "calls" --> P["aisuite.providers.anthropic_provider.AnthropicProvider"]
    end

    AgentConcept -.-> A
    UserReq -.-> R
```
Sources: [README.md:142-154](), [aisuite/client.py:23-28](), [platform/coworker/agent.py:94-115]()

---

## Audio (ASR)

### TranscriptionResult
The unified response format for audio transcription, designed to be compatible with OpenAI Whisper but extended to support features from other providers like Deepgram (e.g., `channels`, `alternatives`, `confidence`) [aisuite/framework/message.py:140-172]().

### StreamingTranscriptionChunk
A data structure representing a single incremental update during a streaming transcription session [aisuite/framework/message.py:174-188]().

**System Component Glossary Table**

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| `TranscriptionOptions` | [aisuite/framework/message.py:198]() | Unified configuration for ASR requests (language, sample rate, etc.). |
| `LocalExecutor` | [platform/coworker/agent.py:131]() | Component in OpenCoworker that executes shell commands on the local machine. |
| `MemoryStore` | [platform/coworker/agent.py:23]() | Interface for persisting agent "memories" across sessions. |
| `SecretStore` | [platform/coworker/agent.py:28]() | Secure storage for API keys and connector credentials. |
| `SkillLoader` | [platform/coworker/agent.py:29]() | System for dynamically loading complex multi-tool capabilities. |
| `TraceSink` | [aisuite/client.py:11]() | Destination for tracing events (e.g., `InMemory`, `Http`). |

Sources: [aisuite/framework/message.py:198-213](), [platform/coworker/agent.py:1-36](), [aisuite/client.py:1-20]()