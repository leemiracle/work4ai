<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · extra page Provider Adapters & Queue Rotation · fetched 2026-12-01 -->

# Provider Adapters & Queue Rotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/2026-10-27-channel-queue-rotation.md](docs/plans/2026-10-27-channel-queue-rotation.md)
- [scripts/channel-queue-policy-test.mjs](scripts/channel-queue-policy-test.mjs)
- [scripts/channel-queue-rotation-test.mjs](scripts/channel-queue-rotation-test.mjs)
- [vendor/channel-pack/src/channel-fetch.ts](vendor/channel-pack/src/channel-fetch.ts)
- [vendor/channel-pack/src/cline-adapter.ts](vendor/channel-pack/src/cline-adapter.ts)
- [vendor/channel-pack/src/gemini-adapter.ts](vendor/channel-pack/src/gemini-adapter.ts)
- [vendor/channel-pack/src/gemini-auth.ts](vendor/channel-pack/src/gemini-auth.ts)
- [vendor/channel-pack/src/gemini-messages.ts](vendor/channel-pack/src/gemini-messages.ts)
- [vendor/channel-pack/src/lobsterai-adapter.ts](vendor/channel-pack/src/lobsterai-adapter.ts)
- [vendor/channel-pack/src/loomy-adapter.ts](vendor/channel-pack/src/loomy-adapter.ts)
- [vendor/channel-pack/src/minimax-adapter.ts](vendor/channel-pack/src/minimax-adapter.ts)
- [vendor/channel-pack/src/minimax-messages.ts](vendor/channel-pack/src/minimax-messages.ts)
- [vendor/channel-pack/src/model-queue.ts](vendor/channel-pack/src/model-queue.ts)
- [vendor/channel-pack/src/openai-compat.ts](vendor/channel-pack/src/openai-compat.ts)
- [vendor/channel-pack/src/opencode-adapter.ts](vendor/channel-pack/src/opencode-adapter.ts)
- [vendor/channel-pack/src/opencode-auth.ts](vendor/channel-pack/src/opencode-auth.ts)
- [vendor/channel-pack/src/opencode-messages.ts](vendor/channel-pack/src/opencode-messages.ts)
- [vendor/channel-pack/src/opencode-product.ts](vendor/channel-pack/src/opencode-product.ts)
- [vendor/channel-pack/src/opencode-proxy.ts](vendor/channel-pack/src/opencode-proxy.ts)
- [vendor/channel-pack/src/opencode.ts](vendor/channel-pack/src/opencode.ts)
- [vendor/channel-pack/src/queue-rotation.ts](vendor/channel-pack/src/queue-rotation.ts)
- [vendor/channel-pack/src/raccoon-adapter.ts](vendor/channel-pack/src/raccoon-adapter.ts)
- [vendor/channel-pack/src/trae-adapter.ts](vendor/channel-pack/src/trae-adapter.ts)

</details>



## Purpose and Scope

This wiki page covers section 3.4.2 of the `dsh-our-free-model` architecture, detailing the multi-provider adapter layer and request-level queue rotation mechanisms housed within `vendor/channel-pack/`. It documents how request isolation, account switching, model-queue detection (such as Qoder code `10605`), and network proxy management (`channel-fetch.ts`) operate across the suite of integrated provider adapters (including Trae, Cline, Loomy, Raccoon, MiniMax, Gemini, ZCode, LobsterAI, OpenCode, and Qoder).

Sources: `docs/plans/2026-10-27-channel-queue-rotation.md()`, `vendor/channel-pack/src/queue-rotation.ts()`

---

## 1. Request-Level Queue Rotation & Account Pools

The channel-pack runtime isolates each inference invocation using Node.js `AsyncLocalStorage` via `withQueueAccountRotation` [vendor/channel-pack/src/queue-rotation.ts:29-55](). This ensures that dynamic credential overrides, trial exclusion lists, and authentication/credential refresh budgets remain scoped to a single request lifecycle without mutating the shared global account pool state [vendor/channel-pack/src/queue-rotation.ts:49-55]().

