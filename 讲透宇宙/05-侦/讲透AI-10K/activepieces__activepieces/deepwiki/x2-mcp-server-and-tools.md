<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · extra page MCP Server and Tools · fetched 2026-11-19 -->

# MCP Server and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/mcp-server.md](brain/knowledge/ai-intelligence/mcp-server.md)
- [brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md](brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md)
- [docs/mcp/tools.mdx](docs/mcp/tools.mdx)
- [packages/core/shared/src/lib/ee/agent/tool-phases.ts](packages/core/shared/src/lib/ee/agent/tool-phases.ts)
- [packages/pieces/community/mcp/src/i18n/zh.json](packages/pieces/community/mcp/src/i18n/zh.json)
- [packages/server/api/src/app/authentication/lib/access-token-manager.ts](packages/server/api/src/app/authentication/lib/access-token-manager.ts)
- [packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts](packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts)
- [packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts](packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts)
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
- [packages/server/api/src/app/mcp/tools/ap-add-branch.ts](packages/server/api/src/app/mcp/tools/ap-add-branch.ts)
- [packages/server/api/src/app/mcp/tools/ap-add-step.ts](packages/server/api/src/app/mcp/tools/ap-add-step.ts)
- [packages/server/api/src/app/mcp/tools/ap-build-flow.ts](packages/server/api/src/app/mcp/tools/ap-build-flow.ts)
- [packages/server/api/src/app/mcp/tools/ap-change-flow-status.ts](packages/server/api/src/app/mcp/tools/ap-change-flow-status.ts)
- [packages/server/api/src/app/mcp/tools/ap-create-flow.ts](packages/server/api/src/app/mcp/tools/ap-create-flow.ts)
- [packages/server/api/src/app/mcp/tools/ap-delete-branch.ts](packages/server/api/src/app/mcp/tools/ap-delete-branch.ts)
- [packages/server/api/src/app/mcp/tools/ap-delete-step.ts](packages/server/api/src/app/mcp/tools/ap-delete-step.ts)
- [packages/server/api/src/app/mcp/tools/ap-flow-structure.ts](packages/server/api/src/app/mcp/tools/ap-flow-structure.ts)
- [packages/server/api/src/app/mcp/tools/ap-get-piece-props.ts](packages/server/api/src/app/mcp/tools/ap-get-piece-props.ts)
- [packages/server/api/src/app/mcp/tools/ap-get-run.ts](packages/server/api/src/app/mcp/tools/ap-get-run.ts)
- [packages/server/api/src/app/mcp/tools/ap-list-connections.ts](packages/server/api/src/app/mcp/tools/ap-list-connections.ts)
- [packages/server/api/src/app/mcp/tools/ap-list-flows.ts](packages/server/api/src/app/mcp/tools/ap-list-flows.ts)
- [packages/server/api/src/app/mcp/tools/ap-list-runs.ts](packages/server/api/src/app/mcp/tools/ap-list-runs.ts)
- [packages/server/api/src/app/mcp/tools/ap-lock-and-publish.ts](packages/server/api/src/app/mcp/tools/ap-lock-and-publish.ts)
- [packages/server/api/src/app/mcp/tools/ap-manage-notes.ts](packages/server/api/src/app/mcp/tools/ap-manage-notes.ts)
- [packages/server/api/src/app/mcp/tools/ap-rename-flow.ts](packages/server/api/src/app/mcp/tools/ap-rename-flow.ts)
- [packages/server/api/src/app/mcp/tools/ap-resolve-property-chain.ts](packages/server/api/src/app/mcp/tools/ap-resolve-property-chain.ts)
- [packages/server/api/src/app/mcp/tools/ap-resolve-property-options.ts](packages/server/api/src/app/mcp/tools/ap-resolve-property-options.ts)
- [packages/server/api/src/app/mcp/tools/ap-retry-run.ts](packages/server/api/src/app/mcp/tools/ap-retry-run.ts)
- [packages/server/api/src/app/mcp/tools/ap-run-action.ts](packages/server/api/src/app/mcp/tools/ap-run-action.ts)
- [packages/server/api/src/app/mcp/tools/ap-test-flow.ts](packages/server/api/src/app/mcp/tools/ap-test-flow.ts)
- [packages/server/api/src/app/mcp/tools/ap-test-step.ts](packages/server/api/src/app/mcp/tools/ap-test-step.ts)
- [packages/server/api/src/app/mcp/tools/ap-update-branch.ts](packages/server/api/src/app/mcp/tools/ap-update-branch.ts)
- [packages/server/api/src/app/mcp/tools/ap-update-step.ts](packages/server/api/src/app/mcp/tools/ap-update-step.ts)
- [packages/server/api/src/app/mcp/tools/ap-update-trigger.ts](packages/server/api/src/app/mcp/tools/ap-update-trigger.ts)
- [packages/server/api/src/app/mcp/tools/flow-run-utils.ts](packages/server/api/src/app/mcp/tools/flow-run-utils.ts)
- [packages/server/api/src/app/mcp/tools/flow-validation.ts](packages/server/api/src/app/mcp/tools/flow-validation.ts)
- [packages/server/api/src/app/mcp/tools/index.ts](packages/server/api/src/app/mcp/tools/index.ts)
- [packages/server/api/src/app/mcp/tools/mcp-utils.ts](packages/server/api/src/app/mcp/tools/mcp-utils.ts)
- [packages/server/api/test/helpers/mcp-oauth.ts](packages/server/api/test/helpers/mcp-oauth.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-tools.test.ts](packages/server/api/test/integration/ce/mcp/mcp-tools.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts)
- [packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts](packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts)
- [packages/server/api/test/unit/app/mcp/flow-validation.test.ts](packages/server/api/test/unit/app/mcp/flow-validation.test.ts)
- [packages/server/api/test/unit/app/mcp/mcp-utils.test.ts](packages/server/api/test/unit/app/mcp/mcp-utils.test.ts)
- [packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts](packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts)
- [packages/web/src/app/components/project-settings/mcp-server/index.tsx](packages/web/src/app/components/project-settings/mcp-server/index.tsx)
- [packages/web/src/app/components/project-settings/mcp-server/utils/mcp-tools-metadata.ts](packages/web/src/app/components/project-settings/mcp-server/utils/mcp-tools-metadata.ts)
- [packages/web/src/app/routes/mcp-authorize/index.tsx](packages/web/src/app/routes/mcp-authorize/index.tsx)
- [packages/web/src/app/routes/platform/setup/mcp/index.tsx](packages/web/src/app/routes/platform/setup/mcp/index.tsx)
- [packages/web/src/features/authentication/components/verify-email.tsx](packages/web/src/features/authentication/components/verify-email.tsx)
- [packages/web/src/features/chat/lib/tool-icons.ts](packages/web/src/features/chat/lib/tool-icons.ts)
- [packages/web/src/lib/navigation-utils.tsx](packages/web/src/lib/navigation-utils.tsx)
- [packages/web/vite.config.mts](packages/web/vite.config.mts)

