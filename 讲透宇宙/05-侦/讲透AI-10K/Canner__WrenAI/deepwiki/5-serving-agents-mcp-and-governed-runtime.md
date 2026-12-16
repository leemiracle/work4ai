<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 5 Serving Agents: MCP and Governed Runtime · fetched 2026-11-19 -->

# Serving Agents: MCP and Governed Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/agent_service.py](core/wren/src/wren/agent_service.py)
- [core/wren/src/wren/cube_cli.py](core/wren/src/wren/cube_cli.py)
- [core/wren/src/wren/mcp_server.py](core/wren/src/wren/mcp_server.py)
- [core/wren/src/wren/skills_content/usage/SKILL.md](core/wren/src/wren/skills_content/usage/SKILL.md)
- [core/wren/tests/unit/test_cube_cli.py](core/wren/tests/unit/test_cube_cli.py)
- [core/wren/tests/unit/test_mcp_server.py](core/wren/tests/unit/test_mcp_server.py)

</details>



## Purpose and Scope

WrenAI provides an open context layer designed to safely serve business semantics, live data models, and governed query execution tools to autonomous AI agents. This page covers the architectural boundaries and serving mechanisms that expose Wren to agent frameworks, including the in-process Model Context Protocol (`MCP`) server, the governed `stdio` execution contract, the profile-bound Warble agent runtime, and the Rust-based `wren-context-loader` crate. 

As a parent overview, this page introduces the core components at a high level. For implementation depths, transport configurations, and runtime walkthroughs, follow the child page links below:
- **MCP Server**: See [MCP Server](#5.1)
- **Governed Query Path**: See [Governed Query Path](#5.2)
- **Warble Agent Runtime and serve-agent Example**: See [Warble Agent Runtime and serve-agent Example](#5.3)
- **wren-context-loader (Rust)**: See [wren-context-loader (Rust)](#5.4)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentClient["AI Agent Client"]
        NaturalQuery["Natural Language Question"]
    end

    subgraph "CodeEntitySpace"
        MCPServer["core/wren/src/wren/mcp_server.py"]
        GovernedPath["core/wren/src/wren/agent_sql.py"]
        AgentRuntime["core/wren/src/wren/agent_service.py"]
        ContextLoader["wren-context-loader (Rust)"]
    end

    AgentClient --> MCPServer
    NaturalQuery --> AgentRuntime
    AgentRuntime --> GovernedPath
    ContextLoader --> AgentRuntime
```
*Sources: [core/wren/src/wren/mcp_server.py:1-35](), [core/wren/src/wren/agent_service.py:30-58]() *

---

## 5.1. MCP Server

The Model Context Protocol (`MCP`) server implementation exposes WrenEngine query capabilities, schema descriptions, structured cube queries, and local semantic memory directly to MCP-compatible AI clients (such as Claude Desktop or custom agents). Implemented via FastMCP, the server captures shared project state at startup and registers read-only or write-enabled tools based on CLI flags.

The server handles robust result serialization via `_table_to_result` and applies N+1 query truncation probes (`_query_with_limit_probe` and `_query_cube_with_limit_probe`) to bound resource consumption when agents execute arbitrary SQL or structured metrics queries.

For details on stdio versus HTTP transports, exposed tools, MDL staleness checks, and client configurations, see [MCP Server](#5.1).

Sources: [core/wren/src/wren/mcp_server.py:1-174](), [core/wren/tests/unit/test_mcp_server.py:1-40]()

---

## 5.2. Governed Query Path

For secure, production-grade agent environments, Wren implements a governed query contract (`governed_stdio.py` and `governed_query.py`) that enforces strict execution guardrails. This includes `QueryLifetime` management, task cancellation handles, and classification passes (`sql_classify`) to distinguish between ad-hoc queries (`AdHocSQL`) and private tenant-isolated queries (`PrivateSQL`).

The governing layer applies read-only gates, policy presets, and declared-default checks before passing query requests down to the underlying connectors. This guarantees that agent-generated code cannot bypass schema-level permissions or execute unvetted write operations unless explicitly permitted by policy flags.

For details on query shapes, classification rules, and policy presets, see [Governed Query Path](#5.2).

Sources: [core/wren/src/wren/agent_service.py:35-64]()

---

## 5.3. Warble Agent Runtime and serve-agent Example

The Warble agent runtime (`wren serve agent`) binds a Wren project profile to a managed execution loop (`agent_service.py` and `agent_project.py`). It manages runtime inter-process communication (`agent_ipc`), tracks context snapshots alongside project fingerprints, and enforces security boundaries using `service.yml` configuration parameters and Cedar policies.

The `examples/serve-agent` project demonstrates how to orchestrate a planner client alongside the Warble runtime, maintaining execution budgets, timeouts, and structured retry counters across multi-turn agent interactions.

For details on service configuration, project fingerprints, and the planner walkthrough, see [Warble Agent Runtime and serve-agent Example](#5.3).

Sources: [core/wren/src/wren/agent_service.py:65-180](), [core/wren/tests/unit/test_mcp_server.py:45-70]()

```mermaid
graph TD
    subgraph "ExecutionSpace"
        InitConfig["execution_from_config()"]
        RunLoop["agent_service.py"]
        IPC["RuntimeIPC"]
    end

    subgraph "PolicySpace"
        CedarPolicy["service.yml Cedar Policies"]
        ProjectPin["agent_project.py"]
    end

    InitConfig --> RunLoop
    RunLoop --> IPC
    ProjectPin --> CedarPolicy
    CedarPolicy --> RunLoop
```
*Sources: [core/wren/src/wren/agent_service.py:106-164](), [core/wren/src/wren/agent_project.py:30-36]() *

---

## 5.4. wren-context-loader (Rust)

To bridge high-level Wren MDL definitions into Warble's native `ContextLoader`, the Rust-based `wren-context-loader` crate serializes and projects project structures into structured representations. It handles MDL assembly, constructs capability catalogs, builds lineage graphs, tracks project digests, and evaluates declared defaults.

This crate generates a standardized prepared-context document that can be ingested rapidly by agent runtimes without incurring Python-side compilation penalties on every tool turn.

For details on the Rust implementation, `MdlContext` assembly, and consumer protocols, see [wren-context-loader (Rust)](#5.4).

Sources: [core/wren/src/wren/mcp_server.py:150-160]()

---

