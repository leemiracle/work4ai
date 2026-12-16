<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 1 Overview — Reversecore MCP · fetched 2026-11-16 -->

# Overview — Reversecore MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PYPI_README.md](PYPI_README.md)
- [README.md](README.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [docs/benchmarks/profile_footprint.md](docs/benchmarks/profile_footprint.md)
- [mcp-tools.json](mcp-tools.json)
- [reversecore_mcp/__init__.py](reversecore_mcp/__init__.py)
- [reversecore_mcp/core/loader.py](reversecore_mcp/core/loader.py)
- [reversecore_mcp/resources.py](reversecore_mcp/resources.py)
- [reversecore_mcp/server.py](reversecore_mcp/server.py)
- [reversecore_mcp/tools/common/__init__.py](reversecore_mcp/tools/common/__init__.py)
- [scripts/benchmark_profiles.py](scripts/benchmark_profiles.py)
- [scripts/check_api_schema.py](scripts/check_api_schema.py)
- [scripts/fetch_test_binaries.py](scripts/fetch_test_binaries.py)
- [server.json](server.json)
- [tests/e2e/test_mcp_client_e2e.py](tests/e2e/test_mcp_client_e2e.py)
- [tests/unit/ci/test_fetch_test_binaries.py](tests/unit/ci/test_fetch_test_binaries.py)
- [tests/unit/ci/test_tool_catalog.py](tests/unit/ci/test_tool_catalog.py)
- [tests/unit/core/test_protocol_posture.py](tests/unit/core/test_protocol_posture.py)
- [tests/unit/core/test_server_lifespan.py](tests/unit/core/test_server_lifespan.py)
- [tests/unit/tools/common/test_common_plugin.py](tests/unit/tools/common/test_common_plugin.py)
- [tool_manifest.json](tool_manifest.json)

</details>



Reversecore MCP is an enterprise-grade Model Context Protocol (MCP) server designed for AI-assisted security research, malware triage, vulnerability discovery, and digital forensics [README.md:11-13](). By exposing **194 analysis tools** [scripts/check_api_schema.py:31]() through the FastMCP framework [README.md:22](), the server enables LLM clients to execute multi-step binary reverse engineering workflows with byte-level evidentiary provenance [README.md:84-95]().

Sources: [README.md:11-22](), [README.md:84-95](), [scripts/check_api_schema.py:31]()

---

## High-Level Architecture & Core Concepts

The system bridges natural language instructions from AI clients to local or containerized security utilities. It relies on a modular plugin architecture where analysis capabilities are partitioned into distinct domain plugins (such as static analysis, radare2 integration, malware triage, and forensics) [docs/TOOLS.md:26-44]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["Natural Language Investigation Prompt"]
    end

    subgraph "MCP Transport & Server Layer"
        CLI["ClientSession / Stdio / SSE"] --> SVR["server.py (FastMCP)"]
        SVR --> LD[PluginLoader]
    end

    subgraph "Code Entity Space"
        LD --> CP["CommonToolsPlugin (reversecore_mcp/tools/common/)"]
        LD --> RP["Radare2ToolsPlugin (reversecore_mcp/tools/radare2/)"]
        LD --> MP["MalwareToolsPlugin (reversecore_mcp/tools/malware/)"]
        LD --> FP["ForensicsToolsPlugin (reversecore_mcp/tools/forensics/)"]
    end

    NL --> CLI
    CP --> SC["ServiceContainer / ToolResult"]
    RP --> SC
    MP --> SC
    FP --> SC
```
*Figure 1: High-level mapping from natural language investigation prompts through the FastMCP server layer (`reversecore_mcp/server.py`) [tests/unit/core/test_protocol_posture.py:5-40]() and `PluginLoader` [scripts/benchmark_profiles.py:48-56]() into domain-specific plugins [docs/TOOLS.md:26-44]().*

Sources: [docs/TOOLS.md:26-44](), [scripts/benchmark_profiles.py:48-56](), [tests/unit/core/test_protocol_posture.py:5-40]()

---

## Getting Started — Installation, Setup, and Configuration

For installation methods (pip, Docker, uvx), the `reversecore-setup` CLI wizard for auto-configuring AI clients (Cursor, Claude Code, Windsurf, etc.), environment variables (`REVERSECORE_WORKSPACE`, `REVERSECORE_PROFILE`, `MCP_TRANSPORT`, etc.), and `.env.example` references, see [Getting Started — Installation, Setup, and Configuration](#1.1).

Sources: [README.md:38-51](), [docs/benchmarks/profile_footprint.md:58-93]()

---

## Tool Profiles and Tiered Router Mode

For details on the `REVERSECORE_PROFILE` system (`full`, `static`, `malware`, `forensics`, `vuln-research`, `tiered`) [docs/TOOLS.md:10-22](), how `PluginLoader` filters tools per profile [scripts/benchmark_profiles.py:48-59](), the tiered router mode exposing 15 core + 3 router tools, domain expert sub-agents (`call_expert_agent`, `search_tools`, `execute_domain_tool`), and token overhead reduction, see [Tool Profiles and Tiered Router Mode](#1.2).

Sources: [docs/TOOLS.md:10-22](), [docs/benchmarks/profile_footprint.md:1-55](), [scripts/benchmark_profiles.py:48-59]()

---

