<!-- source: DeepWiki mcp.deepwiki.com · repo wong2/chatgpt-google-extension · page 3 Provider System · fetched 2026-11-19 -->

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.ts](src/background/index.ts)
- [src/background/providers/chatgpt.ts](src/background/providers/chatgpt.ts)
- [src/background/providers/openai.ts](src/background/providers/openai.ts)
- [src/background/types.ts](src/background/types.ts)

</details>



The Provider System is the abstraction layer in the ChatGPT for Google extension that interfaces with different AI services. It defines a common interface for various AI providers and implements provider-specific logic for communicating with external AI services like ChatGPT web application and OpenAI API.

For information about the background service that manages these providers, see [Background Service](#2.1). For details on specific providers, see [ChatGPT Provider](#3.1) and [OpenAI API Provider](#3.2).

## Provider Interface Architecture

The provider system is built on a simple, extensible interface that standardizes how the extension communicates with different AI systems.

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +generateAnswer(params: GenerateAnswerParams): Promise~{cleanup?: () => void}~
    }
    
    class GenerateAnswerParams {
        +prompt: string
        +onEvent: (event: Event) => void
        +signal?: AbortSignal
    }
    
    class Event {
        <<type>>
        +type: "answer" | "done"
        +data?: Answer
    }
    
    class ChatGPTProvider {
        -token: string
        +constructor(token: string)
        -fetchModels(): Promise~ModelInfo[]~
        -getModelName(): Promise~string~
        +generateAnswer(params: GenerateAnswerParams): Promise~{cleanup?: () => void}~
    }
    
    class OpenAIProvider {
        -token: string
        -model: string
        +constructor(token: string, model: string)
        -buildPrompt(prompt: string): string
        +generateAnswer(params: GenerateAnswerParams): Promise~{cleanup?: () => void}~
    }
    
    Provider <|.. ChatGPTProvider
    Provider <|.. OpenAIProvider
    Provider -- GenerateAnswerParams
    GenerateAnswerParams -- Event
```

**Provider Interface Diagram: Key components of the Provider System**

Sources: [src/background/types.ts:18-20](), [src/background/providers/chatgpt.ts:49-135](), [src/background/providers/openai.ts:4-62]()

## Provider Interface Definition

The Provider interface is defined in `types.ts` and specifies a single method that all provider implementations must implement:

```typescript
export interface Provider {
  generateAnswer(params: GenerateAnswerParams): Promise<{ cleanup?: () => void }>
}
```

This interface accepts a `GenerateAnswerParams` object containing:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | string | The user's question or search query |
| onEvent | function | Callback for receiving answer chunks and completion events |
| signal | AbortSignal (optional) | Signal for canceling the request |

The interface returns a Promise that resolves to an object with an optional cleanup function that can perform any necessary post-generation cleanup.

Sources: [src/background/types.ts:12-20]()

## Provider Implementations

The extension implements two primary providers:

### ChatGPT Provider

The `ChatGPTProvider` communicates with the ChatGPT web application, handling authentication, streaming responses, and conversation management.

```mermaid
sequenceDiagram
    participant Background as "Background Service"
    participant ChatGPTProvider
    participant ChatGPTAPI as "ChatGPT Web API"
    
    Background->>ChatGPTProvider: new ChatGPTProvider(token)
    Background->>ChatGPTProvider: generateAnswer({prompt, onEvent, signal})
    
    ChatGPTProvider->>ChatGPTAPI: fetchModels()
    ChatGPTAPI-->>ChatGPTProvider: models[]
    
    ChatGPTProvider->>ChatGPTAPI: POST /backend-api/conversation
    Note right of ChatGPTProvider: Stream response using fetchSSE
    
    loop For each response chunk
        ChatGPTAPI-->>ChatGPTProvider: SSE message
        ChatGPTProvider-->>Background: onEvent({type: "answer", data})
    end
    
    ChatGPTAPI-->>ChatGPTProvider: [DONE]
    ChatGPTProvider-->>Background: onEvent({type: "done"})
    ChatGPTProvider->>ChatGPTAPI: Set conversation invisible (cleanup)
```

**ChatGPT Provider Interaction Flow**

Sources: [src/background/providers/chatgpt.ts:49-135]()

Key features of the ChatGPT Provider:
- Uses authentication token to communicate with ChatGPT's backend API
- Fetches available models dynamically
- Streams responses using Server-Sent Events (SSE)
- Handles conversation cleanup by hiding used conversations
- Provides feedback mechanism for user responses

### OpenAI Provider

The `OpenAIProvider` communicates directly with the OpenAI API, supporting various models and handling prompt formatting based on the selected model.

```mermaid
sequenceDiagram
    participant Background as "Background Service"
    participant OpenAIProvider
    participant OpenAIAPI as "OpenAI API"
    
    Background->>OpenAIProvider: new OpenAIProvider(token, model)
    Background->>OpenAIProvider: generateAnswer({prompt, onEvent, signal})
    
    OpenAIProvider->>OpenAIProvider: buildPrompt(prompt)
    Note right of OpenAIProvider: Format prompt based on model
    
    OpenAIProvider->>OpenAIAPI: POST /v1/completions
    Note right of OpenAIProvider: Stream response using fetchSSE
    
    loop For each response chunk
        OpenAIAPI-->>OpenAIProvider: SSE message
        OpenAIProvider->>OpenAIProvider: Accumulate result
        OpenAIProvider-->>Background: onEvent({type: "answer", data})
    end
    
    OpenAIAPI-->>OpenAIProvider: [DONE]
    OpenAIProvider-->>Background: onEvent({type: "done"})
