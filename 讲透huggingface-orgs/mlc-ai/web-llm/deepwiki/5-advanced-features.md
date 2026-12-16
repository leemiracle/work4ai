<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm · page 5 Advanced Features · fetched 2026-11-18 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/cache-usage/package.json](examples/cache-usage/package.json)
- [examples/get-started-web-worker/package.json](examples/get-started-web-worker/package.json)
- [examples/json-mode/package.json](examples/json-mode/package.json)
- [examples/multi-round-chat/package.json](examples/multi-round-chat/package.json)
- [examples/next-simple-chat/package.json](examples/next-simple-chat/package.json)
- [examples/seed-to-reproduce/package.json](examples/seed-to-reproduce/package.json)
- [examples/streaming/package.json](examples/streaming/package.json)
- [site/_config.yml](site/_config.yml)
- [site/index.md](site/index.md)

</details>



This page documents the advanced capabilities of WebLLM beyond basic chat completion functionality. These features extend the core functionality while maintaining compatibility with the OpenAI API format, enabling more sophisticated use cases and improved performance.

For information about core components and basic usage, see [Core Components](#2) and [Getting Started](#1.2).

## Function Calling

Function calling allows language models to invoke predefined functions based on user queries, enabling integration with external tools and APIs. WebLLM implements this feature in a manner similar to OpenAI's API.

```mermaid
sequenceDiagram
    participant Client
    participant Engine as "MLCEngine"
    participant ChatPipeline as "LLMChatPipeline"
    participant Processor as "FunctionProcessor"
    
    Client->>Engine: chat.completions.create({messages, tools})
    Engine->>ChatPipeline: generate with tools
    Note over ChatPipeline: Model detects function need
    ChatPipeline->>Processor: process function call
    Processor-->>ChatPipeline: function_call object
    ChatPipeline-->>Engine: completion with function_call
    Engine-->>Client: response with function details
    
    Note right of Client: Client executes function
    Client->>Engine: chat.completions.create({messages with function result})
    Engine->>ChatPipeline: continue generation
    ChatPipeline-->>Engine: final response
    Engine-->>Client: completion incorporating function result
```

To use function calling in WebLLM, define functions using the `tools` parameter in the chat completion request:

```typescript
const functionTools = [
  {
    type: "function",
    function: {
      name: "get_weather",
      description: "Get current weather in a location",
      parameters: {
        type: "object",
        properties: {
          location: { type: "string", description: "City name" },
        },
        required: ["location"],
      },
    },
  }
];

const response = await engine.chat.completions.create({
  messages: [{ role: "user", content: "What's the weather in Boston?" }],
  tools: functionTools,
  tool_choice: "auto" // or specify a specific function
});
```

WebLLM's function calling implementation is still under development, with ongoing improvements to ensure full compatibility with OpenAI's API.

Sources: README.md:23, README.md:37, README.md:310-312

## JSON Mode and Schema

JSON mode ensures that model output is valid, structured JSON data, which is particularly useful for applications that need to process responses programmatically. This feature is implemented in the WebAssembly portion of the model library for optimal performance.

```mermaid
graph TD
    A["Client Request"] -->|"response_format: {type: 'json_object'}"| B["MLCEngine"]
    B --> C["LLMChatPipeline"]
    C --> D["Tokenizer"]
    D --> E["Prefill Stage"]
    
    E --> F["Token Generation Loop"]
    F --> G["JSONValidator"]
    G -->|"Valid partial JSON"| F
    G -->|"Needs correction"| H["Corrective Sampling"]
    H --> F
    
    F -->|"Generation complete"| I["Valid JSON Response"]
    I --> J["Client"]
    
    subgraph "WebAssembly Execution Environment"
        E
        F
        G
        H
    end
```

To use JSON mode in WebLLM, set the `response_format` parameter in your completion request:

```typescript
const result = await engine.chat.completions.create({
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "List three fruits with their colors in JSON format." }
  ],
  response_format: { type: "json_object" }
});
```

WebLLM also supports custom JSON schemas, allowing you to specify the structure of the expected JSON output. This enables more controlled structured generation for specific applications.

Sources: README.md:40-41, README.md:310-311

## Logit Processors

Logit processors provide fine-grained control over token generation by modifying the probability distribution before sampling. This enables customization of generation behavior through parameters like temperature, repetition penalty, and top-k/top-p filtering.

```mermaid
graph LR
    A["Raw Logits"] --> B["LogitProcessor.processLogits()"]
    
    subgraph "Standard Processors"
        C["TemperatureLogitProcessor"]
        D["RepetitionPenaltyLogitProcessor"]
        E["TopPLogitProcessor"]
        F["TopKLogitProcessor"]
    end
    
    B --> C
    C --> D
    D --> E
    E --> F
    
    F --> G["SamplerState.sampleToken()"]
    G --> H["Generated Token"]
    
    I["MLCEngine.chatOpts"] -->|"configures"| C
    I -->|"configures"| D
    I -->|"configures"| E
    I -->|"configures"| F
```

WebLLM provides several parameters to control generation behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `temperature` | Controls randomness (lower = more deterministic) | 0.7 |
| `repetition_penalty` | Penalizes repeated tokens | 1.1 |
| `top_p` | Nucleus sampling parameter | 0.9 |
| `top_k` | Limits vocabulary to top k tokens | 40 |
| `seed` | Sets random seed for reproducible generation | random |

These parameters can be specified in the chat completion request:

```typescript
const result = await engine.chat.completions.create({
  messages: [{ role: "user", content: "Tell me a story" }],
  temperature: 0.7,
  repetition_penalty: 1.1,
  top_p: 0.9,
  top_k: 40,
  seed: 42 // For reproducible results
});
```

For even more control, you can set default parameters when creating the engine:

```typescript
const chatOpts = {
  repetition_penalty: 1.01,
  // other custom options
};

const engine = await CreateMLCEngine(
  "Llama-3.1-8B-Instruct-q4f32_1-MLC",
  { /* engineConfig */ },
  chatOpts
);
```

Sources: README.md:310-313

## Caching and Performance

WebLLM implements efficient caching mechanisms to store model files and avoid repeated downloads. This significantly improves performance for returning users and reduces bandwidth usage.

```mermaid
graph TD
    A["MLCEngine.reload(modelId)"] --> B["ModelRecord.init()"]
    B --> C["CacheManager.fetch()"]
    
    C -->|"Check cache"| D{"Cache hit?"}
    D -->|"Yes"| E["Load from cache"]
    D -->|"No"| F["Fetch from network"]
    
    F --> G["CacheManager.update()"]
    G --> H["Store in cache"]
    
    E --> I["Initialize model"]
    H --> I
    
    I --> J["TVMRuntime.initWasm()"]
    J --> K["WebGPU initialization"]
    
    subgraph "Cache Storage Options"
        L["Browser Cache API"]
        M["IndexedDB Storage"]
    end
    
    G --> L
    G --> M
```

WebLLM uses two primary caching mechanisms:

1. **Browser Cache API**: For HTTP-based caching of model files
2. **IndexedDB**: For persistent storage across browser sessions

You can monitor and manage cache usage programmatically:

```typescript
// Get cache statistics
const stats = await engine.cacheManager.getStats();
console.log("Cache usage:", stats);

// Clear cache if needed
await engine.cacheManager.clear();
```

For optimal performance in production applications:

1. Use Web Workers or Service Workers to offload computation from the main thread
2. Pre-warm the cache by loading models in advance
3. Use quantized models (with q4f32 or q4f16 quantization) for better performance
4. Consider model size vs. quality tradeoffs for your use case

The cache can be configured through the `engineConfig` parameter:

```typescript
const engine = await CreateMLCEngine(
  modelId,
  {
    cacheOptions: {
      // Configure cache behavior
      indexedDbStorageLimit: 2 * 1024 * 1024 * 1024, // 2GB limit
    }
  }
);
```

Sources: README.md:50-52, README.md:298-325

## Seed-Based Reproducibility

WebLLM supports deterministic text generation through seed values, allowing for reproducible results. This is particularly useful for testing, debugging, and ensuring consistent behavior in applications.

```mermaid
graph TD
    A["MLCEngine.chat.completions.create()"] --> B["Set seed parameter"]
    B --> C["Initialize random number generator"]
    C --> D["Token sampling with fixed seed"]
    D --> E["Reproducible output"]
    
    F["Different seed"] --> G["Different but deterministic output"]
    C --> G
```

To use seed-based reproducibility:

```typescript
// First generation with seed 42
const response1 = await engine.chat.completions.create({
  messages: [{ role: "user", content: "Tell me a fact about space" }],
  seed: 42
});

// Second generation with same seed will produce identical results
const response2 = await engine.chat.completions.create({
  messages: [{ role: "user", content: "Tell me a fact about space" }],
  seed: 42
});

// Different seed produces different results
const response3 = await engine.chat.completions.create({
  messages: [{ role: "user", content: "Tell me a fact about space" }],
  seed: 100
});
```

When `seed` is specified, WebLLM will initialize the random number generator with that value, ensuring that token sampling produces the same result each time, given identical inputs and parameters.

Sources: README.md:312, examples/seed-to-reproduce/package.json

## Worker Integration for Performance

WebLLM supports various worker integration options to optimize UI responsiveness and performance by moving computation off the main thread.

```mermaid
graph LR
    A["Application"] --> B{"Worker Type"}
    
    B -->|"Main Thread"| C["MLCEngine"]
    B -->|"Web Worker"| D["WebWorkerMLCEngine"]
    B -->|"Service Worker"| E["ServiceWorkerMLCEngine"]
    
    C --> F["Direct WebGPU"]
    D --> G["Background Thread WebGPU"]
    E --> H["Persistent Background WebGPU"]
    
    subgraph "Use Cases"
        I["Simple websites"]
        J["Complex web apps"]
        K["Chrome extensions/PWAs"]
    end
    
    C --- I
    D --- J
    E --- K
```

### Web Worker Integration

Web Workers allow running the model in a background thread, preventing UI freezes during computation:

```typescript
// worker.ts
import { WebWorkerMLCEngineHandler } from "@mlc-ai/web-llm";
const handler = new WebWorkerMLCEngineHandler();
self.onmessage = (msg) => handler.onmessage(msg);

// main.ts
import { CreateWebWorkerMLCEngine } from "@mlc-ai/web-llm";
const engine = await CreateWebWorkerMLCEngine(
  new Worker(new URL("./worker.ts", import.meta.url), { type: "module" }),
  modelId,
  { initProgressCallback }
);
```

### Service Worker Integration

Service Workers provide persistence across page reloads, making models available immediately when returning to the site:

```typescript
// sw.ts
import { ServiceWorkerMLCEngineHandler } from "@mlc-ai/web-llm";
let handler;
self.addEventListener("activate", () => {
  handler = new ServiceWorkerMLCEngineHandler();
});

// main.ts
import { CreateServiceWorkerMLCEngine } from "@mlc-ai/web-llm";
await navigator.serviceWorker.register(new URL("sw.ts", import.meta.url), { type: "module" });
const engine = await CreateServiceWorkerMLCEngine(modelId, { initProgressCallback });
```

The worker integrations implement the same interface as the main thread `MLCEngine`, allowing for consistent API usage regardless of the execution environment.

Sources: README.md:254-298, README.md:50-52

---

