<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 4 Model Provider Integration · fetched 2026-11-25 -->

# Model Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/providers.md](docs/api/providers.md)
- [docs/models/compatible-apis.md](docs/models/compatible-apis.md)
- [docs/models/google.md](docs/models/google.md)
- [docs/models/overview.md](docs/models/overview.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/ARCHITECTURE.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/ARCHITECTURE.md)
- [pydantic_ai_slim/pydantic_ai/models/__init__.py](pydantic_ai_slim/pydantic_ai/models/__init__.py)
- [pydantic_ai_slim/pydantic_ai/models/google.py](pydantic_ai_slim/pydantic_ai/models/google.py)
- [pydantic_ai_slim/pydantic_ai/profiles/_special_tokens.py](pydantic_ai_slim/pydantic_ai/profiles/_special_tokens.py)
- [pydantic_ai_slim/pydantic_ai/providers/__init__.py](pydantic_ai_slim/pydantic_ai/providers/__init__.py)
- [tests/clai2/test_model_base_url.py](tests/clai2/test_model_base_url.py)
- [tests/models/test_google.py](tests/models/test_google.py)
- [tests/models/test_model.py](tests/models/test_model.py)
- [tests/providers/test_openai_compatible_http_clients.py](tests/providers/test_openai_compatible_http_clients.py)
- [tests/providers/test_provider_names.py](tests/providers/test_provider_names.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_special_tokens.py](tests/test_special_tokens.py)

</details>



Pydantic AI provides a unified model abstraction layer that decouples agent logic from specific Large Language Model (LLM) vendors [docs/models/overview.md:5-9](). This architecture enables agents to interact seamlessly with over 15 distinct provider families and local runtimes through a consistent interface, allowing developers to switch models or providers without rewriting agent code [docs/models/overview.md:5-9]().

Sources: [docs/models/overview.md:5-9](), [pydantic_ai_slim/pydantic_ai/models/__init__.py:186-186]()

---

## 4.1 Model Architecture and Abstraction

The core abstraction layer centers around the `AbstractModel` base class [pydantic_ai_slim/pydantic_ai/models/__init__.py:206-206]() which defines standard methods like `request()` and `request_stream()` for handling synchronous and streaming interactions. Supporting this layer are `ModelProfile` specifications [pydantic_ai_slim/pydantic_ai/models/__init__.py:186-192]() that govern model capabilities, constraints, and tool invocation styles, alongside a dynamic provider pattern (`Provider`) that manages client authentication and request serialization [pydantic_ai_slim/pydantic_ai/providers/__init__.py:60-72]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Query: 'What is the weather?'"]
    end

    subgraph "CodeEntitySpace"
        Agent["Agent.run()"]
        Model["AbstractModel.request()"]
        ModelSettings["ModelSettings"]
        Provider["Provider"]
        LLM_API["LLM API Endpoint"]
        
        Agent -->|"messages, settings"| Model
        Model -->|"merge_model_settings"| ModelSettings
        Model --> Provider
        Provider -->|"HTTP request"| LLM_API
    end
    
    UserPrompt -.-> Agent
    LLM_API -->|"ModelResponse"| Model
    Model --> Agent
