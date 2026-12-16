<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 3 Configuration · fetched 2026-11-19 -->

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

