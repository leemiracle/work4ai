<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Agent Selection and Fallback · fetched 2026-11-19 -->

# Agent Selection and Fallback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check-spawn-env-discipline.cjs](scripts/check-spawn-env-discipline.cjs)
- [src/services/sync/SyncApply.ts](src/services/sync/SyncApply.ts)
- [src/services/worker/ClaudeProvider.ts](src/services/worker/ClaudeProvider.ts)
- [src/services/worker/GeminiProvider.ts](src/services/worker/GeminiProvider.ts)
- [src/services/worker/OpenAICompatibleProvider.ts](src/services/worker/OpenAICompatibleProvider.ts)
- [src/services/worker/OpenRouterProvider.ts](src/services/worker/OpenRouterProvider.ts)
- [src/services/worker/RateLimitStore.ts](src/services/worker/RateLimitStore.ts)
- [src/services/worker/model-aliases.ts](src/services/worker/model-aliases.ts)
- [tests/gemini_provider.test.ts](tests/gemini_provider.test.ts)
- [tests/worker/claude-provider-assistant-frames.test.ts](tests/worker/claude-provider-assistant-frames.test.ts)
- [tests/worker/model-aliases.test.ts](tests/worker/model-aliases.test.ts)
- [tests/worker/openai-compatible-init-response.test.ts](tests/worker/openai-compatible-init-response.test.ts)
- [tests/worker/openai-compatible-summary-tier.test.ts](tests/worker/openai-compatible-summary-tier.test.ts)
- [tests/worker/rate-limit-store.test.ts](tests/worker/rate-limit-store.test.ts)
- [tests/worker/sync/mutation-sites.test.ts](tests/worker/sync/mutation-sites.test.ts)
- [tests/worker/sync/sync-apply.test.ts](tests/worker/sync/sync-apply.test.ts)

</details>



This page documents the AI agent provider selection logic, error classification workflows, rate limiting controls, and fallback mechanisms implemented in `claude-mem`. It covers `ClaudeProvider`, `GeminiProvider`, `OpenRouterProvider`, and the shared resilience infrastructure (`RateLimitStore`, `ClassifiedProviderError`).

---

## 1. Provider Architecture and Selection Logic

The worker service supports multiple execution providers that process session queues and generate structured observations and summaries. Selection is evaluated dynamically when a generator task is initialized via `SessionRoutes.ensureGeneratorRunning()` `[src/services/worker/http/routes/SessionRoutes.ts:69-74]()`.

The available providers and their underlying runtimes are structured as follows:

| Agent Name | Class | Transport / SDK | Session Identity Pattern |
|---|---|---|---|
| Claude (Default) | `ClaudeProvider` | `@anthropic-ai/claude-agent-sdk` subprocess `[src/services/worker/ClaudeProvider.ts:27-28]()` | Captured from SDK `message.session_id` |
| Gemini | `GeminiProvider` | REST API (`v1beta/models`) `[src/services/worker/GeminiProvider.ts:17-17]()` | Synthetic: `gemini-{contentSessionId}-{timestamp}` |
| OpenRouter | `OpenRouterProvider` | OpenAI-compatible REST API `[src/services/worker/OpenRouterProvider.ts:3-25]()` | Synthetic: `openrouter-{contentSessionId}-{timestamp}` |

### Provider Routing Control Flow

**Figure 1: Provider selection logic across SessionRoutes and provider modules**

```mermaid
flowchart TD
    A["SessionRoutes.ensureGeneratorRunning"] --> B{"isOpenRouterSelected()?"}
    B -- "yes" --> C{"isOpenRouterAvailable()?"}
    C -- "yes" --> D["OpenRouterProvider.startSession"]
    C -- "no" --> E["ClaudeProvider.startSession"]
    B -- "no" --> F{"isGeminiSelected()?"}
    F -- "yes" --> G{"isGeminiAvailable()?"}
    G -- "yes" --> H["GeminiProvider.startSession"]
    G -- "no" --> E
```

Sources: `[src/services/worker/http/routes/SessionRoutes.ts:69-74]`, `[src/services/worker/ClaudeProvider.ts:166-170]`, `[src/services/worker/GeminiProvider.ts:139-147]`, `[src/services/worker/OpenAICompatibleProvider.ts:139-147]`

---

## 2. Error Classification and Recovery

When an agent query fails, the error is passed through provider-specific classification functions (`classifyClaudeError`, `classifyGeminiError`, or `classifyOpenRouterError`) which wrap the underlying exception into a `ClassifiedProviderError` instance `[src/services/worker/ClaudeProvider.ts:64-78]`, `[src/services/worker/GeminiProvider.ts:25-31]`, `[src/services/worker/OpenRouterProvider.ts:73-79]`.