</details>



The purpose of this page is to document the technical architecture of the Model Context Protocol (MCP) server within Activepieces. This includes per-project MCP server configuration, `mcp-server-builder`, the OAuth PKCE/authorize/token authentication flow, the classification of locked versus controllable tools, and the implementation of the `ap-*` flow-building and management tool suite (`ap-add-step`, `ap-build-flow`, `ap-update-record`, etc.).

---

## 1. Per-Project MCP Server Architecture and Setup

Activepieces exposes projects as MCP servers so that external AI clients (Claude Desktop, Cursor, Claude Code, Windsurf) can read and manipulate flows, connections, tables, and runs via a typed tool interface. Each project maintains a single `McpServer` database entity (`[packages/server/api/src/app/mcp/mcp-entity.ts]()-`).

The server lifecycle and configuration are managed by `mcpServerService` (`[packages/server/api/src/app/mcp/mcp-service.ts]:11-85`), which handles:
- **Project-Scoped Records**: Automatically creating or fetching the project MCP configuration (`getByProjectId`), including a 72-character bearer token (`token`) and a list of `disabledTools`.
- **Platform-Level Disabled Tools**: Resolving platform-wide tool restrictions (`listPlatformDisabledTools`).
- **Token Rotation**: Generating new bearer tokens (`rotateToken`).