```

**OpenAI Provider Interaction Flow**

Sources: [src/background/providers/openai.ts:4-62]()

Key features of the OpenAI Provider:
- Uses API key for authentication
- Supports different OpenAI models
- Formats prompts differently based on the model type
- Accumulates response chunks to provide the complete answer
- Streams responses using Server-Sent Events (SSE)

## Provider Selection and Initialization

The background service determines which provider to use based on user configuration settings.

```mermaid
flowchart TD
    A["Background Service"] --> B{"Provider Type?"}
    B -->|"ProviderType.ChatGPT"| C["Get ChatGPT Access Token"]
    B -->|"ProviderType.GPT3"| D["Get API Key and Model"]
    C --> E["new ChatGPTProvider(token)"]
    D --> F["new OpenAIProvider(apiKey, model)"]
    E --> G["provider.generateAnswer()"]
    F --> G
    G --> H["Stream Results to Port"]
```

**Provider Selection and Initialization Flow**

Sources: [src/background/index.ts:7-38]()

The provider selection code in `background/index.ts` follows this logic:

```typescript
// Pseudocode based on actual implementation
async function generateAnswers(port, question) {
  const providerConfigs = await getProviderConfigs()
  
  let provider: Provider
  if (providerConfigs.provider === ProviderType.ChatGPT) {
    const token = await getChatGPTAccessToken()
    provider = new ChatGPTProvider(token)
  } else if (providerConfigs.provider === ProviderType.GPT3) {
    const { apiKey, model } = providerConfigs.configs[ProviderType.GPT3]
    provider = new OpenAIProvider(apiKey, model)
  } else {
    throw new Error(`Unknown provider ${providerConfigs.provider}`)
  }
  
  // Use the selected provider
  const { cleanup } = await provider.generateAnswer({
    prompt: question,
    signal: controller.signal,
    onEvent(event) {
      // Handle events and send to port
    },
  })
}
```

Sources: [src/background/index.ts:7-38]()

## Message Flow and Error Handling

The provider system implements a consistent pattern for message flow and error handling:

```mermaid
sequenceDiagram
    participant CS as "Content Script"
    participant BS as "Background Service"
    participant Provider as "Provider (ChatGPT/OpenAI)"
    participant API as "External API"

    CS->>BS: Connect (Runtime.Port)
    CS->>BS: Send Message (question)
    
    BS->>BS: Select Provider
    BS->>Provider: generateAnswer(params)
    
    Provider->>API: API Request with Signal
    
    Note over BS,Provider: AbortController for cancellation
    
    loop For each response chunk
        API-->>Provider: SSE Message
        Provider-->>BS: onEvent({type: "answer", data})
        BS-->>CS: Port.postMessage(data)
    end
    
    API-->>Provider: [DONE]
    Provider-->>BS: onEvent({type: "done"})
    BS-->>CS: Port.postMessage({event: "DONE"})
    
    alt Connection closed
        CS->>BS: Port Disconnected
        BS->>Provider: controller.abort()
        Provider->>API: Cancel Request
        Provider->>Provider: cleanup()
    end
    
    alt Error occurs
        Provider-->>BS: Throw Error
        BS-->>CS: Port.postMessage({error: message})
    end
```

**Provider Message Flow and Error Handling**

Sources: [src/background/index.ts:7-50]()

Key aspects of the message flow:
- Communication happens through a `Port` connection
- An `AbortController` manages request cancellation
- Response streaming is handled via onEvent callbacks
- Errors are caught and sent back to the content script
- Cleanup functions ensure proper resource management

## Integration with Background Service

The provider system is tightly integrated with the extension's background service, which acts as the coordinator between user interfaces and AI providers.

```mermaid
flowchart TD
    subgraph "Content Script"
        CS["ChatGPTQuery Component"]
    end
    
    subgraph "Background Service"
        BS["Message Handler"]
        PC["Provider Configuration"]
        PS["Provider Selection"]
    end
    
    subgraph "Provider System"
        PI["Provider Interface"]
        CP["ChatGPTProvider"]
        OP["OpenAIProvider"]
        
        PI -.-> CP
        PI -.-> OP
    end
    
    subgraph "External Services"
        CGW["ChatGPT Web API"]
        OAI["OpenAI API"]
    end
    
    CS <--> BS
    BS --> PC
    PC --> PS
    PS --> PI
    CP <--> CGW
    OP <--> OAI
```

**Provider System Integration**

Sources: [src/background/index.ts:7-67](), [src/background/providers/chatgpt.ts:49-135](), [src/background/providers/openai.ts:4-62]()

The background service manages:
- Message handling from content scripts
- Provider configuration retrieval
- Provider selection and initialization
- Response forwarding back to content scripts
- Error handling and cleanup

## Summary

The Provider System in the ChatGPT for Google extension implements a clean abstraction layer that enables:

1. A consistent interface for different AI service providers
2. Streamlined response handling through a standardized event system
3. Proper resource management with cleanup functions
4. Effective error handling
5. Easy extensibility for adding new providers in the future

By separating the provider interface from specific implementations, the extension can support multiple AI backends while maintaining a consistent user experience.

Sources: [src/background/types.ts:18-20](), [src/background/providers/chatgpt.ts:49-135](), [src/background/providers/openai.ts:4-62](), [src/background/index.ts:7-67]()

---

