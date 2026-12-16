<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 8 Troubleshooting · fetched 2026-11-19 -->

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

