# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/README_ko.md](docs/README_ko.md)
- [docs/plugins.json](docs/plugins.json)
- [docs/wiki/V1.md](docs/wiki/V1.md)
- [setup.py](setup.py)
- [src/revChatGPT/__init__.py](src/revChatGPT/__init__.py)
- [src/revChatGPT/__main__.py](src/revChatGPT/__main__.py)
- [src/revChatGPT/version.py](src/revChatGPT/version.py)

</details>



The revChatGPT package is a comprehensive implementation of interfaces for OpenAI's ChatGPT, offering both reverse-engineered access to the web interface (V1) and a wrapper for the official API (V3). The library allows users to interact with ChatGPT through command-line interfaces or programmatically via Python APIs. For information on installation and setup, see [Installation and Setup](#2).

Sources: [docs/README.md:9-9](), [setup.py:18-20]()

## System Architecture

### Core Components Diagram

```mermaid
graph TB
    User["User/Developer"] --> CLI["Command Line Interface"]
    User --> API["Developer API"]
    
    CLI --> V1CLI["V1 CLI Interface"]
    CLI --> V3CLI["V3 CLI Interface"]
    
    API --> V1Chatbot["V1 Chatbot Class"]
    API --> V3Chatbot["V3 Chatbot Class"]
    
    V1CLI --> V1Chatbot
    V3CLI --> V3Chatbot
    
    V1Chatbot --> CloudflareProxy["Cloudflare Bypass Proxy"]
    V1Chatbot --> PluginSystem["Plugin System"]
    
    CloudflareProxy --> ChatGPTWeb["OpenAI ChatGPT Web Service"]
    V3Chatbot --> OfficialAPI["OpenAI Official API"]
    PluginSystem --> ChatGPTWeb
    
    ConfigFile["config.json"] --> V1Chatbot
    ConfigFile --> V3Chatbot
    
    Utilities["Utils Module"] --> V1Chatbot
    Utilities --> V3Chatbot
```

The above diagram illustrates the primary components of the revChatGPT system. Users can interact with the system through either the command-line interface or programmatically via the developer API. The system provides two main implementations:

1. **V1 (Reverse-Engineered)**: Interfaces with ChatGPT's web interface, requires circumventing Cloudflare protection, and supports a plugin system.
2. **V3 (Official API)**: A structured wrapper around OpenAI's official ChatGPT API.

Both implementations can be configured via configuration files and utilize shared utility functions.

Sources: [src/revChatGPT/__main__.py:15-61](), [docs/README.md:28-204]()

### API Version Comparison

```mermaid
classDiagram
    class V1Chatbot {
        +config: dict
        +conversation_id: str
        +parent_id: str
        +ask(prompt) Generator
        +continue_write() Generator
        +get_conversations()
        +reset_chat()
        +get_plugins()
        +install_plugin()
    }
    
    class AsyncV1Chatbot {
        +config: dict
        +ask(prompt) AsyncGenerator
        +continue_write() AsyncGenerator
        +get_conversations()
    }
    
    class V3Chatbot {
        +api_key: str
        +engine: str
        +conversation: dict
        +ask(prompt) str
        +ask_stream(prompt) Generator
        +ask_async(prompt) str
        +ask_stream_async(prompt) AsyncGenerator
        +reset()
        +rollback()
    }
    
    V1Chatbot <|-- AsyncV1Chatbot
```

This diagram compares the key features and methods of the V1 and V3 Chatbot classes. The V1 implementation focuses on reverse-engineered web access with features for conversation management and plugin support. It provides both synchronous and asynchronous implementations. The V3 implementation offers a structured wrapper around the official API with methods for streaming responses and asynchronous operation.

Sources: [docs/wiki/V1.md:84-606](), [docs/README.md:198-215]()

## Authentication Flow

```mermaid
flowchart TD
    Start["User Starts revChatGPT"] --> ConfigCheck{"Config Available?"}
    
    ConfigCheck -->|"Yes"| AuthMethod{"Authentication Method"}
    ConfigCheck -->|"No"| PromptCreds["Prompt for Credentials"]
    PromptCreds --> AuthMethod
    
    AuthMethod -->|"Access Token"| V1AccessToken["V1 with Access Token"]
    AuthMethod -->|"Email/Password"| V1EmailPass["V1 with Email/Password"]
    AuthMethod -->|"API Key"| V3APIKey["V3 with API Key"]
    
    V1AccessToken --> CaptchaCheck{"Needs Captcha?"}
    V1EmailPass --> LoginProcess["Login to OpenAI"]
    LoginProcess --> CaptchaCheck
    
    CaptchaCheck -->|"Yes"| CaptchaSolver["get_arkose_token()"]
    CaptchaCheck -->|"No"| ContinueAPI["Continue to API"]
    CaptchaSolver --> ContinueAPI
    
    V3APIKey --> DirectAPI["Direct API Access"]
    
    ContinueAPI --> ChatGPTService["ChatGPT Web Service"]
    DirectAPI --> OpenAIAPI["OpenAI API"]
```

The authentication flow in revChatGPT varies depending on the API version used. V1 supports authentication via access token or email/password, with potential captcha solving requirements. V3 requires an API key for direct access to OpenAI's official API.

Sources: [docs/README.md:39-63](), [docs/README.md:157-157](), [docs/wiki/V1.md:66-76]()

## Message Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant CommandLine as "__main__.py main()"
    participant ChatbotClass as "V1.Chatbot/V3.Chatbot"
    participant OpenAIService as "OpenAI Service"
    
    User->>CommandLine: Enter prompt
    CommandLine->>ChatbotClass: ask(prompt)
    
    alt V1 Pipeline
        ChatbotClass->>ChatbotClass: Format message
        ChatbotClass->>ChatbotClass: Check for plugins
        ChatbotClass->>OpenAIService: post_messages()
        OpenAIService-->>ChatbotClass: Stream response chunks
        loop For each chunk
            ChatbotClass-->>CommandLine: Yield processed chunk
            CommandLine-->>User: Display chunk
        end
    else V3 Pipeline
        ChatbotClass->>ChatbotClass: add_to_conversation()
        ChatbotClass->>ChatbotClass: __truncate_conversation()
        ChatbotClass->>OpenAIService: POST to /v1/chat/completions
        OpenAIService-->>ChatbotClass: Stream response chunks
        loop For each chunk
            ChatbotClass-->>CommandLine: Yield content
            CommandLine-->>User: Display content
        end
        ChatbotClass->>ChatbotClass: add_to_conversation(response)
    end
```

This sequence diagram illustrates the message processing pipeline for both API versions. The V1 pipeline formats messages, checks for plugins, and posts messages to the ChatGPT web service. The V3 pipeline manages the conversation context, truncates if necessary, and communicates with the official API.

Sources: [docs/wiki/V1.md:157-194](), [docs/README.md:202-214]()

## Package Structure

```mermaid
graph TD
    Package["revChatGPT Package"] --> V1Module["V1.py: Reverse-engineered API"]
    Package --> V3Module["V3.py: Official API wrapper"]
    Package --> MainModule["__main__.py: CLI entry point"]
    Package --> InitModule["__init__.py: Package initialization"]
    Package --> VersionModule["version.py: Version definition"]
    Package --> UtilsModule["utils.py: Utility functions"]
    Package --> TypingsModule["typings.py: Error types"]
    
    MainModule --> V1Module
    MainModule --> V3Module
    InitModule --> VersionModule
    
    V1Module --> UtilsModule
    V3Module --> UtilsModule
    V1Module --> TypingsModule
    V3Module --> TypingsModule
```

The revChatGPT package is organized into several key modules:
- **V1.py**: Implements the reverse-engineered API for accessing ChatGPT's web interface
- **V3.py**: Provides a wrapper around OpenAI's official API
- **__main__.py**: Contains the command-line interface entry point
- **utils.py**: Contains shared utility functions
- **typings.py**: Defines custom exception types
- **version.py**: Defines the package version

Sources: [src/revChatGPT/__init__.py:1-37](), [src/revChatGPT/version.py:1-1](), [src/revChatGPT/__main__.py:1-65]()

## Features and Capabilities

| Feature | V1 (Reverse-Engineered) | V3 (Official API) |
|---------|-------------------------|-------------------|
| Authentication | Email/Password, Access Token | API Key |
| Conversation Management | ✓ | ✓ |
| Streaming Responses | ✓ | ✓ |
| Asynchronous API | ✓ | ✓ |
| Plugin Support | ✓ | ✗ |
| History Retrieval | ✓ | ✗ |
| Model Selection | ✓ | ✓ |
| Free Usage | ✓ | ✗ (Paid API) |
| Rate Limits | 50 req/hour per account | Depends on OpenAI subscription |

The V1 API provides more features as it's a complete reverse-engineering of the ChatGPT web interface, including plugin support and history management. However, it may be less stable due to its reliance on undocumented internals. The V3 API offers a more reliable experience through the official API but requires payment.

Sources: [docs/README.md:28-204](), [docs/wiki/V1.md:84-695]()

## Command Line Usage

The package provides command-line interfaces for both API versions:

```bash
# For V1 (Reverse-engineered API)
python -m revChatGPT.V1

# For V3 (Official API)
python -m revChatGPT.V3 --api_key <your_api_key>
```

In both interfaces, you can type `!help` to see available commands. The CLI supports multi-line inputs, and you can press `Esc` followed by `Enter` to send a message.

Sources: [docs/README.md:93-101](), [docs/README.md:163-195](), [src/revChatGPT/__main__.py:15-61]()

## Developer API Examples

### V1 (Reverse-engineered) Example

```python
from revChatGPT.V1 import Chatbot

chatbot = Chatbot(config={
  "access_token": "<your_access_token>"
})

# Streaming response
for data in chatbot.ask("Hello world"):
    print(data["message"], end="", flush=True)

# Complete response
response = ""
for data in chatbot.ask("How are you?"):
    response = data["message"]
print(response)
```

### V3 (Official API) Example

```python
from revChatGPT.V3 import Chatbot

chatbot = Chatbot(api_key="<your_api_key>")

# Single response
response = chatbot.ask("Hello world")
print(response)

# Streaming response
for data in chatbot.ask_stream("How are you?"):
    print(data, end="", flush=True)
```

Sources: [docs/README.md:112-136](), [docs/README.md:202-214]()

## System Requirements and Dependencies

The package requires:
- Python 3.9 or newer (Python 3.11+ recommended)
- Dependencies:
  - OpenAIAuth>=3.0.0
  - requests[socks]
  - httpx[socks]
  - prompt-toolkit
  - tiktoken>=0.3.0
  - openai
  - rich

Sources: [setup.py:35-43](), [docs/README.md:21-22]()

## Version Information

The current version of revChatGPT is 6.8.6 (as of the last update to the repository).

The project is maintained by Antonio Cheong and other contributors and is licensed under the GNU General Public License v2.0.

Sources: [src/revChatGPT/version.py:1-1](), [setup.py:28-30]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [config.json.example](config.json.example)
- [docs/README_sp.md](docs/README_sp.md)
- [docs/wiki/Recipient.md](docs/wiki/Recipient.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide explains how to install, configure, and set up the revChatGPT library, which provides programmatic access to ChatGPT through both the reverse-engineered (V1) and official (V3) APIs. For information about using the API modules once installed, see [API Modules](#3).

## System Requirements

- Python 3.9 or newer (Python 3.11+ recommended)
- pip package manager
- Internet connection
- OpenAI account (for authentication)

Sources: [setup.py:44-53]()

## Installation Methods

### Installation via pip (Recommended)

```bash
python -m pip install --upgrade revChatGPT
```

This method automatically handles all dependencies and is the most straightforward approach.

### Installation from Source

```bash
git clone https://github.com/acheong08/ChatGPT.git
cd ChatGPT
pip install -e .
```

This method is useful for development or if you want the latest unreleased changes.

Sources: [setup.py:17-54](), [docs/README_sp.md:23-25]()

## Installation Flow

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Python Version Check"}
    B -->|"< Python 3.9"| C["Error: Update Python"]
    B -->|"≥ Python 3.9"| D["Choose Installation Method"]
    
    D -->|"Via pip"| E["pip install --upgrade revChatGPT\n(Runs setup.py)"]
    D -->|"From source"| F["Clone GitHub repository"]
    F --> G["cd ChatGPT"]
    G --> H["pip install -e .\n(Runs setup.py)"]
    
    E --> I["Installation Complete"]
    H --> I
    
    I --> J["Package Structure"]
    J --> V1["revChatGPT.V1\n(Reverse-engineered API)"]
    J --> V3["revChatGPT.V3\n(Official API)"]
```

Sources: [setup.py:17-54](), [requirements.txt:1-7]()

## Dependencies

The following dependencies will be automatically installed:

| Dependency | Purpose |
|------------|---------|
| OpenAIAuth>=3.0.0 | Authentication with OpenAI's services |
| requests[socks] | HTTP requests with proxy support |
| httpx[socks] | Async HTTP requests with proxy support |
| prompt-toolkit | CLI interface |
| tiktoken>=0.3.0 | Token counting for API interactions |
| openai | Official OpenAI API client |
| rich | Enhanced terminal output |

Sources: [setup.py:35-43](), [requirements.txt:1-7]()

## Configuration Setup

revChatGPT requires different configuration based on which API version you want to use.

### Configuration Architecture

```mermaid
flowchart TD
    A["Configuration Setup"] --> B{"Choose API Version"}
    
    B -->|"V1 (Reverse-engineered)"| C["Create config.json file in\n$HOME/.config/revChatGPT/"]
    B -->|"V3 (Official API)"| D["Obtain API key from\nOpenAI platform"]
    
    C --> E{"Authentication Method"}
    E -->|"Method 1"| F["Access Token\n(Recommended)"]
    E -->|"Method 2"| G["Email/Password\n(Limited support)"]
    
    F --> H["JSON with access_token"]
    G --> I["JSON with email & password"]
    
    D --> J["Command Line Usage\n--api_key parameter"]
    D --> K["Code Usage\napi_key parameter in constructor"]
    
    H --> L["V1.Chatbot class\ninstantiated with config"]
    I --> L
    J --> M["V3.Chatbot class\ninstantiated with api_key"]
    K --> M
```

Sources: [config.json.example:1-4](), [docs/README_sp.md:57-85](), [docs/README_sp.md:167-203]()

### V1 API Configuration (Reverse-Engineered)

Create a JSON configuration file at:
- Linux/macOS: `~/.config/revChatGPT/config.json`
- Windows: `%HOME%\.config\revChatGPT\config.json`

#### Authentication Options

1. **Access Token (Recommended)**
```json
{
  "access_token": "<access_token>"
}
```
Get your access token from: https://chat.openai.com/api/auth/session

2. **Email/Password (Limited Support)**
```json
{
  "email": "<email>",
  "password": "<password>"
}
```
Note: This method may not work for free users or accounts with Google/Microsoft login.

#### Optional Parameters

```json
{
  "conversation_id": "<UUID>",
  "parent_id": "<UUID>",
  "proxy": "<proxy_url>",
  "paid": false,
  "collect_analytics": true,
  "model": "gpt-4"
}
```

Sources: [config.json.example:1-4](), [docs/README_sp.md:57-88]()

### V3 API Configuration (Official API)

The V3 API requires an API key from the OpenAI platform.

1. Get your API key from: https://platform.openai.com/account/api-keys

2. Use it in one of these ways:
   - CLI: `python -m revChatGPT.V3 --api_key <api_key>`
   - Code: `from revChatGPT.V3 import Chatbot; chatbot = Chatbot(api_key="<api_key>")`

Additional V3 configuration options:
```
--temperature TEMPERATURE   Temperature for response
--no_stream                 Disable streaming
--base_prompt BASE_PROMPT   Base prompt for chatbot
--proxy PROXY               Proxy address
--top_p TOP_P               Top p for response
--reply_count REPLY_COUNT   Number of replies for each message
--enable_internet           Allow ChatGPT to search the Internet
--model {gpt-3.5-turbo,gpt-4,gpt-4-32k}
```

Sources: [docs/README_sp.md:167-203]()

## Verification and Basic Usage

### V1 API Basic Usage

Command line interface:
```bash
python -m revChatGPT.V1
```

Python API usage:
```python
from revChatGPT.V1 import Chatbot
chatbot = Chatbot(config={"access_token": "<access_token>"})
for data in chatbot.ask("Hello world"):
    print(data["message"], end="", flush=True)
```

### V3 API Basic Usage

Command line interface:
```bash
python -m revChatGPT.V3 --api_key <api_key>
```

Python API usage:
```python
from revChatGPT.V3 import Chatbot
chatbot = Chatbot(api_key="<api_key>")
response = chatbot.ask("Hello world")
print(response)
```

Sources: [docs/README_sp.md:97-103](), [docs/README_sp.md:115-146](), [docs/README_sp.md:168-172](), [docs/README_sp.md:207-221]()

## Runtime Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant V1 as "V1.Chatbot"
    participant V3 as "V3.Chatbot"
    participant OpenAI as "OpenAI Services"
    
    User->>CLI: "Run python -m revChatGPT.V1/V3"
    
    alt V1 API
        CLI->>V1: "Create instance"
        V1->>V1: "Load config.json"
        V1->>OpenAI: "Authenticate via reverse-engineered API"
        V1->>User: "Prompt for input"
        User->>V1: "Send prompt"
        V1->>OpenAI: "Forward to ChatGPT service"
        OpenAI-->>V1: "Stream response chunks"
        loop For each chunk
            V1-->>User: "Display chunk"
        end
    else V3 API
        CLI->>V3: "Create instance with API key"
        V3->>OpenAI: "Authenticate via official API"
        V3->>User: "Prompt for input"
        User->>V3: "Send prompt"
        V3->>OpenAI: "Call chat completions API"
        alt Streaming enabled
            OpenAI-->>V3: "Stream response chunks"
            loop For each chunk
                V3-->>User: "Display chunk"
            end
        else Streaming disabled
            OpenAI-->>V3: "Return complete response"
            V3-->>User: "Display full response"
        end
    end