```
*Figure 4.1: Model request abstraction bridging natural language requests to code entities.*

Sources: [pydantic_ai_slim/pydantic_ai/models/__init__.py:186-206](), [pydantic_ai_slim/pydantic_ai/providers/__init__.py:60-72]()

For details on the base class design, request execution flow, profile configurations, settings systems, and wire-contract test matrices, see [Model Architecture and Abstraction](#4.1).

Sources: [pydantic_ai_slim/pydantic_ai/models/__init__.py:186-206](), [pydantic_ai_slim/pydantic_ai/providers/__init__.py:60-72]()

---

## 4.2 OpenAI Integration

OpenAI integration is implemented via `OpenAIChatModel` and `OpenAIResponsesModel` [tests/models/test_model.py:52-52](), supporting advanced capabilities such as reasoning effort settings, built-in web search, structured thinking content blocks, prompt caching, and robust error handling categories.

Sources: [tests/models/test_model.py:52-52]()

For details on OpenAI-specific features, model variants, and error handling mechanisms, see [OpenAI Integration](#4.2).

Sources: [tests/models/test_model.py:52-52]()

---

## 4.3 Anthropic Integration

The `AnthropicModel` class [tests/models/test_model.py:45-45]() interfaces directly with Anthropic Claude models, offering prompt caching, built-in tools (such as web search and code execution), thinking support, and precise thinking block binding.

Sources: [tests/models/test_model.py:45-45]()

For details on Anthropic prompt caching strategies and tool integrations, see [Anthropic Integration](#4.3).

Sources: [tests/models/test_model.py:45-45]()

---

## 4.4 Google and Gemini Integration

Google models are supported primarily via `GoogleModel` (using the modern SDK-based `google-genai` client) [pydantic_ai_slim/pydantic_ai/models/google.py:7-8](), providing robust multimodal support, built-in Google Search, code execution, and file search tools [pydantic_ai_slim/pydantic_ai/models/google.py:64-68]().

Sources: [pydantic_ai_slim/pydantic_ai/models/google.py:7-8](), [pydantic_ai_slim/pydantic_ai/models/google.py:64-68]()

For details on SDK integration, multimodal inputs, and configuration, see [Google and Gemini Integration](#4.4).

Sources: [pydantic_ai_slim/pydantic_ai/models/google.py:7-8]()

---

## 4.5 AWS Bedrock Integration

The `BedrockConverseModel` class [tests/models/test_model.py:46-46]() leverages `boto3` to interact with AWS Bedrock endpoints using the Converse API. It supports cache point management, multimodal content payloads, S3-hosted file references, and the Bedrock Mantle provider interface.

Sources: [tests/models/test_model.py:46-46]()

For details on Bedrock configuration and caching, see [AWS Bedrock Integration](#4.5).

Sources: [tests/models/test_model.py:46-46]()

---

## 4.6 Additional Model Providers

Pydantic AI natively integrates or supports OpenAI-compatible gateways for a wide variety of secondary providers, including Groq [tests/models/test_model.py:50-50](), Mistral [tests/models/test_model.py:51-51](), Cohere [tests/models/test_model.py:47-47](), OpenRouter [tests/models/test_model.py:53-53](), DeepSeek, HuggingFace, xAI, Cerebras, ZAI, Ollama, Moonshot, Heroku, and Vercel [docs/models/overview.md:27-58]().

Sources: [tests/models/test_model.py:47-53](), [docs/models/overview.md:27-58]()

For details on provider-specific models, limitations, and configuration parameters, see [Additional Model Providers](#4.6).

Sources: [tests/models/test_model.py:47-53](), [docs/models/overview.md:27-58]()

---

## 4.7 Local Inference with Outlines

The `OutlinesModel` enables structured local inference by wrapping high-throughput inference backends such as Transformers, llama.cpp, MLX, SGLang, and vLLM with grammar-constrained generation guarantees.

Sources: [pydantic_ai_slim/pydantic_ai/models/__init__.py:186-186]()

For details on setting up local backends and execution pipelines, see [Local Inference with Outlines](#4.7).

Sources: [pydantic_ai_slim/pydantic_ai/models/__init__.py:186-186]()

---

## 4.8 Model Utilities, Wrappers, and Gateway

Model behaviors can be augmented using wrapper classes such as `InstrumentedModel`, fallback mechanisms, and general `WrapperModel` implementations [tests/models/test_model.py:37-37](). Additionally, testing models (`TestModel`) [tests/models/test_model.py:36-36]() and centralized provider gateways facilitate mock testing and production traffic routing [docs/models/overview.md:19-19]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["Agent Invocation: Summarize report"]
    end

    subgraph "CodeEntitySpace"
        Wrapper["WrapperModel"]
        Instrumented["InstrumentedModel"]
        OpenAI["OpenAIChatModel"]
        
        Wrapper --> Instrumented
        Instrumented --> OpenAI
    end

    UserRequest -.-> Wrapper
```
*Figure 4.2: Model wrapper composition bridging user requests to concrete model entities.*

Sources: [docs/models/overview.md:19-19](), [tests/models/test_model.py:36-37]()

For details on instrumentation, failover logic, testing mocks, and the gateway architecture, see [Model Utilities, Wrappers, and Gateway](#4.8).

Sources: [docs/models/overview.md:19-19](), [tests/models/test_model.py:36-37]()

---

## 4.9 Multimodal Input

Pydantic AI models accept multimodal payloads across text, image, audio, video, and document modalities via standardized types including `ImageUrl`, `AudioUrl`, `VideoUrl`, `DocumentUrl`, and `BinaryContent` [tests/test_examples.py:39-68]().

Sources: [tests/test_examples.py:39-68]()

For details on formatting and processing multimodal data across providers, see [Multimodal Input](#4.9).

Sources: [tests/test_examples.py:39-68]()

---

## 4.10 Embeddings

Vector representations and semantic search capabilities are supported through the `Embedder` class and corresponding embedding model providers (including OpenAI, Google, Cohere, Bedrock, VoyageAI, and SentenceTransformers) for Retrieval-Augmented Generation (RAG) [tests/test_examples.py:63-64]().

Sources: [tests/test_examples.py:63-64]()

For details on embedding provider integration and usage, see [Embeddings](#4.10).

Sources: [tests/test_examples.py:63-64]()

---

