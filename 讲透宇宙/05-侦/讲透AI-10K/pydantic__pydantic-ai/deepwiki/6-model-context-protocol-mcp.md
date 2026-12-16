<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 6 Model Context Protocol (MCP) · fetched 2026-11-19 -->

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp/client.md](docs/mcp/client.md)
- [docs/mcp/server.md](docs/mcp/server.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TOOLS-CORE.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TOOLS-CORE.md)
- [pydantic_ai_slim/pydantic_ai/_mcp.py](pydantic_ai_slim/pydantic_ai/_mcp.py)
- [pydantic_ai_slim/pydantic_ai/mcp.py](pydantic_ai_slim/pydantic_ai/mcp.py)
- [pydantic_ai_slim/pydantic_ai/models/mcp_sampling.py](pydantic_ai_slim/pydantic_ai/models/mcp_sampling.py)
- [tests/mcp_server.py](tests/mcp_server.py)
- [tests/models/test_mcp_sampling.py](tests/models/test_mcp_sampling.py)
- [tests/test_mcp.py](tests/test_mcp.py)

</details>



This document describes Pydantic AI's integration of the Model Context Protocol (MCP), enabling production-grade agents to connect to external tool servers, access remote resources, and participate in advanced sampling and server-driven workflows. MCP provides a standardized architectural bridge between AI agents and external data and tool providers.

For information about general toolset patterns, see [Tools and Function Calling](#3).

---

## 1. Overview and Architecture

The Model Context Protocol establishes an open standard for communication between AI applications and tool or data providers. In Pydantic AI, MCP servers are wrapped as toolsets (`MCPToolset`) or capabilities (`MCP`) that attach directly to an `Agent`, allowing agents to dynamically discover and execute tools, read resources, and leverage server capabilities.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_AGENT["Agent Execution"]
    NL_TOOL["External Tool Call"]
    NL_RES["Resource Discovery"]
  end

  subgraph "Code Entity Space [pydantic_ai.mcp]"
    AGENT["Agent [Agent]"]
    TOOLSET["MCPToolset [MCPToolset]"]
    FAST_CLIENT["FastMCP Client [FastMCPClient]"]
  end

  subgraph "Transport Layer"
    STDIO["StdioTransport [StdioTransport]"]
    HTTP["StreamableHttpTransport [StreamableHttpTransport]"]
    SSE["SSETransport [SSETransport]"]
  end

  NL_AGENT --> AGENT
  AGENT --> TOOLSET
  TOOLSET --> FAST_CLIENT
  FAST_CLIENT --> STDIO
  FAST_CLIENT --> HTTP
  FAST_CLIENT --> SSE
  NL_TOOL --> TOOLSET
  NL_RES --> TOOLSET
```

Sources: [pydantic_ai_slim/pydantic_ai/mcp.py:43-58](), [docs/mcp/client.md:7-11]()

---

## 2. MCP Server Types and Connection

Pydantic AI supports multiple connection transports to interact with MCP servers, accommodating local subprocesses, modern HTTP streams, and legacy server-sent events. Connection lifecycles can be managed explicitly using async context managers or automatically during agent execution, with optional integration into provider-native tool features.

For detailed documentation on transport classes, capability abstractions (`MCP`), and connection lifecycle management, see [MCP Server Types and Connection](#6.1).

Sources: [pydantic_ai_slim/pydantic_ai/mcp.py:53-58](), [docs/mcp/client.md:36-45]()

---

## 3. MCP Tools and Resources

MCP integrations extend beyond simple function execution by offering discovery mechanisms for structured tools, static resources, parameterized resource templates, and bidirectional LLM sampling flows via `MCPSamplingModel`. Pydantic AI agents can also be deployed inside MCP servers to expose agent capabilities as server tools.

For details on tool discovery, resource access, caching, the MCP sampling flow (`MCPSamplingModel`), and hosting agents inside MCP servers, see [MCP Tools and Resources](#6.2).

Sources: [pydantic_ai_slim/pydantic_ai/mcp.py:123-147](), [docs/mcp/server.md:71-104]()

---

## 4. MCP Configuration

Configuring multiple MCP servers can be streamlined using declarative configuration files and automated loading utilities. Pydantic AI supports environment variable expansion and specialized runners to facilitate seamless integration.

For details on `load_mcp_servers`, configuration file schemas, environment variable expansion, and execution helpers, see [MCP Configuration](#6.3).

Sources: [pydantic_ai_slim/pydantic_ai/mcp.py:128](), [docs/mcp/client.md:146-170]()

---

## Summary and Child Pages

Pydantic AI's MCP integration offers a robust and flexible architecture for extending agent boundaries via standard protocols. For full technical details, consult the following child pages:

- [MCP Server Types and Connection](#6.1) — MCPServerStdio, MCPServerSSE, MCPServerStreamableHTTP, FastMCPToolset, and connection lifecycle management
- [MCP Tools and Resources](#6.2) — Tool discovery, resource access, caching, the MCP sampling flow, and using Pydantic AI agents within MCP servers
- [MCP Configuration](#6.3) — load_mcp_servers, configuration file format, environment variable expansion, and execution utilities

---