```

Sources: [docs/README_sp.md:97-146](), [docs/README_sp.md:168-221]()

## Windows Configuration Note

If using Windows, you'll need to create an environment variable named `HOME` and set it to your user profile directory for the script to locate the config.json file.

```
set HOME=%USERPROFILE%
```

Sources: [docs/README_sp.md:90-91]()

## Troubleshooting Common Issues

### Python Version Error

**Symptom**: Error message about incompatible Python version  
**Solution**: Ensure you're using Python 3.9 or newer (`python --version`)

### Configuration Not Found

**Symptom**: Error about missing configuration  
**Solution**: 
- Verify config.json exists in the correct location
- For Windows, ensure the HOME environment variable is set
- Check file permissions

### Authentication Failures

**Symptom**: "Invalid authentication" errors  
**Solution**:
- For V1: Ensure your access token is current (they expire)
- For V3: Verify your API key is correct and has sufficient credits
- If using email/password, check if your account requires additional verification

### Dependency Issues

**Symptom**: Import errors for dependencies  
**Solution**: Run `pip install --upgrade revChatGPT` to ensure all dependencies are up to date

Sources: [setup.py:35-53](), [docs/README_sp.md:90-91]()

## Next Steps

After installation and configuration:
- For detailed usage of V1 API, see [V1 API Documentation](#3.1)
- For detailed usage of V3 API, see [V3 API Documentation](#3.2)
- For command line interface guidance, see [Command Line Interface](#4)

---

# Page: API Modules

# API Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/README_ko.md](docs/README_ko.md)
- [docs/plugins.json](docs/plugins.json)
- [docs/wiki/V1.md](docs/wiki/V1.md)
- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)
- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)

</details>



This page provides an overview of the available API modules in the revChatGPT package, comparing the V1 (reverse-engineered) and V3 (official) APIs at a high level. Understanding the differences between these APIs will help you choose the appropriate one for your specific requirements.

For detailed information about each API:
- For comprehensive V1 API documentation, see [V1 API (Reverse-Engineered)](#3.1)
- For comprehensive V3 API documentation, see [V3 API (Official API Wrapper)](#3.2)
- For V1 authentication details, see [Authentication in V1](#3.1.1)
- For V3 conversation management, see [Conversation Management in V3](#3.2.1)

Sources: [src/revChatGPT/V1.py:1-10](), [src/revChatGPT/V3.py:1-10]()

## API Modules Comparison

The revChatGPT package provides two distinct API modules, each offering different capabilities and integration methods:

| Feature | V1 API | V3 API |
|---------|--------|--------|
| Implementation | Reverse-engineered ChatGPT web interface | Official OpenAI API wrapper |
| Authentication | Email/password or access token | API key |
| Cost | Free (with ChatGPT account) | Paid (OpenAI API billing) |
| Base URL | Configurable (default: proxy server) | OpenAI API endpoint |
| Available Models | Various ChatGPT models including plugins | GPT-3.5-turbo, GPT-4, GPT-4-32k, etc. |
| Conversation Management | Extensive (history, titles, sharing) | Basic (multiple conversations, reset, rollback) |
| Plugin Support | Yes | No |
| Async Support | Yes (AsyncChatbot class) | Yes (async methods) |
| Streaming | Yes | Yes |
| Rate Limits | 5 requests/10s (proxy), 50 requests/hour (account) | Based on OpenAI API limits |
| Stability | May break with ChatGPT updates | More stable (official API) |

Sources: [src/revChatGPT/V1.py:234-268](), [src/revChatGPT/V3.py:40-63](), [docs/README.md:28-206]()

## Architecture Overview

API Modules Architecture

```mermaid
graph TB
    User["User Code"] --> V1["V1.Chatbot"]
    User --> V3["V3.Chatbot"]
    
    V1 -- "Reverse-engineered<br>web interface" --> Proxy["Cloudflare Bypass Proxy<br>(bypass.churchless.tech)"]
    Proxy --> ChatGPT["ChatGPT Web Interface"]
    
    V3 -- "Official API<br>with key" --> OpenAIAPI["OpenAI API<br>(api.openai.com)"]
    
    subgraph "Code Classes"
        V1 -.- V1Async["V1.AsyncChatbot"]
        V3 -.- V3CLI["V3.ChatbotCLI"]
    end
```

Sources: [src/revChatGPT/V1.py:120-121](), [src/revChatGPT/V3.py:40-63](), [src/revChatGPT/V1.py:466-472](), [src/revChatGPT/V3.py:465-486]()

## V1 API (Reverse-Engineered)

The V1 API provides access to ChatGPT through a reverse-engineered approach, using a Cloudflare bypass proxy to interact with the ChatGPT web interface. This allows access to many features unavailable in the official API, such as plugins.

V1 Chatbot Class Structure

```mermaid
classDiagram
    class Chatbot {
        +config: dict
        +conversation_id: str
        +parent_id: str
        +session: requests.Session
        +conversation_mapping: dict
        +__init__(config, conversation_id, parent_id, etc)
        +set_access_token(access_token)
        +login()
        +__send_request(data) Generator
        +post_messages(messages) Generator
        +ask(prompt) Generator
        +continue_write() Generator
        +get_conversations()
        +get_msg_history(convo_id)
        +reset_chat()
        +get_plugins()
        +install_plugin(plugin_id)
    }
    
    class AsyncChatbot {
        +__init__(config, conversation_id, parent_id, etc)
        +post_messages(messages) AsyncGenerator
        +ask(prompt) AsyncGenerator
        +continue_write() AsyncGenerator
        +get_conversations()
        +get_msg_history(convo_id)
    }
    
    Chatbot <|-- AsyncChatbot
```

Sources: [src/revChatGPT/V1.py:234-349](), [src/revChatGPT/V1.py:466-706]()

### Key Features of V1 API

1. **Multiple Authentication Methods**: 
   - Email/password authentication
   - Access token authentication
   - Token caching for persistence

2. **Conversation Management**:
   - Create, retrieve, list, and delete conversations
   - Generate titles for conversations
   - Share conversations with others

3. **Plugin Support**:
   - Get available plugins
   - Install and use plugins with conversations
   - Support for verified and unverified plugins

4. **Streaming Responses**:
   - Real-time streaming of responses
   - Support for continuing responses (`continue_write`)

Sources: [src/revChatGPT/V1.py:350-517](), [src/revChatGPT/V1.py:731-781](), [src/revChatGPT/V1.py:895-1075]()

## V3 API (Official API Wrapper)

The V3 API is a wrapper around OpenAI's official ChatGPT API, providing a simple interface for interacting with the API while handling token management and conversation context.

V3 Chatbot Class Structure

```mermaid
classDiagram
    class Chatbot {
        +api_key: str
        +engine: str
        +system_prompt: str
        +max_tokens: int
        +truncate_limit: int
        +temperature: float
        +conversation: dict
        +session: requests.Session
        +aclient: httpx.AsyncClient
        +__init__(api_key, engine, etc)
        +add_to_conversation(message, role, convo_id)
        +__truncate_conversation(convo_id)
        +get_token_count(convo_id)
        +get_max_tokens(convo_id)
        +ask_stream(prompt, role, convo_id) Generator
        +ask_stream_async(prompt, role, convo_id) AsyncGenerator
        +ask(prompt, role, convo_id) str
        +ask_async(prompt, role, convo_id) str
        +rollback(n, convo_id)
        +reset(convo_id, system_prompt)
    }
    
    class ChatbotCLI {
        +print_config(convo_id)
        +print_help()
        +handle_commands(prompt, convo_id)
    }
    
    Chatbot <|-- ChatbotCLI
```

Sources: [src/revChatGPT/V3.py:40-463](), [src/revChatGPT/V3.py:465-562]()

### Key Features of V3 API

1. **Simple API Key Authentication**:
   - Single authentication method using OpenAI API key

2. **Model Selection**:
   - Support for various GPT models (gpt-3.5-turbo, gpt-4, etc.)
   - Automatic token limit adjustment based on selected model

3. **Token Management**:
   - Automatic token counting and tracking
   - Conversation truncation based on token limits
   - Efficient context window utilization

4. **Multiple Conversation Support**:
   - Track multiple conversations via conversation IDs
   - Rollback functionality to undo messages
   - Reset conversations while preserving system prompt

5. **Streaming and Async Support**:
   - Stream responses in real-time
   - Asynchronous versions of all methods

Sources: [src/revChatGPT/V3.py:126-181](), [src/revChatGPT/V3.py:182-269](), [src/revChatGPT/V3.py:371-407]()

## Request Processing Flows

### V1 Request Processing Flow

```mermaid
flowchart TD
    Start["Start Request"] --> CheckConvo{"conversation_id<br>exists?"}
    CheckConvo -->|"Yes"| GetParent["Get parent_id from<br>conversation_mapping"]
    CheckConvo -->|"No"| NewID["Generate new UUID<br>for parent_id"]
    
    GetParent --> FormatMsg["Format message with<br>prompt, IDs, model"]
    NewID --> FormatMsg
    
    FormatMsg --> CheckGPT4{"Using GPT-4?"}
    CheckGPT4 -->|"Yes"| GetArkose["Get Arkose token"]
    CheckGPT4 -->|"No"| SendReq["Send request to<br>proxy server"]
    GetArkose --> SendReq
    
    SendReq --> ProcessStream["Process streaming<br>response"]
    ProcessStream --> YieldResults["Yield results<br>incrementally"]
    YieldResults --> UpdateIDs["Update conversation_id<br>and parent_id"]
    UpdateIDs --> CheckContinue{"Auto continue?"}
    CheckContinue -->|"Yes"| ContinueWrite["Continue generating<br>with continue_write()"]
    CheckContinue -->|"No"| End["End request"]
    ContinueWrite --> End
```

Sources: [src/revChatGPT/V1.py:519-636](), [src/revChatGPT/V1.py:731-781]()

### V3 Request Processing Flow

```mermaid
flowchart TD
    Start["Start Request"] --> CheckConvo{"conversation_id<br>exists?"}
    CheckConvo -->|"Yes"| AddMsg["Add user message<br>to conversation"]
    CheckConvo -->|"No"| CreateConvo["Create new conversation<br>with system prompt"]
    
    CreateConvo --> AddMsg
    AddMsg --> CheckTokens["Check token count"]
    CheckTokens --> Truncate{"Need truncation?"}
    
    Truncate -->|"Yes"| DoTruncate["Truncate conversation<br>by removing old messages"]
    Truncate -->|"No"| PrepareReq["Prepare request with<br>conversation history"]
    DoTruncate --> PrepareReq
    
    PrepareReq --> SendReq["Send request to<br>OpenAI API"]
    SendReq --> StreamResponse{"Streaming?"}
    StreamResponse -->|"Yes"| ProcessStream["Process streaming<br>response"]
    StreamResponse -->|"No"| WaitFull["Wait for full<br>response"]
    
    ProcessStream --> YieldChunks["Yield content<br>chunks"]
    WaitFull --> ReturnFull["Return full<br>response"]
    
    YieldChunks --> AddResponse["Add assistant response<br>to conversation"]
    ReturnFull --> AddResponse
    AddResponse --> End["End request"]
```

Sources: [src/revChatGPT/V3.py:182-269](), [src/revChatGPT/V3.py:371-392]()

## Usage Examples

Both APIs provide similar functionality but with different approaches. Here are basic examples for each:

### V1 API Basic Usage

```python
from revChatGPT.V1 import Chatbot

# Initialize with access token
chatbot = Chatbot(config={"access_token": "<access_token>"})

# Streaming example
print("Chatbot: ", end="")
for data in chatbot.ask("Hello world"):
    print(data["message"][len(prev_text):], end="", flush=True)
    prev_text = data["message"]
print()

# Single response example
response = ""
for data in chatbot.ask("How many beaches does Portugal have?"):
    response = data["message"]
print(response)
```

Sources: [docs/README.md:106-142]()

### V3 API Basic Usage

```python
from revChatGPT.V3 import Chatbot

# Initialize with API key
chatbot = Chatbot(api_key="<api_key>")

# Basic non-streaming example
response = chatbot.ask("Hello world")
print(response)

# Streaming example
print("Chatbot: ", end="")
for data in chatbot.ask_stream("Hello world"):
    print(data, end="", flush=True)
print()

# Async streaming example
async for data in chatbot.ask_stream_async("Hello world"):
    print(data, end="", flush=True)
```

Sources: [docs/README.md:186-214]()

## Authentication Comparison

### V1 Authentication Methods

```mermaid
flowchart TD
    Start["Start Authentication"] --> Config{"Config has<br>access_token?"}
    Config -->|"Yes"| SetToken["Set access_token<br>in session headers"]
    Config -->|"No"| EmailPass{"Config has<br>email/password?"}
    
    EmailPass -->|"Yes"| CachedToken{"Cached token<br>available?"}
    EmailPass -->|"No"| AuthError["Authentication Error:<br>Insufficient credentials"]
    
    CachedToken -->|"Yes"| ValidToken{"Token valid/not<br>expired?"}
    CachedToken -->|"No"| Login["Login with<br>email/password"]
    
    ValidToken -->|"Yes"| SetCachedToken["Set cached token<br>in session headers"]
    ValidToken -->|"No"| Login
    
    Login --> GetToken["Get new access_token<br>from OpenAI Auth"]
    GetToken --> SetNewToken["Set new token<br>in session headers"]
    SetNewToken --> CacheToken["Cache token for<br>future use"]
    
    SetToken --> End["Authentication<br>Complete"]
    SetCachedToken --> End
    CacheToken --> End
```

Sources: [src/revChatGPT/V1.py:350-373](), [src/revChatGPT/V1.py:397-463](), [src/revChatGPT/V1.py:502-517]()

### V3 Authentication

```mermaid
flowchart TD
    Start["Start Authentication"] --> ApiKey{"API key<br>provided?"}
    ApiKey -->|"Yes"| StoreKey["Store API key for<br>request headers"]
    ApiKey -->|"No"| Error["Error: API key<br>required"]
    
    StoreKey --> End["Authentication<br>Complete"]
```

Sources: [src/revChatGPT/V3.py:45-52](), [src/revChatGPT/V3.py:214-216]()

## Choosing Between V1 and V3

When deciding which API to use, consider the following factors:

1. **Cost**:
   - V1: Free (requires ChatGPT account)
   - V3: Paid (requires OpenAI API billing)

2. **Stability**:
   - V1: May break with ChatGPT updates
   - V3: More stable (official API)

3. **Features**:
   - V1: More features, plugins, full ChatGPT capabilities
   - V3: Simpler, more streamlined, better token management

4. **Authentication**:
   - V1: More complex (email/password or access token)
   - V3: Simple (API key)

5. **Rate Limits**:
   - V1: 5 requests/10s (proxy), 50 requests/hour (OpenAI account)
   - V3: Based on OpenAI API limits and billing tier

6. **Use Cases**:
   - V1: When you need plugin support or all ChatGPT features
   - V3: When you need reliability, simplified integration, or specific model control

Sources: [docs/README.md:28-56](), [docs/README.md:150-206]()

This overview should help you understand the available API modules and choose the one that best fits your needs. For more detailed information, refer to the dedicated wiki pages for each API.

---

# Page: V1 API (Reverse-Engineered)

# V1 API (Reverse-Engineered)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/README_ko.md](docs/README_ko.md)
- [docs/plugins.json](docs/plugins.json)
- [docs/wiki/V1.md](docs/wiki/V1.md)
- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)

</details>



The V1 API in revChatGPT is a reverse-engineered implementation that provides access to ChatGPT functionality through unofficial channels. It uses a Cloudflare bypass proxy to interact with OpenAI's ChatGPT web service without requiring an official API key. This module supports conversation management, authentication via multiple methods, streaming responses, and plugin integration.

For information about the official API wrapper, see [V3 API (Official API Wrapper)](#3.2).

## Architecture Overview

The V1 API is centered around the `Chatbot` class which handles all interactions with the ChatGPT service.

```mermaid
graph TD
    User[User] --> |Uses| Chatbot["Chatbot Class"]
    User --> |Uses async variant| AsyncChatbot["AsyncChatbot Class"]
    AsyncChatbot --> |Inherits from| Chatbot
    
    Chatbot --> |Authenticates via| Auth["Authentication Methods"]
    Auth --> |Method 1| EmailAuth["login() with email/password"]
    Auth --> |Method 2| TokenAuth["set_access_token()"]
    
    Chatbot --> |Sends requests via| Proxy["__send_request() to BASE_URL"]
    Proxy --> |Communicates with| ChatGPT["OpenAI ChatGPT Web Service"]
    
    Chatbot --> |Core Methods| Methods["ask(), continue_write(), post_messages()"]
    Chatbot --> |Conversation Management| ConvoMethods["get_conversations(), get_msg_history()"]
    Chatbot --> |Plugin Integration| PluginMethods["get_plugins(), install_plugin()"]
```

Sources: [src/revChatGPT/V1.py:234-396](), [src/revChatGPT/V1.py:468-470]()

## Authentication Methods

The V1 API provides two main authentication methods:

1. **Email/Password Authentication**: Using OpenAI account credentials
2. **Access Token Authentication**: Using a pre-obtained access token from the ChatGPT web session

```mermaid
flowchart TD
    Start[Start] --> Config{"Config provided?"}
    Config -->|Yes| AuthType{"Auth type"}
    Config -->|No| Error["Authentication Error"]
    
    AuthType -->|Email/Password| EmailAuth["login() with Authenticator"]
    AuthType -->|Access Token| TokenAuth["set_access_token()"]
    
    EmailAuth --> GetToken["Get Access Token"]
    GetToken --> SetToken["Set Access Token"]
    
    TokenAuth --> SetToken
    
    SetToken --> Headers["Set Request Headers"]
    Headers --> CacheToken["Cache Token to File"]
    CacheToken --> Complete["Authentication Complete"]
```

Sources: [src/revChatGPT/V1.py:351-372](), [src/revChatGPT/V1.py:503-517](), [src/revChatGPT/V1.py:375-396]()

### Creating a Chatbot Instance

The basic instantiation of a chatbot requires a configuration dictionary:

```python
chatbot = Chatbot(config={
    "access_token": "<your_access_token>"
    # Alternative: "email": "your_email", "password": "your_password"
})
```

The constructor accepts several parameters to customize behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `dict` | Configuration for login and proxy details |
| `conversation_id` | `str` or `None` | ID to continue a conversation |
| `parent_id` | `str` or `None` | ID of previous message to continue on |
| `lazy_loading` | `bool` | Whether to load only active conversation (default: `True`) |
| `base_url` | `str` or `None` | Base URL for the ChatGPT server |
| `captcha_solver` | `function` | Function to solve captchas |
| `captcha_download_images` | `bool` | Whether to download captcha images |

Sources: [src/revChatGPT/V1.py:240-349]()

## Core Functionality

### Asking Questions and Receiving Responses

The main method for interacting with ChatGPT is the `ask()` method:

```mermaid
sequenceDiagram
    participant User
    participant Chatbot
    participant Proxy as Cloudflare Bypass Proxy
    participant ChatGPT
    
    User->>Chatbot: ask("Hello, how are you?")
    Chatbot->>Chatbot: Format message
    Chatbot->>Chatbot: post_messages()
    Chatbot->>Proxy: __send_request()
    Note over Chatbot,Proxy: Fetches Arkose token for GPT-4 if needed
    Proxy->>ChatGPT: HTTP POST to conversation endpoint
    ChatGPT-->>Proxy: Stream response chunks
    loop For each chunk
        Proxy-->>Chatbot: Process and parse
        Chatbot-->>User: Yield response chunks
    end
    Chatbot->>Chatbot: Update conversation mapping
