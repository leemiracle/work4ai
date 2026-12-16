<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · extra page Sandbox Proxy, Previews & Hosted Apps · fetched 2026-11-19 -->

# Sandbox Proxy, Previews & Hosted Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-27T220004Z-reconcile-a-sandbox-row-against-its-vm-in-both-directions-an.md](.agents/skills/learnings/entries/2026-09-27T220004Z-reconcile-a-sandbox-row-against-its-vm-in-both-directions-an.md)
- [.agents/skills/learnings/entries/2026-10-02T114524Z-make-the-owner-s-delete-release-every-provider-artifact-its.md](.agents/skills/learnings/entries/2026-10-02T114524Z-make-the-owner-s-delete-release-every-provider-artifact-its.md)
- [.agents/skills/learnings/entries/2026-10-06T154400Z-match-a-proxy-gate-against-the-exact-path-the-upstream-route.md](.agents/skills/learnings/entries/2026-10-06T154400Z-match-a-proxy-gate-against-the-exact-path-the-upstream-route.md)
- [.agents/skills/learnings/entries/2026-11-11T231933Z-a-system-rebuild-picks-its-provider-like-a-new-deploy-never.md](.agents/skills/learnings/entries/2026-11-11T231933Z-a-system-rebuild-picks-its-provider-like-a-new-deploy-never.md)
- [apps/api/src/__tests__/e2e-preview-proxy.test.ts](apps/api/src/__tests__/e2e-preview-proxy.test.ts)
- [apps/api/src/__tests__/e2e-project-maintenance.test.ts](apps/api/src/__tests__/e2e-project-maintenance.test.ts)
- [apps/api/src/__tests__/integration-preview-access.test.ts](apps/api/src/__tests__/integration-preview-access.test.ts)
- [apps/api/src/__tests__/integration-sandbox-ownership.test.ts](apps/api/src/__tests__/integration-sandbox-ownership.test.ts)
- [apps/api/src/__tests__/unit-proxy-abort-completion-suppression.test.ts](apps/api/src/__tests__/unit-proxy-abort-completion-suppression.test.ts)
- [apps/api/src/__tests__/unit-quota-gc-select.test.ts](apps/api/src/__tests__/unit-quota-gc-select.test.ts)
- [apps/api/src/__tests__/unit-referrer-policy.test.ts](apps/api/src/__tests__/unit-referrer-policy.test.ts)
- [apps/api/src/__tests__/unit-request-log-suppression-wiring.test.ts](apps/api/src/__tests__/unit-request-log-suppression-wiring.test.ts)
- [apps/api/src/__tests__/unit-slow-request-stage-log.test.ts](apps/api/src/__tests__/unit-slow-request-stage-log.test.ts)
- [apps/api/src/__tests__/unit-teams-jwt.test.ts](apps/api/src/__tests__/unit-teams-jwt.test.ts)
- [apps/api/src/apps/access-grants-memo.test.ts](apps/api/src/apps/access-grants-memo.test.ts)
- [apps/api/src/apps/access.test.ts](apps/api/src/apps/access.test.ts)
- [apps/api/src/apps/access.ts](apps/api/src/apps/access.ts)
- [apps/api/src/apps/deployment-audit.test.ts](apps/api/src/apps/deployment-audit.test.ts)
- [apps/api/src/apps/deployment-audit.ts](apps/api/src/apps/deployment-audit.ts)
- [apps/api/src/apps/deployment-worker.ts](apps/api/src/apps/deployment-worker.ts)
- [apps/api/src/apps/hosting.test.ts](apps/api/src/apps/hosting.test.ts)
- [apps/api/src/apps/hosting.ts](apps/api/src/apps/hosting.ts)
- [apps/api/src/apps/idle-reaper.ts](apps/api/src/apps/idle-reaper.ts)
- [apps/api/src/apps/images.integration.test.ts](apps/api/src/apps/images.integration.test.ts)
- [apps/api/src/apps/images.test.ts](apps/api/src/apps/images.test.ts)
- [apps/api/src/apps/images.ts](apps/api/src/apps/images.ts)
- [apps/api/src/apps/keep-alive.integration.test.ts](apps/api/src/apps/keep-alive.integration.test.ts)
- [apps/api/src/apps/public-proxy-token-scope.test.ts](apps/api/src/apps/public-proxy-token-scope.test.ts)
- [apps/api/src/apps/public-proxy.test.ts](apps/api/src/apps/public-proxy.test.ts)
- [apps/api/src/apps/public-proxy.ts](apps/api/src/apps/public-proxy.ts)
- [apps/api/src/apps/remove-app-runtime-auth-outage.test.ts](apps/api/src/apps/remove-app-runtime-auth-outage.test.ts)
- [apps/api/src/apps/routes.ts](apps/api/src/apps/routes.ts)
- [apps/api/src/apps/viewer-gate.test.ts](apps/api/src/apps/viewer-gate.test.ts)
- [apps/api/src/apps/ws-proxy.ts](apps/api/src/apps/ws-proxy.ts)
- [apps/api/src/connectors/share-subject-memo.test.ts](apps/api/src/connectors/share-subject-memo.test.ts)
- [apps/api/src/http-middleware.ts](apps/api/src/http-middleware.ts)
- [apps/api/src/lib/request-log-level.test.ts](apps/api/src/lib/request-log-level.test.ts)
- [apps/api/src/lib/request-log-level.ts](apps/api/src/lib/request-log-level.ts)
- [apps/api/src/middleware/token-attempt-budget.ts](apps/api/src/middleware/token-attempt-budget.ts)
- [apps/api/src/projects/disk-quota-guard.test.ts](apps/api/src/projects/disk-quota-guard.test.ts)
- [apps/api/src/projects/disk-quota-guard.ts](apps/api/src/projects/disk-quota-guard.ts)
- [apps/api/src/projects/lib/app-health-alerts.ts](apps/api/src/projects/lib/app-health-alerts.ts)
- [apps/api/src/projects/maintenance.test.ts](apps/api/src/projects/maintenance.test.ts)
- [apps/api/src/projects/maintenance.ts](apps/api/src/projects/maintenance.ts)
- [apps/api/src/projects/reaping/orphan-boxes.ts](apps/api/src/projects/reaping/orphan-boxes.ts)
- [apps/api/src/projects/reaping/row-vm-divergence.test.ts](apps/api/src/projects/reaping/row-vm-divergence.test.ts)
- [apps/api/src/projects/reaping/row-vm-divergence.ts](apps/api/src/projects/reaping/row-vm-divergence.ts)
- [apps/api/src/projects/sandbox-reaper.ts](apps/api/src/projects/sandbox-reaper.ts)
- [apps/api/src/sandbox-proxy/forward/dial-dead.test.ts](apps/api/src/sandbox-proxy/forward/dial-dead.test.ts)
- [apps/api/src/sandbox-proxy/forward/dial-dead.ts](apps/api/src/sandbox-proxy/forward/dial-dead.ts)
- [apps/api/src/sandbox-proxy/forward/index.ts](apps/api/src/sandbox-proxy/forward/index.ts)
- [apps/api/src/sandbox-proxy/forward/retry.ts](apps/api/src/sandbox-proxy/forward/retry.ts)
- [apps/api/src/sandbox-proxy/forward/upstream.ts](apps/api/src/sandbox-proxy/forward/upstream.ts)
- [apps/api/src/sandbox-proxy/preview-response.ts](apps/api/src/sandbox-proxy/preview-response.ts)
- [apps/api/src/sandbox-proxy/preview-retry-budget.ts](apps/api/src/sandbox-proxy/preview-retry-budget.ts)
- [apps/api/src/sandbox-proxy/request-log-suppression.test.ts](apps/api/src/sandbox-proxy/request-log-suppression.test.ts)
- [apps/api/src/sandbox-proxy/request-log-suppression.ts](apps/api/src/sandbox-proxy/request-log-suppression.ts)
- [apps/api/src/sandbox-proxy/routes/preview.test.ts](apps/api/src/sandbox-proxy/routes/preview.test.ts)
- [apps/api/src/sandbox-proxy/routes/preview.ts](apps/api/src/sandbox-proxy/routes/preview.ts)
- [apps/api/src/shared/daytona.test.ts](apps/api/src/shared/daytona.test.ts)
- [apps/api/src/shared/daytona.ts](apps/api/src/shared/daytona.ts)
- [apps/api/src/shared/preview-ownership.test.ts](apps/api/src/shared/preview-ownership.test.ts)
- [apps/api/src/shared/preview-ownership.ts](apps/api/src/shared/preview-ownership.ts)
- [apps/api/src/shared/provider-auth.ts](apps/api/src/shared/provider-auth.ts)
- [apps/api/src/snapshots/quota-gc-app-deployment-referenced.integration.test.ts](apps/api/src/snapshots/quota-gc-app-deployment-referenced.integration.test.ts)
- [apps/api/src/snapshots/quota-gc-auth-outage.test.ts](apps/api/src/snapshots/quota-gc-auth-outage.test.ts)
- [apps/api/src/snapshots/quota-gc-io.test.ts](apps/api/src/snapshots/quota-gc-io.test.ts)
- [apps/api/src/snapshots/quota-gc-select.ts](apps/api/src/snapshots/quota-gc-select.ts)
- [apps/api/src/snapshots/quota-gc.ts](apps/api/src/snapshots/quota-gc.ts)
- [apps/llm-gateway/src/security-headers.test.ts](apps/llm-gateway/src/security-headers.test.ts)

