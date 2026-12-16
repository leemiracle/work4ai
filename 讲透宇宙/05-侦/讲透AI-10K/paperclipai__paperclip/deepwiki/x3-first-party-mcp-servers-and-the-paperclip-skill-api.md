<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · extra page First-Party MCP Servers and the Paperclip Skill API · fetched 2026-11-19 -->

# First-Party MCP Servers and the Paperclip Skill API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/connections/CONNECTOR-PLAYBOOK.md](doc/connections/CONNECTOR-PLAYBOOK.md)
- [scripts/paperclip-issue-update.sh](scripts/paperclip-issue-update.sh)
- [server/src/__tests__/agent-connection-catalog.integration.test.ts](server/src/__tests__/agent-connection-catalog.integration.test.ts)
- [server/src/__tests__/agent-refusal-finality.test.ts](server/src/__tests__/agent-refusal-finality.test.ts)
- [server/src/__tests__/file-delivery-bridges.test.ts](server/src/__tests__/file-delivery-bridges.test.ts)
- [server/src/__tests__/github-health-recovery.test.ts](server/src/__tests__/github-health-recovery.test.ts)
- [server/src/__tests__/heartbeat-auto-checkout.test.ts](server/src/__tests__/heartbeat-auto-checkout.test.ts)
- [server/src/__tests__/issue-access-grants-routes.test.ts](server/src/__tests__/issue-access-grants-routes.test.ts)
- [server/src/__tests__/mcp-tasks-demo-server.test.ts](server/src/__tests__/mcp-tasks-demo-server.test.ts)
- [server/src/__tests__/paperclip-issue-update-helper.test.ts](server/src/__tests__/paperclip-issue-update-helper.test.ts)
- [server/src/__tests__/paperclip-skill-utils.test.ts](server/src/__tests__/paperclip-skill-utils.test.ts)
- [server/src/services/mcp-connection-failure.ts](server/src/services/mcp-connection-failure.ts)
- [server/src/services/tool-access/catalog/discovery.ts](server/src/services/tool-access/catalog/discovery.ts)
- [server/src/services/tool-access/catalog/failures.ts](server/src/services/tool-access/catalog/failures.ts)
- [server/src/services/tool-access/catalog/health.ts](server/src/services/tool-access/catalog/health.ts)
- [server/src/services/tool-access/catalog/publication.ts](server/src/services/tool-access/catalog/publication.ts)
- [server/src/services/tool-access/credential-access.ts](server/src/services/tool-access/credential-access.ts)
- [skills/paperclip/SKILL.md](skills/paperclip/SKILL.md)
- [skills/paperclip/references/api-reference.md](skills/paperclip/references/api-reference.md)
- [skills/paperclip/references/artifacts.md](skills/paperclip/references/artifacts.md)
- [skills/paperclip/scripts/paperclip-issue-update.sh](skills/paperclip/scripts/paperclip-issue-update.sh)
- [skills/paperclip/scripts/paperclip-upload-artifact.sh](skills/paperclip/scripts/paperclip-upload-artifact.sh)
- [tests/runner-e2e/STOCK-HARNESS.md](tests/runner-e2e/STOCK-HARNESS.md)
- [tests/runner-e2e/checkout-activity.test.ts](tests/runner-e2e/checkout-activity.test.ts)
- [tests/runner-e2e/checkout-activity.ts](tests/runner-e2e/checkout-activity.ts)
- [tests/runner-e2e/context-integrity-flow.ts](tests/runner-e2e/context-integrity-flow.ts)
- [tests/runner-e2e/stock-harness-checks.d.mts](tests/runner-e2e/stock-harness-checks.d.mts)
- [tests/runner-e2e/stock-harness-checks.mjs](tests/runner-e2e/stock-harness-checks.mjs)
- [tests/runner-e2e/stock-harness-digest.test.ts](tests/runner-e2e/stock-harness-digest.test.ts)
- [tests/runner-e2e/stock-harness.ts](tests/runner-e2e/stock-harness.ts)

</details>



