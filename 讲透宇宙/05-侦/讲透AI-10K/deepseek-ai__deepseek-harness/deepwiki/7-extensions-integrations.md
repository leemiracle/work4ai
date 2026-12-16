<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/deepseek-harness · page 7 Extensions & Integrations · fetched 2026-11-19 -->

# Extensions & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/mcp-client/README.i18n.yaml](packages/mcp/mcp-client/README.i18n.yaml)
- [packages/mcp/mcp-client/README.md](packages/mcp/mcp-client/README.md)
- [packages/mcp/mcp-client/README.zh.md](packages/mcp/mcp-client/README.zh.md)
- [packages/mcp/mcp-client/package.json](packages/mcp/mcp-client/package.json)
- [packages/mcp/mcp-client/src/connection.ts](packages/mcp/mcp-client/src/connection.ts)
- [packages/mcp/mcp-client/src/diagnostic.ts](packages/mcp/mcp-client/src/diagnostic.ts)
- [packages/mcp/mcp-client/src/index.ts](packages/mcp/mcp-client/src/index.ts)
- [packages/mcp/mcp-client/src/probe.ts](packages/mcp/mcp-client/src/probe.ts)
- [packages/mcp/mcp-client/src/status.ts](packages/mcp/mcp-client/src/status.ts)
- [packages/mcp/mcp-client/src/tools.ts](packages/mcp/mcp-client/src/tools.ts)
- [packages/mcp/mcp-client/tests/apply.spec.ts](packages/mcp/mcp-client/tests/apply.spec.ts)
- [packages/mcp/mcp-client/tests/diagnostic.spec.ts](packages/mcp/mcp-client/tests/diagnostic.spec.ts)
- [packages/mcp/mcp-client/tests/fixture-server.ts](packages/mcp/mcp-client/tests/fixture-server.ts)
- [packages/mcp/mcp-client/tests/mcp-client.e2e.ts](packages/mcp/mcp-client/tests/mcp-client.e2e.ts)
- [packages/mcp/mcp-client/tests/mcp-client.spec.ts](packages/mcp/mcp-client/tests/mcp-client.spec.ts)
- [packages/mcp/mcp-client/tests/probe.spec.ts](packages/mcp/mcp-client/tests/probe.spec.ts)
- [packages/mcp/mcp-client/tests/reconnect.spec.ts](packages/mcp/mcp-client/tests/reconnect.spec.ts)
- [packages/mcp/mcp-client/tests/status.spec.ts](packages/mcp/mcp-client/tests/status.spec.ts)
- [packages/mcp/mcp-client/tsconfig.json](packages/mcp/mcp-client/tsconfig.json)

</details>



The DeepSeek Harness (DSH) architecture supports extensibility through optional extension packages and standardized protocols. This page provides a high-level overview of optional extension packages that bridge DSH with external tool ecosystems, automation clients, and high-level task management frameworks.

These extensions enable integration with external Model Context Protocol (MCP) servers, programmatic agent control via standard protocols, advanced goal and workflow management, Python bindings, LiveShare tunneling, and experimental desktop automation environments.

