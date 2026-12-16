<!-- source: DeepWiki mcp.deepwiki.com · repo langchain4j/langchain4j · page 4 LLM Provider Integrations · fetched 2026-11-19 -->

# LLM Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/language-models/index.md](docs/docs/integrations/language-models/index.md)
- [docs/docs/tutorials/structured-outputs.md](docs/docs/tutorials/structured-outputs.md)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiFimModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiFimModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingFimModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingFimModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceWithJsonSchemaIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceWithJsonSchemaIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/common/VertexAiGeminiStreamingChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/common/VertexAiGeminiStreamingChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/resources/fingers.mp4](langchain4j-vertex-ai-gemini/src/test/resources/fingers.mp4)

</details>



This page covers the complete set of LLM and AI model provider integration modules available in LangChain4j, including their Maven coordinates, stability status, and the feature capabilities each provider exposes. It also provides a feature support matrix to help select the right integration.

For the core abstractions (`ChatModel`, `StreamingChatModel`, `EmbeddingModel`) that all integrations implement, see [Core Abstractions and Interfaces](#2.2). For details on vector database integrations, see [Embedding Stores and Vector Databases](#5).

---

## Integration Architecture

Every provider integration module is a separate Maven artifact that implements one or more interfaces from `langchain4j-core`. Most integrations implement the standard `ChatModel` and `StreamingChatModel` interfaces to ensure interchangeability.

**Diagram: Provider Modules and Core Interfaces**

```mermaid
graph TD
    core["langchain4j-core"]
    ChatModel["ChatModel (interface)"]
    StreamingChatModel["StreamingChatModel (interface)"]
    EmbeddingModel["EmbeddingModel (interface)"]
    ImageModel["ImageModel (interface)"]
    ModerationModel["ModerationModel (interface)"]

    core --> ChatModel
    core --> StreamingChatModel
    core --> EmbeddingModel
    core --> ImageModel
    core --> ModerationModel

    openai["langchain4j-open-ai"]
    azureopenai["langchain4j-azure-open-ai"]
    anthropic["langchain4j-anthropic"]
    gemini["langchain4j-google-ai-gemini"]
    mistral["langchain4j-mistral-ai"]
    bedrock["langchain4j-bedrock"]
    ollama["langchain4j-ollama"]
    watsonx["langchain4j-watsonx"]
    openaiofficial["langchain4j-open-ai-official"]

    openai -->|implements| ChatModel
    openai -->|implements| StreamingChatModel
    openai -->|implements| EmbeddingModel
    openai -->|implements| ImageModel
    openai -->|implements| ModerationModel

    azureopenai -->|implements| ChatModel
    azureopenai -->|implements| StreamingChatModel
    azureopenai -->|implements| EmbeddingModel
    azureopenai -->|implements| ImageModel

    anthropic -->|implements| ChatModel
    anthropic -->|implements| StreamingChatModel

    gemini -->|implements| ChatModel
    gemini -->|implements| StreamingChatModel
    gemini -->|implements| EmbeddingModel

    mistral -->|implements| ChatModel
    mistral -->|implements| StreamingChatModel
    mistral -->|implements| EmbeddingModel

    bedrock -->|implements| ChatModel
    bedrock -->|implements| StreamingChatModel

    ollama -->|implements| ChatModel
    ollama -->|implements| StreamingChatModel
    ollama -->|implements| EmbeddingModel

    watsonx -->|implements| ChatModel
    watsonx -->|implements| StreamingChatModel
    watsonx -->|implements| EmbeddingModel

    openaiofficial -->|implements| ChatModel
    openaiofficial -->|implements| StreamingChatModel
```

**Sources:** [docs/docs/integrations/language-models/index.md:7-30](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:27-28]()

---

## All Supported Provider Modules

The following table lists the major LLM/model provider modules and their stability status.

| Module (`artifactId`) | Provider / Service | Stability |
|---|---|---|
| `langchain4j-open-ai` | OpenAI API | Stable |
| `langchain4j-open-ai-official` | OpenAI (official SDK) | Beta |
| `langchain4j-azure-open-ai` | Azure OpenAI Service | Stable |
| `langchain4j-anthropic` | Anthropic (Claude) | Stable |
| `langchain4j-google-ai-gemini` | Google AI Gemini (direct API) | Stable |
| `langchain4j-mistral-ai` | Mistral AI | Stable |
| `langchain4j-bedrock` | Amazon Bedrock | Stable |
| `langchain4j-ollama` | Ollama (local inference server) | Stable |
| `langchain4j-watsonx` | IBM watsonx.ai | Beta |
| `langchain4j-community-qianfan` | Baidu Qianfan | Community |
| `langchain4j-community-zhipu-ai` | ZhiPu AI | Community |

**Sources:** [docs/docs/integrations/language-models/index.md:9-27]()

---

## Feature Support Matrix

The following matrix shows the capabilities each provider module exposes. Providers implement standard interfaces while exposing unique features like "Thinking" or "Prompt Caching".

| Provider | Streaming | Tools | JSON Schema | Thinking | Modalities (Input) |
|---|:---:|:---:|:---:|:---:|---|
| **Amazon Bedrock** | ✅ | ✅ | ✅ | ✅ | text, image, PDF |
| **Anthropic** | ✅ | ✅ | ✅ | ✅ | text, image |
| **Azure OpenAI** | ✅ | ✅ | ✅ | | text, image |
| **Google AI Gemini** | ✅ | ✅ | ✅ | ✅ | text, image, audio, video, PDF |
| **Mistral AI** | ✅ | ✅ | ✅ | | text, PDF, audio |
| **Ollama** | ✅ | ✅ | ✅ | | text, image |
| **OpenAI** | ✅ | ✅ | ✅ | ✅ | text, image, audio |

**Sources:** [docs/docs/integrations/language-models/index.md:7-20](), [docs/docs/tutorials/structured-outputs.md:37-39]()

---

## Provider-Specific Capabilities

### Structured Outputs and JSON Schema
Providers like Amazon Bedrock, Azure OpenAI, Google AI Gemini, Mistral, Ollama, and OpenAI support native JSON Schema enforcement via the `ResponseFormat` API [docs/docs/tutorials/structured-outputs.md:53-68](). This ensures the model output adheres to a specified Java POJO or `JsonSchema` structure [docs/docs/tutorials/structured-outputs.md:145-158]().

**Diagram: JSON Schema Request Mapping**

```mermaid
graph LR
    subgraph "LangChain4j Entity"
        ChatRequest["ChatRequest"]
        ResponseFormat["ResponseFormat (type: JSON)"]
        JsonSchema["JsonSchema"]
        JsonObjectSchema["JsonObjectSchema"]
    end

    subgraph "Provider Implementations"
        OpenAiChatModel["OpenAiChatModel"]
        AzureOpenAiChatModel["AzureOpenAiChatModel"]
        GoogleAiGeminiChatModel["GoogleAiGeminiChatModel"]
        BedrockChatModel["BedrockChatModel"]
        MistralAiChatModel["MistralAiChatModel"]
        OllamaChatModel["OllamaChatModel"]
    end

    ChatRequest --> ResponseFormat
    ResponseFormat --> JsonSchema
    JsonSchema --> JsonObjectSchema
    
    JsonObjectSchema -.->|mapped to| OpenAiChatModel
    JsonObjectSchema -.->|mapped to| AzureOpenAiChatModel
    JsonObjectSchema -.->|mapped to| GoogleAiGeminiChatModel
    JsonObjectSchema -.->|mapped to| BedrockChatModel
    JsonObjectSchema -.->|mapped to| MistralAiChatModel
    JsonObjectSchema -.->|mapped to| OllamaChatModel
```

**Sources:** [docs/docs/tutorials/structured-outputs.md:53-128](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:85-94]()

### Thinking and Reasoning
Advanced models support "Thinking" or "Reasoning" blocks.
- **Anthropic**: Supports thinking via `thinkingType("enabled")` and `thinkingBudgetTokens` [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java:48-49](). Thinking content is accessible via `AiMessage.thinking()` [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java:65]().
- **Google AI Gemini**: Supports thinking via `GeminiThinkingConfig` which can include thoughts and define a thinking budget [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:42-45](). The `returnThinking` and `sendThinking` parameters control whether thinking content is returned in the `AiMessage` and sent in subsequent requests, respectively [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:52-53](). Thinking content is available via `AiMessage.thinking()` [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:66]().
- **OpenAI**: Supports reasoning via `reasoningEffort` parameters [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiChatModelIT.java:157]().
- **Bedrock**: Provides thinking/reasoning capabilities for supported models [docs/docs/integrations/language-models/index.md:9]().

**Sources:** [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java:42-67](), [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiChatModelIT.java:102-105](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:42-45](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:52-53](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:66](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:49-50](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:61-63](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:77-79]()

---

## Detailed Integration Pages

Each provider has a dedicated page covering builder configuration, provider-specific capabilities, and API details:

- **[OpenAI Integration](#4.1)** — `OpenAiChatModel`, `OpenAiStreamingChatModel`, tool calling, and official SDK variant.
- **[Azure OpenAI Integration](#4.2)** — `AzureOpenAiChatModel`, authentication (API key, TokenCredential), and Azure-specific features.
- **[Google AI Gemini Integration](#4.3)** — Multimodal support (video, audio), server-side tools (web search), and media resolution.
- **[AWS Bedrock Integration](#4.4)** — `BedrockChatModel` architecture, prompt caching, and thinking configuration.
- **[Anthropic Integration](#4.5)** — `AnthropicChatModel`, extended reasoning, and prompt caching.
- **[Local and GPU-Accelerated Models](#4.6)** — Local inference via `Ollama`, `JLama` (pure Java), and `GPULlama3`.
- **[Other LLM Provider Integrations](#4.7)** — Survey of Mistral AI, Vertex AI, Baidu Qianfan, ZhiPu AI, Workers AI, and HuggingFace.

**Sources:** [docs/docs/integrations/language-models/index.md:7-27](), [docs/docs/tutorials/structured-outputs.md:81-128]()

---

