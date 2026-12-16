<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 3 API Modules · fetched 2026-11-19 -->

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

