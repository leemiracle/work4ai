<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 8 Utilities · fetched 2026-11-19 -->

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

