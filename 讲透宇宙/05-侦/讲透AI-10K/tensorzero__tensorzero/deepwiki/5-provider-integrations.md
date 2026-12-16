<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 5 Provider Integrations · fetched 2026-11-19 -->

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-tools/tests/common/mod.rs](crates/autopilot-tools/tests/common/mod.rs)
- [crates/tensorzero-core/src/endpoints/openai_compatible/types/streaming.rs](crates/tensorzero-core/src/endpoints/openai_compatible/types/streaming.rs)
- [crates/tensorzero-core/src/endpoints/openai_compatible/types/usage.rs](crates/tensorzero-core/src/endpoints/openai_compatible/types/usage.rs)
- [crates/tensorzero-core/src/function/function_config.rs](crates/tensorzero-core/src/function/function_config.rs)
- [crates/tensorzero-core/src/providers/anthropic.rs](crates/tensorzero-core/src/providers/anthropic.rs)
- [crates/tensorzero-core/src/providers/aws_bedrock.rs](crates/tensorzero-core/src/providers/aws_bedrock.rs)
- [crates/tensorzero-core/src/providers/azure.rs](crates/tensorzero-core/src/providers/azure.rs)
- [crates/tensorzero-core/src/providers/deepseek.rs](crates/tensorzero-core/src/providers/deepseek.rs)
- [crates/tensorzero-core/src/providers/fireworks/mod.rs](crates/tensorzero-core/src/providers/fireworks/mod.rs)
- [crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs](crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs)
- [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs](crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs)
- [crates/tensorzero-core/src/providers/google_ai_studio_gemini.rs](crates/tensorzero-core/src/providers/google_ai_studio_gemini.rs)
- [crates/tensorzero-core/src/providers/groq.rs](crates/tensorzero-core/src/providers/groq.rs)
- [crates/tensorzero-core/src/providers/hyperbolic.rs](crates/tensorzero-core/src/providers/hyperbolic.rs)
- [crates/tensorzero-core/src/providers/mistral.rs](crates/tensorzero-core/src/providers/mistral.rs)
- [crates/tensorzero-core/src/providers/openai/mod.rs](crates/tensorzero-core/src/providers/openai/mod.rs)
- [crates/tensorzero-core/src/providers/openrouter.rs](crates/tensorzero-core/src/providers/openrouter.rs)
- [crates/tensorzero-core/src/providers/sglang.rs](crates/tensorzero-core/src/providers/sglang.rs)
- [crates/tensorzero-core/src/providers/tgi.rs](crates/tensorzero-core/src/providers/tgi.rs)
- [crates/tensorzero-core/src/providers/together.rs](crates/tensorzero-core/src/providers/together.rs)
- [crates/tensorzero-core/src/providers/vllm.rs](crates/tensorzero-core/src/providers/vllm.rs)
- [crates/tensorzero-core/src/providers/xai.rs](crates/tensorzero-core/src/providers/xai.rs)

</details>



This document describes TensorZero's provider integration layer, which abstracts interactions with AI model providers (OpenAI, Anthropic, GCP Vertex AI, etc.) behind a unified interface. Provider integrations handle authentication, request/response transformation, streaming, error handling, and provider-specific features like tool use and thinking blocks.

