<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/ida-mcp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ida_mcp/mcp.py](ida_mcp/mcp.py)

</details>



`ida-mcp` is the official Hex-Rays IDA Model Context Protocol (MCP) server, acting as a lightweight distribution and integration adapter over the protocol-agnostic `ida-nexus` library [docs/ARCHITECTURE.md:3-8, README.md:1-3]. While Nexus owns core IDA process discovery, authenticated database services, leases, workers, and Python execution, `ida-mcp` owns the model-facing MCP protocol surface, semantic tracing, agent transcript correlation, dashboard rendering, and support log archives [docs/ARCHITECTURE.md:3-8].

The integration spans Python-based CLI command proxies (`ida_mcp/cli.py`), runtime tool routers (`ida_mcp/mcp.py`), TypeScript coding agent extensions, and agent-specific plugin manifests [docs/ARCHITECTURE.md:23-34].

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Coding Agent / Harness"]
        User["Reverse Engineer / Analyst"]
    end

    subgraph "Code Entity Space"
        TypeScriptExtension["TypeScript Agent Extension (ida-mcp.ts)"]
        CLIProxy["Python CLI Proxy (ida_mcp/cli.py)"]
        MCPCore["MCP Server & Tools (ida_mcp/mcp.py)"]
        GUILugin["IDA GUI Plugin (ida_mcp_plugin.py)"]
        Nexus["IDA Nexus Engine (ida_nexus)"]
    end

    User -->| "Invokes" | Agent
    Agent -->| "Spawns via stdio" | CLIProxy
    CLIProxy -->| "Dispatches" | MCPCore
    Agent -->| "Loads Extension" | TypeScriptExtension
    GUILugin -->| "Connects to" | Nexus
    MCPCore -->| "Delegates leases to" | Nexus
```
Sources: `docs/ARCHITECTURE.md:3-8`, `ida_mcp/mcp.py:1-10`, `README.md:1-24`

---

## Architecture and Integration Layers

The repository structures its components to serve both headless automation environments and interactive IDA Pro GUI sessions. The distribution packages Python scripts, manifest descriptors for major agent frameworks, and Node.js-based agent extensions [docs/ARCHITECTURE.md:3-8, README.md:1-115].

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Claude["Claude Code Client"]
        NL_Codex["Codex CLI Client"]
        NL_IDA["IDA Pro GUI Session"]
    end

    subgraph "Code Entity Space"
        ClaudeManifest[".claude-plugin/plugin.json"]
        CodexManifest[".codex-plugin/plugin.json"]
        IDAPlugin["ida_mcp_plugin.py"]
        CLIEntry["ida_mcp.cli:main"]
        MCPModule["ida_mcp.mcp:mcp"]
        NexusManager["ida_nexus.DatabaseManager"]

        NL_Claude -->| "Reads" | ClaudeManifest
        NL_Codex -->| "Reads" | CodexManifest
        NL_IDA -->| "Loads" | IDAPlugin
        ClaudeManifest -->| "Executes" | CLIEntry
        CodexManifest -->| "Executes" | CLIEntry
        CLIEntry -->| "Invokes" | MCPModule
        MCPModule -->| "Allocates lease" | NexusManager
    end
```
Sources: `docs/ARCHITECTURE.md:3-21`, `ida_mcp/mcp.py:73-84`, `README.md:1-75`

---

## Child Pages & Detailed Documentation

This parent page serves as a high-level summary. For deeper technical implementation details, consult the following child pages:

- **[Getting Started & Installation](#1.1)** — Covers installation workflows using `uvx`/`uv run ida-mcp`, `ida-hcli` plugin installation for the IDA GUI, agent marketplace configurations (Claude, Codex, Copilot, Pi, `omp`), standard `mcpServers` JSON parameters, and system environment prerequisites (IDA 9.4+, `idalib`, Python 3.11+) [README.md:1-120].
- **[System Architecture & Dependency Stack](#1.2)** — Explores the dependency layering from `idapro` down through `ida-domain`, `ida-nexus` (with `zeromcp`), and `ida-mcp`, along with the runtime topology of stdio and Streamable HTTP MCP sessions [docs/ARCHITECTURE.md:3-21, README.md:148-155].

Sources: `docs/ARCHITECTURE.md:3-139`, `README.md:1-155`

---

