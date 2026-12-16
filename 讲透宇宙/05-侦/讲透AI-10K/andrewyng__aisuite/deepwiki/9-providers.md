<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 9 Providers · fetched 2026-11-19 -->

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

