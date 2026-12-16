<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · extra page Tool Execution and Scheduling · fetched 2026-11-13 -->

# Tool Execution and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/2026-10-21-loopback-port-origin-wildcard.md](docs/design/2026-10-21-loopback-port-origin-wildcard.md)
- [docs/design/2026-10-21-loopback-port-origin-wildcard.zh-CN.md](docs/design/2026-10-21-loopback-port-origin-wildcard.zh-CN.md)
- [packages/acp-bridge/src/bridge.test.ts](packages/acp-bridge/src/bridge.test.ts)
- [packages/acp-bridge/src/bridge.ts](packages/acp-bridge/src/bridge.ts)
- [packages/acp-bridge/src/bridgeTypes.ts](packages/acp-bridge/src/bridgeTypes.ts)
- [packages/acp-bridge/src/status.ts](packages/acp-bridge/src/status.ts)
- [packages/cli/src/acp-integration/acpAgent.test.ts](packages/cli/src/acp-integration/acpAgent.test.ts)
- [packages/cli/src/acp-integration/acpAgent.ts](packages/cli/src/acp-integration/acpAgent.ts)
- [packages/cli/src/acp-integration/session/Session.test.ts](packages/cli/src/acp-integration/session/Session.test.ts)
- [packages/cli/src/acp-integration/session/Session.ts](packages/cli/src/acp-integration/session/Session.ts)
- [packages/cli/src/nonInteractiveCli.test.ts](packages/cli/src/nonInteractiveCli.test.ts)
- [packages/cli/src/nonInteractiveCli.ts](packages/cli/src/nonInteractiveCli.ts)
- [packages/cli/src/serve/acp-http/dispatch.ts](packages/cli/src/serve/acp-http/dispatch.ts)
- [packages/cli/src/serve/acp-http/index.ts](packages/cli/src/serve/acp-http/index.ts)
- [packages/cli/src/serve/acp-http/transport.test.ts](packages/cli/src/serve/acp-http/transport.test.ts)
- [packages/cli/src/serve/auth.test.ts](packages/cli/src/serve/auth.test.ts)
- [packages/cli/src/serve/auth.ts](packages/cli/src/serve/auth.ts)
- [packages/cli/src/serve/multi-workspace-sessions.test.ts](packages/cli/src/serve/multi-workspace-sessions.test.ts)
- [packages/cli/src/serve/routes/session.ts](packages/cli/src/serve/routes/session.ts)
- [packages/cli/src/services/prompt-processors/shellProcessor.test.ts](packages/cli/src/services/prompt-processors/shellProcessor.test.ts)
- [packages/cli/src/services/prompt-processors/shellProcessor.ts](packages/cli/src/services/prompt-processors/shellProcessor.ts)
- [packages/cli/src/ui/components/PermissionsDialog.tsx](packages/cli/src/ui/components/PermissionsDialog.tsx)
- [packages/cli/src/ui/hooks/useReactToolScheduler.test.tsx](packages/cli/src/ui/hooks/useReactToolScheduler.test.tsx)
- [packages/cli/src/ui/hooks/useReactToolScheduler.ts](packages/cli/src/ui/hooks/useReactToolScheduler.ts)
- [packages/cli/src/ui/hooks/useToolScheduler.test.ts](packages/cli/src/ui/hooks/useToolScheduler.test.ts)
- [packages/core/src/core/coreToolScheduler.test.ts](packages/core/src/core/coreToolScheduler.test.ts)
- [packages/core/src/core/coreToolScheduler.ts](packages/core/src/core/coreToolScheduler.ts)
- [packages/core/src/core/nonInteractiveToolExecutor.test.ts](packages/core/src/core/nonInteractiveToolExecutor.test.ts)
- [packages/core/src/core/nonInteractiveToolExecutor.ts](packages/core/src/core/nonInteractiveToolExecutor.ts)
- [packages/core/src/core/permission-helpers.test.ts](packages/core/src/core/permission-helpers.test.ts)
- [packages/core/src/core/permission-helpers.ts](packages/core/src/core/permission-helpers.ts)
- [packages/core/src/core/permissionFlow.test.ts](packages/core/src/core/permissionFlow.test.ts)
- [packages/core/src/core/permissionFlow.ts](packages/core/src/core/permissionFlow.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/permissions/permission-manager.test.ts](packages/core/src/permissions/permission-manager.test.ts)
- [packages/core/src/permissions/permission-manager.ts](packages/core/src/permissions/permission-manager.ts)
- [packages/core/src/permissions/rule-parser.ts](packages/core/src/permissions/rule-parser.ts)
- [packages/core/src/permissions/shell-semantics.test.ts](packages/core/src/permissions/shell-semantics.test.ts)
- [packages/core/src/permissions/shell-semantics.ts](packages/core/src/permissions/shell-semantics.ts)
- [packages/core/src/permissions/types.ts](packages/core/src/permissions/types.ts)
- [packages/core/src/telemetry/uiTelemetry.test.ts](packages/core/src/telemetry/uiTelemetry.test.ts)
- [packages/core/src/telemetry/uiTelemetry.ts](packages/core/src/telemetry/uiTelemetry.ts)
- [packages/core/src/tools/tools.ts](packages/core/src/tools/tools.ts)
- [packages/core/src/utils/shell-utils.test.ts](packages/core/src/utils/shell-utils.test.ts)
- [packages/core/src/utils/shell-utils.ts](packages/core/src/utils/shell-utils.ts)

