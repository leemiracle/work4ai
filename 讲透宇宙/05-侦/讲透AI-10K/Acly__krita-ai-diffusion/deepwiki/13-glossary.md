<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/image.py](ai_diffusion/image.py)
- [ai_diffusion/language/es.json](ai_diffusion/language/es.json)
- [ai_diffusion/language/fr.json](ai_diffusion/language/fr.json)
- [ai_diffusion/language/ja.json](ai_diffusion/language/ja.json)
- [ai_diffusion/language/ko.json](ai_diffusion/language/ko.json)
- [ai_diffusion/language/new_language.json.template](ai_diffusion/language/new_language.json.template)
- [ai_diffusion/language/pt-br.json](ai_diffusion/language/pt-br.json)
- [ai_diffusion/language/ru.json](ai_diffusion/language/ru.json)
- [ai_diffusion/language/th.json](ai_diffusion/language/th.json)
- [ai_diffusion/language/tr.json](ai_diffusion/language/tr.json)
- [ai_diffusion/language/zh-cn.json](ai_diffusion/language/zh-cn.json)
- [ai_diffusion/language/zh-tw.json](ai_diffusion/language/zh-tw.json)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/settings.py](ai_diffusion/settings.py)
- [ai_diffusion/style.py](ai_diffusion/style.py)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [ai_diffusion/ui/server.py](ai_diffusion/ui/server.py)
- [ai_diffusion/ui/settings.py](ai_diffusion/ui/settings.py)
- [ai_diffusion/ui/settings_widgets.py](ai_diffusion/ui/settings_widgets.py)
- [ai_diffusion/ui/style.py](ai_diffusion/ui/style.py)
- [ai_diffusion/ui/theme.py](ai_diffusion/ui/theme.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [tests/config.py](tests/config.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_resources.py](tests/test_resources.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the Krita AI Diffusion plugin. It serves as a reference for engineers to understand the mapping between high-level AI concepts and their concrete implementation in the codebase.

## Core Domain Concepts

### Diffusion & Generation
*   **Checkpoint**: A full weights file for a diffusion model (e.g., SD 1.5, SDXL, Flux). Represented by the `CheckpointInput` dataclass [ai_diffusion/backend/api.py:11-15]() and managed via `CheckpointInfo` [ai_diffusion/backend/client.py:202-233]().
*   **LoRA (Low-Rank Adaptation)**: Small adapter models that modify the behavior of a base checkpoint. Handled via `LoraInput` [ai_diffusion/backend/api.py:21-25]() and extracted from text prompts using `extract_loras` [ai_diffusion/text.py:102-125]().
*   **Sampling**: The iterative process of denoising. Parameters like `steps`, `cfg_scale`, `sampler`, and `scheduler` are encapsulated in `SamplingInput` [ai_diffusion/backend/api.py:34-40]().
*   **Strength**: A float (0.0 to 1.0) determining how much the original image is changed during Image-to-Image or Inpainting. It calculates the `start_at_step` in the sampler [ai_diffusion/backend/workflow.py:75-82]().
*   **Arch (Architecture)**: An enumeration defining the base model ecosystem (e.g., `sd15`, `sdxl`, `flux`, `zimage`). Used to branch logic for node graph construction [ai_diffusion/backend/resources.py:15-35]().

### Spatial Guidance
*   **Region**: A specific area of the canvas with its own prompt or control parameters. Managed by the `Region` class [ai_diffusion/model/region.py:40-65]() and organized under a `RootRegion` [ai_diffusion/model/region.py:12-38]().
*   **Control Layer**: A Krita layer used to provide structural guidance (e.g., Canny edges, Depth maps). Defined in `ControlLayer` [ai_diffusion/model/control.py:15-45]() and mapped to `ControlInput` [ai_diffusion/backend/api.py:42-48]().
*   **Inpainting**: Generating content within a masked area. The plugin supports multiple modes: `fill`, `expand`, `add_object`, and `replace_background` [ai_diffusion/backend/api.py:19-20]().

## Architectural Components

### Client & Server
*   **ComfyUI**: The backend node-based execution engine used by the plugin.
*   **Client**: An abstract interface for communicating with a generation backend [ai_diffusion/backend/client.py:280-350]().
    *   `ComfyClient`: Communicates with a local or remote ComfyUI instance via WebSockets and HTTP [ai_diffusion/backend/comfy_client.py:139-161]().
    *   `CloudClient`: Communicates with the Interstice cloud service [ai_diffusion/backend/cloud_client.py:81-108]().
*   **Server**: Manages the lifecycle of the local ComfyUI process, including installation via `uv` and state transitions (e.g., `starting`, `running`, `error`) [ai_diffusion/backend/server.py:55-110]().
*   **ServerMode**: Determines if the server is `managed` (plugin-controlled installation), `external` (user-provided URL), or `cloud` [ai_diffusion/settings.py:18-23]().

### State Management
*   **Model**: The central state container for a specific Krita document. It inherits from `ObservableProperties` to provide reactive UI bindings [ai_diffusion/model/root.py:126-164]().
*   **Job**: A single generation request. Tracked through states: `queued`, `running`, `finished`, or `interrupted` [ai_diffusion/model/jobs.py:30-50]().
*   **JobQueue**: Manages the collection of active and historical jobs for a document [ai_diffusion/model/jobs.py:180-210]().

## Code Entity Mapping

### Natural Language to Code Entity Space: Generation Pipeline
This diagram maps high-level generation concepts to the specific classes and files that implement them.

Title: Generation Pipeline Mapping
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["User Prompt"]
        B["Generation Task"]
        C["AI Model Weights"]
        D["Execution Graph"]
    end

    subgraph "Code Entity Space"
        A --> E["ConditioningInput"]
        E --> F["ai_diffusion/backend/api.py"]
        
        B --> G["WorkflowInput"]
        G --> H["ai_diffusion/backend/api.py"]
        
        C --> I["CheckpointInfo"]
        I --> J["ai_diffusion/backend/client.py"]
        
        D --> K["ComfyWorkflow"]
        K --> L["ai_diffusion/backend/comfy_workflow.py"]
    end
    
    G -- "Built by" --> K
    E -- "Contained in" --> G
```
Sources: [ai_diffusion/backend/api.py:10-40](), [ai_diffusion/backend/client.py:202-233](), [ai_diffusion/backend/comfy_workflow.py:59-71]()

### Natural Language to Code Entity Space: UI & Reactivity
This diagram shows how UI interactions flow into the underlying model using the custom property binding system.

Title: UI Data Flow Mapping
```mermaid
graph TD
    subgraph "UI Layer"
        W1["StyleSelectWidget"]
        W2["SliderSetting"]
        W3["GenerationWidget"]
    end

    subgraph "Reactive Binding (ai_diffusion/model/properties.py)"
        B1["bind()"]
        B2["Property()"]
    end

    subgraph "Data Model (ai_diffusion/model/root.py)"
        M["Model class"]
        M_Style["Model.style"]
        M_Strength["Model.strength"]
    end

    W1 -- "uses" --> B1
    W2 -- "uses" --> B1
    B1 -- "updates" --> M_Style
    B1 -- "updates" --> M_Strength
    M_Style -- "is a" --> B2
    M_Strength -- "is a" --> B2
    
    W3 -- "triggers" --> M_Gen["Model.generate()"]
```
Sources: [ai_diffusion/ui/settings_widgets.py:60-85](), [ai_diffusion/model/root.py:131-147](), [ai_diffusion/model/properties.py:15-50]()

## Implementation Details

### Workflow Building
The transformation of a `WorkflowInput` into a JSON graph for ComfyUI is handled by `workflow.py`.

| Concept | Implementation Class/Function | File Pointer |
| :--- | :--- | :--- |
| Graph Construction | `ComfyWorkflow.add()` | [ai_diffusion/backend/comfy_workflow.py:186-210]() |
| Checkpoint Loading | `load_checkpoint_with_lora()` | [ai_diffusion/backend/workflow.py:112-141]() |
| Image-to-Image | `apply_strength()` | [ai_diffusion/backend/workflow.py:75-82]() |
| Regional Conditioning | `apply_attention_mask()` | [ai_diffusion/backend/workflow.py:450-475]() |

### Resolution & Tiling
To handle large images or specific aspect ratios, the plugin uses a scaling system.

*   **Extent**: A named tuple for `width` and `height` with utility methods for scaling and rounding to multiples [ai_diffusion/image.py:39-114]().
*   **ScaledExtent**: Calculates dimensions that are multiples of 8 (required by most diffusion models) while maintaining aspect ratio [ai_diffusion/backend/resolution.py:15-30]().
*   **TileLayout**: Divides a large image into overlapping tiles for processing when VRAM is limited [ai_diffusion/backend/resolution.py:210-245]().

### Custom Workflow System
Allows users to import their own `.json` graphs from ComfyUI.
*   **CustomWorkflow**: Represents an imported graph [ai_diffusion/model/custom_workflow.py:25-50]().
*   **ParamKind**: Defines types of inputs (string, float, image) that can be exposed to the UI [ai_diffusion/model/custom_workflow.py:80-105]().
*   **WorkflowCollection**: A registry of all available custom workflows [ai_diffusion/model/custom_workflow.py:350-380]().

### Geometry and Bounds
*   **Bounds**: Represents a rectangular area `(x, y, width, height)` [ai_diffusion/image.py:144-222]().
*   **restrict**: Utility to constrain one `Bounds` within another [ai_diffusion/image.py:224-230]().
*   **pad**: Grows bounds by padding while ensuring multiples of a value [ai_diffusion/image.py:184-204]().

Sources: [ai_diffusion/backend/workflow.py:1-110](), [ai_diffusion/backend/comfy_workflow.py:1-100](), [ai_diffusion/model/root.py:1-150](), [ai_diffusion/backend/client.py:1-250](), [ai_diffusion/backend/api.py:1-50](), [ai_diffusion/model/custom_workflow.py:1-150](), [ai_diffusion/image.py:39-230]()