<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 4 Model Registry and Provider System · fetched 2026-11-19 -->

# Model Registry and Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Argcfile.sh](Argcfile.sh)
- [models.yaml](models.yaml)
- [src/client/mod.rs](src/client/mod.rs)

</details>



The Model Registry and Provider System is the catalog layer that defines all supported AI providers and their models in aichat. It consists of a declarative YAML registry ([models.yaml]()) that maps provider names to model metadata, and a code-level registration system ([src/client/mod.rs]()) that binds providers to their client implementations. This page covers the registry structure, provider taxonomy, model types, and how the system loads and validates model configurations.

For information about how clients implement provider-specific API calls, see [Provider Integration Patterns](#4.2). For the testing framework that validates provider integrations, see [Provider CLI Testing Framework](#4.3). For how the configuration system uses registered models, see [Configuration System](#3).

## System Architecture

```mermaid
graph TB
    subgraph "Registry Layer"
        ModelsYAML["models.yaml<br/>Declarative Registry"]
        ProviderEntries["Provider Entries<br/>20+ providers"]
        ModelEntries["Model Entries<br/>200+ models"]
        
        ModelsYAML --> ProviderEntries
        ProviderEntries --> ModelEntries
    end
    
    subgraph "Code Registration Layer"
        RegisterMacro["register_client!<br/>src/client/mod.rs:15-34"]
        ClientImpls["Client Implementations<br/>OpenAIClient, GeminiClient, etc."]
        CompatArray["OPENAI_COMPATIBLE_PROVIDERS<br/>src/client/mod.rs:36-62"]
        
        RegisterMacro --> ClientImpls
        CompatArray --> ClientImpls
    end
    
    subgraph "Runtime System"
        Config["GlobalConfig<br/>Arc<RwLock<Config>>"]
        ModelLookup["Model::find()<br/>Runtime lookup"]
        ClientCreation["create_client()<br/>Client instantiation"]
        
        Config --> ModelLookup
        ModelLookup --> ClientCreation
    end
    
    ModelsYAML -.->|"Loaded into"| Config
    RegisterMacro -.->|"Registers"| ClientCreation
    CompatArray -.->|"Configures"| ClientCreation
    
    ModelEntries -.->|"Parsed into"| ModelLookup
```

**Diagram: Registry and Registration System Architecture**

The registry operates in three layers. The **Registry Layer** ([models.yaml:1-1710]()) is a declarative YAML file defining providers and models with metadata like token limits and pricing. The **Code Registration Layer** uses the `register_client!` macro to bind provider names to concrete client implementations, with special handling for OpenAI-compatible providers. The **Runtime System** loads the YAML into `GlobalConfig`, performs model lookups, and instantiates appropriate clients.

Sources: [models.yaml](), [src/client/mod.rs:1-63]()

## Provider Taxonomy

```mermaid
graph TB
    subgraph "Native Providers with Custom Clients"
        OpenAI["openai<br/>OpenAIClient"]
        Gemini["gemini<br/>GeminiClient"]
        Claude["claude<br/>ClaudeClient"]
        Cohere["cohere<br/>CohereClient"]
        AzureOpenAI["azure-openai<br/>AzureOpenAIClient"]
        VertexAI["vertexai<br/>VertexAIClient"]
        Bedrock["bedrock<br/>BedrockClient"]
    end
    
    subgraph "OpenAI-Compatible Providers"
        CompatClient["OpenAICompatibleClient<br/>Single implementation"]
        
        AI21["ai21"]
        Cloudflare["cloudflare"]
        DeepInfra["deepinfra"]
        DeepSeek["deepseek"]
        Ernie["ernie"]
        GitHub["github"]
        Groq["groq"]
        Hunyuan["hunyuan"]
        Minimax["minimax"]
        Mistral["mistral"]
        Moonshot["moonshot"]
        OpenRouter["openrouter"]
        Perplexity["perplexity"]
        Qianwen["qianwen"]
        XAI["xai"]
        ZhipuAI["zhipuai"]
        Jina["jina"]
        VoyageAI["voyageai"]
        
        AI21 --> CompatClient
        Cloudflare --> CompatClient
        DeepInfra --> CompatClient
        DeepSeek --> CompatClient
        Ernie --> CompatClient
        GitHub --> CompatClient
        Groq --> CompatClient
        Hunyuan --> CompatClient
        Minimax --> CompatClient
        Mistral --> CompatClient
        Moonshot --> CompatClient
        OpenRouter --> CompatClient
        Perplexity --> CompatClient
        Qianwen --> CompatClient
        XAI --> CompatClient
        ZhipuAI --> CompatClient
        Jina --> CompatClient
        VoyageAI --> CompatClient
    end
    
    RegisterMacro["register_client!<br/>src/client/mod.rs:15-34"]
    CompatArray["OPENAI_COMPATIBLE_PROVIDERS<br/>src/client/mod.rs:36-62"]
    
    RegisterMacro --> OpenAI
    RegisterMacro --> Gemini
    RegisterMacro --> Claude
    RegisterMacro --> Cohere
    RegisterMacro --> AzureOpenAI
    RegisterMacro --> VertexAI
    RegisterMacro --> Bedrock
    
    CompatArray --> CompatClient
```

**Diagram: Provider Taxonomy and Client Assignment**

Providers fall into two categories:

**Native Providers** have custom client implementations registered via the `register_client!` macro ([src/client/mod.rs:15-34]()). These include `openai`, `gemini`, `claude`, `cohere`, `azure-openai`, `vertexai`, and `bedrock`. Each has provider-specific request/response handling.

**OpenAI-Compatible Providers** share a single `OpenAICompatibleClient` implementation. The `OPENAI_COMPATIBLE_PROVIDERS` array ([src/client/mod.rs:36-62]()) lists 18 providers with their base URLs. These providers implement OpenAI's API specification, requiring only URL and authentication configuration differences.

Sources: [src/client/mod.rs:15-62]()

## models.yaml Structure

The registry follows a consistent YAML schema:

```yaml
- provider: <provider_name>
  models:
    - name: <model_name>
      type: <chat|embedding|reranker>  # optional, defaults to chat
      max_input_tokens: <integer>
      max_output_tokens: <integer>
      require_max_tokens: <boolean>
      input_price: <float>              # per million tokens
      output_price: <float>             # per million tokens
      supports_vision: <boolean>
      supports_function_calling: <boolean>
      real_name: <string>               # optional alias
      patch:                            # optional request modifications
        body:
          <key>: <value>
```

### Provider Entry Structure

Each provider entry consists of:
- **provider**: String identifier matching a registered client name
- **models**: Array of model definitions for this provider

Example provider entries: [models.yaml:4-73]() (OpenAI), [models.yaml:78-133]() (Gemini), [models.yaml:138-290]() (Claude).

### Model Entry Properties

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `name` | string | Model identifier for API calls | `gpt-4o` |
| `type` | string | Model capability type | `chat`, `embedding`, `reranker` |
| `max_input_tokens` | integer | Context window size | `128000` |
| `max_output_tokens` | integer | Maximum generation length | `16384` |
| `require_max_tokens` | boolean | Whether API requires max_tokens parameter | `true` |
| `input_price` | float | Cost per million input tokens | `2.5` |
| `output_price` | float | Cost per million output tokens | `10` |
| `supports_vision` | boolean | Accepts image inputs | `true` |
| `supports_function_calling` | boolean | Supports tool use | `true` |
| `real_name` | string | Actual model name if using alias | `claude-sonnet-4-5-20250929` |
| `patch` | object | Request body modifications | See special models below |

### Special Model Properties

#### Embedding Models

Embedding models include additional properties for RAG systems:

```yaml
- name: text-embedding-3-large
  type: embedding
  input_price: 0.13
  max_tokens_per_chunk: 8191      # Maximum tokens per text chunk
  default_chunk_size: 2000        # Default chunking size
  max_batch_size: 100             # Maximum embeddings per batch request
```

Examples: [models.yaml:61-72]() (OpenAI embeddings), [models.yaml:128-133]() (Gemini embedding).

#### Reranker Models

Reranker models specify maximum document length:

```yaml
- name: rerank-v3.5
  type: reranker
  max_input_tokens: 4096
```

Examples: [models.yaml:414-422]() (Cohere rerankers).

#### Aliased Models with Patches

Some models use aliases with request body patches for specialized behaviors:

```yaml
- name: claude-sonnet-4-5-20250929:thinking
  real_name: claude-sonnet-4-5-20250929
  max_input_tokens: 200000
  max_output_tokens: 24000
  patch:
    body:
      temperature: null
      top_p: null
      thinking:
        type: enabled
        budget_tokens: 16000
```

The `:thinking` suffix creates an alias that enables extended thinking mode by patching the request body ([models.yaml:148-163]()). The `real_name` field specifies the actual model identifier sent to the API.

Sources: [models.yaml:1-1710]()

## Model Type Taxonomy

```mermaid
graph TB
    subgraph "Chat Models"
        ChatProps["Properties:<br/>max_input_tokens<br/>max_output_tokens<br/>supports_vision<br/>supports_function_calling<br/>require_max_tokens"]
        
        StandardChat["Standard Chat Models<br/>gpt-4o, gemini-2.5-flash<br/>claude-sonnet-4-5"]
        ThinkingChat["Extended Thinking Models<br/>claude-*:thinking<br/>deepseek-reasoner"]
        VisionChat["Vision Models<br/>gpt-4o, gemini-2.5-pro<br/>qwen3-vl-32b-instruct"]
        
        ChatProps --> StandardChat
        ChatProps --> ThinkingChat
        ChatProps --> VisionChat
    end
    
    subgraph "Embedding Models"
        EmbedProps["Properties:<br/>max_tokens_per_chunk<br/>default_chunk_size<br/>max_batch_size"]
        
        OpenAIEmbed["OpenAI Embeddings<br/>text-embedding-3-large"]
        CohereEmbed["Cohere Embeddings<br/>embed-v4.0"]
        OSEmbed["Open Source Embeddings<br/>bge-large-en-v1.5<br/>jina-embeddings-v3"]
        
        EmbedProps --> OpenAIEmbed
        EmbedProps --> CohereEmbed
        EmbedProps --> OSEmbed
    end
    
    subgraph "Reranker Models"
        RerankProps["Properties:<br/>max_input_tokens"]
        
        CohereRerank["Cohere Rerankers<br/>rerank-v3.5"]
        JinaRerank["Jina Rerankers<br/>jina-reranker-v2"]
        VoyageRerank["Voyage Rerankers<br/>rerank-2"]
        
        RerankProps --> CohereRerank
        RerankProps --> JinaRerank
        RerankProps --> VoyageRerank
    end
    
    ModelsYAML["models.yaml"]
    
    ModelsYAML --> ChatProps
    ModelsYAML --> EmbedProps
    ModelsYAML --> RerankProps
```

**Diagram: Model Type Classification and Properties**

### Chat Models (Default Type)

Chat models are the primary model type, used for conversational AI. When `type` is omitted, models default to chat ([models.yaml:6-60]()). Key properties:

- **max_input_tokens**: Context window size for input
- **max_output_tokens**: Maximum response length
- **supports_vision**: Boolean indicating image input support
- **supports_function_calling**: Boolean indicating tool use capability
- **require_max_tokens**: Whether the API requires explicit max_tokens in requests (Claude models: [models.yaml:143](), [models.yaml:167]())

### Embedding Models

Embedding models convert text to vector representations for RAG systems. Designated by `type: embedding` ([models.yaml:62](), [models.yaml:129]()). Properties specific to embeddings:

- **max_tokens_per_chunk**: Maximum tokens in a single embedding request
- **default_chunk_size**: Recommended chunk size for document splitting
- **max_batch_size**: Maximum embeddings that can be generated in one API call

Examples include OpenAI's `text-embedding-3-large` ([models.yaml:61-66]()), Cohere's `embed-v4.0` ([models.yaml:396-401]()), and open-source options like `BAAI/bge-large-en-v1.5` ([models.yaml:1811-1816]()).

### Reranker Models

Reranker models re-score search results for improved relevance in RAG pipelines. Designated by `type: reranker` ([models.yaml:415]()). Properties:

- **max_input_tokens**: Maximum document size for reranking

Rerankers are provided by Cohere ([models.yaml:414-422]()), Jina ([models.yaml:1865-1872]()), and Voyage AI ([models.yaml:1901-1908]()).

Sources: [models.yaml:1-1910]()

## Client Registration Mechanism

```mermaid
graph LR
    subgraph "Macro Invocation"
        RegisterCall["register_client!<br/>src/client/mod.rs:15"]
        
        Entry1["openai, 'openai',<br/>OpenAIConfig, OpenAIClient"]
        Entry2["openai_compatible,<br/>'openai-compatible',<br/>OpenAICompatibleConfig,<br/>OpenAICompatibleClient"]
        Entry3["gemini, 'gemini',<br/>GeminiConfig, GeminiClient"]
        Entry4["claude, 'claude',<br/>ClaudeConfig, ClaudeClient"]
        Entry5["cohere, 'cohere',<br/>CohereConfig, CohereClient"]
        Entry6["azure_openai,<br/>'azure-openai',<br/>AzureOpenAIConfig,<br/>AzureOpenAIClient"]
        Entry7["vertexai, 'vertexai',<br/>VertexAIConfig, VertexAIClient"]
        Entry8["bedrock, 'bedrock',<br/>BedrockConfig, BedrockClient"]
        
        RegisterCall --> Entry1
        RegisterCall --> Entry2
        RegisterCall --> Entry3
        RegisterCall --> Entry4
        RegisterCall --> Entry5
        RegisterCall --> Entry6
        RegisterCall --> Entry7
        RegisterCall --> Entry8
    end
    
    subgraph "Generated Code"
        ProviderMap["Provider Name -> Config Type<br/>Runtime mapping"]
        ClientFactory["create_client()<br/>Factory function"]
        TraitImpls["Client Trait<br/>Implementations"]
    end
    
    Entry1 --> ProviderMap
    Entry2 --> ProviderMap
    Entry3 --> ProviderMap
    Entry4 --> ProviderMap
    Entry5 --> ProviderMap
    Entry6 --> ProviderMap
    Entry7 --> ProviderMap
    Entry8 --> ProviderMap
    
    ProviderMap --> ClientFactory
    ClientFactory --> TraitImpls
```

**Diagram: register_client! Macro Expansion**

The `register_client!` macro ([src/client/mod.rs:15-34]()) is a declarative registration system that binds provider identifiers to their client implementations. Each entry has four components:

1. **Module name**: Internal module identifier (e.g., `openai`, `gemini`)
2. **Provider string**: String identifier matching `models.yaml` provider names (e.g., `"openai"`, `"gemini"`)
3. **Config type**: Configuration struct for provider-specific settings (e.g., `OpenAIConfig`)
4. **Client type**: Client implementation struct (e.g., `OpenAIClient`)

The macro generates:
- A provider name to configuration type mapping for runtime lookups
- A client factory function that instantiates the correct client based on provider
- Trait implementations ensuring all clients implement the `Client` trait

### Registration Entries

The seven native providers registered are:

| Provider | String ID | Config Type | Client Type |
|----------|-----------|-------------|-------------|
| openai | `"openai"` | `OpenAIConfig` | `OpenAIClient` |
| openai_compatible | `"openai-compatible"` | `OpenAICompatibleConfig` | `OpenAICompatibleClient` |
| gemini | `"gemini"` | `GeminiConfig` | `GeminiClient` |
| claude | `"claude"` | `ClaudeConfig` | `ClaudeClient` |
| cohere | `"cohere"` | `CohereConfig` | `CohereClient` |
| azure_openai | `"azure-openai"` | `AzureOpenAIConfig` | `AzureOpenAIClient` |
| vertexai | `"vertexai"` | `VertexAIConfig` | `VertexAIClient` |
| bedrock | `"bedrock"` | `BedrockConfig` | `BedrockClient` |

Sources: [src/client/mod.rs:15-34]()

## OpenAI-Compatible Provider Configuration

```mermaid
graph TB
    CompatArray["OPENAI_COMPATIBLE_PROVIDERS<br/>src/client/mod.rs:36-62"]
    
    subgraph "Provider Entries [provider_name, base_url]"
        AI21["ai21<br/>https://api.ai21.com/studio/v1"]
        Cloudflare["cloudflare<br/>https://api.cloudflare.com/.../ai/v1"]
        DeepInfra["deepinfra<br/>https://api.deepinfra.com/v1/openai"]
        DeepSeek["deepseek<br/>https://api.deepseek.com"]
        Ernie["ernie<br/>https://qianfan.baidubce.com/v2"]
        GitHub["github<br/>https://models.inference.ai.azure.com"]
        Groq["groq<br/>https://api.groq.com/openai/v1"]
        Hunyuan["hunyuan<br/>https://api.hunyuan.cloud.tencent.com/v1"]
        Minimax["minimax<br/>https://api.minimax.chat/v1"]
        Mistral["mistral<br/>https://api.mistral.ai/v1"]
        Moonshot["moonshot<br/>https://api.moonshot.cn/v1"]
        OpenRouter["openrouter<br/>https://openrouter.ai/api/v1"]
        Perplexity["perplexity<br/>https://api.perplexity.ai"]
        Qianwen["qianwen<br/>https://dashscope.aliyuncs.com/.../v1"]
        XAI["xai<br/>https://api.x.ai/v1"]
        ZhipuAI["zhipuai<br/>https://open.bigmodel.cn/api/paas/v4"]
    end
    
    subgraph "RAG-Dedicated Providers"
        Jina["jina<br/>https://api.jina.ai/v1"]
        VoyageAI["voyageai<br/>https://api.voyageai.com/v1"]
    end
    
    CompatArray --> AI21
    CompatArray --> Cloudflare
    CompatArray --> DeepInfra
    CompatArray --> DeepSeek
    CompatArray --> Ernie
    CompatArray --> GitHub
    CompatArray --> Groq
    CompatArray --> Hunyuan
    CompatArray --> Minimax
    CompatArray --> Mistral
    CompatArray --> Moonshot
    CompatArray --> OpenRouter
    CompatArray --> Perplexity
    CompatArray --> Qianwen
    CompatArray --> XAI
    CompatArray --> ZhipuAI
    CompatArray --> Jina
    CompatArray --> VoyageAI
    
    OpenAICompatClient["OpenAICompatibleClient<br/>Shared implementation"]
    
    AI21 --> OpenAICompatClient
    DeepInfra --> OpenAICompatClient
    DeepSeek --> OpenAICompatClient
    GitHub --> OpenAICompatClient
    Groq --> OpenAICompatClient
    Mistral --> OpenAICompatClient
    Moonshot --> OpenAICompatClient
    OpenRouter --> OpenAICompatClient
    Perplexity --> OpenAICompatClient
    XAI --> OpenAICompatClient
```

**Diagram: OpenAI-Compatible Provider Array Structure**

The `OPENAI_COMPATIBLE_PROVIDERS` constant ([src/client/mod.rs:36-62]()) is an array of tuples mapping provider names to their base API URLs. This array serves as configuration data for the `OpenAICompatibleClient`, which implements OpenAI's API specification.

Each entry contains:
1. **Provider identifier**: String matching the provider name in `models.yaml`
2. **Base URL**: API endpoint base path (some include placeholders like `{ACCOUNT_ID}`)

### Provider Categories

**General Purpose Providers** ([src/client/mod.rs:37-58]()):
- Major cloud platforms: `ai21`, `groq`, `mistral`, `moonshot`, `perplexity`, `xai`, `zhipuai`
- Aggregators: `openrouter` (routes to multiple providers), `github` (GitHub Models marketplace)
- Regional providers: `deepseek`, `ernie`, `qianwen`, `hunyuan`, `minimax` (Chinese market)
- Infrastructure providers: `cloudflare` (Workers AI), `deepinfra` (model hosting)

**RAG-Dedicated Providers** ([src/client/mod.rs:60-61]()):
- `jina`: Specialized in embeddings and reranking
- `voyageai`: High-quality embedding models

These providers all implement OpenAI's `/v1/chat/completions` and `/v1/embeddings` endpoints, allowing a single client implementation to serve all 18 providers.

Sources: [src/client/mod.rs:36-62]()

## Provider Testing Framework

The repository includes a comprehensive testing framework in [Argcfile.sh]() that validates provider integrations. This framework is documented in detail on the [Provider CLI Testing Framework](#4.3) page.

Key testing commands:

| Command | Purpose | File Reference |
|---------|---------|----------------|
| `test-clients` | Test streaming and non-streaming for multiple providers | [Argcfile.sh:58-67]() |
| `chat` | Interactive chat with any provider | [Argcfile.sh:84-120]() |
| `models` | List available models from a provider | [Argcfile.sh:122-161]() |
| `chat-<provider>` | Provider-specific chat functions | [Argcfile.sh:169-307]() |
| `models-<provider>` | Provider-specific model listing | [Argcfile.sh:177-286]() |

Example usage:
```bash
# Test OpenAI and Gemini clients
argc test-clients openai gemini

# Chat with a specific provider
argc chat openai:gpt-4o "What is 2+2?"

# List available models
argc models gemini --name-only
```

The testing framework ensures that:
1. Provider configurations in `models.yaml` are accurate
2. API endpoints are reachable
3. Both streaming and non-streaming modes work
4. Model listings match provider APIs

Sources: [Argcfile.sh:1-460]()

## Model Lookup and Validation

The system performs model lookups at runtime through the following flow:

1. **Provider Identification**: The system extracts the provider from the model string (e.g., `openai:gpt-4o` → provider=`openai`, model=`gpt-4o`)

2. **Registry Lookup**: The configuration system searches `models.yaml` for the provider entry, then finds the matching model by name

3. **Metadata Loading**: Model properties (token limits, pricing, capabilities) are loaded into a `Model` struct

4. **Client Selection**: Based on the provider, the appropriate client is instantiated:
   - If the provider is in `OPENAI_COMPATIBLE_PROVIDERS`, use `OpenAICompatibleClient` with the provider's base URL
   - Otherwise, use the provider's registered client (via `register_client!`)

5. **Validation**: The system validates:
   - Model exists in registry
   - Provider has required API credentials configured
   - Model capabilities match requested features (e.g., vision, function calling)
   - Token counts don't exceed model limits

This separation between declarative registry (`models.yaml`) and imperative registration (`register_client!`) allows:
- Model metadata updates without code changes
- Adding OpenAI-compatible providers by adding YAML entries only
- Provider-specific clients when API differences require custom logic
- Runtime flexibility in model selection and validation

Sources: [models.yaml:1-1910](), [src/client/mod.rs:1-63]()

## Summary

The Model Registry and Provider System provides a scalable architecture for integrating AI providers:

- **Declarative Registry**: `models.yaml` defines 200+ models across 20+ providers with standardized metadata
- **Dual Integration Pattern**: Native providers get custom clients, while OpenAI-compatible providers share a single implementation
- **Type System**: Models are categorized as chat, embedding, or reranker with type-specific properties
- **Testing Framework**: Comprehensive CLI tools validate provider integrations
- **Runtime Flexibility**: Model selection and client instantiation happen at runtime based on user configuration

This design enables aichat to support a diverse ecosystem of AI providers while maintaining a consistent interface for users.

---