Errors are categorized into specific semantic kinds:
*   `setup_required`: Missing CLI executables (`ENOENT`), outdated binaries, or unconfigured local paths `[src/services/worker/ClaudeProvider.ts:68-78]()`.
*   `auth_invalid`: HTTP 401/403 status codes, invalid or expired API keys, or missing credentials `[src/services/worker/ClaudeProvider.ts:80-90]`, `[src/services/worker/GeminiProvider.ts:56-68]`, `[src/services/worker/OpenRouterProvider.ts:143-148]()`.
*   `rate_limit`: HTTP 429 status codes or provider rate limit signals, carrying optional `retryAfterMs` metadata `[src/services/worker/ClaudeProvider.ts:101-104]`, `[src/services/worker/GeminiProvider.ts:49-54]`, `[src/services/worker/OpenRouterProvider.ts:136-141]()`.
*   `quota_exhausted`: Allowance depletion, insufficient credits, or key limit exceedance markers `[src/services/worker/ClaudeProvider.ts:106-109]`, `[src/services/worker/GeminiProvider.ts:41-47]`, `[src/services/worker/OpenRouterProvider.ts:119-134]()`.
*   `transient`: Server overloads (HTTP 529, `OverloadedError`), upstream gateway errors (HTTP 5xx), or network dropouts `[src/services/worker/ClaudeProvider.ts:92-100]`, `[src/services/worker/GeminiProvider.ts:78-90]`, `[src/services/worker/OpenRouterProvider.ts:157-165]()`.
*   `unrecoverable`: Bad requests (HTTP 400), prompt length overflow, or unsupported parameter injections (such as leaked `CLAUDE_CODE_EFFORT_LEVEL` environments) `[src/services/worker/ClaudeProvider.ts:111-151]`, `[src/services/worker/GeminiProvider.ts:70-76]`, `[src/services/worker/OpenRouterProvider.ts:150-155]()`.

### Error Classification and Handling Flow

**Figure 2: Error classification and response handling pipeline**

```mermaid
flowchart TD
    A["Provider.query()"] --> B{"Exception Thrown?"}
    B -- "yes" --> C{"Provider Type?"}
    C -- "Claude" --> D["classifyClaudeError()"]
    C -- "Gemini" --> E["classifyGeminiError()"]
    C -- "OpenRouter" --> F["classifyOpenRouterError()"]
    D & E & F --> G["ClassifiedProviderError"]
    G --> H{"Error Kind?"}
    H -- "setup_required / auth_invalid / unrecoverable" --> I["Halt Generator / Surface Error"]
    H -- "transient / rate_limit" --> J["Apply Retry / Backoff Strategy"]
    H -- "quota_exhausted" --> K["Trigger Quota Abort / Usage Limit Hit"]
```

Sources: `[src/services/worker/ClaudeProvider.ts:64-155]`, `[src/services/worker/GeminiProvider.ts:25-97]`, `[src/services/worker/OpenRouterProvider.ts:73-165]`, `[src/services/worker/provider-errors.ts:1-10]`

---

## 3. Rate Limiting and Quota-Aware Abort

The `RateLimitStore` singleton tracks live subscription quota states emitted by agent execution streams (such as `SDKRateLimitEvent` messages) `[src/services/worker/RateLimitStore.ts:39-102]()`. 

### Quota Evaluation
*   **Window Buckets:** Tracks usage across rolling windows (`five_hour`, `seven_day`, `seven_day_opus`, `seven_day_sonnet`, and `overage`) `[src/services/worker/RateLimitStore.ts:32-37]()`.
*   **Threshold Enforcement:** `shouldAbortForQuota()` inspects active utilization against window-specific thresholds (e.g., `0.95` for `five_hour`) to abort background observation work before exhausting quotas required for interactive agent tasks `[src/services/worker/RateLimitStore.ts:174-185]()`.
*   **Authentication Exemption:** API key users (`isApiKeyAuth`) are exempt from utilization-based background aborts because they authorize explicit per-call costs, whereas subscription/OAuth users (`cli`) are restricted by quota boundaries `[src/services/worker/RateLimitStore.ts:27-29]()`.

Sources: `[src/services/worker/RateLimitStore.ts:1-185]`, `[tests/worker/rate-limit-store.test.ts:25-192]`

---

## 4. Fallback Mechanisms and Resilience

When agents encounter unrecoverable states or fail to produce valid structures, the system implements specific mitigation paths:

*   **Synthetic ID Re-use:** When in-memory sessions restart, `OpenAICompatibleProvider` and `ClaudeProvider` check persistent SQLite records via `dbManager.getSessionById()` to reuse established `memory_session_id` strings and prevent downstream sync drift `[src/services/worker/OpenAICompatibleProvider.ts:149-165]()`.
*   **Prompt Repair and Requeuing:** If prompt synchronization or memory registration encounters identifier gaps, `SessionStore` methods (`updateMemorySessionId`, `requeuePromptSync`) bump revision numbers and regenerate outbox sync mutations safely `[tests/worker/sync/mutation-sites.test.ts:125-154]()`.
*   **Subprocess Supervision:** `ClaudeProvider` coordinates with `process-registry.ts` to track PIDs, ensuring orphaned agent subprocesses are reaped cleanly upon worker termination or abnormal crash recovery `[src/services/worker/ClaudeProvider.ts:14-18]()`.

Sources: `[src/services/worker/OpenAICompatibleProvider.ts:139-165]`, `[tests/worker/sync/mutation-sites.test.ts:125-154]`, `[src/services/worker/ClaudeProvider.ts:14-18]`

---