### Model Queue Detection and Business Codes

Upstream queues and billing limits are parsed using robust business code checks implemented in `vendor/channel-pack/src/model-queue.ts()`:
- **Queue Business Code (`10605`)**: Signifies that a model instance is temporarily queued. It triggers a `ModelQueuedError` carrying structured queue metadata (`isQueued: true`, `retryAfterMs`) [vendor/channel-pack/src/model-queue.ts:38-51]().
- **Billing Business Code (`110`)**: Signifies daily quota exhaustion (`Billing daily count exceeded`), which immediately short-circuits execution instead of erroneously triggering transport/server retries [vendor/channel-pack/src/model-queue.ts:88-93]().
- **UTC+8 Day Resets**: Day-boundary calculations for Qoder billing limits use fixed UTC+8 offsets to prevent local timezone shifts from causing premature token ledger invalidations [vendor/channel-pack/src/model-queue.ts:108-130]().

### Diagram: Queue Rotation & Account Switching Flow

```mermaid
graph TD
    subgraph "Request Isolation Space"
        Req[("Incoming LLM Request")] --> ALS["AsyncLocalStorage store.js"]
        ALS --> WQAR["withQueueAccountRotation() queue-rotation.ts"]
    end

    subgraph "Execution & Queue Detection"
        WQAR --> CallAdapter["Adapter.stream() / prepareCall()"]
        CallAdapter --> CheckResp["checkQueuedResponse() model-queue.ts"]
        CheckResp -->|Is Queued Code 10605| MQE["Throw ModelQueuedError model-queue.ts"]
        CheckResp -->|Billing Code 110| BLE["Throw Billing Limit Error"]
    end

    subgraph "Account Pool Rotation"
        MQE --> NextAcc["accountPool.getAvailableAccount() / nextAccount()"]
        NextAcc -->|Available Backup Found| RefreshCred["resolveCredential() & refresh()"]
        RefreshCred --> WQAR
        NextAcc -->|No Backup Available| Fail[("Exhausted: Throw QUEUE Error")]
    end
```
Sources: `vendor/channel-pack/src/queue-rotation.ts()`, `vendor/channel-pack/src/model-queue.ts()`, `scripts/channel-queue-rotation-test.mjs()`

---

## 2. Provider Adapter Roster & Protocol Translators

The channel pack vendor layer bridges diverse vendor APIs into the unified `LlmAdapter` contract. 

### Core Adapters Overview

| Provider Identifier | Primary Source Module | Protocol Family / Special Handling |
| :--- | :--- | :--- |
| `qoder` / `qoder-cn` | `vendor/channel-pack/src/qoder-adapter.ts` | OpenAI-compatible wire; encrypted inference; effort ladders; code `10605` queue rotation. |
| `trae` | `vendor/channel-pack/src/trae-adapter.ts` [vendor/channel-pack/src/trae-adapter.ts:1-51]() | ByteDance Trae IDE gateway; string-based reasoning effort configuration (`strongestTraeEffort`). |
| `opencode` | `vendor/channel-pack/src/opencode-adapter.ts` [vendor/channel-pack/src/opencode-adapter.ts:1-48]() | OpenCode Zen gateway; account slots + anonymous slot hybrid mixing; v2 tool shape injection (`read` and `shell`). |
| `minimax` | `vendor/channel-pack/src/minimax-messages.ts` [vendor/channel-pack/src/minimax-messages.ts:1-69]() | Anthropic Messages protocol (`/mavis/api/v1/llm/v1/messages`); `thinking` block translation and adaptive payloads. |
| `gemini` | `vendor/channel-pack/src/gemini-adapter.ts` [vendor/channel-pack/src/gemini-adapter.ts:1-44]() | Google Cloud Code Assist; signature caching (`gemini-sigstore.ts`), endpoint rotation, session overflow bumps. |
| `lobsterai` | `vendor/channel-pack/src/lobsterai-adapter.ts` [vendor/channel-pack/src/lobsterai-adapter.ts:1-50]() | YouDao LobsterAI; reasoning effort mapping (`level` vs `openclawLevel`). |
| `cline`, `loomy`, `raccoon`, `zcode` | Vendored adapter modules | Dedicated channel integrations with credential encryption and token ledger reporting. |

