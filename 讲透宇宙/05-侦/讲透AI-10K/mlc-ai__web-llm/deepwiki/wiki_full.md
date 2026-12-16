# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [site/_config.yml](site/_config.yml)
- [site/index.md](site/index.md)
- [src/config.ts](src/config.ts)
- [src/conversation.ts](src/conversation.ts)
- [src/engine.ts](src/engine.ts)
- [src/error.ts](src/error.ts)
- [src/llm_chat.ts](src/llm_chat.ts)
- [src/openai_api_protocols/chat_completion.ts](src/openai_api_protocols/chat_completion.ts)
- [src/openai_api_protocols/completion.ts](src/openai_api_protocols/completion.ts)
- [tests/openai_chat_completion.test.ts](tests/openai_chat_completion.test.ts)

</details>



This page describes the high-level architecture of WebLLM, a system that enables running large language models directly in web browsers using WebGPU for hardware acceleration. We'll cover the core components, their relationships, and different integration options. For specific implementation details of individual components, please refer to their respective pages in this wiki.

## Overview

WebLLM is designed as a browser-native LLM inference engine with OpenAI API compatibility. Its architecture is built around several key components that work together to provide high-performance, in-browser AI capabilities without requiring server-side processing.

```mermaid
graph TD
    subgraph "Client Application"
        Client["Web Application"]
    end
    
    subgraph "WebLLM Core Architecture"
        Client --> API["OpenAI-Compatible API Interface"]
        API --> Engine["MLCEngine"]
        
        Engine --> ChatPipeline["LLMChatPipeline"]
        Engine --> EmbedPipeline["EmbeddingPipeline"]
        Engine --> Workers["Worker Integration"]
        
        ChatPipeline --> Conversation["Conversation Manager"]
        ChatPipeline --> TokenProc["Token Processing"]
        
        Engine --> ModelMgmt["Model Management"]
        ModelMgmt --> ModelCache["Model Cache"]
        
        Engine --- Runtime["TVM.js Runtime"]
        Runtime --> WebGPU["WebGPU"]
    end
    
    subgraph "External Resources"
        ModelCache -.-> HFModels["HuggingFace Models"]
    end
```

The system follows a modular design that separates concerns between model execution, conversation management, and API interfaces. This enables flexibility in how and where models are executed.

Sources: [src/engine.ts:88-104](), [README.md:17-35]()

## Core Components

### MLCEngine

At the heart of WebLLM is the `MLCEngine` class, which serves as the primary interface for interacting with the system. It manages model loading, inference, and provides an OpenAI-compatible API interface.

```mermaid
classDiagram
    class MLCEngine {
        +chat: API.Chat
        +completions: API.Completions
        +embeddings: API.Embeddings
        -loadedModelIdToPipeline: Map
        -loadedModelIdToChatConfig: Map
        -loadedModelIdToModelType: Map
        -loadedModelIdToLock: Map
        +reload(modelId)
        +chatCompletion(request)
        +completion(request)
        +embedding(request)
        -_generate()
        +asyncGenerate()
    }
    
    MLCEngine --> LLMChatPipeline
    MLCEngine --> EmbeddingPipeline
    MLCEngine --> Conversation
    
    class LLMChatPipeline {
        -config: ChatConfig
        -tokenizer: Tokenizer
        -tvm: Instance
        -prefill()
        -decoding()
        +prefillStep()
        +decodeStep()
        +getMessage()
    }
    
    class Conversation {
        -messages: Array
        -config: ConvTemplateConfig
        +appendMessage()
        +getPromptArray()
        +finishReply()
    }
```

The `MLCEngine` is responsible for:
- Loading and managing models
- Processing API requests (chat completions, text completions, embeddings)
- Coordinating between different pipelines (chat, embedding)
- Managing locks to prevent concurrent access to models

Sources: [src/engine.ts:104-147](), [src/engine.ts:433-457]()

### Chat System

The chat system consists of several interrelated components:

1. **LLMChatPipeline**: Handles the core inference for chat models, including token generation logic
2. **Conversation**: Manages conversation history and formats prompts according to model requirements
3. **ChatConfig**: Contains configuration for the chat model, including tokenizer settings and sampling parameters

```mermaid
graph TD
    subgraph "Chat System"
        Pipeline["LLMChatPipeline"] --> Config["ChatConfig"]
        Pipeline --> Tokenizer["Tokenizer"]
        Pipeline --> TVMVM["TVM VirtualMachine"]
        Pipeline --> Conv["Conversation"]
        
        Conv --> Template["ConvTemplateConfig"]
        
        Pipeline --> Cache["KV Cache"]
        
        Pipeline --> TokenGen["Token Generation"]
        TokenGen --> Sampling["Sampling Logic"]
        TokenGen --> LogitProc["Logit Processing"]
        
        Config --> Params["Generation Parameters"]
        Config --> Window["Context Window Settings"]
    end
```

The `LLMChatPipeline` is the workhorse of the chat system, implementing the core autoregressive text generation algorithm. It handles:
- Prompt prefilling
- Token-by-token decoding
- KV-cache management
- Integration with the TVM runtime for WebGPU computation

Sources: [src/llm_chat.ts:40-291](), [src/llm_chat.ts:489-652](), [src/config.ts:73-94]()

### Conversation Manager

The `Conversation` class manages conversation state and formats prompts according to the model's requirements. It handles:
- Message history storage
- System prompt management
- Message formatting according to the model's conversation template
- Support for different roles (user, assistant, system, tool)

```mermaid
classDiagram
    class Conversation {
        +messages: Array
        +isTextCompletion: boolean
        +prompt: string
        +function_string: string
        +use_function_calling: boolean
        +override_system_message: string
        +getPromptArray()
        +getStopStr()
        +getStopTokens()
        +appendMessage()
        +appendReplyHeader()
        +finishReply()
        +reset()
    }
    
    Conversation --> ConvTemplateConfig
    
    class ConvTemplateConfig {
        +system_template: string
        +system_message: string
        +roles: Record~Role, string~
        +role_templates: Record~Role, string~
        +seps: Array~string~
        +stop_str: Array~string~
        +stop_token_ids: Array~number~
    }
```

The `Conversation` class bridges the gap between the high-level OpenAI-style message format and the specific prompt format required by various open-source models.

Sources: [src/conversation.ts:32-318](), [src/config.ts:16-28]()

### OpenAI API Compatibility

WebLLM implements interfaces compatible with OpenAI's API, making it easy to integrate with existing applications that use OpenAI's SDK.

```mermaid
graph LR
    subgraph "API Layer"
        Chat["chat.completions"]
        Comp["completions"]
        Embed["embeddings"]
    end
    
    subgraph "Interface Components"
        Chat --> MLCEngine
        Comp --> MLCEngine
        Embed --> MLCEngine
    end
    
    subgraph "Request Types"
        Chat --> ChatReq["ChatCompletionRequest"]
        Comp --> CompReq["CompletionCreateParams"]
        Embed --> EmbedReq["EmbeddingCreateParams"]
    end
    
    subgraph "Response Types"
        Chat --> ChatResp["ChatCompletion / ChatCompletionChunk"]
        Comp --> CompResp["Completion"]
        Embed --> EmbedResp["CreateEmbeddingResponse"]
    end
```

This compatibility layer enables developers to switch between OpenAI's hosted services and local WebLLM inference with minimal code changes.

Sources: [src/openai_api_protocols/chat_completion.ts:48-77](), [src/openai_api_protocols/completion.ts:32-51]()

## Execution Flow

### Chat Completion Flow

The following diagram illustrates the sequence of operations when a chat completion request is processed:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as OpenAI API Layer
    participant Engine as MLCEngine
    participant Pipeline as LLMChatPipeline
    participant Conv as Conversation
    participant TVM as TVM.js Runtime
    participant GPU as WebGPU
    
    App->>API: chat.completions.create(request)
    API->>Engine: chatCompletion(request)
    Engine->>Engine: getModelIdToUse(request)
    Engine->>Engine: getLLMStates(modelId)
    
    Engine->>Conv: getConversationFromChatCompletionRequest()
    
    alt stream=true
        Engine->>Engine: asyncGenerate()
        loop Until generation complete
            Engine->>Pipeline: prefillStep()
            Pipeline->>Conv: getPromptArray()
            Pipeline->>TVM: embedAndForward()
            TVM->>GPU: Compute
            Pipeline->>Pipeline: sampleTokenFromLogits()
            Pipeline->>Pipeline: processNextToken()
            Engine-->>App: yield chunk
            
            loop Until stopped
                Engine->>Pipeline: decodeStep()
                Pipeline->>TVM: embedAndForward()
                TVM->>GPU: Compute
                Pipeline->>Pipeline: sampleTokenFromLogits()
                Pipeline->>Pipeline: processNextToken()
                Engine-->>App: yield chunk
            end
        end
    else stream=false
        Engine->>Engine: _generate()
        Engine->>Pipeline: prefillStep()
        Pipeline->>Conv: getPromptArray()
        Pipeline->>TVM: embedAndForward()
        TVM->>GPU: Compute
        Pipeline->>Pipeline: sampleTokenFromLogits()
        Pipeline->>Pipeline: processNextToken()
        
        loop Until stopped
            Engine->>Pipeline: decodeStep()
            Pipeline->>TVM: embedAndForward()
            TVM->>GPU: Compute
            Pipeline->>Pipeline: sampleTokenFromLogits()
            Pipeline->>Pipeline: processNextToken()
        end
        
        Engine->>App: return complete response
    end
```

The chat completion flow demonstrates the interaction between different components during inference. The process involves:

1. Initial prefilling of the prompt
2. Token-by-token autoregressive generation
3. Conditional streaming of results back to the application

Sources: [src/engine.ts:433-645](), [src/llm_chat.ts:489-652](), [src/llm_chat.ts:653-688]()

### Model Loading and Management

Model loading involves fetching model artifacts, initializing the TVM runtime, and setting up the inference pipeline:

```mermaid
graph TD
    subgraph "Model Loading Process"
        Start["engine.reload(modelId)"] --> Find["Find model record in appConfig"]
        Find --> FetchConfig["Fetch mlc-chat-config.json"]
        FetchConfig --> FetchWasm["Fetch model WASM library"]
        FetchWasm --> InitTVM["Initialize TVM runtime"]
        InitTVM --> FetchTokenizer["Fetch and initialize tokenizer"]
        FetchTokenizer --> FetchModel["Fetch model weights"]
        FetchModel --> InitPipeline["Initialize LLMChatPipeline"]
        InitPipeline --> LoadWebGPU["Load WebGPU pipelines"]
        LoadWebGPU --> Ready["Model ready for inference"]
    end
    
    subgraph "Cache Management"
        FetchConfig -.-> ConfigCache["Config Cache"]
        FetchWasm -.-> WasmCache["WASM Cache"]
        FetchTokenizer -.-> TokenizerCache["Tokenizer Cache"]
        FetchModel -.-> ModelCache["Model Cache"]
        
        ConfigCache --> CacheAPI["Cache API / IndexedDB"]
        WasmCache --> CacheAPI
        TokenizerCache --> CacheAPI
        ModelCache --> CacheAPI
    end
```

Model loading is a critical part of WebLLM's architecture, involving:
1. Finding the appropriate model record in the configuration
2. Fetching and initializing model artifacts
3. Setting up caching for efficient reloading
4. Initializing the inference pipeline

Sources: [src/engine.ts:193-407]()

## Integration Options

WebLLM provides three main integration options to suit different application needs:

### Main Thread Integration

The simplest integration option that runs everything on the main browser thread.

```mermaid
graph TD
    subgraph "Main Thread Integration"
        App["Web Application"] --> Engine["MLCEngine"]
        Engine --> Pipeline["LLMChatPipeline"]
        Pipeline --> TVM["TVM.js Runtime"]
        TVM --> WebGPU["WebGPU"]
    end
```

This approach is simplest to implement but may cause UI freezing during computation.

Sources: [README.md:118-137]()

### Web Worker Integration

Offloads computation to a background thread to keep the UI responsive.

```mermaid
graph TD
    subgraph "Main Thread"
        App["Web Application"] --> WorkerEngine["WebWorkerMLCEngine"]
        WorkerEngine -- "Message Passing" --> Worker
    end
    
    subgraph "Worker Thread"
        Worker["Web Worker"] --> Handler["WebWorkerMLCEngineHandler"]
        Handler --> ActualEngine["MLCEngine"]
        ActualEngine --> Pipeline["LLMChatPipeline"]
        Pipeline --> TVM["TVM.js Runtime"]
        TVM --> WebGPU["WebGPU"]
    end
```

This integration provides better user experience for complex applications by moving computation off the main thread.

Sources: [README.md:214-255]()

### Service Worker Integration

Enables persistent model loading across page reloads.

```mermaid
graph TD
    subgraph "Main Thread"
        App["Web Application"] --> SWEngine["ServiceWorkerMLCEngine"]
        SWEngine -- "Message Passing" --> SW
    end
    
    subgraph "Service Worker Thread"
        SW["Service Worker"] --> Handler["ServiceWorkerMLCEngineHandler"]
        Handler --> ActualEngine["MLCEngine"]
        ActualEngine --> Pipeline["LLMChatPipeline"]
        Pipeline --> TVM["TVM.js Runtime"]
        TVM --> WebGPU["WebGPU"]
    end
    
    subgraph "Browser Storage"
        ActualEngine -.-> ModelCache["Model Cache"]
    end
```

The service worker integration allows models to persist across page reloads and enables offline operation in some scenarios.

Sources: [README.md:257-302]()

## Data and Process Flow

To better understand how WebLLM works internally, let's examine the data and process flow through the system:

```mermaid
graph TD
    subgraph "External Input/Output"
        Request["API Request"] --> APILayer
        APILayer --> Response["API Response"]
    end
    
    subgraph "API Layer"
        APILayer["OpenAI API Interface"] --> Dispatch["Request Dispatch"]
        Dispatch --> Chat["Chat Completion"]
        Dispatch --> Completion["Text Completion"]
        Dispatch --> Embedding["Embedding"]
    end
    
    subgraph "MLCEngine"
        Chat --> GatherState["Gather LLM State"]
        Completion --> GatherState
        Embedding --> GatherEmbedState["Gather Embedding State"]
        
        GatherState --> GetModelLock["Get Model Lock"]
        GatherEmbedState --> GetModelLock
        
        GetModelLock --> ProcessRequest["Process Request"]
    end
    
    subgraph "LLMChatPipeline"
        ProcessRequest --> ConvertConv["Convert to Conversation"]
        ConvertConv --> Prefill["prefillStep()"]
        Prefill --> Decode["decodeStep()"]
        Decode --> CheckStop["Check Stop Condition"]
        CheckStop -- "Not Stopped" --> Decode
        CheckStop -- "Stopped" --> FinishGen["Finish Generation"]
    end
    
    subgraph "TVM Execution"
        Prefill --> TVMPrefill["TVM Prefill"]
        Decode --> TVMDecode["TVM Decode"]
        TVMPrefill --> WebGPUExec["WebGPU Execution"]
        TVMDecode --> WebGPUExec
    end
    
    FinishGen --> ResponseFormat["Format Response"]
    ResponseFormat --> Response
```

This diagram illustrates how a request flows through the WebLLM system, from the API layer through to WebGPU execution and back.

Sources: [src/engine.ts:433-645](), [src/llm_chat.ts:489-652](), [src/llm_chat.ts:653-688]()

## Code Structure to Component Mapping

To help navigate the codebase, here's a mapping between key components and their implementation files:

| Component | Primary Implementation File | Description |
|-----------|---------------------------|-------------|
| MLCEngine | [src/engine.ts]() | Main interface for the WebLLM system |
| LLMChatPipeline | [src/llm_chat.ts]() | Chat generation pipeline |
| Conversation | [src/conversation.ts]() | Conversation management |
| ChatConfig | [src/config.ts]() | Configuration for chat models |
| OpenAI API Layer | [src/openai_api_protocols/]() | OpenAI API compatibility |
| EmbeddingPipeline | [src/embedding.ts]() | Text embedding pipeline |
| WebWorker Integration | [src/web_worker.ts]() | Web worker implementation |
| ServiceWorker Integration | [src/service_worker.ts]() | Service worker implementation |

Understanding this mapping helps developers navigate the codebase and locate relevant implementations for specific components.

Sources: [README.md](), [src/config.ts](), [src/engine.ts](), [src/llm_chat.ts](), [src/conversation.ts]()

## Configuration System

WebLLM uses a hierarchical configuration system that determines model behavior:

```mermaid
graph TD
    subgraph "Configuration System"
        AppConfig["AppConfig"] --> ModelRecords["Model Records"]
        ModelRecords --> ModelConfig["Model-specific Config"]
        
        ModelConfig --> ChatConfig["ChatConfig"]
        ChatConfig --> ConvTemplate["Conversation Template"]
        ChatConfig --> GenerationParams["Generation Parameters"]
        
        GenerationConfig["GenerationConfig"] -- "Overrides" --> GenerationParams
        
        ChatOptions["ChatOptions"] -- "Overrides" --> ChatConfig
    end
    
    subgraph "Configuration Sources"
        HFConfig["HuggingFace mlc-chat-config.json"] --> ChatConfig
        ModelOverrides["ModelRecord.overrides"] -- "Overrides" --> ChatConfig
        UserOptions["User-provided options"] -- "Overrides" --> GenerationConfig
    end
```

This configuration system allows for flexibility in model behavior while maintaining sensible defaults. The configuration cascade flows from base model configuration to request-specific overrides.

Sources: [src/config.ts:12-229](), [src/config.ts:289-987]()

## Conclusion

WebLLM's architecture is designed to enable high-performance LLM inference directly in web browsers. Its modular design, with clear separation between the API layer, engine, and execution pipelines, provides flexibility in how and where models are executed.

The system's OpenAI API compatibility makes it easy to integrate with existing applications, while its worker integration options enable different performance and persistence characteristics to suit varied application needs.

For more details on specific components:
- See the [MLCEngine](#2.1) page for detailed information about the main engine interface
- See the [Chat System](#2.2) page for details on the chat pipeline and conversation management
- See the [Worker Integrations](#3) page for more information about the different worker options

Sources: [README.md:17-35]()

---

# Page: Getting Started

# Getting Started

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



This page provides a step-by-step guide to get started with WebLLM, a high-performance in-browser LLM inference engine. You'll learn how to install WebLLM, create an MLCEngine, load models, and generate chat completions using the OpenAI-compatible API. For more advanced topics, see [Core Components](#2) and [Worker Integrations](#3).

## Installation

WebLLM can be installed using package managers or loaded directly via CDN.

### Package Manager

```bash
# npm
npm install @mlc-ai/web-llm

# yarn
yarn add @mlc-ai/web-llm

# pnpm
pnpm install @mlc-ai/web-llm
```

After installation, you can import WebLLM in your code:

```typescript
// Import everything
import * as webllm from "@mlc-ai/web-llm";

// Or only import what you need
import { CreateMLCEngine } from "@mlc-ai/web-llm";
```

### CDN Delivery

WebLLM can also be imported directly through a CDN URL:

```javascript
import * as webllm from "https://esm.run/@mlc-ai/web-llm";

// Or using dynamic import
const webllm = await import("https://esm.run/@mlc-ai/web-llm");
```

Sources: [README.md:84-116]()

## Basic Usage Flow

Here's the typical flow for using WebLLM in your application:

```mermaid
flowchart TD
    A["1. Install WebLLM"] --> B["2. Create MLCEngine"]
    B --> C["3. Load a model"]
    C --> D["4. Generate chat completions"]
    D --> E["5. Process response"]
    
    subgraph "Model Loading Process"
        C1["Download model files"] --> C2["Initialize tokenizer"]
        C2 --> C3["Initialize TVM Runtime"]
        C3 --> C4["Setup WebGPU"]
    end
    
    C --> C1
```

Sources: [README.md:118-151]()

## Creating MLCEngine

The `MLCEngine` is the primary interface for interacting with WebLLM. You create an instance and load a model as follows:

```typescript
import { CreateMLCEngine } from "@mlc-ai/web-llm";

// Callback function to track loading progress
const initProgressCallback = (initProgress) => {
  console.log(initProgress);
}

const selectedModel = "Llama-3.1-8B-Instruct-q4f32_1-MLC";

// Create engine and load model in one step
const engine = await CreateMLCEngine(
  selectedModel,
  { initProgressCallback: initProgressCallback },
);
```

Alternatively, you can create the engine and load the model separately:

```typescript
import { MLCEngine } from "@mlc-ai/web-llm";

// Create engine instance (synchronous)
const engine = new MLCEngine({
  initProgressCallback: initProgressCallback
});

// Load model (asynchronous)
await engine.reload(selectedModel);
```

The model loading process can take significant time on first run without caching, so be sure to handle this asynchronous operation appropriately in your application.

Sources: [README.md:118-151]()

## Component Relationships

The following diagram shows the relationship between the key components when using WebLLM:

```mermaid
graph TD
    A["Client Application"] --> B["MLCEngine"]
    B --> C["Model Loading"]
    B --> D["chat.completions API"]
    
    C --> E["Tokenizer"]
    C --> F["TVM Runtime"]
    F --> G["WebGPU"]
    
    D --> H["LLMChatPipeline"]
    H --> E
    H --> F
    
    subgraph "WebLLM System"
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [README.md:118-151](), [README.md:152-201]()

## Chat Completion

After initializing the engine, you can generate chat completions using the OpenAI-compatible API:

```typescript
const messages = [
  { role: "system", content: "You are a helpful AI assistant." },
  { role: "user", content: "Hello!" },
]

const reply = await engine.chat.completions.create({
  messages,
});

console.log(reply.choices[0].message);
console.log(reply.usage);
```

Note that unlike the OpenAI API, the `model` parameter is not supported in the `create` call. Instead, specify the model when creating the engine or when calling `engine.reload()`.

Sources: [README.md:152-170]()

## Streaming

WebLLM supports streaming chat completions for real-time output generation. To enable streaming, set `stream: true` in your API call:

```typescript
const messages = [
  { role: "system", content: "You are a helpful AI assistant." },
  { role: "user", content: "Hello!" },
]

// Enable streaming
const chunks = await engine.chat.completions.create({
  messages,
  temperature: 1,
  stream: true,
  stream_options: { include_usage: true },
});

// Process the streaming chunks
let reply = "";
for await (const chunk of chunks) {
  // Append new content as it arrives
  reply += chunk.choices[0]?.delta.content || "";
  console.log(reply);
  
  // Only the last chunk contains usage information
  if (chunk.usage) {
    console.log(chunk.usage);
  }
}
```

The streaming process works as follows:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Engine as "MLCEngine"
    participant Pipeline as "LLMChatPipeline"
    participant WebGPU as "WebGPU"
    
    App->>Engine: chat.completions.create({stream: true})
    Engine->>Pipeline: asyncGenerate()
    
    loop Until generation complete
        Pipeline->>Pipeline: prefill()
        Pipeline->>WebGPU: Compute logits
        Pipeline->>Pipeline: sampleToken()
        Pipeline-->>App: yield chunk
        Note over App: Process chunk and update UI
    end
    
    Pipeline-->>App: Final chunk with usage stats
```

Sources: [README.md:172-201]()

## Built-in Models

WebLLM comes with several pre-built models that you can use immediately. The major model families include:

| Model Family | Available Models |
|--------------|------------------|
| Llama        | Llama 3, Llama 2, Hermes-2-Pro-Llama-3 |
| Phi          | Phi 3, Phi 2, Phi 1.5 |
| Gemma        | Gemma-2B |
| Mistral      | Mistral-7B-v0.3, Hermes-2-Pro-Mistral-7B, and others |
| Qwen (通义千问) | Qwen2 0.5B, 1.5B, 7B |

You can view the complete list of supported models at [MLC Models](https://mlc.ai/models) or access the built-in model list programmatically through `prebuiltAppConfig.model_list`.

Sources: [README.md:54-67]()

## Example Applications

There are several example applications in the repository to help you get started:

1. **Simple Chat**: Basic chat interface
2. **Streaming**: Real-time output generation
3. **JSON Mode**: Structured JSON output generation
4. **Function Calling**: Tool use and function invocation
5. **Web Worker**: Background thread computation
6. **Service Worker**: Persistent background models

You can find these examples in the [examples](https://github.com/mlc-ai/web-llm/tree/main/examples) directory of the repository.

For a quick way to try out a simple chatbot, you can check out these online examples:
- [JSFiddle Example](https://jsfiddle.net/neetnestor/4nmgvsa2/)
- [Codepen Example](https://codepen.io/neetnestor/pen/vYwgZaG)

Sources: [README.md:68-78](), [README.md:205-302]()

## Advanced Usage with Workers

For better UI performance, WebLLM allows running computations in background threads using Web Workers or Service Workers. The basic approach involves:

1. Creating a handler in the worker thread that communicates with the frontend
2. Creating a Worker Engine in your main application that sends messages to the handler

### Web Worker Example

Here's how to set up a Web Worker with WebLLM:

Worker script (worker.ts):
```typescript
import { WebWorkerMLCEngineHandler } from "@mlc-ai/web-llm";

// Handler in the worker thread
const handler = new WebWorkerMLCEngineHandler();
self.onmessage = (msg: MessageEvent) => {
  handler.onmessage(msg);
};
```

Main application:
```typescript
import { CreateWebWorkerMLCEngine } from "@mlc-ai/web-llm";

// Create a WebWorkerMLCEngine instead of MLCEngine
const engine = await CreateWebWorkerMLCEngine(
  new Worker(
    new URL("./worker.ts", import.meta.url),
    { type: "module" }
  ),
  selectedModel,
  { initProgressCallback },
);

// Use the engine the same way as before
```

The following diagram shows how the worker integration works:

```mermaid
graph TD
    A["Main Thread"] --> B["WebWorkerMLCEngine"]
    B <--> C["WebWorker Thread"]
    C --> D["WebWorkerMLCEngineHandler"]
    D --> E["MLCEngine"]
    E --> F["WebGPU"]
    
    subgraph "UI Thread"
        A
        B
    end
    
    subgraph "Background Thread"
        C
        D
        E
        F
    end
    
    G["User Interface"] --> A
    E --> H["Model Processing"]
```

Sources: [README.md:205-256]()

For detailed information about service workers and Chrome extension integration, see [Service Worker Integration](#3.2) and [Chrome Extension Integration](#3.3).

## Custom Models

WebLLM works as a companion project to [MLC LLM](https://github.com/mlc-ai/mlc-llm) and supports custom models in MLC format. You can specify custom model configurations as follows:

```typescript
const appConfig = {
  "model_list": [
    {
      "model": "/url/to/my/llama",
      "model_id": "MyLlama-3b-v1-q4f32_0",
      "model_lib": "/url/to/myllama3b.wasm",
    }
  ],
};

// Create engine with custom model configuration
const engine = await CreateMLCEngine(
  "MyLlama-3b-v1-q4f32_0",
  { appConfig },
  chatOpts,
);
```

For more information about compiling and deploying custom models, refer to the [MLC LLM documentation](https://llm.mlc.ai/docs/deploy/webllm.html).

Sources: [README.md:314-364]()

## Next Steps

Once you're comfortable with the basics, you can explore more advanced features:

- [Core Components](#2) - Detailed documentation of WebLLM's architecture
- [Worker Integrations](#3) - In-depth guide to using WebLLM with workers
- [API Reference](#4) - Comprehensive reference for all API endpoints
- [Advanced Features](#5) - Documentation for features like function calling and JSON mode
- [Example Applications](#6) - Detailed walkthrough of example applications

---

# Page: Core Components

# Core Components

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



This page provides a detailed overview of the core components that form the foundation of WebLLM. These components enable running large language models directly in web browsers, managing model loading, inference, and providing OpenAI-compatible APIs. For information about specific implementations like Worker Integrations, see [Worker Integrations](#3).

## Overview of Core Components

WebLLM's architecture is built around several key components that work together to enable in-browser LLM inference. The following diagram illustrates these core components and their relationships:

```mermaid
graph TD
    subgraph "Core System Architecture"
        MLCEngine["MLCEngine"]
        ChatSystem["Chat System"]
        EmbeddingPipeline["Embedding Pipeline"]
        
        subgraph "Chat System Components"
            ChatConfig["ChatConfig"]
            LLMChatPipeline["LLMChatPipeline"]
            Conversation["Conversation"]
        end
        
        MLCEngine --> ChatSystem
        MLCEngine --> EmbeddingPipeline
        ChatSystem --> ChatConfig
        ChatSystem --> LLMChatPipeline
        ChatSystem --> Conversation
    end
    
    subgraph "External Interface"
        API["OpenAI-Compatible API"]
        API --> MLCEngine
    end
    
    subgraph "Runtime Environment"
        WebGPU["WebGPU"]
        Tokenizers["Tokenizers"]
        TVM["TVM.js Runtime"]
        
        MLCEngine --> WebGPU
        MLCEngine --> Tokenizers
        MLCEngine --> TVM
    end
```

Sources: [src/index.ts:1-53](), [src/engine.ts:1-71](), [src/config.ts:1-45](), [src/types.ts:1-60]()

## MLCEngine

The `MLCEngine` class serves as the main entry point and central coordinator for WebLLM. It provides an interface for applications to interact with language models, manages model loading, and orchestrates inference processes.

### Structure and Implementation

```mermaid
classDiagram
    class MLCEngineInterface {
        +chat: API.Chat
        +completions: API.Completions
        +embeddings: API.Embeddings
        +reload(modelId, chatOpts)
        +chatCompletion(request)
        +completion(request)
        +embedding(request)
        +resetChat(keepStats)
        +unload()
    }
    
    class MLCEngine {
        -loadedModelIdToPipeline: Map
        -loadedModelIdToChatConfig: Map
        -loadedModelIdToModelType: Map
        -loadedModelIdToLock: Map
        +chat: API.Chat
        +completions: API.Completions
        +embeddings: API.Embeddings
        +reload(modelId, chatOpts)
        +chatCompletion(request)
        +completion(request)
        +embedding(request)
        +resetChat(keepStats)
        +unload()
        -_generate(input, pipeline, config)
        -asyncGenerate(request, model, pipeline)
        -prefill(input, pipeline, config)
        -decode(pipeline, config)
    }
    
    MLCEngineInterface <|-- MLCEngine
