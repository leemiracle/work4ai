<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 4 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/index.js](src/index.js)

</details>



## Purpose and Scope

This document explains the core architecture of the wechat-bot system, including the main components, their interactions, and how they work together to process messages from WeChat and integrate with various AI services. For detailed information on message handling processes, see [Message Handling](#5), and for specifics on AI service integrations, see [AI Service Integration](#6).

## High-Level System Overview

The wechat-bot architecture consists of several key components working together to connect WeChat messaging with AI services.

```mermaid
graph TD
    subgraph "WeChat Platform"
        WeChatUser["WeChat User"]
    end
    
    subgraph "Core Components"
        WechatyBot["WechatyEveryDay Bot"]
        EventHandlers["Event Handlers"]
        MessageProcessor["Message Processor"]
        AIRouter["AI Service Router"]
    end
    
    subgraph "AI Services"
        ChatGPT["OpenAI/ChatGPT"]
        Xunfei["Xunfei"]
        Kimi["Kimi"]
        DeepSeek["DeepSeek"]
        OtherAI["Other AI Services"]
    end
    
    WeChatUser -->|"sends message"| WechatyBot
    WechatyBot -->|"triggers"| EventHandlers
    EventHandlers -->|"onMessage"| MessageProcessor
    MessageProcessor -->|"routes to"| AIRouter
    AIRouter -->|"selects"| ChatGPT
    AIRouter -->|"selects"| Xunfei
    AIRouter -->|"selects"| Kimi
    AIRouter -->|"selects"| DeepSeek
    AIRouter -->|"selects"| OtherAI
    ChatGPT & Xunfei & Kimi & DeepSeek & OtherAI -->|"response"| MessageProcessor
    MessageProcessor -->|"formats reply"| WechatyBot
    WechatyBot -->|"sends response"| WeChatUser
```

Sources: [src/index.js:1-254]()

## Bot Initialization and Configuration

The bot is initialized using the Wechaty framework and configured with environment variables loaded through dotenv.

```mermaid
sequenceDiagram
    participant CLI as "cli.js"
    participant Index as "index.js"
    participant Env as ".env file"
    participant Bot as "WechatyEveryDay Bot"
    participant AI as "AI Service"
    
    CLI->>Index: Start command
    Index->>Env: Load environment variables
    Note over Env: SERVICE_TYPE, API keys, etc.
    
    alt Environment contains SERVICE_TYPE
        Index->>Index: Use configured service type
    else No SERVICE_TYPE defined
        Index->>CLI: Present interactive service selection
        CLI->>Index: User selects service
    end
    
    Index->>Index: handleStart(serviceType)
    Index->>Index: Validate required API keys
    Index->>Bot: bot.start()
    Bot->>Bot: Register event handlers
    Bot->>Bot: Connect to WeChat
    Bot->>AI: Initialize connection to selected AI service
```

The bot is configured using environment variables loaded from `.env`. The most important configuration is the selection of the AI service through `SERVICE_TYPE`. If this is not set, the user is prompted to select a service interactively.

Sources: [src/index.js:13-14](), [src/index.js:210-226]()

## Core Bot Instance

The heart of the system is the Wechaty bot instance, defined in `index.js`.

```mermaid
graph TD
    subgraph "WechatyBot Instance"
        Bot["bot = WechatyBuilder.build({...})"]
        EventRegistration["Event Registration"]
        
        subgraph "Event Handlers"
            OnScan["onScan handler"]
            OnLogin["onLogin handler"]
            OnLogout["onLogout handler"] 
            OnMessage["onMessage handler"]
            OnFriendship["onFriendShip handler"]
            OnError["error handler"]
        end
    end
    
    Bot -->|"registers"| EventRegistration
    EventRegistration -->|"bot.on('scan')"| OnScan
    EventRegistration -->|"bot.on('login')"| OnLogin
    EventRegistration -->|"bot.on('logout')"| OnLogout
    EventRegistration -->|"bot.on('message')"| OnMessage
    EventRegistration -->|"bot.on('friendship')"| OnFriendship
    EventRegistration -->|"bot.on('error')"| OnError
```

The bot instance is created with a specific puppet (`wechaty-puppet-wechat4u`) that enables communication with WeChat. It registers handlers for various events like scanning QR codes, login, logout, receiving messages, and friend requests.

Sources: [src/index.js:68-99]()

## Message Flow Architecture

When a message is received from WeChat, it flows through the system as follows:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Wechaty as "Wechaty Framework"
    participant Bot as "WechatyEveryDay Bot"
    participant MessageHandler as "defaultMessage()"
    participant AIRouter as "getServe()"
    participant AIService as "Selected AI Service"
    
    User->>Wechaty: Send message
    Wechaty->>Bot: Trigger onMessage event
    Bot->>MessageHandler: Call defaultMessage(msg, bot, serviceType)
    
    MessageHandler->>MessageHandler: Apply message filters
    
    alt Message passes filters
        MessageHandler->>AIRouter: Get appropriate AI service
        AIRouter->>AIService: Select service based on serviceType
        AIService->>AIService: Process message with AI
        AIService->>MessageHandler: Return AI response
        MessageHandler->>Wechaty: Format and send response
        Wechaty->>User: Deliver response to user
    else Message filtered out
        MessageHandler->>Bot: Ignore message
    end
```

The key function is `defaultMessage()` which handles all message processing logic, including filtering messages and routing them to the appropriate AI service.

Sources: [src/index.js:58-63]()

## AI Service Selection and Routing

The system supports multiple AI services, which are selected either through configuration or user choice at startup.

```mermaid
graph TD
    subgraph "AI Service Selection"
        ServiceType["serviceType variable"]
        HandleStart["handleStart() function"]
        EnvCheck["Environment variable checks"]
        BotStart["botStart() function"]
    end
    
    subgraph "Service Options"
        ChatGPT["ChatGPT (OpenAI)"]
        Doubao["doubao"]
        DeepSeek["deepseek"]
        Kimi["Kimi"]
        Xunfei["Xunfei"]
        DeepSeekFree["deepseek-free"]
        AI302["302AI"]
        Dify["dify"]
        Ollama["ollama"]
        Tongyi["tongyi"]
        Claude["claude"]
    end
    
    ServiceType -->|"passed to"| HandleStart
    HandleStart -->|"validates"| EnvCheck
    EnvCheck -->|"if valid"| BotStart
    
    HandleStart -->|"serviceType='ChatGPT'"| ChatGPT
    HandleStart -->|"serviceType='doubao'"| Doubao
    HandleStart -->|"serviceType='deepseek'"| DeepSeek
    HandleStart -->|"serviceType='Kimi'"| Kimi
    HandleStart -->|"serviceType='Xunfei'"| Xunfei
    HandleStart -->|"serviceType='deepseek-free'"| DeepSeekFree
    HandleStart -->|"serviceType='302AI'"| AI302
    HandleStart -->|"serviceType='dify'"| Dify
    HandleStart -->|"serviceType='ollama'"| Ollama
    HandleStart -->|"serviceType='tongyi'"| Tongyi
    HandleStart -->|"serviceType='claude'"| Claude
```

The available services are defined in the `serveList` array, and the system validates that the required API keys are configured for the selected service before starting the bot.

Sources: [src/index.js:121-184](), [src/index.js:186-199]()

## Component Dependencies and Package Structure

The system relies on various libraries and components, as defined in the package.json:

```mermaid
graph TD
    subgraph "Main Entry Points"
        Cli["cli.js"]
        Index["index.js"]
    end
    
    subgraph "Core Dependencies"
        Wechaty["wechaty"]
        WechatyPuppet["wechaty-puppet-wechat4u"]
        Axios["axios"]
        Dotenv["dotenv"]
        Commander["commander"]
        Inquirer["inquirer"]
    end
    
    subgraph "AI Integration"
        OpenAI["openai"]
        ChatGPT["chatgpt"]
        CryptoJS["crypto-js"]
        WS["ws"]
    end
    
    Cli -->|"imports"| Index
    Index -->|"uses"| Wechaty
    Index -->|"uses"| WechatyPuppet
    Index -->|"uses"| Dotenv
    Index -->|"uses"| Commander
    Index -->|"uses"| Inquirer
    
    Index -->|"integrates with"| OpenAI
    Index -->|"integrates with"| ChatGPT
    Index -->|"integrates with"| CryptoJS
    Index -->|"integrates with"| WS
    
    Wechaty -->|"connects to"| WechatyPuppet
```

The system uses these key dependencies:
- `wechaty` and `wechaty-puppet-wechat4u` for WeChat integration
- `openai` and other AI libraries for AI service integration
- `dotenv` for environment configuration
- `commander` and `inquirer` for the CLI interface

Sources: [package.json:1-54]()

## Key Data Flow Processes

The following table summarizes the key processes in the system's core architecture:

| Process | Main Components | Description |
|---------|----------------|-------------|
| Initialization | cli.js, index.js | Loads environment variables, selects AI service, initializes bot |
| Authentication | onScan, onLogin handlers | Generates QR code, manages login process |
| Message Reception | onMessage handler | Receives messages from WeChat |
| Message Processing | defaultMessage() | Applies filters, processes message content |
| AI Service Selection | getServe() | Selects appropriate AI service based on configuration |
| Response Generation | AI Service modules | Generates responses using selected AI model |
| Message Delivery | Wechaty framework | Delivers responses back to WeChat users |

Sources: [src/index.js:18-27](), [src/index.js:30-35](), [src/index.js:58-63]()

## Error Handling

The system includes robust error handling at multiple levels:

1. Bot-level error handling via the `error` event
2. Process-level error handling via `uncaughtException`
3. Service-specific validation before bot initialization

This ensures the system can recover from errors and provide useful error messages to the user.

Sources: [src/index.js:89-99](), [src/index.js:109-118]()

## Configuration Management

The system uses environment variables loaded from a `.env` file to configure various aspects:

1. AI service selection (`SERVICE_TYPE`)
2. API keys for various AI services
3. Bot behavior and settings

The configuration is validated before bot initialization to ensure all required settings are present.

Sources: [src/index.js:13-14](), [src/index.js:121-184]()

---