For information about model configuration and routing logic, see [Model Configuration and Management](#4.4). For details on the inference pipeline that uses these providers, see [Inference System](#4.2).

## Provider Architecture Overview

The provider integration layer serves as an adapter between TensorZero's unified inference API and the diverse protocols of different AI model providers.

### Provider Type Hierarchy

```mermaid
graph TB
    subgraph "TensorZero Core"
        InferenceProvider["InferenceProvider Trait<br/>crates/tensorzero-core/src/inference/mod.rs"]
        EmbeddingProvider["EmbeddingProvider Trait<br/>crates/tensorzero-core/src/embeddings.rs"]
    end
    
    subgraph "Chat Providers"
        Anthropic["AnthropicProvider<br/>crates/tensorzero-core/src/providers/anthropic.rs"]
        OpenAI["OpenAIProvider<br/>crates/tensorzero-core/src/providers/openai/mod.rs"]
        Azure["AzureProvider<br/>crates/tensorzero-core/src/providers/azure.rs"]
        GCPVertexGemini["GCPVertexGeminiProvider<br/>crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs"]
        GCPVertexAnthropic["GCPVertexAnthropicProvider<br/>crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs"]
        GoogleAI["GoogleAIStudioGeminiProvider<br/>crates/tensorzero-core/src/providers/google_ai_studio_gemini.rs"]
        Fireworks["FireworksProvider<br/>crates/tensorzero-core/src/providers/fireworks/mod.rs"]
        Groq["GroqProvider<br/>crates/tensorzero-core/src/providers/groq.rs"]
        Mistral["MistralProvider<br/>crates/tensorzero-core/src/providers/mistral.rs"]
        Together["TogetherProvider<br/>crates/tensorzero-core/src/providers/together.rs"]
        DeepSeek["DeepSeekProvider<br/>crates/tensorzero-core/src/providers/deepseek.rs"]
        Hyperbolic["HyperbolicProvider<br/>crates/tensorzero-core/src/providers/hyperbolic.rs"]
        OpenRouter["OpenRouterProvider<br/>crates/tensorzero-core/src/providers/openrouter.rs"]
        SGLang["SGLangProvider<br/>crates/tensorzero-core/src/providers/sglang.rs"]
        TGI["TGIProvider<br/>crates/tensorzero-core/src/providers/tgi.rs"]
        VLLM["VLLMProvider<br/>crates/tensorzero-core/src/providers/vllm.rs"]
        XAI["XAIProvider<br/>crates/tensorzero-core/src/providers/xai.rs"]
        AWSBedrock["AWSBedrockProvider<br/>crates/tensorzero-core/src/providers/aws_bedrock.rs"]
    end
    
    subgraph "Embedding Providers"
        OpenAIEmbed["OpenAIProvider<br/>crates/tensorzero-core/src/providers/openai/mod.rs"]
        GCPEmbed["GCPVertexGeminiProvider<br/>crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs"]
        AzureEmbed["AzureProvider<br/>crates/tensorzero-core/src/providers/azure.rs"]
    end
    
    InferenceProvider --> Anthropic
    InferenceProvider --> OpenAI
    InferenceProvider --> Azure
    InferenceProvider --> GCPVertexGemini
    InferenceProvider --> GCPVertexAnthropic
    InferenceProvider --> GoogleAI
    InferenceProvider --> Fireworks
    InferenceProvider --> Groq
    InferenceProvider --> Mistral
    InferenceProvider --> Together
    InferenceProvider --> DeepSeek
    InferenceProvider --> Hyperbolic
    InferenceProvider --> OpenRouter
    InferenceProvider --> SGLang
    InferenceProvider --> TGI
    InferenceProvider --> VLLM
    InferenceProvider --> XAI
    InferenceProvider --> AWSBedrock
    
    EmbeddingProvider --> OpenAIEmbed
    EmbeddingProvider --> GCPEmbed
    EmbeddingProvider --> AzureEmbed
```

**Sources:** [crates/tensorzero-core/src/inference/mod.rs:34-39](), [crates/tensorzero-core/src/embeddings.rs:25-28](), [crates/tensorzero-core/src/providers/openai/mod.rs:131-141](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:92-103](), [crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs:62-70](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:79-83](), [crates/tensorzero-core/src/providers/xai.rs:63-67](), [crates/tensorzero-core/src/providers/azure.rs:56-61](), [crates/tensorzero-core/src/providers/mistral.rs:75-82](), [crates/tensorzero-core/src/providers/together.rs:73-77](), [crates/tensorzero-core/src/providers/deepseek.rs:130-134](), [crates/tensorzero-core/src/providers/hyperbolic.rs:52-56](), [crates/tensorzero-core/src/providers/vllm.rs:45-50](), [crates/tensorzero-core/src/providers/tgi.rs:67-71]()

### Provider Trait Definitions

The `InferenceProvider` trait defines the core interface that all chat providers must implement:

| Method | Purpose | Signature |
|--------|---------|-----------|
| `infer` | Non-streaming inference | `async fn infer(&self, request: ProviderInferenceRequest, ...) -> Result<ProviderInferenceResponse>` |
| `infer_stream` | Streaming inference | `async fn infer_stream(&self, request: ProviderInferenceRequest, ...) -> Result<(Stream, String)>` |
| `start_batch_inference` | Start batch inference job | `async fn start_batch_inference(&self, requests: &[BatchRequestRow], ...) -> Result<StartBatchProviderInferenceResponse>` |
| `poll_batch_inference` | Poll batch job status | `async fn poll_batch_inference(&self, batch_request: &BatchRequestRow, ...) -> Result<PollBatchInferenceResponse>` |

**Sources:** [crates/tensorzero-core/src/inference/mod.rs:34-39](), [crates/tensorzero-core/src/providers/openai/mod.rs:34-39](), [crates/tensorzero-core/src/providers/xai.rs:147-159]()

## Credential Management

Provider integrations support multiple credential strategies to handle different deployment scenarios.

### Credential Types

```mermaid
graph TD
    Credential["Credential Enum<br/>crates/tensorzero-core/src/model.rs"]
    
    Static["Static(SecretString)<br/>Hardcoded in config"]
    Dynamic["Dynamic(String)<br/>Runtime lookup key"]
    Env["Env(String)<br/>Environment variable"]
    Missing["Missing<br/>Placeholder for optional"]
    Fallback["WithFallback<br/>Primary + Fallback"]
    
    Credential --> Static
    Credential --> Dynamic
    Credential --> Env
    Credential --> Missing
    Credential --> Fallback
    
    Fallback --> Static
    Fallback --> Dynamic
```

**Sources:** [crates/tensorzero-core/src/model.rs:55-55](), [crates/tensorzero-core/src/providers/xai.rs:83-91](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:99-107]()

### Credential Resolution Flow

The credential resolution process varies by provider but follows a common pattern of converting the generic `Credential` into a provider-specific credential type.

**Example: xAI credential resolution**
```rust
// From crates/tensorzero-core/src/providers/xai.rs:113-145
impl XAICredentials {
    pub fn get_api_key<'a>(
        &'a self,
        dynamic_api_keys: &'a InferenceCredentials,
    ) -> Result<&'a SecretString, DelayedError> {
        match self {
            XAICredentials::Static(api_key) => Ok(api_key),
            XAICredentials::Dynamic(key_name) => dynamic_api_keys.get(key_name).ok_or_else(|| {
                DelayedError::new(ErrorDetails::ApiKeyMissing {
                    provider_name: PROVIDER_NAME.to_string(),
                    message: format!("Dynamic api key `{key_name}` is missing"),
                })
            }),
            XAICredentials::WithFallback { default, fallback } => {
                match default.get_api_key(dynamic_api_keys) {
                    Ok(key) => Ok(key),
                    Err(e) => {
                        e.log_at_level("Using fallback credential...", tracing::Level::WARN);
                        fallback.get_api_key(dynamic_api_keys)
                    }
                }
            }
            XAICredentials::None => Err(DelayedError::new(ErrorDetails::ApiKeyMissing { ... })),
        }
    }
}
```

**Sources:** [crates/tensorzero-core/src/providers/xai.rs:113-145](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:130-164]()

### GCP SDK Credentials

GCP providers support automatic credential discovery using Google Cloud SDK through `GCPVertexCredentials`:

```mermaid
sequenceDiagram
    participant Provider as GCPVertexAnthropicProvider
    participant SDK as google_cloud_auth
    participant GCP as Google Cloud
    
    Provider->>SDK: make_gcp_sdk_credentials()
    SDK->>GCP: Discover credentials (ADC/Service Account)
    GCP-->>SDK: Credentials
    SDK-->>Provider: GCPVertexCredentials::Sdk(creds)
    
    Provider->>SDK: creds.headers()
    SDK->>GCP: Exchange for access token
    GCP-->>SDK: Authorization Headers
    Provider->>Provider: Attach to request
```

**Sources:** [crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs:93-109](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:180-182]()

## Request/Response Transformation

Each provider has its own API format. Provider integrations transform TensorZero's unified `ModelInferenceRequest` into provider-specific formats.

### Request Transformation Pipeline

```mermaid
graph LR
    ModelInferenceRequest["ModelInferenceRequest<br/>crates/tensorzero-core/src/inference/types/mod.rs"]
    
    subgraph "Provider-Specific Format"
        OpenAIReq["OpenAIResponsesRequest<br/>crates/tensorzero-core/src/providers/openai/responses.rs"]
        XAIReq["XAIRequest<br/>crates/tensorzero-core/src/providers/xai.rs"]
        FireworksReq["FireworksRequest<br/>crates/tensorzero-core/src/providers/fireworks/mod.rs"]
        GeminiBatchReq["GCPVertexGeminiBatchRequest<br/>crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs"]
        MistralReq["MistralRequest<br/>crates/tensorzero-core/src/providers/mistral.rs"]
        TogetherReq["TogetherRequest<br/>crates/tensorzero-core/src/providers/together.rs"]
        DeepSeekReq["DeepSeekRequest<br/>crates/tensorzero-core/src/providers/deepseek.rs"]
        HyperbolicReq["HyperbolicRequest<br/>crates/tensorzero-core/src/providers/hyperbolic.rs"]
        TGIReq["TGIRequest<br/>crates/tensorzero-core/src/providers/tgi.rs"]
        VLLMReq["VLLMRequest<br/>crates/tensorzero-core/src/providers/vllm.rs"]
    end
    
    ProviderInferenceResponse["ProviderInferenceResponse<br/>crates/tensorzero-core/src/inference/types/mod.rs"]
    
    ModelInferenceRequest --> OpenAIReq
    ModelInferenceRequest --> XAIReq
    ModelInferenceRequest --> FireworksReq
    ModelInferenceRequest --> MistralReq
    ModelInferenceRequest --> TogetherReq
    ModelInferenceRequest --> DeepSeekReq
    ModelInferenceRequest --> HyperbolicReq
    ModelInferenceRequest --> TGIReq
    ModelInferenceRequest --> VLLMReq
    
    OpenAIReq --> ProviderInferenceResponse
    XAIReq --> ProviderInferenceResponse
    FireworksReq --> ProviderInferenceResponse
    MistralReq --> ProviderInferenceResponse
    TogetherReq --> ProviderInferenceResponse
    DeepSeekReq --> ProviderInferenceResponse
    HyperbolicReq --> ProviderInferenceResponse
    TGIReq --> ProviderInferenceResponse
    VLLMReq --> ProviderInferenceResponse
```

**Sources:** [crates/tensorzero-core/src/providers/xai.rs:160-168](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:184-186](), [crates/tensorzero-core/src/providers/openai/mod.rs:62-66](), [crates/tensorzero-core/src/providers/mistral.rs:183-193](), [crates/tensorzero-core/src/providers/together.rs:173-183](), [crates/tensorzero-core/src/providers/deepseek.rs:162-172](), [crates/tensorzero-core/src/providers/hyperbolic.rs:152-161](), [crates/tensorzero-core/src/providers/tgi.rs:156-174](), [crates/tensorzero-core/src/providers/vllm.rs:150-158]()

### Message Content Transformation

Providers have different formats for representing message content. For example, OpenAI-compatible providers often share logic for mapping TensorZero's `RequestMessage` to provider-specific roles and content blocks.

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:40-54](), [crates/tensorzero-core/src/providers/xai.rs:26-32]()

