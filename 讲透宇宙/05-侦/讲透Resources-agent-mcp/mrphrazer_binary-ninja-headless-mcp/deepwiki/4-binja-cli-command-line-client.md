<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/binary-ninja-headless-mcp · page 4 binja_cli Command-Line Client · fetched 2026-11-16 -->

# binja_cli Command-Line Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BINJA_CLI.md](BINJA_CLI.md)
- [binary_ninja_headless_mcp/binja_cli.py](binary_ninja_headless_mcp/binja_cli.py)

</details>



## Purpose and Scope

The `binja_cli` command-line client (also aliased as `binja-cli`) exposes the complete Binary Ninja Headless MCP tool catalog directly to shell environments, scripts, and AI agents without requiring them to speak raw JSON-RPC over stdio or TCP [BINJA_CLI.md:3-7](). Implemented in `binary_ninja_headless_mcp/binja_cli.py`, the client acts as a thin wrapper over a unified `dispatch(method, params)` interface [binary_ninja_headless_mcp/binja_cli.py:1-18](). It supports schema-derived flags, automatic type coercion, output rendering controls, session tracking, and background server lifecycle management [BINJA_CLI.md:3-127]().

This page provides a high-level architectural overview of the CLI client. Detailed mechanics are organized into the following child pages:
- **4.1** [Commands, Flags and Schema Coercion](#4.1) — Covers subcommands (`call`, `list`, `tools`, `describe`, `raw`, `batch`, `server`), schema-derived flags, type coercion, `@file` and stdin data sources, output formatting, and auto-session behavior.
- **4.2** [Transports and Managed Servers](#4.2) — Covers `InProcessTransport`, `RemoteTransport`, managed server live state, background server start/stop workflows, and parity with in-process dispatch.
- **4.3** [CLI Verification Harness](#4.3) — Covers the `cli_verify` test suite covering reads, mutations, stateful sessions, wire communication, and worker processes.

Sources: `BINJA_CLI.md:1-127](), [binary_ninja_headless_mcp/binja_cli.py:1-45]()`

---

## Architectural Overview

The CLI client bridges external tool invocations to the core server and backend infrastructure. Depending on the invocation flags and environment variables, `binja_cli` instantiates either a local in-process execution context (using `SimpleMcpServer` and `BinjaBackend`) or a remote TCP client communicating via line-delimited JSON-RPC [binary_ninja_headless_mcp/binja_cli.py:1-18]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["UserShellOrAgent"]
        Command["BinjaCliCommandInvocation"]
    end

    subgraph "Code Entity Space"
        CliMain["binary_ninja_headless_mcp/binja_cli.py"] --> Coerce["coerce_value()"]
        CliMain --> Transports["RemoteTransport / InProcessTransport"]
        Transports --> Server["SimpleMcpServer.handle_request()"]
        Server --> Backend["BinjaBackend"]
    end

    CLI --> Command
    Command --> CliMain

    style CLI fill:none,stroke:#333,stroke-width:2px
    style Command fill:none,stroke:#333,stroke-width:2px
    style CliMain fill:none,stroke:#333,stroke-width:2px
    style Coerce fill:none,stroke:#333,stroke-width:2px
    style Transports fill:none,stroke:#333,stroke-width:2px
    style Server fill:none,stroke:#333,stroke-width:2px
    style Backend fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: `binja_cli` request dispatch architecture bridging user shell invocations to core backend components.*

Sources: `binary_ninja_headless_mcp/binja_cli.py:1-37](), [BINJA_CLI.md:3-67]()`

---

## Sub-Topics and Child Pages

### 4.1 Commands, Flags and Schema Coercion

The CLI client provides specialized verbs (`call`, `list`, `tools`, `describe`, `raw`, `batch`, and `server`) designed to mirror tool definitions derived from `binary_ninja_headless_mcp.catalog.TOOL_DEFINITIONS` [BINJA_CLI.md:130-167](). Arguments passed to `call` undergo strict validation and type coercion via functions such as `coerce_value()` and `_parse_int()` [binary_ninja_headless_mcp/binja_cli.py:81-192](). Output rendering supports raw JSON envelopes, quiet summary modes, and dotpath field extractions (`--raw`, `--quiet`, `--field`) [BINJA_CLI.md:108-127]().

For detailed information on subcommand syntax, schema-derived flag generation, `@file` and stdin value loading, and auto-session management, see [Commands, Flags and Schema Coercion](#4.1).

Sources: `BINJA_CLI.md:130-167](), [binary_ninja_headless_mcp/binja_cli.py:81-192]()`

### 4.2 Transports and Managed Servers

Invocation requests are routed through transport abstractions that determine whether execution occurs locally or across a network socket [binary_ninja_headless_mcp/binja_cli.py:8-15](). The client supports ephemeral in-process backends, explicit TCP connections (`--connect HOST:PORT`), and managed background servers (`binja_cli server start/stop`) that maintain session state across multiple command invocations [BINJA_CLI.md:46-107]().

For detailed information on `InProcessTransport`, `RemoteTransport`, managed server state files, and parity rules, see [Transports and Managed Servers](#4.2).

Sources: `BINJA_CLI.md:46-107](), [binary_ninja_headless_mcp/binja_cli.py:8-18]()`

### 4.3 CLI Verification Harness

To ensure that every tool in the catalog operates correctly against real binaries, the test suite includes a comprehensive verification harness (`cli_verify`). This harness exercises reads, mutations, stateful transitions, wire protocols, and worker concurrency end-to-end [CLI_VERIFICATION.md:1-50]().

For detailed information on running verification scripts, interpreting test results, and handling binary fixtures, see [CLI Verification Harness](#4.3).

Sources: `BINJA_CLI.md:1-127]()`

---