```

Sources: [src/engine.ts:74-140](), [src/types.ts:61-243]()

The `MLCEngine` implements the `MLCEngineInterface` which defines the standard methods for interacting with language models. It manages multiple internal maps to track loaded models and their configurations:

- `loadedModelIdToPipeline`: Maps model IDs to their corresponding pipeline instances (either `LLMChatPipeline` or `EmbeddingPipeline`)
- `loadedModelIdToChatConfig`: Maps model IDs to their configuration objects
- `loadedModelIdToModelType`: Maps model IDs to their model types
- `loadedModelIdToLock`: Maps model IDs to locks that ensure sequential request processing

### API and Usage

The MLCEngine exposes three main API interfaces that follow the OpenAI API structure:

1. `chat.completions`: For chat-based interactions (analogous to OpenAI's chat completions)
2. `completions`: For text completions
3. `embeddings`: For generating embeddings

Users can create an MLCEngine instance and load models using either:

```javascript
// Method 1: Create and load in separate steps
const engine = new MLCEngine();
await engine.reload("Llama-3.1-8B-Instruct-q4f16_1-MLC");

// Method 2: Create and load in one step
const engine = await CreateMLCEngine("Llama-3.1-8B-Instruct-q4f16_1-MLC");
```

Sources: [src/engine.ts:89-97](), [src/engine.ts:193-236]()

### Model Loading Process

The model loading process in MLCEngine involves several key steps:

1. Fetching model configuration (`mlc-chat-config.json`)
2. Loading the WebAssembly module
3. Initializing WebGPU
4. Loading tokenizers
5. Fetching model weights
6. Creating appropriate pipelines (LLMChatPipeline or EmbeddingPipeline)

Sources: [src/engine.ts:238-408]()

## Chat System

The Chat System is responsible for handling chat-based interactions, including conversation management, text generation, and prompt formatting. It consists of three main components: ChatConfig, LLMChatPipeline, and Conversation.

### ChatConfig

`ChatConfig` defines the configuration for a chat model, loaded from the model's `mlc-chat-config.json` file. It includes parameters such as:

- Tokenizer files
- Conversation template settings
- Context window size
- KV cache configuration
- Generation parameters (temperature, top_p, etc.)

```mermaid
classDiagram
    class ChatConfig {
        +tokenizer_files: string[]
        +vocab_size: number
        +conv_config?: ConvTemplateConfig
        +conv_template: ConvTemplateConfig
        +context_window_size: number
        +sliding_window_size: number
        +attention_sink_size: number
        +repetition_penalty: number
        +frequency_penalty: number
        +presence_penalty: number
        +top_p: number
        +temperature: number
    }
    
    class ConvTemplateConfig {
        +system_template: string
        +system_message: string
        +roles: Record~Role, string~
        +role_templates?: Record~Role, string~
        +seps: string[]
        +stop_str: string[]
        +stop_token_ids: number[]
    }
    
    ChatConfig -- ConvTemplateConfig
```

Sources: [src/config.ts:15-94]()

### LLMChatPipeline

`LLMChatPipeline` is the core component responsible for text generation. It handles:

1. Token embedding and forward passes through the model
2. KV cache management
3. Token sampling and post-processing
4. Grammar-based constrained decoding (for JSON mode and function calling)

```mermaid
graph TD
    subgraph "LLMChatPipeline Generation Flow"
        A["Input Message"] --> B["Tokenization"]
        B --> C["Prefill"]
        C --> D["Get Initial Logits"]
        D --> E["Sample First Token"]
        E --> F["Decode Step"]
        F --> G["Get Next Logits"]
        G --> H["Sample Next Token"]
        H --> I{{"Stop?"}}
        I -->|"No"| F
        I -->|"Yes"| J["Final Output"]
    end
```

Sources: [src/llm_chat.ts:40-291](), [src/llm_chat.ts:488-652](), [src/llm_chat.ts:654-686]()

The pipeline uses TVM.js for model execution and WebGPU for hardware acceleration. Key methods include:

- `prefillStep`: Processes the initial prompt and generates the first token
- `decodeStep`: Generates subsequent tokens incrementally
- `sampleTokenFromLogits`: Applies sampling strategies to select the next token
- `processNextToken`: Processes a generated token and checks for stopping conditions

Sources: [src/llm_chat.ts:489-652](), [src/llm_chat.ts:654-686](), [src/llm_chat.ts:710-804]()

### Conversation

The `Conversation` class manages chat history and formats prompts according to model-specific templates. It:

- Maintains a list of messages with their roles (user, assistant, system, tool)
- Formats messages according to the conversation template
- Supports system prompts and special formatting
- Handles function calling and tool usage

```mermaid
classDiagram
    class Conversation {
        +messages: Array~[Role, string, string|Array]~
        +config: ConvTemplateConfig
        +isTextCompletion: boolean
        +prompt?: string
        +function_string: string
        +use_function_calling: boolean
        +override_system_message?: string
        +appendMessage(role, message, role_name)
        +appendReplyHeader(role)
        +finishReply(message)
        +getPromptArray()
        +reset()
    }
```

Sources: [src/conversation.ts:32-318]()

## Data Flow Between Components

The following diagram illustrates how data flows between the core components during a typical chat completion request:

```mermaid
sequenceDiagram
    participant Client
    participant MLCEngine as "MLCEngine"
    participant Config as "ChatConfig"
    participant Conversation as "Conversation"
    participant Pipeline as "LLMChatPipeline"
    participant WebGPU as "WebGPU/TVM"
    
    Client->>MLCEngine: chatCompletion(request)
    MLCEngine->>MLCEngine: Get appropriate model
    MLCEngine->>Config: Get model configuration
    MLCEngine->>Conversation: Create/update with request messages
    MLCEngine->>Pipeline: prefillStep(input)
    
    Pipeline->>Conversation: getPromptArray()
    Conversation-->>Pipeline: formatted prompt
    Pipeline->>Pipeline: tokenize input
    Pipeline->>WebGPU: embedAndForward(tokens)
    WebGPU-->>Pipeline: logits
    Pipeline->>Pipeline: sampleTokenFromLogits()
    Pipeline->>Pipeline: processNextToken()
    
    loop Until completion
        MLCEngine->>Pipeline: decodeStep()
        Pipeline->>WebGPU: embedAndForward(previous token)
        WebGPU-->>Pipeline: logits
        Pipeline->>Pipeline: sampleTokenFromLogits()
        Pipeline->>Pipeline: processNextToken()
        alt If stopped
            Pipeline->>Conversation: finishReply(output)
        end
    end
    
    MLCEngine-->>Client: Return completion
```

Sources: [src/engine.ts:435-457](), [src/engine.ts:478-681](), [src/llm_chat.ts:489-652](), [src/llm_chat.ts:654-686]()

## Embedding Pipeline

The `EmbeddingPipeline` generates vector representations of text inputs. While it shares some infrastructure with the Chat System, it's optimized specifically for embedding generation rather than text generation.

Key differences from the Chat system:
- Focused on generating fixed-dimensional vector representations
- Does not perform auto-regressive generation
- Optimized for embedding entire texts at once

```mermaid
graph LR
    A["Text Input"] --> B["Tokenization"]
    B --> C["Embedding Pipeline"]
    C --> D["Embedding Vector"]
    
    subgraph "EmbeddingPipeline"
        E["Tokenize Input"]
        F["Embed Tokens"]
        G["Generate Embeddings"]
        E --> F --> G
    end
```

Sources: [src/engine.ts:174]()

## Configuration System

WebLLM uses a hierarchical configuration system that allows for flexibility and customization at different levels:

```mermaid
graph TD
    A["MLCEngineConfig"] --> B["AppConfig"]
    A --> C["InitProgressCallback"]
    A --> D["LogitProcessorRegistry"]
    A --> E["LogLevel"]
    
    B --> F["ModelRecord[]"]
    
    G["ModelRecord"] --> H["model: string"]
    G --> I["model_id: string"]
    G --> J["model_lib: string"]
    G --> K["overrides?: ChatOptions"]
    G --> L["model_type?: ModelType"]
    
    M["ChatConfig"] --> N["tokenizer_files"]
    M --> O["vocab_size"]
    M --> P["conv_template"]
    M --> Q["context_window_size"]
    M --> R["generation parameters"]
    
    S["GenerationConfig"] --> T["temperature?"]
    S --> U["top_p?"]
    S --> V["max_tokens?"]
    S --> W["stop?"]
```

Sources: [src/config.ts:112-117](), [src/config.ts:73-94](), [src/config.ts:126-144](), [src/config.ts:253-262]()

The configuration system includes:

1. **MLCEngineConfig**: Top-level configuration for the engine
2. **AppConfig**: Configuration for the application, including model list
3. **ModelRecord**: Information about a specific model
4. **ChatConfig**: Configuration for a chat model
5. **GenerationConfig**: Parameters for a specific generation request

This layered approach allows defaults to be specified at the model level while allowing per-request overrides.

Sources: [src/config.ts:276-288](), [src/config.ts:309-1643]()

## Summary

WebLLM's core components form a comprehensive system for running large language models in web browsers:

1. **MLCEngine**: The main interface and orchestrator
2. **Chat System**: Manages conversations and text generation
   - **ChatConfig**: Configures model behavior
   - **LLMChatPipeline**: Handles token generation
   - **Conversation**: Manages chat history and formatting
3. **Embedding Pipeline**: Generates vector representations
4. **Configuration System**: Provides flexible configuration options

These components work together to provide a high-performance, browser-based inference system with an API that is compatible with OpenAI's interfaces.

---

# Page: MLCEngine

# MLCEngine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/engine.ts](src/engine.ts)
- [src/error.ts](src/error.ts)
- [src/index.ts](src/index.ts)
- [src/openai_api_protocols/chat_completion.ts](src/openai_api_protocols/chat_completion.ts)
- [src/openai_api_protocols/completion.ts](src/openai_api_protocols/completion.ts)
- [src/types.ts](src/types.ts)
- [src/web_worker.ts](src/web_worker.ts)
- [tests/openai_chat_completion.test.ts](tests/openai_chat_completion.test.ts)

</details>



MLCEngine is the core component of WebLLM that provides the primary interface for applications to interact with language models directly in the browser. It handles model loading, inference execution, resource management, and provides OpenAI-compatible APIs for chat completions, text completions, and embeddings.

For information about the Chat System that MLCEngine uses internally, see [Chat System](#2.2). For details on embedding functionality, see [Embedding Pipeline](#2.3). For worker integrations that can host MLCEngine in background threads, see [Worker Integrations](#3).

## Architecture

MLCEngine serves as the central orchestrator in the WebLLM system, managing the lifecycle of models and coordinating all inference operations.

### Diagram: MLCEngine in WebLLM Architecture

```mermaid
graph TD
    subgraph "Application Layer"
        User["Application Code"]
    end
    
    subgraph "Interface Layer"
        CLI["OpenAI-compatible API"]
        User --> CLI
    end
    
    subgraph "Engine Layer"
        CLI --> Engine["MLCEngine"]
        Engine --> ModelMgmt["Model Management"]
        Engine --> GenPipeline["Generation Pipeline"]
        Engine --> WGPUIntf["WebGPU Interface"]
    end
    
    subgraph "Execution Layer"
        ModelMgmt --> TokenizerMgr["Tokenizer"]
        WGPUIntf --> WGPU["WebGPU Runtime"]
        GenPipeline --> LLMChat["LLMChatPipeline"]
        GenPipeline --> Embed["EmbeddingPipeline"]
    end
    
    subgraph "Storage Layer"
        ModelMgmt --> Cache["Model Cache"]
    end
```

Sources: [src/engine.ts:104-743](). [src/types.ts:59-242]().

### Core Components and State Management

MLCEngine maintains several key internal state maps:

```mermaid
classDiagram
    class MLCEngine {
        +chat: API.Chat
        +completions: API.Completions
        +embeddings: API.Embeddings
        -loadedModelIdToPipeline: Map
        -loadedModelIdToChatConfig: Map
        -loadedModelIdToModelType: Map
        -loadedModelIdToLock: Map
        +reload()
        +unload()
        +chatCompletion()
        +completion()
        +embedding()
        -_generate()
        -asyncGenerate()
    }
    
    class MLCEngineInterface {
        <<interface>>
        +chat: API.Chat
        +completions: API.Completions
        +embeddings: API.Embeddings
        +reload()
        +unload()
        +chatCompletion()
        +completion()
        +embedding()
    }
    
    MLCEngineInterface <|-- MLCEngine
```

Sources: [src/engine.ts:115-127](). [src/types.ts:62-242]().

## Initialization and Usage

### Creating an MLCEngine Instance

There are two primary ways to create and initialize an MLCEngine:

1. Using the constructor followed by `reload()`:

```javascript
import { MLCEngine } from "@mlc-ai/web-llm";

const engine = new MLCEngine({
  logLevel: "INFO",
  appConfig: customAppConfig // optional
});
await engine.reload("Llama-3-8B-Instruct-q4f32_1-MLC");
```

2. Using the helper function `CreateMLCEngine()`:

```javascript
import { CreateMLCEngine } from "@mlc-ai/web-llm";

const engine = await CreateMLCEngine(
  "Llama-3-8B-Instruct-q4f32_1-MLC", 
  { logLevel: "INFO" }
);
```

Sources: [src/engine.ts:89-97](). [src/engine.ts:140-152]().

### Model Loading Process

When you call `reload()` or `CreateMLCEngine()`, the following process occurs:

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as MLCEngine
    participant Config as ConfigCache
    participant Wasm as WasmCache
    participant GPU as WebGPU
    participant Token as Tokenizer
    
    App->>Engine: reload(modelId)
    Engine->>Engine: Find model record
    Engine->>Config: Fetch config JSON
    Engine->>Wasm: Fetch WASM binary
    Engine->>GPU: Initialize WebGPU
    Engine->>Token: Load tokenizer
    Engine->>GPU: Fetch model weights
    Engine->>Engine: Create LLM or Embedding pipeline
    Engine->>Engine: Register model in state maps
    Engine-->>App: Return when complete
```

MLCEngine can load multiple models simultaneously:

```javascript
// Load multiple models
await engine.reload(
  ["Llama-3-8B-Instruct-q4f32_1-MLC", "Phi-3-mini-4k-instruct-q4f32_1-MLC"],
  [{ temperature: 0.7 }, { temperature: 0.5 }]
);
```

Sources: [src/engine.ts:193-409](). [src/engine.ts:409-429]().

## API Overview

MLCEngine implements the MLCEngineInterface, providing three main API classes:

### 1. Chat Completions API

```javascript
// Non-streaming chat completion
const response = await engine.chat.completions.create({
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Explain WebGPU briefly." }
  ],
  temperature: 0.7,
  max_tokens: 200
});
console.log(response.choices[0].message.content);

// Streaming chat completion
const stream = await engine.chat.completions.create({
  messages: [{ role: "user", content: "Write a short poem." }],
  stream: true
});
for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.delta?.content || "");
}
```

Sources: [src/engine.ts:760-928](). [src/openai_api_protocols/chat_completion.ts:48-56]().

### 2. Text Completions API

```javascript
// Non-streaming text completion
const completion = await engine.completions.create({
  prompt: "Once upon a time",
  max_tokens: 100,
  temperature: 0.8
});
console.log(completion.choices[0].text);

// Streaming text completion
const stream = await engine.completions.create({
  prompt: "The best thing about WebGPU is",
  stream: true
});
for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.text || "");
}
```

Sources: [src/engine.ts:939-1057](). [src/openai_api_protocols/completion.ts:32-50]().

### 3. Embeddings API

```javascript
const embedding = await engine.embeddings.create({
  input: ["The food was delicious", "The service was excellent"],
  model: "embedding-model-q4f32_1-MLC"
});
console.log(embedding.data[0].embedding); // Float32Array of embedding vectors
```

Sources: [src/engine.ts:1062-1115]().

## Generation Process

The text generation process in MLCEngine follows separate paths for streaming and non-streaming requests:

### Diagram: Generation Flow in MLCEngine

```mermaid
flowchart TD
    A["Chat/Completion Request"] --> B["Validate Request"]
    B --> C["Select Model & Pipeline"]
    C --> D["Acquire Model Lock"]
    D --> E{"Stream = true?"}
    
    E -->|No| F["Call _generate()"]
    F --> G["Prefill Context"]
    G --> H["Decode Token Loop"]
    H --> I["Build Complete Response"]
    I --> J["Release Lock"]
    
    E -->|Yes| K["Call asyncGenerate()"]
    K --> L["Prefill Context"]
    L --> M["Yield First Chunk"]
    M --> N["Decode Token Loop"]
    N --> O["Yield Token Chunks"]
    O --> P{"Generation Complete?"}
    P -->|No| N
    P -->|Yes| Q["Yield Final Chunk"]
    Q --> R["Yield Usage Chunk"]
    R --> S["Release Lock"]
```

Sources: [src/engine.ts:435-457](). [src/engine.ts:478-742]().

## Resource Management

MLCEngine carefully manages GPU resources and handles concurrency:

1. **Model Maps**: Tracks loaded models, their configurations, and pipeline instances
2. **Custom Locks**: Ensures only one request is processed per model at a time
3. **WebGPU Resources**: Properly initializes and disposes of GPU resources
4. **Caching**: Uses IndexedDB or Browser Cache API for model artifacts

### Diagram: Resource Management in MLCEngine

```mermaid
flowchart LR
    A["MLCEngine"] --> B["Model State Management"]
    B --> B1["loadedModelIdToPipeline"]
    B --> B2["loadedModelIdToChatConfig"]
    B --> B3["loadedModelIdToModelType"]
    B --> B4["loadedModelIdToLock"]
    
    A --> C["Resource Lifecycle"]
    C --> C1["Model Loading"]
    C --> C2["Request Processing"]
    C --> C3["Resource Cleanup"]
    
    A --> D["Concurrency Control"]
    D --> D1["Request Queueing"]
    D --> D2["Lock Acquisition"]
    D --> D3["Lock Release"]
```

Sources: [src/engine.ts:115-127](). [src/engine.ts:409-429]().

## Worker Integration

MLCEngine can run in different execution contexts:

1. **Main Thread**: Default execution in the browser's main thread
2. **Web Worker**: Offloaded execution using WebWorkerMLCEngine
3. **Service Worker**: Persistent execution using ServiceWorkerMLCEngine

The Worker variants provide the same interface as the base MLCEngine but communicate with the actual MLCEngine instance running in a worker thread through a message-passing protocol.

```mermaid
graph TD
    subgraph "Main Thread"
        App["Application"]
        WWME["WebWorkerMLCEngine"]
    end
    
    subgraph "Web Worker Thread"
        Handler["WebWorkerMLCEngineHandler"]
        Engine["MLCEngine"]
    end
    
    App --> WWME
    WWME <-.->|Messages| Handler
    Handler --> Engine
```

Sources: [src/web_worker.ts:422-842](). [src/web_worker.ts:61-378]().

## Error Handling

MLCEngine provides comprehensive error handling with specific error classes for different scenarios:

| Error Type | Description | Examples |
|------------|-------------|----------|
| Environment Errors | Issues with browser capabilities | WebGPUNotAvailableError, ShaderF16SupportError |
| Resource Errors | Problems with GPU resources | DeviceLostError |
| Configuration Errors | Invalid configuration parameters | ConfigValueError, WindowSizeConfigurationError |
| Input Validation Errors | Invalid API parameters | StreamingCountError, InvalidResponseFormatError |
| State Errors | Incorrect engine state | ModelNotLoadedError, EngineNotLoadedError |

The engine implements a "try-finally" pattern to ensure locks are released even when errors occur:

```javascript
try {
  // Perform operation that might fail
  // ...
} finally {
  // Always release the lock
  await lock.release();
}
```

Sources: [src/engine.ts:814-927](). [src/error.ts:67-76]().

## Performance Considerations

MLCEngine includes several performance optimizations:

1. **Caching**: Model artifacts are cached in IndexedDB or the browser's Cache API
2. **KV-Cache Reuse**: Maintains KV cache between chat turns for efficiency
3. **Prefill Chunking**: Processes large prompts in manageable chunks
4. **Resource Cleanup**: Properly disposes of GPU resources to prevent memory leaks
5. **Locks for Concurrent Requests**: Ensures model resources aren't oversubscribed

Performance metrics are tracked and returned in response objects:

```javascript
{
  usage: {
    completion_tokens: 150,
    prompt_tokens: 20,
    total_tokens: 170,
    extra: {
      e2e_latency_s: 0.854,
      prefill_tokens_per_s: 25.7,
      decode_tokens_per_s: 12.3,
      time_to_first_token_s: 0.112,
      time_per_output_token_s: 0.0082
    }
  }
}
```

Sources: [src/engine.ts:697-717](). [src/engine.ts:892-917]().

## Complete Usage Example

Here's a complete example of using MLCEngine:

```javascript
import * as webllm from "@mlc-ai/web-llm";

async function main() {
  // Initialize engine and load model
  const engine = await webllm.CreateMLCEngine("Llama-3-8B-Instruct-q4f32_1-MLC");
  
  try {
    // Generate a chat completion
    const response = await engine.chat.completions.create({
      messages: [{ role: "user", content: "Explain WebGPU in simple terms" }],
      temperature: 0.7,
      max_tokens: 300
    });
    
    console.log(response.choices[0].message.content);
    
    // Get performance statistics
    console.log(`Generated ${response.usage.completion_tokens} tokens`);
    console.log(`Generation speed: ${response.usage.extra.decode_tokens_per_s.toFixed(1)} tokens/sec`);
    
  } finally {
    // Clean up resources
    await engine.unload();
  }
}

main().catch(console.error);
```

Sources: [src/engine.ts:99-105](). [src/engine.ts:760-928]().

---

# Page: Chat System

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)
- [src/conversation.ts](src/conversation.ts)
- [src/llm_chat.ts](src/llm_chat.ts)

</details>



The Chat System is a core component within WebLLM that manages conversational interactions with language models running in the browser. This system handles the entire chat process from formatting prompts to generating responses, including conversation history management, token generation, and various techniques to control output quality.

