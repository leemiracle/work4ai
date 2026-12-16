<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm · page 6 Example Applications · fetched 2026-11-18 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/cache-usage/package.json](examples/cache-usage/package.json)
- [examples/embeddings/README.md](examples/embeddings/README.md)
- [examples/embeddings/src/embeddings.html](examples/embeddings/src/embeddings.html)
- [examples/embeddings/src/embeddings.ts](examples/embeddings/src/embeddings.ts)
- [examples/get-started-web-worker/package.json](examples/get-started-web-worker/package.json)
- [examples/json-mode/package.json](examples/json-mode/package.json)
- [examples/multi-round-chat/package.json](examples/multi-round-chat/package.json)
- [examples/next-simple-chat/package.json](examples/next-simple-chat/package.json)
- [examples/seed-to-reproduce/package.json](examples/seed-to-reproduce/package.json)
- [examples/streaming/package.json](examples/streaming/package.json)

</details>



## Purpose and Scope

This document provides an overview of the example applications included in the WebLLM repository. These examples demonstrate practical implementations of WebLLM for various use cases, from simple chat interfaces to advanced capabilities like embeddings and browser extensions. They serve as reference implementations that developers can use to build their own applications.

For details on the core components used in these examples, see [Core Components](#2). For information about worker integrations demonstrated in some examples, see [Worker Integrations](#3).

## Example Categories Overview

WebLLM provides a diverse set of example applications organized into several categories:

```mermaid
flowchart TD
    subgraph "WebLLM Examples"
        A["Basic Examples"] --> A1["Get Started"]
        A --> A2["Simple Chat"]
        
        B["Framework Integrations"] --> B1["Next.js Applications"]
        
        C["Advanced API Features"] --> C1["Streaming"]
        C --> C2["JSON Mode & Schema"]
        C --> C3["Function Calling"]
        C --> C4["Multi-round Chat"]
        C --> C5["Vision Models"]
        
        D["Browser Extensions"] --> D1["Chrome Extensions"]
        D --> D2["Service Worker Extensions"]
        
        E["Special Use Cases"] --> E1["Embeddings & RAG"]
        E --> E2["Cache Management"]
        E --> E3["Multi-model Loading"]
        E --> E4["Logit Processing"]
    end
```

Sources: [examples/README.md:1-52]()

## Example Application Structure

Most example applications in the repository follow a similar structure, where the application code uses the WebLLM library to create an MLCEngine instance, load models, and interact with them through the provided APIs:

```mermaid
flowchart LR
    subgraph "Example Application"
        UI["User Interface"] --> Handler["Event Handlers"]
        Handler --> WebLLMAPI["WebLLM API Calls"]
    end
    
    WebLLMAPI --> Engine["MLCEngine"]
    
    subgraph "WebLLM Core"
        Engine --> ModelLoader["Model Loading"]
        Engine --> ChatPipeline["Chat Pipeline"]
        Engine --> EmbeddingPipeline["Embedding Pipeline"]
    end
    
    ModelLoader --> WebGPU["WebGPU Execution"]
    ChatPipeline --> WebGPU
    EmbeddingPipeline --> WebGPU
```

Sources: [examples/README.md:1-52]()

## Basic Examples

### Get Started Examples

WebLLM provides several minimal "get started" examples to demonstrate basic usage:

- **get-started**: A minimal example showing chat completion functionality
- **get-started-web-worker**: Similar to get-started, but running the model in a web worker

These examples demonstrate how to initialize the MLCEngine, load a model, and perform basic chat completion operations.

```mermaid
sequenceDiagram
    participant App as "Get Started App"
    participant Engine as "MLCEngine"
    participant Model as "LLM Model"
    
    App->>Engine: "CreateMLCEngine(modelId)"
    Engine->>Model: "Load model"
    Model-->>Engine: "Model loaded"
    Engine-->>App: "Engine ready"
    
    App->>Engine: "chat.completions.create(...)"
    Engine->>Model: "Process request"
    Model-->>Engine: "Generated response"
    Engine-->>App: "Chat completion result"
```

Sources: [examples/README.md:12-14](), [examples/README.md:23]()

### Simple Chat Applications

WebLLM includes complete chat application examples implemented in different programming languages:

- **simple-chat-js**: A complete chat bot application in vanilla JavaScript
- **simple-chat-ts**: A complete chat bot application in TypeScript
- **simple-chat-upload**: Demonstrates how to upload local models instead of downloading from URLs

These examples showcase a typical chat interface with model selection, conversation history, and streaming responses.

Sources: [examples/README.md:17-22](), [examples/README.md:52-53]()

## Framework Integrations

### Next.js Integration

The `next-simple-chat` example demonstrates how to integrate WebLLM into a Next.js application. This example is particularly useful for developers who want to build production-ready web applications with WebLLM.

```mermaid
flowchart TD
    subgraph "Next.js Application"
        Page["Next.js Page"] --> ReactComponent["React Components"]
        ReactComponent --> Hooks["React Hooks"]
        Hooks --> WebLLMAPI["WebLLM API"]
    end
    
    WebLLMAPI --> MLCEngine["MLCEngine"]
    
    subgraph "WebLLM Core"
        MLCEngine --> ChatCompletion["Chat Completion"]
        MLCEngine --> ModelManagement["Model Management"]
    end
```

Sources: [examples/next-simple-chat/package.json:1-27](), [examples/README.md:24]()

## Advanced API Capabilities

WebLLM provides examples demonstrating various advanced API capabilities that mirror the OpenAI API:

### Streaming Example

The `streaming` example demonstrates how to receive model outputs in real-time using asynchronous generators, enhancing the user experience for chat applications.

Sources: [examples/streaming/package.json:1-21](), [examples/README.md:34-35]()

### JSON Mode and Schema

The `json-mode` and `json-schema` examples show how to:
- Ensure model outputs are in JSON format
- Validate outputs against specific JSON schemas
- Use structured data from LLM responses in applications

Sources: [examples/json-mode/package.json:1-21](), [examples/README.md:36-37]()

### Multi-round Chat

The `multi-round-chat` example demonstrates optimized multi-turn conversations that reuse KV cache for better performance.

Sources: [examples/multi-round-chat/package.json:1-21](), [examples/README.md:25-26]()

### Other Advanced Features

Additional examples showcase:
- **seed-to-reproduce**: Using seed values for reproducible outputs
- **function-calling**: Implementing function calling capabilities
- **vision-model**: Processing requests with image inputs using Vision Language Models

Sources: [examples/seed-to-reproduce/package.json:1-21](), [examples/README.md:38-40]()

## Browser Extension Examples

WebLLM can be integrated into browser extensions, enabling AI capabilities directly within the browser context:

- **chrome-extension**: A basic Chrome extension without a persistent background
- **chrome-extension-webgpu-service-worker**: A Chrome extension using service workers for a persistent background

```mermaid
flowchart LR
    subgraph "Chrome Extension"
        Popup["Extension Popup"] --> Background["Background Script"]
        ContentScript["Content Script"] --> Background
    end
    
    Background --> ServiceWorker["Service Worker"]
    ServiceWorker --> WebLLMEngine["WebLLM Engine"]
    
    WebLLMEngine --> WebGPU["WebGPU"]
```

Sources: [examples/README.md:43-45]()

## Special Use Cases

### Embeddings and RAG

The `embeddings` example demonstrates:
- Using WebLLM's embedding capabilities
- Integration with Langchain.js
- Implementing Retrieval-Augmented Generation (RAG) with WebLLM

```mermaid
flowchart TD
    subgraph "RAG Application"
        Query["User Query"] --> QueryEmbedding["Query Embedding"]
        QueryEmbedding --> Retriever["Document Retriever"]
        DocumentDB["Document Database"] --> Retriever
        Retriever --> PromptCreator["Prompt Creator"]
        PromptCreator --> LLM["LLM Generation"]
        LLM --> Response["Final Response"]
    end
    
    subgraph "WebLLM Components"
        QueryEmbedding --> WebLLMEmbeddings["WebLLMEmbeddings Class"]
        WebLLMEmbeddings --> EmbeddingsAPI["engine.embeddings.create()"]
        LLM --> ChatAPI["engine.chat.completions.create()"]
    end
```

The example shows how to create a custom `WebLLMEmbeddings` class that implements Langchain's `EmbeddingsInterface`, allowing WebLLM to be used for both embeddings and LLM generation in a RAG pipeline.

Sources: [examples/embeddings/src/embeddings.ts:1-212](), [examples/README.md:27-28]()

### Cache Management

The `cache-usage` example demonstrates WebLLM's caching capabilities:
- Support for both Cache API and IndexedDB cache
- Cache configuration options
- Utilities for checking, deleting, and managing cached models

```mermaid
flowchart TD
    subgraph "Cache Management Example"
        App["Application"] --> CacheConfig["Cache Configuration"]
        CacheConfig --> CacheCheck["Check Cache Status"]
        CacheCheck --> CacheOperations["Cache Operations"]
    end
    
    CacheOperations --> CacheAPI["Browser Cache API"]
    CacheOperations --> IndexedDB["IndexedDB Cache"]
    
    CacheOperations --> ModelWeights["Model Weights Cache"]
    CacheOperations --> WasmLibrary["WASM Library Cache"]
```

Sources: [examples/cache-usage/package.json:1-21](), [examples/README.md:49-52]()

### Other Special Examples

Additional specialized examples include:
- **multi-models**: Loading multiple models concurrently in a single engine
- **logit-processor**: Implementing custom token generation rules using logit processing

Sources: [examples/README.md:28-29](), [examples/README.md:48-49]()

## Example Usage Patterns

The example applications demonstrate several common usage patterns for WebLLM:

```mermaid
flowchart TD
    subgraph "Common Usage Patterns"
        BasicUsage["Basic Usage"] --> LoadingModels["Loading Models"]
        LoadingModels --> ProcessingRequests["Processing Requests"]
        ProcessingRequests --> HandlingResponses["Handling Responses"]
        
        AdvancedUsage["Advanced Usage"] --> WorkerIntegration["Worker Integration"]
        AdvancedUsage --> MultimodalProcessing["Multimodal Processing"]
        AdvancedUsage --> StructuredOutput["Structured Output"]
    end
    
    subgraph "API Patterns"
        OpenAIStyle["OpenAI-Compatible API"] --> ChatCompletions["chat.completions.create()"]
        OpenAIStyle --> TextCompletions["completions.create()"]
        OpenAIStyle --> EmbeddingsAPI["embeddings.create()"]
    end
```

Sources: [examples/README.md:1-52]()

## Conclusion

The example applications in the WebLLM repository provide developers with practical reference implementations for a wide range of use cases. From basic chat interfaces to advanced capabilities like embeddings and browser extensions, these examples demonstrate how to leverage WebLLM's features in real-world applications. Developers can use these examples as starting points for their own projects, adapting and extending them as needed.

For more information on specific components used in these examples, refer to the documentation on [Core Components](#2) and [API Reference](#4).

---

