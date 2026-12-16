<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 2 Installation and Setup · fetched 2026-11-19 -->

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