### Diagram: Multi-Adapter Request Dispatch & Protocol Translation

```mermaid
graph TD
    subgraph "Adapter Layer"
        OpeAdp["OpenCodeAdapter opencode-adapter.ts"] --> OpeComp["openai-compat.ts serializeMessages()"]
        TraeAdp["TraeAdapter trae-adapter.ts"] --> TraeWire["trae.ts transformToSOLOBody()"]
        MiniAdp["MiniMaxAdapter minimax-adapter.ts"] --> MiniMsg["minimax-messages.ts buildMinimaxMessagesPayload()"]
        GemAdp["GeminiAdapter gemini-adapter.ts"] --> GemMsg["gemini-messages.ts translateGeminiRequest()"]
    end

    subgraph "Queue & Transport Wrap"
        OpeComp --> QRotation["withQueueAccountRotation() queue-rotation.ts"]
        TraeWire --> QRotation
        MiniMsg --> QRotation
        GemMsg --> QRotation
    end

    subgraph "Network Outlet"
        QRotation --> ChanFetch["createChannelFetch() channel-fetch.ts"]
        ChanFetch --> Upstream[("Upstream AI Endpoint")]
    end
```
Sources: `vendor/channel-pack/src/trae-adapter.ts()`, `vendor/channel-pack/src/opencode-adapter.ts()`, `vendor/channel-pack/src/minimax-messages.ts()`, `vendor/channel-pack/src/gemini-adapter.ts()`, `vendor/channel-pack/src/lobsterai-adapter.ts()`

---

## 3. Channel Fetch, Network Proxies & Error Classification

Network egress for all channel requests is managed by `createChannelFetch` in `vendor/channel-pack/src/channel-fetch.ts()` [vendor/channel-pack/src/channel-fetch.ts:113-160]() to ensure credential leakage prevention and reliable proxy resolution.

### Proxy Resolution Hierarchy

When executing an upstream request, `createChannelFetch` evaluates routing outlets in strict priority order:

| Priority | Outlet Type | Description |
| :---: | :--- | :--- |
| 1 | **Caller-Specified Dispatcher** | Respects explicit `dispatcher` options provided in request init [vendor/channel-pack/src/channel-fetch.ts:126-130](). |
| 2 | **Loopback Bypass** | Localhost and loopback IPs (`127.0.0.1`, `[::1]`) bypass egress proxies directly [vendor/channel-pack/src/channel-fetch.ts:131-133](). |
| 3 | **Plugin Outlet Proxy** | Uses active host outlet subscriptions (e.g. Mihomo / egress proxy) [vendor/channel-pack/src/channel-fetch.ts:134-138](). |
| 4 | **Environment Proxy** | Evaluates `HTTPS_PROXY`, `HTTP_PROXY`, and `ALL_PROXY`, respecting `NO_PROXY` exception patterns [vendor/channel-pack/src/channel-fetch.ts:139-145](). |
| 5 | **Windows Registry Proxy** | On Windows platforms (`win32`), queries `HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings` via `reg.exe` with a 30-second cache TTL [vendor/channel-pack/src/channel-fetch.ts:26-37, 146-155](). |
| 6 | **Direct Connection** | Falls back to direct global `fetch` if no proxy rules match [vendor/channel-pack/src/channel-fetch.ts:156-159](). |

### Network Error Classification

Underlying network exceptions are wrapped into `ChannelNetworkError` instances with standardized DSH retry classification codes (`TRANSPORT` or `TIMEOUT`) to ensure transient network jitter triggers proper backoff attempts [vendor/channel-pack/src/channel-fetch.ts:79-100](). Sensitive authentication tokens, OAuth codes, and proxy passwords are scrubbed from all error messages [vendor/channel-pack/src/channel-fetch.ts:78-79]().

Sources: `vendor/channel-pack/src/channel-fetch.ts()`

---

