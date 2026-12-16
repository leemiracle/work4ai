<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 5 Provider System · fetched 2026-11-25 -->

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



## Purpose and Scope

The Provider System is the core abstraction layer that enables the Pydantic AI Gateway to proxy requests to multiple AI provider APIs. It provides a unified interface for handling requests to different providers (OpenAI, Anthropic, Google Vertex AI, Groq, AWS Bedrock) while managing authentication, cost calculation, streaming responses, and observability.

This page covers the architecture and implementation of the provider abstraction layer, the request lifecycle, and the base `DefaultProviderProxy` class. For information about specific provider implementations, see [Provider Integrations](#6). For configuration of providers, see [Provider Configuration](#3.3).

**Sources:** [gateway/src/providers/default.ts:1-587]()

---

## Architecture Overview

The Provider System is built around a template method pattern where `DefaultProviderProxy` defines the complete request lifecycle, and concrete provider implementations override specific methods to handle provider-specific behavior.

### Class Hierarchy

```mermaid
classDiagram
    class DefaultProviderProxy {
        +request: Request
        +options: GatewayOptions
        +apiKeyInfo: ApiKeyInfo
        +providerProxy: ProviderProxy
        +otelSpan: OtelSpan
        +middlewares: Middleware[]
        #requestModel: string
        #usage: Usage
        #responseModel: string
        +cost: number
        +dispatch() Promise
        #dispatchInner() Promise
        #dispatchStreaming() ProxyStreamingSuccess
        #prepRequest() Promise
        #requestHeaders(headers) Promise
        #extractUsage(response) Promise
        #url() string
        #check() ProxyInvalidRequest
        #modelAPI() ModelAPI
        #otelAttributes() GenAIAttributes
        #isStreaming() boolean
        #parseSSE() AsyncIterable
        #parseAmazonEventStream() AsyncIterable
    }
    
    class OpenAIProvider {
        #defaultBaseUrl: string
        #modelAPI() ModelAPI
    }
    
    class AnthropicProvider {
        #defaultBaseUrl: string
        #requestHeaders(headers)
        #modelAPI() ModelAPI
    }
    
    class GoogleVertexProvider {
        #requestHeaders(headers)
        #url() string
        #modelAPI() ModelAPI
    }
    
    class GroqProvider {
        #defaultBaseUrl: string
        #modelAPI() ModelAPI
    }
    
    class BedrockProvider {
        #requestHeaders(headers)
        #url() string
        #parseAmazonEventStream() AsyncIterable
    }
    
    class ProviderProxy {
        <<interface>>
        +providerId: ProviderID
        +baseUrl: string
        +credentials: string
        +injectCost: boolean
        +disableKey: boolean
        +profile: string
        +isBuiltIn: boolean
    }
    
    DefaultProviderProxy ..> ProviderProxy : uses
    OpenAIProvider --|> DefaultProviderProxy
    AnthropicProvider --|> DefaultProviderProxy
    GoogleVertexProvider --|> DefaultProviderProxy
    GroqProvider --|> DefaultProviderProxy
    BedrockProvider --|> DefaultProviderProxy
```

**Sources:** [gateway/src/providers/default.ts:107-136](), [gateway/src/types.ts:59-81]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `DefaultProviderProxy` | Base class implementing the provider lifecycle | [gateway/src/providers/default.ts:107-568]() |
| `ProviderProxy` interface | Configuration for provider instances | [gateway/src/types.ts:59-81]() |
| `Middleware` interface | Extension point for custom behavior | [gateway/src/providers/default.ts:92-94]() |
| `ModelAPI` | Provider-specific API request/response handling | Referenced in [gateway/src/providers/default.ts:163-165]() |
| `@pydantic/genai-prices` | External package for cost calculation | [gateway/src/providers/default.ts:1-7]() |

**Sources:** [gateway/src/providers/default.ts:1-587](), [gateway/src/types.ts:59-81]()

---

## Provider Abstraction Layer

### Template Method Pattern

The `DefaultProviderProxy` class uses the template method pattern to define a standard request lifecycle while allowing provider-specific customization. The main lifecycle is implemented in `dispatch()` and `dispatchInner()`, which call template methods that can be overridden.

```mermaid
graph TD
    subgraph "Public API"
        dispatch["dispatch()"]
    end
    
    subgraph "Middleware Chain"
        middleware1["Middleware 1"]
        middleware2["Middleware 2"]
        middlewareN["Middleware N"]
    end
    
    subgraph "Core Lifecycle (dispatchInner)"
        check["check()"]
        prepRequest["prepRequest()"]
        requestHeaders["requestHeaders()"]
        url["url()"]
        method["method()"]
        fetch["fetch()"]
        isStreaming{"isStreaming()"}
        extractUsage["extractUsage()"]
        dispatchStreaming["dispatchStreaming()"]
        responseHeaders["responseHeaders()"]
        injectCost["injectCost()"]
        otelAttributes["otelAttributes()"]
    end
    
    dispatch --> middleware1
    middleware1 --> middleware2
    middleware2 --> middlewareN
    middlewareN --> check
    check --> prepRequest
    prepRequest --> requestHeaders
    requestHeaders --> url
    url --> method
    method --> fetch
    fetch --> isStreaming
    isStreaming -->|"No"| extractUsage
    isStreaming -->|"Yes"| dispatchStreaming
    extractUsage --> responseHeaders
    responseHeaders --> injectCost
    injectCost --> otelAttributes
    
    style dispatch fill:#e1f5ff
    style dispatchStreaming fill:#fff4e1
    style extractUsage fill:#fff4e1
```

**Sources:** [gateway/src/providers/default.ts:274-287](), [gateway/src/providers/default.ts:289-403]()

### Template Methods

Provider implementations can override these methods to customize behavior:

| Method | Default Behavior | Override Purpose |
|--------|------------------|------------------|
| `check()` | Returns `undefined` (no validation) | Validate model support before request | 
| `prepRequest()` | Parse JSON body and extract model | Custom request body parsing |
| `requestHeaders()` | Set `Authorization: Bearer {credentials}` | Provider-specific auth (OAuth2, x-api-key, AWS signing) |
| `url()` | Combine `baseUrl` with `restOfPath` | Custom URL construction (e.g., region handling) |
| `method()` | Return `request.method` | Override HTTP method |
| `modelAPI()` | Throw error (must override) | Provide API-specific request/response handler |
| `extractUsage()` | Parse JSON response and call `genai-prices` | Custom usage extraction logic |
| `responseHeaders()` | Clone response headers | Filter or modify response headers |
| `injectCost()` | Inject cost into `usage.pydantic_ai_gateway` | Custom cost injection location |
| `otelAttributes()` | Call `modelAPI.extractOtelAttributes()` | Custom OpenTelemetry attributes |
| `isStreaming()` | Check content-type and request body | Custom streaming detection |
| `parseSSE()` | Parse Server-Sent Events | Custom streaming format |
| `parseAmazonEventStream()` | Parse AWS EventStream format | Custom streaming format |
| `inferResponseModel()` | Return `null` | Infer model from URL when not in response |
| `apiFlavor()` | Return `undefined` | Specify API variant (e.g., "anthropic-vertex") |
| `usageProvider()` | Call `findProvider()` with providerId | Custom provider for cost calculation |
| `isWhitelistedEndpoint()` | Return `false` | Skip cost tracking for specific endpoints |

**Sources:** [gateway/src/providers/default.ts:171-173](), [gateway/src/providers/default.ts:183-190](), [gateway/src/providers/default.ts:197-201](), [gateway/src/providers/default.ts:203-220](), [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:257-259](), [gateway/src/providers/default.ts:261-263](), [gateway/src/providers/default.ts:265-272](), [gateway/src/providers/default.ts:552-558](), [gateway/src/providers/default.ts:495-518](), [gateway/src/providers/default.ts:520-550](), [gateway/src/providers/default.ts:159-161](), [gateway/src/providers/default.ts:175-177](), [gateway/src/providers/default.ts:560-562](), [gateway/src/providers/default.ts:564-567]()

---

## Request Lifecycle

### Complete Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "gatewayFetch"
    participant Middleware as "Middleware Chain"
    participant Proxy as "DefaultProviderProxy"
    participant Provider as "AI Provider API"
    participant GenAI as "@pydantic/genai-prices"
    participant DB as "LimitDb"
    participant OTel as "OtelSpan"
    
    Client->>Gateway: "POST /openai/chat/completions"
    Gateway->>Proxy: "new DefaultProviderProxy()"
    Gateway->>Proxy: "dispatch()"
    Proxy->>Middleware: "Apply middleware chain"
    Middleware->>Proxy: "dispatchInner()"
    
    Proxy->>Proxy: "check()"
    Note over Proxy: "Validate model support"
    
    Proxy->>Proxy: "prepRequest()"
    Note over Proxy: "Parse JSON, extract model"
    
    Proxy->>Proxy: "requestHeaders()"
    Note over Proxy: "Set Authorization header"
    
    Proxy->>Proxy: "url()"
    Note over Proxy: "Construct provider URL"
    
    Proxy->>GenAI: "calcPrice(0, 0, model)"
    Note over Proxy: "Validate model pricing exists"
    
    Proxy->>Provider: "fetch(url, { method, headers, body })"
    Provider-->>Proxy: "Response"
    
    alt "Streaming Response"
        Proxy->>Proxy: "dispatchStreaming()"
        Proxy->>Proxy: "parseSSE() or parseAmazonEventStream()"
        Proxy->>Client: "Return streaming response"
        Proxy->>Proxy: "processChunks() [async]"
        Proxy->>GenAI: "extractUsage()"
        Proxy->>GenAI: "calcPrice(usage, model)"
        Proxy->>DB: "Record spend"
        Proxy->>OTel: "end(span)"
    else "Non-Streaming Response"
        Proxy->>Proxy: "extractUsage(response)"
        Proxy->>GenAI: "extractUsage(provider, body)"
        Proxy->>GenAI: "calcPrice(usage, model)"
        Proxy->>Proxy: "injectCost(body, cost)"
        Proxy->>Proxy: "otelAttributes()"
        Proxy->>OTel: "end(span)"
        Proxy->>Client: "Return response + cost"
        Proxy->>DB: "Record spend [async]"
    end
```

**Sources:** [gateway/src/providers/default.ts:274-403](), [gateway/src/providers/default.ts:405-466]()

### Request Preparation

The `prepRequest()` method parses the incoming request body and extracts the model name:

```mermaid
graph TB
    start["prepRequest()"]
    readText["request.text()"]
    parseJSON["JSON.parse(text)"]
    extractModel["Extract 'model' field"]
    validateModel{"model is string?"}
    returnSuccess["Return { requestBodyText, requestBodyData, requestModel }"]
    returnError["Return { error: 'invalid request JSON' }"]
    returnModelError["Return { error: 'model should be a string' }"]
    
    start --> readText
    readText --> parseJSON
    parseJSON -->|"Success"| extractModel
    parseJSON -->|"Parse Error"| returnError
    extractModel --> validateModel
    validateModel -->|"Yes or undefined"| returnSuccess
    validateModel -->|"No"| returnModelError
    
    style start fill:#e1f5ff
    style returnSuccess fill:#e8f5e9
    style returnError fill:#ffe1e1
    style returnModelError fill:#ffe1e1
```

**Sources:** [gateway/src/providers/default.ts:203-220]()

### Response Processing

For non-streaming responses, the `extractUsage()` method handles cost calculation:

```mermaid
graph TB
    start["extractUsage(response)"]
    readText["response.text()"]
    parseJSON["JSON.parse(text)"]
    getProvider["usageProvider()"]
    extractUsageLib["@pydantic/genai-prices.extractUsage()"]
    inferModel{"responseModel exists?"}
    inferFromURL["inferResponseModel()"]
    calcPrice["@pydantic/genai-prices.calcPrice()"]
    checkPrice{"price calculated?"}
    returnSuccess["Return { responseBody, responseModel, usage, cost }"]
    returnError["Return { error: 'unable to extract usage' }"]
    
    start --> readText
    readText --> parseJSON
    parseJSON --> getProvider
    getProvider --> extractUsageLib
    extractUsageLib --> inferModel
    inferModel -->|"No"| inferFromURL
    inferModel -->|"Yes"| calcPrice
    inferFromURL --> calcPrice
    calcPrice --> checkPrice
    checkPrice -->|"Yes"| returnSuccess
    checkPrice -->|"No"| returnError
    
    style start fill:#e1f5ff
    style returnSuccess fill:#e8f5e9
    style returnError fill:#ffe1e1
```

**Sources:** [gateway/src/providers/default.ts:227-255]()

### Cost Injection

When `providerProxy.injectCost` is `true`, the calculated cost is injected into the response:

```mermaid
graph LR
    responseBody["Response Body"]
    usageField["usage field"]
    inject["Add pydantic_ai_gateway"]
    costEstimate["{ cost_estimate: 0.1234 }"]
    
    responseBody --> usageField
    usageField --> inject
    inject --> costEstimate
    
    style responseBody fill:#e1f5ff
    style costEstimate fill:#e8f5e9
```

Example response structure after cost injection:
```json
{
  "id": "chatcmpl-123",
  "model": "gpt-4",
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 20,
    "total_tokens": 30,
    "pydantic_ai_gateway": {
      "cost_estimate": 0.0015
    }
  }
}
```

**Sources:** [gateway/src/providers/default.ts:265-272]()

---

## Streaming Support

The Provider System supports two streaming formats: Server-Sent Events (SSE) and Amazon EventStream.

### Streaming Detection

Streaming is detected by checking response headers or request body:

```mermaid
graph LR
    isStreaming{"isStreaming()"}
    checkSSE["content-type == 'text/event-stream'"]
    checkEventStream["content-type == 'application/vnd.amazon.eventstream'"]
    checkRequestBody["request.stream == true"]
    result["Boolean result"]
    
    isStreaming --> checkSSE
    isStreaming --> checkEventStream
    isStreaming --> checkRequestBody
    checkSSE --> result
    checkEventStream --> result
    checkRequestBody --> result
    
    style isStreaming fill:#e1f5ff
    style result fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:552-558]()