## Streaming Support

All providers support streaming inference via Server-Sent Events (SSE).

### Streaming Architecture

```mermaid
sequenceDiagram
    participant Gateway as InferenceSystem
    participant Provider as OpenAIProvider
    participant EventSource as TensorZeroEventSource
    participant ProviderAPI as Provider API
    
    Gateway->>Provider: infer_stream(request)
    Provider->>ProviderAPI: POST (stream=true)
    ProviderAPI-->>Provider: SSE Stream
    Provider->>EventSource: wrap(stream)
    Provider-->>Gateway: PeekableProviderInferenceResponseStream
    
    loop For each chunk
        Gateway->>Provider: stream.next()
        EventSource->>ProviderAPI: Read SSE Event
        ProviderAPI-->>EventSource: data: {...}
        EventSource-->>Provider: Event::Message
        Provider->>Provider: Map to ProviderInferenceResponseChunk
        Provider-->>Gateway: Chunk
    end
```

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:41-54](), [crates/tensorzero-core/src/providers/xai.rs:191-210](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:218-240]()

### First Chunk Peeking

Providers use `peek_first_chunk` to validate the stream before returning it to the inference pipeline. This ensures that any immediate errors (like 401 Unauthorized) are caught before the stream is handed off.

**Sources:** [crates/tensorzero-core/src/inference/mod.rs:50-51](), [crates/tensorzero-core/src/providers/openai/mod.rs:49-54]()