This page documents the Model Context Protocol (MCP) servers and runtime integrations shipped within the Paperclip repository, alongside the control-plane API surface—known as the Paperclip Skill API—that agents use during heartbeats to inspect task context, update issues, upload generated artifacts, and coordinate work.

---

## 1. The Paperclip Skill API Surface and Agent Heartbeats

Paperclip agents execute within short-lived, discrete execution windows termed **heartbeats** [skills/paperclip/SKILL.md:10-13()]. When an agent wakes up, the runtime injects essential environment variables that configure its connection back to the control plane.

### Runtime Environment Variables
* `PAPERCLIP_AGENT_ID`: The unique identifier of the executing agent [skills/paperclip/SKILL.md:20-23()].
* `PAPERCLIP_COMPANY_ID`: The tenant company isolation boundary [skills/paperclip/SKILL.md:20-23()].
* `PAPERCLIP_API_URL`: The base URL of the local API or bridge endpoint [skills/paperclip/SKILL.md:20-23()].
* `PAPERCLIP_RUN_ID`: The unique identifier for the current heartbeat invocation run [skills/paperclip/SKILL.md:20-23()].
* `PAPERCLIP_API_KEY`: A short-lived, run-scoped JSON Web Token (JWT) used for authentication [skills/paperclip/SKILL.md:20-23()].

### The Run Audit Trail Invariant
All API requests that mutate issues (such as checkouts, status updates, comments, subtask creation, or releases) **must** include the run correlation header to link actions back to the active heartbeat for traceability [skills/paperclip/SKILL.md:30-31()]:

```http
X-Paperclip-Run-Id: $PAPERCLIP_RUN_ID
```

### CLI Safety Rules
When executing command-line helpers that process untrusted content (such as issue descriptions, comment bodies, or model outputs), agents must use `npx paperclipai` rather than `pnpm paperclipai` [skills/paperclip/SKILL.md:28-29()]. Using `npx` invokes the CLI binary directly with inert `argv` parameters, avoiding shell interpretation vulnerabilities (`/bin/sh`) present in package manager script expansions [skills/paperclip/SKILL.md:28-29()].

