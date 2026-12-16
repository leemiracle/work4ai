<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-MM-Plugins · page 5 Cookbooks & Usage Examples · fetched 2026-11-18 -->

# Cookbooks & Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/blender/usage.md](cookbooks/blender/usage.md)
- [cookbooks/core/usage.md](cookbooks/core/usage.md)
- [cookbooks/edu-agent/usage.md](cookbooks/edu-agent/usage.md)
- [cookbooks/freecad/usage.md](cookbooks/freecad/usage.md)
- [cookbooks/video-edit/usage.md](cookbooks/video-edit/usage.md)
- [cookbooks/video-memory/usage.md](cookbooks/video-memory/usage.md)

</details>



This section provides a practical guide to using **Qwen-MM-Plugins** through worked examples, visual traces, and capability-specific recipes. The `cookbooks/` directory serves as a living library of what the agent can achieve when equipped with these plugins.

### Overview of Capability Cookbooks

The cookbooks are organized by capability, each providing the necessary installation steps, environment configuration, and "Cases"—real-world examples of the agent solving complex multimodal tasks.

| Capability | Primary Focus | Key Tools |
| :--- | :--- | :--- |
| **Core & Vision** | Foundation vision & web | `read_video`, `vision_chat`, `grounding`, `web_search` |
| **Video Memory** | Long-video analysis | `get_super_events`, `search_nodes`, `search_ocr_text` |
| **Video Edit** | Content generation | `wan_t2v`, `qwen_tts`, `happyhorse`, `qwen_image` |
| **Blender** | 3D modeling & rendering | `execute_blender_code`, `search_polyhaven_assets` |
| **FreeCAD** | Parametric CAD & FEM | `create_object`, `run_fem_analysis`, `execute_code` |
| **Edu-Agent** | Educational videos | *Skill-only (no MCP tools)* |

### Connecting Natural Language to Code Entities

The following diagrams illustrate how user intent is translated into specific code executions across different plugin domains.

**Diagram 1: Vision and Web Orchestration**
This diagram bridges the gap between a user asking to "find and describe an object" and the underlying `qwen-mm-plugins-core` tool implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Find the cakes in this image and tell me where they are'"]
    end

    subgraph "Code Entity Space (qwen-mm-plugins-core)"
        direction LR
        Grounding["grounding() [src/capabilities/core/mcp/tools/apis.py]"]
        DrawBBox["draw_bbox() [src/capabilities/core/mcp/tools/producers.py]"]
        VisionChat["vision_chat() [src/capabilities/core/mcp/tools/apis.py]"]
    end

    UserQuery --> Grounding
    Grounding --> DrawBBox
    DrawBBox --> VisionChat
    VisionChat --> Result["Annotated Image + Description"]
```
**Sources:** [cookbooks/core/usage.md:16-25](), [src/capabilities/core/mcp/tools/apis.py:1-100](), [src/capabilities/core/mcp/tools/producers.py:1-50]()

**Diagram 2: 3D Asset Creation Workflow**
This diagram shows how a request for a 3D model triggers the thin-client architecture of the Blender plugin.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Request["'Generate a 3D chair and render it in Cycles'"]
    end

    subgraph "Code Entity Space (qwen-mm-plugins-blender)"
        direction TB
        Launch["_launch.py [src/capabilities/blender/mcp/_launch.py]"]
        ExecCode["execute_blender_code() [src/capabilities/blender/mcp/tools/scene.py]"]
        Hyper3D["generate_hyper3d_model_via_text() [src/capabilities/blender/mcp/tools/assets.py]"]
        Addon["blender-mcp addon [vendor/addon.py]"]
    end

    Request --> Launch
    Launch --> Hyper3D
    Hyper3D --> ExecCode
    ExecCode -- "XML-RPC / Stdio" --> Addon
```
**Sources:** [cookbooks/blender/usage.md:16-37](), [src/capabilities/blender/mcp/_launch.py:1-20](), [src/capabilities/blender/mcp/tools/scene.py:1-30]()

---

### Detailed Cookbook Links

#### [Core & Vision Cookbook](#5.1)
Covers foundational multimodal operations. It includes examples of reading 35-page PDFs, extracting figures, and performing spatial grounding (bounding boxes) on images.
*   **Key Example:** Using `read_video` and `read_image` in tandem with `web_search` to identify landmarks.
*   **Details:** For detailed traces and DashScope API setup, see [Core & Vision Cookbook](#5.1).
*   **Sources:** [cookbooks/core/usage.md:1-89]()

#### [3D Modeling Cookbooks (Blender & FreeCAD)](#5.2)
Focuses on long-form video understanding and automated video production.
*   **Memory:** Demonstrates the 4-level graph hierarchy (`Root` → `SuperEvent` → `MacroEvent` → `Subgraph`) used to query 30-minute videos.
*   **Edit:** Demonstrates using `wan_t2v` and `qwen_tts` to generate assets that are then stitched by the agent's editing skill.
*   **Sources:** [cookbooks/video-memory/usage.md:1-80](), [cookbooks/video-edit/usage.md:1-48]()

#### [3D Modeling Cookbooks (Blender & FreeCAD)](#5.2)
Explains how to drive professional 3D software via an agent.
*   **Blender:** Focuses on creative modeling, asset import from PolyHaven/Sketchfab, and high-quality rendering.
*   **FreeCAD:** Focuses on engineering tasks, including parametric part creation and Finite Element Analysis (FEM) using `run_fem_analysis`.
*   **Details:** For tool listings and auto-launch configuration, see [3D Modeling Cookbooks (Blender & FreeCAD)](#5.2).
*   **Sources:** [cookbooks/blender/usage.md:1-97](), [cookbooks/freecad/usage.md:1-95]()

---

### How to Add New Cookbook Entries
The project encourages adding "Cases" to existing cookbooks. A case can be added in two formats:
1.  **Trace:** A full session rendered to a self-contained HTML page using the project's trace visualization tools.
2.  **Result:** A simple query paired with a public link to the produced artifact (e.g., a generated MP4 or a `.blend` file) and a preview screenshot.

**Sources:** [cookbooks/core/usage.md:73-80](), [cookbooks/blender/usage.md:73-80]()

---

