<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm-chat · page 5 LLM Integration · fetched 2026-11-18 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/client/api.ts](app/client/api.ts)
- [app/client/webllm.ts](app/client/webllm.ts)
- [app/store/chat.ts](app/store/chat.ts)

</details>



This document explains how the WebLLM Chat application integrates with Large Language Models (LLMs). It covers the client architecture, implementation details, message flow, and configuration options. For information about specific client implementations, see [WebLLM Client](#5.1) and [MLC-LLM API Client](#5.2).

## LLM Client Architecture

The system employs a common abstraction for LLM integrations while providing multiple concrete implementations. This architecture allows the chat application to work with both in-browser inference (via WebGPU) and remote API-based inference.

```mermaid
graph TD
    subgraph "Client Interface"
        LLMApi["LLMApi Abstract Class"]
    end
    
    subgraph "Implementations"
        WebLLMApi["WebLLMApi Class"]
        MLCLLMApi["MLC-LLM API Client"]
        
        LLMApi --> WebLLMApi
        LLMApi --> MLCLLMApi
    end
    
    subgraph "Runtime Engines"
        ServiceWorkerEngine["ServiceWorkerMLCEngine"]
        WebWorkerEngine["WebWorkerMLCEngine"]
        RemoteAPI["Remote API Endpoint"]
        
        WebLLMApi --> ServiceWorkerEngine
        WebLLMApi --> WebWorkerEngine
        MLCLLMApi --> RemoteAPI
    end
    
    subgraph "Application Integration"
        ChatStore["useChatStore"]
        
        ChatStore --> |"chat(options)"|LLMApi
    end
```

Sources: [app/client/api.ts:72-76](), [app/client/webllm.ts:36-42]()

## Common LLM Interface

All LLM clients implement the `LLMApi` abstract class which defines a unified interface for chat applications to interact with different LLM backends.

```mermaid
classDiagram
    class LLMApi {
        <<abstract>>
        +chat(options: ChatOptions): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~ModelRecord[] | Model[]~
    }
    
    class WebLLMApi {
        -llmConfig?: LLMConfig
        -initialized: boolean
        -webllm: WebLLMHandler
        +constructor(type, logLevel)
        -initModel(onUpdate?): Promise~void~
        +chat(options): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~ModelRecord[]~
    }
    
    LLMApi <|-- WebLLMApi
```

The key components of this interface include:

| Method | Description |
|--------|-------------|
| `chat(options)` | Processes chat messages and returns responses |
| `abort()` | Interrupts ongoing generation |
| `models()` | Returns a list of available models |

Sources: [app/client/api.ts:72-76]()

## Configuration Parameters

The LLM integration is configurable through the `LLMConfig` interface, which supports the following parameters:

| Parameter | Description |
|-----------|-------------|
| `model` | The model identifier to use |
| `cache` | Cache type: "none", "local_storage", or "index_db" |
| `temperature` | Controls randomness (0.0-1.0) |
| `context_window_size` | Maximum context length in tokens |
| `top_p` | Nucleus sampling threshold |
| `stream` | Whether to stream responses token by token |
| `presence_penalty` | Penalize repetition of topics |
| `frequency_penalty` | Penalize repetition of tokens |

Sources: [app/client/api.ts:27-36]()

## Message Flow

The following diagram illustrates the flow of a chat interaction from user input to LLM response:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI"
    participant Store as "useChatStore"
    participant LLM as "LLM Client (WebLLM/MLC-LLM)"
    participant Engine as "LLM Engine"
    
    User->>UI: Enter message
    UI->>Store: onUserInput(content, llm, images?)
    Store->>Store: Create user ChatMessage
    Store->>Store: Create initial bot ChatMessage
    Store->>Store: getMessagesWithMemory()
    Note right of Store: Combines system prompts, memory, and recent messages
    Store->>LLM: chat(messages, config)
    
    alt If model not initialized
        LLM->>Engine: initModel()
        Engine-->>LLM: Model initialized
    end
    
    LLM->>Engine: chatCompletion(messages)
    
    loop For each token
        Engine-->>LLM: Stream response token
        LLM-->>Store: Call onUpdate callback
        Store-->>UI: Update UI with partial response
    end
    
    Engine-->>LLM: Complete response
    LLM-->>Store: Call onFinish with final response
    Store->>Store: Update stats & summarize if needed
    Store-->>UI: Display final message
```

Sources: [app/store/chat.ts:283-387](), [app/client/webllm.ts:84-139]()

## Context Management

The WebLLM Chat application employs a sophisticated context management system to maximize the effective use of the LLM's context window:

```mermaid
graph TD
    subgraph "Message Context Construction"
        Input["User Input"] --> UserMessage["Format User Message"]
        UserMessage --> GetContext["getMessagesWithMemory()"]
        
        GetContext --> SystemPrompts["System Prompts"]
        GetContext --> LongTermMemory["Long-term Memory\n(Summarized History)"]
        GetContext --> Templates["Context Templates"]
        GetContext --> ShortTermMemory["Short-term Memory\n(Recent Messages)"]
        
        SystemPrompts --> CombinedContext["Combined Context"]
        LongTermMemory --> CombinedContext
        Templates --> CombinedContext
        ShortTermMemory --> CombinedContext
        
        CombinedContext --> TokenCount["Check Token Count"]
        TokenCount --> FinalContext["Final Context for LLM"]
    end
```

Key aspects of context management:

1. **System Prompts**: Default instructions for the model
2. **Long-term Memory**: Summarized history of older conversation parts
3. **Context Templates**: Customizable prompt templates
4. **Short-term Memory**: Most recent messages within token limits

Sources: [app/store/chat.ts:403-487]()

## Multimodal Content Support

The WebLLM Chat application supports multimodal inputs, allowing both text and images to be sent to compatible models:

```mermaid
graph TD
    subgraph "Content Types"
        TextContent["Text Content"]
        ImageContent["Image Content"]
    end
    
    subgraph "Message Construction"
        UserInput["User Input"] --> ContentType{"Has Images?"}
        ContentType -->|"No"| TextOnly["Text-only Message"]
        ContentType -->|"Yes"| MultimodalMsg["Multimodal Message"]
        
        TextContent --> TextOnly
        TextContent --> MultimodalMsg
        ImageContent --> MultimodalMsg
    end
    
    subgraph "Processing"
        TextOnly --> TextProcessing["Text Processing"]
        MultimodalMsg --> MultimodalProcessing["Multimodal Processing"]
    end
    
    TextProcessing --> LLMRequest["LLM Request"]
    MultimodalProcessing --> LLMRequest
```

The `RequestMessage` interface supports both text-only content (as a string) and multimodal content (as an array of content objects):

| Content Type | Structure |
|--------------|-----------|
| Text | Simple string |
| Multimodal | Array of objects with `type`, `text`, or `image_url` properties |

Sources: [app/client/api.ts:10-25](), [app/store/chat.ts:291-316]()

## Chat Interaction Implementation

The core implementation of LLM interaction is in the `onUserInput` method of the `useChatStore`, which handles:

1. Processing user input with templates
2. Creating message objects
3. Building context with memory management
4. Making LLM requests
5. Handling streaming responses

Sources: [app/store/chat.ts:283-387]()

## WebLLM-specific Implementation

The `WebLLMApi` class implements local in-browser inference using WebGPU through two possible engine types:

1. **ServiceWorkerMLCEngine**: Runs in a service worker for better isolation
2. **WebWorkerMLCEngine**: Runs in a web worker as an alternative implementation

Key methods include:
- `initModel`: Loads and initializes the model
- `chat`: Processes chat requests and handles responses
- `chatCompletion`: Manages the actual completion request to the engine

Sources: [app/client/webllm.ts:73-224]()

## Integration with Chat Store

The chat store interacts with LLM clients through these key methods:

| Method | Purpose |
|--------|---------|
| `onUserInput` | Processes user input and sends to LLM |
| `getMessagesWithMemory` | Builds context for LLM requests |
| `summarizeSession` | Creates memory summaries for long conversations |
| `stopStreaming` | Aborts ongoing generations |

This integration allows the application to maintain conversation state independently of the specific LLM client implementation.

Sources: [app/store/chat.ts:283-387](), [app/store/chat.ts:403-487](), [app/store/chat.ts:508-634]()

---

