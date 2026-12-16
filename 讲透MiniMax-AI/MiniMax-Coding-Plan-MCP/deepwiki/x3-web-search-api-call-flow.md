<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · extra page web_search API Call Flow · fetched 2026-12-14 -->

# web_search API Call Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This document provides technical details on how the `web_search` tool processes search queries, constructs API payloads, communicates with the Minimax search API, and transforms responses into MCP-compatible formats. This covers the internal implementation flow from query validation through response serialization.

For general usage information about the `web_search` tool, including parameters and return formats, see [web_search Tool](#4.1). For error types and exception handling strategies, see [Exception Types](#5.1).

---

## Overview

The `web_search` tool implements a request-response pipeline that transforms a simple query string into a structured JSON search result. The flow consists of four distinct phases: input validation, payload construction, API communication, and response serialization.

**Flow Diagram: web_search Execution Path**

```mermaid
graph TB
    Input["Query String Input"]
    Validate{"query empty?"}
    BuildPayload["Build Payload<br/>{q: query}"]
    APICall["api_client.post()<br/>/v1/coding_plan/search"]
    Serialize["json.dumps()<br/>ensure_ascii=False, indent=2"]
    Success["Return TextContent<br/>with JSON string"]
    ValidationError["Raise MinimaxRequestError<br/>'Query is required'"]
    APIError["Catch MinimaxAPIError"]
    ErrorResponse["Return TextContent<br/>with error message"]
    
    Input --> Validate
    Validate -->|"Yes"| ValidationError
    Validate -->|"No"| BuildPayload
    ValidationError --> ErrorResponse
    BuildPayload --> APICall
    APICall -->|"Success"| Serialize
    APICall -->|"Exception"| APIError
    Serialize --> Success
    APIError --> ErrorResponse
```

**Sources:** [minimax_mcp/server.py:76-101]()

---

## Input Validation

The function begins by validating that the query parameter is non-empty. This check occurs at [minimax_mcp/server.py:80-81]() immediately after entering the try block.

| Validation Check | Condition | Exception Raised | Error Message |
|-----------------|-----------|------------------|---------------|
| Query presence | `not query` | `MinimaxRequestError` | "Query is required" |

If validation fails, the exception is caught by the outer error handler and converted to a `TextContent` response rather than propagating to the MCP framework.

**Sources:** [minimax_mcp/server.py:80-81](), [minimax_mcp/server.py:97-101]()

---

## Payload Construction

After validation passes, the function constructs a minimal payload dictionary at [minimax_mcp/server.py:84-86](). The payload structure is intentionally simple, containing only the search query.

**Payload Structure:**

```mermaid
graph LR
    QueryString["query: str<br/>(function parameter)"]
    PayloadDict["payload: dict"]
    QField["'q': query"]
    
    QueryString --> PayloadDict
    PayloadDict --> QField
```

The payload is a Python dictionary with a single key-value pair:

```python
{
    "q": query  # The search query string from the function parameter
}
```

This dictionary will be automatically serialized to JSON by the `requests` library when passed to `api_client.post()` with the `json=` parameter.

**Sources:** [minimax_mcp/server.py:84-86]()

---

## API Communication

The actual HTTP request is delegated to the `MinimaxAPIClient` instance created during server initialization. The communication flow involves three components:

**Communication Components Diagram:**

```mermaid
graph TB
    WebSearchFunc["web_search()<br/>server.py:76-101"]
    APIClient["api_client<br/>MinimaxAPIClient instance<br/>server.py:38"]
    PostMethod["api_client.post()<br/>client.py:93-95"]
    MakeRequest["_make_request()<br/>client.py:25-88"]
    Session["requests.Session<br/>client.py:19"]
    
    WebSearchFunc -->|"calls"| PostMethod
    PostMethod --> MakeRequest
    MakeRequest -->|"uses"| Session
    
    Headers["Headers:<br/>Authorization: Bearer {api_key}<br/>MM-API-Source: Minimax-MCP<br/>Content-Type: application/json"]
    
    MakeRequest -->|"sets"| Headers
    
    Endpoint["/v1/coding_plan/search"]
    URL["url = api_host + endpoint"]
    
    MakeRequest -->|"constructs"| URL
```

### Request Details

The API call is made at [minimax_mcp/server.py:89]() using the pattern:

```python
response_data = api_client.post("/v1/coding_plan/search", json=payload)
```

The `MinimaxAPIClient.post()` method [minimax_mcp/client.py:93-95]() delegates to `_make_request()` [minimax_mcp/client.py:25-88](), which:

1. Constructs the full URL by concatenating `api_host` and the endpoint path
2. Sets the `Content-Type` header to `application/json` [minimax_mcp/client.py:50]()
3. Includes authentication headers set during client initialization [minimax_mcp/client.py:20-23]()
4. Executes the HTTP POST request using the session's `request()` method
5. Validates the HTTP status code with `raise_for_status()` [minimax_mcp/client.py:60]()
6. Parses the JSON response [minimax_mcp/client.py:62]()
7. Checks the `base_resp.status_code` field for API-level errors [minimax_mcp/client.py:65-82]()

**Sources:** [minimax_mcp/server.py:89](), [minimax_mcp/client.py:25-95]()

---

## Response Processing

Upon successful API response, the `web_search` function performs minimal processing—it serializes the entire response dictionary to a formatted JSON string.

**Response Processing Flow:**

```mermaid
graph LR
    ResponseData["response_data: dict<br/>from api_client.post()"]
    JSONDumps["json.dumps()<br/>ensure_ascii=False<br/>indent=2"]
    JSONString["JSON string"]
    TextContent["TextContent object<br/>type='text'<br/>text=JSON string"]
    
    ResponseData --> JSONDumps
    JSONDumps --> JSONString
    JSONString --> TextContent
```

The serialization at [minimax_mcp/server.py:92-95]() uses specific parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `ensure_ascii` | `False` | Preserves non-ASCII characters (e.g., Chinese, emoji) in output |
| `indent` | `2` | Formats JSON with 2-space indentation for readability |

The formatted JSON string is then wrapped in a `TextContent` object [minimax_mcp/server.py:92-95](), which is the standard MCP protocol type for returning text-based tool results.

### Expected Response Structure

The API returns a dictionary with the following structure (as documented in the tool's description):

```json
{
  "organic": [
    {
      "title": "string",
      "link": "string",
      "snippet": "string",
      "date": "string"
    }
  ],
  "related_searches": [
    {
      "query": "string"
    }
  ],
  "base_resp": {
    "status_code": 0,
    "status_msg": "string"
  }
}
```

This entire structure is preserved in the JSON string returned to the MCP client.

**Sources:** [minimax_mcp/server.py:92-95](), [minimax_mcp/server.py:54-73]()

---

## Error Handling

The `web_search` function implements a two-tier error handling strategy that distinguishes between validation errors and API communication errors.

**Error Handling Flow:**

```mermaid
graph TB
    TryBlock["try block<br/>server.py:79"]
    ValidationCheck{"Input validation"}
    APICall["api_client.post()"]
    NormalReturn["Return TextContent<br/>with search results"]
    
    RaiseRequestError["raise MinimaxRequestError<br/>'Query is required'"]
    APIException["MinimaxAPIError raised<br/>from client._make_request()"]
    
    CatchBlock["except MinimaxAPIError<br/>server.py:97"]
    ErrorReturn["Return TextContent<br/>'Failed to perform search: {error}'"]
    
    TryBlock --> ValidationCheck
    ValidationCheck -->|"Invalid"| RaiseRequestError
    ValidationCheck -->|"Valid"| APICall
    RaiseRequestError --> CatchBlock
    APICall -->|"Success"| NormalReturn
    APICall -->|"API Error"| APIException
    APIException --> CatchBlock
    CatchBlock --> ErrorReturn
```

### Error Types and Handling

The function catches `MinimaxAPIError` exceptions [minimax_mcp/server.py:97](), which can be raised by the API client for various reasons:

1. **Authentication failures** (`MinimaxAuthError` - status code 1004) - Invalid API key or regional mismatch
2. **Verification requirements** (status code 2038) - Real-name verification needed
3. **Generic API errors** - Other API-level failures
4. **Network failures** - HTTP request exceptions wrapped in `MinimaxAPIError`

All errors are converted to `TextContent` responses with descriptive error messages [minimax_mcp/server.py:98-101]():

```python
return TextContent(
    type="text",
    text=f"Failed to perform search: {str(e)}"
)
```

This ensures that errors are presented to the user through the MCP client interface rather than causing the tool call to fail at the protocol level.

**Sources:** [minimax_mcp/server.py:79-101](), [minimax_mcp/client.py:66-82]()

---

## Complete Execution Flow

The following diagram shows the complete flow from MCP client request to response, mapping natural language concepts to specific code entities:

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude, Cursor, etc.)"
    participant FastMCP as "FastMCP Framework<br/>mcp instance"
    participant WebSearch as "web_search()<br/>server.py:76"
    participant APIClient as "api_client<br/>MinimaxAPIClient"
    participant Session as "requests.Session<br/>client.py:19"
    participant API as "Minimax Search API<br/>{api_host}/v1/coding_plan/search"
    
    Client->>FastMCP: "Tool call: web_search<br/>query='Python tutorials'"
    FastMCP->>WebSearch: "web_search(query='Python tutorials')"
    
    WebSearch->>WebSearch: "Validate: not query?"
    
    WebSearch->>WebSearch: "Build payload:<br/>{q: 'Python tutorials'}"
    
    WebSearch->>APIClient: "api_client.post(<br/>/v1/coding_plan/search,<br/>json=payload)"
    
    APIClient->>APIClient: "_make_request('POST', endpoint, kwargs)"
    
    APIClient->>Session: "session.request(<br/>'POST', url,<br/>headers={Authorization, MM-API-Source},<br/>json=payload)"
    
    Session->>API: "HTTP POST<br/>Content-Type: application/json<br/>Authorization: Bearer {key}"
    
    API-->>Session: "200 OK<br/>JSON response"
    
    Session-->>APIClient: "response"
    
    APIClient->>APIClient: "response.raise_for_status()"
    APIClient->>APIClient: "data = response.json()"
    APIClient->>APIClient: "Check base_resp.status_code"
    
    APIClient-->>WebSearch: "return data"
    
    WebSearch->>WebSearch: "json.dumps(response_data,<br/>ensure_ascii=False,<br/>indent=2)"
    
    WebSearch->>WebSearch: "TextContent(<br/>type='text',<br/>text=json_string)"
    
    WebSearch-->>FastMCP: "return TextContent"
    FastMCP-->>Client: "Tool response:<br/>formatted JSON results"
```

### Key Code References

| Component | Location | Purpose |
|-----------|----------|---------|
| `web_search` function | [minimax_mcp/server.py:76-101]() | Main tool implementation |
| Payload construction | [minimax_mcp/server.py:84-86]() | Creates `{q: query}` dictionary |
| API call | [minimax_mcp/server.py:89]() | Invokes `api_client.post()` |
| Response serialization | [minimax_mcp/server.py:92-95]() | Converts to formatted JSON string |
| Error handling | [minimax_mcp/server.py:97-101]() | Catches and formats exceptions |
| API client POST | [minimax_mcp/client.py:93-95]() | Wrapper for `_make_request()` |
| Request execution | [minimax_mcp/client.py:25-88]() | HTTP communication and validation |
| Session creation | [minimax_mcp/server.py:38]() | API client initialization |

**Sources:** [minimax_mcp/server.py:76-101](), [minimax_mcp/client.py:25-95]()

---

