<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 4 Gateway Core · fetched 2026-11-25 -->

# Gateway Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



This page provides a deep dive into the gateway's core request processing logic. It covers the entry point (`gatewayFetch`), authentication flow, route resolution, provider selection, dispatch with automatic fallback, and response handling. 

For detailed information on specific subsystems, see:
- Authentication caching and project state invalidation: [Authentication System](#4.2)
- Multi-level spending limits and enforcement: [Rate Limiting and Spending Limits](#4.3)
- Extending gateway behavior with custom logic: [Middleware System](#4.4)

---

## Overview

The Gateway Core implements the main request processing pipeline that transforms incoming HTTP requests into AI provider API calls. The pipeline consists of several sequential stages:

1. **Entry and routing**: Parse the request URL to determine the target provider or routing group
2. **Authentication**: Validate the API key and retrieve associated configuration
3. **Rate limiting**: Check if the request should be throttled
4. **Provider selection**: Determine which provider(s) to use based on routing configuration
5. **Dispatch**: Forward the request to the selected provider with automatic fallback on retryable errors
6. **Cost tracking**: Record spending and enforce limits
7. **Response**: Return the provider's response to the client

The core logic is implemented in `gateway/src/gateway.ts` and exposed through `gateway/src/index.ts`.

**Sources**: [gateway/src/gateway.ts:11-43](), [gateway/src/index.ts:46-69]()

---

## Entry Point Architecture

```mermaid
graph TB
    Client["Client Request"]
    gatewayFetch["gatewayFetch()<br/>(index.ts:46)"]
    IndexRoute["Index Route<br/>'/'"]
    GatewayRoute["Gateway Route<br/>'/{provider}/{path}'"]
    gateway["gateway()<br/>(gateway.ts:11)"]
    IndexResponse["ASCII Art Response"]
    GatewayResponse["Provider Response"]
    RefreshPrices["refreshGenaiPrices()"]
    
    Client --> gatewayFetch
    gatewayFetch --> RefreshPrices
    gatewayFetch --> IndexRoute
    gatewayFetch --> GatewayRoute
    IndexRoute --> IndexResponse
    GatewayRoute --> gateway
    gateway --> GatewayResponse
    
    IndexResponse --> Client
    GatewayResponse --> Client
```

The `gatewayFetch` function is the primary entry point for all requests. It performs initial request classification and delegates to either the index handler (for `/` requests) or the main `gateway` function.

| Function | Location | Purpose |
|----------|----------|---------|
| `gatewayFetch` | [gateway/src/index.ts:46-69]() | Entry point, handles routing and error boundary |
| `gateway` | [gateway/src/gateway.ts:11-43]() | Main request handler, orchestrates authentication and dispatch |
| `index` | [gateway/src/index.ts:71-94]() | Handles root path requests, returns gateway information |

The entry point also triggers `refreshGenaiPrices()` asynchronously to keep pricing data up-to-date for cost calculation.

**Sources**: [gateway/src/index.ts:46-69](), [gateway/src/gateway.ts:11-43]()

---

## Request Lifecycle

The following sequence diagram shows the complete flow of a request through the gateway core:

```mermaid
sequenceDiagram
    participant Client
    participant gatewayFetch
    participant gateway
    participant apiKeyAuth
    participant rateLimiter
    participant getProviderProxies
    participant gatewayWithLimiter
    participant ProviderProxy
    participant Provider
    
    Client->>gatewayFetch: "POST /{route}/{path}"
    gatewayFetch->>gateway: "gateway(request, proxyPath, ctx, options)"
    
    gateway->>gateway: "Parse route<br/>(/^\/([^/]+)\/(.*)$/)"
    Note over gateway: "Normalize legacy routes<br/>(openai-chat → openai)"
    
    gateway->>apiKeyAuth: "apiKeyAuth(request, ctx, options, rateLimiter)"
    apiKeyAuth-->>gateway: "ApiKeyInfo or Response"
    
    alt Authentication Failed
        gateway-->>Client: "401/403 Response"
    else Authentication Success
        gateway->>rateLimiter: "requestStart(apiKeyInfo)"
        rateLimiter-->>gateway: "null or error string"
        
        alt Rate Limited
            gateway-->>Client: "429 Too Many Requests"
        else Not Rate Limited
            gateway->>gatewayWithLimiter: "gatewayWithLimiter(...)"
            gatewayWithLimiter->>getProviderProxies: "getProviderProxies(route, mapping, routingGroups)"
            getProviderProxies-->>gatewayWithLimiter: "ProviderProxy[] or error"
            
            alt No Providers Found
                gatewayWithLimiter-->>Client: "404/400 Response"
            else Providers Available
                loop "For each provider (with fallback)"
                    gatewayWithLimiter->>ProviderProxy: "dispatch()"
                    ProviderProxy->>Provider: "Forward request"
                    Provider-->>ProviderProxy: "Response"
                    
                    alt Retryable Error (429, 5xx)
                        Note over gatewayWithLimiter: "Try next provider"
                    else Success or Non-Retryable
                        gatewayWithLimiter->>gatewayWithLimiter: "recordSpend()"
                        gatewayWithLimiter-->>Client: "Provider Response"
                    end
                end
            end
        end
    end
    
    gateway->>rateLimiter: "requestFinish()"
```

**Sources**: [gateway/src/gateway.ts:11-43](), [gateway/src/gateway.ts:151-284](), [gateway/src/index.ts:46-69]()

---

## Route Resolution and Normalization

The gateway extracts the provider route from the URL path using a regular expression pattern. The first path segment after the prefix identifies either a specific provider or a routing group.

### Route Parsing

```mermaid
graph LR
    URL["Request URL<br/>/openai/v1/chat/completions"]
    Regex["Route Regex<br/>/^\/([^/]+)\/(.*)$/"]
    Route["route: 'openai'"]
    RestPath["restOfPath: 'v1/chat/completions'"]
    
    URL --> Regex
    Regex --> Route
    Regex --> RestPath
```

The route parsing occurs in [gateway/src/gateway.ts:17-21]():

```typescript
const routeMatch = /^\/([^/]+)\/(.*)$/.exec(proxyPath)
if (!routeMatch) {
  return textResponse(404, 'Path not found')
}
let [, route, restOfPath] = routeMatch
```

### Legacy Route Compatibility

The gateway maintains backwards compatibility with older route formats by normalizing them to current provider IDs:

| Legacy Route | Normalized To | Line Reference |
|--------------|---------------|----------------|
| `openai-responses` | `openai` | [gateway/src/gateway.ts:24]() |
| `openai-chat` | `openai` | [gateway/src/gateway.ts:24]() |
| `chat` | `openai` | [gateway/src/gateway.ts:24]() |
| `responses` | `openai` | [gateway/src/gateway.ts:24]() |
| `google-vertex` | `gemini` | [gateway/src/gateway.ts:26-27]() |
| `bedrock` | `converse` | [gateway/src/gateway.ts:28-29]() |

**Sources**: [gateway/src/gateway.ts:17-30]()

---

## Provider Selection and Routing Groups

The `getProviderProxies` function determines which providers to use for a given route. It supports both direct provider mapping and weighted routing groups with priority-based failover.

### Provider Selection Logic

```mermaid
graph TB
    Route["Route Name"]
    CheckRoutingGroup{"Routing Group<br/>Exists?"}
    CheckProvider{"Provider<br/>Exists?"}
    RoutingGroupLogic["Routing Group Logic<br/>1. Normalize priority/weight<br/>2. Group by priority<br/>3. Random sample by weight"]
    DirectProvider["Return Single Provider"]
    NotFound["404 Route Not Found"]
    
    Route --> CheckRoutingGroup
    CheckRoutingGroup -->|Yes| RoutingGroupLogic
    CheckRoutingGroup -->|No| CheckProvider
    CheckProvider -->|Yes| DirectProvider
    CheckProvider -->|No| NotFound
    
    RoutingGroupLogic --> OrderedProviders["Ordered ProviderProxy[]"]
```

The function implements a two-phase sorting strategy:

1. **Priority Grouping**: Items are grouped by their `priority` value (higher priority first)
2. **Weighted Sampling**: Within each priority group, items are randomly selected based on their `weight`

### Weighted Random Sampling

The `weightedRandomSample` function ([gateway/src/gateway.ts:53-92]()) implements weighted random sampling without replacement. Items with zero weight always appear after items with positive weight, but are randomly ordered among themselves.

```typescript
// Normalization example (gateway/src/gateway.ts:114-118)
const normalizedItems = routingGroup.map((item, index) => ({
  ...item,
  priority: item.priority ?? -index,  // Default: order by position
  weight: Math.max(0, item.weight ?? 1),  // Default: weight 1, min 0
}))
```

### Provider Selection Table

| Scenario | Result | Line Reference |
|----------|--------|----------------|
| Routing group exists for route | Use routing group with priority/weight logic | [gateway/src/gateway.ts:100-148]() |
| No routing group, provider exists | Return single provider in array | [gateway/src/gateway.ts:102-104]() |
| No routing group, no provider | Return 404 with list of supported values | [gateway/src/gateway.ts:106-109]() |
| Routing group with no valid providers | Return 400 error message | [gateway/src/gateway.ts:142-147]() |

**Sources**: [gateway/src/gateway.ts:94-149]()

---

## Dispatch Loop and Automatic Fallback

The `gatewayWithLimiter` function orchestrates the actual provider dispatch with automatic failover on retryable errors.

### Dispatch Flow

```mermaid
graph TB
    Start["gatewayWithLimiter"]
    CheckStatus{"apiKeyInfo.status<br/>== 'active'?"}
    GetProxies["getProviderProxies()"]
    ValidProxies{"Valid<br/>Providers?"}
    LoopStart["For each providerProxy"]
    CreateProxy["new ProxyCls({...})"]
    Dispatch["proxy.dispatch()"]
    CheckResult{"Result Type"}
    CheckRetryable{"Retryable Error?<br/>(429, 5xx)"}
    NextProvider["Continue to<br/>next provider"]
    RecordSpend["recordSpend()"]
    ReturnResponse["Return Response"]
    Return403["403 Unauthorized"]
    Return404["404/400 Error"]
    
    Start --> CheckStatus
    CheckStatus -->|No| Return403
    CheckStatus -->|Yes| GetProxies
    GetProxies --> ValidProxies
    ValidProxies -->|No| Return404
    ValidProxies -->|Yes| LoopStart
    LoopStart --> CreateProxy
    CreateProxy --> Dispatch
    Dispatch --> CheckResult
    CheckResult -->|unexpectedStatus| CheckRetryable
    CheckRetryable -->|Yes| NextProvider
    CheckRetryable -->|No| ReturnResponse
    CheckResult -->|Success/Error| RecordSpend
    RecordSpend --> ReturnResponse
    NextProvider --> LoopStart
```

### Retryable Error Logic

The gateway automatically retries with the next provider when it encounters retryable errors:

```typescript
// From gateway/src/gateway.ts:383-385
function isRetryableError(status: number): boolean {
  return status === 429 || (status >= 500 && status <= 599)
}
```

Retryable errors include:
- **429**: Rate limit exceeded at provider
- **5xx**: Server errors at provider

The retry logic is implemented in [gateway/src/gateway.ts:212-219]():

```typescript
if ('unexpectedStatus' in result && isRetryableError(result.unexpectedStatus)) {
  logfire.info('Provider failed with retryable error, trying next provider', {
    providerId: providerProxy.providerId,
    status: result.unexpectedStatus,
    route,
  })
  continue
}
```

### Dispatch Loop Context

For each provider in the ordered list, the gateway:

1. **Instantiates provider proxy**: Creates a new instance of the provider-specific class
2. **Creates OTel span**: Starts tracing for the provider request
3. **Dispatches request**: Calls `proxy.dispatch()` with cloned request (body is consumed)
4. **Handles errors**: Catches connection errors and continues to next provider
5. **Processes result**: Records spending, handles streaming, or returns errors
6. **Breaks on success**: Stops trying additional providers on successful response

**Sources**: [gateway/src/gateway.ts:151-284](), [gateway/src/gateway.ts:383-385]()

---

## Response Handling

The gateway handles multiple response types from provider proxies, each with different processing requirements.

### Response Types

```mermaid
graph TB
    Result["Provider Dispatch Result"]
    CheckType{"Result Type"}
    
    StreamResponse["responseStream<br/>Streaming response"]
    DirectResponse["response<br/>Pre-built Response"]
    SuccessResponse["successStatus<br/>Non-streaming success"]
    ErrorResponse["error<br/>Invalid request"]
    UnexpectedResponse["unexpectedStatus<br/>Provider error"]
    ModelNotFoundResponse["modelNotFound<br/>Unsupported model"]
    
    StreamHandling["1. Create streaming Response<br/>2. Record spend after stream<br/>3. Send OTel after complete"]
    DirectHandling["Return Response directly"]
    SuccessHandling["1. Record spend<br/>2. Create Response<br/>3. Send OTel"]
    ErrorHandling["1. Maybe block key<br/>2. Return 400 Response"]
    UnexpectedHandling["Return Response<br/>with provider status"]
    ModelNotFoundHandling["Return 404 with<br/>helpful message"]
    
    Result --> CheckType
    CheckType -->|"'responseStream' in result"| StreamResponse
    CheckType -->|"'response' in result"| DirectResponse
    CheckType -->|"'successStatus' in result"| SuccessResponse
    CheckType -->|"'error' in result"| ErrorResponse
    CheckType -->|"'unexpectedStatus' in result"| UnexpectedResponse
    CheckType -->|"'modelNotFound' in result"| ModelNotFoundResponse
    
    StreamResponse --> StreamHandling
    DirectResponse --> DirectHandling
    SuccessResponse --> SuccessHandling
    ErrorResponse --> ErrorHandling
    UnexpectedResponse --> UnexpectedHandling
    ModelNotFoundResponse --> ModelNotFoundHandling
```

### Response Type Details

| Result Type | Fields | Processing | Line Reference |
|-------------|--------|------------|----------------|
| **responseStream** | `successStatus`, `responseHeaders`, `responseStream`, `onStreamComplete` | Create streaming Response, record spend async via `runAfter` | [gateway/src/gateway.ts:232-255]() |
| **response** | `response` | Return pre-built Response directly | [gateway/src/gateway.ts:230-231]() |
| **successStatus** | `successStatus`, `responseHeaders`, `responseBody`, `cost` | Record spend, create Response with body | [gateway/src/gateway.ts:259-262]() |
| **error** | `error`, `disableKey` | Optionally block API key, return 400 with error message | [gateway/src/gateway.ts:263-273]() |
| **unexpectedStatus** | `unexpectedStatus`, `responseHeaders`, `responseBody` | Return Response with provider's status code | [gateway/src/gateway.ts:275-276]() |
| **modelNotFound** | `requestModel` | Return 404 with helpful message about unsupported model | [gateway/src/gateway.ts:256-258]() |

### Streaming Response Handling

For streaming responses, the gateway uses Cloudflare Workers' `ExecutionContext.waitUntil()` to record spending and send telemetry after the stream completes:

```typescript
// From gateway/src/gateway.ts:234-253
runAfter(
  ctx,
  'recordSpend',
  (async () => {
    const complete = await onStreamComplete
    if ('cost' in complete && complete.cost) {
      await recordSpend(apiKeyInfo, complete.cost, options)
    } else if ('error' in complete) {
      const { disableKey } = complete
      if (disableKey) {
        await blockApiKey(apiKeyInfo, options, JSON.stringify(complete.error))
      }
    }
    await otel.send()
  })(),
)
```

**Sources**: [gateway/src/gateway.ts:229-283]()

---

## Spending Enforcement

The gateway enforces multi-level spending limits at key, user, and project levels across multiple time scopes (daily, weekly, monthly, total).

### Spending Record Flow

```mermaid
graph TB
    Response["Provider Response<br/>with Usage Data"]
    RecordSpend["recordSpend(apiKey, cost, options)"]
    BuildScopes["Build SpendScope[]<br/>for all limits"]
    IncrementSpend["limitDb.incrementSpend()"]
    CheckExceeded{"Limits<br/>Exceeded?"}
    DisableKey["disableApiKey()<br/>with expiration TTL"]
    Continue["Continue"]
    
    Response --> RecordSpend
    RecordSpend --> BuildScopes
    BuildScopes --> IncrementSpend
    IncrementSpend --> CheckExceeded
    CheckExceeded -->|Yes| DisableKey
    CheckExceeded -->|No| Continue
```

The `recordSpend` function ([gateway/src/gateway.ts:303-351]()) constructs an array of `SpendScope` objects representing all applicable spending limits:

- **Key scopes**: daily, weekly, monthly, total
- **User scopes**: daily, weekly, monthly (if user exists)
- **Project scopes**: daily, weekly, monthly

Each scope includes its current interval boundary (`scopeInterval`) and configured limit. The `limitDb.incrementSpend()` method atomically increments spending across all scopes and returns any that were exceeded.

### Key Disabling on Limit Exceeded

When spending limits are exceeded, the gateway disables the API key with an automatic expiration:

```typescript
// From gateway/src/gateway.ts:364-381
function calculateExpirationTtl(ex: ExceededScope[]): number | undefined {
  const scopes = new Set(ex.map(({ scope }) => scope))
  if (scopes.has('total')) {
    return  // undefined = permanent disable
  } else if (scopes.has('monthly')) {
    d = endOfMonth(now)
  } else if (scopes.has('weekly')) {
    d = endOfWeek(now)
  } else if (scopes.has('daily')) {
    d = new Date(now)
  }
  d.setHours(23, 59, 59)
  return Math.floor((d.getTime() - now.getTime()) / 1000)
}
```

The TTL is calculated based on the most restrictive exceeded scope:
- **total**: No TTL (permanently disabled)
- **monthly**: TTL until end of month
- **weekly**: TTL until end of week
- **daily**: TTL until end of day

**Sources**: [gateway/src/gateway.ts:303-381]()

---

## Key Blocking for Invalid Requests

In addition to spending limits, the gateway can temporarily block API keys that make invalid requests to prevent abuse.

The `blockApiKey` function ([gateway/src/gateway.ts:286-289]()) disables a key for 5 minutes:

```typescript
async function blockApiKey(apiKey: ApiKeyInfo, options: GatewayOptions, reason: string): Promise<void> {
  const expirationTtl = 300 // block for 5 minutes
  await disableApiKey(apiKey, options, reason, 'blocked', expirationTtl)
}
```

This is triggered when a provider proxy returns `{ error: string, disableKey: true }`, indicating a malformed request that suggests the API key is being misused.

**Sources**: [gateway/src/gateway.ts:286-301]()

---

## Key Functions Reference

### Core Functions

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `gatewayFetch` | `(request, url, ctx, options)` | Main entry point for all gateway requests | [gateway/src/index.ts:46-69]() |
| `gateway` | `(request, proxyPath, ctx, options)` | Orchestrates authentication and calls `gatewayWithLimiter` | [gateway/src/gateway.ts:11-43]() |
| `gatewayWithLimiter` | `(request, restOfPath, route, apiKeyInfo, ctx, options)` | Implements provider selection, dispatch loop, and response handling | [gateway/src/gateway.ts:151-284]() |

### Provider Selection

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `getProviderProxies` | `(route, providerProxyMapping, routingGroups)` | Determines provider list for a route with priority/weight logic | [gateway/src/gateway.ts:94-149]() |
| `weightedRandomSample` | `(items[])` | Performs weighted random sampling for routing groups | [gateway/src/gateway.ts:53-92]() |

### Cost and Limits

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `recordSpend` | `(apiKey, spend, options)` | Records spending across all scopes and enforces limits | [gateway/src/gateway.ts:303-351]() |
| `calculateExpirationTtl` | `(ex[])` | Calculates TTL for disabled keys based on exceeded scopes | [gateway/src/gateway.ts:364-381]() |
| `disableApiKey` | `(apiKey, options, reason, newStatus, expirationTtl?)` | Disables an API key in cache and database | [gateway/src/gateway.ts:291-301]() |
| `blockApiKey` | `(apiKey, options, reason)` | Temporarily blocks an API key for 5 minutes | [gateway/src/gateway.ts:286-289]() |

### Error Handling

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `isRetryableError` | `(status)` | Determines if an HTTP status is retryable (429, 5xx) | [gateway/src/gateway.ts:383-385]() |

**Sources**: [gateway/src/index.ts:46-69](), [gateway/src/gateway.ts:11-385]()

---

## ExecutionContext and Asynchronous Operations

The gateway uses Cloudflare Workers' `ExecutionContext.waitUntil()` to perform operations that should not block the response. The `runAfter` utility ([gateway/src/utils.ts:33-44]()) wraps promises with error handling and logging:

```typescript
export function runAfter(ctx: ExecutionContext, name: string, promise: Promise<unknown>) {
  ctx.waitUntil(wrapLogfire(name, promise))
}
```

Operations deferred via `runAfter`:
- **Cache updates**: `setApiKeyCache()` after authentication
- **Spend recording**: `recordSpend()` for non-streaming responses
- **Telemetry**: `otel.send()` to export traces
- **Rate limiter cleanup**: `rateLimiter.requestFinish()`
- **Stream completion**: Cost calculation and spend recording for streaming responses

This ensures the gateway can return responses quickly while still performing necessary bookkeeping operations.

**Sources**: [gateway/src/utils.ts:33-44](), [gateway/src/gateway.ts:41](), [gateway/src/gateway.ts:56](), [gateway/src/gateway.ts:234-252]()

---