```

Sources: [src/revChatGPT/V1.py:731-782](), [src/revChatGPT/V1.py:519-637](), [src/revChatGPT/V1.py:639-729]()

### Conversation Management

The V1 API provides several methods to manage conversations:

| Method | Description |
|--------|-------------|
| `get_conversations()` | Retrieve list of conversations |
| `get_msg_history()` | Get message history for a conversation |
| `share_conversation()` | Create a share link for a conversation |
| `gen_title()` | Generate a title for a conversation |
| `change_title()` | Change the title of a conversation |
| `delete_conversation()` | Delete a conversation |
| `clear_conversations()` | Delete all conversations |
| `reset_chat()` | Reset the conversation ID and parent ID |
| `rollback_conversation()` | Rollback the conversation |

Sources: [src/revChatGPT/V1.py:896-1023]()

### Plugin Support

The V1 API supports ChatGPT plugins, allowing extended functionality:

```mermaid
flowchart TD
    Start[Start] --> PluginEnabled{"Plugins in config?"}
    PluginEnabled -->|Yes| InstallPlugins["Install configured plugins"]
    PluginEnabled -->|No| StandardChat["Standard chat without plugins"]
    
    InstallPlugins --> ChatWithPlugins["Chat with plugins enabled"]
    
    User[User] --> GetPlugins["get_plugins()"]
    User --> InstallPlugin["install_plugin(plugin_id)"]
    User --> GetUnverified["get_unverified_plugin(domain)"]
    
    ChatWithPlugins --> Ask["ask() with plugin_ids parameter"]
    Ask --> PostMessages["post_messages() with plugin_ids"]
</flowchart>
```

Sources: [src/revChatGPT/V1.py:323-337](), [docs/plugins.json:1-1210]()

## Asynchronous Interface

The V1 API also provides an asynchronous interface through the `AsyncChatbot` class, which inherits from the `Chatbot` class but offers async versions of key methods:

| Synchronous Method | Asynchronous Method |
|--------------------|---------------------|
| `ask()` | `async ask()` |
| `continue_write()` | `async continue_write()` |
| `post_messages()` | `async post_messages()` |
| `get_conversations()` | `async get_conversations()` |
| `get_msg_history()` | `async get_msg_history()` |

Sources: [src/revChatGPT/V1.py:468-470](), [docs/wiki/V1.md:468-470]()

## Working with Responses

Responses from the `ask()` and `continue_write()` methods are generators that yield dictionaries containing:

| Key | Description |
|-----|-------------|
| `message` | The AI-generated text |
| `conversation_id` | The ID of the conversation |
| `parent_id` | The ID of the message to continue on |
| `model` | The model used for the response |
| `finish_details` | How the response finished (e.g., "max_tokens" or "stop") |
| `end_turn` | Whether the assistant has finished its turn |
| `recipient` | The recipient of the message |
| `citations` | (If applicable) Citations provided by the model |

The typical pattern for processing streaming responses:

```python
prev_text = ""
for data in chatbot.ask("Your prompt here"):
    message = data["message"][len(prev_text):]
    print(message, end="", flush=True)
    prev_text = data["message"]
```

Sources: [src/revChatGPT/V1.py:608-617](), [docs/README.md:112-126]()

## Configuration Options

The V1 API can be configured with various options:

| Option | Description |
|--------|-------------|
| `access_token` | Authentication token from ChatGPT |
| `email` / `password` | Login credentials for ChatGPT |
| `conversation_id` | ID of the conversation to continue |
| `parent_id` | ID of the previous message |
| `proxy` | Proxy URL for making requests |
| `model` | Model to use (e.g., "gpt-4", "text-davinci-002-render-sha") |
| `plugin_ids` | List of plugin IDs to enable |
| `disable_history` | Whether to disable conversation history |
| `PUID` | PUID cookie for Plus accounts |
| `unverified_plugin_domains` | Unverified plugins to install |

Sources: [src/revChatGPT/V1.py:254-261](), [docs/README.md:66-81]()

## Rate Limits

When using the V1 API, be aware of the following rate limits:

- Proxy server: 5 requests per 10 seconds
- OpenAI: 50 requests per hour for each account

Sources: [docs/README.md:37-40]()

## Error Handling

The V1 API handles various error scenarios:

```mermaid
flowchart TD
    Request[API Request] --> Response{Response OK?}
    Response -->|Yes| ProcessResponse[Process Response]
    Response -->|No| ErrorType{Error Type}
    
    ErrorType -->|HTTP Error| HTTPError["Error with response.text"]
    ErrorType -->|Auth Error| AuthError["Authentication Error"]
    ErrorType -->|Invalid Token| TokenError["Invalid Access Token"]
    ErrorType -->|Expired Token| ExpiredError["Expired Access Token"]
    ErrorType -->|Server Error| ServerError["Internal Server Error"]
    ErrorType -->|User Error| UserError["User Error"]
    
    HTTPError --> Retry[Retry or Handle Error]
    AuthError --> ReAuth[Re-authenticate]
    TokenError --> GetNewToken[Get New Token]
    ExpiredError --> GetNewToken
    ServerError --> Retry
    UserError --> FixInput[Fix User Input]
```

Sources: [src/revChatGPT/V1.py:876-893](), [src/revChatGPT/V1.py:397-464]()

## Command Line Interface

The V1 API includes a command-line interface accessible via:

```
python3 -m revChatGPT.V1
```

The CLI supports multi-line inputs, input history navigation, and various commands (prefixed with `!`).

Sources: [docs/README.md:93-107]()

## Base URL Configuration

By default, the V1 API uses a Cloudflare bypass proxy at `https://bypass.churchless.tech/`. You can configure a custom proxy by setting the environment variable `CHATGPT_BASE_URL` to `https://yourproxy.com/api/`.

Sources: [docs/README.md:30-33](), [src/revChatGPT/V1.py:120]()

## Best Practices

1. **Token Management**: Store and cache access tokens securely
2. **Error Handling**: Implement proper error handling for various failure scenarios
3. **Rate Limiting**: Respect rate limits to avoid being blocked
4. **Async for Scalability**: Use the async interface for handling multiple conversations
5. **Conversation Context**: Manage conversation IDs and parent IDs to maintain context

Sources: [src/revChatGPT/V1.py:375-396](), [src/revChatGPT/V1.py:639-729]()

---

# Page: Authentication in V1

# Authentication in V1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json.example](config.json.example)
- [docs/README_sp.md](docs/README_sp.md)
- [docs/wiki/Recipient.md](docs/wiki/Recipient.md)
- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)

</details>



This document explains the authentication mechanisms in the V1 API of the revChatGPT library. It covers supported authentication methods, token management, caching, and handling of CAPTCHA challenges. For information about the official API authentication, see [V3 API (Official API Wrapper)](#3.2).

## Supported Authentication Methods

The V1 API supports two primary authentication methods:

1. **Access Token** - Directly providing an OpenAI access token
2. **Email and Password** - Using OpenAI account credentials

The authentication logic is implemented in the `__check_credentials()` method of the Chatbot class:

```mermaid
flowchart TD
    A["Initialize Chatbot"] --> B{"Check credentials"}
    B -->|"access_token exists"| C["Set access token"]
    B -->|"No access_token"| D{"Email and password exist?"}
    D -->|Yes| E["Login with credentials"]
    D -->|No| F["Raise AuthenticationError"]
    E --> G["Get access token"]
    G --> C
    C --> H["Continue initialization"]
```

Sources: [src/revChatGPT/V1.py:350-372]()

## Using Access Token Authentication

The access token method is the most reliable authentication approach. When an access token is provided in the configuration, it is set directly in the request headers:

```python
chatbot = Chatbot(config={
    "access_token": "<your_access_token>"
})
```

The token is extracted from the configuration and set in the HTTP headers using the `set_access_token()` method:

```mermaid
classDiagram
    class Chatbot {
        +config: dict
        +session: requests.Session
        +__check_credentials()
        +set_access_token(access_token)
        +login()
    }
    
    class RequestHeaders {
        +Accept: "text/event-stream"
        +Authorization: "Bearer <token>"
        +Content-Type: "application/json"
        +User-Agent: "Mozilla/5.0..."
    }
    
    Chatbot --> RequestHeaders : sets
```

Sources: [src/revChatGPT/V1.py:374-395]()

### Obtaining an Access Token

The access token can be obtained by:

1. Visiting `https://chat.openai.com/api/auth/session` while logged into ChatGPT
2. Extracting the token from the JSON response
3. Using this token in your configuration

## Using Email and Password Authentication

Alternatively, you can authenticate using your OpenAI account email and password:

```python
chatbot = Chatbot(config={
    "email": "your.email@example.com",
    "password": "your_password"
})
```

When using this method, the `login()` method will be called, which:

1. Verifies that both email and password are provided
2. Creates an Authenticator instance from the OpenAIAuth library
3. Obtains an access token using the credentials
4. Sets the access token for subsequent requests

Sources: [src/revChatGPT/V1.py:502-516]()

**Note:** This method may not work for accounts that use Google or Microsoft for authentication, and free tier users may encounter limitations.

## Token Caching Mechanism

The V1 API implements a token caching mechanism to avoid frequent logins:

```mermaid
flowchart TD
    A["Chatbot initialization"] --> B{"Access token provided?"}
    B -->|No| C{"Email provided?"}
    C -->|Yes| D{"Check cache for token"}
    D -->|"Token found"| E["Use cached token"]
    D -->|"No token"| F["Login with credentials"]
    F --> G["Cache the new token"]
    E --> H["Set access token"]
    G --> H
    B -->|Yes| I["Set access token"]
    I --> J{"Email provided?"}
    J -->|Yes| K["Cache token for email"]
    J -->|No| L["Continue without caching"]
```

Token caching works as follows:

1. Access tokens are cached in a JSON file:
   - `$HOME/.config/revChatGPT/cache.json` on Unix-like systems
   - `.chatgpt_cache.json` in the current directory if `$HOME` is not defined

2. Before logging in, the system checks for cached tokens
3. Cached tokens are validated (checking for expiration)
4. If valid, the cached token is used instead of performing a new login

Sources: [src/revChatGPT/V1.py:397-478]()

## CAPTCHA Handling with Arkose Tokens

For certain models, particularly GPT-4, OpenAI may require solving a CAPTCHA challenge through Arkose. The V1 API handles this through the `get_arkose_token` function:

```mermaid
flowchart TD
    A["API Request with GPT-4"] --> B{"SERVER_SIDE_ARKOSE enabled?"}
    B -->|Yes| C["Skip client-side CAPTCHA"]
    B -->|No| D["Attempt to get Arkose token"]
    D --> E{"Working endpoint found?"}
    E -->|Yes| F["Get token from endpoint"]
    E -->|No| G["Download CAPTCHA images"]
    G --> H["Show to user"]
    H --> I["User solves CAPTCHA"]
    I --> J["Get token from solver response"]
    F --> K["Include token in request"]
    J --> K
    C --> L["Make API request"]
    K --> L
```

The CAPTCHA solving functionality:

1. First tries to use a predefined endpoint to obtain a token
2. If unavailable, falls back to manual CAPTCHA solving:
   - Downloads CAPTCHA images to a temporary directory
   - Opens the images in the default image viewer
   - Prompts the user to solve the CAPTCHA
   - Uses the solution to obtain an Arkose token

Sources: [src/revChatGPT/V1.py:125-231](), [src/revChatGPT/V1.py:525-543]()

## Configuration Examples

### Basic Access Token Configuration

```json
{
    "access_token": "<your_access_token>"
}
```

### Email and Password Configuration

```json
{
    "email": "your.email@example.com",
    "password": "your_password"
}
```

### Complete Configuration with Optional Parameters

```json
{
    "access_token": "<your_access_token>",
    "email": "your.email@example.com",
    "proxy": "http://your-proxy:port",
    "model": "gpt-4",
    "disable_history": false,
    "plugin_ids": ["plugin1", "plugin2"]
}
```

Source: [config.json.example]()

## Authentication in the Initialization Flow

When a Chatbot instance is initialized, the authentication process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Chatbot
    participant Authenticator
    participant Cache
    participant OpenAI

    User->>Chatbot: Initialize with config
    Chatbot->>Chatbot: Check for proxy settings
    Chatbot->>Cache: Try to get cached token
    alt Cache has valid token
        Cache-->>Chatbot: Return cached token
    else No cached token
        alt Config has access_token
            Chatbot->>Chatbot: Use provided token
        else Config has email and password
            Chatbot->>Authenticator: Create authenticator
            Authenticator->>OpenAI: Login request
            OpenAI-->>Authenticator: Return access token
            Authenticator-->>Chatbot: Return access token
            Chatbot->>Cache: Store token
        else No credentials
            Chatbot-->>User: Raise AuthenticationError
        end
    end
    Chatbot->>Chatbot: Set headers with token
    Chatbot-->>User: Ready for API requests
```

Sources: [src/revChatGPT/V1.py:239-348]()

## Troubleshooting Authentication Issues

### Invalid or Expired Access Token

If you encounter errors about invalid or expired access tokens:

1. Check that your token is current (they expire periodically)
2. Obtain a new token from `https://chat.openai.com/api/auth/session`
3. Update your configuration with the new token

### CAPTCHA Challenges

If you're using GPT-4 and encountering frequent CAPTCHA challenges:

1. Set the environment variable `SERVER_SIDE_ARKOSE=true` to use server-side CAPTCHA solving
2. Alternatively, provide a custom CAPTCHA solver function:
   ```python
   chatbot = Chatbot(
       config={"access_token": "<token>"},
       captcha_solver=my_custom_solver_function
   )
   ```

### Authentication Failures with Email/Password

Common issues with email/password authentication:

1. **Google/Microsoft Accounts**: Email/password authentication doesn't work with accounts that use Google or Microsoft login
2. **Free Tier Limitations**: Free tier users may encounter restrictions
3. **Region Restrictions**: Some regions may have limited access

In these cases, try using the access token method instead.

## Security Considerations

1. **Token Storage**: Access tokens provide full access to your ChatGPT account - store them securely
2. **Environment Variables**: Consider using environment variables instead of hardcoded credentials
3. **Proxy Security**: When using proxies, ensure they're trusted and secure
4. **Token Expiration**: Be aware that access tokens expire periodically and need to be refreshed

Sources: [src/revChatGPT/V1.py:397-463]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/README_ko.md](docs/README_ko.md)
- [docs/plugins.json](docs/plugins.json)
- [docs/wiki/V1.md](docs/wiki/V1.md)
- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)

</details>



