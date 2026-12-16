<!-- source: DeepWiki mcp.deepwiki.com · repo fuergaosi233/wechat-chatgpt · page 3 Configuration · fetched 2026-11-19 -->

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

