<!-- source: DeepWiki mcp.deepwiki.com · repo chathub-dev/chathub · page 2 Bot System · fetched 2026-11-19 -->

# Bot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/bots/abstract-bot.ts](src/app/bots/abstract-bot.ts)
- [src/app/bots/bing/api.ts](src/app/bots/bing/api.ts)
- [src/app/bots/bing/index.ts](src/app/bots/bing/index.ts)
- [src/app/bots/bing/types.ts](src/app/bots/bing/types.ts)
- [src/app/bots/chatgpt-webapp/client.ts](src/app/bots/chatgpt-webapp/client.ts)
- [src/app/bots/chatgpt-webapp/index.ts](src/app/bots/chatgpt-webapp/index.ts)
- [src/app/bots/chatgpt-webapp/types.ts](src/app/bots/chatgpt-webapp/types.ts)
- [src/app/bots/index.ts](src/app/bots/index.ts)
- [src/app/consts.ts](src/app/consts.ts)
- [src/app/utils/image-size.ts](src/app/utils/image-size.ts)
- [src/rules/bing.json](src/rules/bing.json)
- [src/types/chat.ts](src/types/chat.ts)
- [src/utils/stream-async-iterable.ts](src/utils/stream-async-iterable.ts)

</details>



## Purpose and Scope

