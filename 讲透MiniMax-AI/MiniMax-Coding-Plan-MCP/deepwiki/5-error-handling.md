<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 5 Error Handling · fetched 2026-12-14 -->

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/exceptions.py](minimax_mcp/exceptions.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This page documents the error handling architecture of the minimax-coding-plan-mcp server. It covers the custom exception hierarchy, error detection and propagation strategies across different system layers, and how errors are ultimately formatted for MCP clients. For detailed information about specific exception types and their meanings, see [Exception Types](#5.1). For practical troubleshooting guidance and common error scenarios, see [Common Issues and Troubleshooting](#5.2).

The error handling system ensures that failures at any layer—startup validation, API communication, or tool execution—are properly captured, categorized, and reported to MCP clients in a consistent format.

---

## Error Handling Philosophy

The system employs a multi-layered error handling strategy:

1. **Early Validation**: Critical configuration errors are detected at startup before the server begins accepting requests
2. **Type-Safe Exceptions**: Custom exception hierarchy provides semantic clarity about error sources
3. **API Error Translation**: HTTP and API-specific errors are translated to domain exceptions
4. **Protocol Compliance**: All errors are converted to `TextContent` responses to maintain MCP protocol contracts

This approach ensures that errors are caught as early as possible and always result in actionable feedback to the client.

---

## Exception Hierarchy

The system defines a custom exception hierarchy rooted at `MinimaxAPIError`:

**Exception Class Diagram**

```mermaid
classDiagram
    class Exception {
        <<builtin>>
    }
    
    class MinimaxAPIError {
        +str message
        Base exception for all API errors
    }
    
    class MinimaxAuthError {
        +str message
        Authentication failures
    }
    
    class MinimaxRequestError {
        +str message
        Request validation and API errors
    }
    
    class MinimaxTimeoutError {
        +str message
        Timeout errors
    }
    
    class MinimaxValidationError {
        +str message
        Input validation errors
    }
    
    class MinimaxMcpError {
        +str message
        MCP-specific errors
    }
    
    Exception <|-- MinimaxAPIError
    MinimaxAPIError <|-- MinimaxAuthError
    MinimaxAPIError <|-- MinimaxRequestError
    MinimaxAPIError <|-- MinimaxTimeoutError
    MinimaxAPIError <|-- MinimaxValidationError
    MinimaxAPIError <|-- MinimaxMcpError
```

**Sources:** [minimax_mcp/exceptions.py:1-25]()

| Exception Class | Purpose | Typical Causes |
|----------------|---------|----------------|
| `MinimaxAPIError` | Base class for all custom exceptions | Never raised directly |
| `MinimaxAuthError` | Authentication and authorization failures | Invalid API key, regional mismatch, expired credentials |
| `MinimaxRequestError` | Request validation and API errors | Missing parameters, invalid formats, API error responses |
| `MinimaxTimeoutError` | Network or API timeouts | Slow network, API overload |
| `MinimaxValidationError` | Input validation failures | Type errors, format violations |
| `MinimaxMcpError` | MCP protocol violations | Internal server errors |

---

## Error Handling Layers

The system implements error handling at three distinct layers, each with specific responsibilities:

**Error Handling Layer Architecture**

```mermaid
graph TB
    subgraph "Layer 1: Startup Validation"
        StartupCheck["Startup Validation<br/>(server.py:28-35)"]
        EnvCheck{"API Key & Host<br/>Present?"}
        ValueError["ValueError<br/>Server exits"]
    end
    
    subgraph "Layer 2: API Client Layer"
        APIRequest["MinimaxAPIClient._make_request<br/>(client.py:25-88)"]
        HTTPCheck{"HTTP<br/>Status OK?"}
        StatusCheck{"base_resp<br/>status_code?"}
        AuthError["MinimaxAuthError<br/>(1004)"]
        ReqError["MinimaxRequestError<br/>(other codes)"]
        NetError["requests.RequestException"]
        NetErrorConvert["MinimaxRequestError"]
    end
    
    subgraph "Layer 3: Tool Layer"
        ToolExec["Tool Execution<br/>(web_search/understand_image)"]
        InputValidation{"Input<br/>Valid?"}
        APICall["api_client.post()"]
        CatchError["except MinimaxAPIError"]
        TextResponse["TextContent<br/>(error message)"]
    end
    
    subgraph "MCP Client"
        Client["MCP Client"]
    end
    
    StartupCheck --> EnvCheck
    EnvCheck -->|No| ValueError
    EnvCheck -->|Yes| Client
    
    Client -->|Tool Call| ToolExec
    ToolExec --> InputValidation
    InputValidation -->|No| ReqError
    InputValidation -->|Yes| APICall
    
    APICall --> APIRequest
    APIRequest --> HTTPCheck
    HTTPCheck -->|No| NetError
    NetError --> NetErrorConvert
    NetErrorConvert --> CatchError
    
    HTTPCheck -->|Yes| StatusCheck
    StatusCheck -->|1004| AuthError
    StatusCheck -->|Other| ReqError
    StatusCheck -->|0| ToolExec
    
    AuthError --> CatchError
    ReqError --> CatchError
    CatchError --> TextResponse
    TextResponse --> Client
```

**Sources:** [minimax_mcp/server.py:28-35](), [minimax_mcp/client.py:25-88](), [minimax_mcp/server.py:79-101](), [minimax_mcp/server.py:135-169]()

---

## Layer 1: Startup Validation

The server performs critical validation during initialization before entering the main event loop. This prevents the server from starting in an invalid state.

**Validation Checks:**

```python
# Environment variable validation
api_key = os.getenv(ENV_MINIMAX_API_KEY)
api_host = os.getenv(ENV_MINIMAX_API_HOST)

if not api_key:
    raise ValueError("MINIMAX_API_KEY environment variable is required")
if not api_host:
    raise ValueError("MINIMAX_API_HOST environment variable is required")
```

**Behavior:** If validation fails, a `ValueError` is raised, the Python interpreter prints the error message, and the process exits with a non-zero status code. The MCP client typically detects this as a server startup failure.

**Sources:** [minimax_mcp/server.py:28-35]()

---

## Layer 2: API Client Error Translation

The `MinimaxAPIClient` class handles all communication with Minimax backend APIs and translates various failure modes into typed exceptions.

**API Error Code Mapping**

```mermaid
graph LR
    subgraph "HTTP Layer"
        HTTPReq["HTTP Request"]
        HTTPSuccess{"Status<br/>2xx?"}
        HTTPError["requests.HTTPError"]
    end
    
    subgraph "API Response Layer"
        ParseJSON["Parse JSON"]
        CheckStatus{"base_resp<br/>status_code"}
        Success["status_code=0<br/>Return data"]
    end
    
    subgraph "Exception Mapping"
        Code1004["1004: Invalid API Key"]
        Code2038["2038: Real-name verification"]
        OtherCodes["Other codes"]
        
        AuthEx["MinimaxAuthError"]
        ReqEx1["MinimaxRequestError<br/>(verification)"]
        ReqEx2["MinimaxRequestError<br/>(generic)"]
    end
    
    HTTPReq --> HTTPSuccess
    HTTPSuccess -->|Yes| ParseJSON
    HTTPSuccess -->|No| HTTPError
    HTTPError --> ReqEx2
    
    ParseJSON --> CheckStatus
    CheckStatus -->|0| Success
    CheckStatus -->|1004| Code1004
    CheckStatus -->|2038| Code2038
    CheckStatus -->|Other| OtherCodes
    
    Code1004 --> AuthEx
    Code2038 --> ReqEx1
    OtherCodes --> ReqEx2
```

**Sources:** [minimax_mcp/client.py:56-87]()

**Error Code Translation Table:**

| Status Code | Error Type | Exception | Message Content |
|------------|-----------|-----------|-----------------|
| `0` | Success | None | Returns data normally |
| `1004` | Authentication failure | `MinimaxAuthError` | "API Error: {msg}, please check your API key and API host. Trace-Id: {id}" |
| `2038` | Real-name verification required | `MinimaxRequestError` | "API Error: {msg}, should complete real-name verification..." |
| Other | API error | `MinimaxRequestError` | "API Error: {code}-{msg} Trace-Id: {id}" |
| N/A | HTTP/Network error | `MinimaxRequestError` | "Request failed: {error}" |

**Implementation Details:**

The `_make_request` method [minimax_mcp/client.py:25-88]() implements a three-stage error detection process:

1. **HTTP Status Check** [minimax_mcp/client.py:60](): Uses `response.raise_for_status()` to detect HTTP-level errors
2. **API Status Code Check** [minimax_mcp/client.py:66](): Examines `base_resp.status_code` in response JSON
3. **Network Exception Handling** [minimax_mcp/client.py:86-87](): Catches `requests.exceptions.RequestException`

**Sources:** [minimax_mcp/client.py:25-88]()

---

## Layer 3: Tool-Level Error Handling

MCP tools catch all `MinimaxAPIError` exceptions and convert them to `TextContent` responses. This ensures the MCP protocol contract is maintained—tools always return `TextContent`, never raise exceptions to the MCP framework.

**Tool Error Handling Pattern**

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Tool as web_search/understand_image
    participant Validation as Input Validation
    participant APIClient as MinimaxAPIClient
    participant API as Minimax API
    
    Client->>Tool: Call tool with parameters
    
    Tool->>Validation: Check required parameters
    alt Invalid input
        Validation->>Validation: raise MinimaxRequestError
        Note over Validation: "Query is required"<br/>"Prompt is required"
    end
    
    Tool->>APIClient: api_client.post(endpoint, payload)
    APIClient->>API: HTTP POST
    
    alt API Error
        API-->>APIClient: Error response
        APIClient->>APIClient: raise MinimaxAuthError/RequestError
    else Network Error
        APIClient->>APIClient: catch RequestException<br/>raise MinimaxRequestError
    end
    
    APIClient-->>Tool: Exception propagated
    Tool->>Tool: except MinimaxAPIError as e
    Tool->>Client: TextContent(text="Failed to perform...: {e}")
```

**Sources:** [minimax_mcp/server.py:79-101](), [minimax_mcp/server.py:135-169]()

**Error Handling Code Examples:**

### web_search Tool

```python
try:
    if not query:
        raise MinimaxRequestError("Query is required")
    
    payload = {"q": query}
    response_data = api_client.post("/v1/coding_plan/search", json=payload)
    return TextContent(type="text", text=json.dumps(response_data, ...))
    
except MinimaxAPIError as e:
    return TextContent(type="text", text=f"Failed to perform search: {str(e)}")
```

**Sources:** [minimax_mcp/server.py:79-101]()

### understand_image Tool

```python
try:
    if not prompt:
        raise MinimaxRequestError("Prompt is required")
    if not image_source:
        raise MinimaxRequestError("Image source is required")
    
    processed_image_url = process_image_url(image_source)
    payload = {"prompt": prompt, "image_url": processed_image_url}
    response_data = api_client.post("/v1/coding_plan/vlm", json=payload)
    
    content = response_data.get("content", "")
    if not content:
        raise MinimaxRequestError("No content returned from VLM API")
    
    return TextContent(type="text", text=content)
    
except MinimaxAPIError as e:
    return TextContent(type="text", text=f"Failed to perform VLM analysis: {str(e)}")
```

**Sources:** [minimax_mcp/server.py:135-169]()

---

## Error Response Format

All errors returned to MCP clients follow a consistent `TextContent` structure:

**TextContent Error Response Structure**

```json
{
  "type": "text",
  "text": "Failed to perform <operation>: <error message>"
}
```

**Error Message Patterns:**

| Operation | Error Message Format | Example |
|-----------|---------------------|---------|
| Web Search | `"Failed to perform search: {error}"` | `"Failed to perform search: API Error: 1004-Invalid API Key Trace-Id: abc123"` |
| Image Understanding | `"Failed to perform VLM analysis: {error}"` | `"Failed to perform VLM analysis: Request failed: Connection timeout"` |
| Startup | Process exits before client connection | N/A - Client sees server startup failure |

**Sources:** [minimax_mcp/server.py:97-101](), [minimax_mcp/server.py:165-169]()

---

## Error Propagation Flow

**Complete Error Propagation Diagram**

```mermaid
graph TB
    subgraph "Error Sources"
        EnvMissing["Missing ENV vars"]
        InvalidInput["Invalid tool input"]
        HTTPError["HTTP errors"]
        APIError["API error codes"]
        NetworkError["Network failures"]
    end
    
    subgraph "Detection Points"
        StartupVal["Startup Validation<br/>(server.py:32-35)"]
        ToolVal["Tool Input Validation<br/>(server.py:80-81, 136-139)"]
        HTTPHandler["HTTP Status Check<br/>(client.py:60)"]
        StatusHandler["API Status Check<br/>(client.py:66-82)"]
        NetHandler["Network Exception Catch<br/>(client.py:86-87)"]
    end
    
    subgraph "Exception Types"
        VE["ValueError"]
        MRE["MinimaxRequestError"]
        MAE["MinimaxAuthError"]
        MRE2["MinimaxRequestError"]
    end
    
    subgraph "Response Layer"
        ProcessExit["Process Exit"]
        ToolCatch["Tool Exception Handler<br/>(server.py:97-101, 165-169)"]
        TextResp["TextContent<br/>error message"]
    end
    
    subgraph "MCP Client"
        ClientError["Client Receives Error"]
    end
    
    EnvMissing --> StartupVal --> VE --> ProcessExit --> ClientError
    InvalidInput --> ToolVal --> MRE --> ToolCatch
    HTTPError --> HTTPHandler --> MRE2 --> ToolCatch
    APIError --> StatusHandler --> MAE --> ToolCatch
    APIError --> StatusHandler --> MRE2 --> ToolCatch
    NetworkError --> NetHandler --> MRE2 --> ToolCatch
    ToolCatch --> TextResp --> ClientError
```

**Sources:** [minimax_mcp/server.py:28-35](), [minimax_mcp/server.py:79-101](), [minimax_mcp/server.py:135-169](), [minimax_mcp/client.py:56-87]()

---

## Error Context Enrichment

The system enriches error messages with contextual information to aid debugging:

**Trace ID Inclusion**

All API errors include the `Trace-Id` header from the Minimax API response, which can be used for support inquiries:

```python
raise MinimaxAuthError(
    f"API Error: {base_resp.get('status_msg')}, "
    f"please check your API key and API host. "
    f"Trace-Id: {response.headers.get('Trace-Id')}"
)
```

**Sources:** [minimax_mcp/client.py:69-72]()

**Error Message Components:**

| Component | Example | Purpose |
|-----------|---------|---------|
| Error prefix | `"Failed to perform search:"` | Identifies failing operation |
| Error type | `"API Error: 1004-Invalid API Key"` | Categorizes the error |
| Guidance | `"please check your API key and API host"` | Suggests remediation |
| Trace ID | `"Trace-Id: a1b2c3d4"` | Enables support debugging |

---

## Error Handling Best Practices

The codebase follows these error handling principles:

1. **Fail Fast**: Startup validation catches configuration errors before accepting requests
2. **Type Safety**: Custom exception types provide semantic clarity
3. **Context Preservation**: Original error messages and trace IDs are preserved
4. **Protocol Compliance**: All tool errors return `TextContent`, never propagate exceptions
5. **Graceful Degradation**: Errors are informative but never expose sensitive data

**Error Handling Anti-Patterns Avoided:**

- ❌ Silent failures (all errors produce visible feedback)
- ❌ Generic exception catching (specific exception types are used)
- ❌ Error swallowing (errors are always reported to the client)
- ❌ Sensitive data exposure (API keys are never included in error messages)

**Sources:** [minimax_mcp/server.py:1-180](), [minimax_mcp/client.py:1-95]()

---

