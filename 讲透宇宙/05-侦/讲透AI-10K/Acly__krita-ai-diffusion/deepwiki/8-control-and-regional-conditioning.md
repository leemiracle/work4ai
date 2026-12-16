<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 8 Control and Regional Conditioning · fetched 2026-11-19 -->

# Control and Regional Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)
- [tests/config.py](tests/config.py)
- [tests/test_resources.py](tests/test_resources.py)

</details>



## Overview

This document describes the control layer and region systems that enable spatial guidance and multi-region composition in the plugin. These systems allow users to guide image generation through reference images, ControlNet conditioning, and spatially-aware text prompts tied to specific areas of the canvas.

**Control layers** apply image-based conditioning (ControlNet and IP-Adapter) that affects the entire generation or specific regions. **Regions** are linked to Krita layers and enable different text prompts to be applied to different spatial areas of the image.

For details, see:
- [Region System Architecture](#8.1)
- [Control Layer System](#8.2)
- [Layer-Region Linking](#8.3)
- [Workflow Integration](#8.4)

---

## Control Layer System

The control layer system provides image-based conditioning through ControlNet and IP-Adapter models. Control layers reference Krita layers and extract pixel data to guide the generation process.

### Control Modes and Categories

Control modes fall into two categories: **ControlNet** (structural guidance) and **IP-Adapter** (reference/style transfer). The `ControlMode` enum [ai_diffusion/backend/resources.py:228-259]() defines the available modes, while `ControlPresets` [ai_diffusion/model/control.py:383-401]() manages default strengths and step ranges.

```mermaid
graph TB
    ControlMode["ControlMode Enum (resources.py)"]
    
    subgraph "IP-Adapter Modes"
        Reference["reference<br/>General reference image"]
        Style["style<br/>Style transfer"]
        Composition["composition<br/>Composition guidance"]
        Face["face<br/>Face reference"]
    end
    
    subgraph "ControlNet"
        Scribble["scribble"]
        LineArt["line_art"]
        Depth["depth"]
        Pose["pose"]
        Inpaint["inpaint"]
    end
    
    ControlMode --> Reference
    ControlMode --> Style
    ControlMode --> Scribble
    ControlMode --> LineArt
    ControlMode --> Inpaint
```

**Sources**: [ai_diffusion/backend/resources.py:228-259](), [ai_diffusion/model/control.py:383-401]()

### ControlLayer Class

The `ControlLayer` class [ai_diffusion/model/control.py:20-208]() represents a single control instance. It tracks the source `layer_id` [ai_diffusion/model/control.py:26](), the `mode` [ai_diffusion/model/control.py:25](), and strength parameters like `strength` [ai_diffusion/model/control.py:28]() and `start`/`end` steps [ai_diffusion/model/control.py:29-30]().

The `ControlLayer.to_api()` method [ai_diffusion/model/control.py:115-136]() prepares the data for the backend, including scaling IP-Adapter images to the required CLIP vision extent [ai_diffusion/model/control.py:133]().

For details, see [Control Layer System](#8.2).

**Sources**: [ai_diffusion/model/control.py:20-136]()

---

## Region System Architecture

The region system enables spatially-aware text prompts by linking Krita layers to text descriptions.

### RootRegion and Region

The `RootRegion` [ai_diffusion/model/region.py:149-371]() manages the global prompt state and a collection of child `Region` objects. Each `Region` [ai_diffusion/model/region.py:25-148]() contains its own `positive` prompt [ai_diffusion/model/region.py:34]() and a `ControlLayerList` [ai_diffusion/model/region.py:45]().

```mermaid
graph LR
    Model["model.DocumentModel (model.py)"]
    RootRegion["RootRegion<br/>(Global Prompts)"]
    Region["Region<br/>(Regional Prompt)"]
    CLL["ControlLayerList (control.py)"]
    CL["ControlLayer (control.py)"]

    Model --> RootRegion
    RootRegion --> Region
    RootRegion --> CLL
    Region --> CLL
    CLL --> CL
```

**Sources**: [ai_diffusion/model/region.py:25-175](), [ai_diffusion/model/control.py:210-272]()

### Regional Processing

The `process_regions` function [ai_diffusion/model/region.py:390-486]() converts the layer-based region system into a spatial mask hierarchy. It handles overlapping masks by subtracting higher-layer masks from lower ones [ai_diffusion/model/region.py:454-460]() and filters regions that fall below a `min_coverage` threshold [ai_diffusion/model/region.py:465]().

For details, see [Region System Architecture](#8.1).

**Sources**: [ai_diffusion/model/region.py:390-486]()

---

## Layer-Region Linking

Regions are linked to Krita layers via UUIDs [ai_diffusion/model/region.py:33](). This link defines the spatial area of the region based on the layer's pixel content or transparency mask.

### Link Resolution

The system supports linking to individual layers or entire groups. `Region.link_target(layer)` [ai_diffusion/model/region.py:134-140]() determines if a layer should be treated as a standalone region or as part of a group-based region.

```mermaid
graph TD
    KritaNode["krita.Node (Krita API)"]
    LayerObj["layer.Layer (layer.py)"]
    RegionObj["region.Region (region.py)"]
    UUID["QUuid (layer_id)"]

    KritaNode -->|uniqueId| UUID
    LayerObj -->|id| UUID
    RegionObj -->|layer_ids| UUID
```

**Sources**: [ai_diffusion/model/region.py:134-140](), [ai_diffusion/layer.py:73-74]()

### UI Synchronization

The `RootRegion` monitors `model.layers.active_changed` [ai_diffusion/model/region.py:179]() to update the `active` region in the UI when the user selects different layers in Krita. This is visually represented in the `ActiveRegionWidget` [ai_diffusion/ui/region.py:89-239]().

For details, see [Layer-Region Linking](#8.3).

**Sources**: [ai_diffusion/model/region.py:179-206](), [ai_diffusion/ui/region.py:89-239]()

---

## Workflow Integration

Regions and control layers are integrated into the generation pipeline through the `ConditioningInput` [ai_diffusion/backend/api.py:53-58]() and `ControlInput` [ai_diffusion/backend/api.py:61-66]() structures.

### Application Logic

During workflow construction in `backend/workflow.py`, the system utilizes the processed region data to guide the diffusion process. This allows the backend to apply specific text prompts to masked areas of the latent space via architecture-specific conditioning nodes.

```mermaid
graph LR
    subgraph "Generation Pipeline (workflow.py)"
        ProcReg["process_regions()"]
        ToAPI["ControlLayer.to_api()"]
        Workflow["Workflow Builder"]
    end

    ProcReg -->|RegionInput| Workflow
    ToAPI -->|ControlInput| Workflow
    Workflow -->|ComfyWorkflow| Backend["ComfyUI Server"]
```

For details, see [Workflow Integration](#8.4).

**Sources**: [ai_diffusion/model/region.py:390-486](), [ai_diffusion/model/control.py:115-136](), [ai_diffusion/backend/api.py:53-66]()

---