This document covers the technical implementation of the Chat System components. For information about the embedding functionality, see [Embedding Pipeline](#2.3). For details about the higher-level API endpoints, see [Chat Completion API](#4.1).

## Core Components Overview

The Chat System consists of three primary components that work together to enable conversational interactions:

```mermaid
graph TD
    subgraph "Chat System Components"
        chatConfig["ChatConfig"] -- "configures" --> conversation["Conversation"]
        chatConfig -- "configures" --> chatPipeline["LLMChatPipeline"]
        conversation -- "provides formatted prompt to" --> chatPipeline
    end
    
    subgraph "External Components"
        Engine["MLCEngine"] -- "initializes" --> chatConfig
        Engine -- "creates" --> chatPipeline
        Engine -- "manages" --> conversation
        Tokenizer["Tokenizer"] -- "used by" --> chatPipeline
        TVM["TVM Runtime"] -- "powers" --> chatPipeline
    end
    
    subgraph "Generation Process"
        chatPipeline -- "1. prefillStep()" --> tokenGeneration["Token Generation"]
        tokenGeneration -- "2. decodeStep()" --> tokenGeneration
        tokenGeneration -- "3. getMessage()" --> output["Final Response"]
    end
```

Sources: [src/config.ts:72-94](). [src/conversation.ts:32-319](). [src/llm_chat.ts:40-1435]().

### Key Components and Responsibilities

1. **ChatConfig**: Defines the configuration for the chat model, including tokenizer settings, model parameters, and conversation template settings.

2. **Conversation**: Manages conversation history, formats messages according to templates, and handles both text and multimodal inputs.

3. **LLMChatPipeline**: Orchestrates the token generation process, managing the model's KV cache, handling the prefill and decode steps, and implementing various controls for the generation process like temperature, top-p sampling, and repetition penalties.

Sources: [src/config.ts:72-94](). [src/conversation.ts:32-319](). [src/llm_chat.ts:40-1435]().

## Chat Configuration System

The ChatConfig interface defines the settings that control how the chat model behaves:

```mermaid
classDiagram
    class ChatConfig {
        tokenizer_files: Array~string~
        tokenizer_info?: TokenizerInfo
        vocab_size: number
        conv_config?: Partial~ConvTemplateConfig~
        conv_template: ConvTemplateConfig
        context_window_size: number
        sliding_window_size: number
        attention_sink_size: number
        repetition_penalty: number
        frequency_penalty: number
        presence_penalty: number
        top_p: number
        temperature: number
        bos_token_id?: number
    }
    
    class ConvTemplateConfig {
        system_template: string
        system_message: string
        roles: Record~Role, string~
        role_templates?: Partial~Record~Role, string~~
        seps: Array~string~
        role_content_sep?: string
        role_empty_sep?: string
        stop_str: Array~string~
        stop_token_ids: Array~number~
    }
    
    class TokenizerInfo {
        token_postproc_method: string
        prepend_space_in_encode: boolean
        strip_space_in_decode: boolean
    }
    
    class GenerationConfig {
        repetition_penalty?: number
        ignore_eos?: boolean
        top_p?: number | null
        temperature?: number | null
        max_tokens?: number | null
        frequency_penalty?: number | null
        presence_penalty?: number | null
        stop?: string | null | Array~string~
        n?: number | null
        logit_bias?: Record~string, number~ | null
        logprobs?: boolean | null
        top_logprobs?: number | null
        response_format?: ResponseFormat | null
    }
    
    ChatConfig -- ConvTemplateConfig
    ChatConfig -- TokenizerInfo
    ChatConfig <-- GenerationConfig : "can override settings"
```

Sources: [src/config.ts:16-94](). [src/config.ts:126-144]().

### Configuration Hierarchy

WebLLM uses a hierarchical configuration system:

1. **Model-level configuration** (`ChatConfig`): Loaded from the model's `mlc-chat-config.json` and contains model-specific settings that apply to all chat interactions with that model.

2. **Generation-level configuration** (`GenerationConfig`): Can be specified per generation request to override the default model settings for a specific chat interaction.

3. **Conversation template configuration** (`ConvTemplateConfig`): Defines how messages are formatted for the model, including system prompts, role markers, and separators.

This layered approach allows for flexibility in configuring both the model's default behavior and per-request customizations.

Sources: [src/config.ts:16-144]().

## Conversation Management

The Conversation class manages the history and formatting of chat interactions:

```mermaid
graph TD
    subgraph "Conversation Class"
        messages["messages: Array"] -- "stores" --> messageFormat["[Role, role_name_str, message content]"]
        config["config: ConvTemplateConfig"] -- "formats" --> messages
        functions["function support fields"] -- "optional" --> functionString["function_string"]
        functions -- "optional" --> useFunctionCalling["use_function_calling"]
        systemMessage["override_system_message"] -- "optional override of" --> defaultSystemMsg["default system message"]
    end
    
    subgraph "Message Content Types"
        textContent["String text content"]
        imageContent["Array<ChatCompletionContentPart>"]
        imageContent -- "can contain" --> imageParts["image_url parts"]
        imageContent -- "can contain" --> textParts["text parts"]
    end
    
    subgraph "Key Methods"
        getPromptArray["getPromptArray()"] -- "formats entire conversation" --> formattedPrompt["Formatted prompt"]
        appendMessage["appendMessage()"] -- "adds message to history" --> messages
        appendReplyHeader["appendReplyHeader()"] -- "starts assistant reply" --> messages
        finishReply["finishReply()"] -- "completes assistant reply" --> messages
        reset["reset()"] -- "clears" --> messages
    end
    
    messages -- "can contain" --> textContent
    messages -- "can contain" --> imageContent
```

Sources: [src/conversation.ts:32-319]().

### Key Features of the Conversation Manager

1. **Message Storage**: Maintains an array of messages, each with a role (user, assistant, system, tool), role name, and content.

2. **Template-Based Formatting**: Uses a conversation template to format messages according to each model's expected input format.

3. **Multimodal Support**: Handles both text-only messages and messages with images through the `ChatCompletionContentPart` interface.

4. **Conversation State**: Manages the state of the conversation, including whether an assistant reply is in progress.

5. **Function Calling Support**: Includes fields for function descriptions to enable function calling capabilities.

Sources: [src/conversation.ts:32-319]().

### Conversation Message Flow

```mermaid
sequenceDiagram
    participant User
    participant Conversation as Conversation Manager
    participant LLMChatPipeline
    
    User->>Conversation: appendMessage(Role.user, "Hello")
    Conversation->>Conversation: Store user message
    User->>Conversation: appendReplyHeader(Role.assistant)
    Conversation->>Conversation: Prepare for assistant reply
    Conversation->>LLMChatPipeline: getPromptArray()
    LLMChatPipeline->>LLMChatPipeline: Generate response
    LLMChatPipeline->>Conversation: finishReply("Generated response")
    Conversation->>Conversation: Store assistant message
    Conversation->>User: Updated conversation
```

Sources: [src/conversation.ts:276-318]().

## LLM Chat Pipeline

The LLMChatPipeline is the core class that handles the token generation process:

```mermaid
graph TD
    subgraph "LLMChatPipeline Components"
        config["this.config: ChatConfig"]
        tokenizer["this.tokenizer: Tokenizer"]
        tvm["this.tvm: Instance"]
        device["this.device: DLDevice"]
        vm["this.vm: VirtualMachine"]
        params["this.params: TVMObject"]
        kvCache["this.kvCache: TVMObject"]
        conversation["this.conversation: Conversation"]
    end
    
    subgraph "Generation State"
        outputMessage["this.outputMessage: string"]
        outputIds["this.outputIds: Array<number>"]
        stopTriggered["this.stopTriggered: boolean"]
        finishReason["this.finishReason: ChatCompletionFinishReason"]
        tokenLogprobArray["this.tokenLogprobArray: Array<ChatCompletionTokenLogprob>"]
    end
    
    subgraph "TVM Functions"
        prefill["this.prefill: PackedFunc"]
        decoding["this.decoding: PackedFunc"]
        image_embed["this.image_embed: PackedFunc"]
        fclearKVCaches["this.fclearKVCaches: PackedFunc"]
        fKVCacheAddSequence["this.fKVCacheAddSequence: PackedFunc"]
        fKVCacheRemoveSequence["this.fKVCacheRemoveSequence: PackedFunc"]
        fKVCacheBeginForward["this.fKVCacheBeginForward: PackedFunc"]
        fKVCacheEndForward["this.fKVCacheEndForward: PackedFunc"]
    end
    
    subgraph "Key Methods"
        publicMethods["Public Methods"] -- "main API" --> prefillStep["prefillStep()"]
        publicMethods -- "main API" --> decodeStep["decodeStep()"]
        publicMethods -- "main API" --> getMessage["getMessage()"]
        privateMethods["Private Methods"] -- "token generation" --> embedAndForward["embedAndForward()"]
        privateMethods -- "token generation" --> sampleTokenFromLogits["sampleTokenFromLogits()"]
        privateMethods -- "token generation" --> processNextToken["processNextToken()"]
    end
    
    config -- "configures" --> prefillStep
    config -- "configures" --> decodeStep
    tokenizer -- "used by" --> prefillStep
    tokenizer -- "used by" --> decodeStep
    conversation -- "provides input to" --> prefillStep
    prefill -- "called by" --> embedAndForward
    decoding -- "called by" --> embedAndForward
    kvCache -- "managed by" --> embedAndForward
    params -- "used by" --> embedAndForward
    prefillStep -- "updates" --> outputMessage
    prefillStep -- "updates" --> outputIds
    decodeStep -- "updates" --> outputMessage
    decodeStep -- "updates" --> outputIds
    processNextToken -- "updates" --> stopTriggered
    processNextToken -- "updates" --> finishReason
```

Sources: [src/llm_chat.ts:40-292](). [src/llm_chat.ts:489-652]().

### Generation Process

The LLMChatPipeline implements a two-phase token generation process:

1. **Prefill Phase** (`prefillStep`): 
   - Processes the entire input prompt at once
   - Chunks long inputs into manageable pieces
   - Updates the KV cache with the prompt tokens
   - Generates the first output token

2. **Decoding Phase** (`decodeStep`):
   - Generates one token at a time
   - Updates the KV cache with each generated token
   - Applies various sampling strategies and penalties
   - Checks for stop conditions

Sources: [src/llm_chat.ts:489-687]().

### Token Generation Flow

```mermaid
sequenceDiagram
    participant Client
    participant LLMChatPipeline
    participant Conversation
    participant Tokenizer
    participant TVM

    Client->>LLMChatPipeline: prefillStep(input, msgRole)
    LLMChatPipeline->>Conversation: appendMessage(msgRole, input)
    LLMChatPipeline->>Conversation: appendReplyHeader(Role.assistant)
    LLMChatPipeline->>Conversation: getInputData()
    Conversation-->>LLMChatPipeline: [inputData, promptLen]

    LLMChatPipeline->>LLMChatPipeline: getChunkedPrefillInputData()
    
    loop for each chunk
        LLMChatPipeline->>LLMChatPipeline: embedAndForward(chunk, chunkLen)
        LLMChatPipeline->>TVM: embed(tokens)
        TVM-->>LLMChatPipeline: embeddings
        LLMChatPipeline->>TVM: prefill(embeddings, kvCache, params)
        TVM-->>LLMChatPipeline: logits
    end
    
    LLMChatPipeline->>LLMChatPipeline: sampleTokenFromLogits(logits)
    LLMChatPipeline->>LLMChatPipeline: processNextToken(nextToken)
    LLMChatPipeline->>Tokenizer: decode(outputIds)
    Tokenizer-->>LLMChatPipeline: partialOutput
    
    loop until stop condition
        Client->>LLMChatPipeline: decodeStep()
        LLMChatPipeline->>TVM: embed(lastToken)
        TVM-->>LLMChatPipeline: embeddings
        LLMChatPipeline->>TVM: decoding(embeddings, kvCache, params)
        TVM-->>LLMChatPipeline: logits
        LLMChatPipeline->>LLMChatPipeline: sampleTokenFromLogits(logits)
        LLMChatPipeline->>LLMChatPipeline: processNextToken(nextToken)
        LLMChatPipeline->>Tokenizer: decode(outputIds)
        Tokenizer-->>LLMChatPipeline: updatedOutput
    end
    
    LLMChatPipeline->>Conversation: finishReply(outputMessage)
    Client->>LLMChatPipeline: getMessage()
    LLMChatPipeline-->>Client: outputMessage
```

Sources: [src/llm_chat.ts:489-687](). [src/llm_chat.ts:654-687]().

### Key Algorithms in the Generation Process

1. **Token Sampling**:
   - Temperature-controlled sampling
   - Top-p (nucleus) sampling
   - Repetition penalty
   - Frequency and presence penalties
   - Logit biasing

2. **KV Cache Management**:
   - Context window management
   - Sliding window implementation
   - Attention sink mechanism

3. **Grammar-Based Generation**:
   - JSON mode support
   - Schema-based constrained generation
   - Grammar-based token masking

Sources: [src/llm_chat.ts:949-1187]().

## Multimodal Support

The Chat System supports multimodal inputs, particularly images:

```mermaid
graph TD
    subgraph "Multimodal Input Processing"
        inputProcessing["getInputData()"] -- "input can contain" --> textTokens["text tokens"]
        inputProcessing -- "input can contain" --> imageURLs["image_url objects"]
        
        embedTokens["getTokensEmbeddings()"] -- "processes" --> textTokens
        embedImages["getImageEmbeddings()"] -- "processes" --> imageURLs
        
        embedAndForward["embedAndForward()"] -- "calls" --> embedTokens
        embedAndForward -- "calls" --> embedImages
        embedAndForward -- "concatenates" --> allEmbeddings["allEmbeddings"]
        
        prefillStep["prefillStep()"] -- "calls" --> embedAndForward
    end
    
    subgraph "Image Processing Pipeline"
        imageURL["image_url object"] -- "1. load" --> imgData["ImageData"]
        imgData -- "2. extract RGB" --> pixelValues["RGB Array"]
        pixelValues -- "3. to NDArray" --> pixelArray["NDArray [NHWC]"]
        pixelArray -- "4. embed" --> imageEmbeddings["image embeddings"]
    end
```

Sources: [src/llm_chat.ts:838-864](). [src/llm_chat.ts:1216-1284]().

### Image Input Handling

For images, the pipeline follows these steps:

1. Detects image URLs in the input message
2. Loads the image data from each URL
3. Converts the image to an RGB array
4. Passes the RGB array to the model's image embedding function
5. Combines text and image embeddings into a single sequence
6. Forwards the combined embeddings through the model

The system is designed to handle interleaved text and image content within a single message, maintaining the proper order of the inputs.

Sources: [src/llm_chat.ts:838-864](). [src/conversation.ts:104-188]().

## Grammar-Based Generation

WebLLM supports constrained generation using grammars, particularly for structured outputs like JSON:

```mermaid
graph TD
    subgraph "Grammar System Components"
        grammarMatcher["this.grammarMatcher: GrammarMatcher"]
        xgTokenizerInfo["this.xgTokenizerInfo: TokenizerInfo"]
        grammarCompiler["this.grammarCompiler: GrammarCompiler"]
        schema["JSON Schema or Grammar String"]
    end
    
    subgraph "Grammar Generation Process"
        prefillStep["prefillStep()"] -- "initializes" --> initGrammar["Initialize Grammar Matcher"]
        initGrammar -- "compiles grammar" --> compiledGrammar["Compiled Grammar"]
        
        sampleToken["sampleTokenFromLogits()"] -- "before sampling" --> createBitmask["Get Next Token Bitmask"]
        createBitmask -- "applies to" --> logits["logits"]
        
        sampleToken -- "after sampling" --> acceptToken["Accept Token in Grammar"]
        acceptToken -- "updates" --> grammarState["Grammar State"]
        
        next["Next Token"]
    end
    
    schema -- "used by" --> initGrammar
    xgTokenizerInfo -- "used by" --> grammarCompiler
    grammarCompiler -- "creates" --> compiledGrammar
    compiledGrammar -- "initializes" --> grammarMatcher
    grammarMatcher -- "produces" --> createBitmask
    grammarMatcher -- "validates" --> acceptToken
    logits -- "influences" --> next
    next -- "validated by" --> acceptToken
```

Sources: [src/llm_chat.ts:106-116](). [src/llm_chat.ts:520-582]().

### JSON Mode and Grammar Implementation

The grammar-based generation system:

1. **Initializes Grammar Matcher**: Based on a JSON schema or grammar string
2. **Creates Token Bitmasks**: During each generation step to constrain possible tokens
3. **Applies Constraints on GPU**: Using the `apply_bitmask_inplace` function
4. **Validates Generated Tokens**: Ensuring they follow the grammar rules

This approach ensures that the generated text strictly adheres to the requested format, such as valid JSON objects that match a provided schema.

Sources: [src/llm_chat.ts:1029-1184]().

## Customization Points

The Chat System provides several ways to customize the generation process:

| Customization Point | Description | Implementation Location |
|---------------------|-------------|-------------------------|
| Temperature | Controls randomness of generation | `sampleTokenFromLogits()` |
| Top-P | Controls diversity via nucleus sampling | `sampleTokenFromLogits()` |
| Repetition Penalty | Reduces repetition of tokens | `sampleTokenFromLogits()` |
| Frequency/Presence Penalties | Controls word repetition patterns | `sampleTokenFromLogits()` |
| Stop Strings | Custom strings that stop generation | `processNextToken()` |
| Max Tokens | Maximum tokens to generate | `processNextToken()` |
| LogitProcessor | Custom logit manipulation | `sampleTokenFromLogits()` |
| Response Format | Controls output format (e.g., JSON) | `prefillStep()` |
| Logit Bias | Manual adjustment of token probabilities | `sampleTokenFromLogits()` |

Sources: [src/llm_chat.ts:949-1049](). [src/llm_chat.ts:710-797]().

## Integration with MLCEngine

The Chat System is integrated with the MLCEngine, which provides a higher-level interface:

```mermaid
sequenceDiagram
    participant Client
    participant MLCEngine
    participant ChatConfig
    participant Conversation
    participant LLMChatPipeline
    
    Client->>MLCEngine: createLLMChatPipeline()
    MLCEngine->>ChatConfig: Load from model config
    MLCEngine->>Conversation: Initialize with template
    MLCEngine->>LLMChatPipeline: Create and initialize
    
    Client->>MLCEngine: chatCompletion(request)
    MLCEngine->>Conversation: Create from request
    
    alt stream=true
        MLCEngine->>LLMChatPipeline: prefillStep()
        loop Until generation complete
            MLCEngine->>LLMChatPipeline: decodeStep()
            LLMChatPipeline-->>MLCEngine: Current message
            MLCEngine-->>Client: Yield chunk
        end
    else stream=false
        MLCEngine->>LLMChatPipeline: prefillStep()
        loop Until stopped
            MLCEngine->>LLMChatPipeline: decodeStep()
        end
        MLCEngine->>LLMChatPipeline: getMessage()
        LLMChatPipeline-->>MLCEngine: Complete message
        MLCEngine-->>Client: Return response
    end
```

Sources: [src/llm_chat.ts:40-44](). [src/conversation.ts:420-478]().

## Performance Considerations

The Chat System includes several optimizations for browser performance:

1. **Chunked Processing**: Long inputs are processed in chunks to avoid blocking the main thread
2. **KV Cache Management**: Efficient handling of the attention cache to maximize context length
3. **Sliding Window Attention**: Enables processing of long sequences with limited memory
4. **Performance Metrics**: Tracks and reports token/second rates for prefill and decode phases

Sources: [src/llm_chat.ts:586-636](). [src/llm_chat.ts:427-456]().

---

# Page: Embedding Pipeline

# Embedding Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanup-index-js.sh](cleanup-index-js.sh)
- [examples/README.md](examples/README.md)
- [examples/embeddings/README.md](examples/embeddings/README.md)
- [examples/embeddings/src/embeddings.html](examples/embeddings/src/embeddings.html)
- [examples/embeddings/src/embeddings.ts](examples/embeddings/src/embeddings.ts)
- [scripts/prep_deps.sh](scripts/prep_deps.sh)
- [src/embedding.ts](src/embedding.ts)
- [src/engine.ts](src/engine.ts)
- [src/error.ts](src/error.ts)
- [src/openai_api_protocols/chat_completion.ts](src/openai_api_protocols/chat_completion.ts)
- [src/openai_api_protocols/completion.ts](src/openai_api_protocols/completion.ts)
- [tests/openai_chat_completion.test.ts](tests/openai_chat_completion.test.ts)

</details>



The Embedding Pipeline in WebLLM provides functionality for generating vector representations (embeddings) of text inputs. These embeddings capture semantic meaning and can be used for semantic search, retrieval augmented generation (RAG), clustering, and other applications. This page documents the implementation and usage of the embedding functionality in WebLLM.

For information about the general architecture of WebLLM, see [Architecture](#1.1). For details about the Chat System, see [Chat System](#2.2).

## Overview

The Embedding Pipeline converts text inputs into fixed-length vector representations that preserve semantic meaning. Unlike the Chat System which generates text, the Embedding Pipeline focuses on creating numerical representations that capture the meaning of the input text. These embeddings can be used to measure semantic similarity between texts, power RAG systems, and enable other language understanding tasks.

```mermaid
graph TD
    subgraph "Embedding Process"
        Input["Text Input"] --> Tokenization["Tokenization"]
        Tokenization --> BatchProcessing["Batch Processing"]
        BatchProcessing --> ForwardPass["Forward Pass through Model"]
        ForwardPass --> VectorEmbed["Vector Embeddings"]
    end
```

Sources: [src/embedding.ts:1-294]()

## Embedding Pipeline Architecture

The Embedding Pipeline works alongside other WebLLM components to provide embedding functionality. Here's how it fits within the overall system:

```mermaid
graph TD
    subgraph "User Facing API"
        API["engine.embeddings.create()"]
    end

    subgraph "Core Components"
        MLCEngine["MLCEngine"] --> EmbeddingAPI["Embeddings API"]
        EmbeddingAPI --> EmbeddingPipeline["EmbeddingPipeline"]
        
        EmbeddingPipeline --> TVMRuntime["TVM Runtime"]
        EmbeddingPipeline --> Tokenizer["Tokenizer"]
        
        TVMRuntime --> WebGPU["WebGPU"]
    end
    
    API --> MLCEngine
    
    classDef main fill:#f9f,stroke:#333
    class EmbeddingPipeline main
```

Sources: [src/engine.ts:1-130](), [src/embedding.ts:1-294]()

### Key Components

1. **EmbeddingPipeline**: The core class responsible for generating embeddings from text inputs.
2. **MLCEngine**: Manages the embedding pipeline and provides a high-level interface.
3. **TVM Runtime**: Handles WebGPU execution of the embedding model.
4. **Tokenizer**: Converts text inputs to token IDs for processing.

Sources: [src/embedding.ts:13-294](), [src/engine.ts:65-72]()

## Implementation Details

The `EmbeddingPipeline` class handles the embedding generation process, from tokenization to GPU computation.

### Class Structure

```mermaid
classDiagram
    class EmbeddingPipeline {
        -config: ChatConfig
        -tokenizer: Tokenizer
        -tvm: tvmjs.Instance
        -device: tvmjs.DLDevice
        -vm: tvmjs.VirtualMachine
        -prefill: tvmjs.PackedFunc
        -params: tvmjs.TVMObject
        -contextWindowSize: number
        -prefillChunkSize: number
        -maxBatchSize: number
        -curRoundEmbedTotalTokens: number
        -curRoundEmbedTotalTime: number
        +constructor(tvm, tokenizer, config)
        +embedStep(input): Promise~Array~Array~number~~
        +dispose(): void
        +sync(): Promise~void~
        +asyncLoadWebGPUPipelines(): Promise~void~
        +getCurRoundEmbedTotalTime(): number
        +getCurRoundEmbedTotalTokens(): number
        +getCurRoundEmbedTokensPerSec(): number
    }
```

Sources: [src/embedding.ts:13-294]()

### Key Methods

1. **Constructor**: Initializes the pipeline with TVM runtime, tokenizer, and configuration.
2. **embedStep**: The main method that processes input text or tokens and returns embeddings.
3. **Performance methods**: Track and report on embedding performance.

Sources: [src/embedding.ts:33-93](), [src/embedding.ts:95-250](), [src/embedding.ts:277-293]()

### Embedding Generation Process

The embedding generation follows these steps:

```mermaid
sequenceDiagram
    participant Client
    participant Engine as MLCEngine
    participant Pipeline as EmbeddingPipeline
    participant Tokenizer
    participant WebGPU as WebGPU/TVM

    Client->>Engine: embeddings.create({input})
    Engine->>Pipeline: embedStep(input)
    
    alt String Input
        Pipeline->>Tokenizer: encode(input)
        Tokenizer-->>Pipeline: tokenIds
    else Already Tokenized
        Note over Pipeline: Use provided tokens
    end
    
    Pipeline->>Pipeline: Process in batches
    
    loop For each batch
        Pipeline->>Pipeline: Create input arrays
        Pipeline->>WebGPU: prefill(inputArray, maskArray, params)
        WebGPU-->>Pipeline: logits (embeddings)
        Pipeline->>Pipeline: Extract first token embedding
    end
    
    Pipeline-->>Engine: embeddings array
    Engine-->>Client: formatted response
```

Sources: [src/embedding.ts:95-250](), [src/engine.ts:1062-1082]()

## Integration with MLCEngine

The Embedding Pipeline is integrated with MLCEngine, which manages the lifecycle and provides a user-friendly API.

### Initialization

During model loading, WebLLM identifies whether a model is an embedding model based on its `model_type` attribute:

```mermaid
graph TD
    Start["reload(modelId)"] --> LoadModel["Load model files"]
    LoadModel --> CheckType["Check model_type"]
    
    CheckType -->|"model_type === 'embedding'"| CreateEmbedding["Create EmbeddingPipeline"]
    CheckType -->|"model_type === 'LLM'"| CreateLLM["Create LLMChatPipeline"]
    
    CreateEmbedding --> StoreInMap["Store in loadedModelIdToPipeline map"]
    CreateLLM --> StoreInMap
```

Sources: [src/engine.ts:238-391]()

### Processing Embedding Requests

The `embedding` method in MLCEngine handles requests for creating embeddings:

```mermaid
flowchart TD
    A["embedding(request)"] --> B["Get embedding states"]
    B --> C["Check if model supports embeddings"]
    C --> D["Acquire lock"]
    D --> E["Call embedStep()"]
    E --> F["Format response"]
    F --> G["Release lock"]
    G --> H["Return response"]
```

Sources: [src/engine.ts:1062-1082]()

## OpenAI-Compatible API

WebLLM provides an OpenAI-compatible API for creating embeddings, making it easy for developers to use familiar interfaces.

### API Interface

The API is accessed through the `embeddings.create()` method:

```typescript
// Example API usage
const response = await engine.embeddings.create({
  input: ["Hello world", "WebLLM is awesome"],
  model: "model-id"
});
```

Sources: [src/openai_api_protocols/chat_completion.ts:1-40](), [src/engine.ts:1062-1082]()

### Response Format

The embedding API returns a response with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `object` | string | Always "list" |
| `data` | Array | Array of embedding objects |
| `model` | string | The model ID used |
| `usage` | Object | Token usage statistics |

Each embedding object in the `data` array contains:
- `object`: Always "embedding"
- `embedding`: Array of numbers representing the embedding vector
- `index`: Position in the original input array

Sources: [src/engine.ts:1062-1082]()

## Usage Examples

### Basic Embedding Generation

```typescript
// Create an engine with an embedding model
const engine = await webllm.CreateMLCEngine("snowflake-arctic-embed-m-q0f32-MLC-b4");

// Generate embeddings
const response = await engine.embeddings.create({
  input: ["The Data Cloud!", "Mexico City of Course!"]
});

// Access embeddings
const embeddings = response.data.map(item => item.embedding);
```

Sources: [examples/embeddings/src/embeddings.ts:72-94]()

### Integration with Vector Stores

WebLLM's embedding functionality can be integrated with vector stores like those from LangChain:

```mermaid
graph TD
    A["WebLLM Engine"] --> B["WebLLMEmbeddings Class"]
    B --> C["LangChain MemoryVectorStore"]
    
    D["Text Documents"] --> C
    E["Query"] --> C
    
    C --> F["Similarity Search Results"]
    
    subgraph "LangChain Integration"
        B
        C
        F
    end
```

Sources: [examples/embeddings/src/embeddings.ts:25-52](), [examples/embeddings/src/embeddings.ts:111-154]()

### Retrieval-Augmented Generation (RAG)

WebLLM can power both embedding and text generation in a RAG system:

```mermaid
flowchart LR
    subgraph "RAG System"
        Documents["Documents"] --> Embedder["WebLLM Embedding"]
        Embedder --> VectorStore["Vector Store"]
        
        Query["User Query"] --> QueryEmbedder["Query Embedding"]
        QueryEmbedder --> Retriever["Retriever"]
        VectorStore --> Retriever
        
        Retriever --> Context["Retrieved Context"]
        Query --> PromptTemplate["Prompt Template"]
        Context --> PromptTemplate
        
        PromptTemplate --> LLM["WebLLM Chat Model"]
        LLM --> Response["Generated Response"]
    end
```

Sources: [examples/embeddings/src/embeddings.ts:156-212]()

## Performance Considerations

### Batching and Memory Usage

The Embedding Pipeline supports batching to improve throughput. The batch size is determined at model compilation time:

```mermaid
graph TD
    A["Input Batch"] --> B["Split into maxBatchSize chunks"]
    
    B --> C["Process each batch"]
    
    C --> D["Merge results"]
    
    subgraph "Batch Processing"
        E["Tokenize"] --> F["Pad to same length"]
        F --> G["Create input and mask arrays"]
        G --> H["Forward pass"]
        H --> I["Extract embeddings"]
    end
    
    C --> E
```

Sources: [src/embedding.ts:95-250]()

### Memory Management

Key memory considerations:

1. **Max Batch Size**: Limited by available GPU memory (set during model compilation)
2. **Context Window Size**: Maximum number of tokens for a single input
3. **Padding**: Inputs in a batch are padded to the same length

Sources: [src/embedding.ts:67-92]()

### Performance Metrics

The Embedding Pipeline provides methods to track performance:

- `getCurRoundEmbedTotalTime()`: Total time spent in the last embedding operation
- `getCurRoundEmbedTotalTokens()`: Number of tokens embedded in the last operation
- `getCurRoundEmbedTokensPerSec()`: Embedding throughput in tokens per second

Sources: [src/embedding.ts:277-293]()

## Error Handling

The Embedding Pipeline includes several error types to handle various failure scenarios:

| Error Type | Description |
|------------|-------------|
| `EmbeddingUnsupportedModelError` | Thrown when trying to use a non-embedding model |
| `EmbeddingSlidingWindowError` | Embedding should not use sliding window |
| `EmbeddingChunkingUnsupportedError` | Embedding doesn't support chunking |
| `EmbeddingExceedContextWindowSizeError` | Input exceeds model's context window |
| `EmbeddingInputEmptyError` | Input cannot be empty |

Sources: [src/error.ts:489-542]()

---

# Page: Worker Integrations

# Worker Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extension_service_worker.ts](src/extension_service_worker.ts)
- [src/message.ts](src/message.ts)
- [src/service_worker.ts](src/service_worker.ts)

</details>



This page documents WebLLM's worker integration system, which enables running language models in background threads or persistent service workers to maintain UI responsiveness in web applications. These integrations allow model inference to run outside the main thread, providing better performance and user experience.

For information about the core engine that powers these workers, see [MLCEngine](#2.1).

## Worker Integration Architecture

WebLLM provides three main worker integration options:

```mermaid
graph TB
    subgraph "Worker Options"
        direction TB
        W["Web Worker"] --- SW["Service Worker"]
        SW --- EW["Extension Worker"]
    end
    
    subgraph "Client Side Components"
        direction TB
        WE["WebWorkerMLCEngine"]
        SWE["ServiceWorkerMLCEngine"]
        ESWE["Extension ServiceWorkerMLCEngine"]
    end
    
    subgraph "Worker Side Components"
        direction TB
        WH["WebWorkerMLCEngineHandler"]
        SWH["ServiceWorkerMLCEngineHandler"]
        ESWH["Extension ServiceWorkerMLCEngineHandler"]
    end
    
    W --> WH
    SW --> SWH
    EW --> ESWH
    
    WE -->|"sends WorkerRequest"| W
    W -->|"returns WorkerResponse"| WE
    
    SWE -->|"sends WorkerRequest"| SW
    SW -->|"returns WorkerResponse"| SWE
    
    ESWE -->|"sends WorkerRequest"| EW
    EW -->|"returns WorkerResponse"| ESWE
```

Sources: [src/web_worker.ts](), [src/service_worker.ts:18-149](), [src/extension_service_worker.ts:18-102]()

## Communication Protocol

All worker integrations use a common message protocol for communication:

```mermaid
sequenceDiagram
    participant Client as "Client (Main Thread)"
    participant Worker as "Worker Thread"
    
    Client->>Worker: WorkerRequest {kind, uuid, content}
    Note right of Client: Request types: reload, chatCompletion, etc.
    
    alt One-time response
        Worker->>Client: WorkerResponse {kind: "return", uuid, content}
    else Error response
        Worker->>Client: WorkerResponse {kind: "throw", uuid, content}
    else Progress callback
        Worker->>Client: WorkerResponse {kind: "initProgressCallback", uuid, content}
    else Heartbeat (Service Worker only)
        Worker->>Client: WorkerResponse {kind: "heartbeat", uuid}
    end
```

Sources: [src/message.ts:15-163]()

## Web Worker Integration

The Web Worker integration allows running WebLLM in a dedicated background thread.

### Architecture

```mermaid
classDiagram
    class WebWorkerMLCEngine {
        -ChatWorker worker
        -Map~string, Promise~ pendingRequests
        +reload(modelId, chatOpts)
        +chatCompletion(request)
        +completion(request)
        +embedding(request)
        +onmessage(event)
    }
    
    class WebWorkerMLCEngineHandler {
        -MLCEngine engine
        -Map~string, AsyncGenerator~ generators
        -string[] modelId
        -ChatOptions[] chatOpts
        +onmessage(event)
        +handleTask(uuid, task)
        +postMessage(message)
    }
    
    WebWorkerMLCEngine ..> WebWorkerMLCEngineHandler : communicates via messages
```

### Key Features

1. **Asynchronous Model Loading**: Models are loaded in the background thread
2. **Promise-based Communication**: Uses a UUID-based message system with promises for request handling
3. **Multiple Model Support**: Can load and manage multiple models in the same worker

Sources: [src/web_worker.ts]()

## Service Worker Integration

Service Workers enable persistent background execution, allowing WebLLM models to continue running even when the page is not active.

### Architecture

```mermaid
classDiagram
    class ServiceWorkerMLCEngine {
        -missedHeartbeat
        +constructor(engineConfig, keepAliveMs)
        +onmessage(event)
    }
    
    class ServiceWorkerMLCEngineHandler {
        -Map clientRegistry
        -initRequestUuid
        +constructor()
        +postMessage(message)
        +onmessage(event, onComplete, onError)
    }
    
    class WebWorkerMLCEngine {
        <<parent class>>
    }
    
    class WebWorkerMLCEngineHandler {
        <<parent class>>
    }
    
    WebWorkerMLCEngine <|-- ServiceWorkerMLCEngine : extends
    WebWorkerMLCEngineHandler <|-- ServiceWorkerMLCEngineHandler : extends
    
    ServiceWorkerMLCEngine ..> ServiceWorkerMLCEngineHandler : communicates via messages
```

### Key Features

1. **Persistence**: Continues running in the background even when the browser tab is closed
2. **Heartbeat System**: Uses periodic messages to keep the service worker alive
3. **Client Registry**: Maintains a registry of connected clients to route messages
4. **State Maintenance**: Can maintain model state across page reloads

### Service Worker Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Create ServiceWorkerMLCEngine"
    "Create ServiceWorkerMLCEngine" --> "Register with ServiceWorker API"
    "Register with ServiceWorker API" --> "Connect to ServiceWorker"
    "Connect to ServiceWorker" --> "Load Model"
    "Load Model" --> "Ready"
    
    "Ready" --> "Process Requests"
    "Process Requests" --> "Ready"
    
    "Ready" --> "Send Heartbeat" : Every keepAliveMs
    "Send Heartbeat" --> "Ready"
    
    "Ready" --> "Disconnect"
    "Disconnect" --> [*]
```

Sources: [src/service_worker.ts:18-253]()

## Chrome Extension Integration

A specialized version of the Service Worker integration designed for Chrome extensions.

### Architecture

```mermaid
classDiagram
    class ServiceWorkerMLCEngine {
        -port
        -extensionId
        +constructor(engineConfig, keepAliveMs)
    }
    
    class ServiceWorkerMLCEngineHandler {
        -port
        +constructor(port)
        +setPort(port)
        +onPortDisconnect(port)
        +onmessage(event)
    }
    
    class PortAdapter {
        -port
        -_onmessage
        +constructor(port)
        +handleMessage(message)
        +onmessage
        +postMessage(message)
    }
    
    ServiceWorkerMLCEngine -- PortAdapter : uses
    ServiceWorkerMLCEngine ..> ServiceWorkerMLCEngineHandler : communicates via Port
```

### Key Features

1. **Chrome Extension API Integration**: Uses Chrome's `runtime.connect` API
2. **Port-based Communication**: Communicates via Chrome extension messaging ports
3. **Extension ID Support**: Optionally connects to external extensions via their ID
4. **Disconnect Callback**: Provides a callback mechanism when the port disconnects

Sources: [src/extension_service_worker.ts:1-195]()

## Creating Worker Instances

WebLLM provides factory functions to create each type of worker:

| Worker Type | Factory Function | Source File |
|-------------|------------------|-------------|
| Web Worker | `CreateWebWorkerMLCEngine` | web_worker.ts |
| Service Worker | `CreateServiceWorkerMLCEngine` | service_worker.ts |
| Extension Worker | `CreateServiceWorkerMLCEngine` | extension_service_worker.ts |

### Usage Example for Service Worker

The following outlines how to integrate a service worker with WebLLM:

1. Register a service worker in your web application
2. Create a ServiceWorkerMLCEngine instance
3. Use it like a regular MLCEngine

Sources: [src/service_worker.ts:192-213]()

## Request Handling Flow

```mermaid
flowchart TB
    subgraph "Client Side"
        A["Client calls method on MLCEngine"]
        B["WebWorkerMLCEngine creates WorkerRequest"]
        C["WebWorkerMLCEngine posts message to worker"]
        G["Client receives result or error"]
    end
    
    subgraph "Worker Side"
        D["Worker receives message"]
        E["*MLCEngineHandler processes request"]
        F["*MLCEngineHandler sends WorkerResponse"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

## Message Types

The worker integrations handle various message types:

| Request Kind | Description | Used In |
|--------------|-------------|---------|
| reload | Load or reload models | All workers |
| chatCompletionNonStreaming | Process non-streaming chat completion | All workers |
| chatCompletionStreamInit | Initialize streaming chat completion | All workers |
| completionStreamNextChunk | Get next chunk from streaming completion | All workers |
| keepAlive | Keep service worker active | Service/Extension workers |
| runtimeStatsText | Get runtime statistics | All workers |
| interruptGenerate | Interrupt ongoing generation | All workers |
| embedding | Generate embeddings | All workers |

Sources: [src/message.ts:18-37]()

## Comparison of Worker Types

| Feature | Web Worker | Service Worker | Extension Worker |
|---------|------------|----------------|------------------|
| Persistence | ❌ Terminates when page closes | ✅ Can persist after page closes | ✅ Can persist throughout browser session |
| Keep-alive | ❌ Not needed | ✅ Periodic heartbeat | ✅ Periodic heartbeat |
| Client tracking | ❌ Single client | ✅ Multiple clients | ✅ Multiple clients |
| Installation | No extra steps | Requires service worker registration | Requires Chrome extension |
| Use case | Complex web apps | PWAs, offline-capable apps | Browser extensions |

Sources: [src/web_worker.ts](), [src/service_worker.ts:18-253](), [src/extension_service_worker.ts:18-195]()

---

# Page: Web Worker Integration

# Web Worker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chrome-extension-webgpu-service-worker/src/background.ts](examples/chrome-extension-webgpu-service-worker/src/background.ts)
- [examples/get-started-web-worker/src/worker.ts](examples/get-started-web-worker/src/worker.ts)
- [examples/logit-processor/src/worker.ts](examples/logit-processor/src/worker.ts)
- [examples/service-worker/src/sw.ts](examples/service-worker/src/sw.ts)
- [examples/simple-chat-ts/src/worker.ts](examples/simple-chat-ts/src/worker.ts)
- [examples/simple-chat-upload/src/worker.ts](examples/simple-chat-upload/src/worker.ts)
- [src/index.ts](src/index.ts)
- [src/types.ts](src/types.ts)
- [src/web_worker.ts](src/web_worker.ts)

</details>



This document describes WebLLM's Web Worker integration, which enables running large language model inference in background threads to prevent UI freezing during computation. Web Worker integration maintains the same interface as direct MLCEngine usage while delegating the actual computation to a separate thread.

For information about Service Worker integration, which provides similar functionality but with persistence across page refreshes, see [Service Worker Integration](#3.2).

## Architecture Overview

The Web Worker integration follows a client-server architecture pattern:

```mermaid
graph TD
    subgraph "Main Thread (UI Thread)"
        A["WebWorkerMLCEngine"] -- "implements" --> B["MLCEngineInterface"]
        A -- "sends WorkerRequest" --> C["Web Worker API"]
        C -- "receives WorkerResponse" --> A
        
        D["OpenAI-Compatible API"] -- "uses" --> A
        D1["engine.chat"] --> D
        D2["engine.completions"] --> D
        D3["engine.embeddings"] --> D
    end
    
    subgraph "Worker Thread (Background)"
        E["WebWorkerMLCEngineHandler"] -- "creates/manages" --> F["MLCEngine"]
        E -- "receives WorkerRequest" --> G["Web Worker API"]
        G -- "sends WorkerResponse" --> E
        
        F -- "performs" --> H["Model Inference"]
        H -- "uses" --> I["WebGPU"]
    end
    
    C -- "postMessage" --> G
    G -- "postMessage" --> C
```

Sources: [src/web_worker.ts:61-842](), [src/types.ts:62-243]()

## Key Components

### WebWorkerMLCEngine

`WebWorkerMLCEngine` runs in the main thread and implements the `MLCEngineInterface`. It serves as a client that delegates work to a Web Worker.

```mermaid
classDiagram
    class "MLCEngineInterface" {
        <<interface>>
        +chat
        +completions
        +embeddings
        +reload()
        +chatCompletion()
        +completion()
        +embedding()
        +unload()
    }
    
    class "WebWorkerMLCEngine" {
        +worker: ChatWorker
        +chat: API.Chat
        +completions: API.Completions
        +embeddings: API.Embeddings
        +modelId?: string[]
        +chatOpts?: ChatOptions[]
        -pendingPromise: Map
        +getPromise()
        +reload()
        +chatCompletion()
        +completion()
        +embedding()
        +asyncGenerate()
        +unload()
    }
    
    MLCEngineInterface <|-- WebWorkerMLCEngine
```

The `WebWorkerMLCEngine` communicates with the worker thread through `WorkerRequest` and `WorkerResponse` messages, each containing:
- `kind`: Type of request/response
- `uuid`: Unique identifier to match requests with responses
- `content`: Request parameters or response data

Sources: [src/web_worker.ts:422-842](), [src/types.ts:131-142]()

### WebWorkerMLCEngineHandler

`WebWorkerMLCEngineHandler` runs in the worker thread and manages an actual `MLCEngine` instance that performs model inference.

```mermaid
classDiagram
    class "WebWorkerMLCEngineHandler" {
        +engine: MLCEngine
        +modelId?: string[]
        +chatOpts?: ChatOptions[]
        -loadedModelIdToAsyncGenerator: Map
        +onmessage()
        +handleTask()
        +postMessage()
        +reloadIfUnmatched()
        +setLogitProcessorRegistry()
    }
    
    class "MLCEngine" {
        +chat
        +completions
        +embeddings
        +reload()
        +chatCompletion()
        +completion()
        +embedding()
    }
    
    WebWorkerMLCEngineHandler --> MLCEngine : creates and manages
```

Sources: [src/web_worker.ts:61-378]()

## Communication Flow

Messages flow between the main thread and worker thread in a request-response pattern:

```mermaid
sequenceDiagram
    participant Client as "WebWorkerMLCEngine"
    participant Worker as "WebWorkerMLCEngineHandler"
    participant Engine as "MLCEngine"
    
    Client->>Worker: WorkerRequest {kind, uuid, content}
    Worker->>Engine: Method call (e.g., chatCompletion)
    Engine-->>Worker: Result
    Worker->>Client: WorkerResponse {kind, uuid, content}
    
    Note over Client,Worker: For streaming, multiple responses are exchanged
```

Sources: [src/web_worker.ts:496-520](), [src/web_worker.ts:111-132]()

### Streaming Implementation

For streaming responses, the flow is slightly more complex:

```mermaid
sequenceDiagram
    participant Client as "WebWorkerMLCEngine"
    participant Worker as "WebWorkerMLCEngineHandler"
    participant Engine as "MLCEngine"
    participant Generator as "AsyncGenerator"
    
    Client->>Worker: {kind: "chatCompletionStreamInit", uuid, content}
    Worker->>Engine: chatCompletion(request) with stream=true
    Engine-->>Worker: AsyncGenerator
    Worker->>Worker: Store generator in map
    Worker->>Client: {kind: "return", uuid, content: null}
    
    loop Until generation complete
        Client->>Worker: {kind: "completionStreamNextChunk", uuid, content}
        Worker->>Generator: next()
        Generator-->>Worker: {value: chunk, done: false}
        Worker->>Client: {kind: "return", uuid, content: chunk}
        Client-->>Client: yield chunk to caller
    end
```

Sources: [src/web_worker.ts:647-666](), [src/web_worker.ts:182-201](), [src/web_worker.ts:232-252]()

## Basic Usage

### Setting Up the Worker Thread

Create a worker script file (e.g., `worker.ts`):

```typescript
import { WebWorkerMLCEngineHandler } from "@mlc-ai/web-llm";

const handler = new WebWorkerMLCEngineHandler();
self.onmessage = (msg: MessageEvent) => {
  handler.onmessage(msg);
};
```

Sources: [examples/simple-chat-ts/src/worker.ts:1-7](), [examples/get-started-web-worker/src/worker.ts:1-7]()

### Using the Worker from the Main Thread

```typescript
import { CreateWebWorkerMLCEngine } from "@mlc-ai/web-llm";

// Create a worker
const worker = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' });

// Create and initialize the engine
const engine = await CreateWebWorkerMLCEngine(
  worker,
  "Llama-2-7b-chat-hf-q4f32_1"
);

// Use the engine with OpenAI-compatible API
const response = await engine.chat.completions.create({
  messages: [{ role: "user", content: "Hello, how are you?" }],
  model: "Llama-2-7b-chat-hf-q4f32_1"
});

console.log(response.choices[0].message.content);

// Clean up when done
await engine.unload();
```

Sources: [src/web_worker.ts:401-410]()

### Streaming Chat Completions

```typescript
const stream = await engine.chat.completions.create({
  messages: [{ role: "user", content: "Write a story about a robot." }],
  model: "Llama-2-7b-chat-hf-q4f32_1",
  stream: true
});

for await (const chunk of stream) {
  // Process each chunk as it arrives
  console.log(chunk.choices[0]?.delta?.content || "");
}
```

Sources: [src/web_worker.ts:668-712]()

## Advanced Features

### Model Loading Progress Tracking

```typescript
engine.setInitProgressCallback((report) => {
  console.log(`Loading: ${Math.round(report.progress * 100)}% - ${report.text}`);
});
```

Sources: [src/web_worker.ts:469-475](), [src/types.ts:21-31]()

### Custom Logit Processors

You can register custom logit processors in the worker to modify token generation:

```typescript
import { WebWorkerMLCEngineHandler, LogitProcessor } from "@mlc-ai/web-llm";

// Create a custom logit processor
class MyLogitProcessor implements LogitProcessor {
  processLogits(logits: Float32Array): Float32Array {
    // Custom logic to modify logits
    return logits;
  }
  
  processSampledToken(token: number): void {
    // Update internal state based on sampled token
  }
  
  resetState(): void {
    // Reset internal state
  }
}

// Register the processor in the worker
const logitProcessorRegistry = new Map<string, LogitProcessor>();
logitProcessorRegistry.set("Llama-2-7b-chat-hf-q4f32_1", new MyLogitProcessor());

const handler = new WebWorkerMLCEngineHandler();
handler.setLogitProcessorRegistry(logitProcessorRegistry);
self.onmessage = (msg: MessageEvent) => {
  handler.onmessage(msg);
};
```

Sources: [examples/logit-processor/src/worker.ts:1-15](), [src/web_worker.ts:105-109]()

## Implementation Details

### Message Types

The `WebWorkerMLCEngineHandler` handles various message types including:

| Message Kind | Purpose |
|--------------|---------|
| `reload` | Load model(s) |
| `chatCompletionNonStreaming` | Non-streaming chat completion |
| `chatCompletionStreamInit` | Initialize streaming chat completion |
| `completionStreamNextChunk` | Get next chunk in streaming response |
| `embedding` | Process embedding request |
| `interruptGenerate` | Interrupt ongoing generation |
| `unload` | Unload model and free resources |

Sources: [src/web_worker.ts:145-357]()

### Error Handling

Errors that occur in the worker thread are caught, serialized, and sent back to the main thread:

```typescript
try {
  // Execute task
  const res = await task();
  // Send successful response
} catch (err) {
  // Serialize and send error
  const errStr = (err as object).toString();
  const msg = {
    kind: "throw",
    uuid: uuid,
    content: errStr,
  };
  this.postMessage(msg);
}
```

The main thread then rejects the corresponding promise with the error.

Sources: [src/web_worker.ts:111-132](), [src/web_worker.ts:496-520]()

## Best Practices

1. **Resource Management**: Always call `engine.unload()` when done to free resources.

2. **Error Handling**: Wrap WebLLM calls in try-catch blocks to handle errors gracefully.

3. **Worker Lifecycle**: Be mindful of the worker lifecycle - terminate workers when no longer needed.

4. **Loading Multiple Models**: When loading multiple models, pass an array to `reload()`:
   ```typescript
   await engine.reload(["model1", "model2"]);
   ```

5. **Model Selection**: When using multiple models, be explicit about which model to use in API calls:
   ```typescript
   const response = await engine.chat.completions.create({
     model: "model1",
     messages: [...]
   });
   ```

Sources: [src/web_worker.ts:522-545](), [src/web_worker.ts:596-605]()

## Performance Considerations

1. **Memory Usage**: Web Workers run in separate threads but share memory with the main thread. Large models will consume significant memory regardless of using workers.

2. **Initialization Time**: Initial model loading happens in the worker thread, so the UI remains responsive during loading.

3. **Message Overhead**: There is some overhead for message passing between threads, but this is negligible compared to the inference time.

4. **Multiple Workers**: Running multiple models can be done by creating multiple workers, but be mindful of memory constraints.

Sources: [src/web_worker.ts:71-79](), [src/web_worker.ts:364-377]()

---

# Page: Service Worker Integration

# Service Worker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chrome-extension-webgpu-service-worker/src/background.ts](examples/chrome-extension-webgpu-service-worker/src/background.ts)
- [examples/get-started-web-worker/src/worker.ts](examples/get-started-web-worker/src/worker.ts)
- [examples/logit-processor/src/worker.ts](examples/logit-processor/src/worker.ts)
- [examples/service-worker/src/sw.ts](examples/service-worker/src/sw.ts)
- [examples/simple-chat-ts/src/worker.ts](examples/simple-chat-ts/src/worker.ts)
- [examples/simple-chat-upload/src/worker.ts](examples/simple-chat-upload/src/worker.ts)
- [src/extension_service_worker.ts](src/extension_service_worker.ts)
- [src/message.ts](src/message.ts)
- [src/service_worker.ts](src/service_worker.ts)

</details>



This page documents the Service Worker integration in WebLLM, which enables running Large Language Models in a persistent background context. Unlike Web Workers (covered in [Web Worker Integration](#3.1)), Service Workers can persist across page reloads and continue running even when a user navigates away from the page, making them ideal for long-running inference tasks or applications that benefit from keeping models loaded.

## Purpose and Benefits

Service Workers in WebLLM enable several key capabilities:

1. **Persistence**: Models remain loaded in the background even when users navigate away from the page
2. **Offline capabilities**: Cached models can be used without network connection
3. **Performance**: Reduced startup time for returning users as models stay loaded
4. **Chrome Extensions**: Essential for running WebLLM in browser extensions

The primary use cases include web applications that need to maintain model state across page refreshes, Progressive Web Apps (PWAs), and Chrome extensions that provide AI capabilities.

Sources: [src/service_worker.ts:18-19](), [src/service_worker.ts:151-152]()

## Architecture

Service Worker integration follows a client-server architecture pattern where the main thread acts as a client, and the Service Worker operates as a persistent server hosting the LLM model.

### Component Overview

```mermaid
graph TD
    subgraph "Main Thread (Client Side)"
        Client["Client Application"] --> ServiceWorkerMLCEngine["ServiceWorkerMLCEngine"]
        ServiceWorkerMLCEngine --> ServiceWorker["ServiceWorker (ChatWorker)"]
        ServiceWorker --> BrowserSWAPI["Browser Service Worker API"]
    end
    
    subgraph "Service Worker Thread (Server Side)"
        BrowserSWAPI --> SWHandler["ServiceWorkerMLCEngineHandler"]
        SWHandler --> MLCEngine["MLCEngine"]
        MLCEngine --> TVMJS["TVM.js Runtime"]
        TVMJS --> WebGPU["WebGPU API"]
    end
    
    ServiceWorkerMLCEngine -- "Exposes same API as" --> MLCEngine
```

Sources: [src/service_worker.ts:38-149](), [src/service_worker.ts:152-179](), [src/service_worker.ts:218-253]()

### Communication Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant SWMLCE as "ServiceWorkerMLCEngine"
    participant SW as "ServiceWorker API"
    participant SWMLCEH as "ServiceWorkerMLCEngineHandler"
    participant MLCE as "MLCEngine"
    
    Client->>SWMLCE: "API call (e.g., chatCompletion)"
    
    SWMLCE->>SW: "postMessage(WorkerRequest)"
    Note over SWMLCE,SW: "Request includes UUID for tracking"
    
    SW->>SWMLCEH: "onmessage event"
    SWMLCEH->>MLCE: "Forward request to engine"
    MLCE->>SWMLCEH: "Process and return result"
    
    SWMLCEH->>SW: "postMessage(WorkerResponse)"
    Note over SWMLCEH,SW: "Response includes same UUID"
    
    SW->>SWMLCE: "onmessage event"
    SWMLCE->>Client: "Return result"
    
    loop "Every keepAliveMs (default: 10s)"
        SWMLCE->>SW: "postMessage({kind: 'keepAlive'})"
        SW->>SWMLCEH: "onmessage event"
        SWMLCEH->>SW: "postMessage({kind: 'heartbeat'})"
        SW->>SWMLCE: "onmessage event"
        SWMLCE->>SWMLCE: "Reset missedHeartbeat counter"
    end
```

Sources: [src/service_worker.ts:74-106](), [src/service_worker.ts:168-178](), [src/service_worker.ts:224-252]()

## Core Components

### Service Worker Handler

`ServiceWorkerMLCEngineHandler` is the server-side component running within the Service Worker context:

```mermaid
classDiagram
    WebWorkerMLCEngineHandler <|-- ServiceWorkerMLCEngineHandler
    
    class ServiceWorkerMLCEngineHandler {
        -clientRegistry: Map~string, Client~
        -initRequestUuid?: string
        +constructor()
        +postMessage(message: WorkerResponse)
        +onmessage(event, onComplete?, onError?)
    }
    
    class WebWorkerMLCEngineHandler {
        #engine: MLCEngine
        #modelId: string[]
        #chatOpts: ChatOptions[]
        +handleTask(uuid, taskFn)
    }
```

Key features:
- Extends `WebWorkerMLCEngineHandler` to inherit common message handling functionality
- Maintains a registry of clients to route responses back to the correct client
- Handles Service Worker-specific messages like "keepAlive"
- Uses `ExtendableMessageEvent` to handle Service Worker events properly

Sources: [src/service_worker.ts:38-149]()

### Client-Side Interface

Two main classes provide the client-side interface:

1. `ServiceWorker`: Implements the `ChatWorker` interface to communicate with the Service Worker
2. `ServiceWorkerMLCEngine`: Extends `WebWorkerMLCEngine` to provide the MLCEngine API that communicates via the Service Worker

```mermaid
classDiagram
    class ChatWorker {
        <<interface>>
        +onmessage: (event: any) => void
        +postMessage(message: WorkerRequest)
    }
    
    ChatWorker <|-- ServiceWorker
    WebWorkerMLCEngine <|-- ServiceWorkerMLCEngine
    
    class ServiceWorker {
        -_onmessage: (event: any) => void
        +onmessage: (event: any) => void
        +postMessage(message: WorkerRequest)
    }
    
    class ServiceWorkerMLCEngine {
        -missedHeatbeat: number
        +constructor(engineConfig?, keepAliveMs?)
        +onmessage(event: any)
    }
    
    ServiceWorker <-- ServiceWorkerMLCEngine: uses
```

Sources: [src/service_worker.ts:152-179](), [src/service_worker.ts:218-253]()

### Message Types

Communication between client and Service Worker uses standardized message formats:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `WorkerRequest` | Client → Service Worker | Request operations like model loading, inference |
| `WorkerResponse` | Service Worker → Client | Return results or errors |
| `keepAlive` | Client → Service Worker | Prevent Service Worker termination |
| `heartbeat` | Service Worker → Client | Confirm Service Worker is active |
| `initProgressCallback` | Service Worker → Client | Report model loading progress |

Key fields in messages:
- `kind`: Type of message (e.g., "reload", "runtimeStatsText")
- `uuid`: Unique identifier to match requests with responses
- `content`: The payload containing request parameters or response data

Sources: [src/message.ts:18-37](), [src/message.ts:137-163]()

## Creating and Using a Service Worker MLCEngine

The library provides a factory function `CreateServiceWorkerMLCEngine` to simplify Service Worker integration:

```mermaid
sequenceDiagram
    participant App as "Web Application"
    participant Creator as "CreateServiceWorkerMLCEngine"
    participant SWMLCE as "ServiceWorkerMLCEngine"
    participant SW as "Service Worker"
    
    App->>Creator: "Call with modelId, config, options"
    Creator->>Creator: "Check if ServiceWorker API exists"
    Creator->>SW: "Wait for ServiceWorker to be ready"
    Creator->>SWMLCE: "Create ServiceWorkerMLCEngine"
    SWMLCE->>SWMLCE: "Setup keep-alive mechanism"
    SWMLCE->>SW: "Send reload request with model info"
    SW->>SW: "Load model if not already loaded"
    SWMLCE->>App: "Return initialized engine"
    
    App->>SWMLCE: "Use engine API (same as MLCEngine)"
```

Usage example:

```javascript
// Initialize a ServiceWorkerMLCEngine
const engine = await CreateServiceWorkerMLCEngine(
  "Llama-2-7b-chat-hf-q4f32_1",  // model to load
  engineConfig,                   // optional config
  chatOptions,                    // optional chat options
  10000                           // keepAlive interval in ms
);

// Use it like a regular MLCEngine
const response = await engine.chatCompletion({
  messages: [{ role: "user", content: "Hello, world!" }]
});
```

Sources: [src/service_worker.ts:192-213]()

## Keep-Alive Mechanism

Service Workers are designed to be terminated when idle. WebLLM prevents this with a keep-alive mechanism:

1. `ServiceWorkerMLCEngine` periodically sends `keepAlive` messages (default: every 10 seconds)
2. `ServiceWorkerMLCEngineHandler` responds with `heartbeat` messages
3. `ServiceWorkerMLCEngine` tracks missed heartbeats to detect if the Service Worker was terminated

This mechanism prevents the browser from terminating the Service Worker while models are loaded, which would require re-loading them when the user interacts again.

Sources: [src/service_worker.ts:227-232](), [src/service_worker.ts:98-106](), [src/service_worker.ts:235-251]()

## Service Worker Registration and Activation

A typical implementation requires two files:

1. A Service Worker script that creates the handler
2. Main application code that registers the Service Worker

### Service Worker Script Example

```javascript
// sw.js
import { ServiceWorkerMLCEngineHandler } from "@mlc-ai/web-llm";

let handler;

self.addEventListener("activate", function(event) {
  handler = new ServiceWorkerMLCEngineHandler();
  console.log("Web-LLM Service Worker Activated");
});
```

### Main Application Code Example

```javascript
// main.js
import { CreateServiceWorkerMLCEngine } from "@mlc-ai/web-llm";

// Register service worker
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js')
    .then(async (registration) => {
      // Wait for the service worker to be ready
      await navigator.serviceWorker.ready;
      
      // Create and use the engine
      const engine = await CreateServiceWorkerMLCEngine("Llama-2-7b-chat-hf-q4f32_1");
      
      // Now use the engine for chat completions, embeddings, etc.
    });
}
```

Sources: [examples/service-worker/src/sw.ts:1-8](), [src/service_worker.ts:192-213]()

## Chrome Extension Integration

WebLLM also supports Chrome Extensions through a specialized implementation in `extension_service_worker.ts`:

```mermaid
graph TD
    subgraph "Extension Background Service Worker"
        PortAdapter["PortAdapter (ChatWorker)"]
        ESWMLCEH["ExtensionServiceWorkerMLCEngineHandler"]
        ESWMLCEH --> MLCEngine["MLCEngine"]
    end
    
    subgraph "Extension Content Script/Popup"
        ESWMLCE["ServiceWorkerMLCEngine (Extension)"]
        ESWMLCE -- "chrome.runtime.connect" --> PortAdapter
    end
    
    Client["Client Code"] --> ESWMLCE
```

The key differences for Chrome Extensions:
- Uses Chrome Extension messaging API (`chrome.runtime.connect`) instead of Service Worker API
- Additional configuration option `extensionId` for cross-extension communication
- Special handling for Chrome's background service worker lifecycle

Sources: [src/extension_service_worker.ts:13-16](), [src/extension_service_worker.ts:34-102](), [src/extension_service_worker.ts:166-195]()

## Error Handling

Several error types are defined for Service Worker integration:

| Error Type | Description |
|------------|-------------|
| `NoServiceWorkerAPIError` | Thrown when Service Worker API is not available in the browser |
| `NonWorkerEnvironmentError` | Thrown when trying to create handler outside a worker context |
| `ServiceWorkerInitializationError` | Thrown when Service Worker initialization fails |

Proper error handling should include:
1. Checking if Service Worker API is available
2. Fallback mechanism when Service Workers aren't supported
3. Handling missed heartbeats that indicate Service Worker termination

Sources: [src/service_worker.ts:13-16](), [src/service_worker.ts:162-164](), [src/service_worker.ts:199-200](), [src/service_worker.ts:204-206]()

## Best Practices

1. **Model Loading Strategy**: Load smaller models when using Service Workers to reduce memory pressure
2. **Error Handling**: Implement fallback to standard WebWorkers when Service Workers aren't available
3. **Service Worker Updates**: Implement proper update mechanism for Service Worker code
4. **Keep-Alive Tuning**: Adjust the keep-alive interval based on your application's needs
5. **Memory Management**: Be aware that Service Workers can be terminated if system memory is low
6. **Feature Detection**: Always check for Service Worker support before attempting to use it

Sources: [src/service_worker.ts:192-213](), [src/service_worker.ts:227-232]()

---

# Page: Chrome Extension Integration

# Chrome Extension Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chrome-extension-webgpu-service-worker/src/manifest.json](examples/chrome-extension-webgpu-service-worker/src/manifest.json)
- [examples/chrome-extension-webgpu-service-worker/src/popup.ts](examples/chrome-extension-webgpu-service-worker/src/popup.ts)
- [examples/chrome-extension/README.md](examples/chrome-extension/README.md)
- [examples/chrome-extension/src/content.js](examples/chrome-extension/src/content.js)
- [examples/chrome-extension/src/manifest.json](examples/chrome-extension/src/manifest.json)
- [examples/chrome-extension/src/manifest_v2.json](examples/chrome-extension/src/manifest_v2.json)
- [examples/chrome-extension/src/popup.css](examples/chrome-extension/src/popup.css)
- [examples/chrome-extension/src/popup.html](examples/chrome-extension/src/popup.html)
- [examples/chrome-extension/src/popup.ts](examples/chrome-extension/src/popup.ts)
- [examples/logit-processor/src/logit_processor.ts](examples/logit-processor/src/logit_processor.ts)

</details>



This page documents how to integrate WebLLM with Chrome Extensions, enabling browser-based LLM functionality within a Chrome extension context. For information about other worker integrations, see [Web Worker Integration](#3.1) and [Service Worker Integration](#3.2).

## Overview

Chrome Extension Integration allows running WebLLM models within a Chrome extension context, enabling LLM-powered features directly within the browser. This integration supports two approaches:

1. Standard Chrome Extension - Running the model in the extension's popup
2. Service Worker-based Extension - Running the model in a persistent background service worker

Both approaches provide access to WebLLM's capabilities while conforming to Chrome's extension architecture and security model.

Sources: [examples/chrome-extension/README.md]()

## Architecture

### Standard Chrome Extension Architecture

```mermaid
flowchart TD
    subgraph "Chrome Extension"
        A["Popup UI\n(popup.html/ts)"]
        B["Content Script\n(content.js)"]
        C["MLCEngine"]
        D["WebGPU"]
        E["Model Files"]
        
        A -->|"Creates"| C
        B -->|"Page Content"| A
        C -->|"Uses"| D
        C -->|"Loads"| E
    end
    
    subgraph "Webpage"
        F["DOM Content"]
    end
    
    B -->|"Extracts Text"| F
```

Standard extension architecture uses MLCEngine directly in the popup context, loading models and processing requests when the extension popup is opened.

Sources: [examples/chrome-extension/src/popup.ts](), [examples/chrome-extension/src/content.js]()

### Service Worker Extension Architecture

```mermaid
flowchart TD
    subgraph "Chrome Extension"
        A["Popup UI\n(popup.html/ts)"]
        B["Content Script\n(content.js)"]
        C["Service Worker\n(background.ts)"]
        D["MLCEngine"]
        E["WebGPU"]
        F["Model Files"]
        
        A -->|"Messages"| C
        B -->|"Page Content"| A
        C -->|"Hosts"| D
        D -->|"Uses"| E
        D -->|"Loads"| F
    end
    
    subgraph "Webpage"
        G["DOM Content"]
    end
    
    B -->|"Extracts Text"| G
```

Service worker architecture runs MLCEngine in a persistent background context, allowing model persistence even when the popup is closed.

Sources: [examples/chrome-extension-webgpu-service-worker/src/popup.ts](), [examples/chrome-extension-webgpu-service-worker/src/manifest.json]()

## Implementation Details

### Manifest Configuration

Chrome extensions require a manifest file that defines permissions, content security policies, and other configuration. WebLLM extensions need specific permissions and CSP settings to function properly.

#### Manifest V3 (Recommended)

```json
{
  "manifest_version": 3,
  "permissions": ["storage", "tabs", "webNavigation", "activeTab"],
  "content_security_policy": {
    "extension_pages": "script-src 'self' 'wasm-unsafe-eval'; connect-src 'self' data: https://huggingface.co https://cdn-lfs.huggingface.co;"
  }
}
```

For service worker extensions, additional configuration is needed:

```json
{
  "background": {
    "service_worker": "background.ts",
    "type": "module"
  }
}
```

Sources: [examples/chrome-extension/src/manifest.json](), [examples/chrome-extension-webgpu-service-worker/src/manifest.json]()

### Model Initialization

The core component in Chrome extension integration is the initialization of `MLCEngine`. Both approaches follow slightly different patterns:

#### Standard Approach

```mermaid
sequenceDiagram
    participant Popup as "Popup Script"
    participant Engine as "MLCEngine"
    participant WebGPU as "WebGPU"
    participant Cache as "Browser Cache"
    
    Popup->>Engine: "CreateMLCEngine(modelId)"
    Engine->>WebGPU: "Initialize"
    Engine->>Cache: "Load/Cache Model Files"
    Engine-->>Popup: "Engine Instance"
    Popup->>Engine: "chat.completions.create()"
    Engine-->>Popup: "Generated Text"
```

Sources: [examples/chrome-extension/src/popup.ts:91-96]()

#### Service Worker Approach

```mermaid
sequenceDiagram
    participant Popup as "Popup Script"
    participant SW as "Service Worker"
    participant Engine as "MLCEngine"
    participant WebGPU as "WebGPU"
    participant Cache as "Browser Cache"
    
    Popup->>SW: "CreateExtensionServiceWorkerMLCEngine()"
    SW->>Engine: "Initialize"
    Engine->>WebGPU: "Initialize"
    Engine->>Cache: "Load/Cache Model Files"
    Engine-->>SW: "Engine Instance"
    SW-->>Popup: "Engine Interface"
    Popup->>Engine: "chat.completions.create()"
    Engine-->>Popup: "Generated Text"
```

Sources: [examples/chrome-extension-webgpu-service-worker/src/popup.ts:48-51]()

### Chat Implementation

Both approaches share a similar pattern for implementing chat functionality:

1. Collect user input from the UI
2. Send to MLCEngine for processing
3. Stream results back to the UI

The example below shows the chat implementation pattern:

```mermaid
flowchart TD
    A["User Input"] -->|"Submit"| B["Handle Click Event"]
    B -->|"Create Messages"| C["Chat History"]
    B -->|"Send Request"| D["MLCEngine.chat.completions.create()"]
    D -->|"Stream: true"| E["Process Chunks"]
    E -->|"Update UI"| F["Display Answer"]
```

Sources: [examples/chrome-extension/src/popup.ts:146-192](), [examples/chrome-extension-webgpu-service-worker/src/popup.ts:87-116]()

### Content Script Integration

Chrome extensions can access page content via content scripts, which can be used to provide context for LLM queries:

```mermaid
sequenceDiagram
    participant Popup as "Popup Script"
    participant Content as "Content Script"
    participant Page as "Web Page DOM"
    
    Popup->>Content: "Connect"
    Content->>Page: "Extract document.body.innerText"
    Content-->>Popup: "Page Content"
    Popup->>Popup: "Use as Context for LLM"
```

This allows the extension to be context-aware, using the current page content to inform LLM responses.

Sources: [examples/chrome-extension/src/content.js](), [examples/chrome-extension/src/popup.ts:290-299]()

## Implementation Comparison

### Standard vs Service Worker Approach

| Feature | Standard Approach | Service Worker Approach |
|---------|------------------|------------------------|
| Persistence | Model is unloaded when popup closes | Model persists in background |
| Memory Usage | Only active when popup is open | Continuously runs in background |
| Performance | Requires reload on each popup open | Ready immediately |
| Implementation | `CreateMLCEngine()` | `CreateExtensionServiceWorkerMLCEngine()` |
| Complexity | Simpler implementation | Requires additional message passing |

Sources: [examples/chrome-extension/src/popup.ts](), [examples/chrome-extension-webgpu-service-worker/src/popup.ts]()

## User Interface Components

The Chrome extension uses a simple UI for interaction with the LLM:

```mermaid
flowchart TD
    A["Model Selector"] -->|"Change Model"| B["MLCEngine.reload()"]
    C["Query Input"] -->|"Submit"| D["Submit Button"]
    D -->|"Click"| E["handleClick()"]
    E -->|"Process"| F["Display Response"]
    F -->|"Formatted"| G["Answer Container"]
```

Key UI components include:
- Model selector dropdown for switching models
- Query input field
- Submit button
- Progress indicator
- Response display area

Sources: [examples/chrome-extension/src/popup.html](), [examples/chrome-extension/src/popup.css]()

## Building and Installation

The extension is built using standard web technologies and bundled for Chrome:

1. Install dependencies: `npm install`
2. Build the extension: `npm run build`
3. Load the unpacked extension in Chrome from the `dist/` directory

Sources: [examples/chrome-extension/README.md]()

## Example Usage

Here's a sequence diagram showing the typical usage flow:

```mermaid
sequenceDiagram
    participant User
    participant Extension as "Chrome Extension"
    participant MLCEngine
    participant WebPage
    
    User->>Extension: "Open Popup"
    Extension->>MLCEngine: "Initialize Model"
    MLCEngine-->>Extension: "Ready"
    Extension->>WebPage: "Extract Content"
    WebPage-->>Extension: "Page Text"
    User->>Extension: "Enter Query"
    Extension->>MLCEngine: "Process Query (with Context)"
    MLCEngine-->>Extension: "Stream Response"
    Extension-->>User: "Show Response"
```

Sources: [examples/chrome-extension/src/popup.ts]()

## Advanced Features

### Model Switching

The example extension demonstrates how to implement model switching, allowing users to change models dynamically:

```mermaid
flowchart TD
    A["Model Selection Change"] -->|"Trigger"| B["handleSelectChange()"]
    B -->|"Unload Current Model"| C["engine.unload()"]
    C -->|"Reset"| D["engine.resetChat()"]
    D -->|"Load New Model"| E["engine.reload(newModel)"]
    E -->|"Update UI"| F["New Model Ready"]
```

Sources: [examples/chrome-extension/src/popup.ts:194-252]()

### Progress Tracking

Both implementations provide visual feedback during model loading using a progress bar:

```mermaid
flowchart TD
    A["Initialize Model"] -->|"Set"| B["initProgressCallback"]
    B -->|"Updates"| C["Progress Bar"]
    C -->|"Complete"| D["Enable Inputs"]
```

Sources: [examples/chrome-extension/src/popup.ts:58-68](), [examples/chrome-extension-webgpu-service-worker/src/popup.ts:28-36]()

## Summary

Chrome Extension Integration enables WebLLM functionality within Chrome extensions, with two implementation approaches: standard and service worker-based. Both approaches provide similar capabilities but with different persistence and performance characteristics.

The integration requires specific manifest configurations, particularly for WebGPU and WASM execution. The examples provided in the repository demonstrate complete implementations that can be used as starting points for custom extensions.

---

# Page: API Reference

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

# Page: Chat Completion API

# Chat Completion API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get-started-web-worker/src/main.ts](examples/get-started-web-worker/src/main.ts)
- [examples/multi-round-chat/src/multi_round_chat.ts](examples/multi-round-chat/src/multi_round_chat.ts)
- [examples/seed-to-reproduce/src/seed.ts](examples/seed-to-reproduce/src/seed.ts)
- [examples/service-worker/src/main.ts](examples/service-worker/src/main.ts)
- [examples/streaming/src/streaming.ts](examples/streaming/src/streaming.ts)
- [src/engine.ts](src/engine.ts)
- [src/error.ts](src/error.ts)
- [src/openai_api_protocols/chat_completion.ts](src/openai_api_protocols/chat_completion.ts)
- [src/openai_api_protocols/completion.ts](src/openai_api_protocols/completion.ts)
- [tests/function_calling.test.ts](tests/function_calling.test.ts)
- [tests/multi_round_chat.test.ts](tests/multi_round_chat.test.ts)
- [tests/openai_chat_completion.test.ts](tests/openai_chat_completion.test.ts)

</details>



This document provides comprehensive documentation for the WebLLM Chat Completion API, which follows the OpenAI-compatible API pattern for generating conversational responses from language models running in the browser.

For information about Text Completion API, see [Text Completion API](#4.2), and for Embedding API, see [Embedding API](#4.3).

## Overview

The Chat Completion API enables developers to interact with language models in a conversational manner. It accepts a series of messages representing a conversation and generates appropriate responses from the model. The API supports both synchronous (non-streaming) and asynchronous (streaming) response modes, allowing for flexibility in application design.

```mermaid
sequenceDiagram
    participant Client
    participant API as "chat.completions.create()"
    participant Engine as "MLCEngine"
    participant Pipeline as "LLMChatPipeline"
    participant WebGPU

    Client->>API: Request with messages
    API->>Engine: chatCompletion(request)
    Engine->>Engine: Check model loaded
    Engine->>Engine: Process request
    
    alt stream=true
        Engine->>Pipeline: asyncGenerate()
        loop Until generation complete
            Pipeline->>WebGPU: Compute tokens
            Pipeline->>Client: Yield chunk
        end
    else stream=false
        Engine->>Pipeline: _generate()
        loop Until generation complete
            Pipeline->>WebGPU: Compute tokens
        end
        Pipeline->>Client: Return complete response
    end
```

Sources: [src/engine.ts:751-769](), [src/openai_api_protocols/chat_completion.ts:64-76]()

## Request Format

The Chat Completion API accepts a request object with the following structure:

```typescript
// Basic structure of a chat completion request
{
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Hello, who are you?" }
  ],
  stream: false,        // Optional: for streaming responses
  temperature: 0.7,     // Optional: controls randomness
  max_tokens: 100,      // Optional: limits response length
  // Additional parameters...
}
```

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `messages` | Array | (Required) | List of messages comprising the conversation |
| `stream` | boolean | false | Whether to stream partial message deltas |
| `n` | number | 1 | Number of chat completion choices to generate |
| `temperature` | number | 1.0 | Controls randomness (0.0-2.0) |
| `max_tokens` | number | - | Maximum tokens to generate |
| `stop` | string\|array | - | Sequences where generation stops |
| `top_p` | number | 1.0 | Controls diversity via nucleus sampling |
| `frequency_penalty` | number | 0.0 | Penalty for token frequency (-2.0 to 2.0) |
| `presence_penalty` | number | 0.0 | Penalty for token presence (-2.0 to 2.0) |
| `logit_bias` | object | - | Modifies likelihood of specified tokens |
| `seed` | number | - | For deterministic generation |
| `model` | string | - | Model ID to use (optional if only one loaded) |

Sources: [src/openai_api_protocols/chat_completion.ts:89-258]()

### Message Format

Messages follow this structure:

```typescript
// System message
{ role: "system", content: "You are a helpful assistant." }

// User message
{ role: "user", content: "Hello, who are you?" }

// Assistant message
{ role: "assistant", content: "I am an AI assistant." }

// Tool message (for function calling)
{ role: "tool", content: "...", tool_call_id: "..." }
```

Sources: [src/openai_api_protocols/chat_completion.ts:644-742]()

## Response Format

The response format depends on whether streaming is enabled.

### Non-Streaming Response

For non-streaming requests (`stream: false`), the API returns a complete `ChatCompletion` object:

```typescript
{
  id: "chat-abc123",
  object: "chat.completion",
  created: 1677858242,
  model: "Llama-3.1-8B-Instruct-q4f32_1-MLC",
  choices: [
    {
      message: {
        role: "assistant",
        content: "Hello! I'm an AI assistant running in your browser."
      },
      finish_reason: "stop",
      index: 0
    }
  ],
  usage: {
    prompt_tokens: 25,
    completion_tokens: 16,
    total_tokens: 41,
    extra: {
      e2e_latency_s: 0.4,
      // Additional metrics...
    }
  }
}
```

Sources: [src/openai_api_protocols/chat_completion.ts:284-328](), [src/engine.ts:899-925]()

### Streaming Response

For streaming requests (`stream: true`), the API returns an async iterable of `ChatCompletionChunk` objects:

```typescript
{
  id: "chat-abc123",
  object: "chat.completion.chunk",
  created: 1677858242,
  model: "Llama-3.1-8B-Instruct-q4f32_1-MLC",
  choices: [
    {
      delta: {
        content: "Hello",  // Partial content
        role: "assistant"
      },
      finish_reason: null,
      index: 0
    }
  ]
}
```

The final chunk includes `finish_reason` and may include `usage` statistics if `stream_options.include_usage` is set to `true`.

Sources: [src/openai_api_protocols/chat_completion.ts:334-379](), [src/engine.ts:552-568](), [src/engine.ts:646-742]()

## Basic Usage Examples

### Non-Streaming Example

```typescript
import * as webllm from "@mlc-ai/web-llm";

// Create the engine and load the model
const engine = await webllm.CreateMLCEngine("Llama-3.1-8B-Instruct-q4f32_1-MLC");

// Define the chat request
const request = {
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "What can you do?" }
  ]
};

// Get the complete response
const response = await engine.chat.completions.create(request);
console.log(response.choices[0].message.content);
```

Sources: [examples/get-started-web-worker/src/main.ts:29-46]()

### Streaming Example

```typescript
// Define the chat request with streaming enabled
const request = {
  stream: true,
  stream_options: { include_usage: true },
  messages: [
    { role: "system", content: "You are a pirate chatbot who always responds in pirate speak!" },
    { role: "user", content: "Who are you?" }
  ]
};

// Process the streamed response
const asyncChunkGenerator = await engine.chat.completions.create(request);
let message = "";
for await (const chunk of asyncChunkGenerator) {
  message += chunk.choices[0]?.delta?.content || "";
  // Update UI with partial response
  updateUI(message);
  
  // Last chunk contains usage statistics
  if (chunk.usage) {
    console.log("Usage statistics:", chunk.usage);
  }
}
```

Sources: [examples/streaming/src/streaming.ts:24-50]()

## Multi-Round Conversations

WebLLM optimizes multi-round conversations by reusing the key-value cache when a new request continues an existing conversation:

```typescript
// Initial conversation
const messages = [
  { role: "system", content: "You are a helpful assistant." },
  { role: "user", content: "Provide me three US states." }
];

// First request
const reply0 = await engine.chat.completions.create({ messages });
const replyMessage0 = reply0.choices[0].message.content;

// Append the assistant's response and continue the conversation
messages.push({ role: "assistant", content: replyMessage0 });
messages.push({ role: "user", content: "Two more please!" });

// Second request (will reuse KV cache internally)
const reply1 = await engine.chat.completions.create({ messages });
```

Sources: [examples/multi-round-chat/src/multi_round_chat.ts:26-79](), [tests/multi_round_chat.test.ts:52-95]()

## Function Calling

The Chat Completion API supports function calling, allowing the model to invoke predefined functions:

```mermaid
sequenceDiagram
    participant Client
    participant API as "chat.completions.create()"
    participant Engine as "MLCEngine"
    participant Parser
    
    Client->>API: Request with tools defined
    API->>Engine: Process with tool definitions
    Engine->>Engine: Generate response
    Engine->>Parser: Extract tool calls
    Parser->>Engine: Formatted tool calls
    Engine->>Client: Response with tool_calls
    
    Client->>Client: Execute function
    Client->>API: New request with tool results
    API->>Engine: Continue conversation
    Engine->>Client: Final response
```

Example request with function calling:

```typescript
const request = {
  messages: [
    { role: "user", content: "What's the weather in San Francisco?" }
  ],
  tools: [
    {
      type: "function",
      function: {
        name: "get_current_weather",
        description: "Get the current weather in a location",
        parameters: {
          type: "object",
          properties: {
            location: {
              type: "string",
              description: "The city and state"
            },
            unit: { 
              type: "string", 
              enum: ["celsius", "fahrenheit"] 
            }
          },
          required: ["location"]
        }
      }
    }
  ]
}
```

Sources: [src/openai_api_protocols/chat_completion.ts:782-827](), [tests/function_calling.test.ts:310-414]()

## Advanced Features

### Deterministic Generation with Seed

The API supports deterministic generation with the `seed` parameter:

```typescript
const request = {
  messages: [
    { role: "user", content: "Write a creative Haiku about Pittsburgh" }
  ],
  n: 3,
  temperature: 1.2,
  seed: 42  // Ensures reproducible outputs
};

// Multiple calls with the same seed produce identical results
const reply1 = await engine.chat.completions.create(request);
const reply2 = await engine.chat.completions.create(request);
// reply1 and reply2 will generate the same content
```

Sources: [examples/seed-to-reproduce/src/seed.ts:27-60]()

### Structured Output with JSON Mode

You can request JSON-formatted responses using the `response_format` parameter:

```typescript
const request = {
  messages: [
    { role: "system", content: "You are a helpful assistant that outputs JSON." },
    { role: "user", content: "Generate a JSON object with name, age, and location." }
  ],
  response_format: { type: "json_object" }
};
```

Sources: [src/openai_api_protocols/chat_completion.ts:228-242]()

## Implementation Details

The Chat Completion API is implemented by the `chatCompletion` method in the `MLCEngine` class:

```mermaid
classDiagram
    class MLCEngine {
        +chat: API.Chat
        +loadedModelIdToPipeline: Map
        +loadedModelIdToChatConfig: Map
        +chatCompletion(request)
        -_generate(input, pipeline, config)
        -asyncGenerate(request, model, pipeline)
    }
    
    class LLMChatPipeline {
        +getMessage()
        +stopped()
        +prefill()
        +decode()
        +triggerStop()
        +getFinishReason()
    }
    
    class Chat {
        +completions: Completions
    }
    
    class Completions {
        +create(request)
    }
    
    MLCEngine --> Chat
    Chat --> Completions
    MLCEngine --> LLMChatPipeline
```

The implementation follows these main steps:

1. Request validation and parameter processing
2. Model selection and pipeline initialization
3. Token generation (streaming or non-streaming)
4. Response formatting and usage statistics

Sources: [src/engine.ts:760-928]()

### Error Handling

The API provides detailed error handling for common issues:

| Error Type | Description |
|------------|-------------|
| `ModelNotLoadedError` | Model not loaded before trying to complete request |
| `UnsupportedFieldsError` | Request contains unsupported fields |
| `StreamingCountError` | Cannot use `n > 1` with streaming |
| `MessageOrderError` | Incorrect message order (e.g., assistant message last) |
| `SystemMessageOrderError` | System message must be first |
| `DeviceLostError` | WebGPU device lost (often due to OOM) |

Sources: [src/error.ts:86-95](), [src/error.ts:106-118](), [src/error.ts:394-399](), [src/openai_api_protocols/chat_completion.ts:390-555]()

## Worker Integration

The Chat Completion API can be used with Web Workers and Service Workers for better performance:

```typescript
// Web Worker example
const engine = await webllm.CreateWebWorkerMLCEngine(
  new Worker(new URL("./worker.ts", import.meta.url), { type: "module" }),
  "Llama-3.1-8B-Instruct-q4f32_1-MLC"
);

// Usage is the same as the main thread
const response = await engine.chat.completions.create(request);
```

Sources: [examples/get-started-web-worker/src/main.ts:62-84](), [examples/service-worker/src/main.ts:80-115]()

## Performance Considerations

The Chat Completion API includes performance metrics in the usage statistics:

```typescript
{
  usage: {
    prompt_tokens: 25,
    completion_tokens: 16,
    total_tokens: 41,
    extra: {
      e2e_latency_s: 0.4,         // End-to-end latency
      prefill_tokens_per_s: 35.7,  // Initial processing speed
      decode_tokens_per_s: 8.5,    // Generation speed
      time_to_first_token_s: 0.7,  // Time until first token
      time_per_output_token_s: 0.12 // Average time per token
    }
  }
}
```

For multi-round conversations, the API optimizes performance by reusing the key-value cache, which significantly reduces the computational overhead of subsequent requests.

Sources: [src/openai_api_protocols/chat_completion.ts:909-957](), [src/engine.ts:892-918](), [src/engine.ts:691-739]()

## Comparison with OpenAI API

WebLLM's Chat Completion API closely follows the OpenAI API specification, making it straightforward to migrate existing applications. Key differences include:

1. Model loading is handled separately with `CreateMLCEngine()` or `engine.reload()`
2. Additional performance metrics in the `usage.extra` field
3. Browser-specific optimizations for WebGPU
4. Support for worker integrations (Web Worker, Service Worker)

This compatibility allows developers to leverage their existing knowledge while benefiting from the advantages of running models directly in the browser.

---

# Page: Text Completion API

# Text Completion API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/engine.ts](src/engine.ts)
- [src/error.ts](src/error.ts)
- [src/openai_api_protocols/chat_completion.ts](src/openai_api_protocols/chat_completion.ts)
- [src/openai_api_protocols/completion.ts](src/openai_api_protocols/completion.ts)
- [tests/openai_chat_completion.test.ts](tests/openai_chat_completion.test.ts)

</details>



The Text Completion API provides a straightforward interface for generating text from a single prompt using WebLLM. Unlike the [Chat Completion API](#4.1) which handles structured conversations with multiple messages and roles, the Text Completion API offers a simpler approach focused on completing a single text input. This API follows the OpenAI Completions API pattern, making it familiar for developers transitioning from other environments.

## API Overview

The Text Completion API is implemented as part of WebLLM's OpenAI-compatible API layer and is accessed through the `completions.create()` method on an MLCEngine instance.

```mermaid
graph TD
    subgraph "Client Application"
        Client["Client Application"] -->|"completions.create()"| API["OpenAI-Compatible API"]
    end
    
    subgraph "WebLLM Engine"
        API --> CompletionsClass["Completions Class"]
        CompletionsClass -->|"engine.completion()"| MLCEngine["MLCEngine"]
        MLCEngine -->|"non-streaming"| Generate["_generate()"]
        MLCEngine -->|"streaming"| AsyncGenerate["asyncGenerate()"]
        Generate --> Pipeline["LLMChatPipeline"]
        AsyncGenerate --> Pipeline
        Pipeline --> WebGPU["WebGPU Execution"]
    end
```

Sources: [src/engine.ts:939-1057](), [src/openai_api_protocols/completion.ts:32-51]()

## Request Format

The Text Completion API accepts a variety of parameters to control the generation process:

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | string | The text to complete |
| `max_tokens` | number | Maximum number of tokens to generate |
| `temperature` | number | Controls randomness (0-2) |
| `top_p` | number | Alternative to temperature for nucleus sampling |
| `n` | number | Number of completions to generate |
| `stream` | boolean | Whether to stream the response |
| `stop` | string[] | Sequences where generation should stop |
| `frequency_penalty` | number | Penalty for token frequency in text so far |
| `presence_penalty` | number | Penalty for token presence in text so far |
| `logit_bias` | object | Modify likelihood of specific tokens |
| `logprobs` | boolean | Return log probabilities of output tokens |
| `seed` | number | Seed for deterministic generation |
| `echo` | boolean | Echo the prompt in the response |
| `model` | string | ID of the model to use (if multiple loaded) |
| `ignore_eos` | boolean | Ignore EOS token and generate until max_tokens |

Example request:

```javascript
const response = await engine.completions.create({
  prompt: "Once upon a time in a land far away,",
  max_tokens: 50,
  temperature: 0.7,
  stream: false
});
```

Sources: [src/openai_api_protocols/completion.ts:62-200]()

## Response Format

The API returns different types based on the `stream` parameter:

### Non-streaming Response (stream=false)

Returns a complete `Completion` object:

```javascript
{
  id: "abc123...",                   // Unique identifier
  choices: [                         // Generated completions
    {
      text: "there lived a dragon...", // Generated text
      index: 0,                      // Choice index
      finish_reason: "stop",         // Why generation stopped
      logprobs: null                 // Log probabilities (if requested)
    }
  ],
  created: 1683022400,               // Timestamp
  model: "Llama-2-7b-chat-hf-q4f16_1-MLC", // Model used
  object: "text_completion",         // Object type
  usage: {                           // Token usage statistics
    completion_tokens: 50,
    prompt_tokens: 9,
    total_tokens: 59,
    extra: {
      e2e_latency_s: 0.75,
      prefill_tokens_per_s: 12.0,
      decode_tokens_per_s: 66.67,
      time_to_first_token_s: 0.08,
      time_per_output_token_s: 0.015
    }
  }
}
```

### Streaming Response (stream=true)

Returns an AsyncIterable of `Completion` chunks, each containing a portion of the generated text:

```javascript
{
  id: "abc123...",
  choices: [
    {
      text: "there ",                // Partial text
      index: 0,
      finish_reason: null            // null until final chunk
    }
  ],
  created: 1683022400,
  model: "Llama-2-7b-chat-hf-q4f16_1-MLC",
  object: "text_completion"
}
```

The final chunk indicates completion with a `finish_reason` value, and optionally includes usage statistics if requested.

Sources: [src/openai_api_protocols/completion.ts:254-313](), [src/engine.ts:569-584](), [src/engine.ts:666-680]()

## Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as Completions API
    participant Engine as MLCEngine
    participant Pipeline as LLMChatPipeline
    participant WebGPU

    Client->>API: completions.create(request)
    API->>Engine: completion(request)
    
    Engine->>Engine: getLLMStates(modelId)
    Engine->>Engine: Validate parameters
    Engine->>Engine: Acquire model lock
    
    alt stream=true
        Engine->>Engine: asyncGenerate()
        loop Until generation complete
            Engine->>Pipeline: prefill() (first token)
            Engine->>WebGPU: Compute logits
            Engine->>Pipeline: decode() (subsequent tokens)
            Engine->>Client: yield completion chunk
        end
    else stream=false
        Engine->>Engine: _generate()
        Engine->>Pipeline: prefill()
        loop Until stopped
            Engine->>WebGPU: Compute logits
            Engine->>Pipeline: decode()
        end
        Engine->>Client: return complete response
    end
    
    Engine->>Engine: Release model lock
```

Sources: [src/engine.ts:435-457](), [src/engine.ts:478-742](), [src/engine.ts:939-1057]()

## Implementation Details

### Component Architecture

```mermaid
graph TD
    subgraph "API Layer"
        API["engine.completions.create()"]
        CompletionsClass["Completions Class"]
    end
    
    subgraph "Engine Layer"
        MLCEngine["MLCEngine"]
        completion["completion() Method"]
        _generate["_generate() Method"]
        asyncGenerate["asyncGenerate() Method"]
    end
    
    subgraph "Pipeline Layer"
        LLMChatPipeline["LLMChatPipeline"]
        prefill["prefill() Method"]
        decode["decode() Method"]
        stopped["stopped() Method"]
        getMessage["getMessage() Method"]
    end
    
    API --> CompletionsClass
    CompletionsClass -->|"engine.completion()"| completion
    completion -->|"non-streaming"| _generate
    completion -->|"streaming"| asyncGenerate
    
    _generate --> prefill
    _generate --> decode
    _generate --> stopped
    _generate --> getMessage
    
    asyncGenerate --> prefill
    asyncGenerate --> decode
    asyncGenerate --> stopped
    asyncGenerate --> getMessage
```

The implementation of the Text Completion API involves several key components:

1. **API Layer**: The `Completions` class in `openai_api_protocols/completion.ts` provides the public interface.
2. **Engine Layer**: The `MLCEngine` class processes requests through its `completion()` method.
3. **Pipeline Layer**: The `LLMChatPipeline` handles the actual text generation process.

Sources: [src/engine.ts:105-142](), [src/openai_api_protocols/completion.ts:32-51]()

### Concurrency Management

The API uses a lock system to ensure that only one request is processed at a time for each loaded model:

```javascript
// Block wait until this pipeline finishes all previous requests
const lock = this.loadedModelIdToLock.get(selectedModelId)!;
await lock.acquire();

try {
  // Process request
} finally {
  await lock.release();
}
```

This prevents resource conflicts and ensures consistent behavior.

Sources: [src/engine.ts:971-972](), [src/engine.ts:926-928]()

## Usage Examples

### Non-streaming Example

```javascript
import * as webllm from "@mlc-ai/web-llm";

// Initialize the engine with a model
const engine = await webllm.CreateMLCEngine("Llama-2-7b-chat-hf-q4f16_1-MLC");

// Non-streaming completion
const completion = await engine.completions.create({
  prompt: "Explain how photosynthesis works:",
  max_tokens: 100,
  temperature: 0.7
});

console.log(completion.choices[0].text);
```

### Streaming Example

```javascript
import * as webllm from "@mlc-ai/web-llm";

// Initialize the engine with a model
const engine = await webllm.CreateMLCEngine("Llama-2-7b-chat-hf-q4f16_1-MLC");

// Streaming completion
const stream = await engine.completions.create({
  prompt: "Write a short story about a robot learning to paint:",
  max_tokens: 150,
  temperature: 0.8,
  stream: true
});

// Process the stream
for await (const chunk of stream) {
  if (chunk.choices[0]?.text) {
    process.stdout.write(chunk.choices[0].text);
  }
}
```

## Parameter Validation

The API validates request parameters before processing:

```mermaid
graph TD
    Start["Process Request"] --> CheckUnsupported["Check Unsupported Fields"]
    CheckUnsupported --> CheckStreaming["Check Streaming Parameters"]
    CheckStreaming --> CheckSeed["Validate Seed Type"]
    CheckSeed --> CheckStreamOptions["Check Stream Options"]
    CheckStreamOptions --> ValidRequest["Process Valid Request"]
    
    CheckUnsupported -->|"Invalid"| UnsupportedError["Throw UnsupportedFieldsError"]
    CheckStreaming -->|"n>1 with stream=true"| StreamingError["Throw StreamingCountError"]
    CheckSeed -->|"Not an integer"| SeedError["Throw SeedTypeError"]
    CheckStreamOptions -->|"Invalid"| OptionsError["Throw InvalidStreamOptionsError"]
```

Sources: [src/openai_api_protocols/completion.ts:329-363]()

## Error Handling

The API implements comprehensive error handling:

| Error | Description |
|-------|-------------|
| `ModelNotLoadedError` | No model loaded before request |
| `UnsupportedFieldsError` | Request contains unsupported fields |
| `StreamingCountError` | When streaming, `n` cannot be > 1 |
| `SeedTypeError` | `seed` must be an integer |
| `InvalidStreamOptionsError` | `stream_options` specified without `stream: true` |

Sources: [src/error.ts:86-95](), [src/error.ts:248-256](), [src/error.ts:394-398](), [src/error.ts:401-405](), [src/error.ts:453-457]()

## Performance Metrics

The API includes detailed performance metrics in the response:

```javascript
usage: {
  completion_tokens: 50,              // Tokens generated
  prompt_tokens: 9,                   // Tokens in the prompt
  total_tokens: 59,                   // Total tokens processed
  extra: {
    e2e_latency_s: 0.75,              // End-to-end latency in seconds
    prefill_tokens_per_s: 12.0,       // Prefill throughput
    decode_tokens_per_s: 66.67,       // Decoding throughput
    time_to_first_token_s: 0.08,      // Time to first token
    time_per_output_token_s: 0.015    // Average time per token
  }
}
```

These metrics help monitor and optimize the performance of text completion requests.

Sources: [src/engine.ts:1039-1049]()

## Differences from OpenAI API

While WebLLM's Text Completion API closely follows OpenAI's design, there are some key differences:

1. **Model Loading**: Models must be loaded explicitly with `CreateMLCEngine()` or `engine.reload()` before making API calls
2. **Unsupported Fields**: Some fields from OpenAI's API are not supported:
   - `suffix`
   - `user`
   - `best_of`
3. **Execution Environment**: WebLLM runs on WebGPU in the browser, while OpenAI's API runs on server-side infrastructure
4. **Performance Metrics**: WebLLM includes additional performance metrics in the response

Sources: [src/openai_api_protocols/completion.ts:317-321]()

## Conclusion

The Text Completion API provides a simple yet powerful interface for generating text from prompts in WebLLM. Its compatibility with the OpenAI Completions API makes it familiar for developers, while its integration with WebLLM's engine enables running language models directly in the browser using WebGPU.

---

# Page: Advanced Features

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

# Page: Function Calling

# Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/function-calling/function-calling-manual/package.json](examples/function-calling/function-calling-manual/package.json)
- [examples/function-calling/function-calling-openai/package.json](examples/function-calling/function-calling-openai/package.json)
- [src/support.ts](src/support.ts)
- [tests/function_calling.test.ts](tests/function_calling.test.ts)
- [tests/multi_round_chat.test.ts](tests/multi_round_chat.test.ts)
- [tests/util.test.ts](tests/util.test.ts)

</details>



This document describes the function calling feature in WebLLM, which allows language models to invoke JavaScript functions based on user input. Function calling enables models to interact with external systems, fetch data, and perform operations that extend beyond text generation capabilities.

For related features like structured output in JSON format, see [JSON Mode and Schema](#5.2).

## Overview

Function calling in WebLLM allows you to define functions that the language model can "call" during generation. The model identifies when to invoke a function based on user input, generates the appropriate arguments, and can incorporate the function's response in its final answer.

```mermaid
flowchart TD
    subgraph "User Input"
        A["User Query"]
    end
    
    subgraph "WebLLM Function Calling"
        B["Function Definitions"]
        C["Model Generation"]
        D["Function Call Parser"]
        E["Function Execution"]
        F["Result Integration"]
        
        B --> C
        A --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
    
    subgraph "Final Response"
        G["Complete Answer"]
    end
```

Sources: [src/support.ts:98-121](). [examples/function-calling/function-calling-openai/package.json:1-20](), [examples/function-calling/function-calling-manual/package.json:1-20]()

## Supported Models and Formats

WebLLM supports function calling with different model families, each with its own formatting requirements:

### Model-Specific Function Call Formats

```mermaid
flowchart TD
    A["Function Calling in WebLLM"]
    
    A --> B["Hermes-2-Pro Format"]
    A --> C["Llama 3.1 Format"]
    A --> D["Gorilla Format"]
    
    subgraph "Hermes-2-Pro"
        B --> B1["JSON Object Format"]
        B --> B2["Tool Call/Response in <tool_call></tool_call>"]
        B --> B3["Specific System Prompt"]
    end
    
    subgraph "Llama 3.1"
        C --> C1["<function>{...}</function> Format"]
        C --> C2["Tool Response in JSON Format"]
    end
    
    subgraph "Gorilla"
        D --> D1["Custom Message Template"]
        D --> D2["Use of Role Templates"]
    end
```

Sources: [src/support.ts:98-121](), [tests/function_calling.test.ts:18-217]()

### Hermes-2-Pro Format

Hermes-2-Pro models use a specific JSON schema for function calls with a specialized system prompt. The system prompt informs the model about the available functions and the expected output format:

```typescript
// From hermes2FunctionCallingSystemPrompt
You are a function calling AI model. You are 
provided with function signatures within <tools></tools> XML tags. You may call one or more functions 
to assist with the user query. Don't make assumptions about what values to plug into functions.
```

The function call schema follows this format:

```typescript
// From officialHermes2FunctionCallSchema
{"properties": {"arguments": {"title": "Arguments", "type": "object"}, "name": {"title": "Name", "type": "string"}}, "required": ["arguments", "name"], "title": "FunctionCall", "type": "object"}
```

Sources: [src/support.ts:98-121]()

### Llama 3.1 Format

Llama 3.1 uses XML tags for function calling:

```
<function>{"name": "function_name", "parameters": {"param1": "value1"}}</function>
```

And receives function results in a JSON format:

```
{"output": function_result}
```

Sources: [tests/function_calling.test.ts:306-414]()

## Implementation Architecture

WebLLM implements function calling through a series of components that process function definitions, format them for the model, parse the model's output, and handle function execution.

```mermaid
sequenceDiagram
    participant Client
    participant Engine as "MLCEngine"
    participant Chat as "ChatSystem"
    participant Parser as "Function Call Parser"
    participant Executor as "Function Executor"
    
    Client->>Engine: Define functions
    Client->>Engine: Send user message
    Engine->>Chat: Format conversation with functions
    Chat->>Engine: Generate response
    Engine->>Parser: Parse model output
    Parser->>Engine: Return structured function calls
    Engine->>Executor: Execute function calls
    Executor->>Engine: Return function results
    Engine->>Chat: Continue generation with results
    Chat->>Client: Return final response
```

Sources: [src/support.ts:129-204]()

## Using Function Calling

WebLLM provides two approaches to implement function calling:

### 1. OpenAI API-Compatible Approach

The OpenAI API-compatible approach uses the familiar `chatCompletion` interface:

```javascript
const completion = await engine.chatCompletion({
  model: "Hermes-2-Pro-Llama-3-8B-q4f16_1-MLC",
  messages: [
    { role: "user", content: "What's the weather in Paris?" }
  ],
  tools: [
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
              description: "The city and state, e.g. San Francisco, CA",
            },
            unit: { type: "string", enum: ["celsius", "fahrenheit"] }
          },
          required: ["location"]
        }
      }
    }
  ],
  tool_choice: "auto" // can be "auto", "none", or a specific function
});
```

Sources: [examples/function-calling/function-calling-openai/package.json:1-20]()

### 2. Manual Approach

The manual approach gives you more direct control over the conversation:

```javascript
const conversation = engine.createConversation();
conversation.use_function_calling = true;
conversation.function_string = JSON.stringify([
  {
    name: "get_weather",
    description: "Get the current weather in a location",
    parameters: {
      type: "object",
      properties: {
        location: { type: "string" },
        unit: { type: "string", enum: ["celsius", "fahrenheit"] }
      },
      required: ["location"]
    }
  }
]);

await conversation.appendUserMessage("What's the weather in Paris?");
const response = await engine.generate(conversation);
```

Sources: [examples/function-calling/function-calling-manual/package.json:1-20](), [tests/function_calling.test.ts:18-91]()

## Function Call Processing

```mermaid
flowchart TD
    A["Model Output"] --> B["getToolCallFromOutputMessage()"]
    
    B --> C{"Is JSON?"}
    C -->|No| D["ToolCallOutputParseError"]
    C -->|Yes| E{"Is Array?"}
    
    E -->|No| F["ToolCallOutputInvalidTypeError"]
    E -->|Yes| G["Process Each Tool Call"]
    
    G --> H{"Has name & args?"}
    H -->|No| I["ToolCallOutputMissingFieldsError"]
    H -->|Yes| J["Create Tool Call Objects"]
    
    J --> K{"Streaming?"}
    K -->|Yes| L["Return Streamed Format"]
    K -->|No| M["Return Complete Format"]
```

The `getToolCallFromOutputMessage` function handles parsing the model's JSON output into structured function calls:

1. Parses the output string as JSON
2. Verifies it's an array
3. Processes each tool call to extract the name and arguments
4. Returns the tool calls in the appropriate format based on whether streaming is enabled

Sources: [src/support.ts:129-204]()

## Tool Choice Options

WebLLM supports different modes for tool/function selection:

| Option | Description | Example |
|--------|-------------|---------|
| `"auto"` | Let the model decide whether to use functions | `tool_choice: "auto"` |
| `"none"` | Don't use function calling | `tool_choice: "none"` |
| Specific function | Force the model to use a specific function | `tool_choice: { type: "function", function: { name: "fn_name" } }` |

The `getFunctionCallUsage` utility determines how functions should be used based on these options.

Sources: [tests/function_calling.test.ts:94-217]()

## Error Handling

WebLLM provides specialized error types for function calling:

- `ToolCallOutputParseError`: When the output cannot be parsed as JSON
- `ToolCallOutputInvalidTypeError`: When the parsed output is not an array
- `ToolCallOutputMissingFieldsError`: When required fields (`name` or `arguments`) are missing

These errors help identify issues with the model's function calling output format.

Sources: [src/support.ts:10-17]()

## Multi-Turn Conversations with Function Calls

WebLLM supports multi-turn conversations that include function calls, allowing for complex interactions:

```mermaid
sequenceDiagram
    participant User
    participant Assistant
    participant Function as "Function/Tool"
    
    User->>Assistant: What's the weather in Paris?
    Assistant->>Function: get_weather(location="Paris")
    Function->>Assistant: {"temperature": 22.5, "conditions": "sunny"}
    Assistant->>User: It's currently 22.5°C and sunny in Paris.
    User->>Assistant: Send this info to my friend Tom
    Assistant->>Function: send_message(recipient="Tom", content="It's currently 22.5°C and sunny in Paris.")
    Function->>Assistant: {"status": "sent"}
    Assistant->>User: Message sent to Tom successfully.
```

Sources: [tests/function_calling.test.ts:220-304](), [tests/multi_round_chat.test.ts:1-241]()

## Implementation Details

### Constants and Schema Definitions

WebLLM defines constants for function calling schemas to ensure proper formatting for different models:

```typescript
// JSON schema for a single function call
export const officialHermes2FunctionCallSchema = `{"properties": {"arguments": {"title": "Arguments", "type": "object"}, "name": {"title": "Name", "type": "string"}}, "required": ["arguments", "name"], "title": "FunctionCall", "type": "object"}`;

// JSON schema for an array of function calls
export const officialHermes2FunctionCallSchemaArray = `{"type":"array","items":${officialHermes2FunctionCallSchema}}`;
```

Sources: [src/support.ts:98-111]()

### Parsing Tool Calls

The core function for parsing tool calls handles both streaming and non-streaming formats:

```typescript
export function getToolCallFromOutputMessage(
  outputMessage: string,
  isStreaming: boolean,
): Array<ChatCompletionMessageToolCall> | Array<ChatCompletionChunk.Choice.Delta.ToolCall> {
  // Parse JSON, validate format, extract function calls
  // ...
}
```

This function is responsible for:
1. Parsing the JSON output from the model
2. Validating the structure of the parsed output
3. Extracting function names and arguments
4. Formatting the result for either streaming or non-streaming response

Sources: [src/support.ts:129-204]()

## Conclusion

Function calling in WebLLM provides a powerful way to extend language models with external capabilities. By allowing models to invoke JavaScript functions, WebLLM enables applications to perform actions beyond text generation, such as retrieving data, interacting with external APIs, or manipulating the user interface.

The implementation supports different model formats, provides both OpenAI-compatible and manual approaches, and includes robust error handling to ensure reliable function calling.

---

# Page: JSON Mode and Schema

# JSON Mode and Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/json-mode/src/json_mode.ts](examples/json-mode/src/json_mode.ts)
- [examples/json-schema/src/json_schema.ts](examples/json-schema/src/json_schema.ts)

</details>



This document covers the JSON Mode and Schema capabilities in WebLLM, which allow developers to constrain model outputs to valid JSON format and optionally enforce specific JSON schemas. These features enable structured data extraction from language models, making them suitable for applications that require machine-readable outputs.

For information about related structured output capabilities, see [Function Calling](#5.1).

## Introduction to JSON Mode and Schema

JSON Mode and Schema provide two levels of control over structured outputs from WebLLM models:

1. **JSON Mode**: Ensures the model's response is a valid JSON object, without specifying the internal structure
2. **JSON Schema**: Extends JSON Mode by enforcing a specific schema (structure) that the JSON response must follow

These capabilities are particularly useful for:
- Building applications that parse model outputs programmatically
- Creating consistent data structures for downstream processing
- Reducing the need for error handling and fallbacks due to malformed responses
- Implementing tool use and function calling patterns

```mermaid
graph TB
    subgraph "JSON Output Control Methods"
        A["JSON Mode"] -->|"Extends"| B["JSON Schema"]
        C["EBNF Grammar"] -->|"Alternative to"| B
    end
    
    subgraph "Implementation"
        D["ResponseFormat Parameter"]
        E["ChatCompletionRequest"]
        F["MLCEngine"]
        
        E -->|"Contains"| D
        E -->|"Passed to"| F
    end
    
    A -.->|"Implemented via"| D
    B -.->|"Implemented via"| D
    C -.->|"Implemented via"| D
```

Sources: [examples/json-mode/src/json_mode.ts:35-35](), [examples/json-schema/src/json_schema.ts:64-66](), [examples/json-schema/src/json_schema.ts:137-141](), [examples/json-schema/src/json_schema.ts:269-273]()

## JSON Mode

JSON Mode is the simpler of the two features. It instructs the WebLLM model to generate a response that is syntactically valid JSON, without imposing constraints on the schema or content of that JSON.

### Implementation

JSON Mode is enabled by setting the `response_format` property in the `ChatCompletionRequest` to `{ type: "json_object" }`. This tells the model to generate valid JSON output.

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "ChatCompletionRequest" as R
    participant "MLCEngine" as E
    participant "Model" as M
    
    C->>R: "Create with response_format: {type: 'json_object'}"
    R->>E: "Pass request to engine.chatCompletion()"
    E->>M: "Generate with JSON constraints"
    M-->>E: "Return valid JSON response"
    E-->>C: "Return result to client"
```

Sources: [examples/json-mode/src/json_mode.ts:25-36]()

### Basic Example

The example below demonstrates how to use JSON Mode to request a model to introduce itself in JSON format:

```typescript
const request: webllm.ChatCompletionRequest = {
  stream: false,
  messages: [
    {
      role: "user",
      content: "Write a short JSON file introducing yourself.",
    },
  ],
  max_tokens: 128,
  response_format: { type: "json_object" } as webllm.ResponseFormat,
};

const reply = await engine.chatCompletion(request);
```

This will return a valid JSON object, potentially with fields like name, description, capabilities, etc., but without enforcing any specific structure.

Sources: [examples/json-mode/src/json_mode.ts:25-41]()

## JSON Schema

JSON Schema extends JSON Mode by enforcing a specific structure that the JSON output must follow. This provides greater control over the format and content of model responses.

### Schema Definition Methods

WebLLM supports multiple ways to define JSON schemas:

1. **JSON String**: Directly providing a schema as a JSON string
2. **TypeBox**: Using third-party libraries like TypeBox to create strongly-typed schemas
3. **EBNF Grammar**: Using Extended Backus-Naur Form grammar for more flexible constraints

```mermaid
graph LR
    subgraph "Schema Definition Methods"
        A["JSON String"] -->|"Used in"| D["response_format.schema"]
        B["TypeBox"] -->|"Used in"| D
        C["EBNF Grammar"] -->|"Used in"| E["response_format.grammar"]
    end
    
    subgraph "WebLLM Request"
        D -->|"Part of"| F["ChatCompletionRequest"]
        E -->|"Part of"| F
    end
```

Sources: [examples/json-schema/src/json_schema.ts:15-23](), [examples/json-schema/src/json_schema.ts:26-35](), [examples/json-schema/src/json_schema.ts:230-242]()

### Using JSON Schema String

The simplest approach is defining a schema directly as a JSON string:

```typescript
const schema = `{
  "properties": {
    "size": {"title": "Size", "type": "integer"}, 
    "is_accepted": {"title": "Is Accepted", "type": "boolean"}, 
    "num": {"title": "Num", "type": "number"}
  },
  "required": ["size", "is_accepted", "num"], 
  "title": "Schema", "type": "object"
}`;
```

Sources: [examples/json-schema/src/json_schema.ts:15-23]()

### Using TypeBox for Type-Safe Schemas

TypeBox allows creating schemas with TypeScript type safety:

```typescript
const T = Type.Object({
  size: Type.Integer(),
  is_accepted: Type.Boolean(),
  num: Type.Number(),
});
type T = Static<typeof T>;
const schema = JSON.stringify(T);
```

Sources: [examples/json-schema/src/json_schema.ts:26-32]()

### Complex Schema Example

For more complex data structures, you can define nested objects, enums, and other advanced schema features:

```typescript
const T = Type.Object({
  name: Type.String(),
  house: Type.Enum({
    Gryffindor: "Gryffindor",
    Hufflepuff: "Hufflepuff",
    Ravenclaw: "Ravenclaw",
    Slytherin: "Slytherin",
  }),
  // Additional fields...
  wand: Type.Object({
    wood: Type.String(),
    core: Type.String(),
    length: Type.Number(),
  }),
  alive: Type.Boolean(),
  patronus: Type.String(),
});
```

Sources: [examples/json-schema/src/json_schema.ts:78-106]()

### Using the Schema in a Request

Once defined, the schema is passed to the model via the `response_format` parameter:

```typescript
const request: webllm.ChatCompletionRequest = {
  stream: false,
  messages: [
    {
      role: "user",
      content: "Generate a JSON with specific fields...",
    },
  ],
  max_tokens: 128,
  response_format: {
    type: "json_object",
    schema: schema,
  } as webllm.ResponseFormat,
};
```

Sources: [examples/json-schema/src/json_schema.ts:52-67]()

## EBNF Grammar-Based JSON Generation

In addition to JSON Schema, WebLLM supports using Extended Backus-Naur Form (EBNF) grammar to define response formats. This approach provides even more flexibility for constraining outputs.

### Basic EBNF Grammar Example

```typescript
const jsonGrammarStr = String.raw`
root ::= basic_array | basic_object
basic_any ::= basic_number | basic_string | basic_boolean | basic_null | basic_array | basic_object
basic_integer ::= ("0" | "-"? [1-9] [0-9]*) ".0"?
basic_number ::= ("0" | "-"? [1-9] [0-9]*) ("." [0-9]+)? ([eE] [+-]? [0-9]+)?
basic_string ::= (([\"] basic_string_1 [\"]))
basic_string_1 ::= "" | [^"\\\x00-\x1F] basic_string_1 | "\\" escape basic_string_1
escape ::= ["\\/bfnrt] | "u" [A-Fa-f0-9] [A-Fa-f0-9] [A-Fa-f0-9] [A-Fa-f0-9]
basic_boolean ::= "true" | "false"
basic_null ::= "null"
basic_array ::= "[" ("" | ws basic_any (ws "," ws basic_any)*) ws "]"
basic_object ::= "{" ("" | ws basic_string ws ":" ws basic_any ( ws "," ws basic_string ws ":" ws basic_any)*) ws "}"
ws ::= [ \n\t]*
`;

const request: webllm.ChatCompletionRequest = {
  // ... other fields
  response_format: {
    type: "grammar",
    grammar: jsonGrammarStr,
  } as webllm.ResponseFormat,
};
```

Sources: [examples/json-schema/src/json_schema.ts:230-273]()

## Advanced Use Cases

### Function Calling with JSON Schema

JSON Schema can be used to implement function calling patterns by defining a schema that matches the expected function call format:

```typescript
const T = Type.Object({
  tool_calls: Type.Array(
    Type.Object({
      arguments: Type.Any(),
      name: Type.String(),
    }),
  ),
});
```

This can be combined with tool definitions to guide the model to make function calls:

```typescript
const tools: Array<webllm.ChatCompletionTool> = [
  {
    type: "function",
    function: {
      name: "get_current_weather",
      description: "Get the current weather in a given location",
      parameters: {
        type: "object",
        properties: {
          location: {
            type: "string",
            description: "The city and state, e.g. San Francisco, CA",
          },
          unit: { type: "string", enum: ["celsius", "fahrenheit"] },
        },
        required: ["location"],
      },
    },
  },
];
```

Sources: [examples/json-schema/src/json_schema.ts:151-182](), [examples/json-schema/src/json_schema.ts:196-222]()

### End-to-End Flow of JSON Schema Processing

```mermaid
flowchart TD
    A["Define Schema<br>using JSON string, TypeBox, or EBNF grammar"] --> B["Create ChatCompletionRequest<br>with response_format"]
    B --> C["Pass request to engine.chatCompletion()"]
    C --> D["Engine constrains model generation<br>to match schema/grammar"]
    D --> E["Model generates valid JSON<br>conforming to schema"]
    E --> F["Application receives structured data<br>ready for programmatic use"]
    
    subgraph "WebLLM Components"
        C
        D
        E
    end
    
    subgraph "Application Code"
        A
        B
        F
    end
```

Sources: [examples/json-schema/src/json_schema.ts:12-73](), [examples/json-schema/src/json_schema.ts:77-148]()

## Model Compatibility and Best Practices

### Model Compatibility

Most WebLLM models support JSON Mode and Schema, including:
- Llama-3.2-3B-Instruct
- Qwen2.5-1.5B-Instruct
- Phi-3.5-mini-instruct
- Hermes-2-Pro-Llama-3-8B

Sources: [examples/json-schema/src/json_schema.ts:41-44](), [examples/json-schema/src/json_schema.ts:115-117](), [examples/json-schema/src/json_schema.ts:188](), [examples/json-schema/src/json_schema.ts:250-252]()

### Best Practices

1. **Prompting Strategy**: Even with JSON Mode or Schema enabled, it's still helpful to explicitly instruct the model to generate JSON in your prompt. This can be done in either the user message or system prompt.

2. **Choose the Right Approach**:
   - Use JSON Mode when you need valid JSON but don't care about its exact structure
   - Use JSON Schema when you need to enforce a specific structure
   - Use EBNF Grammar for more complex constraints beyond what JSON Schema can express

3. **Testing**: Test your schema with different prompts to ensure the model can successfully generate valid outputs. Some complex schemas might be difficult for smaller models to follow.

4. **Streaming Considerations**: Both JSON Mode and Schema work with streaming, but be aware that parsing partial JSON during streaming might require special handling.

Sources: [examples/json-schema/src/json_schema.ts:50-52](), [examples/json-schema/src/json_schema.ts:124-126](), [examples/json-schema/src/json_schema.ts:258-260]()

## Summary

JSON Mode and Schema provide powerful capabilities for controlling the structure of model outputs in WebLLM. By constraining responses to valid JSON with optional schema validation, applications can reliably extract structured data from language models for programmatic use. These features can be combined with various prompting strategies and model configurations to enable advanced use cases like tool calling, data extraction, and structured knowledge representation.

---

# Page: Logit Processors

# Logit Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chrome-extension-webgpu-service-worker/src/background.ts](examples/chrome-extension-webgpu-service-worker/src/background.ts)
- [examples/get-started-web-worker/src/worker.ts](examples/get-started-web-worker/src/worker.ts)
- [examples/logit-processor/src/worker.ts](examples/logit-processor/src/worker.ts)
- [examples/service-worker/src/sw.ts](examples/service-worker/src/sw.ts)
- [examples/simple-chat-ts/src/worker.ts](examples/simple-chat-ts/src/worker.ts)
- [examples/simple-chat-upload/src/worker.ts](examples/simple-chat-upload/src/worker.ts)
- [src/support.ts](src/support.ts)
- [tests/util.test.ts](tests/util.test.ts)

</details>



## Introduction

Logit Processors in WebLLM provide a mechanism to customize token generation behavior in language models. They operate by modifying the raw logits (unnormalized prediction scores) produced by the model before token sampling occurs. This allows for fine-grained control over which tokens are more or less likely to be generated.

Sources: [examples/logit-processor/src/worker.ts:1-15]()

## Position in Token Generation Pipeline

In WebLLM's architecture, logit processors operate within the token generation process of the LLMChatPipeline. Based on the provided code, we can infer that logit processors fit into the pipeline as follows:

```mermaid
graph TD
    subgraph "Token Generation in LLMChatPipeline"
        Model["Language Model"] -->|"outputs"| RawLogits["Raw Logits (Float32Array)"]
        RawLogits -->|"processed by"| LogitProc["LogitProcessor.processLogits()"]
        LogitProc -->|"modified logits"| Softmax["applySoftmaxWithTemperature()"]
        Softmax -->|"creates"| Probs["Probability Distribution"]
        Probs -->|"input to"| GetTop["getTopProbs()"]
        GetTop -->|"returns"| TopTokens["Top Token Probabilities"]
        TopTokens -->|"used by"| Sample["sampleToken()"]
        Sample -->|"selects"| NextToken["Next Token"]
    end
```

The `getTopProbs` function in `src/support.ts` processes the probability distribution after softmax is applied, which occurs after logit processing:

```typescript
/**
 * Based on `p_prob` of size (vocabSize,) which becomes a distribution after calling
 * `applySoftmaxWithTemperature()`, sample `top_logprobs` top-probable tokens.
 *
 * @param num_top_probs: `top_logprobs` from ChatCompletionRequest
 * @param p_prob: `logitsOnCPUArray`, being a distribution after `applySoftmaxWithTemperature()`.
 *
 * @returns Arrays of (tokenID, prob) pairs, ranked from highest prob to least.
 */
export function getTopProbs(
  num_top_probs: number,
  p_prob: Float32Array,
): Array<[number, number]> {
  // Implementation details...
}
```

Sources: [src/support.ts:19-67]()

## Implementing a Custom Logit Processor

From the example in `examples/logit-processor/src/worker.ts`, we can observe the pattern for implementing and registering a custom logit processor:

```mermaid
graph TD
    subgraph "Custom Logit Processor Implementation"
        MLP["MyLogitProcessor Class"] -->|"implements"| LPI["webllm.LogitProcessor Interface"]
        MLP -->|"instantiated as"| MLPO["myLogitProcessor Object"]
        MLPO -->|"registered in"| Reg["logitProcessorRegistry Map"]
        Reg -->|"bound to model"| Model["phi-2-q4f32_1-MLC"]
        Reg -->|"set on"| Handler["WebWorkerMLCEngineHandler"]
    end
```

While the exact implementation of `MyLogitProcessor` isn't provided, based on the context and common patterns in natural language processing, a logit processor would likely implement an interface with a method to process logits. Here's what a hypothetical implementation might look like:

```typescript
// Hypothetical interface based on usage patterns
interface LogitProcessor {
  processLogits(logits: Float32Array): Float32Array;
}

// Example implementation that might block specific tokens
class TokenBlockerLogitProcessor implements LogitProcessor {
  private blockedTokenIds: Set<number>;
  
  constructor(tokenIdsToBlock: number[]) {
    this.blockedTokenIds = new Set(tokenIdsToBlock);
  }
  
  processLogits(logits: Float32Array): Float32Array {
    // Create a copy to avoid modifying the original
    const processedLogits = new Float32Array(logits);
    
    // Set very negative values for blocked tokens
    for (const tokenId of this.blockedTokenIds) {
      if (tokenId < processedLogits.length) {
        processedLogits[tokenId] = -1e10; // Effectively zero probability after softmax
      }
    }
    
    return processedLogits;
  }
}
```

The implementation follows these steps:

1. Create a class that implements the `LogitProcessor` interface
2. Instantiate your custom processor
3. Create a registry mapping model IDs to processor instances
4. Set the registry on the worker handler

Sources: [examples/logit-processor/src/worker.ts:1-15]()

## Integration with Worker Types

WebLLM supports different worker environments, and logit processors can be integrated with each:

```mermaid
graph LR
    subgraph "Worker Environment Integration"
        LP["LogitProcessor"] -->|"used with"| WW["WebWorkerMLCEngineHandler"]
        LP -->|"potentially used with"| SW["ServiceWorkerMLCEngineHandler"]
        LP -->|"potentially used with"| ESW["ExtensionServiceWorkerMLCEngineHandler"]
    end
```

While the example shows integration with `WebWorkerMLCEngineHandler`, the architecture suggests similar integration would be possible with service workers and extension service workers.

Sources: 
- [examples/logit-processor/src/worker.ts:11-12]()
- [examples/service-worker/src/sw.ts:1-8]()
- [examples/chrome-extension-webgpu-service-worker/src/background.ts:1-14]()

## Example Usage

Here's how to register a custom logit processor in a web worker context:

```typescript
// Import the WebLLM library and custom processor
import * as webllm from "@mlc-ai/web-llm";
import { MyLogitProcessor } from "./my_logit_processor";

// Create processor instance
const myLogitProcessor = new MyLogitProcessor();

// Create registry and register processor for specific model
const logitProcessorRegistry = new Map<string, webllm.LogitProcessor>();
logitProcessorRegistry.set("phi-2-q4f32_1-MLC", myLogitProcessor);

// Set registry on worker handler
const handler = new webllm.WebWorkerMLCEngineHandler();
handler.setLogitProcessorRegistry(logitProcessorRegistry);

// Hook up message handler
self.onmessage = (msg: MessageEvent) => {
  handler.onmessage(msg);
};
```

Sources: [examples/logit-processor/src/worker.ts:1-15]()

## Processing Token Probabilities

After logit processing and applying softmax, WebLLM uses the `getTopProbs` function to identify the most probable tokens:

```mermaid
graph TD
    subgraph "Token Probability Processing"
        Probs["p_prob: Probability Distribution"] -->|"input to"| GTP["getTopProbs(num_top_probs, p_prob)"]
        GTP -->|"calculates"| Ranked["Ranked Token Probabilities"]
        Ranked -->|"returns"| Result["Array<[tokenId, probability]>"]
    end
```

This function implements a selection algorithm to find the top `num_top_probs` tokens with the highest probabilities, which will then be used for sampling the next token or providing logprobs in the API response.

Sources: [src/support.ts:31-67](), [tests/util.test.ts:18-43]()

## Potential Use Cases

Common use cases for custom logit processors include:

1. **Token filtering**: Block specific tokens from being generated
2. **Custom repetition penalties**: Reduce the likelihood of repetitive text
3. **Guided generation**: Increase the probability of specific tokens
4. **Vocabulary restriction**: Limit generation to a subset of the full vocabulary
5. **Content moderation**: Implement custom filtering policies

Sources: Inferred from common NLP practices and the context provided in [examples/logit-processor/src/worker.ts:1-15]()

## Conclusion

Logit Processors provide a powerful extension point in WebLLM's token generation pipeline, allowing for custom manipulation of the token selection process. By implementing and registering custom processors, developers can create specialized text generation behaviors beyond what standard parameters like temperature and top_p provide.

For a practical example, refer to the implementation in `examples/logit-processor/src/worker.ts`.

---

# Page: Caching and Performance

# Caching and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache_util.ts](src/cache_util.ts)
- [utils/vram_requirements/src/vram_requirements.ts](utils/vram_requirements/src/vram_requirements.ts)

</details>



This page documents the caching mechanisms implemented in WebLLM and provides insights into performance considerations when running large language models in web browsers. We'll cover how WebLLM caches model data, how to manage the cache, and how to optimize performance.

## Caching Architecture

WebLLM implements a robust caching system to address several key challenges of running LLMs in browsers:

1. Reducing repeated downloads of large model files
2. Improving startup time for returning users
3. Managing limited browser storage efficiently

```mermaid
flowchart TD
    A["MLCEngine"] -->|"loads"| B["Model Files"]
    A -->|"loads"| C["WASM Library"]
    
    subgraph "Cache Manager"
        D["Cache Utility Functions"]
        E{{"Cache Type Selection"}}
        D <--> E
    end
    
    B -->|"stored in"| F["Browser Storage"]
    C -->|"stored in"| F
    
    E -->|"useIndexedDBCache=true"| G["IndexedDB Cache"]
    E -->|"useIndexedDBCache=false"| H["Cache API"]
    
    G --> F
    H --> F
    
    A <--> D
    
    I["ArtifactIndexedDBCache"] --> G
    J["ArtifactCache"] --> H
```

WebLLM caches several types of data:
- Model weights and parameters
- Tokenizer files (tokenizer.json or tokenizer.model)
- WASM binaries for model execution
- Chat configurations

Sources: [src/cache_util.ts:22-149](). The caching structure can be seen in functions like `hasModelInCache`, `deleteModelInCache`, and `asyncLoadTokenizer`.

## Cache Storage Options

WebLLM supports two browser storage mechanisms:

| Storage Type | Implementation | Best For | Size Limits |
|-------------|---------------|----------|------------|
| Cache API | `ArtifactCache` | Temporary storage | ~5-15% of disk space |
| IndexedDB | `ArtifactIndexedDBCache` | Persistent storage | ~50-60% of disk space |

The storage type is determined by the `useIndexedDBCache` flag in the application configuration:

```mermaid
flowchart LR
    A["AppConfig"] -->|"useIndexedDBCache = true"| B["IndexedDB Storage"]
    A -->|"useIndexedDBCache = false"| C["Cache API Storage"]
    
    B -->|"new ArtifactIndexedDBCache"| D["webllm/model"]
    B -->|"new ArtifactIndexedDBCache"| E["webllm/wasm"]
    B -->|"new ArtifactIndexedDBCache"| F["webllm/config"]
    
    C -->|"new ArtifactCache"| G["webllm/model"]
    C -->|"new ArtifactCache"| H["webllm/wasm"]
    C -->|"new ArtifactCache"| I["webllm/config"]
    
    subgraph "Cache Namespaces"
        D
        E
        F
        G
        H
        I
    end
```

Sources: [src/cache_util.ts:52-109]().

## Cache Management API

WebLLM provides utility functions for cache management in the `cache_util.ts` file:

### Checking Cache Status

```typescript
// Check if a model exists in cache
async function hasModelInCache(modelId: string, appConfig?: AppConfig): Promise<boolean>
```

This function verifies if the model with the specified ID is available in the cache, useful before attempting to load a model.

### Clearing Cache

```typescript
// Delete everything related to a model
async function deleteModelAllInfoInCache(modelId: string, appConfig?: AppConfig)

// Delete just the model weights
async function deleteModelInCache(modelId: string, appConfig?: AppConfig)

// Delete just the chat configuration
async function deleteChatConfigInCache(modelId: string, appConfig?: AppConfig)

// Delete just the WASM library
async function deleteModelWasmInCache(modelId: string, appConfig?: AppConfig)
```

These functions provide granular control over what gets removed from cache, which is useful for updating specific components without clearing everything.

Sources: [src/cache_util.ts:22-109]().

## Loading From Cache

The caching system automatically loads cached data when available. For example, when loading a tokenizer:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant LoadFunc as "asyncLoadTokenizer"
    participant Cache as "ModelCache"
    participant Remote as "Remote Server"
    
    App->>LoadFunc: Request tokenizer
    LoadFunc->>Cache: Check if in cache
    
    alt In Cache
        Cache->>LoadFunc: Return cached data
    else Not in Cache
        LoadFunc->>Remote: Fetch data
        Remote->>LoadFunc: Return data
        LoadFunc->>Cache: Store in cache
    end
    
    LoadFunc->>App: Return tokenizer
```

Sources: [src/cache_util.ts:119-149]().

## Performance Considerations

### VRAM Usage Breakdown

WebLLM's memory usage consists of three main components:

1. **Parameter Memory**: Storage for model weights and parameters
2. **Temporary Function Memory**: Working memory used during inference
3. **KV Cache Memory**: Memory for key-value cache during sequence generation

```mermaid
pie
    "Parameter Memory" : 70
    "Temporary Function Memory" : 15
    "KV Cache Memory" : 15
```

Sources: [utils/vram_requirements/src/vram_requirements.ts:65-103]().

### Memory Calculation

The total memory requirement for a model can be calculated as:

```
Total Memory = Parameter Bytes + Max Temporary Function Bytes + KV Cache Bytes
```

WebLLM includes utilities to calculate these requirements for different models, as seen in the `vram_requirements.ts` file.

```mermaid
flowchart TD
    A["Memory Requirement Analysis"] -->|"Load WASM"| B["Extract Metadata"]
    B --> C["Calculate Parameter Bytes"]
    B --> D["Find Max Temporary Function Bytes"]
    B --> E["Get KV Cache Bytes"]
    
    C --> F["Total Memory Requirement"]
    D --> F
    E --> F
    
    F -->|"Report"| G["MB per Model"]
```

Sources: [utils/vram_requirements/src/vram_requirements.ts:25-103]().

## Performance Optimization Tips

### 1. Choose the Appropriate Cache Strategy

- Use **IndexedDB** for applications where users might frequently return and use the same models
- Use **Cache API** for applications with limited use of models or where fresh models are preferred

### 2. Manage Model Size vs. Performance

Larger models generally provide better quality but consume more memory. Consider:

| Model Size | Typical Memory Usage | Browser Suitability |
|------------|---------------------|---------------------|
| Small (1-3B parameters) | 2-6 GB | Most modern browsers |
| Medium (7B parameters) | 8-12 GB | High-end devices only |
| Large (13B+ parameters) | 16+ GB | May exceed browser limits |

### 3. Optimize KV Cache Usage

The KV cache size grows linearly with the context length. For long conversations:

- Consider clearing the conversation periodically
- Summarize previous turns if needed

### 4. Worker Integration for UI Responsiveness

- Use Web Workers to move model execution off the main thread
- See [Web Worker Integration](#3.1) for more details

## Best Practices

1. **Pre-load models** when possible during idle time
2. **Monitor cache size** to avoid unexpected storage limits
3. **Provide feedback** to users during model loading
4. **Handle cache failures** gracefully by falling back to direct downloads
5. **Clear unnecessary models** from cache to optimize storage

Sources: [src/cache_util.ts:22-33](), [utils/vram_requirements/src/vram_requirements.ts:25-110]().

## Troubleshooting

### Common Issues

1. **Cache Storage Limits**: Browsers may evict cache data if storage limits are reached. Monitor available storage and prompt users to clear cache if needed.

2. **Failed Cache Loading**: Network interruptions during initial caching can lead to incomplete model files. The `deleteModelAllInfoInCache` function can help clear corrupted caches.

3. **Performance Degradation**: If the model becomes slower over time, check for memory leaks or consider implementing a cache rotation strategy.

By effectively utilizing WebLLM's caching mechanisms and following these performance optimization strategies, you can provide a responsive and efficient LLM experience directly in the browser.

---

# Page: Example Applications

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

# Page: Simple Chat Examples

# Simple Chat Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cache-usage/src/cache_usage.ts](examples/cache-usage/src/cache_usage.ts)
- [examples/get-started/README.md](examples/get-started/README.md)
- [examples/simple-chat-js/index.js](examples/simple-chat-js/index.js)
- [examples/simple-chat-ts/src/simple_chat.ts](examples/simple-chat-ts/src/simple_chat.ts)
- [examples/simple-chat-upload/src/simple_chat.ts](examples/simple-chat-upload/src/simple_chat.ts)

</details>



This document provides a detailed overview of the simple chat examples included in the WebLLM repository. These examples demonstrate how to build basic chat interfaces using WebLLM to run Large Language Models (LLMs) directly in web browsers. For more complex integration examples with other technologies, see [Integration Examples](#6.2).

## Overview of Simple Chat Examples

The WebLLM repository includes several simple chat examples that demonstrate different implementation approaches and patterns for creating chat applications. These examples show how to initialize the WebLLM engine, manage chat history, handle user input, and process model responses.

```mermaid
flowchart TD
    subgraph "Simple Chat Applications"
        A["User Interface (HTML)"] --> B["Chat UI Controller"]
        B --> C["MLCEngine"]
        C --> D["WebGPU"]
        
        B -- "User Messages" --> E["Chat History"]
        B -- "Model Loading" --> F["Model Selector"]
        B -- "UI Updates" --> G["Message Display"]
        
        C -- "Stream Responses" --> H["Chat Completion API"]
        H --> I["Token Generation"]
        I --> G
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [examples/simple-chat-ts/src/simple_chat.ts:12-336](), [examples/simple-chat-js/index.js:4-106]()

## TypeScript Implementation (simple-chat-ts)

The TypeScript implementation provides a structured, class-based approach to building a chat interface with WebLLM.

### Architecture

```mermaid
classDiagram
    class ChatUI {
        -uiChat: HTMLElement
        -uiChatInput: HTMLInputElement
        -uiChatInfoLabel: HTMLLabelElement
        -engine: MLCEngineInterface | WebWorkerMLCEngine
        -config: AppConfig
        -selectedModel: string
        -chatLoaded: boolean
        -requestInProgress: boolean
        -chatHistory: ChatCompletionMessageParam[]
        -chatRequestChain: Promise<void>
        +static CreateAsync(engine)
        -pushTask(task)
        -onGenerate()
        -onSelectChange(modelSelector)
        -onReset()
        -appendMessage(kind, text)
        -updateLastMessage(kind, text)
        -resetChatHistory()
        -asyncInitChat()
        -unloadChat()
        -asyncGenerate()
    }
    
    ChatUI --> MLCEngine: uses
    ChatUI --> WebWorkerMLCEngine: uses in worker mode
```

Sources: [examples/simple-chat-ts/src/simple_chat.ts:12-336]()

### Initialization Flow

The initialization process involves creating an MLCEngine instance, setting up the UI components, and checking device capabilities to determine which models can be safely loaded.

```mermaid
sequenceDiagram
    participant App
    participant ChatUI
    participant Engine as "MLCEngine/WebWorkerMLCEngine"
    participant UI as "HTML Elements"
    participant GPU as "WebGPU"
    
    App->>Engine: Create engine instance
    App->>ChatUI: ChatUI.CreateAsync(engine)
    ChatUI->>UI: Get UI elements
    ChatUI->>UI: Register event handlers
    ChatUI->>Engine: Check device capabilities
    Engine->>GPU: getMaxStorageBufferBindingSize()
    Engine->>GPU: getGPUVendor()
    GPU-->>Engine: Return capabilities
    Engine-->>ChatUI: Return capabilities
    ChatUI->>UI: Populate model selector
    ChatUI->>UI: Set initial model
    ChatUI-->>App: Return ChatUI instance
```

Sources: [examples/simple-chat-ts/src/simple_chat.ts:30-124]()

### Key Components

1. **MLCEngine and WebWorkerMLCEngine**:
   - Core engines that manage model loading and inference
   - `WebWorkerMLCEngine` runs the model in a separate thread for better UI responsiveness

2. **ChatUI Class**:
   - Manages the user interface and interaction with the engine
   - Handles chat history, message rendering, and response streaming
   - Implements a task queue (`chatRequestChain`) to serialize chat operations

3. **Task Queue Pattern**:
   - The `pushTask` method adds tasks to a sequential execution queue
   - Ensures that operations like generating responses, changing models, and resetting chat history don't interfere with each other

Sources: [examples/simple-chat-ts/src/simple_chat.ts:12-47](), [examples/simple-chat-ts/src/simple_chat.ts:131-174]()

### Message Generation Flow

The TypeScript example uses a streaming approach to generate and display model responses in real-time:

```mermaid
sequenceDiagram
    participant User
    participant ChatUI
    participant Engine as "MLCEngine"
    participant ChatAPI as "chat.completions.create()"
    
    User->>ChatUI: Enter message
    ChatUI->>ChatUI: pushTask(asyncGenerate)
    ChatUI->>ChatUI: asyncInitChat() if needed
    ChatUI->>ChatUI: appendMessage() for user input
    ChatUI->>ChatUI: appendMessage() for assistant (empty)
    ChatUI->>Engine: chat.completions.create()
    Engine->>ChatAPI: Stream generation
    loop For each token
        ChatAPI-->>ChatUI: Yield token chunk
        ChatUI->>ChatUI: updateLastMessage()
    end
    ChatAPI-->>ChatUI: Final message and usage stats
    ChatUI->>ChatUI: Update chat history
```

Sources: [examples/simple-chat-ts/src/simple_chat.ts:263-315]()

### Key Code Patterns

1. **Model Selection and Device Capability Detection**:
   ```typescript
   // Resource capability detection
   const androidMaxStorageBufferBindingSize = 1 << 27; // 128MB
   const mobileVendors = new Set<string>(["qualcomm", "arm"]);
   
   // Determine if device can handle larger models
   if ((gpuVendor.length != 0 && mobileVendors.has(gpuVendor)) ||
       maxStorageBufferBindingSize <= androidMaxStorageBufferBindingSize) {
     restrictModels = true;
   }
   ```

2. **Message Streaming with OpenAI-Compatible API**:
   ```typescript
   const completion = await this.engine.chat.completions.create({
     stream: true,
     messages: this.chatHistory,
     stream_options: { include_usage: true },
   });
   
   for await (const chunk of completion) {
     const curDelta = chunk.choices[0]?.delta.content;
     if (curDelta) {
       curMessage += curDelta;
     }
     this.updateLastMessage("left", curMessage);
     // Access usage statistics
     if (chunk.usage) {
       usage = chunk.usage;
     }
   }
   ```

Sources: [examples/simple-chat-ts/src/simple_chat.ts:53-75](), [examples/simple-chat-ts/src/simple_chat.ts:282-317]()

## JavaScript Implementation (simple-chat-js)

The JavaScript example provides a simpler implementation without using classes, making it easier to understand for developers who are more familiar with vanilla JavaScript.

### Architecture

```mermaid
flowchart TD
    A["HTML UI Elements"] --> B["Event Handlers"]
    B --> C["WebLLM Functions"]
    
    subgraph "WebLLM Functions"
        D["initializeWebLLMEngine()"]
        E["streamingGenerating()"]
    end
    
    subgraph "UI Functions"
        F["onMessageSend()"]
        G["appendMessage()"]
        H["updateLastMessage()"]
    end
    
    F --> E
    F --> G
    E --> H
    D --> MLCEngine["MLCEngine"]
```

Sources: [examples/simple-chat-js/index.js:1-151]()

### Key Implementation Differences

1. **Function-based approach** instead of class-based:
   - Separate functions for UI operations and WebLLM interactions
   - Global state for messages and model selection

2. **Simpler message handling**:
   - Direct DOM manipulation without intermediate message state tracking
   - No task queue pattern for handling multiple operations

3. **Engine initialization**:
   - On-demand model loading when user clicks "Download" button
   - No automatic resource detection for model restrictions

Sources: [examples/simple-chat-js/index.js:4-35](), [examples/simple-chat-js/index.js:136-147]()

### Message Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant UIHandlers as "UI Event Handlers"
    participant WebLLM as "WebLLM Functions"
    participant Engine as "MLCEngine"
    
    User->>UIHandlers: Click Send Button
    UIHandlers->>UIHandlers: onMessageSend()
    UIHandlers->>UIHandlers: Get user input
    UIHandlers->>UIHandlers: appendMessage() for user
    UIHandlers->>UIHandlers: appendMessage() for assistant (typing...)
    UIHandlers->>WebLLM: streamingGenerating(messages, callbacks)
    WebLLM->>Engine: chat.completions.create()
    loop For each token
        Engine-->>WebLLM: Yield token chunk
        WebLLM->>UIHandlers: onUpdate(curMessage)
        UIHandlers->>UIHandlers: updateLastMessage()
    end
    WebLLM->>UIHandlers: onFinish(finalMessage, usage)
    UIHandlers->>UIHandlers: Display usage statistics
```

Sources: [examples/simple-chat-js/index.js:36-106]()

### Key Code Patterns

1. **OpenAI-Compatible API Usage**:
   ```javascript
   const completion = await engine.chat.completions.create({
     stream: true,
     messages,
     stream_options: { include_usage: true },
   });
   ```

2. **Callback-based Streaming Approach**:
   ```javascript
   async function streamingGenerating(messages, onUpdate, onFinish, onError) {
     try {
       // ...stream code...
       for await (const chunk of completion) {
         // ...process chunk...
         onUpdate(curMessage);
       }
       // ...get final message...
       onFinish(finalMessage, usage);
     } catch (err) {
       onError(err);
     }
   }
   ```

Sources: [examples/simple-chat-js/index.js:36-60]()

## Additional Examples

### File Upload Example (simple-chat-upload)

The file upload example extends the TypeScript simple chat example to allow users to upload model files directly to the browser's cache:

```mermaid
flowchart TD
    A["User"] -->|"Upload Files"| B["Upload Handler"]
    B --> C{"useIndexedDBCache?"}
    C -->|"Yes"| D["IndexedDB Cache"]
    C -->|"No"| E["Cache API"]
    
    subgraph "File Processing"
        F["getFileType()"] --> G["Process by Type"]
        G --> H["WASM Libraries"]
        G --> I["Model Weights"]
        G --> J["Config Files"]
    end
    
    B --> F
```

Sources: [examples/simple-chat-upload/src/simple_chat.ts:332-434]()

Key features:
- Support for uploading model files directly to the browser
- Automatic file type detection based on file name patterns
- Support for both IndexedDB and Cache API storage
- Integration with the existing chat UI

### Cache Usage Example

The cache usage example demonstrates how to effectively work with WebLLM's caching mechanisms:

```mermaid
sequenceDiagram
    participant App
    participant Engine as "MLCEngine"
    participant Cache as "Cache System"
    
    App->>Engine: Create and initialize with model
    Engine->>Cache: Download and cache model
    App->>Engine: Send chat request
    Engine-->>App: Return response
    
    App->>Cache: Check model cache status
    Cache-->>App: Confirm model is cached
    
    App->>Engine: Reload model (from cache)
    Engine->>Cache: Load model from cache
    App->>Engine: Send another chat request
    Engine-->>App: Return response
    
    App->>Cache: Delete model from cache
    Cache-->>App: Confirm deletion
    
    App->>Engine: Reload model (redownload)
    Engine->>Cache: Download and cache model again
```

Sources: [examples/cache-usage/src/cache_usage.ts:1-79]()

Key features:
- Demonstrates toggling between IndexedDB and Cache API storage
- Shows how to check if a model is already cached
- Illustrates model reloading from cache for faster startup
- Shows how to clean up cached models when they're no longer needed

## Common Implementation Patterns

Across these examples, several common patterns emerge:

| Pattern | Description | Example Location |
|---------|-------------|------------------|
| Engine Initialization | Creating the MLCEngine and setting up progress callbacks | [simple-chat-ts:233-253](), [simple-chat-js:26-34]() |
| OpenAI-Compatible API | Using the chat.completions.create() interface with similar parameters | [simple-chat-ts:282-286](), [simple-chat-js:40-44]() |
| Stream Processing | Processing token-by-token responses with streaming | [simple-chat-ts:288-297](), [simple-chat-js:45-54]() |
| UI Updates | Updating the UI with generated text as it arrives | [simple-chat-ts:194-216](), [simple-chat-js:127-133]() |
| Task Queuing | Serializing operations to avoid conflicts | [simple-chat-ts:131-134]() |
| Device Capability Detection | Checking if a device can run specific models | [simple-chat-ts:53-75]() |

Sources: [examples/simple-chat-ts/src/simple_chat.ts:131-134](), [examples/simple-chat-ts/src/simple_chat.ts:233-253](), [examples/simple-chat-js/index.js:26-60]()

## Getting Started with Simple Chat Examples

To run the simple chat examples:

1. Navigate to the example directory (e.g., `examples/simple-chat-ts` or `examples/simple-chat-js`)
2. Install dependencies: `npm install`
3. Start the development server: `npm start`
4. Open the provided URL in your browser

The simplest way to create your own chat application with WebLLM is to:

1. Install the WebLLM package: `npm install @mlc-ai/web-llm`
2. Create an instance of `MLCEngine`
3. Set up a basic UI with input and output areas
4. Connect the UI to the engine using the chat.completions API

Sources: [examples/get-started/README.md:1-15]()

## Best Practices

1. **Use Web Workers for Complex Applications**:
   ```typescript
   const useWebWorker = appConfig.use_web_worker;
   let engine: webllm.MLCEngineInterface;
   
   if (useWebWorker) {
     engine = new webllm.WebWorkerMLCEngine(
       new Worker(new URL("./worker.ts", import.meta.url), { type: "module" }),
       { appConfig, logLevel: "INFO" },
     );
   } else {
     engine = new webllm.MLCEngine({ appConfig });
   }
   ```

2. **Check Device Capabilities**: Always check device capabilities before loading large models to prevent crashes on resource-constrained devices.

3. **Implement Task Queuing**: Use a task queue pattern to avoid conflicts when multiple operations are requested simultaneously.

4. **Show Progress During Initialization**: Always provide feedback during model initialization since downloading and loading models can take time.

5. **Use the OpenAI-Compatible API**: Leverage the familiar OpenAI-compatible interface for easy integration and consistency.

Sources: [examples/simple-chat-ts/src/simple_chat.ts:338-349]()

---

# Page: Integration Examples

# Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chrome-extension/src/manifest.json](examples/chrome-extension/src/manifest.json)
- [examples/chrome-extension/src/popup.ts](examples/chrome-extension/src/popup.ts)

</details>



This wiki page documents practical examples showing how to integrate WebLLM with various technologies and frameworks. It covers integration patterns with web frameworks, browsers extensions, and other technologies, demonstrating how to leverage WebLLM's capabilities in different environments. For basic chat examples, see [Simple Chat Examples](#6.1).

## Framework Integrations

WebLLM can be integrated with popular web frameworks to create sophisticated applications that leverage LLMs. The repository provides examples showing integration with Next.js and provides patterns that can be adapted to other frameworks.

### Next.js Integration

The Next.js integration example demonstrates how to use WebLLM in a server-side rendering environment. The key integration approach leverages dynamic imports and component-based architecture.

```mermaid
flowchart TD
    A["Next.js App"] --> B["WebLLM Integration"]
    B --> C["MLCEngine"]
    B --> D["ChatComponent"]
    D --> E["useWebLLM Hook"]
    E --> F["Model Loading"]
    E --> G["Chat State Management"]
    C --> H["WebGPU Access"]
    
    subgraph "Server Components"
        I["Server-Side Components"]
    end
    
    subgraph "Client Components"
        D
        J["Client-Side Rendering"]
    end
    
    A --> I
    A --> J
```

The Next.js integration demonstrates:
- Client-side only loading of WebLLM (to avoid server-side WebGPU issues)
- React hooks for WebLLM state management
- Progressive enhancement patterns

Sources: Repository structure diagram showing `examples/next-simple-chat/`

## Chrome Extension Integration

The Chrome extension example demonstrates how to integrate WebLLM directly into a browser extension. This allows running LLMs that can interact with web page content.

```mermaid
flowchart TD
    A["Chrome Extension"] --> B["popup.html/popup.ts"]
    A --> C["content.js"]
    B --> D["MLCEngine"]
    D --> E["WebGPU in Extension Context"]
    C --> F["Page Content Extraction"]
    F --> G["Context for LLM"]
    B --> H["UI Components"]
    H --> I["Query Input"]
    H --> J["Response Display"]
    H --> K["Model Selector"]
    
    D --> L["Engine.chat.completions.create()"]
    L --> M["Stream Response"]
    M --> J
```

The Chrome extension integrates WebLLM by:

1. Creating an `MLCEngine` instance in the extension's popup
2. Loading a model with progress reporting
3. Extracting content from the active tab to use as context
4. Streaming generated responses back to the UI

Key integration patterns include:

```
// Creating the MLCEngine instance
const engine: MLCEngineInterface = await CreateMLCEngine(selectedModel, {
  initProgressCallback: initProgressCallback,
});

// Using the chat completions API with streaming
const completion = await engine.chat.completions.create({
  stream: true,
  messages: chatHistory,
});
for await (const chunk of completion) {
  const curDelta = chunk.choices[0].delta.content;
  if (curDelta) {
    curMessage += curDelta;
  }
  updateAnswer(curMessage);
}
```

The extension manifest requires specific permissions and content security policies to allow WebGPU and WebAssembly execution:

```json
"content_security_policy": {
  "extension_pages": "style-src-elem 'self' https://cdnjs.cloudflare.com; font-src 'self' https://cdnjs.cloudflare.com; script-src 'self' 'wasm-unsafe-eval'; default-src 'self' data:; connect-src 'self' data: ..."
},
"permissions": ["storage", "tabs", "webNavigation", "activeTab", "scripting"]
```

Sources: [examples/chrome-extension/src/popup.ts:92-96](), [examples/chrome-extension/src/popup.ts:174-184](), [examples/chrome-extension/src/manifest.json:12-26]()

## Worker Integration Patterns

WebLLM supports running in different execution environments, including Web Workers and Service Workers. These integration patterns help improve application responsiveness by moving LLM computation off the main thread.

```mermaid
flowchart TD
    A["Application"] --> B{"Integration Pattern"}
    B -->|"Main Thread"| C["Direct MLCEngine"]
    B -->|"Background Thread"| D["WebWorker MLCEngine"]
    B -->|"Persistent Background"| E["ServiceWorker MLCEngine"]
    
    C --> F["UI Thread Computation"]
    D --> G["Background Thread Computation"]
    E --> H["Persistent Computation"]
    
    subgraph "Use Cases"
        I["Simple Apps"]
        J["Complex Web Apps"]
        K["PWAs/Extensions"]
    end
    
    C --> I
    D --> J
    E --> K
```

For detailed implementation of worker integrations, see [Web Worker Integration](#3.1) and [Service Worker Integration](#3.2).

Sources: Execution Environment Options diagram

## Framework-Specific Integration Patterns

Different frameworks require specific integration approaches to work effectively with WebLLM.

| Framework | Integration Pattern | Key Considerations |
|-----------|---------------------|-------------------|
| React     | React Hooks | Use `useEffect` for model loading, state management for chat |
| Next.js   | Client Components | Avoid server-side loading with `'use client'` directive |
| Vue       | Composition API | Use `ref` and `reactive` for reactive state |
| Angular   | Services | Create injectable services for WebLLM management |
| Svelte    | Stores | Use stores for reactive state management |

### Integration with Function Calling

WebLLM supports function calling, allowing LLMs to invoke JavaScript functions. This enables powerful integrations with APIs and services.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Engine as "MLCEngine"
    participant LLM as "LLM"
    participant Functions as "Function Registry"
    
    App->>Engine: Define Functions
    App->>Engine: chat.completions.create()
    Engine->>LLM: Generate Response
    LLM-->>Engine: function_call
    Engine->>Functions: Invoke Function
    Functions-->>Engine: Function Result
    Engine->>LLM: Continue with Function Result
    LLM-->>Engine: Final Response
    Engine-->>App: Return Response
```

For details on function calling integration, see [Function Calling](#5.1).

## Data Processing Integrations

WebLLM can be integrated with data processing pipelines, such as web scraping, content analysis, and data transformation.

```mermaid
flowchart TD
    A["Data Source"] --> B["Data Extraction"]
    B --> C["Data Processing"]
    C --> D["MLCEngine"]
    D --> E["Embedding Pipeline"]
    D --> F["Chat Pipeline"]
    E --> G["Vector DB"]
    F --> H["Analysis Results"]
    
    subgraph "WebLLM Integration"
        D
        E
        F
    end
```

The Chrome extension example demonstrates a simple data processing integration by:
1. Extracting content from web pages
2. Processing the content to make it suitable for LLM input
3. Using the processed content as context for the LLM

Sources: [examples/chrome-extension/src/popup.ts:290-299](), [examples/chrome-extension/src/popup.ts:161-169]()

## Performance Considerations for Integrations

When integrating WebLLM with other technologies, consider these performance optimization patterns:

1. **Worker Integration**: Use Web Workers for computation-heavy tasks to prevent UI freezing
2. **Progressive Loading**: Load models in stages, allowing UI interaction before model is fully loaded
3. **Streaming Responses**: Use streaming to display partial results as they're generated
4. **Caching**: Leverage browser cache for model weights and tokenizer files

For more details on performance optimization, see [Caching and Performance](#5.4).

## Summary of Integration Examples

The table below summarizes the key integration examples available in the WebLLM repository:

| Example | Location | Key Features |
|---------|----------|-------------|
| Next.js Simple Chat | examples/next-simple-chat/ | Server-side rendering, React integration |
| Chrome Extension | examples/chrome-extension/ | Browser extension, page content analysis |
| Function Calling | examples/function-calling/ | Integrating function calling capabilities |
| JSON Mode | examples/json-mode/ | Structured JSON output from LLMs |
| JSON Schema | examples/json-schema/ | Schema-validated JSON outputs |

These examples demonstrate different integration patterns that can be adapted to specific application requirements. Each example showcases different aspects of the WebLLM API and demonstrates best practices for integration.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-site.yaml](.github/workflows/build-site.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/_static/img/mlc-logo-with-text-landscape.svg](docs/_static/img/mlc-logo-with-text-landscape.svg)
- [docs/conf.py](docs/conf.py)
- [docs/developer/add_models.rst](docs/developer/add_models.rst)
- [docs/developer/building_from_source.rst](docs/developer/building_from_source.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/chrome-extension-webgpu-service-worker/package.json](examples/chrome-extension-webgpu-service-worker/package.json)
- [examples/chrome-extension/package.json](examples/chrome-extension/package.json)
- [examples/get-started/package.json](examples/get-started/package.json)
- [examples/logit-processor/package.json](examples/logit-processor/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/gh_deploy_site.sh](scripts/gh_deploy_site.sh)
- [scripts/local_deploy_site.sh](scripts/local_deploy_site.sh)
- [utils/vram_requirements/package.json](utils/vram_requirements/package.json)

</details>



This guide provides the essential information for developers who want to contribute to WebLLM or build their own applications using WebLLM's codebase. For information about using WebLLM as a library in your own projects, see [Basic Usage](#3).

## Setting Up the Development Environment

### Prerequisites

- Node.js and npm
- Git
- A browser that supports WebGPU (Chrome is recommended)

### Building from Source

```bash
# Clone the repository
git clone https://github.com/mlc-ai/web-llm.git
cd web-llm

# Install dependencies
npm install

# Build the project
npm run build
```

Sources: [docs/developer/building_from_source.rst](), [package.json:8-13]()

### Project Structure

```mermaid
graph TD
    subgraph "Core Library"
        A["src/"]
        A --> A1["engine.ts - MLCEngine implementation"]
        A --> A2["config.ts - Configuration system"]
        A --> A3["llm_chat.ts - LLM chat pipeline"]
        A --> A4["conversation.ts - Conversation manager"]
        A --> A5["web_worker.ts - Web worker integration"]
        A --> A6["service_worker.ts - Service worker integration"]
        A --> A7["embedding.ts - Embedding pipeline"]
    end
    
    subgraph "Examples"
        B["examples/"]
        B --> B1["simple-chat/"]
        B --> B2["get-started/"]
        B --> B3["next-simple-chat/"]
        B --> B4["chrome-extension/"]
        B --> B5["function-calling/"]
        B --> B6["json-mode/"]
    end
    
    subgraph "Development Tools"
        C["docs/ - Sphinx documentation"]
        D["tests/ - Jest test suite"]
        E["utils/ - Utility scripts"]
    end
```

Sources: [package.json:14-17]()

## Development Workflow

### Code Standards

WebLLM uses ESLint for code linting and Prettier for code formatting:

```bash
# Check code style
npm run lint

# Format code
npm run format
```

Sources: [package.json:9-13]()

### Running Tests

WebLLM uses Jest for unit testing:

```bash
npm test
```

Sources: [package.json:11]()

### Testing Your Changes

When making changes to the WebLLM codebase, you can test your modifications using any of the example applications:

1. Build the WebLLM library:
   ```bash
   npm run build
   ```

2. Modify the example's `package.json` to use your local build instead of the published package:
   ```json
   // Change this line in examples/<example>/package.json
   "dependencies": {
     "@mlc-ai/web-llm": "../.."  // Points to your local WebLLM build
   }
   ```

3. Install dependencies and start the example:
   ```bash
   cd examples/<example>
   npm install
   npm start
   ```

Sources: [docs/developer/building_from_source.rst:23-36]()

## Architecture Overview

### Core Components and Relationships

```mermaid
graph TD
    subgraph "Application Layer"
        Client["Client App"]
        Client --> API["OpenAI-Compatible API"]
    end
    
    subgraph "Core Engine Layer"
        API --> MLCEngine["MLCEngine"]
        MLCEngine --> ChatSystem["Chat System"]
        MLCEngine --> EmbeddingSystem["Embedding System"]
        MLCEngine --> Workers["Worker Integration"]
        
        ChatSystem --> Config["ChatConfig"]
        ChatSystem --> Conversation["Conversation"]
        ChatSystem --> Pipeline["LLMChatPipeline"]
        
        Workers --> WebWorker["WebWorkerMLCEngine"]
        Workers --> ServiceWorker["ServiceWorkerMLCEngine"]
    end
    
    subgraph "Execution Layer"
        MLCEngine --> Runtime["TVM.js Runtime"]
        Runtime --> WebGPU["WebGPU"]
        MLCEngine --> Tokenizers["Tokenizers"]
    end
```

Sources: [package.json:30-31](), [package.json:54-55]()

### Request Flow for Chat Completion

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "OpenAI API Layer"
    participant Engine as "MLCEngine"
    participant Config as "Configuration"
    participant Conversation as "Conversation"
    participant Pipeline as "LLMChatPipeline"
    participant WebGPU as "WebGPU"
    
    Client->>API: chat.completions.create()
    API->>Engine: chatCompletion()
    Engine->>Engine: getLLMStates()
    Engine->>Config: Get configuration
    Engine->>Conversation: Create conversation
    
    alt stream=true
        Engine->>Pipeline: asyncGenerate()
        loop Until generation complete
            Pipeline->>WebGPU: Compute logits
            Pipeline->>Pipeline: sampleToken()
            Pipeline-->>Client: yield token
        end
    else stream=false
        Engine->>Pipeline: _generate()
        loop Until completion
            Pipeline->>WebGPU: Compute logits
            Pipeline->>Pipeline: sampleToken()
        end
        Pipeline-->>Client: return complete response
    end
```

Sources: [package.json:30-31]()

## Key Development Tasks

### Adding a New Model

To add support for a new model in WebLLM, you need to:

1. Compile the model using MLC LLM
2. Add model configuration in the model registry
3. Implement tokenizer support if needed

For detailed instructions on compiling and adding custom models, refer to the [Adding Models](#7.1) documentation.

Sources: [docs/developer/add_models.rst]()

### Extending Worker Functionality

WebLLM supports different execution environments through workers:

```mermaid
graph TD
    subgraph "MLCEngine Implementations"
        MainThread["MainThreadMLCEngine"]
        WebWorker["WebWorkerMLCEngine"]
        ServiceWorker["ServiceWorkerMLCEngine"]
    end
    
    subgraph "Worker Files"
        MainThread --> EngineFile["src/engine.ts"]
        WebWorker --> WorkerFile["src/web_worker.ts"]
        ServiceWorker --> ServiceFile["src/service_worker.ts"]
    end
    
    subgraph "Usage Examples"
        EngineFile --> SimpleEx["examples/simple-chat"]
        WorkerFile --> ComplexEx["examples/next-simple-chat"] 
        ServiceFile --> ChromeEx["examples/chrome-extension"]
    end
```

Sources: [package.json:35-36]()

### Implementing Advanced Features

WebLLM supports advanced features such as:

- Function calling
- JSON mode
- Logit processors (for custom token generation logic)

Each of these features has an example implementation in the `examples/` directory.

## Working with Dependencies

WebLLM has the following key dependencies:

| Dependency | Purpose | Version |
|------------|---------|---------|
| @mlc-ai/web-runtime | TVM.js runtime for WebGPU execution | 0.18.0-dev2 |
| @mlc-ai/web-tokenizers | Tokenizer implementations | ^0.1.5 |
| @mlc-ai/web-xgrammar | Grammar support for structured generation | 0.1.0 |
| loglevel | Logging utility | ^1.9.1 |

Sources: [package.json:29-59]()

## Contributing to Documentation

WebLLM's documentation is built using Sphinx:

1. Install documentation dependencies:
   ```bash
   cd docs
   pip install -r requirements.txt
   ```

2. Build the documentation:
   ```bash
   make html
   ```

3. View the documentation in your browser:
   ```bash
   cd _build/html
   python -m http.server
   ```

Sources: [docs/README.md](), [docs/requirements.txt](), [docs/Makefile]()

## Deployment Workflow

### Building and Deploying the Documentation Site

The documentation site is automatically built and deployed through GitHub Actions:

```mermaid
graph TD
    Push["Push to main branch"] --> GHAction["GitHub Action: build-site.yaml"]
    GHAction --> BuildDocs["Build Sphinx docs"]
    GHAction --> BuildSite["Build Jekyll site"]
    BuildDocs --> Merge["Merge docs into site/_site"]
    BuildSite --> Merge
    Merge --> DeployGH["Deploy to GitHub Pages"]
```

Sources: [.github/workflows/build-site.yaml](), [scripts/gh_deploy_site.sh]()

### Releasing a New Version

To release a new version of WebLLM:

1. Update version in `package.json`
2. Run tests and build
3. Publish to npm

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Build fails | TypeScript errors | Check error messages and fix type issues |
| WebGPU not available | Browser doesn't support WebGPU | Use Chrome with WebGPU enabled |
| Model loading fails | Missing or corrupted model files | Check browser console for specific errors |
| Worker communication errors | CORS issues or worker initialization | Ensure proper CORS configuration in your web server |

## Contributing Guidelines

When contributing to WebLLM:

1. Fork the repository
2. Create a feature branch
3. Make your changes following code standards
4. Write tests for your changes
5. Submit a pull request

By following this developer guide, you should be equipped to contribute to the WebLLM project effectively or build custom applications using the WebLLM codebase.

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanup-index-js.sh](cleanup-index-js.sh)
- [examples/chrome-extension-webgpu-service-worker/package.json](examples/chrome-extension-webgpu-service-worker/package.json)
- [examples/chrome-extension/package.json](examples/chrome-extension/package.json)
- [examples/get-started/package.json](examples/get-started/package.json)
- [examples/logit-processor/package.json](examples/logit-processor/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/prep_deps.sh](scripts/prep_deps.sh)
- [src/embedding.ts](src/embedding.ts)
- [utils/vram_requirements/package.json](utils/vram_requirements/package.json)

</details>



This document provides detailed instructions for building WebLLM from source code. If you're looking for information on how to use the pre-built package as a dependency in your project, see [Getting Started](#1.2) instead.

## Prerequisites

Before building WebLLM from source, ensure you have the following tools installed:

- Node.js (v14 or later)
- npm (v6 or later) or yarn
- Git
- Emscripten (for TVM dependency compilation)

## Development Environment Setup

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Setup TVM Runtime"]
    C --> D["Build Library"]
    D --> E["Run Tests"]
    D --> F["Build Examples"]
    
    style A stroke-width:2px
    style D stroke-width:2px
```

Sources: [package.json:8-13](), [scripts/prep_deps.sh:1-22]()

### 1. Clone the Repository

```bash
git clone https://github.com/mlc-ai/web-llm.git
cd web-llm
```

## Build Process Overview

WebLLM uses Rollup for bundling and TypeScript for type checking. The build process consists of the following main steps:

```mermaid
flowchart TD
    TS["TypeScript Source Files"] --> TC["TypeScript Compiler"]
    TC --> RO["Rollup"]
    RO --> JS["JavaScript Bundle"]
    JS --> CP["Post-Processing Script"]
    CP --> FINAL["Final Library"]
    
    TVMSRC["TVM Source"] --> TVMBUILD["TVM Build Process"]
    TVMBUILD --> TVMJS["TVM.js Runtime"]
    TVMJS --> RO
    
    style TS stroke-width:2px
    style FINAL stroke-width:2px
    style TVMJS stroke-width:2px
```

Sources: [package.json:8-13](), [cleanup-index-js.sh:1-31]()

## Dependencies Management

WebLLM has two types of dependencies:

1. **Standard npm dependencies** - Managed through package.json
2. **TVM.js runtime** - Either built from source or used as a pre-built package

### Build Dependencies

| Dependency Type | Package | Purpose |
|-----------------|---------|---------|
| Runtime | loglevel | Logging utility |
| Development | @mlc-ai/web-runtime | TVM.js runtime for WebGPU |
| Development | @mlc-ai/web-tokenizers | Tokenizers for text processing |
| Development | @mlc-ai/web-xgrammar | Grammar support |
| Development | rollup and plugins | Bundle JavaScript code |
| Development | typescript | Type checking and compilation |
| Development | jest | Testing framework |
| Development | eslint, prettier | Code linting and formatting |

Sources: [package.json:29-59]()

## Building WebLLM

### 1. Setting up TVM Dependencies

The TVM runtime is a critical dependency of WebLLM. You have two options:

#### Option A: Use Pre-built TVM Package

For most users, using the pre-built TVM.js package is recommended:

```bash
npm install
```

This will use the version specified in package.json (`@mlc-ai/web-runtime: 0.18.0-dev2`).

#### Option B: Build TVM from Source

For advanced users or contributors who need to modify TVM:

```bash
# Run the prep_deps script
./scripts/prep_deps.sh
```

This script:
1. Checks if TVM source directory is specified
2. Clones TVM if not found
3. Builds TVM's web runtime
4. Creates a symbolic link to TVM source
5. Installs npm dependencies

Sources: [scripts/prep_deps.sh:1-22]()

### 2. Building the Library

Once dependencies are set up, build the WebLLM library:

```bash
npm run build
```

This command:
1. Runs Rollup to bundle the TypeScript code
2. Executes `cleanup-index-js.sh` to fix compatibility issues in the generated code

The build artifacts will be located in the `lib/` directory.

Sources: [package.json:8-13](), [cleanup-index-js.sh:1-31]()

## WebLLM Build Architecture

Below is a diagram showing how the various components of WebLLM fit together during the build process:

```mermaid
graph TD
    subgraph "Source Files"
        TS["TypeScript Source Files"]
        CONFIG["rollup.config.js"]
    end
    
    subgraph "Build Process"
        ROLLUP["Rollup Bundler"]
        TS --> ROLLUP
        CONFIG --> ROLLUP
        
        ROLLUP --> BUNDLE["Raw Bundle"]
        BUNDLE --> CLEANUP["cleanup-index-js.sh"]
        CLEANUP --> LIB["lib/index.js"]
    end
    
    subgraph "Dependencies"
        TVM["TVM.js Runtime"]
        TOKENIZERS["Web Tokenizers"]
        XGRAMMAR["Web Grammar"]
        
        TVM --> ROLLUP
        TOKENIZERS --> ROLLUP
        XGRAMMAR --> ROLLUP
    end
    
    LIB --> EXAMPLES["Example Applications"]
```

Sources: [package.json:8-13](), [cleanup-index-js.sh:1-31]()

## Bundle Post-Processing

The build process includes a post-processing step that fixes compatibility issues in the generated JavaScript bundle:

### Key Post-Processing Operations

1. **Worker Compatibility**: Removes `createRequire` imports to ensure compatibility with Web Workers and Chrome Extensions
2. **NextJS Compatibility**: Replaces file path references with dummy values
3. **Browser Compatibility**: Handles Node.js specific imports like `perf_hooks` and `ws`

These modifications are necessary because the bundle needs to run in various environments (browsers, workers, extensions) that have different restrictions.

Sources: [cleanup-index-js.sh:1-31]()

## Testing

After building, run the tests to verify everything works correctly:

```bash
npm test
```

This runs Jest tests to verify the functionality of WebLLM components.

Sources: [package.json:8-13]()

## Code Quality Tools

WebLLM uses several tools to maintain code quality:

```bash
# Run linter
npm run lint

# Format code
npm run format
```

## Building Example Applications

WebLLM includes several example applications in the `examples/` directory. Each example has its own package.json with build instructions.

### Simple Chat Example

```bash
cd examples/get-started
npm install
npm run build
```

Sources: [examples/get-started/package.json:1-20]()

### Chrome Extension Example

```bash
cd examples/chrome-extension
npm install
npm run build
```

Sources: [examples/chrome-extension/package.json:1-23]()

## Relationship Between Components

The following diagram shows how WebLLM components relate to each other:

```mermaid
graph TD
    subgraph "WebLLM Library"
        ENGINE["MLCEngine"]
        CHAT["Chat System"]
        EMBED["Embedding Pipeline"]
        WORKER["Worker Integration"]
    end
    
    subgraph "TVM Runtime"
        TVMJS["TVM.js Runtime"]
        WEBGPU["WebGPU Interface"]
        WASM["WASM Library"]
    end
    
    subgraph "Tokenizers"
        TOKENS["Web Tokenizers"]
    end
    
    ENGINE --> CHAT
    ENGINE --> EMBED
    ENGINE --> WORKER
    
    TVMJS --> ENGINE
    WEBGPU --> TVMJS
    WASM --> TVMJS
    
    TOKENS --> CHAT
    TOKENS --> EMBED
    
    EMBED --> MODEL["ML Model Execution"]
    CHAT --> MODEL
```

Sources: [src/embedding.ts:1-11](), [package.json:29-59]()

## Troubleshooting Common Build Issues

| Issue | Solution |
|-------|----------|
| TVM dependency errors | Try using the pre-built package instead of building from source |
| Rollup errors | Check Node.js version (should be v14+) |
| Post-processing script fails | Ensure you have proper permissions and Unix-like environment |
| Compatibility issues with examples | Check browser WebGPU support and enable flags if needed |

## Conclusion

Building WebLLM from source gives you flexibility to modify and extend the library for your needs. The process involves setting up dependencies (especially TVM.js), building the TypeScript source files, and applying post-processing fixes for various environments.

For most users who simply want to use WebLLM, installing the pre-built package is recommended. See [Getting Started](#1.2) for more information on that approach.

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-site.yaml](.github/workflows/build-site.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/_static/img/mlc-logo-with-text-landscape.svg](docs/_static/img/mlc-logo-with-text-landscape.svg)
- [docs/conf.py](docs/conf.py)
- [docs/developer/add_models.rst](docs/developer/add_models.rst)
- [docs/developer/building_from_source.rst](docs/developer/building_from_source.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)
- [scripts/gh_deploy_site.sh](scripts/gh_deploy_site.sh)
- [site/_includes/arrow.svg](site/_includes/arrow.svg)
- [site/_includes/github.svg](site/_includes/github.svg)
- [site/_includes/head.html](site/_includes/head.html)
- [site/_includes/hero.html](site/_includes/hero.html)
- [site/assets/css/hero.scss](site/assets/css/hero.scss)

</details>



This page provides a comprehensive guide to the WebLLM documentation system, including how it's structured, built, and deployed. The documentation serves as the primary reference for users and developers working with the WebLLM project.

For information about building the WebLLM project itself from source, see [Building from Source](#7.1).

## Documentation System Overview

The WebLLM documentation is built using a combination of two documentation systems:

1. **Sphinx** - A powerful documentation generator that converts reStructuredText (RST) files into HTML
2. **Jekyll** - A static site generator used for the WebLLM website

These systems work together to produce the complete documentation suite for WebLLM.

```mermaid
flowchart TD
    subgraph "Documentation Systems"
        sphinx["Sphinx Documentation"] 
        jekyll["Jekyll Website"]
    end

    subgraph "Source Files"
        rst["RST Files (.rst)"]
        md["Markdown Files (.md)"]
        html["HTML Templates"]
        css["CSS Styles"]
    end

    subgraph "Output"
        docs_html["HTML Documentation"]
        site_html["Static Website"]
        combined["Combined Site with Docs"]
    end

    rst --> sphinx
    sphinx --> docs_html
    
    md --> jekyll
    html --> jekyll
    css --> jekyll
    jekyll --> site_html
    
    docs_html --> combined
    site_html --> combined
    
    combined --> deploy["GitHub Pages Deployment"]
```

Sources: [docs/README.md:1-31](), [docs/conf.py:1-103](), [scripts/gh_deploy_site.sh:1-23]()

## Documentation Directory Structure

The WebLLM repository organizes documentation-related files into two primary directories:

1. **`docs/`** - Contains Sphinx documentation source files
2. **`site/`** - Contains the Jekyll website source files

Here's how these directories are structured:

```mermaid
flowchart TD
    root["Repository Root"]
    
    docs["docs/"]
    site["site/"]
    
    subgraph "Sphinx Documentation"
        index["index.rst - Main entry point"]
        user["user/ - User guides"]
        developer["developer/ - Developer guides"]
        static["_static/ - Static assets"]
        build["_build/ - Generated HTML"]
        conf["conf.py - Sphinx configuration"]
        make["Makefile - Build scripts"]
    end
    
    subgraph "Website"
        includes["_includes/ - HTML components"]
        assets["assets/ - Website assets"]
        css["assets/css/ - Stylesheets"]
        site_build["_site/ - Generated website"]
    end
    
    root --> docs
    root --> site
    
    docs --> index
    docs --> user
    docs --> developer
    docs --> static
    docs --> build
    docs --> conf
    docs --> make
    
    site --> includes
    site --> assets
    assets --> css
    site --> site_build
```

Sources: [docs/README.md:1-31](), [docs/index.rst:1-36](), [docs/conf.py:1-103]()

## Documentation Content Organization

The content in the WebLLM documentation is organized into two main sections as defined in `docs/index.rst`:

```mermaid
flowchart TD
    root["WebLLM Documentation"]
    
    user["User Guide"]
    dev["Developer Guide"]
    
    subgraph "User Guide Sections"
        get_started["Getting Started"]
        basic["Basic Usage"]
        advanced["Advanced Usage"]
        api_ref["API Reference"]
    end
    
    subgraph "Developer Guide Sections"
        building["Building from Source"]
        add_models["Adding Models"]
    end
    
    root --> user
    root --> dev
    
    user --> get_started
    user --> basic
    user --> advanced
    user --> api_ref
    
    dev --> building
    dev --> add_models
```

Sources: [docs/index.rst:1-36]()

## Building Documentation Locally

To build the documentation locally, follow these steps:

### Prerequisites

1. Python with pip
2. Ruby with Jekyll

### Installing Dependencies

For Sphinx documentation:

```bash
cd docs
pip3 install -r requirements.txt
```

For the Jekyll website:

```bash
gem install jekyll jekyll-remote-theme jekyll-sass-converter
```

### Building Sphinx Documentation

```bash
cd docs
make html
```

The generated HTML will be in the `_build/html` directory.

### Viewing Documentation Locally

After building the documentation, you can view it using a simple HTTP server:

```bash
cd docs/_build/html
python3 -m http.server
```

Then access it at `http://localhost:8000` in your web browser.

Sources: [docs/README.md:1-31](), [.github/workflows/build-site.yaml:17-29]()

## Documentation Deployment Process

The WebLLM documentation is automatically deployed to GitHub Pages when changes are pushed to the `main` branch. Here's how the deployment process works:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub Repository"
    participant Actions as "GitHub Actions"
    participant Pages as "GitHub Pages"
    
    Dev->>GitHub: Push to main branch
    GitHub->>Actions: Trigger build-site workflow
    
    Actions->>Actions: Install dependencies
    Actions->>Actions: Build Sphinx docs (make html)
    Actions->>Actions: Build Jekyll site (jekyll b)
    
    Note over Actions: Copy Sphinx HTML to Jekyll _site/docs
    
    Actions->>GitHub: Create gh-pages branch
    Actions->>GitHub: Commit built site
    GitHub->>Pages: Deploy to webllm.mlc.ai
```

The deployment script performs the following steps:

1. Builds the Sphinx documentation with `make html`
2. Builds the Jekyll site with `jekyll b`
3. Copies the Sphinx HTML output to the Jekyll site's `_site/docs` directory
4. Commits the combined site to the `gh-pages` branch
5. GitHub Pages then serves the content from this branch

Sources: [scripts/gh_deploy_site.sh:1-23](), [.github/workflows/build-site.yaml:1-38]()

## Documentation Configuration

### Sphinx Configuration

The Sphinx documentation is configured in `docs/conf.py`, which defines:

- Project information
- Theme settings (ReadTheDocs theme)
- Extensions used
- Header and footer content
- Links to related resources

Key configuration elements include:

| Configuration | Value |
|---------------|-------|
| Project | web-llm |
| Theme | sphinx_rtd_theme |
| Extensions | sphinx_tabs.tabs, sphinx_toolbox.collapse, sphinxcontrib.httpdomain, sphinx.ext.autodoc, sphinx.ext.napoleon |
| Version | 0.2.78 |

Sources: [docs/conf.py:1-103]()

## Contributing to Documentation

When contributing to the WebLLM documentation, follow these guidelines:

### File Formats

- Use `.rst` (reStructuredText) files for Sphinx documentation
- Use Markdown (`.md`) for simpler content when appropriate

### Adding New Documentation

1. Create new `.rst` files in the appropriate directory (`user/` or `developer/`)
2. Add the new file to the table of contents in `docs/index.rst`
3. Build locally to test your changes

### Documentation Style Guide

- Use clear, concise language
- Include code examples when explaining APIs
- Add cross-references to related documentation
- Add diagrams when explaining complex systems

### Building and Testing Changes

Always build and test documentation changes locally before submitting a pull request:

```bash
cd docs
make html
# Check for any warnings or errors in the output
python3 -m http.server -d _build/html
# Verify changes in browser
```

## Documentation Technology Stack

The documentation system uses several technologies that work together:

```mermaid
flowchart TD
    subgraph "Documentation Technologies"
        sphinx["Sphinx"]
        rtd["ReadTheDocs Theme"]
        jekyll["Jekyll"]
        actions["GitHub Actions"]
        pages["GitHub Pages"]
    end
    
    subgraph "Dependencies"
        python["Python"]
        pip["Pip Packages"]
        ruby["Ruby"]
        gems["Ruby Gems"]
    end
    
    python --> sphinx
    pip --> sphinx
    sphinx --> rtd
    
    ruby --> jekyll
    gems --> jekyll
    
    sphinx --> github["Build Process"]
    jekyll --> github
    github --> actions
    actions --> pages
    
    sphinx_ext["Sphinx Extensions"] --> sphinx
```

Sources: [docs/requirements.txt:1-9](), [.github/workflows/build-site.yaml:1-38](), [docs/conf.py:22-32]()

## Related Resources

The WebLLM documentation links to several related resources:

- WebLLM Chat: https://chat.webllm.ai/
- MLC Course: https://mlc.ai/
- MLC Blog: https://blog.mlc.ai/
- MLC LLM: https://llm.mlc.ai/

Sources: [docs/conf.py:75-82](), [site/_includes/hero.html:11-17]()