<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 6 Asynchronous Usage · fetched 2026-11-19 -->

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

