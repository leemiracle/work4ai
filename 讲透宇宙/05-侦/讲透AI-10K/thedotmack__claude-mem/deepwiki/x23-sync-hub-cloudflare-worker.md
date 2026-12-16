<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Sync Hub Cloudflare Worker · fetched 2026-11-19 -->

# Sync Hub Cloudflare Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plans/2026-07-17-phase5-two-lane-sync.md](plans/2026-07-17-phase5-two-lane-sync.md)
- [scripts/sync-kill-switch-e2e.ts](scripts/sync-kill-switch-e2e.ts)
- [scripts/sync-matrix-e2e.ts](scripts/sync-matrix-e2e.ts)
- [workers/sync-hub/.dev.vars.example](workers/sync-hub/.dev.vars.example)
- [workers/sync-hub/DEPLOY.md](workers/sync-hub/DEPLOY.md)
- [workers/sync-hub/canary/canary.ts](workers/sync-hub/canary/canary.ts)
- [workers/sync-hub/src/index.ts](workers/sync-hub/src/index.ts)
- [workers/sync-hub/src/kill-switch.ts](workers/sync-hub/src/kill-switch.ts)
- [workers/sync-hub/src/secrets.d.ts](workers/sync-hub/src/secrets.d.ts)
- [workers/sync-hub/src/watchdog.ts](workers/sync-hub/src/watchdog.ts)
- [workers/sync-hub/test/auth.test.ts](workers/sync-hub/test/auth.test.ts)
- [workers/sync-hub/test/kill-switch.test.ts](workers/sync-hub/test/kill-switch.test.ts)
- [workers/sync-hub/test/sync-hub.test.ts](workers/sync-hub/test/sync-hub.test.ts)
- [workers/sync-hub/test/watchdog.test.ts](workers/sync-hub/test/watchdog.test.ts)
- [workers/sync-hub/vitest.config.ts](workers/sync-hub/vitest.config.ts)
- [workers/sync-hub/worker-configuration.d.ts](workers/sync-hub/worker-configuration.d.ts)
- [workers/sync-hub/wrangler.jsonc](workers/sync-hub/wrangler.jsonc)

</details>



The Sync Hub Cloudflare Worker (`workers/sync-hub/`) serves as the stateless HTTP edge for the per-user SyncHub Durable Object. Its primary purpose is to handle authentication, route requests to the correct Durable Object instance, and manage critical system-wide features like the kill-switch and watchdog. This worker is a key component of the two-lane synchronization plan, ensuring reliable and cost-effective data synchronization for `claude-mem` users.

Sources:
- [workers/sync-hub/src/index.ts:1-32]()
- [workers/sync-hub/wrangler.jsonc:1-7]()

## Architecture Overview

The Sync Hub architecture consists of a stateless Cloudflare Worker acting as a front-end, which then dispatches requests to a per-user Cloudflare Durable Object (DO) named `SyncHub`. The front-end worker handles initial request processing, authentication, and routing, while the `SyncHub` Durable Object manages the actual per-user ordered operation log using SQLite storage.

```mermaid
graph TD
    A[Client] -->|HTTP Request| B(Sync Hub Front Worker)
    B -->|Auth Check (KV Cache)| C{AUTH_CACHE KV Namespace}
    B -->|Route to DO| D[SyncHub Durable Object (per-user)]
    D -->|SQLite Storage| E[Cloudflare D1 / SQLite]
    B -->|Scheduled Events| F(Watchdog Cron)
    B -->|Scheduled Events| G(Control Plane Probe Cron)
    F -->|GraphQL Analytics API| H[Cloudflare Analytics]
    F -->|Discord Webhook| I[Discord Alerts]
    D -->|Internal Projector API| J[Pro Projection Endpoint]

    subgraph "Cloudflare Environment"
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end
```
Diagram: Sync Hub High-Level Architecture
Sources:
- [workers/sync-hub/src/index.ts:1-32]()
- [workers/sync-hub/wrangler.jsonc:1-7]()
- [workers/sync-hub/src/watchdog.ts:1-53]()
- [workers/sync-hub/src/control-plane-probe.ts]() (not shown in full, but referenced in `index.ts`)

## Routing and Durable Object Interaction

The front-end worker is responsible for routing incoming requests to the appropriate `SyncHub` Durable Object instance. Each user's data is managed by a dedicated `SyncHub` DO, identified by the user's ID.

