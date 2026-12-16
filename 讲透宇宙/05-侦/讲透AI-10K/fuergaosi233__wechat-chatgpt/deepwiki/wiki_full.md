# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)

</details>



This document provides an introduction to wechat-chatgpt, an integration system that enables the use of OpenAI's ChatGPT, DALL-E, and Whisper services through WeChat. For detailed information about deployment methods, see [Deployment](#4), configuration details in [Configuration](#3), or usage instructions in [Usage Guide](#5).

## What is wechat-chatgpt?

Wechat-chatgpt is an open-source application that serves as a bridge between WeChat messaging platform and OpenAI's services. It allows users to interact with ChatGPT through their WeChat account, leveraging the Wechaty SDK to handle WeChat communications and the OpenAI API for AI capabilities.

```mermaid
graph TD
    subgraph "User Interaction Layer"
        User["WeChat User"]
        WeChat["WeChat Platform"]
    end
    
    subgraph "Integration Layer"
        Wechaty["Wechaty SDK"]
        Bot["ChatGPTBot"]
    end
    
    subgraph "AI Services Layer"
        OpenAI["OpenAI Services"]
        OpenAI --> ChatGPT["ChatGPT API"]
        OpenAI --> DALLE["DALL-E API"]
        OpenAI --> Whisper["Whisper API"]
    end
    
    User <--> WeChat
    WeChat <--> Wechaty
    Wechaty <--> Bot
    Bot <--> OpenAI
```

Sources: [README.md:24-35](), [README.md:29-46]()

## Key Features

The system provides a comprehensive set of features that enable efficient interaction with OpenAI services through WeChat:

| Feature Category | Description |
|-----------------|-------------|
| **ChatGPT Integration** | Use ChatGPT on WeChat with conversation support |
| **Command Support** | Configure the system with commands like `/cmd prompt`, `/cmd clear`, and `/cmd help` |
| **Deployment Options** | Support for Docker, Docker Compose, Railway, and Fly.io deployments |
| **Media Generation** | Support for DALL-E to generate images based on text prompts |
| **Voice Recognition** | Support for Whisper to transcribe voice messages |
| **Customization** | Set custom prompts and configure various behavior parameters |

Sources: [README.md:29-46](), [README.md:179-184]()

## System Architecture

The wechat-chatgpt system follows a modular architecture with clear separation of concerns. The following diagram illustrates the key components and their relationships:

```mermaid
graph TD
    Main["main.ts"] --> Wechaty["Wechaty SDK"]
    Main --> Bot["bot.ts"]
    
    Bot --> OpenAI["openai.ts"]
    Bot --> Config["config.ts"]
    Bot --> DBUtils["data.ts"]
    
    OpenAI --> Config
    OpenAI --> DBUtils
    
    DBUtils --> Utils["utils.ts"]
    
    Config --> Interface["interface.ts"]
    DBUtils --> Interface
    
    subgraph "External Integrations"
        Wechaty <--> WeChatPlatform["WeChat Platform"]
        OpenAI <--> OpenAIServices["OpenAI API Services"]
    end
```

The system is built around a series of core components:

1. **ChatGPTBot** (`bot.ts`): The central component that orchestrates the interaction between WeChat and OpenAI services
2. **OpenAI Integration** (`openai.ts`): Handles communication with OpenAI's APIs
3. **Configuration System** (`config.ts`): Manages environment variables and system settings
4. **Memory/Storage System** (`data.ts`): Maintains conversation history and user state

Sources: [README.md:24-26]()

## Message Flow

The system handles different types of messages, each following a specific flow through the components:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Wechaty as "Wechaty SDK"
    participant Bot as "ChatGPTBot"
    participant Memory as "DBUtils"
    participant OpenAI as "OpenAI Services"
    
    User->>Wechaty: Send message
    Wechaty->>Bot: onMessage(message)
    
    alt Audio Message
        Bot->>OpenAI: Transcribe with Whisper
        OpenAI-->>Bot: Return transcription
        Bot->>User: Send transcription
    else Command (/cmd)
        Bot->>Bot: Parse command
        alt prompt command
            Bot->>Memory: Store prompt
        else clear command
            Bot->>Memory: Clear history
        else help command
            Bot->>User: Send help info
        end
    else Image Request (/img)
        Bot->>OpenAI: Generate with DALL-E
        OpenAI-->>Bot: Return image URL
        Bot->>User: Send image
    else Text Message
        Bot->>Memory: Retrieve conversation history
        Bot->>OpenAI: Send to ChatGPT
        OpenAI-->>Bot: Return response
        Bot->>Memory: Store conversation
        Bot->>User: Send response
    end
```

This diagram illustrates how different message types are processed through the system:
- **Audio messages**: Transcribed using Whisper API
- **Commands**: Special instructions starting with `/cmd`
- **Image requests**: Processed using DALL-E API
- **Text messages**: Handled by ChatGPT API with conversation context

Sources: [README.md:29-35](), [README.md:179-184]()

## Deployment Options

The system supports multiple deployment methods to accommodate different user needs:

```mermaid
flowchart TD
    Deploy["Deploy wechat-chatgpt"] --> DeploymentChoice{"Choose Deployment Method"}
    
    DeploymentChoice -->|"PaaS (Managed)"| PaaS["PaaS Options"]
    DeploymentChoice -->|"Self-hosted"| SelfHosted["Self-hosted Options"]
    
    PaaS --> Railway["Railway"]
    PaaS --> FlyIO["Fly.io"]
    
    SelfHosted --> Docker["Docker"]
    SelfHosted --> DockerCompose["Docker Compose"]
    SelfHosted --> NodeJS["NodeJS"]
    
    Railway --> RailwayConfig["Configure with OPENAI_API_KEY"]
    FlyIO --> FlyIOConfig["Configure with flyctl"]
    
    Docker --> DockerConfig["Run with environment variables"]
    DockerCompose --> ComposeConfig["Configure .env file and run"]
    NodeJS --> NodeConfig["Clone, install dependencies, configure .env, and run"]
```

Each deployment option offers different benefits:
- **Railway/Fly.io**: PaaS solutions with free tiers, optimized for ease of deployment
- **Docker/Docker Compose**: Containerized deployment for better isolation and portability
- **NodeJS**: Direct deployment for development or simple use cases

Sources: [README.md:47-53](), [README.md:54-143]()

## Configuration

The system is highly configurable through environment variables, allowing customization of various aspects:

| Category | Environment Variables | Purpose |
|----------|----------------------|---------|
| **API Settings** | `API`, `OPENAI_API_KEY` | Configure OpenAI API endpoint and authentication |
| **Model Settings** | `MODEL`, `TEMPERATURE` | Select AI model and response characteristics |
| **Chat Behavior** | `CHAT_TRIGGER_RULE`, `DISABLE_GROUP_MESSAGE`, `CHAT_PRIVATE_TRIGGER_KEYWORD` | Control when and how the bot responds |
| **Content Filtering** | `BLOCK_WORDS`, `CHATGPT_BLOCK_WORDS` | Filter sensitive content |

Sources: [README.md:146-158]()

## Runtime Commands

The system provides a set of commands that can be used directly in WeChat chat:

```
/cmd help           # Show help information
/cmd prompt <text>  # Set a custom prompt for ChatGPT
/cmd clear          # Clear conversation history
```

These commands allow users to control the behavior of the bot without needing to modify server configuration.

Sources: [README.md:179-184]()

## Current Status

As noted in the project repository, this project has been archived and is no longer actively maintained. However, the codebase remains available for reference, learning, or forking.

Sources: [README.md:3-6]()

---

# Page: System Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bot.ts](src/bot.ts)
- [src/data.ts](src/data.ts)
- [src/main.ts](src/main.ts)
- [src/openai.ts](src/openai.ts)
- [src/utils.ts](src/utils.ts)

</details>



This document provides a detailed overview of the core components that form the foundation of the WeChat-ChatGPT integration system. These components are responsible for message processing, AI service integration, and conversation state management. 

For information about how messages flow through these components, see [Message Flow](#2.2).

## System Architecture Overview

The following diagram illustrates the main components of the system and their relationships:

```mermaid
graph TD
    Wechaty["Wechaty SDK"] --> |"onMessage"| ChatGPTBot["ChatGPTBot\n(src/bot.ts)"]
    ChatGPTBot --> |"chatgpt/dalle/whisper"| OpenAIService["OpenAI Integration\n(src/openai.ts)"]
    ChatGPTBot --> |"store/retrieve messages"| DBUtils["Memory Storage\n(src/data.ts)"]
    OpenAIService --> |"API calls"| OpenAIAPI["OpenAI API"]
    ConfigSystem["Configuration\n(src/config.js)"] --> ChatGPTBot
    ConfigSystem --> OpenAIService
    Utils["Utilities\n(src/utils.ts)"] --> DBUtils
```

Sources: [src/main.ts](), [src/bot.ts](), [src/openai.ts](), [src/data.ts](), [src/utils.ts]()

## Key Components

### ChatGPTBot

The `ChatGPTBot` class serves as the central component of the system, acting as the controller that orchestrates all interactions between WeChat and OpenAI services.

```mermaid
classDiagram
    class ChatGPTBot {
        -chatPrivateTriggerKeyword: string
        -chatTriggerRule: RegExp
        -disableGroupMessage: boolean
        -botName: string
        -ready: boolean
        -commands: ICommand[]
        +setBotName(botName: string)
        +command(contact, rawText): Promise~void~
        +cleanMessage(rawText, privateChat): string
        +getGPTMessage(talkerName, text): Promise~string~
        +checkChatGPTBlockWords(message): boolean
        +trySay(talker, message): Promise~void~
        +triggerGPTMessage(text, privateChat): boolean
        +checkBlockWords(message): boolean
        +isNonsense(talker, messageType, text): boolean
        +onPrivateMessage(talker, text): Promise~void~
        +onGroupMessage(talker, text, room): Promise~void~
        +onMessage(message): Promise~void~
    }
```

Sources: [src/bot.ts:34-300]()

The `ChatGPTBot` has the following key responsibilities:

1. **Message processing**: The `onMessage` method processes incoming messages, determines message type, and routes them to the appropriate handler.
2. **Command execution**: Handles special commands like `/cmd help`, `/cmd prompt`, and `/cmd clear`.
3. **Content filtering**: Filters out unwanted messages and blocks words through the `isNonsense` and `checkBlockWords` methods.
4. **Message routing**: Distinguishes between private and group messages and processes them accordingly.
5. **Integration with OpenAI services**: Calls appropriate functions for text generation, image creation, and audio transcription.

#### Command System

The ChatGPTBot implements a command system that allows users to perform special actions:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `/cmd help` | Display help information | [src/bot.ts:55-69]() |
| `/cmd prompt <PROMPT>` | Set custom system prompt | [src/bot.ts:72-81]() |
| `/cmd clear` | Clear conversation history | [src/bot.ts:82-92]() |
| `/img <PROMPT>` | Generate image using DALL-E | [src/bot.ts:270-284]() |

Sources: [src/bot.ts:54-93](), [src/bot.ts:270-284]()

### OpenAI Integration

The OpenAI integration component provides functions for interacting with OpenAI's services:

```mermaid
graph TD
    OpenAIIntegration["OpenAI Integration\n(src/openai.ts)"] --> |"chatgpt()"| ChatGPT["ChatGPT API"]
    OpenAIIntegration --> |"dalle()"| DALLE["DALL-E API"]
    OpenAIIntegration --> |"whisper()"| Whisper["Whisper API"]
    Config["Configuration"] --> OpenAIIntegration
    DBUtils["Memory Storage"] <--> |"get/add messages"| OpenAIIntegration
```

Sources: [src/openai.ts:1-82]()

The OpenAI integration provides three main functions:

1. **`chatgpt(username, message)`**: Sends user messages to ChatGPT and retrieves AI-generated responses.
   - Adds user messages to conversation history
   - Retrieves the full conversation context
   - Makes API calls to OpenAI
   - Handles error conditions

2. **`dalle(username, prompt)`**: Generates images based on text prompts using DALL-E.
   - Configures image generation parameters
   - Returns image URLs for display in WeChat

3. **`whisper(username, videoPath)`**: Transcribes audio to text using Whisper.
   - Processes audio files saved from WeChat
   - Returns transcribed text

Sources: [src/openai.ts:22-80]()

### Memory/Storage System

The memory storage system, implemented in `DBUtils`, provides an in-memory database for storing user data and conversation history.

```mermaid
classDiagram
    class DB {
        -data: User[]
        +addUser(username): User
        +getUserByUsername(username): User
        +getChatMessage(username): ChatCompletionRequestMessage[]
        +setPrompt(username, prompt): void
        +addUserMessage(username, message): void
        +addAssistantMessage(username, message): void
        +clearHistory(username): void
        +getAllData(): User[]
    }
    
    class User {
        +username: string
        +chatMessage: ChatCompletionRequestMessage[]
    }
    
    DB "1" --> "0..*" User: contains
```

Sources: [src/data.ts:1-124]()

The memory storage system is responsible for:

1. **User management**: Creating and retrieving user records based on username (which can be either a contact name or room topic).
2. **Conversation history**: Storing the full conversation context needed for ChatGPT to maintain coherence.
3. **Prompt management**: Allowing customization of system prompts on a per-user basis.
4. **Token limit enforcement**: Preventing conversations from exceeding OpenAI's token limits by removing older messages when necessary.

Each user record contains:
- A username (contact name or room topic)
- A chat message array containing the conversation history in the format required by OpenAI

The default system prompt is "You are a helpful assistant." which can be customized using the `/cmd prompt` command.

## Component Interactions

The following sequence diagram illustrates how the core components interact during message processing:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Wechaty as "Wechaty SDK"
    participant Bot as "ChatGPTBot"
    participant DB as "DBUtils"
    participant OpenAI as "OpenAI Services"
    
    User->>Wechaty: Send message
    Wechaty->>Bot: onMessage(message)
    Bot->>Bot: Check message type and triggers
    
    alt Command Message
        Bot->>Bot: Process command
        alt /cmd prompt
            Bot->>DB: setPrompt(talker, prompt)
        else /cmd clear
            Bot->>DB: clearHistory(talker)
        else /cmd help
            Bot->>User: Send help information
        end
    else Image Generation
        Bot->>OpenAI: dalle(talker, prompt)
        OpenAI-->>Bot: image URL
        Bot->>User: Send image
    else Audio Transcription
        Bot->>OpenAI: whisper(fileName)
        OpenAI-->>Bot: Transcribed text
        Bot->>User: Send transcription
    else ChatGPT Conversation
        Bot->>DB: addUserMessage(talker, message)
        Bot->>DB: Get conversation history
        Bot->>OpenAI: chatgpt(talker, message)
        OpenAI-->>Bot: GPT response
        Bot->>DB: addAssistantMessage(talker, response)
        Bot->>User: Send response
    end
```

Sources: [src/main.ts:31-44](), [src/bot.ts:231-299](), [src/openai.ts:22-80]()

## Initialization Process

The application initialization process starts in `main.ts`:

1. A `ChatGPTBot` instance is created
2. A Wechaty bot is initialized with appropriate configuration
3. Event handlers are set up for scan, login, and message events
4. When a message is received, `chatGPTBot.onMessage(message)` is called

```javascript
const chatGPTBot = new ChatGPTBot();
const bot = WechatyBuilder.build({
  name: "wechat-assistant",
  puppet: "wechaty-puppet-wechat",
  puppetOptions: { uos: true }
});

// Set up event handlers
bot.on("message", async (message) => {
  if (message.date().getTime() < initializedAt) {
    return;
  }
  try {
    await chatGPTBot.onMessage(message);
  } catch (e) {
    console.error(e);
  }
});
```

