<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [client/src/i18n/locales/en.json](client/src/i18n/locales/en.json)
- [client/src/i18n/locales/es.json](client/src/i18n/locales/es.json)
- [client/src/i18n/locales/fr.json](client/src/i18n/locales/fr.json)
- [client/src/i18n/locales/it.json](client/src/i18n/locales/it.json)
- [client/src/i18n/locales/pt-BR.json](client/src/i18n/locales/pt-BR.json)
- [client/src/i18n/locales/zh-CN.json](client/src/i18n/locales/zh-CN.json)
- [client/src/i18n/locales/zh-TW.json](client/src/i18n/locales/zh-TW.json)
- [server/src/__tests__/lib/fallback-loop-account-suspended.test.ts](server/src/__tests__/lib/fallback-loop-account-suspended.test.ts)
- [server/src/__tests__/lib/fallback-loop.test.ts](server/src/__tests__/lib/fallback-loop.test.ts)
- [server/src/__tests__/routes/proxy-retry.test.ts](server/src/__tests__/routes/proxy-retry.test.ts)
- [server/src/app.ts](server/src/app.ts)
- [server/src/lib/error-classify.ts](server/src/lib/error-classify.ts)
- [server/src/lib/fallback-loop.ts](server/src/lib/fallback-loop.ts)

</details>





This page provides definitions for the domain-specific terminology, architectural patterns, and abbreviations used throughout the FreeLLMAPI codebase.

## Purpose and Scope

The FreeLLMAPI glossary serves as a technical reference for engineers to understand the mapping between abstract concepts (like "Routing Strategies") and their concrete implementations (like `scoring.ts`). It bridges the gap between the Natural Language Space used in documentation and the Code Entity Space.

---

## Core Domain Terms

### Fallback Chain
The ordered list of models and providers that the system attempts to use for a single request. If the first model fails due to rate limits, auth errors, or timeouts, the system falls back to the next one in the chain.
*   **Implementation:** Resolved by `resolveRoutingChain` which joins fallback configuration and models [server/src/services/router.ts:1-46]().
*   **Logic:** Execution of this chain is handled by `runFallbackLoop`, managing serial retries across providers [server/src/lib/fallback-loop.ts:1-67]().
Sources: [server/src/services/router.ts:1-46](), [server/src/lib/fallback-loop.ts:1-67]()

### Routing Strategy
The logic used to determine the order of the Fallback Chain. Strategies can be static (Manual) or dynamic (Bandit-based).
*   **Manual (Priority):** Uses the exact priority order defined by the user [server/src/services/router.ts:1-46]().
*   **Dynamic (Scoring):** Uses live performance metrics to rank models (`balanced`, `smartest`, `fastest`, `reliable`) [server/src/services/router.ts:18-28]().
*   **Implementation:** Defined via `RoutingStrategy` and `BANDIT_PRESETS` [server/src/services/router.ts:18-28]().
Sources: [server/src/services/router.ts:1-46]()

### Multi-Armed Bandit (MAB)
The mathematical framework used for dynamic routing. The system treats each model as an arm and uses Thompson Sampling to balance exploration and exploitation.
*   **Key Metrics:** Reliability via `reliabilityPosterior`, Speed via `speedScore`, and Intelligence via `intelligenceScore` [server/src/services/router.ts:18-28]().
Sources: [server/src/services/router.ts:18-28]()

### Model Unification (Unify)
A feature that collapses the same logical model served by multiple different providers into a single entry in the UI and a single virtual ID in the API.
*   **Implementation:** Managed by `isUnifyEnabled` and `getModelGroups` [server/src/services/router.ts:34-36]().
*   **Logic:** Resolves request IDs for dispatch via `resolveRequestedIdForDispatch` [server/src/services/router.ts:34-36]().
Sources: [server/src/services/router.ts:34-36]()

### Quirk
A structured, reusable note about a catalog model describing specific behaviors, limitations, or requirements (e.g., single tool call enforcement).
*   **Implementation:** Tracked to handle platform-specific behavior across adapters [server/src/services/router.ts:30-43]().
Sources: [server/src/services/router.ts:30-43]()

### Thought Signature
A provider-specific metadata field required by Google Gemini for multi-turn tool conversations. FreeLLMAPI caches these to allow standard OpenAI-compatible clients to maintain state across turns.
*   **Implementation:** Handled within the Google provider implementation [server/src/lib/error-classify.ts:1-10]().
Sources: [server/src/lib/error-classify.ts:1-10]()

---

## Code Entity Mapping

The following diagram illustrates the flow of a request through the system's primary entities, mapping natural language subsystems to code entities.