### Streaming Architecture

```mermaid
graph TB
    subgraph "Provider Response"
        responseBody["response.body"]
        tee["body.tee()"]
        stream1["Response Stream"]
        stream2["Processing Stream"]
    end
    
    subgraph "Client Flow"
        returnStream["Return to client immediately"]
        clientConsume["Client consumes stream"]
    end
    
    subgraph "Processing Flow (Async)"
        parseFormat{"Streaming format?"}
        parseSSE["parseSSE()"]
        parseEventStream["parseAmazonEventStream()"]
        processChunks["processChunks()"]
        extractUsage["Extract usage from chunks"]
        calcCost["Calculate cost"]
        recordSpend["Record spend to DB"]
        emitSpan["Emit OTel span"]
    end
    
    responseBody --> tee
    tee --> stream1
    tee --> stream2
    
    stream1 --> returnStream
    returnStream --> clientConsume
    
    stream2 --> parseFormat
    parseFormat -->|"SSE"| parseSSE
    parseFormat -->|"EventStream"| parseEventStream
    parseSSE --> processChunks
    parseEventStream --> processChunks
    processChunks --> extractUsage
    extractUsage --> calcCost
    calcCost --> recordSpend
    recordSpend --> emitSpan
    
    style responseBody fill:#e1f5ff
    style returnStream fill:#e8f5e9
    style emitSpan fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:405-466](), [gateway/src/providers/default.ts:424-433]()

### Server-Sent Events (SSE) Parsing

The `parseSSE()` method parses SSE format using the `eventsource-parser` library:

```mermaid
graph TB
    start["parseSSE(stream)"]
    createParser["createParser({ onEvent })"]
    loopChunks["for await (chunk of stream)"]
    decode["TextDecoder.decode(chunk)"]
    feed["parser.feed(decoded)"]
    parseEvent["onEvent callback"]
    checkDone{"event.data == '[DONE]'?"}
    parseJSON["JSON.parse(event.data)"]
    pushEvent["events.push(parsed)"]
    yieldEvent["yield event"]
    
    start --> createParser
    createParser --> loopChunks
    loopChunks --> decode
    decode --> feed
    feed --> parseEvent
    parseEvent --> checkDone
    checkDone -->|"No"| parseJSON
    checkDone -->|"Yes"| loopChunks
    parseJSON --> pushEvent
    pushEvent --> yieldEvent
    yieldEvent --> loopChunks
    
    style start fill:#e1f5ff
    style yieldEvent fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:495-518]()

