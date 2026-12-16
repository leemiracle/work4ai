<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · extra page Claude SDK Adapter Package · fetched 2026-12-14 -->

# Claude SDK Adapter Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agentdaemon/proto/inbound.go](internal/agentdaemon/proto/inbound.go)
- [packages/claude-sdk-adapter/src/adapter.ts](packages/claude-sdk-adapter/src/adapter.ts)
- [packages/claude-sdk-adapter/src/function_bridge.ts](packages/claude-sdk-adapter/src/function_bridge.ts)
- [packages/claude-sdk-adapter/src/mcp.ts](packages/claude-sdk-adapter/src/mcp.ts)
- [packages/claude-sdk-adapter/src/request.ts](packages/claude-sdk-adapter/src/request.ts)
- [packages/claude-sdk-adapter/src/runtime_check.ts](packages/claude-sdk-adapter/src/runtime_check.ts)
- [packages/claude-sdk-adapter/src/workspace.ts](packages/claude-sdk-adapter/src/workspace.ts)
- [packages/claude-sdk-adapter/tests/executor.test.mjs](packages/claude-sdk-adapter/tests/executor.test.mjs)
- [packages/claude-sdk-adapter/tests/function_bridge.test.mjs](packages/claude-sdk-adapter/tests/function_bridge.test.mjs)
- [packages/claude-sdk-adapter/tests/mcp_workspace.test.mjs](packages/claude-sdk-adapter/tests/mcp_workspace.test.mjs)
- [packages/claude-sdk-adapter/tests/workspace.test.mjs](packages/claude-sdk-adapter/tests/workspace.test.mjs)
- [packages/claude-sdk-adapter/tests/workspace_skill_alias.test.mjs](packages/claude-sdk-adapter/tests/workspace_skill_alias.test.mjs)
- [scripts/check-claude-sdk-runtime.mjs](scripts/check-claude-sdk-runtime.mjs)

</details>



The `claude-sdk-adapter` package (`packages/claude-sdk-adapter`) provides the bridge between the OpenAgentCore runtime daemon and the Anthropic Claude Agent SDK. Its primary purpose is to translate OpenAgentCore's internal `ExecutorPrepare` and `Start` requests into the format expected by the Claude SDK, manage the execution environment, handle tool calls (including functions and Model Context Protocol (MCP) servers), and stream events back to the daemon. It ensures a secure and isolated execution context for agent turns.

This package is crucial for enabling agents to interact with the Claude models and leverage their capabilities within the OpenAgentCore ecosystem. It handles workspace setup, environment variable management, function bridging, MCP integration, and runtime checks to ensure compatibility and security.

Sources:
- [packages/claude-sdk-adapter/src/adapter.ts]()
- [packages/claude-sdk-adapter/src/workspace.ts]()
- [packages/claude-sdk-adapter/src/request.ts]()

## Architecture and Data Flow

The `claude-sdk-adapter` acts as an intermediary, receiving requests from the OpenAgentCore daemon, configuring the Claude SDK environment, executing the agent's turn, and then translating the SDK's output back into OpenAgentCore's event format.

```mermaid
graph TD
    A[OpenAgentCore Daemon] -->|ExecutorPrepare / Start Request| B(packages/claude-sdk-adapter)
    B -->|Configure Workspace & Environment| C(Claude Agent SDK)
    B -->|Function Calls| D(FunctionBridge)
    B -->|MCP Tool Calls| E(MCPProfile)
    C -->|Agent Execution| F(Claude Model)
    F -->|Tool Use / Output| C
    D -->|Function Call Events| B
    E -->|MCP Events| B
    C -->|SDK Events (messages, usage, etc.)| B
    B -->|Translated Events| A
```
Diagram: Claude SDK Adapter Data Flow
Sources:
- [packages/claude-sdk-adapter/src/adapter.ts:40-49]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:25-28]()
- [packages/claude-sdk-adapter/src/mcp.ts:49-77]()

## Key Components

### `adapter.ts`: The Main Entry Point

The `adapter.ts` file contains the core logic for handling requests and orchestrating the Claude SDK execution. The `execute` function is the primary entry point, responsible for processing `Start`, `Prepare`, or `ExecutorPrepare` requests.

