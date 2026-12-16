# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [sponsors/server.jpg](sponsors/server.jpg)

</details>



## Purpose and Scope

The wechat-bot is a versatile chat bot system that integrates WeChat messaging capabilities with various AI language models. Built on the foundation of `wechaty` framework and supporting multiple AI services, the system allows for automatic responses to WeChat messages in both private and group conversations.

This document provides a high-level overview of the wechat-bot system architecture, key components, and operational flow. For detailed installation instructions, see [Installation and Setup](#2), and for configuration options, refer to [Configuration](#3).

Sources: [README.md:5-7]()

## System Architecture

The wechat-bot system consists of several key components working together to provide an intelligent chat interface through WeChat. The following diagram illustrates the high-level architecture:

```mermaid
graph TD
    subgraph "External_Services"
        WeChat["WeChat Platform"]
        LLMs["AI Language Models"]
    end
    
    subgraph "WeChat_Bot_System"
        WechatyFramework["wechaty Framework"]
        Core["Core Bot System"]
        MessageHandler["sendMessage.js"]
        AIRouter["serve.js (AI Router)"]
        Config["Environment Configuration"]
        
        subgraph "AI_Service_Implementations"
            OpenAI["ChatGPT/OpenAI"]
            Xunfei["Xunfei"]
            Kimi["Kimi"]
            DeepSeek["DeepSeek"]
            Dify["Dify"]
            Ollama["Ollama"]
            Tongyi["Tongyi Qianwen"]
            Claude["Claude"]
            Other["Other AI Services"]
        end
    end
    
    WeChat <--> WechatyFramework
    WechatyFramework <--> Core
    Core <--> MessageHandler
    MessageHandler <--> AIRouter
    AIRouter <--> AI_Service_Implementations
    AI_Service_Implementations <--> LLMs
    Config --> Core
    Config --> AI_Service_Implementations
```

Sources: [README.md:5-7](), [package.json:30-46]()

## Key Components

### 1. Wechaty Framework

The system uses the `wechaty` library as the foundation for interacting with WeChat. It handles the core messaging capabilities, user authentication, and event management.

### 2. Core Bot System

Manages the overall operation of the bot, including initialization, event handling, and message routing. The core system integrates with the Wechaty framework and coordinates interactions between different components.

### 3. Message Handler

Located in `sendMessage.js`, this component processes incoming messages, applies filtering rules (whitelist, mentions), and orchestrates the generation of responses through AI services.

### 4. AI Service Router

Implemented in `serve.js`, this component dynamically selects the appropriate AI service based on configuration and routes requests accordingly. It provides an abstraction layer between the messaging system and various AI service implementations.

### 5. AI Service Implementations

The system supports integration with multiple AI services:

| Service | Description | Configuration Key |
|---------|-------------|------------------|
| DeepSeek | AI platform with free tier | `DEEPSEEK_FREE_TOKEN` |
| ChatGPT/OpenAI | OpenAI's GPT models | `OPENAI_API_KEY` |
| Tongyi Qianwen | Aliyun's AI service | `TONGYI_API_KEY` |
| Xunfei | iFlytek's AI service | `XUNFEI_*` keys |
| Kimi | Moonshot's AI service | `KIMI_API_KEY` |
| Dify | Configurable AI platform | `DIFY_API_KEY` |
| Ollama | Local AI service | `OLLAMA_URL`, `OLLAMA_MODEL` |
| 302.AI | AI aggregation platform | `_302AI_API_KEY` |
| Claude | Anthropic's AI assistant | `CLAUDE_API_KEY` |

### 6. Configuration System

Uses environment variables loaded from a `.env` file to configure all aspects of the system, including API keys, model selection, and bot behavior settings.

Sources: [README.md:25-125](), [package.json:30-46]()

## Message Flow

The following diagram illustrates how messages flow through the system:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant WeChat as "WeChat Platform"
    participant Wechaty as "wechaty Framework"
    participant Bot as "Core Bot System"
    participant Handler as "sendMessage.js"
    participant Router as "serve.js"
    participant AI as "AI Service"
    participant LLM as "LLM API"

    User->>WeChat: Send message
    WeChat->>Wechaty: Message event
    Wechaty->>Bot: onMessage event
    Bot->>Handler: Process message
    
    Handler->>Handler: Check whitelist/filters
    alt Message passes filters
        Handler->>Router: getServe(serviceType)
        Router->>AI: Select appropriate service
        AI->>LLM: Send prompt
        LLM->>AI: Return response
        AI->>Handler: Return processed response
        Handler->>Wechaty: Send response
        Wechaty->>WeChat: Send to platform
        WeChat->>User: Deliver response
    else Message fails filters
        Handler->>Bot: Ignore message
    end
```

Sources: [README.md:212-231]()

## AI Service Integration

The system uses a flexible architecture to integrate with multiple AI services through a centralized router:

```mermaid
graph TD
    subgraph "AI_Router"
        getServe["serve.js: getServe()"]
    end
    
    subgraph "AI_Services"
        ChatGPT["OpenAI/ChatGPT"]
        Xunfei["Xunfei"]
        Kimi["Kimi"]
        DeepSeek["DeepSeek"]
        DeepSeekFree["DeepSeek Free"]
        AI302["302AI"]
        Dify["Dify"]
        Ollama["Ollama"]
        Tongyi["Tongyi Qianwen"]
        Claude["Claude"]
    end
    
    getServe -->|"serviceType='ChatGPT'"| ChatGPT
    getServe -->|"serviceType='Xunfei'"| Xunfei
    getServe -->|"serviceType='Kimi'"| Kimi
    getServe -->|"serviceType='deepseek'"| DeepSeek
    getServe -->|"serviceType='deepseek-free'"| DeepSeekFree
    getServe -->|"serviceType='302AI'"| AI302
    getServe -->|"serviceType='dify'"| Dify
    getServe -->|"serviceType='ollama'"| Ollama
    getServe -->|"serviceType='tongyi'"| Tongyi
    getServe -->|"serviceType='claude'"| Claude
```

Sources: [README.md:25-125]()

## Configuration Options

The system uses a `.env` file for configuration, with the following key options:

| Category | Configuration Key | Description |
|----------|------------------|-------------|
| Bot Settings | `BOT_NAME` | Name of the bot (e.g., "@可乐") |
| | `ALIAS_WHITELIST` | Comma-separated list of contact names allowed to trigger the bot |
| | `ROOM_WHITELIST` | Comma-separated list of group chat names allowed to trigger the bot |
| | `AUTO_REPLY_PREFIX` | Optional prefix to trigger automatic replies |
| AI Service | `OPENAI_API_KEY`, etc. | API keys for various AI services |
| | `OPENAI_MODEL`, etc. | Model selection for AI services |
| | `SERVICE_TYPE` | Default AI service to use |

Sources: [README.md:212-231]()

## Technical Requirements

To run the wechat-bot system, you need:

- Node.js >= v18.0 (LTS version recommended)
- API keys for at least one supported AI service
- Internet connection with appropriate proxy settings if accessing restricted APIs
- Optional: Docker for containerized deployment

Sources: [README.md:163-164](), [README.md:291-300]()

## Deployment Options

The system supports two main deployment methods:

1. **Local Deployment**: Run directly on your local machine using Node.js
2. **Docker Deployment**: Run in a Docker container (see [Docker Deployment](#2.1) for details)

For both deployment methods, proper configuration of environment variables is essential.

Sources: [README.md:161-187](), [README.md:291-300]()

## Security Considerations

The system interacts with both WeChat and external AI services, requiring careful consideration of:

- WeChat account security (risk of warnings or bans with certain protocols)
- API key protection for AI services
- Message content privacy and data handling

Users should be aware that recent WeChat updates have increased scrutiny on bots, and appropriate protocols should be used to minimize risks.

Sources: [README.md:23-23](), [README.md:238-244]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package.json](package.json)
- [sponsors/server.jpg](sponsors/server.jpg)

</details>



This document provides comprehensive instructions for setting up the WeChat Bot system on your local machine or server. The guide covers prerequisites, installation steps, configuration options, and running the bot.

For information about deploying the bot using Docker, see [Docker Deployment](#2.1).

## Prerequisites

Before installing the WeChat Bot, ensure your system meets the following requirements:

- **Node.js**: Version 18.0 or higher (LTS recommended)
- **Network Access**: Reliable internet connection, with proxy configuration if needed for accessing OpenAI or other AI services
- **Development Environment**: Basic understanding of command-line operations

Sources: [README.md:163-164]()

## Installation Process

### Cloning the Repository

First, clone the repository from GitHub:

```bash
git clone https://github.com/wangrongding/wechat-bot.git
cd wechat-bot
```

### Installing Dependencies

The project uses npm or yarn for dependency management. The recommended approach is to use yarn as it helps avoid potential installation issues with Wechaty internal dependencies.

#### Using npm:

```bash
# Install dependencies
npm i
```

#### Using yarn (recommended):

```bash
# Install dependencies
yarn
```

For users in mainland China, it may be helpful to use a mirror registry:

```bash
# Set npm to use Taobao mirror
npm config set registry https://registry.npmmirror.com
```

If you encounter issues with Puppeteer installation, you can set an environment variable to skip downloading Chromium:

```bash
# For macOS/Linux
export PUPPETEER_SKIP_DOWNLOAD='true'

# For Windows
SET PUPPETEER_SKIP_DOWNLOAD='true'
```

Sources: [README.md:167-177](), [README.md:259-267](), [package.json:30-45]()

## Installation Flow Diagram

```mermaid
graph TD
    prereq["Prerequisites Check"] --> clone["Clone Repository"]
    clone --> deps["Install Dependencies"]
    deps --> config["Configure .env File"]
    config --> test["Test AI Service"]
    test --> start["Start Bot Service"]
    start --> login["Scan QR Code to Login"]
    login --> running["Bot Running"]
    
    trouble["Troubleshooting"] -.-> deps
    trouble -.-> test
    trouble -.-> login
```

Sources: [README.md:165-188](), [README.md:247-286]()

## Configuration

The project uses environment variables for configuration, stored in a `.env` file.

### Setting Up Environment Variables

1. Create a `.env` file by copying the example file:

```bash
cp .env.example .env
```

2. Edit the `.env` file to configure your preferred AI service and bot behavior settings.

Sources: [README.md:38-42](), [.gitignore:3]()

### AI Service Configuration

The system supports multiple AI services. You need to configure at least one of these services in your `.env` file:

| AI Service | Required Environment Variables | Notes |
|------------|--------------------------------|-------|
| DeepSeek | `DEEPSEEK_FREE_TOKEN` | Recommended starting option |
| OpenAI/ChatGPT | `OPENAI_API_KEY` | Requires payment and proxy for many regions |
| Xunfei (iFlytek) | `XUNFEI_APP_ID`, `XUNFEI_API_KEY`, `XUNFEI_API_SECRET` | 2 million free tokens per model |
| Tongyi (Alibaba) | `TONGYI_URL`, `TONGYI_API_KEY`, `TONGYI_MODEL` | Aliyun service |
| Kimi | `KIMI_API_KEY` | May have request frequency limitations |
| Dify | `DIFY_API_KEY`, `DIFY_URL` (optional) | Supports private deployment |
| Ollama | `OLLAMA_URL`, `OLLAMA_MODEL`, `OLLAMA_SYSTEM_MESSAGE` | Local AI deployment |
| 302.AI | `_302AI_API_KEY`, `_302AI_MODEL` | AI aggregation platform |
| Claude | `CLAUDE_API_VERSION`, `CLAUDE_API_KEY`, `CLAUDE_MODEL`, `CLAUDE_SYSTEM` | Anthropic's Claude |

Sources: [README.md:25-128]()

### Bot Behavior Configuration

Configure the bot's behavior by setting these variables in your `.env` file:

```
# Bot name - used in group chats, keep the @ symbol
BOT_NAME=@YourBotName

# Contact whitelist - comma-separated list of contacts who can trigger the bot
ALIAS_WHITELIST=Contact1,Contact2

# Room whitelist - comma-separated list of group chats where the bot will respond
ROOM_WHITELIST=Group1,Group2

# Auto-reply prefix - message prefix that triggers bot responses (optional)
AUTO_REPLY_PREFIX=''
```

Sources: [README.md:210-232]()

## Configuration Components

```mermaid
graph TD
    env[".env File"] --> aiConfig["AI Service Configuration"]
    env --> botConfig["Bot Behavior Configuration"]
    
    aiConfig --> openai["OpenAI Service Configuration"]
    aiConfig --> xunfei["Xunfei Service Configuration"]
    aiConfig --> kimi["Kimi Service Configuration"]
    aiConfig --> deepseek["DeepSeek Service Configuration"]
    aiConfig --> other["Other AI Services"]
    
    botConfig --> botName["BOT_NAME (for @ mentions)"]
    botConfig --> contactWhitelist["ALIAS_WHITELIST (allowed contacts)"]
    botConfig --> roomWhitelist["ROOM_WHITELIST (allowed groups)"]
    botConfig --> prefix["AUTO_REPLY_PREFIX (trigger text)"]
```

Sources: [README.md:210-232]()

## Running the Bot

### Testing Your Configuration

Before starting the bot, it's recommended to test your AI service configuration:

```bash
# Test general functionality
npm run test

# Test specific AI services
npm run test-openai
npm run test-xunfei
npm run test-kimi
npm run test-dify
```

If the test is successful, you'll see a response from the AI service. This confirms your API keys and network configuration are working correctly.

Sources: [package.json:11-15](), [README.md:202-207]()

### Starting the Service

To start the bot with interactive service selection:

```bash
npm run dev
# or
npm run start
```

To start with a specific AI service:

```bash
npm run start -- --serve ServiceName
```

Replace `ServiceName` with one of: `ChatGPT`, `Kimi`, `Xunfei`, etc.

Sources: [package.json:8-10](), [README.md:181-188](), [README.md:193-200]()

### Login Process

After starting the service, you'll see a QR code in the terminal. Scan this code with your WeChat app to log in:

1. Open WeChat on your phone
2. Use the "Scan" feature
3. Scan the QR code displayed in your terminal
4. Confirm the login on your phone

Once logged in, the bot will be active and respond according to your configuration.

Source: [README.md:189-191]()

## System Architecture and Code Structure

The following diagram illustrates how the installation and configuration components relate to the actual code structure:

```mermaid
graph TD
    subgraph "Entry Points"
        cli["cli.js (CLI Interface)"]
        index["index.js (Main Entry)"]
    end
    
    subgraph "Core Components"
        bot["WechatyEveryDay (Bot Class)"]
        msgHandler["defaultMessage() (Message Handler)"]
        serviceRouter["getServe() (AI Service Router)"]
    end
    
    subgraph "Configuration"
        envFile[".env File"]
        dotenv["dotenv.config()"]
    end
    
    subgraph "AI Service Implementations"
        openai["src/openai/index.js"]
        xunfei["src/xunfei/index.js"]
        kimi["src/kimi/index.js"]
        deepseek["src/deepseek/index.js"]
        others["Other AI Service Modules"]
    end
    
    cli --> index
    index --> dotenv
    envFile --> dotenv
    dotenv --> bot
    dotenv --> serviceRouter
    
    bot --> msgHandler
    msgHandler --> serviceRouter
    
    serviceRouter --> openai
    serviceRouter --> xunfei
    serviceRouter --> kimi
    serviceRouter --> deepseek
    serviceRouter --> others
```

Sources: [package.json:8-16](), [README.md:210-232]()

## Environment to System Components Relationship

This diagram illustrates how environment variables in the `.env` file control different aspects of the system:

```mermaid
graph LR
    subgraph "Environment File"
        env[".env File"]
    end
    
    subgraph "AI Configuration"
        apiKeys["API Keys (OPENAI_API_KEY, etc.)"]
        apiUrls["API URLs"]
        models["Model Names"]
        systemPrompts["System Prompts"]
    end
    
    subgraph "Bot Configuration"
        botName["BOT_NAME"]
        whitelists["ALIAS_WHITELIST, ROOM_WHITELIST"]
        prefix["AUTO_REPLY_PREFIX"]
        defaultService["DEFAULT_SERVICE"]
    end
    
    subgraph "System Components"
        handler["Message Handler"]
        router["AI Service Router"]
        aiServices["AI Service Implementations"]
        wechaty["Wechaty Framework"]
    end
    
    env --> apiKeys
    env --> apiUrls
    env --> models
    env --> systemPrompts
    env --> botName
    env --> whitelists
    env --> prefix
    env --> defaultService
    
    apiKeys --> aiServices
    apiUrls --> aiServices
    models --> aiServices
    systemPrompts --> aiServices
    
    botName --> handler
    whitelists --> handler
    prefix --> handler
    
    defaultService --> router
    
    handler --> wechaty
    router --> handler
    aiServices --> router
```

Sources: [README.md:25-128](), [README.md:210-232]()

## Troubleshooting Common Issues

### Dependency Installation Issues

If you encounter problems during dependency installation:

- Delete the `node_modules` folder and any lock files (`package-lock.json`, `yarn.lock`)
- Try installing again with a clean slate
- Consider using yarn instead of npm if you experience issues

Sources: [README.md:255-258](), [.gitignore:1,5-6]()

### Connection Problems

If your bot cannot connect to AI services:

1. **Proxy Configuration**: For services requiring a proxy (like OpenAI in some regions), configure your terminal:

   ```bash
   # For macOS/Linux
   export https_proxy=http://127.0.0.1:your_proxy_port
   export http_proxy=http://127.0.0.1:your_proxy_port
   export all_proxy=socks5://127.0.0.1:your_proxy_port
   ```

2. **API Key Validation**: Ensure your API keys are valid and have sufficient credit

3. **Network Restrictions**: Some services may be restricted in certain regions

Sources: [README.md:271-278]()

### WeChat Login Issues

If you encounter issues with WeChat login:

- WeChat may show warnings about external clients
- Consider using the pad protocol for better stability (requires purchase)
- Avoid frequent login/logout to prevent WeChat from flagging your account

Sources: [README.md:238-244]()

## Next Steps

After successfully installing and configuring your WeChat Bot, you may want to:

1. Customize your bot's behavior and responses
2. Explore different AI service options
3. Consider Docker deployment for production use (see [Docker Deployment](#2.1))

For more detailed information about configuration options, refer to the [Configuration](#3) page.

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.alpine](Dockerfile.alpine)
- [README.md](README.md)
- [sponsors/server.jpg](sponsors/server.jpg)

</details>



This page provides detailed instructions for deploying the WeChat bot using Docker containers. Docker enables consistent, isolated, and reproducible deployment of the bot across different environments. For information about general installation and setup without Docker, see [Installation and Setup](#2).

## Overview

The WeChat bot project includes two Docker configuration options: a standard Dockerfile based on Node.js 19 and a lighter Alpine Linux variant. Both configurations automatically install all required dependencies and set up the necessary environment for running the bot.

```mermaid
flowchart TD
    subgraph "Host Machine"
        ENV[".env File"]
        Docker["Docker Engine"]
    end
    
    subgraph "Docker Container"
        NodeJS["Node.js Runtime"]
        BotCode["WechatBot Code"]
        Deps["Dependencies"]
        ChromiumBrowser["Chromium Browser"]
    end

    subgraph "External Services"
        WeChat["WeChat Platform"]
        AIServices["AI Services\n(OpenAI, Xunfei, etc.)"]
    end

    ENV --> |"Mounted as Volume"| Docker
    Docker --> |"Creates"| NodeJS
    NodeJS --> BotCode
    BotCode --> |"Uses"| Deps
    BotCode --> |"Accesses"| ChromiumBrowser
    BotCode --> |"Connects to"| WeChat
    BotCode --> |"Requests"| AIServices
```

Sources: [Dockerfile](). [Dockerfile.alpine](). [README.md:290-297]().

## Prerequisites

Before deploying with Docker, ensure you have:

1. Docker installed on your system
2. Configured your `.env` file with the appropriate AI service credentials
3. Access to the WeChat bot repository

## Docker Configuration Files

The repository includes the following Docker-related files:

| File | Purpose |
|------|---------|
| `Dockerfile` | Standard Docker configuration using Node.js 19 |
| `Dockerfile.alpine` | Lightweight Alpine-based configuration |
| `.dockerignore` | Specifies files to exclude from Docker build context |

Sources: [Dockerfile](). [Dockerfile.alpine](). [.dockerignore]().

## Docker Image Structure

```mermaid
flowchart TD
    subgraph "Docker Image Layers"
        BaseImage["node:19 Image"]
        SystemDeps["System Dependencies\n(Chromium, FFmpeg, etc.)"]
        NodeDeps["Node.js Dependencies"]
        AppCode["Application Code"]
        Entrypoint["Entrypoint (npm run dev)"]
    end
    
    BaseImage --> SystemDeps
    SystemDeps --> NodeDeps
    NodeDeps --> AppCode
    AppCode --> Entrypoint
```

Sources: [Dockerfile:3-42](). [Dockerfile.alpine:3-41]().

## Deployment Steps

### 1. Build the Docker Image

```bash
docker build . -t wechat-bot
```

This command builds a Docker image from the standard Dockerfile and tags it as `wechat-bot`.

To use the Alpine variant instead:

```bash
docker build -f Dockerfile.alpine . -t wechat-bot
```

### 2. Run the Container

```bash
docker run -d --rm --name wechat-bot -v $(pwd)/.env:/app/.env wechat-bot
```

Command breakdown:
- `-d`: Runs the container in detached mode (background)
- `--rm`: Automatically removes the container when it stops
- `--name wechat-bot`: Names the container "wechat-bot"
- `-v $(pwd)/.env:/app/.env`: Mounts your local `.env` file into the container
- `wechat-bot`: The image name to run

Sources: [README.md:290-297]().

### 3. Specify AI Service (Optional)

To start the container with a specific AI service instead of the interactive selection:

```bash
docker run -d --rm --name wechat-bot -v $(pwd)/.env:/app/.env wechat-bot npm run start -- --serve Xunfei
```

This command runs the container with the Xunfei AI service. You can replace `Xunfei` with `ChatGPT`, `Kimi`, or any other supported service.

Sources: [README.md:196-200]().

## Dockerfile Explained

The standard Dockerfile uses a multi-stage build approach to handle different registry sources:

```mermaid
flowchart TD
    BaseNodeImage["node:19"] --> AptSource{"APT_SOURCE\nParameter"}
    AptSource -->|"default"| BuilderDefault["builder-default"]
    AptSource -->|"aliyun"| BuilderAliyun["builder-aliyun\n(China mirrors)"]
    BuilderDefault --> Builder["builder stage"]
    BuilderAliyun --> Builder
    Builder --> InstallDeps["Install System Dependencies"]
    InstallDeps --> SetupEnv["Setup Environment Variables"]
    SetupEnv --> InstallNodeModules["Install Node Modules"]
    InstallNodeModules --> CopyApp["Copy Application Code"]
    CopyApp --> FinalImage["Final Image"]
```

Key sections in the Dockerfile:

1. **Base Image Selection**:
   - Uses `node:19` as the base image
   - Supports different APT sources based on the `APT_SOURCE` build argument

2. **System Dependencies**:
   - Installs necessary packages like Chromium, FFmpeg, and build tools
   - Configures Puppeteer to use the system Chromium instead of downloading its own

3. **Application Setup**:
   - Copies package.json and installs dependencies
   - Copies application code
   - Sets the default command to `npm run dev`

Sources: [Dockerfile:1-58]().

## Alpine Variant

The Alpine variant (`Dockerfile.alpine`) provides a lighter-weight alternative:

| Feature | Standard Dockerfile | Alpine Variant |
|---------|---------------------|---------------|
| Base Image | `node:19` | `node:19-alpine` |
| Image Size | Larger | Smaller (~70% reduction) |
| Dependencies | Full Debian packages | Minimal Alpine packages |
| Package Manager | apt | apk |

The Alpine variant is recommended when deployment size and resource usage are concerns.

Sources: [Dockerfile.alpine:1-46]().

## Environment Configuration

The container uses the `.env` file mounted from the host for configuration:

```mermaid
flowchart LR
    subgraph "Host"
        EnvFile[".env file"]
    end
    
    subgraph "Container"
        MountedEnv["Mounted .env file\n/app/.env"]
        DotenvConfig["dotenv.config()"]
        EnvVars["Environment Variables"]
        BotConfig["Bot Configuration"]
        AIConfig["AI Service Configuration"]
    end
    
    EnvFile -->|"Docker Volume Mount"| MountedEnv
    MountedEnv -->|"Loaded by"| DotenvConfig
    DotenvConfig --> EnvVars
    EnvVars --> BotConfig
    EnvVars --> AIConfig
```

Important environment variables include:

- `OPENAI_API_KEY`, `XUNFEI_APP_ID`, etc. - API keys for different AI services
- `BOT_NAME` - The bot's name for @ mentions
- `ROOM_WHITELIST` - Chat rooms where the bot should respond
- `ALIAS_WHITELIST` - Contacts that can interact with the bot
- `AUTO_REPLY_PREFIX` - Optional prefix for triggering automatic replies

Sources: [README.md:219-232]().

## Troubleshooting

### Node Download Timeout During Build

If the Docker build process repeatedly times out while downloading Node.js:

1. Download the Node.js image to your local Docker repository:
   ```bash
   docker pull node:19
   ```

2. Modify the Dockerfile reference to use your local Node.js image version.

Sources: [README.md:299-300]().

### Container Not Responding

If the container starts but doesn't respond to messages:

1. Check the container logs:
   ```bash
   docker logs wechat-bot
   ```

2. Verify your `.env` file configuration is correct
3. Ensure your AI service API keys are valid and have sufficient balance
4. Check that your terminal/server has proper network access to both WeChat and the AI service

### Scan QR Code Issues

When running in detached mode, you won't see the QR code for login. To view it:

1. Run the container in interactive mode:
   ```bash
   docker run -it --rm -v $(pwd)/.env:/app/.env wechat-bot
   ```

2. Scan the QR code when prompted

## Advanced Configuration

### Building with China Mirrors

To build using Aliyun mirrors (helpful in China):

```bash
docker build --build-arg APT_SOURCE=aliyun -t wechat-bot .
```

This uses Aliyun mirrors for both apt packages and npm dependencies.

Sources: [Dockerfile:1-13](). [Dockerfile.alpine:1-29]().

### Custom Startup Command

To run a different command than the default:

```bash
docker run -d --rm -v $(pwd)/.env:/app/.env wechat-bot npm run start -- --serve ChatGPT
```

This directly specifies the ChatGPT service to use.

Sources: [README.md:196-200]().

## Container Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant Docker as Docker Container
    participant WeChat as WeChat Platform
    participant AI as AI Service

    User->>Docker: 1. Start container
    Docker->>Docker: 2. Load environment from .env
    Docker->>Docker: 3. Run npm start
    Docker->>User: 4. Display QR code
    User->>Docker: 5. Scan QR code
    Docker->>WeChat: 6. Authenticate
    WeChat->>Docker: 7. Login success
    
    loop Message handling
        WeChat->>Docker: 8. Incoming message
        Docker->>Docker: 9. Check whitelist & filters
        Docker->>AI: 10. Send prompt
        AI->>Docker: 11. Return response
        Docker->>WeChat: 12. Send reply
    end
```

Sources: [README.md:187-190](). [README.md:290-297]().

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [sponsors/server.jpg](sponsors/server.jpg)

</details>



The configuration system in the wechat-bot project controls all aspects of the bot's behavior, AI service connections, and message handling rules. This page documents all available configuration options and explains how to properly set up your environment.

For installation instructions, see [Installation and Setup](#2).

## Configuration Overview

The wechat-bot uses a `.env` file for configuration, which contains API keys, model parameters, whitelist settings, and behavior controls. The configuration system enables you to:

1. Connect to any of 9 supported AI services
2. Control which contacts and group chats the bot responds to
3. Customize the bot's identity and response behavior
4. Configure system prompts for AI models
5. Set default service selection

```mermaid
graph TD
    subgraph "Configuration System"
        env_example[".env.example"] -->|"Copy as template"| env_file[".env"]
        env_file -->|"Load with dotenv"| env_vars["Environment Variables"]
    end
    
    subgraph "Configuration Categories"
        AI_Creds["AI Service Credentials"]
        AI_Params["AI Service Parameters"]
        Bot_Behavior["Bot Behavior Settings"]
        Message_Filtering["Message Filtering Rules"]
    end
    
    env_vars --> AI_Creds
    env_vars --> AI_Params
    env_vars --> Bot_Behavior
    env_vars --> Message_Filtering
    
    subgraph "System Components"
        AI_Creds -->|"Enables"| AI_Connection["AI Service Connection"]
        AI_Params -->|"Controls"| AI_Responses["AI Response Generation"]
        Bot_Behavior -->|"Defines"| Bot_Identity["Bot Identity"]
        Message_Filtering -->|"Determines"| Message_Processing["Message Processing Logic"]
    end
```

Sources: [.env.example:1-109]()

## Setting Up Your Configuration

To configure the bot:

1. Create your configuration file by copying the template:
   ```sh
   cp .env.example .env
   ```

2. Edit the `.env` file to add your API keys and customize settings

3. Save the file and start the bot with:
   ```sh
   npm run dev
   ```

All settings are managed through this single `.env` file.

Sources: [README.md:38-43](), [README.md:162-199]()

## AI Service Configuration

The bot supports 9 different AI services. You only need to configure one service to get started. Each service has different configuration requirements as detailed below.

### Supported AI Services

The following table shows all supported AI services and their corresponding configuration variables:

| Service | Main API Key Variable | Configuration Variables |
|---------|---------------|------------------------|
| OpenAI/ChatGPT | `OPENAI_API_KEY` | `OPENAI_PROXY_URL`, `OPENAI_MODEL`, `OPENAI_SYSTEM_MESSAGE` |
| Xunfei (科大讯飞) | `XUNFEI_API_KEY` | `XUNFEI_APP_ID`, `XUNFEI_API_SECRET`, `XUNFEI_MODEL_VERSION`, `XUNFEI_PROMPT` |
| DeepSeek Free | `DEEPSEEK_FREE_TOKEN` | `DEEPSEEK_FREE_URL`, `DEEPSEEK_FREE_MODEL`, `DEEPSEEK_FREE_SYSTEM_MESSAGE` |
| Kimi | `KIMI_API_KEY` | - |
| 302AI | `_302AI_API_KEY` | `_302AI_MODEL` |
| Dify | `DIFY_API_KEY` | `DIFY_URL` |
| Tongyi (通义千问) | `TONGYI_API_KEY` | `TONGYI_URL`, `TONGYI_MODEL` |
| Claude | `CLAUDE_API_KEY` | `CLAUDE_API_VERSION`, `CLAUDE_MODEL`, `CLAUDE_SYSTEM` |
| Ollama (Local) | - | `OLLAMA_URL`, `OLLAMA_MODEL`, `OLLAMA_SYSTEM_MESSAGE` |

Sources: [.env.example:3-93](), [README.md:25-128]()

### AI Service Selection Flow

```mermaid
graph TD
    subgraph "Service Selection"
        start["Start Bot"] -->|"Check env"| check_config{"SERVICE_TYPE configured?"}
        check_config -->|"Yes"| use_configured["Use configured service"]
        check_config -->|"No"| interactive["Show interactive prompt"]
        interactive --> user_selects["User selects service"]
        user_selects --> use_configured
    end
    
    subgraph "Service Initialization"
        use_configured --> getServe["serve.js: getServe()"]
        getServe --> serviceSwitch{"Switch based on serviceType"}
        
        serviceSwitch -->|"'ChatGPT'"| openai["Initialize OpenAI with credentials"]
        serviceSwitch -->|"'Xunfei'"| xunfei["Initialize Xunfei with credentials"]
        serviceSwitch -->|"'Kimi'"| kimi["Initialize Kimi with credentials"]
        serviceSwitch -->|"'deepseek-free'"| deepseek["Initialize DeepSeek with credentials"]
        serviceSwitch -->|"'302AI'"| ai302["Initialize 302AI with credentials"]
        serviceSwitch -->|"'dify'"| dify["Initialize Dify with credentials"]
        serviceSwitch -->|"'tongyi'"| tongyi["Initialize Tongyi with credentials"]
        serviceSwitch -->|"'claude'"| claude["Initialize Claude with credentials"]
        serviceSwitch -->|"'ollama'"| ollama["Initialize Ollama with credentials"]
    end
    
    subgraph "Bot Operation"
        openai --> bot_ready["Bot ready to process messages"]
        xunfei --> bot_ready
        kimi --> bot_ready
        deepseek --> bot_ready
        ai302 --> bot_ready
        dify --> bot_ready
        tongyi --> bot_ready
        claude --> bot_ready
        ollama --> bot_ready
    end
```

Sources: [README.md:193-199]()

### OpenAI (ChatGPT) Configuration

```
OPENAI_API_KEY='your_api_key'
OPENAI_PROXY_URL='https://openai.xxxx.com/v1/'  # Optional proxy URL
OPENAI_MODEL='gpt-4o'                           # Default is gpt-4o if not specified
OPENAI_SYSTEM_MESSAGE='You are a personal assistant.'
```

The API key can be obtained from [OpenAI's platform](https://platform.openai.com/settings/organization/api-keys). If you're in a region with restricted access to OpenAI, you can use a proxy URL.

Sources: [.env.example:3-7](), [README.md:31-43]()

### Xunfei (科大讯飞) Configuration

```
XUNFEI_APP_ID='your_app_id'
XUNFEI_API_KEY='your_api_key'
XUNFEI_API_SECRET='your_api_secret'
XUNFEI_MODEL_VERSION='v4.0'    # Options: v3.5, v4.0, max-32k, pro-128k
XUNFEI_PROMPT='你是一个专业的智能助手，能够回答用户提出的各种问题。'
```

API credentials can be obtained from [Xunfei's console](https://console.xfyun.cn/services/bm35). Each model provides 2 million free tokens.

Sources: [.env.example:50-57](), [README.md:61-66]()

### DeepSeek Free Configuration

```
DEEPSEEK_FREE_URL='https://api.deepseek.com/chat/completions'
DEEPSEEK_FREE_TOKEN='your_token'
DEEPSEEK_FREE_MODEL='deepseek-chat'  # Options: deepseek-chat, deepseek-coder
DEEPSEEK_FREE_SYSTEM_MESSAGE='You are a personal assistant.'
```

Token can be obtained from [DeepSeek's platform](https://platform.deepseek.com/usage).

Sources: [.env.example:59-64](), [README.md:27-30]()

### Kimi Configuration

```
KIMI_API_KEY='your_api_key'
```

API key can be obtained from [Kimi's platform](https://platform.moonshot.cn/console/api-keys). Note that Kimi has relatively strict request limits.

Sources: [.env.example:47-48](), [README.md:68-71]()

### 302AI Configuration

```
_302AI_API_KEY='your_api_key'
_302AI_MODEL='gpt-4o-mini'
```

API key can be added from [302AI's dashboard](https://dash.302.ai/apis/list).

Sources: [.env.example:67-68](), [README.md:99-108]()

### Dify Configuration

```
DIFY_API_KEY='your_api_key'
DIFY_URL='https://api.dify.ai'  # Optional for custom deployments
```

API key can be obtained from [Dify.ai](https://dify.ai/) after creating an application.

Sources: [.env.example:70-72](), [README.md:73-84]()

### Tongyi (通义千问) Configuration

```
TONGYI_URL='https://dashscope.aliyuncs.com/compatible-mode/v1'
TONGYI_API_KEY='your_api_key'
TONGYI_MODEL='qwen-plus'
```

API key can be obtained from Alibaba Cloud.

Sources: [.env.example:74-81](), [README.md:45-59]()

### Claude Configuration

```
CLAUDE_API_VERSION='2023-06-01'
CLAUDE_API_KEY='your_api_key'
CLAUDE_MODEL='claude-3-5-sonnet-latest'
CLAUDE_SYSTEM='your_system_prompt'
```

API key can be obtained from [Claude's console](https://console.anthropic.com).

Sources: [.env.example:83-88](), [README.md:110-125]()

### Ollama (Local AI) Configuration

```
OLLAMA_URL='http://127.0.0.1:11434/api/chat'
OLLAMA_MODEL='qwen2.5:7b'
OLLAMA_SYSTEM_MESSAGE='You are a personal assistant.'
```

Ollama runs locally on your machine, so no external API key is needed.

Sources: [.env.example:90-93](), [README.md:86-97]()

## Bot Behavior Configuration

These settings control how the bot interacts with WeChat users and groups.

### Message Processing Flow

```mermaid
graph TD
    subgraph "Message Handling"
        receive["Receive Message"] --> messageType{"Message Type"}
        
        messageType -->|"Group Message"| checkRoom{"Is Room in ROOM_WHITELIST?"}
        messageType -->|"Private Message"| checkContact{"Is Contact in ALIAS_WHITELIST?"}
        
        checkRoom -->|"No"| ignore["Ignore Message"]
        checkRoom -->|"Yes"| checkMention{"Contains @BOT_NAME?"}
        
        checkMention -->|"No"| ignore
        checkMention -->|"Yes"| stripName["Strip BOT_NAME from message"]
        
        stripName --> checkPrefix{"Check AUTO_REPLY_PREFIX"}
        
        checkContact -->|"No"| ignore
        checkContact -->|"Yes"| checkContactPrefix{"Check AUTO_REPLY_PREFIX"}
        
        checkPrefix -->|"No prefix set or matches"| process["Process with selected AI service"]
        checkPrefix -->|"Doesn't match"| ignore
        
        checkContactPrefix -->|"No prefix set or matches"| process
        checkContactPrefix -->|"Doesn't match"| ignore
    end
```

Sources: [.env.example:95-108](), [README.md:209-232]()

### Bot Identity Configuration

```
BOT_NAME='@YourBotName'
```

This setting determines how the bot identifies itself in group chats. When someone mentions this name with an @ symbol, the bot will respond. Set this to match your WeChat bot account's display name exactly.

**Important:** Keep the `@` symbol and replace only `YourBotName` with your WeChat name.

Sources: [.env.example:98](), [README.md:214-215]()

### Whitelist Configuration

```
ALIAS_WHITELIST='Contact1,Contact2,Contact3'
ROOM_WHITELIST='GroupChat1,GroupChat2'
```

These comma-separated lists control which contacts and group chats the bot will respond to:

- `ALIAS_WHITELIST`: List of contact display names or aliases that the bot will respond to in private chats
- `ROOM_WHITELIST`: List of group chat names where the bot will respond when mentioned

Without proper whitelist configuration, the bot won't respond to any messages.

Sources: [.env.example:99-102](), [README.md:216-217]()

### Message Filtering Configuration

```
AUTO_REPLY_PREFIX='Ask:'
```

If set, the bot will only respond to messages that start with this prefix (after removing the bot name and trimming whitespace in group chats). Leave empty (`''`) to respond to all messages that pass the whitelist checks.

Group chat example: `@YourBotName Ask: What's the weather today?` → Bot processes: `Ask: What's the weather today?`

Private chat example: `Ask: What's the weather today?` → Bot processes if contact is whitelisted

Sources: [.env.example:103-104](), [README.md:228-231]()

### Default AI Service Selection

```
SERVICE_TYPE='ChatGPT'
```

Determines which AI service to use by default. Options include:

| Value | AI Service |
|-------|------------|
| `ChatGPT` | OpenAI's ChatGPT |
| `Xunfei` | 科大讯飞 |
| `Kimi` | Moonshot AI's Kimi |
| `deepseek-free` | DeepSeek Free API |
| `302AI` | 302.AI's API |
| `dify` | Dify AI |
| `tongyi` | 通义千问 |
| `claude` | Claude |
| `ollama` | Ollama local LLM |
| `doubao` | 豆包 |

If not specified, the service will be selected through keyboard interaction when starting the bot.

Sources: [.env.example:107-108](), [README.md:193-199]()

## Complete Configuration Example

Here's a complete example configuration file using OpenAI:

```
# OpenAI Configuration
OPENAI_API_KEY='sk-abcdefghijklmnopqrstuvwxyz123456789'
OPENAI_MODEL='gpt-4'
OPENAI_SYSTEM_MESSAGE='You are a helpful assistant for WeChat users.'

# Bot Behavior
BOT_NAME='@MyWeChatBot'
ALIAS_WHITELIST='Alice,Bob,Charlie'
ROOM_WHITELIST='Family Group,Work Team,Friends'
AUTO_REPLY_PREFIX=''
SERVICE_TYPE='ChatGPT'
```

Sources: [.env.example:1-109]()

## Testing Your Configuration

You can test your OpenAI configuration with:

```sh
npm run test
```

This will attempt to connect to the OpenAI API and verify that your credentials are working correctly. This is particularly useful when debugging connection issues.

If you're using other AI services, you can start the bot directly to test the configuration:

```sh
npm run start -- --serve ServiceName
```

Where `ServiceName` is one of the supported service types (e.g., `ChatGPT`, `Xunfei`, etc.)

Sources: [README.md:202-207](), [README.md:193-199]()

## Troubleshooting Common Configuration Issues

| Issue | Possible Solutions |
|-------|-------------------|
| API connection failures | • Verify API key is correct<br>• Check if you need to set up a proxy (for services like OpenAI)<br>• Ensure your network allows connections to the API |
| Bot not responding to messages | • Verify contact/room is in the whitelist<br>• Check that BOT_NAME matches exactly (including @)<br>• Ensure message format matches any AUTO_REPLY_PREFIX |
| Error loading environment variables | • Confirm .env file exists<br>• Check .env file for syntax errors<br>• Restart bot after changing configuration |
| Service-specific rate limiting | • Kimi has strict request limits<br>• Some services may have daily/monthly quotas<br>• Consider switching to a different service |

For OpenAI-specific issues, ensure your terminal is using a proxy if you're in a region that restricts access:

```sh
export https_proxy=http://127.0.0.1:your_proxy_port
export http_proxy=http://127.0.0.1:your_proxy_port
export all_proxy=socks5://127.0.0.1:your_proxy_port
```

Sources: [README.md:252-286]()

## References

- For installation instructions, see [Installation and Setup](#2)
- For Docker deployment, see [Docker Deployment](#2.1)
- For message handling details, see [Message Handling](#5)
- For AI service details, see [AI Service Integration](#6)

---

# Page: Core Architecture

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

# Page: Message Handling

# Message Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sponsors/server.jpg](sponsors/server.jpg)
- [src/wechaty/sendMessage.js](src/wechaty/sendMessage.js)
- [src/xunfei/__test__.js](src/xunfei/__test__.js)
- [src/xunfei/index.js](src/xunfei/index.js)
- [src/xunfei/xunfei.js](src/xunfei/xunfei.js)

</details>



This document explains how the WeChat bot processes, filters, and responds to messages received from WeChat. It details the message flow from receipt to response, including filtering mechanisms, service routing, and response generation.

For information about AI service integration and specific AI providers, see [AI Service Integration](#6).

## Message Handling Overview

The message handling system is responsible for receiving messages from WeChat, filtering them based on configured rules, routing them to appropriate AI services, and sending responses back to the user. The system works with both private chats and group chats, with different handling logic for each.

```mermaid
flowchart TD
    subgraph Input
        wechatMsg["Incoming WeChat Message"]
    end
    
    subgraph "Message Filtering"
        isText["Is Text Message?"]
        isSelf["Is From Bot Itself?"]
        isRoom["Is Group Chat?"]
        roomWhitelist["Room in Whitelist?"]
        contactWhitelist["Contact in Whitelist?"]
        prefixMatch["Message Matches Prefix?"]
        mentioned["Bot Mentioned?"]
    end
    
    subgraph "Processing"
        extractQuestion["Extract Question"]
        aiServiceRouter["AI Service Router"]
        generateResponse["Generate Response"]
    end
    
    subgraph Output
        sendResponse["Send Response"]
    end
    
    wechatMsg --> isText
    isText -->|"Yes"| isSelf
    isText -->|"No"| ignore["Ignore Message"]
    
    isSelf -->|"Yes"| ignore
    isSelf -->|"No"| isRoom
    
    isRoom -->|"Yes"| roomWhitelist
    isRoom -->|"No"| contactWhitelist
    
    roomWhitelist -->|"No"| ignore
    roomWhitelist -->|"Yes"| mentioned
    
    mentioned -->|"No"| ignore
    mentioned -->|"Yes"| prefixMatch
    
    contactWhitelist -->|"No"| ignore
    contactWhitelist -->|"Yes"| prefixMatch
    
    prefixMatch -->|"No"| ignore
    prefixMatch -->|"Yes"| extractQuestion
    
    extractQuestion --> aiServiceRouter
    aiServiceRouter --> generateResponse
    generateResponse --> sendResponse
```

Sources: [src/wechaty/sendMessage.js:20-64]()

## Message Flow Sequence

The following sequence diagram shows the detailed flow of a message through the system, from when it's received until a response is sent back.

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Bot as "WeChat Bot"
    participant Handler as "Message Handler"
    participant Filter as "Message Filter"
    participant AIRouter as "AI Service Router"
    participant AIService as "AI Service"
    
    User->>Bot: Send Message
    Bot->>Handler: defaultMessage(msg, bot, serviceType)
    Handler->>Filter: Check message type
    Filter-->>Handler: Is text message?
    
    alt Not a text message
        Handler-->>Bot: Ignore message
    else Is a text message
        Filter->>Filter: Check if from bot itself
        Filter-->>Handler: Not from bot itself
        
        alt Group chat
            Filter->>Filter: Check room whitelist
            Filter->>Filter: Check if bot mentioned
            Filter->>Filter: Check prefix match
            Filter-->>Handler: Passes all filters
            Handler->>Handler: Extract question from mention
            Handler->>AIRouter: getServe(serviceType)
            AIRouter->>AIService: Send question
            AIService-->>AIRouter: Return response
            AIRouter-->>Handler: Return response
            Handler->>Bot: room.say(response)
            Bot->>User: Send response to group
        else Private chat
            Filter->>Filter: Check contact whitelist
            Filter->>Filter: Check prefix match
            Filter-->>Handler: Passes all filters
            Handler->>Handler: Extract question
            Handler->>AIRouter: getServe(serviceType)
            AIRouter->>AIService: Send question
            AIService-->>AIRouter: Return response
            AIRouter-->>Handler: Return response
            Handler->>Bot: contact.say(response)
            Bot->>User: Send response to user
        end
    end
```

Sources: [src/wechaty/sendMessage.js:20-64]()

## Core Components

The message handling system consists of several key components:

1. **Message Handler (`defaultMessage` function)**: The entry point for message processing
2. **Message Filters**: Logic for determining which messages to respond to
3. **AI Service Router (`getServe` function)**: Routes requests to the appropriate AI service
4. **Response Generator**: Generates and formats responses from AI services

### Message Handler

The `defaultMessage` function serves as the main message handler. It takes a message object, the bot instance, and an optional service type parameter:

```mermaid
classDiagram
    class defaultMessage {
        +async function(msg, bot, ServiceType)
        -Extract message metadata
        -Check message filters
        -Route to AI service
        -Format and send response
    }
    
    class Message {
        +talker()
        +to()
        +text()
        +room()
        +type()
        +mentionText()
    }
    
    class AIServiceRouter {
        +getServe(ServiceType)
    }
    
    defaultMessage --> Message: processes
    defaultMessage --> AIServiceRouter: routes to
```

Sources: [src/wechaty/sendMessage.js:20-64]()

## Message Filtering

The system employs several filtering mechanisms to determine which messages to respond to:

### Filter Types

| Filter Type | Description | Implementation |
|-------------|-------------|----------------|
| Message Type | Only processes text messages | `isText = msg.type() === bot.Message.Type.Text` |
| Self Message | Ignores messages sent by the bot itself | `isBotSelf = botName === @${remarkName} || botName === @${name}` |
| Room Whitelist | Only responds in whitelisted group chats | `isRoom = roomWhiteList.includes(roomName) && content.includes(${botName})` |
| Contact Whitelist | Only responds to whitelisted contacts | `isAlias = aliasWhiteList.includes(remarkName) || aliasWhiteList.includes(name)` |
| Prefix Match | Optional prefix for triggering responses | `content.trimStart().startsWith(${autoReplyPrefix})` |

Sources: [src/wechaty/sendMessage.js:37-40](), [src/wechaty/sendMessage.js:47-55]()

### Configuration

Message filtering is configured through environment variables in the `.env` file:

```
BOT_NAME=@YourBotName
ALIAS_WHITELIST=Contact1,Contact2
ROOM_WHITELIST=Room1,Room2
AUTO_REPLY_PREFIX=''
```

This configuration determines:
- The bot's name used for mentions in group chats
- Which contacts can trigger responses in private chats
- Which rooms (group chats) the bot will respond in
- An optional prefix that messages must start with to trigger a response

Sources: [src/wechaty/sendMessage.js:6-16]()

## Message Processing Logic

Once a message passes all filters, it's processed differently depending on whether it's from a group chat or a private message:

### Group Chat Processing

```mermaid
flowchart LR
    receive["Receive Group Message"] --> whitelist{"Room in\nWhitelist?"}
    whitelist -->|"No"| ignore["Ignore Message"]
    whitelist -->|"Yes"| mentioned{"Bot\nMentioned?"}
    mentioned -->|"No"| ignore
    mentioned -->|"Yes"| prefix{"Matches\nPrefix?"}
    prefix -->|"No"| ignore
    prefix -->|"Yes"| extract["Extract Question\nfrom Mention"]
    extract --> aiService["Get AI Service\nResponse"]
    aiService --> formatReply["Format Reply"]
    formatReply --> sendToRoom["Send to Room"]
```

For group chats, the system:
1. Checks if the room is in the whitelist
2. Verifies the bot was mentioned
3. Checks for the optional prefix
4. Extracts the question by removing the mention and prefix
5. Gets a response from the AI service
6. Sends the response to the group

Sources: [src/wechaty/sendMessage.js:47-52]()

### Private Chat Processing

```mermaid
flowchart LR
    receive["Receive Private Message"] --> whitelist{"Contact in\nWhitelist?"}
    whitelist -->|"No"| ignore["Ignore Message"]
    whitelist -->|"Yes"| prefix{"Matches\nPrefix?"}
    prefix -->|"No"| ignore
    prefix -->|"Yes"| extract["Extract Question\nby Removing Prefix"]
    extract --> aiService["Get AI Service\nResponse"]
    aiService --> formatReply["Format Reply"]
    formatReply --> sendToContact["Send to Contact"]
```

For private chats, the system:
1. Checks if the contact is in the whitelist
2. Checks for the optional prefix
3. Extracts the question by removing the prefix
4. Gets a response from the AI service
5. Sends the response directly to the contact

Sources: [src/wechaty/sendMessage.js:55-60]()

## AI Service Integration

The message handler delegates the actual response generation to various AI services through the `getServe` function:

```mermaid
flowchart LR
    defaultMessage["defaultMessage()"] --> getServe["getServe(ServiceType)"]
    getServe --> getReply["AI Service Response"]
    getReply --> contact["contact.say(response)"]
    getReply --> room["room.say(response)"]
    
    subgraph "AI Services"
    direction TB
        getServe --- ChatGPT["ChatGPT"]
        getServe --- Xunfei["Xunfei"]
        getServe --- Kimi["Kimi"]
        getServe --- DeepSeek["DeepSeek"]
        getServe --- Claude["Claude"]
        getServe --- Tongyi["Tongyi"]
        getServe --- Ollama["Ollama"]
        getServe --- Dify["Dify"]
        getServe --- Other["Other Services"]
    end
```

The `getServe` function selects the appropriate AI service based on the provided `ServiceType` parameter. For example, when using the Xunfei service:

1. The message handler calls `getServe('Xunfei')` to get the Xunfei AI service
2. The `getReply` function from Xunfei is used to generate a response
3. The response is returned to the message handler
4. The message handler sends the response to the appropriate destination (contact or room)

Sources: [src/wechaty/sendMessage.js:28](), [src/xunfei/index.js:3-9]()

## Special Case Handling

### Long Message Handling

For long messages, the system includes a utility function to split them into smaller chunks:

```mermaid
flowchart TD
    trySay["trySay(talker, msg)"] --> checkLength{"Message > 500\ncharacters?"}
    checkLength -->|"Yes"| splitMessage["Split into\nChunks"]
    checkLength -->|"No"| sendMessage["Send as\nSingle Message"]
    splitMessage --> sendParts["Send Each\nChunk Separately"]
```

This function splits messages longer than 500 characters into multiple messages to ensure they can be sent properly through WeChat.

Sources: [src/wechaty/sendMessage.js:98-118]()

### Debug Messages

The system includes special handling for debug messages, such as "你是谁" (who are you):

```
isBotSelfDebug = content.trimStart().startsWith('你是谁')
```

These messages bypass certain filters to allow for testing and debugging the bot.

Sources: [src/wechaty/sendMessage.js:41-43]()

## Example Workflow

Here's an example of the entire workflow for a group chat message:

1. User sends a message "@MyBot tell me about the weather" in a group chat
2. Message is received by the `defaultMessage` function
3. System checks if:
   - The message is a text message
   - The message is not from the bot itself
   - The group is in the room whitelist
   - The message mentions the bot
   - The message starts with the auto-reply prefix (if configured)
4. The question "tell me about the weather" is extracted from the message
5. The question is sent to the configured AI service via `getServe`
6. The AI service generates a response
7. The response is sent back to the group chat

This process ensures that the bot only responds to relevant messages and provides appropriate responses based on the configured AI service.

Sources: [src/wechaty/sendMessage.js:20-64]()

---

# Page: AI Service Integration

# AI Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/wechaty/serve.js](src/wechaty/serve.js)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the AI service integration architecture in the wechat-bot system. It describes how the bot connects to and interacts with multiple external AI providers through a unified interface, the configuration requirements for each service, and the common integration patterns implemented across the codebase.

For detailed information about specific AI service implementations, refer to these related pages:
- [OpenAI/ChatGPT Integration](#6.1)
- [Xunfei Integration](#6.2)
- [Kimi Integration](#6.3)
- [DeepSeek Integration](#6.4)
- [302.ai Integration](#6.5)
- [Dify Integration](#6.6)
- [Other AI Services](#6.7)

## Service Router Architecture

The core of the AI service integration is the `getServe` function within `src/wechaty/serve.js`. This function acts as a central router that selects the appropriate AI service implementation based on the provided `serviceType` parameter.

### AI Service Router Diagram

```mermaid
graph TD
    subgraph "Message Handler"
        msg["Incoming WeChat Message"]
        handler["Message Processing Logic"]
        response["Response to User"]
    end
    
    subgraph "src/wechaty/serve.js"
        getServe["getServe(serviceType)"]
    end
    
    subgraph "AI Service Implementations"
        getGptReply["getGptReply()"]
        getDoubaoReply["getDoubaoReply()"]
        getDeepseekReply["getDeepseekReply()"]
        getKimiReply["getKimiReply()"]
        getXunfeiReply["getXunfeiReply()"]
        getDeepSeekFreeReply["getDeepSeekFreeReply()"]
        get302AiReply["get302AiReply()"]
        getDifyReply["getDifyReply()"]
        getOllamaReply["getOllamaReply()"]
        getTongyiReply["getTongyiReply()"]
        getClaudeReply["getClaudeReply()"]
    end
    
    msg --> handler
    handler --> getServe
    getServe -->|"serviceType='ChatGPT'"| getGptReply
    getServe -->|"serviceType='doubao'"| getDoubaoReply
    getServe -->|"serviceType='deepseek'"| getDeepseekReply
    getServe -->|"serviceType='Kimi'"| getKimiReply
    getServe -->|"serviceType='Xunfei'"| getXunfeiReply
    getServe -->|"serviceType='deepseek-free'"| getDeepSeekFreeReply
    getServe -->|"serviceType='302AI'"| get302AiReply
    getServe -->|"serviceType='dify'"| getDifyReply
    getServe -->|"serviceType='ollama'"| getOllamaReply
    getServe -->|"serviceType='tongyi'"| getTongyiReply
    getServe -->|"serviceType='claude'"| getClaudeReply
    
    getGptReply --> response
    getDoubaoReply --> response
    getDeepseekReply --> response
    getKimiReply --> response
    getXunfeiReply --> response
    getDeepSeekFreeReply --> response
    get302AiReply --> response
    getDifyReply --> response
    getOllamaReply --> response
    getTongyiReply --> response
    getClaudeReply --> response
```

Sources: [src/wechaty/serve.js:1-45]()

The `getServe` function implements a simple switch statement to route requests to the appropriate service:

```javascript
export function getServe(serviceType) {
  switch (serviceType) {
    case 'ChatGPT':
      return getGptReply
    case 'doubao':
      return getDoubaoReply
    case 'deepseek':
      return getDeepseekReply
    case 'Kimi':
      return getKimiReply
    case 'Xunfei':
      return getXunfeiReply
    case 'deepseek-free':
      return getDeepSeekFreeReply
    case '302AI':
      return get302AiReply
    case 'dify':
      return getDifyReply
    case 'ollama':
      return getOllamaReply
    case 'tongyi':
      return getTongyiReply
    case 'claude':
      return getClaudeReply
    default:
      return getGptReply
  }
}
```

Sources: [src/wechaty/serve.js:18-45]()

## Supported AI Services

The wechat-bot currently integrates with the following AI services:

| Service Type | Function | Description | Config Prefix |
|--------------|----------|-------------|--------------|
| `ChatGPT` | `getGptReply` | OpenAI's GPT models | `OPENAI_` |
| `doubao` | `getDoubaoReply` | ByteDance's AI model | `DOUBAO_` |
| `deepseek` | `getDeepseekReply` | DeepSeek AI models | `DEEPSEEK_` |
| `Kimi` | `getKimiReply` | Moonshot AI's models | `KIMI_` |
| `Xunfei` | `getXunfeiReply` | iFlytek's AI models | `XUNFEI_` |
| `deepseek-free` | `getDeepSeekFreeReply` | Free tier of DeepSeek AI | `DEEPSEEK_FREE_` |
| `302AI` | `get302AiReply` | 302 AI service | `_302AI_` |
| `dify` | `getDifyReply` | Dify.AI platform | `DIFY_` |
| `ollama` | `getOllamaReply` | Local Ollama models | `OLLAMA_` |
| `tongyi` | `getTongyiReply` | Alibaba's Tongyi Qianwen | `TONGYI_` |
| `claude` | `getClaudeReply` | Anthropic's Claude | `CLAUDE_` |

Sources: [src/wechaty/serve.js:1-11]()

Each service implementation is located in its own directory within the source code and exports a function that follows a consistent interface pattern.

## Configuration System

### Environment Variables

AI service integrations rely on environment variables defined in the `.env` file. The `.env.example` file provides a template with all required variables for each supported service.

### Configuration Structure Diagram

```mermaid
graph TD
    subgraph "Environment Configuration"
        envFile[".env File"]
        envExample[".env.example Template"]
    end
    
    subgraph "Configuration Categories"
        apiKeys["API Keys & Credentials"]
        apiUrls["API Endpoints & URLs"]
        modelParams["Model Parameters"]
        systemPrompts["System Prompts"]
        serviceType["SERVICE_TYPE Variable"]
    end
    
    subgraph "Service Implementations"
        getGptReply["getGptReply()"]
        getDoubaoReply["getDoubaoReply()"]
        getDeepseekReply["getDeepseekReply()"]
        getKimiReply["getKimiReply()"]
        getXunfeiReply["getXunfeiReply()"]
        otherServices["Other Service Functions"]
    end
    
    envExample --> envFile
    
    envFile --> apiKeys
    envFile --> apiUrls
    envFile --> modelParams
    envFile --> systemPrompts
    envFile --> serviceType
    
    apiKeys --> getGptReply
    apiKeys --> getDoubaoReply
    apiKeys --> getDeepseekReply
    apiKeys --> getKimiReply
    apiKeys --> getXunfeiReply
    apiKeys --> otherServices
    
    apiUrls --> getGptReply
    apiUrls --> getDoubaoReply
    apiUrls --> getDeepseekReply
    apiUrls --> getXunfeiReply
    apiUrls --> otherServices
    
    modelParams --> getGptReply
    modelParams --> getDoubaoReply
    modelParams --> getDeepseekReply
    modelParams --> getXunfeiReply
    modelParams --> otherServices
    
    systemPrompts --> getGptReply
    systemPrompts --> getDoubaoReply
    systemPrompts --> getDeepseekReply
    systemPrompts --> getXunfeiReply
    systemPrompts --> otherServices
    
    serviceType --> getServe["getServe() Function"]
```

Sources: [.env.example:1-108]()

### Common Configuration Pattern

Each AI service typically requires these configuration elements:

1. **API Keys/Credentials**: Authentication tokens for the service
2. **API Endpoint URLs**: Service endpoints (sometimes with proxy support)
3. **Model Selection**: Specific model identifier to use
4. **System Messages**: Prompts that define the AI's behavior and character

For example, the OpenAI configuration includes:

```
OPENAI_API_KEY='your-api-key'
OPENAI_PROXY_URL='https://openai.xxxx.com/v1/'
OPENAI_MODEL='gpt-4o'
OPENAI_SYSTEM_MESSAGE='You are a personal assistant.'
```

Sources: [.env.example:3-7]()

### Service Selection

The `SERVICE_TYPE` environment variable determines which AI service is used by default:

```
SERVICE_TYPE='ChatGPT'  # Or 'Kimi', 'Xunfei', etc.
```

If not specified, the system defaults to OpenAI's GPT implementation as defined in the `getServe` function's default case.

Sources: [.env.example:107-108](), [src/wechaty/serve.js:42-44]()

## Request/Response Flow

The integration between the message handler and AI services follows this sequence:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Handler as "Message Handler"
    participant Router as "getServe() Function"
    participant AIService as "AI Service Implementation"
    participant ExternalAPI as "External AI API"
    
    User->>Handler: Sends message text
    Handler->>Router: Calls getServe(serviceType)
    Router->>Handler: Returns appropriate service function
    Handler->>AIService: Calls function with message text
    AIService->>AIService: Formats request
    AIService->>ExternalAPI: Sends API request
    ExternalAPI->>AIService: Returns AI response
    AIService->>AIService: Processes/formats response
    AIService->>Handler: Returns response text
    Handler->>User: Delivers response
```

Sources: [src/wechaty/serve.js:18-45]()

This architecture provides several advantages:

1. **Uniform Interface**: All AI services expose a consistent function signature
2. **Service Isolation**: Each implementation is self-contained
3. **Dynamic Selection**: Services can be changed via configuration
4. **Extensibility**: New services can be added without modifying core message handling code

## Common Implementation Pattern

While each AI service has specific implementation details, they generally follow a consistent pattern:

1. Import necessary dependencies
2. Load configuration from environment variables
3. Define a main function (e.g., `getXxxReply`) that processes messages and returns responses
4. Handle API interactions and error cases

A typical implementation follows this structure:

```javascript
// Import dependencies
import { fetchWithTimeout } from '../utils/index.js'

// Load configuration from environment variables
const API_KEY = process.env.XXX_API_KEY
const API_URL = process.env.XXX_API_URL
const MODEL = process.env.XXX_MODEL

// Main service function that follows the common interface
export async function getXxxReply(message, conversationId) {
  try {
    // Format request according to service API requirements
    const requestBody = {
      model: MODEL,
      messages: [{ role: 'user', content: message }],
      // Other API-specific parameters
    }
    
    // Make API request
    const response = await fetchWithTimeout(API_URL, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${API_KEY}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(requestBody)
    })
    
    // Process response
    const data = await response.json()
    return data.choices[0].message.content
    
  } catch (error) {
    console.error('Error calling service:', error)
    return 'Sorry, I encountered an error processing your request.'
  }
}
```

This pattern ensures consistency across different service implementations while allowing for service-specific customizations.

## Adding New AI Services

To add a new AI service to the system:

1. Create a dedicated directory and implementation file for the service
2. Implement the service API client with the standard interface
3. Add appropriate environment variables to the `.env.example` file
4. Update the `getServe` function in `src/wechaty/serve.js` to include the new service

Example implementation steps:

1. Create a new file: `src/new-service/index.js`
2. Update `serve.js` with:

```javascript
import { getNewServiceReply } from '../new-service/index.js'

export function getServe(serviceType) {
  switch (serviceType) {
    // Existing cases...
    case 'NewService':
      return getNewServiceReply
    default:
      return getGptReply
  }
}
```

3. Add configuration variables to `.env.example`:

```
# New Service configuration
NEW_SERVICE_API_KEY=''
NEW_SERVICE_URL=''
NEW_SERVICE_MODEL=''
NEW_SERVICE_SYSTEM_MESSAGE='You are a helpful assistant.'
```

## Troubleshooting Integration Issues

Common issues when working with AI service integrations include:

- **API Key Authentication**: Verify API keys are correctly set and valid
- **Rate Limiting**: Implement appropriate retry logic and respect service limits
- **Network Errors**: Check connectivity to API endpoints, especially when using proxies
- **Model Availability**: Ensure the specified model is available on the service
- **Configuration Errors**: Check that all required environment variables are properly set
- **Response Format Changes**: Stay updated with API changes from service providers

When troubleshooting, reviewing the service implementation code and the service provider's documentation can help identify and resolve specific issues.

## Conclusion

The AI Service Integration layer in the wechat-bot system provides a flexible and extensible architecture for connecting to various AI services. The router-based design allows for easy switching between different providers while maintaining a consistent interface for the rest of the application.

The modular approach ensures that adding support for new AI services is straightforward and doesn't require changes to the core message handling logic. This design makes the wechat-bot highly adaptable to emerging AI technologies and services.

Sources: [src/wechaty/serve.js:1-45](), [.env.example:1-108]()

---

# Page: OpenAI/ChatGPT Integration

# OpenAI/ChatGPT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatgpt/index.js](src/chatgpt/index.js)
- [src/openai/__test__.js](src/openai/__test__.js)
- [src/openai/index.js](src/openai/index.js)

</details>



## Purpose and Scope

This document details the integration between the wechat-bot system and OpenAI's language models, primarily focused on GPT-4 and GPT-3.5. The integration allows the WeChat bot to process user messages and generate responses using OpenAI's advanced language models. This page covers both the official OpenAI API integration and the alternative ChatGPT web-based implementation.

For information about other AI service integrations, see [AI Service Integration](#6) and its child pages for specific services like [Xunfei Integration](#6.2) or [Kimi Integration](#6.3).

## Integration Architecture

The wechat-bot system implements two different approaches for integrating with OpenAI's technology:

1. **Official OpenAI API** - Direct integration with OpenAI's REST API endpoints
2. **ChatGPT Web API** - Integration with ChatGPT using browser-session based authentication

### OpenAI/ChatGPT Integration Flow

```mermaid
graph TD
    subgraph "WeChat Bot System"
        MessageHandler["Message Handler"]
        AIRouter["AI Service Router (serve.js)"]
        
        subgraph "OpenAI Integration"
            OpenAIModule["OpenAI Module (src/openai/index.js)"]
            ChatGPTModule["ChatGPT Module (src/chatgpt/index.js)"]
        end
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI Official API"]
        ChatGPTWebAPI["ChatGPT Web API"]
    end
    
    MessageHandler-->AIRouter
    AIRouter-->|"serviceType='ChatGPT'"| OpenAIModule
    AIRouter-->|"alternative implementation"| ChatGPTModule
    
    OpenAIModule-->|"API request"| OpenAIAPI
    ChatGPTModule-->|"Web API request"| ChatGPTWebAPI
    
    OpenAIAPI-->|"API response"| OpenAIModule
    ChatGPTWebAPI-->|"Web API response"| ChatGPTModule
    
    OpenAIModule-->|"formatted reply"| MessageHandler
    ChatGPTModule-->|"formatted reply"| MessageHandler
```

Sources: [src/openai/index.js](), [src/chatgpt/index.js]()

## Configuration

The OpenAI/ChatGPT integration requires specific environment variables to be configured in the `.env` file. The system checks for the existence of this file before initializing the modules.

### OpenAI API Configuration

| Environment Variable | Description | Default |
|---------------------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `OPENAI_PROXY_URL` | Custom API endpoint URL for proxying requests | Optional |
| `OPENAI_MODEL` | The model to use for completions | `gpt-4o` |
| `OPENAI_SYSTEM_MESSAGE` | System message to establish context | Required |

### ChatGPT Web API Configuration

| Environment Variable | Description |
|---------------------|-------------|
| `CHATGPT_CLEARANCE` | Clearance token from ChatGPT cookie |
| `CHATGPT_SESSION_TOKEN` | Session token from ChatGPT cookie |
| `CHATGPT_USER_AGENT` | User-Agent string matching your browser |
| `CHATGPT_ACCESS_TOKEN` | Access token from ChatGPT web API |

Sources: [src/openai/index.js:17-25](), [src/chatgpt/index.js:6-14]()

## Implementation Details

### OpenAI API Implementation

The official OpenAI API integration is implemented in [src/openai/index.js]() and provides a straightforward interface to OpenAI's chat completion API.

```mermaid
sequenceDiagram
    participant Bot as "WeChat Bot"
    participant OpenAIModule as "getGptReply Function"
    participant OpenAIAPI as "OpenAI API"
    
    Bot->>OpenAIModule: Send user prompt
    OpenAIModule->>OpenAIModule: Configure API client
    OpenAIModule->>OpenAIAPI: Create chat completion
    Note over OpenAIModule,OpenAIAPI: Sends system message and user prompt
    OpenAIAPI->>OpenAIModule: Return completion response
    OpenAIModule->>OpenAIModule: Extract response content
    OpenAIModule->>Bot: Return formatted response
```

Key components:
- The module initializes with environment variables for API key and optional proxy URL
- `getGptReply` function takes a user prompt and sends it to the OpenAI API
- Uses the model specified in `OPENAI_MODEL` environment variable or defaults to 'gpt-4o'
- Includes a system message from the environment variable to establish context
- Returns the text content from the API response

Sources: [src/openai/index.js:26-37]()

### ChatGPT Web API Implementation

The alternative ChatGPT integration is implemented in [src/chatgpt/index.js]() and provides an interface to the ChatGPT web API using browser-session based authentication.

```mermaid
sequenceDiagram
    participant Bot as "WeChat Bot"
    participant ChatGPTModule as "getChatGPTReply Function"
    participant ChatGPTAPI as "ChatGPT Web API"
    
    Bot->>ChatGPTModule: Send user content
    ChatGPTModule->>ChatGPTModule: Ensure authentication
    ChatGPTModule->>ChatGPTAPI: Send message request
    Note over ChatGPTModule,ChatGPTAPI: Using browser session credentials
    ChatGPTAPI->>ChatGPTModule: Return response
    ChatGPTModule->>Bot: Return complete reply
```

Key components:
- Uses the `ChatGPTAPI` from the 'chatgpt' library for browser-based authentication
- Configuration includes browser session tokens and user agent
- `getChatGPTReply` function takes user content and sends it to the ChatGPT web API
- Includes a timeout of 2 minutes to handle potential delays
- Contains commented code for maintaining conversation context if needed

Sources: [src/chatgpt/index.js:17-35]()

## Technical Implementation Flow

```mermaid
graph TD
    subgraph "Message Processing"
        MessageHandler["Message Handler\n(calls AI service)"]
        ServeRouter["serve.js:getServe()\n(selects service by type)"]
    end
    
    subgraph "OpenAI Module Initialization"
        OpenAI_Config["Configuration\n- OPENAI_API_KEY\n- OPENAI_PROXY_URL\n- OPENAI_MODEL"]
        OpenAI_Client["OpenAIApi Client\n(src/openai/index.js)"]
    end
    
    subgraph "ChatGPT Module Initialization"
        ChatGPT_Config["Configuration\n- CHATGPT_CLEARANCE\n- CHATGPT_SESSION_TOKEN\n- CHATGPT_USER_AGENT\n- CHATGPT_ACCESS_TOKEN"]
        ChatGPT_Client["ChatGPTAPI Client\n(src/chatgpt/index.js)"]
    end
    
    subgraph "Request Processing"
        OpenAI_Request["openai.chat.completions.create()\n- system message\n- user prompt\n- model"]
        ChatGPT_Request["api.sendMessage()\n- content\n- timeout settings"]
    end
    
    MessageHandler-->ServeRouter
    ServeRouter-->|"serviceType='ChatGPT'"| OpenAI_Client
    ServeRouter-->|"alternative implementation"| ChatGPT_Client
    
    OpenAI_Config-->OpenAI_Client
    ChatGPT_Config-->ChatGPT_Client
    
    OpenAI_Client-->|"getGptReply()"| OpenAI_Request
    ChatGPT_Client-->|"getChatGPTReply()"| ChatGPT_Request
```

Sources: [src/openai/index.js](), [src/chatgpt/index.js]()

## Usage in wechat-bot

Within the wechat-bot system, the OpenAI integration is accessed through the AI service router. When a message is received and determined to require an AI response, the service router selects the appropriate AI service based on configuration.

### Request and Response Data Format

**OpenAI API Request:**
- System message: Defines the assistant's behavior and context
- User message: The user's prompt text
- Model: The specific OpenAI model to use (e.g., 'gpt-4o')

**ChatGPT Web API Request:**
- User content: The user's message text
- Timeout settings: 2 minutes timeout to prevent hanging

**Response Handling:**
Both implementations extract the text content from the response and return it to the message handler, which then formats and sends it back to the user through WeChat.

Sources: [src/openai/index.js:26-37](), [src/chatgpt/index.js:17-35]()

## Testing

The OpenAI integration can be tested using the provided test file in [src/openai/__test__.js](). This file contains a simple test function that sends a "hello" message to the OpenAI API and logs the response.

To run the test:
1. Ensure all environment variables are properly configured in `.env`
2. Run the test file directly with Node.js
3. The response from OpenAI will be logged to the console

The test function provides a simple way to verify that:
- The environment is correctly configured
- The OpenAI API key is valid
- The connection to OpenAI services is working

Sources: [src/openai/__test__.js]()

## Troubleshooting

Common issues when using the OpenAI/ChatGPT integration:

1. **Missing Environment Variables**: Ensure all required environment variables are set in the `.env` file.
2. **API Key Issues**: Check that your OpenAI API key is valid and has not expired or reached its quota limit.
3. **Proxy Configuration**: If you're using a proxy for OpenAI requests, verify the proxy URL is correct and accessible.
4. **Timeout Errors**: If experiencing timeout errors with the ChatGPT web API, consider using a global proxy or increasing the timeout value.
5. **Model Availability**: Ensure the specified model in `OPENAI_MODEL` is available in your OpenAI account.

For persistent issues, consider checking the OpenAI status page or switching to an alternative AI service integration.

---

# Page: Xunfei Integration

# Xunfei Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/xunfei/__test__.js](src/xunfei/__test__.js)
- [src/xunfei/index.js](src/xunfei/index.js)
- [src/xunfei/xunfei.js](src/xunfei/xunfei.js)

</details>



This document details the integration with Xunfei (科大讯飞) large language model services in the wechat-bot system. The Xunfei integration allows the bot to process user messages through Xunfei's Spark API, providing AI-generated responses via WebSocket communication.

For information about other AI service integrations, see [AI Service Integration](#6) and specific implementations such as [OpenAI/ChatGPT Integration](#6.1).

## 1. Overview

The Xunfei integration connects the wechat-bot system to Xunfei's Spark large language model service. It handles authentication, message transmission, and response processing through a WebSocket-based API. The integration supports various model versions including v1.1, v2.1, v3.1, v3.5, v4.0, and specialized models like pro-128k and max-32k.

Sources: [src/xunfei/xunfei.js:1-134](), [src/xunfei/index.js:1-10]()

## 2. Integration Architecture

### Xunfei Integration Component Diagram

```mermaid
graph TD
    subgraph "wechat-bot System"
        MessageHandler["Message Handler"]
        AIRouter["serve.js: AI Service Router"]
        XunfeiModule["Xunfei Module"]
    end
    
    subgraph "Xunfei Module Components"
        IndexJS["index.js: getXunfeiReply()"]
        XunfeiJS["xunfei.js: xunfeiSendMsg()"]
        Authentication["Authentication: generateSignature()"]
        WebSocketHandler["WebSocket Handler"]
    end
    
    subgraph "External Services"
        XunfeiAPI["Xunfei Spark API"]
    end
    
    MessageHandler -->|"Passes message"| AIRouter
    AIRouter -->|"Routes to"| XunfeiModule
    XunfeiModule -->|"Calls"| IndexJS
    IndexJS -->|"Calls"| XunfeiJS
    XunfeiJS -->|"Generates"| Authentication
    XunfeiJS -->|"Creates and manages"| WebSocketHandler
    WebSocketHandler <-->|"Communicates via WebSocket"| XunfeiAPI
```

Sources: [src/xunfei/xunfei.js:44-72](), [src/xunfei/xunfei.js:75-133](), [src/xunfei/index.js:3-9]()

### Message Flow Sequence

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Bot as "WeChat Bot"
    participant ServeFn as "getServe()"
    participant XunfeiReply as "getXunfeiReply()"
    participant XunfeiSend as "xunfeiSendMsg()"
    participant XunfeiAPI as "Xunfei Spark API"
    
    User->>Bot: Sends message
    Bot->>ServeFn: Routes message based on serviceType
    ServeFn->>XunfeiReply: Forwards prompt when serviceType="Xunfei"
    XunfeiReply->>XunfeiSend: Passes prompt
    XunfeiSend->>XunfeiSend: Generates authentication URL
    XunfeiSend->>XunfeiAPI: Establishes WebSocket connection
    XunfeiSend->>XunfeiAPI: Sends formatted message with system prompt
    XunfeiAPI-->>XunfeiSend: Streams response chunks
    XunfeiSend-->>XunfeiSend: Aggregates response chunks
    XunfeiSend-->>XunfeiReply: Returns complete response
    XunfeiReply-->>Bot: Returns formatted reply
    Bot-->>User: Sends AI response to user
```

Sources: [src/xunfei/xunfei.js:75-133](), [src/xunfei/index.js:3-9]()

## 3. Configuration

The Xunfei integration requires several environment variables to be set in the `.env` file:

| Environment Variable | Description | Required | Default |
|---------------------|-------------|----------|---------|
| `XUNFEI_APP_ID` | Xunfei application ID | Yes | - |
| `XUNFEI_API_KEY` | API key for authentication | Yes | - |
| `XUNFEI_API_SECRET` | API secret for authentication | Yes | - |
| `XUNFEI_MODEL_VERSION` | Model version to use | No | "v4.0" |
| `XUNFEI_PROMPT` | System prompt for the model | No | "你是一个专业的智能助手" |

These credentials can be obtained from the Xunfei console at `https://console.xfyun.cn/services/cbm`.

Sources: [src/xunfei/xunfei.js:5-17]()

### Model Version Mapping

The integration maps model versions to domain parameters required by the API:

```mermaid
graph TD
    subgraph "modelVersionMap"
        v1.1["v1.1"] -->|"maps to"| general["general"]
        v2.1["v2.1"] -->|"maps to"| generalv2["generalv2"]
        v3.1["v3.1"] -->|"maps to"| generalv3["generalv3"]
        v3.5["v3.5"] -->|"maps to"| generalv35["generalv3.5"]
        pro128k["pro-128k"] -->|"maps to"| pro128kDomain["pro-128k"]
        max32k["max-32k"] -->|"maps to"| max32kDomain["max-32k"]
        v4.0["v4.0"] -->|"maps to"| ultra["4.0Ultra"]
    end
```

Sources: [src/xunfei/xunfei.js:19-28](), [src/xunfei/xunfei.js:30-39]()

## 4. Implementation Details

### Authentication Process

The Xunfei API requires a sophisticated authentication mechanism using HMAC-SHA256 signatures:

1. The `generateSignature` function creates a cryptographic signature for authentication
2. It uses the API key, API secret, and the target URL to generate a secure WebSocket address
3. The resulting URL contains authorization parameters needed for secure connection

```mermaid
graph TD
    subgraph "Authentication Flow"
        Input["Inputs: httpUrl, apiKey, apiSecret"]
        CreateOrigin["Create signatureOrigin with host, date, HTTP request line"]
        GenerateHMAC["Generate HMAC-SHA256 of signatureOrigin using apiSecret"]
        Base64Encode["Base64 encode the signature"]
        CreateAuth["Create authorization string with api_key, algorithm, headers, signature"]
        EncodeAuth["Base64 encode authorization string"]
        ConstructURL["Construct WebSocket URL with parameters"]
        Output["Return authenticated WebSocket URL"]
    end
    
    Input --> CreateOrigin
    CreateOrigin --> GenerateHMAC
    GenerateHMAC --> Base64Encode
    Base64Encode --> CreateAuth
    CreateAuth --> EncodeAuth
    EncodeAuth --> ConstructURL
    ConstructURL --> Output
```

Sources: [src/xunfei/xunfei.js:44-59](), [src/xunfei/xunfei.js:61-72]()

### WebSocket Communication

The integration uses a WebSocket connection to communicate with the Xunfei API:

1. The `xunfeiSendMsg` function establishes a WebSocket connection using the authenticated URL
2. It defines event listeners for WebSocket events (open, message, close, error)
3. When the connection opens, it sends a formatted message with the user's prompt
4. It collects response chunks as they arrive via the message event
5. The connection is closed after the complete response is received

Sources: [src/xunfei/xunfei.js:75-133]()

### Message Format

The integration formats messages to the Xunfei API with this structure:

```javascript
{
  header: {
    app_id: appID,
    uid: "fd3f47e4-d",
  },
  parameter: {
    chat: {
      domain: modelDomain,  // Depends on model version
      temperature: 0.8,     // Controls randomness
      max_tokens: 1024,     // Maximum response length
    },
  },
  payload: {
    message: {
      text: [
        { role: "system", content: prompt },        // System instruction
        { role: "user", content: inputVal },        // User message
      ],
    },
  },
}
```

Sources: [src/xunfei/xunfei.js:84-104]()

## 5. Usage

To use the Xunfei integration:

1. Set the required environment variables in your `.env` file
2. Set the service type to "Xunfei" in your bot configuration
3. The integration will be automatically selected when messages are routed to it

### Sample Usage Code

The wrapper function `getXunfeiReply` provides an easy interface to the Xunfei service:

```javascript
// Example usage
import { getXunfeiReply } from './xunfei/index.js';

async function handleUserMessage(message, username) {
  const reply = await getXunfeiReply(message, username);
  return reply;  // Returns formatted reply with @username if provided
}
```

Sources: [src/xunfei/index.js:3-9](), [src/xunfei/__test__.js:1-9]()

## 6. Troubleshooting

Common issues with the Xunfei integration:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Authentication errors | Incorrect API credentials | Verify XUNFEI_APP_ID, XUNFEI_API_KEY, and XUNFEI_API_SECRET in your .env file |
| "unknown" domain error | Unsupported model version | Use one of the supported model versions (v1.1, v2.1, v3.1, v3.5, v4.0, pro-128k, max-32k) |
| Empty or truncated responses | WebSocket disconnection | Check your network connection or increase timeout values |
| Socket connection errors | Network issues | Ensure your server can connect to Xunfei's API endpoints |

The integration includes error handling for WebSocket connections and will reject the promise with an empty string in case of errors, which allows the bot to fall back to other services if necessary.

Sources: [src/xunfei/xunfei.js:108-129]()

---

# Page: Kimi Integration

# Kimi Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi/__test__.js](src/kimi/__test__.js)
- [src/kimi/index.js](src/kimi/index.js)

</details>



This document provides technical details about the integration of Moonshot AI's Kimi large language model service within the wechat-bot system. This integration enables the bot to generate responses using Kimi's language models when selected as the AI service provider.

For information about other AI service integrations, see [AI Service Integration](#6) or specific providers like [OpenAI/ChatGPT Integration](#6.1) and [Xunfei Integration](#6.2).

## Overview

The Kimi integration module provides a standardized interface for the bot to send prompts to Moonshot AI's API service and process the returned responses. This integration supports streaming responses and offers configurable parameters for controlling the AI's behavior.

```mermaid
graph TD
    subgraph "WeChat Bot System"
        MessageHandler["Message Handler"]
        AIRouter["AI Service Router\n(serve.js)"]
        
        subgraph "AI Services"
            KimiService["Kimi Integration\n(src/kimi/index.js)"]
            OtherServices["Other AI Services..."]
        end
    end
    
    subgraph "External Services"
        MoonshotAPI["Moonshot AI API\n(api.moonshot.cn)"]
    end
    
    MessageHandler --> AIRouter
    AIRouter -->|"serviceType='Kimi'"| KimiService
    AIRouter -->|"other serviceTypes"| OtherServices
    KimiService -->|"HTTP Requests"| MoonshotAPI
    MoonshotAPI -->|"JSON Responses"| KimiService
```

Sources: [src/kimi/index.js:1-94]()

## Configuration

### Required Environment Variables

The Kimi integration requires an API key from Moonshot AI to authenticate requests:

| Environment Variable | Description | Required |
|----------------------|-------------|----------|
| `KIMI_API_KEY`       | Authentication key for Moonshot AI API | Yes |

### API Endpoints

The integration uses several endpoints from the Moonshot AI API:

```mermaid
graph LR
    subgraph "Kimi API Endpoints"
        Chat["Chat Completions\n/v1/chat/completions"]
        Models["Available Models\n/v1/models"]
        Files["File Operations\n/v1/files"]
        Token["Token Calculation\n/v1/tokenizers/estimate-token-count"]
    end
    
    KimiModule["Kimi Integration Module"] --> Chat
    KimiModule -.-> Models
    KimiModule -.-> Files
    KimiModule -.-> Token
```

Note: Dashed lines represent endpoints defined in the code but not actively used in the current implementation.

Sources: [src/kimi/index.js:5-14]()

### Model Configuration

The Kimi integration includes several configurable parameters that control the behavior of the language model:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `model` | Moonshot model ID | moonshot-v1-8k | Options: moonshot-v1-8k, moonshot-v1-32k, moonshot-v1-128k |
| `temperature` | Sampling temperature | 0.3 | Controls randomness (0.0-1.0) |
| `max_tokens` | Maximum tokens to generate | 5000 | Must be within context limit of model |
| `stream` | Enable streaming responses | true | For incremental delivery |

Sources: [src/kimi/index.js:16-39]()

## Implementation Details

### Request and Response Flow

The primary function of the Kimi integration is `getKimiReply()`, which handles sending prompts to the API and processing responses:

```mermaid
sequenceDiagram
    participant Bot as "WeChat Bot"
    participant KimiModule as "Kimi Module"
    participant MoonshotAPI as "Moonshot API"
    
    Bot->>KimiModule: getKimiReply(prompt)
    KimiModule->>KimiModule: Create message payload
    KimiModule->>MoonshotAPI: POST request to /v1/chat/completions
    
    alt stream=false
        MoonshotAPI->>KimiModule: Return complete response
        KimiModule->>Bot: Return message.content
    else stream=true
        MoonshotAPI->>KimiModule: Stream response chunks
        KimiModule->>KimiModule: Parse and concatenate chunks
        KimiModule->>Bot: Return assembled response
    end
```

Sources: [src/kimi/index.js:41-94]()

### Message Structure

Requests to the Kimi API follow this structure:

```javascript
{
  model: "moonshot-v1-128k",
  temperature: 0.3,
  max_tokens: 5000,
  stream: true,
  messages: [
    {
      role: "user",
      content: "your prompt here"
    }
  ]
}
```

Sources: [src/kimi/index.js:44-58]()

### Stream Processing

When streaming is enabled, the function processes the response stream by:
1. Splitting the response by line breaks
2. Filtering out empty lines
3. Parsing each line that starts with "data: "
4. Extracting and concatenating content from each chunk
5. Stopping when reaching the "[DONE]" marker

Sources: [src/kimi/index.js:74-86]()

## Error Handling

The integration includes error handling with informative logging for common error scenarios:

| Error Code | Common Cause | Resolution |
|------------|--------------|------------|
| 401 | Authentication failure | Check if API key is correct |
| 429 | Rate limiting or server overload | Reduce request frequency or wait before retrying |

The error handling logs both error codes and messages, with references to the Moonshot API documentation for more detailed information.

Sources: [src/kimi/index.js:87-93]()

## Usage Example

The Kimi integration is designed to be invoked through the AI service router. Direct usage example:

```javascript
import { getKimiReply } from './kimi/index.js';

// Example usage
async function handleUserMessage(userMessage) {
  try {
    const response = await getKimiReply(userMessage);
    return response;
  } catch (error) {
    console.error('Failed to get reply from Kimi:', error);
    return 'Sorry, I encountered an error while processing your request.';
  }
}
```

A basic test implementation is available in the codebase:

Sources: [src/kimi/__test__.js:1-8]()

## Limitations and Future Improvements

The current implementation only supports basic chat functionality. According to code comments, potential future improvements include:

1. File uploading capabilities for document-based interactions
2. Conversation history management for maintaining context
3. More advanced parameter configurations

The implementation comments explicitly welcome community contributions for these features.

Sources: [src/kimi/index.js:11-13]()

## Technical References

For more details about the Kimi API parameters and responses, the code references the official Moonshot AI documentation at https://platform.moonshot.cn/docs/api-reference

---

# Page: DeepSeek Integration

# DeepSeek Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [src/deepseek-free/__test__.js](src/deepseek-free/__test__.js)
- [src/deepseek/__test__.js](src/deepseek/__test__.js)
- [src/deepseek/index.js](src/deepseek/index.js)

</details>



## Purpose and Scope

This document describes how the wechat-bot system integrates with DeepSeek, a large language model service. It covers the configuration requirements, implementation details, and message flow for the DeepSeek integration.

For information on other AI service integrations, see:
- [OpenAI/ChatGPT Integration](#6.1)
- [Xunfei Integration](#6.2)
- [Kimi Integration](#6.3)
- [302.ai Integration](#6.5)
- [Dify Integration](#6.6)
- [Other AI Services](#6.7)

## Configuration Requirements

DeepSeek integration requires the following environment variables to be set in the `.env` file:

| Variable | Description | Required |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | API key for accessing DeepSeek | Yes |
| `DEEPSEEK_URL` | Base URL for the DeepSeek API | No |
| `DEEPSEEK_MODEL` | The DeepSeek model to use for completions | Yes |
| `DEEPSEEK_SYSTEM_MESSAGE` | System message to provide context to the model | Yes |

Sources: [src/deepseek/index.js:17-22]()

## Implementation Details

DeepSeek integration is implemented in `src/deepseek/index.js`. The integration uses the OpenAI client library to communicate with DeepSeek, indicating that DeepSeek provides an API compatible with OpenAI's API format.

Key aspects of the implementation:

1. The OpenAI client is configured with the DeepSeek API key and optional custom base URL
2. The model is specified via the `DEEPSEEK_MODEL` environment variable
3. The `getDeepseekReply` function handles sending requests to DeepSeek and processing responses

### DeepSeek Implementation Architecture

```mermaid
graph TD
    EnvVars["Environment Variables"] --> ConfigObject["OpenAI Config Object"]
    ConfigObject --> OpenAIClient["OpenAI Client"]
    Prompt["User Prompt"] --> GetDeepseekReply["getDeepseekReply()"]
    SystemMsg["DEEPSEEK_SYSTEM_MESSAGE"] --> GetDeepseekReply
    ModelName["DEEPSEEK_MODEL"] --> GetDeepseekReply
    GetDeepseekReply --> OpenAIClient
    OpenAIClient --> DeepSeekAPI["DeepSeek API"]
    DeepSeekAPI --> Response["AI Response"]
    Response --> FormattedReply["Formatted Reply"]
```

Sources: [src/deepseek/index.js:17-36]()

## Message Flow

When the wechat-bot is configured to use DeepSeek for generating responses, the following flow occurs:

### DeepSeek Message Processing Flow

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Wechaty as "Wechaty Framework"
    participant Handler as "Message Handler"
    participant Router as "AI Service Router"
    participant DeepSeek as "getDeepseekReply Function"
    participant API as "DeepSeek API"

    User->>Wechaty: Send message
    Wechaty->>Handler: Process message
    Handler->>Router: getServe('deepseek')
    Router->>DeepSeek: Select DeepSeek service
    DeepSeek->>DeepSeek: Prepare prompt with system message
    DeepSeek->>API: Send request via OpenAI client
    API->>DeepSeek: Return AI-generated response
    DeepSeek->>Handler: Return response text
    Handler->>Wechaty: Send response
    Wechaty->>User: Deliver AI response
```

Sources: [src/deepseek/index.js:25-36]()

## Core Implementation

The main functionality of the DeepSeek integration is implemented in the `getDeepseekReply` function:

```javascript
export async function getDeepseekReply(prompt) {
  const response = await openai.chat.completions.create({
    messages: [
      { role: 'system', content: env.DEEPSEEK_SYSTEM_MESSAGE },
      { role: 'user', content: prompt },
    ],
    model: chosen_model,
  })
  return `${response.choices[0].message.content}`
}
```

This function:
1. Takes a user prompt as input
2. Creates a chat completion request with the system message and user prompt
3. Specifies the model to use (from environment variables)
4. Returns the text content from the first response choice

Sources: [src/deepseek/index.js:25-36]()

## OpenAI Client Configuration

The DeepSeek integration leverages the OpenAI client library but configures it to use DeepSeek's API:

```javascript
let config = {
  apiKey: env.DEEPSEEK_API_KEY,
}
if (env.DEEPSEEK_URL) {
  config.baseURL = env.DEEPSEEK_URL
}
const openai = new OpenAI(config)
const chosen_model = env.DEEPSEEK_MODEL
```

This configuration allows the system to use the familiar OpenAI SDK interface while connecting to DeepSeek's API endpoints.

Sources: [src/deepseek/index.js:17-24]()

## DeepSeek in the AI Service Architecture

DeepSeek is one of several AI services that can be selected by the AI Service Router. When the router receives a request for the `'deepseek'` service type, it selects the DeepSeek integration to handle the request.

### AI Service Selection Architecture

```mermaid
graph TD
    AIRouter["AI Service Router (getServe)"] -->|"serviceType='deepseek'"| Deepseek["DeepSeek Integration"]
    Deepseek --> DeepseekAPI["DeepSeek API"]
    
    AIRouter -->|"serviceType='ChatGPT'"| ChatGPT["ChatGPT Integration"]
    AIRouter -->|"serviceType='Xunfei'"| Xunfei["Xunfei Integration"]
    AIRouter -->|"serviceType='Kimi'"| Kimi["Kimi Integration"]
    AIRouter -->|"Other service types"| OtherServices["Other AI Services"]
```

Sources: [src/deepseek/index.js]()

## Environment Setup Example

Here's an example of how to configure the DeepSeek integration in your `.env` file:

```
# DeepSeek Configuration
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_SYSTEM_MESSAGE=You are a helpful AI assistant.
# Optional: DEEPSEEK_URL=https://custom-deepseek-endpoint.com
```

Sources: [src/deepseek/index.js:17-24]()

---

# Page: 302.ai Integration

# 302.ai Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/302ai/__test__.js](src/302ai/__test__.js)
- [src/302ai/index.js](src/302ai/index.js)

</details>



This document details the integration between the WeChat bot system and 302.ai, an AI service provider that offers language models including GPT-4o-mini. For information about other AI service integrations, see [AI Service Integration](#6) and specific integrations like [OpenAI/ChatGPT Integration](#6.1).

## Overview

The 302.ai integration enables the WeChat bot to leverage 302.ai's API services for generating responses to user messages. This integration is implemented as one of several AI service options that can be selected through the AI service router.

```mermaid
graph TD
    A["Message Handler"] -->|"Prompt"| B["AI Service Router<br>(getServe)"]
    B -->|"serviceType='302AI'"| C["get302AiReply()"]
    C -->|"HTTP Request"| D["302.ai API<br>(api.302.ai/v1/chat/completions)"]
    D -->|"AI Response"| C
    C -->|"Processed Response"| A
```

Sources: [src/302ai/index.js:31-41]()

## Configuration

The 302.ai integration requires specific environment variables to be set in the `.env` file:

| Environment Variable | Required | Default Value | Description |
|----------------------|----------|---------------|-------------|
| `_302AI_API_KEY`     | Yes      | N/A           | API key for authentication with 302.ai |
| `_302AI_MODEL`       | No       | 'gpt-4o-mini' | The AI model to use from 302.ai |

The configuration is loaded using the dotenv package:

```mermaid
graph TD
    A[".env File"] -->|"dotenv.config()"| B["Environment Variables"]
    B --> C["_302AI_API_KEY"]
    B --> D["_302AI_MODEL (optional)"]
    C --> E["API Authentication"]
    D --> F["Model Selection"]
```

Sources: [src/302ai/index.js:3-7]()

## Implementation Details

The 302.ai integration consists of two main functions:

1. `setConfig(prompt)`: Prepares the configuration for the API request
2. `get302AiReply(prompt)`: Makes the API call and processes the response

### Request Configuration

The `setConfig` function prepares the HTTP request configuration with:
- API endpoint URL (https://api.302.ai/v1/chat/completions)
- Authentication header with the API key
- Request data with the model and user prompt

```mermaid
graph TD
    A["setConfig(prompt)"] --> B["Configure HTTP Request"]
    B --> C["Set Headers<br>(Authorization, Content-Type)"]
    B --> D["Set Request Body<br>(model, messages)"]
    A --> E["Return axios config object"]
```

Sources: [src/302ai/index.js:9-29]()

### API Communication

The `get302AiReply` function handles the communication with the 302.ai API:

```mermaid
sequenceDiagram
    participant Bot as "WeChat Bot"
    participant Module as "302.ai Module"
    participant API as "302.ai API"

    Bot->>Module: Call get302AiReply(prompt)
    activate Module
    Module->>Module: Generate config with setConfig(prompt)
    Module->>API: Make HTTP POST request with axios
    activate API
    API->>Module: Return AI-generated response
    deactivate API
    Module->>Module: Extract content from choices[0].message.content
    Module->>Bot: Return processed response
    deactivate Module
```

Sources: [src/302ai/index.js:31-41]()

### Request and Response Format

The integration sends requests to the 302.ai API in the following format:

```json
{
  "model": "gpt-4o-mini",
  "messages": [
    {
      "role": "user",
      "content": "<user prompt>"
    }
  ]
}
```

The API response is processed to extract just the content text from the first choice:

```javascript
const { choices } = response.data;
return choices[0].message.content;
```

Sources: [src/302ai/index.js:19-27](), [src/302ai/index.js:35-36]()

## Error Handling

The integration includes basic error handling that logs any errors that occur during API calls:

```javascript
try {
  // API call code
} catch (error) {
  console.error(error.code);
  console.error(error.message);
}
```

Sources: [src/302ai/index.js:32-40]()

## Integration with Service Router

The 302.ai integration connects to the rest of the bot system through the AI service router (`getServe` function). When the service type '302AI' is specified, the router calls the `get302AiReply` function.

```mermaid
graph TD
    A["serve.js: getServe()"] -->|"serviceType='302AI'"| B["src/302ai/index.js: get302AiReply()"]
    C["Message Handler"] -->|"Process User Message"| A
    B -->|"Returns Response"| C
```

## Testing

The repository includes a simple test file for verifying the 302.ai integration:

```mermaid
graph TD
    A["__test__.js"] -->|"Imports"| B["get302AiReply"]
    A -->|"Calls"| C["testMessage() function"]
    C -->|"Invokes"| B
    B -->|"Returns"| D["Response from 302.ai API"]
    D -->|"Logged to console"| E["Console output"]
```

Sources: [src/302ai/__test__.js:1-9]()

The test function demonstrates basic usage:

```javascript
async function testMessage() {
  const message = await get302AiReply('hello')
  console.log('🌸🌸🌸 / message: ', message)
}

testMessage()
```

## Usage

To use the 302.ai integration in the WeChat bot:

1. Set the required environment variables in your `.env` file
2. Set the service type to '302AI' in the bot configuration
3. The bot will then route appropriate messages to the 302.ai service for processing

This integration works within the larger AI service framework of the WeChat bot, allowing for flexible switching between different AI providers.

---

# Page: Dify Integration

# Dify Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dify/__test__.js](src/dify/__test__.js)
- [src/dify/index.js](src/dify/index.js)

</details>



This document details the integration between the WeChat Bot system and Dify, a LLM application development platform. The integration allows the bot to use AI applications created on the Dify platform to process and respond to WeChat messages. For information about other AI service integrations, see [AI Service Integration](#6) and specific integrations like [OpenAI/ChatGPT Integration](#6.1).

## Overview of Dify

Dify is an open-source platform that enables the creation and deployment of AI applications with a visual interface. It provides a way to build Large Language Model (LLM) applications without extensive coding. In the context of this WeChat bot, the Dify integration allows the bot to leverage AI applications that have been created and deployed on the Dify platform.

Sources: [src/dify/index.js:1-39]()

## Architecture

The Dify integration follows a simple client-service architecture that allows the WeChat bot to send messages to a Dify application and receive AI-generated responses.

```mermaid
graph TD
    subgraph "WeChat Bot System"
        MessageHandler["Message Handler"]
        AIRouter["AI Service Router"]
        DifyService["getDifyReply()"]
    end

    subgraph "External Services"
        DifyAPI["Dify API"]
        DifyApp["Dify Application"]
    end

    MessageHandler -->|"User message"| AIRouter
    AIRouter -->|"Routes to Dify when configured"| DifyService
    DifyService -->|"HTTP POST request"| DifyAPI
    DifyAPI -->|"Processes with"| DifyApp
    DifyApp -->|"Generated response"| DifyAPI
    DifyAPI -->|"JSON response"| DifyService
    DifyService -->|"Extracted answer"| AIRouter
    AIRouter -->|"Formatted response"| MessageHandler
```

This diagram shows how a user message flows through the WeChat bot system when Dify is selected as the AI service. The message is routed to the Dify service, which communicates with the Dify API to process the message and retrieve a response.

Sources: [src/dify/index.js:28-39]()

## Configuration

The Dify integration requires specific environment variables to be set in the `.env` file:

| Environment Variable | Description | Example |
|---------------------|-------------|---------|
| `DIFY_API_KEY` | Authentication token for accessing the Dify API | `apikey123456789` |
| `DIFY_URL` | Base URL for the Dify API endpoint | `https://api.dify.ai/v1` |
| `BOT_NAME` | Name identifier used in requests to the Dify API | `MyWeChatBot` |

These variables are loaded by the `dotenv` module when the bot initializes.

Sources: [src/dify/index.js:3-8]()

## Implementation Details

### Request Configuration

The Dify integration uses a `setConfig` function to prepare the API request configuration:

```mermaid
graph TD
    subgraph "setConfig Function"
        Input["Input: prompt (user message)"]
        Config["Create axios request configuration"]
        Output["Output: request config object"]
    end
    
    subgraph "Configuration Components"
        Method["HTTP Method: POST"]
        URL["Endpoint: {DIFY_URL}/chat-messages"]
        Headers["Headers: Content-Type, Accept, Authorization"]
        Body["Body: query, response_mode, user, etc."]
    end
    
    Input --> Config
    Config --> Method
    Config --> URL
    Config --> Headers
    Config --> Body
    Method --> Output
    URL --> Output
    Headers --> Output
    Body --> Output
```

The function creates a configuration object that includes:
- HTTP method (POST)
- URL endpoint
- Headers including the authorization token
- Request body with the user's prompt and other parameters

Sources: [src/dify/index.js:9-26]()

### Main Integration Function

The primary integration point is the `getDifyReply` function, which:

1. Takes a user prompt as input
2. Generates the request configuration using `setConfig`
3. Sends the request to the Dify API using axios
4. Extracts and returns the answer from the response

```mermaid
sequenceDiagram
    participant Bot as "WeChat Bot"
    participant DifyService as "getDifyReply()"
    participant ConfigFunction as "setConfig()"
    participant Axios as "axios"
    participant DifyAPI as "Dify API"
    
    Bot->>DifyService: Call with user prompt
    DifyService->>ConfigFunction: Create request config
    ConfigFunction->>DifyService: Return config object
    DifyService->>Axios: Send HTTP request
    Axios->>DifyAPI: POST to /chat-messages
    DifyAPI->>Axios: Return JSON response
    Axios->>DifyService: Return response data
    DifyService->>Bot: Return answer text
```

The function includes error handling to catch and log any issues that occur during the API request.

Sources: [src/dify/index.js:28-39]()

## Testing

The repository includes a simple test file for verifying the Dify integration:

```mermaid
graph TD
    TestFile["__test__.js"]
    TestFunction["testMessage()"]
    DifyFunction["getDifyReply()"]
    Console["console.log()"]
    
    TestFile -->|"Contains"| TestFunction
    TestFunction -->|"Calls"| DifyFunction
    DifyFunction -->|"Returns"| TestFunction
    TestFunction -->|"Outputs result to"| Console
```

The test file contains a function `testMessage()` that:
1. Calls `getDifyReply()` with a simple "hello" message
2. Logs the response to the console

This provides a straightforward way to verify that the Dify integration is working correctly.

Sources: [src/dify/__test__.js:1-9]()

## Integration with the Bot System

To use Dify as the AI service for the WeChat bot, you need to:

1. Set up and configure a Dify application through their platform
2. Configure the necessary environment variables in the `.env` file
3. Set the `SERVICE_TYPE` environment variable to 'dify' or select it programmatically

When the AI Service Router receives a message that should be processed by Dify, it will route the request to the `getDifyReply` function, which will communicate with the Dify API and return the response.

Sources: [src/dify/index.js:1-39]()

## Error Handling

The Dify integration includes basic error handling to catch and log any issues that may occur when communicating with the Dify API. If an error occurs, the error code and message are logged to the console.

Sources: [src/dify/index.js:35-37]()

## Limitations and Considerations

When using the Dify integration, consider the following:

1. The integration relies on a working Dify application configured through their platform
2. API calls may have rate limits or costs associated with them, depending on your Dify plan
3. The integration currently supports text-only interactions (no image or file processing)
4. Error handling is minimal and could be expanded for production use

## Summary

The Dify integration provides a simple but effective way to leverage AI applications built on the Dify platform within the WeChat bot. By configuring the appropriate environment variables and setting Dify as the service type, the bot can process messages through Dify's AI capabilities and return intelligent responses to users.

---

# Page: Other AI Services

# Other AI Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/claude/index.js](src/claude/index.js)
- [src/doubao/__test__.js](src/doubao/__test__.js)
- [src/doubao/index.js](src/doubao/index.js)
- [src/ollama/__test__.js](src/ollama/__test__.js)
- [src/ollama/index.js](src/ollama/index.js)
- [src/tongyi/index.js](src/tongyi/index.js)

</details>



This page documents the additional AI service integrations available in the wechat-bot system that aren't covered in the dedicated integration pages. These include Claude, Tongyi Qianwen, Ollama, and Doubao. For information about the primary integrations, see [OpenAI/ChatGPT Integration](#6.1), [Xunfei Integration](#6.2), [Kimi Integration](#6.3), [DeepSeek Integration](#6.4), [302.ai Integration](#6.5), and [Dify Integration](#6.6).

## Integration Architecture

The wechat-bot system uses a consistent pattern for integrating with AI services. Each service has its own module that handles configuration, API communication, and response processing. These modules are selected by the AI Service Router based on the configured service type.

```mermaid
graph TD
    subgraph "AI Service Router"
        getServe["serve.js: getServe()"]
    end
    
    subgraph "Other AI Services"
        Claude["Claude Service"]
        Tongyi["Tongyi Qianwen Service"]
        Ollama["Ollama Service"]
        Doubao["Doubao Service"]
    end
    
    getServe -->|"serviceType='claude'"| Claude
    getServe -->|"serviceType='tongyi'"| Tongyi
    getServe -->|"serviceType='ollama'"| Ollama
    getServe -->|"serviceType='doubao'"| Doubao
    
    Claude --> Claude_API["Anthropic Claude API"]
    Tongyi --> Tongyi_API["Tongyi Qianwen API"]
    Ollama --> Ollama_API["Local Ollama API"]
    Doubao --> Doubao_API["Doubao API"]
```

Sources: [src/claude/index.js](), [src/tongyi/index.js](), [src/ollama/index.js](), [src/doubao/index.js]()

## Communication Workflow

The communication flow between the wechat-bot and the AI services follows a consistent pattern:

```mermaid
sequenceDiagram
    participant MH as "Message Handler"
    participant Router as "AI Service Router"
    participant Service as "AI Service Module"
    participant API as "External API"
    
    MH->>Router: getServe(serviceType)
    Router->>Service: Route to appropriate service
    Service->>Service: Configure API request
    Service->>API: Send prompt to API
    API->>Service: Return AI response
    Service->>Service: Process response (if needed)
    Service->>MH: Return final response
```

Sources: [src/claude/index.js:37-45](), [src/tongyi/index.js:27-42](), [src/ollama/index.js:34-45](), [src/doubao/index.js:25-36]()

## Configuration Options

Each AI service requires specific environment variables to be set in the `.env` file:

| Service | Service Type | Required Environment Variables | Optional Environment Variables |
|---------|-------------|-------------------------------|-------------------------------|
| Claude | `claude` | `CLAUDE_API_KEY` | `CLAUDE_MODEL` (default: claude-3-5-sonnet-latest)<br>`CLAUDE_SYSTEM`<br>`CLAUDE_API_VERSION` (default: 2023-06-01) |
| Tongyi Qianwen | `tongyi` | `TONGYI_API_KEY`<br>`TONGYI_URL` | `TONGYI_MODEL` (default: qwen-plus) |
| Ollama | `ollama` | `OLLAMA_URL`<br>`OLLAMA_MODEL`<br>`OLLAMA_SYSTEM_MESSAGE` | `BOT_NAME` |
| Doubao | `doubao` | `DOUBAO_API_KEY`<br>`DOUBAO_MODEL`<br>`DOUBAO_SYSTEM_MESSAGE` | `DOUBAO_URL` |

Sources: [src/claude/index.js:5-8](), [src/tongyi/index.js:6-11](), [src/ollama/index.js:5-8](), [src/doubao/index.js:5-24]()

## Claude Integration

The Claude integration uses Anthropic's Claude API to generate responses.

### Implementation Details

- **API Endpoint**: Uses the Messages API at `https://api.anthropic.com/v1/messages`
- **Authentication**: Uses an API key in the `x-api-key` header
- **Model Support**: Configured to use Claude 3.5 Sonnet by default, but can be changed via the `CLAUDE_MODEL` environment variable

The service creates a request with the following configuration:

```mermaid
graph TD
    subgraph "Claude Service Module"
        getClaudeReply["getClaudeReply(prompt)"]
        claudeConfig["claudeConfig(prompt)"]
    end
    
    subgraph "Request Configuration"
        Model["model: CLAUDE_MODEL"]
        Temperature["temperature: 0.4"]
        MaxTokens["max_tokens: 1024"]
        Messages["messages: [{role: 'user', content: prompt}]"]
        System["system: CLAUDE_SYSTEM (if provided)"]
    end
    
    subgraph "API Communication"
        AxiosRequest["axios(config)"]
        Response["Extract response.data.content[0].text"]
    end
    
    getClaudeReply --> claudeConfig
    claudeConfig --> Model
    claudeConfig --> Temperature
    claudeConfig --> MaxTokens
    claudeConfig --> Messages
    claudeConfig --> System
    claudeConfig --> AxiosRequest
    AxiosRequest --> Response
    Response --> getClaudeReply
```

Sources: [src/claude/index.js]()

## Tongyi Qianwen Integration

The Tongyi Qianwen integration connects to Alibaba Cloud's Tongyi Qianwen API.

### Implementation Details

- **API Access**: Uses the OpenAI client library with a custom base URL
- **Default Model**: Uses the `qwen-plus` model by default
- **Language Enhancement**: Appends "用中文回答" (answer in Chinese) to all prompts

```mermaid
graph TD
    subgraph "Tongyi Service Module"
        getTongyiReply["getTongyiReply(prompt)"]
        OpenAIClient["OpenAI Client"]
    end
    
    subgraph "OpenAI Client Configuration"
        APIKey["apiKey: TONGYI_API_KEY"]
        BaseURL["baseURL: TONGYI_URL"]
        Temperature["temperature: 0"]
    end
    
    subgraph "API Communication"
        ChatCompletions["openai.chat.completions.create()"]
        Messages["messages: [{role: 'user', content: prompt + ' ,用中文回答'}]"]
        ModelName["model: TONGYI_MODEL"]
    end
    
    getTongyiReply --> OpenAIClient
    OpenAIClient --> APIKey
    OpenAIClient --> BaseURL
    OpenAIClient --> Temperature
    OpenAIClient --> ChatCompletions
    ChatCompletions --> Messages
    ChatCompletions --> ModelName
    ChatCompletions --> getTongyiReply
```

Sources: [src/tongyi/index.js]()

## Ollama Integration

The Ollama integration allows connecting to a local Ollama instance running various open-source language models.

### Implementation Details

- **Request Format**: Makes direct POST requests to the Ollama server
- **System Prompt**: Uses the `OLLAMA_SYSTEM_MESSAGE` environment variable to set the system prompt
- **Streaming**: Sets `stream: false` to receive the complete response at once

```mermaid
graph TD
    subgraph "Ollama Service Module"
        getOllamaReply["getOllamaReply(prompt)"]
        createRequest["createRequest(prompt)"]
    end
    
    subgraph "Request Configuration"
        URL["url: OLLAMA_URL"]
        Model["model: OLLAMA_MODEL"]
        Messages["messages: [{role: 'system', content: OLLAMA_SYSTEM_MESSAGE}, {role: 'user', content: prompt}]"]
        Stream["stream: false"]
    end
    
    subgraph "API Communication"
        AxiosRequest["axios(request)"]
        Response["Extract res.data.message.content"]
    end
    
    getOllamaReply --> createRequest
    createRequest --> URL
    createRequest --> Model
    createRequest --> Messages
    createRequest --> Stream
    createRequest --> AxiosRequest
    AxiosRequest --> Response
    Response --> getOllamaReply
```

Sources: [src/ollama/index.js]()

## Doubao Integration

The Doubao integration connects to the Doubao API which provides access to various language models.

### Implementation Details

- **API Access**: Uses the OpenAI client library with an optional custom base URL
- **Configuration**: Supports both direct API access and custom endpoints
- **System Message**: Allows setting a custom system message via the `DOUBAO_SYSTEM_MESSAGE` environment variable

```mermaid
graph TD
    subgraph "Doubao Service Module"
        getDoubaoReply["getDoubaoReply(prompt)"]
        OpenAIClient["OpenAI Client"]
    end
    
    subgraph "OpenAI Client Configuration"
        APIKey["apiKey: DOUBAO_API_KEY"]
        BaseURL["baseURL: DOUBAO_URL (if provided)"]
    end
    
    subgraph "API Communication"
        ChatCompletions["openai.chat.completions.create()"]
        Messages["messages: [{role: 'system', content: DOUBAO_SYSTEM_MESSAGE}, {role: 'user', content: prompt}]"]
        ModelName["model: DOUBAO_MODEL"]
    end
    
    getDoubaoReply --> OpenAIClient
    OpenAIClient --> APIKey
    OpenAIClient --> BaseURL
    OpenAIClient --> ChatCompletions
    ChatCompletions --> Messages
    ChatCompletions --> ModelName
    ChatCompletions --> getDoubaoReply
```

Sources: [src/doubao/index.js]()

## Comparison of Integration Patterns

The four services documented on this page share common integration patterns:

1. **Environment-based configuration**: All services load their configuration from environment variables
2. **Single entry point function**: Each service exposes a single main function for generating replies
3. **Error handling**: All services include basic error handling with error logging

However, they differ in their implementation details:

| Service | API Access Method | Default Model | Special Features |
|---------|------------------|--------------|------------------|
| Claude | Direct Axios requests | claude-3-5-sonnet-latest | Optional system prompt, API version selection |
| Tongyi | OpenAI client library | qwen-plus | Automatic Chinese language response prompt |
| Ollama | Direct Axios requests | No default (must be specified) | Connect to local Ollama instance |
| Doubao | OpenAI client library | No default (must be specified) | Optional custom API endpoint |

Sources: [src/claude/index.js](), [src/tongyi/index.js](), [src/ollama/index.js](), [src/doubao/index.js]()

## Usage in the Bot

To use any of these services in the wechat-bot, set the appropriate `SERVICE_TYPE` environment variable to the respective service identifier:

- For Claude: `SERVICE_TYPE=claude`
- For Tongyi: `SERVICE_TYPE=tongyi`
- For Ollama: `SERVICE_TYPE=ollama`
- For Doubao: `SERVICE_TYPE=doubao`

Alternatively, you can specify the service type on a per-message basis using the syntax `#[service_type] prompt`, for example: `#claude What is artificial intelligence?`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/wechaty/testMessage.js](src/wechaty/testMessage.js)

</details>



This document provides detailed information on how to test the wechat-bot system and its various components. It covers built-in test scripts, methods for testing AI service integrations, and guidelines for verifying system functionality. For troubleshooting issues during testing, see [Troubleshooting](#8).

## Test Scripts Overview

The wechat-bot provides several npm scripts for testing various components of the system. These are defined in the package.json file and can be executed using npm.

| Script Name | Command | Purpose |
|-------------|---------|---------|
| `test` | `npm test` | Launches the interactive AI service testing utility |
| `test-openai` | `npm run test-openai` | Tests only the OpenAI/ChatGPT integration |
| `test-xunfei` | `npm run test-xunfei` | Tests only the Xunfei integration |
| `test-kimi` | `npm run test-kimi` | Tests only the Kimi integration |
| `test-dify` | `npm run test-dify` | Tests only the Dify integration |

Sources: [package.json:10-15]()

## Interactive Test Utility

The main test utility (`testMessage.js`) provides an interactive command-line interface for testing any of the integrated AI services. This is the primary tool for verifying that your AI service configurations are working properly.

### Test Utility Flow

```mermaid
flowchart TD
    A["npm test command"] --> B["testMessage.js"]
    B --> C["Service Selection Menu"]
    C --> D["handleRequest()"]
    
    D -->|"ChatGPT"| E1["getGptReply()"]
    D -->|"Kimi"| E2["getKimiReply()"]
    D -->|"Xunfei"| E3["getXunfeiReply()"]
    D -->|"deepseek-free"| E4["getDeepSeekFreeReply()"]
    D -->|"302AI"| E5["get302AiReply()"]
    D -->|"dify"| E6["getDifyReply()"]
    D -->|"ollama"| E7["getOllamaReply()"]
    
    E1 --> F["Display Response"]
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    E6 --> F
    E7 --> F
```

Sources: [src/wechaty/testMessage.js:12-75](), [src/wechaty/testMessage.js:76-105]()

### Using the Interactive Test Utility

1. Run the test command:
   ```
   npm test
   ```

2. A service selection menu will appear:
   ```
   ? 请先选择服务类型 (Use arrow keys)
   > ChatGPT
     Kimi
     Xunfei
     deepseek-free
     302AI
     dify
     ollama
   ```

3. Select the AI service you want to test using arrow keys
4. The system will:
   - Check for required environment variables
   - Send a test message to the selected service
   - Display the response if successful, or an error message

Sources: [src/wechaty/testMessage.js:87-94](), [src/wechaty/testMessage.js:95-105]()

## Testing AI Service Integrations

Each AI service integration has specific testing requirements and environment variables that must be properly configured.

### Service Testing Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "Test CLI"
    participant Service as "AI Service Module"
    participant API as "External AI API"
    
    User->>CLI: Select service to test
    CLI->>CLI: Check environment variables
    
    alt Missing environment variables
        CLI-->>User: Display error message
    else Environment variables present
        CLI->>Service: Call test function with "hello" or "你好!"
        Service->>API: Send request to external API
        API->>Service: Return response
        Service->>CLI: Return formatted response
        CLI-->>User: Display response
    end
```

### Environment Requirements for Testing

For testing to work properly, you must have the appropriate environment variables configured in your `.env` file. Here are the required variables for each service:

| Service | Required Environment Variables |
|---------|-------------------------------|
| ChatGPT | `OPENAI_API_KEY` |
| Kimi | `KIMI_API_KEY` |
| Xunfei | `XUNFEI_APP_ID`, `XUNFEI_API_KEY`, `XUNFEI_API_SECRET` |
| deepseek-free | `DEEPSEEK_FREE_URL`, `DEEPSEEK_FREE_TOKEN`, `DEEPSEEK_FREE_MODEL` |
| 302AI | `_302AI_API_KEY` |
| dify | `DIFY_API_KEY`, `DIFY_URL` |
| ollama | `OLLAMA_URL` |

Sources: [src/wechaty/testMessage.js:16-72]()

## Code Organization for Testing

The testing code is organized into service-specific test files plus a main interactive test utility.

```mermaid
graph TD
    subgraph "Test Entry Points"
        A1["package.json npm scripts"]
        A2["testMessage.js (main test utility)"]
    end
    
    subgraph "Service Test Implementations"
        B1["src/openai/__test__.js"]
        B2["src/xunfei/__test__.js"] 
        B3["src/kimi/__test__.js"]
        B4["src/dify/__test__.js"]
    end
    
    subgraph "Service API Functions"
        C1["getGptReply()"]
        C2["getXunfeiReply()"]
        C3["getKimiReply()"]
        C4["getDeepSeekFreeReply()"]
        C5["get302AiReply()"]
        C6["getDifyReply()"]
        C7["getOllamaReply()"]
    end
    
    A1 -->|"npm test"| A2
    A1 -->|"test-openai"| B1
    A1 -->|"test-xunfei"| B2
    A1 -->|"test-kimi"| B3
    A1 -->|"test-dify"| B4
    
    A2 --> C1
    A2 --> C2
    A2 --> C3
    A2 --> C4
    A2 --> C5
    A2 --> C6
    A2 --> C7
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B4 --> C6
```

Sources: [package.json:10-15](), [src/wechaty/testMessage.js:1-9]()

## Best Practices for Testing

### What to Test

1. **AI Service Connectivity**: Verify that the bot can connect to each configured AI service
2. **Response Quality**: Check that responses from AI services meet your expectations
3. **Environment Configuration**: Validate that all required environment variables are set correctly
4. **Error Handling**: Test how the system responds when services are unavailable or return errors

### Testing Workflow

1. **Initial Setup Testing**
   - After installing the bot, run the interactive test utility to verify service configurations
   - Test each AI service you plan to use with your bot

2. **Pre-Deployment Testing**
   - Before deploying to production, test the specific AI service you plan to use as default
   - Verify that authentication is working for that service

3. **Periodic Testing**
   - Regularly test your AI service integrations to ensure they're still functioning
   - API changes or expired tokens can cause services to stop working

## Advanced Testing

While the wechat-bot doesn't include a comprehensive automated testing framework, you can enhance testing by:

1. **Creating Custom Test Scripts**: Write scripts that test specific functionality beyond the basic service tests

2. **End-to-End Testing**: Test the full flow from WeChat message receipt to AI processing and response

3. **Load Testing**: Test the system's performance under heavy load (many simultaneous requests)

Note that implementing these advanced testing methods would require additional development beyond what's provided in the standard repository.

Sources: [package.json:7-16](), [src/wechaty/testMessage.js:1-105]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [sponsors/server.jpg](sponsors/server.jpg)

</details>



This document provides solutions for common issues encountered when setting up and running the wechat-bot system. It covers installation problems, configuration errors, connection issues, message handling problems, and AI service integration troubleshooting. For installation instructions, please refer to [Installation and Setup](#2).

## Common Issues Overview

```mermaid
flowchart TD
    Start["Issue Detected"] --> A{"Installation Issue?"}
    A -->|"Yes"| B["Node.js or Dependencies"]
    A -->|"No"| C{"Configuration Issue?"}
    
    B --> B1["Check Node.js Version (≥ v18.0)"]
    B --> B2["Reinstall Dependencies"]
    B --> B3["Puppeteer Problems"]
    
    C -->|"Yes"| D["Environment Setup"]
    C -->|"No"| E{"Connection Issue?"}
    
    D --> D1["Verify .env File"]
    D --> D2["Check API Keys"]
    D --> D3["Configure Proxy"]
    
    E -->|"Yes"| F["Login and Protocol"]
    E -->|"No"| G{"Message Handling Issue?"}
    
    F --> F1["QR Code Problems"]
    F --> F2["WeChat Detection"]
    F --> F3["Protocol Selection"]
    
    G -->|"Yes"| H["Bot Response Issues"]
    G -->|"No"| I["AI Service Integration"]
    
    H --> H1["Whitelist Configuration"]
    H --> H2["Bot Name Setup"]
    H --> H3["Message Filtering"]
    
    I --> I1["API Access Issues"]
    I --> I2["Model Selection"]
    I --> I3["Service-Specific Issues"]
```

Sources: [README.md:245-289]()

## System Components and Failure Points

```mermaid
flowchart TD
    User["User"] -->|"Sends Message"| Wechaty["Wechaty Framework"]
    Wechaty -->|"Processes Message"| MessageHandler["sendMessage.js"]
    MessageHandler -->|"Filters Message"| Filter{"Passes Filters?"}
    Filter -->|"No"| NoResponse["No Response"]
    Filter -->|"Yes"| ServiceRouter["serve.js: getServe()"]
    ServiceRouter -->|"Routes to Service"| AIService["Selected AI Service"]
    AIService -->|"Makes API Request"| ExternalAPI["External AI API"]
    ExternalAPI -->|"Returns Response"| AIService
    AIService -->|"Processes Response"| MessageHandler
    MessageHandler -->|"Sends Response"| Wechaty
    Wechaty -->|"Delivers Response"| User
    
    subgraph "Common Failure Points"
        FP1["Login Failure: Protocol Issues"]
        FP2["Message Filtering: Whitelist Misconfiguration"]
        FP3["Service Selection: Invalid serviceType"]
        FP4["API Request: Network/Authentication Issues"]
        FP5["Response Processing: Invalid Format"]
    end
    
    Wechaty -.->|"Failure"| FP1
    Filter -.->|"Failure"| FP2
    ServiceRouter -.->|"Failure"| FP3
    ExternalAPI -.->|"Failure"| FP4
    AIService -.->|"Failure"| FP5
```

Sources: [README.md:162-187]()

## Installation and Setup Issues

### Node.js Version Requirements

**Problem**: Runtime errors or unexpected behavior during installation or execution.

**Solution**:
1. Verify your Node.js version with: `node --version`
2. Ensure it's version 18.0 or higher (LTS version recommended)
3. If outdated, update Node.js to the latest LTS version

Sources: [README.md:162-164]()

### Dependency Installation Problems

**Problem**: Errors during npm install, especially related to wechaty.

**Solution**:
1. Remove existing dependencies and lock files:
   ```
   rm -rf node_modules package-lock.json yarn.lock
   ```
2. Install dependencies (preferably with yarn):
   ```
   yarn
   ```
   or
   ```
   npm i
   ```
3. If using npm, avoid using mirrors during installation:
   ```
   npm config set registry https://registry.npmjs.org/
   ```

Sources: [README.md:165-176]()

### Puppeteer Installation Issues

**Problem**: Puppeteer download fails during installation.

**Solution**:
Set environment variable to skip Puppeteer download:

**Mac/Linux**:
```
export PUPPETEER_SKIP_DOWNLOAD='true'
```

**Windows**:
```
SET PUPPETEER_SKIP_DOWNLOAD='true'
```

Then reinstall dependencies.

Sources: [README.md:259-267]()

## Configuration Problems

### Environment File Setup

**Problem**: Missing or improperly configured environment variables.

**Solution**:
1. Create `.env` file from template if it doesn't exist:
   ```
   cp .env.example .env
   ```
2. Edit `.env` file and fill in required values:
   - API keys for your chosen AI service
   - Bot name and whitelist settings
   - Proxy configuration if needed

**Diagnostic Test**:
Run `npm run test` to validate your OpenAI configuration.

Sources: [README.md:37-42](), [.env.example:1-105]()

### Configuration Dependency Map

```mermaid
flowchart TD
    EnvFile[".env File"] --> BotConfig["Bot Configuration"]
    EnvFile --> AIConfig["AI Service Configuration"]
    EnvFile --> ProxyConfig["Proxy Configuration"]
    
    BotConfig --> BotName["BOT_NAME='@YourName'"]
    BotConfig --> AliasWhitelist["ALIAS_WHITELIST='Contact1,Contact2'"]
    BotConfig --> RoomWhitelist["ROOM_WHITELIST='Group1,Group2'"]
    BotConfig --> ReplyPrefix["AUTO_REPLY_PREFIX=''"]
    BotConfig --> ServiceType["SERVICE_TYPE='ChatGPT'"]
    
    AIConfig --> OpenAI["OpenAI Settings"]
    AIConfig --> Xunfei["Xunfei Settings"]
    AIConfig --> Kimi["Kimi Settings"]
    AIConfig --> DeepSeek["DeepSeek Settings"]
    AIConfig --> OtherAI["Other AI Services"]
    
    ProxyConfig --> OpenAIProxy["OPENAI_PROXY_URL"]
    
    OpenAI --> OpenAIKey["OPENAI_API_KEY"]
    OpenAI --> OpenAIModel["OPENAI_MODEL"]
    
    Xunfei --> XunfeiAppID["XUNFEI_APP_ID"]
    Xunfei --> XunfeiKey["XUNFEI_API_KEY"]
    Xunfei --> XunfeiSecret["XUNFEI_API_SECRET"]
    
    subgraph "Critical Settings"
        BotName
        ServiceType
        OpenAIKey
    end
```

Sources: [.env.example:1-108]()

### Proxy Configuration

**Problem**: Cannot connect to OpenAI or other AI services due to network restrictions.

**Solution**:
1. Set terminal proxy environment variables:
   ```
   export https_proxy=http://127.0.0.1:PORT_NUMBER
   export http_proxy=http://127.0.0.1:PORT_NUMBER
   export all_proxy=socks5://127.0.0.1:PORT_NUMBER
   ```
2. Configure proxy URL in `.env` for OpenAI:
   ```
   OPENAI_PROXY_URL='https://your-proxy-url.com/v1/'
   ```
3. Test connection with `npm run test`

If you're still experiencing issues, ensure your proxy service isn't blocking OpenAI API requests.

Sources: [README.md:270-282]()

## Connection and Login Issues

### WeChat Detection and Warnings

**Problem**: "External plugin detected" warnings in WeChat or account restrictions.

**Solution**:
1. Use padlocal protocol instead of web protocol (recommended)
2. Avoid frequent login/logout operations
3. Consider purchasing an enterprise protocol for more stability

**Note**: Recent versions of WeChat have stricter security measures. The default web protocol is more likely to be detected.

Sources: [README.md:238-244]()

### Protocol Selection

**Problem**: Wechat detects the bot as an external plugin or unauthorized tool.

**Solution**:
Modify the code to use pad protocol instead of web protocol. Reference the pull request at [PR #263](https://github.com/wangrongding/wechat-bot/pull/263/files).

Alternatively, you can purchase a padlocal token from [http://pad-local.com](http://pad-local.com).

**Warning**: Be cautious when purchasing protocols as they may not be maintained long-term.

Sources: [README.md:242-244]()

## Message Handling Problems

### Bot Not Responding to Messages

**Problem**: Bot receives messages but doesn't respond.

**Diagnostic Steps**:

1. Check the whitelist configuration in `.env`:
   ```
   BOT_NAME='@YourBotName'
   ALIAS_WHITELIST='Contact1,Contact2'
   ROOM_WHITELIST='Group1,Group2'
   ```

2. Verify conditions that trigger responses:
   - In group chats: The bot must be @mentioned and the group must be in ROOM_WHITELIST
   - In private chats: The contact must be in ALIAS_WHITELIST
   - If AUTO_REPLY_PREFIX is set, messages must start with this prefix

3. Examine log output for errors during message processing

Sources: [README.md:209-232]()

### Message Filtering Logic

**Problem**: Bot responding to unwanted messages or not responding to expected messages.

**Solution**:
Update the whitelist and filtering settings in `.env`:

```
# Bot will only respond to @mentions with this name in group chats
BOT_NAME='@YourBotName'

# Comma-separated list of contacts that can trigger responses
ALIAS_WHITELIST='Contact1,Contact2'

# Comma-separated list of group chats where the bot can respond
ROOM_WHITELIST='Group1,Group2'

# Optional: Only respond to messages starting with this prefix
AUTO_REPLY_PREFIX=''
```

For deeper customization, modify the message handling logic in `src/wechaty/sendMessage.js`.

Sources: [README.md:209-232]()

## AI Service Integration Issues

### API Connection Issues

**Problem**: Cannot connect to AI service API.

**Diagnostic Workflow**:

```mermaid
flowchart TD
    Start["API Connection Issue"] --> RunTest["Run 'npm run test'"]
    RunTest --> CheckResult{"Test Successful?"}
    
    CheckResult -->|"Yes"| OtherIssue["Check Message Handling Logic"]
    CheckResult -->|"No"| AnalyzeError{"Error Type"}
    
    AnalyzeError -->|"Timeout"| ProxyIssue["Proxy Configuration Issue"]
    AnalyzeError -->|"Authentication"| ApiKeyIssue["API Key Problem"]
    AnalyzeError -->|"Rate Limit"| RateLimit["Service Rate Limited"]
    
    ProxyIssue --> SetProxy["Configure Terminal Proxy"]
    ProxyIssue --> CheckFirewall["Check Firewall/Network"]
    
    ApiKeyIssue --> VerifyKey["Verify API Key in .env"]
    ApiKeyIssue --> CheckBalance["Check Account Balance"]
    
    RateLimit --> WaitOrUpgrade["Wait or Upgrade Plan"]
```

Sources: [README.md:202-204](), [README.md:270-284]()

### AI Service Selection

**Problem**: Incorrect or unavailable AI service selected.

**Solution**:
1. Ensure `SERVICE_TYPE` in `.env` is set to one of the supported values:
   - ChatGPT
   - Kimi
   - Xunfei
   - deepseek
   - deepseek-free
   - dify
   - ollama
   - tongyi
   - 302AI
   - claude
   - doubao

2. If no `SERVICE_TYPE` is specified, the system will prompt for interactive selection

3. For specific service configuration, refer to relevant sections in the README

Sources: [README.md:25-128](), [.env.example:107-108]()

### Service-Specific Issues

#### OpenAI/ChatGPT Issues

- Verify `OPENAI_API_KEY` is valid and has sufficient credits
- Ensure terminal has proxy access if in a region with API restrictions
- Check `OPENAI_MODEL` is set to a valid model (e.g., gpt-4o, gpt-3.5-turbo)

#### Xunfei Issues

- All three Xunfei credentials must be set correctly:
  ```
  XUNFEI_APP_ID='your-app-id'
  XUNFEI_API_KEY='your-api-key'
  XUNFEI_API_SECRET='your-api-secret'
  ```
- Each model has 2 million free tokens, check if you've exceeded your quota

#### Kimi Issues

- Kimi has strict request rate limitations
- Frequent timeouts likely indicate rate limiting

#### DeepSeek Issues

- Different configuration for regular vs. free versions
- Verify the correct URL endpoint is used:
  ```
  # For regular DeepSeek
  DEEPSEEK_URL="https://api.siliconflow.cn/v1"
  
  # For DeepSeek Free
  DEEPSEEK_FREE_URL='https://api.deepseek.com/chat/completions'
  ```

Sources: [README.md:25-128]()

## Docker Deployment Issues

**Problem**: Issues when deploying with Docker.

**Solutions**:

1. If node downloads fail during build:
   - First download nodejs image to local repository
   - Modify Dockerfile to use your local nodejs image version

2. Ensure `.env` file is properly mounted:
   ```
   docker run -d --rm --name wechat-bot -v $(pwd)/.env:/app/.env wechat-bot
   ```

3. For specifying a service without interactive selection:
   ```
   docker run -d --rm --name wechat-bot -v $(pwd)/.env:/app/.env wechat-bot npm run start -- --serve Kimi
   ```

Sources: [README.md:291-300]()

## Diagnostic Testing

Before running the full application, it's recommended to validate your API configuration:

1. Run the test script to verify API connection:
   ```
   npm run test
   ```

2. If the test succeeds, your API configuration is working
3. If the test fails, troubleshoot based on the error message:
   - Timeout errors: Check proxy configuration
   - Authentication errors: Verify API key
   - Rate limit errors: Wait or check account status

Sources: [README.md:202-204]()

## Advanced Troubleshooting

### Debugging Message Handling

If the bot isn't responding as expected:

1. Add temporary logging in `src/wechaty/sendMessage.js` to see:
   - If messages are being received
   - If whitelist filtering is causing message rejection
   - What service type is being selected

2. Check if your WeChat name matches exactly what's in the `BOT_NAME` setting (case-sensitive)

3. Verify group names and contact names in whitelist settings (exact match required)

### Switching AI Services

If one AI service is problematic, try another:

1. Update your `.env` file with a different `SERVICE_TYPE`
2. Configure the required credentials for that service
3. Restart the bot

For faster testing, specify the service directly:
```
npm run start -- --serve Xunfei
```

Sources: [README.md:194-200]()

## Getting Help

If you're still experiencing issues:

1. Check existing GitHub issues for similar problems
2. Join the community chat group mentioned in the README
3. When reporting issues, include:
   - Node.js version
   - Operating system
   - Full error messages
   - Steps to reproduce

Sources: [README.md:248-252]()

---

# Page: License and References

# License and References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [RECORD.md](RECORD.md)
- [sponsors/server.jpg](sponsors/server.jpg)
- [src/deepseek-free/__test__.js](src/deepseek-free/__test__.js)

</details>



This page provides comprehensive information about the licensing terms for the WeChat Bot project and references to external services, resources, and platforms that are integral to the system. For information about system architecture and technical implementation details, see [Core Architecture](#4).

## License Information

WeChat Bot is distributed under the MIT License, a permissive open-source license that allows for extensive freedom in using, modifying, and distributing the software.

### MIT License Structure

**Title: MIT License Structure**
```mermaid
graph TB
    subgraph MITLicense["MIT License Components"]
        Rights["Permission Rights"]
        Conditions["License Conditions"]
        Disclaimer["Warranty Disclaimer"]
    end
    
    Rights --> Use["Right to use"]
    Rights --> Copy["Right to copy"]
    Rights --> Modify["Right to modify"]
    Rights --> Distribute["Right to distribute"]
    Rights --> Sublicense["Right to sublicense"]
    Rights --> Sell["Right to sell copies"]
    
    Conditions --> Notice["Include copyright notice"]
    Conditions --> Permission["Include permission notice"]
    
    Disclaimer --> AsIs["Software provided AS IS"]
    Disclaimer --> NoLiability["No liability for damages"]
```

The MIT License grants users the following rights:
- Use the software for any purpose
- Modify the software
- Distribute the software
- Sublicense the software
- Sell copies of the software

Under the following conditions:
- The original copyright notice must be included
- The permission notice must be included

With the disclaimer that the software is provided "as is" without warranty of any kind.

The full license text can be found in the [LICENSE.md]() file at the root of the repository.

Sources: [LICENSE.md:1-10](), [README.md:307-309]()

## AI Service Integrations

The WeChat Bot integrates with multiple AI services through a central routing mechanism to provide natural language processing capabilities.

### AI Service Architecture

**Title: AI Service Integration Architecture**
```mermaid
graph TB
    subgraph WechatBotCore["WeChat Bot Core System"]
        Router["serve.js:getServe()"]
    end
    
    subgraph AIServices["AI Service Implementations"]
        ChatGPT["OpenAI/ChatGPT"]
        Deepseek["Deepseek"]
        Kimi["Kimi"]
        Xunfei["Xunfei"]
        DeepseekFree["Deepseek Free"]
        AI302["302AI"]
        Dify["Dify"]
        Ollama["Ollama"]
        Tongyi["Tongyi Qianwen"]
        Claude["Claude"]
    end
    
    Router -->|"serviceType='ChatGPT'"| ChatGPT
    Router -->|"serviceType='deepseek'"| Deepseek
    Router -->|"serviceType='Kimi'"| Kimi
    Router -->|"serviceType='Xunfei'"| Xunfei
    Router -->|"serviceType='deepseek-free'"| DeepseekFree
    Router -->|"serviceType='302AI'"| AI302
    Router -->|"serviceType='dify'"| Dify
    Router -->|"serviceType='ollama'"| Ollama
    Router -->|"serviceType='tongyi'"| Tongyi
    Router -->|"serviceType='claude'"| Claude
    
    ChatGPT --> OpenAIAPI["OpenAI API"]
    Deepseek --> DeepseekAPI["Deepseek API"]
    Kimi --> KimiAPI["Kimi API"]
    Xunfei --> XunfeiAPI["Xunfei API"]
    DeepseekFree --> DeepseekFreeAPI["Deepseek Free API"]
    AI302 --> AI302API["302AI API"]
    Dify --> DifyAPI["Dify API"]
    Ollama --> OllamaAPI["Ollama API"]
    Tongyi --> TongyiAPI["Tongyi API"]
    Claude --> ClaudeAPI["Claude API"]
```

The AI service architecture uses a central routing function `getServe()` in `serve.js` that selects the appropriate AI service implementation based on the provided `serviceType`. Each service implementation handles communication with its respective external API. For detailed information on each integration, see [AI Service Integration](#6).

Sources: [README.md:25-128]()

### Supported AI Services

| Service | Description | API Documentation | Environment Variables |
|---------|-------------|-------------------|----------------------|
| Deepseek | LLM service by Deepseek | [Deepseek Platform](https://platform.deepseek.com/usage) | `DEEPSEEK_FREE_TOKEN` |
| ChatGPT | OpenAI's language model | [OpenAI Platform](https://platform.openai.com/settings/organization/api-keys) | `OPENAI_API_KEY` |
| Tongyi Qianwen | Alibaba Cloud's AI service | [Alibaba Cloud](https://dashscope.aliyuncs.com/compatible-mode/v1) | `TONGYI_API_KEY`, `TONGYI_URL`, `TONGYI_MODEL` |
| Xunfei | iFLYTEK's language model | [Xunfei Console](https://console.xfyun.cn/services/bm35) | Xunfei-specific keys |
| Kimi | Moonshot AI's service | [Moonshot Platform](https://platform.moonshot.cn/console/api-keys) | Kimi-specific keys |
| Dify | AI application platform | [Dify.AI](https://dify.ai/) | `DIFY_API_KEY`, `DIFY_URL` |
| Ollama | Local AI service | Local deployment | `OLLAMA_URL`, `OLLAMA_MODEL`, `OLLAMA_SYSTEM_MESSAGE` |
| 302.AI | AI aggregation platform | [302.AI Dashboard](https://dash.302.ai/apis/list) | `_302AI_API_KEY`, `_302AI_MODEL` |
| Claude | Anthropic's AI assistant | [Anthropic Console](https://console.anthropic.com) | `CLAUDE_API_KEY`, `CLAUDE_API_VERSION`, `CLAUDE_MODEL`, `CLAUDE_SYSTEM` |

Sources: [README.md:25-128]()

## External Resources and References

### API and Development Resources

The project references several external API resources and platforms that can be used for development:

1. **gpt4free** - A repository providing access to GPT-4-like models: [GitHub Repository](https://github.com/xtekky/gpt4free)
2. **chatanywhere** - A platform offering free GPT API services: [GitHub Repository](https://github.com/chatanywhere/GPT_API_free)

Sources: [README.md:130-133]()

### Technical Framework References

The WeChat Bot is built upon two primary technical frameworks:

1. **OpenAI ChatGPT** - A language model based on the GPT architecture, designed for natural language processing and conversation. It remembers conversation context and generates responses based on pre-learned knowledge.

2. **Wechaty** - A Node.js library facilitating integration with WeChat to implement chatbot functionality. It provides a simplified interface for building applications that interact with WeChat users.

Related documentation:
- [OpenAI Documentation](https://openai.com/blog/chatgpt/)
- [Wechaty Documentation](https://wechaty.js.org/)
- [Wechaty Chatbot Examples](https://wechaty.js.org/docs/examples/chatbot/)
- [Wechaty Tutorials](https://wechaty.js.org/docs/tutorials/chatbot-tutorial/)

Sources: [RECORD.md:3-30]()

## Community References

### Contribution Process

**Title: Contribution Workflow**
```mermaid
graph LR
    subgraph ContributionProcess["GitHub Contribution Process"]
        Developer["Repository User"]
        Fork["Fork Repository"]
        Implement["Implement AI Service Integration"]
        PR["Submit Pull Request"]
        Review["Code Review"]
        Merge["Merge to Main Branch"]
    end
    
    Developer --> Fork
    Fork --> Implement
    Implement --> PR
    PR --> Review
    Review --> Merge
```

The project welcomes contributions, especially for integrating additional AI services. The README specifically encourages developers to submit PRs to connect more AI services and improve functionality.

Sources: [README.md:14-21]()

### Project Status and Recognition

The WeChat Bot project has gained significant recognition in the developer community:

- Featured on GitHub Trending 27 times
- Reached the #1 position on GitHub Trending on February 13, 2023
- Has a growing community of contributors as displayed in the README

The project maintains a Star History Chart showing its growth over time.

Sources: [README.md:302-305]()

### Sponsors

The project lists 302.AI as a primary sponsor, an enterprise-level AI application platform that provides on-demand services with an open-source ecosystem.

Sources: [README.md:135-157]()

## Testing References

For testing the integration with AI services like DeepSeek Free, the project includes test files such as `src/deepseek-free/__test__.js`. These files provide examples of how to interact with the various AI services programmatically.

Sources: [src/deepseek-free/__test__.js:1-10]()