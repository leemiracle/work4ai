<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm · page 2 Core Components · fetched 2026-11-18 -->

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

