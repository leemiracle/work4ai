<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 6 ComfyUI Workflow System · fetched 2026-11-19 -->

# ComfyUI Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)

</details>



The ComfyUI Workflow System is the generative engine of Pixelle-Video. It allows the platform to remain model-agnostic by using JSON-based workflow definitions to drive Text-to-Speech (TTS), image generation, and video synthesis. By decoupling the execution logic from the application code, users can swap models or generation techniques simply by updating a JSON file.

### Workflow Architecture Overview

The system operates by resolving abstract generation requests into specific ComfyUI API JSON payloads. These payloads are then executed via `ComfyKit` on either a local ComfyUI instance or the RunningHub cloud platform.

#### Workflow Resolution Logic
The `ComfyBaseService` class provides the foundational logic for discovering and parsing these workflows from the filesystem.

```mermaid
graph TD
    subgraph "Filesystem (workflows/)"
        SH["selfhost/"] --> SH_JSON["image_flux.json"]
        RH["runninghub/"] --> RH_JSON["video_wan2.1.json"]
    end

    subgraph "Code Entity Space"
        CBS["ComfyBaseService"]
        CK["ComfyKit"]
        CV["ComfyBaseService._scan_workflows()"]
    end

    SH_JSON & RH_JSON --> CV
    CV --> CBS
    CBS -- "Execute JSON" --> CK
    CK -- "API Call" --> Target["Local ComfyUI / RunningHub"]
```
**Sources:** [pixelle_video/services/comfy_base_service.py:32-46](), [pixelle_video/services/comfy_base_service.py:70-131]()

---

### Directory Structure and Discovery

Workflows are stored in the `workflows/` directory, categorized by their execution source. The `ComfyBaseService` scans these directories to populate the available options in the Web UI and API.

| Directory | Source Type | Description |
| :--- | :--- | :--- |
| `workflows/selfhost/` | `selfhost` | Workflows designed to run on a local ComfyUI instance (configured via `comfyui_url`). |
| `workflows/runninghub/` | `runninghub` | Workflows designed for the RunningHub cloud platform (requires `runninghub_api_key`). |

#### Naming Conventions
The system uses prefixes to categorize workflows during discovery:
- `image_*`: Handled by `ImageService` for background generation.
- `video_*`: Handled by `VideoService` for dynamic asset generation.
- `tts_*`: Handled by `TTSService` for narration synthesis.
- `analyse_*`: Used for VLM-based asset analysis.

**Sources:** [pixelle_video/services/comfy_base_service.py:44-46](), [pixelle_video/services/comfy_base_service.py:109-121](), [docs/en/user-guide/workflows.md:15-37]()

---

### Workflow Sources: Selfhost vs. RunningHub

Pixelle-Video supports a hybrid execution model, allowing users to mix local and cloud-based generation.

#### 1. Selfhost (Local)
Selfhost workflows are standard ComfyUI API JSON files. When executed, `ComfyKit` sends the prompt to the local `comfyui_url` specified in `config.yaml`.
- **Requirement:** A running ComfyUI instance with necessary custom nodes installed.
- **Config:** `comfyui.comfyui_url` [docs/en/reference/config-schema.md:51]().

#### 2. RunningHub (Cloud)
RunningHub workflows often act as "wrappers." The JSON file in the `workflows/runninghub/` directory contains a `workflow_id` that points to a hosted workflow on the RunningHub platform.
- **Requirement:** `runninghub_api_key` in `config.yaml`.
- **Feature:** Supports `runninghub_instance_type: "plus"` for 48GB VRAM tasks.
- **Sources:** [pixelle_video/services/comfy_base_service.py:164-170](), [docs/en/reference/config-schema.md:54-61]()

---

### Integration in Services

The `ComfyBaseService` is inherited by specific AI services to provide specialized functionality.

#### Service Mapping to Workflows
| Service Class | Workflow Prefix | Default Configuration Key |
| :--- | :--- | :--- |
| `TTSService` | `tts_` | `comfyui.tts.default_workflow` |
| `ImageService` | `image_` | `comfyui.image.default_workflow` |
| `MediaService` | `video_` | `comfyui.video.default_workflow` |

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User selects 'video_wan2.1.json'"]
    end

    subgraph "Code Entity Space"
        Config["config.yaml"]
        CBS["ComfyBaseService._get_default_workflow()"]
        CK["ComfyKit.run_workflow()"]
    end

    User --> Config
    Config --> CBS
    CBS --> CK
```
**Sources:** [pixelle_video/services/comfy_base_service.py:172-185](), [docs/en/reference/config-schema.md:22-32]()

---

### Detailed Workflow Documentation

For specific implementation details and customization guides, refer to the following child pages:

*   **[Workflow Types & Catalog](#6.1)**
    A comprehensive reference of all built-in workflows, including parameters for FLUX (images), WAN 2.1 (video), and Edge/Index TTS.
*   **[Custom Workflow Development](#6.2)**
    A technical guide on exporting workflows from ComfyUI, mapping internal variables (like `{{prompt}}` and `{{audio}}`), and registering them within the `workflows/` directory for auto-discovery.

---

