<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 5 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json.example](config.json.example)
- [docs/README.md](docs/README.md)
- [docs/README_ko.md](docs/README_ko.md)
- [docs/README_sp.md](docs/README_sp.md)
- [docs/plugins.json](docs/plugins.json)
- [docs/wiki/Recipient.md](docs/wiki/Recipient.md)
- [docs/wiki/V1.md](docs/wiki/V1.md)
- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)
- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)

</details>



This wiki page provides a comprehensive guide to configuring the revChatGPT library. It covers configuration options for both the V1 (reverse-engineered) and V3 (official API) implementations, including authentication methods, model selection, and other customization options. For information about specific API usage, refer to [API Modules](#3).

## Configuration File Structure and Location

The revChatGPT library uses a JSON configuration file for persistent settings. The file is located at:

- **Linux/macOS**: `$HOME/.config/revChatGPT/config.json`
- **Windows**: `%HOME%/.config/revChatGPT/config.json` (requires setting the `HOME` environment variable)

If the configuration file doesn't exist, the library will attempt to authenticate using environment variables or command-line arguments.

```mermaid
flowchart TD
    Start["Application Start"] --> CheckConfig{"Config File\nExists?"}
    CheckConfig -->|Yes| LoadConfig["Load Configuration\nfrom config.json"]
    CheckConfig -->|No| CheckEnv{"Environment\nVariables Set?"}
    CheckEnv -->|Yes| LoadEnv["Load Configuration\nfrom Environment"]
    CheckEnv -->|No| CheckCLI{"Command Line\nArguments?"}
    CheckCLI -->|Yes| LoadCLI["Load Configuration\nfrom CLI Arguments"]
    CheckCLI -->|No| PromptUser["Prompt User\nfor Credentials"]
    
    LoadConfig --> MergeConfig["Merge with Environment\nand CLI Arguments"]
    LoadEnv --> MergeConfig
    LoadCLI --> MergeConfig
    PromptUser --> MergeConfig
    
    MergeConfig --> ValidateConfig["Validate Configuration"]
    ValidateConfig --> InitClient["Initialize Client"]
```

Sources: [src/revChatGPT/V1.py:235-348](), [src/revChatGPT/V3.py:40-125](), [docs/README.md:20-88]()

## V1 API Configuration (Reverse-Engineered API)

The V1 API provides access to the ChatGPT interface through reverse engineering. This section details the configuration options for the V1 API.

### Authentication Methods

The V1 API supports two authentication methods:

1. **Email/Password Authentication**:
   ```json
   {
     "email": "your_email@example.com",
     "password": "your_password"
   }
   ```
   Note: This method does not work with Google/Microsoft accounts.

2. **Access Token Authentication**:
   ```json
   {
     "access_token": "<access_token>"
   }
   ```
   The access token can be obtained from: https://chat.openai.com/api/auth/session

### Connection and Proxy Settings

```json
{
  "proxy": "http://proxy.example.com:8080",
  "base_url": "https://your-custom-endpoint.com/"
}
```

- **proxy**: HTTP proxy URL for connections
- **base_url**: Custom API endpoint (defaults to `https://bypass.churchless.tech/`)

### Model Selection and Conversation Settings

```json
{
  "model": "gpt-4",
  "conversation_id": "UUID...",
  "parent_id": "UUID...",
  "disable_history": true
}
```

- **model**: Model to use (options include `gpt-4`, `gpt-4-browsing`, `text-davinci-002-render-sha`, `gpt-4-plugins`)
- **conversation_id**: UUID of conversation to continue
- **parent_id**: UUID of previous message to continue from
- **disable_history**: Whether to disable conversation history

### Plugin Configuration

```json
{
  "plugin_ids": ["plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51"],
  "unverified_plugin_domains": ["showme.redstarplugin.com"]
}
```

- **plugin_ids**: List of plugin IDs to enable (see [plugins.json](docs/plugins.json))
- **unverified_plugin_domains**: List of domains for unverified plugins

Sources: [src/revChatGPT/V1.py:233-274](), [docs/README.md:42-88](), [config.json.example:1-4]()

## V3 API Configuration (Official API)

The V3 API provides access to the official OpenAI ChatGPT API. This section details the configuration options for the V3 API.

### API Key Authentication

```json
{
  "api_key": "sk-..."
}
```

The API key can be obtained from: https://platform.openai.com/account/api-keys

### Model Selection and Response Parameters

```json
{
  "engine": "gpt-3.5-turbo",
  "temperature": 0.5,
  "top_p": 1.0,
  "presence_penalty": 0.0,
  "frequency_penalty": 0.0,
  "reply_count": 1,
  "max_tokens": 4000,
  "truncate_limit": 3500,
  "system_prompt": "You are ChatGPT, a large language model trained by OpenAI. Respond conversationally"
}
```

- **engine**: Model to use (options include `gpt-3.5-turbo`, `gpt-3.5-turbo-16k`, `gpt-4`, `gpt-4-32k`)
- **temperature**: Controls randomness (0.0 to 1.0)
- **top_p**: Controls diversity via nucleus sampling
- **presence_penalty**: Reduces repetition of topics
- **frequency_penalty**: Reduces repetition of specific tokens
- **reply_count**: Number of completions to generate
- **max_tokens**: Maximum tokens for responses
- **truncate_limit**: Limit for truncating conversation history
- **system_prompt**: Initial prompt to set chatbot behavior

### Connection Settings

```json
{
  "proxy": "http://proxy.example.com:8080",
  "timeout": 60
}
```

- **proxy**: HTTP proxy URL for connections
- **timeout**: Request timeout in seconds

Sources: [src/revChatGPT/V3.py:45-124](), [docs/README.md:162-203]()

## Configuration Flow Architecture

The following diagram illustrates how configuration is handled within the application:

```mermaid
flowchart TD
    User["User Input"] --> ConfigFile["config.json"]
    User --> EnvVars["Environment Variables"]
    User --> CLIArgs["Command Line Arguments"]
    
    ConfigFile --> Merger["Configuration Merger"]
    EnvVars --> Merger
    CLIArgs --> Merger
    
    Merger --> Validator["Configuration Validator"]
    Validator --> V1Config["V1 Configuration"]
    Validator --> V3Config["V3 Configuration"]
    
    V1Config --> V1Client["V1 Chatbot Client"]
    V3Config --> V3Client["V3 Chatbot Client"]
    
    V1Client --> ChatGPTWeb["ChatGPT Web Service"]
    V3Client --> OpenAIAPI["OpenAI Official API"]
```

Sources: [src/revChatGPT/V1.py:233-373](), [src/revChatGPT/V3.py:40-125]()

## Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant Config as "config.json"
    participant V1 as "V1 Chatbot"
    participant V3 as "V3 Chatbot"
    participant OpenAI as "OpenAI Service"
    
    User->>Config: Provides credentials
    
    alt V1 Access Token Auth
        Config->>V1: access_token
        V1->>V1: set_access_token()
        V1->>OpenAI: Authorization: Bearer token
    else V1 Email/Password Auth
        Config->>V1: email + password
        V1->>V1: login()
        V1->>OpenAI: Login Request
        OpenAI->>V1: access_token
        V1->>V1: set_access_token()
        V1->>V1: __cache_access_token()
    else V3 API Key Auth
        Config->>V3: api_key
        V3->>OpenAI: Authorization: Bearer api_key
    end
    
    OpenAI->>V1: Response
    OpenAI->>V3: Response
```

Sources: [src/revChatGPT/V1.py:350-517](), [src/revChatGPT/V3.py:182-246]()

## Environment Variables

revChatGPT supports several environment variables for configuration:

| Environment Variable | Description | Used By |
|----------------------|-------------|---------|
| `CHATGPT_BASE_URL` | Custom API endpoint for V1 | V1 |
| `HOME` or `USERPROFILE` | User home directory for config location | V1, V3 |
| `CAPTCHA_URL` | URL for captcha solving service | V1 |
| `GPT_ENGINE` | Default model for V3 | V3 |
| `API_URL` | Custom API endpoint for V3 | V3 |
| `MODEL_NAME` | Azure OpenAI model name | V3 |
| `SERVER_SIDE_ARKOSE` | Enable server-side Arkose generation | V1 |
| `NO_COLOR` | Disable colored output in CLI | V1, V3 |
| `all_proxy` or `ALL_PROXY` | Proxy settings | V3 |
| `GPT_CONFIG_PATH` | Custom config file path | V3 |

Sources: [src/revChatGPT/V1.py:120-152](), [src/revChatGPT/V3.py:95-108](), [src/revChatGPT/V3.py:655-661]()

## Command Line Configuration

The command-line interface provides options to override configuration settings:

### V1 CLI

The V1 CLI uses the configuration file or environment variables. There are no specific command-line arguments for configuration, but it provides interactive configuration through the CLI.

### V3 CLI

```
python -m revChatGPT.V3 [options]
```

Options:
- `--api_key API_KEY`: OpenAI API key
- `--temperature TEMPERATURE`: Temperature for response
- `--no_stream`: Disable streaming
- `--base_prompt BASE_PROMPT`: System prompt
- `--proxy PROXY`: Proxy address
- `--top_p TOP_P`: Top p for response
- `--reply_count REPLY_COUNT`: Number of replies
- `--enable_internet`: Allow ChatGPT to search
- `--config CONFIG`: Path to config file
- `--submit_key SUBMIT_KEY`: Custom submit key
- `--model MODEL`: Model selection
- `--truncate_limit TRUNCATE_LIMIT`: Truncation limit

Sources: [src/revChatGPT/V3.py:565-650](), [docs/README.md:164-203]()

## Configuration Examples

### Basic V1 Configuration with Access Token

```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6I...",
  "model": "gpt-4"
}
```

### V1 Configuration with Email and Plugins

```json
{
  "email": "your.email@example.com",
  "password": "your_password",
  "model": "gpt-4-plugins",
  "plugin_ids": ["plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51"],
  "proxy": "http://proxy.example.com:8080",
  "disable_history": true
}
```

### Basic V3 Configuration

```json
{
  "api_key": "sk-...",
  "engine": "gpt-4",
  "temperature": 0.7,
  "system_prompt": "You are an expert assistant that specializes in clear, concise explanations."
}
```

### Advanced V3 Configuration

```json
{
  "api_key": "sk-...",
  "engine": "gpt-4-32k",
  "temperature": 0.4,
  "top_p": 0.95,
  "presence_penalty": 0.1,
  "frequency_penalty": 0.2,
  "reply_count": 1,
  "max_tokens": 8000,
  "truncate_limit": 7500,
  "system_prompt": "You are a helpful assistant that specializes in programming and technical explanations.",
  "proxy": "http://proxy.example.com:8080",
  "timeout": 120
}
```

Sources: [docs/README.md:52-81](), [docs/README.md:159-195](), [src/revChatGPT/V1.py:253-260](), [src/revChatGPT/V3.py:63-82]()

## Cache and Session Management

The V1 implementation stores cached access tokens to avoid frequent re-authentication:

```mermaid
flowchart TD
    Start["Start"] --> CheckCreds{"Credentials\nProvided?"}
    
    CheckCreds -->|"Access Token"| SetToken["Set Access Token"]
    CheckCreds -->|"Email/Password"| CheckCache{"Cached Token\nExists?"}
    
    CheckCache -->|"Yes"| ValidateToken{"Token\nValid?"}
    CheckCache -->|"No"| Login["Log in with\nEmail/Password"]
    
    ValidateToken -->|"Yes"| SetToken
    ValidateToken -->|"No"| Login
    
    Login --> GetToken["Get Access Token"]
    GetToken --> CacheToken["Cache Access Token"]
    CacheToken --> SetToken
    
    SetToken --> Done["Done"]
```

Cache location:
- **Linux/macOS**: `$HOME/.config/revChatGPT/cache.json`
- **Windows**: `%HOME%/.config/revChatGPT/cache.json`

The cache structure:
```json
{
  "access_tokens": {
    "user@example.com": "eyJhbGciOiJSUzI1NiIsInR5cCI6I..."
  }
}
```

Sources: [src/revChatGPT/V1.py:374-500]()

## Configuration Validation and Error Handling

Both V1 and V3 implementations validate configuration parameters and provide appropriate error messages:

| Error Type | Description | Error Code |
|------------|-------------|------------|
| INVALID_ACCESS_TOKEN_ERROR | Invalid access token format | 4 |
| EXPIRED_ACCESS_TOKEN_ERROR | Access token has expired | 5 |
| AUTHENTICATION_ERROR | Missing or incorrect credentials | User error |
| API_CONNECTION_ERROR | Connection to API failed | Server error |
| ACTION_REFUSE_ERROR | System prompt too long or other limits | User error |

Sources: [src/revChatGPT/V1.py:425-461](), [src/revChatGPT/V3.py:124-124](), [src/revChatGPT/V3.py:244-245]()

---

