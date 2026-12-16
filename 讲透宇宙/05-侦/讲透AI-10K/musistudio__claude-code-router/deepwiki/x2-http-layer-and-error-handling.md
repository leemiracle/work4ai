<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · extra page HTTP Layer and Error Handling · fetched 2026-11-19 -->

# HTTP Layer and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/benchmark/request-body-routing.bench.mjs](packages/core/benchmark/request-body-routing.bench.mjs)
- [packages/core/src/gateway/features/cursor-compat.ts](packages/core/src/gateway/features/cursor-compat.ts)
- [packages/core/src/gateway/http/body.ts](packages/core/src/gateway/http/body.ts)
- [packages/core/src/gateway/http/error-detail.ts](packages/core/src/gateway/http/error-detail.ts)
- [packages/core/src/gateway/http/io.ts](packages/core/src/gateway/http/io.ts)
- [packages/core/src/gateway/limits/window-limiter.ts](packages/core/src/gateway/limits/window-limiter.ts)
- [packages/core/test/unit/gateway/error-detail.test.mjs](packages/core/test/unit/gateway/error-detail.test.mjs)
- [packages/core/test/unit/gateway/http-boundary.test.mjs](packages/core/test/unit/gateway/http-boundary.test.mjs)
- [packages/core/test/unit/gateway/routing-architecture.test.mjs](packages/core/test/unit/gateway/routing-architecture.test.mjs)

</details>



This page covers the core HTTP I/O utilities, request body parsing optimizations, request-handler boundaries, window limiters (rate limiting and token quotas), error-detail formatting, and upstream error surfacing implemented in the Claude Code Router (CCR) core gateway.

---

## 1. Request-Handler Boundaries and HTTP Utilities

The core gateway HTTP layer governs entry boundaries for incoming agent requests, stripping local authentication headers, handling security boundaries, and mapping incoming transport headers to internal context properties.

Client identity is resolved via `inferGatewayClient()`, which inspects explicit request headers (`x-ccr-client`, `x-client-name`), API key configurations, and user-agent strings (`inferClientFromUserAgent()`) to identify agents like Claude Code, Codex, or custom clients [packages/core/src/gateway/http/io.ts:10-60]().

Authentication tokens are extracted across multiple protocol-compatible headers via `readAuthToken()` [packages/core/src/gateway/http/io.ts:63-71](). Remote control operations support secure query-parameter token extraction via `readRemoteControlQueryAuthToken()` restricted exclusively to remote control routing paths [packages/core/src/gateway/http/io.ts:74-80]().

