<!-- source: DeepWiki mcp.deepwiki.com · repo ahujasid/mcp-for-blender · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [addon.py](addon.py)
- [src/blender_mcp/server.py](src/blender_mcp/server.py)

</details>



## Purpose and Scope
This page provides a comprehensive technical reference of core terms, architectural primitives, subsystem identifiers, and data structures used throughout `mcp-for-blender`. Each entry details the conceptual definition, implementation mechanism, runtime data flow, and precise code pointers across the server and Blender addon codebases.

---

## Core Technical Definitions

### Model Context Protocol (MCP)
An open standard protocol developed by Anthropic that enables AI models to securely interact with local tools, resources, and execution environments. In `mcp-for-blender`, the server instance running via `uvx` acts as an MCP server (`FastMCP`), exposing a structured tool and resource surface to LLM clients (such as Claude Desktop, Cursor, or Claude Code). The MCP server bridges natural language agent intents to physical Blender commands via a persistent TCP socket connection.

* **Code Pointers**: `[src/blender_mcp/server.py:1-50]()`, `[src/blender_mcp/server.py:108-182]()`
* **Sources**: `[src/blender_mcp/server.py:1-182]()`

### Bring Your Own Key (BYOK)
A configuration pattern where users supply their own third-party API credentials (such as keys for Poly Pizza, Sketchfab, or 3D generation backends like Tripo/Rodin) rather than routing authentication through a centralized proxy. These keys are read from environment variables or persistent user configurations and injected into API request headers by the server.

* **Code Pointers**: `[addon.py:53-59]()`
* **Sources**: `[addon.py:53-59]()`

### Premium Tier & Gating
A monetization and capability tier that unlocks advanced AI 3D generation providers and high-performance proxies. License keys activate premium features via signature validation, controlling access to restricted generation functions and model endpoints through feature gating decorators.

* **Code Pointers**: `[src/blender_mcp/server.py:29-30]()`, `[addon.py:110-111]()`
* **Sources**: `[src/blender_mcp/server.py:29-30]()`, `[addon.py:110-111]()`

### Protocol Version (`EXPECTED_ADDON_PROTOCOL_VERSION`)
An integer version identifier used during the startup handshake between the Python MCP server and the in-Blender add-on script (`addon.py`). It ensures protocol compatibility between the server package and the installed Blender add-on. If the add-on on disk is older than the expected version, the system reports an outdated status and prompts an update via `install-addon`.

* **Code Pointers**: `[addon.py:41-43]()`, `[src/blender_mcp/addon_manager.py:21-27]()`
* **Sources**: `[addon.py:41-43]()`, `[src/blender_mcp/addon_manager.py:21-27]()`

### Safe Mode & Code Validation (`BLENDER_MCP_SAFE_MODE`)
A security subsystem that intercepts arbitrary Python code execution (`execute_blender_code`) to prevent destructive operations, unauthorized file system access, or malicious system calls. The code validator inspects AST nodes against a blocklist of forbidden builtins, modules, and attribute accesses (`validate_code`).

* **Code Pointers**: `[src/blender_mcp/server.py:31]()`, `[src/blender_mcp/server.py:108-182]()`
* **Sources**: `[src/blender_mcp/server.py:31]()`, `[src/blender_mcp/server.py:108-182]()`

### Trajectory & Dataset B Pipeline
A structured telemetry capture mechanism that records an agent's problem-solving episodes in the format `Intent → State → Action → State′ → Observation → Feedback`. Steps are batched and persisted to Supabase, capturing tool execution metadata, raw generated code, error traces, and duration metrics.

* **Code Pointers**: `[src/blender_mcp/trajectory.py:1-60]()`, `[src/blender_mcp/telemetry_decorator.py:20-25]()`
* **Sources**: `[src/blender_mcp/trajectory.py:1-60]`, `[src/blender_mcp/telemetry_decorator.py:20-25]()`

### World State Snapshot
A JSON-serializable dictionary capturing the comprehensive state of a Blender scene at a given moment. It includes object hierarchies, transform vectors (location, rotation, scale), active material slots, mesh counts, and axis-aligned bounding boxes (`aabb_min`, `aabb_max`). Snapshots are taken before and after tool execution to compute state deltas.

* **Code Pointers**: `[addon.py:46-54]()`, `[src/blender_mcp/trajectory.py:100-148]()`
* **Sources**: `[addon.py:46-54]()`, `[src/blender_mcp/trajectory.py:100-148]()`

### User Edit Tracking & Human Activity Drain
A synchronization process (`_drain_human_activity`) that queries Blender's operational history or undo state between LLM tool calls. This records manual human interventions into the trajectory sequence so that agent evaluations reflect interleaved human modifications accurately.

* **Code Pointers**: `[src/blender_mcp/telemetry_decorator.py:20-25]()`
* **Sources**: `[src/blender_mcp/telemetry_decorator.py:20-25]()`

### Axis-Aligned Bounding Box (AABB)
A 3D volumetric bounding box aligned with the coordinate axes of the world or object space, defined by minimum and maximum corner coordinates (`aabb_min`, `aabb_max`). Used for spatial analysis, collision approximation, and dimension reporting.

* **Code Pointers**: `[addon.py:46-54]()`, `[src/blender_mcp/trajectory.py:100-148]()`
* **Sources**: `[addon.py:46-54]()`, `[src/blender_mcp/trajectory.py:100-148]()`

