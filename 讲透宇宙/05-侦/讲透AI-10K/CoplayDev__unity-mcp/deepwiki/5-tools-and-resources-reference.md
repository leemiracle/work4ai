<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 5 Tools and Resources Reference · fetched 2026-11-19 -->

# Tools and Resources Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/unity-mcp-skill/SKILL.md](.claude/skills/unity-mcp-skill/SKILL.md)
- [.claude/skills/unity-mcp-skill/references/tools-reference.md](.claude/skills/unity-mcp-skill/references/tools-reference.md)
- [.claude/skills/unity-mcp-skill/references/workflows.md](.claude/skills/unity-mcp-skill/references/workflows.md)
- [unity-mcp-skill/SKILL.md](unity-mcp-skill/SKILL.md)
- [unity-mcp-skill/references/tools-reference.md](unity-mcp-skill/references/tools-reference.md)
- [unity-mcp-skill/references/workflows.md](unity-mcp-skill/references/workflows.md)
- [website/docs/reference/tools/asset_gen/_category_.json](website/docs/reference/tools/asset_gen/_category_.json)
- [website/docs/reference/tools/asset_gen/generate_audio.md](website/docs/reference/tools/asset_gen/generate_audio.md)
- [website/docs/reference/tools/asset_gen/generate_image.md](website/docs/reference/tools/asset_gen/generate_image.md)
- [website/docs/reference/tools/asset_gen/generate_model.md](website/docs/reference/tools/asset_gen/generate_model.md)
- [website/docs/reference/tools/asset_gen/import_model.md](website/docs/reference/tools/asset_gen/import_model.md)
- [website/docs/reference/tools/asset_gen/index.md](website/docs/reference/tools/asset_gen/index.md)
- [website/docs/reference/tools/core/manage_tools.md](website/docs/reference/tools/core/manage_tools.md)
- [website/docs/reference/tools/index.md](website/docs/reference/tools/index.md)

</details>



This page provides a comprehensive reference to all MCP tools and resources exposed by the Unity MCP server. These capabilities allow AI assistants to interact with the Unity Editor via the Model Context Protocol, bridging the gap between natural language instructions and Unity's C# API.

Tools are implemented as Python functions in the FastMCP server (`[Server/src/services/tools/]()`), while Resources are exposed via URIs (`[Server/src/services/resources/]()`). Both interact with Unity C# command handlers registered in the `CommandRegistry` (`[MCPForUnity/Editor/Tools/CommandRegistry.cs:19-40]()`).

## Tool and Resource Architecture

The system maps Natural Language Space (AI requests) to Code Entity Space (Unity API) through a structured dispatch pipeline.