## Provider-Specific Features

### Tool Use (Function Calling)

Providers support tool use with varying capabilities. OpenAI-compatible providers typically use `FunctionToolDef` and `ProviderToolCallConfig`.

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:67-70](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:64-68]()

### Thinking Blocks (Reasoning)

TensorZero supports "Thinking" or "Reasoning" blocks for models like Claude 3.7 or OpenAI o1/o3.

**Native Support:**
- **Anthropic/Gemini**: Support `thinking` parameters like `reasoning_effort` and `thinking_budget_tokens`.
- **OpenAI**: Uses `reasoning_effort` which maps to `thinkingConfig.thinkingLevel`.

**Tag-Based Parsing:**
For providers that don't have native reasoning blocks but return them inside tags (like `<think>`), TensorZero uses `process_think_blocks` to extract them.

**Sources:** [crates/tensorzero-core/src/providers/fireworks/mod.rs:53-60](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:78-82](), [crates/tensorzero-core/src/providers/openai/mod.rs:49-54]()

### Multimodal Input

TensorZero normalizes multimodal inputs (images, audio, files) across providers. For example, OpenAI-compatible providers map MIME types to specific block types like `image_url`, `input_audio`, or `file`.

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:114-127](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:47-53]()

## Batch Inference

Several providers support batch inference for processing large datasets asynchronously.

