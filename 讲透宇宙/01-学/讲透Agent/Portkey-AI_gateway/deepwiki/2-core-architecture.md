<!-- source: DeepWiki mcp.deepwiki.com · repo Portkey-AI/gateway · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handlers/handlerUtils.ts](src/handlers/handlerUtils.ts)
- [src/handlers/proxyHandler.ts](src/handlers/proxyHandler.ts)
- [src/handlers/responseHandlers.ts](src/handlers/responseHandlers.ts)
- [src/handlers/retryHandler.ts](src/handlers/retryHandler.ts)
- [src/handlers/streamHandler.ts](src/handlers/streamHandler.ts)
- [src/index.ts](src/index.ts)
- [src/providers/bedrock/countTokens.ts](src/providers/bedrock/countTokens.ts)
- [src/providers/openai/api.ts](src/providers/openai/api.ts)
- [src/providers/openai/createSpeech.ts](src/providers/openai/createSpeech.ts)
- [src/providers/openai/index.ts](src/providers/openai/index.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/services/transformToProviderRequest.ts](src/services/transformToProviderRequest.ts)
- [src/types/requestBody.ts](src/types/requestBody.ts)

</details>



The Portkey AI Gateway is built as a high-performance middleware layer between your application and various AI providers. It leverages the [Hono](https://hono.dev/) framework to provide a lightweight, cross-runtime (Node.js, Cloudflare Workers, Bun) execution environment [src/index.ts:46-47]().

## Request Lifecycle Overview

When a request hits the gateway, it passes through a structured pipeline that validates the request, resolves the routing strategy (like fallback or load balancing), transforms the payload for the specific provider, and finally normalizes the response back to an OpenAI-compatible format.

### End-to-End Flow Diagram

The following diagram illustrates how a request moves from the entry point through the core services and handlers.

**Gateway Request Pipeline**
```mermaid
graph TD
    Client["Client Request"] --> Hono["Hono App (src/index.ts)"]
    Hono --> MW_Val["requestValidator (src/middlewares/requestValidator/index.ts)"]
    MW_Val --> MW_Hooks["hooks (src/middlewares/hooks/index.ts)"]
    MW_Hooks --> Handler["Endpoint Handler (e.g., chatCompletionsHandler)"]
    
    subgraph "Target Resolution"
        Handler --> TTR["tryTargetsRecursively (src/handlers/handlerUtils.ts)"]
        TTR --> CR["ConditionalRouter (src/services/conditionalRouter.ts)"]
        CR --> SPW["selectProviderByWeight (src/handlers/handlerUtils.ts)"]
    end

    subgraph "Provider Execution"
        SPW --> PC["ProviderContext (src/handlers/services/providerContext.ts)"]
        PC --> Trans["transformToProviderRequest"]
        Trans --> Fetch["retryRequest (src/handlers/retryHandler.ts)"]
    end

    Fetch --> RespNormal["responseHandler (src/handlers/responseHandlers.ts)"]
    RespNormal --> Client
```
**Sources:** [src/index.ts:15-38](), [src/handlers/handlerUtils.ts:32-39](), [src/handlers/handlerUtils.ts:355-365](), [src/handlers/responseHandlers.ts:38-55]()

---

## 1. Request Routing & Handler Pipeline
The gateway exposes endpoints that mirror the OpenAI API. Requests are first processed by `requestValidator`, which ensures the presence of necessary headers like `x-portkey-api-key`, `x-portkey-provider`, or `x-portkey-config`.

The Hono app routes requests to specific handlers based on the path:
* `/v1/chat/completions` -> `chatCompletionsHandler` [src/index.ts:147-147]()
* `/v1/embeddings` -> `embeddingsHandler` [src/index.ts:159-159]()
* `/v1/audio/speech` -> `createSpeechHandler` [src/index.ts:177-177]()
* `/v1/files` -> `filesHandler` [src/index.ts:196-208]()
* `/v1/responses` -> `modelResponsesHandler` [src/index.ts:37-37](), [src/index.ts:241-241]()
* `*` (Catch-all) -> `proxyHandler` [src/index.ts:245-245]()

For details, see [Request Routing & Handler Pipeline](#2.1).

**Sources:** [src/index.ts:147-245](), [src/handlers/proxyHandler.ts:26-45](), [src/index.ts:196-208](), [src/index.ts:37-37]()

---

## 2. Target Resolution & Routing Strategies
The core of Portkey's intelligence lies in `tryTargetsRecursively` [src/handlers/handlerUtils.ts:5-6](). This function processes the `config` object to determine which provider(s) should receive the request. It supports four primary `StrategyModes`:
1. **Single**: A single provider target [src/types/requestBody.ts:25-25]().
2. **Loadbalance**: Distributes traffic based on `weight` using `selectProviderByWeight` [src/handlers/handlerUtils.ts:204-220]().
3. **Fallback**: Switches to the next provider if the current one fails with specific status codes [src/types/requestBody.ts:24-24]().
4. **Conditional**: Uses the `ConditionalRouter` to pick a target based on request metadata or headers [src/handlers/handlerUtils.ts:27-27]().

For details, see [Target Resolution & Routing Strategies](#2.2).

**Sources:** [src/types/requestBody.ts:22-39](), [src/handlers/handlerUtils.ts:204-220](), [src/handlers/handlerUtils.ts:5-27]()

---

## 3. Request Transformation & Provider Abstraction
Portkey abstracts 45+ providers by mapping a unified request schema to provider-specific formats. This is managed via:
* **`ProviderConfig`**: Defines how individual parameters (like `max_tokens` vs `maxTokens`) are renamed and transformed [src/providers/types.ts:38-41]().
* **`ProviderAPIConfig`**: Generates the correct `baseURL`, headers, and endpoint paths for a specific provider [src/providers/types.ts:47-83]().
* **`Providers` Registry**: A central map of all supported provider configurations (e.g., `OpenAIConfig`) [src/providers/openai/index.ts:50-101]().

**Provider Mapping Logic**
```mermaid
graph LR
    Req["Gateway Request (Unified)"] --> PC["ProviderConfig (src/providers/types.ts)"]
    PC --> Map["ParameterConfig.transform() (src/providers/types.ts)"]
    Map --> Final["Provider-Specific Body"]
    
    subgraph "Code Entities"
        PC_Entity["ProviderConfig (src/providers/types.ts)"]
        API_Entity["ProviderAPIConfig (src/providers/types.ts)"]
        OpenAI_Map["OpenAIAPIConfig (src/providers/openai/api.ts)"]
    end
```
For details, see [Request Transformation & Provider Abstraction](#2.3).

**Sources:** [src/providers/types.ts:38-83](), [src/providers/openai/index.ts:50-101](), [src/providers/openai/api.ts:3-90](), [src/services/transformToProviderRequest.ts:143-162]()

---

## 4. Response Handling & Streaming
The `responseHandler` is responsible for normalizing various provider outputs (JSON, Server-Sent Events, or binary audio/images) back into the Gateway's standard format [src/handlers/responseHandlers.ts:38-55](). 
* **Streaming**: Uses `handleStreamingMode` to process `text/event-stream` and apply `stream-` transforms [src/handlers/responseHandlers.ts:118-129]().
* **AWS Streaming**: Specialized handling for AWS Bedrock binary stream framing via `readAWSStream` [src/handlers/streamHandler.ts:61-137]().
* **Normalization**: Converts provider-specific responses into OpenAI-compatible `ChatCompletionResponse` or `CompletionResponse` objects [src/providers/types.ts:171-260]().

For details, see [Response Handling & Streaming](#2.4).

**Sources:** [src/handlers/responseHandlers.ts:38-182](), [src/handlers/streamHandler.ts:61-209](), [src/providers/types.ts:171-260]()

---

## 5. Reliability: Retry, Fallback & Timeout
The gateway implements a robust reliability layer via `retryRequest` [src/handlers/retryHandler.ts:65-78](). It supports:
* **Exponential Backoff**: Configurable retry attempts via `RetrySettings` [src/types/requestBody.ts:8-15]().
* **Provider Compliance**: Respects `retry-after` and other headers from providers to avoid aggressive rate-limiting [src/handlers/retryHandler.ts:108-126]().
* **Timeouts**: Enforces global and per-request timeouts using `fetchWithTimeout` and `AbortController` [src/handlers/retryHandler.ts:4-15]().
* **Max Retry Limit**: Enforces a global `MAX_RETRY_LIMIT_MS` to prevent infinite loops [src/handlers/retryHandler.ts:84-84]().

For details, see [Retry, Fallback & Timeout Logic](#2.5).

**Sources:** [src/handlers/retryHandler.ts:4-152](), [src/types/requestBody.ts:8-15]()

---

## 6. Caching System
The gateway includes a pluggable caching architecture integrated as Hono middleware. 
* **`memoryCache`**: Intercepts requests before they reach handlers based on the `conf.json` settings [src/index.ts:108-110]().
* **Backends**: Supports multiple backends including Redis connection setup in Node.js [src/index.ts:49-51]().
* **Modes**: Supports `simple` and `semantic` cache modes defined in `CacheSettings` [src/types/requestBody.ts:17-20]().
* **Cache Normalization**: When a cache hit occurs, `responseHandler` can convert cached JSON back into a stream (e.g., `OpenAIChatCompleteJSONToStreamResponseTransform`) if the client requested streaming [src/handlers/responseHandlers.ts:81-97]().

For details, see [Caching System](#2.6).

**Sources:** [src/index.ts:17-110](), [src/types/requestBody.ts:17-20](), [src/handlers/responseHandlers.ts:81-97]()

---

## 7. Realtime & WebSocket Support
For low-latency applications, the gateway provides a `realTimeHandler` that proxies WebSocket connections, specifically for the OpenAI Realtime API [src/index.ts:30-30](). 
* **Node.js Support**: Includes specialized logic for handling WebSocket upgrades in Node.js environments [src/index.ts:65-86]().
* **Handshake**: Manages the initial HTTP-to-WebSocket upgrade and error propagation by checking the `upgrade` header [src/index.ts:75-75]().

For details, see [Realtime & WebSocket Support](#2.7).

**Sources:** [src/index.ts:30-30](), [src/index.ts:65-86]()

---

## 8. OpenAI Responses API Support
The gateway supports the OpenAI Responses API (`/v1/responses`) via the `modelResponsesHandler` [src/index.ts:37-37](). This subsystem handles complex lifecycle events for response objects, including streaming state transitions like `response.created` and `response.output_item.added`.

**Responses API Flow**
```mermaid
graph LR
    Req["POST /v1/responses"] --> MRH["modelResponsesHandler (src/handlers/modelResponsesHandler.ts)"]
    MRH --> TTR["tryTargetsRecursively"]
    TTR --> Trans["OpenAICreateModelResponseTransformer (src/providers/openai/index.ts)"]
    Trans --> Resp["OpenAI-Base Logic"]
```
For details, see [OpenAI Responses API Support](#2.8).

**Sources:** [src/index.ts:37-37](), [src/providers/openai/index.ts:96-99](), [src/handlers/responseHandlers.ts:90-92]()

---

