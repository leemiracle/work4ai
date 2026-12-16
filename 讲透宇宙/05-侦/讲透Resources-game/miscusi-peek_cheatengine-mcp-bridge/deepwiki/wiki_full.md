# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [MCP_Server/requirements.txt](MCP_Server/requirements.txt)
- [README.md](README.md)

</details>



This page describes the overall system design of the cheatengine-mcp-bridge: how the three components are structured, how they communicate, and why each layer exists. It covers the component boundaries and the rationale for the design decisions at each layer.

For the detailed wire format of each IPC channel, see [Communication Protocol](#2.1). For the internal threading design of the Lua bridge, see [Lua Bridge Threading Model](#2.2).

---

## System Overview

The bridge connects an AI agent to Cheat Engine's full API surface across a **three-hop pipeline** with **two distinct IPC boundaries**:

```
AI Agent  ──(stdio / JSON-RPC)──►  mcp_cheatengine.py  ──(Named Pipe / JSON-RPC)──►  ce_mcp_bridge.lua  ──►  Target .exe
```

No single component can do the job alone. Each layer solves a specific integration problem:

| Layer | File | Problem Solved |
|---|---|---|
| AI Agent | *(external: Claude, Cursor, Copilot)* | Generates tool calls via MCP protocol |
| Python MCP Server | `MCP_Server/mcp_cheatengine.py` | Translates MCP protocol ↔ Named Pipe JSON-RPC |
| Lua Bridge | `MCP_Server/ce_mcp_bridge.lua` | Runs inside CE process; calls CE Lua API |
| Target Process | *(any attached `.exe`)* | Exposes memory and code to CE |

Sources: [README.md:54-78](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-74]()

---

## Component Diagram

The following diagram maps the system description to concrete code entities.

**Diagram: Component-to-Code Mapping**

```mermaid
flowchart LR
    subgraph AGENT["AI Agent"]
        A["Claude / Cursor / Copilot\n(any MCP-compatible client)"]
    end

    subgraph PY["mcp_cheatengine.py"]
        FASTMCP["FastMCP server\n@mcp.tool() handlers x43"]
        PIPECLIENT["pywin32 named pipe client\nCreateFile + ReadFile/WriteFile"]
        FASTMCP <--> PIPECLIENT
    end

    subgraph CE["Cheat Engine Process"]
        subgraph LUA["ce_mcp_bridge.lua"]
            WORKER["PipeWorker thread\nblocking ReadFile/WriteFile"]
            MAIN["CE main thread\ncommandHandlers dispatch table\nStartMCPBridge / StopMCPBridge"]
            WORKER <-->|"synchronizeMainThread"| MAIN
        end
        DBVM["DBVM / DBK kernel driver\n(Ring -1 hypervisor)"]
        MAIN --> DBVM
    end

    subgraph TARGET["Target .exe"]
        MEM["Process Memory"]
        CODE["Executable Code"]
    end

    A <-->|"MCP Protocol\nJSON-RPC over stdio"| FASTMCP
    PIPECLIENT <-->|"Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99\nlength-prefixed JSON-RPC"| WORKER
    MAIN <-->|"readBytes / writeBytes\ndebugger / disassemble"| TARGET
    DBVM <-->|"physical memory R/W\nhypervisor-level trace"| TARGET
```

Sources: [README.md:54-78](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:34-74]()

---

## The Three Layers

### Layer 1 — AI Agent

The AI agent is any MCP-compatible client (Claude, Cursor, Copilot, etc.). It calls tools by name with typed parameters and receives JSON responses. It has no direct access to Cheat Engine or the target process.

The AI agent communicates with `mcp_cheatengine.py` exclusively over **stdio** using the MCP protocol (JSON-RPC 2.0). This is a standard defined by the MCP SDK (`mcp >= 1.0.0`).

---

### Layer 2 — Python MCP Server (`mcp_cheatengine.py`)

This file is a [FastMCP](https://github.com/jlowin/fastmcp) server. Its sole job is **protocol translation**: it accepts MCP tool calls over stdio and forwards them as length-prefixed JSON-RPC messages to the Lua bridge over a Windows Named Pipe.

Key responsibilities:
- Registers 43 tools using the `@mcp.tool()` decorator.
- Manages the connection to `\\.\pipe\CE_MCP_Bridge_v99` using `pywin32` (`win32file`, `win32pipe`).
- Serializes requests to JSON-RPC and deserializes responses.
- Handles Windows-specific I/O concerns (stdout binary mode, CRLF line endings).

This layer exists because the MCP SDK is Python-native and AI agent integrations expect a Python process launched via `mcp_config.json`. Lua alone cannot serve MCP over stdio.

---

### Layer 3 — Lua Bridge (`ce_mcp_bridge.lua`)

This script runs **inside the Cheat Engine process**, loaded via *File → Execute Script*. It creates a Named Pipe server, listens for commands from the Python server, and dispatches them to CE's built-in Lua API.

Key responsibilities:
- `StartMCPBridge()` creates the named pipe `\\.\pipe\CE_MCP_Bridge_v99` and spawns the `PipeWorker` background thread.
- A `commandHandlers` dispatch table maps method names (e.g. `"read_memory"`, `"disassemble"`) to Lua functions that call the CE API.
- All CE API calls (`readBytes`, `disassemble`, `debugger`, DBVM functions) must run on the CE main thread via `synchronizeMainThread` to avoid thread-safety violations.
- `StopMCPBridge()` / `cleanupZombieState()` handles teardown and prevents resource leaks on script reload.

This layer exists because CE's Lua API is only accessible from within the CE process. No external process can call `readBytes()` or use hardware breakpoints without going through CE.

Sources: [AI_Context/AI_Guide_MCP_Server_Implementation.md:34-74](), [README.md:98-103]()

---

## The Two IPC Boundaries

**Diagram: IPC Boundary Detail**

```mermaid
sequenceDiagram
    participant AGENT as "AI Agent"
    participant PY as "mcp_cheatengine.py\n(FastMCP / @mcp.tool)"
    participant PIPE as "Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"
    participant LUA as "ce_mcp_bridge.lua\n(PipeWorker + commandHandlers)"
    participant CE as "CE API / Target .exe"

    AGENT->>PY: "MCP tool call over stdio\n(JSON-RPC 2.0)"
    PY->>PIPE: "4-byte length header + JSON payload\n(pywin32 WriteFile)"
    PIPE->>LUA: "ReadFile — blocking read\ndeserialize JSON-RPC"
    LUA->>CE: "commandHandlers[method](params)\nrun on CE main thread"
    CE-->>LUA: "raw result"
    LUA-->>PIPE: "4-byte length header + JSON response\n(WriteFile)"
    PIPE-->>PY: "ReadFile — read response"
    PY-->>AGENT: "JSON string returned to MCP caller"
```

| Boundary | Transport | Protocol | Libraries |
|---|---|---|---|
| AI Agent ↔ Python Server | stdin/stdout | MCP (JSON-RPC 2.0) | `mcp >= 1.0.0` |
| Python Server ↔ Lua Bridge | Windows Named Pipe | Length-prefixed JSON-RPC | `pywin32 >= 306` |

**Why Named Pipes?**
Named pipes are a natural fit on Windows: they provide synchronous, bidirectional, message-framed IPC between processes without requiring network stack setup. `pywin32` exposes the Win32 `CreateFile`/`ReadFile`/`WriteFile` API for the client side. The Lua bridge uses CE's built-in pipe functions for the server side.

**Why Length-Prefixed Framing?**
Pipes are stream-oriented. Without explicit framing, a reader cannot know where one JSON message ends and the next begins. A 4-byte big-endian length header preceding each payload solves this unambiguously.

Sources: [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-50](), [MCP_Server/requirements.txt:1-9](), [README.md:54-78]()

---

## Data Flow Summary

**Diagram: Full Data Flow with Code Entities**

```mermaid
flowchart TD
    subgraph A["AI Agent (external)"]
        TOOLCALL["tool call e.g. read_memory(addr, size)"]
    end

    subgraph PY["mcp_cheatengine.py"]
        HANDLER["@mcp.tool() handler function"]
        SERIALIZE["serialize to JSON-RPC\n{method, params, id}"]
        PIPEWRITE["pywin32 WriteFile\n4-byte len + JSON"]
        PIPEREAD["pywin32 ReadFile\nparse response JSON"]
        HANDLER --> SERIALIZE --> PIPEWRITE
        PIPEREAD --> HANDLER
    end

    subgraph PIPE["Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"]
        WIRE["length-prefixed JSON-RPC frames"]
    end

    subgraph LUA["ce_mcp_bridge.lua"]
        WORKERREAD["PipeWorker: ReadFile\ndeserialize JSON-RPC"]
        DISPATCH["commandHandlers[method](params)"]
        SYNC["synchronizeMainThread\n(handoff to CE main thread)"]
        WORKERWRITE["PipeWorker: WriteFile\nserialize JSON response"]
        WORKERREAD --> DISPATCH --> SYNC --> WORKERWRITE
    end

    subgraph CE["CE API + Target .exe"]
        CEAPI["readBytes / disassemble /\ndebugger / DBVM functions"]
    end

    TOOLCALL --> HANDLER
    PIPEWRITE --> WIRE
    WIRE --> WORKERREAD
    SYNC -->|"CE main thread executes"| CEAPI
    CEAPI -->|"result"| WORKERWRITE
    WORKERWRITE --> WIRE
    WIRE --> PIPEREAD
```

Sources: [README.md:54-78](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-74]()

---

## Why This Architecture?

| Design Decision | Rationale |
|---|---|
| Python MCP server as middle layer | MCP SDK and AI agent integrations require a Python process on stdio. |
| Named pipe (not TCP socket) | Windows-native, low-overhead IPC; no network configuration required. |
| Lua bridge inside CE process | CE's Lua API (`readBytes`, `debugger`, DBVM) is only callable from within the CE process. |
| Worker thread + main thread split in Lua | CE API calls must run on the main thread (GUI thread); blocking pipe I/O must not block the GUI. |
| `synchronizeMainThread` handoff | Ensures CE API calls are thread-safe without freezing the GUI or the worker. |
| `commandHandlers` dispatch table | Decouples the pipe I/O layer from the per-command implementation; adding a new tool only requires a new table entry. |

For the threading mechanics of the worker/main split, see [Lua Bridge Threading Model](#2.2). For the per-tool implementations, see [MCP Tool Reference](#6).

Sources: [AI_Context/AI_Guide_MCP_Server_Implementation.md:26-30](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:34-74]()

---

# Page: Communication Protocol

# Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [MCP_Server/requirements.txt](MCP_Server/requirements.txt)
- [MCP_Server/test_mcp.py](MCP_Server/test_mcp.py)
- [README.md](README.md)

</details>



This page describes the two distinct communication channels that carry data through the bridge: the **MCP stdio channel** between an AI agent and the Python server, and the **Named Pipe channel** between the Python server and the Cheat Engine Lua bridge. It covers wire format, framing, and the libraries involved at each boundary.

For the threading model inside the Lua bridge (how the pipe messages are dispatched to the CE main thread), see [Lua Bridge Threading Model](#2.2). For the full list of commands that travel over these channels, see [MCP Tool Reference](#6).

---

## Overview of the Two Channels

The system has exactly two IPC boundaries. Each uses a different transport and framing convention.

**Two-Channel Overview**

```mermaid
flowchart LR
    subgraph "AI Agent"
        AGENT["Claude / Cursor / Copilot"]
    end

    subgraph "mcp_cheatengine.py"
        FASTMCP["FastMCP server\n(@mcp.tool() handlers)"]
        PIPECLIENT["pywin32 pipe client\n(win32file)"]
    end

    subgraph "ce_mcp_bridge.lua"
        PIPESERVER["Named pipe server\n(PipeWorker thread)"]
    end

    AGENT -- "Channel 1:\nJSON-RPC 2.0 over stdio\n(MCP protocol)" --> FASTMCP
    FASTMCP <--> PIPECLIENT
    PIPECLIENT -- "Channel 2:\nLength-prefixed JSON-RPC\nover named pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99" --> PIPESERVER
```

Sources: [README.md:55-78](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-50]()

---

## Channel 1 — MCP Protocol (JSON-RPC over stdio)

### Transport

The AI agent and `mcp_cheatengine.py` communicate exclusively over **standard I/O streams** (stdin/stdout). No network socket or named pipe is involved on this side. The agent launches the Python process according to the `mcp_config.json` entry and then reads/writes framed JSON-RPC messages to its stdio handles.

```json
{
  "servers": {
    "cheatengine": {
      "command": "python",
      "args": ["C:/path/to/MCP_Server/mcp_cheatengine.py"]
    }
  }
}
```

### Protocol

The protocol is the **Model Context Protocol (MCP)**, which is built on JSON-RPC 2.0. The `mcp` Python package (version ≥ 1.0.0, declared in [MCP_Server/requirements.txt:5]()) provides the `FastMCP` server implementation. Tool handlers are registered with the `@mcp.tool()` decorator in `mcp_cheatengine.py` and are invoked by the agent as named tool calls. Framing (message length delimiters, content-type headers) is handled internally by the `mcp` library; the application code does not interact with raw bytes on this channel.

| Attribute | Value |
|---|---|
| Transport | stdin / stdout (process stdio) |
| Framing | Handled by `mcp` library |
| Message format | JSON-RPC 2.0 |
| Library | `mcp >= 1.0.0` |
| Entry point | `mcp.run()` in `mcp_cheatengine.py` |

Sources: [MCP_Server/requirements.txt:4-5](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:52-56]()

---

## Channel 2 — Length-Prefixed JSON-RPC over Named Pipe

### Transport

`mcp_cheatengine.py` connects to `ce_mcp_bridge.lua` through a Windows named pipe. The pipe name is fixed:

```
\\.\pipe\CE_MCP_Bridge_v99
```

This is a **Windows-only** mechanism. The Python side opens the pipe using `pywin32` (`win32file`, declared in [MCP_Server/requirements.txt:8]()). The Lua side creates the pipe server and listens for connections in its `PipeWorker` thread.

### Wire Format

Every message on this channel — in both directions — is framed with a **4-byte little-endian unsigned integer length prefix** followed by a UTF-8 encoded JSON payload.

```
[ 4 bytes: payload length, little-endian uint32 ] [ N bytes: UTF-8 JSON ]
```

**Write path (Python → Lua):**

[MCP_Server/test_mcp.py:62-65]()

```
data   = json.dumps(request).encode('utf-8')
header = struct.pack('<I', len(data))          # 4-byte LE uint32
win32file.WriteFile(handle, header + data)
```

**Read path (Python ← Lua):**

[MCP_Server/test_mcp.py:67-70]()

```
_, resp_header = win32file.ReadFile(handle, 4)
resp_len       = struct.unpack('<I', resp_header)[0]
_, resp_data   = win32file.ReadFile(handle, resp_len)
response       = json.loads(resp_data.decode('utf-8'))
```

The same framing applies in the Lua-to-Python direction: the Lua bridge writes the 4-byte length header before the JSON response body.

### JSON-RPC Message Structure

Both request and response payloads conform to **JSON-RPC 2.0**.

**Request (Python → Lua):**

```json
{
  "jsonrpc": "2.0",
  "method": "read_memory",
  "params": { "address": "0x7FF600001000", "size": 16 },
  "id": 3
}
```

**Response (Lua → Python):**

```json
{
  "jsonrpc": "2.0",
  "result": { "success": true, "bytes": [77, 90, ...], "size": 16 },
  "id": 3
}
```

The `method` field names correspond 1-to-1 with the keys in the `commandHandlers` dispatch table inside `ce_mcp_bridge.lua`. The `id` field is a monotonically incrementing integer managed by the Python side (see `MCPTestClient.request_id` in [MCP_Server/test_mcp.py:35-36]()).

| Field | Type | Notes |
|---|---|---|
| `jsonrpc` | `"2.0"` (string) | Always this literal value |
| `method` | string | Matches a `commandHandlers` key in Lua |
| `params` | object | Tool-specific parameters |
| `id` | integer | Incremented per request; echoed in response |

Sources: [MCP_Server/test_mcp.py:51-71](), [MCP_Server/test_mcp.py:24](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:47-49]()

---

## Channel Comparison

| Property | Channel 1 (MCP stdio) | Channel 2 (Named Pipe) |
|---|---|---|
| Transport | Process stdin/stdout | `\\.\pipe\CE_MCP_Bridge_v99` |
| Framing | MCP library internal | 4-byte LE uint32 length prefix |
| Protocol | JSON-RPC 2.0 (MCP) | JSON-RPC 2.0 (custom) |
| Direction | Bidirectional | Bidirectional |
| Library (Python) | `mcp >= 1.0.0` | `pywin32 >= 306` (`win32file`) |
| Platform | Cross-platform | **Windows only** |
| Initiates connection | AI agent spawns Python | Python opens pipe after CE loads Lua |

Sources: [MCP_Server/requirements.txt:1-9](), [MCP_Server/test_mcp.py:14-20]()

---

## Code Entity Map

**Code entities involved in the protocol boundary**

```mermaid
flowchart TD
    subgraph "mcp_cheatengine.py"
        TOOL["@mcp.tool() handlers\n(43 registered tools)"]
        FASTMCP_RUN["mcp.run()"]
        TOOL --> FASTMCP_RUN
    end

    subgraph "pywin32 layer"
        WF_CREATE["win32file.CreateFile()\nopens named pipe"]
        WF_WRITE["win32file.WriteFile()\nwrites 4-byte header + JSON"]
        WF_READ["win32file.ReadFile()\nreads 4-byte header, then payload"]
    end

    subgraph "MCP_Server/test_mcp.py (reference client)"
        MCPCLIENT["MCPTestClient\n.connect()\n.send_command()\n.close()"]
        STRUCT_PACK["struct.pack('<I', len(data))\nbuilds 4-byte LE length header"]
        STRUCT_UNPACK["struct.unpack('<I', resp_header)\nparses 4-byte LE length header"]
        PIPE_NAME["PIPE_NAME\n\\\\.\\pipe\\CE_MCP_Bridge_v99"]
    end

    subgraph "ce_mcp_bridge.lua"
        PIPE_SERVER["CreateNamedPipe()\nserver-side creation"]
        CONNECT_PIPE["ConnectNamedPipe()\nwaits for client"]
        CMD_HANDLERS["commandHandlers[method]\ndispatch table"]
    end

    TOOL --> WF_WRITE
    WF_CREATE --> CONNECT_PIPE
    WF_WRITE --> PIPE_SERVER
    STRUCT_PACK --> WF_WRITE
    WF_READ --> STRUCT_UNPACK
    PIPE_SERVER --> CMD_HANDLERS
    MCPCLIENT --> WF_CREATE
    MCPCLIENT --> STRUCT_PACK
    PIPE_NAME --> WF_CREATE
```

Sources: [MCP_Server/test_mcp.py:31-75](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-50]()

---

## Request Lifecycle on the Named Pipe Channel

**Single request over the named pipe channel**

```mermaid
sequenceDiagram
    participant PY as "mcp_cheatengine.py"
    participant PIPE as "Named Pipe\nCE_MCP_Bridge_v99"
    participant LUA as "ce_mcp_bridge.lua\n(PipeWorker thread)"

    PY ->> PY: "Serialize JSON-RPC request\njson.dumps({jsonrpc,method,params,id})"
    PY ->> PY: "struct.pack('<I', len(data))\nbuild 4-byte LE header"
    PY ->> PIPE: "win32file.WriteFile(handle, header+data)"
    PIPE ->> LUA: "ReadFile() receives 4-byte header"
    LUA ->> LUA: "Read header → extract payload length"
    LUA ->> PIPE: "ReadFile() receives JSON payload"
    LUA ->> LUA: "json.decode → commandHandlers[method](params)"
    LUA ->> LUA: "Execute CE API, build result table"
    LUA ->> LUA: "json.encode(result) → prepend 4-byte header"
    LUA ->> PIPE: "WriteFile() sends header+JSON response"
    PIPE ->> PY: "win32file.ReadFile(handle, 4) → header"
    PY ->> PY: "struct.unpack('<I', resp_header)"
    PIPE ->> PY: "win32file.ReadFile(handle, resp_len) → payload"
    PY ->> PY: "json.loads(resp_data) → return to @mcp.tool() handler"
```

Sources: [MCP_Server/test_mcp.py:51-71](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-50]()

---

## pywin32 Dependency

The named pipe channel requires the `pywin32` package (`pywin32 >= 306`, [MCP_Server/requirements.txt:8]()). The relevant modules are:

| Module | Usage |
|---|---|
| `win32file` | `CreateFile`, `WriteFile`, `ReadFile`, `CloseHandle` |
| `win32pipe` | Imported in test client; pipe constants |
| `struct` | `pack`/`unpack` for the 4-byte length header |

The test client in [MCP_Server/test_mcp.py:14-20]() uses these imports directly and serves as a reference implementation of the wire protocol. The production Python server (`mcp_cheatengine.py`) uses the same underlying mechanism to connect to the pipe.

Because named pipes in this form are a Windows kernel object, **the entire bridge is Windows-only**. There is no fallback transport for other operating systems.

Sources: [MCP_Server/requirements.txt:7-8](), [MCP_Server/test_mcp.py:14-20](), [README.md:92-93]()

---

# Page: Lua Bridge Threading Model

# Lua Bridge Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [MCP_Server/ce_mcp_bridge.lua](MCP_Server/ce_mcp_bridge.lua)
- [README.md](README.md)

</details>



This page describes the two-thread architecture inside `MCP_Server/ce_mcp_bridge.lua` — specifically how blocking pipe I/O is isolated from the CE main thread, how the synchronized handoff works, and how resources are cleaned up on stop or reload.

For the wire format of messages passing through the pipe, see page [2.1](). For a broader description of all commands the bridge handles, see page [5]().

---

## Design Rationale

Cheat Engine's Lua environment runs on the same thread as the CE GUI. Any blocking operation — such as waiting for a client to connect or reading bytes from a pipe — would freeze the entire CE interface if executed on the main thread.

The bridge resolves this by spawning a dedicated background thread (`PipeWorker`) that owns all blocking I/O. CE API calls (memory reads, disassembly, breakpoints, DBVM) are unsafe to call from a background thread, so the worker thread delegates execution to the main thread via `thread.synchronize()` before returning the result.

This design is documented in the code at [MCP_Server/ce_mcp_bridge.lua:2165-2167]():

```
-- THREAD-BASED PIPE SERVER (NON-BLOCKING GUI)
-- Replaces v10 Timer architecture to prevent GUI Freezes.
-- I/O happens in Worker Thread. Execution happens in Main Thread.
```

---

## Thread Roles

| Thread | Code Symbol | Responsibilities |
|---|---|---|
| CE Main Thread | — (implicit) | Executes `executeCommand()`, all CE API calls, all `commandHandlers` functions |
| Background Worker | `PipeWorker` function | Creates pipe, waits for connections, reads/writes length-prefixed messages |
| Synchronization bridge | `thread.synchronize(fn)` | Posts a closure to the main thread, blocks the worker until the main thread returns |

Sources: [MCP_Server/ce_mcp_bridge.lua:2169-2264](), [MCP_Server/ce_mcp_bridge.lua:2218-2221]()

---

## Thread Architecture

**Figure 1: Two-Thread Architecture Mapped to Code Entities**

```mermaid
flowchart TD
    subgraph startup["Startup / Shutdown"]
        StartMCPBridge["StartMCPBridge()"]
        StopMCPBridge["StopMCPBridge()"]
        createThread["createThread(PipeWorker)"]
        StartMCPBridge --> StopMCPBridge
        StopMCPBridge --> createThread
    end

    subgraph worker["PipeWorker Thread  —  background"]
        outerLoop["outer while loop\nnot thread.Terminated"]
        createPipe["createPipe(PIPE_NAME, 65536, 65536)"]
        acceptConn["pipe.acceptConnection()\nBLOCKING"]
        innerLoop["inner while loop\npipe.Connected"]
        readHeader["pipe.readBytes(4)\nBLOCKING  4-byte LE length"]
        readPayload["pipe.readString(len)\nBLOCKING  JSON body"]
        sync["thread.synchronize(closure)\nBLOCKS worker until main returns"]
        writeResp["pipe.writeBytes + pipe.writeString\nlength-prefixed JSON response"]
        outerLoop --> createPipe --> acceptConn --> innerLoop
        innerLoop --> readHeader --> readPayload --> sync --> writeResp --> innerLoop
    end

    subgraph main["CE Main Thread"]
        GUI["CE GUI\nnormal operation continues"]
        execCmd["executeCommand(jsonRequest)"]
        dispatch["commandHandlers[method](params)"]
        ceapi["CE API\nreadBytes  disassemble\ndebug_setBreakpoint  dbvm_watch_writes"]
        execCmd --> dispatch --> ceapi
    end

    createThread --> outerLoop
    sync -->|"handoff: closure runs on main thread"| execCmd
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2169-2264](), [MCP_Server/ce_mcp_bridge.lua:2296-2313]()

---

## Startup: `StartMCPBridge`

`StartMCPBridge()` ([MCP_Server/ce_mcp_bridge.lua:2296-2313]()) is the entry point. It always begins by calling `StopMCPBridge()`, ensuring any previously running server (e.g., from a script reload) is fully torn down before continuing.

After cleanup, it sets `serverState.running = true` and creates the background thread:

```
serverState.workerThread = createThread(PipeWorker)
```

The `createThread` call passes the `PipeWorker` function as the thread body. The thread starts immediately and begins waiting for a named pipe connection.

---

## `PipeWorker` Thread: Blocking I/O

`PipeWorker` ([MCP_Server/ce_mcp_bridge.lua:2169-2264]()) runs two nested loops:

**Outer loop** — runs while `thread.Terminated` is false. Each iteration creates a fresh pipe instance:

```lua
local pipe = createPipe(PIPE_NAME, 65536, 65536)
```

The 64 KB read/write buffers are set here. The pipe reference is saved to `serverState.workerPipe` so `StopMCPBridge` can destroy it to unblock any pending I/O.

After creation, the thread calls `pipe.acceptConnection()`, which blocks until a client connects.

**Inner loop** — runs while `pipe.Connected` is true. Each iteration:

1. Reads a 4-byte little-endian length header with `pipe.readBytes(4)`.
2. Decodes the length: `len = b[1] + b[2]*256 + b[3]*65536 + b[4]*16777216`.
3. Reads the JSON payload with `pipe.readString(len)`.
4. Delegates to the main thread via `thread.synchronize`.
5. Writes the response back with `pipe.writeBytes` + `pipe.writeString`, also length-prefixed.

All five steps are sequential; only one command is ever in flight at a time. There is no concurrent access to `serverState` between threads during command execution.

Sources: [MCP_Server/ce_mcp_bridge.lua:2202-2245]()

---

## Main Thread Execution: `thread.synchronize` and `executeCommand`

The handoff line in `PipeWorker` is:

```lua
local response = nil
thread.synchronize(function()
    response = executeCommand(payload)
end)
```

([MCP_Server/ce_mcp_bridge.lua:2218-2221]())

`thread.synchronize` posts the closure to the main thread's message queue and **blocks the worker thread** until the main thread has executed the closure and returned. The worker thread is frozen for the duration.

`executeCommand` ([MCP_Server/ce_mcp_bridge.lua:2140-2161]()) does three things:

1. Decodes the JSON-RPC payload with `json.decode`.
2. Looks up the handler in `commandHandlers[method]`.
3. Calls the handler with `pcall`, catching any Lua errors.

The result is serialized back to JSON with `json.encode` and returned to the closure, which assigns it to `response`. The worker thread then writes `response` to the pipe.

Because all handler code runs on the main thread, every CE API function — `readBytes`, `disassemble`, `debug_setBreakpoint`, `dbvm_watch_writes`, etc. — is called in a thread-safe context.

Sources: [MCP_Server/ce_mcp_bridge.lua:2140-2161](), [MCP_Server/ce_mcp_bridge.lua:2061-2134]()

---

## Request Sequence Diagram

**Figure 2: Single Command Lifecycle Inside `ce_mcp_bridge.lua`**

```mermaid
sequenceDiagram
    participant PIPE as "Named Pipe\nCE_MCP_Bridge_v99"
    participant WORKER as "PipeWorker Thread"
    participant SYNC as "thread.synchronize"
    participant MAIN as "CE Main Thread\nexecuteCommand"
    participant CE as "CE API / Target Process"

    PIPE->>WORKER: "pipe.readBytes(4)  returns 4 bytes"
    WORKER->>WORKER: "decode length (LE 32-bit)"
    PIPE->>WORKER: "pipe.readString(len)  returns JSON payload"
    WORKER->>WORKER: "prepare closure: response = executeCommand(payload)"
    WORKER->>SYNC: "thread.synchronize(closure)"
    Note over WORKER: "worker thread BLOCKS here"
    SYNC->>MAIN: "closure posted to main thread message queue"
    MAIN->>MAIN: "json.decode(jsonRequest)"
    MAIN->>MAIN: "commandHandlers[method](params)"
    MAIN->>CE: "CE API call (readBytes, disassemble, etc.)"
    CE-->>MAIN: "result"
    MAIN->>MAIN: "json.encode(response_table)"
    MAIN-->>SYNC: "closure returns, response assigned"
    SYNC-->>WORKER: "thread.synchronize returns"
    WORKER->>PIPE: "pipe.writeBytes(4-byte length header)"
    WORKER->>PIPE: "pipe.writeString(JSON response)"
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2202-2245](), [MCP_Server/ce_mcp_bridge.lua:2140-2161]()

---

## Shared State: `serverState`

`serverState` ([MCP_Server/ce_mcp_bridge.lua:16-27]()) is a module-level Lua table accessible from both threads. Because `thread.synchronize` serializes access (the worker is blocked during every main-thread execution), there are no concurrent writes.

| Field | Type | Written By | Purpose |
|---|---|---|---|
| `running` | boolean | `StartMCPBridge` / `StopMCPBridge` | Overall server state flag |
| `connected` | boolean | `PipeWorker` | Tracks whether a client is currently connected |
| `workerThread` | thread object | `StartMCPBridge` | Handle to the background thread, used by `StopMCPBridge` to call `.terminate()` |
| `workerPipe` | pipe object | `PipeWorker` | Handle to the active pipe, used by `StopMCPBridge` to call `.destroy()` to unblock I/O |
| `breakpoints` | table | Command handlers (main thread) | Maps breakpoint IDs to `{address, slot, type}` |
| `breakpoint_hits` | table | Breakpoint callbacks (main thread) | Accumulated hit data per breakpoint ID |
| `hw_bp_slots` | table | Command handlers (main thread) | Tracks which of the 4 debug register slots are occupied |
| `active_watches` | table | Command handlers (main thread) | Maps address keys to `{id, physical, mode, start_time}` for DBVM watches |
| `scan_memscan` | object | `cmd_scan_all` / `cmd_next_scan` | Active `MemScan` instance |
| `scan_foundlist` | object | `cmd_scan_all` / `cmd_next_scan` | Active `FoundList` instance |

Sources: [MCP_Server/ce_mcp_bridge.lua:16-27](), [MCP_Server/ce_mcp_bridge.lua:2270-2313]()

---

## Shutdown: `StopMCPBridge`

`StopMCPBridge` ([MCP_Server/ce_mcp_bridge.lua:2270-2294]()) performs an ordered teardown:

**Figure 3: Shutdown and Cleanup Flow**

```mermaid
flowchart TD
    Stop["StopMCPBridge()"]
    terminate["serverState.workerThread.terminate()\nsignals thread.Terminated = true"]
    destroyPipe["serverState.workerPipe.destroy()\nunblocks any pending acceptConnection or readBytes"]
    nilThread["serverState.workerThread = nil\nserverState.running = false"]
    destroyTimer["serverState.timer.destroy()\nlegacy field from v10 timer architecture"]
    cleanup["cleanupZombieState()"]

    Stop --> terminate --> destroyPipe --> nilThread --> destroyTimer --> cleanup

    subgraph cleanupZombieState["cleanupZombieState()"]
        bps["iterate serverState.breakpoints\ndebug_removeBreakpoint(bp.address)"]
        watches["iterate serverState.active_watches\ndbvm_watch_disable(watch.id)"]
        scans["serverState.scan_memscan.destroy()\nserverState.scan_foundlist.destroy()"]
        reset["reset breakpoints  breakpoint_hits\nhw_bp_slots  active_watches to empty tables"]
        bps --> watches --> scans --> reset
    end
```

The `workerPipe.destroy()` call is the critical step for unblocking: if the worker thread is blocked inside `pipe.acceptConnection()` or `pipe.readBytes(4)`, destroying the pipe object causes those calls to return immediately, allowing the thread's `pcall` wrappers to catch the error and the outer `while` loop to exit.

`cleanupZombieState` ([MCP_Server/ce_mcp_bridge.lua:136-183]()) prevents "zombie" resources — hardware breakpoints or DBVM watches left active from a previous script load. It is called both on explicit stop and at the beginning of every `StartMCPBridge` call.

Sources: [MCP_Server/ce_mcp_bridge.lua:2270-2294](), [MCP_Server/ce_mcp_bridge.lua:136-183]()

---

## Why CE API Calls Must Run on the Main Thread

Cheat Engine's internal API functions (`readBytes`, `disassemble`, `debug_setBreakpoint`, `dbvm_watch_writes`, etc.) are not thread-safe. Calling them from a background thread can produce undefined behavior or access violations. The `thread.synchronize` pattern is the standard CE Lua mechanism for posting work to the main thread, analogous to `Synchronize` in Delphi's `TThread` class.

This constraint means the latency of any single command includes:
1. The time for `PipeWorker` to finish reading the pipe (worker thread).
2. The time for the main thread's message queue to pick up the closure.
3. The time for `commandHandlers[method]` to execute the CE API call (main thread).
4. The time for `PipeWorker` to write the response (worker thread).

The overall command latency target documented in `AI_Context/AI_Guide_MCP_Server_Implementation.md` is under 2 ms for simple read operations.

Sources: [AI_Context/AI_Guide_MCP_Server_Implementation.md:27-28](), [MCP_Server/ce_mcp_bridge.lua:2218-2221]()

---

# Page: Setup and Configuration

# Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [MCP_Server/requirements.txt](MCP_Server/requirements.txt)
- [README.md](README.md)

</details>



This page covers the end-to-end setup procedure for getting the Cheat Engine MCP Bridge running: prerequisites, Cheat Engine configuration, loading the Lua bridge, configuring the Python MCP server for your AI agent, and verifying connectivity. It also documents the critical safety setting that prevents system crashes.

For a conceptual explanation of how the three components communicate once running, see [Architecture](#2). For details on the Python server internals, see [Python MCP Server](#4). For the Lua bridge internals, see [Cheat Engine Lua Bridge](#5).

---

## Prerequisites

All three components must be present before starting. The system is **Windows-only** because the named pipe transport relies on the Win32 API via `pywin32`.

| Requirement | Minimum Version | Notes |
|---|---|---|
| Windows OS | Windows 10+ | Named pipes (`\\.\pipe\...`) are Win32-only |
| Cheat Engine | 7.x with DBVM support | Must be able to load and execute Lua scripts |
| Python | 3.10+ | Required by `mcp_cheatengine.py` |
| `mcp` package | >= 1.0.0 | MCP SDK for AI agent communication |
| `pywin32` | >= 306 | Win32 named pipe IPC |

Sources: [MCP_Server/requirements.txt:1-9](), [README.md:9](), [README.md:91-93]()

---

## Installation

Install the two Python dependencies from the included requirements file:

```
pip install -r MCP_Server/requirements.txt
```

Or individually:

```
pip install mcp pywin32
```

Sources: [README.md:83-89](), [MCP_Server/requirements.txt:1-9]()

---

## Step 1 — Enable DBVM in Cheat Engine

DBVM (the Ring -1 hypervisor) must be active before loading the Lua bridge. Without it, the DBVM tool category will be unavailable, and the bridge will skip those command handlers gracefully.

To activate DBVM:
1. Launch Cheat Engine.
2. Open **Settings → General** (or use the DBVM activation option in your CE build).
3. Confirm the DBVM/DBK kernel driver is loaded. CE will typically show a status indicator.

> Refer to your Cheat Engine build's documentation for the exact DBVM activation steps, as they vary by build.

Sources: [README.md:98-103](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:110-113]()

---

## Step 2 — Critical Safety Setting: Disable "Query Memory Region Routines"

> **⚠️ This must be done before scanning. Skipping this step can cause `CLOCK_WATCHDOG_TIMEOUT` BSODs.**

**Path:** Cheat Engine → Settings → Extra → **"Query memory region routines"** → **Disable**

| State | Effect |
|---|---|
| Enabled | Causes `CLOCK_WATCHDOG_TIMEOUT` BSODs when scanning pages protected by DBVM or anti-cheat |
| Disabled | Memory scanning works correctly and safely |

This setting causes CE to use its own kernel-level query routines which conflict with the DBVM hypervisor when they attempt to enumerate protected memory pages.

Sources: [README.md:162-168](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:6-10]()

---

## Step 3 — Load the Lua Bridge in Cheat Engine

The file `MCP_Server/ce_mcp_bridge.lua` must be loaded and executed inside the running Cheat Engine process. It starts the named pipe server that the Python MCP server connects to.

**Procedure:**
1. In Cheat Engine, go to **File → Execute Script**.
2. Open `MCP_Server/ce_mcp_bridge.lua`.
3. Click **Execute**.

On success, the Cheat Engine output window will display:

```
[MCP v11.4.0] Server started on \\.\pipe\CE_MCP_Bridge_v99
```

Internally, executing the script calls `StartMCPBridge()`, which creates the named pipe `\\.\pipe\CE_MCP_Bridge_v99` and spawns the `PipeWorker` background thread. See [Cheat Engine Lua Bridge](#5) for details on what happens inside.

**Component startup flow:**

```mermaid
flowchart TD
    A["Execute Script in CE"]
    B["StartMCPBridge() called"]
    C["Named pipe created:\n\\\\.\\pipe\\CE_MCP_Bridge_v99"]
    D["PipeWorker thread spawned\n(background, blocking I/O)"]
    E["CE main thread remains responsive"]
    F["Bridge ready — waiting for client"]

    A --> B --> C --> D --> E --> F
```

Sources: [README.md:98-103](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-49]()

---

## Step 4 — Configure the AI Agent MCP Client

Add the Python server to your AI agent's MCP configuration file (commonly `mcp_config.json` for Claude Desktop, Cursor, or similar MCP-compatible clients):

```json
{
  "servers": {
    "cheatengine": {
      "command": "python",
      "args": ["C:/path/to/MCP_Server/mcp_cheatengine.py"]
    }
  }
}
```

Replace `C:/path/to/MCP_Server/mcp_cheatengine.py` with the absolute path to the file on your system.

After saving, **restart the IDE or agent** to load the new MCP server configuration. The Python process (`mcp_cheatengine.py`) will be launched by the agent host; it does not need to be started manually.

Sources: [README.md:105-117]()

---

## Step 5 — Verify Connectivity with `ping`

Once both the Lua bridge is loaded in CE and the Python server is registered with your AI agent, use the `ping` tool to confirm end-to-end connectivity across both IPC boundaries.

**Expected response:**

```json
{"success": true, "version": "11.4.0", "message": "CE MCP Bridge Active"}
```

A successful `ping` confirms:
- The AI agent can reach `mcp_cheatengine.py` via MCP/stdio.
- `mcp_cheatengine.py` can reach the named pipe `\\.\pipe\CE_MCP_Bridge_v99`.
- The Lua bridge's `PipeWorker` thread is alive and dispatching to the CE main thread.

If `ping` fails, work through the connectivity chain described in the diagram below.

Sources: [README.md:119-123](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:143]()

---

## Connectivity Verification Flow

**Diagram: Component startup sequence and pipe name binding**

```mermaid
sequenceDiagram
    participant CE as "Cheat Engine"
    participant LUA as "ce_mcp_bridge.lua\nStartMCPBridge()"
    participant PIPE as "Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"
    participant PY as "mcp_cheatengine.py\nFastMCP"
    participant AI as "AI Agent"

    CE->>LUA: "Execute Script"
    LUA->>PIPE: "CreateNamedPipe()"
    LUA->>LUA: "Spawn PipeWorker thread"
    Note over PIPE: "Pipe listening"

    AI->>PY: "Start process via mcp_config.json"
    PY->>PIPE: "CreateFile() — connect to pipe"
    Note over PIPE: "Connection established"

    AI->>PY: "ping tool call (MCP/stdio)"
    PY->>PIPE: "Write [4-byte length][JSON-RPC]"
    PIPE->>LUA: "PipeWorker reads message"
    LUA->>CE: "synchronize to main thread"
    CE-->>LUA: "commandHandlers[ping](params)"
    LUA-->>PIPE: "Write [4-byte length][JSON response]"
    PIPE-->>PY: "Read response"
    PY-->>AI: "Return JSON string"
```

Sources: [README.md:54-78](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-73]()

---

## File and Component Mapping

**Diagram: Files involved in setup and their roles**

```mermaid
flowchart LR
    subgraph repo["Repository Root"]
        REQ["MCP_Server/requirements.txt\nmcp>=1.0.0\npywin32>=306"]
    end

    subgraph ce["Cheat Engine Process"]
        LUA["MCP_Server/ce_mcp_bridge.lua\nStartMCPBridge()\nPipeWorker thread\ncommandHandlers table"]
    end

    subgraph py["Python Process"]
        PY["MCP_Server/mcp_cheatengine.py\nFastMCP server\n43 @mcp.tool() handlers\npywin32 pipe client"]
    end

    subgraph agent["AI Agent Host"]
        CFG["mcp_config.json\ncommand: python\nargs: [path/mcp_cheatengine.py]"]
    end

    REQ -->|"pip install"| PY
    CFG -->|"launches"| PY
    PY <-->|"\\\\.\\pipe\\CE_MCP_Bridge_v99"| LUA
```

Sources: [README.md:190-202](), [MCP_Server/requirements.txt:1-9](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:46-49]()

---

## Configuration Summary

| Step | Action | Expected Outcome |
|---|---|---|
| 1 | Enable DBVM in CE | DBVM kernel driver loaded |
| 2 | Disable "Query memory region routines" in CE Settings → Extra | No BSODs during memory scans |
| 3 | File → Execute Script → `ce_mcp_bridge.lua` → Execute | `[MCP v11.4.0] Server started on \\.\pipe\CE_MCP_Bridge_v99` in output |
| 4 | Add `mcp_config.json` entry pointing to `mcp_cheatengine.py`, restart IDE | Python process starts on agent launch |
| 5 | Call `ping` tool from AI agent | `{"success": true, "version": "11.4.0", ...}` |

Sources: [README.md:81-131](), [README.md:162-168]()

---

## Common Issues

| Symptom | Likely Cause | Fix |
|---|---|---|
| `ping` returns error or times out | Lua bridge not loaded, or pipe not created | Re-execute `ce_mcp_bridge.lua` in CE |
| `CLOCK_WATCHDOG_TIMEOUT` BSOD during scan | "Query memory region routines" is enabled | Disable it in CE Settings → Extra |
| Python process not found by agent | Wrong path in `mcp_config.json` | Use an absolute path; verify with `python MCP_Server/mcp_cheatengine.py` manually |
| DBVM tools return errors | DBVM not activated | Enable DBVM in CE before loading the Lua script |
| Script reload causes game freeze | Active breakpoints or DBVM watches not cleaned up | The `cleanupZombieState()` routine handles this automatically on reload (v11.4.0+) |

Sources: [README.md:162-168](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:6-16](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:129-131]()

---

# Page: Python MCP Server

# Python MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)
- [MCP_Server/requirements.txt](MCP_Server/requirements.txt)
- [README.md](README.md)

</details>



This page documents `MCP_Server/mcp_cheatengine.py` — the Python process that sits between an AI agent and the Cheat Engine Lua bridge. It receives tool calls from the AI agent over stdio (MCP protocol), translates them into JSON-RPC messages, and forwards them to the Lua bridge over a Windows named pipe.

For the Lua side of the named pipe, see [Cheat Engine Lua Bridge](#5). For setup and configuration of the MCP client, see [Setup and Configuration](#3).

---

## Role in the Architecture

`mcp_cheatengine.py` is the middle layer in a three-hop pipeline:

**Diagram: mcp_cheatengine.py in Context**

```mermaid
flowchart LR
    AI["AI Agent\n(Claude / Cursor / Copilot)"]
    PY["mcp_cheatengine.py\n(FastMCP + CEBridgeClient)"]
    PIPE["Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"]
    LUA["ce_mcp_bridge.lua\n(PipeWorker + CE Main Thread)"]

    AI <-->|"JSON-RPC over stdio\n(MCP Protocol)"| PY
    PY <-->|"Length-prefixed JSON-RPC\n(pywin32)"| PIPE
    PIPE <-->|"Blocking I/O"| LUA
```

The file has three distinct responsibilities:
1. **Startup patches** — fix Windows stdio and stdout before anything else runs.
2. **Pipe client** — the `CEBridgeClient` class manages the named pipe connection.
3. **MCP server** — a `FastMCP` instance with 43 registered `@mcp.tool()` handlers.

Sources: [MCP_Server/mcp_cheatengine.py:1-140]()

---

## Startup Sequence and Windows Patches

The file's top section runs several patches before importing `FastMCP`. The order is significant — patches must be applied before the SDK is imported.

**Diagram: Startup Execution Order in mcp_cheatengine.py**

```mermaid
flowchart TD
    A["Module load begins"]
    B["Windows line-ending patch\nmsvcrt.setmode on stdin/stdout\nDefine _patched_stdio_server\nPatch mcp.server.stdio.stdio_server"]
    C["Stdout protection\n_mcp_stdout = sys.stdout\nsys.stdout = sys.stderr"]
    D["Import json, struct, time, traceback\nImport win32file, win32pipe, pywintypes\nImport FastMCP"]
    E["Patch fastmcp_server.stdio_server\n(second reference)"]
    F["Restore sys.stdout = _mcp_stdout"]
    G["Define debug_log, format_result\nDefine PIPE_NAME, MCP_SERVER_NAME\nInstantiate CEBridgeClient\nInstantiate FastMCP\nRegister 43 @mcp.tool() handlers"]
    H["__main__: mcp.run()"]

    A --> B --> C --> D --> E --> F --> G --> H
```

Sources: [MCP_Server/mcp_cheatengine.py:1-238]()

### Windows Line-Ending Fix

MCP communicates with the AI agent over stdio using newline-delimited JSON. On Windows, Python's default `TextIOWrapper` translates `\n` to `\r\n` on output, which causes the MCP SDK to emit `"invalid trailing data at the end of stream"` errors.

The fix is applied in [MCP_Server/mcp_cheatengine.py:12-75]():

1. `msvcrt.setmode` sets `stdin` and `stdout` to binary mode.
2. `_patched_stdio_server` is defined as an `@asynccontextmanager` that wraps `sys.stdin.buffer` and `sys.stdout.buffer` with `TextIOWrapper(encoding="utf-8", newline='\n')`.
3. `mcp_stdio.stdio_server` is replaced with `_patched_stdio_server`.
4. After `FastMCP` is imported, `fastmcp_server.stdio_server` is also patched, because the FastMCP module captures the reference to `stdio_server` at import time.

Both references must be patched because `FastMCP` caches the import separately from `mcp.server.stdio`.

### Stdout Protection

Any `print()` output on `sys.stdout` corrupts the MCP JSON-RPC stream. To prevent this:

- `_mcp_stdout` saves the real stdout before any imports run [MCP_Server/mcp_cheatengine.py:83-86]().
- `sys.stdout` is redirected to `sys.stderr` so stray prints from imported libraries go to logs.
- After imports complete, `sys.stdout` is restored to `_mcp_stdout` for use by the MCP SDK [MCP_Server/mcp_cheatengine.py:112]().

The `debug_log` helper always writes to `sys.stderr`, never to stdout, so it is safe to call at any point [MCP_Server/mcp_cheatengine.py:115-116]().

---

## Configuration Constants

| Constant | Value | Purpose |
|---|---|---|
| `PIPE_NAME` | `\\.\pipe\CE_MCP_Bridge_v99` | Named pipe endpoint, must match Lua bridge |
| `MCP_SERVER_NAME` | `"cheatengine"` | Name passed to `FastMCP()` constructor |

Sources: [MCP_Server/mcp_cheatengine.py:128-134]()

---

## CEBridgeClient

`CEBridgeClient` manages the named pipe connection to the Lua bridge. A single module-level instance `ce_client` is shared by all tool handlers.

**Diagram: CEBridgeClient Methods and Wire Format**

```mermaid
flowchart TD
    subgraph CEBridgeClient["CEBridgeClient (ce_client)"]
        connect["connect()\nwin32file.CreateFile\nOpens PIPE_NAME"]
        send_command["send_command(method, params)\nBuilds JSON-RPC request\nWrites 4-byte LE length header\nWrites JSON body\nReads 4-byte response header\nReads response body\nAuto-reconnects on failure"]
        close["close()\nwin32file.CloseHandle\nSets handle = None"]
    end

    WIRE["Named Pipe Wire Format\n[4-byte LE uint32 length][UTF-8 JSON body]"]
    RESP["JSON-RPC Response\n{jsonrpc, result} or {jsonrpc, error}"]

    send_command --> WIRE
    WIRE --> RESP
    RESP --> send_command
```

### `connect()`

Calls `win32file.CreateFile` with `GENERIC_READ | GENERIC_WRITE` on `PIPE_NAME`. Returns `True` on success, `False` on `pywintypes.error`. Does not raise; callers check the return value [MCP_Server/mcp_cheatengine.py:144-159]().

### `send_command(method, params)`

The main communication method [MCP_Server/mcp_cheatengine.py:161-222]():

1. Calls `connect()` if `self.handle` is `None`.
2. Builds a JSON-RPC 2.0 request dict: `{"jsonrpc": "2.0", "method": method, "params": params, "id": <timestamp_ms>}`.
3. Encodes to UTF-8, packs a 4-byte little-endian length header with `struct.pack('<I', len(req_json))`.
4. Writes header then body via two `win32file.WriteFile` calls.
5. Reads a 4-byte response header, unpacks the response length.
6. Enforces a 16 MB response size limit; closes and raises on overflow.
7. Reads the response body and `json.loads` it.
8. Returns `response['result']` on success or `{"success": False, "error": ...}` on a JSON-RPC error.
9. Retries up to 2 times (`max_retries = 2`) on pipe errors, closing and reconnecting between attempts.

### `close()`

Calls `win32file.CloseHandle` and sets `self.handle = None`. Safe to call when already closed [MCP_Server/mcp_cheatengine.py:224-230]().

---

## FastMCP Server and Tool Registration

`mcp = FastMCP(MCP_SERVER_NAME)` creates the MCP server instance [MCP_Server/mcp_cheatengine.py:238]().

Every tool is a plain Python function decorated with `@mcp.tool()`. The function's name becomes the tool name, its docstring becomes the tool description, and its type-annotated parameters define the tool's input schema. Each handler calls `ce_client.send_command(...)` and wraps the result in `format_result()`.

### `format_result(result)`

Converts the return value of `send_command` to a `str` for the MCP caller [MCP_Server/mcp_cheatengine.py:119-126]():

- `dict` → `json.dumps(result)` (no indentation, `ensure_ascii=False`)
- `str` → returned as-is
- anything else → `json.dumps(result)`

All 43 tools return `str`.

### Tool Categories

**Diagram: @mcp.tool() Handlers by Category**

```mermaid
flowchart TD
    mcp["FastMCP instance\nmcp = FastMCP('cheatengine')"]

    mcp --> PROC["Process & Modules"]
    mcp --> MEMR["Memory Read"]
    mcp --> MEMW["Memory Write"]
    mcp --> SCAN["Scanning"]
    mcp --> ANAL["Analysis"]
    mcp --> DEBUG["Debugging"]
    mcp --> REGION["Memory Regions"]
    mcp --> DBVM["DBVM / Ring-1"]
    mcp --> MISC["Miscellaneous"]

    PROC --> get_process_info
    PROC --> enum_modules
    PROC --> get_thread_list
    PROC --> get_symbol_address
    PROC --> get_address_info
    PROC --> get_rtti_classname

    MEMR --> read_memory
    MEMR --> read_integer
    MEMR --> read_string
    MEMR --> read_pointer
    MEMR --> read_pointer_chain
    MEMR --> checksum_memory

    MEMW --> write_integer
    MEMW --> write_memory
    MEMW --> write_string

    SCAN --> scan_all
    SCAN --> get_scan_results
    SCAN --> next_scan
    SCAN --> aob_scan
    SCAN --> search_string
    SCAN --> generate_signature

    ANAL --> disassemble
    ANAL --> get_instruction_info
    ANAL --> find_function_boundaries
    ANAL --> analyze_function
    ANAL --> find_references
    ANAL --> find_call_references
    ANAL --> dissect_structure

    DEBUG --> set_breakpoint
    DEBUG --> set_data_breakpoint
    DEBUG --> get_breakpoint_hits
    DEBUG --> remove_breakpoint
    DEBUG --> list_breakpoints
    DEBUG --> clear_all_breakpoints

    REGION --> get_memory_regions
    REGION --> enum_memory_regions_full

    DBVM --> get_physical_address
    DBVM --> start_dbvm_watch
    DBVM --> stop_dbvm_watch
    DBVM --> poll_dbvm_watch

    MISC --> evaluate_lua
    MISC --> auto_assemble
    MISC --> ping
```

Sources: [MCP_Server/mcp_cheatengine.py:240-491]()

### Tool Signatures

The table below lists every registered tool, its Python function signature, and the corresponding `send_command` method name it delegates to.

| Function | Key Parameters | `send_command` method |
|---|---|---|
| `get_process_info` | — | `get_process_info` |
| `enum_modules` | — | `enum_modules` |
| `get_thread_list` | — | `get_thread_list` |
| `get_symbol_address` | `symbol: str` | `get_symbol_address` |
| `get_address_info` | `address`, `include_modules`, `include_symbols`, `include_sections` | `get_address_info` |
| `get_rtti_classname` | `address: str` | `get_rtti_classname` |
| `read_memory` | `address: str`, `size: int = 256` | `read_memory` |
| `read_integer` | `address: str`, `type: str = "dword"` | `read_integer` |
| `read_string` | `address: str`, `max_length: int = 256`, `wide: bool = False` | `read_string` |
| `read_pointer` | `address: str`, `offsets: list[int] = None` | `read_pointer_chain` |
| `read_pointer_chain` | `base: str`, `offsets: list[int]` | `read_pointer_chain` |
| `checksum_memory` | `address: str`, `size: int` | `checksum_memory` |
| `scan_all` | `value: str`, `type: str = "exact"`, `protection: str = "+W-C"` | `scan_all` |
| `get_scan_results` | `max: int = 100` | `get_scan_results` |
| `next_scan` | `value: str`, `scan_type: str = "exact"` | `next_scan` |
| `write_integer` | `address: str`, `value: int`, `type: str = "dword"` | `write_integer` |
| `write_memory` | `address: str`, `bytes: list[int]` | `write_memory` |
| `write_string` | `address: str`, `value: str`, `wide: bool = False` | `write_string` |
| `aob_scan` | `pattern: str`, `protection: str = "+X"`, `limit: int = 100` | `aob_scan` |
| `search_string` | `string: str`, `wide: bool = False`, `limit: int = 100` | `search_string` |
| `generate_signature` | `address: str` | `generate_signature` |
| `get_memory_regions` | `max: int = 100` | `get_memory_regions` |
| `enum_memory_regions_full` | `max: int = 500` | `enum_memory_regions_full` |
| `disassemble` | `address: str`, `count: int = 20` | `disassemble` |
| `get_instruction_info` | `address: str` | `get_instruction_info` |
| `find_function_boundaries` | `address: str`, `max_search: int = 4096` | `find_function_boundaries` |
| `analyze_function` | `address: str` | `analyze_function` |
| `find_references` | `address: str`, `limit: int = 50` | `find_references` |
| `find_call_references` | `function_address: str`, `limit: int = 100` | `find_call_references` |
| `dissect_structure` | `address: str`, `size: int = 256` | `dissect_structure` |
| `set_breakpoint` | `address`, `id`, `capture_registers`, `capture_stack`, `stack_depth` | `set_breakpoint` |
| `set_data_breakpoint` | `address`, `id`, `access_type: str = "w"`, `size: int = 4` | `set_data_breakpoint` |
| `remove_breakpoint` | `id: str` | `remove_breakpoint` |
| `list_breakpoints` | — | `list_breakpoints` |
| `clear_all_breakpoints` | — | `clear_all_breakpoints` |
| `get_breakpoint_hits` | `id: str = None`, `clear: bool = False` | `get_breakpoint_hits` |
| `get_physical_address` | `address: str` | `get_physical_address` |
| `start_dbvm_watch` | `address: str`, `mode: str = "w"`, `max_entries: int = 1000` | `start_dbvm_watch` |
| `stop_dbvm_watch` | `address: str` | `stop_dbvm_watch` |
| `poll_dbvm_watch` | `address: str`, `max_results: int = 1000` | `poll_dbvm_watch` |
| `evaluate_lua` | `code: str` | `evaluate_lua` |
| `auto_assemble` | `script: str` | `auto_assemble` |
| `ping` | — | `ping` |

Sources: [MCP_Server/mcp_cheatengine.py:240-491]()

### `read_pointer` vs `read_pointer_chain`

`read_pointer` is a convenience wrapper [MCP_Server/mcp_cheatengine.py:295-301](). When called with no `offsets`, it passes `offsets=[0]` to the `read_pointer_chain` command on the Lua side. When called with offsets, it delegates directly to `read_pointer_chain`. Both tools resolve to the same Lua handler.

---

## Server Startup

The `__main__` block calls `mcp.run()` [MCP_Server/mcp_cheatengine.py:492-498]():

```
if __name__ == "__main__":
    mcp.run()
```

`mcp.run()` is the FastMCP entry point. It starts the patched `_patched_stdio_server` async context, begins listening for JSON-RPC messages on stdin, and dispatches each incoming tool call to the corresponding `@mcp.tool()` function. No explicit event loop setup is needed; FastMCP handles this internally.

Errors are caught and written to `sys.stderr` via `debug_log` and `traceback.print_exc`. The process exits on fatal errors.

Sources: [MCP_Server/mcp_cheatengine.py:492-498]()

---

## Dependencies

| Package | Minimum Version | Role |
|---|---|---|
| `mcp` | `>= 1.0.0` | `FastMCP` server, MCP protocol over stdio |
| `pywin32` | `>= 306` | `win32file`, `win32pipe`, `pywintypes` for named pipe I/O |

Install via:

```
pip install -r MCP_Server/requirements.txt
```

Sources: [MCP_Server/requirements.txt:1-8]()

---

# Page: Cheat Engine Lua Bridge

# Cheat Engine Lua Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/CE_LUA_Documentation.md](AI_Context/CE_LUA_Documentation.md)
- [MCP_Server/ce_mcp_bridge.lua](MCP_Server/ce_mcp_bridge.lua)
- [README.md](README.md)

</details>



This page documents `MCP_Server/ce_mcp_bridge.lua` — the Lua script that runs inside the Cheat Engine process. It creates and operates the named pipe server, dispatches incoming JSON-RPC commands to CE API calls, manages hardware breakpoints and DBVM watches, and ensures clean teardown on reload.

For the Python side of the pipe boundary (how commands are serialized and sent), see page [4](). For reference documentation on each individual tool exposed to the AI agent, see page [6]().

---

## Module-Level Constants and State

The script declares two module-level constants at the top:

[MCP_Server/ce_mcp_bridge.lua:12-13]()

| Name | Value | Purpose |
|---|---|---|
| `PIPE_NAME` | `"CE_MCP_Bridge_v99"` | Name of the Windows named pipe |
| `VERSION` | `"11.4.0"` | Version string included in `ping` responses |

All mutable runtime state is kept in a single table `serverState`:

[MCP_Server/ce_mcp_bridge.lua:16-27]()

| Field | Type | Purpose |
|---|---|---|
| `running` | boolean | Whether the bridge is active |
| `workerThread` | thread handle | Reference to `PipeWorker` thread |
| `workerPipe` | pipe handle | Current pipe instance (used to unblock blocking reads on stop) |
| `connected` | boolean | Whether a client is currently connected |
| `scan_memscan` | MemScan object | Active scan session (or `nil`) |
| `scan_foundlist` | FoundList object | Results of the active scan |
| `breakpoints` | table | Map of `bpId → {address, slot, type}` |
| `breakpoint_hits` | table | Map of `bpId → [{hitData}]` |
| `hw_bp_slots` | table | Map of slot index (1–4) → `{id, address}` |
| `active_watches` | table | Map of hex address string → `{id, physical, mode, start_time}` |

Sources: [MCP_Server/ce_mcp_bridge.lua:12-27]()

---

## Startup and Shutdown

**Startup/Shutdown control diagram:**

```mermaid
flowchart TD
    A["StartMCPBridge()"] --> B["StopMCPBridge()"]
    B --> C["workerThread.terminate()"]
    B --> D["workerPipe.destroy()"]
    B --> E["cleanupZombieState()"]
    E --> F["debug_removeBreakpoint() for each bp"]
    E --> G["dbvm_watch_disable() for each watch"]
    E --> H["scan_memscan.destroy()"]
    E --> I["Reset serverState tables"]
    A --> J["serverState.running = true"]
    A --> K["createThread(PipeWorker)"]
    K --> L["PipeWorker thread: blocking I/O loop"]
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2270-2316]()

### `StartMCPBridge()`

[MCP_Server/ce_mcp_bridge.lua:2296-2316]()

1. Calls `StopMCPBridge()` first, which in turn calls `cleanupZombieState()`. This guarantees a clean slate even when the script is re-executed without Cheat Engine being restarted.
2. Sets `serverState.running = true` and `serverState.connected = false`.
3. Calls `createThread(PipeWorker)` and stores the handle in `serverState.workerThread`.
4. The script's final line (`StartMCPBridge()`) auto-starts the bridge when the script is loaded via *File → Execute Script*.

### `StopMCPBridge()`

[MCP_Server/ce_mcp_bridge.lua:2270-2294]()

1. Calls `serverState.workerThread.terminate()`.
2. Calls `serverState.workerPipe.destroy()` to unblock any blocking `pipe.readBytes()` or `pipe.acceptConnection()` calls in the worker thread.
3. Calls `cleanupZombieState()`.

### `cleanupZombieState()`

[MCP_Server/ce_mcp_bridge.lua:136-183]()

Prevents resource leaks when the script is reloaded while breakpoints or watches are active.

- Iterates `serverState.breakpoints` and calls `debug_removeBreakpoint(bp.address)` for each.
- Iterates `serverState.active_watches` and calls `dbvm_watch_disable(watch.id)` for each.
- Calls `serverState.scan_memscan.destroy()` and `serverState.scan_foundlist.destroy()` if they exist.
- Resets all four tracking tables to empty.

---

## Threading Model

The bridge uses two threads: the OS-managed CE main thread (GUI thread) and a dedicated `PipeWorker` background thread. This separation keeps the CE GUI responsive during blocking pipe I/O.

**Threading model diagram:**

```mermaid
sequenceDiagram
    participant W as "PipeWorker Thread"
    participant P as "Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"
    participant M as "CE Main Thread"
    participant CE as "CE API / Target"

    W->>P: "createPipe(PIPE_NAME, 65536, 65536)"
    W->>P: "pipe.acceptConnection() [blocking]"
    P-->>W: "Client connected"
    W->>P: "pipe.readBytes(4) [blocking — length header]"
    P-->>W: "4-byte little-endian length"
    W->>P: "pipe.readString(len) [blocking — payload]"
    P-->>W: "JSON-RPC string"
    W->>M: "thread.synchronize(function() response = executeCommand(payload) end)"
    M->>CE: "commandHandlers[method](params)"
    CE-->>M: "result table"
    M-->>W: "response JSON string"
    W->>P: "pipe.writeBytes({b1,b2,b3,b4})"
    W->>P: "pipe.writeString(response)"
    W->>W: "loop: next readBytes(4)"
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2169-2264]()

### `PipeWorker` Thread

[MCP_Server/ce_mcp_bridge.lua:2169-2264]()

The worker runs in a loop:
1. Creates a fresh pipe instance via `createPipe(PIPE_NAME, 65536, 65536)` with 64 KB buffers.
2. Stores the pipe handle in `serverState.workerPipe` so `StopMCPBridge()` can destroy it remotely.
3. Calls `pipe.acceptConnection()` — blocking, waits for the Python client.
4. Once connected, reads the 4-byte little-endian length prefix, then reads that many bytes as the JSON-RPC payload string.
5. Calls `thread.synchronize(...)` to hand execution to the main thread, where `executeCommand(payload)` is called. This is the thread-safety boundary — all CE API calls happen on the main thread.
6. Writes the response back on the worker thread: 4-byte length followed by the JSON string.
7. On disconnect, destroys the pipe and sleeps 50 ms before recreating it to accept the next connection.

The 4-byte framing format is little-endian unsigned integer:

```
byte[0] = len % 256
byte[1] = floor(len / 256) % 256
byte[2] = floor(len / 65536) % 256
byte[3] = floor(len / 16777216) % 256
```

---

## Command Dispatch

### `executeCommand(jsonRequest)`

[MCP_Server/ce_mcp_bridge.lua:2140-2161]()

This function runs on the CE main thread (via `thread.synchronize`):
1. Decodes the JSON string using the embedded `json.decode`.
2. Extracts `method`, `params`, and `id` from the JSON-RPC 2.0 envelope.
3. Looks up `commandHandlers[method]`. If not found, returns a JSON-RPC error with code `-32601`.
4. Calls the handler with `pcall` to catch any Lua errors. On error, returns code `-32603`.
5. Wraps the handler result in `{ jsonrpc = "2.0", result = result, id = id }` and JSON-encodes it.

### `commandHandlers` Table

[MCP_Server/ce_mcp_bridge.lua:2061-2134]()

The dispatch table maps method name strings to handler functions. Several aliases exist:

| Alias | Canonical Handler |
|---|---|
| `read_bytes` | `cmd_read_memory` |
| `pattern_scan` | `cmd_aob_scan` |
| `set_execution_breakpoint` | `cmd_set_breakpoint` |
| `set_write_breakpoint` | `cmd_set_data_breakpoint` |
| `find_what_writes_safe` | `cmd_start_dbvm_watch` |
| `find_what_accesses_safe` | `cmd_start_dbvm_watch` |
| `get_watch_results` | `cmd_stop_dbvm_watch` |

**Complete handler map diagram:**

```mermaid
flowchart LR
    D["commandHandlers\ndispatch table"]

    D --> P["Process & Modules"]
    P --> p1["cmd_get_process_info"]
    P --> p2["cmd_enum_modules"]
    P --> p3["cmd_get_symbol_address"]

    D --> MR["Memory Read"]
    MR --> mr1["cmd_read_memory"]
    MR --> mr2["cmd_read_integer"]
    MR --> mr3["cmd_read_string"]
    MR --> mr4["cmd_read_pointer"]

    D --> MW["Memory Write"]
    MW --> mw1["cmd_write_integer"]
    MW --> mw2["cmd_write_memory"]
    MW --> mw3["cmd_write_string"]

    D --> SC["Scanning"]
    SC --> sc1["cmd_aob_scan"]
    SC --> sc2["cmd_scan_all"]
    SC --> sc3["cmd_next_scan"]
    SC --> sc4["cmd_get_scan_results"]
    SC --> sc5["cmd_search_string"]

    D --> AN["Analysis"]
    AN --> an1["cmd_disassemble"]
    AN --> an2["cmd_get_instruction_info"]
    AN --> an3["cmd_find_function_boundaries"]
    AN --> an4["cmd_analyze_function"]
    AN --> an5["cmd_find_references"]
    AN --> an6["cmd_find_call_references"]
    AN --> an7["cmd_dissect_structure"]
    AN --> an8["cmd_get_rtti_classname"]
    AN --> an9["cmd_generate_signature"]
    AN --> an10["cmd_get_address_info"]
    AN --> an11["cmd_checksum_memory"]

    D --> BP["Breakpoints"]
    BP --> bp1["cmd_set_breakpoint"]
    BP --> bp2["cmd_set_data_breakpoint"]
    BP --> bp3["cmd_get_breakpoint_hits"]
    BP --> bp4["cmd_remove_breakpoint"]
    BP --> bp5["cmd_list_breakpoints"]
    BP --> bp6["cmd_clear_all_breakpoints"]

    D --> DB["DBVM"]
    DB --> db1["cmd_get_physical_address"]
    DB --> db2["cmd_start_dbvm_watch"]
    DB --> db3["cmd_stop_dbvm_watch"]
    DB --> db4["cmd_poll_dbvm_watch"]

    D --> UT["Utility / Misc"]
    UT --> ut1["cmd_ping"]
    UT --> ut2["cmd_evaluate_lua"]
    UT --> ut3["cmd_auto_assemble"]
    UT --> ut4["cmd_get_thread_list"]
    UT --> ut5["cmd_get_memory_regions"]
    UT --> ut6["cmd_enum_memory_regions_full"]
    UT --> ut7["cmd_read_pointer_chain"]
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2061-2134]()

---

## Command Handler Categories

### Utility Functions

Helper functions used across many handlers:

| Function | Purpose |
|---|---|
| `toHex(num)` | Formats a number as `0xADDRESS`, with 32-bit and 64-bit cases |
| `log(msg)` | Prints `[MCP v11.4.0] msg` to CE console |
| `getArchInfo()` | Returns `{is64bit, ptrSize, stackPtr, instPtr}` using `targetIs64Bit()` |
| `captureRegisters()` | Captures all CPU registers (x86 or x64 set) as hex strings |
| `captureStack(depth)` | Reads `depth` pointer-sized values from the current stack pointer |

[MCP_Server/ce_mcp_bridge.lua:33-129]()

### Process and Module Handlers

**`cmd_get_process_info`** ([MCP_Server/ce_mcp_bridge.lua:295-398]()):
- Calls `reinitializeSymbolhandler()` first.
- Calls `enumModules(pid)`, falls back to `enumModules()`.
- If both return empty results, executes an AOB scan for `"4D 5A 90 00 03 00 00 00"` (the MZ PE header signature) and reads module names from each PE's Export Directory at `addr + peOffset + 0x78` (export RVA) and `+ 0x0C` (name RVA). This is the anti-cheat fallback path.

**`cmd_enum_modules`** ([MCP_Server/ce_mcp_bridge.lua:400-478]()): Same dual-path strategy as above. Uses `enumModules()` with optional PID, falls back to MZ AOB scan with export directory name reading.

**`cmd_get_symbol_address`** ([MCP_Server/ce_mcp_bridge.lua:480-489]()): Calls `getAddressSafe(symbol)`.

### Memory Read Handlers

[MCP_Server/ce_mcp_bridge.lua:492-597]()

| Handler | CE API Used |
|---|---|
| `cmd_read_memory` | `readBytes(addr, size, true)` — returns table of bytes |
| `cmd_read_integer` | `readBytes`, `readSmallInteger`, `readInteger`, `readQword`, `readFloat`, `readDouble` depending on `type` param |
| `cmd_read_string` | `readString(addr, maxlen, wide)` with non-printable character sanitization |
| `cmd_read_pointer` | `readPointer(addr)` — automatically selects `readQword` or `readInteger` based on target architecture |

`cmd_read_pointer` ([MCP_Server/ce_mcp_bridge.lua:568-597]()) follows a chain of offsets: for each offset, it reads a pointer at the current address and adds the offset, recording each intermediate address in `path`.

### Memory Write Handlers

[MCP_Server/ce_mcp_bridge.lua:724-789]()

All write handlers use `pcall` to catch write failures and return `{success=false, error=...}` on failure.

| Handler | CE API Used |
|---|---|
| `cmd_write_integer` | `writeByte`, `writeSmallInteger`, `writeInteger`, `writeQword`, `writeFloat`, `writeDouble` |
| `cmd_write_memory` | `writeBytes(addr, bytes)` |
| `cmd_write_string` | `writeString(addr, str, wide)` |

### Scanning Handlers

[MCP_Server/ce_mcp_bridge.lua:601-721]()

**`cmd_scan_all`**: Creates a `createMemScan()` object, calls `ms.firstScan(...)`. The scan is always capped to user-mode space (`0x7FFFFFFFFFFFFFFF`) to prevent BSODs in kernel/guard regions. The scan state is stored in `serverState.scan_memscan` and `serverState.scan_foundlist`.

**`cmd_next_scan`**: Calls `ms.nextScan(...)` on the stored `serverState.scan_memscan`. Replaces `serverState.scan_foundlist` with a fresh `createFoundList(ms)`.

**`cmd_aob_scan`**: Calls `AOBScan(pattern, protection)` and returns up to `limit` addresses from the result's string list. Always calls `.destroy()` on the result to free memory.

**Scan type mapping:**

| `scan_type` param | CE constant |
|---|---|
| `exact` (default) | `soExactValue` |
| `increased` | `soIncreasedValue` |
| `decreased` | `soDecreasedValue` |
| `changed` | `soChanged` |
| `unchanged` | `soUnchanged` |
| `bigger` | `soBiggerThan` |
| `smaller` | `soSmallerThan` |

### Disassembly and Analysis Handlers

[MCP_Server/ce_mcp_bridge.lua:796-1029]()

**`cmd_disassemble`**: Iterates `count` instructions starting at `addr`. For each: calls `disassemble(currentAddr)`, `getInstructionSize(currentAddr)`, and `readBytes` for the raw bytes. Advances `currentAddr` by instruction size.

**`cmd_find_function_boundaries`** and **`cmd_analyze_function`**: Both scan backwards from the query address looking for known function prologues:

| Prologue pattern | Type |
|---|---|
| `55 8B EC` | `x86_standard` (push ebp; mov ebp, esp) |
| `55 48 89 E5` | `x64_standard` (push rbp; mov rbp, rsp) |
| `48 83 EC xx` | `x64_leaf` (sub rsp, imm8) |

`cmd_analyze_function` then walks forward from the detected start, detecting `E8` (relative CALL) and `FF /2` (indirect CALL) instructions, and terminates at `0xC3`/`0xC2` (RET).

**`cmd_find_references`** and **`cmd_find_call_references`**: Both use `AOBScan`. `cmd_find_references` converts the target address to a little-endian byte pattern and scans executable memory. `cmd_find_call_references` scans for `E8 ?? ?? ?? ??` (all relative CALLs), then computes each target via `callAddr + 5 + relOffset` and filters for matches.

**`cmd_dissect_structure`** ([MCP_Server/ce_mcp_bridge.lua:1432-1479]()):
1. Creates a temporary structure via `createStructure("MCP_TempStruct")`.
2. Calls `struct:autoGuess(address, 0, size)`.
3. Reads back `struct.Count` and each `struct.Element[i]` for offset, name, vartype, bytesize, and current value.
4. Calls `struct:removeFromGlobalStructureList()` to clean up.

**`cmd_get_rtti_classname`** ([MCP_Server/ce_mcp_bridge.lua:1636-1660]()): Directly calls `getRTTIClassName(address)`.

**`cmd_generate_signature`** ([MCP_Server/ce_mcp_bridge.lua:1729-1769]()): Calls `getUniqueAOB(addr)`, which returns an AOB string and an offset. Returns a `usage_hint` string describing how to use the signature with `aob_scan`.

### Breakpoint Handlers

[MCP_Server/ce_mcp_bridge.lua:1120-1300]()

Both `cmd_set_breakpoint` and `cmd_set_data_breakpoint` use hardware debug registers (`bpmDebugRegister`). This is the anti-cheat-safe method — no software INT3 bytes are written to the target's memory.

**Hardware slot tracking:**

The bridge tracks 4 available hardware BP slots in `serverState.hw_bp_slots`. Before setting any breakpoint, it scans slots 1–4 for the first free entry. If all four are occupied, it returns an error.

**`cmd_set_breakpoint`** ([MCP_Server/ce_mcp_bridge.lua:1121-1177]()):
```
debug_setBreakpoint(addr, 1, bptExecute, bpmDebugRegister, callback)
```
The callback captures registers via `captureRegisters()`, optionally captures the stack via `captureStack(depth)`, appends to `serverState.breakpoint_hits[bpId]`, then calls `debug_continueFromBreakpoint(co_run)`.

**`cmd_set_data_breakpoint`** ([MCP_Server/ce_mcp_bridge.lua:1179-1235]()):
```
debug_setBreakpoint(addr, size, bpType, bpmDebugRegister, callback)
```
`bpType` mapping: `"w"` → `bptWrite`, `"r"` or `"rw"` → `bptAccess`. The callback also reads the current value at `addr` and disassembles the instruction pointer at hit time.

**`cmd_get_breakpoint_hits`** ([MCP_Server/ce_mcp_bridge.lua:1255-1275]()): Returns all accumulated hits for a given `bpId` (or all breakpoints if `bpId` is omitted). Optionally clears the hit list (`clear` defaults to `true`).

### DBVM Hypervisor Handlers

[MCP_Server/ce_mcp_bridge.lua:1774-2055]()

DBVM tools operate at Ring -1 (hypervisor level), making them invisible to anti-cheat software. They require the DBK kernel driver to be loaded.

**DBVM handler flow diagram:**

```mermaid
flowchart TD
    S["cmd_start_dbvm_watch(params)"]
    S --> C1["dbk_initialized() check"]
    C1 -->|"false"| E1["error: DBK not loaded"]
    C1 -->|"true"| C2["dbvm_initialized() check"]
    C2 -->|"false"| TI["pcall(dbvm_initialize)"]
    TI -->|"still false"| E2["error: DBVM not running"]
    TI -->|"true"| PA
    C2 -->|"true"| PA["dbk_getPhysicalAddress(addr)"]
    PA -->|"nil or 0"| E3["error: page not in RAM"]
    PA -->|"phys addr"| DW["dbvm_watch_writes / dbvm_watch_reads / dbvm_watch_executes"]
    DW --> ST["serverState.active_watches[watchKey] = {id, physical, mode, start_time}"]

    P["cmd_poll_dbvm_watch(params)"]
    P --> LK["lookup serverState.active_watches[watchKey]"]
    LK --> RL["dbvm_watch_retrievelog(watch_id)"]
    RL --> RS["return hits array, watch stays active"]

    X["cmd_stop_dbvm_watch(params)"]
    X --> LK2["lookup serverState.active_watches[watchKey]"]
    LK2 --> RL2["dbvm_watch_retrievelog(watch_id)"]
    RL2 --> DD["dbvm_watch_disable(watch_id)"]
    DD --> CL["serverState.active_watches[watchKey] = nil"]
    CL --> RR["return hits + duration"]
```

**`cmd_get_physical_address`** ([MCP_Server/ce_mcp_bridge.lua:1781-1811]()): Calls `dbk_getPhysicalAddress(addr)`. Fails gracefully if the DBK driver is not loaded.

**`cmd_start_dbvm_watch`** ([MCP_Server/ce_mcp_bridge.lua:1817-1920]()):
- Safety checks: `dbk_initialized()`, `dbvm_initialized()` (attempts `dbvm_initialize` if needed).
- Resolves the physical address via `dbk_getPhysicalAddress`.
- Sets watch options bitmask: `1` (log multiple) + `2` (whole page) + `8` (stack context) = `11`.
- Calls one of `dbvm_watch_writes`, `dbvm_watch_reads`, or `dbvm_watch_executes` based on `mode` param.
- Stores the returned `watch_id` in `serverState.active_watches`.

**`cmd_poll_dbvm_watch`** ([MCP_Server/ce_mcp_bridge.lua:1924-1987]()): Calls `dbvm_watch_retrievelog(watch_id)` without disabling the watch. Returns register snapshots from each log entry. Used for continuous monitoring.

**`cmd_stop_dbvm_watch`** ([MCP_Server/ce_mcp_bridge.lua:1991-2055]()): Calls `dbvm_watch_retrievelog`, then `dbvm_watch_disable`, then removes the entry from `serverState.active_watches`. Returns all hits with disassembled instruction text.

### Miscellaneous Handlers

| Handler | CE API | Notes |
|---|---|---|
| `cmd_ping` | `getOpenedProcessID()`, `os.time()` | Returns version, timestamp, PID |
| `cmd_evaluate_lua` | `loadstring(code)` + `pcall` | Compiles and runs arbitrary Lua in CE context |
| `cmd_auto_assemble` | `autoAssemble(script)` | Runs CE Auto Assembler scripts |
| `cmd_get_thread_list` | `createStringlist()`, `getThreadlist(list)` | Returns thread IDs |
| `cmd_get_memory_regions` | `getMemoryProtection(addr)` | Samples specific base addresses + MZ scan results |
| `cmd_enum_memory_regions_full` | `enumMemoryRegions()` | Full VirtualQuery-style enumeration |
| `cmd_checksum_memory` | `md5memory(address, size)` | Returns MD5 hash of a memory region |
| `cmd_read_pointer_chain` | `readPointer(addr)` | Follows multi-level pointer chain, records each step |
| `cmd_get_address_info` | `getNameFromAddress(...)`, `inModule(addr)` | Symbolic name (e.g. `game.exe+0x1000`) for raw address |
| `cmd_search_string` | Converts to hex, calls `AOBScan` | Supports wide-char by appending `00` after each byte |

Sources: [MCP_Server/ce_mcp_bridge.lua:1385-1425](), [MCP_Server/ce_mcp_bridge.lua:1504-1583]()

---

## Embedded JSON Library

[MCP_Server/ce_mcp_bridge.lua:188-289]()

The script includes a complete pure-Lua JSON encoder/decoder in the `json` table (`json.encode`, `json.decode`). This avoids any external dependency inside CE's Lua environment. The encoder handles `nil` → `null`, tables as arrays or objects, strings with escape sequences, and numbers (NaN/infinity → `null`). The decoder handles all JSON value types including nested structures.

---

## CE API Reference Summary

The following CE global functions and constants are used directly by `ce_mcp_bridge.lua`:

| CE API Symbol | Used by |
|---|---|
| `targetIs64Bit()` | `getArchInfo`, `captureRegisters`, multiple handlers |
| `readBytes`, `readInteger`, `readQword`, `readFloat`, `readDouble`, `readString`, `readSmallInteger`, `readPointer` | memory read handlers |
| `writeBytes`, `writeInteger`, `writeQword`, `writeFloat`, `writeDouble`, `writeString`, `writeByte`, `writeSmallInteger` | memory write handlers |
| `AOBScan(pattern, flags)` | `cmd_aob_scan`, `cmd_find_references`, `cmd_find_call_references`, `cmd_search_string`, enum fallbacks |
| `disassemble(addr)`, `getInstructionSize(addr)`, `getPreviousOpcode(addr)` | disassembly handlers |
| `createMemScan()`, `createFoundList(ms)` | `cmd_scan_all`, `cmd_next_scan` |
| `enumModules(pid)`, `enumMemoryRegions()` | module/region handlers |
| `getOpenedProcessID()`, `reinitializeSymbolhandler()` | `cmd_get_process_info`, `cmd_ping` |
| `getAddressSafe(string)`, `getNameFromAddress(...)`, `inModule(addr)` | address resolution |
| `getRTTIClassName(addr)` | `cmd_get_rtti_classname` |
| `createStructure(name)`, `struct:autoGuess(addr, 0, size)` | `cmd_dissect_structure` |
| `getUniqueAOB(addr)` | `cmd_generate_signature` |
| `md5memory(addr, size)` | `cmd_checksum_memory` |
| `getMemoryProtection(addr)`, `getMemoryProtection(addr)` | `cmd_get_memory_regions` |
| `autoAssemble(script)` | `cmd_auto_assemble` |
| `debug_setBreakpoint(addr, size, trigger, method, fn)` | breakpoint handlers |
| `debug_removeBreakpoint(addr)` | `cmd_remove_breakpoint`, `cleanupZombieState` |
| `debug_continueFromBreakpoint(co_run)` | breakpoint callbacks |
| `bpmDebugRegister`, `bptExecute`, `bptWrite`, `bptAccess` | breakpoint constants |
| `dbk_initialized()`, `dbk_getPhysicalAddress(addr)` | DBVM handlers |
| `dbvm_initialized()`, `dbvm_initialize()` | DBVM handlers |
| `dbvm_watch_writes(phys, 1, opts, max)`, `dbvm_watch_reads`, `dbvm_watch_executes` | `cmd_start_dbvm_watch` |
| `dbvm_watch_retrievelog(id)` | `cmd_poll_dbvm_watch`, `cmd_stop_dbvm_watch` |
| `dbvm_watch_disable(id)` | `cmd_stop_dbvm_watch`, `cleanupZombieState` |
| `createThread(fn)`, `thread.synchronize(fn)`, `thread.terminate()` | `PipeWorker`, `StartMCPBridge`, `StopMCPBridge` |
| `createPipe(name, rbuf, wbuf)` | `PipeWorker` |
| `createStringlist()`, `getThreadlist(list)` | `cmd_get_thread_list` |
| `EAX`…`R15`, `RSP`, `RIP`, `EFLAGS` | `captureRegisters` (CE debug globals) |

Sources: [MCP_Server/ce_mcp_bridge.lua:1-2316](), [AI_Context/CE_LUA_Documentation.md:54-128](), [AI_Context/CE_LUA_Documentation.md:786-848]()

---

# Page: MCP Tool Reference

# MCP Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This page is the top-level index for all 43 MCP tools exposed by the Cheat Engine MCP Bridge. Each tool is a Python function registered with the `@mcp.tool()` decorator in `MCP_Server/mcp_cheatengine.py`. When an AI agent calls a tool, the function serializes the call and forwards it through `CEBridgeClient.send_command()` to the Lua bridge running inside Cheat Engine.

This page provides a categorized summary table of all 43 tools with one-line descriptions and key parameter notes. Detailed parameter documentation, return field schemas, and behavioral notes are in the sub-pages below.

- For how tools are registered and dispatched at the Python layer, see [Python MCP Server](#4).
- For how the Lua bridge handles each command method name, see [Cheat Engine Lua Bridge](#5).
- For communication protocol and wire format details, see [Communication Protocol](#2.1).

---

## Tool Dispatch Architecture

Every MCP tool follows the same dispatch path. The function name used in Python (e.g., `read_memory`) becomes the `method` field in the JSON-RPC request sent over the named pipe.

**Diagram: From AI Tool Call to CE API — Code Entity Path**

```mermaid
flowchart LR
    AGENT["AI Agent"] -->|"MCP JSON-RPC over stdio"| FastMCP

    subgraph py["MCP_Server/mcp_cheatengine.py"]
        FastMCP["FastMCP('cheatengine')\nline 238"]
        handler["@mcp.tool() handler fn\ne.g. read_memory(address, size)"]
        fmt["format_result()\nline 119-126"]
        send_cmd["CEBridgeClient.send_command(method, params)\nline 161-222"]
        FastMCP -->|"routes call"| handler
        handler --> fmt
        fmt --> send_cmd
    end

    send_cmd -->|"4-byte length header + JSON body\n\\\\.\\pipe\\CE_MCP_Bridge_v99"| commandHandlers

    subgraph lua["MCP_Server/ce_mcp_bridge.lua"]
        commandHandlers["commandHandlers[method](params)"]
    end
```

Sources: [MCP_Server/mcp_cheatengine.py:119-126](), [MCP_Server/mcp_cheatengine.py:140-222](), [MCP_Server/mcp_cheatengine.py:238]()

---

## Tool Taxonomy

All 43 `@mcp.tool()` function names, organized by category and sub-page reference.

**Diagram: 43 @mcp.tool() Functions by Category**

```mermaid
flowchart TD
    TOOLS["43 @mcp.tool() handlers\nmcp_cheatengine.py"]

    TOOLS --> UTIL["Utility and Process — §6.1"]
    TOOLS --> MEMRW["Memory Read and Write — §6.2"]
    TOOLS --> SCAN["Scanning — §6.3"]
    TOOLS --> ANAL["Analysis and Disassembly — §6.4"]
    TOOLS --> DEBUG["Debugging and Breakpoints — §6.5"]
    TOOLS --> DBVM["DBVM Hypervisor — §6.6"]

    UTIL --> ping
    UTIL --> evaluate_lua
    UTIL --> auto_assemble
    UTIL --> get_process_info
    UTIL --> enum_modules
    UTIL --> get_thread_list
    UTIL --> get_symbol_address
    UTIL --> get_address_info

    MEMRW --> read_memory
    MEMRW --> read_integer
    MEMRW --> read_string
    MEMRW --> read_pointer
    MEMRW --> read_pointer_chain
    MEMRW --> checksum_memory
    MEMRW --> write_integer
    MEMRW --> write_memory
    MEMRW --> write_string

    SCAN --> scan_all
    SCAN --> get_scan_results
    SCAN --> next_scan
    SCAN --> aob_scan
    SCAN --> search_string
    SCAN --> generate_signature

    ANAL --> disassemble
    ANAL --> get_instruction_info
    ANAL --> find_function_boundaries
    ANAL --> analyze_function
    ANAL --> find_references
    ANAL --> find_call_references
    ANAL --> dissect_structure
    ANAL --> get_rtti_classname
    ANAL --> get_memory_regions
    ANAL --> enum_memory_regions_full

    DEBUG --> set_breakpoint
    DEBUG --> set_data_breakpoint
    DEBUG --> get_breakpoint_hits
    DEBUG --> remove_breakpoint
    DEBUG --> list_breakpoints
    DEBUG --> clear_all_breakpoints

    DBVM --> get_physical_address
    DBVM --> start_dbvm_watch
    DBVM --> stop_dbvm_watch
    DBVM --> poll_dbvm_watch
```

Sources: [MCP_Server/mcp_cheatengine.py:242-491](), [AI_Context/MCP_Bridge_Command_Reference.md:1-50]()

---

## Tool Summary Tables

### Utility and Process Tools — [Section 6.1](#6.1)

These tools handle connectivity verification, process inspection, symbol resolution, and scripting.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `ping` | — | Verify bridge connectivity; returns version string |
| `get_process_info` | — | Returns process name, PID, main module address, module list; falls back to PE Export Directory scan if `enumModules()` is blocked |
| `enum_modules` | — | Lists all loaded modules with base addresses and sizes |
| `get_thread_list` | — | Returns IDs of all threads in the attached process |
| `get_symbol_address` | `symbol: str` | Resolves a symbol name (e.g., `"kernel32.GetProcAddress"`) to an address |
| `get_address_info` | `address`, `include_modules`, `include_symbols`, `include_sections` | Reverse of `get_symbol_address`; returns symbolic name for a raw address |
| `evaluate_lua` | `code: str` | Executes arbitrary Lua code inside Cheat Engine; returns the result as a string |
| `auto_assemble` | `script: str` | Runs a Cheat Engine Auto Assembler script (code caves, patches, hooks) |

Sources: [MCP_Server/mcp_cheatengine.py:242-270](), [MCP_Server/mcp_cheatengine.py:477-491](), [AI_Context/MCP_Bridge_Command_Reference.md:26-106]()

---

### Memory Read and Write Tools — [Section 6.2](#6.2)

Read and write operations on target process memory. Pointer operations use the CE `readPointer()` API, which automatically selects 4-byte or 8-byte reads based on the target's architecture.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `read_memory` | `address`, `size=256` | Reads raw bytes; returns hex string and byte array. Max size 65536 bytes |
| `read_integer` | `address`, `type="dword"` | Reads a numeric value. Types: `byte`, `word`, `dword`, `qword`, `float`, `double` |
| `read_string` | `address`, `max_length=256`, `wide=False` | Reads null-terminated ASCII or UTF-16 string |
| `read_pointer` | `address`, `offsets=None` | Reads a pointer (4 or 8 bytes). With offsets, delegates to `read_pointer_chain` |
| `read_pointer_chain` | `base`, `offsets: list[int]` | Follows a multi-level pointer chain; returns each step in the chain |
| `checksum_memory` | `address`, `size` | Returns MD5 hash of a memory region; useful for detecting code modification |
| `write_integer` | `address`, `value`, `type="dword"` | Writes a numeric value. Same types as `read_integer`, plus `float` and `double` |
| `write_memory` | `address`, `bytes: list[int]` | Writes a raw byte array to memory |
| `write_string` | `address`, `value: str`, `wide=False` | Writes an ASCII or UTF-16 string to memory |

Sources: [MCP_Server/mcp_cheatengine.py:279-342](), [AI_Context/MCP_Bridge_Command_Reference.md:109-268]()

---

### Scanning Tools — [Section 6.3](#6.3)

Value-based and pattern-based memory scanning. `scan_all` and `next_scan` operate on CE's internal scan state; results persist between calls. Scanning kernel memory without the proper settings can cause BSODs — see [Setup and Configuration](#3).

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `scan_all` | `value: str`, `type="exact"`, `protection="+W-C"` | Initiates a memory scan. Types: `exact`, `string`, `array`. Scans writable, non-copy-on-write pages by default |
| `get_scan_results` | `max=100` | Returns addresses from the most recent `scan_all` |
| `next_scan` | `value: str`, `scan_type="exact"` | Filters the existing scan. Types: `exact`, `increased`, `decreased`, `changed`, `unchanged`, `bigger`, `smaller` |
| `aob_scan` | `pattern: str`, `protection="+X"`, `limit=100` | Scans for an Array of Bytes pattern. Use `??` as a wildcard (e.g., `"48 89 5C ?? 24"`) |
| `search_string` | `string: str`, `wide=False`, `limit=100` | Searches for a text string in memory |
| `generate_signature` | `address: str` | Calls `getUniqueAOB()` to generate a unique AOB pattern for the address. **Warning: can take several minutes** |

Sources: [MCP_Server/mcp_cheatengine.py:315-358](), [AI_Context/MCP_Bridge_Command_Reference.md:271-363]()

---

### Analysis and Disassembly Tools — [Section 6.4](#6.4)

Code analysis, disassembly, cross-reference resolution, structure introspection, and memory region enumeration.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `disassemble` | `address`, `count=20` | Disassembles `count` instructions starting at `address`; returns address, bytes, mnemonic, and size per instruction |
| `get_instruction_info` | `address` | Returns detailed info for one instruction: mnemonic, size, `is_call`, `is_jump`, `is_ret` flags |
| `find_function_boundaries` | `address`, `max_search=4096` | Walks backward and forward from an address to find the enclosing function's start and end |
| `analyze_function` | `address` | Disassembles a function and collects all CALL instructions (direct E8 and indirect FF/2) |
| `find_references` | `address`, `limit=50` | Finds all instructions in memory that reference the given address |
| `find_call_references` | `function_address`, `limit=100` | Finds all CALL sites that target a specific function |
| `dissect_structure` | `address`, `size=256` | Runs CE's `autoGuess()` on a memory region to infer field types (pointer, int, float, etc.) |
| `get_rtti_classname` | `address` | Reads C++ RTTI metadata from an object pointer to identify the class name |
| `get_memory_regions` | `max=100` | Returns nearby readable memory regions using page protection sampling |
| `enum_memory_regions_full` | `max=500` | Full process memory map via CE's native `EnumMemoryRegions`; includes `state`, `protect`, `type` fields |

Sources: [MCP_Server/mcp_cheatengine.py:361-405](), [AI_Context/MCP_Bridge_Command_Reference.md:388-739]()

---

### Debugging and Breakpoint Tools — [Section 6.5](#6.5)

All breakpoints use hardware debug registers (`DR0`–`DR3`). This makes them non-intrusive and invisible to software-based anti-cheat. The CPU enforces a maximum of 4 concurrent hardware breakpoints.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `set_breakpoint` | `address`, `id=None`, `capture_registers=True`, `capture_stack=False`, `stack_depth=16` | Sets a hardware execution breakpoint; logs hits without suspending the process |
| `set_data_breakpoint` | `address`, `id=None`, `access_type="w"`, `size=4` | Sets a hardware watchpoint. `access_type`: `"r"`, `"w"`, or `"rw"`. `size`: 1, 2, or 4 bytes |
| `get_breakpoint_hits` | `id=None`, `clear=False` | Returns logged hits for a specific breakpoint ID, or all breakpoints if `id` is omitted |
| `remove_breakpoint` | `id: str` | Removes one breakpoint by ID and frees its debug register slot |
| `list_breakpoints` | — | Returns all active breakpoints with their IDs, addresses, types, and slot numbers |
| `clear_all_breakpoints` | — | Removes every active breakpoint and frees all debug register slots |

Sources: [MCP_Server/mcp_cheatengine.py:409-448](), [AI_Context/MCP_Bridge_Command_Reference.md:554-684]()

---

### DBVM Hypervisor Tools — [Section 6.6](#6.6)

These tools operate at Ring -1 via the DBVM hypervisor and the DBK kernel driver. Memory access monitoring performed at this level is invisible to the guest OS and anti-cheat software. DBVM must be enabled in Cheat Engine settings before calling these tools.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `get_physical_address` | `address: str` | Translates a virtual memory address to its physical RAM address |
| `start_dbvm_watch` | `address`, `mode="w"`, `max_entries=1000` | Begins hypervisor-level monitoring on an address. `mode`: `"r"`, `"w"`, `"rw"`, `"x"` |
| `stop_dbvm_watch` | `address: str` | Stops monitoring and returns all logged accesses (instruction address, disassembly, register state) |
| `poll_dbvm_watch` | `address`, `max_results=1000` | Reads current watch log **without** stopping the watch; returns register state at each hit |

Sources: [MCP_Server/mcp_cheatengine.py:452-473](), [AI_Context/MCP_Bridge_Command_Reference.md:956-1041]()

---

## Common Response Format

Every tool returns a JSON string produced by `format_result()` ([MCP_Server/mcp_cheatengine.py:119-126]()). The JSON always contains a `success` field.

**On success:**
```json
{ "success": true, ...tool-specific fields... }
```

**On failure:**
```json
{ "success": false, "error": "description of failure" }
```

| Error String | Meaning |
|---|---|
| `"Invalid address"` | Address string could not be parsed |
| `"Failed to read at 0x..."` | Memory at that address is not readable |
| `"No free hardware breakpoint slots"` | All 4 DR0–DR3 registers are in use |
| `"DBK driver not loaded"` | DBVM/DBK kernel driver is not initialized |
| `"DBVM watch returned nil"` | DBVM is not activated in CE settings |

`CEBridgeClient.send_command()` enforces a 16 MB maximum response size ([MCP_Server/mcp_cheatengine.py:193]()). Responses exceeding this limit raise a `ConnectionError` in the Python layer before the result reaches the AI agent.

Sources: [MCP_Server/mcp_cheatengine.py:119-126](), [MCP_Server/mcp_cheatengine.py:193](), [AI_Context/MCP_Bridge_Command_Reference.md:1083-1100]()

---

# Page: Utility and Process Tools

# Utility and Process Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)

</details>



This page documents the tools that establish connectivity, inspect the attached process, and provide general-purpose scripting access. These are the foundational tools called at the start of most analysis sessions before any memory operations are performed.

For tools that read or write memory values, see page [6.2](). For scanning tools, see page [6.3](). For analysis and disassembly, see page [6.4]().

---

## Tool Overview

| Tool | Python Function | Pipe Command | Parameters |
|---|---|---|---|
| `ping` | `ping()` | `ping` | none |
| `get_process_info` | `get_process_info()` | `get_process_info` | none |
| `enum_modules` | `enum_modules()` | `enum_modules` | none |
| `get_thread_list` | `get_thread_list()` | `get_thread_list` | none |
| `get_symbol_address` | `get_symbol_address(symbol)` | `get_symbol_address` | `symbol` |
| `get_address_info` | `get_address_info(address, ...)` | `get_address_info` | `address`, `include_modules`, `include_symbols`, `include_sections` |
| `evaluate_lua` | `evaluate_lua(code)` | `evaluate_lua` | `code` |

All functions are registered with `@mcp.tool()` in `MCP_Server/mcp_cheatengine.py` and delegate to `ce_client.send_command()`. The `format_result()` helper serializes the response dict to a JSON string before returning to the AI agent.

Sources: [MCP_Server/mcp_cheatengine.py:242-255](), [MCP_Server/mcp_cheatengine.py:478-490]()

---

## Dispatch Path

The following diagram shows exactly which code symbols are involved when an AI agent calls one of these tools.

**Diagram: Utility Tool Call Dispatch**

```mermaid
flowchart LR
    subgraph "AI Agent"
        A["MCP tool call"]
    end

    subgraph "mcp_cheatengine.py"
        B1["ping()"]
        B2["get_process_info()"]
        B3["enum_modules()"]
        B4["get_thread_list()"]
        B5["get_symbol_address(symbol)"]
        B6["get_address_info(address,...)"]
        B7["evaluate_lua(code)"]
        CC["CEBridgeClient.send_command()"]
        FR["format_result()"]
        B1 & B2 & B3 & B4 & B5 & B6 & B7 --> CC
        CC --> FR
    end

    subgraph "Named Pipe: CE_MCP_Bridge_v99"
        PIPE["length-prefixed JSON-RPC"]
    end

    subgraph "ce_mcp_bridge.lua"
        DISP["commandHandlers dispatch table"]
    end

    A --> B1
    FR --> PIPE
    PIPE --> DISP
```

Sources: [MCP_Server/mcp_cheatengine.py:119-126](), [MCP_Server/mcp_cheatengine.py:161-222](), [MCP_Server/mcp_cheatengine.py:242-255](), [MCP_Server/mcp_cheatengine.py:478-490]()

---

## `ping`

**Purpose**: Verify the MCP bridge pipe is live and get version metadata.

**Parameters**: None

**Python function**: `ping()` — [MCP_Server/mcp_cheatengine.py:488-490]()

**Returns**:

| Field | Type | Description |
|---|---|---|
| `success` | bool | Always `true` if bridge is running |
| `version` | string | Bridge version string (e.g. `"11.3.1"`) |
| `timestamp` | int | Unix timestamp from CE |
| `message` | string | `"CE MCP Bridge alive"` |

**Usage note**: Call `ping` first before any other operation. A failed `ping` means the Lua bridge is not running in Cheat Engine, or the pipe `CE_MCP_Bridge_v99` is not connected. See page [3]() for setup instructions.

Sources: [MCP_Server/mcp_cheatengine.py:488-490](), [AI_Context/MCP_Bridge_Command_Reference.md:27-43]()

---

## `get_process_info`

**Purpose**: Returns metadata about the process currently attached in Cheat Engine, including architecture, module list, and main module base address.

**Parameters**: None

**Python function**: `get_process_info()` — [MCP_Server/mcp_cheatengine.py:243-245]()

**Returns**:

| Field | Type | Description |
|---|---|---|
| `success` | bool | Operation status |
| `process_name` | string | Executable name (e.g. `"L2.exe"`) |
| `process_id` | int | OS process ID |
| `main_module_address` | string | Hex base address of the main executable |
| `module_count` | int | Number of modules found |
| `modules` | array | List of module objects (see below) |

Each module object in `modules`:

| Field | Type | Description |
|---|---|---|
| `name` | string | Module filename |
| `address` | string | Hex base address |
| `size` | int | Module size in bytes |
| `source` | string | Either `"enumModules"` or `"export_directory"` (see below) |

### Anti-Cheat Fallback: PE Export Directory

When the standard `enumModules()` CE API call is blocked by anti-cheat software, the Lua bridge falls back to scanning memory for PE headers and reading the export directory name field from each valid PE image. Modules found this way have `"source": "export_directory"` in the response. This is reflected in the `source` field of each module entry.

**Diagram: get_process_info Module Enumeration Paths**

```mermaid
flowchart TD
    START["commandHandlers[get_process_info](params)"]
    TRY["Call CE enumModules()"]
    CHECK{"modules returned?"}
    NORMAL["Build module list\nsource = 'enumModules'"]
    FALLBACK["AOB scan for PE headers\nRead Export Directory name\nsource = 'export_directory'"]
    MERGE["Merge results\nDetect targetIs64Bit\nReturn JSON"]

    START --> TRY --> CHECK
    CHECK -->|"yes"| NORMAL --> MERGE
    CHECK -->|"nil or blocked"| FALLBACK --> MERGE
```

**Note on `targetIs64Bit`**: The response indirectly encodes architecture. Callers should check the `arch` field or the pointer size implied by addresses. Per best practices (see [AI_Context/MCP_Bridge_Command_Reference.md:1102-1113]()), always call `get_process_info` early to confirm whether the target is 32-bit or 64-bit before making pointer operations.

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:48-68](), [MCP_Server/mcp_cheatengine.py:243-245]()

---

## `enum_modules`

**Purpose**: List all modules (DLLs and the main executable) currently loaded in the target process.

**Parameters**: None

**Python function**: `enum_modules()` — [MCP_Server/mcp_cheatengine.py:248-250]()

**Returns**:

| Field | Type | Description |
|---|---|---|
| `success` | bool | Operation status |
| `count` | int | Number of modules found |
| `modules` | array | List of `{name, address, size}` objects |

`enum_modules` and `get_process_info` both return module data, but `enum_modules` is a focused call that returns only the module list without the broader process metadata. It uses the same `enumModules()` CE API call path.

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:72-88](), [MCP_Server/mcp_cheatengine.py:248-250]()

---

## `get_thread_list`

**Purpose**: Return the list of thread IDs in the attached process.

**Parameters**: None

**Python function**: `get_thread_list()` — [MCP_Server/mcp_cheatengine.py:253-255]()

**Returns**:

| Field | Type | Description |
|---|---|---|
| `success` | bool | Operation status |
| `count` | int | Number of threads |
| `threads` | array | Array of thread ID strings |

Thread IDs returned here can be used as identifiers when correlating breakpoint hits (see page [6.5]()) with specific threads.

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:798-810](), [MCP_Server/mcp_cheatengine.py:253-255]()

---

## `get_symbol_address` and `get_address_info`

These two tools are inverses of each other. `get_symbol_address` resolves a name to a numeric address; `get_address_info` resolves a numeric address to a symbolic name.

### `get_symbol_address`

**Purpose**: Resolve a symbolic name to a memory address.

**Python function**: `get_symbol_address(symbol: str)` — [MCP_Server/mcp_cheatengine.py:258-260]()

**Parameters**:

| Name | Type | Required | Description |
|---|---|---|---|
| `symbol` | string | Yes | Symbol string, e.g. `"kernel32.GetProcAddress"` or `"L2.exe+0x1000"` |

**Returns**:

| Field | Type | Description |
|---|---|---|
| `success` | bool | Operation status |
| `symbol` | string | The input symbol string |
| `address` | string | Resolved hex address |

### `get_address_info`

**Purpose**: Convert a raw address to a human-readable symbolic name. This is the reverse lookup from `get_symbol_address`.

**Python function**: `get_address_info(address, include_modules, include_symbols, include_sections)` — [MCP_Server/mcp_cheatengine.py:263-270]()

**Parameters**:

| Name | Type | Required | Default | Description |
|---|---|---|---|---|
| `address` | string | Yes | — | Hex address to look up |
| `include_modules` | bool | No | `true` | Whether to include module context |
| `include_symbols` | bool | No | `true` | Whether to include symbol names |
| `include_sections` | bool | No | `false` | Whether to include PE section names |

**Returns**:

| Field | Type | Description |
|---|---|---|
| `success` | bool | Operation status |
| `address` | string | The queried address |
| `symbolic_name` | string | Human-readable name, e.g. `"L2.exe+1000"` |
| `is_in_module` | bool | Whether the address falls inside a known module |

**Diagram: Symbol Resolution Round-Trip**

```mermaid
flowchart LR
    SYMNAME["Symbol string\ne.g. 'kernel32.GetProcAddress'"]
    ADDR["Numeric address\ne.g. '0x76001234'"]

    SYMNAME -->|"get_symbol_address(symbol)"| ADDR
    ADDR -->|"get_address_info(address)"| SYMNAME
```

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:90-104](), [AI_Context/MCP_Bridge_Command_Reference.md:884-904](), [MCP_Server/mcp_cheatengine.py:258-270]()

---

## `evaluate_lua`

**Purpose**: Execute arbitrary Lua code inside the Cheat Engine process. The code runs in the CE main thread context (same thread that handles all other CE API calls), giving full access to every CE global function and object.

**Python function**: `evaluate_lua(code: str)` — [MCP_Server/mcp_cheatengine.py:478-480]()

**Parameters**:

| Name | Type | Required | Description |
|---|---|---|---|
| `code` | string | Yes | Lua source code to execute. Use `return` to pass a value back. |

**Returns**:

| Field | Type | Description |
|---|---|---|
| `success` | bool | `true` if execution did not throw |
| `result` | string | String representation of the return value, or `""` if nothing returned |

**Examples**:

```
evaluate_lua(code="return 1 + 1")
→ {"success": true, "result": "2"}

evaluate_lua(code="return getAddress('kernel32.dll')")
→ {"success": true, "result": "0x76000000"}
```

**Caution**: Because the code executes synchronously in the CE main thread via the `synchronizeMainThread` handoff (see page [2.2]()), any blocking call or infinite loop inside the Lua code will stall the entire bridge until CE's execution engine returns. Avoid long-running computations. Do not call blocking I/O inside the snippet.

`evaluate_lua` can call any of the CE Lua API functions documented in page [7](), including `readBytes`, `writeBytes`, `AOBScan`, `disassemble`, and the debugger globals. This makes it the escape hatch for operations not covered by the other 42 tools.

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:742-766](), [MCP_Server/mcp_cheatengine.py:478-480]()

---

## Typical Session Opening Sequence

**Diagram: Recommended Tool Call Order at Session Start**

```mermaid
sequenceDiagram
    participant "AI Agent"
    participant "ping()"
    participant "get_process_info()"
    participant "get_symbol_address()"

    "AI Agent"->>"ping()": "Verify bridge is alive"
    "ping()">>"AI Agent": "{success, version, timestamp}"
    "AI Agent">>"get_process_info()": "Confirm attached process"
    "get_process_info()">>"AI Agent": "{process_name, main_module_address, modules[]}"
    "AI Agent">>"get_symbol_address()": "Resolve entry point symbol"
    "get_symbol_address()">>"AI Agent": "{address}"
```

The standard sequence is:
1. `ping` — confirm the pipe is connected
2. `get_process_info` — identify the target process name, architecture, and module base addresses
3. `get_symbol_address` (if needed) — resolve a known export or offset to a concrete address before calling memory or analysis tools

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:1102-1113](), [MCP_Server/mcp_cheatengine.py:488-490](), [MCP_Server/mcp_cheatengine.py:243-260]()

---

## Error Handling

All tools in this group return `{"success": false, "error": "<message>"}` on failure. Common failure cases:

| Error Message | Cause |
|---|---|
| `"Cheat Engine Bridge (v11/v99) is not running (Pipe not found)."` | `CE_MCP_Bridge_v99` pipe not yet created; Lua script not loaded in CE |
| `"Incomplete response header from CE."` | Pipe read returned fewer than 4 bytes; CE may have crashed |
| `"Invalid address"` | Address parameter could not be parsed by the Lua bridge |

The `CEBridgeClient.send_command()` method performs up to 2 retry attempts on pipe communication failures before raising a `ConnectionError` to the MCP tool handler. See [MCP_Server/mcp_cheatengine.py:163-222]() for the retry loop.

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:1083-1099](), [MCP_Server/mcp_cheatengine.py:163-222]()

---

# Page: Memory Read and Write Tools

# Memory Read and Write Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)

</details>



This page documents the nine memory I/O tools exposed by the MCP bridge: six read tools (`read_memory`, `read_integer`, `read_string`, `read_pointer`, `read_pointer_chain`, `checksum_memory`) and three write tools (`write_integer`, `write_memory`, `write_string`). Each tool maps to a command handler in `ce_mcp_bridge.lua` and is registered as an `@mcp.tool()` in `mcp_cheatengine.py`.

This page covers only direct memory read and write operations. For scanning operations that search across ranges of memory, see [Scanning Tools](#6.3). For the general tool index, see [MCP Tool Reference](#6).

---

## How a Memory Tool Call Flows

Every memory tool follows the same path: the AI agent calls an MCP tool → `mcp_cheatengine.py` serializes it into a JSON-RPC message and sends it over the named pipe → `ce_mcp_bridge.lua` dispatches it to the CE API → the result is returned as JSON. See [Architecture](#2) and [Communication Protocol](#2.1) for the full protocol detail.

**Diagram: Memory Tool Call Path**

```mermaid
flowchart LR
    subgraph "AI Agent"
        A["read_memory(address, size)"]
    end
    subgraph "mcp_cheatengine.py"
        B["@mcp.tool() read_memory\nline 280"]
        C["CEBridgeClient.send_command\n(\"read_memory\", {address, size})"]
    end
    subgraph "Named Pipe"
        D["JSON-RPC: {method: \"read_memory\", params: {...}}"]
    end
    subgraph "ce_mcp_bridge.lua"
        E["commandHandlers[\"read_memory\"](params)"]
        F["readBytes(addr, size)"]
    end
    A --> B --> C --> D --> E --> F
```

Sources: [MCP_Server/mcp_cheatengine.py:279-311](), [AI_Context/MCP_Bridge_Command_Reference.md:111-130]()

---

## Read Tools

### `read_memory`

Reads a raw byte sequence from the target process.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `address` | string/int | Yes | — | Starting memory address (hex string or integer) |
| `size` | int | No | 256 | Number of bytes to read (max 65 536) |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | `true` on success |
| `address` | string | Address as hex string |
| `length` | int | Actual bytes read |
| `hex` | string | Space-separated hex bytes (e.g. `"4D 5A 90 00"`) |
| `bytes` | array | Raw byte values as integers |

**Example response:**
```json
{
  "success": true,
  "address": "0x00400000",
  "length": 16,
  "hex": "4D 5A 90 00 03 00 00 00",
  "bytes": [77, 90, 144, 0, 3, 0, 0, 0]
}
```

The Python-side registration is at [MCP_Server/mcp_cheatengine.py:280-282]().

---

### `read_integer`

Reads a typed numeric value from memory. Supports both integer and floating-point types.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `address` | string/int | Yes | — | Memory address |
| `type` | string | No | `"dword"` | See type table below |

**Supported types:**

| Type value | Size | Signed | Notes |
|------------|------|--------|-------|
| `"byte"` | 1 byte | Unsigned | 0–255 |
| `"word"` | 2 bytes | Unsigned | 0–65 535 |
| `"dword"` | 4 bytes | Unsigned | Default |
| `"qword"` | 8 bytes | Unsigned | 64-bit integer |
| `"float"` | 4 bytes | — | IEEE 754 single-precision |
| `"double"` | 8 bytes | — | IEEE 754 double-precision |

> **Note:** `float` and `double` are only supported by `read_integer` and `write_integer`; they are not valid for `read_memory` or `read_pointer`.

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | — |
| `address` | string | Address as hex string |
| `value` | number | Numeric value (may be float) |
| `hex` | string | Hex representation of the raw value |

The Python-side registration is at [MCP_Server/mcp_cheatengine.py:285-287]().

---

### `read_string`

Reads a null-terminated string from memory. Supports both narrow (ASCII/UTF-8) and wide (UTF-16) strings.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `address` | string/int | Yes | — | Start address of the string |
| `max_length` | int | No | 256 | Maximum characters to read before stopping |
| `wide` | bool | No | `false` | If `true`, reads UTF-16 (2 bytes per character) |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | — |
| `address` | string | Address as hex string |
| `value` | string | The decoded string content |
| `wide` | bool | Reflects the `wide` parameter used |

The Python-side registration is at [MCP_Server/mcp_cheatengine.py:290-292]().

---

### `read_pointer`

Reads a single pointer value, automatically handling 32-bit (4-byte) and 64-bit (8-byte) targets. Uses the CE API `readPointer()` internally, which selects the pointer width based on the attached process architecture.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `address` | string/int | Yes | Address of the pointer to read |
| `offsets` | array | No | If provided, delegates to `read_pointer_chain` |

**Implementation detail:** In `mcp_cheatengine.py`, `read_pointer` always sends the `read_pointer_chain` command. If no `offsets` are passed, it uses `offsets=[0]` (a single-step dereference with no offset). If offsets are supplied, it forwards them directly. See [MCP_Server/mcp_cheatengine.py:295-301]().

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | — |
| `address` | string | The address read from |
| `pointer` | string | The dereferenced pointer value as hex |
| `arch` | string | `"x86"` or `"x64"` — reflects detected architecture |

**Diagram: `readPointer()` Architecture Abstraction**

```mermaid
flowchart TD
    subgraph "ce_mcp_bridge.lua"
        RP["readPointer(addr)"]
        B32["Read 4 bytes\n(32-bit target)"]
        B64["Read 8 bytes\n(64-bit target)"]
        CHECK["targetIs64Bit?"]
    end
    RP --> CHECK
    CHECK -->|"false"| B32
    CHECK -->|"true"| B64
    B32 --> R["Return pointer value"]
    B64 --> R
```

Sources: [MCP_Server/mcp_cheatengine.py:295-306](), [AI_Context/MCP_Bridge_Command_Reference.md:176-195](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:39-44]()

---

### `read_pointer_chain`

Follows a multi-level pointer chain. Starting from `base`, it dereferences a pointer and adds each subsequent offset, reporting every step. All dereferences use `readPointer()` for automatic 32/64-bit width handling.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `base` | string/int | Yes | Starting address or symbol name |
| `offsets` | array of int | Yes | List of integer offsets to apply at each step |

**Chain traversal algorithm:**

1. Read a pointer at `base` → call this `ptr`.
2. For each offset `o` in `offsets`: add `o` to `ptr`, then dereference again.
3. The final result is the value at the last resolved address.

**Diagram: Pointer Chain Traversal**

```mermaid
flowchart LR
    BASE["base address\n(e.g. 0x00400000)"]
    STEP0["readPointer(base)\n→ ptr0"]
    STEP1["ptr0 + offsets[0]\nreadPointer(ptr0+off)\n→ ptr1"]
    STEP2["ptr1 + offsets[1]\nreadPointer(ptr1+off)\n→ final_address"]
    FINAL["final_value\n(read at final_address)"]
    BASE --> STEP0 --> STEP1 --> STEP2 --> FINAL
```

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | — |
| `base` | string | The starting address |
| `offsets` | array | The offsets array that was applied |
| `final_address` | string | The address resolved at the end of the chain |
| `final_value` | number | The value read at `final_address` |
| `arch` | string | `"x86"` or `"x64"` |
| `chain` | array | Step-by-step trace (see below) |

**`chain` array element format:**

| Field | Type | Description |
|-------|------|-------------|
| `step` | int | Step index (0-based) |
| `address` | string | Address at this step |
| `offset_applied` | int | Offset added at this step (absent on step 0) |
| `read_value` | string | Pointer value read at this address |

**Example response:**
```json
{
  "success": true,
  "base": "0x00400000",
  "offsets": [60, 0, 24],
  "final_address": "0x12345678",
  "final_value": 100,
  "arch": "x86",
  "chain": [
    {"step": 0, "address": "0x00400000", "read_value": "0x00500000"},
    {"step": 1, "address": "0x00500000", "offset_applied": 60, "read_value": "0x00600000"},
    {"step": 2, "address": "0x00600018", "offset_applied": 24, "read_value": "0x12345678"}
  ]
}
```

The Python-side registration is at [MCP_Server/mcp_cheatengine.py:303-306]().

---

### `checksum_memory`

Calculates the MD5 hash of a contiguous memory region. Useful for detecting code modification (e.g., checking whether a function has been patched).

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `address` | string/int | Yes | — | Start of the region to hash |
| `size` | int | No | 256 | Byte count to include |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | — |
| `address` | string | Start address as hex string |
| `size` | int | Number of bytes hashed |
| `md5_hash` | string | 32-character hex MD5 digest |

The Python-side registration is at [MCP_Server/mcp_cheatengine.py:309-311]().

---

## Write Tools

> **Caution:** All three write tools modify the target process's memory directly. An incorrect address, size, or value can crash the process immediately.

### `write_integer`

Writes a typed numeric value to memory. Accepts the same type identifiers as `read_integer`, including floating-point types.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `address` | string/int | Yes | — | Destination address |
| `value` | int/float | Yes | — | Value to write |
| `type` | string | No | `"dword"` | `"byte"`, `"word"`, `"dword"`, `"qword"`, `"float"`, `"double"` |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | — |
| `address` | string | Destination address as hex string |
| `value` | number | Value that was written |
| `type` | string | The type used |

The Python-side registration is at [MCP_Server/mcp_cheatengine.py:330-332]().

---

### `write_memory`

Writes a raw byte array to memory. Use this for patching instructions (e.g., NOP-sled) or writing structured binary data.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `address` | string/int | Yes | Destination address |
| `bytes` | array of int | Yes | Array of byte values, each in range 0–255 |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | — |
| `address` | string | Destination address as hex string |
| `bytes_written` | int | Number of bytes actually written |

**Example usage (NOP patch):**
```json
{"address": "0x00401050", "bytes": [144, 144, 144]}
```

The Python-side registration is at [MCP_Server/mcp_cheatengine.py:335-337]().

---

### `write_string`

Writes a string to memory. The destination must have sufficient writable space. No null terminator is automatically appended unless the target string already contains one; verify by inspecting with `read_string` afterwards.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `address` | string/int | Yes | — | Destination address |
| `value` | string | Yes | — | String to write |
| `wide` | bool | No | `false` | If `true`, encodes as UTF-16 (2 bytes per character) |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | — |
| `address` | string | Destination address as hex string |
| `length` | int | Number of bytes written |
| `wide` | bool | Reflects the `wide` parameter used |

The Python-side registration is at [MCP_Server/mcp_cheatengine.py:340-342]().

---

## Tool-to-Command Mapping Summary

**Diagram: MCP Tool Registrations to JSON-RPC Commands**

```mermaid
flowchart LR
    subgraph "mcp_cheatengine.py (@mcp.tool)"
        RM["read_memory(address, size)"]
        RI["read_integer(address, type)"]
        RS["read_string(address, max_length, wide)"]
        RP["read_pointer(address, offsets)"]
        RPC["read_pointer_chain(base, offsets)"]
        CM["checksum_memory(address, size)"]
        WI["write_integer(address, value, type)"]
        WM["write_memory(address, bytes)"]
        WS["write_string(address, value, wide)"]
    end

    subgraph "ce_mcp_bridge.lua commandHandlers"
        CMD_RM["\"read_memory\""]
        CMD_RI["\"read_integer\""]
        CMD_RS["\"read_string\""]
        CMD_RPC2["\"read_pointer_chain\""]
        CMD_CM["\"checksum_memory\""]
        CMD_WI["\"write_integer\""]
        CMD_WM["\"write_memory\""]
        CMD_WS["\"write_string\""]
    end

    RM --> CMD_RM
    RI --> CMD_RI
    RS --> CMD_RS
    RP -->|"always routes to"| CMD_RPC2
    RPC --> CMD_RPC2
    CM --> CMD_CM
    WI --> CMD_WI
    WM --> CMD_WM
    WS --> CMD_WS
```

Sources: [MCP_Server/mcp_cheatengine.py:279-342]()

---

## Type Reference Summary

| Type string | Byte size | Category | Valid for |
|-------------|-----------|----------|-----------|
| `"byte"` | 1 | Integer | `read_integer`, `write_integer` |
| `"word"` | 2 | Integer | `read_integer`, `write_integer` |
| `"dword"` | 4 | Integer | `read_integer`, `write_integer` (default) |
| `"qword"` | 8 | Integer | `read_integer`, `write_integer` |
| `"float"` | 4 | Floating-point | `read_integer`, `write_integer` |
| `"double"` | 8 | Floating-point | `read_integer`, `write_integer` |
| *(raw bytes)* | variable | Binary | `read_memory`, `write_memory` |
| *(null-terminated)* | variable | String | `read_string`, `write_string` |

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:133-268](), [MCP_Server/mcp_cheatengine.py:285-342]()

---

## Error Responses

All tools return a consistent error envelope on failure:

```json
{
  "success": false,
  "error": "Failed to read at 0x00400000"
}
```

Common error messages for memory tools:

| Error string | Cause |
|---|---|
| `"Invalid address"` | Address parameter could not be parsed to an integer |
| `"Failed to read at 0x..."` | Memory at that address is not readable (unmapped, guarded, or kernel-only page) |
| `"Invalid type"` | The `type` string does not match any supported type identifier |

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:1083-1100]()

---

# Page: Scanning Tools

# Scanning Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)

</details>



This page documents the six MCP tools that scan process memory: `scan_all`, `get_scan_results`, `next_scan`, `aob_scan`, `search_string`, and `generate_signature`. These tools cover two distinct scanning strategies: *value-based scanning* (find addresses holding a specific numeric value, narrowed down across game state changes) and *pattern-based scanning* (find addresses matching a byte sequence or string). For the Lua-side implementation of these commands inside Cheat Engine, see [5](). For tools that read or write memory at known addresses, see [6.2]().

---

## Overview

The six scanning tools fall into two functional groups and one utility:

**Scanning tool relationships and dispatch path**

```mermaid
flowchart TD
    subgraph "Value-Based Scanning"
        scan_all["scan_all(value, type, protection)"]
        next_scan["next_scan(value, scan_type)"]
        get_scan_results["get_scan_results(max)"]
        scan_all -->|"establishes scan session"| next_scan
        next_scan -->|"narrows results"| next_scan
        scan_all -->|"read results"| get_scan_results
        next_scan -->|"read results"| get_scan_results
    end

    subgraph "Pattern-Based Scanning"
        aob_scan["aob_scan(pattern, protection, limit)"]
        search_string["search_string(string, wide, limit)"]
    end

    subgraph "Signature Generation"
        generate_signature["generate_signature(address)"]
        getUniqueAOB["getUniqueAOB() [CE Lua API]"]
        generate_signature -->|"calls"| getUniqueAOB
    end

    scan_all -->|"JSON-RPC over named pipe"| CE_scan_all["commandHandlers['scan_all']\n[ce_mcp_bridge.lua]"]
    aob_scan -->|"JSON-RPC over named pipe"| CE_aob["commandHandlers['aob_scan']\n[ce_mcp_bridge.lua]"]
```

Sources: [MCP_Server/mcp_cheatengine.py:315-358](), [AI_Context/MCP_Bridge_Command_Reference.md:296-365]()

---

## Safety: BSOD Risk When Scanning

> ⚠️ **Before using any scan tool**, disable **Cheat Engine → Settings → Extra → "Query memory region routines"**. When this setting is enabled, scanning pages protected by anti-cheat or DBVM causes `CLOCK_WATCHDOG_TIMEOUT` BSODs.

`scan_all` mitigates this by restricting its scan range to user-mode memory (below `0x7FFFFFFF...`). Kernel addresses must not be scanned directly. See [3]() for full setup instructions.

Sources: [AI_Context/AI_Guide_MCP_Server_Implementation.md:6-10](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:143-144]()

---

## Value-Based Scanning

The three tools `scan_all`, `next_scan`, and `get_scan_results` together implement the same workflow as Cheat Engine's interactive memory scanner: start with a broad scan, then iteratively narrow results by rescanning as the target value changes.

### `scan_all`

Starts a new scan session, discarding any prior session state.

**Python handler:** [MCP_Server/mcp_cheatengine.py:316-318]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `value` | string | required | Value to search for |
| `type` | string | `"exact"` | Scan mode: `"exact"`, `"string"`, `"array"` |
| `protection` | string | `"+W-C"` | Memory protection filter (writable, not copy-on-write) |

The `protection` parameter is a CE-style protection string. The default `+W-C` targets writable non-CoW pages, which is the typical range for mutable game data. Pattern scans via `aob_scan` use `+X` by default to target executable pages instead.

**Example response:**
```json
{
  "success": true,
  "message": "Scan started",
  "value": "100",
  "scan_type": "exact"
}
```

`scan_all` returns immediately once the scan is initiated. Results are held in CE's internal scanner state and retrieved separately via `get_scan_results`.

Sources: [MCP_Server/mcp_cheatengine.py:316-318](), [AI_Context/MCP_Bridge_Command_Reference.md:296-314]()

---

### `next_scan`

Filters the existing scan session by rescanning only previously matched addresses. Requires a prior `scan_all` call.

**Python handler:** [MCP_Server/mcp_cheatengine.py:325-327]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `value` | string | required | New value to compare against |
| `scan_type` | string | `"exact"` | Filter mode (see table below) |

**Supported `scan_type` values:**

| Value | Meaning |
|-------|---------|
| `"exact"` | Address now holds exactly `value` |
| `"increased"` | Value is higher than previous scan |
| `"decreased"` | Value is lower than previous scan |
| `"changed"` | Value has changed from previous scan |
| `"unchanged"` | Value has not changed from previous scan |
| `"bigger"` | Value is greater than `value` parameter |
| `"smaller"` | Value is less than `value` parameter |

**Example response:**
```json
{
  "success": true,
  "count": 15
}
```

Sources: [MCP_Server/mcp_cheatengine.py:325-327](), [AI_Context/MCP_Bridge_Command_Reference.md:337-363]()

---

### `get_scan_results`

Retrieves the address list from the current scan session.

**Python handler:** [MCP_Server/mcp_cheatengine.py:321-323]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max` | int | `100` | Maximum number of addresses to return |

**Example response:**
```json
{
  "success": true,
  "count": 5,
  "addresses": ["0x12345678", "0x23456789"]
}
```

Results are not cleared by this call. You can call `get_scan_results` multiple times after a `scan_all` or `next_scan`.

Sources: [MCP_Server/mcp_cheatengine.py:321-323](), [AI_Context/MCP_Bridge_Command_Reference.md:318-334]()

---

### Typical Value-Scan Workflow

**Value scan narrowing sequence**

```mermaid
sequenceDiagram
    participant AI as "AI Agent"
    participant PY as "mcp_cheatengine.py"
    participant CE as "CE Scanner State"

    AI->>PY: "scan_all(value='100')"
    PY->>CE: "commandHandlers['scan_all']"
    CE-->>PY: "Scan started, ~50000 results"
    PY-->>AI: "{message: 'Scan started'}"

    Note over AI: "Player takes damage"

    AI->>PY: "next_scan(scan_type='decreased')"
    PY->>CE: "commandHandlers['next_scan']"
    CE-->>PY: "500 results remain"
    PY-->>AI: "{count: 500}"

    AI->>PY: "next_scan(value='95', scan_type='exact')"
    PY->>CE: "commandHandlers['next_scan']"
    CE-->>PY: "3 results remain"
    PY-->>AI: "{count: 3}"

    AI->>PY: "get_scan_results()"
    PY->>CE: "commandHandlers['get_scan_results']"
    CE-->>PY: "Address list"
    PY-->>AI: "{addresses: ['0x12345678', ...]}"
```

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:354-363]()

---

## Pattern-Based Scanning

### `aob_scan`

Scans memory for a byte sequence, supporting `??` as a single-byte wildcard. By default targets executable pages (`+X`), making it suitable for finding code signatures.

**Python handler:** [MCP_Server/mcp_cheatengine.py:345-348]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pattern` | string | required | Space-separated hex bytes; `??` is a wildcard |
| `protection` | string | `"+X"` | Memory protection filter |
| `limit` | int | `100` | Maximum addresses to return |

**Example pattern:** `"48 89 5C 24 ?? 57 48 83 EC 20"` — matches the sequence with byte 5 as any value.

**Example response:**
```json
{
  "success": true,
  "pattern": "4D 5A ?? 00",
  "count": 3,
  "addresses": ["0x00400000", "0x10000000", "0x20000000"]
}
```

`aob_scan` is stateless — each call is independent and returns results immediately. It does not interact with the `scan_all` / `next_scan` session.

Sources: [MCP_Server/mcp_cheatengine.py:345-348](), [AI_Context/MCP_Bridge_Command_Reference.md:273-294]()

---

### `search_string`

Searches process memory for an ASCII or UTF-16 string. Internally this is equivalent to an `aob_scan` with the string's byte representation, but exposed as a dedicated tool for convenience.

**Python handler:** [MCP_Server/mcp_cheatengine.py:351-353]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `string` | string | required | Text to search for |
| `wide` | bool | `false` | If `true`, search as UTF-16 (Windows wide strings) |
| `limit` | int | `100` | Maximum addresses to return |

**Example response:**
```json
{
  "success": true,
  "value": "Player",
  "count": 3,
  "addresses": ["0x12345678", "0x23456789"]
}
```

Use `wide: true` for strings stored by Windows API calls, COM objects, or any code that uses `LPWSTR`/`wchar_t`.

Sources: [MCP_Server/mcp_cheatengine.py:351-353](), [AI_Context/MCP_Bridge_Command_Reference.md:366-384]()

---

## Signature Generation

### `generate_signature`

Generates a unique AOB pattern that reliably identifies a specific code address. The resulting pattern can be used with `aob_scan` to re-locate the same code after a game update changes absolute addresses.

**Python handler:** [MCP_Server/mcp_cheatengine.py:355-358]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `address` | string | required | Target code address to generate a signature for |

**Example response:**
```json
{
  "success": true,
  "address": "0x00401000",
  "signature": "55 8B EC 83 EC ?? 53 56 57",
  "offset_from_start": 0,
  "byte_count": 10,
  "usage_hint": "aob_scan('55 8B EC 83 EC ?? 53 56 57') then add offset 0 to reach target"
}
```

The `usage_hint` field explains how to reconstruct the original address from the scan result.

**Implementation note:** This tool calls `getUniqueAOB()` inside the CE Lua API. `getUniqueAOB()` performs a full scan of all process memory to verify the generated pattern matches exactly one location. This operation can take **several minutes** on large processes and **blocks the named pipe** for the entire duration. The test suite skips this test by default for this reason.

> ⚠️ Do not call `generate_signature` on generic locations such as PE headers (`MZ`/`PE` magic bytes). Use it only on specific, unique code addresses such as function prologues.

**generate_signature internal flow**

```mermaid
flowchart LR
    AI["AI Agent"]
    PY["generate_signature(address)\n[mcp_cheatengine.py:355-358]"]
    LUA["commandHandlers['generate_signature']\n[ce_mcp_bridge.lua]"]
    getUniqueAOB["getUniqueAOB(address)\n[CE Lua API]"]
    FULLSCAN["Full process memory scan\n(all regions, no limit)"]
    RESULT["Unique AOB pattern\n+ offset_from_start"]

    AI -->|"MCP tool call"| PY
    PY -->|"JSON-RPC over pipe"| LUA
    LUA --> getUniqueAOB
    getUniqueAOB --> FULLSCAN
    FULLSCAN -->|"may take minutes"| RESULT
    RESULT --> LUA
    LUA -->|"response"| PY
    PY -->|"JSON string"| AI
```

Sources: [MCP_Server/mcp_cheatengine.py:355-358](), [AI_Context/MCP_Bridge_Command_Reference.md:930-954](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:167]()

---

## Tool Summary

| Tool | Category | Stateful | Default Protection | Returns |
|------|----------|----------|--------------------|---------|
| `scan_all` | Value scan | Yes (starts session) | `+W-C` | Confirmation only |
| `next_scan` | Value scan | Yes (narrows session) | inherited | Result count |
| `get_scan_results` | Value scan | Yes (reads session) | inherited | Address list |
| `aob_scan` | Pattern scan | No | `+X` | Address list |
| `search_string` | Pattern scan | No | (internal) | Address list |
| `generate_signature` | Signature | No | (all regions) | AOB pattern + offset |

Sources: [MCP_Server/mcp_cheatengine.py:315-358](), [AI_Context/MCP_Bridge_Command_Reference.md:271-954]()

---

## Parameter Reference: Protection Strings

The `protection` parameter on `scan_all` and `aob_scan` uses Cheat Engine's filter syntax:

| String | Meaning |
|--------|---------|
| `+W-C` | Include writable, exclude copy-on-write — default for value scans |
| `+X` | Include executable only — default for AOB code scans |
| `+W+X` | Writable and executable — JIT-compiled regions |
| `+R` | Readable (broad; includes most mapped regions) |

Sources: [MCP_Server/mcp_cheatengine.py:316-348](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:88-89]()

---

# Page: Analysis and Disassembly Tools

# Analysis and Disassembly Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)

</details>



This page documents the nine tools in the **Analysis and Disassembly** category, plus the two **Memory Region** tools that support analysis workflows. Together these tools cover:

- Disassembling instructions at an address
- Inspecting and classifying individual instructions
- Locating function boundaries and detecting prologues
- Finding all calls made by a function or all callers of a function
- Finding cross-references to a data address
- Automatically dissecting an unknown memory region into typed fields
- Identifying C++ objects using RTTI
- Enumerating memory regions and their protection attributes

For memory read/write primitives, see page [6.2](). For scanning, see page [6.3](). For breakpoint-based dynamic tracing, see page [6.5]().

---

## Tool Overview

| Tool | Python handler | Command sent to CE | Default params |
|------|---------------|-------------------|----------------|
| `disassemble` | `disassemble()` | `"disassemble"` | `count=20` |
| `get_instruction_info` | `get_instruction_info()` | `"get_instruction_info"` | — |
| `find_function_boundaries` | `find_function_boundaries()` | `"find_function_boundaries"` | `max_search=4096` |
| `analyze_function` | `analyze_function()` | `"analyze_function"` | — |
| `find_references` | `find_references()` | `"find_references"` | `limit=50` |
| `find_call_references` | `find_call_references()` | `"find_call_references"` | `limit=100` |
| `dissect_structure` | `dissect_structure()` | `"dissect_structure"` | `size=256` |
| `get_rtti_classname` | `get_rtti_classname()` | `"get_rtti_classname"` | — |
| `get_memory_regions` | `get_memory_regions()` | `"get_memory_regions"` | `max=100` |
| `enum_memory_regions_full` | `enum_memory_regions_full()` | `"enum_memory_regions_full"` | `max=500` |

Sources: [MCP_Server/mcp_cheatengine.py:371-405](), [MCP_Server/mcp_cheatengine.py:273-275](), [MCP_Server/mcp_cheatengine.py:361-368]()

---

## Architecture: How Analysis Tools Reach the Target

**Diagram: Tool-to-CE-API mapping**

```mermaid
flowchart LR
    subgraph PY["mcp_cheatengine.py"]
        disassemble["disassemble()"]
        get_instruction_info["get_instruction_info()"]
        find_function_boundaries["find_function_boundaries()"]
        analyze_function["analyze_function()"]
        find_references["find_references()"]
        find_call_references["find_call_references()"]
        dissect_structure["dissect_structure()"]
        get_rtti_classname["get_rtti_classname()"]
        get_memory_regions["get_memory_regions()"]
        enum_memory_regions_full["enum_memory_regions_full()"]
    end

    subgraph LUA["ce_mcp_bridge.lua (commandHandlers)"]
        H_DIS["\"disassemble\"\ndisassembleCode()"]
        H_INS["\"get_instruction_info\"\ndisassembleCode()"]
        H_FFB["\"find_function_boundaries\"\ndisassembleCode() loop"]
        H_AF["\"analyze_function\"\ndisassembleCode() + prologue bytes"]
        H_FR["\"find_references\"\ndisassembleCode() over regions"]
        H_FCR["\"find_call_references\"\ndisassembleCode() over regions"]
        H_DS["\"dissect_structure\"\nautoGuess()"]
        H_RTTI["\"get_rtti_classname\"\ngetRTTIClassName()"]
        H_GMR["\"get_memory_regions\"\ngetMemoryRegionInfo()"]
        H_EMR["\"enum_memory_regions_full\"\nEnumMemoryRegions()"]
    end

    disassemble --> H_DIS
    get_instruction_info --> H_INS
    find_function_boundaries --> H_FFB
    analyze_function --> H_AF
    find_references --> H_FR
    find_call_references --> H_FCR
    dissect_structure --> H_DS
    get_rtti_classname --> H_RTTI
    get_memory_regions --> H_GMR
    enum_memory_regions_full --> H_EMR
```

Sources: [MCP_Server/mcp_cheatengine.py:371-405](), [AI_Context/MCP_Bridge_Command_Reference.md:388-550](), [AI_Context/CE_LUA_Documentation.md]()

---

## Disassembly Tools

### `disassemble`

Disassembles a sequence of instructions starting at the given address using CE's `disassembleCode()` API.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `address` | string/int | required | Starting address |
| `count` | int | `20` | Number of instructions to decode |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `start_address` | string | Hex address of first instruction |
| `instruction_count` | int | Number of instructions returned |
| `instructions` | array | Each entry has `address`, `bytes`, `instruction`, `size` |

**Example response:**

```json
{
  "success": true,
  "start_address": "0x00400000",
  "instruction_count": 10,
  "instructions": [
    {"address": "0x00400000", "bytes": "55", "instruction": "push ebp", "size": 1},
    {"address": "0x00400001", "bytes": "8B EC", "instruction": "mov ebp,esp", "size": 2}
  ]
}
```

Python registration: [MCP_Server/mcp_cheatengine.py:372-375]()

---

### `get_instruction_info`

Decodes a single instruction at the given address and classifies it.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `address` | string/int | Instruction address |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `instruction` | string | Disassembled text (e.g. `"call 0x00405000"`) |
| `size` | int | Instruction byte length |
| `bytes` | string | Hex bytes (e.g. `"E8 FA FF FF FF"`) |
| `is_call` | bool | True if this is a CALL instruction |
| `is_jump` | bool | True if this is a JMP/Jcc instruction |
| `is_ret` | bool | True if this is a RET instruction |

**Example response:**

```json
{
  "success": true,
  "address": "0x00401020",
  "instruction": "call 0x00405000",
  "size": 5,
  "bytes": "E8 DA 3F 00 00",
  "is_call": true,
  "is_jump": false,
  "is_ret": false
}
```

Python registration: [MCP_Server/mcp_cheatengine.py:377-380]()

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:414-435]()

---

## Function Analysis Tools

### `find_function_boundaries`

Walks backwards and forwards from the query address, looking for standard function prologue and epilogue byte sequences to locate the enclosing function.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `address` | string/int | required | Any address within the function |
| `max_search` | int | `4096` | Maximum bytes to scan in each direction |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `found` | bool | Whether a function boundary was detected |
| `query_address` | string | The address that was supplied |
| `function_start` | string | Start of the function (hex) |
| `function_end` | string | End of the function (hex) |
| `function_size` | int | Byte count of the function body |

Returns `found: false` when no recognizable prologue or epilogue pattern is found within `max_search` bytes. This can happen when pointing at the middle of a hand-crafted routine, compiler-optimized code without a frame pointer, or data interpreted as code.

Python registration: [MCP_Server/mcp_cheatengine.py:382-385]()

---

### `analyze_function`

Disassembles an entire function body (up to `max_instructions`) and records every CALL instruction found, including indirect calls.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `address` | string/int | required | Start of function |
| `max_instructions` | int | `200` | Instruction scan limit |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `function_address` | string | Hex address of function start |
| `arch` | string | `"x86"` or `"x64"` |
| `prologue_type` | string | See table below |
| `instructions_analyzed` | int | Instructions decoded before RET/limit |
| `calls_found` | int | Number of CALL instructions identified |
| `calls` | array | Each entry has `address`, `instruction`, `target`, `is_indirect` |

**Prologue detection rules:**

| `prologue_type` | Byte sequence | Meaning |
|-----------------|--------------|---------|
| `x86_standard` | `55 8B EC` | `push ebp; mov ebp, esp` |
| `x64_standard` | `55 48 89 E5` | `push rbp; mov rbp, rsp` |
| `x64_leaf` | `48 83 EC xx` | `sub rsp, xx` — leaf function, no frame pointer |
| `unknown` | anything else | Non-standard prologue or mid-function address |

**CALL detection coverage:**

| Opcode | Type | `is_indirect` |
|--------|------|--------------|
| `E8 xx xx xx xx` | Direct near CALL | `false` |
| `FF /2` | Indirect CALL via register or memory | `true` |

**Diagram: analyze_function internal flow**

```mermaid
flowchart TD
    A["analyze_function(address)"]
    B["Read first 4 bytes\nat address"]
    C{"Match prologue pattern?"}
    D_x86["prologue_type = x86_standard\n55 8B EC"]
    D_x64["prologue_type = x64_standard\n55 48 89 E5"]
    D_leaf["prologue_type = x64_leaf\n48 83 EC xx"]
    D_unk["prologue_type = unknown"]
    E["disassembleCode() loop\nup to max_instructions"]
    F{"Instruction opcode?"}
    G_call["E8 — direct CALL\nRecord target = resolved addr\nis_indirect = false"]
    H_indcall["FF /2 — indirect CALL\nRecord target = 'indirect'\nis_indirect = true"]
    I_ret["RET — stop loop"]
    J_other["Continue"]
    K["Return calls list\n+ arch + prologue_type"]

    A --> B --> C
    C --> D_x86
    C --> D_x64
    C --> D_leaf
    C --> D_unk
    D_x86 --> E
    D_x64 --> E
    D_leaf --> E
    D_unk --> E
    E --> F
    F --> G_call --> E
    F --> H_indcall --> E
    F --> I_ret --> K
    F --> J_other --> E
```

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:509-550](), [MCP_Server/mcp_cheatengine.py:387-390](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:43-44]()

---

## Cross-Reference Tools

### `find_references`

Scans executable memory regions for instructions that reference (read, write, or call) the target address. This is the programmatic equivalent of Cheat Engine's "Find what accesses this address" without requiring a live breakpoint.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `address` | string/int | required | Address to search for references to |
| `limit` | int | `50` | Maximum results to return |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `target` | string | The address being searched for |
| `count` | int | Number of references found |
| `references` | array | Each entry has `ref_address` and `instruction` |

**Example response:**

```json
{
  "success": true,
  "target": "0x00401000",
  "count": 3,
  "references": [
    {"ref_address": "0x00402000", "instruction": "call 0x00401000"},
    {"ref_address": "0x00403100", "instruction": "jmp 0x00401000"}
  ]
}
```

Python registration: [MCP_Server/mcp_cheatengine.py:392-395]()

---

### `find_call_references`

Narrows the search to only CALL instructions that target the given function. This builds a direct call-site list (callers graph node).

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `function_address` | string/int | required | Function address |
| `limit` | int | `100` | Maximum callers to return |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `function_address` | string | Hex address of the function |
| `caller_count` | int | Number of call sites found |
| `callers` | array | Each entry has `caller_address` and `instruction` |

**Difference from `find_references`:**

| Tool | Matches | Typical use |
|------|---------|-------------|
| `find_references` | Any instruction encoding the target address | Find who reads or writes a data variable |
| `find_call_references` | CALL instructions only | Build a callers list for a function |

Python registration: [MCP_Server/mcp_cheatengine.py:397-400]()

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:462-505]()

---

## Structure Analysis Tools

### `dissect_structure`

Invokes CE's `autoGuess()` function on a block of memory and returns a field-by-field interpretation of each element. The engine applies heuristics to guess whether each aligned chunk is a pointer, integer, float, or string.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `address` | string/int | required | Base address of the structure |
| `size` | int | `256` | Number of bytes to analyze |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `address` | string | Base address analyzed |
| `size` | int | Region size in bytes |
| `element_count` | int | Number of fields identified |
| `elements` | array | Each entry has `offset`, `type`, `size`, `value` |

**Example output:**

```json
{
  "success": true,
  "address": "0x12345678",
  "size": 256,
  "element_count": 3,
  "elements": [
    {"offset": 0,  "type": "Pointer", "size": 4, "value": "0x00401000"},
    {"offset": 4,  "type": "4 Bytes", "size": 4, "value": "100"},
    {"offset": 8,  "type": "Float",   "size": 4, "value": "3.14159"}
  ]
}
```

Common guessed types returned by `autoGuess()`:

| `type` string | Interpretation |
|--------------|---------------|
| `"Pointer"` | Value is a valid mapped address |
| `"4 Bytes"` | Integer (DWORD) |
| `"8 Bytes"` | 64-bit integer (QWORD) |
| `"Float"` | 32-bit IEEE 754 float in a plausible range |
| `"Double"` | 64-bit float |
| `"String"` | Printable ASCII run |

Python registration: [MCP_Server/mcp_cheatengine.py:402-405]()

---

### `get_rtti_classname`

Calls CE's `getRTTIClassName()` on the given address, which reads the vtable pointer and follows the RTTI data structures to recover the mangled or demangled C++ class name.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `address` | string/int | Address of a C++ object (must point to a valid vtable) |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `address` | string | Address that was queried |
| `class_name` | string | Demangled class name (e.g. `"CPlayer"`) |
| `found` | bool | Whether RTTI data was successfully read |

Returns `found: false` when the address does not hold a valid vtable pointer, or when RTTI is stripped (e.g. release builds compiled with `/GR-`).

Python registration: [MCP_Server/mcp_cheatengine.py:273-275]()

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:864-882](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:97]()

---

## Memory Region Tools

These two tools enumerate the virtual address space of the attached process. They are placed here because they are a prerequisite for analysis workflows — knowing which regions are executable is necessary before scanning for code patterns.

### `get_memory_regions`

Samples the address space by probing common base addresses with `getMemoryRegionInfo()` and returns regions that respond, along with their protection flags.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `max` | int | `100` | Maximum regions to return |

**Return fields:**

| Field | Type | Description |
|-------|------|-------------|
| `count` | int | Regions returned |
| `regions` | array | Each entry has `address`, `readable`, `writable`, `executable` |

This is a lightweight probe — it does not call the full `EnumMemoryRegions` kernel API.

Python registration: [MCP_Server/mcp_cheatengine.py:362-364]()

---

### `enum_memory_regions_full`

Uses CE's native `EnumMemoryRegions()` to produce a comprehensive memory map with Windows page state and protection constants.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `max` | int | `500` | Maximum regions to return |

**Return fields (per region):**

| Field | Type | Example | Description |
|-------|------|---------|-------------|
| `base_address` | string | `"0x00400000"` | Start of region |
| `allocation_base` | string | `"0x00400000"` | Start of original allocation |
| `region_size` | int | `4096` | Bytes in region |
| `state` | string | `"MEM_COMMIT"` | `MEM_COMMIT`, `MEM_RESERVE`, `MEM_FREE` |
| `protect` | string | `"PAGE_EXECUTE_READ"` | Windows page protection constant |
| `type` | string | `"MEM_IMAGE"` | `MEM_IMAGE`, `MEM_MAPPED`, `MEM_PRIVATE` |
| `readable` | bool | `true` | Derived from protect flags |
| `writable` | bool | `false` | Derived from protect flags |
| `executable` | bool | `true` | Derived from protect flags |

The `protect` field maps directly to Win32 `MEMORY_BASIC_INFORMATION.Protect` constants.

Python registration: [MCP_Server/mcp_cheatengine.py:366-368]()

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:688-738]()

---

## Tool Relationships and Data Flow

**Diagram: Analysis tool composition — what each tool feeds into**

```mermaid
flowchart TD
    subgraph INPUT["Entry Points"]
        ADDR["Known address\n(from scan, symbol, or breakpoint)"]
    end

    subgraph DISASM["Disassembly Layer"]
        DIS["disassemble()\ndisassembleCode()"]
        GII["get_instruction_info()\ndisassembleCode()"]
    end

    subgraph FUNCTION["Function Layer"]
        FFB["find_function_boundaries()\n— locate start/end"]
        AF["analyze_function()\n— enumerate CALLs"]
    end

    subgraph XREF["Cross-Reference Layer"]
        FR["find_references()\n— who uses this data addr"]
        FCR["find_call_references()\n— who calls this func"]
    end

    subgraph STRUCT["Structure Layer"]
        DS["dissect_structure()\nautoGuess()"]
        RTTI["get_rtti_classname()\ngetRTTIClassName()"]
    end

    subgraph REGION["Region Layer"]
        GMR["get_memory_regions()\ngetMemoryRegionInfo()"]
        EMR["enum_memory_regions_full()\nEnumMemoryRegions()"]
    end

    ADDR --> DIS
    ADDR --> GII
    ADDR --> FFB
    FFB --> AF
    FFB --> FR
    AF --> FCR
    DIS --> STRUCT
    GMR --> FR
    EMR --> GMR
    ADDR --> DS
    ADDR --> RTTI
```

Sources: [MCP_Server/mcp_cheatengine.py:361-405](), [AI_Context/MCP_Bridge_Command_Reference.md:388-550]()

---

## Common Workflows

### Reverse-engineer an unknown function

```
1. aob_scan(pattern="55 8B EC ...")
       → address = 0x00401000

2. find_function_boundaries(address="0x00401000")
       → function_start=0x00401000, function_end=0x00401200, size=512

3. disassemble(address="0x00401000", count=50)
       → instruction listing

4. analyze_function(address="0x00401000")
       → calls_found=7, prologue_type="x86_standard"

5. find_call_references(function_address="0x00401000")
       → 12 callers — understand how the function is used
```

### Identify an object and its fields

```
1. read_pointer_chain(base="GameBase+0x1000", offsets=[0x10, 0x4])
       → final_address = 0x1A2B3C4D

2. get_rtti_classname(address="0x1A2B3C4D")
       → class_name = "CPlayer", found = true

3. dissect_structure(address="0x1A2B3C4D", size=512)
       → elements: Pointer at +0, 4 Bytes at +4, Float at +8 ...
```

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:1044-1079](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:143-149]()

---

## Error Conditions

All tools return `"success": false` with an `"error"` string on failure.

| Situation | Typical error message |
|-----------|----------------------|
| Address not in any mapped region | `"Failed to read at 0x..."` |
| No prologue/epilogue found | `found: false` (not an error, just a result) |
| No vtable / RTTI stripped | `found: false` from `get_rtti_classname` |
| `max_search` too small | Boundary walk exits without finding function end |
| `max_instructions` reached | `analyze_function` returns partial call list |

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:1083-1100]()

---

# Page: Debugging and Breakpoint Tools

# Debugging and Breakpoint Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/ce_mcp_bridge.lua](MCP_Server/ce_mcp_bridge.lua)
- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)

</details>



This page documents the six breakpoint tools exposed by the MCP bridge: `set_breakpoint`, `set_data_breakpoint`, `get_breakpoint_hits`, `remove_breakpoint`, `list_breakpoints`, and `clear_all_breakpoints`. These tools use CPU hardware debug registers exclusively and never modify the target process's code.

For Ring-1 hypervisor tracing (invisible to anti-cheat), see [DBVM Hypervisor Tools](#6.6). For the full tool index, see [MCP Tool Reference](#6). For implementation details of the Lua bridge that executes these commands, see [Cheat Engine Lua Bridge](#5).

---

## Hardware Debug Registers

All breakpoints in this bridge use the x86/x64 CPU hardware debug registers DR0–DR3. This is a firm CPU limitation: **at most 4 breakpoints can be active at any time** across execution and data breakpoints combined.

| Register | Role |
|----------|------|
| DR0–DR3 | Each stores one watched address |
| DR7 | Control register: enables/configures each DR0–DR3 slot |
| DR6 | Status register: indicates which register triggered |

The Cheat Engine API constant `bpmDebugRegister` is passed to `debug_setBreakpoint` to select this mode. This is distinct from software breakpoints, which overwrite a byte with `0xCC` (INT3). Software breakpoints are trivially detected by anti-cheat; hardware breakpoints leave no trace in process memory.

The bridge tracks slot occupancy in `serverState.hw_bp_slots`, a table indexed 1–4. Slots are checked and reserved by both `cmd_set_breakpoint` and `cmd_set_data_breakpoint` before calling `debug_setBreakpoint`.

Sources: [MCP_Server/ce_mcp_bridge.lua:16-27](), [MCP_Server/ce_mcp_bridge.lua:1119-1177](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:13-14]()

---

## State Management

The bridge maintains three tables inside `serverState` to track breakpoints:

| Table | Key | Value |
|-------|-----|-------|
| `serverState.hw_bp_slots` | Integer 1–4 | `{ id, address }` — which BP ID occupies each DR slot |
| `serverState.breakpoints` | BP ID string | `{ address, slot, type }` — canonical breakpoint registry |
| `serverState.breakpoint_hits` | BP ID string | Array of hit records — accumulated log of all triggers |

When a breakpoint is set, all three tables are populated. When removed, all three entries are cleared. `cmd_clear_all_breakpoints` resets all three tables at once.

Sources: [MCP_Server/ce_mcp_bridge.lua:16-27](), [MCP_Server/ce_mcp_bridge.lua:1290-1300]()

---

## Tool Reference

### `set_breakpoint`

Sets a hardware execution breakpoint. When the CPU executes the instruction at the given address, the breakpoint callback fires, logs registers and optionally the stack, then resumes execution with `debug_continueFromBreakpoint(co_run)`. The target process does **not** pause.

**Python registration:** [MCP_Server/mcp_cheatengine.py:409-418]()

**Lua handler:** `cmd_set_breakpoint` at [MCP_Server/ce_mcp_bridge.lua:1121-1177]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `address` | string/int | required | Address of the instruction to break on |
| `id` | string | address as string | Unique identifier used to retrieve hits later |
| `capture_registers` | bool | `true` | Record CPU registers on each hit |
| `capture_stack` | bool | `false` | Record stack values on each hit |
| `stack_depth` | int | `16` | Number of stack entries to capture |

**Return fields:**

| Field | Description |
|-------|-------------|
| `success` | `true` on success |
| `id` | Breakpoint ID assigned |
| `address` | Hex address |
| `slot` | DR slot index (1–4) occupied |
| `method` | Always `"hardware_debug_register"` |

The CE API call used is `debug_setBreakpoint(addr, 1, bptExecute, bpmDebugRegister, callback)`.

---

### `set_data_breakpoint`

Sets a hardware data watchpoint. Triggers when the CPU reads from or writes to the monitored address. Always captures registers, the current instruction, and the value at the watched address at the time of the hit.

**Python registration:** [MCP_Server/mcp_cheatengine.py:420-428]()

**Lua handler:** `cmd_set_data_breakpoint` at [MCP_Server/ce_mcp_bridge.lua:1179-1235]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `address` | string/int | required | Data address to monitor |
| `id` | string | address as string | Unique identifier |
| `access_type` | string | `"w"` | `"r"` (read), `"w"` (write), `"rw"` (either) |
| `size` | int | `4` | Bytes monitored: 1, 2, or 4 |

**`access_type` to CE constant mapping:**

| `access_type` | CE breakpoint type |
|---------------|--------------------|
| `"w"` | `bptWrite` |
| `"r"` | `bptAccess` |
| `"rw"` | `bptAccess` |

Note: x86 hardware provides no write-only vs read-only distinction for the access trigger; both `"r"` and `"rw"` use `bptAccess`. The difference is semantic documentation only.

**Return fields:** same as `set_breakpoint`, plus `access_type`.

Sources: [MCP_Server/ce_mcp_bridge.lua:1200-1211](), [AI_Context/MCP_Bridge_Command_Reference.md:583-604]()

---

### `get_breakpoint_hits`

Retrieves the accumulated hit log from the in-memory buffer. Hit records are stored in `serverState.breakpoint_hits[id]` as they occur. This is a polling model — the target process is never paused to deliver hits.

**Python registration:** [MCP_Server/mcp_cheatengine.py:445-448]()

**Lua handler:** `cmd_get_breakpoint_hits` at [MCP_Server/ce_mcp_bridge.lua:1255-1275]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `id` | string | `nil` | Specific BP ID; omit to retrieve all hits across all breakpoints |
| `clear` | bool | `false` (Python default) | If `true`, flush the buffer after reading |

> **Note on `clear` default:** The Python tool definition defaults `clear` to `false`, while the Lua handler defaults `clear` to `true` when the field is absent. Pass `clear=true` explicitly to flush.

**Hit record fields (execution breakpoint):**

| Field | Description |
|-------|-------------|
| `id` | Breakpoint ID |
| `address` | Address that triggered |
| `timestamp` | Unix timestamp (`os.time()`) |
| `breakpoint_type` | `"hardware_execute"` |
| `registers` | Register snapshot (if `capture_registers` was set) |
| `stack` | Stack values (if `capture_stack` was set) |

**Hit record fields (data breakpoint, always present):**

| Field | Description |
|-------|-------------|
| `id` | Breakpoint ID |
| `type` | `"data_r"`, `"data_w"`, or `"data_rw"` |
| `address` | Watched address |
| `timestamp` | Unix timestamp |
| `breakpoint_type` | `"hardware_data"` |
| `value` | Value at watched address at hit time |
| `registers` | Full register snapshot |
| `instruction` | Disassembly of the triggering instruction |
| `arch` | `"x64"` or `"x86"` |

Sources: [MCP_Server/ce_mcp_bridge.lua:1255-1275](), [MCP_Server/ce_mcp_bridge.lua:1155-1172](), [MCP_Server/ce_mcp_bridge.lua:1212-1229]()

---

### `remove_breakpoint`

Removes a single breakpoint by ID. Calls `debug_removeBreakpoint(address)`, frees the DR slot in `serverState.hw_bp_slots`, and removes the entry from `serverState.breakpoints`. Hit history for that ID is not cleared.

**Python registration:** [MCP_Server/mcp_cheatengine.py:430-433]()

**Lua handler:** `cmd_remove_breakpoint` at [MCP_Server/ce_mcp_bridge.lua:1237-1253]()

| Parameter | Type | Required |
|-----------|------|----------|
| `id` | string | Yes |

Returns `success: false` with an error message if the ID is not found in `serverState.breakpoints`.

---

### `list_breakpoints`

Returns all currently active breakpoints from `serverState.breakpoints`. Does not include hit history counts.

**Python registration:** [MCP_Server/mcp_cheatengine.py:435-438]()

**Lua handler:** `cmd_list_breakpoints` at [MCP_Server/ce_mcp_bridge.lua:1277-1288]()

Example response entry:
```json
{ "id": "health_write", "address": "0x12345678", "type": "data", "slot": 2 }
```

---

### `clear_all_breakpoints`

Removes all active breakpoints and resets `serverState.breakpoints`, `serverState.breakpoint_hits`, and `serverState.hw_bp_slots` to empty tables. This frees all four DR slots.

**Python registration:** [MCP_Server/mcp_cheatengine.py:440-443]()

**Lua handler:** `cmd_clear_all_breakpoints` at [MCP_Server/ce_mcp_bridge.lua:1290-1300]()

Returns `success: true` and `removed` (count of breakpoints removed).

---

## Register and Stack Capture

Two helper functions in `ce_mcp_bridge.lua` produce the register and stack snapshots attached to hit records.

**`captureRegisters()`** — [MCP_Server/ce_mcp_bridge.lua:71-110]()

Calls `targetIs64Bit()` to select between the x86 register set (`EAX`–`EIP`, `EFLAGS`) and the x64 set (`RAX`–`R15`, `RIP`, `EFLAGS`). Each value is formatted with `toHex()`. The result includes an `arch` field (`"x86"` or `"x64"`).

**`captureStack()`** — [MCP_Server/ce_mcp_bridge.lua:112-129]()

Uses `getArchInfo()` to read `RSP` or `ESP`, then reads `depth` consecutive pointer-sized values starting from the stack pointer. Uses `readQword` for 64-bit targets and `readInteger` for 32-bit targets.

Both functions access CE debugger global variables (`EAX`, `RAX`, etc.) which are only valid inside a breakpoint callback — their values are undefined outside one.

Sources: [MCP_Server/ce_mcp_bridge.lua:57-68](), [MCP_Server/ce_mcp_bridge.lua:71-129]()

---

## Diagrams

### Breakpoint Lifecycle

**Diagram: Breakpoint set, fire, collect, and remove flow**

```mermaid
sequenceDiagram
    participant AI as "AI Agent"
    participant PY as "mcp_cheatengine.py"
    participant LUA as "ce_mcp_bridge.lua (main thread)"
    participant CPU as "CPU / Target Process"

    AI->>PY: "set_breakpoint(address, id, capture_registers=true)"
    PY->>LUA: "JSON-RPC: set_breakpoint"
    LUA->>LUA: "check hw_bp_slots[1..4] for free slot"
    LUA->>CPU: "debug_setBreakpoint(addr, 1, bptExecute, bpmDebugRegister, callback)"
    LUA->>LUA: "serverState.breakpoints[id] = {address, slot, type}"
    LUA-->>PY: "{success:true, id, slot, method}"
    PY-->>AI: "JSON response"

    Note over CPU: "Target executes instruction at addr"
    CPU->>LUA: "breakpoint callback fires"
    LUA->>LUA: "captureRegisters() -> hitData.registers"
    LUA->>LUA: "table.insert(serverState.breakpoint_hits[id], hitData)"
    LUA->>CPU: "debug_continueFromBreakpoint(co_run)"

    AI->>PY: "get_breakpoint_hits(id, clear=true)"
    PY->>LUA: "JSON-RPC: get_breakpoint_hits"
    LUA-->>PY: "{success:true, count, hits:[...]}"
    PY-->>AI: "JSON response"

    AI->>PY: "remove_breakpoint(id)"
    PY->>LUA: "JSON-RPC: remove_breakpoint"
    LUA->>CPU: "debug_removeBreakpoint(addr)"
    LUA->>LUA: "hw_bp_slots[slot] = nil"
    LUA->>LUA: "serverState.breakpoints[id] = nil"
    LUA-->>PY: "{success:true}"
```

Sources: [MCP_Server/ce_mcp_bridge.lua:1121-1253](), [MCP_Server/mcp_cheatengine.py:409-448]()

---

### Tool-to-Code Entity Map

**Diagram: MCP tool names to Lua handler functions and state structures**

```mermaid
flowchart TD
    subgraph Python["mcp_cheatengine.py"]
        T1["set_breakpoint()"]
        T2["set_data_breakpoint()"]
        T3["get_breakpoint_hits()"]
        T4["remove_breakpoint()"]
        T5["list_breakpoints()"]
        T6["clear_all_breakpoints()"]
    end

    subgraph Handlers["ce_mcp_bridge.lua — commandHandlers"]
        H1["cmd_set_breakpoint()"]
        H2["cmd_set_data_breakpoint()"]
        H3["cmd_get_breakpoint_hits()"]
        H4["cmd_remove_breakpoint()"]
        H5["cmd_list_breakpoints()"]
        H6["cmd_clear_all_breakpoints()"]
    end

    subgraph State["serverState tables"]
        S1["hw_bp_slots[1..4]"]
        S2["breakpoints[id]"]
        S3["breakpoint_hits[id]"]
    end

    subgraph CEApi["Cheat Engine Lua API"]
        A1["debug_setBreakpoint(addr, size, bptExecute, bpmDebugRegister, fn)"]
        A2["debug_setBreakpoint(addr, size, bptWrite/bptAccess, bpmDebugRegister, fn)"]
        A3["debug_removeBreakpoint(addr)"]
        A4["captureRegisters()"]
        A5["captureStack(depth)"]
        A6["debug_continueFromBreakpoint(co_run)"]
    end

    T1 --> H1
    T2 --> H2
    T3 --> H3
    T4 --> H4
    T5 --> H5
    T6 --> H6

    H1 --> S1
    H1 --> S2
    H1 --> S3
    H1 --> A1
    H1 --> A4
    H1 --> A5

    H2 --> S1
    H2 --> S2
    H2 --> S3
    H2 --> A2
    H2 --> A4

    H3 --> S3
    H4 --> S1
    H4 --> S2
    H4 --> A3
    H5 --> S2
    H6 --> S1
    H6 --> S2
    H6 --> S3
    H6 --> A3

    A1 --> A6
    A2 --> A6
```

Sources: [MCP_Server/ce_mcp_bridge.lua:1119-1300](), [MCP_Server/mcp_cheatengine.py:407-448]()

---

### Hardware Slot Allocation

**Diagram: DR slot occupancy across concurrent breakpoints**

```mermaid
stateDiagram-v2
    [*] --> "AllSlotsFree": "script loaded / clear_all_breakpoints"
    "AllSlotsFree" --> "Slot1Occupied": "set_breakpoint or set_data_breakpoint"
    "Slot1Occupied" --> "Slot2Occupied": "second set_breakpoint"
    "Slot2Occupied" --> "Slot3Occupied": "third set_breakpoint"
    "Slot3Occupied" --> "Slot4Occupied": "fourth set_breakpoint"
    "Slot4Occupied" --> "Error": "fifth set_* returns error"
    "Slot4Occupied" --> "Slot3Occupied": "remove_breakpoint frees slot 4"
    "Slot3Occupied" --> "Slot2Occupied": "remove_breakpoint frees slot 3"
    "Slot2Occupied" --> "Slot1Occupied": "remove_breakpoint frees slot 2"
    "Slot1Occupied" --> "AllSlotsFree": "remove_breakpoint frees slot 1"
    "Error" --> "Slot3Occupied": "remove one, retry succeeds"
```

Sources: [MCP_Server/ce_mcp_bridge.lua:1132-1145](), [MCP_Server/ce_mcp_bridge.lua:1192-1202](), [AI_Context/MCP_Bridge_Command_Reference.md:556]()

---

## Zombie Cleanup

If the Lua script is reloaded while breakpoints are active, the callbacks would become dangling — the target process would crash or behave unpredictably on the next trigger. `cleanupZombieState()` at [MCP_Server/ce_mcp_bridge.lua:136-183]() runs at script start and calls `debug_removeBreakpoint(bp.address)` for every entry still in `serverState.breakpoints`. The `hw_bp_slots`, `breakpoints`, and `breakpoint_hits` tables are then reset to empty.

This function also cleans up DBVM watches and scan objects. It runs inside `pcall` so that any individual cleanup failure does not abort the rest.

---

## Error Conditions

| Error Message | Cause |
|---------------|-------|
| `"No free hardware breakpoint slots (max 4 debug registers)"` | All four DR0–DR3 slots are in use; call `remove_breakpoint` or `clear_all_breakpoints` first |
| `"Invalid address"` | The `address` parameter could not be resolved by `getAddressSafe()` |
| `"Breakpoint not found: <id>"` | The provided ID is not in `serverState.breakpoints` |

Sources: [MCP_Server/ce_mcp_bridge.lua:1142-1144](), [MCP_Server/ce_mcp_bridge.lua:1199-1201](), [AI_Context/MCP_Bridge_Command_Reference.md:1083-1099]()

---

## Usage Pattern

A typical workflow for identifying what code modifies a known memory address:

1. Use `set_data_breakpoint(address="0x12345678", access_type="w", size=4)` — assigns a DR slot and begins logging.
2. Trigger the game action that modifies the value.
3. Call `get_breakpoint_hits(id="0x12345678", clear=true)` — retrieves records containing `instruction`, `registers`, and `arch`.
4. Use `disassemble` or `find_function_boundaries` on the `instruction` address from each hit to understand the surrounding code.
5. Call `remove_breakpoint(id="0x12345678")` to free the DR slot.

For cases where hardware breakpoints are too visible to anti-cheat, the equivalent operation can be performed at Ring -1 via `start_dbvm_watch`, documented in [DBVM Hypervisor Tools](#6.6).

---

# Page: DBVM Hypervisor Tools

# DBVM Hypervisor Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/AI_Guide_MCP_Server_Implementation.md](AI_Context/AI_Guide_MCP_Server_Implementation.md)
- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/ce_mcp_bridge.lua](MCP_Server/ce_mcp_bridge.lua)
- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)

</details>



This page documents the four MCP tools that operate at the hypervisor (Ring -1) level via Cheat Engine's DBVM subsystem: `get_physical_address`, `start_dbvm_watch`, `stop_dbvm_watch`, and `poll_dbvm_watch`. These tools use the DBK kernel driver and DBVM to intercept physical memory accesses without modifying game memory or using CPU debug registers, making them undetectable to user-space anti-cheat software.

For the hardware debug register breakpoint tools (`set_breakpoint`, `set_data_breakpoint`, etc.) that operate at Ring 0/3, see [Debugging and Breakpoint Tools](#6.5). For an overview of all 43 tools, see [MCP Tool Reference](#6).

---

## Prerequisites

All DBVM tools require two layers of kernel support to be active before they will succeed.

| Requirement | How to Enable | Error if Missing |
|---|---|---|
| DBK kernel driver | CE → Settings → Debugger → Kernel-mode | `"DBK driver not loaded"` |
| DBVM hypervisor | CE → Settings → Debugger → Use DBVM | `"DBVM not running"` |

The Lua handler `cmd_start_dbvm_watch` performs both checks at runtime using `dbk_initialized()` and `dbvm_initialized()` before attempting any watch operation. If DBVM is absent, it attempts a `pcall(dbvm_initialize)` and re-checks before returning an error.

Sources: [MCP_Server/ce_mcp_bridge.lua:1826-1836](), [AI_Context/MCP_Bridge_Command_Reference.md:956-959]()

---

## Why Ring -1 Is Anti-Cheat Safe

Standard approaches to finding what writes to a memory address use either:
- **Software breakpoints** (0xCC / Int3) — visible as a modified code byte in the target process
- **Hardware debug registers** (DR0–DR3) — visible to the OS and any driver that inspects thread context

DBVM intercepts memory at the physical layer, operating beneath the operating system. Because DBVM hooks are placed on physical RAM pages rather than inside the target process's virtual address space, the target process and any anti-cheat driver running at Ring 0 sees no modification to code or registers.

**Layer diagram: DBVM vs. standard debugging**

```mermaid
flowchart TD
    subgraph "Ring 3 (User Mode)"
        GAME["Target Process"]
        AC["Anti-Cheat Driver"]
    end
    subgraph "Ring 0 (Kernel Mode)"
        DBK["DBK Kernel Driver\n(dbk_getPhysicalAddress)"]
        OS["Windows Kernel"]
    end
    subgraph "Ring -1 (Hypervisor)"
        DBVM["DBVM Hypervisor\n(dbvm_watch_writes\ndbvm_watch_reads\ndbvm_watch_executes)"]
        PHYS["Physical RAM Pages"]
    end

    GAME -->|"virtual memory access"| OS
    OS -->|"page table walk"| PHYS
    DBVM -->|"intercepts physical page access\ninvisibly"| PHYS
    AC -->|"inspects registers,\ncode bytes — sees nothing"| GAME
    DBK -->|"translates virtual → physical"| PHYS
```

Sources: [MCP_Server/ce_mcp_bridge.lua:1773-1777](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:13-15](), [AI_Context/MCP_Bridge_Command_Reference.md:956-958]()

---

## Tool: `get_physical_address`

**Purpose:** Translates a virtual address in the attached process into its physical RAM address. This translation is required before any DBVM watch can be set up, since DBVM hooks operate on physical pages.

**Python registration:** [MCP_Server/mcp_cheatengine.py:452-455]()

**Lua handler:** `cmd_get_physical_address` [MCP_Server/ce_mcp_bridge.lua:1781-1811]()

**Parameters:**

| Name | Type | Required | Description |
|---|---|---|---|
| `address` | string/int | Yes | Virtual memory address to translate |

**Returns:**

```json
{
  "success": true,
  "virtual_address": "0x12345678",
  "physical_address": "0x1A2B3C4D",
  "physical_int": 439041101
}
```

**Implementation notes:**
- Calls `dbk_getPhysicalAddress(addr)` wrapped in `pcall` to catch driver-not-loaded errors.
- Returns `success: false` if the result is `nil` or `0` — this means the page is currently swapped out or the address is invalid.
- The `physical_int` field is the raw Lua number, useful for passing to other Lua functions without hex-string conversion.

**Common errors:**

| Error String | Cause |
|---|---|
| `"DBK driver not loaded"` | DBK not initialized; open CE settings |
| `"Could not resolve physical address"` | Page paged out or invalid virtual address |

Sources: [MCP_Server/ce_mcp_bridge.lua:1781-1811](), [AI_Context/MCP_Bridge_Command_Reference.md:960-978]()

---

## Tool: `start_dbvm_watch`

**Purpose:** Begins hypervisor-level monitoring of a memory address. Equivalent to CE's "Find what writes to this address" but invisible to the target process. Also documented in the command reference as `find_what_writes_safe`.

**Python registration:** [MCP_Server/mcp_cheatengine.py:457-460]()

**Lua handler:** `cmd_start_dbvm_watch` [MCP_Server/ce_mcp_bridge.lua:1817-1910]()

**Parameters:**

| Name | Type | Required | Default | Description |
|---|---|---|---|---|
| `address` | string/int | Yes | — | Virtual address to monitor |
| `mode` | string | No | `"w"` | `"w"` (writes), `"r"` (reads), `"rw"` (both), `"x"` (executes) |
| `max_entries` | int | No | `1000` | Internal log buffer size |

**Returns:**

```json
{
  "success": true,
  "status": "monitoring",
  "virtual_address": "0x12345678",
  "physical_address": "0x1A2B3C4D",
  "watch_id": 1,
  "mode": "w",
  "note": "Call stop_dbvm_watch to retrieve results and stop monitoring"
}
```

**Internal implementation steps:**

1. Check `dbk_initialized()` and `dbvm_initialized()`.
2. Resolve physical address via `dbk_getPhysicalAddress(addr)`.
3. Check `serverState.active_watches[watchKey]` — reject duplicate watches on the same address.
4. Build an options bitmask and call the appropriate CE Lua function based on `mode`.
5. Store the returned `watch_id` in `serverState.active_watches[watchKey]`.

**Watch options bitmask** (applied for all modes):

| Bit | Value | Effect |
|---|---|---|
| 0 | 1 | Log multiple hits |
| 1 | 2 | Monitor whole page, ignore size |
| 3 | 8 | Capture stack context |

The bridge always uses `options = 1 + 2 + 8 = 11`.

**DBVM Lua functions dispatched by `mode`:**

| Mode | CE Lua Function Called |
|---|---|
| `"w"` (default) | `dbvm_watch_writes(phys, 1, options, maxEntries)` |
| `"r"` or `"rw"` | `dbvm_watch_reads(phys, 1, options, maxEntries)` |
| `"x"` | `dbvm_watch_executes(phys, 1, options, maxEntries)` |

Sources: [MCP_Server/ce_mcp_bridge.lua:1817-1910](), [AI_Context/MCP_Bridge_Command_Reference.md:982-1006]()

---

## Tool: `stop_dbvm_watch`

**Purpose:** Stops an active watch and returns all logged memory access hits, including the instruction that triggered each hit and the CPU register state at that moment.

**Python registration:** [MCP_Server/mcp_cheatengine.py:462-465]()

**Parameters:**

| Name | Type | Required | Description |
|---|---|---|---|
| `address` | string/int | Yes | The virtual address that was passed to `start_dbvm_watch` |

**Returns:**

```json
{
  "success": true,
  "virtual_address": "0x12345678",
  "physical_address": "0x1A2B3C4D",
  "mode": "w",
  "hit_count": 3,
  "duration_seconds": 10,
  "hits": [
    {
      "hit_number": 1,
      "instruction_address": "0x00402000",
      "instruction": "mov [ecx+4], eax",
      "registers": {
        "RAX": "0x00000064",
        "RCX": "0x12345674",
        "RIP": "0x00402000"
      }
    }
  ]
}
```

**Implementation notes:**
- Looks up the watch by `watchKey = toHex(addr)` in `serverState.active_watches`.
- Calls `dbvm_watch_disable(watch.id)` to stop the hypervisor hook.
- Removes the entry from `serverState.active_watches`.

Sources: [AI_Context/MCP_Bridge_Command_Reference.md:1009-1042](), [MCP_Server/ce_mcp_bridge.lua:16-27](), [MCP_Server/mcp_cheatengine.py:462-465]()

---

## Tool: `poll_dbvm_watch`

**Purpose:** Reads the current hit log from an active watch *without stopping it*. Allows inspecting interim results while monitoring continues.

**Python registration:** [MCP_Server/mcp_cheatengine.py:467-473]()

**Parameters:**

| Name | Type | Required | Default | Description |
|---|---|---|---|---|
| `address` | string/int | Yes | — | Address being monitored |
| `max_results` | int | No | `1000` | Maximum hits to return |

This tool is not listed in the command reference document but is registered as an `@mcp.tool()` in the Python server. Its Lua handler reads from the watch log without calling `dbvm_watch_disable`.

Sources: [MCP_Server/mcp_cheatengine.py:467-473]()

---

## Watch Lifecycle

**DBVM watch state machine**

```mermaid
sequenceDiagram
    participant AI as "AI Agent"
    participant PY as "mcp_cheatengine.py"
    participant LUA as "cmd_start_dbvm_watch\n(ce_mcp_bridge.lua)"
    participant DBK as "dbk_getPhysicalAddress"
    participant DBVM as "dbvm_watch_writes/reads/executes"
    participant STATE as "serverState.active_watches"

    AI->>PY: "start_dbvm_watch(addr, mode)"
    PY->>LUA: "JSON-RPC: start_dbvm_watch"
    LUA->>LUA: "dbk_initialized() + dbvm_initialized()"
    LUA->>DBK: "dbk_getPhysicalAddress(addr)"
    DBK-->>LUA: "phys (physical address)"
    LUA->>DBVM: "dbvm_watch_writes(phys, 1, 11, maxEntries)"
    DBVM-->>LUA: "watch_id"
    LUA->>STATE: "active_watches[watchKey] = {id, physical, mode, start_time}"
    LUA-->>PY: "{success:true, watch_id, ...}"
    PY-->>AI: "monitoring response"

    note over AI,STATE: "Target process runs normally; hypervisor logs accesses"

    AI->>PY: "poll_dbvm_watch(addr)"
    PY->>LUA: "JSON-RPC: poll_dbvm_watch"
    LUA-->>PY: "current hits (watch still active)"
    PY-->>AI: "interim hits"

    AI->>PY: "stop_dbvm_watch(addr)"
    PY->>LUA: "JSON-RPC: stop_dbvm_watch"
    LUA->>DBVM: "dbvm_watch_disable(watch.id)"
    LUA->>STATE: "active_watches[watchKey] = nil"
    LUA-->>PY: "{hits:[...], hit_count, duration_seconds}"
    PY-->>AI: "final results"
```

Sources: [MCP_Server/ce_mcp_bridge.lua:1817-1910](), [MCP_Server/mcp_cheatengine.py:457-473](), [AI_Context/MCP_Bridge_Command_Reference.md:982-1042]()

---

## State Management and Cleanup

Active watches are tracked in `serverState.active_watches` [MCP_Server/ce_mcp_bridge.lua:26](), keyed by the hex-formatted virtual address string (e.g. `"0x12345678"`). Each entry stores:

```
{
  id       -- watch_id returned by dbvm_watch_writes/reads/executes
  physical -- physical address (number)
  mode     -- "w", "r", "rw", or "x"
  start_time -- os.time() at watch start
}
```

When the Lua script is reloaded, `cleanupZombieState()` [MCP_Server/ce_mcp_bridge.lua:136-183]() iterates `serverState.active_watches` and calls `dbvm_watch_disable(watch.id)` on each entry before resetting the table. This prevents orphaned hypervisor hooks from accumulating across script reloads.

**Zombie cleanup flow (DBVM portion):**

```mermaid
flowchart TD
    RELOAD["Script reload / StopMCPBridge()"]
    CLEANUP["cleanupZombieState()"]
    ITER["for key, watch in pairs(serverState.active_watches)"]
    DISABLE["pcall(dbvm_watch_disable, watch.id)"]
    RESET["serverState.active_watches = {}"]

    RELOAD --> CLEANUP
    CLEANUP --> ITER
    ITER --> DISABLE
    DISABLE --> ITER
    ITER -->|"done"| RESET
```

Sources: [MCP_Server/ce_mcp_bridge.lua:136-183](), [AI_Context/AI_Guide_MCP_Server_Implementation.md:129-131]()

---

## Error Reference

| Error String | Tool | Cause |
|---|---|---|
| `"DBK driver not loaded"` | `get_physical_address`, `start_dbvm_watch` | DBK kernel driver not initialized |
| `"DBVM not running"` | `start_dbvm_watch` | DBVM hypervisor not active in CE settings |
| `"Could not resolve physical address"` | `get_physical_address`, `start_dbvm_watch` | Virtual page is paged out or the address is invalid |
| `"Already watching this address"` | `start_dbvm_watch` | A watch is already active on this address; call `stop_dbvm_watch` first |
| `"DBVM watch returned nil"` | `start_dbvm_watch` | DBVM API returned nil; check CE console |
| `"DBVM watch CRASHED/FAILED"` | `start_dbvm_watch` | The `pcall` around `dbvm_watch_writes/reads/executes` raised an error |
| `"dbvm_watch_executes function missing"` | `start_dbvm_watch` (mode=`"x"`) | CE build does not expose execute-watch API |

Sources: [MCP_Server/ce_mcp_bridge.lua:1826-1902](), [AI_Context/MCP_Bridge_Command_Reference.md:1094-1100]()

---

## Typical Usage Pattern

The standard workflow for finding what modifies a memory value invisibly:

```
1. scan_all(value="100", type="dword")
   → Find candidate addresses

2. get_physical_address(address="0x12345678")
   → Verify page is resident in RAM

3. start_dbvm_watch(address="0x12345678", mode="w")
   → Hypervisor hook placed; no change visible to anti-cheat

4. [Trigger game action that should modify value]

5. stop_dbvm_watch(address="0x12345678")
   → Returns list of instructions that wrote to that address,
      with full register state at each hit

6. disassemble(address="0x00402000", count=20)
   → Inspect the writing instruction in context
```

This workflow is documented end-to-end in the command reference at [AI_Context/MCP_Bridge_Command_Reference.md:1044-1058]().

---

# Page: Cheat Engine Lua API Reference

# Cheat Engine Lua API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/CE_LUA_Documentation.md](AI_Context/CE_LUA_Documentation.md)
- [MCP_Server/ce_mcp_bridge.lua](MCP_Server/ce_mcp_bridge.lua)

</details>



This page documents the Cheat Engine Lua global functions, constants, and classes that are directly invoked by `MCP_Server/ce_mcp_bridge.lua`. The primary source for the full CE Lua API is `AI_Context/CE_LUA_Documentation.md`. Only the subset actively used by the bridge is covered in depth here.

- For the MCP tool layer that drives these calls, see [MCP Tool Reference](#6).
- For how the bridge dispatches commands and manages its state, see [Cheat Engine Lua Bridge](#5).
- For the DBVM tool behavior (which maps directly onto the `dbvm_*` functions below), see [DBVM Hypervisor Tools](#6.6).

---

## Command Handler to CE API Mapping

This diagram maps each group of command handler functions in `ce_mcp_bridge.lua` to the CE Lua API functions they invoke.

**CE Lua API Coverage by Command Handler Group**

```mermaid
flowchart LR
    subgraph H["ce_mcp_bridge.lua Command Handlers"]
        h1["cmd_get_process_info<br/>cmd_enum_modules<br/>cmd_get_address_info<br/>cmd_get_symbol_address"]
        h2["cmd_read_memory<br/>cmd_read_integer<br/>cmd_read_string<br/>cmd_read_pointer<br/>cmd_read_pointer_chain"]
        h3["cmd_write_integer<br/>cmd_write_memory<br/>cmd_write_string"]
        h4["cmd_scan_all<br/>cmd_next_scan<br/>cmd_aob_scan<br/>cmd_get_scan_results<br/>cmd_search_string"]
        h5["cmd_disassemble<br/>cmd_get_instruction_info<br/>cmd_analyze_function<br/>cmd_find_function_boundaries"]
        h6["cmd_set_breakpoint<br/>cmd_set_data_breakpoint<br/>cmd_remove_breakpoint<br/>cmd_clear_all_breakpoints"]
        h7["cmd_get_physical_address<br/>cmd_start_dbvm_watch<br/>cmd_stop_dbvm_watch<br/>cmd_poll_dbvm_watch"]
        h8["cmd_dissect_structure<br/>cmd_get_rtti_classname<br/>cmd_generate_signature<br/>cmd_checksum_memory"]
    end
    subgraph A["CE Lua Global API"]
        a1["enumModules()<br/>getOpenedProcessID()<br/>getAddressSafe()<br/>getNameFromAddress()<br/>reinitializeSymbolhandler()"]
        a2["readBytes()<br/>readInteger()<br/>readQword()<br/>readPointer()<br/>readFloat()<br/>readDouble()<br/>readString()"]
        a3["writeBytes()<br/>writeInteger()<br/>writeQword()<br/>writeFloat()<br/>writeDouble()<br/>writeString()"]
        a4["createMemScan()<br/>createFoundList()<br/>AOBScan()"]
        a5["disassemble()<br/>getInstructionSize()<br/>getPreviousOpcode()"]
        a6["debug_setBreakpoint()<br/>debug_removeBreakpoint()<br/>debug_continueFromBreakpoint()"]
        a7["dbk_getPhysicalAddress()<br/>dbvm_watch_writes()<br/>dbvm_watch_reads()<br/>dbvm_watch_retrievelog()<br/>dbvm_watch_disable()"]
        a8["createStructure()<br/>getRTTIClassName()<br/>getUniqueAOB()<br/>md5memory()"]
    end
    h1 --> a1
    h2 --> a2
    h3 --> a3
    h4 --> a4
    h5 --> a5
    h6 --> a6
    h7 --> a7
    h8 --> a8
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2061-2134](), [AI_Context/CE_LUA_Documentation.md:1-200]()

---

## Global Variables

### Process Variable

| Variable | Type | Description |
|---|---|---|
| `process` | `string` | Main module name of the currently attached process. Empty string if no process is open or if the process name is hidden by anti-cheat. |

The bridge checks `(process ~= "" and process)` as a fallback when reporting the process name ([MCP_Server/ce_mcp_bridge.lua:386]()).

### Debug Register Globals

When a breakpoint callback fires, CE populates these globals with the CPU register state at the point of the break. They are readable and writable inside the callback.

**32-bit targets:** `EAX`, `EBX`, `ECX`, `EDX`, `ESI`, `EDI`, `EBP`, `ESP`, `EIP`, `EFLAGS`

**64-bit targets:** `RAX`, `RBX`, `RCX`, `RDX`, `RSI`, `RDI`, `RBP`, `RSP`, `RIP`, `R8`, `R9`, `R10`, `R11`, `R12`, `R13`, `R14`, `R15`, `EFLAGS`

The `captureRegisters()` helper in the bridge reads these globals and serializes them into a table keyed by register name, branching on `targetIs64Bit()` ([MCP_Server/ce_mcp_bridge.lua:71-110]()).

Sources: [AI_Context/CE_LUA_Documentation.md:2-4](), [AI_Context/CE_LUA_Documentation.md:790-793](), [MCP_Server/ce_mcp_bridge.lua:57-110]()

---

## Memory Read Functions

All functions read from the currently attached target process. Addresses may be integers or symbol name strings (CE resolves them via the symbol handler). All functions return `nil` on failure.

| Function | Return | Description |
|---|---|---|
| `readBytes(addr, count, true)` | `{integer,...}` | Returns a 0-indexed Lua table of byte values when the third argument is `true` |
| `readSmallInteger(addr)` | `integer` | 16-bit signed read |
| `readInteger(addr)` | `integer` | 32-bit read |
| `readQword(addr)` | `integer` | 64-bit read |
| `readPointer(addr)` | `integer` | 32/64-bit aware: calls `readQword` on 64-bit targets, `readInteger` on 32-bit |
| `readFloat(addr)` | `number` | IEEE 754 single-precision float |
| `readDouble(addr)` | `number` | IEEE 754 double-precision float |
| `readString(addr, maxlen, wide)` | `string` | Reads until a null terminator; set `wide=true` for UTF-16 (wide char) strings |

`readPointer` is the preferred function in the bridge for any pointer-following operation, removing the need for 32/64-bit branching in pointer chain traversal ([MCP_Server/ce_mcp_bridge.lua:580-589](), [MCP_Server/ce_mcp_bridge.lua:1597-1609]()).

Sources: [AI_Context/CE_LUA_Documentation.md:54-67](), [MCP_Server/ce_mcp_bridge.lua:495-597]()

---

## Memory Write Functions

| Function | Description |
|---|---|
| `writeBytes(addr, {byte,...})` | Writes a Lua table of bytes to the target process |
| `writeByte(addr, value)` | 8-bit write |
| `writeSmallInteger(addr, value)` | 16-bit write |
| `writeInteger(addr, value)` | 32-bit write |
| `writeQword(addr, value)` | 64-bit write |
| `writeFloat(addr, value)` | Single-precision float write |
| `writeDouble(addr, value)` | Double-precision float write |
| `writeString(addr, text, wide)` | Null-terminated string write; `wide=true` for UTF-16 |

All write functions return `true` on success. The bridge wraps every write in `pcall` to catch access violations without crashing the script ([MCP_Server/ce_mcp_bridge.lua:732-753]()).

Sources: [AI_Context/CE_LUA_Documentation.md:57-75](), [MCP_Server/ce_mcp_bridge.lua:724-789]()

---

## Process, Symbol, and Module Functions

| Function | Return | Description |
|---|---|---|
| `getOpenedProcessID()` | `integer` | PID of the attached process; `0` if none |
| `targetIs64Bit()` | `boolean` | `true` if the target is a 64-bit process |
| `enumModules(pid)` | `{Module,...}` | Table of loaded modules. Each entry has `.Name`, `.Address`, `.Size`, `.Is64Bit`, `.PathToFile` |
| `getAddressSafe(symbol)` | `integer` or `nil` | Resolves a symbol name or address expression; returns `nil` if not found (no error raised) |
| `getNameFromAddress(addr, modules, symbols, sections)` | `string` | Converts an address to a symbolic string like `"L2.exe+0x1234"` |
| `getRTTIClassName(addr)` | `string` or `nil` | Reads C++ RTTI metadata from the vtable pointer at `addr`; returns the class name or `nil` |
| `inModule(addr)` | `boolean` | Returns `true` if the address falls within a loaded module |
| `reinitializeSymbolhandler()` | — | Forces CE to re-enumerate modules and reload their symbols |

The bridge always uses `getAddressSafe` rather than `getAddress` to avoid fatal Lua errors on bad or anti-cheat-hidden addresses ([MCP_Server/ce_mcp_bridge.lua:484]()).

When `enumModules()` returns empty (anti-cheat environment), the bridge falls back to `AOBScan("4D 5A 90 00 03 00 00 00")` to detect PE headers by their MZ signature and reads module names from the PE export directory ([MCP_Server/ce_mcp_bridge.lua:327-380]()).

Sources: [AI_Context/CE_LUA_Documentation.md:156-195](), [MCP_Server/ce_mcp_bridge.lua:295-489]()

---

## Memory Scanning API

The scanning API involves two CE objects — `MemScan` and `FoundList` — obtained from factory functions.

### MemScan and FoundList Object Lifecycle

**MemScan / FoundList Lifecycle in serverState**

```mermaid
flowchart TD
    S["cmd_scan_all called"] --> CM["createMemScan()<br/>stored as serverState.scan_memscan"]
    CM --> FS["ms.firstScan(<br/>  scanOption, varType, rtRounded,<br/>  value, nil,<br/>  0, 0x7FFFFFFFFFFFFFFF,<br/>  protection, fsmNotAligned, '1',<br/>  false, false, false, false<br/>)"]
    FS --> WT1["ms.waitTillDone()"]
    WT1 --> CFL["createFoundList(ms)<br/>stored as serverState.scan_foundlist"]
    CFL --> FI["fl.initialize()"]
    FI --> FC["fl.getCount()"]
    FC --> RES["cmd_get_scan_results:<br/>fl.getAddress(i)<br/>fl.getValue(i)"]
    FC --> NS["cmd_next_scan:<br/>fl.destroy() then<br/>ms.nextScan(scanOpt, rtRounded,<br/>  value, nil, false x5)<br/>ms.waitTillDone()"]
    NS --> CFL2["createFoundList(ms) again"]
    CFL2 --> FI
    FC --> STOP["StopMCPBridge / cleanupZombieState:<br/>scan_foundlist.destroy()<br/>scan_memscan.destroy()"]
```

The bridge stores `ms` and `fl` across MCP calls to allow `cmd_next_scan` and `cmd_get_scan_results` to operate on the same session ([MCP_Server/ce_mcp_bridge.lua:651-653]()). Cleanup is handled in `cleanupZombieState()` ([MCP_Server/ce_mcp_bridge.lua:160-168]()).

### Scan Option Constants (`soXxx`)

| Constant | Used when `scan_type` is |
|---|---|
| `soExactValue` | `"exact"` (default) |
| `soIncreasedValue` | `"increased"` |
| `soDecreasedValue` | `"decreased"` |
| `soChanged` | `"changed"` |
| `soUnchanged` | `"unchanged"` |
| `soBiggerThan` | `"bigger"` |
| `soSmallerThan` | `"smaller"` |

### Variable Type Constants (`vtXxx`)

| Constant | Width | Used when `type` parameter is |
|---|---|---|
| `vtByte` | 8-bit | `"byte"` |
| `vtWord` | 16-bit | `"word"` |
| `vtDword` | 32-bit | `"dword"` (default) |
| `vtQword` | 64-bit | `"qword"` |
| `vtSingle` | float | `"float"` |
| `vtDouble` | double | `"double"` |
| `vtString` | string | `"string"` |

### Other Scan Constants

| Constant | Meaning |
|---|---|
| `rtRounded` | Use rounded comparison rather than exact bit equality |
| `fsmNotAligned` | No address alignment constraint |

### AOBScan

`AOBScan(pattern, protection)` scans the attached process for a byte pattern.

- **Pattern format:** space-separated hex bytes, e.g. `"E8 ?? ?? ?? ??"`. Any token that is not a two-digit hex value is treated as a wildcard.
- **Protection flags:** a string like `"+W-C"` (writable, not copy-on-write) or `"+X"` (executable). `*` means "don't care".
- **Return value:** a StringList-like object with `.Count` (integer) and `.getString(i)` (returns hex address string). **Must call `.destroy()` after use.**

The bridge uses `AOBScan` both for `cmd_aob_scan` and as a fallback module enumerator when `enumModules` fails ([MCP_Server/ce_mcp_bridge.lua:603-625](), [MCP_Server/ce_mcp_bridge.lua:424-476]()).

Sources: [AI_Context/CE_LUA_Documentation.md:125](), [AI_Context/CE_LUA_Documentation.md:600-605](), [AI_Context/CE_LUA_Documentation.md:768-783](), [MCP_Server/ce_mcp_bridge.lua:627-722]()

---

## Disassembly Functions

| Function | Return | Description |
|---|---|---|
| `disassemble(addr)` | `string` | Returns `"address - bytes - opcode : extra"` format |
| `getInstructionSize(addr)` | `integer` | Byte count of the instruction at `addr` |
| `getPreviousOpcode(addr)` | `integer` | Estimated address of the preceding instruction (heuristic) |

`disassemble` is called both for building instruction listings ([MCP_Server/ce_mcp_bridge.lua:806-826]()) and from inside DBVM watch result parsing to decode instructions at captured `RIP` values ([MCP_Server/ce_mcp_bridge.lua:2019]()). `getInstructionSize` drives the loop in `cmd_analyze_function` that walks forward through function bodies ([MCP_Server/ce_mcp_bridge.lua:981]()).

Sources: [AI_Context/CE_LUA_Documentation.md:659-663](), [MCP_Server/ce_mcp_bridge.lua:796-855](), [MCP_Server/ce_mcp_bridge.lua:926-1029]()

---

## Structure and Type Analysis

### Structure Object (`createStructure`)

`createStructure(name)` returns a `Structure` object. The bridge creates one named `"MCP_TempStruct"` as a scratch object, uses it, then removes it from the global list ([MCP_Server/ce_mcp_bridge.lua:1440-1478]()).

| Member | Type | Description |
|---|---|---|
| `struct:autoGuess(addr, startOffset, size)` | method | Scans `size` bytes at `addr` and populates the structure with guessed typed elements |
| `struct.Count` | integer | Number of guessed elements |
| `struct.Element[i]` | object | 0-indexed element access |
| `elem.Offset` | integer | Byte offset of this element within the structure |
| `elem.Name` | string | Guessed field name |
| `elem.Vartype` | integer | Variable type constant (`vtByte`, etc.) |
| `elem.Bytesize` | integer | Size in bytes |
| `elem:getValue(baseAddr)` | any | Reads the current value at `baseAddr + elem.Offset` |
| `struct:removeFromGlobalStructureList()` | method | Removes from CE's global structure registry (cleanup) |

Note: `struct:autoGuess(address, offset, size)` is a **method on the Structure object**, distinct from the global function `autoGuess(address)` which only returns a single type guess for one address.

### Type Identification Functions

| Function | Return | Description |
|---|---|---|
| `getRTTIClassName(addr)` | `string` or `nil` | Reads C++ RTTI at the vtable pointer; returns the demangled class name |
| `getUniqueAOB(addr)` | `AOBString, Offset` | Returns a unique byte pattern and the offset within the pattern that corresponds to `addr` |
| `md5memory(addr, size)` | `string` | MD5 hash hex string of the memory region |
| `autoGuess(addr)` | valuetype constant | Global function; CE's heuristic guess of the variable type at a single address |

Sources: [AI_Context/CE_LUA_Documentation.md:166](), [AI_Context/CE_LUA_Documentation.md:187](), [AI_Context/CE_LUA_Documentation.md:384](), [AI_Context/CE_LUA_Documentation.md:583](), [MCP_Server/ce_mcp_bridge.lua:1432-1769]()

---

## Debugger and Breakpoint API

### `debug_setBreakpoint` Signature

```
debug_setBreakpoint(address, size, trigger, method, callbackFn)
```

The bridge always passes `bpmDebugRegister` as the `method` argument, which uses hardware debug registers (DR0–DR3) rather than INT3 software breakpoints. This avoids modifying game memory and is harder for anti-cheat to detect ([MCP_Server/ce_mcp_bridge.lua:1153](), [MCP_Server/ce_mcp_bridge.lua:1211]()).

### Trigger Type Constants

| Constant | Meaning | Bridge Usage |
|---|---|---|
| `bptExecute` | Break when `address` is executed | `cmd_set_breakpoint` (size ignored) |
| `bptWrite` | Break on write to `address` | `cmd_set_data_breakpoint` with `access_type = "w"` |
| `bptAccess` | Break on read or write | `cmd_set_data_breakpoint` with `access_type = "r"` or `"rw"` |

### Breakpoint Method Constants

| Constant | Meaning |
|---|---|
| `bpmDebugRegister` | Use x86/x64 hardware debug registers DR0–DR3. Maximum 4 concurrent breakpoints. |

### Continue Method Constants

| Constant | Meaning |
|---|---|
| `co_run` | Resume execution normally |
| `co_stepinto` | Step into a CALL instruction |
| `co_stepover` | Step over a CALL instruction |

The bridge always passes `co_run` to `debug_continueFromBreakpoint` ([MCP_Server/ce_mcp_bridge.lua:1170](), [MCP_Server/ce_mcp_bridge.lua:1227]()).

### Other Breakpoint Functions

| Function | Description |
|---|---|
| `debug_removeBreakpoint(addr)` | Removes the breakpoint covering `addr` |
| `debug_continueFromBreakpoint(method)` | Must be called from within the breakpoint callback; resumes the stopped thread |

### Breakpoint Callback Contract

The callback passed to `debug_setBreakpoint`:
1. Fires on the CE main thread when the breakpoint is hit.
2. At this point, the debug register globals (`EAX`, `RIP`, etc.) are populated with the thread context.
3. Must call `debug_continueFromBreakpoint(co_run)` and return `1` to suppress the CE debugger UI and continue execution.

The bridge's `captureRegisters()` ([MCP_Server/ce_mcp_bridge.lua:71-110]()) and `captureStack()` ([MCP_Server/ce_mcp_bridge.lua:113-129]()) helpers are called inside these callbacks to build hit records stored in `serverState.breakpoint_hits`.

### Hardware Slot Tracking

The bridge tracks active debug registers in `serverState.hw_bp_slots`, a table indexed 1–4. Setting a fifth breakpoint before clearing one returns an error: `"No free hardware breakpoint slots (max 4 debug registers)"` ([MCP_Server/ce_mcp_bridge.lua:1133-1144]()).

Sources: [AI_Context/CE_LUA_Documentation.md:796-832](), [MCP_Server/ce_mcp_bridge.lua:1119-1300]()

---

## Memory Region API

| Function | Return | Description |
|---|---|---|
| `getMemoryProtection(addr)` | `{r:bool, w:bool, x:bool}` | Returns read/write/execute flags for the page containing `addr` |
| `enumMemoryRegions()` | `{Region,...}` | Returns all memory regions in the process; each has `BaseAddress`, `AllocationBase`, `RegionSize`, `State`, `Protect`, `Type` |

### `enumMemoryRegions` Region Fields

| Field | Type | Description |
|---|---|---|
| `BaseAddress` | integer | Start of the region |
| `RegionSize` | integer | Size in bytes |
| `State` | integer | `0x1000` = committed, `0x2000` = reserved, `0x10000` = free |
| `Protect` | integer | Windows `PAGE_*` protection constant |
| `Type` | integer | Memory type flags |

### Common `Protect` Values

| Value | String | Meaning |
|---|---|---|
| `0x10` | `X` | Execute only |
| `0x20` | `RX` | Read + Execute |
| `0x40` | `RWX` | Read + Write + Execute |
| `0x02` | `R` | Read only |
| `0x04` | `RW` | Read + Write |

The bridge decodes these in `cmd_enum_memory_regions_full` ([MCP_Server/ce_mcp_bridge.lua:1551-1570]()).

Sources: [AI_Context/CE_LUA_Documentation.md:22-23](), [AI_Context/CE_LUA_Documentation.md:125](), [MCP_Server/ce_mcp_bridge.lua:1323-1583]()

---

## DBVM Hypervisor API

These functions require the DBK kernel driver and an active DBVM hypervisor session. See [DBVM Hypervisor Tools](#6.6) for the MCP tool layer built on top of these.

### Prerequisite Check Functions

| Function | Return | Description |
|---|---|---|
| `dbk_initialized()` | `boolean` | `true` if the DBK kernel driver is loaded |
| `dbvm_initialized()` | `boolean` | `true` if the DBVM hypervisor is running |
| `dbvm_initialize()` | — | Attempts to activate DBVM; call only when `dbvm_initialized()` returns `false` |

### Address Translation

| Function | Return | Description |
|---|---|---|
| `dbk_getPhysicalAddress(virtualAddr)` | `integer` | Returns the physical RAM address for a virtual address. Returns `0` or `nil` if the page is not currently resident. |

DBVM monitors physical addresses, so this translation must be performed before starting any watch ([MCP_Server/ce_mcp_bridge.lua:1839-1846]()).

### Watch Functions

| Function | Return | Description |
|---|---|---|
| `dbvm_watch_writes(physAddr, size, options, maxEntries)` | `watch_id` | Begin monitoring writes at the physical address |
| `dbvm_watch_reads(physAddr, size, options, maxEntries)` | `watch_id` | Begin monitoring reads |
| `dbvm_watch_executes(physAddr, size, options, maxEntries)` | `watch_id` | Begin monitoring execution (not available on all CE builds) |
| `dbvm_watch_retrievelog(watch_id)` | `{entry,...}` | Retrieves accumulated log entries without stopping the watch |
| `dbvm_watch_disable(watch_id)` | — | Stops and frees the watch |

Each log entry contains fields `RIP`, `RAX`, `RBX`, `RCX`, `RDX`, `RSI`, `RDI`, `RBP`, `RSP` (integers).

### Options Bitmask

The bridge uses `options = 1 + 2 + 8 = 11` ([MCP_Server/ce_mcp_bridge.lua:1863]()):

| Bit value | Effect |
|---|---|
| `1` | Log multiple accesses, not just the first |
| `2` | Ignore size parameter; log the entire containing page |
| `4` | Include FPU registers in log entries |
| `8` | Include stack pointer context |

### Active Watch Tracking

Active watches are stored in `serverState.active_watches`, keyed by hex virtual address string. Each entry holds `{id, physical, mode, start_time}`. `cleanupZombieState()` calls `dbvm_watch_disable` on all entries when the bridge is stopped or reloaded ([MCP_Server/ce_mcp_bridge.lua:151-157]()).

Sources: [MCP_Server/ce_mcp_bridge.lua:1771-2055](), [MCP_Server/ce_mcp_bridge.lua:136-183]()

---

## Threading and Named Pipe API

The bridge uses CE's threading extensions to decouple blocking pipe I/O (worker thread) from CE API execution (main thread). See [Lua Bridge Threading Model](#2.2) for the architectural context.

**PipeWorker Thread: createThread, createPipe, and synchronize Interactions**

```mermaid
sequenceDiagram
    participant MT as "CE Main Thread (StartMCPBridge)"
    participant WT as "PipeWorker Thread"
    participant P as "Pipe Object (createPipe)"
    MT->>WT: "createThread(PipeWorker)"
    WT->>P: "createPipe(PIPE_NAME, 65536, 65536)"
    WT->>P: "pipe.acceptConnection() — blocking"
    Note over WT,P: "Waits until Python client connects"
    P-->>WT: "pipe.Connected == true"
    loop "per JSON-RPC request"
        WT->>P: "pipe.readBytes(4) — 4-byte LE length header"
        P-->>WT: "length header bytes"
        WT->>P: "pipe.readString(len) — JSON payload"
        P-->>WT: "JSON string"
        WT->>MT: "thread.synchronize(fn)"
        Note over MT: "executeCommand(payload) runs here"
        MT-->>WT: "JSON response string"
        WT->>P: "pipe.writeBytes({b1,b2,b3,b4})"
        WT->>P: "pipe.writeString(response)"
    end
    Note over MT: "StopMCPBridge() called"
    MT->>WT: "serverState.workerThread.terminate()"
    MT->>P: "serverState.workerPipe.destroy()"
    Note over WT: "thread.Terminated == true — loop exits"
```

### Threading Functions

| Function / Property | Description |
|---|---|
| `createThread(fn)` | Spawns a background OS thread; calls `fn(thread)` where `thread` is the thread handle passed as first argument |
| `thread.synchronize(fn)` | Executes `fn` on the CE main thread, blocking the worker thread until it completes. Used to safely call CE API functions. |
| `thread.terminate()` | Signals the thread to stop; sets `thread.Terminated = true` |
| `thread.Terminated` | `boolean`; the `PipeWorker` `while` loop checks this on each iteration |
| `sleep(ms)` | Pauses the calling thread for `ms` milliseconds; used between reconnection attempts |
| `synchronize(fn, ...)` | Global alternative to `thread.synchronize`; calls `fn` from the main thread |

### Named Pipe Functions

These are CE-specific Lua extensions for Windows named pipe server objects:

| Function / Property | Description |
|---|---|
| `createPipe(name, readBufSize, writeBufSize)` | Creates a named pipe server. The pipe name becomes `\\.\pipe\<name>`. Returns a pipe object. |
| `pipe.acceptConnection()` | Blocking call; waits for a client to connect to the pipe |
| `pipe.Connected` | `boolean`; `true` while a client is connected |
| `pipe.readBytes(count)` | Blocking read; returns a Lua table of `count` bytes |
| `pipe.readString(len)` | Reads exactly `len` bytes as a string |
| `pipe.writeBytes({...})` | Writes a byte table to the pipe |
| `pipe.writeString(str)` | Writes a string to the pipe |
| `pipe.destroy()` | Closes and frees the pipe. Also unblocks any pending `readBytes` or `acceptConnection`. |

The current pipe object is stored in `serverState.workerPipe` so that `StopMCPBridge()` can call `pipe.destroy()` to interrupt a blocking worker thread ([MCP_Server/ce_mcp_bridge.lua:2276-2279]()).

Sources: [AI_Context/CE_LUA_Documentation.md:396](), [AI_Context/CE_LUA_Documentation.md:497-499](), [MCP_Server/ce_mcp_bridge.lua:2169-2264](), [MCP_Server/ce_mcp_bridge.lua:2270-2316]()

---

## Utility Functions

| Function | Return | Description |
|---|---|---|
| `autoAssemble(script)` | `success, disableInfo` | Executes a CE Auto Assembler script. `disableInfo` contains alloc and symbol tables. |
| `createStringlist()` | `StringList` | Creates a string list object with `.Count`, `[]` index access, and `.destroy()` |
| `getThreadlist(list)` | — | Fills a `StringList` with hex thread IDs of all threads in the attached process |
| `loadstring(code)` | `fn, err` | Standard Lua; compiles a string to a function. Returns `nil, errormsg` on syntax error. |
| `md5memory(addr, size)` | `string` | Hex MD5 hash of the memory region at `addr` for `size` bytes |
| `pcall(fn, ...)` | `ok, result` | Standard Lua protected call; returns `false, errormsg` on error instead of raising |
| `print(msg)` | — | Outputs to the CE Lua console |
| `os.time()` | `integer` | Current Unix timestamp; used for breakpoint hit timestamps |

The `cmd_evaluate_lua` handler uses `loadstring` + `pcall` to safely execute arbitrary Lua within the CE process ([MCP_Server/ce_mcp_bridge.lua:1306-1317]()). The `cmd_get_thread_list` handler uses `createStringlist()` + `getThreadlist(list)` then iterates with `list.Count` and `list[i]` ([MCP_Server/ce_mcp_bridge.lua:1483-1502]()).

Sources: [AI_Context/CE_LUA_Documentation.md:214-216](), [AI_Context/CE_LUA_Documentation.md:396](), [AI_Context/CE_LUA_Documentation.md:1127-1129](), [AI_Context/CE_LUA_Documentation.md:404](), [MCP_Server/ce_mcp_bridge.lua:1304-1532]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/requirements.txt](MCP_Server/requirements.txt)
- [MCP_Server/test_mcp.py](MCP_Server/test_mcp.py)

</details>



This page documents the standalone test suite for the MCP bridge: `MCP_Server/test_mcp.py`. It covers the wire-level test client, the test framework classes, the validator library, the full list of test categories, and how to run and interpret results.

This suite tests the Lua bridge directly over the named pipe — it does **not** go through the Python MCP server or an AI agent. For documentation of the Python server itself, see page [4](#4). For the Lua bridge being tested, see page [5](#5).

---

## Overview

`test_mcp.py` is a self-contained Python script that connects directly to the named pipe `\\.\pipe\CE_MCP_Bridge_v99` and exercises all command handlers registered in `ce_mcp_bridge.lua`. It validates not just success/failure but the correctness of returned data fields.

**What it tests:**
- All 43 MCP commands grouped into 9 categories
- Wire-protocol correctness (JSON-RPC 2.0 framing)
- Response field presence and type
- Data correctness (e.g., MZ header bytes, MD5 hash length, architecture values)
- Conditional DBVM tests that skip gracefully when the driver is absent

**What it requires:**
- Windows (uses `win32file`, `win32pipe` from `pywin32`)
- `ce_mcp_bridge.lua` loaded and running inside Cheat Engine
- A process attached to Cheat Engine

---

## Architecture: Test Client vs. Normal Client

The test client implements the same wire protocol as `mcp_cheatengine.py` but connects to the pipe independently. This lets the suite validate the Lua bridge in isolation.

**Diagram: Test client vs. production client pipe connection**

```mermaid
flowchart LR
    subgraph "Production Path"
        AI["AI Agent"]
        PY["mcp_cheatengine.py"]
        AI -->|"stdio JSON-RPC"| PY
    end

    subgraph "Test Path"
        TEST["test_mcp.py\nMCPTestClient"]
    end

    subgraph "Lua Bridge"
        PIPE["Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"]
        LUA["ce_mcp_bridge.lua\ncommandHandlers"]
        PIPE --> LUA
    end

    PY -->|"length-prefixed JSON-RPC"| PIPE
    TEST -->|"same wire format"| PIPE
```

Sources: [MCP_Server/test_mcp.py:24-75]()

---

## Wire Protocol Used by the Test Client

`MCPTestClient` implements the same length-prefixed JSON-RPC 2.0 format used by the production Python server.

**Message format (send):**

```
[ 4-byte little-endian length ][ UTF-8 JSON payload ]
```

**JSON payload structure:**

```json
{
  "jsonrpc": "2.0",
  "method": "ping",
  "params": {},
  "id": 1
}
```

**Response structure:**

```json
{
  "jsonrpc": "2.0",
  "result": { "success": true, ... },
  "id": 1
}
```

The `send_command` method increments `self.request_id` for each call, packs the 4-byte header with `struct.pack('<I', len(data))`, writes header + payload in one `WriteFile` call, then reads the 4-byte response header followed by the response body.

Sources: [MCP_Server/test_mcp.py:51-71]()

---

## Core Classes

### `MCPTestClient`

Handles connection and message I/O to the named pipe.

| Method | Description |
|---|---|
| `connect()` | Opens `\\.\pipe\CE_MCP_Bridge_v99` using `win32file.CreateFile`. Returns `bool`. |
| `send_command(method, params)` | Serializes JSON-RPC, writes to pipe, reads and deserializes response. Returns the full response `dict`. |
| `close()` | Calls `win32file.CloseHandle` on the pipe handle. |

Sources: [MCP_Server/test_mcp.py:31-75]()

---

### `TestResult`

A simple namespace holding three string constants used as result tags.

| Constant | Value | Meaning |
|---|---|---|
| `PASSED` | `"PASSED"` | All validators returned `True` |
| `FAILED` | `"FAILED"` | Command error, protocol error, or at least one validator failed |
| `SKIPPED` | `"SKIPPED"` | `skip_reason` was set; no command was sent |

Sources: [MCP_Server/test_mcp.py:26-29]()

---

### `TestCase`

Represents one test. Constructed with a human-readable name, the command method name, optional params, a list of validator callables, and an optional `skip_reason`.

**Constructor parameters:**

| Parameter | Type | Purpose |
|---|---|---|
| `name` | `str` | Display label in output |
| `method` | `str` | JSON-RPC method name (e.g., `"ping"`) |
| `params` | `dict` | Parameters sent with the command |
| `validators` | `list[Callable]` | Ordered list of validator factory results |
| `skip_reason` | `str \| None` | If set, test is skipped without sending |

**`run(client)` logic:**

```mermaid
flowchart TD
    A["run(client) called"]
    B{"skip_reason set?"}
    C["Mark SKIPPED, return"]
    D["client.send_command(method, params)"]
    E{"protocol-level\nerror in response?"}
    F["Mark FAILED (protocol error)"]
    G{"response.success == False?"}
    H["Mark FAILED (command error)"]
    I["Run each validator(response)"]
    J{"Any validator\nreturned False?"}
    K["Mark FAILED, list errors"]
    L["Mark PASSED"]

    A --> B
    B -->|"yes"| C
    B -->|"no"| D
    D --> E
    E -->|"yes"| F
    E -->|"no"| G
    G -->|"yes"| H
    G -->|"no"| I
    I --> J
    J -->|"yes"| K
    J -->|"no"| L
```

Sources: [MCP_Server/test_mcp.py:108-185]()

---

## Validator Functions

Validators are factory functions that each return a `(bool, str)` tuple-returning callable. They are passed the parsed `result` dict from the response.

**Diagram: Validator factory → callable → (valid, message)**

```mermaid
flowchart LR
    subgraph "Factory call (test definition time)"
        F1["has_field(\"version\", str)"]
        F2["field_equals(\"success\", True)"]
        F3["field_in_range(\"size\", 1, 15)"]
        F4["field_is_hex_address(\"address\")"]
        F5["array_not_empty(\"modules\")"]
        F6["mz_header_check()"]
        F7["arch_is_valid()"]
        F8["version_check(\"11.4\")"]
    end

    subgraph "Callable returned"
        V["validator(response_dict)\nreturns (bool, str)"]
    end

    F1 --> V
    F2 --> V
    F3 --> V
    F4 --> V
    F5 --> V
    F6 --> V
    F7 --> V
    F8 --> V
```

### Validator Reference

| Factory | What it checks |
|---|---|
| `has_field(field, field_type?)` | Field exists in response; optionally checks `isinstance(value, field_type)` |
| `field_equals(field, expected)` | `response[field] == expected` |
| `field_in_range(field, min_val, max_val)` | Numeric field satisfies `min_val <= value <= max_val` |
| `field_is_hex_address(field)` | Field is a string starting with `0x` that parses as hex |
| `array_not_empty(field)` | Field is a `list` with at least one element |
| `array_min_length(field, min_len)` | Field is a `list` with `len >= min_len` |
| `bytes_match_pattern(bytes_field, data_field)` | `bytes` array equals byte values parsed from a hex string like `"4D 5A 90 00"` |
| `mz_header_check()` | First two bytes of `response["bytes"]` are `0x4D, 0x5A` (`MZ`) |
| `arch_is_valid()` | `response["arch"]` is `"x86"` or `"x64"` |
| `version_check(expected_prefix)` | `response["version"]` starts with the given prefix |

Lambda validators are also used inline for one-off checks (e.g., verifying MD5 hash length is exactly 32 characters).

Sources: [MCP_Server/test_mcp.py:192-302]()

---

## Test Categories

The `main()` function runs tests in 9 sequential categories. Earlier categories inform the address values used in later ones — in particular, the module base address is resolved from `enum_modules` before memory reading tests run, and the entry point is resolved from the PE header before disassembly tests run.

**Diagram: Test execution flow and data dependencies**

```mermaid
flowchart TD
    subgraph "Category 1: Basic & Utility"
        C1["ping\nget_process_info\nevaluate_lua (x3)"]
    end

    subgraph "Category 2: Memory Scanning"
        C2["scan_all\nget_scan_results\naob_scan\nsearch_string"]
    end

    subgraph "Address Resolution"
        AR["enum_modules\n→ module_base\nread_integer(+0x3C, +0x28)\n→ entry_point"]
    end

    subgraph "Category 3: Memory Reading"
        C3["read_memory\nread_integer (byte/word/dword)\nread_string"]
    end

    subgraph "Category 4: Disassembly & Analysis"
        C4["disassemble\nget_instruction_info\nfind_function_boundaries\nanalyze_function"]
    end

    subgraph "Category 5: Reference Finding"
        C5["find_references\nfind_call_references"]
    end

    subgraph "Category 6: Breakpoints"
        C6["list_breakpoints\nclear_all_breakpoints"]
    end

    subgraph "Category 7: Modules"
        C7["enum_modules\nget_symbol_address\nget_memory_regions"]
    end

    subgraph "Category 8: High-Level"
        C8["get_thread_list\nenum_memory_regions_full\ndissect_structure\nread_pointer_chain\nauto_assemble\nget_rtti_classname\nget_address_info\nchecksum_memory\ngenerate_signature (SKIPPED)"]
    end

    subgraph "Category 9: DBVM"
        C9["get_physical_address\nstart_dbvm_watch (conditional)\nstop_dbvm_watch (conditional)"]
    end

    C1 --> AR
    C2 --> AR
    AR -->|"module_base"| C3
    AR -->|"entry_point"| C4
    AR -->|"entry_point"| C5
    C4 --> C5
    C5 --> C6
    C6 --> C7
    C7 --> C8
    C8 --> C9
```

Sources: [MCP_Server/test_mcp.py:309-896]()

---

### Category Detail Table

| # | Category | Tests | Notable Validators |
|---|---|---|---|
| 1 | Basic & Utility | `ping`, `get_process_info`, `evaluate_lua` (×3) | `version_check("11.4")`, exact result `"4"` for `2+2`, `"true"/"false"` for `targetIs64Bit()` |
| 2 | Memory Scanning | `scan_all`, `get_scan_results`, `aob_scan`, `search_string` | `field_in_range("count", 1, 100000000)`, `array_not_empty("results")` |
| 3 | Memory Reading | `read_memory`, `read_integer` (byte/word/dword), `read_string` | `mz_header_check()`, `field_equals("value", 0x4D)`, `bytes_match_pattern` |
| 4 | Disassembly & Analysis | `disassemble`, `get_instruction_info`, `find_function_boundaries`, `analyze_function` | `field_in_range("size", 1, 15)`, each instruction has `address`/`bytes`/`instruction` |
| 5 | Reference Finding | `find_references`, `find_call_references` | `arch_is_valid()`, `has_field("references", list)` |
| 6 | Breakpoints | `list_breakpoints`, `clear_all_breakpoints` | `has_field("breakpoints", list)`, `has_field("removed", int)` |
| 7 | Modules | `enum_modules`, `get_symbol_address`, `get_memory_regions` | `has_field("modules", list)`, `has_field("regions", list)` |
| 8 | High-Level | `get_thread_list`, `enum_memory_regions_full`, `dissect_structure`, `read_pointer_chain`, `auto_assemble`, `get_rtti_classname`, `get_address_info`, `checksum_memory`, `generate_signature` | MD5 is 32 chars, `field_is_hex_address("final_address")`, `has_field("found", bool)` |
| 9 | DBVM | `get_physical_address`, `start_dbvm_watch`, `stop_dbvm_watch` | `"physical_address"` present on success; DBVM tests skip if `get_physical_address` fails |

Sources: [MCP_Server/test_mcp.py:319-897]()

---

## Skipped Tests and Conditional Execution

Two mechanisms produce `SKIPPED` results:

1. **Static skip** — `generate_signature` is always skipped because `getUniqueAOB()` in the Lua bridge scans all memory and can block for several minutes. Its `TestCase` is constructed with `skip_reason="getUniqueAOB scans all memory (blocking, can take minutes)"`. [MCP_Server/test_mcp.py:807-811]()

2. **Dynamic skip** — DBVM watch tests (`start_dbvm_watch`, `stop_dbvm_watch`) are skipped if `get_physical_address` fails. The result of that test determines whether `dbvm_available` is `True`, and the two watch `TestCase` objects are constructed with either live validators or a `skip_reason` accordingly. [MCP_Server/test_mcp.py:843-896]()

When DBVM is present, `stop_dbvm_watch` is always executed regardless of whether `start_dbvm_watch` passed, to ensure cleanup. [MCP_Server/test_mcp.py:869-878]()

---

## Address Resolution Strategy

Rather than using hardcoded addresses, the test suite resolves real addresses at runtime:

1. **`module_base`**: Calls `enum_modules` and takes the address of the first module returned. Falls back to `0x400000` if no modules are found. [MCP_Server/test_mcp.py:452-468]()

2. **`entry_point`**: Reads the PE header to find the true code entry point:
   - Read `dword` at `module_base + 0x3C` → `pe_offset`
   - Read `dword` at `module_base + pe_offset + 0x28` → `entry_rva`
   - `entry_point = module_base + entry_rva`
   - Falls back to `module_base + 0x1000` if PE parsing fails. [MCP_Server/test_mcp.py:556-569]()

This ensures disassembly and analysis tests operate on actual executable code rather than PE header data, which is not valid x86/x64.

---

## Running the Tests

**Prerequisites:**
- Cheat Engine is open with `ce_mcp_bridge.lua` loaded (Execute Script → Run)
- A target process is attached in Cheat Engine
- Python environment with `pywin32 >= 306` installed

**Command:**

```
python MCP_Server/test_mcp.py
```

The script exits with code `0` if all non-skipped tests pass, or `1` if any test fails. [MCP_Server/test_mcp.py:958-960]()

---

## Reading the Output

Each test prints a separator block showing its name, the (truncated) response JSON, and its result symbol.

| Symbol | Meaning |
|---|---|
| `✓ PASSED` | All validators passed |
| `✗ FAILED` | Protocol error, command error, or validator failure |
| `⊘ SKIPPED` | `skip_reason` was set |

Validation failures print each failed validator's message prefixed with `- `.

The summary at the end groups results by category:

```
Basic & Utility: 5/5 passed
Scanning: 4/4 passed
Memory Reading: 5/5 passed
Disassembly: 4/4 passed
References: 2/2 passed
Breakpoints: 2/2 passed
Modules: 3/3 passed
High-Level: 8/9 passed (1 skipped)
DBVM: 1/3 passed (2 skipped)

TOTAL: 34 passed, 0 failed, 3 skipped (of 37)
PASS RATE: 100% (excluding skipped)
```

The final line is one of three outcomes based on the `failed` count: `🎉 ALL TESTS PASSED`, `✅ MOSTLY PASSED` (1–2 failures), or `⚠ N test(s) failed`. [MCP_Server/test_mcp.py:900-952]()

---

## Helper Utilities

Three standalone validation helper functions are defined outside the validator factory system for use in custom inline lambdas:

| Function | Signature | Purpose |
|---|---|---|
| `validate_hex_address` | `(value: str) -> bool` | Checks `0x` prefix and parsability as hex |
| `validate_bytes_match_data` | `(bytes_array: list, data_string: str) -> bool` | Parses space-separated hex string and compares element-by-element |
| `validate_integer_in_range` | `(value: int, min_val: int, max_val: int) -> bool` | Bounds check with `isinstance` guard |

Sources: [MCP_Server/test_mcp.py:82-101]()

---

# Page: Dependencies and Platform Requirements

# Dependencies and Platform Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MCP_Server/requirements.txt](MCP_Server/requirements.txt)

</details>



This page documents the software dependencies, platform constraints, and license terms for the cheatengine-mcp-bridge project. It covers what must be installed before the bridge can run and explains *why* each dependency exists architecturally.

For step-by-step installation and configuration instructions, see [Setup and Configuration](#3). For a description of how the Python server uses these dependencies at runtime, see [Python MCP Server](#4).

---

## Scope

The bridge consists of two runtime components, each with its own dependency surface:

- **`MCP_Server/mcp_cheatengine.py`** — the Python process, with explicit pip-installable dependencies listed in `MCP_Server/requirements.txt`
- **`MCP_Server/ce_mcp_bridge.lua`** — the Lua script that runs inside Cheat Engine, with no external package manager; its dependencies are the Cheat Engine runtime itself

---

## Python Dependencies

The pip requirements are declared in [MCP_Server/requirements.txt:1-8]().

| Package | Version Constraint | Role |
|---|---|---|
| `mcp` | `>= 1.0.0` | Model Context Protocol SDK; provides `FastMCP` and the `@mcp.tool()` decorator |
| `pywin32` | `>= 306` | Windows API bindings; provides `win32file`, `win32pipe`, and `winerror` used for named pipe I/O |

### `mcp >= 1.0.0`

The `mcp` package is the Python implementation of the Model Context Protocol. It provides:

- The `FastMCP` server class instantiated in `mcp_cheatengine.py`
- The `@mcp.tool()` decorator used to register all 43 tool handlers
- The stdio-based JSON-RPC transport that AI agents (Claude, Cursor, Copilot, etc.) communicate over

This package handles the entire AI-agent-facing side of the bridge. Without it, no MCP tool calls from any AI agent can be received or dispatched.

Sources: [MCP_Server/requirements.txt:4-5]()

### `pywin32 >= 306`

`pywin32` provides Python bindings to the Windows API. The bridge uses a narrow subset of it, specifically for named pipe operations:

| Module / Symbol | Usage |
|---|---|
| `win32pipe` | `CreateNamedPipe`, `ConnectNamedPipe`, `DisconnectNamedPipe` |
| `win32file` | `WriteFile`, `ReadFile`, `CloseHandle` |
| `winerror` | `ERROR_PIPE_CONNECTED`, `ERROR_NO_DATA` constants |
| `pywintypes` | `error` exception type for pipe-level error handling |

These calls are made in `mcp_cheatengine.py` to open and communicate with the named pipe `\\.\pipe\CE_MCP_Bridge_v99` that `ce_mcp_bridge.lua` creates on the Cheat Engine side.

There is no pure-Python cross-platform substitute for this; the Windows Named Pipe API is a Win32 concept. This is a primary reason the system is Windows-only (see [Platform Constraints](#platform-constraints) below).

Sources: [MCP_Server/requirements.txt:7-8]()

---

## Dependency Map

The following diagram maps each Python dependency to the code layer it enables.

**Diagram: Python Package to Component Mapping**

```mermaid
flowchart TD
    REQ["MCP_Server/requirements.txt"]

    subgraph pkg1["mcp >= 1.0.0"]
        FASTMCP_PKG["FastMCP class"]
        TOOL_DECORATOR["@mcp.tool() decorator"]
        STDIO_TRANSPORT["stdio JSON-RPC transport"]
    end

    subgraph pkg2["pywin32 >= 306"]
        WIN32PIPE["win32pipe\nCreateNamedPipe / ConnectNamedPipe"]
        WIN32FILE["win32file\nReadFile / WriteFile"]
        WINERROR["winerror\nERROR_PIPE_CONNECTED / ERROR_NO_DATA"]
        PYWINTYPES["pywintypes.error\nexception type"]
    end

    subgraph pyserver["MCP_Server/mcp_cheatengine.py"]
        FASTMCP_INST["FastMCP('CheatEngine') instance"]
        TOOL_HANDLERS["43 @mcp.tool() handlers"]
        PIPE_CONN["Named pipe connect / read / write"]
    end

    REQ --> pkg1
    REQ --> pkg2

    FASTMCP_PKG --> FASTMCP_INST
    TOOL_DECORATOR --> TOOL_HANDLERS
    STDIO_TRANSPORT --> TOOL_HANDLERS

    WIN32PIPE --> PIPE_CONN
    WIN32FILE --> PIPE_CONN
    WINERROR --> PIPE_CONN
    PYWINTYPES --> PIPE_CONN
```

Sources: [MCP_Server/requirements.txt:1-8]()

---

## Platform Constraints

### Windows-Only

The bridge is **Windows-only**. This is not a soft constraint; it is structural at multiple layers:

| Layer | Windows-Specific Element | Why it Cannot Be Abstracted |
|---|---|---|
| Python server | `pywin32` (`win32pipe`, `win32file`) | Named Pipe API is a Win32 concept with no POSIX equivalent |
| Named pipe path | `\\.\pipe\CE_MCP_Bridge_v99` | This UNC-style path only exists on Windows |
| Lua bridge | `createNamedPipe`, `connectNamedPipe` inside `ce_mcp_bridge.lua` | CE's Lua exposes Win32 pipe APIs |
| Cheat Engine itself | CE is a Windows application | No Linux/macOS CE equivalent exists |
| DBVM / DBK driver | Kernel driver loaded by CE | Windows kernel driver; Ring -1 hypervisor is x86 Windows-only |

No conditional imports or platform guards are present in `mcp_cheatengine.py`; the code assumes Windows throughout.

### Cheat Engine Runtime

`ce_mcp_bridge.lua` runs *inside* Cheat Engine. This means Cheat Engine itself is a hard runtime dependency for the Lua side of the bridge. The Lua environment is provided by CE; there is no standalone Lua interpreter involved. All CE API globals (`readBytes`, `writeBytes`, `enumModules`, `autoAssemble`, `debugger_*`, etc.) are provided by the CE runtime, not by any imported Lua library.

For DBVM-specific tools (`get_physical_address`, `start_dbvm_watch`, etc.), CE must have been built or configured with DBVM/DBK support. See [DBVM Hypervisor Tools](#6.6) and [Setup and Configuration](#3) for details.

### Python Version

No explicit Python version constraint is stated in [MCP_Server/requirements.txt:1-8](). The `mcp` package (version >= 1.0.0) requires Python 3.10 or later in practice. The `pywin32 >= 306` package supports Python 3.x on Windows.

---

## Dependency Topology at Runtime

**Diagram: Runtime Dependency Resolution per Component**

```mermaid
flowchart LR
    subgraph windows["Windows OS (required)"]
        subgraph ce_proc["Cheat Engine Process"]
            LUA_RT["CE Lua runtime\n(built into CE)"]
            CE_API["CE globals: readBytes,\nwriteBytes, enumModules,\ndebugger_*, autoAssemble"]
            DBK["DBK kernel driver\n(DBVM support)"]
            LUA_RT --> CE_API
            LUA_RT --> DBK
        end

        NAMED_PIPE["Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99\n(Win32 kernel object)"]

        subgraph py_proc["Python Process"]
            MCP_PKG["mcp >= 1.0.0\n(FastMCP, @mcp.tool)"]
            PY32_PKG["pywin32 >= 306\n(win32pipe, win32file)"]
            PY_SCRIPT["mcp_cheatengine.py"]
            MCP_PKG --> PY_SCRIPT
            PY32_PKG --> PY_SCRIPT
        end

        ce_proc <-->|"IPC"| NAMED_PIPE
        NAMED_PIPE <-->|"IPC"| py_proc
    end
```

Sources: [MCP_Server/requirements.txt:1-8]()

---

## License

The project is released under the **MIT License** as declared in [LICENSE:1-21]().

Key terms:

- Copyright holder: `miscusi-peek`, 2025
- Permission is granted to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software without restriction
- The license text and copyright notice must be included in all copies or substantial portions of the software
- The software is provided **"as is"** with no warranty of any kind; the authors are not liable for any damages arising from use

The MIT License applies to all files in the repository, including `MCP_Server/mcp_cheatengine.py`, `MCP_Server/ce_mcp_bridge.lua`, `MCP_Server/test_mcp.py`, and all documentation files under `AI_Context/`.

Note that `mcp` (Anthropic's MCP SDK) and `pywin32` each carry their own separate licenses; the MIT License here covers only the bridge code itself, not its dependencies.

Sources: [LICENSE:1-21]()