The `execute` function performs the following steps:
1.  **Request Parsing**: It receives a request object (`Start | Prepare | ExecutorPrepare`) and an `emit` function to send events back to the daemon.
2.  **Environment Setup**: It initializes various components like `FunctionBridge`, `Inputs`, `WorkspaceReads`, `WorkspaceDirectories`, and `ExecutorTurns`.
3.  **MCP and Workspace Configuration**: It creates `MCPProfile` and `WorkspaceProfile` instances based on the request, which encapsulate the environment and tool access rules.
4.  **Session Recovery**: If `require_history` or `resume` is specified, it attempts to recover a previous Claude SDK session.
5.  **Claude SDK Options**: It constructs the `Options` object for the Claude SDK `startup` and `query` calls, incorporating workspace settings, MCP servers, function definitions, and subagent configurations.
6.  **Execution Loop**: It calls `startup` and then `query` from the Claude SDK, iterating through the SDK's event stream.
7.  **Event Translation**: It translates Claude SDK events (e.g., `message_start`, `tool_code`, `tool_result`, `usage`) into OpenAgentCore's `Event` format and emits them.
8.  **Error Handling**: It catches and classifies errors, emitting `error` events with appropriate codes.
9.  **Resource Cleanup**: Ensures proper cleanup of resources, including closing inputs and asserting completion of function calls.

The `Event` type defines the various types of messages that the adapter can emit back to the daemon, including executor events, facts, workspace events, message events, function events, MCP events, command events, and usage reports. [packages/claude-sdk-adapter/src/adapter.ts:24-39]()

Sources:
- [packages/claude-sdk-adapter/src/adapter.ts:40-49]()
- [packages/claude-sdk-adapter/src/adapter.ts:50-51]()
- [packages/claude-sdk-adapter/src/adapter.ts:52-53]()
- [packages/claude-sdk-adapter/src/adapter.ts:54-67]()
- [packages/claude-sdk-adapter/src/adapter.ts:88-107]()
- [packages/claude-sdk-adapter/src/adapter.ts:111-112]()
- [packages/claude-sdk-adapter/src/adapter.ts:24-39]()

### `workspace.ts`: Workspace Management

The `workspace.ts` file defines the `Workspace` type and the `WorkspaceProfile` class, which manage the agent's execution environment and tool permissions.

The `Workspace` type specifies the configurable aspects of the agent's environment, including:
*   `tool_env`: Environment variables specific to tools.
*   `home`, `state`, `scratch`: Directories for the agent's home, state, and scratch space.
*   `env_names`: A list of environment variable names to be inherited from the host.
*   `skills`: Custom skills available to the agent.
*   `capability_root`: The root directory for capabilities.
*   `mcp`: Model Context Protocol server configurations.
*   `network_access`: Network access policy (`enabled`, `disabled`, `restricted`).
*   `allowed_domains`: List of domains allowed for network access.

The `parseWorkspace` function validates and parses the `Workspace` configuration from a raw input. [packages/claude-sdk-adapter/src/workspace.ts:43-61]()

The `WorkspaceProfile` class constructs the `Options` object for the Claude SDK, enforcing security and isolation:
*   **Environment Variables**: It carefully constructs the `env` object for the SDK, inheriting only explicitly allowed environment variables and setting fixed values for `HOME`, `TMPDIR`, and `CLAUDE_CONFIG_DIR` to ensure isolation. [packages/claude-sdk-adapter/src/workspace.ts:74-92]()
*   **Tool Inventory**: It defines the `tools` and `allowedTools` for the SDK, including native tools (`Bash`, `Read`, `Edit`), `ToolSearch`, `Skill` (if skills are present), and `Agent`/`SendMessage` (for subagents). [packages/claude-sdk-adapter/src/workspace.ts:95-97]()
*   **Permissions**: It implements the `canUseTool` callback to enforce tool usage policies, denying access to tools outside the defined profile or in unauthorized contexts. [packages/claude-sdk-adapter/src/workspace.ts:104]()
*   **Hooks**: It registers `PreToolUse` hooks for custom logic before tool execution. [packages/claude-sdk-adapter/src/workspace.ts:105]()
*   **Sandbox**: It explicitly disables the native SDK sandbox (`sandbox: { enabled: false }`) as OpenAgentCore provides its own sandboxing. [packages/claude-sdk-adapter/src/workspace.ts:103]()
*   **Verification**: The `verify` method checks that the tools and MCP servers reported by the native SDK match the expected inventory, preventing unexpected tool access. [packages/claude-sdk-adapter/src/workspace.ts:109-115]()

Sources:
- [packages/claude-sdk-adapter/src/workspace.ts:9-20]()
- [packages/claude-sdk-adapter/src/workspace.ts:43-61]()
- [packages/claude-sdk-adapter/src/workspace.ts:65-66]()
- [packages/claude-sdk-adapter/src/workspace.ts:74-92]()
- [packages/claude-sdk-adapter/src/workspace.ts:95-97]()
- [packages/claude-sdk-adapter/src/workspace.ts:103]()
- [packages/claude-sdk-adapter/src/workspace.ts:104]()
- [packages/claude-sdk-adapter/src/workspace.ts:105]()
- [packages/claude-sdk-adapter/src/workspace.ts:109-115]()
- [packages/claude-sdk-adapter/tests/workspace.test.mjs:53-71]()
- [packages/claude-sdk-adapter/tests/workspace.test.mjs:73-93]()

