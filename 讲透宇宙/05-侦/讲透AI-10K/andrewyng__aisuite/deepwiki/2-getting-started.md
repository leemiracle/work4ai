<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 2 Getting Started · fetched 2026-11-19 -->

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