</details>



This page covers the technical implementation of the Kortix sandbox preview proxy, upstream routing, retry logic, permission gates, public proxy routing for hosted applications, and the deployment worker lifecycle.

---

## 1. Preview Proxy Routes & Ingress

The preview proxy interceptor exposes a wildcard route at `/:sandboxId/:port/*` which forwards inbound HTTP and WebSocket requests to running sandbox container ports [apps/api/src/sandbox-proxy/routes/preview.ts:44-48]().

### Request Handling & Size Validation

Incoming requests undergo strict port validation (ports must be between `1` and `65535`) [apps/api/src/sandbox-proxy/routes/preview.ts:50-55](). To prevent opaque socket-level drops when dealing with large uploads, the proxy inspects the `Content-Length` header against `MAX_PROXY_BODY_BYTES` (`128 MiB`) before reading the stream [apps/api/src/sandbox-proxy/routes/preview.ts:39-89](). Oversized requests are rejected early with a structured JSON error response carrying proper CORS headers [apps/api/src/sandbox-proxy/routes/preview.ts:60-89]().

```mermaid
graph TD
    Client["Client Request"] --> RouteCheck["preview.all('/:sandboxId/:port/*')"]
    RouteCheck --> PortVal{"Valid Port (1-65535)?"}
    PortVal -- No --> BadPort["HTTP 401/400 Exception"]
    PortVal -- Yes --> SizeVal{"Content-Length > 128MB?"}
    SizeVal -- Yes --> TooLarge["jsonProxyError (413 UPLOAD_TOO_LARGE)"]
    SizeVal -- Yes --> Forward["forwardToSandbox(...)"]
```
Sources: [apps/api/src/sandbox-proxy/routes/preview.ts:48-149]()