The routing mechanism involves:
1.  **Extracting User ID**: The `X-User-Id` header is used to identify the target user.
2.  **Obtaining Durable Object Stub**: The worker uses `env.SYNC_HUB.getByName(userId)` to obtain a stub for the user's `SyncHub` Durable Object.
3.  **RPC Calls**: For most operations (pushing ops, getting changes, status), the worker makes RPC calls to methods on the DO stub.
4.  **WebSocket Upgrade**: For WebSocket connections, the request is directly forwarded to the DO's `fetch()` method via `stub.fetch(request)`.

The `SyncHub` Durable Object is exported from the worker's entrypoint, making it discoverable by Cloudflare's runtime.

Sources:
- [workers/sync-hub/src/index.ts:13-15]()
- [workers/sync-hub/src/index.ts:54]()
- [workers/sync-hub/test/sync-hub.test.ts:43-45]()

## Authentication and Token Verification

Authentication is a critical responsibility of the stateless front-end worker. It ensures that only legitimate and authorized requests reach the Durable Objects.

The authentication process involves:
1.  **Header Parsing**: The worker parses `Authorization: Bearer`, `X-User-Id`, and `X-Device-Id` headers from incoming requests [workers/sync-hub/src/index.ts:7-8]().
2.  **Token Verification**: The bearer token is verified against an external `TOKEN_VERIFY_URL` (e.g., `https://cmem.ai/api/pro/sync/verify`) [workers/sync-hub/src/index.ts:11-12](). This verification happens *before* any interaction with the Durable Object.
3.  **Caching**: Positive verification verdicts are cached in a Workers KV namespace (`AUTH_CACHE`) with a short TTL (60 seconds) [workers/sync-hub/src/index.ts:12](), [workers/sync-hub/src/index.ts:56-59](). This reduces the load on the external verification service.
4.  **Cache Key Generation**: A SHA-256 hash of the `(userId, token)` pair is used as the cache key to prevent raw tokens from appearing in KV keys [workers/sync-hub/src/index.ts:147-155]().
5.  **Canonical User ID Extraction**: The verification response (2xx) must contain the canonical user ID as `{userId}` or `{user_id}` [workers/sync-hub/src/index.ts:158-168]().

```mermaid
graph TD
    A[Client Request] --> B{Extract Headers: Authorization, X-User-Id, X-Device-Id}
    B --> C{Generate Cache Key: SHA256(userId, token)}
    C --> D{Check AUTH_CACHE KV for Verdict}
    D -- "Cache Hit (valid)" --> E[Auth OK: userId, deviceId]
    D -- "Cache Miss" --> F{Fetch TOKEN_VERIFY_URL}
    F -- "2xx Response" --> G{Extract Canonical userId}
    G -- "Valid userId" --> H{Cache Verdict in AUTH_CACHE}
    H --> E
    G -- "Invalid/Missing userId" --> I[Auth Fail: 401/403 Response]
    F -- "Non-2xx Response" --> I
    E --> J[Route to SyncHub DO]
    I --> K[Return Error Response]
```
Diagram: Authentication Flow
Sources:
- [workers/sync-hub/src/index.ts:7-12]()
- [workers/sync-hub/src/index.ts:147-168]()
- [workers/sync-hub/src/index.ts:131-144]()
- [workers/sync-hub/wrangler.jsonc:51-53]()

## Watchdog

The watchdog is an hourly cost/behavior monitor for the `SyncHub` Durable Object namespace [workers/sync-hub/src/watchdog.ts:1-3](). It runs as a scheduled event in the stateless front worker, not within the Durable Object itself, to avoid outbound I/O from the DO [workers/sync-hub/src/watchdog.ts:4-6]().

**Functionality**:
*   **Metrics Collection**: Queries the Cloudflare GraphQL Analytics API for the last hour of DO metrics (requests, errors, duration, rows read/written) [workers/sync-hub/src/watchdog.ts:7-9]().
*   **Threshold Comparison**: Compares collected metrics against predefined alert and kill thresholds [workers/sync-hub/src/watchdog.ts:9-10](). These thresholds are configurable via environment variables in `wrangler.jsonc` [workers/sync-hub/src/watchdog.ts:60-64]().
    *   `WATCHDOG_REQUESTS_ALERT`, `WATCHDOG_REQUESTS_KILL`
    *   `WATCHDOG_DURATION_ALERT_GBS`, `WATCHDOG_DURATION_KILL_GBS`
    *   `WATCHDOG_ROWS_WRITTEN_ALERT`, `WATCHDOG_ROWS_WRITTEN_KILL`
    *   `WATCHDOG_ROWS_READ_ALERT`, `WATCHDOG_ROWS_READ_KILL`
