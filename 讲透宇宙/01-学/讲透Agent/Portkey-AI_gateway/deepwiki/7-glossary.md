<!-- source: DeepWiki mcp.deepwiki.com · repo Portkey-AI/gateway · page 7 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.cn.md](.github/CONTRIBUTING.cn.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/README.cn.md](.github/README.cn.md)
- [.github/README.jp.md](.github/README.jp.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [README.md](README.md)
- [docs/images/cookbook-header.png](docs/images/cookbook-header.png)
- [docs/images/cookbooks/101-configs-1.png](docs/images/cookbooks/101-configs-1.png)
- [docs/images/cookbooks/101-configs-2.png](docs/images/cookbooks/101-configs-2.png)
- [eslint.config.js](eslint.config.js)
- [src/globals.ts](src/globals.ts)
- [src/handlers/handlerUtils.ts](src/handlers/handlerUtils.ts)
- [src/handlers/proxyHandler.ts](src/handlers/proxyHandler.ts)
- [src/handlers/responseHandlers.ts](src/handlers/responseHandlers.ts)
- [src/handlers/retryHandler.ts](src/handlers/retryHandler.ts)
- [src/handlers/streamHandler.ts](src/handlers/streamHandler.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/iointelligence/api.ts](src/providers/iointelligence/api.ts)
- [src/providers/iointelligence/index.ts](src/providers/iointelligence/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/providers/open-ai-base/constants.ts](src/providers/open-ai-base/constants.ts)
- [src/providers/open-ai-base/createModelResponse.ts](src/providers/open-ai-base/createModelResponse.ts)
- [src/providers/open-ai-base/helpers.ts](src/providers/open-ai-base/helpers.ts)
- [src/providers/open-ai-base/index.ts](src/providers/open-ai-base/index.ts)
- [src/types/inputList.ts](src/types/inputList.ts)
- [src/types/modelResponses.ts](src/types/modelResponses.ts)
- [src/types/requestBody.ts](src/types/requestBody.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the Portkey AI Gateway. It serves as a reference for engineers to understand how high-level AI concepts map to specific code entities.

## Core Concepts

### Provider
A "Provider" refers to an upstream LLM service (e.g., OpenAI, Anthropic, Bedrock). In the codebase, each provider is implemented as a module containing its API configuration and transformation logic.
*   **Implementation**: Defined in `src/providers/` and registered in the central registry [src/providers/index.ts:78-151]().
*   **Constants**: Internal identifiers for providers are stored as string constants [src/globals.ts:43-115]().

### Config (Gateway Config)
The JSON object that defines routing strategies, retries, caching, and guardrails for a request. It can be passed via the `x-portkey-config` header.
*   **Structure**: Defined by the `Config` interface [src/types/requestBody.ts:233-241]().
*   **Validation**: Validated against `configSchema` using Zod to ensure proper strategy modes and provider details [src/middlewares/requestValidator/schema/config.ts:12-191]().

### Strategy
A logic layer that determines how to select or traverse `Targets` within a Config.
*   **Modes**: `loadbalance`, `fallback`, `single`, and `conditional` [src/types/requestBody.ts:22-27]().
*   **Logic**: Implemented primarily in `tryTargetsRecursively` [src/handlers/handlerUtils.ts:35-43]().

### Target
A specific upstream destination defined within a Config. A target includes the provider name, API keys, and optional parameter overrides.
*   **Structure**: Defined by the `Targets` interface [src/types/requestBody.ts:186-225]().

---

## Technical Terms & Components

### ProviderConfig
An interface used to map OpenAI-compatible request parameters to provider-specific parameters.
*   **Location**: `src/providers/types.ts`.
*   **Usage**: Each provider defines a `ProviderConfig` object that specifies how to transform fields like `model`, `messages`, and `max_tokens`. For example, `OpenAICreateModelResponseConfig` handles the OpenAI Responses API [src/providers/open-ai-base/createModelResponse.ts:40-157]().

### RequestContext
A class that encapsulates all data related to an incoming request, including headers, method, endpoint, and the transformed body.
*   **Usage**: Used across handlers to maintain state during the request lifecycle [src/handlers/handlerUtils.ts:38]().

### Hook (Guardrail / Plugin)
A piece of logic that intercepts the request (pre-request) or the response (post-response). 
*   **Types**: `beforeRequestHooks` and `afterRequestHooks` [src/types/requestBody.ts:132-133]().
*   **Span**: `HookSpan` tracks the lifecycle and results of hooks for a single request [src/handlers/handlerUtils.ts:26]().

### Custom Host
A parameter that allows routing requests to a custom endpoint instead of the default provider URL. It is subject to SSRF validation.
*   **Validation**: Checked via `isValidCustomHost` to block internal IPs and metadata endpoints [src/middlewares/requestValidator/index.ts:149-162]().

---

## Data Flow: Request Transformation

The following diagram illustrates how a request moves through the system from the Hono router to the final provider-specific payload.

**Request Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User sends OpenAI-compatible JSON"]
    end

    subgraph "Code Entity Space"
        Hono["Hono Route (e.g. /v1/chat/completions)"]
        PH["proxyHandler (src/handlers/proxyHandler.ts)"]
        TTR["tryTargetsRecursively (src/handlers/handlerUtils.ts)"]
        RC["RequestContext (src/handlers/handlerUtils.ts)"]
        CR["constructRequest (src/handlers/handlerUtils.ts)"]
        CRB["constructRequestBody (src/handlers/handlerUtils.ts)"]
        Fetch["fetch() to Upstream"]

        UserRequest --> Hono
        Hono --> PH
        PH --> TTR
        TTR --> RC
        RC --> CR
        CR --> CRB
        CRB --> Fetch
    end
```
**Sources**: [src/handlers/proxyHandler.ts:26-45](), [src/handlers/handlerUtils.ts:169-193](), [src/handlers/handlerUtils.ts:41-76]()

---

## Data Flow: Strategy Execution

This diagram maps the routing strategies (Fallback/Load Balance) to the selection logic implemented in the gateway.

**Target Resolution Logic**
```mermaid
graph TD
    subgraph "Strategy Logic"
        Start["Incoming Config"]
        ModeCheck{"Strategy Mode?"}
        
        ModeCheck -- "loadbalance" --> WeightSelect["selectProviderByWeight()"]
        ModeCheck -- "fallback" --> TryFirst["Try Target Index 0"]
        
        subgraph "Execution Entity"
            TTR["tryTargetsRecursively"]
            RetryH["retryRequest() (src/handlers/retryHandler.ts)"]
            RH["responseHandler (src/handlers/responseHandlers.ts)"]
        end

        WeightSelect --> TTR
        TryFirst --> TTR
        TTR --> RH
        RH --> ResponseCheck{"Status Code?"}
        ResponseCheck -- "429/5xx" --> RetryH
        RetryH -- "Retry Exhausted" --> NextTarget["Move to Next Target"]
        NextTarget --> TTR
    end
```
**Sources**: [src/handlers/handlerUtils.ts:204-219](), [src/handlers/retryHandler.ts:65-78](), [src/globals.ts:38](), [src/handlers/responseHandlers.ts:38-55]()

---

## Key Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Used for streaming LLM responses via `text/event-stream` [src/globals.ts:197](). |
| **SSRF** | Server-Side Request Forgery | Protection applied to `custom_host` to block restricted IPs like `169.254.169.254` [src/middlewares/requestValidator/index.ts:31](). |
| **SigV4** | Signature Version 4 | AWS authentication method used for Bedrock and SageMaker requests. |
| **MIME** | Multipurpose Internet Mail Extensions | Used to map file extensions (e.g., `.mp4`, `.pdf`) to content types [src/globals.ts:213-231](). |

---

## Implementation Details: Stream Handling

The gateway supports multiple streaming modes, including standard SSE and AWS binary framing.

*   **readUInt32BE**: Utility to read big-endian integers from binary buffers, essential for parsing AWS Bedrock stream headers [src/handlers/streamHandler.ts:19-27]().
*   **getPayloadFromAWSChunk**: Extracts and decodes the JSON payload from a raw AWS binary chunk [src/handlers/streamHandler.ts:38-52]().
*   **readStream**: An async generator that handles standard text streams, splitting by patterns (like `\n\n`) and applying transformation functions [src/handlers/streamHandler.ts:139-209]().
*   **responseHandler**: A multiplexer that determines if a response should be handled as a stream, audio, image, or plain JSON [src/handlers/responseHandlers.ts:38-182]().
*   **OpenAIModelResponseJSONToStreamGenerator**: Specifically handles the conversion of OpenAI Response objects into a stream of events like `response.created` and `response.output_item.added` [src/providers/open-ai-base/createModelResponse.ts:159-245]().

**Sources**: [src/handlers/streamHandler.ts:19-209](), [src/handlers/responseHandlers.ts:38-182](), [src/globals.ts:194-205](), [src/providers/open-ai-base/createModelResponse.ts:159-245]()