Incoming headers are sanitized via `forwardHeaders()` which consults a deny-list to strip hop-by-hop headers [packages/core/src/gateway/http/io.ts:83-93](). Local gateway auth headers and local observability headers are managed through `stripLocalGatewayAuthHeaders()` and `omitLocalObservabilityHeaders()` [packages/core/src/gateway/http/io.ts:96-109](). Upstream response headers are filtered through `filteredResponseHeaders()` to remove prohibited response controls [packages/core/src/gateway/http/io.ts:123-131]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingAgentRequest"] --> B["ClientIdentityInference"]
        B --> C["TokenExtraction"]
        C --> D["HeaderSanitization"]
    end

    subgraph "CodeEntitySpace"
        E["IncomingMessage"] --> F["inferGatewayClient()"]
        F --> G["readAuthToken()"]
        G --> H["forwardHeaders()"]
        H --> I["filteredResponseHeaders()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    Sources: packages/core/src/gateway/http/io.ts:10-131
```

Sources: `packages/core/src/gateway/http/io.ts`

---

## 2. High-Performance Request Body Parsing and Caching

To prevent redundant JSON serialization overhead during gateway routing and transformation passes, CCR implements an immutable request body parse cache backed by a `WeakMap` in `packages/core/src/gateway/http/body.ts` [packages/core/src/gateway/http/body.ts:7-30]().

- `parseJsonObjectCached(buffer)` parses an immutable request `Buffer` once and caches the resulting JavaScript object against the buffer reference. Subsequent reads return the cached object directly [packages/core/src/gateway/http/body.ts:13-30]().
- `takeJsonObject(buffer)` transfers ownership of the cached object to callers that need to mutate the request payload (such as router rewrites or protocol adapters), invalidating the cache entry so subsequent raw reads remain consistent [packages/core/src/gateway/http/body.ts:36-40]().
- `serializeJsonBody(body)` serializes objects into UTF-8 JSON buffers and pre-seeds the parse cache [packages/core/src/gateway/http/body.ts:60-65]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingRawBuffer"] --> B["ImmutableParseCache"]
        B --> C["MutatingRewritePass"]
        C --> D["SerializedOutputBuffer"]
    end

    subgraph "CodeEntitySpace"
        E["Buffer"] --> F["parseJsonObjectCached()"]
        F --> G["takeJsonObject()"]
        G --> H["serializeJsonBody()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    Sources: packages/core/src/gateway/http/body.ts:7-65
```

Sources: `packages/core/src/gateway/http/body.ts`

---

## 3. Window Limiters and Usage Tracking

The window limiter subsystem (`packages/core/src/gateway/limits/window-limiter.ts`) enforces rate limits, token quotas, and concurrency windows for client API keys [packages/core/src/gateway/limits/window-limiter.ts:1-30]().

- `limitRules()` evaluates request metrics against configured sliding windows, including requests-per-minute (`rpm`), requests-per-hour (`rph`), requests-per-day (`rpd`), tokens-per-minute (`tpm`), image counts (`ipm`), and token quotas (`quota`) [packages/core/src/gateway/limits/window-limiter.ts:13-30]().
- `readWindowCounter()` maintains sliding window execution counts with automatic expired counter pruning (`pruneExpiredCounters`) [packages/core/src/gateway/limits/window-limiter.ts:32-50]() [packages/core/src/gateway/limits/window-limiter.ts:98-104]().
- `estimateLimitUsage()` inspects POST bodies to approximate input character lengths, estimate input token counts (`Math.ceil(inputCharacters / 4)`), resolve output completion tokens, and count image attachments prior to upstream dispatch [packages/core/src/gateway/limits/window-limiter.ts:52-82]().

Sources: `packages/core/src/gateway/limits/window-limiter.ts`

---

## 4. Upstream Error Surfacing and Aggregate-Error Enrichment

When all provider fallback attempts fail, the core gateway responds with an aggregate error (`error.attempts`) detailing per-provider failures [packages/core/src/gateway/http/error-detail.ts:1-18](). Because many coding agents (such as Claude Code) only render `error.message`, specific root causes like `429 Throttling` or `403 Model access denied` would otherwise be swallowed behind generic wrapper messages [packages/core/src/gateway/http/error-detail.ts:4-10]().

- `appendAggregateErrorAttemptSummary(text)` intercepts serialized JSON payloads, parses per-attempt error structures, and appends a compact summary string (capped at `attemptCountLimit = 8` and `attemptMessageLimit = 200` characters per attempt) to `error.message` [packages/core/src/gateway/http/error-detail.ts:20-74]().
- `extractAttemptDetailMessage()` inspects inner attempt details, decoding structured JSON attributes (`code`, `type`, `message`) or parsing SSE error frames (`details.raw`) when upstream providers return streaming errors [packages/core/src/gateway/http/error-detail.ts:122-172]().
- `shouldBufferAggregateErrorBody(responseHeaders)` determines whether an upstream error response is eligible for buffering and enrichment based on content-type and bounded body size (`maxAggregateErrorDetailBodyBytes = 262_144`) [packages/core/src/gateway/http/error-detail.ts:40-41]() [packages/core/src/gateway/http/error-detail.ts:189-196]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AggregateProviderFailure"] --> B["ExtractAttemptDetails"]
        B --> C["FormatAttemptSummary"]
        C --> D["EnrichErrorMessage"]
    end

    subgraph "CodeEntitySpace"
        E["AggregateErrorPayload"] --> F["extractAttemptDetailMessage()"]
        F --> G["formatAttemptSummaries()"]
        G --> H["appendAggregateErrorAttemptSummary()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    Sources: packages/core/src/gateway/http/error-detail.ts:20-172
```

Sources: `packages/core/src/gateway/http/error-detail.ts`

---

## 5. Logging and Diagnostic Formatting

Upstream request failures and underlying networking exceptions are formatted for administrative inspection via `formatUpstreamErrorForLog()` [packages/core/src/gateway/http/io.ts:149-179]().

- `collectErrorChain()` traverses nested error causes up to a maximum depth of 6 while preventing circular references [packages/core/src/gateway/http/io.ts:189-196]().
- Diagnostic attributes such as `code`, `errno`, `syscall`, error phase (`inferUpstreamErrorPhase`), attempt counts, fallback failures, retry delays, and elapsed execution times are extracted and formatted into structured log lines [packages/core/src/gateway/http/io.ts:153-178]().
- Credential values within error messages are redacted via `redactUpstreamCredentialValues()` before being emitted to stdout or log persistence stores [packages/core/src/gateway/http/io.ts:156-157]().

Sources: `packages/core/src/gateway/http/io.ts`

---