*   **Escalation Ladder**:
    1.  **Healthy**: Logs status.
    2.  **Alert Threshold Breach**: Sends a Discord alert via webhook (`DISCORD_WEBHOOK_URL`) [workers/sync-hub/src/watchdog.ts:14-16]().
    3.  **Kill Threshold Breach (Duration, Rows Written/Read)**: Automatically trips the kill switch (see next section) and then sends a Discord alert [workers/sync-hub/src/watchdog.ts:17-21]().
    4.  **Kill Threshold Breach (Requests)**: Sends a severe Discord alert but *does not* auto-trip the kill switch, as poll mode doesn't reduce HTTP request volume [workers/sync-hub/src/watchdog.ts:22-25]().
*   **Failure Contract**: Designed to never false-alert or crash the worker. Missing configuration leads to logged skips, and GraphQL errors result in logged `query_failed` without alerts or kill switch trips [workers/sync-hub/src/watchdog.ts:47-53]().

The watchdog is triggered by a cron job defined in `wrangler.jsonc` (`7 * * * *`) [workers/sync-hub/wrangler.jsonc:37-41]().

Sources:
- [workers/sync-hub/src/watchdog.ts:1-53]()
- [workers/sync-hub/wrangler.jsonc:37-41]()
- [workers/sync-hub/wrangler.jsonc:74-91]()
- [workers/sync-hub/src/secrets.d.ts:18-27]()

## Kill Switch

The kill switch is a structural cost guardrail designed to degrade sync latency to a poll-based mode rather than stopping functionality entirely [workers/sync-hub/src/kill-switch.ts:1-12](). It is managed by a single KV flag in the `AUTH_CACHE` namespace under the key `control:kill-switch` [workers/sync-hub/src/kill-switch.ts:41]().

**Behavior when Tripped**:
*   **WebSocket Refusal**: The front worker refuses WebSocket upgrades with a 503 status and a JSON body indicating `mode: "poll"` [workers/sync-hub/src/kill-switch.ts:4-5](), [workers/sync-hub/test/kill-switch.test.ts:124-134]().
*   **HTTP Header**: All HTTP sync responses are stamped with `X-Sync-Mode: poll` [workers/sync-hub/src/kill-switch.ts:5-6](), [workers/sync-hub/test/kill-switch.test.ts:69]().
*   **Projection Drain Skip**: The push-path projection drain (which keeps per-user SQLite DOs awake) is skipped [workers/sync-hub/src/kill-switch.ts:6-8](), [workers/sync-hub/test/kill-switch.test.ts:71-72](). Clients fall back to a poll-based mechanism.
*   **Correctness over Latency**: The product remains functional in poll mode, degrading latency but never correctness [workers/sync-hub/src/kill-switch.ts:8-10]().

**Implementation Details**:
*   **Storage**: Reuses the `AUTH_CACHE` KV namespace with a distinct `control:` key prefix. This ensures the switch is available in all environments without extra provisioning [workers/sync-hub/src/kill-switch.ts:14-24]().
*   **Read Caching**: A per-isolate cache (`cache`) is used to store the kill switch state for a configurable duration (`KILL_SWITCH_CACHE_MS`, default 30 seconds) [workers/sync-hub/src/kill-switch.ts:26-33](), [workers/sync-hub/src/kill-switch.ts:60-61](). This reduces KV read volume.
*   **Fail-Open**: A KV read error is treated as "not tripped" to prevent a KV outage from taking down the sync speed layer [workers/sync-hub/src/kill-switch.ts:35-38](), [workers/sync-hub/src/kill-switch.ts:91-96]().
*   **Tripping the Switch**: The `tripKillSwitch` function writes a JSON string with a timestamp and reason to the `KILL_SWITCH_KEY` [workers/sync-hub/src/kill-switch.ts:109-118](). It has no TTL, meaning it stays tripped until manually cleared [workers/sync-hub/src/kill-switch.ts:105-106]().

Sources:
- [workers/sync-hub/src/kill-switch.ts:1-38]()
- [workers/sync-hub/src/kill-switch.ts:41]()
- [workers/sync-hub/src/kill-switch.ts:43-45]()
- [workers/sync-hub/src/kill-switch.ts:60-61]()
- [workers/sync-hub/src/kill-switch.ts:74-101]()
- [workers/sync-hub/src/kill-switch.ts:109-118]()
- [workers/sync-hub/test/kill-switch.test.ts:1-19]()
- [workers/sync-hub/test/kill-switch.test.ts:57-72]()
- [workers/sync-hub/test/kill-switch.test.ts:124-134]()

## Canary

The sync-hub canary (`workers/sync-hub/canary/canary.ts`) is a standalone Bun script, not a Cloudflare Worker, designed to continuously test the sync hub's functionality [workers/sync-hub/canary/canary.ts:1-3](). It simulates a synthetic user with two fake device identities, performing trickle writes and asserting convergence.

