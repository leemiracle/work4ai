<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 12 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [README.md](README.md)

</details>



This guide provides information for developers who wish to contribute to or extend the LLMxMapReduce system. It covers development environment setup, project structure, coding conventions, testing practices, and guidelines for extending the system with new capabilities. For architectural details, see page 3. For information on specific components, refer to pages 4-8.

## Logging System

The LLMxMapReduce system uses a custom logging configuration to provide consistent and informative log output across all components. The logging system is defined in the logger module and provides formatted console output for debugging and monitoring.

### Logger Configuration

The logger is configured with a custom formatter that includes timestamp, log level, source location, and message. The system sets up root-level logging that outputs to stdout with an INFO level default.

```mermaid
flowchart TD
    subgraph "Logger Configuration"
        setup["setup_logger()"] --> remove["Remove existing handlers"]
        remove --> formatter["Create custom formatter"]
        formatter --> handler["Create console handler"]
        handler --> attach["Attach handler to root logger"]
        attach --> level["Set level to INFO"]
        level --> return["Return configured logger"]
    end
    
    subgraph "External Loggers"
        google["google_genai.models logger"]
        httpx["httpx logger"]
        
        google --> warning["Set to WARNING level"]
        httpx --> warning
    end
    
    setup --> export["Export global logger instance"]
```

The logging system also configures third-party loggers (Google Genai and httpx) to WARNING level to reduce noise from external libraries.

Sources: [LLMxMapReduce_V2/src/logger.py:1-26]()

### Logger Usage

The configured logger provides methods for different log levels (info, warning, error, etc.) and automatically includes contextual information like timestamps and source location. This allows for easier debugging and monitoring of the system's behavior.

Example log format:
```
2023-09-15-14:32:45.678 [INFO] [module_name:123]
Log message content here
```

Sources: [LLMxMapReduce_V2/src/logger.py:15-17]()

## Token Counting and API Usage Tracking

The system includes a token counter utility that wraps LLM API calls to track usage. This is important for monitoring costs and understanding resource consumption.

### Token Counter Architecture

The token counter is implemented as a class decorator named `track_completion_calls` that wraps the `completion` method of request classes. It tracks call count and token usage history, presenting this information in a formatted table.

```mermaid
classDiagram
    class RequestWrapper {
        -calls_count
        -token_usage_history
        +completion()
    }
    
    class track_completion_calls {
        <<decorator>>
        +wraps completion method
        +counts API calls
        +logs token usage
    }
    
    track_completion_calls --> RequestWrapper : decorates
    
    class APIClient {
        +completion()
    }
    
    RequestWrapper --> APIClient : delegates to
```

Sources: [LLMxMapReduce_V2/request/token_counter.py:7-37]()

### Token Usage Logging Flow

The token counter captures and displays token usage information in a tabular format. It maintains a history of all API calls and their associated token usage.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Wrapper as "Request Wrapper"
    participant Counter as "Token Counter"
    participant API as "LLM API"
    participant Logger as "Logger"
    
    Client->>Wrapper: completion(messages, **kwargs)
    Wrapper->>Counter: Intercept call
    Counter->>API: Original completion call
    API-->>Counter: Response with token usage
    Counter->>Counter: Increment calls_count
    Counter->>Counter: Store token usage
    Counter->>Logger: Log call count
    Counter->>Logger: Log token usage table
    Counter-->>Client: Return API response
```

The token counter logs:
1. The total number of API calls made
2. A table showing token usage for each call, including:
   - Completion tokens
   - Prompt tokens
   - Total tokens

Sources: [LLMxMapReduce_V2/request/token_counter.py:10-33]()

## Error Handling and Retry Logic

The LLMxMapReduce system uses the tenacity library to implement robust error handling and retry logic for API calls, particularly for the local model interface.

### Retry Configuration

The local request implementation uses the tenacity decorator to configure retry behavior with:
- Exponential backoff (multiplier of 2, max wait of 60 seconds)
- Up to 30 retry attempts
- Specific exception types triggering retries (JSONDecodeError, HTTPError)

```mermaid
flowchart TD
    subgraph "LocalRequest Error Handling"
        call["API Call"] --> error{Error?}
        error -->|No| success["Return result"]
        error -->|Yes| check{Retryable?}
        check -->|No| fail["Raise exception"]
        check -->|Yes| backoff["Calculate backoff"]
        backoff --> attempts{Max attempts?}
        attempts -->|No| retry["Retry request"]
        attempts -->|Yes| giveup["Give up and raise"]
        
        retry --> call
    end
    
    subgraph "Exception Types"
        json["JSONDecodeError"]
        http["HTTPError"]
        other["Other Exceptions"]
        
        json --> retryable["Retryable"]
        http --> retryable
        other --> nonretry["Non-retryable"]
    end
```

Sources: [LLMxMapReduce_V2/request/local.py:23-49]()

### Exception Handling

The system implements a layered approach to exception handling:
1. Specific handling for JSONDecodeError (with detailed error logging)
2. Handling for HTTPError (with warning-level logging)
3. Catch-all exception handling for unexpected errors

This ensures that error information is properly captured while still allowing for appropriate retry behavior.

Sources: [LLMxMapReduce_V2/request/local.py:38-48]()

## Integration with Request System

The utilities are tightly integrated with the request system to provide comprehensive monitoring and error handling. The token counter is particularly important for API-based LLM providers (OpenAI, Google), while the local model implementation has a simpler token counting approach.

```mermaid
graph TD
    subgraph "Request System with Utilities"
        req["RequestWrapper"]
        openai["OpenAIRequest"]
        google["GoogleRequest"]
        local["LocalRequest"]
        
        req --> openai
        req --> google
        req --> local
    end
    
    subgraph "Utilities"
        token["Token Counter"]
        logger["Logging System"]
        retry["Retry Logic"]
    end
    
    token --> openai
    token --> google
    token -.-> local
    
    logger --> req
    logger --> openai
    logger --> google
    logger --> local
    
    retry --> local
    
    style req fill:#f9f9f9
    style openai fill:#f9f9f9
    style google fill:#f9f9f9
    style local fill:#f9f9f9
    style token fill:#f9f9f9
    style logger fill:#f9f9f9
    style retry fill:#f9f9f9
```

Note: The token counter integration with LocalRequest is shown as a dotted line because, as noted in the code, "Token counter is not supported in LocalRequest, each request will be counted as 1 token."

Sources: [LLMxMapReduce_V2/request/local.py:22](), [LLMxMapReduce_V2/request/token_counter.py:7-37]()

## Summary

The utilities in LLMxMapReduce provide essential infrastructure support through:

| Utility | Primary Function | Key Features |
|---------|-----------------|--------------|
| Logging System | System monitoring | Custom formatting, console output, level filtering |
| Token Counter | Usage tracking | API call counting, token usage history, tabular output |
| Error Handling | System robustness | Retry with exponential backoff, specific exception handling |

These utilities work behind the scenes to ensure the system operates reliably while providing valuable debugging and monitoring information.