</details>



This page documents the `CoreToolScheduler` and the associated tool execution lifecycle in `qwen-code`. It covers how tool calls are validated, scheduled, confirmed by the user, and executed either interactively via React hooks or non-interactively.

## Overview

The tool execution system is managed by the `CoreToolScheduler` class defined in `packages/core/src/core/coreToolScheduler.ts`. It acts as the central coordinator that transitions a tool call through its various lifecycle states. The scheduler handles the integration between the LLM's function call requests and the actual `ToolInvocation` logic, ensuring that permissions are checked and user confirmations are handled before any side effects occur.
Sources: [packages/core/src/core/coreToolScheduler.ts:209-210](), [packages/core/src/core/coreToolScheduler.ts:345-365]()

## Tool Call Lifecycle

Every tool call requested by the LLM moves through a set of defined statuses. The `CoreToolScheduler` manages these transitions, ensuring that a tool is never executed without meeting the required criteria (validation, permission, and approval).

### Lifecycle States

| Status | Description |
| :--- | :--- |
| `validating` | The scheduler is looking up the tool in the `ToolRegistry` and validating the arguments against the tool's schema. |
| `scheduled` | The tool call is valid and has been queued for execution. |
| `waiting` | The tool requires explicit user confirmation (e.g., a file edit or a shell command) or is waiting for a slot. |
| `executing` | The tool's `execute` method is currently running. For streaming tools, `liveOutput` is updated. |
| `success` | The tool finished successfully and produced a `ToolResult`. |
| `error` | The tool failed during validation or execution. |
| `cancelled` | The tool call was aborted by the user or the system. |

Title: Tool Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> "validating" : "ToolCallRequestInfo"
    "validating" --> "error" : "Validation Failed"
    "validating" --> "scheduled" : "Validation Success"
    "scheduled" --> "waiting" : "Permission Decision: 'ask'"
    "scheduled" --> "executing" : "Permission Decision: 'allow'"
    "waiting" --> "executing" : "ToolConfirmationOutcome.Proceed"
    "waiting" --> "cancelled" : "ToolConfirmationOutcome.Reject"
    "executing" --> "success" : "invocation.execute() completes"
    "executing" --> "error" : "invocation.execute() throws"
    "executing" --> "cancelled" : "AbortSignal triggered"
    "success" --> [*]
    "error" --> [*]
    "cancelled" --> [*]
```
Sources: [packages/core/src/core/coreToolScheduler.ts:400-450](), [packages/cli/src/ui/types.ts:47-55]()

## CoreToolScheduler Implementation

The `CoreToolScheduler` is the primary class responsible for the tool lifecycle. It is initialized with handlers for UI updates and completion events in `packages/core/src/core/coreToolScheduler.ts`.

### Key Functions

*   **`schedule(requests, signal)`**: The entry point for one or more tool calls. It initiates the validation and scheduling process. [packages/core/src/core/coreToolScheduler.ts:413-435]()
*   **`processQueue()`**: An internal loop that manages transitions. It evaluates permissions using `evaluatePermissionFlow` and determines if a `WaitingToolCall` needs to be created. [packages/core/src/core/coreToolScheduler.ts:474-510]()
*   **`executeCall(toolCall, signal)`**: Calls the `invocation.execute()` method. It handles output streaming via the `outputUpdateHandler`. [packages/core/src/core/coreToolScheduler.ts:634-680]()

### Permission, Approval Mode, and Rule Parsing

The scheduler integrates with the permission system defined in `packages/core/src/permissions/` to evaluate rules and determine the `ApprovalMode` [packages/core/src/core/permissionFlow.ts:62-67]():
*   **`ApprovalMode.YOLO`**: Skips all confirmations and executes directly. [packages/core/src/config/config.ts:46]()
*   **`ApprovalMode.PLAN`**: Generates a structured plan before execution, requiring user review of individual steps. [packages/core/src/core/coreToolScheduler.ts:110-112]()
*   **`ToolConfirmationOutcome`**: Represents the user's decision (`ProceedOnce`, `ProceedAlways`, `Cancel`, `ModifyWithEditor`). [packages/core/src/core/coreToolScheduler.ts:50-51]()
*   **Rule Parsing**: `resolveToolName` and permission manager rules parse incoming tool arguments against workspace policy lists to decide whether a tool call can be auto-approved or requires prompting. [packages/core/src/permissions/rule-parser.ts:1-50]()

Sources: [packages/core/src/core/coreToolScheduler.ts:97-126](), [packages/core/src/core/permissionFlow.ts:62-67](), [packages/core/src/permissions/rule-parser.ts:1-50]()

## UI Integration: useReactToolScheduler

For the interactive terminal UI, `useReactToolScheduler` wraps the `CoreToolScheduler` in a React-friendly hook (`packages/cli/src/ui/hooks/useReactToolScheduler.ts`). It maintains the `toolCallsForDisplay` state, which drives the rendering of tool progress and confirmation dialogs.

Title: Bridging LLM Requests to UI Components
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        LLM["LLM Function Call Request (ToolCallRequestInfo)"]
    end

    subgraph "Code Entity Space (React UI)"
        Hook["useReactToolScheduler (packages/cli/src/ui/hooks/useReactToolScheduler.ts)"]
        State["toolCallsForDisplay (TrackedToolCall[])"]
        Disp["mapToDisplay (packages/cli/src/ui/hooks/useReactToolScheduler.ts)"]
    end

    subgraph "Core Execution"
        Scheduler["CoreToolScheduler (packages/core/src/core/coreToolScheduler.ts)"]
        Registry["ToolRegistry (packages/core/src/tools/tool-registry.ts)"]
        Invoc["ToolInvocation (packages/core/src/tools/tools.ts)"]
    end

    LLM --> Hook
    Hook --> Scheduler
    Scheduler -- "onToolCallsUpdate" --> Disp
    Disp --> State
    Scheduler --> Registry
    Registry --> Invoc
```
Sources: [packages/cli/src/ui/hooks/useReactToolScheduler.ts:102-132](), [packages/cli/src/ui/hooks/useGeminiStream.ts:111-118]()

