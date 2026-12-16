<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP · page 5 API Client · fetched 2026-12-14 -->

# API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/exceptions.py](minimax_mcp/exceptions.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document describes the `MinimaxAPIClient`, which serves as the crucial communication layer between the MiniMax MCP Server tools and MiniMax's external APIs. The client handles authentication, request formatting, response processing, and error management when interacting with MiniMax's generation services.

## Overview

The `MinimaxAPIClient` is the foundational component responsible for all API communication in the MiniMax MCP system. It provides a standardized interface for making authenticated requests to MiniMax's various API endpoints, handling responses, and managing errors.

```mermaid
graph TD
    subgraph "minimax_mcp/server.py"
        Tools["MCP Tools<br>(text_to_audio, voice_clone, etc.)"]
    end

    subgraph "minimax_mcp/client.py"
        Client["MinimaxAPIClient"]
        MakeReq["_make_request()"]
    end
    
    subgraph "External MiniMax Services"
        TTS["/v1/t2a_v2"]
        VC["/v1/voice_cloning"]
        VG["/v1/video_generation"]
        IG["/v1/image_generation"]
    end
    
    Tools -->|"Calls post()/get()"| Client
    Client -->|"Internal call"| MakeReq
    MakeReq -->|"HTTP POST/GET"| TTS
    MakeReq -->|"HTTP POST/GET"| VC
    MakeReq -->|"HTTP POST/GET"| VG
    MakeReq -->|"HTTP POST/GET"| IG
```

Sources: [minimax_mcp/client.py:1-95](), [minimax_mcp/server.py:46-47]()

## Client Architecture

The `MinimaxAPIClient` is designed as a flexible HTTP client that maintains session state using `requests.Session`, handles authentication via Bearer tokens, and provides standardized methods for interacting with MiniMax APIs.

```mermaid
classDiagram
    class MinimaxAPIClient {
        +String api_key
        +String api_host
        +Session session
        +__init__(api_key, api_host)
        +get(endpoint, **kwargs) Dict
        +post(endpoint, **kwargs) Dict
        -_make_request(method, endpoint, **kwargs) Dict
    }
    
    class MinimaxAPIError {
        <<Exception>>
    }
    
    class MinimaxAuthError {
        <<Exception>>
    }
    
    class MinimaxRequestError {
        <<Exception>>
    }
    
    MinimaxAPIError <|-- MinimaxAuthError
    MinimaxAPIError <|-- MinimaxRequestError
    MinimaxAPIError <|-- MinimaxTimeoutError
    MinimaxAPIError <|-- MinimaxValidationError
    
    MinimaxAPIClient ..> MinimaxAuthError : raises
    MinimaxAPIClient ..> MinimaxRequestError : raises
```

Sources: [minimax_mcp/client.py:7-24](), [minimax_mcp/exceptions.py:1-25]()

## Request Flow

The following sequence diagram illustrates how the `MinimaxAPIClient` processes requests and handles responses, specifically focusing on the `base_resp` validation logic.

```mermaid
sequenceDiagram
    participant Tool as MCP Tool (server.py)
    participant Client as MinimaxAPIClient (client.py)
    participant API as MiniMax API Endpoint
    
    Tool->>Client: post(endpoint, json=payload)
    Client->>Client: _make_request("POST", endpoint)
    Client->>Client: Set 'MM-API-Source': 'Minimax-MCP'
    Client->>API: HTTP POST (with Bearer Token)
    API->>Client: 200 OK (JSON Body)
    
    alt HTTP Error (4xx/5xx)
        Client->>Tool: raise MinimaxRequestError
    else HTTP Success
        Client->>Client: Parse JSON
        alt base_resp.status_code == 0
            Client->>Tool: Return data dict
        else base_resp.status_code == 1004
            Client->>Tool: raise MinimaxAuthError
        else base_resp.status_code == 2038
            Client->>Tool: raise MinimaxRequestError (Verification Required)
        end
    end
```

Sources: [minimax_mcp/client.py:25-88](), [minimax_mcp/server.py:114-115]()

