<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 6 Provider Integrations · fetched 2026-11-25 -->

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document provides an overview of all supported AI provider integrations in the Pydantic AI Gateway. It covers the common abstraction layer, configuration interface, and request lifecycle that applies to all providers.

For implementation details of specific providers, see:
- [OpenAI Provider](#6.1)
- [Anthropic Provider](#6.2)
- [Google Vertex AI Provider](#6.3)
- [Other Providers](#6.4) (Groq, AWS Bedrock)

For information about creating custom provider integrations, see [Creating Custom Providers](#5.2).

---

## Supported Providers

The gateway currently supports five AI providers, each with its own `ProviderID` and implementation class:

| Provider ID | Implementation Class | Default Base URL | Authentication Method | Streaming Support |
|------------|---------------------|------------------|----------------------|-------------------|
| `openai` | `OpenAIProvider` | `https://api.openai.com/v1` | Bearer token | SSE |
| `anthropic` | `AnthropicProvider` | `https://api.anthropic.com/v1` | `x-api-key` header | SSE |
| `google-vertex` | `GoogleVertexProvider` | Regional endpoints | OAuth2 / Service Account | SSE |
| `groq` | `GroqProvider` | `https://api.groq.com/openai/v1` | Bearer token | SSE |
| `bedrock` | `BedrockProvider` | Regional endpoints | AWS SigV4 | EventStream |

**Sources:** [gateway/src/types.ts:41-51]()

---

## Provider Configuration Interface

Each provider is configured through the `ProviderProxy` interface, which defines how the gateway communicates with the upstream AI service:

```typescript
interface ProviderProxy {
  providerId: ProviderID          // Determines which implementation class to use
  baseUrl: string                 // Target URL for API requests
  injectCost: boolean             // Whether to add cost estimates to responses
  credentials: string             // API key or service account JSON
  profile?: string                // Optional identifier for multiple configs
  disableKey?: boolean            // Whether to disable keys on error (default: true)
  isBuiltIn?: boolean             // Whether provider is platform-managed
}
```

The `providerId` field determines which concrete implementation class will handle requests. The `credentials` field may contain either:
- An API key string (OpenAI, Anthropic, Groq)
- A service account JSON string (Google Vertex)
- AWS credentials (Bedrock)

**Sources:** [gateway/src/types.ts:59-81]()

---

## Provider Implementation Architecture

All provider implementations extend the `DefaultProviderProxy` abstract base class, which implements a template method pattern for request processing.

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["ProviderProxy Config"]
    end
    
    subgraph "Abstraction Layer"
        Base["DefaultProviderProxy<br/>(Abstract Base Class)"]
        
        subgraph "Template Methods"
            PrepReq["prepRequest()<br/>Parse JSON body"]
            ReqHeaders["requestHeaders()<br/>Add auth"]
            URL["url()<br/>Construct endpoint"]
            Extract["extractUsage()<br/>Parse tokens/cost"]
            Stream["dispatchStreaming()<br/>Handle SSE/EventStream"]
            Check["check()<br/>Validate request"]
        end
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        GoogleVertex["GoogleVertexProvider"]
        Groq["GroqProvider"]
        Bedrock["BedrockProvider"]
    end
    
    subgraph "External Integrations"
        GenAIPrices["@pydantic/genai-prices<br/>calcPrice()<br/>extractUsage()"]
        ModelAPI["ModelAPI<br/>extractOtelAttributes()"]
    end
    
    Config -->|"instantiates"| Base
    Base --> PrepReq
    Base --> ReqHeaders
    Base --> URL
    Base --> Extract
    Base --> Stream
    Base --> Check
    
    Base <-.->|"extends"| OpenAI
    Base <-.->|"extends"| Anthropic
    Base <-.->|"extends"| GoogleVertex
    Base <-.->|"extends"| Groq
    Base <-.->|"extends"| Bedrock
    
    Extract --> GenAIPrices
    Base --> ModelAPI
```

Each provider overrides specific template methods to implement provider-specific behavior while inheriting common functionality like middleware support, error handling, and observability.

**Sources:** [gateway/src/providers/default.ts:107-135](), [gateway/src/types.ts:59-81]()

---

## Core Provider Lifecycle

The `DefaultProviderProxy` defines the following request lifecycle through the `dispatch()` method:

```mermaid
sequenceDiagram
    participant Gateway as "gatewayFetch"
    participant Proxy as "DefaultProviderProxy"
    participant Middleware as "Middleware Chain"
    participant Provider as "AI Provider API"
    participant GenAI as "@pydantic/genai-prices"
    participant OTel as "OpenTelemetry"
    
    Gateway->>Proxy: dispatch()
    Proxy->>Middleware: Apply middleware layers
    Middleware->>Proxy: dispatchInner()
    
    Proxy->>Proxy: check()<br/>Validate request
    
    Proxy->>Proxy: prepRequest()<br/>Parse JSON body
    Note over Proxy: Extract model field
    
    Proxy->>Proxy: requestHeaders()<br/>Add authentication
    
    Proxy->>Proxy: url()<br/>Construct endpoint
    
    Proxy->>Provider: fetch(url, headers, body)
    Provider-->>Proxy: Response
    
    alt Streaming Response
        Proxy->>Proxy: dispatchStreaming()
        Note over Proxy: Parse SSE/EventStream
        Proxy->>Proxy: processChunks()
        Proxy->>GenAI: calcPrice(usage, model)
        Proxy->>OTel: Create span with GenAI attributes
    else Non-Streaming Response
        Proxy->>Proxy: extractUsage()
        Proxy->>GenAI: extractUsage(response)<br/>calcPrice(usage, model)
        Proxy->>Proxy: injectCost()<br/>(if enabled)
        Proxy->>OTel: Create span with GenAI attributes
    end
    
    Proxy-->>Gateway: ProxySuccess or ProxyStreamingSuccess
```

**Sources:** [gateway/src/providers/default.ts:274-403]()

---

## Template Methods Reference

The `DefaultProviderProxy` class defines the following template methods that providers can override:

### Core Request Processing

| Method | Purpose | Default Behavior | Override Frequency |
|--------|---------|------------------|-------------------|
| `check()` | Validate request before dispatch | No validation | Rarely |
| `prepRequest()` | Parse request body and extract model | Parse JSON, extract `model` field | Rarely |
| `url()` | Construct target API URL | `${baseUrl}/${restOfPath}` | Often |
| `method()` | HTTP method for request | Use incoming request method | Rarely |
| `requestHeaders()` | Add authentication headers | `Authorization: Bearer ${credentials}` | Always |
| `userAgent()` | Construct User-Agent header | Include gateway version and contact | Never |

### Response Processing

| Method | Purpose | Default Behavior | Override Frequency |
|--------|---------|------------------|-------------------|
| `extractUsage()` | Parse tokens and calculate cost | Use `@pydantic/genai-prices` | Rarely |
| `responseHeaders()` | Filter/modify response headers | Pass through all headers | Sometimes |
| `injectCost()` | Add cost estimate to response | Inject into `usage` object | Never |
| `inferResponseModel()` | Infer model from URL/request | Return `null` | Sometimes |

### Provider Identification

| Method | Purpose | Default Behavior | Override Frequency |
|--------|---------|------------------|-------------------|
| `providerId()` | Return provider identifier | Read from `providerProxy.providerId` | Never |
| `apiFlavor()` | Specify API variant | Return `undefined` | Sometimes |
| `usageProvider()` | Get provider for cost calc | Find by `providerId` | Rarely |
| `modelAPI()` | Get API parser for streaming | Throw error (must override) | Always for streaming |

### Streaming Support

| Method | Purpose | Default Behavior | Override Frequency |
|--------|---------|------------------|-------------------|
| `isStreaming()` | Detect streaming responses | Check content-type and `stream` field | Sometimes |
| `dispatchStreaming()` | Handle streaming responses | Parse SSE, extract usage | Rarely |
| `parseSSE()` | Parse Server-Sent Events | Use `eventsource-parser` library | Never |
| `parseAmazonEventStream()` | Parse AWS EventStream format | Use `@smithy/eventstream-codec` | Never |

**Sources:** [gateway/src/providers/default.ts:137-567]()

---

## Cost Calculation and Usage Tracking

All providers integrate with the `@pydantic/genai-prices` library for consistent cost calculation:

```mermaid
graph LR
    subgraph "Response Processing"
        Response["AI Provider Response"]
        ExtractUsage["extractUsage()"]
        Usage["Usage Object<br/>{input_tokens, output_tokens,<br/>cache_read_tokens, etc.}"]
    end
    
    subgraph "@pydantic/genai-prices"
        FindProvider["findProvider()<br/>(by providerId)"]
        GenAIExtract["extractUsage()<br/>(parse response)"]
        CalcPrice["calcPrice()<br/>(usage, model, provider)"]
        Price["Price<br/>{total_price, breakdown}"]
    end
    
    subgraph "Gateway"
        RecordSpend["Record Spend<br/>(LimitDbD1)"]
        InjectCost["injectCost()<br/>(if enabled)"]
        OTelSpan["OTel Span<br/>(GenAI attributes)"]
    end
    
    Response --> ExtractUsage
    ExtractUsage --> FindProvider
    ExtractUsage --> GenAIExtract
    GenAIExtract --> Usage
    Usage --> CalcPrice
    CalcPrice --> Price
    
    Price --> RecordSpend
    Price --> InjectCost
    Price --> OTelSpan
```

The `extractUsage()` method performs the following steps:

1. Parse response JSON
2. Find the usage provider via `findProvider({ providerId })`
3. Extract usage data via `extractUsage(provider, responseBody, apiFlavor())`
4. Calculate cost via `calcPrice(usage, responseModel, { provider })`
5. Return `{ responseBody, responseModel, usage, cost }`

If cost calculation fails, the provider returns a `ProxyInvalidRequest` error and may disable the API key to prevent unmeasured spending.

**Sources:** [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:1-7]()

---

## Streaming Support

Providers support two streaming formats:

### Server-Sent Events (SSE)

Used by OpenAI, Anthropic, Google Vertex, and Groq. The gateway:

1. Detects streaming via `content-type: text/event-stream` header
2. Tees the response stream for concurrent processing
3. Parses events using the `eventsource-parser` library
4. Accumulates usage data from chunks via `ModelAPI.processChunk()`
5. Calculates final cost after stream completion
6. Returns stream immediately while processing runs in background via `runAfter()`

```typescript
// Detect streaming
protected isStreaming(responseHeaders: Headers, requestBodyData: JsonData): boolean {
  return (
    responseHeaders.get('content-type')?.toLowerCase().startsWith('text/event-stream') ||
    responseHeaders.get('content-type')?.toLowerCase().startsWith('application/vnd.amazon.eventstream') ||
    ('stream' in requestBodyData && requestBodyData.stream === true)
  )
}
```

### AWS EventStream

Used exclusively by AWS Bedrock. The format uses:
- 4-byte length prefix for each message
- Binary encoding via `@smithy/eventstream-codec`
- Chunked processing with buffer management

```mermaid
graph TB
    subgraph "Stream Processing"
        Response["Provider Response<br/>(ReadableStream)"]
        Tee["stream.tee()<br/>(split into 2 streams)"]
        Client["responseStream<br/>(to client)"]
        Processing["processingStream<br/>(for usage tracking)"]
    end
    
    subgraph "Parser Selection"
        ContentType["Check content-type header"]
        SSEParser["parseSSE()<br/>(eventsource-parser)"]
        EventParser["parseAmazonEventStream()<br/>(@smithy/eventstream-codec)"]
    end
    
    subgraph "Usage Extraction"
        ModelAPI["modelAPI.processRequest()"]
        Chunks["for await (chunk of events)"]
        ProcessChunk["modelAPI.processChunk()"]
        Extract["modelAPI.extractedResponse"]
        CalcCost["calcPrice()"]
    end
    
    Response --> Tee
    Tee --> Client
    Tee --> Processing
    
    Processing --> ContentType
    ContentType -->|"text/event-stream"| SSEParser
    ContentType -->|"application/vnd.amazon.eventstream"| EventParser
    
    SSEParser --> ModelAPI
    EventParser --> ModelAPI
    
    ModelAPI --> Chunks
    Chunks --> ProcessChunk
    ProcessChunk --> Extract
    Extract --> CalcCost
    
    Client -.->|"return immediately"| Gateway["Gateway Response"]
    CalcCost -.->|"runAfter()"| RecordSpend["Record Spend"]
```

The `onStreamComplete` promise tracks cost calculation and resolves to either `{ cost }` or `{ error, disableKey }`.

**Sources:** [gateway/src/providers/default.ts:405-466](), [gateway/src/providers/default.ts:495-550](), [gateway/src/providers/default.ts:552-558]()

---

## Provider-Specific Features

Each provider implementation overrides template methods to handle its unique characteristics:

### Authentication Variations

| Provider | Method | Implementation |
|----------|--------|----------------|
| OpenAI | `requestHeaders()` | `Authorization: Bearer ${credentials}` |
| Anthropic | `requestHeaders()` | `x-api-key: ${credentials}` |
| Google Vertex | `requestHeaders()` | OAuth2 token from service account JSON |
| Groq | `requestHeaders()` | `Authorization: Bearer ${credentials}` |
| Bedrock | `requestHeaders()` | AWS SigV4 signing with credentials |

### URL Construction

Providers construct different URL patterns:

- **OpenAI/Groq**: Direct path append: `${baseUrl}/${restOfPath}`
- **Anthropic**: Direct path append with version header
- **Google Vertex**: Regional URLs with project/location interpolation
- **Bedrock**: Regional URLs with AWS service endpoints

### API Flavors

The `apiFlavor()` method allows providers to specify API variants for cost calculation:

- **Google Vertex**: Returns `'anthropic'` when using Anthropic-on-Vertex API
- **Other providers**: Return `undefined` (use default flavor)

This ensures the `@pydantic/genai-prices` library applies the correct pricing model.

**Sources:** [gateway/src/providers/default.ts:159-161](), [gateway/src/providers/default.ts:183-190](), [gateway/src/providers/default.ts:197-201]()

---

## Error Handling and Key Disabling

When a provider cannot calculate costs for a response, it returns a `ProxyInvalidRequest` with the `disableKey` flag:

```typescript
export interface ProxyInvalidRequest {
  error: string
  disableKey?: boolean  // If true, immediately disable the API key
  requestModel?: string
}
```

The `disableKey()` method determines whether to disable keys on error:

```typescript
disableKey(): boolean {
  return this.providerProxy.disableKey ?? true  // Default: true
}
```

This prevents unmeasured spending when:
- Response usage data cannot be parsed
- Model is not found in pricing database
- Cost calculation fails unexpectedly

API keys are marked with status `'blocked'` and must be manually re-enabled after investigation.

**Sources:** [gateway/src/providers/default.ts:46-51](), [gateway/src/providers/default.ts:155-157](), [gateway/src/types.ts:3-8]()

---

## Middleware Integration

Providers support middleware via the `Middleware` interface, which allows intercepting the dispatch process:

```typescript
export interface Middleware {
  dispatch(next: Next): Next
}

type Next = (proxy: DefaultProviderProxy) => Promise<
  ProxyStreamingSuccess | ProxySuccess | ProxyInvalidRequest | ...
>
```

Middlewares are applied in reverse order (right-to-left) to create a nested chain:

```typescript
async dispatch(): Promise<...> {
  const layers = this.middlewares.reduceRight(
    (next, middleware) => middleware.dispatch(next),
    (proxy: DefaultProviderProxy) => proxy.dispatchInner(),
  )
  return await layers(this)
}
```

This allows middleware to:
- Modify requests before dispatch
- Transform responses after dispatch
- Implement retry logic
- Add custom logging or metrics

**Sources:** [gateway/src/providers/default.ts:92-94](), [gateway/src/providers/default.ts:274-287]()

---

## OpenTelemetry Integration

All providers generate comprehensive OpenTelemetry spans via the `modelAPI()` method:

```typescript
protected otelAttributes(requestBody: JsonData, responseBody: JsonData): GenAIAttributes {
  const modelAPI = this.modelAPI()
  return modelAPI.extractOtelAttributes(requestBody, responseBody)
}
```

The `GenAIAttributes` include:
- `gen_ai.system`: Provider identifier (e.g., `'openai'`)
- `gen_ai.request.model`: Requested model name
- `gen_ai.response.model`: Actual model used
- `gen_ai.usage.input_tokens`: Input token count
- `gen_ai.usage.output_tokens`: Output token count
- `gen_ai.usage.total_tokens`: Total token count
- Additional provider-specific attributes

For streaming requests, spans are created after the entire stream is processed, using accumulated usage data from chunks.

**Sources:** [gateway/src/providers/default.ts:564-567](), [gateway/src/providers/default.ts:419-422](), [gateway/src/providers/default.ts:444-453]()

---

## Whitelisted Endpoints

Providers can designate certain endpoints as "whitelisted," meaning they bypass cost calculation and spending limits:

```typescript
protected isWhitelistedEndpoint(): boolean {
  return false  // Override to return true for specific endpoints
}
```

Whitelisted endpoints:
- Skip usage extraction
- Don't record spending
- Return responses directly via `ProxyWhitelistedEndpoint`
- Still generate basic HTTP spans for observability

This is useful for endpoints like model listing (`/models`) that don't incur costs.

**Sources:** [gateway/src/providers/default.ts:560-562](), [gateway/src/providers/default.ts:334-345](), [gateway/src/providers/default.ts:32-34]()

---