This document describes the Plugin System for the V1 API in revChatGPT. The Plugin System enables extending ChatGPT functionality by integrating external plugins that provide additional capabilities like searching the web, accessing computational tools, or retrieving specialized information. For information about authentication methods in V1, see [Authentication in V1](#3.1.1).

## Overview

The Plugin System is implemented in the `Chatbot` class within the V1 API module. It provides mechanisms to discover available plugins, install official and unverified plugins, and use them when interacting with the ChatGPT service.

```mermaid
graph TD
    subgraph "V1 API Components"
        ChatbotClass["Chatbot Class"]
        PluginSystem["Plugin System"]
        Messaging["Messaging System"]
    end
    
    subgraph "External Services"
        ChatGPTService["ChatGPT Web Service"]
        PluginProviders["Plugin Providers APIs"]
    end
    
    ChatbotClass --> PluginSystem
    ChatbotClass --> Messaging
    PluginSystem --> ChatGPTService
    Messaging --> ChatGPTService
    ChatGPTService --> PluginProviders
```

Sources: [src/revChatGPT/V1.py:234-349](), [src/revChatGPT/V1.py:418-426]()

## Plugin System Architecture

The Plugin System consists of three main components:

1. **Plugin Discovery and Management**: Methods to find and install plugins
2. **Plugin Configuration**: Mechanisms to specify which plugins to use
3. **Plugin Integration**: Logic to incorporate plugins into conversations

```mermaid
graph TD
    User[Developer] --> Chatbot["Chatbot Class"]
    
    subgraph "Plugin System"
        Discovery["get_plugins()"]
        Install["install_plugin()"]
        Unverified["get_unverified_plugin()"]
        Config["Configuration\n- plugin_ids\n- unverified_plugin_domains"]
    end
    
    Chatbot --> Discovery
    Chatbot --> Install
    Chatbot --> Unverified
    Config --> Chatbot
    
    Discovery --> ChatGPT["ChatGPT Service"]
    Install --> ChatGPT
    Unverified --> ChatGPT
    
    Chatbot --> Ask["ask()/post_messages()"]
    Ask --> MessagePayload["Message Payload\nwith plugin_ids"]
    MessagePayload --> ChatGPT
```

Sources: [src/revChatGPT/V1.py:418-457](), [src/revChatGPT/V1.py:639-668]()

## Plugin Management Methods

The `Chatbot` class provides three key methods for plugin management:

| Method | Description | Parameters |
|--------|-------------|------------|
| `get_plugins()` | Retrieves available plugins | `offset`: Start position<br>`limit`: Max results<br>`status`: Plugin status (typically "approved") |
| `install_plugin()` | Installs a plugin by ID | `plugin_id`: The ID of the plugin to install |
| `get_unverified_plugin()` | Gets and optionally installs an unverified plugin | `domain`: Plugin domain<br>`install`: Whether to install the plugin |

Example implementation in the codebase:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Chatbot as Chatbot Class
    participant ChatGPT as ChatGPT API
    
    Dev->>Chatbot: get_plugins(offset=0, limit=250)
    Chatbot->>ChatGPT: Request available plugins
    ChatGPT-->>Chatbot: Return plugin list
    Chatbot-->>Dev: Return plugin list
    
    Dev->>Chatbot: install_plugin(plugin_id)
    Chatbot->>ChatGPT: Request plugin installation
    ChatGPT-->>Chatbot: Installation status
    Chatbot-->>Dev: Return result
    
    Dev->>Chatbot: get_unverified_plugin(domain, install=True)
    Chatbot->>ChatGPT: Get plugin by domain
    ChatGPT-->>Chatbot: Plugin details
    Chatbot->>ChatGPT: Install plugin
    ChatGPT-->>Chatbot: Installation status
    Chatbot-->>Dev: Return plugin details
```

Sources: [src/revChatGPT/V1.py:418-457](), [src/revChatGPT/V1.py:639-728]()

## Plugin Configuration

Plugins can be configured in two ways:

### 1. In the Chatbot Constructor

```python
config = {
    "access_token": "<access_token>",
    "model": "gpt-4-plugins",  # Must be plugin-compatible
    "plugin_ids": ["plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51"],  # Official plugins
    "unverified_plugin_domains": ["showme.redstarplugin.com"]  # Unverified plugins
}
chatbot = Chatbot(config=config)
```

The constructor automatically processes these configurations:

```mermaid
graph TD
    Init["__init__()"] --> CheckPluginIDs["Check plugin_ids config"]
    Init --> CheckDomains["Check unverified_plugin_domains config"]
    
    CheckPluginIDs --> |"For each plugin ID"| InstallPlugin["Install plugin"]
    CheckDomains --> |"For each domain"| GetPlugin["Get and install unverified plugin"]
    
    GetPlugin --> UpdateConfig["Update plugin_ids in config"]
```

Sources: [src/revChatGPT/V1.py:240-265](), [src/revChatGPT/V1.py:325-338]()

### 2. Through Method Calls

```python
# Get available plugins
plugins = chatbot.get_plugins()

# Install an official plugin
chatbot.install_plugin("plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51")

# Get and install an unverified plugin
plugin_info = chatbot.get_unverified_plugin("example.com", install=True)
```

Sources: [src/revChatGPT/V1.py:418-457]()

## Plugin Integration in Conversations

When making queries using `ask()` or `post_messages()`, the V1 API includes plugin information in the request payload if plugins are configured and the conversation is new:

```mermaid
graph TD
    AskMethod["ask(prompt, plugin_ids=...)"] --> PostMessages["post_messages(...)"]
    PostMessages --> CheckPlugins["Check for plugin_ids"]
    
    CheckPlugins --> |"Plugins configured"| AddPlugins["Add plugin_ids to request payload"]
    AddPlugins --> SendRequest["Send request to ChatGPT"]
    
    CheckPlugins --> |"No plugins"| SendRequest
    
    SendRequest --> ProcessResponse["Process response"]
    ProcessResponse --> ReturnResult["Return result to user"]
```

The relevant code section that handles this:

```python
# In post_messages method
plugin_ids = self.config.get("plugin_ids", []) or plugin_ids
if len(plugin_ids) > 0 and not conversation_id:
    data["plugin_ids"] = plugin_ids
```

Sources: [src/revChatGPT/V1.py:639-728](), [src/revChatGPT/V1.py:720-722]()

## Plugin Data Structure

Plugins in the `plugins.json` file follow this structure:

| Field | Description |
|-------|-------------|
| `id` | Unique identifier for the plugin |
| `domain` | Domain that hosts the plugin |
| `namespace` | Plugin namespace |
| `status` | Plugin status (typically "approved") |
| `manifest` | Plugin capabilities, descriptions, and endpoints |
| `oauth_client_id` | OAuth client ID if authentication is required |
| `user_settings` | Installation and authentication status |
| `categories` | Plugin categories |

Example plugin entry:

```json
{
  "id": "plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51",
  "domain": "wolfram.alpha.example.com",
  "namespace": "WolframAlpha",
  "status": "approved",
  "manifest": {
    "name_for_model": "wolfram_alpha",
    "name_for_human": "Wolfram Alpha",
    "description_for_model": "Plugin description...",
    "api": {
      "type": "openapi",
      "url": "https://wolfram.alpha.example.com/openapi.yaml"
    }
  }
}
```

Sources: [docs/plugins.json:1-1200]()

## Example Usage

Here's a complete example of using the Plugin System:

```python
from revChatGPT.V1 import Chatbot

# Initialize chatbot with Wolfram Alpha plugin
chatbot = Chatbot(config={
    "access_token": "<your_access_token>",
    "model": "gpt-4-plugins",
    "plugin_ids": ["plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51"]
})

# Get available plugins
plugins = chatbot.get_plugins()
print(f"Available plugins: {len(plugins)}")

# Install an additional plugin
chatbot.install_plugin("plugin-5fbeac46-323c-43ee-af4b-e441ab8278a5")

# Ask a question that uses the plugins
for data in chatbot.ask("Calculate the integral of x^2 sin(x)"):
    print(data["message"], end="", flush=True)
```

Sources: [docs/README.md:82-87](), [src/revChatGPT/V1.py:418-457]()

## Technical Considerations

When using the Plugin System, consider these important points:

1. The model must be set to a plugin-compatible model (e.g., `gpt-4-plugins`)
2. Plugins are installed per conversation and must be specified for new conversations
3. Plugin IDs are listed in the `plugins.json` file or can be discovered using `get_plugins()`
4. Some plugins may require prior installation through the web interface
5. Unverified plugins can be used by specifying their domains

Additionally, remember that plugin functionality depends on:
- The ChatGPT service's support for plugins
- The plugin provider's API availability
- Proper configuration in the revChatGPT client

Sources: [docs/README.md:82-87](), [src/revChatGPT/V1.py:418-457](), [src/revChatGPT/V1.py:639-728]()

---

# Page: V3 API (Official API Wrapper)

# V3 API (Official API Wrapper)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)

</details>



The V3 API provides a direct wrapper for OpenAI's official ChatGPT API. Unlike the [V1 API (Reverse-Engineered)](#3.1), which accesses ChatGPT through unofficial means, the V3 API uses the officially supported OpenAI API endpoints. This results in more reliable functionality, with the tradeoff that it requires an OpenAI API key and may incur usage costs.

This page documents the structure, components, and usage of the V3 API wrapper implementation in the revChatGPT library.

## Architecture Overview

The V3 API consists of two main classes: the base `Chatbot` class that handles all API interactions, and the `ChatbotCLI` class that extends it with command-line functionality.

```mermaid
graph TD
    User["User Application"] --> Chatbot["Chatbot Class"]
    CLI["main() function"] --> ChatbotCLI["ChatbotCLI Class"]
    ChatbotCLI --> Chatbot
    
    Chatbot --> ask["ask/ask_stream methods"]
    Chatbot --> askAsync["ask_async/ask_stream_async methods"]
    ask --> OpenAI["OpenAI API (/v1/chat/completions)"]
    askAsync --> OpenAI
    
    Chatbot --> TokenManager["Token Management Methods"]
    Chatbot --> ConversationManager["Conversation Management Methods"]
    
    subgraph "V3 API (src/revChatGPT/V3.py)"
        Chatbot
        ChatbotCLI
        ask
        askAsync
        TokenManager
        ConversationManager
    end
```

Sources: [src/revChatGPT/V3.py:1-766]()

## Class Hierarchy

The `ChatbotCLI` class extends the `Chatbot` class to provide command-line interface functionality:

```mermaid
classDiagram
    class Chatbot {
        +__init__(api_key, engine, etc.)
        +add_to_conversation(message, role, convo_id)
        +__truncate_conversation(convo_id)
        +get_token_count(convo_id)
        +get_max_tokens(convo_id)
        +ask_stream(prompt, role, convo_id, etc.)
        +ask_stream_async(prompt, role, convo_id, etc.)
        +ask_async(prompt, role, convo_id, etc.)
        +ask(prompt, role, convo_id, etc.)
        +rollback(n, convo_id)
        +reset(convo_id, system_prompt)
        +save(file, *keys)
        +load(file, *keys)
    }
    
    class ChatbotCLI {
        +print_config(convo_id)
        +print_help()
        +handle_commands(prompt, convo_id)
    }
    
    Chatbot <|-- ChatbotCLI
```

Sources: [src/revChatGPT/V3.py:40-463](), [src/revChatGPT/V3.py:465-563]()

## Chatbot Class

The `Chatbot` class is the core component of the V3 API, providing methods for interacting with OpenAI's ChatGPT API.

### Initialization and Configuration

The `Chatbot` class is initialized with several parameters that control its behavior:

```python
def __init__(
    self,
    api_key: str,
    engine: str = os.environ.get("GPT_ENGINE") or "gpt-3.5-turbo",
    proxy: str = None,
    timeout: float = None,
    max_tokens: int = None,
    temperature: float = 0.5,
    top_p: float = 1.0,
    presence_penalty: float = 0.0,
    frequency_penalty: float = 0.0,
    reply_count: int = 1,
    truncate_limit: int = None,
    system_prompt: str = "You are ChatGPT, a large language model trained by OpenAI. Respond conversationally",
) -> None:
```

Sources: [src/revChatGPT/V3.py:45-124]()

### Available Models

The V3 API supports various GPT models, defined in the `ENGINES` constant:

| Model | Description |
|-------|-------------|
| gpt-3.5-turbo | Standard GPT-3.5 model with ~4K token context |
| gpt-3.5-turbo-16k | GPT-3.5 with expanded ~16K token context |
| gpt-4 | More capable GPT-4 model with ~8K token context |
| gpt-4-32k | GPT-4 with expanded ~32K token context |
| (Various dated versions) | Specific versions of the above models |

Sources: [src/revChatGPT/V3.py:25-37]()

### Conversation Management

Conversations are stored in a dictionary where each key is a conversation ID and each value is a list of message objects:

```python
self.conversation: dict[str, list[dict]] = {
    "default": [
        {
            "role": "system", 
            "content": system_prompt,
        },
    ],
}
```

Two main methods handle conversation management:

- `add_to_conversation`: Adds a message to a specific conversation
- `__truncate_conversation`: Ensures conversations stay within token limits by removing older messages

Sources: [src/revChatGPT/V3.py:114-149]()

### Token Management Flow

The token management system ensures conversations stay within the token limits of the chosen model:

```mermaid
flowchart TD
    Start["New message"] --> AddToConvo["add_to_conversation(message, role, convo_id)"]
    AddToConvo --> Truncate["__truncate_conversation(convo_id)"]
    Truncate --> TokenCount{"get_token_count(convo_id) > truncate_limit?"}
    TokenCount -->|"Yes"| RemoveOld["Remove oldest non-system message"]
    RemoveOld --> TokenCount
    TokenCount -->|"No"| Done["Conversation within token limit"]
    Done --> SendAPI["Send to API with remaining tokens"]
    
    SendAPI --> TokenCalc["get_max_tokens(convo_id) = max_tokens - get_token_count(convo_id)"]
```

Sources: [src/revChatGPT/V3.py:126-180]()

### API Interaction Methods

The `Chatbot` class provides four methods for interacting with the API:

| Method | Description |
|--------|-------------|
| `ask` | Sends a prompt and returns the full response as a string |
| `ask_stream` | Sends a prompt and yields the response in chunks as they arrive |
| `ask_async` | Asynchronous version of `ask` |
| `ask_stream_async` | Asynchronous version of `ask_stream` |

Here's the conversation flow when using the `ask_stream` method:

```mermaid
sequenceDiagram
    participant User
    participant Chatbot as "Chatbot (V3.py)"
    participant OpenAI as "OpenAI API"
    
    User->>Chatbot: ask_stream(prompt, role="user", convo_id="default")
    Chatbot->>Chatbot: add_to_conversation(prompt, "user", convo_id)
    Chatbot->>Chatbot: __truncate_conversation(convo_id)
    Chatbot->>OpenAI: POST /v1/chat/completions
    Note over Chatbot,OpenAI: Sends conversation history, model settings
    OpenAI-->>Chatbot: Stream response chunks
    loop For each chunk
        Chatbot-->>User: Yield content
    end
    Chatbot->>Chatbot: add_to_conversation(full_response, response_role, convo_id)
```

Sources: [src/revChatGPT/V3.py:182-392]()

### Utility Methods

The `Chatbot` class provides several utility methods:

| Method | Description |
|--------|-------------|
| `rollback(n, convo_id)` | Removes the last n messages from a conversation |
| `reset(convo_id, system_prompt)` | Resets a conversation to just the system prompt |
| `save(file, *keys)` | Saves the chatbot configuration to a JSON file |
| `load(file, *keys)` | Loads the chatbot configuration from a JSON file |

Sources: [src/revChatGPT/V3.py:394-462]()

## ChatbotCLI Class

The `ChatbotCLI` class extends the `Chatbot` class to provide a command-line interface.

### Configuration Display

The `print_config` method displays the current configuration:

```python
def print_config(self, convo_id: str = "default") -> None:
    print(
        f"""
ChatGPT Configuration:
  Conversation ID:  {convo_id}
  Messages:         {len(self.conversation[convo_id])}
  Tokens used:      {( num_tokens := self.get_token_count(convo_id) )} / {self.max_tokens}
  Cost:             {"${:.5f}".format(( num_tokens / 1000 ) * 0.002)}
  Engine:           {self.engine}
  Temperature:      {self.temperature}
  Top_p:            {self.top_p}
  Reply count:      {self.reply_count}
        """,
    )
```

Sources: [src/revChatGPT/V3.py:470-487]()

### Command Handling

The `handle_commands` method processes CLI commands:

| Command | Description |
|---------|-------------|
| `!help` | Display help message |
| `!rollback n` | Rollback the conversation by n messages |
| `!save file [keys]` | Save the configuration to a JSON file |
| `!load file [keys]` | Load the configuration from a JSON file |
| `!reset` | Reset the conversation |
| `!exit` | Quit the chat |
| `!config` | Display the current configuration |
| `!temperature n` | Set the temperature to n |
| `!top_p n` | Set the top_p to n |
| `!reply_count n` | Set the reply_count to n |
| `!engine engine` | Set the chat model |

Sources: [src/revChatGPT/V3.py:519-562]()

## Usage Examples

### Basic Usage

```python
from revChatGPT.V3 import Chatbot

# Initialize the chatbot with your API key
chatbot = Chatbot(api_key="your-api-key")

# Ask a question and get a response
response = chatbot.ask("What is the capital of France?")
print(response)
```

### Streaming Responses

```python
from revChatGPT.V3 import Chatbot

# Initialize the chatbot
chatbot = Chatbot(api_key="your-api-key")

# Ask a question and stream the response
for chunk in chatbot.ask_stream("Tell me a story about a robot."):
    print(chunk, end="", flush=True)
```

### Managing Multiple Conversations

```python
from revChatGPT.V3 import Chatbot

# Initialize the chatbot
chatbot = Chatbot(api_key="your-api-key")

# Start a conversation about history
history_response = chatbot.ask("Who was Julius Caesar?", convo_id="history")

# Start a separate conversation about science
science_response = chatbot.ask("What is quantum physics?", convo_id="science")

# Continue the history conversation
caesar_response = chatbot.ask("What was his relationship with Cleopatra?", convo_id="history")
```

### Asynchronous Usage

```python
import asyncio
from revChatGPT.V3 import Chatbot

async def main():
    chatbot = Chatbot(api_key="your-api-key")
    
    # Non-streaming async
    response = await chatbot.ask_async("What is the meaning of life?")
    print(response)
    
    # Streaming async
    async for chunk in chatbot.ask_stream_async("Tell me a joke."):
        print(chunk, end="", flush=True)

asyncio.run(main())
```

Sources: [src/revChatGPT/V3.py:271-369]()

## Command Line Interface

The V3 API can be used from the command line by running the `revChatGPT.V3` module directly:

```bash
python -m revChatGPT.V3 --api_key your-api-key
```

Command line arguments include:

| Argument | Description |
|----------|-------------|
| `--api_key` | OpenAI API key |
| `--temperature` | Temperature for response (default: 0.5) |
| `--no_stream` | Disable streaming |
| `--base_prompt` | Base prompt for chatbot |
| `--proxy` | Proxy address |
| `--top_p` | Top p for response (default: 1) |
| `--reply_count` | Number of replies for each prompt (default: 1) |
| `--enable_internet` | Allow ChatGPT to search the internet |
| `--config` | Path to V3 config json file |
| `--submit_key` | Custom submit key for chatbot |
| `--model` | Model to use (default: gpt-3.5-turbo) |
| `--truncate_limit` | Custom truncate limit |

Sources: [src/revChatGPT/V3.py:565-765]()

## Configuration Options

| Option | Description | Default Value |
|--------|-------------|---------------|
| `api_key` | Your OpenAI API key | Required |
| `engine` | The model to use | "gpt-3.5-turbo" |
| `proxy` | Proxy server address | None |
| `timeout` | Request timeout in seconds | None |
| `max_tokens` | Maximum number of tokens | Depends on engine |
| `temperature` | Controls randomness (0.0 to 1.0) | 0.5 |
| `top_p` | Controls diversity (0.0 to 1.0) | 1.0 |
| `presence_penalty` | Penalizes repeated tokens (-2.0 to 2.0) | 0.0 |
| `frequency_penalty` | Penalizes frequent tokens (-2.0 to 2.0) | 0.0 |
| `reply_count` | Number of replies to generate | 1 |
| `truncate_limit` | Token limit for truncating conversations | Depends on engine |
| `system_prompt` | Sets the assistant's behavior | Default prompt |

Sources: [src/revChatGPT/V3.py:45-84]()

## Comparison with V1 API

| Feature | V3 API | V1 API |
|---------|--------|--------|
| Access Method | Official API | Reverse-engineered web interface |
| Requires API Key | Yes (costs money) | No (free) |
| Reliability | High | Lower (may break with UI changes) |
| Authentication | API Key | Access token or email/password |
| Features | Basic chat functionality | Includes plugins and more features |
| Response Speed | Typically faster | May be slower |
| Token Limits | Higher (depends on model) | Limited by web interface |

For more information about the V1 API, see [V1 API (Reverse-Engineered)](#3.1). For detailed handling of conversations in V3, see [Conversation Management in V3](#3.2.1).

Sources: [src/revChatGPT/V3.py:1-766]()

---

# Page: Conversation Management in V3

# Conversation Management in V3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)

</details>



## Purpose and Scope

This document details the conversation management system in the V3 API of the revChatGPT repository. The V3 API is a wrapper around OpenAI's official ChatGPT API that provides structured conversation handling, token management, and conversation persistence capabilities. We'll cover the data structures used to store conversations, token management mechanisms, and operations for manipulating conversation state.

For information about the V1 API's conversation management, see [V1 API (Reverse-Engineered)](#3.1).

## Conversation Data Structure

In the V3 API, conversations are stored in the `conversation` dictionary property of the `Chatbot` class. Each key in this dictionary is a conversation ID (string), and each value is a list of message objects. Each message object is a dictionary with "role" and "content" keys.

```mermaid
classDiagram
    class Chatbot {
        +conversation: dict
        +engine: str
        +api_key: str
        +system_prompt: str
        +max_tokens: int
        +truncate_limit: int
        +add_to_conversation(message, role, convo_id)
        +get_token_count(convo_id)
        +__truncate_conversation(convo_id)
        +rollback(n, convo_id)
        +reset(convo_id, system_prompt)
    }
    
    class ConversationDict {
        +"default": MessageList
        +"custom_id_1": MessageList
        +"custom_id_2": MessageList
    }
    
    class MessageList {
        +[0]: SystemMessage
        +[1]: UserMessage
        +[2]: AssistantMessage
    }
    
    class Message {
        +"role": "system"|"user"|"assistant"
        +"content": "message text"
    }
    
    Chatbot "1" --> "1" ConversationDict: has
    ConversationDict "1" --> "many" MessageList: contains
    MessageList "1" --> "many" Message: contains
```

Sources: [src/revChatGPT/V3.py:45-121](), [src/revChatGPT/V3.py:114-121]()

When a `Chatbot` is initialized, the conversation dictionary is created with a "default" key that contains a list with a single system message. The content of this system message is set to the `system_prompt` parameter provided to the constructor:

```
self.conversation: dict[str, list[dict]] = {
    "default": [
        {
            "role": "system",
            "content": system_prompt,
        },
    ],
}
```

Sources: [src/revChatGPT/V3.py:114-121]()

## Token Management

Token management is critical in the V3 API because the OpenAI API imposes token limits on requests. The V3 API uses the tiktoken library to count tokens and implements mechanisms to ensure conversations don't exceed these limits.

### Token Counting

The `get_token_count` method counts tokens in a conversation using tiktoken, considering the format of messages as they'll be sent to the OpenAI API.

```mermaid
flowchart TD
    Start["get_token_count(convo_id)"] --> CheckEngine["Check if engine is in ENGINES list"]
    CheckEngine -->|"No"| RaiseError["Raise NotImplementedError"]
    CheckEngine -->|"Yes"| SetupTiktoken["Set up tiktoken encoding"]
    SetupTiktoken --> InitTokens["Initialize num_tokens = 0"]
    InitTokens --> LoopMessages["For each message in conversation[convo_id]"]
    LoopMessages --> AddBaseTokens["Add 5 tokens for message format"]
    AddBaseTokens --> LoopKeys["For each key, value in message"]
    LoopKeys --> CheckValue["Check if value exists"]
    CheckValue -->|"Yes"| AddTokens["Add tokens for value using encoding.encode(value)"]
    CheckValue -->|"No"| Skip["Skip"]
    LoopMessages --> CheckName["Check if key is 'name'"]
    CheckName -->|"Yes"| AddNameTokens["Add 5 tokens (role is omitted when name is present)"]
    CheckName -->|"No"| Skip2["Skip"]
    LoopMessages --> NextMessage["Next message"]
    NextMessage --> LoopDone["Loop done?"]
    LoopDone -->|"Yes"| AddFinalTokens["Add 5 tokens for assistant prompt"]
    LoopDone -->|"No"| LoopMessages
    AddFinalTokens --> ReturnTokens["Return num_tokens"]
```

Sources: [src/revChatGPT/V3.py:152-174]()

### Token Limits

The V3 API defines two token limits:
1. `max_tokens`: Maximum number of tokens allowed in a response from the OpenAI API
2. `truncate_limit`: Maximum number of tokens allowed in a conversation before truncation

These limits are set based on the engine being used:

| Engine | max_tokens | truncate_limit |
|--------|------------|----------------|
| gpt-4-32k | 31000 | 30500 |
| gpt-4 | 7000 | 6500 |
| gpt-3.5-turbo-16k | 15000 | 14500 |
| gpt-3.5-turbo | 4000 | 3500 |

Sources: [src/revChatGPT/V3.py:66-83]()

### Truncation Process

When a conversation exceeds the `truncate_limit`, the `__truncate_conversation` method removes the oldest non-system messages until the token count is below the limit. This preserves the most recent context while staying within token limits.

```mermaid
flowchart TD
    Start["__truncate_conversation(convo_id)"] --> WhileLoop["While true"]
    WhileLoop --> CheckTokens["Check if token count > truncate_limit"]
    CheckTokens -->|"Yes"| CheckLength["Check if conversation has more than 1 message"]
    CheckLength -->|"Yes"| RemoveOldest["Remove the second oldest message (index 1)"]
    RemoveOldest --> WhileLoop
    CheckTokens -->|"No"| End["Break while loop"]
    CheckLength -->|"No"| End
```

Sources: [src/revChatGPT/V3.py:137-149]()

## Conversation Operations

The V3 API provides several methods for manipulating conversations:

### Adding Messages

Messages are added to conversations using the `add_to_conversation` method, which appends a message with a specified role and content:

```
def add_to_conversation(self, message: str, role: str, convo_id: str = "default") -> None:
    self.conversation[convo_id].append({"role": role, "content": message})
```

Sources: [src/revChatGPT/V3.py:126-135]()

### Resetting Conversations

Conversations can be reset to their initial state (just the system prompt) using the `reset` method:

```
def reset(self, convo_id: str = "default", system_prompt: str = None) -> None:
    self.conversation[convo_id] = [
        {"role": "system", "content": system_prompt or self.system_prompt},
    ]
```

Sources: [src/revChatGPT/V3.py:401-407]()

### Rolling Back Conversations

The `rollback` method removes the last n messages from a conversation, allowing you to "undo" recent messages:

```
def rollback(self, n: int = 1, convo_id: str = "default") -> None:
    for _ in range(n):
        self.conversation[convo_id].pop()
```

Sources: [src/revChatGPT/V3.py:394-399]()

### Asking Questions

When asking a question using `ask` or `ask_stream`, the question is added to the conversation as a user message, and the response is added as an assistant message. The conversation is created if needed and truncated if necessary before sending the request to the OpenAI API.

```mermaid
sequenceDiagram
    participant User as "Client Code"
    participant Ask as "ask_stream()"
    participant Conv as "add_to_conversation()"
    participant Trunc as "__truncate_conversation()"
    participant Token as "get_max_tokens()"
    participant API as "OpenAI API"
    
    User->>Ask: "ask_stream(prompt, role, convo_id)"
    Ask->>Ask: "Check if conversation exists"
    Ask->>Ask: "Create conversation if needed using reset()"
    Ask->>Conv: "add user message to conversation"
    Ask->>Trunc: "truncate conversation if needed"
    Ask->>Token: "calculate max_tokens for request"
    Ask->>API: "POST /v1/chat/completions"
    API-->>Ask: "Stream response chunks"
    loop For each chunk
        Ask-->>User: "Yield content"
    end
    Ask->>Conv: "add assistant response to conversation"
```

Sources: [src/revChatGPT/V3.py:182-269](), [src/revChatGPT/V3.py:271-348](), [src/revChatGPT/V3.py:350-369](), [src/revChatGPT/V3.py:371-392]()

## Multiple Conversations

The V3 API supports managing multiple conversations simultaneously by using different conversation IDs. Each conversation is stored separately in the `conversation` dictionary with its own message history and token count.

```mermaid
graph TD
    Chatbot["Chatbot Instance"] --> ConvDict["self.conversation Dictionary"]
    ConvDict --> Conv1["'default' Conversation"]
    ConvDict --> Conv2["'work' Conversation"]
    ConvDict --> Conv3["'personal' Conversation"]
    Conv1 --> Msg1_1["System Message"]
    Conv1 --> Msg1_2["User Message 1"]
    Conv1 --> Msg1_3["Assistant Message 1"]
    Conv2 --> Msg2_1["System Message"]
    Conv2 --> Msg2_2["User Message 1"]
    Conv2 --> Msg2_3["Assistant Message 1"]
    Conv3 --> Msg3_1["System Message"]
```

Sources: [src/revChatGPT/V3.py:114-121](), [src/revChatGPT/V3.py:126-135](), [src/revChatGPT/V3.py:194-196]()

## Conversation Flow Example

Below is an example of how conversations are managed during a typical interaction with the API:

```mermaid
sequenceDiagram
    participant Client
    participant Chatbot
    participant OpenAI

    Client->>Chatbot: "Create Chatbot with system_prompt"
    Note over Chatbot: Initializes conversation["default"] with system message

    Client->>Chatbot: "ask('What is AI?')"
    Chatbot->>Chatbot: "add_to_conversation('What is AI?', 'user')"
    Chatbot->>Chatbot: "__truncate_conversation()"
    Chatbot->>OpenAI: "Send conversation history to API"
    OpenAI-->>Chatbot: "Return response"
    Chatbot->>Chatbot: "add_to_conversation(response, 'assistant')"
    Chatbot-->>Client: "Return response"

    Client->>Chatbot: "ask('Give an example')"
    Chatbot->>Chatbot: "add_to_conversation('Give an example', 'user')"
    Chatbot->>Chatbot: "__truncate_conversation()"
    Chatbot->>OpenAI: "Send updated conversation history to API"
    OpenAI-->>Chatbot: "Return response"
    Chatbot->>Chatbot: "add_to_conversation(response, 'assistant')"
    Chatbot-->>Client: "Return response"

    Client->>Chatbot: "rollback(1)"
    Note over Chatbot: Removes last message from conversation

    Client->>Chatbot: "reset()"
    Note over Chatbot: Resets conversation to just system prompt
```

Sources: [src/revChatGPT/V3.py:126-135](), [src/revChatGPT/V3.py:137-149](), [src/revChatGPT/V3.py:371-392](), [src/revChatGPT/V3.py:394-399](), [src/revChatGPT/V3.py:401-407]()

## Saving and Loading Conversations

The V3 API provides methods for saving and loading conversations to/from JSON files:

### Saving

The `save` method saves the Chatbot configuration to a JSON file:

```
def save(self, file: str, *keys: str) -> None:
    with open(file, "w", encoding="utf-8") as f:
        data = {
            key: self.__dict__[key]
            for key in get_filtered_keys_from_object(self, *keys)
        }
        data["session"] = data["proxy"]
        del data["aclient"]
        json.dump(data, f, indent=2)
```

Sources: [src/revChatGPT/V3.py:409-427]()

### Loading

The `load` method loads the Chatbot configuration from a JSON file:

```
def load(self, file: Path, *keys_: str) -> None:
    with open(file, encoding="utf-8") as f:
        loaded_config = json.load(f)
        keys = get_filtered_keys_from_object(self, *keys_)
        # ... handle session/proxy ...
        self.__dict__.update({key: loaded_config[key] for key in keys})
```

Sources: [src/revChatGPT/V3.py:428-462]()

## CLI Mode Conversation Management

The CLI mode, implemented in the `ChatbotCLI` class, extends the Chatbot class with additional methods for managing conversations through a command-line interface.

### Commands

The CLI mode adds commands for managing conversations:

| Command | Description |
|---------|-------------|
| `!reset` | Reset the conversation to just the system prompt |
| `!rollback n` | Remove the last n messages from the conversation |
| `!config` | Display the current configuration, including token count |
| `!save file [keys]` | Save configuration to a JSON file |
| `!load file [keys]` | Load configuration from a JSON file |

Sources: [src/revChatGPT/V3.py:465-562](), [src/revChatGPT/V3.py:519-562]()

### Configuration Display

The CLI mode includes a method to display the current conversation state, including ID, message count, token usage, and estimated cost:

```
def print_config(self, convo_id: str = "default") -> None:
    print(
        f"""
ChatGPT Configuration:
  Conversation ID:  {convo_id}
  Messages:         {len(self.conversation[convo_id])}
  Tokens used:      {( num_tokens := self.get_token_count(convo_id) )} / {self.max_tokens}
  Cost:             {"${:.5f}".format(( num_tokens / 1000 ) * 0.002)}
  Engine:           {self.engine}
  Temperature:      {self.temperature}
  Top_p:            {self.top_p}
  Reply count:      {self.reply_count}
        """,
    )
```

Sources: [src/revChatGPT/V3.py:470-486]()

## Best Practices for Conversation Management

When working with the V3 API's conversation management:

1. Use separate conversation IDs for independent conversation threads
2. Periodically check token counts for long-running conversations
3. Consider using the `reset()` method for conversations that are no longer needed to free memory
4. Use `rollback()` selectively to maintain context while removing incorrect or unwanted exchanges
5. When saving conversations, be mindful of privacy considerations with sensitive information

Sources: [src/revChatGPT/V3.py:126-135](), [src/revChatGPT/V3.py:394-399](), [src/revChatGPT/V3.py:401-407](), [src/revChatGPT/V3.py:409-427]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)
- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)
- [src/revChatGPT/__main__.py](src/revChatGPT/__main__.py)

</details>



This page documents the Command Line Interface (CLI) for revChatGPT, which allows users to interact with ChatGPT directly from the terminal. The CLI supports both V1 (reverse-engineered web interface) and V3 (official API) modes of operation.

For information about programmatic API usage rather than command-line usage, see [API Modules](#3).

## Overview

The revChatGPT CLI provides a terminal-based interface for interacting with ChatGPT through two distinct interfaces:

1. **V1 Mode** - Uses a reverse-engineered approach to access ChatGPT through the web interface
2. **V3 Mode** - Uses the official OpenAI API to access ChatGPT

The CLI entry point determines which mode to use based on user input or command-line arguments, then initializes the appropriate subsystem.

### CLI System Architecture

```mermaid
graph TB
    User["User/Terminal"] --> CLI["CLI Entry Point\n__main__.py:main()"]
    CLI --> V1CLI["V1 CLI Mode\nV1.main()"]
    CLI --> V3CLI["V3 CLI Mode\nV3.main()"]
    V1CLI --> V1Chatbot["V1.Chatbot Class\nhandle_commands()"]
    V3CLI --> V3ChatbotCLI["V3.ChatbotCLI Class\nhandle_commands()"]
    V1Chatbot --> CloudflareProxy["Cloudflare Bypass Proxy\nBASE_URL"]
    CloudflareProxy --> OpenAIWebChat["OpenAI Web Chat"]
    V3ChatbotCLI --> OpenAIAPI["OpenAI Official API\nask_stream()"]
```

Sources: [src/revChatGPT/__main__.py:15-62](), [src/revChatGPT/V1.py:1611-1684](), [src/revChatGPT/V3.py:565-756]()

## Starting the CLI

The CLI can be started by running the package directly:

```bash
python -m revChatGPT
```

This will prompt you to choose between V1 and V3 versions. Alternatively, you can specify the version directly using command-line arguments:

```bash
python -m revChatGPT --V1  # For reverse-engineered mode
python -m revChatGPT --V3  # For official API mode
```

### Command Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "__main__.py:main()"
    participant V1 as "V1.main()"
    participant V3 as "V3.main()"
    participant V1Handler as "V1.handle_commands()"
    participant V3Handler as "V3.ChatbotCLI.handle_commands()"
    
    User->>CLI: Start CLI
    CLI->>User: Prompt for version
    User->>CLI: Select version
    
    alt V1 Selected
        CLI->>V1: Initialize V1.main()
        V1->>User: Display welcome message
        loop Command Loop
            User->>V1: Enter command/prompt
            V1->>V1Handler: Process command
            V1Handler->>User: Response
        end
    else V3 Selected
        CLI->>V3: Initialize V3.main()
        V3->>User: Display welcome message
        loop Command Loop
            User->>V3: Enter command/prompt
            V3->>V3Handler: Process command
            V3Handler->>User: Response
        end
    end
```

Sources: [src/revChatGPT/__main__.py:15-62](), [src/revChatGPT/V1.py:1621-1683](), [src/revChatGPT/V3.py:519-556]()

## V1 CLI (Reverse-Engineered API)

The V1 CLI uses the reverse-engineered API to interact with ChatGPT's web interface. It requires authentication through OpenAI's web interface and supports a variety of commands.

### Configuration

The V1 CLI looks for configuration files in the following locations:
- `config.json` in the current directory
- `$XDG_CONFIG_HOME/revChatGPT/config.json`
- `$HOME/.config/revChatGPT/config.json`
- `%HOMEPATH%/.config/revChatGPT/config.json` (Windows)

```mermaid
graph TB
    Start["V1 CLI Start"] --> ConfigCheck{"Config File\nExists?"}
    ConfigCheck -->|"Yes"| LoadConfig["Load Configuration\nV1.configure()"]
    ConfigCheck -->|"No"| Error["Error: No config file found"]
    LoadConfig --> CreateChatbot["Create Chatbot Instance\nV1.Chatbot()"]
    CreateChatbot --> CommandLoop["Command Loop\nhandle_commands()"]
```

The configuration file should contain your authentication details and other settings:

```json
{
    "access_token": "<access_token>",
    "proxy": "<proxy_url_string>",
    "model": "<model_name>",
    "plugin": "<plugin_id>"
}
```

Sources: [src/revChatGPT/V1.py:1590-1607](), [src/revChatGPT/V1.py:1611-1620](), [src/revChatGPT/V1.py:239-267]()

### Available Commands

The V1 CLI supports the following commands:

| Command | Description |
|---------|-------------|
| `!help` | Show the help message |
| `!reset` | Reset the current conversation |
| `!config` | Show the current configuration |
| `!plugins` | Show the current plugins |
| `!switch x` | Switch to plugin x. Need to reset the conversation to activate the plugin |
| `!rollback x` | Rollback the conversation by x messages |
| `!setconversation` | Change the conversation ID |
| `!continue` | Let ChatGPT continue writing |
| `!share` | Create a share link to the current conversation |
| `!exit` | Exit the program |

Sources: [src/revChatGPT/V1.py:1621-1683]()

## V3 CLI (Official API)

The V3 CLI uses the official OpenAI API to interact with ChatGPT. It requires an API key and supports a variety of commands for controlling the conversation and generation parameters.

### Configuration

The V3 CLI accepts configuration through command-line arguments:

```bash
python -m revChatGPT --V3 --api_key=<your_api_key> --temperature=0.7 --model=gpt-3.5-turbo
```

Or by specifying a config file:

```bash
python -m revChatGPT --V3 --config=my_config.json
```

```mermaid
graph TB
    Start["V3 CLI Start"] --> ParseArgs["Parse Command Line Arguments\nargparse"]
    ParseArgs --> ConfigCheck{"Config File\nSpecified?"}
    ConfigCheck -->|"Yes"| LoadConfig["Load Configuration\nV3.ChatbotCLI.load()"]
    ConfigCheck -->|"No"| CreateChatbot["Create ChatbotCLI Instance\nV3.ChatbotCLI()"]
    LoadConfig --> ConfigLoaded["ChatbotCLI with loaded config"]
    CreateChatbot --> CommandLoop["Command Loop\nV3.ChatbotCLI.handle_commands()"]
    ConfigLoaded --> CommandLoop
```

The V3 CLI supports many command-line options, including:

| Option | Description |
|--------|-------------|
| `--api_key` | OpenAI API key |
| `--temperature` | Temperature for response (default: 0.5) |
| `--no_stream` | Disable streaming |
| `--base_prompt` | Base prompt for chatbot |
| `--proxy` | Proxy address |
| `--top_p` | Top p for response (default: 1) |
| `--reply_count` | Number of replies for each prompt (default: 1) |
| `--enable_internet` | Allow ChatGPT to search the internet |
| `--model` | Model to use (default: gpt-3.5-turbo) |
| `--truncate_limit` | Truncation limit for conversation history |

Sources: [src/revChatGPT/V3.py:565-673](), [src/revChatGPT/V3.py:580-645]()

### Available Commands

The V3 CLI supports the following commands during operation:

| Command | Description |
|---------|-------------|
| `!help` | Display the help message |
| `!rollback n` | Rollback the conversation by n messages |
| `!save file [keys]` | Save the Chatbot configuration to a JSON file |
| `!load file [keys]` | Load the Chatbot configuration from a JSON file |
| `!reset` | Reset the conversation |
| `!exit` | Quit chat |
| `!config` | Display the current config |
| `!temperature n` | Set the temperature to n |
| `!top_p n` | Set the top_p to n |
| `!reply_count n` | Set the reply_count to n |
| `!engine engine` | Sets the chat model to engine |

Sources: [src/revChatGPT/V3.py:488-517](), [src/revChatGPT/V3.py:519-562]()

## Command Comparison

Both V1 and V3 CLIs provide commands for managing conversations and controlling the behavior of the chatbot, but there are differences in the available commands:

| Command | V1 | V3 | Description |
|---------|----|----|-------------|
| `!help` | ✓ | ✓ | Show help message |
| `!reset` | ✓ | ✓ | Reset the conversation |
| `!config` | ✓ | ✓ | Show current configuration |
| `!rollback` | ✓ | ✓ | Rollback the conversation |
| `!exit` | ✓ | ✓ | Exit the program |
| `!plugins` | ✓ | × | Show available plugins (V1 only) |
| `!switch` | ✓ | × | Switch to a different plugin (V1 only) |
| `!setconversation` | ✓ | × | Change conversation ID (V1 only) |
| `!continue` | ✓ | × | Continue writing (V1 only) |
| `!share` | ✓ | × | Share the conversation (V1 only) |
| `!save` | × | ✓ | Save configuration (V3 only) |
| `!load` | × | ✓ | Load configuration (V3 only) |
| `!temperature` | × | ✓ | Set temperature (V3 only) |
| `!top_p` | × | ✓ | Set top_p (V3 only) |
| `!reply_count` | × | ✓ | Set reply count (V3 only) |
| `!engine` | × | ✓ | Set chat model (V3 only) |

Sources: [src/revChatGPT/V1.py:1621-1683](), [src/revChatGPT/V3.py:519-562]()

## Input Handling

Both V1 and V3 CLIs use the `get_input()` utility function for reading user input, which provides features like command history and tab completion:

```mermaid
graph TB
    Start["User Input"] --> InputUtil["get_input()\nfrom utils.py"]
    InputUtil --> CommandCheck{"Starts with !?"}
    CommandCheck -->|"Yes"| HandleCommand["handle_commands()\nProcess command"]
    CommandCheck -->|"No"| SendPrompt["Process as prompt\nand send to API"]
    HandleCommand --> DisplayResult["Display result\nor update state"]
    SendPrompt --> StreamResponse["Stream response\nfrom ChatGPT"]
    StreamResponse --> DisplayResponse["Display response\nto user"]
```

The V1 CLI uses the `handle_commands()` function defined in the `V1.py` file, while the V3 CLI uses the `handle_commands()` method of the `ChatbotCLI` class.

Sources: [src/revChatGPT/V1.py:1584-1586](), [src/revChatGPT/V3.py:678-694](), [src/revChatGPT/V1.py:1621-1683](), [src/revChatGPT/V3.py:519-562]()

## Advanced Usage

### Using Custom Prompts

Both V1 and V3 CLIs allow for customization, but in different ways:

- In V3, you can set a custom system prompt with the `--base_prompt` argument:
  ```bash
  python -m revChatGPT --V3 --api_key=<your_api_key> --base_prompt="You are a helpful assistant."
  ```

- For V1, the system prompt is controlled through the ChatGPT web interface, but you can use plugins:
  ```
  !plugins        # List available plugins
  !switch <id>    # Switch to a specific plugin
  ```

Sources: [src/revChatGPT/V3.py:582-602](), [src/revChatGPT/V1.py:1621-1683]()

### Conversation Management

The V1 and V3 CLIs offer different approaches to conversation management:

#### V1 Conversation Management
```
!setconversation <id>  # Switch to a specific conversation
!share                 # Create a share link for the current conversation
!rollback <n>          # Roll back n messages in the conversation
```

#### V3 Conversation Management
```
!save my_convo.json     # Save current configuration and conversation
!load my_convo.json     # Load saved configuration and conversation
!reset                  # Reset the conversation
!rollback <n>           # Roll back n messages in the conversation
```

Sources: [src/revChatGPT/V1.py:1621-1683](), [src/revChatGPT/V3.py:519-562]()

### Parameter Control in V3

The V3 CLI provides commands for fine-tuning generation parameters during runtime:

```
!temperature 0.7  # Set the temperature parameter
!top_p 0.9        # Set the top_p parameter
!reply_count 2    # Generate multiple replies
!engine gpt-4     # Switch to a different model
```

These commands allow for adjusting the behavior of the model without restarting the CLI.

Sources: [src/revChatGPT/V3.py:519-562]()

## Conclusion

The revChatGPT CLI provides a flexible interface for interacting with ChatGPT from the terminal. The V1 mode offers features like plugins and conversation sharing by leveraging the web interface, while the V3 mode provides greater stability and fine-grained control through the official API.

Choose V1 if you need features only available in the web interface, or V3 if you prefer a more reliable experience with the official API and precise control over generation parameters.

---

# Page: Configuration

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

# Page: Asynchronous Usage

# Asynchronous Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)
- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)