---

## 2. Retry Budget & Upstream Forwarding

When forwarding requests to sandbox runtimes, transient failures, cold starts, and container wakes are managed via a dedicated retry loop defined in `forwardWithRetry` [apps/api/src/sandbox-proxy/forward/retry.ts:62]().

### Retry Mechanics

The retry engine coordinates:
- **Per-Attempt Budgets**: Bounded by `PROXY_RETRY_BUDGET_MS` to prevent ALB idle timeouts [apps/api/src/sandbox-proxy/forward/retry.ts:121-123]().
- **Non-Replayable Writes**: Requests containing prompt deliveries, file uploads (`isUploadRequest`), or file imports (`isFileImportRequest`) are flagged as `nonReplayableWrite` to prevent duplicate resource creation on transient socket drops [apps/api/src/sandbox-proxy/forward/retry.ts:114-119]().
- **Auto-Waking Stopped Sandboxes**: Determines whether a stopped sandbox should be automatically resumed based on the incoming request method, target port, and caller authentication context [apps/api/src/sandbox-proxy/forward/retry.ts:62-104]().

```mermaid
graph TD
    Start["forwardWithRetry(...)"] --> CheckBudget{"Budget Remaining?"}
    CheckBudget -- No --> GiveUp["Return Timeout / Reachable Error"]
    CheckBudget -- Yes --> ResolveIngress["resolveSandboxIngress(...)"]
    ResolveIngress --> SendAttempt["sendUpstreamAttempt(...)"]
    SendAttempt --> Success{"HTTP 2xx-5xx OK?"}
    Success -- Yes --> ReturnRes["respondFromUpstream(...)"]
    Success -- No / Timeout --> RetryCheck{"Non-Replayable Write?"}
    RetryCheck -- Yes --> FailFast["Abort & Return Error"]
    RetryCheck -- No --> Sleep["Backoff Delay (PROXY_RETRY_DELAYS_MS)"]
    Sleep --> CheckBudget
```
Sources: [apps/api/src/sandbox-proxy/forward/retry.ts:52-136]()

