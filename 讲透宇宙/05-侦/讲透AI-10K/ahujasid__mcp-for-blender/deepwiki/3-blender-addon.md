<!-- source: DeepWiki mcp.deepwiki.com · repo ahujasid/mcp-for-blender · page 3 Blender Addon · fetched 2026-11-19 -->

# Blender Addon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon.py](addon.py)
- [src/blender_mcp/bundled/addon.py](src/blender_mcp/bundled/addon.py)

</details>



## Purpose and Scope

The **Blender Addon** functions as the local bridge inside Blender, enabling external Model Context Protocol (MCP) clients to interact directly with the 3D viewport, scene graph, and Python API (`bpy`). Implemented primarily within `addon.py` [addon.py:1-125]() and bundled under `src/blender_mcp/bundled/addon.py` [src/blender_mcp/bundled/addon.py:1-125](), this component packages a TCP socket server, user interface panels, custom preferences, and a command dispatch pipeline. 

As a parent page, this document provides a high-level architectural overview of the addon components. For deep technical implementations, refer to the child pages:
- For execution safety and handlers, see [Command Execution & Threading Model](#3.1).
- For installation routines and version handshakes, see [Addon Distribution, Versioning & Compatibility](#3.2).

```mermaid
graph TD
    sub5["Natural_Language_Space"]
    sub5 --> LLM["LLM_Client"]
    LLM -->|MCP_JSON_RPC| Server["blender_mcp.server"]
    
    sub6["Code_Entity_Space"]
    Server -->|TCP_Socket| SocketServer["BlenderMCPServer_in_addon.py"]
    SocketServer -->|Queue_and_Timer| MainThread["bpy.app.timers_drain"]
    MainThread -->|Execute_Command| BpyAPI["bpy.ops_and_context"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Bridging natural language interaction from LLM clients to internal Blender `bpy` code entities via the bundled addon socket server.*

Sources: `addon.py:1-125`, `src/blender_mcp/bundled/addon.py:1-125`

---

## Addon Architecture & Core Components

The bundled addon integrates deeply into Blender's runtime environment through several key mechanisms:
- **Socket Server**: Listens on a configurable port for incoming JSON payloads from the MCP server backend.
- **UI Panel & Preferences**: Registers sidebar tools under `View3D > Sidebar > MCP for Blender` [addon.py:37]() to expose server controls, connection status, and diagnostic tools.
- **Protocol Handshake**: Enforces strict compatibility checks using `ADDON_PROTOCOL_VERSION` [addon.py:44]() to prevent API drift between the Python package and the in-Blender script.
- **Lifecycle Management**: Automatically handles server startup, shutdown, and scene-load persistence via background handlers and timer callbacks like `_blendermcp_ensure_server_running` [addon.py:155-176]().

```mermaid
graph TD
    sub7["Natural_Language_Space"]
    sub7 --> UserTrigger["User_Command_or_AutoStart"]

    sub8["Code_Entity_Space"]
    UserTrigger --> LoadHandler["_blendermcp_ensure_server_running"]
    LoadHandler --> CheckPort["_blendermcp_port_has_listener"]
    CheckPort -->|Port_Free| StartServer["BlenderMCPServer.start"]
    StartServer --> UpdateState["scene.blendermcp_server_running"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Flow of initialization, port checking, and server startup managed by `addon.py` lifecycle functions.*

Sources: `addon.py:32-178`, `src/blender_mcp/bundled/addon.py:32-178`

---

## 3.1 Command Execution & Threading Model

Because Blender's internal Python API (`bpy`) is strictly single-threaded and unsafe to access from background socket threads, the addon relies on a thread-safe command queue coupled with `bpy.app.timers` to drain tasks on the main UI thread. Handlers process operations such as scene information extraction, world state snapshots, viewport screenshots, object picking, and arbitrary code execution (`execute_code`). Furthermore, auto-start routines ensure the server restarts gracefully across session loads and blend-file switches.

For detailed information on thread safety, queue mechanics, and specific command handlers, see [Command Execution & Threading Model](#3.1).

Sources: `addon.py:1-178`, `src/blender_mcp/bundled/addon.py:1-178`

---

## 3.2 Addon Distribution, Versioning & Compatibility

Managing the addon across multiple Blender installations requires discovering user preference paths, handling automated installations, performing backups during updates, and verifying protocol synchronization. The `addon_manager.py` module manages version handshakes using `EXPECTED_ADDON_PROTOCOL_VERSION` to match `ADDON_PROTOCOL_VERSION` [addon.py:44](), guaranteeing graceful degradation or warning prompts when version mismatches occur across varying Blender releases.

For detailed information on directory discovery, installation flows, and protocol handshakes, see [Addon Distribution, Versioning & Compatibility](#3.2).

Sources: `addon.py:43-45`

---

