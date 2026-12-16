<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 5 LLM Provider System · fetched 2026-11-16 -->

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/LLMSelection/AnthropicAiOptions/index.jsx](frontend/src/components/LLMSelection/AnthropicAiOptions/index.jsx)
- [frontend/src/components/LLMSelection/GeminiLLMOptions/index.jsx](frontend/src/components/LLMSelection/GeminiLLMOptions/index.jsx)
- [frontend/src/components/LLMSelection/TogetherAiOptions/index.jsx](frontend/src/components/LLMSelection/TogetherAiOptions/index.jsx)
- [frontend/src/hooks/useGetProvidersModels.js](frontend/src/hooks/useGetProvidersModels.js)
- [server/utils/AiProviders/anthropic/index.js](server/utils/AiProviders/anthropic/index.js)
- [server/utils/AiProviders/azureOpenAi/index.js](server/utils/AiProviders/azureOpenAi/index.js)
- [server/utils/AiProviders/gemini/index.js](server/utils/AiProviders/gemini/index.js)
- [server/utils/AiProviders/lmStudio/index.js](server/utils/AiProviders/lmStudio/index.js)
- [server/utils/AiProviders/localAi/index.js](server/utils/AiProviders/localAi/index.js)
- [server/utils/AiProviders/mistral/index.js](server/utils/AiProviders/mistral/index.js)
- [server/utils/AiProviders/ollama/index.js](server/utils/AiProviders/ollama/index.js)
- [server/utils/AiProviders/openAi/index.js](server/utils/AiProviders/openAi/index.js)
- [server/utils/AiProviders/togetherAi/index.js](server/utils/AiProviders/togetherAi/index.js)
- [server/utils/agents/aibitat/providers/togetherai.js](server/utils/agents/aibitat/providers/togetherai.js)

</details>



The LLM Provider System implements a unified interface for interacting with 40+ different Large Language Model providers. This system abstracts provider-specific APIs behind a common set of methods, enabling the application to switch between providers without changing core chat logic. The system handles message construction, context injection, streaming responses, attachment processing, and performance monitoring.