</details>



This document provides a comprehensive guide to using the asynchronous capabilities of the revChatGPT library. Asynchronous programming allows for non-blocking operations, which is particularly beneficial when making multiple API calls or when integrating ChatGPT into applications that need to maintain responsiveness. This page covers both the V1 (reverse-engineered) and V3 (official API) asynchronous interfaces.

For information about the basic synchronous usage, see [API Modules](#3).

## Why Use Asynchronous Methods

Asynchronous operations offer several advantages when working with ChatGPT:

1. **Concurrent requests** - Process multiple conversations simultaneously without blocking
2. **Improved responsiveness** - Keep your application responsive while waiting for API responses
3. **Better resource utilization** - More efficient use of system resources during I/O wait times
4. **Streaming compatibility** - Natural integration with streaming frameworks like FastAPI

The library implements asynchronous functionality differently between V1 and V3 APIs, which we'll explore below.

## Asynchronous Architecture

```mermaid
classDiagram
    class "Chatbot" {
        +ask() Generator
        +continue_write() Generator
        +post_messages() Generator
    }
    
    class "AsyncChatbot" {
        +ask() AsyncGenerator
        +continue_write() AsyncGenerator
        +post_messages() AsyncGenerator
    }
    
    class "V3.Chatbot" {
        +ask() str
        +ask_stream() Generator
        +ask_async() str
        +ask_stream_async() AsyncGenerator
    }
    
    "Chatbot" <|-- "AsyncChatbot"
    
    note for "AsyncChatbot" "V1 API: Complete async subclass"
    note for "V3.Chatbot" "V3 API: Dual sync/async methods"
```

Sources: [src/revChatGPT/V1.py:1097-1583](), [src/revChatGPT/V3.py:271-369]()

## V1 Asynchronous API

In the V1 API, asynchronous functionality is implemented through the `AsyncChatbot` class, which inherits from the standard `Chatbot` class.

### Initialization

The AsyncChatbot constructor takes the same parameters as the regular Chatbot:

```mermaid
sequenceDiagram
    participant User
    participant AsyncChatbot
    participant Chatbot
    participant AsyncClient
    
    User->>AsyncChatbot: __init__(config, conversation_id, parent_id, ...)
    AsyncChatbot->>Chatbot: super().__init__(...)
    Note right of Chatbot: Initialize base functionality
    AsyncChatbot->>AsyncClient: Create AsyncClient instance
    Note right of AsyncClient: Replace standard session with async session
```

Sources: [src/revChatGPT/V1.py:1100-1121]()

### Key Asynchronous Methods

The AsyncChatbot class provides asynchronous versions of the main Chatbot methods:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ask()` | AsyncGenerator | Ask a question and receive a streaming response |
| `continue_write()` | AsyncGenerator | Continue the current conversation |
| `post_messages()` | AsyncGenerator | Lower-level method to send custom messages |
| `get_conversations()` | Coroutine→list | Get list of conversations |
| `get_msg_history()` | Coroutine→dict | Get conversation history |

Sources: [src/revChatGPT/V1.py:1314-1367](), [src/revChatGPT/V1.py:1369-1439](), [src/revChatGPT/V1.py:1221-1312]()

### Usage Example

When using the AsyncChatbot, you need to use Python's async/await syntax and typically run your code within an async function:

```python
# Import the AsyncChatbot class
from revChatGPT.V1 import AsyncChatbot

# Create an async function to use the chatbot
async def chat_example():
    # Initialize the chatbot with your configuration
    chatbot = AsyncChatbot(config={
        "access_token": "your_access_token"
    })
    
    # Use async for loop to process streaming responses
    async for response in chatbot.ask("Tell me about asynchronous programming"):
        print(response["message"], end="", flush=True)
    
    # You can also use other async methods
    async for response in chatbot.continue_write():
        print(response["message"], end="", flush=True)

# Run the async function with asyncio
import asyncio
asyncio.run(chat_example())
```

Sources: [src/revChatGPT/V1.py:1314-1367]()

## V3 Asynchronous API

Unlike V1, the V3 API implements asynchronous methods directly within the `Chatbot` class rather than creating a separate subclass.

```mermaid
flowchart TD
    Client["Client Code"]
    
    subgraph "V3.Chatbot"
        AskAsync["ask_async()"]
        AskStreamAsync["ask_stream_async()"]
        
        AskAsync --> AskStreamAsync
        AskStreamAsync --> AsyncClient["httpx.AsyncClient"]
    end
    
    Client --> AskAsync
    Client --> AskStreamAsync
    
    AsyncClient --> OpenAI["OpenAI API"]
```

Sources: [src/revChatGPT/V3.py:271-369]()

### Key Asynchronous Methods

V3 API provides two primary asynchronous methods:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ask_stream_async()` | AsyncGenerator | Stream the response as it's generated |
| `ask_async()` | Coroutine→str | Get the complete response as a string |

Sources: [src/revChatGPT/V3.py:271-348](), [src/revChatGPT/V3.py:350-369]()

### Usage Example

Using the V3 asynchronous methods follows a similar pattern to V1, but with the official API interface:

```python
# Import the Chatbot class from V3
from revChatGPT.V3 import Chatbot

# Create an async function
async def chat_example():
    # Initialize the chatbot
    chatbot = Chatbot(api_key="your_openai_api_key")
    
    # Stream the response with ask_stream_async
    async for chunk in chatbot.ask_stream_async("What are the benefits of async programming?"):
        print(chunk, end="", flush=True)
    
    # Or get the full response with ask_async
    full_response = await chatbot.ask_async("Summarize the key points of asynchronous programming")
    print(full_response)

# Run with asyncio
import asyncio
asyncio.run(chat_example())
```

Sources: [src/revChatGPT/V3.py:271-348](), [src/revChatGPT/V3.py:350-369]()

## Async Implementation Details

Let's examine how the asynchronous functionality is implemented in both APIs.

### V1 AsyncChatbot Implementation

```mermaid
flowchart TD
    subgraph "AsyncChatbot Data Flow"
        Ask["ask(prompt)"] --> PostMessages["post_messages(messages)"]
        PostMessages --> SendRequest["__send_request(data)"]
        
        SendRequest --> Stream["AsyncClient.stream(POST)"]
        Stream --> ResponseProcessing["Process response chunks"]
        ResponseProcessing --> YieldContent["yield content"]
        
        ContinueWrite["continue_write()"] --> SendRequest
    end
```

The AsyncChatbot's implementation replaces the synchronous HTTP session with `httpx.AsyncClient` and modifies the request methods to use `async/await` syntax. It processes streaming responses using asynchronous iteration with `aiter_lines()`.

Sources: [src/revChatGPT/V1.py:1122-1219](), [src/revChatGPT/V1.py:1221-1312]()

### V3 Async Implementation

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant AskStreamAsync as "ask_stream_async()"
    participant AsyncClient as "self.aclient.stream()"
    participant OpenAI as "OpenAI API"
    
    Client->>AskStreamAsync: Call with prompt
    AskStreamAsync->>AskStreamAsync: Add to conversation
    AskStreamAsync->>AskStreamAsync: Truncate if needed
    AskStreamAsync->>AsyncClient: POST request
    AsyncClient->>OpenAI: Stream request
    OpenAI-->>AsyncClient: Stream response
    
    loop For each line in response
        AsyncClient-->>AskStreamAsync: Line of response
        AskStreamAsync->>AskStreamAsync: Parse JSON
        AskStreamAsync->>AskStreamAsync: Extract content
        AskStreamAsync-->>Client: yield content
    end
    
    AskStreamAsync->>AskStreamAsync: Add full response to conversation
```

The V3 API creates an AsyncClient during initialization and provides separate methods for async operations. The `ask_async()` method is built on top of `ask_stream_async()`, collecting all chunks into a complete response.

Sources: [src/revChatGPT/V3.py:271-348](), [src/revChatGPT/V3.py:350-369](), [src/revChatGPT/V3.py:45-114]()

## Comparison: Synchronous vs Asynchronous

Let's compare the key differences between synchronous and asynchronous approaches:

| Feature | Synchronous | Asynchronous |
|---------|-------------|--------------|
| **Execution** | Blocking, sequential | Non-blocking, concurrent |
| **V1 Class** | `Chatbot` | `AsyncChatbot` |
| **V3 Methods** | `ask()`, `ask_stream()` | `ask_async()`, `ask_stream_async()` |
| **Return Types** | `str`, `Generator` | `Coroutine→str`, `AsyncGenerator` |
| **HTTP Client** | `requests.Session`, `httpx.Client` | `httpx.AsyncClient` |
| **Use Case** | Simple scripts, CLI tools | Web apps, GUI apps, concurrent operations |

Sources: [src/revChatGPT/V1.py:234-784](), [src/revChatGPT/V1.py:1097-1583](), [src/revChatGPT/V3.py:40-393]()

## Best Practices

### When to Use Asynchronous Methods

Asynchronous methods are ideal when:

1. Making multiple ChatGPT requests concurrently
2. Integrating with asynchronous frameworks (FastAPI, asyncio, etc.)
3. Building responsive UI applications
4. Processing streaming responses efficiently

### Error Handling

Asynchronous error handling requires special consideration:

```python
async def safe_chat():
    try:
        async for response in chatbot.ask("Your prompt"):
            # Process response
    except Exception as e:
        # Handle errors
        # Note: some errors might be yielded during streaming
        # and don't raise exceptions
```

### Resource Management

When using asynchronous clients, proper cleanup is important:

```python
# V3 API requires manual cleanup of the aclient
async def cleanup_example():
    chatbot = Chatbot(api_key="your_key")
    try:
        # Use chatbot
        result = await chatbot.ask_async("Hello")
    finally:
        # Close the async client
        await chatbot.aclient.aclose()
```

Sources: [src/revChatGPT/V3.py:100-114]()

## Integration Example: Asynchronous Web Server

A common use case for asynchronous methods is integration with web frameworks:

```mermaid
flowchart TD
    subgraph "FastAPI Web Server"
        Endpoint["/chat Endpoint"]
        AsyncHandler["Async Request Handler"]
    end
    
    User["Web User"] --> Endpoint
    Endpoint --> AsyncHandler
    
    subgraph "revChatGPT"
        AsyncHandler --> V1["AsyncChatbot.ask()"]
        AsyncHandler --> V3["V3.Chatbot.ask_stream_async()"]
    end
    
    V1 --> SSE["Server-Sent Events Stream"]
    V3 --> SSE
    SSE --> User
```

The asynchronous API is particularly valuable for web applications as it allows handling multiple concurrent user requests without blocking the server.

## Summary

The revChatGPT library provides robust asynchronous interfaces for both V1 and V3 API variants, enabling efficient integration with modern asynchronous Python applications. The V1 API implements this through a separate `AsyncChatbot` class, while the V3 API provides dedicated async methods within the main `Chatbot` class. Both approaches use `httpx.AsyncClient` for non-blocking HTTP requests and return `AsyncGenerator` objects for streaming responses.

By leveraging these asynchronous capabilities, you can build responsive applications that efficiently handle multiple concurrent ChatGPT conversations.

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)
- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)
- [src/revChatGPT/typings.py](src/revChatGPT/typings.py)
- [tests/debug.bat](tests/debug.bat)

</details>



## Introduction

This document provides a comprehensive overview of the error handling system in the revChatGPT repository. It covers the error class hierarchy, common error types, and how errors are handled in both the V1 (reverse-engineered) and V3 (official API) implementations. This documentation will help developers understand how to properly catch and handle exceptions that may occur during ChatGPT API interactions.

Sources: [src/revChatGPT/typings.py:15-198]()

## Error Class Hierarchy

The error handling system in revChatGPT follows a hierarchical structure, with specialized error types for different scenarios. Understanding this hierarchy is essential for proper error handling.

### Error Type Hierarchy Diagram

```mermaid
classDiagram
    class "ChatbotError" {
        +__init__(*args)
        +add_note() Python 3.11+
    }
    
    class "ActionError" {
        +__init__(*args)
    }
    
    class "ActionNotAllowedError" {
    }
    
    class "ActionRefuseError" {
    }
    
    class "CLIError" {
    }
    
    class "Error" {
        +source: str
        +message: str
        +code: ErrorType|int
        +__init__(source, message, code)
        +__str__()
        +__repr__()
    }
    
    class "AuthenticationError" {
        +__init__(*args)
    }
    
    class "APIConnectionError" {
        +__init__(*args)
    }
    
    class "NotAllowRunning" {
    }
    
    class "ResponseError" {
    }
    
    class "OpenAIError" {
    }
    
    class "RequestError" {
    }
    
    ChatbotError <|-- ActionError
    ChatbotError <|-- CLIError
    ChatbotError <|-- Error
    ChatbotError <|-- AuthenticationError
    ChatbotError <|-- APIConnectionError
    
    ActionError <|-- ActionNotAllowedError
    ActionError <|-- ActionRefuseError
    
    ActionNotAllowedError <|-- NotAllowRunning
    
    APIConnectionError <|-- ResponseError
    APIConnectionError <|-- OpenAIError
    APIConnectionError <|-- RequestError
```

Sources: [src/revChatGPT/typings.py:15-170]()

### Base Error Classes

The error system is built on a few key base classes:

1. **ChatbotError**: The root of all error types in the project. It adds helpful notes about checking input and where to report issues (in Python 3.11+).

2. **ActionError**: Used when operations are blocked for various reasons.

3. **Error**: The base class for exceptions in the V1 module, providing detailed information including:
   - `source`: The component that raised the error
   - `message`: Description of the error
   - `code`: Numeric or enum error code

4. **APIConnectionError**: Used for network-related failures when connecting to the ChatGPT API.

5. **AuthenticationError**: Raised during authentication failures.

Sources: [src/revChatGPT/typings.py:15-137]()

## Error Types Enumeration

The repository defines an `ErrorType` enum to categorize different error scenarios:

```mermaid
classDiagram
    class "ErrorType" {
        USER_ERROR = -1
        UNKNOWN_ERROR = 0
        SERVER_ERROR = 1
        RATE_LIMIT_ERROR = 2
        INVALID_REQUEST_ERROR = 3
        EXPIRED_ACCESS_TOKEN_ERROR = 4
        INVALID_ACCESS_TOKEN_ERROR = 5
        PROHIBITED_CONCURRENT_QUERY_ERROR = 6
        AUTHENTICATION_ERROR = 7
        CLOUDFLARE_ERROR = 8
    }
```

This enumeration is used with the `Error` class to provide more specific error categorization.

Sources: [src/revChatGPT/typings.py:68-83]()

## Error Flow in API Interactions

The following diagram illustrates how errors flow through the system during API interactions:

```mermaid
flowchart TD
    A["User/Application"] --> B["API Request"]
    B --> C{"Request Successful?"}
    
    C -->|"Yes"| D["Process Response"]
    C -->|"No"| E["Error Handling"]
    
    E --> F{"Error Type?"}
    
    F -->|"Authentication"| G["AuthenticationError"]
    F -->|"Network"| H["APIConnectionError"]
    F -->|"Server"| I["Error(SERVER_ERROR)"]
    F -->|"Invalid Token"| J["Error(INVALID_ACCESS_TOKEN_ERROR)"]
    F -->|"Token Expired"| K["Error(EXPIRED_ACCESS_TOKEN_ERROR)"]
    F -->|"Rate Limit"| L["Error(RATE_LIMIT_ERROR)"]
    F -->|"User Input"| M["Error(USER_ERROR)"]
    
    G --> N["Handle Auth Failure"]
    H --> O["Retry or Report Network Issue"]
    I --> P["Report Server Issue"]
    J --> Q["Reauthenticate"]
    K --> R["Refresh Token"]
    L --> S["Wait and Retry"]
    M --> T["Fix Input"]
```

Sources: [src/revChatGPT/V1.py:875-893](), [src/revChatGPT/V3.py:243-246](), [src/revChatGPT/V3.py:317-321]()

## Error Handling in V1 API

The V1 API (reverse-engineered) implements several critical error handling mechanisms:

### Access Token Validation

The V1 API validates access tokens through multiple checks:
1. Parsing the JWT token structure
2. Checking for token expiration
3. Handling invalid tokens

If issues are found, appropriate errors are raised with specific codes from the `ErrorType` enum.

Sources: [src/revChatGPT/V1.py:397-463]()

### HTTP Response Validation

The `__check_response` method validates HTTP responses from the ChatGPT service:

```python
@logger(is_timed=False)
def __check_response(self, response: requests.Response) -> None:
    """Make sure response is success
    Args:
        response (_type_): _description_
    Raises:
        Error: _description_
    """
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as ex:
        error = t.Error(
            source="OpenAI",
            message=response.text,
            code=response.status_code,
        )
        raise error from ex
```

This method wraps HTTP errors in the custom `Error` class, providing clearer context for debugging.

Sources: [src/revChatGPT/V1.py:876-893]()

### Request Handling

During conversations, the V1 API checks for various error conditions:

1. Internal server errors:
```python
if line.lower() == "internal server error":
    log.error(f"Internal Server Error: {line}")
    error = t.Error(
        source="ask",
        message="Internal Server Error",
        code=t.ErrorType.SERVER_ERROR,
    )
    raise error
```

2. Conversation validation errors:
```python
if parent_id and not conversation_id:
    raise t.Error(
        source="User",
        message="conversation_id must be set once parent_id is set",
        code=t.ErrorType.USER_ERROR,
    )
```

Sources: [src/revChatGPT/V1.py:557-568](), [src/revChatGPT/V1.py:673-678](), [src/revChatGPT/V1.py:1147-1153]()

## Error Handling in V3 API

The V3 API (official API wrapper) implements its own error handling approaches:

### API Response Validation

The V3 API validates responses from the official OpenAI API:

```python
if response.status_code != 200:
    raise t.APIConnectionError(
        f"{response.status_code} {response.reason} {response.text}",
    )
```

In the async implementation:
```python
if response.status_code != 200:
    await response.aread()
    raise t.APIConnectionError(
        f"{response.status_code} {response.reason_phrase} {response.text}",
    )
```

Sources: [src/revChatGPT/V3.py:243-246](), [src/revChatGPT/V3.py:317-321]()

### Response JSON Validation

The V3 API also checks for errors in the JSON response:

```python
if "error" in resp:
    raise t.ResponseError(f"{resp['error']}")
```

Sources: [src/revChatGPT/V3.py:334-335]()

### Model Validation

The V3 API ensures that the requested model is supported:

```python
if self.engine not in ENGINES:
    raise NotImplementedError(
        f"Engine {self.engine} is not supported. Select from {ENGINES}",
    )
```

Sources: [src/revChatGPT/V3.py:156-159]()

### System Prompt Validation

The V3 API validates that the system prompt is not too long:

```python
if self.get_token_count("default") > self.max_tokens:
    raise t.ActionRefuseError("System prompt is too long")
```

Sources: [src/revChatGPT/V3.py:123-124]()

## CLI Error Handling

The CLI implementation includes specialized error handling for user interactions:

```python
try:
    main()
except Exception as exc:
    raise t.CLIError("Command line program unknown error") from exc
except KeyboardInterrupt:
    print("\nExiting...")
    sys.exit()
```

Command processing errors are also handled:

```python
try:
    chatbot.handle_commands(prompt)
except (
    requests.exceptions.Timeout,
    requests.exceptions.ConnectionError,
) as err:
    print(f"Error: {err}")
    continue
```

Sources: [src/revChatGPT/V3.py:759-765](), [src/revChatGPT/V3.py:711-718]()

## Exception Annotations

For Python 3.11 and above, the library adds helpful notes to exceptions:

```mermaid
flowchart LR
    A["Exception Raised"] --> B{"Python 3.11+?"}
    B -->|"Yes"| C["Add Notes to Exception"]
    B -->|"No"| D["Standard Exception"]
    C --> E["Add Project URL"]
    C --> F["Add Help Text"]
    E --> G["Raise Exception"]
    F --> G
    D --> G
```

Example annotations include:
- "Please check that the input is correct, or you can resolve this issue by filing an issue"
- "Project URL: https://github.com/acheong08/ChatGPT"
- "Please check if your key is correct, maybe it may not be valid"
- "Please check if there is a problem with your network connection"

Sources: [src/revChatGPT/typings.py:21-26](), [src/revChatGPT/typings.py:37-41](), [src/revChatGPT/typings.py:117-121](), [src/revChatGPT/typings.py:133-137]()

## Best Practices for Handling Errors

When using the revChatGPT library, follow these recommendations for effective error handling:

### Error Handling Patterns

```python
# Basic error handling example
try:
    response = chatbot.ask("Your prompt")
except t.AuthenticationError as e:
    print(f"Authentication failed: {e}")
    # Handle reauthentication
except t.APIConnectionError as e:
    print(f"Connection error: {e}")
    # Handle retry logic
except t.Error as e:
    if e.code == t.ErrorType.RATE_LIMIT_ERROR:
        print("Rate limited, waiting before retry")
        # Implement backoff strategy
    elif e.code == t.ErrorType.SERVER_ERROR:
        print(f"Server error: {e.message}")
    else:
        print(f"Error {e.code}: {e.message}")
except t.ChatbotError as e:
    # Catch any other library-specific errors
    print(f"ChatGPT error: {e}")
```

### Specific Error Types Table

| Error Type | When It Occurs | How to Handle |
|------------|----------------|--------------|
| `AuthenticationError` | Invalid API key, expired token | Re-authenticate with valid credentials |
| `APIConnectionError` | Network issues, timeouts | Implement retry with exponential backoff |
| `Error(RATE_LIMIT_ERROR)` | Too many requests | Wait and retry with backoff |
| `Error(SERVER_ERROR)` | OpenAI server issues | Report issue and retry later |
| `Error(INVALID_ACCESS_TOKEN_ERROR)` | Token validation fails | Re-authenticate |
| `Error(EXPIRED_ACCESS_TOKEN_ERROR)` | Token has expired | Refresh token |
| `ActionRefuseError` | Operation not permitted (e.g., prompt too long) | Modify request parameters |
| `CLIError` | CLI-specific issues | Check command format |

Sources: [src/revChatGPT/V1.py:557-568](), [src/revChatGPT/V3.py:243-246](), [src/revChatGPT/typings.py:15-170]()

## Conclusion

The error handling system in revChatGPT provides a comprehensive framework for detecting, reporting, and handling errors across both the V1 (reverse-engineered) and V3 (official API) implementations. By understanding the error hierarchy and following the recommended best practices, developers can build robust applications that gracefully handle exceptions during ChatGPT API interactions.

For more information about the APIs themselves, see [V1 API (Reverse-Engineered)](#3.1) and [V3 API (Official API Wrapper)](#3.2).

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/revChatGPT/typings.py](src/revChatGPT/typings.py)
- [src/revChatGPT/utils.py](src/revChatGPT/utils.py)
- [tests/debug.bat](tests/debug.bat)

</details>



This page documents the utility functions and classes provided by the revChatGPT library. These utilities serve as supporting components for both the V1 (reverse-engineered) and V3 (official API) implementations, providing common functionality for command-line interaction, error handling, and object introspection.

For information about using the V1 API, see [V1 API (Reverse-Engineered)](#3.1).
For information about using the V3 API, see [V3 API (Official API Wrapper)](#3.2).

## Overview of Utility Components

The revChatGPT utilities consist of two main modules:
1. Command-line interface utilities that enhance user interaction
2. Error handling and type definitions for use throughout the system

```mermaid
graph TD
    subgraph "Utility Components"
        Utils["utils.py\nCLI and Object Utilities"]
        Typings["typings.py\nError Types and Color Formatting"]
    end
    
    subgraph "API Implementations"
        V1["V1 API\n(Reverse-Engineered)"]
        V3["V3 API\n(Official Wrapper)"]
    end
    
    V1 -->|"uses"| Utils
    V1 -->|"uses"| Typings
    V3 -->|"uses"| Utils
    V3 -->|"uses"| Typings
    
    subgraph "CLI Interface"
        CLI["Command Line Interface"]
    end
    
    CLI -->|"uses"| Utils
```

Sources: [src/revChatGPT/utils.py:1-93](), [src/revChatGPT/typings.py:1-199]()

## Command-Line Interface Utilities

The CLI utilities provide enhanced command-line interaction capabilities using the `prompt_toolkit` library. These utilities enable features like:
- Multiline input with history
- Command auto-completion
- Custom keybindings

### Key Components and Relationships

```mermaid
classDiagram
    class PromptSession {
        +prompt()
        +prompt_async()
    }
    
    class WordCompleter {
        +words: list
        +pattern: regex
    }
    
    class KeyBindings {
        +add(key)
    }
    
    class utils {
        +create_keybindings(key)
        +create_session()
        +create_completer(commands, pattern_str)
        +get_input(session, completer, key_bindings)
        +get_input_async(session, completer)
        +get_filtered_keys_from_object(obj, *keys)
    }
    
    utils --> PromptSession: creates
    utils --> WordCompleter: creates
    utils --> KeyBindings: creates
```

Sources: [src/revChatGPT/utils.py:1-52]()

### Input Functions

The `utils.py` module provides two primary input functions:

1. **`get_input()`** - Synchronous multiline input function
   - Parameters:
     - `session`: Optional PromptSession instance
     - `completer`: Optional WordCompleter for command completion
     - `key_bindings`: Optional KeyBindings for custom keyboard shortcuts
   - Returns a string containing the user input

2. **`get_input_async()`** - Asynchronous multiline input function
   - Parameters:
     - `session`: Optional PromptSession instance
     - `completer`: Optional WordCompleter for command completion
   - Returns a string containing the user input

These functions can be used with or without a session. Using a session preserves command history.

Sources: [src/revChatGPT/utils.py:35-70]()

### Helper Functions

Additional helper functions for CLI interaction include:

| Function | Purpose | Parameters | Return Type |
|----------|---------|------------|-------------|
| `create_keybindings()` | Creates keybindings for prompt_toolkit | `key`: Keybinding (default: "c-@" for Ctrl+Space) | KeyBindings |
| `create_session()` | Creates a new prompt session with history | None | PromptSession |
| `create_completer()` | Creates a word completer for auto-completion | `commands`: List of commands, `pattern_str`: Regex pattern | WordCompleter |

Sources: [src/revChatGPT/utils.py:14-32]()

### Object Introspection

The `get_filtered_keys_from_object()` function provides a way to inspect object attributes:

```python
def get_filtered_keys_from_object(obj: object, *keys: str) -> Set[str]:
    """
    Get filtered list of object variable names.
    :param keys: List of keys to include. If the first key is "not", the remaining keys will be removed from the class keys.
    :return: List of class keys.
    """
```

This utility can be used to:
- Get all attributes of an object if no keys are provided
- Get only specific attributes if keys are provided
- Remove specific attributes when the first key is "not"

Sources: [src/revChatGPT/utils.py:73-92]()

## Error Handling

The `typings.py` module defines a comprehensive error handling system for the revChatGPT library. This system consists of a hierarchy of exception classes and an enumeration of error types.

### Error Hierarchy

```mermaid
graph TD
    ChatbotError["ChatbotError\n(Base Exception)"]
    
    ChatbotError --> ActionError["ActionError\n(Blocked Operations)"]
    ChatbotError --> CLIError["CLIError\n(CLI Program Errors)"]
    ChatbotError --> AuthenticationError["AuthenticationError\n(Validation Failures)"]
    ChatbotError --> APIConnectionError["APIConnectionError\n(Network Issues)"]
    ChatbotError --> Error["Error\n(V1 Module Exceptions)"]
    
    ActionError --> ActionNotAllowedError["ActionNotAllowedError"]
    ActionError --> ActionRefuseError["ActionRefuseError"]
    
    ActionNotAllowedError --> NotAllowRunning["NotAllowRunning"]
    
    APIConnectionError --> ResponseError["ResponseError"]
    APIConnectionError --> OpenAIError["OpenAIError"]
    APIConnectionError --> RequestError["RequestError"]
```

Sources: [src/revChatGPT/typings.py:15-170]()

### Error Types Enumeration

The `ErrorType` enum in `typings.py` categorizes different types of errors:

| Error Type | Code | Description |
|------------|------|-------------|
| USER_ERROR | -1 | Error caused by user input |
| UNKNOWN_ERROR | 0 | Uncategorized error |
| SERVER_ERROR | 1 | Error from the server |
| RATE_LIMIT_ERROR | 2 | Too many requests |
| INVALID_REQUEST_ERROR | 3 | Malformed request |
| EXPIRED_ACCESS_TOKEN_ERROR | 4 | Token has expired |
| INVALID_ACCESS_TOKEN_ERROR | 5 | Token is invalid |
| PROHIBITED_CONCURRENT_QUERY_ERROR | 6 | Multiple concurrent queries not allowed |
| AUTHENTICATION_ERROR | 7 | Failed authentication |
| CLOUDFLARE_ERROR | 8 | Cloudflare protection error |

Sources: [src/revChatGPT/typings.py:68-82]()

### Base Error Class

The `Error` class serves as the primary exception class for the V1 module with detailed error information:

```python
class Error(ChatbotError):
    def __init__(
        self,
        source: str,
        message: str,
        *args: object,
        code: Union[ErrorType, int] = ErrorType.UNKNOWN_ERROR,
    ) -> None:
        self.source: str = source
        self.message: str = message
        self.code: ErrorType | int = code
        super().__init__(*args)
```

This class contains:
- `source`: The origin of the error
- `message`: A description of the error
- `code`: An error code (either from `ErrorType` or a custom integer)

Sources: [src/revChatGPT/typings.py:85-106]()

## Terminal Output Formatting

The `Colors` class in `typings.py` provides ANSI color codes for formatting terminal output:

```python
class Colors:
    HEADER = "\033[95m"
    OKBLUE = "\033[94m"
    OKCYAN = "\033[96m"
    OKGREEN = "\033[92m"
    WARNING = "\033[93m"
    FAIL = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"
```

The class automatically disables colors when the `NO_COLOR` environment variable is set, ensuring compatibility with environments that don't support ANSI colors.

Sources: [src/revChatGPT/typings.py:173-198]()

## Integration with revChatGPT System

The utilities module plays a central role in supporting both V1 and V3 APIs, as well as the command-line interface:

```mermaid
flowchart LR
    subgraph "Command Line Interface"
        CLI["CLI Entry Point"]
        CLIFeatures["Command History\nAutocompletion\nCustom Keys"]
    end
    
    subgraph "Error Handling"
        ErrorClasses["Exception Classes"]
        ErrorTypes["Error Types"]
        ColorOutput["Terminal Formatting"]
    end
    
    subgraph "Object Utilities"
        Introspection["Object Introspection"]
    end
    
    subgraph "API Implementations"
        V1["V1 API"]
        V3["V3 API"]
    end
    
    CLI -->|"uses"| CLIFeatures
    
    V1 -->|"throws"| ErrorClasses
    V1 -->|"uses"| Introspection
    V1 -->|"uses"| ColorOutput
    
    V3 -->|"throws"| ErrorClasses
    V3 -->|"uses"| Introspection
    V3 -->|"uses"| ColorOutput
    
    ErrorClasses -->|"categorized by"| ErrorTypes
```

Sources: [src/revChatGPT/utils.py:1-93](), [src/revChatGPT/typings.py:1-199]()

## Summary

The utility modules provide essential supporting functionality for the revChatGPT library:

1. **Command-Line Interface Utilities**:
   - Enhanced input methods with history and auto-completion
   - Custom keybindings for improved user experience
   - Both synchronous and asynchronous input options

2. **Object Introspection**:
   - Filtered access to object attributes
   - Support for inclusion and exclusion patterns

3. **Error Handling**:
   - Comprehensive exception hierarchy
   - Detailed error type classification
   - Informative error messages with source tracking

4. **Terminal Formatting**:
   - ANSI color codes for improved readability
   - Environment-aware color support

These utilities provide a foundation for both the V1 and V3 API implementations, enabling consistent error handling and user interaction across the library.

---

# Page: Recipient Framework

# Recipient Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json.example](config.json.example)
- [docs/README_sp.md](docs/README_sp.md)
- [docs/wiki/Recipient.md](docs/wiki/Recipient.md)

</details>



## Purpose and Scope

The Recipient Framework provides a structured way to extend ChatGPT's functionality by allowing the creation of specialized message handlers called "recipients." These recipients can process messages in specific ways, such as executing Python code or performing other custom tasks that enhance ChatGPT's capabilities.

This framework is primarily designed for developers who want to add custom functionality to ChatGPT conversations by implementing specialized message processing components.

Sources: [docs/wiki/Recipient.md:1-9]()

## Architecture Overview

The Recipient Framework consists of four main components:

1. **RecipientMeta**: A metaclass for the Recipient class
2. **Recipient**: An abstract base class defining the interface for recipients
3. **RecipientManager**: A registry system for managing recipients
4. **PythonRecipient**: A concrete implementation that handles Python code execution

### Class Structure Diagram

```mermaid
classDiagram
    class RecipientMeta {
        +__new__(mcs, name, bases, namespace, **kwargs)
    }
    
    class Recipient {
        <<abstract>>
        +DESCRIPTION: str
        +API_DOCS: str
        +REQUIRED_ARGS: list
        +EXAMPLE_MESSAGES: list
        +RECIPIENT_NAME: str
        +process(message: dict, **kwargs: dict): dict
        +aprocess(message: dict, **kwargs: dict): dict
        -_uuid(): str
    }
    
    class RecipientManager {
        -_registry: dict
        +register(name: str): Callable
        +__getitem__(name: str): Type[Recipient]
        +__setitem__(name: str, recipient_class: Type[Recipient])
        +__delitem__(name: str)
        +available_recipients: dict[str, str]
    }
    
    class PythonRecipient {
        +DESCRIPTION: str
        +API_DOCS: str
        +RECIPIENT_NAME: str
        +process(message: dict, **kwargs: dict): dict
        +aprocess(message: dict, **kwargs: dict): dict
        +_uuid(): str
        +__aenter__(): PythonRecipient
        +__aexit__(exc_type, exc_val, exc_tb): None
    }
    
    RecipientMeta --* Recipient: "metaclass"
    Recipient <|-- PythonRecipient: "inherits"
    RecipientManager o-- Recipient: "manages"
```

Sources: [docs/wiki/Recipient.md:119-174]()

### Message Flow

The following diagram illustrates how messages flow through the Recipient Framework during a conversation with ChatGPT:

```mermaid
sequenceDiagram
    participant User
    participant ChatbotV1 as "V1.Chatbot"
    participant RecipientMgr as "RecipientManager"
    participant Recipient as "Specific Recipient"
    
    User->>ChatbotV1: Send message (ask)
    Note over ChatbotV1: Processes initial response
    ChatbotV1->>User: Returns initial response
    
    alt Response requires recipient processing
        User->>ChatbotV1: Check if end_turn is False
        ChatbotV1->>RecipientMgr: Get recipient by name
        RecipientMgr->>Recipient: Create instance
        ChatbotV1->>Recipient: aprocess(message)
        Recipient->>Recipient: Process message
        Recipient->>ChatbotV1: Return processed message
        ChatbotV1->>ChatbotV1: post_messages([msg])
        ChatbotV1->>User: Return final response
    end
```

Sources: [docs/wiki/Recipient.md:83-116]()

## Core Components

### RecipientMeta

A metaclass that automatically sets the `RECIPIENT_NAME` attribute of the `Recipient` class to the name of the class if not explicitly defined.

Methods:
- `__new__(mcs, name, bases, namespace, **kwargs)`: Creates a new class with the `RECIPIENT_NAME` attribute.

Sources: [docs/wiki/Recipient.md:119-125]()

### Recipient

An abstract base class that defines the interface for all recipients. It provides the basic structure for processing messages and generating responses.

Attributes:
- `DESCRIPTION`: Human-readable description of the recipient.
- `API_DOCS`: Documentation for the recipient API, used by ChatGPT to understand how to use the recipient.
- `REQUIRED_ARGS`: List of required parameters.
- `EXAMPLE_MESSAGES`: Example messages demonstrating usage.
- `RECIPIENT_NAME`: Name identifier for the recipient (defaults to class name).

Methods:
- `process(message: dict, **kwargs: dict) -> dict`: Process a message synchronously.
- `aprocess(message: dict, **kwargs: dict) -> dict`: Process a message asynchronously.
- `_uuid() -> str`: Generate a unique message ID.

Sources: [docs/wiki/Recipient.md:126-142]()

### RecipientManager

A registry system that manages recipient classes. It allows registering, accessing, and removing recipients by name.

Methods:
- `register(name: str) -> Callable`: Decorator for registering recipients.
- `__getitem__(name: str) -> Type[Recipient]`: Access a recipient by name.
- `__setitem__(name: str, recipient_class: Type[Recipient])`: Register a recipient.
- `__delitem__(name: str)`: Unregister a recipient.

Properties:
- `available_recipients`: Dictionary of all registered recipients with descriptions.

Sources: [docs/wiki/Recipient.md:143-157]()

### PythonRecipient

A concrete implementation of `Recipient` that can execute Python code received in messages.

Attributes:
- `DESCRIPTION`: Human-readable description of the recipient.
- `API_DOCS`: API documentation for the Python recipient.
- `RECIPIENT_NAME`: Name identifier (defaults to "python").

Methods:
- `process(message: dict, **kwargs: dict) -> dict`: Not implemented (async only).
- `aprocess(message: dict, **kwargs: dict) -> dict`: Execute Python code asynchronously.
- `__aenter__()`, `__aexit__()`: Async context manager methods.

Sources: [docs/wiki/Recipient.md:158-174]()

## Integration with ChatGPT

The following diagram shows how the Recipient Framework integrates with the overall ChatGPT system architecture:

```mermaid
graph TD
    User("User") --> |"Interacts with"| CLI("Command Line Interface")
    User --> |"Imports"| PythonAPI("Python API")
    
    CLI --> V1CLI("V1 CLI Interface")
    PythonAPI --> V1API("V1 Chatbot API")
    
    V1API --> |"Uses"| RecipientFramework("Recipient Framework")
    
    RecipientFramework --> |"Contains"| RecipientMeta("RecipientMeta")
    RecipientFramework --> |"Contains"| RecipientClass("Recipient class")
    RecipientFramework --> |"Contains"| RecipientManager("RecipientManager")
    RecipientFramework --> |"Contains"| PythonRecipient("PythonRecipient")
    
    V1API --> |"Uses"| ChatGPT("OpenAI ChatGPT Web Service")
    
    RecipientClass --> |"Extends to"| CustomRecipient("Custom Recipients")
    
    RecipientManager --> |"Manages"| PythonRecipient
    RecipientManager --> |"Manages"| CustomRecipient
```

Sources: [docs/wiki/Recipient.md:1-17]()

## Usage Examples

### Defining a Custom Recipient

Custom recipients can be created by extending the `Recipient` base class:

```python
# Define a custom recipient by extending the Recipient base class
class CustomRecipient(Recipient):
    DESCRIPTION = "A custom recipient that processes messages in a specific way"
    
    def process(self, message: dict, **kwargs: dict) -> dict:
        # Custom message processing logic here
        return {
            "id": self._uuid(),
            "author": {
                "role": "tool",
                "name": self.RECIPIENT_NAME,
            },
            "content": {"content_type": "text", "parts": ["success"]},
        }
        
    async def aprocess(self, message: dict, **kwargs: dict) -> dict:
        raise NotImplementedError("Please call the process method instead.")
```

Sources: [docs/wiki/Recipient.md:19-35]()

### Registering Recipients

Recipients can be registered in two ways:

1. Using the `__setitem__` method:

```python
# Create a recipient manager instance
manager = RecipientManager()
# Register the custom recipient with the manager
manager["custom"] = CustomRecipient()
```

2. Using the decorator pattern:

```python
@manager.register("another_custom")
class AsyncCustomRecipient(CustomRecipient):
    async def aprocess(self, message: dict, **kwargs: dict) -> dict:
        # Custom asynchronous message processing logic
        return {
            "id": self._uuid(),
            "author": {
                "role": "tool",
                "name": self.RECIPIENT_NAME,
            },
            "content": {"content_type": "text", "parts": ["success"]},
        }
```

Sources: [docs/wiki/Recipient.md:36-58]()

### Using a Recipient in a Conversation

The following example shows how to use the PythonRecipient in a conversation with ChatGPT:

```python
# Register the recipient with the chatbot
cbt.recipients["python"] = PythonRecipient
# Get a recipient instance
python = cbt.recipients["python"]()

# Create API documentation to inform ChatGPT about the available recipient
api_docs = f"""
Knowledge cutoff: 2021-09
Current date: {datetime.datetime.now().strftime("%Y-%m-%d")}

###Available Tools:
python

{python.API_DOCS}
"""

# Notify ChatGPT about the recipient
for _ in cbt.ask("You are ChatGPT." + api_docs):
    pass
    
# Ask ChatGPT to use the python recipient
result = {}
for _ in cbt.ask("Please calculate 27! + 8! by using python."):
    result = _

# Process recipient requests
times = 0
while not result.get("end_turn", True):
    times += 1
    recipient_name = result["recipient"]
    if times >= 3:  # Avoid infinite loops
        break

    if recipient_name == "python":
        # Execute the code and get the result
        msg = asyncio.get_event_loop().run_until_complete(
            python.aprocess(message=result.copy())
        )

    # Send the result back to ChatGPT
    for _ in cbt.post_messages([msg]):
        result = _

# Display the final answer
print(result['message'])
```

Sources: [docs/wiki/Recipient.md:60-116]()

## Key Features and Benefits

| Feature | Description | Benefit |
|---------|-------------|---------|
| Extensibility | Create custom recipients for specific tasks | Extend ChatGPT's capabilities beyond its built-in functionality |
| Registry System | Manage multiple recipients via the RecipientManager | Easily organize and access different recipients |
| Python Code Execution | Execute Python code via PythonRecipient | Perform complex calculations or data processing |
| Asynchronous Processing | Support for async operations | Handle long-running tasks efficiently |
| Standard Message Format | Consistent message structure | Ensure compatibility between different recipients |
| UUID Generation | Automatic message ID generation | Maintain proper message threading and organization |

Sources: [docs/wiki/Recipient.md:126-174]()

## Best Practices

1. **Security Considerations**: When implementing custom recipients, especially those that execute code like PythonRecipient, implement proper security measures to prevent malicious code execution.

2. **Error Handling**: Implement robust error handling in your recipient implementations to avoid crashes when processing messages.

3. **Documentation**: Provide clear and comprehensive API_DOCS for your recipients so that ChatGPT can effectively understand how to use them.

4. **Asynchronous Support**: Implement both `process` and `aprocess` methods when possible to support both synchronous and asynchronous workflows.

5. **Resource Management**: Use context managers (`__aenter__`, `__aexit__`) for recipients that require resource allocation and cleanup.

Sources: [docs/wiki/Recipient.md:1-17](), [docs/wiki/Recipient.md:158-174]()

## Conclusion

The Recipient Framework provides a powerful extension mechanism for the revChatGPT repository, allowing developers to create specialized handlers that can process messages in custom ways. By implementing the `Recipient` interface and registering with the `RecipientManager`, developers can significantly enhance ChatGPT's capabilities, enabling it to perform tasks like executing Python code, accessing external data sources, or implementing specialized business logic.

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [Makefile](Makefile)
- [docs/view.gif](docs/view.gif)
- [docs/wiki/Home.md](docs/wiki/Home.md)
- [docs/wiki/V3.md](docs/wiki/V3.md)

</details>



This document provides a comprehensive guide for developers who want to contribute to the revChatGPT project. It covers the development environment setup, coding guidelines, testing procedures, pull request workflow, and the CI/CD pipeline.

## Environment Setup

To contribute to revChatGPT, you'll need to set up a proper development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/acheong08/ChatGPT.git
   cd ChatGPT
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies using the Makefile:
   ```bash
   make init
   ```

This command installs all necessary dependencies, including development tools like flake8 and black.

Sources: [Makefile:1-6]()

## Code Style Guidelines

The project follows PEP 8 style guidelines with some customizations:

- Maximum line length: 127 characters
- Uses Black for code formatting
- Uses Flake8 for linting

You can run the linting checks with:

```bash
make ci
```

VS Code is the recommended IDE with appropriate settings already configured in the repository.

Sources: [.vscode/settings.json:1-37](), [Makefile:7-11]()

## Development Workflow

The diagram below illustrates the recommended development workflow:

```mermaid
flowchart TD
    Start["Start Development"] --> Fork["Fork Repository"]
    Fork --> Clone["Clone Fork Locally"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Develop["Make Changes"]
    Develop --> Test["Run Tests"]
    Test --> Lint["Run Linting Checks"]
    Lint --> Build["Build Package"]
    Build --> Commit["Commit Changes"]
    Commit --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
```

Sources: [.github/workflows/python-publish.yml:13-19]()

## Testing and Building

Before submitting a pull request, verify your changes:

1. Build the package:
   ```bash
   make build
   ```

2. Run linting checks:
   ```bash
   make ci
   ```

These steps help ensure your contribution will pass the automated CI checks.

Sources: [Makefile:7-11]()

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration and deployment:

### CI/CD Process Overview

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"] 
        Push["Push to Main"]
        Release["Release Published"]
    end
    
    subgraph "Workflows"
        CI["CI Workflow"]
        Deploy["Deployment Workflow"]
        CodeQL["CodeQL Security Analysis"]
    end
    
    PR --> CI
    Push --> CI
    Push --> CodeQL
    Release --> Deploy
    
    CI --> CIOutcome["Pass/Fail Status"]
    Deploy --> PyPI["Package on PyPI"]
    CodeQL --> Security["Security Report"]
```

Sources: [.github/workflows/python-publish.yml:1-64](), [.github/workflows/codeql.yml:1-26]()

## GitHub Actions Workflow Details

The project uses two main GitHub Action workflows:

```mermaid
flowchart TD
    subgraph "CI_Workflow" ["CI Workflow (python-publish.yml)"]
        CI_matrix["Matrix: Python 3.9/3.11 on Ubuntu/Windows"] --> CI_checkout["Checkout Code"]
        CI_checkout --> CI_setup["Setup Python"]
        CI_setup --> CI_deps["Install Dependencies (make)"]
        CI_deps --> CI_build["Build Package (make build)"]
        CI_build --> CI_syntax["Syntax Check (make ci)"]
    end
    
    subgraph "Deploy_Workflow" ["Deploy Workflow (python-publish.yml)"]
        Deploy_start["Triggered by Release"] --> Deploy_checkout["Checkout Code"]
        Deploy_checkout --> Deploy_setup["Setup Python 3.11"]
        Deploy_setup --> Deploy_deps["Install Dependencies"]
        Deploy_deps --> Deploy_build["Build Package"]
        Deploy_build --> Deploy_publish["Publish to PyPI"]
    end
```

Sources: [.github/workflows/python-publish.yml:25-63]()

### CI Workflow

The CI workflow runs on pull requests and pushes to the main branch that modify Python files, tests, or workflows. It:

1. Runs on a matrix of environments (Ubuntu/Windows with Python 3.9/3.11)
2. Installs dependencies using `make`
3. Builds the package using `make build`
4. Runs syntax checks using `make ci`

### Deployment Workflow

The deployment workflow is triggered when a new release is published:

1. Sets up Python 3.11 on Ubuntu
2. Installs dependencies
3. Builds the package
4. Publishes to PyPI using the PyPI API token

Sources: [.github/workflows/python-publish.yml:46-63]()

## Release Process

To release a new version:

1. Update version information in the codebase
2. Create a new release on GitHub with a tag matching the version number
3. The GitHub Actions workflow will automatically publish the package to PyPI

The project follows semantic versioning (MAJOR.MINOR.PATCH).

Sources: [.github/workflows/python-publish.yml:3-5]()

## Code Organization

The following diagram shows how development concepts relate to code files:

```mermaid
flowchart TD
    subgraph "Development_Concept" ["Development Concepts"]
        Environment["Development Environment"]
        Style["Code Style"]
        Build["Build Process"]
        CI_CD["CI/CD Pipeline"]
    end
    
    subgraph "Code_Entity" ["Code Entities"]
        Makefile["Makefile"]
        VSCode[".vscode/settings.json"]
        Gitignore[".gitignore"]
        PythonPublish[".github/workflows/python-publish.yml"]
        CodeQL[".github/workflows/codeql.yml"]
    end
    
    Environment --> Makefile
    Environment --> Gitignore
    Style --> VSCode
    Build --> Makefile
    CI_CD --> PythonPublish
    CI_CD --> CodeQL
```

Sources: [.github/workflows/python-publish.yml:1-64](), [Makefile:1-11](), [.vscode/settings.json:1-37](), [.github/workflows/codeql.yml:1-26](), [.gitignore:1-145]()

## Makefile Targets

The project uses a Makefile to standardize common development tasks:

| Target | Description | Usage |
|--------|-------------|-------|
| `init` | Installs dependencies | `make init` |
| `build` | Builds the package | `make build` |
| `ci` | Runs linting checks | `make ci` |

Sources: [Makefile:1-11]()

## Security Practices

The project uses GitHub's CodeQL for security scanning. This automated workflow runs daily to identify potential security vulnerabilities in the codebase.

Sources: [.github/workflows/codeql.yml:1-26]()

## Pull Request Guidelines

When creating a pull request:

1. Ensure the PR title clearly describes the change
2. Provide a detailed description of changes in the PR body
3. Make sure all CI checks pass
4. Keep changes focused on a single goal
5. Follow the code style guidelines

Pull requests are triggered on paths including:
- `src/**`
- `*.py`
- `test/**`
- `.github/workflows/**`

Sources: [.github/workflows/python-publish.yml:13-19]()

## Contribution Tips

1. Check existing issues before starting work
2. For significant changes, open an issue first to discuss the approach
3. Write clear, descriptive commit messages
4. Document new features or API changes
5. Add tests for new functionality