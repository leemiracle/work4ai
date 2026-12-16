<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/chrome-extension-webgpu-service-worker/package.json](examples/chrome-extension-webgpu-service-worker/package.json)
- [examples/chrome-extension/package.json](examples/chrome-extension/package.json)
- [examples/get-started/package.json](examples/get-started/package.json)
- [examples/logit-processor/package.json](examples/logit-processor/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [site/_config.yml](site/_config.yml)
- [site/index.md](site/index.md)
- [utils/vram_requirements/package.json](utils/vram_requirements/package.json)

</details>



WebLLM is a high-performance in-browser language model inference engine that enables running LLMs directly in web browsers with WebGPU hardware acceleration. It allows developers to deploy and run language models client-side without requiring server support, enhancing privacy, reducing costs, and enabling personalized AI experiences.

This page provides a general overview of WebLLM, its architecture, and key components. For detailed information about specific components, refer to their respective wiki pages.

- For detailed architecture information, see [Architecture](#1.1)
- For getting started quickly, see [Getting Started](#1.2)
- For core components documentation, see [Core Components](#2)
- For worker integrations, see [Worker Integrations](#3)

Sources: [README.md:17-25](), [package.json:1-7]()

## What is WebLLM?

WebLLM is an open-source project that brings language model inference directly to web browsers. It leverages WebGPU for hardware acceleration and provides a fully compatible OpenAI-style API for interacting with language models. The project allows running various open-source models such as Llama 3, Phi 3, Gemma, Mistral, and Qwen directly in the browser, completely client-side.

As an npm package (`@mlc-ai/web-llm`), WebLLM provides a modular interface for integrating LLMs into web applications with minimal effort while maximizing performance.

```mermaid
graph TD
    subgraph "WebLLM Capabilities"
        A["Client-side LLM Inference"] --> B["WebGPU Acceleration"]
        A --> C["OpenAI API Compatibility"]
        A --> D["Privacy Preservation"]
        A --> E["Multiple Model Support"]
        A --> F["Worker Integration"]
    end

    subgraph "Use Cases"
        UA["Web Applications"] 
        UB["Chrome Extensions"]
        UC["Personal AI Assistants"]
        UD["Offline AI Tools"]
    end

    A --> UA
    A --> UB
    A --> UC
    A --> UD
```

Sources: [README.md:10-16](), [README.md:17-26](), [README.md:34-53](), [site/index.md:9-18]()

## Core System Architecture

WebLLM follows a modular architecture centered around the `MLCEngine`, which serves as the primary interface for applications. The system consists of several key components that handle different aspects of model loading, inference, and interaction.

```mermaid
graph TD
    subgraph "Application Layer"
        Client["Client Application"]
        API["OpenAI-Compatible API"]
    end

    subgraph "Core Engine"
        MLCEngine["MLCEngine\n(src/engine.ts)"]
        Config["Configuration System\n(src/config.ts)"]
        Chat["Chat System\n(src/llm_chat.ts)"]
        Worker["Worker Integration\n(src/web_worker.ts, src/service_worker.ts)"]
        Embed["Embedding Pipeline\n(src/embedding.ts)"]
    end

    subgraph "Runtime Layer"
        WebGPU["WebGPU API"]
        Tokenizer["Tokenizers"]
        TVMJS["TVM.js Runtime"]
        Cache["Browser Cache / IndexedDB"]
    end

    Client --> API
    API --> MLCEngine
    
    MLCEngine --> Config
    MLCEngine --> Chat
    MLCEngine --> Worker
    MLCEngine --> Embed
    
    Chat --> WebGPU
    Chat --> Tokenizer
    MLCEngine --> TVMJS
    MLCEngine --> Cache
    TVMJS --> WebGPU
```

The system architecture can be divided into three main layers:

1. **Application Layer**: Client applications that use WebLLM, interacting through an OpenAI-compatible API
2. **Core Engine**: The main components of WebLLM including the MLCEngine, chat system, and worker integrations
3. **Runtime Layer**: Lower-level components that handle WebGPU acceleration, tokenization, and caching

Sources: [README.md:35-53](), [src/engine.ts](), [src/config.ts](), [src/llm_chat.ts](), [src/web_worker.ts](), [src/service_worker.ts](), [src/embedding.ts]()

## Key Components

### MLCEngine

The `MLCEngine` is the central component of WebLLM. It provides an interface for:
- Loading and managing models
- Handling chat completions
- Managing model lifecycle
- Coordinating between the different components

Applications primarily interact with WebLLM through the `MLCEngine` interface, which provides methods for creating chat completions, embedding text, and managing models.

### Chat Completion Pipeline

The chat completion pipeline handles the process of generating responses to user inputs. It follows a sequence that involves:

1. **Preprocessing**: Converting input messages into model-ready format
2. **Inference**: Running the actual model computation
3. **Generation**: Sampling output tokens based on model logits
4. **Postprocessing**: Formatting the response for the application

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "OpenAI API Layer"
    participant Engine as "MLCEngine"
    participant Chat as "LLMChatPipeline"
    participant GPU as "WebGPU Runtime"

    App->>API: chat.completions.create(request)
    API->>Engine: chatCompletion(request)
    Engine->>Chat: create pipeline
    
    alt stream = true
        Engine->>Chat: asyncGenerate()
        loop Until generation complete
            Chat->>GPU: compute logits
            Chat->>Chat: sample token
            Chat-->>App: yield chunk
        end
    else stream = false
        Engine->>Chat: _generate()
        loop Until complete
            Chat->>GPU: compute logits
            Chat->>Chat: sample token
        end
        Chat-->>App: return full response
    end
```

Sources: [README.md:153-201](), [src/llm_chat.ts]()

### Worker Integrations

WebLLM supports different execution environments to optimize performance and user experience:

1. **Main Thread**: Direct execution in the main browser thread
2. **Web Worker**: Running in a separate thread to prevent UI blocking
3. **Service Worker**: Persistent background execution for chrome extensions and offline functionality

```mermaid
graph LR
    subgraph "Execution Environments"
        Main["Main Thread MLCEngine"]
        Worker["Web Worker MLCEngine"]
        Service["Service Worker MLCEngine"]
    end

    subgraph "Usage Scenarios"
        Simple["Simple Websites"]
        Complex["Complex Web Apps"]
        Extension["Chrome Extensions"]
    end

    App["Application"] --> Main
    App --> Worker
    App --> Service
    
    Main --> WebGPU["WebGPU (Main Thread)"]
    Worker --> WebGPUBg["WebGPU (Background Thread)"]
    Service --> WebGPUP["WebGPU (Persistent)"]
    
    Simple --> Main
    Complex --> Worker
    Extension --> Service
```

Sources: [README.md:203-301](), [src/web_worker.ts](), [src/service_worker.ts]()

## Model Loading and Caching

WebLLM efficiently manages model loading and caching to optimize performance:

```mermaid
graph TD
    App["Application"] -->|"CreateMLCEngine()"| Engine["MLCEngine"]
    Engine -->|"reload(model)"| Load["Model Loading"]
    
    Load --> FetchModel["Fetch Model Files"]
    Load --> FetchLib["Fetch WASM Library"]
    
    FetchModel --> Cache["Browser Cache"]
    FetchLib --> Cache
    
    Cache --> InitTokenizer["Initialize Tokenizer"]
    Cache --> InitRuntime["Initialize TVM Runtime"]
    
    InitRuntime --> WebGPU["Initialize WebGPU"]
    
    WebGPU --> Ready["Engine Ready"]
```

When loading a model, WebLLM:
1. Fetches model files and WASM libraries from specified URLs
2. Stores these in browser cache (Cache API or IndexedDB)
3. Initializes the tokenizer and TVM runtime
4. Prepares the WebGPU environment for inference

Sources: [README.md:118-151](), [src/engine.ts]()

## API Compatibility

One of WebLLM's key features is its compatibility with the OpenAI API standard. This allows developers familiar with OpenAI's interfaces to easily integrate WebLLM into their applications.

| Feature | Support | Description |
|---------|---------|-------------|
| Chat Completions | ✓ | Generate responses to conversations |
| Streaming | ✓ | Stream responses token by token |
| JSON Mode | ✓ | Generate valid JSON output |
| Function Calling | Partial | Tool usage and function calling capabilities |
| Embeddings | ✓ | Generate vector embeddings from text |
| Temperature Control | ✓ | Control randomness in generation |
| Context Window | Model-dependent | Depends on the specific model loaded |

Sources: [README.md:306-313](), [src/engine.ts]()

## Getting Started Overview

Integrating WebLLM into an application involves a few basic steps:

1. **Installation**: Add the package via npm, yarn, or direct import
2. **Create an Engine**: Initialize the `MLCEngine` with a model
3. **Generate Completions**: Use the OpenAI-compatible API to create chat completions

Basic usage example:

```typescript
// Import the library
import { CreateMLCEngine } from "@mlc-ai/web-llm";

// Initialize the engine with a model
const engine = await CreateMLCEngine(
  "Llama-3.1-8B-Instruct-q4f32_1-MLC",
  { initProgressCallback: (progress) => console.log(progress) }
);

// Generate a chat completion
const messages = [
  { role: "system", content: "You are a helpful assistant." },
  { role: "user", content: "Hello!" }
];

const response = await engine.chat.completions.create({
  messages,
  temperature: 0.7
});

console.log(response.choices[0].message.content);
```

For more detailed information on getting started, see [Getting Started](#1.2).

Sources: [README.md:79-117](), [README.md:153-173](), [examples/get-started/package.json:1-20]()

## Supported Models

WebLLM supports a variety of open-source language models, including:

- **Llama Family**: Llama 3, Llama 2, Hermes-2-Pro-Llama-3
- **Phi**: Phi 3, Phi 2, Phi 1.5
- **Gemma**: Gemma-2B
- **Mistral**: Mistral-7B, Hermes-Mistral, NeuralHermes
- **Qwen (通义千问)**: Qwen2 0.5B, 1.5B, 7B

Custom models can also be integrated by compiling them to the MLC format. For information on adding custom models, see [Advanced Features](#5).

Sources: [README.md:54-67](), [src/config.ts]()

## Example Applications

WebLLM includes numerous example applications that demonstrate different use cases and integration patterns:

- **Simple Chat**: Basic chat interface
- **Web Worker Integration**: Running in background threads
- **Service Worker**: Persistent background execution
- **Chrome Extensions**: Browser extension integration
- **Function Calling**: Tool usage demonstrations
- **JSON Mode**: Structured output generation

For more information on example applications, see [Example Applications](#6).

Sources: [README.md:68-78](), [examples/get-started/package.json](), [examples/chrome-extension/package.json](), [examples/chrome-extension-webgpu-service-worker/package.json]()

---

