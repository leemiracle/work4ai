<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 10 MCP Server and Agentic Integration · fetched 2026-11-19 -->

# MCP Server and Agentic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [src/soup_cli/commands/mcp.py](src/soup_cli/commands/mcp.py)
- [src/soup_cli/mcp_server/__init__.py](src/soup_cli/mcp_server/__init__.py)
- [src/soup_cli/mcp_server/registry.py](src/soup_cli/mcp_server/registry.py)
- [src/soup_cli/mcp_server/server.py](src/soup_cli/mcp_server/server.py)
- [tests/test_v07128.py](tests/test_v07128.py)

</details>



The `soup mcp serve` command implements the **Model Context Protocol (MCP)**, allowing IDE-based agents (such as Claude Code, Cursor, Cline, and Continue) to interact directly with the Soup toolchain [src/soup_cli/commands/mcp.py:1-4](). By exposing training diagnostics, data validation, and configuration search as MCP tools, Soup enables agents to reason about the fine-tuning lifecycle and propose data-driven improvements [src/soup_cli/mcp_server/registry.py:1-6]().

### Architectural Overview

The MCP integration is designed with a strict separation between the tool logic and the protocol transport. This ensures that the core registry remains lightweight and testable without requiring the heavy `mcp` SDK unless the server is actually running [src/soup_cli/mcp_server/__init__.py:6-9]().

**Model Context Protocol Integration**

```mermaid
graph TD
    subgraph "Natural Language Space (Agent)"
        A["Agent (Claude/Cursor)"] -- "JSON-RPC (stdio)" --> B["soup mcp serve"]
    end

    subgraph "Code Entity Space (Soup CLI)"
        B -- "dispatch" --> C["build_server"]
        C -- "lookup" --> D["ToolSpec Registry"]
        D -- "call" --> E["tool_handlers"]
        
        subgraph "Security Guards"
            E -- "validate" --> F["enforce_under_cwd_and_no_symlink"]
            E -- "sanitize" --> G["_sanitize (C0/ESC strip)"]
        end
        
        E -- "execute" --> H["Soup Light Core"]
    end
```
Sources: [src/soup_cli/mcp_server/server.py:25-33](), [src/soup_cli/mcp_server/registry.py:52-66](), [src/soup_cli/mcp_server/registry.py:69-74]().

### Stdio Safety and Security Guards

The MCP server communicates over `stdio`, where `stdout` is strictly reserved for the JSON-RPC stream [src/soup_cli/commands/mcp.py:35-37](). To prevent corruption of this channel, Soup employs several safety mechanisms:

*   **Stdout Redirection**: All internal print statements (e.g., Rich warnings) are redirected to `stderr` during tool execution [src/soup_cli/mcp_server/server.py:54-60]().
*   **Path Containment**: Handlers use `enforce_under_cwd_and_no_symlink` to ensure agents cannot access files outside the current working directory [src/soup_cli/mcp_server/registry.py:84-95]().
*   **ANSI/C0 Stripping**: The `_sanitize` function recursively strips control characters (C0, ESC, DEL) from all tool outputs to prevent terminal injection attacks on the client side [src/soup_cli/mcp_server/registry.py:69-81](), [tests/test_v07128.py:21-30]().
*   **Resource Caps**: JSON arguments are capped at 16 MiB, and dataset loads are capped at 1 GiB to prevent memory exhaustion [src/soup_cli/mcp_server/registry.py:27-32]().

### The Plan-Only Mutating Pattern

By default, the MCP server is **read-only** [src/soup_cli/commands/mcp.py:35-36](). For tools that would normally modify state (like starting a training run or exporting a model), Soup implements a "plan-only" pattern.

When `--allow-mutating` is enabled, tools like `train_start` and `export` do not execute the action. Instead, they return the exact shell command that the user would need to run to perform the action [src/soup_cli/commands/mcp.py:23-32](). This provides a "human-in-the-loop" safety gate, preventing agents from accidentally consuming expensive GPU hours without explicit user confirmation.

### Integration Components

For detailed technical specifications of the tools and monitoring systems, see the following child pages:

*   **[MCP Tool Registry](#10.1)**: Details the specific handlers for `advise`, `data_doctor`, `recipes_search`, and more. It covers the `ToolSpec` definition and how arguments are validated using helpers like `_require_str` and `_opt_int` [src/soup_cli/mcp_server/registry.py:134-162]().
*   **[Monitoring, Callbacks, and Experiment Tracking](#10.2)**: Explains how the `ExperimentTracker` and `SoupTrainerCallback` provide the telemetry that the MCP server exposes via tools like `runs_list` [docs/evaluation.md:103-105]().

**Tool Execution Flow**

```mermaid
sequenceDiagram
    participant Agent as "Agent (Client)"
    participant Server as "server.py (build_server)"
    participant Reg as "registry.py (ToolSpec)"
    participant Guard as "Security Guards"

    Agent->>Server: call_tool("data_inspect", {data: "train.jsonl"})
    Server->>Reg: tool_data_inspect(args)
    Reg->>Guard: enforce_under_cwd_and_no_symlink("train.jsonl")
    Guard-->>Reg: OK
    Reg->>Reg: Load stats (Light Core)
    Reg-->>Server: dict{total: 500, ...}
    Server->>Server: _sanitize(result)
    Server-->>Agent: TextContent (JSON)
```
Sources: [src/soup_cli/mcp_server/server.py:48-69](), [src/soup_cli/mcp_server/registry.py:153-161](), [src/soup_cli/mcp_server/registry.py:22-23]().

Sources: [src/soup_cli/mcp_server/registry.py:1-10](), [src/soup_cli/mcp_server/server.py:1-6](), [src/soup_cli/commands/mcp.py:1-10](), [docs/commands.md:13-14]().

---