### Amazon EventStream Parsing

The `parseAmazonEventStream()` method handles AWS EventStream format with length-prefixed messages:

```mermaid
graph TB
    start["parseAmazonEventStream(stream)"]
    createCodec["EventStreamCodec"]
    buffer["buffer = Uint8Array(0)"]
    loopChunks["for await (chunk of stream)"]
    appendBuffer["Append chunk to buffer"]
    checkLength{"buffer.length >= 4?"}
    readLength["Read 4-byte message length"]
    checkComplete{"buffer.length >= messageLength?"}
    decode["codec.decode(message)"]
    parseJSON["JSON.parse(body)"]
    yieldEvent["yield event"]
    advanceBuffer["buffer = buffer.subarray(messageLength)"]
    
    start --> createCodec
    createCodec --> buffer
    buffer --> loopChunks
    loopChunks --> appendBuffer
    appendBuffer --> checkLength
    checkLength -->|"Yes"| readLength
    checkLength -->|"No"| loopChunks
    readLength --> checkComplete
    checkComplete -->|"Yes"| decode
    checkComplete -->|"No"| loopChunks
    decode --> parseJSON
    parseJSON --> yieldEvent
    yieldEvent --> advanceBuffer
    advanceBuffer --> checkLength
    
    style start fill:#e1f5ff
    style yieldEvent fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:520-550]()

### Stream Processing

The `processChunks()` method accumulates usage data from streaming events:

```mermaid
graph TB
    start["processChunks(modelAPI, events)"]
    processRequest["modelAPI.processRequest(requestBody)"]
    loop["for await (chunk of events)"]
    processChunk["modelAPI.processChunk(chunk)"]
    extractUsage["modelAPI.extractedResponse.usage"]
    extractModel["modelAPI.extractedResponse.responseModel"]
    calcPrice["calcPrice(usage, model)"]
    checkPrice{"price calculated?"}
    returnCost["Return { cost }"]
    returnError["Return { error, disableKey }"]
    
    start --> processRequest
    processRequest --> loop
    loop --> processChunk
    processChunk --> loop
    loop -->|"Complete"| extractUsage
    extractUsage --> extractModel
    extractModel --> calcPrice
    calcPrice --> checkPrice
    checkPrice -->|"Yes"| returnCost
    checkPrice -->|"No"| returnError
    
    style start fill:#e1f5ff
    style returnCost fill:#e8f5e9
    style returnError fill:#ffe1e1