For details on specific subsystems, consult the child pages:
- [ACP Protocol & Agent Communication](#7.1) — The Agent Client Protocol (ACP) for external agent automation and subagent orchestration `[packages/acp/acp/src/index.ts:1-175]()`.
- [MCP Client, Hooks & Skills](#7.2) — The MCP client for tool bridging, pre-tool interception hooks, and instruction set loading `[packages/mcp/mcp-client/src/index.ts:1-14]()`.
- [Goals, Todos, Workflows & Web Tools](#7.3) — Goal domains, todo tracking, workflow background runs, and web fetch/search tools `[packages/acp/acp/src/index.ts:12-115]()`.
- [Python SDK & Runtime Distribution](#7.4) — The Python SDK client and single-file binary distribution `[packages/acp/acp/src/index.ts:1-175]()`.
- [Experimental Packages: Agent Teams, WebWorker Runtime & Inspector](#7.5) — Experimental agent teams, browser WebWorker runtimes, and diagnostic tools `[packages/acp/acp/src/index.ts:1-175]()`.
- [LiveShare: Session Sharing & Tunnel Protocol](#7.6) — Secure tunnel frames and sharing protocols for collaborative sessions `[packages/acp/acp/src/index.ts:1-175]()`.
- [Computer Use (CUA): Desktop Automation](#7.7) — Desktop automation subsystem including tool registration, accessibility workers, and permission panels `[packages/acp/acp/src/index.ts:1-175]()`.

---

## 7.1 ACP Protocol & Agent Communication

The Agent Client Protocol (ACP) plugin (`acp`) implements a JSON-RPC stdio server exposing DeepSeek Harness sessions to programmatic clients. This automation interface allows external controllers—such as test runners, subagents, or scripted automation clients—to drive persistent agents without relying on the browser UI.

Key components include:
- **Session Management:** Creation, listing, resuming, and closure of persistent agent sessions managed via `AcpSession` `[packages/acp/acp/src/session.ts:101-142]()`.
- **Turn Codec & Lifecycle:** Conversion of internal agent `SessionEvent` streams into ACP protocol messages, ensuring committed outputs are relayed `[packages/acp/acp/src/index.ts:134-137]()`.
- **Cancellation & Disposal:** Orderly shutdown by cancelling ongoing prompts and draining continuable subagents before releasing session resources `[packages/acp/acp/tests/dispose.spec.ts:20-88]()`.

For details, see [ACP Protocol & Agent Communication](#7.1).

Sources: `[packages/acp/acp/src/index.ts:134-137]()`, `[packages/acp/acp/src/session.ts:101-142]()`, `[packages/acp/acp/tests/dispose.spec.ts:20-88]()`

---

## 7.2 MCP Client, Hooks & Skills

DeepSeek Harness connects to external Model Context Protocol (MCP) servers through the `@deepseek-ai/dsh-mcp-client` plugin, mounting servers as namespaces under the global tool registry (`ctx.tools`) `[packages/mcp/mcp-client/src/index.ts:1-14]()`.

### MCP Client Bridge
- Supports multiple transport methods, including standard IO child processes and Streamable HTTP `[packages/mcp/mcp-client/src/index.ts:75-137]()`.
- Tools are discovered through paginated calls to MCP's `tools/list`, then registered under normalized public tool names via `publicToolName()` `[packages/mcp/mcp-client/src/tools.ts:100-106]()`.
- Synchronization follows a two-phase process (Fetch and Swap phases) in `syncTools()` to atomically update tool catalogs `[packages/mcp/mcp-client/src/tools.ts:135-151]()`, managed by the connection supervisor `[packages/mcp/mcp-client/src/connection.ts:130-142]()`.

### Hooks & Skills
- **Hooks protocols** (`hooks-codex`, `hooks-claude-code`) facilitate dynamic interception of agent turns before tool execution.
- The **Skills system** (`@deepseek-ai/dsh-skill`) manages a registry of curated agent instruction sets `[packages/skill/skill/src/index.ts:1-110]()`.
- The `@deepseek-ai/dsh-tool-skill` package exposes a `skill` loader tool for agent instruction integration `[packages/skill/tool-skill/src/index.ts:81-161]()`.

For details, see [MCP Client, Hooks & Skills](#7.2).

Sources: `[packages/mcp/mcp-client/src/index.ts:1-14]()`, `[packages/mcp/mcp-client/src/tools.ts:100-151]`, `[packages/mcp/mcp-client/src/connection.ts:130-142]()`

---

## 7.3 Goals, Todos, Workflows & Web Tools

DSH extends agent orchestration beyond conversation turns through specialized packages:
- **Goal System:** Persistent tracking of multi-turn objectives via `tool-goal` and `goal-round-driver`.
- **Todo Tracking:** Structured task breakdown and progress tracking via `tool-todo`.
- **Workflows:** Long-running, multi-step processes managed using background workers (`workflow-worker-thread`) and `ui-workflow-run`.
- **Web Tools:** Web fetch and search capabilities supported by schedule and time-context plugins.

For details, see [Goals, Todos, Workflows & Web Tools](#7.3).

Sources: `[packages/acp/acp/src/index.ts:12-115]()`

---

## 7.4 Python SDK & Runtime Distribution

The **Python SDK** (`deepseek-harness-sdk`) exposes DeepSeek Harness functionality to Python applications:
- Provides a JSON-RPC client compatible with the host API.
- Implements a Turns API enabling programmatic creation and control of agent turns.

The **runtime package** (`deepseek-harness-runtime-bin`) bundles DSH as a single-file executable for distribution and deployment.

For details, see [Python SDK & Runtime Distribution](#7.4).

Sources: `[packages/acp/acp/src/index.ts:1-175]()`

---

## 7.5 Experimental Packages: Agent Teams, WebWorker Runtime & Inspector

The `packages/experimental` workspace hosts emerging modules:
- **Agent Teams:** Defines profiles and coordination rules for multi-agent collaboration.
- **WebWorker Runtime:** Browser-compatible WebWorker runtime with Node builtin shims and storage Virtual File System (VFS).
- **Code Runtime Python & Cordis Inspector:** Experimental sandboxes and diagnostic inspection tools for Cordis plugin graphs.

For details, see [Experimental Packages: Agent Teams, WebWorker Runtime & Inspector](#7.5).

Sources: `[packages/acp/acp/src/index.ts:1-175]()`

---

## 7.6 LiveShare: Session Sharing & Tunnel Protocol

The experimental `liveshare` and `liveshare-protocol` packages establish secure tunnel frames, viewer carrier channels, IPC tokens, and share access modes. They enable relay and gateway roles to expose shared sessions either read-only or interactively across remote boundaries.

For details, see [LiveShare: Session Sharing & Tunnel Protocol](#7.6).

Sources: `[packages/acp/acp/src/index.ts:1-175]()`

---

## 7.7 Computer Use (CUA): Desktop Automation

The Computer Use Agent (CUA) subsystem enables desktop automation capabilities via the shared `@deepseek-ai/dsh-cua` package. It provides tool registration, user consent management, and the `cua_run_code` REPL environment, backed by platform-specific helpers such as the macOS Swift helper (`AXWorker`) and Windows providers.

For details, see [Computer Use (CUA): Desktop Automation](#7.7).

Sources: `[packages/acp/acp/src/index.ts:1-175]()`

---

## Architecture Overview: Integration Space

Below are diagrams illustrating how natural language interactions and external protocols bridge to code entities within the harness.

### Diagram: ProtocolAndAgentIntegration
```mermaid
graph TD
    NLS["ExternalAgentPrompts"] --> ACP_PLUGIN["AcpPlugin (@deepseek-ai/dsh-acp)"]
    MCP_PROMPTS["ExternalMcpServerStream"] --> MCP_CLIENT["McpClientPlugin (@deepseek-ai/dsh-mcp-client)"]
    ACP_PLUGIN --> AGENTS["AgentRegistry (ctx.agents)"]
    MCP_CLIENT --> TOOLS["ToolRuntime (ctx.tools)"]
    AGENTS --> SESSION_LOG["SessionEventLog"]
    ACP_PLUGIN --> SESSION_LOG
```
Sources: `[packages/acp/acp/src/index.ts:12-115]()`, `[packages/mcp/mcp-client/src/index.ts:1-14]()`

### Diagram: McpToolDiscoveryAndExecution
```mermaid
sequenceDiagram
    participant Natural_Language_Space as "ExternalMcpServer"
    participant Code_Entity_Space as "McpClientPlugin [packages/mcp/mcp-client/src/index.ts]"
    participant ToolRegistry as "ToolRuntime [ctx.tools]"
    participant AgentRuntime as "ReactLoopAgent"

    Note over Code_Entity_Space, ToolRegistry: "Fetch Phase"
    Code_Entity_Space->>Natural_Language_Space: "tools/list (listToolsUncached)"
    Natural_Language_Space-->>Code_Entity_Space: "list of tools (name, schema)"

    Note over Code_Entity_Space, ToolRegistry: "Swap Phase"
    Code_Entity_Space->>Code_Entity_Space: "publicToolName(serverName, rawName)"
    Code_Entity_Space->>ToolRegistry: "syncTools() -> register new tools"

    Note over AgentRuntime, ToolRegistry: "Execution Phase"
    AgentRuntime->>ToolRegistry: "execute('mcp__server__toolname', args)"
    ToolRegistry->>Code_Entity_Space: "callToolUncached(args)"
    Code_Entity_Space->>Natural_Language_Space: "tools/call"
    Natural_Language_Space-->>Code_Entity_Space: "McpResult (content)"
    Code_Entity_Space-->>ToolRegistry: "ToolExecutionResult"
    ToolRegistry-->>AgentRuntime: "Result to Model"
```
Sources: `[packages/mcp/mcp-client/src/tools.ts:135-151]`, `[packages/mcp/mcp-client/README.md:28-85]()`

---

For technical details and usage guides, see the child pages:
- [ACP Protocol & Agent Communication](#7.1)
- [MCP Client, Hooks & Skills](#7.2)
- [Goals, Todos, Workflows & Web Tools](#7.3)
- [Python SDK & Runtime Distribution](#7.4)
- [Experimental Packages: Agent Teams, WebWorker Runtime & Inspector](#7.5)
- [LiveShare: Session Sharing & Tunnel Protocol](#7.6)
- [Computer Use (CUA): Desktop Automation](#7.7)

---

