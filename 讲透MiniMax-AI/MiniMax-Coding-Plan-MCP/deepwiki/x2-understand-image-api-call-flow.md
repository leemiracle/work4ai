<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · extra page understand_image API Call Flow · fetched 2026-12-14 -->

# understand_image API Call Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document provides technical details of how the `understand_image` tool constructs Vision Language Model (VLM) API payloads, invokes the Minimax VLM API endpoint, processes responses, and extracts content for return to the MCP client.

For information about image preprocessing and format conversion, see [Image Processing Pipeline](#4.2.1). For general tool parameters and usage examples, see [understand_image Tool](#4.2).

## Scope and Purpose

This page focuses exclusively on the API communication layer of the `understand_image` tool, covering:
- Payload structure and construction
- MinimaxAPIClient integration and HTTP transport
- VLM API endpoint interaction
- Response parsing and content extraction
- Error handling and exception propagation

---

## Complete API Call Flow

The following diagram shows the end-to-end flow from tool invocation through API response processing.

```mermaid
sequenceDiagram
    participant MCP as MCP Client
    participant Tool as understand_image<br/>function
    participant Utils as process_image_url
    participant Client as MinimaxAPIClient
    participant API as Minimax VLM API<br/>/v1/coding_plan/vlm
    
    MCP->>Tool: invoke(prompt, image_source)
    
    rect rgb(240, 240, 240)
        Note over Tool: Input Validation Phase
        Tool->>Tool: validate prompt not empty
        Tool->>Tool: validate image_source not empty
    end
    
    Tool->>Utils: process_image_url(image_source)
    Utils-->>Tool: processed_image_url<br/>(URL or base64 data URI)
    
    rect rgb(240, 240, 240)
        Note over Tool: Payload Construction Phase
        Tool->>Tool: build payload dict:<br/>{prompt, image_url}
    end
    
    Tool->>Client: post("/v1/coding_plan/vlm", json=payload)
    
    rect rgb(240, 240, 240)
        Note over Client,API: HTTP Request Phase
        Client->>Client: construct URL from api_host + endpoint
        Client->>Client: inject Authorization header<br/>inject MM-API-Source header
        Client->>API: POST https://{api_host}/v1/coding_plan/vlm<br/>Content-Type: application/json
        
        alt Success Response
            API-->>Client: HTTP 200<br/>{content: "...", base_resp: {...}}
            Client->>Client: parse JSON response
            Client->>Client: validate base_resp.status_code == 0
            Client-->>Tool: return response_data dict
        else Error Response
            API-->>Client: HTTP 4xx/5xx or API error
            Client->>Client: raise MinimaxAuthError or MinimaxRequestError
            Client-->>Tool: exception propagated
        end
    end
    
    rect rgb(240, 240, 240)
        Note over Tool: Content Extraction Phase
        Tool->>Tool: content = response_data.get("content", "")
        Tool->>Tool: validate content not empty
        Tool->>Tool: create TextContent(text=content)
    end
    
    Tool-->>MCP: TextContent with VLM analysis result
```

**Sources:**
- [minimax_mcp/server.py:131-169]()
- [minimax_mcp/client.py:25-95]()

---

## Payload Construction

The `understand_image` tool builds a minimal JSON payload for the VLM API after image preprocessing.

### Payload Structure

| Field | Type | Required | Description | Source |
|-------|------|----------|-------------|--------|
| `prompt` | string | Yes | User's analysis instruction | Direct parameter |
| `image_url` | string | Yes | Processed image URL or base64 data URI | Output of `process_image_url()` |

### Construction Process

```mermaid
flowchart TD
    Start["understand_image invoked"] --> ValidatePrompt{"prompt empty?"}
    ValidatePrompt -->|Yes| ErrorPrompt["raise MinimaxRequestError"]
    ValidatePrompt -->|No| ValidateImage{"image_source empty?"}
    ValidateImage -->|Yes| ErrorImage["raise MinimaxRequestError"]
    ValidateImage -->|No| ProcessImage["processed_image_url =<br/>process_image_url(image_source)"]
    
    ProcessImage --> BuildPayload["payload = {<br/>&nbsp;&nbsp;'prompt': prompt,<br/>&nbsp;&nbsp;'image_url': processed_image_url<br/>}"]
    
    BuildPayload --> APICall["api_client.post(<br/>&nbsp;&nbsp;'/v1/coding_plan/vlm',<br/>&nbsp;&nbsp;json=payload<br/>)"]
    
    ErrorPrompt --> End["Return error TextContent"]
    ErrorImage --> End
    APICall --> ResponseHandling["Response Processing"]
    
    ResponseHandling --> End
```

The payload construction occurs at [minimax_mcp/server.py:144-148]():

```python
payload = {
    "prompt": prompt,
    "image_url": processed_image_url
}
```

**Key Implementation Details:**

- **No Additional Parameters**: Unlike some vision APIs, the Minimax VLM endpoint uses a minimal payload with only prompt and image URL
- **Image URL Processing**: The `image_url` field receives the output of `process_image_url()`, which may be:
  - An HTTP/HTTPS URL (passed through unchanged)
  - A base64-encoded data URI (for local files)
- **Direct Parameter Mapping**: The `prompt` parameter is passed directly to the API without preprocessing

**Sources:**
- [minimax_mcp/server.py:136-148]()

---

## MinimaxAPIClient Integration

The `understand_image` tool delegates all HTTP communication to the `MinimaxAPIClient` class, which provides session management, authentication, and error handling.

### Client Architecture

```mermaid
graph TB
    Tool["understand_image<br/>function"] --> Post["api_client.post()"]
    
    subgraph MinimaxAPIClient["MinimaxAPIClient Instance"]
        Post --> MakeRequest["_make_request(method, endpoint, **kwargs)"]
        
        Session["requests.Session<br/>+ Authorization header<br/>+ MM-API-Source header"]
        
        MakeRequest --> URLConstruct["url = api_host + endpoint<br/>https://api.minimax.io/v1/coding_plan/vlm"]
        URLConstruct --> Headers["Set Content-Type:<br/>application/json"]
        Headers --> Execute["session.request(POST, url, json=payload)"]
        
        Execute --> RaiseStatus["response.raise_for_status()"]
        RaiseStatus --> ParseJSON["data = response.json()"]
        ParseJSON --> ValidateStatus["validate base_resp.status_code"]
        
        ValidateStatus -->|status_code == 0| Return["return data"]
        ValidateStatus -->|status_code == 1004| AuthError["raise MinimaxAuthError"]
        ValidateStatus -->|status_code == 2038| VerifyError["raise MinimaxRequestError<br/>(verification required)"]
        ValidateStatus -->|other error| RequestError["raise MinimaxRequestError"]
    end
    
    Return --> Tool
    AuthError --> Tool
    VerifyError --> Tool
    RequestError --> Tool
```

**Sources:**
- [minimax_mcp/client.py:7-95]()
- [minimax_mcp/server.py:38]() (client initialization)
- [minimax_mcp/server.py:151]() (API call invocation)

### Authentication Headers

The `MinimaxAPIClient` automatically injects two headers with every request:

| Header | Value | Purpose |
|--------|-------|---------|
| `Authorization` | `Bearer {api_key}` | API authentication |
| `MM-API-Source` | `Minimax-MCP` | Request source identification |

These headers are set during client initialization at [minimax_mcp/client.py:20-23]():

```python
self.session.headers.update({
    'Authorization': f'Bearer {api_key}',
    'MM-API-Source': 'Minimax-MCP'
})
```

**Sources:**
- [minimax_mcp/client.py:10-23]()

---

## Response Processing and Content Extraction

The VLM API returns a structured JSON response containing the analysis result and metadata. The `understand_image` tool extracts only the content field for return to the MCP client.

### Response Structure

```mermaid
graph TB
    APIResponse["VLM API Response<br/>(JSON)"] --> DataDict["response_data dict"]
    
    DataDict --> Content["content field<br/>(string)"]
    DataDict --> BaseResp["base_resp field<br/>(object)"]
    
    BaseResp --> StatusCode["status_code<br/>(int, expected: 0)"]
    BaseResp --> StatusMsg["status_msg<br/>(string)"]
    
    Content --> Extract["Tool extracts:<br/>content = response_data.get('content', '')"]
    Extract --> Validate{"content empty?"}
    
    Validate -->|Yes| ErrorEmpty["raise MinimaxRequestError:<br/>'No content returned from VLM API'"]
    Validate -->|No| Return["return TextContent(text=content)"]
    
    StatusCode --> Checked["Checked by MinimaxAPIClient<br/>during _make_request()"]
```

**Sources:**
- [minimax_mcp/server.py:153-162]()
- [minimax_mcp/client.py:62-84]()

### Content Extraction Logic

The content extraction occurs at [minimax_mcp/server.py:153-162]():

```python
# Extract content from response
content = response_data.get("content", "")

if not content:
    raise MinimaxRequestError("No content returned from VLM API")

# Return the content
return TextContent(
    type="text",
    text=content
)
```

**Key Behaviors:**

- **Safe Dictionary Access**: Uses `.get("content", "")` to avoid KeyError if field is missing
- **Empty Content Validation**: Raises `MinimaxRequestError` if content is empty, treating it as an API failure
- **Direct Text Return**: Unlike `web_search` which returns JSON-serialized data, `understand_image` returns raw text content
- **TextContent Wrapping**: Content is wrapped in MCP's `TextContent` type for protocol compliance

**Sources:**
- [minimax_mcp/server.py:153-163]()

---

## Error Handling Flow

The `understand_image` tool implements multi-layer error handling covering input validation, API communication, and response processing.

```mermaid
flowchart TD
    Start["Tool Invocation"] --> Phase1["Input Validation"]
    
    subgraph Phase1["Input Validation Phase"]
        Check1{"prompt<br/>provided?"}
        Check2{"image_source<br/>provided?"}
        
        Check1 -->|No| Error1["raise MinimaxRequestError:<br/>'Prompt is required'"]
        Check1 -->|Yes| Check2
        Check2 -->|No| Error2["raise MinimaxRequestError:<br/>'Image source is required'"]
        Check2 -->|Yes| Phase2
    end
    
    subgraph Phase2["Image Processing Phase"]
        Process["process_image_url(image_source)"]
        Process -->|FileNotFoundError| Error3["MinimaxRequestError propagated"]
        Process -->|ValueError| Error4["MinimaxRequestError propagated"]
        Process -->|Success| Phase3
    end
    
    subgraph Phase3["API Call Phase"]
        APICall["api_client.post()"]
        APICall -->|HTTP Error| Error5["MinimaxRequestError<br/>(connection/timeout)"]
        APICall -->|Auth Error 1004| Error6["MinimaxAuthError<br/>(invalid API key)"]
        APICall -->|Error 2038| Error7["MinimaxRequestError<br/>(verification needed)"]
        APICall -->|Other API Error| Error8["MinimaxRequestError<br/>(API error code/msg)"]
        APICall -->|Success| Phase4
    end
    
    subgraph Phase4["Response Processing Phase"]
        Extract["Extract content field"]
        Extract -->|Empty content| Error9["raise MinimaxRequestError:<br/>'No content returned'"]
        Extract -->|Content exists| Success["return TextContent(text=content)"]
    end
    
    Error1 --> Catch["try/except MinimaxAPIError"]
    Error2 --> Catch
    Error3 --> Catch
    Error4 --> Catch
    Error5 --> Catch
    Error6 --> Catch
    Error7 --> Catch
    Error8 --> Catch
    Error9 --> Catch
    
    Catch --> ErrorResponse["return TextContent(text=<br/>'Failed to perform VLM analysis: {error}')"]
    
    Success --> End["MCP Client receives result"]
    ErrorResponse --> End
```

### Exception Hierarchy

The error handling relies on catching `MinimaxAPIError`, which is the base class for all Minimax-specific exceptions:

| Exception Type | Raised When | Handled By |
|----------------|-------------|------------|
| `MinimaxRequestError` | Input validation failure, empty response, client-side errors | `try/except` at [minimax_mcp/server.py:165-169]() |
| `MinimaxAuthError` | Authentication failure (status_code 1004) | Subclass of `MinimaxAPIError`, caught by same handler |
| `MinimaxAPIError` (base) | Any API communication error | Explicit catch at [minimax_mcp/server.py:165]() |

**Sources:**
- [minimax_mcp/server.py:135-169]()
- [minimax_mcp/client.py:66-82]()
- [minimax_mcp/exceptions.py]() (exception definitions)

### Error Response Format

All errors are converted to `TextContent` responses with descriptive messages at [minimax_mcp/server.py:166-169]():

```python
except MinimaxAPIError as e:
    return TextContent(
        type="text",
        text=f"Failed to perform VLM analysis: {str(e)}"
    )
```

This ensures that:
- Errors don't crash the MCP server process
- MCP clients receive parseable error messages
- Exception details are preserved in the error string
- The MCP protocol contract (returning `TextContent`) is maintained

**Sources:**
- [minimax_mcp/server.py:165-169]()

---

## API Endpoint Details

### Endpoint Specification

| Property | Value |
|----------|-------|
| **Endpoint Path** | `/v1/coding_plan/vlm` |
| **HTTP Method** | POST |
| **Content-Type** | `application/json` |
| **Full URL** | `{api_host}/v1/coding_plan/vlm` |

Where `api_host` is configured via the `MINIMAX_API_HOST` environment variable and defaults to:
- International: `https://api.minimax.io`
- Mainland China: `https://api.minimaxi.com`

### Request/Response Contract

**Request:**
```json
{
  "prompt": "Describe the contents of this image",
  "image_url": "https://example.com/image.jpg"
}
```

**Successful Response:**
```json
{
  "content": "The image shows...",
  "base_resp": {
    "status_code": 0,
    "status_msg": "success"
  }
}
```

**Error Response:**
```json
{
  "content": "",
  "base_resp": {
    "status_code": 1004,
    "status_msg": "invalid api key"
  }
}
```

**Sources:**
- [minimax_mcp/server.py:151]() (endpoint invocation)
- [minimax_mcp/client.py:45-84]() (request/response handling)

---

## Data Flow Summary

The complete data flow from tool invocation to response can be summarized as follows:

```mermaid
graph LR
    Input["MCP Client<br/>prompt + image_source"] --> Validate["Input Validation"]
    Validate --> Process["Image Processing<br/>process_image_url()"]
    Process --> Payload["Payload Construction<br/>{prompt, image_url}"]
    Payload --> HTTP["HTTP POST Request<br/>MinimaxAPIClient"]
    HTTP --> API["Minimax VLM API<br/>/v1/coding_plan/vlm"]
    API --> Response["JSON Response<br/>{content, base_resp}"]
    Response --> Extract["Content Extraction<br/>response_data.get('content')"]
    Extract --> Wrap["TextContent Wrapping"]
    Wrap --> Output["MCP Client<br/>analysis result"]
    
    HTTP -.->|error| ErrorHandler["Exception Handler"]
    Extract -.->|empty| ErrorHandler
    ErrorHandler -.-> ErrorOutput["Error TextContent"]
    ErrorOutput -.-> Output
```

**Sources:**
- [minimax_mcp/server.py:131-169]() (complete flow implementation)

---

## Performance Considerations

### Synchronous Execution

The `understand_image` tool executes synchronously:
- Blocks until API response is received
- No timeout configuration (relies on `requests` library defaults)
- No retry logic for failed requests

### Cost Implications

As noted in the tool description at [minimax_mcp/server.py:105-109](), the VLM API incurs costs per invocation. The tool decorator includes a cost warning that instructs the MCP client to only invoke this tool when explicitly needed.

**Sources:**
- [minimax_mcp/server.py:104-130]() (tool definition with cost warning)

---