```

**Sources:** [gateway/src/providers/default.ts:468-493]()

---

## Middleware System

Middleware allows custom behavior to be injected into the request lifecycle without modifying provider implementations.

### Middleware Interface

```typescript
interface Middleware {
  dispatch(next: Next): Next
}

type Next = (proxy: DefaultProviderProxy) => Promise<
  | ProxyStreamingSuccess
  | ProxySuccess
  | ProxyInvalidRequest
  | ProxyUnexpectedResponse
  | ProxyWhitelistedEndpoint
  | ProxyRequestModelNotFound
>
```

**Sources:** [gateway/src/providers/default.ts:81-94]()

### Middleware Chain Execution

```mermaid
graph LR
    dispatch["dispatch()"]
    middleware1["Middleware 1"]
    middleware2["Middleware 2"]
    middlewareN["Middleware N"]
    dispatchInner["dispatchInner()"]
    
    dispatch --> middleware1
    middleware1 -->|"next(proxy)"| middleware2
    middleware2 -->|"next(proxy)"| middlewareN
    middlewareN -->|"next(proxy)"| dispatchInner
    
    style dispatch fill:#e1f5ff
    style dispatchInner fill:#fff4e1
```

The middleware chain is built using `reduceRight()`, executing from last to first:

```typescript
const layers = this.middlewares.reduceRight(
  (next, middleware) => middleware.dispatch(next),
  (proxy: DefaultProviderProxy) => proxy.dispatchInner(),
)
return await layers(this)
```

**Sources:** [gateway/src/providers/default.ts:282-287]()

---

## Integration with External Systems

### GenAI Prices Integration

The Provider System integrates with `@pydantic/genai-prices` for cost calculation:

```mermaid
graph TB
    subgraph "Provider System"
        usageProvider["usageProvider()"]
        extractUsage["extractUsage()"]
        calcCost["calcPrice()"]
    end
    
    subgraph "@pydantic/genai-prices"
        findProvider["findProvider({ providerId })"]
        extractUsageLib["extractUsage(provider, body, apiFlavor)"]
        calcPriceLib["calcPrice(usage, model, { provider })"]
        priceData[("Pricing Data")]
    end
    
    usageProvider --> findProvider
    findProvider --> extractUsage
    extractUsage --> extractUsageLib
    extractUsageLib --> calcCost
    calcCost --> calcPriceLib
    calcPriceLib --> priceData
    
    style usageProvider fill:#e1f5ff
    style priceData fill:#e8f5e9
