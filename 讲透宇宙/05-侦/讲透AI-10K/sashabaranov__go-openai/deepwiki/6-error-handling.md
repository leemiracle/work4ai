<!-- source: DeepWiki mcp.deepwiki.com · repo sashabaranov/go-openai · page 6 Error Handling · fetched 2026-11-19 -->

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client.go](client.go)
- [client_test.go](client_test.go)
- [example_test.go](example_test.go)

</details>



## Purpose and Scope

This page documents the error handling mechanisms in the go-openai library, including error types, validation strategies, and handling patterns. The library implements a multi-layered error handling approach that catches issues at different stages: pre-request validation, HTTP communication, and runtime processing.

For information about model-specific validation constraints (particularly for reasoning models like O1, O3, O4, and GPT-5), see [Model-Specific Constraints](#3.4). For streaming-specific error scenarios, see [Streaming Responses](#3.3).

---

## Error Types

The library defines several error types to represent different failure modes. These types enable precise error handling and appropriate recovery strategies.

### APIError

`APIError` represents structured errors returned by the OpenAI API. This type contains detailed information about API-level failures and is the primary error type for production error handling.

**Key Fields:**
- `HTTPStatusCode` - HTTP status code from the response
- `HTTPStatus` - HTTP status text
- `Code` - API-specific error code (e.g., "invalid_api_key", "rate_limit_exceeded")
- `Message` - Human-readable error message
- `Type` - Error category (e.g., "invalid_request_error", "server_error")
- `Param` - Parameter that caused the error (when applicable)

The `APIError` type is extracted from the API's JSON error response when the HTTP status indicates failure. [client.go:309-332]()

**Example Structure:**
```json
{
  "error": {
    "message": "You didn't provide an API key",
    "type": "invalid_request_error",
    "param": null,
    "code": null
  }
}
```

### RequestError

`RequestError` represents errors that occur during HTTP request processing but don't contain structured API error information. This typically occurs when:
- The response body cannot be parsed as JSON
- The API returns non-JSON content (e.g., HTML error pages)
- Network-level errors occur during body reading

**Key Fields:**
- `HTTPStatusCode` - HTTP status code
- `HTTPStatus` - HTTP status text
- `Err` - Underlying error
- `Body` - Raw response body (for debugging)

When the API returns an error response that cannot be unmarshaled into `ErrorResponse`, or when `ErrorResponse.Error` is nil, the library wraps the failure in a `RequestError`. [client.go:317-326]()

### Validation Errors

The library defines several sentinel errors for pre-request validation failures. These errors are returned before any HTTP request is made, enabling early detection of configuration issues.

| Error Constant | Purpose | Trigger Condition |
|---------------|---------|-------------------|
| `ErrCompletionUnsupportedModel` | Model not supported for completions | Using invalid model with `CreateCompletion` |
| `ErrChatCompletionInvalidModel` | Model not supported for chat | Using invalid model with `CreateChatCompletion` |
| `ErrCompletionStreamNotSupported` | Model doesn't support streaming | Attempting to stream with non-streaming model |
| `ErrChatCompletionStreamNotSupported` | Chat model doesn't support streaming | Attempting chat stream with non-streaming model |
| `ErrCompletionRequestPromptTypeNotSupported` | Invalid prompt type | Prompt is not string or []string |
| `ErrReasoningModelMaxTokensDeprecated` | Deprecated parameter used | Using `MaxTokens` with O1/O3/O4/GPT-5 models |
| `ErrReasoningModelLimitationsLogprobs` | Unsupported parameter | Using `LogProbs` with reasoning models |
| `ErrReasoningModelLimitationsOther` | Fixed parameters violated | Modifying temperature, top_p, etc. for reasoning models |
| `ErrTooManyEmptyStreamMessages` | Stream connection issue | Receiving 300+ consecutive empty messages |

Sources: [client.go:309-332](), [client_test.go:137-264](), architecture diagram 6

---

## Error Flow Architecture

```mermaid
flowchart TB
    Request["API Request"]
    
    subgraph "Pre-Request Validation"
        ModelCheck["Model Compatibility<br/>checkEndpointSupportsModel"]
        PromptCheck["Prompt Type Validation<br/>checkPromptType"]
        ReasoningCheck["ReasoningValidator<br/>validateReasoningModel"]
    end
    
    subgraph "Validation Error Outcomes"
        ErrModel["ErrCompletionUnsupportedModel<br/>ErrChatCompletionInvalidModel"]
        ErrPrompt["ErrCompletionRequestPromptTypeNotSupported"]
        ErrReasoning["ErrReasoningModelMaxTokensDeprecated<br/>ErrReasoningModelLimitationsLogprobs<br/>ErrReasoningModelLimitationsOther"]
    end
    
    subgraph "HTTP Layer"
        SendReq["sendRequest / sendRequestStream"]
        StatusCheck{"isFailureStatusCode<br/>status < 200 or >= 400"}
        HandleErr["handleErrorResp"]
    end
    
    subgraph "Error Response Processing"
        ReadBody["io.ReadAll response body"]
        ParseJSON{"json.Unmarshal<br/>into ErrorResponse"}
        CreateAPIErr["Return APIError<br/>with structured details"]
        CreateReqErr["Return RequestError<br/>with raw body"]
    end
    
    subgraph "Stream Errors"
        StreamRecv["stream.Recv loop"]
        EmptyCounter["Empty message counter"]
        JSONParse{"JSON unmarshal"}
        StreamEOF["io.EOF on [DONE]"]
    end
    
    Request --> ModelCheck
    Request --> PromptCheck
    Request --> ReasoningCheck
    
    ModelCheck -->|Invalid| ErrModel
    PromptCheck -->|Invalid| ErrPrompt
    ReasoningCheck -->|Invalid| ErrReasoning
    
    ModelCheck -->|Valid| SendReq
    PromptCheck -->|Valid| SendReq
    ReasoningCheck -->|Valid| SendReq
    
    SendReq --> StatusCheck
    StatusCheck -->|Failure| HandleErr
    StatusCheck -->|Success| Success["Return Response"]
    
    HandleErr --> ReadBody
    ReadBody -->|Error| CreateReqErr
    ReadBody -->|Success| ParseJSON
    
    ParseJSON -->|Success + Error field| CreateAPIErr
    ParseJSON -->|Failure or nil Error| CreateReqErr
    
    SendReq --> StreamRecv
    StreamRecv --> EmptyCounter
    StreamRecv --> JSONParse
    StreamRecv --> StreamEOF
    
    EmptyCounter -->|"> 300 empty"| ErrEmpty["ErrTooManyEmptyStreamMessages"]
    JSONParse -->|Parse Error| JSONErr["JSON syntax error"]
    
    ErrModel --> ClientCode["Client Code"]
    ErrPrompt --> ClientCode
    ErrReasoning --> ClientCode
    CreateAPIErr --> ClientCode
    CreateReqErr --> ClientCode
    ErrEmpty --> ClientCode
    JSONErr --> ClientCode
    StreamEOF --> ClientCode
    Success --> ClientCode
```

Sources: [client.go:130-156](), [client.go:174-195](), [client.go:309-332](), architecture diagram 2, architecture diagram 6

---

## HTTP Error Handling

### Status Code Checking

The library uses `isFailureStatusCode()` to determine if an HTTP response represents an error. Any status code outside the 200-399 range is considered a failure. [client.go:219-221]()

```go
func isFailureStatusCode(resp *http.Response) bool {
    return resp.StatusCode < http.StatusOK || resp.StatusCode >= http.StatusBadRequest
}
```

This check is performed in:
- `sendRequest()` - for standard API calls [client.go:151-152]()
- `sendRequestRaw()` - for raw response handling [client.go:164-166]()
- `sendRequestStream()` - for streaming responses [client.go:184-186]()

### Error Response Parsing

When a failure status code is detected, `handleErrorResp()` processes the response body. [client.go:309-332]()

**Error Response Parsing Flow:**

```mermaid
flowchart TB
    Start["handleErrorResp called"]
    ReadBody["io.ReadAll response body"]
    
    ReadFail{"Read<br/>Success?"}
    
    Unmarshal["json.Unmarshal into ErrorResponse"]
    
    UnmarshalCheck{"Unmarshal success<br/>AND<br/>errRes.Error != nil"}
    
    BuildAPIErr["Populate APIError:<br/>- HTTPStatus<br/>- HTTPStatusCode<br/>- Return errRes.Error"]
    
    BuildReqErr["Create RequestError:<br/>- HTTPStatus<br/>- HTTPStatusCode<br/>- Err (from unmarshal or errRes.Error)<br/>- Body (raw bytes)"]
    
    ReturnAPI["Return APIError"]
    ReturnReq["Return RequestError"]
    
    Start --> ReadBody
    ReadBody --> ReadFail
    
    ReadFail -->|"Error"| ReturnErrRead["Return read error"]
    ReadFail -->|"Success"| Unmarshal
    
    Unmarshal --> UnmarshalCheck
    
    UnmarshalCheck -->|"Yes"| BuildAPIErr
    UnmarshalCheck -->|"No"| BuildReqErr
    
    BuildAPIErr --> ReturnAPI
    BuildReqErr --> ReturnReq
```

### Common HTTP Status Codes

The following table shows common error scenarios and their HTTP status codes:

| Status Code | Scenario | Error Type | Recommended Action |
|------------|----------|------------|-------------------|
| 401 | Invalid API key or authentication | `APIError` | Check authentication credentials (do not retry) |
| 401 | Azure access denied (firewall) | `APIError` | Verify network configuration |
| 429 | Rate limit exceeded | `APIError` | Implement exponential backoff and retry |
| 500 | OpenAI server error | `APIError` | Retry with backoff |
| 503 | Model overloaded | `APIError` | Wait and retry |
| 413 | Request entity too large | `RequestError` (HTML response) | Reduce request size |

Sources: [client.go:309-332](), [client_test.go:137-264](), [README.md:711-732]()

---

## Pre-Request Validation

The library performs validation before sending HTTP requests to catch configuration errors early. This reduces unnecessary API calls and provides clearer error messages.

### Model Compatibility Validation

```mermaid
graph TB
    subgraph "Completion API"
        CompReq["CompletionRequest"]
        CompModel{"checkEndpointSupportsModel"}
        CompValid["Proceed to HTTP"]
        CompErr["ErrCompletionUnsupportedModel"]
    end
    
    subgraph "Chat Completion API"
        ChatReq["ChatCompletionRequest"]
        ChatModel{"checkEndpointSupportsModel"}
        ChatValid["Proceed to HTTP"]
        ChatErr["ErrChatCompletionInvalidModel"]
    end
    
    subgraph "Streaming Validation"
        StreamReq["Stream = true"]
        StreamCheck{"Model supports streaming?"}
        StreamValid["Create stream"]
        StreamErrComp["ErrCompletionStreamNotSupported"]
        StreamErrChat["ErrChatCompletionStreamNotSupported"]
    end
    
    CompReq --> CompModel
    CompModel -->|"Valid"| CompValid
    CompModel -->|"Invalid"| CompErr
    
    ChatReq --> ChatModel
    ChatModel -->|"Valid"| ChatValid
    ChatModel -->|"Invalid"| ChatErr
    
    CompValid --> StreamReq
    ChatValid --> StreamReq
    
    StreamReq --> StreamCheck
    StreamCheck -->|"Yes"| StreamValid
    StreamCheck -->|"No (Completion)"| StreamErrComp
    StreamCheck -->|"No (Chat)"| StreamErrChat
```

### Prompt Type Validation

For the legacy Completions API, the `Prompt` field must be either a `string` or `[]string`. Other types trigger `ErrCompletionRequestPromptTypeNotSupported`. [client_test.go:478-486]()

```go
// Valid prompt types
prompt := "single string prompt"
prompts := []string{"first prompt", "second prompt"}

// Invalid - will return error before HTTP request
invalidPrompt := 12345
_, err := client.CreateCompletion(ctx, CompletionRequest{Prompt: invalidPrompt})
// err == ErrCompletionRequestPromptTypeNotSupported
```

### Reasoning Model Validation

Models in the O1, O3, O4, and GPT-5 families have specific constraints enforced by `ReasoningValidator`. These constraints align with OpenAI's API requirements for reasoning models. Detailed coverage is in [Model-Specific Constraints](#3.4).

**Enforced Constraints:**
- `MaxTokens` is deprecated; use `MaxCompletionTokens` instead
- `LogProbs` and `TopLogProbs` are unsupported
- Sampling parameters are fixed: `Temperature=1`, `TopP=1`, `N=1`, `FrequencyPenalty=0`, `PresencePenalty=0`

Violations return specific error constants:
- `ErrReasoningModelMaxTokensDeprecated`
- `ErrReasoningModelLimitationsLogprobs`
- `ErrReasoningModelLimitationsOther`

Sources: [client_test.go:266-486](), architecture diagram 6

---

## Streaming Error Handling

Streaming APIs have additional error scenarios beyond standard request/response flows.

### Stream-Specific Errors

```mermaid
flowchart TB
    CreateStream["CreateCompletionStream<br/>or<br/>CreateChatCompletionStream"]
    
    InitCheck{"Initial HTTP<br/>error?"}
    InitErr["Return error immediately<br/>No stream created"]
    
    StreamLoop["stream.Recv loop"]
    
    subgraph "Stream Processing"
        ReadLine["bufio.Reader.ReadBytes"]
        ParseSSE["Parse SSE event"]
        CheckDone{"Line contains<br/>[DONE]?"}
        UnmarshalJSON["json.Unmarshal into response type"]
        EmptyCheck{"Response empty?"}
        CountEmpty["Increment emptyMessagesCount"]
        CountCheck{"Count >= 300?"}
    end
    
    EOFOK["Return io.EOF<br/>(normal completion)"]
    TooManyEmpty["Return ErrTooManyEmptyStreamMessages"]
    JSONErr["Return JSON unmarshal error"]
    APIErr["Parse and return API error<br/>from stream event"]
    ValidChunk["Return response chunk"]
    
    CreateStream --> InitCheck
    InitCheck -->|"Yes"| InitErr
    InitCheck -->|"No"| StreamLoop
    
    StreamLoop --> ReadLine
    ReadLine --> ParseSSE
    ParseSSE --> CheckDone
    
    CheckDone -->|"Yes"| EOFOK
    CheckDone -->|"No"| UnmarshalJSON
    
    UnmarshalJSON -->|"Error"| JSONErr
    UnmarshalJSON -->|"Success"| EmptyCheck
    
    EmptyCheck -->|"Yes"| CountEmpty
    EmptyCheck -->|"No"| ValidChunk
    
    CountEmpty --> CountCheck
    CountCheck -->|"Yes"| TooManyEmpty
    CountCheck -->|"No"| StreamLoop
    
    ValidChunk --> StreamLoop
```

### Empty Message Limit

The library tracks consecutive empty messages in a stream to detect connection issues. If 300 consecutive empty messages are received, the stream returns `ErrTooManyEmptyStreamMessages`. This limit is configurable via `ClientConfig.EmptyMessagesLimit`. [client.go:188]()

**Default Configuration:**
```go
config := DefaultConfig(apiKey)
config.EmptyMessagesLimit = 300 // default value
```

### Stream Lifecycle

Proper stream handling requires:
1. Check error from `CreateCompletionStream()` or `CreateChatCompletionStream()`
2. Always defer `stream.Close()` when stream creation succeeds
3. Loop with `stream.Recv()` until `io.EOF`
4. Handle errors from `Recv()` appropriately

**Example:**
```go
stream, err := client.CreateChatCompletionStream(ctx, req)
if err != nil {
    // Handle stream creation error
    return err
}
defer stream.Close()

for {
    response, err := stream.Recv()
    if errors.Is(err, io.EOF) {
        // Stream completed normally
        break
    }
    if err != nil {
        // Handle streaming error
        return err
    }
    // Process response chunk
}
```

Sources: [client.go:174-195](), [README.md:73-124](), [example_test.go:39-78](), [example_test.go:97-129]()

---

## Error Handling Patterns

### Pattern 1: Type Assertion with errors.As()

The recommended pattern for handling API errors uses `errors.As()` to extract the `APIError` type and inspect its fields. [README.md:711-732](), [example_test.go:332-347]()

```go
resp, err := client.CreateChatCompletion(ctx, request)
if err != nil {
    var apiErr *openai.APIError
    if errors.As(err, &apiErr) {
        switch apiErr.HTTPStatusCode {
        case 401:
            // Invalid authentication - do not retry
            log.Printf("Authentication error: %s", apiErr.Message)
            return err
        case 429:
            // Rate limiting - implement backoff and retry
            log.Printf("Rate limit exceeded: %s", apiErr.Message)
            time.Sleep(time.Second * 60)
            return retry()
        case 500:
            // Server error - retry with backoff
            log.Printf("OpenAI server error: %s", apiErr.Message)
            return retryWithBackoff()
        default:
            log.Printf("Unhandled API error: %d - %s", apiErr.HTTPStatusCode, apiErr.Message)
            return err
        }
    }
    // Not an APIError - could be network error, context timeout, etc.
    return err
}
```

### Pattern 2: Validation Error Checking

For pre-request validation errors, use `errors.Is()` to check against sentinel error values.

```go
_, err := client.CreateCompletion(ctx, CompletionRequest{
    Model: "invalid-model",
    Prompt: "test",
})
if errors.Is(err, openai.ErrCompletionUnsupportedModel) {
    // Model validation failed - fix configuration
    log.Printf("Invalid model specified")
    return err
}
```

### Pattern 3: Context-Aware Error Handling

All API methods accept a `context.Context`, allowing timeout and cancellation handling.

```go
ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
defer cancel()

resp, err := client.CreateChatCompletion(ctx, request)
if err != nil {
    if errors.Is(err, context.DeadlineExceeded) {
        log.Printf("Request timed out after 30 seconds")
        return err
    }
    if errors.Is(err, context.Canceled) {
        log.Printf("Request was canceled")
        return err
    }
    // Handle other errors
    return err
}
```

### Pattern 4: RequestError Inspection

When the API returns non-JSON responses or unparseable errors, inspect `RequestError` for debugging information.

```go
resp, err := client.CreateImage(ctx, request)
if err != nil {
    var reqErr *openai.RequestError
    if errors.As(err, &reqErr) {
        log.Printf("Request error - Status: %d, Body: %s", 
            reqErr.HTTPStatusCode, 
            string(reqErr.Body))
        // Body may contain HTML error page or other non-JSON content
    }
    return err
}
```

Sources: [README.md:711-732](), [example_test.go:329-347](), [client_test.go:137-264]()

---

## Error Response Examples

### Structured API Error (401 Unauthorized)

**Response Body:**
```json
{
  "error": {
    "message": "You didn't provide an API key. You need to provide your API key in an Authorization header using Bearer auth (i.e. Authorization: Bearer YOUR_KEY)",
    "type": "invalid_request_error",
    "param": null,
    "code": null
  }
}
```

**Resulting Error:**
- Type: `*openai.APIError`
- `HTTPStatusCode`: 401
- `Message`: "You didn't provide an API key..."
- `Type`: "invalid_request_error"

### Azure Access Denied

**Response Body:**
```json
{
  "error": {
    "code": "AccessDenied",
    "message": "Access denied due to Virtual Network/Firewall rules."
  }
}
```

**Resulting Error:**
- Type: `*openai.APIError`
- `HTTPStatusCode`: 401
- `Code`: "AccessDenied"
- `Message`: "Access denied due to Virtual Network/Firewall rules."

### Non-JSON Error (413 Request Too Large)

**Response Body:**
```html
<html>
<head><title>413 Request Entity Too Large</title></head>
<body>
<center><h1>413 Request Entity Too Large</h1></center>
<hr><center>nginx</center>
</body>
</html>
```

**Resulting Error:**
- Type: `*openai.RequestError`
- `HTTPStatusCode`: 413
- `Err`: JSON parse error
- `Body`: Raw HTML response

Sources: [client_test.go:158-244]()

---

## Multi-Provider Error Handling

The library supports multiple providers (OpenAI, Azure OpenAI, Anthropic), each with potentially different error response formats. The error handling system adapts to these differences.

### Provider-Specific Considerations

| Provider | Authentication Error Header | Status Code Range | Notes |
|----------|---------------------------|------------------|-------|
| OpenAI | `Authorization: Bearer` | Standard HTTP | Uses `error` JSON structure |
| Azure OpenAI | `api-key` header | Standard HTTP | May include Azure-specific error codes |
| Azure AD | `Authorization: Bearer` | Standard HTTP | Azure AD token validation |
| Anthropic | `x-api-key` header | Standard HTTP | Uses `anthropic-version` header |

The `handleErrorResp()` method handles all providers uniformly by:
1. Reading the response body
2. Attempting JSON unmarshaling into `ErrorResponse`
3. Extracting error details if available
4. Falling back to `RequestError` if parsing fails

This approach ensures consistent error handling regardless of the configured provider.

Sources: [client.go:197-217](), [client.go:309-332](), architecture diagram 3

---

## Testing Error Handling

The library includes comprehensive error handling tests to ensure reliability across different failure scenarios.

### Test Coverage

The test suite validates:
- Various HTTP status codes (401, 429, 500, 503, 413)
- JSON and non-JSON error responses
- Empty error responses
- Body read failures
- Azure-specific error formats

Example test structure: [client_test.go:137-264]()

### Mock Error Scenarios

Test cases include:
- Invalid authentication errors
- Rate limiting responses
- Server overload conditions
- Malformed responses (HTML instead of JSON)
- Network I/O errors during body reading

These tests ensure the error handling logic correctly differentiates between `APIError` and `RequestError` cases and provides useful debugging information in all scenarios.

Sources: [client_test.go:137-264](), [client_test.go:266-486]()

---

