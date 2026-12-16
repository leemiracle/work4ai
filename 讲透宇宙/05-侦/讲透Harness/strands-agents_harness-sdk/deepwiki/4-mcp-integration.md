<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 4 MCP Integration · fetched 2026-11-13 -->

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-test-lint.yml](.github/workflows/python-test-lint.yml)
- [strands-py/docs/MCP_VERSIONS.md](strands-py/docs/MCP_VERSIONS.md)
- [strands-py/src/strands/tools/mcp/__init__.py](strands-py/src/strands/tools/mcp/__init__.py)
- [strands-py/src/strands/tools/mcp/_compat.py](strands-py/src/strands/tools/mcp/_compat.py)
- [strands-py/src/strands/tools/mcp/mcp_agent_tool.py](strands-py/src/strands/tools/mcp/mcp_agent_tool.py)
- [strands-py/src/strands/tools/mcp/mcp_client.py](strands-py/src/strands/tools/mcp/mcp_client.py)
- [strands-py/src/strands/tools/mcp/mcp_instrumentation.py](strands-py/src/strands/tools/mcp/mcp_instrumentation.py)
- [strands-py/src/strands/tools/mcp/mcp_tasks.py](strands-py/src/strands/tools/mcp/mcp_tasks.py)
- [strands-py/src/strands/tools/mcp/mcp_types.py](strands-py/src/strands/tools/mcp/mcp_types.py)
- [strands-py/tests/strands/tools/mcp/conftest.py](strands-py/tests/strands/tools/mcp/conftest.py)
- [strands-py/tests/strands/tools/mcp/test__compat.py](strands-py/tests/strands/tools/mcp/test__compat.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_agent_tool.py](strands-py/tests/strands/tools/mcp/test_mcp_agent_tool.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client.py](strands-py/tests/strands/tools/mcp/test_mcp_client.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_auth.py](strands-py/tests/strands/tools/mcp/test_mcp_client_auth.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_load_servers.py](strands-py/tests/strands/tools/mcp/test_mcp_client_load_servers.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py](strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks_v2.py](strands-py/tests/strands/tools/mcp/test_mcp_client_tasks_v2.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_instrumentation.py](strands-py/tests/strands/tools/mcp/test_mcp_instrumentation.py)

</details>



The Strands Agents SDK provides native support for the **Model Context Protocol (MCP)**, allowing agents to connect to external servers to discover tools, resources, and prompts. This integration enables a standardized way for agents to extend their capabilities by interacting with specialized MCP servers over various transports like Stdio and HTTP.

## Overview

MCP support is implemented in both the TypeScript and Python SDKs through dedicated client classes (`McpClient` in TypeScript, `MCPClient` in Python). These clients manage the connection lifecycle to MCP servers and bridge the server's tools into the SDK's native tool execution system.

### Key Capabilities
- **Dynamic Tool Discovery**: Automatically lists, filters, and ingests tools from connected MCP servers [strands-py/src/strands/tools/mcp/mcp_client.py:119-149]().
- **Transport Flexibility**: Supports `Stdio` (local processes), `SSE` (Server-Sent Events), and `StreamableHTTP` (remote servers) [strands-py/src/strands/tools/mcp/mcp_client.py:174-180]().
- **Elicitation & Multi Round-Trip Requests**: Handles server-initiated requests for additional user input during tool execution or via SEP-2322 / SEP-2663 specifications [strands-py/src/strands/tools/mcp/_compat.py:75-122]().
- **Experimental and Standardized Tasks**: Support for long-running tools with progress tracking via the MCP Tasks specification [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py:23-48]().
- **Trace Propagation**: Automatically injects OpenTelemetry trace context into tool calls to maintain observability across the client-server boundary [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:41-65]().

**Diagram: MCP Integration Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        AgentIntent["Agent Reasoning Intent"]
    end

    subgraph "Code Entity Space (SDK)"
        Agent["Agent"]
        MCPClient["MCPClient [strands-py/src/strands/tools/mcp/mcp_client.py:34-204]"]
        MCPAgentTool["MCPAgentTool [strands-py/src/strands/tools/mcp/mcp_agent_tool.py:25-135]"]
        _compat["_compat [strands-py/src/strands/tools/mcp/_compat.py:1-159]"]
    end

    subgraph "External Space"
        MCPServer["External MCP Server Process or URL"]
    end

    User --> Agent
    Agent --> MCPClient
    MCPClient -- "list_tools_sync()" --> MCPAgentTool
    MCPAgentTool -- "call_tool_async()" --> _compat
    _compat -- "JSON-RPC over Transport" --> MCPServer
```
Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:34-204](), [strands-py/src/strands/tools/mcp/mcp_agent_tool.py:25-134](), [strands-py/src/strands/tools/mcp/_compat.py:1-159]()

## Tool Mapping & Protocol Compatibility

When an `MCPClient` connects to a server, it discovers tools and wraps them in `MCPAgentTool` (Python) or `McpTool` (TypeScript) instances. These wrappers handle translation between SDK message structures and MCP protocol models.

To maintain cross-version stability with major releases of the official `mcp` package (such as `mcp` 1.x vs 2.x), the Python SDK utilizes a compatibility module `_compat.py` that abstracts version-dependent renames, protocol revisions (like SEP-2322 multi round-trips), and task specifications [strands-py/src/strands/tools/mcp/_compat.py:1-55]().

**Diagram: Protocol & Transport Execution**
```mermaid
graph TD
    subgraph "Code Entity Space (SDK)"
        MCPAgentTool["MCPAgentTool [strands-py/src/strands/tools/mcp/mcp_agent_tool.py:111-135]"]
        MCPClient["MCPClient [strands-py/src/strands/tools/mcp/mcp_client.py:1-204]"]
        inject_trace_context["inject_trace_context [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:41-65]"]
    end

    subgraph "External Space"
        StdioTransport["StdioServerParameters [strands-py/src/strands/tools/mcp/mcp_client.py:34]"]
        HttpTransport["streamable_http_transport [strands-py/src/strands/tools/mcp/_compat.py:44]"]
        SseTransport["sse_client [strands-py/src/strands/tools/mcp/mcp_client.py:36]"]
    end

    MCPAgentTool --> MCPClient
    MCPClient --> inject_trace_context
    inject_trace_context --> StdioTransport
    inject_trace_context --> HttpTransport
    inject_trace_context --> SseTransport
```
Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:34-36](), [strands-py/src/strands/tools/mcp/mcp_agent_tool.py:111-134](), [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:41-65](), [strands-py/src/strands/tools/mcp/_compat.py:44]()

## Sub-Topics and Child Pages

MCP integration is detailed across specialized child pages and companion packages:

- **[TypeScript MCP Client](#4.1)** — Covers `McpClient`, `McpTool`, connection lifecycles, Stdio and streamable HTTP transports, config loading, annotations, elicitation callbacks, and OpenTelemetry trace context injection.
- **[Python MCP Client](#4.2)** — Covers `MCPClient` background-thread architecture, `load_servers` configuration, transports, the `_compat` layer for MCP 1.x/2.x differences, MCP tasks (SEP-2663), multi round-trip retries (MRTR), authentication, and telemetry instrumentation.
- **[Strands MCP Server (strands-mcp)](#4.3)** — Covers the `strands-agents-mcp-server` package, server entrypoint, documentation indexer, cache mechanisms, packaging, CI pipelines, and the `mcp_router` vended tool that fans out requests across multiple MCP servers.

Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:1-204](), [strands-py/src/strands/tools/mcp/_compat.py:1-55]()

---