```

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `findProvider()` | Locate provider definition | `{ providerId: string }` | `UsageProvider` or `undefined` |
| `extractUsage()` | Extract token usage from response | `provider, body, apiFlavor` | `{ model: string, usage: Usage }` |
| `calcPrice()` | Calculate cost from usage | `usage, model, { provider }` | `{ total_price: number }` or `undefined` |

**Sources:** [gateway/src/providers/default.ts:1-7](), [gateway/src/providers/default.ts:175-177](), [gateway/src/providers/default.ts:227-255]()

### OpenTelemetry Integration

The Provider System creates detailed spans with GenAI semantic conventions:

```mermaid
graph TB
    start["dispatchInner() or dispatchStreaming()"]
    success["Successful response"]
    extractAttrs["otelAttributes(requestBody, responseBody)"]
    modelAPI["modelAPI.extractOtelAttributes()"]
    requestAttrs["attributesFromRequest(request)"]
    responseAttrs["attributesFromResponse(response)"]
    endSpan["otelSpan.end(name, attributes, options)"]
    
    start --> success
    success --> extractAttrs
    extractAttrs --> modelAPI
    success --> requestAttrs
    success --> responseAttrs
    modelAPI --> endSpan
    requestAttrs --> endSpan
    responseAttrs --> endSpan
    
    style start fill:#e1f5ff
    style endSpan fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:390-402](), [gateway/src/providers/default.ts:444-453](), [gateway/src/providers/default.ts:564-567]()

