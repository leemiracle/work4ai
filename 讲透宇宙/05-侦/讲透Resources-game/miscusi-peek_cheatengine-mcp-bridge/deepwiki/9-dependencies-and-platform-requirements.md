<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 9 Dependencies and Platform Requirements · fetched 2026-11-16 -->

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