Fastify endpoints are exposed via `mcpServerController` (`[packages/server/api/src/app/mcp/mcp-server-controller.ts]:14-57`), securing routes with project permissions (`Permission.READ_MCP` and `Permission.WRITE_MCP`).

### Diagram: MCP Server Setup and Request Handling Flow

```mermaid
graph TD
    Client["AIClientRequest"] -->|HTTPPOST/mcp| FastifyRoute["server.ts"]
    FastifyRoute -->|VerifyBearerToken| AuthCheck["mcpOAuthTokenService"]
    AuthCheck -->|ValidToken| ServerBuilder["mcpServerService.buildServer"]
    ServerBuilder -->|LoadMcpEntity| McpRepo["mcpServerRepository"]
    ServerBuilder -->|LoadFlows| FlowService["flowService.list"]
    ServerBuilder -->|BuildRegistry| ToolRegistry["activepiecesTools"]
    ToolRegistry -->|ExecuteTool| ToolExecution["McpToolDefinition.execute"]
```

Sources: `[packages/server/api/src/app/mcp/mcp-service.ts:1-120]()`, `[packages/server/api/src/app/mcp/mcp-server-controller.ts:1-67]()`

---

## 2. Server Building and Tool Registration

The core runtime orchestration of the MCP server resides in `buildMcpServer` (`[packages/server/api/src/app/mcp/mcp-server-builder.ts]:41-100`). This function instantiates the `@modelcontextprotocol/sdk` `McpServer` instance, embeds system instructions (`MCP_SERVER_INSTRUCTIONS`), resolves call billing (`mcpUsageTracker`), and registers tools based on project or platform context.

The available tool definitions are returned by `activepiecesTools` (`[packages/server/api/src/app/mcp/tools/index.ts]:119-168`), which gathers static tools, dynamic tool-search integrations, and project-scoped actions.

### Diagram: Natural Language Space to Code Entity Space (Tool Resolution)

```mermaid
graph TD
    NLS["NaturalLanguageRequest: 'Create a Slack flow'"] -->|QueryMCP| MCPClient["McpServerSDK"]
    MCPClient -->|InvokeTool: ap_build_flow| ToolCode["apBuildFlowTool"]
    ToolCode -->|ValidateInput| ZodSchema["buildFlowInputSchema"]
    ZodSchema -->|MutateDatabase| FlowService["flowService.update"]
    FlowService -->|ExecuteEngine| EngineRuntime["IsolatedVM / Worker"]
```

Sources: `[packages/server/api/src/app/mcp/mcp-server-builder.ts:41-100]()`, `[packages/server/api/src/app/mcp/tools/index.ts:1-167]()`

---

## 3. OAuth PKCE, Authorization, and Token Flow

Activepieces MCP authentication relies on an OAuth 2.0 implementation with PKCE support, managed via dedicated controllers and token services (`[packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts]()`).

- **Authorization Request**: Initiated at the authorization endpoint (`[packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts]()`), verifying client identity and rendering the user consent screen (`[packages/web/src/app/routes/mcp-authorize/index.tsx]()`).
- **Token Exchange & Issuance**: Handled by `mcpOAuthTokenService` (`[packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts]()`), issuing JWT access tokens with audience `JwtAudience.MCP_OAUTH_ACCESS`.
- **Revocation**: Maintained via Redis revocation keys (`mcp_oauth:revoked_grant:<grantId>`) checked on every incoming request.

### Diagram: OAuth Authorization and Token Grant Flow

```mermaid
sequenceDiagram
    participant AIClient as AIClient
    participant AuthController as mcpOAuthAuthorizeController
    participant ConsentUI as McpAuthorizePage
    participant TokenService as mcpOAuthTokenService
    
    AIClient->>AuthController: GET /v1/mcp-oauth/authorize (PKCE)
    AuthController->>ConsentUI: Render Grant Consent Screen
    ConsentUI->>AuthController: POST /v1/mcp-oauth/approve
    AuthController->>TokenService: Issue Authorization Code / Access Token
    TokenService-->>AIClient: Return Bearer Access Token
```