For information about provider selection and configuration management, see [Provider Configuration](#3.2). For details about how providers integrate with the chat system, see [Chat Streaming Engine](#7.2). For agent-specific provider implementations, see [Agent System](#7.6).

## Provider Architecture Overview

All LLM providers implement a common interface pattern, regardless of the underlying API (OpenAI-compatible, native SDKs, or custom endpoints). Each provider class is instantiated with configuration from environment variables and exposes standardized methods for chat completion.

### Common Provider Structure

```mermaid
graph TB
    subgraph "Provider Interface"
        Constructor["Constructor<br/>(embedder, modelPreference)"]
        GetChat["getChatCompletion()<br/>Non-streaming response"]
        StreamChat["streamGetChatCompletion()<br/>Stream initiation"]
        HandleStream["handleStream()<br/>Process stream chunks"]
        ConstructPrompt["constructPrompt()<br/>Build message array"]
        CompressMessages["compressMessages()<br/>Context compression"]
    end
    
    subgraph "Provider Implementations"
        OllamaAILLM["OllamaAILLM"]
        OpenAiLLM["OpenAiLLM"]
        GeminiLLM["GeminiLLM"]
        AnthropicLLM["AnthropicLLM"]
        AzureOpenAiLLM["AzureOpenAiLLM"]
        LMStudioLLM["LMStudioLLM"]
        Others["TogetherAiLLM, MistralLLM,<br/>LocalAiLLM, HuggingFaceLLM..."]
    end
    
    subgraph "Supporting Components"
        LLMPerformanceMonitor["LLMPerformanceMonitor<br/>Token counting & metrics"]
        NativeEmbedder["NativeEmbedder<br/>Default embedder"]
        ResponseHelpers["Response Helpers<br/>formatChatHistory()<br/>writeResponseChunk()"]
    end
    
    Constructor --> GetChat
    Constructor --> StreamChat
    GetChat --> LLMPerformanceMonitor
    StreamChat --> HandleStream
    ConstructPrompt --> CompressMessages
    
    OllamaAILLM -.implements.-> Constructor
    OpenAiLLM -.implements.-> Constructor
    GeminiLLM -.implements.-> Constructor
    AnthropicLLM -.implements.-> Constructor
    AzureOpenAiLLM -.implements.-> Constructor
    LMStudioLLM -.implements.-> Constructor
    Others -.implements.-> Constructor
    
    GetChat --> ResponseHelpers
    HandleStream --> ResponseHelpers
    Constructor --> NativeEmbedder
```

**Sources:** [server/utils/AiProviders/ollama/index.js:14-46](), [server/utils/AiProviders/openAi/index.js:13-34](), [server/utils/AiProviders/anthropic/index.js:28-62]()

### Provider Instantiation Pattern

Every provider follows a consistent instantiation pattern, usually pulling configuration from the environment variables managed via `updateENV` [server/utils/helpers/updateENV.js:4-245]().

| Component | Purpose | Example |
|-----------|---------|---------|
| `className` | Provider identifier for logging and metrics | `"OllamaAILLM"`, `"OpenAiLLM"` |
| `model` | Active model name | From `modelPreference` or environment variable |
| `limits` | Context window allocation | `{ history: 0.15, system: 0.15, user: 0.7 }` |
| `embedder` | Embedding engine instance | Defaults to `NativeEmbedder` |
| `defaultTemp` | Default temperature | Typically `0.7` |
| Client | Provider-specific API client | OpenAI SDK, Anthropic SDK, Ollama client, etc. |

**Sources:** [server/utils/AiProviders/ollama/index.js:18-46](), [server/utils/AiProviders/openAi/index.js:14-33](), [server/utils/AiProviders/gemini/index.js:28-62]()

## Core Provider Methods

### Message Construction Flow

All providers implement `constructPrompt()` which builds the message array sent to the LLM API. This method handles system prompts, context injection, chat history formatting, and attachment processing.

```mermaid
sequenceDiagram
    participant Chat as Chat Engine
    participant Provider as LLM Provider
    participant Helper as formatChatHistory()
    participant Content as generateContent()
    
    Chat->>Provider: constructPrompt({<br/>systemPrompt,<br/>contextTexts,<br/>chatHistory,<br/>userPrompt,<br/>attachments})
    
    Provider->>Provider: Build system message<br/>(role: "system")
    Provider->>Provider: appendContext(contextTexts)
    
    Provider->>Helper: Format chat history
    loop For each history message
        Helper->>Content: Process message + attachments
        Content-->>Helper: Formatted content
    end
    Helper-->>Provider: Formatted history array
    
    Provider->>Content: Process user prompt + attachments
    Content-->>Provider: User message content
    
    Provider-->>Chat: Complete message array
```

**Sources:** [server/utils/AiProviders/openAi/index.js:109-128](), [server/utils/AiProviders/gemini/index.js:185-199]()

### Context Appending Pattern

The `#appendContext()` private method is implemented consistently across providers to inject retrieved document context into the system prompt:

```javascript
// Pattern used by all providers
#appendContext(contextTexts = []) {
  if (!contextTexts || !contextTexts.length) return "";
  return (
    "\nContext:\n" +
    contextTexts
      .map((text, i) => {
        return `[CONTEXT ${i}]:\n${text}\n[END CONTEXT ${i}]\n\n`;
      })
      .join("")
  );
}
```

**Sources:** [server/utils/AiProviders/ollama/index.js:123-133](), [server/utils/AiProviders/openAi/index.js:49-59](), [server/utils/AiProviders/gemini/index.js:97-106]()

### Attachment Handling

Providers implement `#generateContent()` to handle multimodal inputs (text + images). The method returns either a string (text-only) or an array of content objects (multimodal):

```mermaid
graph LR
    Input["userPrompt + attachments[]"]
    Check{Has<br/>attachments?}
    StringReturn["Return string<br/>(text only)"]
    ArrayBuild["Build content array"]
    TextObj["Add text object<br/>{type: 'text', text}"]
    ImageObjs["For each attachment<br/>Add image_url object"]
    ArrayReturn["Return content array"]
    
    Input --> Check
    Check -->|No| StringReturn
    Check -->|Yes| ArrayBuild
    ArrayBuild --> TextObj
    TextObj --> ImageObjs
    ImageObjs --> ArrayReturn
```

**Sources:** [server/utils/AiProviders/openAi/index.js:96-108](), [server/utils/AiProviders/anthropic/index.js:156-176]()

## Chat Completion Methods

### Non-Streaming Completion

The `getChatCompletion()` method executes a synchronous chat completion and returns the full response with performance metrics:

```mermaid
graph TB
    Start["getChatCompletion(messages, {temperature})"]
    Validate["Validate model<br/>(isValidChatCompletionModel)"]
    Measure["LLMPerformanceMonitor.measureAsyncFunction()"]
    APICall["Provider API call<br/>(OpenAI, Anthropic, etc.)"]
    Extract["Extract response content"]
    BuildMetrics["Build metrics object:<br/>- prompt_tokens<br/>- completion_tokens<br/>- outputTps<br/>- duration<br/>- model<br/>- provider"]
    Return["Return {textResponse, metrics}"]
    
    Start --> Validate
    Validate --> Measure
    Measure --> APICall
    APICall --> Extract
    Extract --> BuildMetrics
    BuildMetrics --> Return
```

**Sources:** [server/utils/AiProviders/openAi/index.js:167-208](), [server/utils/AiProviders/ollama/index.js:290-331]()

### Streaming Completion

The `streamGetChatCompletion()` method initiates a streaming response. It returns a monitored stream object that tracks token usage in real-time:

```mermaid
graph TB
    Start["streamGetChatCompletion(messages, {temperature})"]
    MeasureStream["LLMPerformanceMonitor.measureStream({<br/>func: API stream call,<br/>messages,<br/>modelTag,<br/>provider})"]
    CreateStream["Create streaming API call"]
    WrapStream["Wrap stream with monitoring"]
    Return["Return MonitoredStream"]
    
    Start --> MeasureStream
    MeasureStream --> CreateStream
    CreateStream --> WrapStream
    WrapStream --> Return
    
    Return --> HandleStream["handleStream() processes<br/>the MonitoredStream"]
```

**Sources:** [server/utils/AiProviders/openAi/index.js:211-215](), [server/utils/AiProviders/ollama/index.js:333-335]()

## Provider-Specific Patterns

### Context Window Management

Providers handle context window limits differently, with some using static maps and others performing dynamic discovery:

| Provider | Strategy | Implementation |
|----------|----------|----------------|
| **Ollama** | Cache model metadata | `cacheContextWindows()` fetches from API via `client.list()` and `client.show()` [server/utils/AiProviders/ollama/index.js:84-115]() |
| **OpenAI** | Static model map | `MODEL_MAP.get("openai", modelName)` [server/utils/AiProviders/openAi/index.js:65-67]() |
| **Azure OpenAI** | User-defined only | `AZURE_OPENAI_TOKEN_LIMIT` environment variable [server/utils/AiProviders/azureOpenAi/index.js:99-102]() |
| **Gemini** | API fetch with file cache | `GeminiLLM.fetchModels()` fetches and caches in `models/gemini/models.json` [server/utils/AiProviders/gemini/index.js:177-193]() |
| **LM Studio** | Cache model metadata | `cacheContextWindows()` fetches from `/api/v0/models` endpoint [server/utils/AiProviders/lmStudio/index.js:79-111]() |
| **TogetherAI** | API fetch with file cache | `togetherAiModels()` fetches from `api.together.xyz/v1/models` and caches in `models/togetherAi/models.json` [server/utils/AiProviders/togetherAi/index.js:31-91]() |
| **LocalAI** | API fetch with file cache | `cacheContextWindows()` fetches from `/v1/models` and `/api/models/vram-estimate` [server/utils/AiProviders/localAi/index.js:68-105]() |

### Special Cases

#### Gemini Experimental Detection
Gemini distinguishes between stable and experimental models using a cache-based check or regex on the model name [server/utils/AiProviders/gemini/index.js:155-169](). The frontend component `GeminiModelSelection` groups these models for display [frontend/src/components/LLMSelection/GeminiLLMOptions/index.jsx:74-77]().

#### Ollama Custom Fetch Timeout
Ollama allows users to define a custom timeout for slow local inference via `OLLAMA_RESPONSE_TIMEOUT` [server/utils/AiProviders/ollama/index.js:141-167]().

#### Anthropic Prompt Caching
Anthropic supports prompt caching, configured via `ANTHROPIC_CACHE_CONTROL` environment variable, which can be set to `5m` or `1h` [server/utils/AiProviders/anthropic/index.js:124-137](). The frontend provides a dropdown for this setting [frontend/src/components/LLMSelection/AnthropicAiOptions/index.jsx:64-85]().

## Model Discovery and Management

The system supports dynamic discovery of available models for specific providers via the `getCustomModels` utility [server/utils/helpers/customModels.js:77-192](). The frontend uses the `useGetProviderModels` hook to fetch and categorize these models for user selection.

| Feature | Code Entity | Purpose |
|---------|-------------|---------|
| Hook | `useGetProviderModels` | Manages state for default and custom models based on selected provider [frontend/src/hooks/useGetProvidersModels.js:53-93]() |
| Grouping | `groupModels` | Subgroups models by organization (e.g., TogetherAI, OpenRouter) [frontend/src/hooks/useGetProvidersModels.js:35-41]() |
| Registry | `SUPPORT_CUSTOM_MODELS` | List of providers that support model discovery [server/utils/helpers/customModels.js:18-75]() |

**Sources:** [frontend/src/hooks/useGetProvidersModels.js:53-93](), [server/utils/helpers/customModels.js:77-192]()

For more details on specific components, see the following child pages:
- [Provider Architecture](#5.1)
- [Supported Providers](#5.2)
- [Model Discovery and Management](#5.3)
- [Model Router](#5.4)
- [Adding Custom Providers](#5.5)

---