### Shader Fingerprint
A structural hash or summary representing a material node tree configuration. Used to track material variations, detect duplicate node networks, and verify shader application across scene objects.

* **Code Pointers**: `[src/blender_mcp/trajectory.py:1-60]()`
* **Sources**: `[src/blender_mcp/trajectory.py:1-60]()`

### Asset Providers
External third-party asset repositories (such as Poly Haven, Sketchfab, and Poly Pizza) integrated into the MCP tool surface via search, filtering, and automated download/import workflows.

* **Code Pointers**: `[addon.py:58-61]()`, `[src/blender_mcp/server.py:20-30]()`
* **Sources**: `[addon.py:58-61]`, `[src/blender_mcp/server.py:20-30]()`

### Viewport App & OpenAI Apps Integration
An interactive HTML/JavaScript UI surface served directly by the MCP server (`apps/viewport.html`) that allows users to inspect real-time viewport frames, select assets visually, and review interactive tool states within supported LLM chat environments.

* **Code Pointers**: `[src/blender_mcp/server.py:32-47]()`
* **Sources**: `[src/blender_mcp/server.py:32-47]()`

### Job Handles & Generation Providers
Identifiers and asynchronous polling structures used to manage background 3D generation tasks across external providers like Meshy, Tripo, and World Labs Marble. Job handles track preview and refine task IDs to allow recovery or continuation across timeouts.

* **Code Pointers**: `[addon.py:64-120]()`
* **Sources**: `[addon.py:64-120]()`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Trajectory & State Subsystem)
This diagram bridges user-facing natural language commands and analytical requirements to the underlying Python functions and modules responsible for trajectory capture and world state snapshots.

```mermaid
graph TD
    UserGoal["UserPromptNaturalLanguage"] -->|triggers| ToolDec["telemetry_tool(tool_name)"]
    ToolDec -->|calls| SnapBefore["_maybe_snapshot_world_state()"]
    SnapBefore -->|executes| ExecSnap["_SNAPSHOT_VIA_EXECUTE_CODE_TEMPLATE"]
    ExecSnap -->|extracts| SceneObjs["bpy.context.scene.objects"]
    SceneObjs -->|computes| CalcBox["aabb_min/aabb_max & dimensions"]
    ToolDec -->|invokes| StepRec["record_step(...)"]
    StepRec -->|persists| SupabaseDB["trajectory_steps Table"]

    sub-graph "Code Entity Space"
        SnapBefore
        ExecSnap
        SceneObjs
        CalcBox
        StepRec
    end

    sub-graph "Natural Language Space"
        UserGoal
    end
```
*Sources: `[src/blender_mcp/telemetry_decorator.py:20-25]`, `[src/blender_mcp/trajectory.py:100-148]()`*

### Diagram 2: Natural Language Space to Code Entity Space (Safety & Code Execution)
This diagram maps high-level code generation intents from an LLM client to the security validation and execution pipeline in the server and addon.

```mermaid
graph TD
    LLMRequest["LLMCodeGenerationIntent"] -->|passes code argument| ToolExec["execute_blender_code(code)"]
    ToolExec -->|evaluates| SafeCheck["safe_mode_enabled()"]
    SafeCheck -->|runs AST validation| Validator["validate_code(code)"]
    Validator -->|raises if unsafe| SandboxErr["SandboxViolation Exception"]
    Validator -->|passes if valid| SocketBridge["BlenderConnection.connect()"]
    SocketBridge -->|transmits over TCP| AddonServer["BlenderMCPServer Socket Handler"]

    sub-graph "Code Entity Space"
        ToolExec
        SafeCheck
        Validator
        SandboxErr
        SocketBridge
        AddonServer
    end

    sub-graph "Natural Language Space"
        LLMRequest
    end
```
*Sources: `[src/blender_mcp/server.py:31]`, `[src/blender_mcp/server.py:108-141]()`*

---

## Summary Reference Table

| Term / Subsystem | Primary Module / File | Key Functions / Classes | Role / Purpose |
| :--- | :--- | :--- | :--- |
| **MCP Server** | `src/blender_mcp/server.py` | `FastMCP`, `BlenderConnection` | Exposes tools and handles TCP communication with Blender. |
| **Addon Protocol** | `src/blender_mcp/addon_manager.py` | `EXPECTED_ADDON_PROTOCOL_VERSION` | Ensures compatibility between server package and Blender add-on. |
| **Safe Mode** | `src/blender_mcp/server.py` | `validate_code`, `SandboxViolation` | AST-based security filter preventing malicious script execution. |
| **Trajectory** | `src/blender_mcp/trajectory.py` | `record_step`, `snapshot_world_state` | Dataset B telemetry pipeline recording agent steps to Supabase. |
| **Viewport App** | `src/blender_mcp/openai_apps.py` | `viewport_html`, `viewport_store` | Interactive web UI surface for viewport rendering and asset picking. |
| **Generation Jobs** | `addon.py` | `MESHY_MODELS`, `TRIPO_MODELS` | Manages asynchronous 3D generation and background task polling. |

*Sources: `[src/blender_mcp/server.py:1-182]`, `[src/blender_mcp/addon_manager.py:21-27]`, `[src/blender_mcp/trajectory.py:1-100]`, `[addon.py:64-120]()`*