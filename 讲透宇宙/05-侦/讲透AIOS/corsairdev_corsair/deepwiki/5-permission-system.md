<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 5 Permission System · fetched 2026-11-16 -->

# Permission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/docs.json](docs/docs.json)
- [docs/plugins/workable/api.mdx](docs/plugins/workable/api.mdx)
- [docs/plugins/workable/database.mdx](docs/plugins/workable/database.mdx)
- [docs/plugins/workable/overview.mdx](docs/plugins/workable/overview.mdx)
- [packages/corsair/core.ts](packages/corsair/core.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Corsair permission system provides a human-in-the-loop safety layer for AI agents. It gates endpoint execution based on risk levels and user-defined policies, allowing sensitive actions (like deleting a repository or sending an email) to be held for manual approval.

The system is built around a **Permission Matrix** that maps `PermissionMode` to `EndpointRiskLevel`, resulting in a `PermissionPolicy` (allow, deny, or require approval).

### System Overview

When an endpoint is called through a bound Corsair client, it passes through `bindEndpointsRecursively()` where `enforcePermission()` is evaluated [packages/corsair/core/endpoints/bind.ts:87-162](). If the policy resolves to `require_approval`, the execution is suspended, and a record is created in the database [packages/corsair/core/endpoints/bind.ts:32-38]().

#### Natural Language to Code Entity Permission Flow

The following diagram bridges natural language inputs from AI agents to the internal execution and permission evaluation functions in the codebase.

**Natural Language to Permission Enforcement Flow**
```mermaid
graph TD
    User["UserRequest('Delete repo')"] --> Agent["LLMAgent(OpenAI/Anthropic)"]
    Agent --> ToolCall["MCPToolCall(github.repositories.delete)"]
    ToolCall --> BoundFn["BoundEndpointFn(packages/corsair/core/endpoints/bind.ts)"]
    
    subgraph "Permission Guard Evaluation"
        BoundFn --> Enforce["enforcePermission(packages/corsair/core/permissions/index.ts)"]
        Enforce --> Eval["evaluatePermission(packages/corsair/core/permissions/index.ts)"]
        Eval --> Policy{"PermissionPolicy"}
    end

    Policy -- "allow" --> Execute["ExecutePluginAPI"]
    Policy -- "deny" --> Error["ThrowPermissionRequiredError"]
    Policy -- "require_approval" --> Queue["PersistToCorsairPermissionsTable"]
    
    Queue --> Blocked["ReturnPendingStatusAndReviewURL"]
    Blocked --> UserReview["UserApprovesViaUI"]
```
**Sources:** [packages/corsair/core/endpoints/bind.ts:87-162](), [packages/corsair/core/permissions/index.ts:1-50]()

---

### Core Components

#### 1. Permission Matrix & Risk Levels
Every endpoint in a plugin is assigned an `EndpointRiskLevel` (`read`, `write`, or `destructive`) [packages/corsair/core/plugins/index.ts:37-41](). The `PermissionMode` configured at the plugin or global level determines the default behavior for these risks.

| Mode | Read | Write | Destructive |
| :--- | :--- | :--- | :--- |
| `open` | allow | allow | allow |
| `cautious` | allow | allow | require_approval |
| `strict` | allow | require_approval | deny |
| `readonly` | allow | deny | deny |

**Sources:** [packages/corsair/core/plugins/index.ts:37-53]()

#### 2. Permission Policy Overrides
Developers can override the matrix for specific endpoints using dot-notation paths in plugin configuration [packages/corsair/core/plugins/index.ts:117-132]().

For details on evaluation logic, `runWithMode` / `runReadonly` scopes, and per-endpoint overrides, see **[Permission Modes & Policy Evaluation](#5.1)**.

#### 3. The Approval Queue & State Machine
The database tracks pending permissions through a strict lifecycle. A permission request moves through several statuses: `pending` → `approved` → `executing` → `completed`.

**Permission State Machine and Code Entities**
```mermaid
stateDiagram-v2
    [*] --> pending: enforcePermission() returns 'require_approval'
    pending --> approved: Human signs off via UI / Hub
    pending --> expired: parseDurationMs() timeout reached
    pending --> denied: Human rejects request
    approved --> executing: executePermission() resumed
    executing --> completed: API call success
    executing --> failed: API call error
```
**Sources:** [packages/corsair/core/endpoints/bind.ts:32-38](), [packages/corsair/index.ts:105-106]()

#### 4. Execution & Resumption
Once a human approves a request, `executePermission()` [packages/corsair/index.ts:105-106]() resumes the operation, resolving arguments, switching to the correct tenant context, and invoking the underlying plugin endpoint.

For details on the approval table schema, timeout handling, message formatting, and UI snippets, see **[Approval Queue, Messages & UI Snippets](#5.2)**.

---

### Integration with MCP
The permission system integrates directly with Model Context Protocol (MCP) tool execution. When an action requires manual review, the agent receives an structured error or pending payload with a review link.

**Sources:** [packages/corsair/core/endpoints/bind.ts:32-38](), [packages/corsair/core/permissions/index.ts:1-40]()

### Related Pages
- **[Permission Modes & Policy Evaluation](#5.1)** — Detailed coverage of `PERMISSION_MATRIX`, async-local scopes (`runWithMode`, `runReadonly`), and override rules.
- **[Approval Queue, Messages & UI Snippets](#5.2)** — Detailed review of `corsair_permissions`, lifecycle transitions, timeouts, and UI approval snippets.

---

