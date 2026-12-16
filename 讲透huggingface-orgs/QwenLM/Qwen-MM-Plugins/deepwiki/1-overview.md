<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-MM-Plugins · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/assets/architecture.svg](docs/assets/architecture.svg)

</details>



Qwen-MM-Plugins is an open-source platform providing native multimodal capabilities to AI agents via **Agent Skills** and **Model Context Protocol (MCP) Tools**. It allows any compatible agent harness to perform high-fidelity vision tasks, long-video reasoning, 3D modeling, and media generation using the Qwen family of models.

The project is structured as a collection of independent **capabilities**, each residing in `src/capabilities/` [AGENTS.md:7-7](). Each capability can contain a natural language "Skill" definition and a programmatic MCP server [README.md:19-19]().

### Modular Architecture

The system follows a two-tier architecture designed to bridge the gap between an LLM's reasoning and the local execution environment.

1.  **Agent Skills**: Markdown-based instructions (`SKILL.md`) and reference materials that teach the agent how to reason about a specific domain (e.g., how to build a 3D scene in Blender) [AGENTS.md:51-51]().
2.  **MCP Servers**: Python-based servers that expose local tools (FFmpeg, Blender, FreeCAD) or remote APIs (DashScope, Serper) to the agent using the Model Context Protocol [AGENTS.md:9-15]().

#### System Connectivity Diagram
This diagram illustrates how natural language skills and programmatic MCP servers interact within the codebase to provide capabilities to a harness.

```mermaid
graph TD
    subgraph "Natural Language Space"
        [Skill_Definition] --> |"SKILL.md"| [Agent_Harness]
        [References] --> |"references/"| [Agent_Harness]
    end

    subgraph "Code Entity Space"
        [Agent_Harness] --> |"JSON-RPC (stdio)"| [mcp_framework.py]
        [mcp_framework.py] --> |"auto-discovery"| [Capability_Package]
        
        subgraph "Capability_Package (e.g., qwen_mm_plugins_core)"
            [__init__.py:SPECS] --> [Tool_Registry]
            [Tool_Registry] --> [readers/image.py]
            [Tool_Registry] --> [apis/vision_chat.py]
        end
        
        [Capability_Package] --> |"uses"| [src/shared/]
        [src/shared/] --> [api_openai.py]
        [src/shared/] --> [api_dashscope.py]
    end

    [Agent_Harness] -.-> |"Harnesses: Claude Code, Qwen Code, Codex"| [Harness_Types]
```
**Sources:** [AGENTS.md:48-81](), [mcp_framework.py:1-20](), [README.md:32-35]()

### The Six Capabilities

The platform currently ships with six production-ready capabilities. Each can be installed independently via the marketplace [README.md:23-31]().

| Capability | Purpose | Key Components |
| :--- | :--- | :--- |
| **Core** | Foundational vision & web search | `readers/`, `renderers/`, `apis/` [AGENTS.md:9-9]() |
| **Video Memory** | Reasoning over long videos (1h+) | `toolkit.py`, `schema.py`, `embeddings.py` [AGENTS.md:10-10]() |
| **Video Edit** | Media generation and editing | `shared.api_dashscope`, `ffmpeg` workflows [AGENTS.md:11-11]() |
| **Blender** | 3D modeling and rendering | `vendor/addon.py`, `execute_blender_code` [AGENTS.md:12-12]() |
| **FreeCAD** | Parametric CAD and FEM analysis | `FreeCADMCP` addon, `CalculiX` [AGENTS.md:13-13]() |
| **Edu-Agent** | Tutorial video generation | `hyperframes`, `Qwen-TTS` (Skill-only) [AGENTS.md:14-14]() |

**Sources:** [.claude-plugin/marketplace.json:5-36](), [AGENTS.md:9-15]()

### How Skills and MCP Servers Work Together

Capabilities are delivered through a "Skill + Server" package. The **Skill** provides the mental model and workflow, while the **MCP Server** provides the "hands" to execute actions.

For example, in the **Video Memory** capability:
- The **Skill** (`src/capabilities/video-memory/skill/`) contains the mandatory logic: if a user asks about a video, the agent *must* build or query memory instead of extracting random frames [AGENTS.md:17-25]().
- The **MCP Server** (`src/capabilities/video-memory/qwen_mm_plugins_video_memory/`) provides the `search_nodes` and `get_summary` tools to perform the actual retrieval [AGENTS.md:67-67]().

#### Code Interaction Diagram
The following diagram maps the logical components of a capability to their specific implementation files.

```mermaid
graph LR
    subgraph "Capability: qwen-mm-plugins-video-memory"
        [Skill_Layer] --> |"Logic & Policy"| [AGENTS.md:17-25]
        [Skill_Layer] --> |"Pipeline"| [src/capabilities/video-memory/skill/script/build_memory/]
        
        [MCP_Server_Layer] --> |"Tool Definitions"| [src/capabilities/video-memory/qwen_mm_plugins_video_memory/__init__.py]
        [MCP_Server_Layer] --> |"Implementation"| [src/capabilities/video-memory/qwen_mm_plugins_video_memory/toolkit.py]
        
        [MCP_Server_Layer] -.-> |"Registration"| [.claude-plugin/marketplace.json]
    end
```
**Sources:** [AGENTS.md:60-72](), [.claude-plugin/marketplace.json:12-15]()

### Next Steps

For detailed information on setting up and using Qwen-MM-Plugins, refer to the following child pages:

*   **[Installation & Configuration](#1.1)**: Learn how to use the `install.sh` script, configure `~/.qwen-mm-plugins/config`, and register plugins in various harnesses like Claude Code or Gemini CLI.
*   **[Core Concepts: Skills, MCP Servers & Harnesses](#1.2)**: A deep dive into the plugin manifest formats (`.mcp.json`, `.claude-plugin/plugin.json`), the `SYSTEM_DEPS` engine, and the relationship between agent harnesses and MCP transports.

---

