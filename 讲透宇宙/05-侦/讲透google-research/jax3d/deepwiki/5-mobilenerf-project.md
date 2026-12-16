<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/jax3d · page 5 MobileNeRF Project · fetched 2026-11-24 -->

# MobileNeRF Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/mobilenerf/README.md](jax3d/projects/mobilenerf/README.md)
- [jax3d/projects/mobilenerf/requirements.txt](jax3d/projects/mobilenerf/requirements.txt)
- [jax3d/projects/mobilenerf/stage1.py](jax3d/projects/mobilenerf/stage1.py)
- [jax3d/projects/mobilenerf/stage2.py](jax3d/projects/mobilenerf/stage2.py)
- [jax3d/projects/mobilenerf/stage3.py](jax3d/projects/mobilenerf/stage3.py)
- [jax3d/projects/mobilenerf/stage3_with_box.py](jax3d/projects/mobilenerf/stage3_with_box.py)
- [jax3d/projects/mobilenerf/view_forwardfacing.html](jax3d/projects/mobilenerf/view_forwardfacing.html)
- [jax3d/projects/mobilenerf/view_synthetic.html](jax3d/projects/mobilenerf/view_synthetic.html)
- [jax3d/projects/mobilenerf/view_unbounded.html](jax3d/projects/mobilenerf/view_unbounded.html)

</details>



The **MobileNeRF** project implements a method for converting volumetric radiance fields (NeRFs) into a representation compatible with standard polygon rasterization pipelines [jax3d/projects/mobilenerf/README.md:3-3](). This enables real-time rendering of complex neural scenes on mobile devices by leveraging traditional GPU hardware acceleration [jax3d/projects/mobilenerf/README.md:3-3]().

## System Overview

The project bridges the gap between neural volumetric representations and classic computer graphics. It utilizes a three-stage training process to transform a continuous radiance field into a set of textured meshes that can be rendered using a fragment shader-based MLP for view-dependent effects [jax3d/projects/mobilenerf/README.md:35-35]().

### High-Level Data Flow

The following diagram illustrates the transformation from raw datasets to a mobile-ready real-time viewer.

**MobileNeRF Pipeline Architecture**
```mermaid
graph TD
    subgraph "Data Acquisition"
        [Datasets] --> [scene_type]
    end

    subgraph "Training Pipeline"
        [stage1.py] --> |"Continuous Opacity"| [weights/stage1]
        [weights/stage1] --> [stage2.py]
        [stage2.py] --> |"Binarization"| [weights/stage2]
        [weights/stage2] --> [stage3.py]
        [stage3.py] --> |"Mesh/Texture Extraction"| [obj_phone_folder]
    end

    subgraph "Real-time Rendering"
        [obj_phone_folder] --> [Web_Viewer]
        [Web_Viewer] --- [view_synthetic.html]
        [Web_Viewer] --- [view_forwardfacing.html]
        [Web_Viewer] --- [view_unbounded.html]
    end

    style [stage1.py] stroke-dasharray: 5 5
    style [stage2.py] stroke-dasharray: 5 5
    style [stage3.py] stroke-dasharray: 5 5
```
**Sources:** [jax3d/projects/mobilenerf/README.md:33-58](), [jax3d/projects/mobilenerf/stage1.py:16-18]()

---

## Training Pipeline

The conversion process is divided into three distinct stages to ensure geometric consistency and high-fidelity texture extraction.

*   **Stage 1: Continuous Opacity** — Initializes the radiance field and optimizes for continuous density and color [jax3d/projects/mobilenerf/stage1.py:1-58]().
*   **Stage 2: Binarization and Supersampling** — Forces the density to become binary (opaque or transparent) and uses supersampling to refine details [jax3d/projects/mobilenerf/stage2.py:30-32]().
*   **Stage 3: Mesh and Texture Extraction** — Extracts the final geometry as `.obj` files and generates textures that encode the feature vectors for the mobile MLP [jax3d/projects/mobilenerf/stage3.py:1-50]().

The pipeline supports three primary scene configurations defined by the `scene_type` variable: `synthetic`, `forwardfacing`, and `real360` [jax3d/projects/mobilenerf/stage1.py:16-28]().

For detailed documentation on the training implementation and geometric representations, see **[MobileNeRF Training Stages](#5.1)**.

**Sources:** [jax3d/projects/mobilenerf/README.md:33-50](), [jax3d/projects/mobilenerf/stage1.py:16-28](), [jax3d/projects/mobilenerf/stage2.py:30-32]()

---

## Real-time Web Viewer

The project includes a high-performance web-based viewer built with [Three.js](https://threejs.org/). It uses a custom G-Buffer approach to render extracted meshes [jax3d/projects/mobilenerf/view_synthetic.html:71-77]().

### Viewer Logic to Shader Association

This diagram maps the JavaScript components in the viewer to the GLSL shader logic that executes on the GPU.

**Viewer-to-Code Entity Map**
```mermaid
graph LR
    subgraph "JavaScript (Three.js)"
        [OBJLoader] --> |"Loads Geometry"| [Mesh]
        [createNetworkWeightTexture] --> |"Weights to GPU"| [tDiffuse0/1/2]
        [createViewDependenceFunctions] --> |"Injects Constants"| [MLP_Shader]
    end

    subgraph "GLSL (GPU Shaders)"
        [gbuffer-vert] --> |"Writes"| [G-Buffer]
        [G-Buffer] --> [gbuffer-frag]
        [gbuffer-frag] --> |"Feature Lookup"| [evaluateNetwork]
        [evaluateNetwork] --> |"View Dependent Color"| [pc_FragColor]
    end
```
**Sources:** [jax3d/projects/mobilenerf/view_synthetic.html:71-172](), [jax3d/projects/mobilenerf/view_synthetic.html:180-203]()

The viewer is provided in three variants to match the coordinate systems and camera behaviors of the different scene types:
1.  `view_synthetic.html`: Optimized for object-centric 360 scenes [jax3d/projects/mobilenerf/view_synthetic.html:1-70]().
2.  `view_forwardfacing.html`: Optimized for LLFF-style datasets [jax3d/projects/mobilenerf/view_forwardfacing.html:1-70]().
3.  `view_unbounded.html`: Designed for large-scale outdoor scenes [jax3d/projects/mobilenerf/view_unbounded.html:1-70]().

For details on serving the viewer and the specific fragment shader implementation of the view-dependence MLP, see **[MobileNeRF Web Viewer](#5.2)**.

**Sources:** [jax3d/projects/mobilenerf/README.md:59-74](), [jax3d/projects/mobilenerf/view_synthetic.html:82-153]()

---

## Installation and Requirements

MobileNeRF requires a JAX-compatible environment with GPU support. Training is designed for a multi-GPU setup (ideally 8x V100 GPUs) [jax3d/projects/mobilenerf/README.md:12-12]().

| Dependency | Minimum Version | Role |
| :--- | :--- | :--- |
| `jax` | `0.2.6` | Core computation framework [jax3d/projects/mobilenerf/requirements.txt:2]() |
| `flax` | `0.2.2` | Neural network library [jax3d/projects/mobilenerf/requirements.txt:4]() |
| `opencv-python` | `4.4.0` | Image processing and I/O [jax3d/projects/mobilenerf/requirements.txt:5]() |
| `Three.js` | (External) | Real-time web rendering engine [jax3d/projects/mobilenerf/view_synthetic.html:71]() |

**Sources:** [jax3d/projects/mobilenerf/requirements.txt:1-8](), [jax3d/projects/mobilenerf/README.md:10-22]()

---

