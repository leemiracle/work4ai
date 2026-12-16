<!-- source: DeepWiki mcp.deepwiki.com · repo fuergaosi233/wechat-chatgpt · page 1 Overview · fetched 2026-11-19 -->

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

