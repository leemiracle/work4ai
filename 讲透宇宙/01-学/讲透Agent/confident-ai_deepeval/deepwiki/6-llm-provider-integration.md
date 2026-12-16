<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 6 LLM Provider Integration · fetched 2026-11-13 -->

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/models/base_model.py](deepeval/models/base_model.py)
- [deepeval/models/llms/amazon_bedrock_model.py](deepeval/models/llms/amazon_bedrock_model.py)
- [deepeval/models/llms/anthropic_model.py](deepeval/models/llms/anthropic_model.py)
- [deepeval/models/llms/azure_model.py](deepeval/models/llms/azure_model.py)
- [deepeval/models/llms/deepseek_model.py](deepeval/models/llms/deepseek_model.py)
- [deepeval/models/llms/gemini_model.py](deepeval/models/llms/gemini_model.py)
- [deepeval/models/llms/grok_model.py](deepeval/models/llms/grok_model.py)
- [deepeval/models/llms/kimi_model.py](deepeval/models/llms/kimi_model.py)
- [deepeval/models/llms/litellm_model.py](deepeval/models/llms/litellm_model.py)
- [deepeval/models/llms/local_model.py](deepeval/models/llms/local_model.py)
- [deepeval/models/llms/ollama_model.py](deepeval/models/llms/ollama_model.py)
- [deepeval/models/llms/openai_model.py](deepeval/models/llms/openai_model.py)
- [deepeval/models/llms/portkey_model.py](deepeval/models/llms/portkey_model.py)
- [deepeval/tracing/internal.py](deepeval/tracing/internal.py)

</details>



## Purpose and Scope

This document describes DeepEval's multi-provider LLM integration architecture, which enables users to evaluate LLM applications using various model providers (OpenAI, Azure, Anthropic, Google Gemini, Ollama, Amazon Bedrock, DeepSeek, etc.). It covers provider configuration, model initialization, and the abstraction layer that makes provider switching seamless.

