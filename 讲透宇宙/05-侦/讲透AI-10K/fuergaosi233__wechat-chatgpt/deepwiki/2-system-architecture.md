<!-- source: DeepWiki mcp.deepwiki.com · repo fuergaosi233/wechat-chatgpt · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/bot.ts](src/bot.ts)
- [src/main.ts](src/main.ts)

</details>



This document provides a high-level overview of the WeChat-ChatGPT system architecture, describing the major components and their interactions. For detailed explanations of specific components, see [Core Components](#2.1) and [Message Flow](#2.2).

## System Overview

The WeChat-ChatGPT integration is a bridge system that connects WeChat users with OpenAI's services, particularly ChatGPT, DALL-E, and Whisper. It enables users to interact with these AI models directly through WeChat messages.

```mermaid
graph TD
    User["WeChat User"] <--> WeChat["WeChat Platform"]
    WeChat <--> Wechaty["Wechaty SDK"]
    Wechaty <--> ChatGPTBot["ChatGPTBot"]
    ChatGPTBot <--> OpenAI["OpenAI Services"]
    
    OpenAI --> ChatGPT["chatgpt() function"]
    OpenAI --> DALLE["dalle() function"]
    OpenAI --> Whisper["whisper() function"]
    
    ChatGPTBot --> Config["config object"]
    ChatGPTBot --> DBUtils["DBUtils"]
    
    subgraph "Core System Components"
        ChatGPTBot
        Config
        DBUtils
    end
```

Sources: [src/main.ts:1-14](), [src/bot.ts:1-7](), [src/bot.ts:34-36]()

## Key Components and Relationships

The system consists of several key components that work together to process messages and generate responses:

1. **Wechaty Integration** - Handles WeChat connection and message events
2. **ChatGPTBot** - Core component that processes messages and orchestrates responses
3. **OpenAI Integration** - Connects to OpenAI services (ChatGPT, DALL-E, Whisper)
4. **Configuration System** - Manages system settings and behavior
5. **Memory System (DBUtils)** - Maintains conversation history

```mermaid
graph TD
    Main["main.ts"] --> Wechaty["WechatyBuilder"]
    Main --> ChatGPTBot["ChatGPTBot"]
    
    ChatGPTBot --> OpenAI["openai.js (chatgpt, dalle, whisper)"]
    ChatGPTBot --> Config["config.js"]
    ChatGPTBot --> DBUtils["data.js (DBUtils)"]
    
    OpenAI --> Config
    OpenAI --> DBUtils
    
    Wechaty -- "events (scan, login, message)" --> ChatGPTBot
    
    ChatGPTBot -- "onMessage()" --> MessageHandling["Message Processing Logic"]
    MessageHandling --> CommandHandling["Command Handling"]
    MessageHandling --> ChatProcessing["Chat Processing"]
    MessageHandling --> ImageGeneration["DALL-E Image Generation"]
    MessageHandling --> AudioTranscription["Whisper Audio Transcription"]
```

Sources: [src/main.ts:5-44](), [src/bot.ts:34-300]()

## Initialization Flow

The initialization process establishes the connection between WeChat and the ChatGPT services:

```mermaid
sequenceDiagram
    participant Main as "main.ts"
    participant Wechaty as "WechatyBuilder"
    participant Bot as "ChatGPTBot"
    participant User as "WeChat User"
    
    Main->>Bot: Create new ChatGPTBot()
    Main->>Wechaty: Build bot with configuration
    Main->>Wechaty: Register event handlers
    Main->>Wechaty: Start bot
    Wechaty-->>User: Generate QR code for login
    User->>Wechaty: Scan QR & login
    Wechaty->>Bot: Set bot name
    Wechaty-->>Main: Log successful login
    Wechaty->>Bot: Forward messages to onMessage()
```

Sources: [src/main.ts:5-52]()

## Message Processing Architecture

The message processing architecture determines how different types of messages are handled by the system:

```mermaid
flowchart TD
    Start["Message Received"] --> IsNonsense{"isNonsense()\nCheck message type"}
    
    IsNonsense -- "No (valid message)" --> CommandCheck{"Starts with /cmd?"}
    IsNonsense -- "Yes (ignore)" --> End["End Processing"]
    
    CommandCheck -- "Yes" --> ProcessCommand["Execute command\n(help, prompt, clear)"]
    CommandCheck -- "No" --> ImageCheck{"Starts with /img?"}
    
    ImageCheck -- "Yes" --> GenerateImage["Generate image\nusing DALL-E"]
    ImageCheck -- "No" --> AudioCheck{"Is audio message?"}
    
    AudioCheck -- "Yes" --> Transcribe["Transcribe with Whisper"]
    AudioCheck -- "No" --> TriggerCheck{"triggerGPTMessage()\nShould activate ChatGPT?"}
    
    TriggerCheck -- "Yes" --> CleanMessage["Clean message text"]
    TriggerCheck -- "No" --> End
    
    CleanMessage --> PrivateCheck{"Is private chat?"}
    
    PrivateCheck -- "Yes" --> HandlePrivate["onPrivateMessage()"]
    PrivateCheck -- "No" --> GroupCheck{"Group messages enabled?"}
    
    GroupCheck -- "Yes" --> HandleGroup["onGroupMessage()"]
    GroupCheck -- "No" --> End
    
    HandlePrivate --> GetGPT["getGPTMessage()"]
    HandleGroup --> GetGPT
    
    GetGPT --> SendResponse["trySay()"]
    SendResponse --> End
    
    ProcessCommand --> End
    GenerateImage --> End
    Transcribe --> End
```

Sources: [src/bot.ts:231-300](), [src/bot.ts:132-139](), [src/bot.ts:194-215]()

## Data Flow Architecture

The data flow architecture illustrates how data moves through the system:

```mermaid
graph TD
    Message["WeChat Message"] --> Bot["ChatGPTBot.onMessage()"]
    
    Bot --> MessageType{"Message Type\nCheck"}
    
    MessageType -- "Audio" --> AudioFlow["Save audio file\nProcess with whisper()"]
    MessageType -- "Command" --> CommandFlow["Parse command\nExecute command"]
    MessageType -- "Image Request" --> ImageFlow["Process with dalle()"]
    MessageType -- "Text" --> TextFlow["Process with chatgpt()"]
    
    AudioFlow --> Response["Generate Response"]
    CommandFlow --> Response
    ImageFlow --> Response
    TextFlow --> Response
    
    TextFlow --> History["DBUtils\nConversation History"]
    History --> TextFlow
    
    Response --> WeChat["Send to WeChat"]
```

Sources: [src/bot.ts:231-300](), [src/bot.ts:132-139]()

## Component Internals

### ChatGPTBot Class Structure

The `ChatGPTBot` class is the central component responsible for handling messages and orchestrating responses:

```mermaid
classDiagram
    class ChatGPTBot {
        +chatPrivateTriggerKeyword
        +chatTriggerRule
        +disableGroupMessage
        +botName
        +ready
        +setBotName(botName)
        +command(contact, rawText)
        +cleanMessage(rawText, privateChat)
        +getGPTMessage(talkerName, text)
        +checkChatGPTBlockWords(message)
        +trySay(talker, message)
        +triggerGPTMessage(text, privateChat)
        +checkBlockWords(message)
        +isNonsense(talker, messageType, text)
        +onPrivateMessage(talker, text)
        +onGroupMessage(talker, text, room)
        +onMessage(message)
    }
```

Sources: [src/bot.ts:34-300]()

### Message Types and Processing Logic

The system handles various message types, defined in the `MessageType` enum:

| Message Type | Enum Value | Handling Logic |
|--------------|------------|----------------|
| Text | MessageType.Text (7) | Processed by ChatGPT if trigger conditions are met |
| Audio | MessageType.Audio (2) | Transcribed using Whisper API |
| Command | Text starting with "/cmd" | Executes command (help, prompt, clear) |
| Image Request | Text starting with "/img" | Generates image using DALL-E |
| Other | Various | Ignored as "nonsense" |

Sources: [src/bot.ts:8-26](), [src/bot.ts:231-300]()

## External Integration Points

The system integrates with several external services:

1. **WeChat Platform** - Via Wechaty SDK
2. **OpenAI Services** - Through the OpenAI API client

```mermaid
graph TD
    subgraph "WeChat-ChatGPT System"
        Main["main.ts"]
        Bot["bot.ts (ChatGPTBot)"]
        OpenAI["openai.js"]
        Config["config.js"]
        DBUtils["data.js"]
    end
    
    subgraph "External Services"
        WeChat["WeChat Platform"]
        OpenAIAPI["OpenAI API"]
    end
    
    Main --> Wechaty["wechaty"]
    Wechaty <--> WeChat
    
    Bot --> OpenAI
    OpenAI <--> OpenAIAPI
```

Sources: [src/main.ts:1-14](), [src/bot.ts:5]()

## Deployment Architecture

The system can be deployed in various environments, including PaaS platforms and self-hosted options:

```mermaid
flowchart TD
    Start["WeChat-ChatGPT System"] --> DeploymentChoice{"Deployment Option"}
    
    DeploymentChoice --> PaaS["PaaS Deployment\n(Railway, Fly.io)"]
    DeploymentChoice --> Docker["Docker Deployment"]
    DeploymentChoice --> Node["NodeJS Deployment"]
    
    PaaS --> ExternalConfig["Environment Variables\nConfiguration"]
    Docker --> EnvFile[".env File Configuration"]
    Node --> EnvFile
    
    ExternalConfig --> Runtime["Runtime System"]
    EnvFile --> Runtime
    
    Runtime --> ChatGPTBot["ChatGPTBot Instance"]
    Runtime --> WechatySDK["Wechaty Instance"]
    
    WechatySDK <--> WeChat["WeChat Service"]
    ChatGPTBot <--> OpenAI["OpenAI Service"]
```

Sources: [package.json:1-43]()

## Summary

The WeChat-ChatGPT system architecture follows a modular design that separates concerns between WeChat integration, message processing, and AI service integration. The `ChatGPTBot` class serves as the central component that orchestrates the flow of messages and responses. The system supports various types of interactions, including text conversations, image generation, and audio transcription, making it a versatile bridge between WeChat users and OpenAI's services.

---

