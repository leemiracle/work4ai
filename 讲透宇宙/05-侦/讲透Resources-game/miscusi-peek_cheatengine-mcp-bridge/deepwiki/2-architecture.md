<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 2 Architecture · fetched 2026-11-16 -->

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

