<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 1 Overview · fetched 2026-11-19 -->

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

