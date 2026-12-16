<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · page 2 API Service (apps/api) · fetched 2026-11-19 -->

# API Service (apps/api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-23T010032Z-open-a-better-stack-incident-only-for-failures-customers-see.md](.agents/skills/learnings/entries/2026-10-23T010032Z-open-a-better-stack-incident-only-for-failures-customers-see.md)
- [.agents/skills/learnings/entries/2026-11-11T153948Z-run-every-image-whose-process-spawns-children-under-an-init.md](.agents/skills/learnings/entries/2026-11-11T153948Z-run-every-image-whose-process-spawns-children-under-an-init.md)
- [apps/api/src/__tests__/unit-api-image-init.test.ts](apps/api/src/__tests__/unit-api-image-init.test.ts)
- [apps/api/src/__tests__/unit-worker-scope-wiring.test.ts](apps/api/src/__tests__/unit-worker-scope-wiring.test.ts)
- [apps/api/src/bootstrap.ts](apps/api/src/bootstrap.ts)
- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/llm-gateway/idempotency-replays.integration.test.ts](apps/api/src/llm-gateway/idempotency-replays.integration.test.ts)
- [apps/api/src/llm-gateway/idempotency-replays.ts](apps/api/src/llm-gateway/idempotency-replays.ts)
- [apps/api/src/platform/providers/daytona.ts](apps/api/src/platform/providers/daytona.ts)
- [apps/api/src/platform/providers/index.ts](apps/api/src/platform/providers/index.ts)
- [apps/api/src/platform/providers/platinum-app-runtime.test.ts](apps/api/src/platform/providers/platinum-app-runtime.test.ts)
- [apps/api/src/platform/providers/platinum-create-terminal.test.ts](apps/api/src/platform/providers/platinum-create-terminal.test.ts)
- [apps/api/src/platform/providers/platinum.ts](apps/api/src/platform/providers/platinum.ts)
- [apps/api/src/platform/services/session-boot-decision.test.ts](apps/api/src/platform/services/session-boot-decision.test.ts)
- [apps/api/src/platform/services/session-sandbox.test.ts](apps/api/src/platform/services/session-sandbox.test.ts)
- [apps/api/src/platform/services/session-sandbox.ts](apps/api/src/platform/services/session-sandbox.ts)
- [apps/api/src/projects/index.ts](apps/api/src/projects/index.ts)
- [apps/api/src/projects/provider-transition/provider-transition-store.test.ts](apps/api/src/projects/provider-transition/provider-transition-store.test.ts)
- [apps/api/src/projects/surface.ts](apps/api/src/projects/surface.ts)
- [apps/api/src/snapshots/build-context-cleanup.test.ts](apps/api/src/snapshots/build-context-cleanup.test.ts)
- [apps/api/src/worker.ts](apps/api/src/worker.ts)
- [apps/api/src/worker/jobs/index.ts](apps/api/src/worker/jobs/index.ts)
- [apps/api/src/worker/jobs/replay-sweep.ts](apps/api/src/worker/jobs/replay-sweep.ts)
- [apps/llm-gateway/src/health.test.ts](apps/llm-gateway/src/health.test.ts)
- [apps/llm-gateway/src/health.ts](apps/llm-gateway/src/health.ts)
- [apps/llm-gateway/src/idempotency.test.ts](apps/llm-gateway/src/idempotency.test.ts)
- [apps/llm-gateway/src/idempotency.ts](apps/llm-gateway/src/idempotency.ts)
- [apps/llm-gateway/src/inflight.ts](apps/llm-gateway/src/inflight.ts)
- [apps/llm-gateway/src/main.ts](apps/llm-gateway/src/main.ts)
- [apps/llm-gateway/src/rate-limit.test.ts](apps/llm-gateway/src/rate-limit.test.ts)
- [apps/llm-gateway/src/routes.ts](apps/llm-gateway/src/routes.ts)
- [apps/llm-gateway/src/token-rate-limit.route.test.ts](apps/llm-gateway/src/token-rate-limit.route.test.ts)
- [apps/llm-gateway/src/token-rate-limit.test.ts](apps/llm-gateway/src/token-rate-limit.test.ts)
- [apps/llm-gateway/src/token-rate-limit.ts](apps/llm-gateway/src/token-rate-limit.ts)
- [apps/llm-gateway/src/traffic.test.ts](apps/llm-gateway/src/traffic.test.ts)
- [apps/llm-gateway/src/traffic.ts](apps/llm-gateway/src/traffic.ts)
- [packages/db/drizzle/meta/20261109184842_snapshot.json](packages/db/drizzle/meta/20261109184842_snapshot.json)
- [packages/db/drizzle/meta/_journal.json](packages/db/drizzle/meta/_journal.json)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/db/src/schema/kortix.test.ts](packages/db/src/schema/kortix.test.ts)
- [packages/db/src/schema/kortix.ts](packages/db/src/schema/kortix.ts)
- [packages/db/src/types.ts](packages/db/src/types.ts)
- [packages/shared/src/rate-limit.ts](packages/shared/src/rate-limit.ts)

