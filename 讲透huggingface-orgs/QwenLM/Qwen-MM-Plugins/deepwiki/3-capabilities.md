<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-MM-Plugins · page 3 Capabilities · fetched 2026-11-18 -->

# Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



The `qwen-mm-plugins` repository is organized into modular units called **capabilities**. Each capability is located within `src/capabilities/<name>/` and typically consists of an **Agent Skill** (high-level reasoning and workflow guidance) and an **MCP Server** (the low-level tools that perform the work).

This architecture allows for strict isolation of dependencies and specialized logic, ranging from foundational vision tasks to complex 3D modeling and hierarchical video memory.

### Capability Overview

| Capability | Purpose | Components |
|:---|:---|:---|
| **Core Vision** | Foundational multimodal reading and analysis. | Skill + MCP Server |
| **Video Memory** | Hierarchical graph-based QA for long-form video. | Skill + MCP Server |
| **Video Edit** | Creative generation and FFmpeg-based editing. | Skill + MCP Server |
| **Blender** | 3D modeling via a live Blender instance. | Skill + MCP Server |
| **FreeCAD** | Parametric CAD and FEM analysis via FreeCAD. | Skill + MCP Server |
| **Edu-Agent** | Automated Chinese educational video generation. | Skill Only |
| **Example** | Template for developing new capabilities. | Skill + MCP Server |

Sources: [.claude-plugin/marketplace.json:5-36](), [AGENTS.md:7-15](), [README.md:23-30]()

---

### System Architecture: Code to Capability Mapping

The following diagram illustrates how the "Natural Language Space" (Capabilities) maps to the "Code Entity Space" (Packages and Entry Points).

**Capability to Package Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Capabilities)"
        C1["Core Vision"]
        C2["Video Memory"]
        C3["Video Edit"]
        C4["Blender"]
        C5["FreeCAD"]
    end

    subgraph "Code Entity Space (src/capabilities/)"
        P1["qwen_mm_plugins_core"]
        P2["qwen_mm_plugins_video_memory"]
        P3["qwen_mm_plugins_video_edit"]
        P4["qwen_mm_plugins_blender"]
        P5["qwen_mm_plugins_freecad"]
    end

    C1 --> P1
    C2 --> P2
    C3 --> P3
    C4 --> P4
    C5 --> P5

    subgraph "Execution Entry Points"
        E1["__main__.py (Core)"]
        E2["__main__.py (Memory)"]
        E3["__main__.py (Edit)"]
    end

    P1 --> E1
    P2 --> E2
    P3 --> E3
```
Sources: [AGENTS.md:48-81](), [.claude-plugin/marketplace.json:5-36]()

---

### 3.1 Core Vision Capability (`qwen-mm-plugins-core`)
The foundational capability of the platform. It provides dynamic-resolution reading for images, videos, and documents. It includes a comprehensive suite of vision APIs for OCR, grounding (bounding box detection), and segmentation.

*   **Key Tools:** `read_image`, `read_video`, `ocr`, `grounding`, `vision_chat`.
*   **Unique Feature:** Implements a `stdio_streaming.py` transport for handling large media payloads over standard input/output.
*   **Details:** See [Core Vision Capability (qwen-mm-plugins-core)](#3.1).

Sources: [AGENTS.md:9](), [AGENTS.md:50-59](), [README.md:25]()

### 3.2 Video Memory Capability (`qwen-mm-plugins-video-memory`)
Designed for "Long Video QA," this capability builds a hierarchical graph (Root → SuperEvent → MacroEvent → Subgraph) to allow models to reason over hours of footage without hitting context window limits.

*   **Key Tools:** `get_summary`, `search_nodes`, `search_ocr_text`, `search_by_time`.
*   **Logic:** Uses an `EmbeddingIndex` (stored in `embeddings.npz`) for semantic retrieval.
*   **Details:** See [Video Memory Capability (qwen-mm-plugins-video-memory)](#3.2).

Sources: [AGENTS.md:10](), [AGENTS.md:60-72](), [README.md:26]()

### 3.3 Video Edit Capability (`qwen-mm-plugins-video-edit`)
Combines creative generation with programmatic editing. It leverages DashScope APIs for generating assets and FFmpeg for stitching them into final products.

*   **Key Tools:** `qwen_image`, `qwen_tts`, `wan_s2v` (Video Generation).
*   **Workflow:** Orchestrates complex editing tasks via the `shared.video` utility.
*   **Details:** See [Video Edit Capability (qwen-mm-plugins-video-edit)](#3.3).

Sources: [AGENTS.md:11](), [AGENTS.md:73-75](), [README.md:27]()

### 3.4 Blender Capability (`qwen-mm-plugins-blender`)
A thin-client MCP server that communicates with a live Blender instance. It allows the agent to write and execute Python code directly within the Blender environment to create 3D scenes.

*   **Key Tools:** `execute_blender_code`, `get_viewport_screenshot`, `import_asset`.
*   **Integration:** Requires the `vendor/addon.py` to be installed in Blender.
*   **Details:** See [Blender Capability (qwen-mm-plugins-blender)](#3.4).

Sources: [AGENTS.md:12](), [AGENTS.md:76](), [README.md:28]()

### 3.5 FreeCAD Capability (`qwen-mm-plugins-freecad`)
Similar to the Blender capability, this provides a bridge to FreeCAD for parametric CAD modeling and Finite Element Method (FEM) analysis.

*   **Key Tools:** `create_object`, `run_fem_analysis`, `get_view`.
*   **Integration:** Uses XML-RPC to communicate with the `FreeCADMCP` addon.
*   **Details:** See [FreeCAD Capability (qwen-mm-plugins-freecad)](#3.5).

Sources: [AGENTS.md:13](), [AGENTS.md:77](), [README.md:29]()

### 3.6 Edu-Agent Capability (`qwen-mm-plugins-edu-agent`)
A **skill-only** capability (no MCP server). It defines a complex reasoning workflow to transform educational prompts into multi-step Chinese explainer videos.

*   **Mechanism:** Uses the model's existing tools (like those in `core` or `video-edit`) to solve problems and generate scripts.
*   **Details:** See [Edu-Agent Capability (qwen-mm-plugins-edu-agent)](#3.6).

Sources: [AGENTS.md:14](), [AGENTS.md:78](), [README.md:30]()

### 3.7 Example Capability (`qwen-mm-plugins-example`)
The canonical reference for developers. It demonstrates the standard directory structure and the `TOOL` + `handle` pattern used throughout the repository.

*   **Key Tools:** `echo`, `describe`, `config_probe`.
*   **Details:** See [Example Capability (qwen-mm-plugins-example)](#3.7).

Sources: [AGENTS.md:15](), [AGENTS.md:79]()

---

### Tool Discovery and Registry

All capabilities (except `edu-agent`) use the `mcp_framework.py` to expose their tools. The following diagram shows how a tool definition in code becomes an MCP tool.

**Tool Registration Flow**
```mermaid
graph LR
    subgraph "Capability Code (e.g., core)"
        T1["TOOL dict (metadata)"]
        H1["handle() function (logic)"]
    end

    subgraph "mcp_framework.py"
        R1["build_registry()"]
        S1["tool_schema()"]
        M1["FastMCP.tool()"]
    end

    T1 --> R1
    H1 --> R1
    R1 --> S1
    S1 --> M1
    M1 --> "MCP Client (Claude/Qwen)"
```
Sources: [src/mcp_framework.py:1-81](), [AGENTS.md:81]()

---