### Database Integration

Provider results are recorded to the database asynchronously:

```mermaid
graph LR
    success["Successful response"]
    recordSpend["Record spend to LimitDb"]
    runAfter["ctx.waitUntil()"]
    continue["Return response to client"]
    
    success --> recordSpend
    recordSpend --> runAfter
    success --> continue
    
    style success fill:#e1f5ff
    style continue fill:#e8f5e9
```

The `runAfter()` utility method uses `ctx.waitUntil()` to ensure database operations complete even after the response is sent:

```typescript
runAfter(name: string, promise: Promise<unknown>) {
  runAfter(this.ctx, name, promise)
}
```

**Sources:** [gateway/src/providers/default.ts:143-145](), [gateway/src/providers/default.ts:439]()

---

## Provider Response Types

The Provider System defines several response types to handle different scenarios:

### Response Type Hierarchy

```mermaid
graph TB
    DispatchResult["Dispatch Result"]
    Success["ProxySuccess"]
    Streaming["ProxyStreamingSuccess"]
    Invalid["ProxyInvalidRequest"]
    Unexpected["ProxyUnexpectedResponse"]
    Whitelisted["ProxyWhitelistedEndpoint"]
    ModelNotFound["ProxyRequestModelNotFound"]
    
    DispatchResult --> Success
    DispatchResult --> Streaming
    DispatchResult --> Invalid
    DispatchResult --> Unexpected
    DispatchResult --> Whitelisted
    DispatchResult --> ModelNotFound
    
    style DispatchResult fill:#e1f5ff
    style Success fill:#e8f5e9
    style Streaming fill:#e8f5e9
    style Invalid fill:#ffe1e1
    style Unexpected fill:#fff4e1
```