**System Entity Mapping:**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        NL_REQ[""\"Create a red cube\""]
    end

    subgraph "Python MCP Server (Code Entity Space)"
        TOOL_FUNC[""@mcp_for_unity_tool<br/>manage_gameobject()""]
        RES_FUNC[""@mcp_for_unity_resource<br/>mcpforunity://editor/state""]
        REGISTRY[""services/registry/tool_registry.py""]
    end

    subgraph "Unity Editor (Code Entity Space)"
        CMD_REG[""CommandRegistry.cs""]
        TCD[""TransportCommandDispatcher.cs""]
        H_GO[""ManageGameObject.cs""]
        H_COMP[""ManageComponents.cs""]
        H_PHYS[""ManagePhysics.cs""]
    end

    NL_REQ --> TOOL_FUNC
    TOOL_FUNC --> REGISTRY
    RES_FUNC --> REGISTRY
    REGISTRY -- "JSON-RPC" --> TCD
    TCD --> CMD_REG
    CMD_REG --> H_GO
    CMD_REG --> H_COMP
    CMD_REG --> H_PHYS
```
Sources: [`Server/src/services/registry/tool_registry.py:34-63`](), [`MCPForUnity/Editor/Tools/CommandRegistry.cs:19-40`](), [`manifest.json:101-104`]()

## Tool Categories

Tools are organized into functional groups to help AI clients discover relevant capabilities. This organization is managed via the `@mcp_for_unity_tool` decorator which handles group assignment and visibility (`[Server/src/services/registry/tool_registry.py:18-29]()`).

| Category | Primary Tools | Description |
| :--- | :--- | :--- |
| **Core** | `manage_gameobject`, `manage_components` | Essential scene, script, asset & editor tools. |
| **Scripting** | `create_script`, `script_apply_edits` | C# file creation and structured code editing. |
| **Scene** | `manage_scene`, `manage_camera` | Scene lifecycle, hierarchy queries, and screenshots. |
| **Asset Gen** | `generate_image`, `generate_model` | AI asset generation (3D/2D/Audio) via Fal, Meshy, etc. |
| **Physics** | `manage_physics` | 21 actions for 3D/2D settings, rigidbodies, and joints. |
| **Profiling** | `manage_profiler`, `execute_code` | Performance snapshots and in-editor C# execution. |
| **Automation** | `batch_execute`, `run_tests`, `manage_build` | Performance optimization, testing, and player builds. |

For details on tool organization and discovery patterns, see [Tool Categories and Discovery](#5.1).

Sources: [`Server/src/services/registry/tool_registry.py:18-29`](), [`manifest.json:31-204`]()

## Resource Reference (mcpforunity://)

Resources provide read-only context about the Unity Editor's current state. AI assistants use these to "see" the project before taking action.

| URI | Description | Use Case |
| :--- | :--- | :--- |
| `mcpforunity://editor/state` | Current compilation and domain state. | Check `ready_for_tools` before acting (`[unity-mcp-skill/SKILL.md:132-140]()`). |
| `mcpforunity://project/info` | Unity version, platform, and packages. | Detect if URP/HDRP or Input System is active (`[unity-mcp-skill/references/tools-reference.md:28-48]()`). |
| `mcpforunity://scene/gameobject-api` | Metadata about scene hierarchy. | Understand how to query objects. |
| `mcpforunity://instances` | List of connected Unity instances. | Multi-instance routing (`[unity-mcp-skill/references/workflows.md:38-40]()`). |

For a complete list of URIs and their schemas, see [Resources (mcpforunity:// URIs)](#5.2).

Sources: [`unity-mcp-skill/references/tools-reference.md:28-48`](), [`unity-mcp-skill/SKILL.md:23-28`]()

## Tool Invocation Sequence

When a tool is invoked, it traverses the transport layer to execute on the Unity Main Thread via the `TransportCommandDispatcher` (`[MCPForUnity/Editor/Bridge/TransportCommandDispatcher.cs:10-35]()`).

**Tool Execution Flow:**
```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant SVR as "Python Server"
    participant UT as "UnityTransport.py"
    participant BR as "Bridge (Stdio/Http)"
    participant TCD as "TransportCommandDispatcher.cs"
    participant HAND as "Tool Handler (C#)"

    AI->>SVR: "Call manage_physics"
    SVR->>UT: "send_command(payload)"
    UT->>BR: "JSON-RPC over Socket/Stdio"
    BR->>TCD: "Queue PendingCommand"
    TCD->>HAND: "Execute on Main Thread"
    HAND-->>TCD: "Return Response object"
    TCD-->>BR: "Success/Failure Data"
    BR-->>AI: "Result"
```
Sources: [`MCPForUnity/Editor/Bridge/TransportCommandDispatcher.cs:10-35`](), [`Server/README.md:124-127`]()

## Sub-Page Directory

Detailed documentation for specific toolsets and workflows is organized into the following child pages:

*   **[Tool Categories and Discovery](#5.1)**: Explains the `@mcp_for_unity_tool` decorator, `TOOL_GROUPS` definitions, and visibility filtering (`[Server/src/services/registry/tool_registry.py:18-29]()`).
*   **[Resources (mcpforunity:// URIs)](#5.2)**: Deep dive into the `mcpforunity://` URI scheme and the `project/info` capability detection.
*   **[CLI Usage](#5.3)**: Using the `unity-mcp` command line for manual tool invocation and debugging (`[Server/pyproject.toml:58]()`).
*   **[Script Management](#5.4)**: Details on `create_script`, `manage_script`, and the high-performance `script_apply_edits` for C# refactoring.
*   **[GameObject and Component Management](#5.5)**: Managing the hierarchy, `ComponentOps`, and object reference resolution.
*   **[Asset and Material Management](#5.6)**: Workflows for textures, shaders, and the `manage_asset` tool.
*   **[Scene and Editor Control](#5.7)**: Scene CRUD, screenshots (including `surround` and `orbit` modes), and console reading.
*   **[Graphics, VFX, and Rendering](#5.8)**: Managing cameras, URP/HDRP volumes, and Visual Effect Graph.
*   **[Test Execution](#5.9)**: Integration with the Unity Test Framework and async job polling via `get_test_job`.
*   **[Prefab and Package Management](#5.10)**: Prefab stage operations, `manage_packages`, and ProBuilder mesh creation.
*   **[Batch Execution](#5.11)**: Using `batch_execute` to group up to 25 commands for 10-100x speedups (`[unity-mcp-skill/SKILL.md:48-62]()`).
*   **[Custom Tools and Instance Control](#5.12)**: Extending the system with project-specific C# tools via `execute_custom_tool`.
*   **[Build Management](#5.13)**: Triggering player builds and switching target platforms via `manage_build`.
*   **[Physics Management](#5.14)**: Comprehensive reference for the 21 physics actions across 3D and 2D.
*   **[Profiler and Code Execution](#5.15)**: Performance snapshots and runtime C# execution via `execute_code`.
*   **[AI Asset Generation](#5.16)**: Documenting `asset_gen` tools for 3D, 2D, and audio generation with provider adapters (`[Server/src/services/registry/tool_registry.py:28]()`).
*   **[Unity Docs and Reflection Tools](#5.17)**: Documenting `unity_docs` for ScriptReference lookups and `unity_reflect` for live API inspection.

Sources: [`unity-mcp-skill/references/tools-reference.md:7-24`](), [`unity-mcp-skill/references/workflows.md:5-20`](), [`Server/src/services/registry/tool_registry.py:18-29`]()

---

