<!-- source: DeepWiki mcp.deepwiki.com · repo htdt/godogen · page 7 Python Tools & Dependencies · fetched 2026-11-12 -->

# Python Tools & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/tools/asset_gen.py
- skills/godogen/tools/rembg_matting.py
- skills/godogen/tools/requirements.txt
- skills/godogen/tools/spritesheet_slice.py

</details>



Godogen relies on a specialized Python tooling layer to bridge the gap between Large Language Models (LLMs) and the Godot Engine. These tools handle heavy-duty asset generation (2D/3D), image post-processing, and the conversion of Godot's internal documentation into formats optimized for LLM context windows.

## Overview of the Tooling Layer

The Python tools are primarily located within the `tools/` directories of the respective skills. They are invoked as CLI utilities by the Orchestrator and Task Executor.

### Key Tooling Categories

| Category | Primary Tools | Purpose |
| :--- | :--- | :--- |
| **Asset Generation** | `asset_gen.py`, `tripo3d.py` | Interfaces with Gemini (Images) and Tripo3D (GLB) to create game assets. |
| **Image Processing** | `rembg_matting.py`, `spritesheet_slice.py` | Handles background removal, alpha matting, and sprite sheet slicing. |
| **Documentation** | `godot_api_converter.py` | Converts Godot XML docs to LLM-friendly Markdown. |
| **Verification** | `visual_qa.py` | Automated visual analysis of screenshots and videos using Gemini Flash. |

### Tool Invocation & Integration

The tools are designed to be modular. For example, `asset_gen.py` is used by the `asset-planner` stage of the Orchestrator to generate initial files [skills/godogen/tools/asset_gen.py:1-10](), while `visual_qa.py` is invoked by the `godot-task` skill to verify task completion [skills/godot-task/tools/visual_qa.py:1-15]().

## System Architecture: Tooling Flow

The following diagram illustrates how Python tools facilitate the transition from high-level natural language requests to concrete code and assets.

**Tooling Integration Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["User Prompt"]
        PLAN["PLAN.md"]
    end

    subgraph "Python Tooling Layer"
        AG["asset_gen.py"]
        RM["rembg_matting.py"]
        SS["spritesheet_slice.py"]
        GAC["godot_api_converter.py"]
        VQA["visual_qa.py"]
    end

    subgraph "Code & Asset Space"
        IMG["PNG Assets"]
        GLB["GLB Models"]
        DOCS["doc_api/*.md"]
        SCENE["SceneTree (.tscn)"]
    end

    PROMPT --> AG
    AG -->|Generates| IMG
    IMG --> RM
    RM -->|Alpha Matting| SS
    SS -->|Slices| IMG
    AG -->|Tripo3D API| GLB
    
    GAC -->|Converts XML| DOCS
    DOCS -->|Context for| SCENE
    
    SCENE -->|Screenshot| VQA
    VQA -->|Verdict| PLAN
```
**Sources:** [skills/godogen/tools/asset_gen.py:1-10](), [skills/godogen/tools/rembg_matting.py:1-9](), [skills/godogen/tools/spritesheet_slice.py:1-9]().

## Core Tool Descriptions

### Asset Generation (`asset_gen.py`)
This CLI tool manages the creation of 2D images and 3D models. It includes a budget tracking system [skills/godogen/tools/asset_gen.py:27-56]() to prevent runaway API costs.
*   **Subcommands:** `image`, `spritesheet`, and `glb` [skills/godogen/tools/asset_gen.py:4-7]().
*   **3D Workflow:** Uses the `tripo3d.py` client to convert generated 2D images into GLB files with specific quality presets like `lowpoly` or `ultra` [skills/godogen/tools/asset_gen.py:69-98]().

### Image Post-Processing
To make generated assets usable in Godot, the pipeline performs automated "cleanup":
*   **`rembg_matting.py`**: Uses `rembg` and `pymatting` to remove solid backgrounds. It employs a three-signal alpha merge (color-based, closed-form matting, and blurred mask) to ensure clean edges even on complex sprites [skills/godogen/tools/rembg_matting.py:1-9]().
*   **`spritesheet_slice.py`**: Handles 4x4 grid templates. It can crop grid lines (`keep-bg`), remove backgrounds (`clean-bg`), or split a sheet into 16 individual files (`split-clean`) [skills/godogen/tools/spritesheet_slice.py:1-9]().

## Environment & Requirements

The Python layer requires several external libraries and API keys to function. These are defined in the `requirements.txt` file and managed via environment variables.

**Tooling Dependencies**
```mermaid
graph LR
    subgraph "Requirements"
        REQ["requirements.txt"]
    end

    subgraph "External APIs"
        G_API["GOOGLE_API_KEY"]
        T_API["TRIPO3D_API_KEY"]
    end

    subgraph "Python Libraries"
        GENAI["google-genai"]
        PIL["Pillow"]
        REM["rembg"]
        PYM["pymatting"]
    end

    REQ --> GENAI
    REQ --> PIL
    REQ --> REM
    REQ --> PYM
    
    GENAI -.-> G_API
    REM -.-> ONNX["onnxruntime"]
```
**Sources:** [skills/godogen/tools/requirements.txt:1-9]().

## Child Pages

For detailed technical specifications of these tools, refer to the following sub-pages:

*   **[Asset Tool Dependencies (requirements.txt)](#7.1)**: Detailed breakdown of Python package roles (Pillow, rembg, etc.) and required environment variables for Gemini and Tripo3D.
*   **[Godot API Converter Tool](#7.2)**: Technical details on `godot_api_converter.py`, including BBCode stripping, class priority systems, and how Godot's XML documentation is compressed for LLM usage.

**Sources:**
- [skills/godogen/tools/asset_gen.py:1-158]()
- [skills/godogen/tools/rembg_matting.py:1-186]()
- [skills/godogen/tools/spritesheet_slice.py:1-150]()
- [skills/godogen/tools/requirements.txt:1-9]()

---