### Diagram: Agent Heartbeat to Control Plane
The following diagram bridges natural-language agent instructions (Natural Language Space) to the concrete backend services and database entities (Code Entity Space) handling runtime communications.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Agent[("Agent Heartbeat Execution")]
        TaskUpdate["Update Task & Deliver Artifacts"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SkillScript["skills/paperclip/scripts/paperclip-issue-update.sh"]
        GatewayService["server/src/services/tool-gateway.js"]
        McpHandler["server/src/services/mcp-http.js"]
        RunsTable["heartbeatRuns"]
        TasksTable["issues"]
    end

    Agent -->|"Invokes CLI script"| SkillScript
    SkillScript -->|"HTTP PATCH with X-Paperclip-Run-Id"| GatewayService
    GatewayService -->|"Persists state"| TasksTable
    GatewayService -->|"Audits run"| RunsTable
    Agent -->|"Executes MCP Tool"| McpHandler
```
*Sources: [skills/paperclip/SKILL.md:20-31](), [server/src/__tests__/mcp-tasks-demo-server.test.ts:70-100]()*

---

## 2. First-Party MCP Servers and Transport Infrastructure

Paperclip supports connecting remote and local MCP servers via standard transports (`mcp_remote`, `local_stdio`) [server/src/services/tool-access/catalog/publication.ts:40-70()]. First-party demonstration servers—such as the tasks demo server (`packages/kv-demo-mcp-server/src/index.js`)—validate protocol compliance, long-running asynchronous polling, and tool execution security [server/src/__tests__/mcp-tasks-demo-server.test.ts:32-60()].

### Gateway and Session Management
* **Tool Gateway Service (`toolGatewayService`)**: Initialized via `createToolGatewayService` in `server/src/services/tool-gateway.js`, this service issues session tokens for runs and multiplexes tool invocations across registered MCP servers [server/src/__tests__/mcp-tasks-demo-server.test.ts:80-90()].
* **Asynchronous MCP Tasks (`toolMcpTasks`)**: For long-running operations (e.g., `slow_report`), servers can return asynchronous task handles. Paperclip's background polling mechanism (`pollDueMcpTasks`) queries due tasks and updates their status in the `toolMcpTasks` table without blocking the main agent heartbeat [server/src/__tests__/mcp-tasks-demo-server.test.ts:95-120()].
* **MCP Skill Reconciliation**: Servers can publish discoverable skills alongside tools. The `mcpSkillsService` reconciles incoming skill listings during catalog refreshes [server/src/services/tool-access/catalog/publication.ts:50-70()].

*Sources: [server/src/__tests__/mcp-tasks-demo-server.test.ts:32-120](), [server/src/services/tool-access/catalog/publication.ts:50-70]*

---

## 3. Artifact Uploads and Task Document Management

Task outputs and generated work products must be durably stored and linked to issues rather than left as transient file references or transcript claims [skills/paperclip/SKILL.md:18-19()].

### Task Documents API
When instructed to save a task document, agents invoke `PUT /api/issues/{issueId}/documents/{key}` to persist structured markdown documents or specifications with revision-safe verification [skills/paperclip/SKILL.md:18-19()].

### Artifact Upload Helper Script
Binary downloads and downloadable files are managed via `skills/paperclip/scripts/paperclip-upload-artifact.sh` [skills/paperclip/SKILL.md:18-19(), server/src/__tests__/paperclip-skill-utils.test.ts:18-25()]. This helper script calculates SHA-256 checksums, posts payloads to the attachment and work-product endpoints, and handles idempotent retries and error recovery.

### Diagram: Artifact and Document Pipeline
The diagram below maps the natural language instruction for delivering files to the concrete scripts and persistence tables.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DeliverWork["Deliver Task Document & Artifacts"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        UploadScript["skills/paperclip/scripts/paperclip-upload-artifact.sh"]
        TestHarness["server/src/__tests__/paperclip-skill-utils.test.ts"]
        AttachmentsTable["attachments"]
        WorkProductsTable["workProducts"]
        IssueDocsRoute["server/src/routes/issue-documents.ts"]
    end

    DeliverWork -->|"Executes shell helper"| UploadScript
    UploadScript -->|"POST multipart payload"| AttachmentsTable
    UploadScript -->|"POST work product record"| WorkProductsTable
    DeliverWork -->|"PUT /api/issues/{id}/documents/{key}"| IssueDocsRoute
    TestHarness -->|"Validates curl/SHA256 retry semantics"| UploadScript
```
*Sources: [skills/paperclip/SKILL.md:18-19](), [server/src/__tests__/paperclip-skill-utils.test.ts:18-180]*

---

## 4. Where to Change It Map

| Responsibility | Source Location | Key Regression Tests |
| :--- | :--- | :--- |
| **Agent Skill Definitions & Rules** | `skills/paperclip/SKILL.md` [skills/paperclip/SKILL.md:1-10()] | `server/src/__tests__/paperclip-skill-utils.test.ts` [server/src/__tests__/paperclip-skill-utils.test.ts:1-12()] |
| **Artifact Upload Script** | `skills/paperclip/scripts/paperclip-upload-artifact.sh` [server/src/__tests__/paperclip-skill-utils.test.ts:18-25()] | `server/src/__tests__/paperclip-skill-utils.test.ts` [server/src/__tests__/paperclip-skill-utils.test.ts:100-199()] |
| **MCP Tool Gateway & Polling** | `server/src/services/tool-gateway.js` [server/src/__tests__/mcp-tasks-demo-server.test.ts:20-25()] | `server/src/__tests__/mcp-tasks-demo-server.test.ts` [server/src/__tests__/mcp-tasks-demo-server.test.ts:104-120()] |
| **Catalog & Skill Publication** | `server/src/services/tool-access/catalog/publication.ts` [server/src/services/tool-access/catalog/publication.ts:50-70()] | `server/src/__tests__/agent-connection-catalog.integration.test.ts` |

*Sources: [skills/paperclip/SKILL.md:1-10](), [server/src/__tests__/paperclip-skill-utils.test.ts:1-25](), [server/src/__tests__/mcp-tasks-demo-server.test.ts:20-120](), [server/src/services/tool-access/catalog/publication.ts:50-70]*