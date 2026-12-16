<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 3 Core Architecture · fetched 2026-11-19 -->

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

