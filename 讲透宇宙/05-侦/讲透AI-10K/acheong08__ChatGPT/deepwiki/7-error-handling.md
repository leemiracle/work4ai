<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 7 Error Handling · fetched 2026-11-19 -->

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

