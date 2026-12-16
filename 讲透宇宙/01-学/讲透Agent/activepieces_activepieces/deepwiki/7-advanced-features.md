<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · page 7 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/ai-agents.md](brain/knowledge/ai-intelligence/ai-agents.md)
- [brain/knowledge/ai-intelligence/mcp-server.md](brain/knowledge/ai-intelligence/mcp-server.md)
- [brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md](brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md)
- [brain/knowledge/flows-execution/chat.md](brain/knowledge/flows-execution/chat.md)
- [packages/core/execution/package.json](packages/core/execution/package.json)
- [packages/core/execution/src/lib/workers/job-data.ts](packages/core/execution/src/lib/workers/job-data.ts)
- [packages/core/execution/src/lib/workers/worker-contract.ts](packages/core/execution/src/lib/workers/worker-contract.ts)
- [packages/core/shared/src/lib/ee/agent/index.ts](packages/core/shared/src/lib/ee/agent/index.ts)
- [packages/core/utils/src/lib/ai-provider-health.ts](packages/core/utils/src/lib/ai-provider-health.ts)
- [packages/server/api/src/app/authentication/lib/access-token-manager.ts](packages/server/api/src/app/authentication/lib/access-token-manager.ts)
- [packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts](packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-controller.ts](packages/server/api/src/app/ee/agent/agent-conversation-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-entity.ts](packages/server/api/src/app/ee/agent/agent-conversation-entity.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-service.ts](packages/server/api/src/app/ee/agent/agent-conversation-service.ts)
- [packages/server/api/src/app/ee/agent/agent-helpers.ts](packages/server/api/src/app/ee/agent/agent-helpers.ts)
- [packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts](packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts)
- [packages/server/api/src/app/ee/agent/agent-run-controller.ts](packages/server/api/src/app/ee/agent/agent-run-controller.ts)
- [packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts](packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts)
- [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts](packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts)
- [packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts](packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts)
- [packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts](packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts)
- [packages/server/api/src/app/helper/domain-helper.ts](packages/server/api/src/app/helper/domain-helper.ts)
- [packages/server/api/src/app/helper/jwt-utils.ts](packages/server/api/src/app/helper/jwt-utils.ts)
- [packages/server/api/src/app/helper/network-utils.ts](packages/server/api/src/app/helper/network-utils.ts)
- [packages/server/api/src/app/mcp/mcp-entity.ts](packages/server/api/src/app/mcp/mcp-entity.ts)
- [packages/server/api/src/app/mcp/mcp-module.ts](packages/server/api/src/app/mcp/mcp-module.ts)
- [packages/server/api/src/app/mcp/mcp-platform-controller.ts](packages/server/api/src/app/mcp/mcp-platform-controller.ts)
- [packages/server/api/src/app/mcp/mcp-server-builder.ts](packages/server/api/src/app/mcp/mcp-server-builder.ts)
- [packages/server/api/src/app/mcp/mcp-server-controller.ts](packages/server/api/src/app/mcp/mcp-server-controller.ts)
- [packages/server/api/src/app/mcp/mcp-service.ts](packages/server/api/src/app/mcp/mcp-service.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts)
- [packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts](packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts)
- [packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts](packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts)
- [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts](packages/server/api/src/app/workers/rpc/worker-rpc-service.ts)
- [packages/server/api/test/helpers/mcp-oauth.ts](packages/server/api/test/helpers/mcp-oauth.ts)
- [packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts](packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts](packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts](packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts)
- [packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts](packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts](packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts](packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts)
- [packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts](packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts)
- [packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts](packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts)
- [packages/web/src/app/components/project-settings/mcp-server/index.tsx](packages/web/src/app/components/project-settings/mcp-server/index.tsx)
- [packages/web/src/app/routes/mcp-authorize/index.tsx](packages/web/src/app/routes/mcp-authorize/index.tsx)
- [packages/web/src/app/routes/platform/setup/mcp/index.tsx](packages/web/src/app/routes/platform/setup/mcp/index.tsx)
- [packages/web/src/features/authentication/components/verify-email.tsx](packages/web/src/features/authentication/components/verify-email.tsx)
- [packages/web/src/lib/navigation-utils.tsx](packages/web/src/lib/navigation-utils.tsx)
- [packages/web/vite.config.mts](packages/web/vite.config.mts)

</details>



This document covers the advanced capabilities and enterprise features available in Activepieces, including execution management, error recovery, observability, AI infrastructure, and white-labeling. These features provide sophisticated platform management capabilities beyond basic flow construction.

## Feature Overview

Advanced features are organized into several specialized domains:

*   **Reliability & Recovery**: Systems for pausing flows, implementing retry strategies, and handling complex execution errors.
*   **Observability**: Instrumentation for monitoring platform health and flow execution performance.
*   **Governance & Release**: Git integration for version control and environment-based release management.
*   **AI & Extensibility**: Model Context Protocol (MCP) server integration, tool provisioning, and AI agent runtime execution.
*   **White-labeling**: Embedding the flow builder into third-party applications, platform branding, and managed authentication.
*   **Human-in-the-loop**: Interactive triggers for forms, chat interfaces, and waitpoint resumption.

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:26-28](), [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-45]()

---

## 7.1 Pause, Resume and Waitpoints