Sources: `[packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts:1-150]()`, `[packages/web/src/app/routes/mcp-authorize/index.tsx:1-100]()`

---

## 4. Tool Classification: Locked vs Controllable vs Dynamic Tools

Activepieces categorizes MCP tools into three distinct tiers to balance security, discoverability, and AI agent autonomy (`[packages/server/api/src/app/mcp/tools/index.ts]:56-118`):

| Tool Tier | Description | Examples | Configurability |
| :--- | :--- | :--- | :--- |
| **Locked Tools** | Read-only discovery and schema inspection tools. Always enabled when MCP is active. | `ap_list_flows`, `ap_flow_structure`, `ap_get_piece_props`, `ap_list_connections` | Cannot be disabled. |
| **Controllable Tools** | Write and execution tools capable of modifying flows, tables, and runs. | `ap_build_flow`, `ap_add_step`, `ap_update_step`, `ap_insert_records` | Can be toggled per-project via `disabledTools` in `McpServer`. |
| **Dynamic Flow Tools** | Custom tools exposed by individual flows using the `@activepieces/piece-mcp` trigger. | `{toolName}_{flowId[0..4]}` | Enabled automatically when a flow with an MCP trigger is published in `LOCKED` state. |

Sources: `[packages/server/api/src/app/mcp/tools/index.ts:56-118]`, `[packages/web/src/app/components/project-settings/mcp-server/utils/mcp-tools-metadata.ts:1-215]()`

---

## 5. Flow-Building and Management Tools (`ap-*`)

The `ap-*` tools provide granular or atomic operations for constructing and modifying Activepieces workflows programmatically.

### Key Flow-Building Tools

- **`ap_build_flow`**: Creates a complete flow (trigger and steps) in a single transactional operation (`[packages/server/api/src/app/mcp/tools/ap-build-flow.ts]()`).
- **`ap_add_step`**: Appends a new step (piece, code, or loop) into an existing flow structure at a specified location (`[packages/server/api/src/app/mcp/tools/ap-add-step.ts]()`).
- **`ap_update_step`**: Modifies existing step configurations, input payloads, source code (for code steps), or authentication bindings (`[packages/server/api/src/app/mcp/tools/ap-update-step.ts]:1-109`).
- **`ap_update_record` / `ap_insert_records`**: Interacts directly with the built-in Activepieces Tables data storage layer.

### Utility & Reference Resolution (`mcp-utils.ts`)

`mcpUtils` (`[packages/server/api/src/app/mcp/tools/mcp-utils.ts]:1-143`) provides core validation and transformation routines:
- **Reference Rewriting**: Normalizes mustache variable interpolations (`{{stepName['output'].field}}`).
- **Prop Diagnosis**: Diagnoses missing required inputs (`diagnosePieceProps`) and resolves dynamic property chains and dropdown options.
- **Error Sanitization**: Sanitizes internal sandbox paths (`sanitizeErrorMessage`) before returning error payloads to external MCP clients.

### Diagram: Natural Language Space to Code Entity Space (Step Update Flow)

```mermaid
graph TD
    NLInput["AIClient: 'Update step_1 input'"] -->|InvokeTool| UpdateTool["apUpdateStepTool"]
    UpdateTool -->|ValidateAuth| McpUtilsAuth["mcpUtils.validateAuth"]
    UpdateTool -->|RewriteRefs| McpUtilsRewriter["mcpUtils.rewriteAllReferences"]
    UpdateTool -->|FetchFlow| FlowService["flowService.getOnePopulated"]
    FlowService -->|ApplyOperation| FlowOps["flowOperations.apply"]
    FlowOps -->|PersistDraft| FlowRepo["FlowVersionRepository"]
```

Sources: `[packages/server/api/src/app/mcp/tools/ap-update-step.ts:1-109]`, `[packages/server/api/src/app/mcp/tools/mcp-utils.ts:1-143]()`

---

