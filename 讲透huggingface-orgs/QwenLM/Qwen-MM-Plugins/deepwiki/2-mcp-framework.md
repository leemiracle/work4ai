<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-MM-Plugins · page 2 MCP Framework · fetched 2026-11-18 -->

# MCP Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



The **MCP Framework** is the unifying engine that powers all Model Context Protocol (MCP) servers in the Qwen-MM-Plugins repository. It provides a standardized way to define tools, handle system dependencies, and execute servers across different capabilities such as vision, 3D modeling, and video memory.

By centralizing tool discovery and schema normalization in `mcp_framework.py`, the repository ensures that all plugins behave consistently when consumed by harnesses like Claude Code or Qwen Code [src/mcp_framework.py:1-10]().

### Framework Architecture

The framework acts as a bridge between the high-level tool definitions in each capability and the underlying MCP transport layer (FastMCP).

**Natural Language to Code Mapping**
| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Tool Definition** | `TOOL` dict | Metadata for the LLM (name, description, parameters). |
| **Tool Logic** | `handle()` function | The actual Python code executed when a tool is called. |
| **Registry** | `build_registry()` | Auto-discovery mechanism for all tools in a package. |
| **Dependency Check** | `SYSTEM_DEPS` | Declarative list of required binaries (e.g., `ffmpeg`). |
| **Execution** | `run_main()` | The entry point for starting the stdio server. |

Sources: [src/mcp_framework.py:11-81](), [src/capabilities/example/qwen_mm_plugins_example/__init__.py:8-15]()

### Core Components

The framework is divided into two primary layers: the execution logic and a shared utility library.

#### 1. Tool Registry & Server Execution
Every MCP server in this project follows a strict structural pattern. Instead of manual registration, the framework uses `build_registry()` to scan capability packages for a standard `SPECS` list. This list contains modules that define a `TOOL` dictionary and a `handle` function. 

The framework also handles:
*   **Schema Normalization**: Converting Pydantic models or dictionaries into JSON Schema for the MCP protocol.
*   **Diagnostics**: The `--check-system` flag allows users to verify if all required system binaries and environment variables are present before running the server.
*   **Async Loop**: Managing the `anyio` event loop for high-performance tool execution.

For details, see [mcp_framework.py: Tool Registry & Server Execution](#2.1).

Sources: [src/mcp_framework.py:20-150](), [src/capabilities/core/qwen_mm_plugins_core/__init__.py:10-30]()

#### 2. Shared Library (`src/shared/`)
While `mcp_framework.py` manages the protocol and lifecycle, `src/shared/` provides the "muscles" for the tools. This library contains reusable modules for:
*   **Media Processing**: FFmpeg wrappers for video and PIL-based image handling.
*   **API Clients**: Unified interfaces for OpenAI-compatible models and DashScope generation.
*   **Environment**: Centralized configuration management via `~/.qwen-mm-plugins/config`.

For details, see [Shared Library (src/shared/)](#2.2).

Sources: [src/shared/env.py:1-20](), [src/shared/video.py:1-50](), [src/shared/api_dashscope.py:1-30]()

### System Workflow

The following diagram illustrates how the `mcp_framework.py` coordinates between a capability's tools and the MCP Host (e.g., Claude Desktop).

**Tool Discovery and Execution Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["mcp_framework.run_main()"] --> B["build_registry(SPECS)"]
        B --> C["FastMCP.tool()"]
        C --> D["tool_schema() normalization"]
    end

    subgraph "Natural Language Space"
        Host["MCP Host (Claude/Qwen)"] -- "tools/call" --> E["handle(**params)"]
        E -- "uses" --> Lib["src/shared/ utilities"]
    end

    subgraph "Diagnostics"
        F["--check-system"] --> G["SYSTEM_DEPS check"]
    end
```
Sources: [src/mcp_framework.py:192-250](), [src/capabilities/example/qwen_mm_plugins_example/__main__.py:1-10]()

### Standard Server Structure
All capabilities (e.g., `core`, `blender`, `video-memory`) implement this interface to ensure compatibility with the framework:

| File | Purpose | Framework Interaction |
| :--- | :--- | :--- |
| `__init__.py` | Defines `SPECS` and `SYSTEM_DEPS`. | Imported by `run_main` to discover tools. |
| `__main__.py` | Calls `mcp_framework.run_main()`. | Standardized entry point for all servers. |
| `tools/` | Contains individual tool modules. | Each module must expose `TOOL` and `handle`. |

Sources: [src/capabilities/core/qwen_mm_plugins_core/__init__.py:1-40](), [src/capabilities/core/qwen_mm_plugins_core/__main__.py:1-10]()

---