### Supported Batch Providers
- **GCP Vertex Gemini**: Uses Google Cloud Storage (GCS) for input and output files via `BatchConfig`.
- **OpenAI**: Uses the OpenAI Batches API.

**Sources:** [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:107-140](), [crates/tensorzero-core/src/providers/openai/mod.rs:37-39]()

## Extra Headers and Extra Body

The provider layer allows passthrough of arbitrary parameters to the underlying provider API via `extra_body` and `extra_headers`. This is useful for provider-specific features not yet natively supported by TensorZero (e.g., specific sampling parameters or experimental features).

**Sources:** [crates/tensorzero-core/src/inference/mod.rs:43-43](), [crates/tensorzero-core/src/providers/openai/mod.rs:43-43]()

## Provider Configuration Examples

### OpenAI

```toml
[models.gpt-4o]
routing = ["openai"]

[models.gpt-4o.providers.openai]
type = "openai"
model_name = "gpt-4o"
api_key_location = { location = "env", name = "OPENAI_API_KEY" }
```

### GCP Vertex AI (Gemini)

```toml
[models.gemini]
routing = ["gcp_vertex_gemini"]

[models.gemini.providers.gcp_vertex_gemini]
type = "gcp_vertex_gemini"
model_id = "gemini-2.0-flash"
location = "us-central1"
project_id = "my-gcp-project"
```

**Sources:** [crates/tensorzero-core/src/model.rs:117-125]()

---