For detailed documentation on the underlying base classes and capability detection, see [Model Abstractions](#6.1). For information on initialization logic and retry policies, see [Model Configuration and Initialization](#6.2).

---

## System Architecture

### Provider Integration Flow

The following diagram illustrates how user configuration flows through the CLI and settings into the unified model abstraction layer, associating system names with specific code entities.

**LLM Provider Initialization Flow**
```mermaid
graph TB
    User["User Code / CLI"]
    
    subgraph "Configuration Layer"
        CLI["deepeval/cli/main.py<br/>(set-openai, set-azure, etc.)"]
        Settings["Settings<br/>deepeval/config/settings.py"]
        ProviderSlug["ProviderSlug<br/>deepeval/constants.py"]
    end
    
    subgraph "Initialization Layer"
        InitModel["initialize_model()<br/>deepeval/metrics/utils.py"]
        RetryDecorator["create_retry_decorator()<br/>deepeval/models/retry_policy.py"]
    end
    
    subgraph "Base Abstractions"
        BaseLLM["DeepEvalBaseLLM<br/>deepeval/models/base_model.py"]
        ModelData["DeepEvalModelData<br/>deepeval/models/base_model.py"]
    end
    
    subgraph "Provider Implementations"
        GPT["GPTModel<br/>deepeval/models/llms/openai_model.py"]
        Azure["AzureOpenAIModel<br/>deepeval/models/llms/azure_model.py"]
        Anthropic["AnthropicModel<br/>deepeval/models/llms/anthropic_model.py"]
        Gemini["GeminiModel<br/>deepeval/models/llms/gemini_model.py"]
        Ollama["OllamaModel<br/>deepeval/models/llms/ollama_model.py"]
        Bedrock["AmazonBedrockModel<br/>deepeval/models/llms/amazon_bedrock_model.py"]
        DeepSeek["DeepSeekModel<br/>deepeval/models/llms/deepseek_model.py"]
        LiteLLM["LiteLLMModel<br/>deepeval/models/llms/litellm_model.py"]
    end
    
    User --> CLI
    User --> InitModel
    
    CLI --> Settings
    Settings --> InitModel
    ProviderSlug --> RetryDecorator
    
    InitModel --> BaseLLM
    BaseLLM --> ModelData
    
    BaseLLM --> GPT
    BaseLLM --> Azure
    BaseLLM --> Anthropic
    BaseLLM --> Gemini
    BaseLLM --> Ollama
    BaseLLM --> Bedrock
    BaseLLM --> DeepSeek
    BaseLLM --> LiteLLM
```

**Sources:** [deepeval/models/base_model.py:46-140](), [deepeval/models/llms/openai_model.py:45-141](), [deepeval/models/retry_policy.py:1-28](), [deepeval/constants.py:1-50]()

---

## Configuration Management

### CLI Configuration Commands

The CLI provides dedicated commands to configure each provider, which map to specific model implementation classes. These commands manage environment variables and settings used during instantiation.

| Command | Implementation Class | Configuration Keys (Settings) |
| :--- | :--- | :--- |
| `set-openai` | `GPTModel` | `OPENAI_API_KEY`, `OPENAI_MODEL_NAME` |
| `set-azure-openai` | `AzureOpenAIModel` | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT` |
| `set-ollama` | `OllamaModel` | `OLLAMA_MODEL_NAME`, `LOCAL_MODEL_BASE_URL` |
| `set-gemini` | `GeminiModel` | `GOOGLE_API_KEY`, `GOOGLE_CLOUD_PROJECT` |
| `set-anthropic` | `AnthropicModel` | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL_NAME` |
| `set-grok` | `GrokModel` | `GROK_API_KEY`, `GROK_MODEL_NAME` |
| `set-moonshot` | `KimiModel` | `MOONSHOT_API_KEY`, `MOONSHOT_MODEL_NAME` |
| `set-deepseek` | `DeepSeekModel` | `DEEPSEEK_API_KEY`, `DEEPSEEK_MODEL_NAME` |

**Sources:** [deepeval/models/llms/openai_model.py:57-105](), [deepeval/models/llms/azure_model.py:57-132](), [deepeval/models/llms/gemini_model.py:73-115](), [deepeval/models/llms/anthropic_model.py:44-87]()

### Secret Handling

Provider classes use `SecretStr` for API keys to ensure they are masked during logging and serialization [deepeval/models/llms/openai_model.py:86](). If keys are not provided during initialization, they are fetched from the `Settings` object [deepeval/models/llms/openai_model.py:88]().

---

## Provider Abstractions

### DeepEvalBaseLLM Interface

All LLM providers must inherit from `DeepEvalBaseLLM` [deepeval/models/base_model.py:46](). This base class defines the mandatory interface for generation and capability detection.

**Model Interface Bridge**
```mermaid
classDiagram
    class DeepEvalBaseLLM {
        <<abstract>>
        +name: str
        +load_model() DeepEvalBaseLLM*
        +generate(prompt, schema) str
        +a_generate(prompt, schema) str
        +supports_structured_outputs() bool
        +supports_multimodal() bool
    }
    class GPTModel {
        +retry_openai()
        +calculate_cost()
    }
    class AnthropicModel {
        +retry_anthropic()
        +_max_tokens: int
    }
    class GeminiModel {
        +project: str
        +location: str
        +should_use_vertexai() bool
    }

    DeepEvalBaseLLM <|-- GPTModel
    DeepEvalBaseLLM <|-- AnthropicModel
    DeepEvalBaseLLM <|-- GeminiModel
```

**Sources:** [deepeval/models/base_model.py:46-124](), [deepeval/models/llms/openai_model.py:45-141](), [deepeval/models/llms/gemini_model.py:31-150]()

### Supported Provider Matrix

| Provider | Class | Key Features |
| :--- | :--- | :--- |
| **OpenAI** | `GPTModel` | Structured outputs via `.parse()`, JSON mode, and multimodal array conversion [deepeval/models/llms/openai_model.py:161-195]() |
| **Azure** | `AzureOpenAIModel` | Azure AD token provider support and deployment-based routing [deepeval/models/llms/azure_model.py:74-124]() |
| **Anthropic** | `AnthropicModel` | Claude 3.x support with multimodal `generate_content` logic [deepeval/models/llms/anthropic_model.py:132-164]() |
| **Gemini** | `GeminiModel` | Dual support for Google GenAI and Vertex AI APIs [deepeval/models/llms/gemini_model.py:151-167]() |
| **Amazon Bedrock** | `AmazonBedrockModel` | Integration with AWS Bedrock Converse API and IAM credential chain [deepeval/models/llms/amazon_bedrock_model.py:167-193]() |
| **Ollama** | `OllamaModel` | Local execution support with automatic base64 image encoding for multimodal inputs [deepeval/models/llms/ollama_model.py:134-190]() |
| **LiteLLM** | `LiteLLMModel` | Unified routing for 100+ providers with built-in `tenacity` retry logic [deepeval/models/llms/litellm_model.py:131-191]() |

---

## Cost and Retry Management

### Token Cost Tracking
DeepEval tracks token usage and calculates costs based on `DeepEvalModelData` associated with each model name [deepeval/models/base_model.py:8-17](). Cost parameters are typically loaded from constants like `OPENAI_MODELS_DATA` or `ANTHROPIC_MODELS_DATA` [deepeval/models/llms/openai_model.py:105](), [deepeval/models/llms/anthropic_model.py:93]().

### Retry Policies
Each provider implementation uses a specialized retry decorator created via `create_retry_decorator` [deepeval/models/retry_policy.py:28](). These decorators handle rate limits and transient network errors using exponential backoff specific to the provider's SDK behavior.

- `retry_openai` for `GPTModel` [deepeval/models/llms/openai_model.py:32]()
- `retry_anthropic` for `AnthropicModel` [deepeval/models/llms/anthropic_model.py:24]()
- `retry_azure` for `AzureOpenAIModel` [deepeval/models/llms/azure_model.py:31]()
- `retry_bedrock` for `AmazonBedrockModel` [deepeval/models/llms/amazon_bedrock_model.py:28]()

For more details, see:
- [Model Abstractions](#6.1) — Detailed interface definitions and multimodal processing.
- [Model Configuration and Initialization](#6.2) — Advanced setup, auth, and cost tracking logic.

**Sources:** [deepeval/models/retry_policy.py:1-28](), [deepeval/models/llms/openai_model.py:32](), [deepeval/models/llms/constants.py:1-50]()

---