**Request Lifecycle Diagram**
```mermaid
graph TD
    ClientRequest["Client Request"] -->|"POST /v1/chat/completions"| proxyRouter["proxyRouter [server/src/routes/proxy.ts:40-40]"]
    proxyRouter -->|"1. Resolve Chain"| routeRequest["routeRequest [server/src/services/router.ts:1-46]"]
    routeRequest -->|"Fetch Scores"| scoring["scoring [server/src/services/scoring.ts:1-30]"]
    routeRequest -->|"Check Limits"| ratelimit["ratelimit [server/src/services/ratelimit.ts:1-17]"]
    proxyRouter -->|"2. Execute Loop"| fallbackLoop["runFallbackLoop [server/src/lib/fallback-loop.ts:1-67]"]
    fallbackLoop -->|"Try Provider"| baseProvider["BaseProvider [server/src/providers/base.ts:1-10]"]
```
Sources: [server/src/routes/proxy.ts:40-40](), [server/src/services/router.ts:1-46](), [server/src/lib/fallback-loop.ts:1-67]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **RPM / RPD** | Requests Per Minute / Day | Hard constraints on the number of calls allowed to a provider key. | [server/src/services/router.ts:1-46]() |
| **TPM / TPD** | Tokens Per Minute / Day | Constraints on the volume of data processed by a provider key. | [server/src/services/router.ts:1-46]() |
| **TTFT** | Time To First Token | A latency metric used to calculate the speed score in routing. | [server/src/services/router.ts:18-28]() |
| **SSE** | Server-Sent Events | The protocol used for streaming LLM responses. | [server/src/lib/fallback-loop.ts:1-67]() |
| **GCM** | Galois/Counter Mode | The AES-256 mode used for encrypting API keys at rest. | [README.md:1-101]() |
| **WAL** | Write-Ahead Logging | SQLite journal mode used for better concurrency. | [.env.example:1-130]() |
Sources: [server/src/services/router.ts:18-46](), [README.md:1-101](), [.env.example:1-130]()

---

## System Components

### Rate Limit Ledger
A sliding-window tracker that persists usage data to SQLite to ensure limits are respected across restarts.
*   **Implementation:** `canMakeRequest`, `canUseTokens`, and `isOnCooldown` [server/src/services/router.ts:6-17]().
Sources: [server/src/services/router.ts:6-17]()

### Context Handoff
A mechanism to maintain conversation quality when a fallback occurs mid-session by injecting a summary or system message.
*   **Implementation:** Managed via session headers and routing state logic [server/src/services/router.ts:35-39]().
Sources: [server/src/services/router.ts:35-39]()

### The "Auto" Model
A virtual model ID (`auto`) that instructs the server to ignore the client's requested model and use the internal routing engine instead.
*   **Implementation:** Resolved via `resolveRequestedIdForDispatch` [server/src/services/router.ts:34-36]().
Sources: [server/src/services/router.ts:34-36]()

### Guardrails
Multipliers applied to a model's score based on available quota headroom and recent failure penalties.
*   **Implementation:** `headroomFactor` and `rateLimitFactor` [server/src/services/router.ts:22-23]().
Sources: [server/src/services/router.ts:22-23]()

### Unified API Key
A single, server-generated key used by clients to authenticate with the FreeLLMAPI proxy, which then maps to various underlying provider keys.
*   **Implementation:** Handled via custom endpoint and key resolution services [server/src/services/router.ts:37-42]().
Sources: [server/src/services/router.ts:37-42]()

### Lease
A mechanism to track in-flight requests that have not yet succeeded or failed, closing check-then-act race conditions during parallel routing.
*   **Implementation:** `acquireLease` and `releaseLease` [server/src/services/router.ts:13-14]().
Sources: [server/src/services/router.ts:13-14]()

---

## Database Entity Mapping

The following diagram maps high-level system concepts to specific SQLite tables and columns.

**Data Entity Space Diagram**
```mermaid
erDiagram
    fallback_config ||--|| models : "references"
    models ||--o| api_keys : "references"
    models ||--o| model_weight_overrides : "references"
    
    fallback_config {
        int model_db_id PK
        int priority
        int enabled
    }
    
    models {
        int id PK
        string platform
        string model_id
        int intelligence_rank
        int supports_vision
        int key_id FK
    }
    
    api_keys {
        int id PK
        string platform
        string encrypted_key
        string iv
        string auth_tag
        string status
        string model_scope_json
        string proxy_encrypted
        string proxy_iv
        string proxy_auth_tag
    }
    
    settings {
        string key PK
        string value
    }
```
Sources: [server/src/services/router.ts:131-156]()