## Initialization and Authentication

The client requires an `api_key` and `api_host` for initialization. It automatically sets up a `requests.Session` with persistent headers.

### Authentication Headers
The client initializes with two mandatory headers:
1. `Authorization`: `Bearer {api_key}` for identity verification [minimax_mcp/client.py:21]().
2. `MM-API-Source`: `Minimax-MCP` to identify the client origin [minimax_mcp/client.py:22]().

### Initialization Example
The server initializes the client using environment variables:
```python
# From minimax_mcp/server.py
api_client = MinimaxAPIClient(api_key, api_host)
```
Sources: [minimax_mcp/server.py:46](), [minimax_mcp/client.py:10-23]()

## Request Methods

`MinimaxAPIClient` provides wrapper methods for HTTP verbs:

| Method | Implementation | Usage |
|--------|----------------|-------|
| `get(endpoint, **kwargs)` | `_make_request("GET", ...)` | Used for polling or fetching status [minimax_mcp/client.py:89-91]() |
| `post(endpoint, **kwargs)` | `_make_request("POST", ...)` | Used for generation tasks and uploads [minimax_mcp/client.py:93-95]() |

### Implementation Details: `_make_request`
The internal `_make_request` method handles dynamic header management for file uploads:
- **JSON Requests**: Sets `Content-Type: application/json` if no files are present [minimax_mcp/client.py:49-50]().
- **File Uploads**: Removes `Content-Type` to allow the `requests` library to automatically generate the `multipart/form-data` boundary [minimax_mcp/client.py:51-54]().

Sources: [minimax_mcp/client.py:25-88]()

## Error Handling and Exception Hierarchy

The client implements a specialized exception hierarchy defined in `minimax_mcp/exceptions.py`.

### Exception Classes
- `MinimaxAPIError`: The base class for all client-related exceptions [minimax_mcp/exceptions.py:3-5]().
- `MinimaxAuthError`: Raised when authentication fails (API Key/Host issues) [minimax_mcp/exceptions.py:7-9]().
- `MinimaxRequestError`: Raised for general request failures or business logic errors [minimax_mcp/exceptions.py:11-13]().
- `MinimaxTimeoutError`: For network or processing timeouts [minimax_mcp/exceptions.py:15-17]().
- `MinimaxValidationError`: For invalid input parameters [minimax_mcp/exceptions.py:19-21]().

### Status Code Mapping
The client inspects the `base_resp` object in the JSON response to map MiniMax-specific error codes:

| Status Code | Exception | Message Detail |
|-------------|-----------|----------------|
| `1004` | `MinimaxAuthError` | "please check your API key and API host" [minimax_mcp/client.py:68-72]() |
| `2038` | `MinimaxRequestError` | "should complete real-name verification" [minimax_mcp/client.py:73-77]() |
| `!= 0` | `MinimaxRequestError` | Generic error with code and message [minimax_mcp/client.py:78-82]() |

All exceptions raised from `_make_request` include the `Trace-Id` from response headers to facilitate debugging [minimax_mcp/client.py:71,76,81]().

Sources: [minimax_mcp/client.py:64-87](), [minimax_mcp/exceptions.py:1-25]()

## Usage in Tools

The client is used throughout `minimax_mcp/server.py`. A typical tool implementation follows this pattern:

1. **Prepare Payload**: Construct the dictionary of parameters.
2. **Call Client**: Invoke `api_client.post()` or `api_client.get()`.
3. **Handle Response**: Extract data from the returned dictionary.
4. **Catch Exceptions**: Wrap the call in a try-except block to handle `MinimaxAPIError`.

```python
# Example from minimax_mcp/server.py:113-115
try:
    response_data = api_client.post("/v1/t2a_v2", json=payload)
    audio_data = response_data.get('data', {}).get('audio', '')
except MinimaxAPIError as e:
    # Handle error...
```

Sources: [minimax_mcp/server.py:113-144](), [minimax_mcp/server.py:159-160]()

---

