<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/ida-mcp · page 2 Python MCP Server (ida_mcp) · fetched 2026-11-16 -->

# Python MCP Server (ida_mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [ida_mcp/__init__.py](ida_mcp/__init__.py)
- [ida_mcp/cli.py](ida_mcp/cli.py)
- [ida_mcp/mcp.py](ida_mcp/mcp.py)

</details>



The `ida_mcp` Python package is the official Hex-Rays IDA Model Context Protocol (MCP) server implementation. It provides command-line argument parsing, server execution over standard input/output (`stdio`) or Streamable HTTP using `zeromcp`, tool definitions backed by `ida_nexus`, semantic trace logging, support log archiving, agent hook payload rewriting, and IDA GUI integration.

For detailed deep-dives into each subsystem, refer to the child pages:
- [CLI & Subcommands](#2.1) — Argument parsing and lazy command dispatch (`ida_mcp/cli.py`).
- [MCP Server Core & Tools](#2.2) — `zeromcp` integration, tool decorators, and core database management (`ida_mcp/mcp.py`).
- [Dashboard](#2.3) — Stdlib-only session and transcript correlation renderer (`ida_mcp/dashboard.py`).
- [Support Log Archives](#2.4) — Schema-1 ZIP archive packaging and checksum mapping (`ida_mcp/logs.py`).
- [Agent Hooks (hook command)](#2.5) — Rewriting agent `PreToolUse` payloads for transcript injection (`ida_mcp/hooks.py`).
- [IDA GUI Plugin & Python Packaging](#2.6) — Plugin lifecycle, manifest configuration, and Hatchling wheel setup.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["Command-Line Interface"]
        Server["MCP Server & Tools"]
        Tracing["Semantic Tracing & State"]
    end

    subgraph "Code Entity Space"
        CliMain["ida_mcp/cli.py:main()"]
        StdioFn["ida_mcp/mcp.py:serve_stdio()"]
        HttpFn["ida_mcp/mcp.py:serve_http()"]
        TraceLogger["ida_mcp/mcp.py:_TraceLogger"]
        PathsFn["ida_mcp/paths.py:get_mcp_state_dir()"]
    end

    CLI --> CliMain
    Server --> StdioFn
    Server --> HttpFn
    Tracing --> TraceLogger
    Tracing --> PathsFn

    style CLI fill:none
    style Server fill:none
    style Tracing fill:none
    style CliMain fill:none
    style StdioFn fill:none
    style HttpFn fill:none
    style TraceLogger fill:none
    style PathsFn fill:none
```
*Sources: [ida_mcp/cli.py:1-165](), [ida_mcp/mcp.py:1-128](), [ida_mcp/paths.py:1-50]()*

---

## 2.1. CLI & Subcommands

The `ida_mcp/cli.py` module defines the `ida-mcp` console script entry point. It uses `argparse` with lazy command dispatch to avoid initializing heavy downstream libraries (such as `idalib` or `ida_nexus`) when running lightweight administrative commands like log exporting or hook rewriting [ida_mcp/cli.py:1-165]().

Supported subcommands include `stdio`, `http`, `dashboard`, `logs`, and `hook` [ida_mcp/cli.py:9-15](). Common server configuration flags—such as `--database`, `--agent`, and `--idle-timeout`—are shared between `stdio` and `http` modes to control startup database attachment and worker lease cleanup [ida_mcp/cli.py:53-80]().

For complete details on argument parsing and command handlers, see [CLI & Subcommands](#2.1).

*Sources: [ida_mcp/cli.py:1-166]*

---

## 2.2. MCP Server Core & Tools

The core MCP server is implemented in `ida_mcp/mcp.py` using the `zeromcp` library (`McpServer`) [ida_mcp/mcp.py:88-128](). It exposes six core tools (`open_database`, `execute_python`, `reference`, `list_databases`, `save_database`, and `close_database`) that wrap the `ida_nexus` API to inspect and manipulate binary files in IDA Pro [ida_mcp/mcp.py:1-10]().

Database leases, autoanalysis, cancellation, and shutdown procedures are managed via `DatabaseManager` [ida_mcp/mcp.py:73-84](). Idle timeouts can be configured via `IDA_MCP_IDLE_TIMEOUT` to automatically release inactive idalib workers [ida_mcp/mcp.py:54-118]().

For detailed information on tool implementations and database lifecycles, see [MCP Server Core & Tools](#2.2).

*Sources: [ida_mcp/mcp.py:1-128]*

### 2.2.1. Tool Metadata & Snapshots

Tools are annotated with metadata describing their read-only or destructive hints, ensuring safe interaction models for coding agents [ida_mcp/mcp.py:1-10](). Tool definitions and metadata signatures are verified against golden snapshots (`tests/snapshots/mcp_metadata.json`) in the test suite via `test_tool_metadata.py`.

For details on schema generation and metadata annotations, see [MCP Server Core & Tools](#2.2).

*Sources: [ida_mcp/mcp.py:1-10]*

### 2.2.2. Semantic Tracing & Session State

`_TraceLogger` in `ida_mcp/mcp.py` records thread-safe semantic traces in a schema-1 JSONL format [ida_mcp/mcp.py:146-191](). Traces capture tool calls, execution metadata, and `call_id` correlations [ida_mcp/mcp.py:175-206](). State directories and paths are resolved via `ida_mcp/paths.py`, honoring environment variables such as `IDA_MCP_STATE_DIR` and `IDAUSR` [ida_mcp/mcp.py:52-63]().

For details on tracing schemas and directory resolution, see [MCP Server Core & Tools](#2.2).

*Sources: [ida_mcp/mcp.py:52-206]*

---

## 2.3. Dashboard

The `ida_mcp/dashboard.py` module provides a standard-library-only web and terminal renderer that correlates session traces with coding agent transcripts (Claude, Codex, Copilot, Pi, OMP) [ida_mcp/dashboard.py:1-50](). It computes cost estimations, task execution times, and provides granular session detail views.

For complete details on dashboard views and metrics calculation, see [Dashboard](#2.3).

*Sources: [ida_mcp/dashboard.py:1-50]*

---

## 2.4. Support Log Archives

The `ida_mcp/logs.py` module packages MCP session logs and Nexus worker logs into a schema-1 ZIP archive (`ida-mcp-logs`) [ida_mcp/logs.py:1-50](). It generates an `ida-mcp-logs.json` table of contents containing checksums, reference mappings, and enforces safe extraction rules [ida_mcp/logs.py:1-50]().

For details on archive structure and extraction safety, see [Support Log Archives](#2.4).

*Sources: [ida_mcp/logs.py:1-50]*

---

## 2.5. Agent Hooks (`hook command`)

The `ida_mcp/hooks.py` module implements payload rewriting for agent `PreToolUse` hooks (Claude, Codex, Copilot) [ida_mcp/hooks.py:1-50](). It intercepts tool invocation requests and injects `<agent-kind>_session_path` transcript metadata directly into the MCP tool arguments [ida_mcp/hooks.py:1-50]().

For implementation details and hook command integration, see [Agent Hooks (hook command)](#2.5).

*Sources: [ida_mcp/hooks.py:1-50]*

---

## 2.6. IDA GUI Plugin & Python Packaging

When operating inside an interactive IDA Pro session, `ida_mcp_plugin.py` manages the plugin lifecycle (`PLUGIN_ENTRY`) [ida_mcp_plugin.py:1-31](). Metadata and dependencies are defined in `ida-plugin.json` (specifying supported IDA versions and Python dependencies) and `pyproject.toml` (using Hatchling for wheel builds with reproducible `uv.lock` pinning) [ida_mcp_plugin.py:1-31]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        GUIPlugin["IDA GUI Plugin Lifecycle"]
        Packaging["Python Package Distribution"]
    end

    subgraph "Code Entity Space"
        PluginEntry["ida_mcp_plugin.py:PLUGIN_ENTRY()"]
        PluginClass["ida_mcp_plugin.py:IDAMCPPlugin"]
        PyProject["pyproject.toml"]
        UvLock["uv.lock"]
    end

    GUIPlugin --> PluginEntry
    GUIPlugin --> PluginClass
    Packaging --> PyProject
    Packaging --> UvLock

    style GUIPlugin fill:none
    style Packaging fill:none
    style PluginEntry fill:none
    style PluginClass fill:none
    style PyProject fill:none
    style UvLock fill:none
```
*Sources: [ida_mcp_plugin.py:1-32]*

For details on packaging configurations and GUI plugin internals, see [IDA GUI Plugin & Python Packaging](#2.6).

*Sources: [ida_mcp_plugin.py:1-32]*

---