The Bot System is the core architecture that handles interactions with multiple AI chat providers in ChatHub. It provides a unified abstraction layer for communicating with different AI chat services including ChatGPT, Bing, Claude, Bard, and many others. This document covers the bot architecture, implementation hierarchy, communication flow, and available bot implementations. For information about the user interface components that use these bots, see [User Interface](#3).

## Bot System Architecture

The Bot System follows a factory pattern to create and manage different bot instances. Each bot implementation inherits from a common abstract class that defines the shared interface and functionality.

### Bot Architecture Diagram

```mermaid
graph TD
    subgraph "Core Bot System"
        BF["Bot Factory<br>(createBotInstance)"] --> |"creates"| BA["Bot Instance"]
        BA --> |"extends"| AB["AbstractBot"]
    end

    subgraph "Bot Implementations"
        BA --> ChatGPT["ChatGPTBot"]
        BA --> Bing["BingWebBot"]
        BA --> Claude["ClaudeBot"]
        BA --> Bard["BardBot"] 
        BA --> LMSYS["LMSYSBot"]
        BA --> Other["Other Bots"]

        ChatGPT --> |"mode"| WebChatGPT["ChatGPTWebBot"]
        ChatGPT --> |"mode"| ApiChatGPT["ChatGPTAPIBot"]
        ChatGPT --> |"mode"| AzureChatGPT["ChatGPTAzureBot"]
    end

    AB --> |"defines"| SendMsg["doSendMessage()"]
    AB --> |"defines"| ResetConv["resetConversation()"]
    AB --> |"provides"| ImgSupport["supportsImageInput"]
    
    User["User Input"] --> BF
    BF --> |"returns"| Response["Bot Response"]
```

Sources: [src/app/bots/index.ts:1-76](), [src/app/bots/abstract-bot.ts:1-139]()

### Bot Factory Pattern

The system uses a factory pattern to instantiate the appropriate bot based on the `BotId`. The factory function `createBotInstance` takes a bot ID and returns the corresponding bot instance:

```mermaid
graph LR
    BF["createBotInstance(botId)"] --> BotId{"BotId?"}
    
    BotId -->|"chatgpt"| ChatGPT["new ChatGPTBot()"]
    BotId -->|"bing"| Bing["new BingWebBot()"]
    BotId -->|"claude"| Claude["new ClaudeBot()"]
    BotId -->|"bard"| Bard["new BardBot()"]
    BotId -->|"lmsys models"| LMSYS["new LMSYSBot(modelName)"]
    BotId -->|"other bots"| Other["new OtherBot()"]
    
    ChatGPT & Bing & Claude & Bard & LMSYS & Other --> BotInstance["BotInstance"]
```

Sources: [src/app/bots/index.ts:34-73]()

## Abstract Bot Interface

All bot implementations inherit from the `AbstractBot` class, which defines the common interface and functionality for all bots:

```mermaid
classDiagram
    class AbstractBot {
        +sendMessage(params: MessageParams)
        +doSendMessageGenerator(params: MessageParams)
        +name: string
        +supportsImageInput: boolean
        +doSendMessage(params: SendMessageParams): Promise~void~
        +resetConversation(): void
    }
    
    class AsyncAbstractBot {
        +initializeBot(): Promise~AbstractBot~
        +doSendMessage(params: SendMessageParams)
        +resetConversation()
        +name: string
        +supportsImageInput: boolean
    }
    
    AbstractBot <|-- AsyncAbstractBot
    AbstractBot <|-- ChatGPTBot
    AbstractBot <|-- BingWebBot
    AbstractBot <|-- ClaudeBot
    AbstractBot <|-- BardBot
    AbstractBot <|-- LMSYSBot
```

Sources: [src/app/bots/abstract-bot.ts:33-89](), [src/app/bots/abstract-bot.ts:103-139]()

The `AbstractBot` class provides:

1. A common interface for sending messages (`sendMessage` and `doSendMessage`)
2. Methods for managing conversations (`resetConversation`)
3. Properties for bot features (`name`, `supportsImageInput`)
4. A generator function for handling streaming responses (`doSendMessageGenerator`)

The `AsyncAbstractBot` extends this to handle bots that require asynchronous initialization.

## Bot Communication Flow

### Message Handling Diagram

```mermaid
sequenceDiagram
    participant User
    participant ChatHub as "ChatHub UI"
    participant Factory as "Bot Factory"
    participant Bot as "Bot Implementation"
    participant API as "External AI Service API"
    
    User->>ChatHub: Enter message
    ChatHub->>Factory: createBotInstance(botId)
    Factory->>Bot: Create instance
    ChatHub->>Bot: sendMessage(params)
    Bot->>Bot: doSendMessageGenerator(params)
    Bot->>API: API-specific requests
    API-->>Bot: Stream response chunks
    loop For each response chunk
        Bot-->>ChatHub: Yield response data
        ChatHub-->>User: Update UI with response
    end
    Bot-->>ChatHub: Signal DONE event
    ChatHub-->>User: Complete response
```

Sources: [src/app/bots/abstract-bot.ts:34-77](), [src/app/bots/bing/index.ts:44-262](), [src/app/bots/chatgpt-webapp/index.ts:38-172]()

### Message Processing Pipeline

The communication flow for sending messages follows this general pattern:

1. The UI calls the bot factory to create a bot instance for a specific provider
2. The message is sent to the bot via the `sendMessage` method
3. The bot processes the message using its `doSendMessage` implementation
4. The bot communicates with the external API (using fetch, WebSockets, etc.)
5. The API response is processed and streamed back to the UI
6. Error handling is implemented at each step

## Bot Implementations

### ChatGPT Implementations

The ChatGPT implementation supports multiple modes:

```mermaid
graph TD
    ChatGPTBot["ChatGPTBot"] --> Mode{"Mode?"}
    
    Mode -->|"API"| ChatGPTAPIBot["ChatGPT API Bot"]
    Mode -->|"Web"| ChatGPTWebBot["ChatGPT Web Bot"]
    Mode -->|"Azure"| ChatGPTAzureBot["ChatGPT Azure Bot"]
    
    ChatGPTWebBot --> |"uses"| Client["chatGPTClient"]
    Client --> |"makes requests"| ChatGPTAPI["ChatGPT Web API"]
    
    ChatGPTWebBot --> |"handles"| SSE["SSE Response"]
    SSE --> |"streams"| Message["Text Messages"]
    SSE --> |"streams"| Images["Image Content"]
```

Sources: [src/app/bots/chatgpt-webapp/index.ts:38-172](), [src/app/bots/chatgpt-webapp/client.ts:6-107]()

The ChatGPT Web implementation (`ChatGPTWebBot`) communicates with the ChatGPT web interface by:

1. Authenticating with an access token
2. Sending messages to the conversation API
3. Parsing Server-Sent Events (SSE) to stream responses
4. Supporting image uploads and processing
5. Managing conversation context

### Bing Implementation

The Bing implementation (`BingWebBot`) communicates with the Bing Chat service:

```mermaid
graph TD
    BingWebBot["BingWebBot"] --> |"creates"| Conversation["createConversation()"]
    Conversation --> |"returns"| ConversationInfo["ConversationInfo"]
    
    BingWebBot --> |"opens"| WebSocket["WebSocket Connection"]
    WebSocket --> |"sends"| ChatRequest["Chat Request"]
    WebSocket --> |"receives"| Events["WebSocket Events"]
    
    Events --> |"parses"| Messages["Bing Messages"]
    Messages --> |"converts"| Markdown["Markdown Text"]
    
    BingWebBot --> |"supports"| ImageUpload["Image Upload"]
    ImageUpload --> |"uploads to"| BingImage["Bing Image API"]
```

Sources: [src/app/bots/bing/index.ts:44-262](), [src/app/bots/bing/api.ts:14-54]()

The Bing implementation:
1. Creates a conversation using the Bing API
2. Establishes a WebSocket connection to Bing's ChatHub
3. Sends messages through the WebSocket
4. Processes incoming WebSocket events to extract responses
5. Handles image uploads through a separate API
6. Manages conversation context (style, ID, signature)

### Other Bot Implementations

The system also includes implementations for various other AI services:

```mermaid
graph TD
    BotFactory["Bot Factory"] --> BardBot["BardBot"]
    BotFactory --> ClaudeBot["ClaudeBot"]
    BotFactory --> PerplexityBot["PerplexityBot"]
    BotFactory --> LMSYSBot["LMSYSBot"]
    BotFactory --> PiBot["PiBot"]
    BotFactory --> GeminiBot["GeminiBot"]
    BotFactory --> GrokBot["GrokWebBot"]
    
    LMSYSBot --> |"models"| Vicuna["vicuna-33b"]
    LMSYSBot --> |"models"| Llama["llama-2-70b-chat"]
    LMSYSBot --> |"models"| ChatGLM["chatglm2-6b"]
    LMSYSBot --> |"models"| Falcon["falcon-180b-chat"]
    LMSYSBot --> |"models"| Mistral["mixtral-8x7b-instruct-v0.1"]
    LMSYSBot --> |"models"| Yi["yi-34b-chat"]
    LMSYSBot --> |"models"| WizardLM["wizardlm-13b"]
```

Sources: [src/app/bots/index.ts:1-73](), [src/app/consts.ts:21-94]()

Each bot implementation handles:
1. Authentication with its respective service
2. Message formatting and sending
3. Response processing and parsing
4. Error handling specific to the service
5. Conversation state management

## Bot Features

### Image Input Support

Some bot implementations support image inputs as part of the message:

```mermaid
graph TD
    AbstractBot["AbstractBot"] --> |"property"| SupportsImage["supportsImageInput: boolean"]
    
    SupportsImage --> |"true for"| BingWebBot["BingWebBot"]
    SupportsImage --> |"true for"| ChatGPTWebBot["ChatGPTWebBot"]
    SupportsImage --> |"false for"| OtherBots["Other Bots"]
    
    BingWebBot --> |"uses"| BingUpload["uploadImage()"]
    BingUpload --> |"calls"| BingAPI["Bing Image API"]
    
    ChatGPTWebBot --> |"uses"| ChatGPTUpload["uploadImage()"]
    ChatGPTUpload --> |"calls"| ChatGPTAPI["ChatGPT File API"]
```

Sources: [src/app/bots/abstract-bot.ts:83-85](), [src/app/bots/bing/index.ts:226-254](), [src/app/bots/chatgpt-webapp/index.ts:53-62]()

Image input support includes:
1. A property on the AbstractBot class (`supportsImageInput`)
2. Implementation-specific image upload methods
3. Size detection for images using `getImageSize`
4. Integration with the respective APIs for each service

### Conversation Management

Bots maintain conversation state to provide context-aware responses:

```mermaid
graph TD
    AbstractBot["AbstractBot"] --> |"requires"| ResetConversation["resetConversation()"]
    
    ChatGPTWebBot["ChatGPTWebBot"] --> |"manages"| ChatGPTContext["conversationContext"]
    ChatGPTContext --> |"contains"| ChatGPTID["conversationId"]
    ChatGPTContext --> |"contains"| MessageID["lastMessageId"]
    
    BingWebBot["BingWebBot"] --> |"manages"| BingContext["conversationContext"]
    BingContext --> |"contains"| BingInfo["ConversationInfo"]
    BingInfo --> |"contains"| ConvID["conversationId"]
    BingInfo --> |"contains"| ClientID["clientId"]
    BingInfo --> |"contains"| Signature["conversationSignature"]
    BingInfo --> |"contains"| Style["conversationStyle"]
```

Sources: [src/app/bots/abstract-bot.ts:88](), [src/app/bots/bing/index.ts:222-224](), [src/app/bots/chatgpt-webapp/index.ts:161-163]()

Conversation management includes:
1. Maintaining conversation IDs and other context
2. Resetting conversations when needed
3. Tracking message history
4. Managing authentication tokens and signatures
5. Handling conversation styles or modes

## Error Handling

The Bot System implements a standardized error handling approach using a `ChatError` class:

```mermaid
graph TD
    AbstractBot["AbstractBot"] --> |"catches"| Errors["Errors"]
    Errors --> |"wraps in"| ChatError["ChatError"]
    
    ChatError --> |"has"| ErrorMessage["Error Message"]
    ChatError --> |"has"| ErrorCode["Error Code Enum"]
    
    ErrorCode --> CHATGPT_AUTH["CHATGPT_AUTH"]
    ErrorCode --> BING_UNAUTHORIZED["BING_UNAUTHORIZED"]
    ErrorCode --> NETWORK_ERROR["NETWORK_ERROR"]
    ErrorCode --> CONVERSATION_LIMIT["CONVERSATION_LIMIT"]
    ErrorCode --> UNKNOWN_ERROR["UNKNOWN_ERROR"]
```

Sources: [src/app/bots/abstract-bot.ts:39-48](), [src/app/bots/bing/index.ts:156-173](), [src/app/bots/chatgpt-webapp/index.ts:148-151]()

Error handling includes:
1. Wrapping service-specific errors in a common `ChatError` format
2. Using error codes to categorize different error types
3. Capturing errors with Sentry for monitoring
4. Propagating errors to the UI for user feedback

## Summary

The Bot System provides a flexible, extensible architecture for integrating multiple AI chat services into the ChatHub extension. Its key features include:

1. A factory pattern for creating bot instances
2. An abstract base class that defines common functionality
3. Service-specific implementations for various AI providers
4. Support for streaming responses
5. Image input capabilities for supported services
6. Conversation state management
7. Standardized error handling

The system is designed to make it easy to add new bot implementations while maintaining a consistent interface for the rest of the application.

---

