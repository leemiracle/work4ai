<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [README.md](README.md)

</details>



This page introduces the `cheatengine-mcp-bridge` repository: its purpose, the problem it addresses, the audience it targets, and a summary of the three-component architecture and major files. For detailed descriptions of individual subsystems, see [Architecture](#2), [Python MCP Server](#4), and [Cheat Engine Lua Bridge](#5).

---

## Purpose

`cheatengine-mcp-bridge` connects any MCP-compatible AI agent (Claude, Cursor, Copilot, etc.) to a running Cheat Engine instance, giving the agent programmatic access to process memory, disassembly, debugging, and the DBVM Ring -1 hypervisor — all through 43 structured tools.

The target audience is reverse engineers, game modders, and security researchers who want to accelerate memory analysis workflows by delegating investigation tasks to an AI agent rather than clicking through Cheat Engine's GUI manually.

---

## The Problem It Solves

Manual reverse engineering of a live process requires correlating scattered information: scanning for values, tracing writes, following pointer chains, identifying structures, and disassembling functions. Each of these steps can take hours or days.

This bridge exposes all of those capabilities as MCP tools, so an AI agent can execute multi-step investigations in response to natural-language prompts.

> *"Find the OPcode of character coordinates."* → The agent calls `scan_all`, `get_breakpoint_hits`, `disassemble`, and `generate_signature` in sequence, returning a complete answer in minutes.

Sources: [README.md:16-50]()

---

## Three-Component Architecture

The system has three processes communicating over two IPC boundaries.

**End-to-End Communication Architecture**

```mermaid
flowchart LR
    AI["AI Agent\n(Claude / Cursor / Copilot)"]

    subgraph PY["mcp_cheatengine.py (Python)"]
        FASTMCP["FastMCP server\n43 @mcp.tool() handlers"]
        PIPE_CLIENT["Named Pipe client\n(pywin32)"]
    end

    subgraph CE["Cheat Engine (Windows)"]
        subgraph LUA["ce_mcp_bridge.lua (Lua)"]
            WORKER["PipeWorker thread\nblocking I/O"]
            MAIN["CE main thread\ncommandHandlers dispatch"]
        end
        DBVM["DBVM / DBK kernel driver"]
    end

    TARGET["Target .exe\n(process memory)"]

    AI <-->|"JSON-RPC over stdio\n(MCP Protocol)"| FASTMCP
    FASTMCP <--> PIPE_CLIENT
    PIPE_CLIENT <-->|"Length-prefixed JSON-RPC\n\\\\.\\pipe\\CE_MCP_Bridge_v99\n(Windows named pipe)"| WORKER
    WORKER <-->|"synchronizeMainThread\nhandoff"| MAIN
    MAIN <-->|"readBytes / writeBytes\ndisassembly / breakpoints"| TARGET
    MAIN --> DBVM
    DBVM <-->|"physical memory R/W\nRing -1 trace"| TARGET
```

Sources: [README.md:55-78](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-74]()

---

### IPC Boundary 1 — AI Agent ↔ Python Server

The AI agent communicates with `mcp_cheatengine.py` using the **Model Context Protocol**: JSON-RPC serialized over `stdio`. The Python server registers each tool with the `@mcp.tool()` decorator provided by the `FastMCP` class from the `mcp` library. For details, see [Communication Protocol](#2.1) and [Python MCP Server](#4).

### IPC Boundary 2 — Python Server ↔ Lua Bridge

`mcp_cheatengine.py` forwards each tool call to Cheat Engine over a **Windows named pipe** (`\\.\pipe\CE_MCP_Bridge_v99`) using `pywin32`. The wire format is a 4-byte little-endian length header followed by a UTF-8 JSON-RPC payload. For details, see [Communication Protocol](#2.1).

### Inside Cheat Engine — `ce_mcp_bridge.lua`

The Lua script runs a background `PipeWorker` thread that performs blocking pipe reads and a main thread that executes all Cheat Engine API calls via a `commandHandlers` dispatch table. A `synchronizeMainThread` call safely hands off work between threads. For details, see [Lua Bridge Threading Model](#2.2) and [Cheat Engine Lua Bridge](#5).

---

## Repository File Map

```mermaid
graph TD
    subgraph root["Repository Root"]
        README["README.md\nsetup guide, tool listing, architecture"]
        LICENSE["LICENSE (MIT)"]
    end

    subgraph mcp_server["MCP_Server/"]
        PY["mcp_cheatengine.py\nFastMCP server\n43 @mcp.tool() handlers\nbridges stdio to named pipe"]
        LUA["ce_mcp_bridge.lua\nLua named pipe server\nStartMCPBridge()\ncommandHandlers dispatch table"]
        REQ["requirements.txt\nmcp >= 1.0.0\npywin32 >= 306"]
        TEST["test_mcp.py\nstandalone test client\nMCPTestClient class\nconnects directly to named pipe"]
    end

    subgraph ai_context["AI_Context/"]
        CMD_REF["MCP_Bridge_Command_Reference.md\nfull command reference for agents"]
        AI_GUIDE["AI_Guide_MCP_Server_Implementation.md\nimplementation guide, performance targets"]
        CE_LUA["CE_LUA_Documentation.md\nCheat Engine Lua API reference"]
    end

    README --> PY
    README --> LUA
    REQ --> PY
    PY <-->|"named pipe IPC\n\\\\.\\pipe\\CE_MCP_Bridge_v99"| LUA
    LUA -->|"calls CE Lua globals"| CE_LUA
    CMD_REF -.->|"documents tools in"| PY
    AI_GUIDE -.->|"guides usage of"| PY
    TEST -->|"connects to same pipe as"| LUA
```

Sources: [README.md:190-202]()

| File | Role |
|------|------|
| `MCP_Server/mcp_cheatengine.py` | Python FastMCP server. Exposes all 43 tools via `@mcp.tool()`. Manages the named pipe connection to CE. |
| `MCP_Server/ce_mcp_bridge.lua` | Lua script loaded inside Cheat Engine. Creates the named pipe server via `StartMCPBridge()`. Dispatches commands through `commandHandlers`. |
| `MCP_Server/requirements.txt` | Python dependencies: `mcp >= 1.0.0`, `pywin32 >= 306`. |
| `MCP_Server/test_mcp.py` | Standalone test client (`MCPTestClient`). Connects directly to the named pipe and validates all 43 commands. |
| `AI_Context/MCP_Bridge_Command_Reference.md` | Full command reference document intended for AI agents. |
| `AI_Context/AI_Guide_MCP_Server_Implementation.md` | Implementation guide covering performance targets, safety rules, and best practices. |
| `AI_Context/CE_LUA_Documentation.md` | Cheat Engine 7.6 Lua API reference used by the Lua bridge. |

Sources: [README.md:190-202](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:120-127]()

---

## Tool Categories

All 43 tools are exposed by `mcp_cheatengine.py` and dispatched through `commandHandlers` in `ce_mcp_bridge.lua`. For the full reference, see [MCP Tool Reference](#6).

| Category | Count | Representative Tools |
|----------|-------|----------------------|
| Utility | 2 | `ping`, `evaluate_lua` |
| Process & Modules | 5 | `get_process_info`, `enum_modules`, `get_thread_list`, `get_symbol_address`, `get_address_info` |
| Memory Read | 6 | `read_memory`, `read_integer`, `read_string`, `read_pointer`, `read_pointer_chain`, `checksum_memory` |
| Memory Write | 3 | `write_integer`, `write_memory`, `write_string` |
| Scanning | 5 | `scan_all`, `get_scan_results`, `next_scan`, `aob_scan`, `search_string` |
| Analysis & Disassembly | 9 | `disassemble`, `analyze_function`, `dissect_structure`, `get_rtti_classname`, `find_references`, `find_call_references`, `find_function_boundaries`, `get_instruction_info`, `generate_signature` |
| Debugging & Breakpoints | 6 | `set_breakpoint`, `set_data_breakpoint`, `get_breakpoint_hits`, `remove_breakpoint`, `list_breakpoints`, `clear_all_breakpoints` |
| Memory Regions | 2 | `get_memory_regions`, `enum_memory_regions_full` |
| DBVM / Ring -1 | 4 | `get_physical_address`, `start_dbvm_watch`, `stop_dbvm_watch`, `get_watch_results` |
| Miscellaneous | 1 | `auto_assemble` |

Sources: [README.md:134-157](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:79-115]()

---

## Platform Requirements

- **Windows only** — the named pipe transport uses `pywin32` (`win32file`, `win32pipe`).
- **Cheat Engine** with DBVM support loaded (DBK kernel driver).
- **Python 3.10+** with `mcp >= 1.0.0` and `pywin32 >= 306`.

> **Critical safety note:** Cheat Engine's *"Query memory region routines"* setting (Settings → Extra) **must be disabled**. Leaving it enabled causes `CLOCK_WATCHDOG_TIMEOUT` BSODs when scanning pages protected by DBVM or anti-cheat.

For the full setup procedure, see [Setup and Configuration](#3). For dependency details, see [Dependencies and Platform Requirements](#9).

Sources: [README.md:161-168](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:5-10]()

---

