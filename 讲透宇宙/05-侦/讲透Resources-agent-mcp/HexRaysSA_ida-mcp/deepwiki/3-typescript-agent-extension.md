<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/ida-mcp · page 3 TypeScript Agent Extension · fetched 2026-11-16 -->

# TypeScript Agent Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-mcp.test.ts](ida-mcp.test.ts)
- [ida-mcp.ts](ida-mcp.ts)
- [package.json](package.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the TypeScript extension (`ida-mcp.ts`) and its packaging infrastructure [package.json:1-61](). The extension acts as a bridge between AI coding agents (such as Pi and OMP) and the Model Context Protocol (MCP) server [ida-mcp.ts:119-130](). It handles process spawning via `StdioClientTransport`, dynamic tool registration, user interface widgets, and lifecycle event hooks.

For deep technical details, see the child pages:
- [MCP Client Lifecycle & Tool Registration](#3.1)
- [Tool Execution, UI Status & Error Handling](#3.2)
- [Node Packaging & Tests](#3.3)

Sources: [package.json:1-61](), [ida-mcp.ts:1-199]()

---

## 1. MCP Client Lifecycle & Tool Registration

The TypeScript extension initializes an MCP `Client` instance from `@modelcontextprotocol/sdk` [ida-mcp.ts:7-8]() and spawns the Python backend via `uv run ida-mcp` using `StdioClientTransport`. During initialization, the extension lists available tools from the server and registers them with the host coding agent using the `ida_` prefix.

```mermaid
graph TD
    A["AgentInitialization"] -->|Calls| B["idaMcp(pi: ExtensionAPI)"]
    B -->|Spawns| C["StdioClientTransport"]
    C -->|Executes| D["uv_run_ida_mcp"]
    D -->|ExposesTools| E["Client.listTools"]
    E -->|Registers| F["pi.registerTool"]

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
    classDef code font-family:monospace;
    class B,C,D,E,F code
```
*Figure 1: Client lifecycle bridging agent initialization to `Client` and `StdioClientTransport` code symbols.*

For details on the connection sequence, session hooks (`session_start`, `input`, `shutdown`), and OMP discoverable versus essential flags (`DISCOVERABLE_TOOLS_FLAG`), see [MCP Client Lifecycle & Tool Registration](#3.1).

Sources: [ida-mcp.ts:7-34](), [ida-mcp.ts:119-130]()

---

## 2. Tool Execution, UI Status & Error Handling

When an agent invokes an IDA tool, the extension renders custom tool call outputs—such as syntax-highlighted Python execution blocks [ida-mcp.ts:82-117]()—and updates live session widgets [ida-mcp.ts:132-189](). It manages progress callbacks and applies output truncation limits alongside temporary file fallbacks (`saveStartupLog`) [ida-mcp.ts:43-54]().

```mermaid
graph TD
    A["ToolExecutionRequest"] -->|Invokes| B["renderToolCall"]
    B -->|Highlights| C["highlightCode"]
    A -->|CapturesStderr| D["saveStartupLog"]
    D -->|WritesTemp| E["mkdtemp_and_writeFile"]
    A -->|UpdatesWidget| F["ctx.ui.setWidget"]

    sub6["Code Entities"]
    style sub6 fill:none,stroke:none
    classDef code font-family:monospace;
    class B,C,D,E,F code
```
*Figure 2: Tool execution flow from agent calls to `renderToolCall`, `saveStartupLog`, and `setWidget` rendering logic.*

For details on status widget states (`starting`, `ready`, `error`), stderr capture limits (`STDERR_CAPTURE_MAX_CHARS`), and output serialization, see [Tool Execution, UI Status & Error Handling](#3.2).

Sources: [ida-mcp.ts:43-54](), [ida-mcp.ts:82-117](), [ida-mcp.ts:132-189]()

---

## 3. Node Packaging & Tests

The `package.json` file defines the extension metadata, entry points for both OMP (`omp.extensions`) and Pi (`pi.extensions`), and file inclusions [package.json:1-32](). Testing is performed via Node's native test runner (`node --test ida-mcp.test.ts`), and static type checking relies on TypeScript compiler configurations [package.json:57-60]().

For details on dependency graphs (`@modelcontextprotocol/sdk`, `@earendil-works/pi-coding-agent`), typecheck scripts, and test suite execution, see [Node Packaging & Tests](#3.3).

Sources: [package.json:1-61]()

---