### `mcp.ts`: Model Context Protocol (MCP) Integration

The `mcp.ts` file handles the integration with Model Context Protocol (MCP) servers. The `MCPProfile` class manages the configuration and verification of MCP tools.

Key aspects include:
*   **`HTTPServer` and `StdioServer`**: Types defining HTTP and standard I/O based MCP server configurations. [packages/claude-sdk-adapter/src/mcp.ts:4-10]()
*   **`parseHTTPServers`**: Validates and parses HTTP MCP server declarations, including checks for valid URLs, allowed domains, and bearer token environment variable references. [packages/claude-sdk-adapter/src/mcp.ts:19-47]()
*   **`MCPProfile` Constructor**: Initializes the `MCPProfile` with declared MCP servers and function names. It constructs the `mcpServers` object for the Claude SDK, configuring `stdio` or `http` servers. It also manages `allowed` and `denied` tool lists. [packages/claude-sdk-adapter/src/mcp.ts:78-95]()
*   **`beforeTool` Hook**: Implements a `PreToolUse` hook to authorize MCP tool calls, ensuring they are part of the verified execution profile and belong to the current session. [packages/claude-sdk-adapter/src/mcp.ts:60-76]()
*   **`verify` Method**: Crucially, this method compares the tools and server statuses reported by the native Claude SDK with the expected declarations. It ensures that no undeclared or unauthorized MCP tools are available to the agent. It also handles the mapping of native tool names to their `ToolIdentity` (server and original name). [packages/claude-sdk-adapter/src/mcp.ts:98-132]()
*   **Bearer Token Handling**: For HTTP MCP servers, it supports referencing bearer tokens via environment variables (e.g., `OAC_RUNTIME_MCP_BEARER_...`), ensuring that sensitive values are not directly exposed in the configuration. [packages/claude-sdk-adapter/src/mcp.ts:86-87]()

Sources:
- [packages/claude-sdk-adapter/src/mcp.ts:4-10]()
- [packages/claude-sdk-adapter/src/mcp.ts:19-47]()
- [packages/claude-sdk-adapter/src/mcp.ts:49-58]()
- [packages/claude-sdk-adapter/src/mcp.ts:60-76]()
- [packages/claude-sdk-adapter/src/mcp.ts:78-95]()
- [packages/claude-sdk-adapter/src/mcp.ts:98-132]()
- [packages/claude-sdk-adapter/src/mcp.ts:86-87]()
- [packages/claude-sdk-adapter/tests/mcp_workspace.test.mjs:96-109]()

### `function_bridge.ts`: Function Bridging

The `function_bridge.ts` file provides the `FunctionBridge` class, which facilitates communication between the Claude SDK and OpenAgentCore for function calls.

*   **`invoke` Method**: When the Claude SDK calls a function, `invoke` is triggered. It emits a `function_call` event to the daemon, then waits for the daemon to provide a result. [packages/claude-sdk-adapter/src/function_bridge.ts:30-49]()
*   **`submit` Method**: The daemon sends function results back to the adapter via `submit`. This method parses the `FunctionResult` and resolves the pending promise for the corresponding function call. It includes validation for the result format and content, especially for image handling. [packages/claude-sdk-adapter/src/function_bridge.ts:51-73]()
*   **`consume` Method**: This method processes `SDKMessage` events from the Claude SDK. It looks for `tool_result` messages that correspond to previously invoked functions and, upon matching, emits a `function_applied` event to confirm the daemon's result was incorporated into the native history. [packages/claude-sdk-adapter/src/function_bridge.ts:75-98]()
*   **Cancellation and Completion**: It includes logic for canceling unanswered calls (`cancelUnanswered`) and asserting that all pending calls have been resolved (`assertComplete`). [packages/claude-sdk-adapter/src/function_bridge.ts:100-113]()

Sources:
- [packages/claude-sdk-adapter/src/function_bridge.ts:25-28]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:30-49]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:51-73]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:75-98]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:100-113]()
- [packages/claude-sdk-adapter/tests/function_bridge.test.mjs:12-36]()

### `runtime_check.ts` and `check-claude-sdk-runtime.mjs`: Runtime Checks and Pinned SDK Constraints

These files are critical for ensuring the integrity and compatibility of the Claude SDK adapter's runtime environment.

