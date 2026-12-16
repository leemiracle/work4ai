<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 3 Setup and Configuration · fetched 2026-11-16 -->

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