Sources: [src/main.ts:5-44]()

## Token Management

OpenAI services have token limits that must be managed to ensure proper functioning:

- The `isTokenOverLimit` function in `utils.ts` calculates if a conversation exceeds token limits
- When adding messages to history via `addUserMessage` or `addAssistantMessage`, the system removes older messages if token limits would be exceeded

This token management ensures that conversations can continue indefinitely without exceeding OpenAI's limitations.

Sources: [src/utils.ts:27-33](), [src/data.ts:70-101]()

---

# Page: Message Flow

# Message Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bot.ts](src/bot.ts)
- [src/data.ts](src/data.ts)
- [src/main.ts](src/main.ts)
- [src/openai.ts](src/openai.ts)
- [src/utils.ts](src/utils.ts)

</details>



This document describes how messages flow through the WeChat-ChatGPT system, from reception via WeChat to processing and response generation. It covers the handling of different message types including text conversations, audio transcription, command processing, and image generation.

For information on system configuration, see [Configuration](#3). For details about available commands, see [Runtime Commands](#3.2).

## Message Entry Point

When a user sends a message through WeChat, it passes through the Wechaty SDK which acts as a bridge to the system. The entry point for all messages is in the `main.ts` file, which sets up event handlers for the Wechaty bot.

Diagram: Message Entry Flow
```mermaid
sequenceDiagram
    participant "User" as "WeChat User"
    participant "WeChat" as "WeChat Platform"
    participant "Wechaty" as "Wechaty SDK"
    participant "Bot" as "ChatGPTBot"
    
    "User"->>+"WeChat": Send message
    "WeChat"->>+"Wechaty": Forward message
    "Wechaty"-->>-"Bot": onMessage(message)
```

The message handler in `main.ts` performs initial filtering before passing messages to the `ChatGPTBot.onMessage` method:

```
.on("message", async (message) => {
  if (message.date().getTime() < initializedAt) {
    return;  // Ignore messages from before bot initialization
  }
  if (message.text().startsWith("/ping")) {
    await message.say("pong");
    return;  // Simple ping-pong response
  }
  try {
    await chatGPTBot.onMessage(message);
  } catch (e) {
    console.error(e);
  }
})
```

Sources: [src/main.ts:31-44]()

## Message Processing Decision Tree

Once a message reaches the `ChatGPTBot`, it flows through a series of decision points to determine how it should be processed. The `onMessage` method acts as the central routing mechanism.

Diagram: Message Processing Decision Tree
```mermaid
flowchart TD
    A["Receive Message
    ChatGPTBot.onMessage"] --> B{"Is Nonsense?
    isNonsense()"}
    B -->|"Yes"| Z["Ignore Message"]
    B -->|"No"| C{"Message Type?"}
    
    C -->|"Audio"| D["Save Audio File"]
    D --> E["Transcribe with Whisper
    whisper()"]
    E --> F["Send Transcription"]
    
    C -->|"Text"| G{"Command?
    starts with /cmd"}
    G -->|"Yes"| H{"Command Type"}
    H -->|"prompt"| I["Set Prompt
    DBUtils.setPrompt()"]
    H -->|"clear"| J["Clear History
    DBUtils.clearHistory()"]
    H -->|"help"| K["Send Help Text"]
    
    G -->|"No"| L{"Image Request?
    starts with /img"}
    L -->|"Yes"| M["Generate Image
    dalle()"]
    M --> N["Send Image"]
    
    L -->|"No"| O{"Triggers ChatGPT?
    triggerGPTMessage()"}
    O -->|"Yes"| P["Clean Message
    cleanMessage()"]
    P --> Q{"Private Chat?"}
    Q -->|"Yes"| R["onPrivateMessage()"]
    Q -->|"No"| S{"Group Messages Disabled?"}
    S -->|"Yes"| Z
    S -->|"No"| T["onGroupMessage()"]
    
    O -->|"No"| Z
    
    R --> U["Get GPT Message
    getGPTMessage()"]
    T --> U
    U --> V["Send Response
    trySay()"]
```

Sources: [src/bot.ts:231-299]()

### Message Filtering

Before processing a message, the system first determines if it should be ignored using the `isNonsense` method. Messages are filtered out if they:

- Come from the bot itself
- Are not text or audio messages
- Come from "WeChat Team"
- Contain specific system content (e.g., video/voice chat notifications, red packets)
- Contain words from the block list

Sources: [src/bot.ts:194-214]()

## Message Type Handlers

The system handles different types of messages in specialized ways:

### 1. Audio Message Processing

When users send audio messages, the system transcribes them using OpenAI's Whisper API:

```mermaid
sequenceDiagram
    participant "User" as "WeChat User"
    participant "Bot" as "ChatGPTBot"
    participant "Whisper" as "OpenAI Whisper API"
    
    "User"->>+"Bot": Send audio message
    "Bot"->>+"Bot": Save audio file
    "Bot"->>+"Whisper": whisper(fileName)
    "Whisper"-->>-"Bot": Transcribed text
    "Bot"-->>-"User": Send transcription
```

Sources: [src/bot.ts:246-259](), [src/openai.ts:71-80]()

### 2. Command Processing

Commands start with "/cmd" and provide system control functions:

| Command | Format | Description |
|---------|--------|-------------|
| Help | `/cmd help` | Displays available commands |
| Prompt | `/cmd prompt <text>` | Sets custom prompt for current conversation |
| Clear | `/cmd clear` | Clears conversation history |

The commands are processed by the `command` method which maps them to their handlers:

```mermaid
sequenceDiagram
    participant "User" as "WeChat User"
    participant "Bot" as "ChatGPTBot"
    participant "DB" as "DBUtils"
    
    "User"->>+"Bot": /cmd prompt Be a helpful assistant
    "Bot"->>+"Bot": Parse command
    "Bot"->>+"DB": setPrompt(talkerName, prompt)
    "DB"-->>-"Bot": Command completed
    "Bot"-->>-"User": Command executed
```

Sources: [src/bot.ts:54-93](), [src/bot.ts:104-112]()

### 3. Image Generation

Messages starting with "/img" trigger image generation using DALL-E:

```mermaid
sequenceDiagram
    participant "User" as "WeChat User"
    participant "Bot" as "ChatGPTBot"
    participant "DALLE" as "OpenAI DALL-E API"
    
    "User"->>+"Bot": /img a cat in space
    "Bot"->>+"DALLE": dalle(talkerName, prompt)
    "DALLE"-->>-"Bot": image URL
    "Bot"-->>-"User": Send generated image
```

Sources: [src/bot.ts:270-284](), [src/openai.ts:51-64]()

### 4. ChatGPT Conversations

Regular messages that trigger ChatGPT follow this flow:

```mermaid
sequenceDiagram
    participant "User" as "WeChat User"
    participant "Bot" as "ChatGPTBot"
    participant "DB" as "DBUtils"
    participant "ChatGPT" as "OpenAI ChatGPT API"
    
    "User"->>+"Bot": Send message
    "Bot"->>+"Bot": Check trigger conditions
    "Bot"->>+"Bot": Clean message
    
    alt Private Chat
        "Bot"->>+"Bot": onPrivateMessage()
    else Group Chat
        "Bot"->>+"Bot": onGroupMessage()
    end
    
    "Bot"->>+"DB": addUserMessage(talkerName, text)
    "Bot"->>+"DB": getChatMessage(talkerName)
    "DB"-->>-"Bot": conversation history
    "Bot"->>+"ChatGPT": createChatCompletion(messages)
    "ChatGPT"-->>-"Bot": GPT response
    "Bot"->>+"DB": addAssistantMessage(talkerName, response)
    "Bot"-->>-"User": Send formatted response
```

Messages must trigger the bot using specific patterns defined in configuration:
- In private chats: Matches the `chatPrivateTriggerKeyword` or `chatTriggerRule` pattern
- In group chats: Mentions the bot by name or matches the `chatTriggerRule` pattern

Sources: [src/bot.ts:168-185](), [src/bot.ts:285-297]()

## Private vs. Group Chat Handling

The system handles messages differently based on whether they occur in private or group chats:

### Private Chat Flow

```mermaid
sequenceDiagram
    participant "User" as "WeChat User"
    participant "Bot" as "ChatGPTBot"
    
    "User"->>+"Bot": Send message
    "Bot"->>+"Bot": getGPTMessage(talkerName, text)
    "Bot"-->>-"User": GPT response
```

Sources: [src/bot.ts:217-220]()

### Group Chat Flow

```mermaid
sequenceDiagram
    participant "User" as "WeChat User"
    participant "Bot" as "ChatGPTBot"
    participant "Room" as "WeChat Group"
    
    "User"->>+"Room": Send message mentioning bot
    "Room"->>+"Bot": Message with @botName
    "Bot"->>+"Bot": getGPTMessage(roomTopic, text)
    "Bot"->>-"Room": @userName [original message]\n\n------\n [GPT response]
    "Room"->>-"User": Display formatted response
```

In group chats, the response format includes:
1. Mention of the original sender
2. The original message
3. A separator
4. The ChatGPT response

Sources: [src/bot.ts:222-229]()

## Conversation History Management

The system maintains conversation history for each user or group chat to provide context to ChatGPT:

```mermaid
flowchart TD
    A["User Sends Message"] --> B["ChatGPT Bot Processing"]
    B --> C["DBUtils.addUserMessage()"]
    
    C --> D{"Token Limit Exceeded?
    isTokenOverLimit()"}
    D -->|"Yes"| E["Remove Oldest Messages
    splice(1,1)"]
    E --> D
    D -->|"No"| F["Add User Message
    to History"]
    
    F --> G["Get Chat Response"]
    G --> H["DBUtils.addAssistantMessage()"]
    
    H --> I{"Token Limit Exceeded?
    isTokenOverLimit()"}
    I -->|"Yes"| J["Remove Oldest Messages
    splice(1,1)"]
    J --> I
    I -->|"No"| K["Add Assistant Message
    to History"]
```

The conversation structure is composed of:
1. A system prompt message (default or user-defined)
2. An ordered list of user and assistant messages

To prevent exceeding token limits of the ChatGPT API, the system:
- Calculates token usage with `isTokenOverLimit()`
- Removes oldest messages when needed, preserving the system prompt
- Adds new messages only when under the token limit

Sources: [src/data.ts:69-101](), [src/utils.ts:27-33]()

## Response Handling and Delivery

After obtaining a response from OpenAI services, the system processes and delivers it:

```mermaid
flowchart TD
    A["Get Response from OpenAI"] --> B{"Contains Blocked Words?
    checkChatGPTBlockWords()"}
    B -->|"Yes"| C["Block Response"]
    B -->|"No"| D{"Response Too Long?
    > 500 chars"}
    D -->|"Yes"| E["Split into Chunks"]
    D -->|"No"| F["Send as Single Message"]
    E --> G["Send Each Chunk Sequentially"]
    F --> H["Message Delivered"]
    G --> H
```

The `trySay` method handles response delivery with these features:
- Blocks responses containing sensitive words
- Splits long responses (>500 characters) into multiple messages
- Sends messages sequentially to maintain order

Sources: [src/bot.ts:148-166]()

## Complete Message Flow

This diagram shows the entire message flow from reception to response:

```mermaid
sequenceDiagram
    participant "User" as "WeChat User"
    participant "Wechaty" as "Wechaty SDK"
    participant "Bot" as "ChatGPTBot"
    participant "DB" as "Memory System"
    participant "OpenAI" as "OpenAI Services"
    
    "User"->>+"Wechaty": Send message
    "Wechaty"->>+"Bot": onMessage(message)
    
    alt Audio Message
        "Bot"->>+"Bot": Save audio file
        "Bot"->>+"OpenAI": whisper(fileName)
        "OpenAI"-->>-"Bot": transcribed text
        "Bot"-->>-"User": Send transcription
    else Command Message (/cmd)
        "Bot"->>+"Bot": Parse command
        alt prompt command
            "Bot"->>+"DB": setPrompt(talkerName, prompt)
            "DB"-->>-"Bot": Updated
        else clear command
            "Bot"->>+"DB": clearHistory(talkerName)
            "DB"-->>-"Bot": Cleared
        else help command
            "Bot"-->>-"User": Send help text
        end
    else Image Request (/img)
        "Bot"->>+"OpenAI": dalle(talkerName, prompt)
        "OpenAI"-->>-"Bot": image URL
        "Bot"-->>-"User": Send image
    else ChatGPT Trigger
        "Bot"->>+"Bot": Clean message
        "Bot"->>+"DB": addUserMessage(talkerName, text)
        "Bot"->>+"DB": Get conversation history
        "DB"-->>-"Bot": Chat history
        "Bot"->>+"OpenAI": createChatCompletion()
        "OpenAI"-->>-"Bot": GPT response
        "Bot"->>+"DB": addAssistantMessage(talkerName, response)
        "Bot"-->>-"User": Send response
    end
```

Sources: [src/bot.ts:231-299](), [src/openai.ts:22-80]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [src/config.ts](src/config.ts)

</details>



This page provides a comprehensive overview of the configuration options and methods for the WeChat-ChatGPT system. Configuration in this system primarily uses environment variables that control API integration, chat behavior, and content filtering policies.

For information about deploying the configured system, see [Deployment](#4).

## Configuration System Overview

The WeChat-ChatGPT system uses a centralized configuration approach based on environment variables. These variables can be set either directly as system environment variables or through a `.env` file in the project root directory.

### Configuration Loading Process

```mermaid
graph TD
    ConfigSource["Configuration Sources"] --> EnvVars["Environment Variables"]
    ConfigSource --> EnvFile[".env File"]
    
    EnvVars --> ConfigModule["Config Module (config.ts)"]
    EnvFile --> ConfigModule
    
    ConfigModule --> IConfig["IConfig Interface"]
    
    IConfig --> ChatGPTBot["ChatGPTBot"]
    IConfig --> OpenAIService["OpenAI Service"]
```

The system loads configuration from both environment variables and the `.env` file (if present), with environment variables taking precedence. The configuration module (`config.ts`) processes these values to create a configuration object that follows the `IConfig` interface, which is then used throughout the application.

Sources: [src/config.ts:1-15]()

## Configuration Methods

There are two primary methods for configuring the WeChat-ChatGPT system:

### 1. Environment Variables

Set environment variables directly in your system or deployment platform:

```sh
export OPENAI_API_KEY=sk-your-api-key
export MODEL=gpt-3.5-turbo
```

### 2. .env File

Create a `.env` file in the root directory of the project based on the provided `.env.example` template:

```
OPENAI_API_KEY=sk-your-api-key
MODEL=gpt-3.5-turbo
TEMPERATURE=0.7
```

The `.env` file is particularly useful for local development and Docker Compose deployments.

Sources: [.env.example:1-8]()

## Configuration Options

The following table lists all available configuration options with their descriptions, default values, and examples:

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| API | OpenAI API endpoint | OpenAI default | https://api.openai.com/v1 |
| OPENAI_API_KEY | Your OpenAI API key | "123456789" (placeholder) | sk-abcdefg123456789 |
| MODEL | The ChatGPT model to use | "gpt-3.5-turbo" | "gpt-3.5-turbo" |
| TEMPERATURE | Sampling temperature (0-2) | 0.6 | 0.8 |
| CHAT_TRIGGER_RULE | Private chat triggering rules | "" (empty string) | "keyword" |
| DISABLE_GROUP_MESSAGE | Disable ChatGPT in group chats | false | true |
| CHAT_PRIVATE_TRIGGER_KEYWORD | Keyword to trigger ChatGPT in private chats | "" (empty string) | "chat" |
| BLOCK_WORDS | Words to block in user messages | [] (empty array) | "VPN,proxy" |
| CHATGPT_BLOCK_WORDS | Words to block in ChatGPT responses | [] (empty array) | "VPN,proxy" |
| WECHATY_PUPPET | Wechaty puppet to use | not set | wechaty-puppet-wechat |

Sources: [src/config.ts:5-15](), [.env.example:1-8](), [README.md:147-159]()

### Configuration Categories

```mermaid
graph LR
    Config["IConfig Interface"] --> API["API Settings"]
    Config --> OpenAI["OpenAI Settings"]
    Config --> ChatBehavior["Chat Behavior"]
    Config --> ContentFilter["Content Filtering"]
    
    API --> APIEndpoint["api: string"]
    
    OpenAI --> APIKey["openai_api_key: string"]
    OpenAI --> Model["model: string"]
    OpenAI --> Temp["temperature: number"]
    
    ChatBehavior --> TriggerRule["chatTriggerRule: string"]
    ChatBehavior --> PrivateTrigger["chatPrivateTriggerKeyword: string"]
    ChatBehavior --> DisableGroup["disableGroupMessage: boolean"]
    
    ContentFilter --> BlockWords["blockWords: string[]"]
    ContentFilter --> GPTBlockWords["chatgptBlockWords: string[]"]
```

Sources: [src/config.ts:5-15](), [src/interface.ts]()

### API Settings

- **API**: The custom API endpoint for ChatGPT. This is optional and only needed if you're using a proxy or custom endpoint instead of the standard OpenAI API.

### OpenAI Settings

- **OPENAI_API_KEY**: Your OpenAI API key. Required for authentication with the OpenAI API. Obtain from the [OpenAI platform](https://platform.openai.com/account/api-keys).
- **MODEL**: The model identifier to use for ChatGPT. Currently, only "gpt-3.5-turbo" and "gpt-3.5-turbo-0301" are supported.
- **TEMPERATURE**: Controls response randomness. Values range from 0 to 2:
  - Higher values (e.g., 0.8): More random, creative responses
  - Lower values (e.g., 0.2): More focused, deterministic responses

### Chat Behavior Settings

- **CHAT_TRIGGER_RULE**: Rules for triggering the bot in private chats.
- **DISABLE_GROUP_MESSAGE**: When set to "true", the bot will not respond in group chats.
- **CHAT_PRIVATE_TRIGGER_KEYWORD**: A keyword that must be included in private messages to trigger the bot. If empty, all messages will trigger the bot.

### Content Filtering

- **BLOCK_WORDS**: A comma-separated list of words that will be filtered from user messages. Messages containing these words will be ignored.
- **CHATGPT_BLOCK_WORDS**: A comma-separated list of words that will be filtered from ChatGPT responses. Responses containing these words will not be sent.

## Deployment-Specific Configuration

### Railway Deployment

For Railway, set environment variables during deployment:

1. Click the Railway deployment button from the [README.md]()
2. Enter your `OPENAI_API_KEY` during setup
3. Additional configuration can be set in the Railway dashboard under "Variables"

Sources: [README.md:54-60]()

### Fly.io Deployment

For Fly.io, set environment variables using the `flyctl secrets` command:

```sh
flyctl secrets set OPENAI_API_KEY="<YOUR OPENAI API KEY>" MODEL="<CHATGPT-MODEL>"
```

You can set additional configuration options using the same command format.

Sources: [README.md:62-95]()

### Docker Deployment

For Docker, pass environment variables using the `-e` flag:

```sh
docker run -d --name wechat-chatgpt \
    -e OPENAI_API_KEY=<YOUR OPENAI API KEY> \
    -e MODEL="gpt-3.5-turbo" \
    -e CHAT_PRIVATE_TRIGGER_KEYWORD="" \
    -v $(pwd)/data:/app/data/wechat-assistant.memory-card.json \
    holegots/wechat-chatgpt:latest
```

Sources: [README.md:97-111]()

### Docker Compose Deployment

For Docker Compose, create a `.env` file:

1. Copy the example configuration: `cp .env.example .env`
2. Edit the `.env` file with your settings
3. Start with Docker Compose: `docker-compose up -d`

Sources: [README.md:114-125]()

### NodeJS Deployment

For direct NodeJS deployment:

1. Clone the repository
2. Install dependencies: `npm install`
3. Copy and configure: `cp .env.example .env`
4. Edit the `.env` file with your settings
5. Start the application: `npm run dev`

Sources: [README.md:127-142]()

## Configuration Flow

The following sequence diagram illustrates how configuration values flow through the system components:

```mermaid
sequenceDiagram
    participant User as "User"
    participant EnvVars as "Environment Variables"
    participant EnvFile as ".env File"
    participant ConfigTS as "config.ts"
    participant Bot as "ChatGPTBot"
    participant OpenAIService as "OpenAI Service"
    
    User->>EnvVars: Set environment variables
    User->>EnvFile: Create .env file
    
    EnvFile->>ConfigTS: Load with dotenv
    EnvVars->>ConfigTS: Read with process.env
    
    ConfigTS->>ConfigTS: Create config object
    
    ConfigTS->>Bot: Provide configuration
    ConfigTS->>OpenAIService: Provide configuration
    
    Bot->>OpenAIService: Make API requests with config
    OpenAIService->>Bot: Return responses
```

This diagram shows how user-defined configuration is loaded by the system and propagated to the components that need it. The configuration is set by the user, loaded by the config module, and then used by the bot and OpenAI service.

Sources: [src/config.ts:1-15]()

## Example Configuration

Here's a complete example `.env` file with common settings:

```
API=https://api.openai.com/v1
OPENAI_API_KEY=sk-yourapikeyhere
MODEL=gpt-3.5-turbo
TEMPERATURE=0.7
CHAT_PRIVATE_TRIGGER_KEYWORD=chat
DISABLE_GROUP_MESSAGE=false
BLOCK_WORDS=casino,gambling,adult
CHATGPT_BLOCK_WORDS=illegal,harmful,unethical
WECHATY_PUPPET=wechaty-puppet-wechat
```

This configuration:
- Uses the standard OpenAI API endpoint
- Sets your OpenAI API key for authentication
- Uses the GPT-3.5 Turbo model
- Sets a balanced temperature for moderate creativity
- Requires messages to contain the word "chat" to trigger responses in private chats
- Allows responses in group chats
- Blocks user messages containing prohibited terms
- Prevents ChatGPT from sending responses with problematic content
- Uses the standard Wechaty puppet for WeChat integration

Sources: [.env.example:1-8]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [src/config.ts](src/config.ts)

</details>



This document provides a comprehensive reference for all environment variables used in the wechat-chatgpt system. Environment variables are the primary method for configuring the behavior of the system without modifying code. For information about runtime commands, see [Runtime Commands](#3.2).

## Overview of Configuration System

The wechat-chatgpt system uses environment variables for all aspects of configuration, from API credentials to chat behavior settings. These variables can be set through various methods depending on your deployment scenario (Docker, Railway, etc.).

### Environment Variable Loading Process

```mermaid
graph TD
    EnvFile[".env file"] --> DotEnv["dotenv.config()"]
    EnvSys["System Environment Variables"] --> ProcessEnv["process.env"]
    DotEnv --> ProcessEnv
    ProcessEnv --> ConfigModule["src/config.ts"]
    ConfigModule --> ConfigObject["config object"]
    ConfigObject --> Bot["ChatGPTBot"]
    ConfigObject --> OpenAI["OpenAI Service"]
```

Sources: [src/config.ts:1-15](), [.env.example:1-8]()

## Configuration Methods

Environment variables can be set differently based on your deployment method:

| Deployment Method | How to Set Environment Variables |
|-------------------|----------------------------------|
| Docker | Use `-e` flags with `docker run` command |
| Docker Compose | Define in `.env` file or `environment` section of docker-compose.yml |
| Railway | Set in the Railway dashboard under "Variables" |
| Fly.io | Use `flyctl secrets set` command |
| Node.js | Create a `.env` file in the project root or set in the shell |

### Configuration File Example

The project includes an `.env.example` file that serves as a template for creating your own `.env` file:

```mermaid
graph TD
    EnvExampleFile[".env.example"] -->|Copy to| EnvFile[".env"]
    EnvFile -->|Loaded by| DotEnv["dotenv.config()"]
    DotEnv -->|Sets| ProcessEnv["process.env variables"]
    ProcessEnv -->|Used by| ConfigTS["src/config.ts"]
    ConfigTS -->|Creates| ConfigObject["config object"]
    ConfigObject -->|Controls| ApplicationBehavior["Application Behavior"]
```

Sources: [.env.example:1-8](), [src/config.ts:1-15]()

## Environment Variables Reference

The following table provides details for all supported environment variables:

| Name | Default | Description | Example |
|------|---------|-------------|---------|
| API | https://api.openai.com | API endpoint of ChatGPT | https://custom-api.example.com/v1 |
| OPENAI_API_KEY | 123456789 | OpenAI API key (required) | sk-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX |
| MODEL | gpt-3.5-turbo | ID of the model to use | gpt-3.5-turbo-0301 |
| TEMPERATURE | 0.6 | Sampling temperature (0.0-2.0) | 0.8 |
| CHAT_TRIGGER_RULE | | Private chat triggering rules | |
| DISABLE_GROUP_MESSAGE | true | Prohibit ChatGPT use in group chats | true |
| CHAT_PRIVATE_TRIGGER_KEYWORD | | Keyword to trigger ChatGPT in private chat | assistant |
| BLOCK_WORDS | | Words to block in user messages (comma-separated) | VPN,proxy |
| CHATGPT_BLOCK_WORDS | | Words to block in ChatGPT responses (comma-separated) | VPN,proxy |
| WECHATY_PUPPET | wechaty-puppet-wechat | Wechaty puppet to use | wechaty-puppet-wechat |

Sources: [README.md:147-158](), [README_ZH.md:144-155](), [src/config.ts:5-15](), [.env.example:1-8]()

## Environment Variable Categories and Their Effects

The environment variables are organized into functional categories that control different aspects of the system:

```mermaid
graph TD
    EnvVars["Environment Variables"] --> APIConfig["API Configuration"]
    EnvVars --> ModelConfig["Model Configuration"]
    EnvVars --> ChatBehavior["Chat Behavior Configuration"]
    EnvVars --> ContentFiltering["Content Filtering"]
    
    APIConfig --> ApiEndpoint["API"]
    APIConfig --> ApiKey["OPENAI_API_KEY"]
    
    ModelConfig --> ModelSelection["MODEL"]
    ModelConfig --> ModelParams["TEMPERATURE"]
    
    ChatBehavior --> PrivateTrigger["CHAT_PRIVATE_TRIGGER_KEYWORD"]
    ChatBehavior --> TriggerRule["CHAT_TRIGGER_RULE"]
    ChatBehavior --> GroupDisable["DISABLE_GROUP_MESSAGE"]
    
    ContentFiltering --> BlockWords["BLOCK_WORDS"]
    ContentFiltering --> ResponseBlockWords["CHATGPT_BLOCK_WORDS"]
    
    ApiEndpoint --> OpenAIService["OpenAI Service"]
    ApiKey --> OpenAIService
    
    ModelSelection --> OpenAIService
    ModelParams --> OpenAIService
    
    PrivateTrigger --> ChatGPTBot["ChatGPTBot"]
    TriggerRule --> ChatGPTBot
    GroupDisable --> ChatGPTBot
    
    BlockWords --> ChatGPTBot
    ResponseBlockWords --> ChatGPTBot
```

Sources: [src/config.ts:5-15](), [README.md:147-158]()

### API Configuration

These variables control the connection to the OpenAI API service:

- **API**: Specifies the base URL for the OpenAI API. This is useful if you're using a custom OpenAI API proxy.
- **OPENAI_API_KEY**: Your OpenAI API key, required for authentication with the OpenAI service.

### Model Configuration

These variables affect the AI model behavior:

- **MODEL**: Determines which OpenAI model to use. Currently supports `gpt-3.5-turbo` and `gpt-3.5-turbo-0301`.
- **TEMPERATURE**: Controls randomness in the model's responses. Higher values (e.g., 0.8) make output more random, while lower values (e.g., 0.2) make it more deterministic.

### Chat Behavior Configuration

These variables control how the bot interacts with WeChat users:

- **CHAT_TRIGGER_RULE**: Defines rules for when the bot should be triggered in private chats.
- **DISABLE_GROUP_MESSAGE**: When set to `true`, prevents the bot from responding in group chats.
- **CHAT_PRIVATE_TRIGGER_KEYWORD**: Sets a keyword that must be included to trigger the bot in private chats. If empty, the bot responds to all messages.

### Content Filtering

These variables help control what content is allowed:

- **BLOCK_WORDS**: Comma-separated list of words that, if present in user messages, will cause the message to be ignored.
- **CHATGPT_BLOCK_WORDS**: Comma-separated list of words that, if present in ChatGPT's response, will prevent the response from being sent.

## Implementation Details

The environment variables are loaded into the application via the `config.ts` module, which uses dotenv to load variables from a `.env` file if present:

```mermaid
graph TD
    DotEnv["dotenv.config()"] -->|Loads| EnvFile[".env file if present"]
    DotEnv -->|Sets| ProcessEnv["process.env variables"]
    ProcessEnv -->|Used in| ConfigTS["src/config.ts"]
    ConfigTS -->|Creates| ConfigObject["config object with defaults"]
    ConfigObject -->|Exports as| ConfigExport["config constant"]
    ConfigExport -->|Imported by| OtherModules["Other system modules"]
```

The configuration module parses string values from environment variables into appropriate types:
- String values are used directly
- Boolean values are derived from string comparison (`=== "true"`)
- Numeric values are parsed with `parseFloat()`
- Arrays are created by splitting comma-separated strings

Sources: [src/config.ts:1-15]()

## Deployment-Specific Configuration Examples

### Docker

When using Docker, environment variables are passed using the `-e` flag:

```
docker run -d --name wechat-chatgpt \
    -e OPENAI_API_KEY=sk-your-api-key \
    -e MODEL="gpt-3.5-turbo" \
    -e CHAT_PRIVATE_TRIGGER_KEYWORD="" \
    holegots/wechat-chatgpt:latest
```

Sources: [README.md:99-108]()

### Docker Compose

With Docker Compose, environment variables can be defined in a `.env` file in the same directory as your `docker-compose.yml`:

```
# Copy .env.example to .env and edit
cp .env.example .env
# Start containers with environment variables loaded from .env
docker-compose up -d
```

Sources: [README.md:114-125]()

### Railway

For Railway deployment, environment variables are set through the Railway dashboard interface or during the initial deployment:

1. Click the Railway deployment button
2. Fill in the required environment variables (at minimum, `OPENAI_API_KEY`)
3. Deploy the application

Sources: [README.md:54-60]()

### Fly.io

For Fly.io deployment, environment variables are set using the `flyctl secrets set` command:

```
flyctl secrets set OPENAI_API_KEY="your-api-key" MODEL="gpt-3.5-turbo"
```

Sources: [README.md:86-91]()

## Troubleshooting

Common issues related to environment variables:

1. **Missing API Key**: If you see authentication errors, ensure `OPENAI_API_KEY` is set correctly.
2. **Incorrect Model**: If you encounter model-related errors, ensure `MODEL` is set to a supported value.
3. **Variables Not Loading**: Ensure your `.env` file is in the correct location or that variables are set correctly for your deployment method.

If using a custom OpenAI API proxy, verify the `API` environment variable points to the correct endpoint.

Sources: [README.md:147-158](), [README.md:160-176]()

---

# Page: Runtime Commands

# Runtime Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [src/bot.ts](src/bot.ts)

</details>



This document details the runtime commands available in the WeChat-ChatGPT system. These commands allow users to control and interact with the ChatGPT bot directly from the WeChat interface while the service is running. The commands provide functionality for getting help, setting custom prompts, clearing conversation history, and generating images using DALL-E.

For information about configuring the system through environment variables, see [Environment Variables](#3.1).

## Command Structure and Implementation

Runtime commands in the WeChat-ChatGPT system are defined as an array of `ICommand` objects within the `ChatGPTBot` class. Each command follows a consistent interface structure:

```mermaid
classDiagram
    class ICommand {
        +string name
        +string description
        +function exec(talker, text): Promise<void>
    }
    
    class ChatGPTBot {
        -ICommand[] commands
        +command(contact, rawText): Promise<void>
        +onMessage(message): Promise<void>
    }
    
    ChatGPTBot -- ICommand : Contains array of
```

Sources: [src/bot.ts:29-33](), [src/bot.ts:54-93]()

## Available Commands

### Command Summary

| Command | Description | Implementation |
|---------|-------------|----------------|
| `/cmd help` | Displays help information with available commands | [src/bot.ts:55-70]() |
| `/cmd prompt <PROMPT>` | Sets a custom prompt for the current conversation | [src/bot.ts:71-81]() |
| `/cmd clear` | Clears all conversation history since the last boot | [src/bot.ts:82-92]() |
| `/img <PROMPT>` | Generates an image based on the provided prompt using DALL-E | Special handling in [src/bot.ts:271-284]() |

### `/cmd help`

Displays help information with a list of available commands and their descriptions.

**Implementation Details:**
The system displays a formatted message containing all available commands and their descriptions through the `trySay` method of the `ChatGPTBot` class.

Sources: [src/bot.ts:55-70]()

### `/cmd prompt <PROMPT>`

Sets a custom prompt for the current conversation. This allows you to customize ChatGPT's behavior for a specific conversation.

**Implementation Details:**
The system stores the provided prompt in the `DBUtils` memory system associated with the current conversation identifier (either a contact name or room topic). This prompt will be used in future interactions with ChatGPT for this specific conversation.

Sources: [src/bot.ts:71-81]()

### `/cmd clear`

Clears all conversation history since the last boot of the system. This is useful when you want to start a fresh conversation with ChatGPT without previous context.

**Implementation Details:**
The system uses `DBUtils.clearHistory()` to remove all stored messages for the current conversation from the memory system.

Sources: [src/bot.ts:82-92]()

### `/img <PROMPT>`

Generates an image based on the provided prompt using DALL-E.

**Implementation Details:**
Unlike the other commands, `/img` is processed directly in the `onMessage` method rather than through the command handler. The system extracts the prompt from the message, calls the DALL-E API via the `dalle` function, and sends the generated image back to the user.

Sources: [src/bot.ts:271-284]()

## Command Processing Flow

The following sequence diagram illustrates how commands are processed in the system:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Wechaty as "Wechaty SDK"
    participant Bot as "ChatGPTBot.onMessage()"
    participant CmdHandler as "ChatGPTBot.command()"
    participant DBUtils as "DBUtils Memory System"
    
    User->>Wechaty: Send message "/cmd help"
    Wechaty->>Bot: onMessage(message)
    Bot->>Bot: Check if message starts with "/cmd "
    Bot->>CmdHandler: command(talker, "help")
    CmdHandler->>CmdHandler: Find command by name in commands array
    alt command found
        CmdHandler->>CmdHandler: Execute command.exec(talker, args)
        alt help command
            CmdHandler->>User: Send help text via trySay()
        else prompt command
            CmdHandler->>DBUtils: setPrompt(talkerName, prompt)
        else clear command
            CmdHandler->>DBUtils: clearHistory(talkerName)
        end
    else command not found
        CmdHandler->>CmdHandler: Do nothing
    end
```

Sources: [src/bot.ts:104-112](), [src/bot.ts:260-268]()

## Message Command Detection

The WeChat-ChatGPT system handles commands as part of its message processing pipeline. Here's a simplified flow of how commands are detected and processed:

```mermaid
flowchart TD
    A["onMessage(message)"] --> B{"Is message text?"}
    B -->|No| C["Process as non-text message"]
    B -->|Yes| D{"Starts with '/cmd '?"}
    
    D -->|Yes| E["Extract command content"]
    D -->|No| F{"Starts with '/img'?"}
    
    E --> G["command(talker, cmdContent)"]
    G --> H{"Find command by name"}
    
    H -->|"help"| I["Show help text"]
    H -->|"prompt"| J["Set custom prompt in DBUtils"]
    H -->|"clear"| K["Clear conversation history in DBUtils"]
    
    F -->|Yes| L["Generate image with DALL-E"]
    F -->|No| M["Process as normal message"]
```

Sources: [src/bot.ts:231-298]()

## Context Awareness

Commands are context-aware, meaning they behave differently in private chats versus group chats:

- In private chats, the talker is a `ContactImpl` object, and the conversation identifier is the contact's name
- In group chats, the talker is a `RoomImpl` object, and the conversation identifier is the room's topic

This distinction is important for commands like `/cmd prompt` and `/cmd clear`, which store data associated with the specific conversation context.

```typescript
// Example from the prompt command implementation
if (talker instanceof RoomImpl) {
  DBUtils.setPrompt(await talker.topic(), prompt);
} else {
  DBUtils.setPrompt(talker.name(), prompt);
}
```

Sources: [src/bot.ts:75-79](), [src/bot.ts:86-90]()

## Usage Examples

### Example 1: Getting Help
```
User: /cmd help
Bot:
========
/cmd help
# 显示帮助信息
/cmd prompt <PROMPT>
# 设置当前会话的 prompt 
/img <PROMPT>
# 根据 prompt 生成图片
/cmd clear
# 清除自上次启动以来的所有会话
========
```

### Example 2: Setting a Custom Prompt
```
User: /cmd prompt You are a helpful assistant that speaks like Shakespeare.
(System stores the prompt - no direct response, but future ChatGPT responses will use this prompt)
```

### Example 3: Clearing Conversation History
```
User: /cmd clear
(System clears conversation history - no direct response)
```

### Example 4: Generating an Image
```
User: /img a beautiful sunset over the ocean
Bot: (Sends an image of a sunset over the ocean generated by DALL-E)
```

Sources: [src/bot.ts:58-69](), [README.md:178-184]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides a comprehensive overview of the deployment options available for the wechat-chatgpt system. It covers both managed Platform-as-a-Service (PaaS) solutions and self-hosted deployment methods. For information about configuring the system after deployment, see the [Configuration](#3) page.

## Deployment Options Overview

The wechat-chatgpt system offers several deployment methods, categorized into PaaS solutions for managed deployments and self-hosted options for greater control. Each method has its own advantages and setup requirements.

### Deployment Options Diagram

```mermaid
flowchart TD
    Start["Deploy wechat-chatgpt"] --> DeploymentChoice{"Choose Deployment Method"}
    
    DeploymentChoice -->|"PaaS"| PaaSOptions{"PaaS Options"}
    DeploymentChoice -->|"Self-hosted"| SelfHostedOptions{"Self-hosted Options"}
    
    PaaSOptions --> Railway["Railway"]
    PaaSOptions --> FlyIO["Fly.io"]
    
    SelfHostedOptions --> Docker["Docker"]
    SelfHostedOptions --> DockerCompose["Docker Compose"]
    SelfHostedOptions --> NodeJS["NodeJS"]
    
    Railway --> RailwayConfig["Configure with OPENAI_API_KEY"]
    FlyIO --> FlyIOConfig["Configure with flyctl"]
    
    Docker --> DockerConfig["Run with environment variables"]
    DockerCompose --> ComposeConfig["Configure .env file and run"]
    NodeJS --> NodeConfig["Clone, install dependencies, and run"]
    
    subgraph "Environment Configuration Required"
        RailwayConfig
        FlyIOConfig
        DockerConfig
        ComposeConfig
        NodeConfig
    end
```

Sources: [README.md:47-52]()

## PaaS Deployment Options

PaaS (Platform as a Service) options provide managed infrastructure for deploying wechat-chatgpt with minimal setup. The system supports two primary PaaS platforms: Railway and Fly.io.

### PaaS Deployment Flow

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant Platform as "PaaS Platform (Railway/Fly.io)"
    participant Main as "src/main.ts"
    participant Bot as "ChatGPTBot (src/bot.ts)"
    participant OpenAI as "OpenAI Service (src/openai.ts)"
    
    User->>Platform: Deploy repository code
    User->>Platform: Set OPENAI_API_KEY and other env vars
    Platform->>Main: Build and start application
    Main->>Bot: Initialize ChatGPTBot
    Main->>Bot: Register event handlers
    Bot->>OpenAI: Initialize OpenAI service
    Bot-->>User: Generate QR code (logs)
    User->>User: Scan QR code with WeChat
    User->>Bot: Send message via WeChat
    Bot->>OpenAI: Process message with OpenAI API
    OpenAI-->>Bot: Return response
    Bot-->>User: Send response via WeChat
```

Sources: [README.md:54-96]()

### Railway Deployment

Railway offers a simple deployment solution with $5 or 500 hours of free runtime per month.

To deploy wechat-chatgpt on Railway:

1. Click the Railway deployment button in the project README or navigate to the Railway deployment page
2. Click the "Deploy Now" button
3. Fill in the repository name and `OPENAI_API_KEY` (requires a linked GitHub account)
4. Click the "Deploy" button to start the deployment process
5. Click the "View Logs" button and wait for the deployment to complete
6. Scan the QR code shown in the logs with your WeChat account to login

Sources: [README.md:54-60]()

### Fly.io Deployment

Fly.io offers free bills up to $5 (Free Allowances of 3x 256MB apps are not included in the bill).

To deploy wechat-chatgpt on Fly.io:

1. Install the flyctl command-line tool:
   ```shell
   # macOS
   brew install flyctl
   # Windows
   scoop install flyctl
   # Linux
   curl https://fly.io/install.sh | sh
   ```

2. Clone the project and navigate to the directory:
   ```shell
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git && cd wechat-chatgpt
   ```

3. Create a new app:
   ```shell
   flyctl launch
   ```
   When prompted:
   - Do not copy configuration to the new app
   - Enter a name for your app or leave blank for an auto-generated name
   - Select a region close to your location
   - Do not set up a PostgreSQL database
   - Do not deploy yet

4. Configure environment variables:
   ```shell
   flyctl secrets set OPENAI_API_KEY="<YOUR OPENAI API KEY>" MODEL="<CHATGPT-MODEL>"
   ```

5. Deploy the application:
   ```shell
   flyctl deploy
   ```

6. View logs to scan the QR code:
   ```shell
   flyctl logs
   ```

> **Important**: Allocate at least 512MB of memory to the application to avoid memory overflow issues.

Sources: [README.md:62-96]()

## Self-hosted Deployment Options

Self-hosted options provide more control over the deployment environment. The system supports three self-hosted deployment methods: Docker, Docker Compose, and direct NodeJS deployment.

### Self-hosted Deployment Flow

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant System as "Host System"
    participant Main as "src/main.ts"
    participant Bot as "ChatGPTBot (src/bot.ts)"
    participant DB as "Memory Storage (src/data.ts)"
    
    alt Docker Deployment
        User->>System: Pull Docker image
        User->>System: Run container with env vars
    else Docker Compose Deployment
        User->>System: Configure .env file
        User->>System: Run docker-compose up
    else NodeJS Deployment
        User->>System: npm install & configure .env
        User->>System: npm run dev
    end
    
    System->>Main: Start application
    Main->>Bot: Initialize ChatGPTBot
    Bot->>DB: Initialize conversation storage
    Main-->>User: Generate QR code (logs)
    User->>User: Scan QR code with WeChat
```

Sources: [README.md:97-142](), [Dockerfile:1-14](), [docker-compose.yml:1-9]()

### Docker Deployment

Docker provides an isolated container environment for running wechat-chatgpt. The Dockerfile includes Node.js, Chrome browser (required for WeChat web interface), and X Virtual Frame Buffer for headless operation.

To deploy using Docker:

1. Pull the latest Docker image:
   ```shell
   docker pull holegots/wechat-chatgpt:latest
   ```

2. Run the container with environment variables:
   ```shell
   docker run -d --name wechat-chatgpt \
       -e OPENAI_API_KEY=<YOUR OPENAI API KEY> \
       -e MODEL="gpt-3.5-turbo" \
       -e CHAT_PRIVATE_TRIGGER_KEYWORD="" \
       -v $(pwd)/data:/app/data/wechat-assistant.memory-card.json \
       holegots/wechat-chatgpt:latest
   ```

3. View the logs to scan the QR code:
   ```shell
   docker logs -f wechat-chatgpt
   ```

Sources: [README.md:97-111](), [Dockerfile:1-14]()

### Docker Compose Deployment

Docker Compose simplifies container management by using a configuration file to define services.

To deploy using Docker Compose:

1. Clone the repository:
   ```shell
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git && cd wechat-chatgpt
   ```

2. Copy the example environment file and edit it:
   ```shell
   cp .env.example .env
   vim .env  # Edit with your preferred text editor
   ```

3. Start the container:
   ```shell
   docker-compose up -d
   ```

4. View the logs to scan the QR code:
   ```shell
   docker logs -f wechat-chatgpt
   ```

The Docker Compose file defines a service named `wechat-chatgpt` that builds from the Dockerfile and mounts a volume for persistent storage of the WeChat session data.

Sources: [README.md:113-125](), [docker-compose.yml:1-9]()

### NodeJS Deployment

Direct NodeJS deployment is suitable for development or when you need full control over the environment.

To deploy using NodeJS:

1. Ensure you have NodeJS version 18.0.0 or higher installed

2. Clone the repository:
   ```shell
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git && cd wechat-chatgpt
   ```

3. Install dependencies:
   ```shell
   npm install
   ```

4. Copy the example environment file and edit it:
   ```shell
   cp .env.example .env
   vim .env  # Edit with your preferred text editor
   ```

5. Start the application:
   ```shell
   npm run dev
   ```

6. Scan the QR code displayed in the terminal with your WeChat account

Sources: [README.md:126-142]()

## Post-Deployment Configuration

After deployment, you must configure the system using environment variables. For a complete list of available environment variables and their descriptions, see the [Configuration](#3) page.

Key environment variables include:

| Variable | Description | Default |
|----------|-------------|---------|
| API | API endpoint of ChatGPT | https://api.openai.com |
| OPENAI_API_KEY | Your OpenAI API key | Required |
| MODEL | ChatGPT model to use | gpt-3.5-turbo |
| TEMPERATURE | Response randomness (0-2) | 0.6 |
| CHAT_TRIGGER_RULE | Private chat triggering rules | |
| DISABLE_GROUP_MESSAGE | Disable ChatGPT in group chats | true |
| CHAT_PRIVATE_TRIGGER_KEYWORD | Keyword to trigger ChatGPT in private chats | "" (empty string) |
| BLOCK_WORDS | Chat blocker words | "VPN" |
| CHATGPT_BLOCK_WORDS | Words to block in ChatGPT responses | "VPN" |

Regardless of the deployment method, you'll need to scan a QR code with your WeChat account to log in. This QR code is displayed in the application logs.

> **Note**: Ensure your WeChat account can log in to [WeChat on web](https://wx.qq.com/).

Sources: [README.md:143-159]()

## Deployment Architecture

This diagram illustrates how the deployment options integrate with the wechat-chatgpt system architecture:

```mermaid
graph TD
    User["WeChat User"] <--> WeChat["WeChat Platform"]
    WeChat <--> Wechaty["Wechaty SDK"]
    Wechaty <--> ChatGPTBot["ChatGPTBot (src/bot.ts)"]
    ChatGPTBot <--> OpenAIAPI["OpenAI Service (src/openai.ts)"]
    ChatGPTBot <--> Config["Configuration (src/config.ts)"]
    ChatGPTBot <--> DBUtils["Memory Storage (src/data.ts)"]
    
    subgraph "Deployment Options"
        Railway["Railway"]
        FlyIO["Fly.io"]
        Docker["Docker"]
        DockerCompose["Docker Compose"]
        NodeJS["NodeJS"]
    end
    
    Railway -->|"Hosts"| EntryPoint["src/main.ts"]
    FlyIO -->|"Hosts"| EntryPoint
    Docker -->|"Containerizes"| EntryPoint
    DockerCompose -->|"Orchestrates"| EntryPoint
    NodeJS -->|"Runs"| EntryPoint
    
    EntryPoint --> Wechaty
    EntryPoint --> ChatGPTBot
    
    subgraph "Docker Container Architecture"
        DockerNode["Node:19 Base Image"]
        Chrome["Google Chrome"]
        Xvfb["X Virtual Frame Buffer"]
        DepsNode["npm dependencies"]
        AppFiles["Application Source Files"]
    end
    
    Docker --- DockerNode
    DockerNode --- Chrome
    DockerNode --- Xvfb
    DockerNode --- DepsNode
    DockerNode --- AppFiles
```

Sources: [README.md:1-200](), [Dockerfile:1-14](), [docker-compose.yml:1-9]()

## Comparison of Deployment Options

| Deployment Method | Complexity | Control | Scalability | Free Tier | Best For |
|-------------------|------------|---------|-------------|-----------|----------|
| Railway | Low | Low | High | Yes (500h/mo) | Quick deployment, minimal setup |
| Fly.io | Medium | Medium | High | Yes ($5/mo) | Geographically distributed deployment |
| Docker | Medium | High | Manual | N/A | Production with existing Docker infrastructure |
| Docker Compose | Medium | High | Manual | N/A | Multi-container environments |
| NodeJS | High | Highest | Manual | N/A | Development and testing |

Sources: [README.md:47-142]()

## Troubleshooting

Common deployment issues include:

1. **QR Code Not Displaying**: Ensure proper access to the logs of your deployed application.

2. **Memory Issues**: For Fly.io deployments, allocate at least 512MB of memory to prevent out-of-memory errors.

3. **Unauthorized Access**: Verify your OpenAI API key is correctly set in the environment variables.

4. **WeChat Login Issues**: Ensure your WeChat account supports web login. Some accounts, particularly recently created ones, may not have this capability.

5. **Container Crashes**: Check logs for errors. Often this is due to missing environment variables or insufficient resources.

Sources: [README.md:143-159]()

---

# Page: PaaS Deployment

# PaaS Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/images/railway-deployed.png](docs/images/railway-deployed.png)
- [docs/images/railway-deploying.png](docs/images/railway-deploying.png)
- [docs/images/railway-succeed.png](docs/images/railway-succeed.png)

</details>



This page explains how to deploy the WeChat-ChatGPT system using Platform as a Service (PaaS) options. PaaS provides a managed cloud environment where you can run your application without dealing with infrastructure management. This document covers deployment procedures for the two supported PaaS platforms: Railway and Fly.io.

For self-hosted deployment options, please refer to [Docker Deployment](#4.2) or [NodeJS Deployment](#4.3).

## PaaS Deployment Overview

PaaS (Platform as a Service) simplifies application deployment by abstracting away infrastructure management. For WeChat-ChatGPT, PaaS deployment offers several advantages:

- Zero server management overhead
- Simplified deployment process
- Automatic scaling (depending on the platform)
- Free tier options suitable for personal use

The WeChat-ChatGPT system officially supports deployment on two PaaS platforms:

| Platform | Free Tier Offering | Memory Recommendation |
|----------|-------------------|----------------------|
| Railway  | $5 or 500 hours/month | Default is sufficient |
| Fly.io   | Up to $5/month (3x 256MB VMs free) | 512MB recommended |

### PaaS Deployment Architecture

```mermaid
flowchart TD
    User["User"]
    
    subgraph "PaaS Platform"
        EnvVars["Environment Variables\n(OPENAI_API_KEY, MODEL, etc.)"]
        App["WeChat-ChatGPT Application"]
    end
    
    subgraph "External Services"
        WeChat["WeChat Platform"]
        OpenAI["OpenAI API"]
    end
    
    subgraph "Core Components"
        Config["config.ts\n(Configuration System)"]
        Bot["bot.ts\n(ChatGPTBot)"]
        OpenAIModule["openai.ts\n(API Integration)"]
        DataStorage["data.ts\n(Memory System)"]
    end
    
    User -->|"Deploy & Configure"| EnvVars
    EnvVars -->|"Provides configuration"| App
    App -->|"Contains"| Core
    User -->|"Scan QR code"| WeChat
    
    WeChat ---|"Communicates with"| Bot
    Bot ---|"Uses"| OpenAIModule
    OpenAIModule ---|"Calls"| OpenAI
    Bot ---|"Stores conversation"| DataStorage
    Config ---|"Reads"| EnvVars
    Bot ---|"Uses"| Config
```

Sources:
- README.md
- High-Level Architecture Diagram from system overview

## Railway Deployment

Railway offers a straightforward deployment process with a free tier that includes $5 or 500 hours of runtime per month.

### Prerequisites

- GitHub account (Railway uses GitHub for authentication)
- OpenAI API key

### Deployment Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant Railway as "Railway Platform"
    participant GH as "GitHub"
    participant App as "WeChat-ChatGPT App"
    
    User->>Railway: Click "Deploy on Railway" button
    Railway->>GH: Connect with GitHub account
    User->>Railway: Enter repository name
    User->>Railway: Add OPENAI_API_KEY
    User->>Railway: Click "Deploy"
    Railway->>App: Clone repository and deploy
    Railway->>App: Configure environment variables
    User->>Railway: Click "View Logs"
    Railway->>User: Show WeChat login QR code
    User->>App: Scan QR code with WeChat
```

Follow these steps to deploy on Railway:

1. Click the Railway button in the project README or visit [Railway](https://railway.app/template/dMLG70?referralCode=bIYugQ)
2. Click the "Deploy Now" button
3. Fill in the repository name and `OPENAI_API_KEY` (requires GitHub account)
4. Click the "Deploy" button
5. Click the "View Logs" button and wait for the deployment to complete
6. Scan the QR code displayed in the logs with your WeChat to log in

Sources:
- README.md:54-60
- railway-succeed.png (in docs/images)

## Fly.io Deployment

Fly.io provides a free tier with up to $5 of usage (with 3x 256MB VMs not counting toward this limit).

### Prerequisites

- [flyctl](https://fly.io/docs/getting-started/installing-flyctl/) installed
- Fly.io account
- Git installed on your local machine
- OpenAI API key

### Deployment Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant Terminal as "Local Terminal"
    participant Fly as "Fly.io Platform"
    participant App as "WeChat-ChatGPT App"
    
    User->>Terminal: Install flyctl
    User->>Terminal: git clone repository
    User->>Terminal: cd wechat-chatgpt
    User->>Terminal: flyctl launch
    Terminal->>Fly: Initialize app
    Fly->>User: Configuration prompts
    User->>Fly: Respond to prompts
    User->>Terminal: Set environment variables
    Terminal->>Fly: flyctl secrets set OPENAI_API_KEY="key" MODEL="model"
    User->>Terminal: flyctl deploy
    Terminal->>Fly: Deploy application
    Fly->>App: Create and configure app
    User->>Terminal: View logs (flyctl logs)
    Terminal->>User: Show WeChat login QR code
    User->>App: Scan QR code with WeChat
```

Follow these steps to deploy on Fly.io:

1. Install flyctl:
   ```shell
   # macOS
   brew install flyctl
   # Windows
   scoop install flyctl
   # Linux
   curl https://fly.io/install.sh | sh
   ```

2. Clone the project and enter the project directory:
   ```shell
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git && cd wechat-chatgpt
   ```

3. Create a new app:
   ```shell
   flyctl launch
   ```
   Answer the prompts as follows:
   - Would you like to copy its configuration to the new app? No
   - App Name (leave blank to use an auto-generated name): <YOUR APP NAME>
   - Select region: <YOUR CHOSEN REGION>
   - Would you like to setup a Postgresql database now? No
   - Would you like to deploy now? No

4. Configure the environment variables:
   ```shell
   flyctl secrets set OPENAI_API_KEY="<YOUR OPENAI API KEY>" MODEL="<CHATGPT-MODEL>"
   ```

5. Deploy the app:
   ```shell
   flyctl deploy
   ```

6. View the logs to see the QR code for WeChat login:
   ```shell
   flyctl logs
   ```

> **Important**: Allocate at least 512MB memory for the application to meet requirements.

Sources:
- README.md:62-95

## Memory Considerations

When deploying on Fly.io, it's important to allocate sufficient memory to the application. The recommended minimum is 512MB.

Railway typically provides adequate resources by default, but you can adjust them if needed through the Railway dashboard.

## Environment Variables

The application's behavior can be customized through environment variables. The most important for PaaS deployment are:

| Variable | Description | Required |
|----------|-------------|----------|
| OPENAI_API_KEY | Your OpenAI API key | Yes |
| MODEL | ChatGPT model to use (e.g., "gpt-3.5-turbo") | No |
| CHAT_PRIVATE_TRIGGER_KEYWORD | Keyword to trigger ChatGPT in private chats | No |

For a complete list of environment variables, see [Environment Variables](#3.1).

Sources:
- README.md:146-158

## Verifying Deployment

After deploying your application, you should:

1. Check the logs to ensure the application has started successfully
2. Look for a QR code in the logs
3. Scan the QR code with your WeChat to log in
4. Test the bot by sending a message

> **Note**: Make sure your WeChat account can log in to [WeChat on web](https://wx.qq.com/)

## Troubleshooting

### Common Issues

1. **No QR code appears in logs**: 
   - Check for error messages in the logs
   - Verify that environment variables are correctly set
   - Ensure sufficient memory is allocated (especially on Fly.io)

2. **Authentication failures**:
   - Verify your WeChat account can use Web WeChat
   - Some WeChat accounts may be restricted from using Web WeChat

3. **Bot not responding**:
   - Check if your OpenAI API key is valid
   - Verify that you have sufficient credit in your OpenAI account
   - Check the logs for error messages

### Log Access

- **Railway**: Access logs through the Railway dashboard
- **Fly.io**: Use `flyctl logs` to view logs

## Platform Management

### Railway Management

- Access the Railway dashboard to view logs, manage environment variables, and monitor resources
- You can restart or redeploy your application from the dashboard

### Fly.io Management

Common flyctl commands:

```shell
# View logs
flyctl logs

# Check status
flyctl status

# Restart the app
flyctl restart

# Update environment variables
flyctl secrets set KEY="VALUE"
```

Sources:
- README.md

## Alternative Deployment Options

If PaaS deployment doesn't meet your needs, consider:

- [Docker Deployment](#4.2) for containerized self-hosting
- [NodeJS Deployment](#4.3) for direct NodeJS installation

These options provide more control but require more manual setup and management.

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/publish-docker-hub.yml](.github/workflows/publish-docker-hub.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docker-compose.yml](docker-compose.yml)

</details>



This document explains how to deploy the WeChat-ChatGPT integration system using Docker and Docker Compose. Docker provides a consistent and isolated environment for running the application, making it easier to manage dependencies and ensure reliable operation across different platforms. For other deployment options, see [PaaS Deployment](#4.1) or [NodeJS Deployment](#4.3).

## Overview

The Docker deployment option allows you to run the WeChat-ChatGPT integration system in a containerized environment. This approach is recommended for self-hosted deployments due to its stability and ease of setup. The system provides two Docker-based deployment methods:

1. Using the pre-built Docker image from Docker Hub
2. Using Docker Compose with a configuration file

## Docker Container Architecture

```mermaid
flowchart TD
    User([WeChat User]) <--> WeChat[WeChat Platform]
    WeChat <--> DockerContainer["Docker Container (wechat-chatgpt)"]
    
    subgraph "Docker Container Components"
        Wechaty["Wechaty SDK"]
        ChatGPTBot["src/bot.ts: ChatGPTBot"]
        OpenAI["src/openai.ts: OpenAI Services"]
        DBUtils["src/data.ts: Memory System"]
    end
    
    DockerContainer --> Wechaty
    Wechaty --> ChatGPTBot
    ChatGPTBot --> OpenAI
    ChatGPTBot --> DBUtils
    
    OpenAI <--> OpenAIAPI["OpenAI API (External)"]
    
    DockerEnvVars["Environment Variables\n- OPENAI_API_KEY\n- MODEL\n- etc."] --> DockerContainer
    DockerVolume["Docker Volume\n(wechat-assistant.memory-card.json)"] <--> DockerContainer
```

Sources: [Dockerfile:1-14](), [docker-compose.yml:1-9](), [README.md:97-111]()

## Prerequisites

Before deploying with Docker, ensure you have:

1. Docker installed on your system
2. OpenAI API key (obtain from [OpenAI Platform](https://platform.openai.com/account/api-keys))
3. A WeChat account that can log in to [WeChat on web](https://wx.qq.com/)

## Deployment Methods

### Method 1: Using Pre-built Docker Image

The project maintains an official Docker image at Docker Hub called `holegots/wechat-chatgpt`.

```mermaid
sequenceDiagram
    participant User as System Administrator
    participant Docker as Docker Engine
    participant Image as Docker Hub Image
    participant Container as wechat-chatgpt Container
    participant WeChat as WeChat Platform
    
    User->>Docker: docker pull holegots/wechat-chatgpt
    Docker->>Image: Pull image
    Image-->>Docker: Image downloaded
    User->>Docker: docker run with environment variables
    Docker->>Container: Create and start container
    Container-->>User: Display QR code in logs
    User->>WeChat: Scan QR code with WeChat
    WeChat-->>Container: Authentication complete
    Note over Container: Container running and ready to process messages
```

Sources: [README.md:97-111](), [.github/workflows/publish-docker-hub.yml:1-46]()

To deploy using the pre-built Docker image:

1. Pull the latest image:
   ```bash
   docker pull holegots/wechat-chatgpt:latest
   ```

2. Run the container with your configuration:
   ```bash
   docker run -d --name wechat-chatgpt \
       -e OPENAI_API_KEY=<YOUR OPENAI API KEY> \
       -e MODEL="gpt-3.5-turbo" \
       -e CHAT_PRIVATE_TRIGGER_KEYWORD="" \
       -v $(pwd)/data:/app/data/wechat-assistant.memory-card.json \
       holegots/wechat-chatgpt:latest
   ```

3. View the QR code in logs to log in to WeChat:
   ```bash
   docker logs -f wechat-chatgpt
   ```

Sources: [README.md:97-111]()

### Method 2: Using Docker Compose

Docker Compose simplifies deployment by managing container configuration through a YAML file and environment variables file.

```mermaid
flowchart TD
    DockerCompose["docker-compose.yml"] --> DockerImage["wechat-chatgpt image"]
    EnvFile[".env file"] --> DockerCompose
    DockerImage --> Container["wechat-chatgpt container"]
    Volume["Volume:\n./data/wechat-assistant.memory-card.json"] <--> Container
    
    subgraph "Container Configuration"
        EnvVars["Environment Variables\n(from .env file)"]
    end
    
    EnvFile --> EnvVars
    EnvVars --> Container
```

Sources: [docker-compose.yml:1-9](), [README.md:114-125]()

To deploy using Docker Compose:

1. Clone the repository (if you haven't already):
   ```bash
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git
   cd wechat-chatgpt
   ```

2. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

3. Edit the `.env` file with your configuration:
   ```bash
   vim .env
   ```

4. Start the container using Docker Compose:
   ```bash
   docker compose up -d
   ```

5. View the logs to scan the QR code:
   ```bash
   docker logs -f wechat-chatgpt
   ```

Sources: [README.md:114-125](), [docker-compose.yml:1-9]()

## Container Structure

The Docker container is built using a multi-stage Dockerfile that:

1. Uses Node.js 19 as the base image
2. Installs Google Chrome and Chromium for browser automation (required by Wechaty)
3. Sets up Xvfb for running headless browser operations
4. Installs dependencies and copies application files
5. Runs the application using a virtual framebuffer

| Layer | Purpose |
|-------|---------|
| Base Image | Node.js 19 |
| System Dependencies | Chrome, Chromium, Xvfb |
| Application Files | Source code and package.json |
| Entrypoint | Runs application with Xvfb |

Sources: [Dockerfile:1-14]()

## Configuration

The Docker container can be configured using environment variables:

| Environment Variable | Description | Default | Example |
|----------------------|-------------|---------|---------|
| OPENAI_API_KEY | Your OpenAI API Key | - | sk-abcdefghijklmnopqrstuvwxyz123456 |
| MODEL | The OpenAI model to use | gpt-3.5-turbo | gpt-3.5-turbo-0301 |
| TEMPERATURE | Sampling temperature for responses | 0.6 | 0.8 |
| API | Custom API endpoint for OpenAI | https://api.openai.com | - |
| CHAT_TRIGGER_RULE | Rules for triggering chat responses | - | - |
| DISABLE_GROUP_MESSAGE | Disable bot in group chats | true | false |
| CHAT_PRIVATE_TRIGGER_KEYWORD | Keyword to trigger ChatGPT in private chats | - | "chat" |
| BLOCK_WORDS | Words to block in user messages | "VPN" | "WORD1,WORD2,WORD3" |
| CHATGPT_BLOCK_WORDS | Words to block in ChatGPT responses | "VPN" | "WORD1,WORD2,WORD3" |

Sources: [README.md:146-155]()

## Data Persistence

The Docker setup persists conversation data through a volume mount that saves the Wechaty memory card file. This ensures chat histories and user data are preserved across container restarts:

```bash
-v $(pwd)/data:/app/data/wechat-assistant.memory-card.json
```

In the Docker Compose configuration, this is defined as:

```yaml
volumes:
  - ./data/wechat-assistant.memory-card.json:/app/wechat-assistant.memory-card.json
```

Sources: [README.md:103-104](), [docker-compose.yml:6-7]()

## Troubleshooting

### Common Issues

1. **QR Code Not Displaying**
   - Ensure your terminal supports image display
   - Try using `docker logs -f wechat-chatgpt` to view the QR code

2. **Container Exits Unexpectedly**
   - Check logs with `docker logs wechat-chatgpt`
   - Verify your OpenAI API key is valid
   - Ensure your WeChat account can log in to the web version

3. **Permission Issues with Volume Mount**
   - Ensure the directory exists: `mkdir -p data`
   - Check permissions: `chmod 777 data`

### Viewing Logs

To monitor the application and troubleshoot issues:

```bash
docker logs -f wechat-chatgpt
```

## Docker Build Process

If you want to build the Docker image yourself instead of using the pre-built image:

```bash
# Clone the repository
git clone https://github.com/fuergaosi233/wechat-chatgpt.git
cd wechat-chatgpt

# Build the Docker image
docker build -t wechat-chatgpt .

# Run the container
docker run -d --name wechat-chatgpt \
    -e OPENAI_API_KEY=<YOUR OPENAI API KEY> \
    -v $(pwd)/data:/app/data/wechat-assistant.memory-card.json \
    wechat-chatgpt
```

The build process follows these steps:

```mermaid
flowchart TD
    Start["Start Docker Build"] --> BaseImage["Use Node.js 19 Base Image"]
    BaseImage --> InstallDeps["Install System Dependencies\n(Chrome, Chromium, Xvfb)"]
    InstallDeps --> SetupWorkdir["Set Working Directory to /app"]
    SetupWorkdir --> CopyPackageJson["Copy package.json"]
    CopyPackageJson --> NpmInstall["Run npm install"]
    NpmInstall --> CopyFiles["Copy Application Files"]
    CopyFiles --> SetCmd["Set CMD to Run Application with Xvfb"]
    SetCmd --> End["Docker Image Ready"]
```

Sources: [Dockerfile:1-14]()

## Summary

Docker deployment provides a stable, self-contained environment for running the WeChat-ChatGPT integration. The two recommended approaches are:

1. Using the pre-built image from Docker Hub (simplest method)
2. Using Docker Compose with a custom configuration file (more flexible)

Both methods support configuration through environment variables and data persistence through volume mounts. Docker deployment is recommended for self-hosted installations due to its stability and ease of management.

---

# Page: NodeJS Deployment

# NodeJS Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [package.json](package.json)

</details>



This document provides technical instructions for deploying the WeChat-ChatGPT integration system directly using NodeJS. This deployment method gives you full control over the runtime environment without containerization or PaaS abstractions.

## Purpose and Scope

This guide covers the process of setting up and running the WeChat-ChatGPT system with NodeJS on your own server or local machine. For containerized deployment options, see [Docker Deployment](#4.2), or for Platform-as-a-Service deployment options, see [PaaS Deployment](#4.1).

## Prerequisites

Before proceeding with NodeJS deployment, ensure you have:

- NodeJS version 18.0.0 or higher installed (required for ES modules support)
- npm (Node Package Manager)
- Git for cloning the repository
- A WeChat account that can access [web WeChat](https://wx.qq.com/)
- OpenAI API key

Sources: [README.md:129-130](), [README.md:144](), [package.json:42]()

## Deployment Process

### Deployment Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Configure Environment (.env)"]
    C --> D["Run Application"]
    D --> E["Scan QR Code to Login"]
    E --> F["WeChat-ChatGPT Running"]
    
    D -->|"Development Mode"| D1["npm run dev"]
    D -->|"Production Mode"| D2["npm run build\nnode dist/main.js"]
    
    D1 --> E
    D2 --> E
```

Sources: [README.md:127-142](), [package.json:7-10]()

### Step-by-Step Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git
   cd wechat-chatgpt
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit the .env file with your preferred text editor
   ```

4. **Start the application**:
   
   For development (with auto-reload):
   ```bash
   npm run dev
   ```
   
   For production:
   ```bash
   npm run build
   node dist/main.js
   ```

5. **Log in to WeChat**:
   When prompted, scan the QR code that appears in the console using your WeChat app.

Sources: [README.md:132-141](), [package.json:8-9]()

## Application Architecture

The following diagram illustrates how the main components of the NodeJS application interact:

```mermaid
graph TD
    Main["src/main.ts (Entry Point)"] --> Wechaty["Wechaty SDK"]
    Main --> Bot["ChatGPTBot (src/bot.ts)"]
    
    Bot --> OpenAIService["OpenAI Service (src/openai.ts)"]
    Bot --> ConfigSystem["Configuration (src/config.ts)"]
    Bot --> StorageSystem["Conversation Storage (src/data.ts)"]
    
    OpenAIService --> ChatGPT["ChatGPT API"]
    OpenAIService --> DALLE["DALL-E API"]
    OpenAIService --> Whisper["Whisper API"]
    
    ConfigSystem --> EnvVars[".env Variables"]
    StorageSystem --> FileSystem["JSON Storage"]
```

Sources: [package.json:6](), [README.md:29-45]()

## Configuration Setup

The application uses the `dotenv` package to load configuration from a `.env` file. The following table outlines the key configuration parameters:

| Variable | Default | Description |
|----------|---------|-------------|
| API | https://api.openai.com | ChatGPT API endpoint |
| OPENAI_API_KEY | *required* | Your OpenAI API key |
| MODEL | gpt-3.5-turbo | Model ID (gpt-3.5-turbo and gpt-3.5-turbo-0301 supported) |
| TEMPERATURE | 0.6 | Response randomness (0-2) |
| CHAT_TRIGGER_RULE | | Private chat trigger rule |
| DISABLE_GROUP_MESSAGE | true | Disable group chat functionality |
| CHAT_PRIVATE_TRIGGER_KEYWORD | | Keyword to trigger ChatGPT in private chat |
| BLOCK_WORDS | "VPN" | Blocked words in user messages |
| CHATGPT_BLOCK_WORDS | "VPN" | Blocked words in ChatGPT responses |

Sources: [README.md:146-158](), [package.json:15]()

### Configuration Flow

```mermaid
flowchart LR
    A[".env File"] --> B["dotenv.config()"]
    B --> C["Environment Variables"]
    C --> D["src/config.ts"]
    D --> E["Configuration Object"]
    E --> F["ChatGPTBot"]
    E --> G["OpenAI Service"]
```

Sources: [README.md:136-139](), [package.json:15]()

## Runtime Message Flow

The following diagram illustrates how messages flow through the NodeJS application during operation:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Wechaty as "Wechaty SDK"
    participant Bot as "ChatGPTBot"
    participant Storage as "Conversation Storage"
    participant OpenAI as "OpenAI APIs"
    
    User->>Wechaty: Send message
    Wechaty->>Bot: onMessage event
    
    alt Audio Message
        Bot->>Bot: Process audio file
        Bot->>OpenAI: Whisper API request
        OpenAI-->>Bot: Text transcription
        Bot->>User: Send transcription
    else Command Message (/cmd)
        Bot->>Bot: Parse command
        alt prompt command
            Bot->>Storage: Set user prompt
            Bot->>User: Confirm prompt set
        else clear command
            Bot->>Storage: Clear conversation history
            Bot->>User: Confirm history cleared
        else help command
            Bot->>User: Send help text
        end
    else Image Request (/img)
        Bot->>OpenAI: DALL-E API request
        OpenAI-->>Bot: Image URL
        Bot->>User: Send generated image
    else Text Conversation
        Bot->>Storage: Retrieve conversation history
        Bot->>OpenAI: ChatGPT request with context
        OpenAI-->>Bot: Generated response
        Bot->>Storage: Update conversation history
        Bot->>User: Send response
    end
```

Sources: [README.md:29-45]()

## Production Deployment

For robust production deployment, consider the following:

1. **Use a process manager like PM2**:
   ```bash
   npm install -g pm2
   npm run build
   pm2 start dist/main.js --name wechat-chatgpt
   pm2 startup
   pm2 save
   ```

2. **Configure logging**:
   ```bash
   mkdir -p logs
   pm2 start dist/main.js --name wechat-chatgpt --log ./logs/wechat-chatgpt.log
   ```

3. **System requirements**:
   - Minimum 512MB RAM
   - ~200MB disk space for application and dependencies
   - Stable network connection for API calls

Sources: [package.json:9]()

## Troubleshooting

### Common Issues

1. **Node version errors**:
   ```
   Error [ERR_REQUIRE_ESM]: require() of ES Module not supported
   ```
   Solution: Upgrade to NodeJS version 18.0.0 or higher.

2. **WeChat login issues**:
   - Verify your account can access [web WeChat](https://wx.qq.com/)
   - Some accounts (especially newer or corporate accounts) may be restricted from web access

3. **OpenAI API connectivity**:
   - Verify your API key is valid
   - Check for rate limits or quota issues
   - Consider configuring a proxy if in a region with API access restrictions

4. **Memory file errors**:
   ```
   Error: Cannot find memory card file
   ```
   Solution: Ensure the data directory is writable by the NodeJS process.

Sources: [README.md:144](), [package.json:42]()

## Runtime Commands

Once the system is running, you can use these commands in WeChat chat:

```
/cmd help                  # Show help information
/cmd prompt <PROMPT>       # Set custom prompt for ChatGPT
/cmd clear                 # Clear conversation history
/img <PROMPT>              # Generate image using DALL-E
```

Sources: [README.md:178-184]()

## Advantages of NodeJS Deployment

1. **Direct access to logs and debugging** - Easier troubleshooting without container abstraction
2. **Lower resource overhead** - No Docker layer means slightly reduced memory usage
3. **Simple development workflow** - Direct code changes with auto-reload
4. **Flexible environment configuration** - Easy to modify any aspect of the environment

## Limitations

1. **Environment dependencies** - Requires correct NodeJS version and compatible libraries
2. **Manual process management** - No automatic restarts without additional tooling
3. **System-level dependencies** - May require additional system libraries for Wechaty

Sources: [README.md:127-130]()

This completes the technical documentation for NodeJS deployment of the WeChat-ChatGPT system. For other deployment options, refer to [Docker Deployment](#4.2) or [PaaS Deployment](#4.1).

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [src/bot.ts](src/bot.ts)

</details>



This document provides comprehensive instructions for users interacting with the WeChat-ChatGPT integration system after it has been deployed. For deployment instructions, see [Deployment](#4), and for configuration details, see [Configuration](#3).

## User Interaction Overview

The WeChat-ChatGPT system allows you to interact with OpenAI's services (ChatGPT, DALL-E, and Whisper) directly through WeChat. Below is a diagram showing the typical user interaction flow:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "WeChat" as WeChat
    participant "ChatGPTBot" as Bot
    participant "OpenAI Services" as OpenAI

    User->>WeChat: Send message to bot
    WeChat->>Bot: Forward message
    
    alt Text conversation
        Bot->>OpenAI: Process with ChatGPT
        OpenAI-->>Bot: Return response
        Bot->>WeChat: Send ChatGPT response
    else Command (/cmd)
        Bot->>Bot: Process command
        Bot->>WeChat: Send command result
    else Image request (/img)
        Bot->>OpenAI: Process with DALL-E
        OpenAI-->>Bot: Return image URL
        Bot->>WeChat: Send generated image
    else Audio message
        Bot->>OpenAI: Process with Whisper
        OpenAI-->>Bot: Return transcription
        Bot->>WeChat: Send transcribed text
    end
    
    WeChat->>User: Display bot response
```

Sources: [src/bot.ts:231-299](), [README.md:29-45]()

## Basic Chat Features

### Private Chat Interaction

In private chats, you can directly interact with ChatGPT by sending messages. The system's behavior depends on your configuration:

1. **With trigger keyword**: If `CHAT_PRIVATE_TRIGGER_KEYWORD` is set, you must include this keyword in your message to trigger the bot.
2. **Without trigger keyword**: If no keyword is set, all messages will be processed by ChatGPT.

```mermaid
flowchart TD
    A["Send message in private chat"] --> B{"Trigger keyword configured?"}
    B -->|"Yes"| C{"Message contains keyword?"}
    B -->|"No"| D["Message sent to ChatGPT"]
    C -->|"Yes"| D
    C -->|"No"| E["Message ignored"]
    D --> F["Receive ChatGPT response"]
```

Sources: [src/bot.ts:168-185](), [src/bot.ts:217-220]()

### Group Chat Interaction

In group chats, you need to mention the bot by name to trigger a response:

1. Use the format: `@BotName your question` to interact with ChatGPT
2. The bot will respond with your original question and ChatGPT's answer

Note: Group messages can be disabled entirely using the `DISABLE_GROUP_MESSAGE` setting.

```mermaid
flowchart TD
    A["Send message in group chat"] --> B{"Message format: '@BotName question'?"}
    B -->|"Yes"| C{"Group messages enabled?"}
    B -->|"No"| D["Message ignored"]
    C -->|"Yes"| E["Message sent to ChatGPT"]
    C -->|"No"| D
    E --> F["Receive response with original question"]
```

Sources: [src/bot.ts:222-230](), [src/bot.ts:289-295]()

## Command System

The bot responds to several commands that can be used in both private and group chats:

| Command | Description | Example |
|---------|-------------|---------|
| `/cmd help` | Display help information | `/cmd help` |
| `/cmd prompt <PROMPT>` | Set a custom system prompt | `/cmd prompt You are a helpful assistant.` |
| `/cmd clear` | Clear conversation history | `/cmd clear` |
| `/img <PROMPT>` | Generate an image using DALL-E | `/img a cat sitting on a chair` |

```mermaid
flowchart LR
    A["User Command"] --> B{"Command Type"}
    
    B -->|"/cmd help"| C["Display command list"]
    B -->|"/cmd prompt"| D["Set custom prompt for session"]
    B -->|"/cmd clear"| E["Clear conversation history"]
    B -->|"/img"| F["Generate image with DALL-E"]
    
    D --> G["DBUtils.setPrompt()"]
    E --> H["DBUtils.clearHistory()"]
    F --> I["OpenAI DALL-E API"]
```

Sources: [src/bot.ts:54-93](), [src/bot.ts:271-284](), [README.md:178-184]()

## Advanced Features

### Image Generation with DALL-E

You can generate images using OpenAI's DALL-E model by typing `/img` followed by your description:

```
/img a futuristic city with flying cars
```

The bot will process your request and respond with the generated image.

Sources: [src/bot.ts:271-284](), [README.md:42]()

### Audio Transcription with Whisper

The system automatically transcribes voice messages using OpenAI's Whisper API:

1. Send a voice message to the bot
2. The system will save the audio file
3. The audio will be transcribed using Whisper
4. The transcription will be sent back to you

This feature works in both private chats and group chats.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "WeChat" as WeChat
    participant "ChatGPTBot" as Bot
    participant "Whisper API" as Whisper

    User->>WeChat: Send voice message
    WeChat->>Bot: Process audio message
    Bot->>Bot: Save audio file
    Bot->>Whisper: Send for transcription
    Whisper-->>Bot: Return transcribed text
    Bot->>WeChat: Send text transcription
    WeChat->>User: Display transcription
```

Sources: [src/bot.ts:246-259](), [README.md:43]()

### Custom Prompts

You can set a custom system prompt for your conversations using the command:

```
/cmd prompt <YOUR CUSTOM PROMPT>
```

This prompt will be applied to future interactions in the current conversation (either private chat or group). The custom prompt helps guide the behavior and responses of ChatGPT in that specific conversation context.

Sources: [src/bot.ts:72-81](), [README.md:44]()

## Conversation Management

The system maintains separate conversation histories for each chat:

1. **Private chats**: Conversation history is stored based on the contact's name
2. **Group chats**: Conversation history is stored based on the group's topic name

Conversation history allows ChatGPT to maintain context across multiple messages. You can clear the conversation history using the `/cmd clear` command.

```mermaid
flowchart TD
    A["User message"] --> B{"Message triggers ChatGPT?"}
    B -->|"Yes"| C["Get conversation history"]
    B -->|"No"| D["Ignore message"]
    C --> E["Clean message text"]
    E --> F["Send to ChatGPT with history"]
    F --> G["Add response to history"]
    G --> H["Send response to user"]
```

Sources: [src/bot.ts:132-139](), [src/bot.ts:82-92]()

## Message Filtering

The system includes filtering mechanisms to protect both users and the bot:

1. **Block Words**: Messages containing configured block words are ignored
2. **ChatGPT Block Words**: Responses from ChatGPT containing block words are not sent

This helps prevent inappropriate content and protects the bot from potential account restrictions.

Sources: [src/bot.ts:141-146](), [src/bot.ts:187-192](), [README.md:155]()

## Troubleshooting Common Issues

### Bot Not Responding

If the bot isn't responding to your messages:

1. Check that you're using the correct trigger format (private chat keyword or @mention in groups)
2. Ensure your message doesn't contain any blocked words
3. For group chats, verify that group messages are enabled in the configuration

### Response Limitations

- The bot may split long responses into multiple messages (500 characters maximum per message)
- If you receive "Sorry, please try again later" messages, there may be issues with the OpenAI API

Sources: [src/bot.ts:147-166](), [README.md:155]()

## Feature Mapping to Code Components

The following diagram shows how user actions map to the core code components:

```mermaid
graph TD
    subgraph "User Actions"
        UA1["Send text message"]
        UA2["Send command"]
        UA3["Send image request"]
        UA4["Send voice message"]
    end
    
    subgraph "Core Components"
        CC1["onMessage()"]
        CC2["command()"]
        CC3["dalle()"]
        CC4["whisper()"]
        CC5["chatgpt()"]
        CC6["trySay()"]
        CC7["DBUtils"]
    end
    
    UA1 --> CC1
    UA2 --> CC1 --> CC2
    UA3 --> CC1 --> CC3
    UA4 --> CC1 --> CC4
    
    CC1 --> CC5
    CC5 --> CC6
    CC5 --> CC7
    CC2 --> CC7
```

Sources: [src/bot.ts:231-299](), [src/bot.ts:104-112]()

---

# Page: Basic Features

# Basic Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [src/bot.ts](src/bot.ts)

</details>



This document describes the core features of the WeChat-ChatGPT integration system that enable users to interact with ChatGPT through WeChat. It covers text conversations, command handling, and basic message processing. For information about advanced features like DALL-E image generation and Whisper audio transcription, see [Advanced Features](#5.2).

## Text Conversations with ChatGPT

The primary function of this system is to allow users to engage in conversations with ChatGPT through WeChat. The system supports both private and group chat scenarios.

### Triggering Mechanisms

The system uses different rules to determine when to trigger ChatGPT responses:

| Chat Type | Trigger Mechanism | Configuration |
|-----------|-------------------|---------------|
| Private Chat | Optional keyword prefix | Set via `CHAT_PRIVATE_TRIGGER_KEYWORD` environment variable |
| Group Chat | Mention bot name (@BotName) | Automatically detected based on bot's name |
| Both | Custom regex pattern | Set via `CHAT_TRIGGER_RULE` environment variable |

The triggering logic is implemented in the `triggerGPTMessage` method of the ChatGPTBot class:

Sources: [src/bot.ts:168-185]()

### Message Processing

When a user sends a message that triggers ChatGPT processing:

1. The system cleans the message to remove triggers and formatting
2. Retrieves conversation history for context
3. Sends the message to ChatGPT
4. Receives the response and saves it to conversation history
5. Sends the response back to the user

```mermaid
sequenceDiagram
    participant "User" as user
    participant "WeChat" as wechat
    participant "ChatGPTBot" as bot
    participant "DBUtils" as db
    participant "OpenAI" as openai

    user->>wechat: Send message
    wechat->>bot: onMessage event
    bot->>bot: Check if message triggers ChatGPT
    alt Message triggers ChatGPT
        bot->>bot: cleanMessage()
        bot->>db: Get conversation history
        bot->>openai: Send message to ChatGPT
        openai->>bot: Return response
        bot->>db: addAssistantMessage()
        bot->>wechat: Send response
        wechat->>user: Display response
    end
```

Title: Basic ChatGPT Conversation Flow

Sources: [src/bot.ts:132-139](), [src/bot.ts:285-298]()

## Command System

The system provides a command framework that allows users to control bot behavior through slash commands in chat.

### Available Commands

| Command | Description | Functionality |
|---------|-------------|---------------|
| `/cmd help` | Show help information | Displays information about available commands |
| `/cmd prompt <PROMPT>` | Set custom prompt | Sets a custom prompt for the current conversation |
| `/cmd clear` | Clear conversation history | Clears all conversation history for the current session |

Commands are processed in the `command` method of the ChatGPTBot class:

```mermaid
flowchart TD
    A["User sends command
    /cmd prompt I want you to act as a poet"]
    B["onMessage detects command
    with /cmd prefix"]
    C["command() method extracts
    command name and arguments"]
    D["Find matching command
    in commands array"]
    E["Execute command.exec()
    with arguments"]
    F["For prompt command:
    DBUtils.setPrompt()"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Title: Command Processing Flow

Sources: [src/bot.ts:54-93](), [src/bot.ts:104-112](), [src/bot.ts:260-269]()

## Message Handling Lifecycle

The system processes different types of messages through a well-defined lifecycle:

```mermaid
flowchart TD
    A["Message received
    onMessage()"]
    B{"Is message nonsense?
    isNonsense()"}
    C{"Message type?"}
    D["Audio message processing
    whisper API"]
    E{"Command or
    image request?"}
    F["Command processing"]
    G["Image generation
    DALL-E API"]
    H{"Triggers ChatGPT?
    triggerGPTMessage()"}
    I["Clean message
    cleanMessage()"]
    J{"Private or
    group chat?"}
    K["Private chat handling
    onPrivateMessage()"]
    L["Group chat handling
    onGroupMessage()"]

    A --> B
    B -->|"Yes (self message,
    non-text/audio, blocked words)"| N["Ignore message"]
    B -->|"No"| C
    C -->|"Audio"| D
    C -->|"Text"| E
    E -->|"/cmd xxx"| F
    E -->|"/img xxx"| G
    E -->|"Regular message"| H
    H -->|"No"| N
    H -->|"Yes"| I
    I --> J
    J -->|"Private"| K
    J -->|"Group"| L
```

Title: Message Processing Lifecycle

Sources: [src/bot.ts:231-299]()

## Conversation Context Management

The system maintains conversation context using a memory storage system implemented in the DBUtils class. This allows conversations to maintain continuity across multiple messages.

### Key Features of Conversation Management

1. Separate conversation histories for different users/rooms
2. Support for custom prompts per conversation
3. Ability to clear conversation history

```mermaid
flowchart TD
    A["ChatGPTBot"]
    B["DBUtils
    Memory Storage System"]
    C["OpenAI API"]
    
    A -->|"1. Get conversation history
    before sending to OpenAI"| B
    A -->|"2. Send message with
    conversation context"| C
    C -->|"3. Return response"| A
    A -->|"4. Save response to
    conversation history"| B
    
    subgraph "Memory Management"
        B1["getHistory()"]
        B2["addUserMessage()"]
        B3["addAssistantMessage()"]
        B4["setPrompt()"]
        B5["clearHistory()"]
    end
    
    B --- B1
    B --- B2
    B --- B3
    B --- B4
    B --- B5
```

Title: Conversation Context Management

Sources: [src/bot.ts:132-139](), [README.md:33-35]()

## Integration with WeChat

The system integrates with WeChat via the Wechaty SDK, which handles the actual communication with the WeChat platform.

```mermaid
sequenceDiagram
    participant "WeChat User" as user
    participant "Wechaty SDK" as wechaty
    participant "ChatGPTBot" as bot
    
    user->>wechaty: Send message
    wechaty->>bot: onMessage(message)
    alt Private Message Flow
        bot->>bot: Check triggers
        bot->>bot: onPrivateMessage()
        bot->>wechaty: trySay() to user
    else Group Message Flow
        bot->>bot: Check triggers
        bot->>bot: onGroupMessage()
        bot->>wechaty: trySay() to room
    end
    wechaty->>user: Display response
```

Title: Basic WeChat Integration Flow

Sources: [src/bot.ts:217-230](), [src/bot.ts:231-299]()

## Content Filtering

The system includes two types of content filtering to prevent inappropriate content:

1. **Input Filtering**: Blocks messages containing certain keywords
2. **Output Filtering**: Blocks ChatGPT responses containing certain keywords

This is implemented through the `checkBlockWords` and `checkChatGPTBlockWords` methods:

```mermaid
flowchart TD
    A["User Message"] -->|"Received"| B{"Contains block words?
    checkBlockWords()"}
    B -->|"Yes"| C["Ignore message"]
    B -->|"No"| D["Process with ChatGPT"]
    
    D -->|"Response generated"| E{"Response contains block words?
    checkChatGPTBlockWords()"}
    E -->|"Yes"| F["Block response"]
    E -->|"No"| G["Send response to user"]
```

Title: Content Filtering System

Sources: [src/bot.ts:141-146](), [src/bot.ts:187-192]()

## Message Size Handling

To handle large messages that exceed WeChat's message size limit, the system includes a message segmentation feature in the `trySay` method, which breaks large responses into smaller chunks before sending:

Sources: [src/bot.ts:148-166]()

This basic feature set forms the foundation of the WeChat-ChatGPT integration, enabling natural conversational interaction with ChatGPT through the familiar WeChat interface.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/bot.ts](src/bot.ts)
- [src/openai.ts](src/openai.ts)

</details>



This document describes the advanced capabilities of the wechat-chatgpt system beyond basic text conversation. These features include image generation with DALL-E, audio transcription with Whisper, and custom prompt management. For information about basic chat functionality, see [Basic Features](#5.1).

## Overview of Advanced Features

The wechat-chatgpt system extends beyond simple text-based conversations with ChatGPT by integrating additional OpenAI technologies. These advanced features provide users with more interactive ways to engage with AI:

1. **DALL-E Integration** - Generate images from text descriptions
2. **Whisper Integration** - Transcribe speech from audio messages
3. **Custom Prompts** - Set conversation-specific prompts to guide AI responses

```mermaid
flowchart TD
    User["User"] --> |"Text Command (/img)"| ImageGen["DALL-E Image Generation"]
    User --> |"Audio Message"| AudioTrans["Whisper Audio Transcription"]
    User --> |"Command (/cmd prompt)"| PromptMgmt["Custom Prompt Management"]
    
    ImageGen --> |"Uses"| OpenAIAPI["OpenAI API"]
    AudioTrans --> |"Uses"| OpenAIAPI
    PromptMgmt --> |"Stores In"| DB["Memory/Storage System"]
    
    OpenAIAPI --> |"dalle() Function"| DalleModule["DALL-E Module"]
    OpenAIAPI --> |"whisper() Function"| WhisperModule["Whisper Module"]
    DB --> |"setPrompt() Function"| DBUtils["DBUtils"]
```

Sources: [README.md:41-45](), [src/bot.ts:246-259](), [src/bot.ts:271-284](), [src/bot.ts:54-93]()

## DALL-E Image Generation

### Overview

The DALL-E integration allows users to generate images based on text prompts directly within WeChat. This feature leverages OpenAI's DALL-E model to create images from textual descriptions.

### Usage

To generate an image, use the `/img` command followed by your text prompt:

```
/img a cat wearing sunglasses
```

This works in both private chats and group chats. The system will generate a 256x256 pixel image that matches your description and send it back to the chat.

### Implementation Details

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Bot as "ChatGPTBot"
    participant DALLE as "dalle() Function"
    participant OpenAI as "OpenAI API"
    
    User->>Bot: Send "/img [prompt]"
    Note over Bot: Detect image generation request
    
    alt Private Chat
        Bot->>DALLE: dalle(talker.name(), prompt)
    else Group Chat
        Bot->>DALLE: dalle(room.topic(), prompt)
    end
    
    DALLE->>OpenAI: createImage API call
    OpenAI-->>DALLE: Return image URL
    DALLE-->>Bot: Return URL
    Bot->>User: Send image to chat
```

The image generation feature is implemented in the following steps:

1. The bot detects a message starting with `/img` and extracts the prompt that follows
2. The `dalle()` function is called with the username/room name and prompt
3. The function makes a request to OpenAI's createImage API
4. The resulting image URL is used to create a FileBox object
5. The image is sent back to the chat

The implementation uses a 256x256 pixel size for generated images and returns them in URL format. The user's name or room topic is passed as the user parameter for tracking purposes.

Sources: [src/bot.ts:271-284](), [src/openai.ts:51-64]()

## Whisper Audio Transcription

### Overview

The Whisper integration enables the bot to transcribe audio messages into text. This feature uses OpenAI's Whisper model, which can recognize and transcribe speech in multiple languages.

### Usage

To use this feature, simply send an audio message in a chat where the bot is present. The bot will automatically:

1. Save the audio file
2. Send it to the Whisper API for transcription
3. Reply with the transcribed text

No special command is needed - the bot automatically processes any audio message.

### Implementation Details

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Bot as "ChatGPTBot"
    participant FS as "File System"
    participant Whisper as "whisper() Function"
    participant OpenAI as "OpenAI API"
    
    User->>Bot: Send audio message
    Note over Bot: Detect MessageType.Audio
    Bot->>FS: Save audio file
    Bot->>Whisper: whisper("", fileName)
    Whisper->>FS: Read file stream
    Whisper->>OpenAI: createTranscription API call
    OpenAI-->>Whisper: Return transcribed text
    Whisper-->>Bot: Return text
    Bot->>User: Send transcription
```

The audio transcription feature is implemented in the following steps:

1. The bot detects an incoming message of type `MessageType.Audio`
2. It saves the audio file to the local filesystem in the `./public/` directory
3. The `whisper()` function is called with the filename
4. The function creates a file stream and sends it to OpenAI's createTranscription API
5. The resulting text is sent back to the chat

The implementation uses the "whisper-1" model for transcription and handles file operations using Node.js file system functions.

Sources: [src/bot.ts:246-259](), [src/openai.ts:71-80]()

## Custom Prompts

### Overview

The custom prompts feature allows users to set conversation-specific prompts that guide the AI's responses. This is useful for giving the AI specific instructions or context for a particular chat.

### Usage

To set a custom prompt for the current conversation, use the `/cmd prompt` command followed by your prompt text:

```
/cmd prompt You are a helpful assistant who speaks like Shakespeare.
```

This sets the prompt for the current conversation (either private chat or group chat). The prompt will be used for all future messages in that conversation.

### Implementation Details

```mermaid
flowchart TD
    User["User"] -->|"/cmd prompt [text]"| Bot["ChatGPTBot"]
    Bot -->|"Parse command"| CommandHandler["Command Handler"]
    CommandHandler -->|"Extract prompt"| SetPrompt["setPrompt() Function"]
    
    subgraph "Memory System"
        SetPrompt -->|"Store prompt"| DB["DBUtils"]
        DB -->|"Store by"| ConvoID["Conversation ID (name/topic)"]
    end
    
    Bot -->|"Get messages for response"| GetChat["getChatMessage() Function"]
    GetChat -->|"Fetch messages + prompt"| DB
    DB -->|"Return conversation history"| OpenAI["OpenAI API Request"]
```

The custom prompt feature is implemented through the bot's command system:

1. The bot detects a message starting with `/cmd prompt` and extracts the prompt text
2. If in a group chat, it uses the room topic as the identifier; in a private chat, it uses the contact name
3. The `DBUtils.setPrompt()` function stores the prompt for that specific conversation
4. When future messages are processed, the stored prompt is included in the conversation history sent to the ChatGPT API

This creates a persistent custom instruction that shapes all future responses in that particular conversation.

Sources: [src/bot.ts:54-93](), [src/bot.ts:132-139]()

## Command System

The wechat-chatgpt system includes a command system that allows users to control the bot's behavior through special text commands. These commands provide access to advanced features and utilities.

### Available Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/cmd help` | Show help information | `/cmd help` |
| `/cmd prompt <PROMPT>` | Set a custom prompt for the current conversation | `/cmd prompt You are a helpful AI assistant who specializes in cooking recipes` |
| `/cmd clear` | Clear all conversation history for the current chat | `/cmd clear` |
| `/img <PROMPT>` | Generate an image based on the prompt | `/img a futuristic city with flying cars` |

### Implementation Details

```mermaid
classDiagram
    class ICommand {
        name: string
        description: string
        exec(talker: Speaker, text: string): Promise~void~
    }
    
    class ChatGPTBot {
        commands: ICommand[]
        command(contact: any, rawText: string): Promise~void~
        onMessage(message: Message)
    }
    
    ICommand <|-- HelpCommand
    ICommand <|-- PromptCommand
    ICommand <|-- ClearCommand
    
    ChatGPTBot o-- ICommand : contains
    
    class Speaker {
        <<interface>>
    }
    
    Speaker <|-- RoomImpl
    Speaker <|-- ContactImpl
```

The command system is implemented in the ChatGPTBot class using a Command pattern approach:

1. Each command is defined as an object implementing the ICommand interface with name, description, and exec function
2. The bot maintains an array of available commands
3. When a message starts with `/cmd`, the bot parses the command and arguments
4. It finds the matching command by name and executes it with the provided arguments

For image generation, the system uses a special case that detects `/img` at the beginning of a message rather than going through the command system.

The command system allows for easily adding new commands by simply adding new command objects to the commands array.

Sources: [src/bot.ts:29-33](), [src/bot.ts:54-93](), [src/bot.ts:104-112](), [src/bot.ts:260-269]()

## Feature Integration

All advanced features are integrated into the main message handling flow of the bot. The diagram below shows how these features fit into the overall message processing pipeline:

```mermaid
flowchart TD
    Start["Receive Message"] --> CheckNonsense["Check if message should be ignored"]
    CheckNonsense -->|"No"| CheckType["Check message type"]
    
    CheckType -->|"Audio"| ProcessAudio["Process with Whisper"]
    CheckType -->|"Text"| CheckCommand["Check if command"]
    
    CheckCommand -->|"/cmd"| ProcessCommand["Process command"]
    CheckCommand -->|"/img"| ProcessImage["Generate image with DALL-E"]
    CheckCommand -->|"Other text"| CheckTrigger["Check if ChatGPT trigger"]
    
    CheckTrigger -->|"Yes"| CleanMessage["Clean message text"]
    CleanMessage --> GetResponse["Get GPT response"]
    GetResponse --> SendResponse["Send response"]
    
    ProcessAudio --> SendTranscription["Send transcription"]
    ProcessCommand --> ExecuteCommand["Execute command"]
    ProcessImage --> GenerateImage["Generate and send image"]
    
    subgraph "Advanced Features"
        ProcessAudio
        ProcessCommand
        ProcessImage
        ExecuteCommand
        GenerateImage
        SendTranscription
    end
```

Sources: [src/bot.ts:231-299]()

## Conclusion

The advanced features of the wechat-chatgpt system significantly expand its capabilities beyond simple text conversations. By integrating DALL-E for image generation, Whisper for audio transcription, and supporting custom prompts, the system provides a more interactive and versatile AI assistant experience within WeChat.

These features are accessible through a simple command interface that makes them easy to use for end users, while the underlying implementation leverages OpenAI's powerful APIs to deliver high-quality results.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-docker-hub.yml](.github/workflows/publish-docker-hub.yml)
- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/.gitignore](public/.gitignore)
- [src/interface.ts](src/interface.ts)

</details>



This document provides comprehensive information for developers who want to understand, modify, or contribute to the WeChat-ChatGPT codebase. It covers the project structure, development environment setup, build process, and contribution guidelines.

For information about deploying the application, see [Deployment](#4), and for usage instructions, see [Usage Guide](#5).

## 1. Project Structure

The WeChat-ChatGPT project is organized as a TypeScript Node.js application with a clear separation of concerns. Below is an overview of the key files and directories:

```mermaid
flowchart TD
    subgraph "Project Structure"
        direction TB
        Root["wechat-chatgpt/"]
        SRC["src/"]
        Public["public/"]
        Config[".env & configuration files"]
        GitHub[".github/"]
        
        Root --> SRC
        Root --> Public
        Root --> Config
        Root --> GitHub
        Root --> Package["package.json"]
        
        SRC --> Main["main.ts\nEntry point"]
        SRC --> Bot["bot.ts\nChatGPTBot implementation"]
        SRC --> OpenAI["openai.ts\nOpenAI services"]
        SRC --> DataStorage["data.ts\nMemory system"]
        SRC --> ConfigModule["config.ts\nConfiguration"]
        SRC --> Interface["interface.ts\nType definitions"]
        SRC --> Utils["utils.ts\nUtility functions"]
    end
```

Sources: [package.json:1-43](), [src/interface.ts:1-17]()

### 1.1 Core Files and Their Purposes

| File | Purpose |
|------|---------|
| src/main.ts | Entry point that initializes the Wechaty SDK and the ChatGPTBot |
| src/bot.ts | Core implementation of the bot that handles messages and commands |
| src/openai.ts | Integration with OpenAI services (ChatGPT, DALL-E, Whisper) |
| src/config.ts | Configuration management using environment variables |
| src/data.ts | Memory/storage system for conversation history |
| src/interface.ts | TypeScript interfaces and type definitions |
| src/utils.ts | Utility functions used across the application |

Sources: [src/interface.ts:1-17](), [package.json:5-6]()

## 2. Development Environment Setup

### 2.1 Prerequisites

Before setting up the development environment, ensure you have the following installed:

- Node.js (v16 or later)
- npm (v7 or later)
- Git

### 2.2 Local Development Setup

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["Install Dependencies"]
    Install --> Configure["Configure Environment"]
    Configure --> Run["Run Development Server"]
```

1. **Clone the repository**:
   ```bash
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git
   cd wechat-chatgpt
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure environment variables**:
   - Create a `.env` file in the project root based on the example configuration
   - Set your OpenAI API key and other required configurations

4. **Start the development server**:
   ```bash
   npm run dev
   ```

Sources: [package.json:7-10](), [.gitignore:80-84]()

## 3. Building and Running

The project uses TypeScript, which needs to be compiled to JavaScript before it can be run in a production environment.

### 3.1 Build Commands

```bash
# Build the project
npm run build

# Run the built project
node dist/main.js
```

The build process compiles TypeScript files from the `src` directory into JavaScript files in the `dist` directory.

Sources: [package.json:7-10](), [package.json:5-6]()

### 3.2 Development Server

During development, you can use the `dev` script, which uses `nodemon` to automatically restart the server when changes are detected:

```bash
npm run dev
```

This command watches for changes in the `src` directory and restarts the server accordingly.

Sources: [package.json:8](), [package.json:31-41]()

## 4. Project Architecture

The WeChat-ChatGPT system follows a modular architecture that separates concerns and makes the codebase maintainable.

### 4.1 Component Relationships

```mermaid
graph TB
    Main["main.ts\nEntry Point"] --> Wechaty["Wechaty SDK\nWeChat Interface"]
    Main --> Bot["bot.ts\nChatGPTBot"]
    
    Bot --> OpenAI["openai.ts\nAPI Integration"]
    Bot --> ConfigModule["config.ts\nEnvironment Config"]
    Bot --> Storage["data.ts\nMemory System"]
    
    OpenAI --> ConfigModule
    OpenAI --> Storage
    
    ConfigModule --> Interface["interface.ts\nType Definitions"]
    Storage --> Interface
    
    subgraph "External Dependencies"
        Wechaty
        OpenAIAPI["OpenAI API"]
    end
    
    OpenAI --> OpenAIAPI
```

The architecture follows a clear separation of concerns:
- `main.ts` initializes the application
- `bot.ts` processes messages and commands
- `openai.ts` handles interactions with OpenAI services
- `config.ts` manages application configuration
- `data.ts` provides persistence for conversation state
- `interface.ts` defines data structures and interfaces

Sources: [package.json:5-6](), [src/interface.ts:1-17]()

### 4.2 Message Processing Flow

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Wechaty as "wechaty.ts"
    participant Bot as "bot.ts"
    participant DB as "data.ts"
    participant OpenAI as "openai.ts"
    
    User->>Wechaty: Send message
    Wechaty->>Bot: onMessage(message)
    
    alt is Audio Message
        Bot->>OpenAI: transcribeAudio()
        OpenAI-->>Bot: transcription
    else is Command Message
        Bot->>DB: processCommand()
    else is Image Generation Request
        Bot->>OpenAI: generateImage()
        OpenAI-->>Bot: image URL
    else is ChatGPT Request
        Bot->>DB: getHistory()
        Bot->>OpenAI: chatCompletion()
        OpenAI-->>Bot: GPT response
        Bot->>DB: saveHistory()
    end
    
    Bot->>User: Send response
```

This diagram illustrates how different types of messages are processed by the system, showing the flow through the various components.

Sources: [package.json:13-22]()

## 5. Configuration System

The application is configured using environment variables, which can be set directly or through a `.env` file.

### 5.1 Configuration Properties

The `IConfig` interface in `interface.ts` defines the configuration properties used by the application:

```typescript
export interface IConfig {
  api?: string;
  openai_api_key: string;
  model: string;
  chatTriggerRule: string;
  disableGroupMessage: boolean;
  temperature: number;
  blockWords: string[];
  chatgptBlockWords: string[];
  chatPrivateTriggerKeyword: string;
}
```

These properties control the behavior of the bot, including:
- OpenAI API integration
- Chat triggering rules
- Content filtering
- Model parameters

Sources: [src/interface.ts:3-13](), [.gitignore:80-84]()

## 6. Extending the System

The modular nature of the codebase makes it relatively straightforward to extend with new functionality.

### 6.1 Adding New Command Handlers

To add a new command to the system:

1. Locate the command handling logic in the `bot.ts` file
2. Add a new command case in the command processing switch statement
3. Implement the command logic, potentially interacting with other modules

### 6.2 Integrating Additional OpenAI Features

To integrate additional OpenAI services:

1. Add new methods to the OpenAI service class in `openai.ts`
2. Update necessary interfaces in `interface.ts`
3. Add command handling in `bot.ts` to expose the new functionality

```mermaid
graph TB
    Feature["New Feature Idea"] --> Interface["Update Interfaces\ninterface.ts"]
    Feature --> OpenAI["Add API Integration\nopenai.ts"]
    Feature --> Bot["Add Command Handling\nbot.ts"]
    Interface --> Test["Test Implementation"]
    OpenAI --> Test
    Bot --> Test
```

Sources: [src/interface.ts:1-17](), [package.json:13-22]()

## 7. Contribution Guidelines

### 7.1 Code Style and Standards

- The project uses TypeScript with strict type checking
- Follow the existing code style and patterns
- Ensure all functions and classes have appropriate JSDoc comments
- Maintain type safety by using proper interfaces and type annotations

### 7.2 Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-new-feature`)
3. Commit your changes (`git commit -am 'Add some feature'`)
4. Push to the branch (`git push origin feature/my-new-feature`)
5. Create a new Pull Request

### 7.3 Continuous Integration

The project uses GitHub Actions for CI/CD. The workflow defined in `.github/workflows/publish-docker-hub.yml` automatically builds and publishes Docker images when:
- Changes are pushed to specific branches
- New releases are published

This ensures that the Docker image is always up-to-date with the latest code.

Sources: [.github/workflows/publish-docker-hub.yml:1-46]()

## 8. Development Tips

### 8.1 Debugging

For local development, you can enable verbose logging by setting appropriate environment variables:

```bash
DEBUG=wechaty* npm run dev
```

This will provide detailed logs of Wechaty's operation, which can be helpful for troubleshooting.

### 8.2 Working with the Memory System

The memory system in `data.ts` manages conversation history. When implementing features that interact with conversation state:

1. Use the existing storage methods to retrieve and update history
2. Be mindful of token limits when working with ChatGPT
3. Consider the performance implications of large conversation histories

Sources: [package.json:31-41]()

## 9. Common Development Tasks

### 9.1 Updating Dependencies

To update project dependencies:

```bash
npm update
```

For major version updates, review the change logs of the updated packages to ensure compatibility.

### 9.2 Adding New Dependencies

When adding new dependencies, consider:

- The package size and impact on the application's footprint
- Compatibility with existing dependencies
- License considerations

```bash
npm install --save <package-name>
```

For development dependencies:

```bash
npm install --save-dev <package-name>
```

Sources: [package.json:13-29]()

## Conclusion

This development guide provides the essential information needed to understand, modify, and contribute to the WeChat-ChatGPT project. By following the architecture and patterns established in the codebase, you can effectively extend the system with new features while maintaining its maintainability and robustness.