### Response Type Details

| Type | Fields | When Used |
|------|--------|-----------|
| `ProxySuccess` | `requestModel`, `requestBody`, `successStatus`, `responseHeaders`, `responseBody`, `responseModel`, `otelAttributes`, `usage`, `cost` | Successful non-streaming response with cost calculated |
| `ProxyStreamingSuccess` | `requestModel`, `requestBody`, `successStatus`, `responseHeaders`, `responseStream`, `otelAttributes`, `onStreamComplete` | Successful streaming response, cost calculated async |
| `ProxyWhitelistedEndpoint` | `response` | Endpoint that bypasses cost tracking (e.g., embeddings, models list) |
| `ProxyInvalidRequest` | `error`, `disableKey`, `requestModel` | Request validation failed or response parsing failed |
| `ProxyRequestModelNotFound` | `modelNotFound: true`, `requestModel` | Model pricing not found in genai-prices |
| `ProxyUnexpectedResponse` | `requestModel`, `requestBody`, `unexpectedStatus`, `responseHeaders`, `responseBody` | Non-2xx HTTP status from provider |

**Sources:** [gateway/src/providers/default.ts:20-65]()

---

## Error Handling and Key Disabling

The Provider System implements a safety mechanism to disable API keys when errors indicate potential unbilled usage.

### Key Disabling Logic

```mermaid
graph TB
    error{"Error Type"}
    checkDisableKey{"providerProxy.disableKey?"}
    invalidRequest["ProxyInvalidRequest"]
    disableTrue["disableKey = true"]
    disableFalse["disableKey = false"]
    disableDefault["disableKey = true (default)"]
    
    error --> invalidRequest
    invalidRequest --> checkDisableKey
    checkDisableKey -->|"true"| disableTrue
    checkDisableKey -->|"false"| disableFalse
    checkDisableKey -->|"undefined"| disableDefault
    
    style error fill:#e1f5ff
    style disableTrue fill:#ffe1e1
    style disableFalse fill:#e8f5e9
```

Key disabling is triggered when:
1. Response parsing fails (`extractUsage()` returns error)
2. Provider configuration sets `disableKey: true` (default)
3. The error suggests potential unbilled usage

