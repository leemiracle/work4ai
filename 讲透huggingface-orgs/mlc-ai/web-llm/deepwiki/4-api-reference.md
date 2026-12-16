<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm · page 4 API Reference · fetched 2026-11-18 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)
- [src/conversation.ts](src/conversation.ts)
- [src/engine.ts](src/engine.ts)
- [src/error.ts](src/error.ts)
- [src/index.ts](src/index.ts)
- [src/llm_chat.ts](src/llm_chat.ts)
- [src/openai_api_protocols/chat_completion.ts](src/openai_api_protocols/chat_completion.ts)
- [src/openai_api_protocols/completion.ts](src/openai_api_protocols/completion.ts)
- [src/types.ts](src/types.ts)
- [src/web_worker.ts](src/web_worker.ts)
- [tests/openai_chat_completion.test.ts](tests/openai_chat_completion.test.ts)

</details>



This document provides a comprehensive reference to the WebLLM API, which enables running large language models directly in web browsers. The API is designed to be compatible with the OpenAI API, making it easy for developers familiar with that interface to use WebLLM. For a general overview of WebLLM, see [Overview](#1).

## Core Engine Interfaces

WebLLM provides several engine implementations that share a common interface defined by `MLCEngineInterface`.

```mermaid
classDiagram
    class MLCEngineInterface {
        +chat: Chat
        +completions: Completions
        +embeddings: Embeddings
        +setInitProgressCallback(callback: InitProgressCallback)
        +getInitProgressCallback(): InitProgressCallback
        +setAppConfig(appConfig: AppConfig)
        +reload(modelId: string|string[], chatOpts?: ChatOptions|ChatOptions[])
        +chatCompletion(request: ChatCompletionRequest)
        +completion(request: CompletionCreateParams)
        +embedding(request: EmbeddingCreateParams)
        +runtimeStatsText(modelId?: string)
        +interruptGenerate()
        +unload()
        +resetChat(keepStats?: boolean, modelId?: string)
        +getMessage(modelId?: string)
        +forwardTokensAndSample(inputIds: Array~number~, isPrefill: boolean, modelId?: string)
        +setLogLevel(logLevel: LogLevel)
    }
    
    class MLCEngine {
        +constructor(engineConfig?: MLCEngineConfig)
    }
    
    class WebWorkerMLCEngine {
        +constructor(worker: ChatWorker, engineConfig?: MLCEngineConfig)
    }
    
    class ServiceWorkerMLCEngine {
        +constructor(/* ... */)
    }
    
    MLCEngineInterface <|-- MLCEngine
    MLCEngineInterface <|-- WebWorkerMLCEngine
    MLCEngineInterface <|-- ServiceWorkerMLCEngine
```

Sources: [src/types.ts:62-242](), [src/engine.ts:105-682](), [src/web_worker.ts:422-1010]()

### MLCEngine

The main interface for loading and interacting with models. This engine runs in the main thread.

```typescript
// Create and load a model in one step
const engine = await CreateMLCEngine("Llama-3.1-8B-Instruct-q4f16_1-MLC");

// Or create and then load separately
const engine = new MLCEngine();
await engine.reload("Llama-3.1-8B-Instruct-q4f16_1-MLC");
```

#### Constructor

```typescript
constructor(engineConfig?: MLCEngineConfig)
```

- `engineConfig`: Optional configuration for the engine

#### Key Methods

| Method | Description |
|--------|-------------|
| `reload(modelId, chatOpts?)` | Loads one or more models |
| `unload()` | Unloads all models and releases resources |
| `resetChat(keepStats?, modelId?)` | Resets the chat state |
| `interruptGenerate()` | Interrupts ongoing text generation |
| `getMessage(modelId?)` | Gets the current generated message |
| `runtimeStatsText(modelId?)` | Gets runtime statistics |

Sources: [src/engine.ts:89-97](), [src/engine.ts:105-1021]()

### Web Worker Engine

Allows running models in a background thread via Web Workers.

```typescript
// Create and load a model in a Web Worker
const worker = new Worker(new URL('./worker.ts', import.meta.url), {type: 'module'});
const engine = await CreateWebWorkerMLCEngine(worker, "Llama-3.1-8B-Instruct-q4f16_1-MLC");
```

Sources: [src/web_worker.ts:401-410](), [src/web_worker.ts:422-1010]()

### Service Worker Engine

Allows running models in a persistent background context via Service Workers.

```typescript
// Create and load a model in a Service Worker
const engine = await CreateServiceWorkerMLCEngine(
  './service-worker.js', 
  "Llama-3.1-8B-Instruct-q4f16_1-MLC"
);
```

Sources: [src/index.ts:41-44]()

## OpenAI-Compatible API

WebLLM implements APIs compatible with OpenAI's interfaces for chat completions, text completions, and embeddings.

```mermaid
graph TD
    Client["Client Application"] --> MLCEngineInterface

    subgraph "MLCEngineInterface"
        MLCEngineInterface --> Chat["engine.chat"]
        MLCEngineInterface --> Completions["engine.completions"]
        MLCEngineInterface --> Embeddings["engine.embeddings"]
        
        Chat --> ChatCompletions["chat.completions.create()"]
        Completions --> CompletionsCreate["completions.create()"]
        Embeddings --> EmbeddingsCreate["embeddings.create()"]
    end
    
    ChatCompletions --> CC["/v1/chat/completions"]
    CompletionsCreate --> CMP["/v1/completions"]
    EmbeddingsCreate --> EM["/v1/embeddings"]
    
    subgraph "OpenAI API Compatibility"
        CC
        CMP
        EM
    end
```

Sources: [src/engine.ts:107-113](), [src/openai_api_protocols/chat_completion.ts:48-77](), [src/openai_api_protocols/completion.ts:32-51]()

### Chat Completions API

The Chat Completions API allows generating conversational responses:

```typescript
// Generate a chat completion
const response = await engine.chat.completions.create({
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Hello, how are you?" }
  ],
  temperature: 0.7,
  max_tokens: 100
});
```

For streaming responses:

```typescript
// Stream a chat completion
const stream = await engine.chat.completions.create({
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Hello, how are you?" }
  ],
  temperature: 0.7,
  max_tokens: 100,
  stream: true
});

for await (const chunk of stream) {
  // Process each chunk
  console.log(chunk.choices[0].delta.content);
}
```

#### Chat Completion Request Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `messages` | Array<ChatCompletionMessageParam> | List of messages in the conversation |
| `stream` | boolean | Whether to stream responses |
| `temperature` | number | Controls randomness (0.0-2.0) |
| `max_tokens` | number | Maximum tokens to generate |
| `top_p` | number | Nucleus sampling parameter (0.0-1.0) |
| `frequency_penalty` | number | Penalty for repeated tokens (-2.0-2.0) |
| `presence_penalty` | number | Penalty for new tokens (-2.0-2.0) |
| `stop` | string \| string[] | Sequences that stop generation |
| `logit_bias` | Record<string, number> | Modify token likelihoods |
| `seed` | number | For deterministic generation |
| `response_format` | ResponseFormat | Control output format (e.g. JSON) |
| `tools` | Array<ChatCompletionTool> | Function calling tools |
| `model` | string | Model ID to use (only needed with multiple models) |

Sources: [src/openai_api_protocols/chat_completion.ts:89-279]()

#### Chat Completion Response

```typescript
interface ChatCompletion {
  id: string;
  choices: Array<ChatCompletion.Choice>;
  model: string;
  object: "chat.completion";
  created: number;
  usage?: CompletionUsage;
}
```

Sources: [src/openai_api_protocols/chat_completion.ts:283-328]()

### Text Completions API

The Text Completions API allows completing a given text prompt:

```typescript
// Generate a text completion
const response = await engine.completions.create({
  prompt: "Once upon a time",
  temperature: 0.7,
  max_tokens: 100
});
```

#### Text Completion Request Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | string | The text to complete |
| `stream` | boolean | Whether to stream responses |
| `temperature` | number | Controls randomness (0.0-2.0) |
| `max_tokens` | number | Maximum tokens to generate |
| `top_p` | number | Nucleus sampling parameter (0.0-1.0) |
| `frequency_penalty` | number | Penalty for repeated tokens (-2.0-2.0) |
| `presence_penalty` | number | Penalty for new tokens (-2.0-2.0) |
| `stop` | string \| string[] | Sequences that stop generation |
| `logit_bias` | Record<string, number> | Modify token likelihoods |
| `seed` | number | For deterministic generation |
| `echo` | boolean | Echo back the prompt in response |
| `model` | string | Model ID to use (only needed with multiple models) |

Sources: [src/openai_api_protocols/completion.ts:62-200]()

#### Text Completion Response

```typescript
interface Completion {
  id: string;
  choices: Array<CompletionChoice>;
  created: number;
  model: string;
  object: "text_completion";
  usage?: CompletionUsage;
}
```

Sources: [src/openai_api_protocols/completion.ts:253-294]()

### Embeddings API

The Embeddings API allows generating vector representations of text:

```typescript
// Generate embeddings
const response = await engine.embeddings.create({
  input: ["Hello world", "Another text"],
  model: "embedding-model-id"
});
```

Note: To use this API, you must load a model with `ModelType.embedding` set in its model record.

Sources: [src/error.ts:496-505]()

## Configuration

WebLLM provides several configuration interfaces for customizing behavior.

### MLCEngineConfig

Used when creating an engine.

```typescript
interface MLCEngineConfig {
  appConfig?: AppConfig;
  initProgressCallback?: InitProgressCallback;
  logitProcessorRegistry?: Map<string, LogitProcessor>;
  logLevel?: LogLevel;
}
```

Sources: [src/config.ts:112-117]()

### AppConfig

Configures the available models.

```typescript
interface AppConfig {
  model_list: Array<ModelRecord>;
  useIndexedDBCache?: boolean;
}
```

Sources: [src/config.ts:276-279]()

### ModelRecord

Defines a model available for loading.

```typescript
interface ModelRecord {
  model: string;
  model_id: string;
  model_lib: string;
  overrides?: ChatOptions;
  vram_required_MB?: number;
  low_resource_required?: boolean;
  buffer_size_required_bytes?: number;
  required_features?: Array<string>;
  model_type?: ModelType;
}
```

Sources: [src/config.ts:253-263]()

### ChatOptions and GenerationConfig

`ChatOptions` is used when loading a model to override configuration values, while `GenerationConfig` is used when generating text to override generation parameters for a specific request.

```typescript
// Configuration for each generation
interface GenerationConfig {
  top_p?: number | null;
  temperature?: number | null;
  max_tokens?: number | null;
  frequency_penalty?: number | null;
  presence_penalty?: number | null;
  stop?: string | null | Array<string>;
  n?: number | null;
  logit_bias?: Record<string, number> | null;
  logprobs?: boolean | null;
  top_logprobs?: number | null;
  response_format?: ResponseFormat | null;
  // ... and more
}
```

Sources: [src/config.ts:99-100](), [src/config.ts:126-144]()

## Integration with Web Workers and Service Workers

WebLLM provides integration with Web Workers and Service Workers for running models in background threads.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant WMLCEngine as "WebWorkerMLCEngine"
    participant Worker as "Web Worker"
    participant WMLCEngineHandler as "WebWorkerMLCEngineHandler"
    participant MLCEngine as "MLCEngine"
    participant WebGPU as "WebGPU"
    
    Client->>WMLCEngine: new WebWorkerMLCEngine(worker)
    Client->>WMLCEngine: reload("model-id")
    WMLCEngine->>Worker: postMessage({kind: "reload", ...})
    Worker->>WMLCEngineHandler: onmessage event
    WMLCEngineHandler->>MLCEngine: reload("model-id")
    MLCEngine->>WebGPU: Initialize model
    MLCEngine-->>WMLCEngineHandler: Model loaded
    WMLCEngineHandler-->>Worker: postMessage({kind: "return", ...})
    Worker-->>WMLCEngine: onmessage event
    WMLCEngine-->>Client: reload() resolves
    
    Client->>WMLCEngine: chat.completions.create(request)
    WMLCEngine->>Worker: postMessage({kind: "chatCompletionNonStreaming", ...})
    Worker->>WMLCEngineHandler: onmessage event
    WMLCEngineHandler->>MLCEngine: chatCompletion(request)
    MLCEngine->>WebGPU: Generate text
    MLCEngine-->>WMLCEngineHandler: Response
    WMLCEngineHandler-->>Worker: postMessage({kind: "return", ...})
    Worker-->>WMLCEngine: onmessage event
    WMLCEngine-->>Client: chat.completions.create() resolves
```

Sources: [src/web_worker.ts:60-378](), [src/web_worker.ts:422-1010]()

### Web Worker Integration

Web Worker integration allows running models in a background thread, which prevents UI freezing during heavy computation.

```typescript
// In your main application
const worker = new Worker(new URL('./worker.ts', import.meta.url), {type: 'module'});
const engine = await CreateWebWorkerMLCEngine(worker, "model-id");

// In your worker.ts file
import * as webllm from '@mlc-ai/web-llm';

const handler = new webllm.WebWorkerMLCEngineHandler();
onmessage = handler.onmessage.bind(handler);
```

Sources: [src/web_worker.ts:61-377](), [src/web_worker.ts:422-1010]()

### Service Worker Integration

Service Worker integration provides persistence across page loads and allows models to run in the background even when the page is closed.

```typescript
// In your main application
const engine = await CreateServiceWorkerMLCEngine('./service-worker.js', "model-id");

// In your service-worker.js file
import * as webllm from '@mlc-ai/web-llm';

const handler = new webllm.ServiceWorkerMLCEngineHandler();
self.addEventListener('message', (event) => {
  handler.onmessage(event);
});
```

Sources: [src/index.ts:41-44]()

## Advanced Features

### Logit Processors

WebLLM allows for custom processing of token logits through the `LogitProcessor` interface.

```typescript
interface LogitProcessor {
  processLogits: (logits: Float32Array) => Float32Array;
  processSampledToken: (token: number) => void;
  resetState: () => void;
}
```

This can be used for custom token sampling strategies, enforcing constraints, or implementing specialized behaviors.

Sources: [src/types.ts:37-57]()

### Grammar and JSON Mode

WebLLM supports structured output through JSON mode and grammar-based generation.

```typescript
// Generate JSON output
const response = await engine.chat.completions.create({
  messages: [
    { role: "user", content: "List 3 fruits as a JSON array" }
  ],
  response_format: { type: "json_object" }
});

// Use custom grammar
const response = await engine.chat.completions.create({
  messages: [
    { role: "user", content: "Generate content following a specific format" }
  ],
  response_format: { 
    type: "grammar", 
    grammar: "your-grammar-definition-here" 
  }
});
```

Sources: [src/llm_chat.ts:107-116](), [src/openai_api_protocols/chat_completion.ts:228-242]()

### Function Calling

WebLLM supports function calling, which allows models to invoke functions defined by the application.

```typescript
// Define tools (functions)
const tools = [
  {
    type: "function",
    function: {
      name: "get_weather",
      description: "Get the current weather in a location",
      parameters: {
        type: "object",
        properties: {
          location: {
            type: "string",
            description: "The city and state"
          }
        },
        required: ["location"]
      }
    }
  }
];

// Use function calling
const response = await engine.chat.completions.create({
  messages: [
    { role: "user", content: "What's the weather like in San Francisco?" }
  ],
  tools: tools
});
```

Function calling is currently supported only by specific models, as defined in the `functionCallingModelIds` array.

Sources: [src/config.ts:295-301](), [src/openai_api_protocols/chat_completion.ts:212-226]()

## Error Handling

WebLLM provides detailed error classes for various failure scenarios. Some common errors include:

| Error | Description |
|-------|-------------|
| `WebGPUNotAvailableError` | WebGPU is not supported in the current environment |
| `DeviceLostError` | The WebGPU device was lost (often due to OOM) |
| `ModelNotLoadedError` | Attempted to use a model before loading it |
| `ContextWindowSizeExceededError` | The prompt exceeds the model's context window |
| `ShaderF16SupportError` | The model requires shader-f16 support |

Sources: [src/error.ts:1-812]()

---

