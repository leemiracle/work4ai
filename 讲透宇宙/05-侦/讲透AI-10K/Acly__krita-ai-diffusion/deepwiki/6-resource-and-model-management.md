<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 6 Resource and Model Management · fetched 2026-11-19 -->

# Resource and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [tests/config.py](tests/config.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)
- [tests/test_resources.py](tests/test_resources.py)

</details>



This page documents the resource and model management system, which handles AI model definitions, discovery, verification, and runtime access. The system maintains a registry of hundreds of models across multiple architectures, discovers what's available on the server, and provides filtered access during workflow construction.

For information about server installation and model downloads, see [Server Management](#7). For workflow construction that uses these models, see [Core Workflow Execution System](#3).

---

## System Overview

The resource management system operates in three layers:

1.  **Static Registry**: Model definitions in `models.json` with URLs, paths, and checksums.
2.  **Runtime Discovery**: Query the ComfyUI server to determine which models and custom nodes are actually installed.
3.  **Filtered Access**: Architecture-specific model resolution via `ModelDict` during workflow construction.

Sources: [ai_diffusion/backend/resources.py:1-400](), [ai_diffusion/backend/client.py:216-274](), [ai_diffusion/backend/comfy_client.py:136-242]()

---

## Model Registry Architecture

```mermaid
graph TB
    subgraph "Static Definitions"
        ModelsJSON["models.json<br/>Model entries"]
        SamplersJSON["samplers.json<br/>Sampler configs"]
        
        ModelsJSON --> Required["required_models<br/>List[ModelResource]"]
        ModelsJSON --> Checkpoints["default_checkpoints<br/>List[ModelResource]"]
        ModelsJSON --> Optional["optional_models<br/>List[ModelResource]"]
    end
    
    subgraph "Resource Model Classes"
        ModelResource["ModelResource<br/>name, id, files, alternatives"]
        ModelFile["ModelFile<br/>path, url, sha256"]
        ResourceId["ResourceId<br/>kind, arch, identifier"]
        
        ModelResource --> ModelFile
        ModelResource --> ResourceId
    end
    
    subgraph "Enumerations"
        Arch["Arch enum<br/>sd15, sdxl, flux, flux2_4b, etc"]
        ResourceKind["ResourceKind enum<br/>checkpoint, controlnet, vae, etc"]
    end
    
    subgraph "Helper Functions"
        FindResource["find_resource(ResourceId)"]
        AllModels["all_models()"]
    end
    
    Required --> ModelResource
    Checkpoints --> ModelResource
    Optional --> ModelResource
    
    ResourceId --> Arch
    ResourceId --> ResourceKind
    
    ModelResource --> FindResource
    AllModels --> ModelResource
```

**Registry Structure: From JSON to Runtime Model Objects**

The `models.json` file defines models parsed into `ModelResource` objects. Each resource has a unique `ResourceId` composed of a `ResourceKind`, an architecture (`Arch`), and a string identifier. The registry distinguishes between `required_models` (needed for basic functionality like inpainting/upscaling), `default_checkpoints`, and `optional_models` (like LoRAs and ControlNets).

Sources: [ai_diffusion/backend/resources.py:409-439](), [ai_diffusion/backend/resources.py:508-610](), [ai_diffusion/presets/models.json:2-150]()

---

## Resource Categories and Types

### ResourceKind Enumeration

| Kind | Description | Examples |
|------|-------------|----------|
| `checkpoint` | Diffusion checkpoints | SD1.5, SDXL, Flux models |
| `text_encoder` | CLIP/T5/Qwen encoders | clip_l, t5-xxl, qwen_3_4b |
| `vae` | VAE encoders/decoders | flux_vae, sdxl_vae |
| `controlnet` | ControlNet models | inpaint, depth, pose |
| `lora` | LoRA fine-tuning | hyper, lcm, turbo |
| `upscaler` | Upscaling models | NMKD, OmniSR |
| `inpaint` | Specialized inpainting | MAT, Fooocus |

Sources: [ai_diffusion/backend/resources.py:262-276](), [ai_diffusion/backend/resources.py:51-52]()

### Architecture Support

Each architecture has different capabilities defined as properties on the `Arch` enum. The system uses `Arch.from_string` and `Arch.from_checkpoint_name` to classify models during discovery.

```mermaid
graph LR
    subgraph "Architectures (Arch enum)"
        SD15["sd15<br/>Stable Diffusion 1.5"]
        SDXL["sdxl<br/>Stable Diffusion XL"]
        Flux["flux<br/>Flux.1"]
        Flux2_4b["flux2_4b<br/>Flux 2 Klein 4B"]
        Illu["illu<br/>Illustrious"]
    end
    
    subgraph "Architecture Properties"
        SD15 --> Props1["supports_regions: true<br/>has_controlnet_inpaint: true"]
        SDXL --> Props2["is_sdxl_like: true<br/>supports_lcm: true"]
        Flux --> Props3["is_flux_like: true<br/>supports_cfg: false"]
        Flux2_4b --> Props4["is_flux2: true<br/>supports_edit: true"]
    end
```

Sources: [ai_diffusion/backend/resources.py:81-224]()

---

## Model Discovery and Client Integration

The discovery process queries the ComfyUI server through multiple endpoints to build a picture of available files and custom nodes.

```mermaid
sequenceDiagram
    participant Plugin
    participant ComfyClient
    participant Server["ComfyUI Server"]
    participant ClientModels
    
    Plugin->>ComfyClient: connect(url)
    ComfyClient->>Server: GET /object_info
    Server-->>ComfyClient: node definitions
    
    ComfyClient->>Server: GET folder options (checkpoints, etc)
    Server-->>ComfyClient: file lists
    
    ComfyClient->>Server: POST /api/etn/file_info (Batch Inspection)
    Server-->>ComfyClient: {arch, format, quantization}
    
    ComfyClient->>ClientModels: populate checkpoints, vae, loras, etc
    Plugin->>ClientModels: models available for use
```

**Discovery Flow**

The system uses the External Tooling Nodes (`ETN_LoadImageCache`, etc.) and the `/api/etn/file_info` endpoint to inspect checkpoint metadata (architecture, format, quantization) without loading the full model. This information is stored in `ClientModels` and used by `workflow.py` to select appropriate nodes (e.g., `nunchaku_load_flux_diffusion_model` for quantized Flux).

Sources: [ai_diffusion/backend/comfy_client.py:136-242](), [ai_diffusion/backend/workflow.py:118-147](), [ai_diffusion/backend/resources.py:43-48]()

---

## Model Downloads and Verification

The `download_models.py` script manages the acquisition of required resources. It filters models based on the detected hardware backend (CUDA, DirectML, etc.) using `detect_backend()`.

```python
# From scripts/download_models.py
def _match_backend(model: ModelResource, backend: ModelRequirements):
    if backend is ModelRequirements.cuda:
        return model.requirements not in [ModelRequirements.cuda_fp4, ModelRequirements.no_cuda]
    # ... filtering logic
```

### Verification
Each `ModelFile` includes a SHA256 checksum in `models.json`. The download script performs atomic writes using `.part` files and can verify existing files using the `--check` mode.

Sources: [scripts/download_models.py:46-71](), [scripts/download_models.py:142-149](), [scripts/download_models.py:206-211](), [ai_diffusion/presets/models.json:13-14]()

---

## Style and Sampler Presets

### Style System
Styles combine checkpoint selection, sampling parameters, and prompt modifications into reusable presets. The `Style` class tracks preferred checkpoints and sampling configurations.

Sources: [ai_diffusion/backend/workflow.py:65-78](), [ai_diffusion/model/control.py:94-100]()

### Sampler Presets
Sampler configurations are managed by `SamplerPresets`. These configurations map high-level names to specific ComfyUI samplers and schedulers.

```mermaid
graph LR
    subgraph "Sampler Configuration"
        SJ["samplers.json"] --> SP["SamplerPresets class"]
        SP --> P1["'Default - DPM++ 2M'<br/>sampler: dpmpp_2m<br/>scheduler: karras"]
        SP --> P2["'Flux - Euler simple'<br/>sampler: euler<br/>scheduler: simple"]
    end
```

Sources: [ai_diffusion/backend/workflow.py:69-75](), [ai_diffusion/backend/api.py:157-164]()

---

## Detailed Resource Management Pages

The following child pages provide deep technical documentation on specific sub-systems:

- **[Resource Registry and Model Definitions](#6.1)**: Details on the `ModelResource` class, `ResourceKind`, `Arch` enum, and the structure of `models.json`.
- **[Model Discovery and Client Integration](#6.2)**: Deep dive into `ClientModels`, `ModelDict`, and how the plugin discovers available models from the server.
- **[Model Downloads and Verification](#6.3)**: Technical details of the `download_models.py` script, SHA256 verification, and hardware backend detection.
- **[Style and Sampler Presets](#6.4)**: Comprehensive guide to the `Style` system, `SamplerPresets`, and `samplers.json` configuration.

---