## Non-Interactive Executor

For headless operations (e.g., `--prompt` flag or script execution), `qwen-code` uses `executeToolCall` in `packages/core/src/core/nonInteractiveToolExecutor.ts`. This utility instantiates a non-interactive executor context, bypassing interactive approval prompts while enforcing automated permission defaults, and runs a `CoreToolScheduler` instance to complete the requested tool invocation.

Title: Non-Interactive Execution Path
```mermaid
graph LR
    subgraph "Non-Interactive Flow"
        NICLI["nonInteractiveCli.ts"]
        Executor["executeToolCall (packages/core/src/core/nonInteractiveToolExecutor.ts)"]
        Scheduler["CoreToolScheduler (packages/core/src/core/coreToolScheduler.ts)"]
        Result["ToolCallResponseInfo"]
    end

    NICLI -- "Tool Request" --> Executor
    Executor -- "Instantiate" --> Scheduler
    Scheduler -- "Run to completion" --> Result
    Result -- "Return Response" --> NICLI
```
Sources: [packages/core/src/core/nonInteractiveToolExecutor.ts:28-52](), [packages/cli/src/nonInteractiveCli.ts:30-50]()

## Output Handling and Truncation

The scheduler manages how tool results are formatted for the LLM, including safety measures for large outputs handled by `packages/core/src/tools/truncation.ts`.

1.  **Truncation**: If a tool's output exceeds token or line thresholds, the scheduler uses `truncateToolOutput` or `persistAndTruncateToolResult` to prune or persist the result before sending it back to the LLM. [packages/core/src/core/coreToolScheduler.ts:42-43](), [packages/core/src/tools/truncation.ts:41-48]()
2.  **Output Limits**: `TOOL_OUTPUT_TRUNCATED_PREFIX` is prepended to truncated results to inform the LLM that the data is incomplete. [packages/core/src/core/coreToolScheduler.ts:740-755](), [packages/core/src/tools/truncation.ts:70-76]()

Sources: [packages/core/src/tools/truncation.ts:41-48](), [packages/core/src/core/coreToolScheduler.ts:740-755]()

## Telemetry and Tracing

Tool execution is instrumented using OpenTelemetry. The scheduler tracks various execution states and failure modes via specific span attributes and loggers:

*   **`logToolResultSize`**: Records token or character metrics via `ToolResultSizeEvent`. [packages/core/src/core/coreToolScheduler.ts:7-8]()
*   **`TOOL_FAILURE_KIND_PERMISSION_DENIED`**: Used when a tool is blocked by the permission system. [packages/core/src/core/coreToolScheduler.ts:158-171]()
*   **`TOOL_FAILURE_KIND_CANCELLED`**: Used when a user rejects a confirmation prompt. [packages/core/src/core/coreToolScheduler.ts:158-171]()
*   **`TOOL_FAILURE_KIND_TOOL_ERROR`**: Standard execution failure. [packages/core/src/core/coreToolScheduler.ts:158-171]()

Sources: [packages/core/src/core/coreToolScheduler.ts:7-14](), [packages/core/src/core/coreToolScheduler.ts:158-171]()

---