</details>



## Purpose and Scope
The `apps/api` package is the core backend service for Kortix CompanyOS. Built as a high-performance Bun and Hono monolith, it serves as the API gateway, business logic orchestrator, and control plane for user sessions, sandbox runtimes, git repositories, secrets, billing, and integrations. It ingests requests via `[apps/api/src/index.ts:88-104]`, initializes shared services through `[apps/api/src/bootstrap.ts]`, validates configurations via `[apps/api/src/config.ts:1-50]`, and routes requests across dozens of modular domain controllers (`[apps/api/src/projects/index.ts:1-106]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["HTTP Ingress & URL Normalization"] --> B["Hono Monolith Routing App"]
      B --> C["Sandbox & Session Lifecycle Orchestrator"]
      C --> D["Provider Abstraction Layer"]
    end
    subgraph "Code Entity Space"
      E["handleInbound() apps/api/src/index.ts:88-104"] --> F["app apps/api/src/app.ts"]
      F --> G["provisionSessionSandbox() apps/api/src/platform/services/session-sandbox.ts:1-88"]
      G --> H["getProvider() apps/api/src/platform/providers/index.ts:18-46"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: `[apps/api/src/index.ts:88-104]`, `[apps/api/src/config.ts:1-50]`, `[apps/api/src/projects/index.ts:1-106]`, `[apps/api/src/platform/services/session-sandbox.ts:1-88]`, `[apps/api/src/platform/providers/index.ts:18-46]()`*

---

## 2.1 Request Pipeline, Auth & Errors
The ingress pipeline normalizes incoming URLs using `ensureAbsoluteRequestUrl` (`[apps/api/src/index.ts:88-101]()`), runs edge auditing (`[apps/api/src/shared/audit-edge.ts]`), and executes a strict middleware stack handling CORS, request deadlines, and multi-tier authentication (`supabaseAuth`, `combinedAuth`, and `apiKeyAuth`). Errors are captured uniformly and mapped to standard HTTP statuses using structured error helpers.

For deep technical details, see [Request Pipeline, Auth & Errors](#2.1).

*Sources: `[apps/api/src/index.ts:88-104]`, `[apps/api/src/config.ts:129-166]()`*

---

## 2.2 Identity, Accounts & Authorization
Multi-tenancy and resource access are managed via accounts, organization memberships, and a strict IAM role and policy model. Project access gates, SCIM/SSO synchronization, and account-token mapping ensure least-privilege operations across all collaborative features.

### 2.2.1 Audit Logging
All critical mutations and access events pass through an audit envelope service that records action catalogs, route labels, and batched records into an ingestion queue visualized by the audit UI surface (`[packages/db/src/schema/kortix.ts:41-53]()`).

For deep technical details, see [Identity, Accounts & Authorization](#2.2).

*Sources: `[packages/db/src/schema/kortix.ts:41-53]`, `[packages/db/src/index.ts:37-46]()`*

---

## 2.3 Data Layer (packages/db)
The persistence layer relies on Drizzle ORM over PostgreSQL, defining the comprehensive `kortix` schema (`[packages/db/src/schema/kortix.ts:1-26]()`). It includes tables for workspaces, projects, sandboxes, sessions, secrets, and billing enums (`[packages/db/src/schema/kortix.ts:60-178]()`). Migrations are tracked sequentially via `[packages/db/drizzle/meta/_journal.json:1-30]()`.

For deep technical details, see [Data Layer (packages/db)](#2.3).

*Sources: `[packages/db/src/schema/kortix.ts:1-178]`, `[packages/db/drizzle/meta/_journal.json:1-30]()`*

---

## 2.4 Sessions & Runtime Orchestration
Sessions represent active collaborative units bound to a Git project repository and a provisioned runtime sandbox. The orchestration layer handles session lifecycles, runtime environment variables, agent configuration compilation, transcript journals, and background reaping (`[apps/api/src/platform/services/session-sandbox.ts:1-92]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Session Provision Request"] --> B["Sandbox Registry & Spec Resolution"]
      B --> C["Provider Container/VM Bootstrap"]
      C --> D["Compute Metering Initialization"]
    end
    subgraph "Code Entity Space"
      E["provisionSessionSandbox apps/api/src/platform/services/session-sandbox.ts:143-146"] --> F["resolveTemplate apps/snapshots/builder.ts:52-60"]
      F --> G["PlatinumProvider.create apps/api/src/platform/providers/platinum.ts:55-79"]
      G --> H["startComputeSession apps/api/src/billing/services/compute-metering.ts"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: `[apps/api/src/platform/services/session-sandbox.ts:1-146]`, `[apps/api/src/platform/providers/platinum.ts:55-79]()`*

### 2.4.1 Sandbox Provisioning & Snapshots
Sandboxes are provisioned using pluggable backends (`platinum` or `daytona`, defined in `[packages/db/src/schema/kortix.ts:68-73]()`). The snapshot builder compiles layered container/VM specifications into executable templates with strict idempotent retry mechanisms (`[apps/api/src/platform/providers/platinum.ts:1-53]()`).

### 2.4.2 Sandbox Proxy, Previews & Hosted Apps
Proxy services route internal workspace traffic, manage preview links with HMAC tokens, apply retry budgets, and coordinate deployed web applications running inside sandboxes.

For deep technical details, see [Sessions & Runtime Orchestration](#2.4).

*Sources: `[packages/db/src/schema/kortix.ts:60-73]`, `[apps/api/src/platform/services/session-sandbox.ts:1-146]`, `[apps/api/src/platform/providers/platinum.ts:1-53]()`*

---

## 2.5 Git Backends & Workspace Repos
The git subsystem acts as an intermediary proxy and mirror service for project repositories. It manages branch strategies, merge flows, GitHub App webhook integrations, and automatic manifest refreshes (`kortix.yaml`).

For deep technical details, see [Git Backends & Workspace Repos](#2.5).

*Sources: `[apps/api/src/projects/index.ts:17-30]()`*

---

## 2.6 Secrets, Connectors & Triggers
Secrets are governed by strict delivery strategies (`runtime`, `egress`, `broker`, `denied`) and scoped consumers (`[packages/db/src/schema/kortix.ts:101-116]()`). The broker integrates external OAuth and API tokens with Composio connectors, while the trigger DSL and event scheduler power automated background tasks.

For deep technical details, see [Secrets, Connectors & Triggers](#2.6).

*Sources: `[packages/db/src/schema/kortix.ts:101-116]()`*

---

## 2.7 Billing & Metering
Billing and resource metering track tier subscriptions, credit accounts, and compute usage sessions (`[apps/api/src/platform/services/session-sandbox.ts:113-142]()`). Stripe webhooks process invoice and payment events, and automated pipelines handle account deletions and retention erasures.

For deep technical details, see [Billing & Metering](#2.7).

*Sources: `[apps/api/src/platform/services/session-sandbox.ts:113-142]`, `[packages/db/src/index.ts:163-171]()`*

---

## 2.8 Chat Channels (Slack, Teams, Email)
Multi-channel integrations allow agents and users to interact across Slack, Microsoft Teams, Discord, Telegram, and Email. The service handles channel installations, event dispatching, interactive cards, and session binding across transport boundaries.

For deep technical details, see [Chat Channels (Slack, Teams, Email)](#2.8).

*Sources: `[apps/api/src/projects/index.ts:42-46]()`*

---

## 2.9 Marketplace, Agents Config & Platform Admin
The marketplace registry provides discoverable extensions and managed agent configurations (Agent Config v2). Platform admin routes expose global service settings, API key management, and system health telemetry.

For deep technical details, see [Marketplace, Agents Config & Platform Admin](#2.9).

*Sources: `[apps/api/src/projects/index.ts:104-106]()`*

---