Activepieces allows flows to suspend execution via different pause types (`PauseType.DELAY` and `PauseType.WEBHOOK`), creating waitpoints that can later be resumed via dedicated resume URLs or fan-out dispatcher jobs. Paused run metadata is stored persistently, and the engine coordinates queue scheduling to resume execution seamlessly when triggered.

For details, see [Pause, Resume and Waitpoints](#7.1).

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:26-28](), [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts:100-111]()

---

## 7.2 Retry and Error Handling

For handling transient failures and step-level errors, the platform supports exponential backoff retry logic and strategies via `FlowRetryStrategy` (`FROM_FAILED_STEP` or `ON_LATEST_VERSION`). Users can perform bulk retries, configure `continueOnFailure` behaviors on individual steps, and classify execution errors into system, provider, or user faults.

For details, see [Retry and Error Handling](#7.2).

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:115-155](), [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:58-76]()

---

## 7.3 Observability and Monitoring

Production monitoring is powered by OpenTelemetry instrumentation, Sentry error tracking, and structured logging via `Pino`. The platform collects health checks, system usage metrics, and dispatches automated alerting and issue notification emails when runs fail unexpectedly.

For details, see [Observability and Monitoring](#7.3).

Sources: [packages/server/api/src/app/webhooks/webhook.service.ts:9-9](), [packages/server/api/src/app/ee/alerts/alerts-service.ts:29-78]()

---

## 7.4 Git Sync and Releases

Enterprise environments can integrate with Git repositories to synchronize flows, track project state diffs via dedicated diff services, and manage project release pipelines across development, staging, and production environments.

For details, see [Git Sync and Releases](#7.4).

Sources: [packages/server/api/src/app/ee/projects/project-release/project-state/project-state.service.ts:16-140]()

---

## 7.5 MCP Server and AI Agents

Activepieces features an advanced Model Context Protocol (MCP) server and AI agent runtime. The platform bridges natural language prompts and autonomous tool execution with backend entities, supporting per-project MCP endpoints, OAuth PKCE flows, and agent turns executed in worker processes.

### MCP and AI Entity Bridge

```mermaid
graph LR
    subgraph "Natural Language Space (AI Agents)"
        AGENT["AgentEntity (Draft/Published)"]
        PROMPT["System Prompt / Instructions"]
        TOOLS["AgentToolType (Piece, Flow, MCP)"]
    end

    subgraph "Code Entity Space (Backend)"
        AGENT_SERVICE["agentService.ts"]
        MCP_AUTH["McpAuthType (OAuth2, PKCE)"]
        PIECE_MAP["pieceMetadataService"]
        FLOW_MAP["flowService"]
    end

    AGENT --> TOOLS
    TOOLS -- "Piece" --> PIECE_MAP
    TOOLS -- "Flow" --> FLOW_MAP
    AGENT_SERVICE -- "Manages" --> AGENT
    AGENT_SERVICE -- "Validates" --> MCP_AUTH
```

Sources: [packages/server/api/src/app/ee/agent/agent-service.ts:2-23](), [packages/server/api/src/app/mcp/mcp-service.ts:11-30]()

For details, see [MCP Server and AI Agents](#7.5), including:
- [MCP Server and Tools](#7.5.1)
- [Agent Runtime and Conversations](#7.5.2)

Sources: [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:48-60](), [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-50]()

---

## 7.6 Embedding and White-labeling

The platform provides comprehensive embedding capabilities via the embed SDK, managed authentication through external token exchanges, signing keys, custom domains, platform branding, and Role-Based Access Control (RBAC) middleware designed for embedding the flow builder directly into third-party SaaS applications.

For details, see [Embedding and White-labeling](#7.6).

Sources: [packages/server/api/src/app/mcp/mcp-server-controller.ts:14-35]()

---

## 7.7 Human Input: Forms and Chat

Activepieces supports interactive workflows through `form_submission` and `chat_submission` triggers, exposing public form and chat endpoints with `waitForResponse` behaviors, custom branding, and specialized frontend rendering components.

### Human Input Interaction Flow

```mermaid
sequenceDiagram
    participant User as "End User (Public UI)"
    participant Webhook as "webhookController"
    participant Service as "webhookService"
    participant Engine as "engine-controller"

    User->>Webhook: Submit Form/Chat (POST /:flowId)
    Webhook->>Service: handleWebhook(async: true)
    Service->>Engine: Queue Job (WorkerJobType.EXECUTE_FLOW)
    Note over Service: Returns 200 OK / Accepted
    Engine-->>User: Streaming Response (via run-progress)
```

Sources: [packages/server/api/src/app/webhooks/webhook-controller.ts:51-81](), [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts:104-120]()

For details, see [Human Input: Forms and Chat](#7.7).

---

## 7.8 Platform Copilot: Chat with AI

The platform-level AI assistant provides an integrated conversational interface for managing projects using natural language. It manages conversation persistence, streams completions, applies tool approval gates and action previews, and exposes project resources and MCP tools securely.

### Platform Copilot Architecture

```mermaid
graph TD
    USER["User (Web UI)"] --> CONV_CTRL["agentConversationController"]
    CONV_CTRL --> CONV_SERV["agentConversationService"]
    CONV_SERV --> AGENT_ENTITY["AgentEntity (Copilot Config)"]
    CONV_SERV --> TOOL_EXEC["Tool Execution (Flows/Pieces)"]
    CONV_SERV --> DB[("Conversation History")]
```

Sources: [packages/server/api/src/app/ee/agent/agent-conversation-controller.ts:1-20](), [packages/server/api/src/app/ee/agent/agent-service.ts:106-132]()

For details, see [Platform Copilot: Chat with AI](#7.8).

---