**Purpose**:
*   **Workload Validation**: Ensures the `SyncHub` Durable Object experiences a known, constant workload, which is crucial for the watchdog's hibernation-defeat detector [workers/sync-hub/canary/canary.ts:8-10]().
*   **Regression Testing**: Exercises the HTTP lanes to catch regressions in the hub's behavior [workers/sync-hub/canary/canary.ts:11-12]().
*   **Kill-Switch Observability**: The canary's output includes the `X-Sync-Mode` header, allowing it to double as a probe for the kill switch's state [workers/sync-hub/canary/canary.ts:41-43]().

**Modes of Operation**:
*   **Default**: A trickle loop where one tiny operation is written per cycle, alternating origin devices, and convergence is asserted [workers/sync-hub/canary/canary.ts:19-21]().
*   **`--flood`**: Deliberately generates noisy requests to push the hub's hourly request count over watchdog thresholds, used for end-to-end alert-chain rehearsal [workers/sync-hub/canary/canary.ts:22-28]().

The canary interacts with the public HTTP API only and imports nothing from the hub or the client plugin, allowing it to run on any machine with Bun [workers/sync-hub/canary/canary.ts:46-47]().

Sources:
- [workers/sync-hub/canary/canary.ts:1-47]()

## Deployment

Deployment of the Sync Hub involves several prerequisites and steps, as detailed in `DEPLOY.md`.

**Key Deployment Aspects**:
*   **KV Namespace (`AUTH_CACHE`)**: Creation of the `AUTH_CACHE` KV namespace, which serves both for token verification verdicts and the kill-switch flag [workers/sync-hub/DEPLOY.md:18-36]().
*   **Token Verification (`TOKEN_VERIFY_URL`)**: The `TOKEN_VERIFY_URL` (e.g., `https://cmem.ai/api/pro/sync/verify`) must be deployed and canaried *before* SyncHub activation. It must return the canonical user ID on 2xx responses [workers/sync-hub/DEPLOY.md:38-53]().
*   **Canonical Projection and Repair**: The Pro `POST /api/internal/sync/project` route must be deployed, secured with `CMEM_INTERNAL_PROJECTOR_SECRET`. This endpoint handles the projection of canonical operations [workers/sync-hub/DEPLOY.md:59-68]().
*   **Device Admission Ceiling**: The Durable Object enforces a limit of 64 distinct device IDs per user. Attempts to register a 65th device will result in a `409 {"error":"device_limit_exceeded"}` error [workers/sync-hub/DEPLOY.md:119-130]().
*   **Local E2E Testing**: The `npm run e2e:sync-matrix` command provides a local Miniflare E2E test environment for the worker and Durable Object [workers/sync-hub/DEPLOY.md:132-149]().

The `wrangler.jsonc` configuration defines the worker's name (`sync-hub`), main entrypoint (`src/index.ts`), compatibility date, Durable Object bindings, KV namespace bindings, and scheduled cron triggers for the watchdog and control-plane probe [workers/sync-hub/wrangler.jsonc:8-49](). It also specifies environment variables for various configurations, including the `TOKEN_VERIFY_URL`, `AUTH_CACHE_TTL_SECONDS`, `INTERNAL_PROJECTOR_URL`, and watchdog thresholds [workers/sync-hub/wrangler.jsonc:51-91]().

Sources:
- [workers/sync-hub/DEPLOY.md:1-149]()
- [workers/sync-hub/wrangler.jsonc:8-91]()
- [workers/sync-hub/src/secrets.d.ts:1-27]()

```mermaid
graph TD
    A[Deploy Pro TOKEN_VERIFY_URL] --> B[Deploy Pro INTERNAL_PROJECTOR_URL]
    B --> C[Create AUTH_CACHE KV Namespace]
    C --> D[Configure wrangler.jsonc]
    D --> E[Set CMEM_INTERNAL_PROJECTOR_SECRET]
    D --> F[Set ANALYTICS_API_TOKEN (for Watchdog)]
    D --> G[Set DISCORD_WEBHOOK_URL (for Watchdog)]
    D --> H[Deploy Sync Hub Worker]
    H --> I[Monitor Canary]
    H --> J[Monitor Watchdog Alerts]
```
Diagram: Sync Hub Deployment Flow
Sources:
- [workers/sync-hub/DEPLOY.md:16-118]()
- [workers/sync-hub/wrangler.jsonc:26-91]()
- [workers/sync-hub/src/secrets.d.ts:11-27]()

---