---

## 3. Share Links & Preview Ownership

Security boundaries on preview proxies and data ports are enforced via ownership checks and session visibility gates [apps/api/src/shared/preview-ownership.ts:1-13]().

### Access Control Rules

- **Account Membership**: Callers must be members of the account that owns the target sandbox (`session_sandboxes.account_id`) and have project read permissions [apps/api/src/shared/preview-ownership.ts:4-9]().
- **Session Visibility Gate**: Daemon-port requests (`8000`) inspect session conversation visibility (`private` | `project` | `restricted`) through `canAccessSandboxSession` [apps/api/src/shared/preview-ownership.ts:39-94](). This prevents users from accessing conversation data or synced secrets after session grants are revoked.

```mermaid
graph TD
    Req["Preview Proxy Request"] --> AuthCheck["combinedAuth / Token Verification"]
    AuthCheck --> OwnCheck{"canAccessPreviewSandbox?"}
    OwnCheck -- No --> Deny["HTTP 403 Forbidden"]
    OwnCheck -- Yes --> PortType{"Is Daemon Port 8000?"}
    PortType -- Yes --> VisCheck{"canAccessSandboxSession?"}
    VisCheck -- No --> Deny
    VisCheck -- Yes --> Allow["Forward to Sandbox Container"]
    PortType -- No --> Allow
```
Sources: [apps/api/src/shared/preview-ownership.ts:1-137]()

---

## 4. Hosted Apps Public Proxy & Runtime Management

Applications hosted on CompanyOS use a public edge proxy layer to route external traffic to internal container ports, handle runtime cold starts, and track deployment statuses [apps/api/src/apps/public-proxy.ts:1-7]().

### Core Components

- **`handleAppPublicRequest`**: Intercepts public app domains, resolves hostnames (`resolveAppHost`), and verifies edge signatures [apps/api/src/apps/public-proxy.ts:3-7]().
- **Runtime Provisioning**: `ensureAppRuntimeRunning` checks if the container runtime is active, triggering wakes or cold-start upstream responses when necessary [apps/api/src/apps/public-proxy.ts:5]() [apps/api/src/apps/public-proxy-status.ts:1]().
- **API Management Routes**: `apps/api/src/apps/routes.ts` provides endpoints for creating deployments, validating machine resource bounds (`CpuSchema`, `MemorySchema`, `DiskSchema`), and configuring app secrets [apps/api/src/apps/routes.ts:37-142]().

```mermaid
graph TD
    Edge["Edge Request"] --> HostRes["resolveAppHost()"]
    HostRes --> LoadApp["loadPublicApp()"]
    LoadApp --> RuntimeCheck{"Runtime Active?"}
    RuntimeCheck -- No --> ColdStart["ensureAppRuntimeRunning() / appColdStartUpstreamResponse"]
    RuntimeCheck -- Yes --> ProxyReq["handleAppPublicRequest()"]
    ProxyReq --> Upstream["Upstream Container / Static Files"]
```
Sources: [apps/api/src/apps/public-proxy.ts:1-7](), [apps/api/src/apps/routes.ts:35-143]()

---

## 5. Deployment Workers

Deployment workers coordinate the build, verification, and transition lifecycle for app releases.

### Lifecycle Pipeline

1. **Triggering**: `triggerAppDeploymentWorker` schedules background deployment execution [apps/api/src/apps/deployment-worker.ts:1]().
2. **State Machine**: Transitions run through states including `queued`, `validating`, `building`, `provisioning`, and `checking` before settling on `ready` or `failed` [apps/api/src/apps/routes.ts:95-96]().
3. **Snapshot & Image Reclaim**: Integrates with snapshot quota reconciliation (`reconcileSnapshotQuota`) and image cleanup routines to prevent storage leaks across app versions [apps/api/src/snapshots/quota-gc.ts:1-11]().

```mermaid
graph TD
    NewDeploy["Deployment Requested"] --> Queue["Status: queued"]
    Queue --> Build["triggerAppDeploymentWorker() -> building"]
    Build --> Prov["provisioning & checking"]
    Prov --> Success{"Health Check Passed?"}
    Success -- Yes --> Ready["Status: ready (Rollback Target)"]
    Success -- No --> Failed["Status: failed"]
    Ready --> GC["reconcileSnapshotQuota() / Image Reclaim"]
```
Sources: [apps/api/src/apps/routes.ts:27](), [apps/api/src/snapshots/quota-gc.ts:1-11]()

---