Example scenarios:
- Unable to parse usage from response → disable key
- Unable to calculate cost → disable key
- HTTP 401 (auth error) → disable key
- HTTP 429 (rate limit) → do NOT disable key (retryable)

**Sources:** [gateway/src/providers/default.ts:155-157](), [gateway/src/providers/default.ts:378-381]()

---

## Constructor and Initialization

### ProviderOptions

The `DefaultProviderProxy` constructor accepts a `ProviderOptions` object:

```typescript
interface ProviderOptions {
  request: Request
  gatewayOptions: GatewayOptions
  apiKeyInfo: ApiKeyInfo
  providerProxy: ProviderProxy
  restOfPath: string
  ctx: ExecutionContext
  middlewares?: Middleware[]
  otelSpan: OtelSpan
}
```

| Field | Purpose |
|-------|---------|
| `request` | Original HTTP request from client |
| `gatewayOptions` | Gateway configuration (subFetch, githubSha, etc.) |
| `apiKeyInfo` | Authenticated API key information with spending limits |
| `providerProxy` | Provider configuration (baseUrl, credentials, injectCost, etc.) |
| `restOfPath` | URL path after provider prefix (e.g., `chat/completions`) |
| `ctx` | Cloudflare Workers execution context for waitUntil |
| `middlewares` | Optional middleware chain |
| `otelSpan` | OpenTelemetry span for tracing |

**Sources:** [gateway/src/providers/default.ts:96-105](), [gateway/src/providers/default.ts:126-135]()

---

## Utility Methods

### Safe Function Wrapper

The `safe()` utility wraps functions to catch and log errors without throwing:

```mermaid
graph LR
    fn["Function"]
    safe["safe(fn)"]
    try["try { fn(...args) }"]
    catch["catch { logfire.reportError() }"]
    returnUndefined["return undefined"]
    
    fn --> safe
    safe --> try
    try --> catch
    catch --> returnUndefined
    
    style fn fill:#e1f5ff
    style returnUndefined fill:#fff4e1
```

Used for non-critical operations like OTel attribute extraction:

```typescript
const otelAttributes = safe(this.otelAttributes.bind(this))(requestBodyData, responseBody)
```

**Sources:** [gateway/src/providers/default.ts:574-586](), [gateway/src/providers/default.ts:390]()

### User Agent Construction

The `userAgent()` method adds gateway information to requests:

```typescript
protected userAgent(): string {
  const userAgent = this.request.headers.get('user-agent')
  return `${String(userAgent)} via Pydantic AI Gateway ${this.options.githubSha.substring(0, 7)}, contact engineering@pydantic.dev`
}
```

Example: `python-httpx/0.27.0 via Pydantic AI Gateway abc1234, contact engineering@pydantic.dev`

**Sources:** [gateway/src/providers/default.ts:192-195]()

---

## Summary

The Provider System is a sophisticated abstraction layer that:

1. **Unifies Multiple Providers**: Single interface for OpenAI, Anthropic, Google, Groq, and Bedrock
2. **Template Method Pattern**: Base class defines lifecycle, subclasses customize behavior
3. **Cost Tracking**: Integrates with `@pydantic/genai-prices` for accurate usage extraction
4. **Streaming Support**: Handles both SSE and Amazon EventStream formats
5. **Middleware Extensibility**: Chain custom behavior without modifying providers
6. **Observability**: Comprehensive OpenTelemetry spans with GenAI conventions
7. **Safety**: Disables keys when cost cannot be calculated to prevent unbilled usage
8. **Async Processing**: Uses `ctx.waitUntil()` for non-blocking database operations

The system's architecture allows easy addition of new providers by extending `DefaultProviderProxy` and overriding specific template methods as needed.

**Sources:** [gateway/src/providers/default.ts:1-587](), [gateway/src/types.ts:59-81]()

---