*   **`runtime_check.ts`**: This script performs a series of checks when the adapter is initialized:
    *   **Node.js Version**: Verifies that the Node.js version meets the minimum requirement (>= 20). [packages/claude-sdk-adapter/src/runtime_check.ts:11]()
    *   **Dependency Isolation**: Ensures that all dependencies are located within the adapter's root directory, preventing "dependency escaped" errors. [packages/claude-sdk-adapter/src/runtime_check.ts:12-17]()
    *   **Pinned SDK Versions**: Reads `package.json` files to confirm that the `@anthropic-ai/claude-agent-sdk` and `@modelcontextprotocol/sdk` versions match the pinned versions specified in the adapter's `package.json`. [packages/claude-sdk-adapter/src/runtime_check.ts:19-26]()
    *   **Native Binary Verification**: Locates and verifies the native Claude Code binary, checking its version and executability. [packages/claude-sdk-adapter/src/runtime_check.ts:27-42]()
    *   **Smoke Test**: Performs a basic smoke test by invoking the adapter's main entry point with an empty input to ensure it starts without immediate errors. [packages/claude-sdk-adapter/src/runtime_check.ts:43-46]()
    *   **Feature Reporting**: Reports `runtime_ready` with supported features (e.g., `executor_reuse`, `workspace_directory`, `mcp_http_tools`) and SDK versions. [packages/claude-sdk-adapter/src/runtime_check.ts:48]()

*   **`check-claude-sdk-runtime.mjs`**: This script is used during the build or deployment process to validate the exported runtime environment. It essentially runs the `runtime_check.ts` script and performs additional checks:
    *   **Symbolic Link Check**: Ensures no symbolic links escape the exported directory, which is a security and isolation concern. [scripts/check-claude-sdk-runtime.mjs:7-16]()
    *   **`pnpm-lock.yaml` Presence**: Verifies the presence of `pnpm-lock.yaml` to ensure deterministic dependency resolution. [scripts/check-claude-sdk-runtime.mjs:17]()
    *   **Probe Execution**: Executes the compiled `runtime_check.js` and `main.js` to get the runtime report and asserts its correctness. [scripts/check-claude-sdk-runtime.mjs:19-28]()

These checks are vital for maintaining a secure, predictable, and compatible execution environment for agents using the Claude SDK.

Sources:
- [packages/claude-sdk-adapter/src/runtime_check.ts:11]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:12-17]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:19-26]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:27-42]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:43-46]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:48]()
- [scripts/check-claude-sdk-runtime.mjs:7-16]()
- [scripts/check-claude-sdk-runtime.mjs:17]()
- [scripts/check-claude-sdk-runtime.mjs:19-28]()

## Runtime Checks and Constraints

The adapter enforces strict runtime checks and pins SDK constraints to ensure a stable and secure execution environment.

### Diagram: Runtime Check Flow

```mermaid
graph TD
    A[Build/Deployment Process] --> B(check-claude-sdk-runtime.mjs)
    B --> C{Check Symbolic Links Escaping?}
    C -- Yes --> D[Error: External Dependency]
    C -- No --> E{Check pnpm-lock.yaml?}
    E -- No --> D
    E -- Yes --> F(runtime_check.ts)
    F --> G{Node.js Version >= 20?}
    G -- No --> D
    G -- Yes --> H{Dependencies Isolated?}
    H -- No --> D
    H -- Yes --> I{SDK Versions Pinned?}
    I -- No --> D
    I -- Yes --> J{Native Claude Binary Valid & Executable?}
    J -- No --> D
    J -- Yes --> K{Smoke Test Adapter Entrypoint?}
    K -- No --> D
    K -- Yes --> L[Report Runtime Ready & Features]
    D --> M[Runtime Unavailable]
```
Diagram: Claude SDK Adapter Runtime Check Flow
Sources:
- [scripts/check-claude-sdk-runtime.mjs:7-16]()
- [scripts/check-claude-sdk-runtime.mjs:17]()
- [scripts/check-claude-sdk-runtime.mjs:19-28]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:11]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:12-17]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:19-26]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:27-42]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:43-46]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:48]()

### Pinned SDK Constraints

The `package.json` of the `claude-sdk-adapter` explicitly pins the versions of the Claude Agent SDK and Model Context Protocol SDK. This ensures that the adapter always uses a known and tested version of these critical dependencies, preventing unexpected behavior due to upstream changes.

For example, the `check-claude-sdk-runtime.mjs` script verifies that the installed SDK versions match the pinned versions in `package.json`. [scripts/check-claude-sdk-runtime.mjs:25-28]()

This strict versioning is a key part of OpenAgentCore's commitment to stability and reproducibility.

Sources:
- [scripts/check-claude-sdk-runtime.mjs:25-28]()

---

