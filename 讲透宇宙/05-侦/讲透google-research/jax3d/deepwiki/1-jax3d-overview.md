<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/jax3d · page 1 jax3d Overview · fetched 2026-11-24 -->

# jax3d Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [jax3d/math/__init__.py](jax3d/math/__init__.py)
- [jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py](jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py)
- [jax3d/public_api.py](jax3d/public_api.py)
- [jax3d/utils/random.py](jax3d/utils/random.py)
- [jax3d/utils/random_test.py](jax3d/utils/random_test.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



The `jax3d` repository is a framework for Neural Rendering and 3D Machine Learning built on top of JAX. It provides a collection of research projects and shared mathematical primitives designed for high-performance volumetric rendering, 3D semantic understanding, and generative modeling.

## Purpose and Scope

`jax3d` serves as a centralized hub for several Google Research projects focused on 3D computer vision. The repository is structured to provide a common set of utilities (math, geometry, and tree operations) while hosting distinct research implementations in the `jax3d/projects/` directory.

The framework leverages JAX for its differentiable programming capabilities, enabling efficient gradient-based optimization of neural radiance fields (NeRFs) and other 3D representations [setup.py:46-58]().

## System Architecture

The repository is organized into a core library and specialized research projects. The core library provides the mathematical foundation, while projects implement specific research papers.

### High-Level Code Organization

```mermaid
graph TD
    subgraph "Core Library"
        API["jax3d/public_api.py"]
        MATH["jax3d/math/"]
        UTILS["jax3d/utils/"]
    end

    subgraph "Research Projects (jax3d/projects/)"
        NESF["nesf/ (Neural Semantic Fields)"]
        GEN["generative/ (GLO/Lightfield/AE)"]
        MOB["mobilenerf/ (Real-time Rendering)"]
    end

    API --> MATH
    API --> UTILS
    NESF --> API
    GEN --> API
    MOB --> API
```
Sources: [jax3d/public_api.py:15-35](), [setup.py:61-70](), [README.md:6-9]()

## Main Research Projects

The repository currently hosts three primary research initiatives:

1.  **NeSF (Neural Semantic Fields):** Implements 3D semantic segmentation by leveraging pretrained NeRF geometry. It uses a volumetric semantic model to produce dense 3D labels from 2D supervision.
2.  **Generative Neural Fields:** A suite of models for 3D scene synthesis, including Generative Latent Optimization (GLO-NeRF), Lightfield NeRF, and Autoencoder NeRF variants.
3.  **MobileNeRF:** Focuses on converting volumetric radiance fields into polygon meshes compatible with standard rasterization pipelines, enabling real-time 3D rendering on mobile hardware.

For more information on these projects, see the project-specific sections in the sidebar or the `jax3d/projects/` directory [README.md:6-9]().

## Core Infrastructure and Utilities

The framework provides a shared `public_api` that exposes essential tools for 3D development:

*   **Volume Rendering:** Mathematical primitives for integrating density and color along rays [jax3d/math/volume_rendering.py]().
*   **Stateful Randomness:** A `RandomState` wrapper around `jax.random` to simplify key management and splitting in complex models [jax3d/utils/random.py:26-36]().
*   **Shape & Type Validation:** Tools for enforcing tensor shapes and dtypes, crucial for debugging JAX transformations [jax3d/utils/shape_validation.py:34-34]().
*   **Geometry Utilities:** Functions for coordinate grid generation and spherical sampling [jax3d/utils/geo_utils.py:26-26](), [jax3d/utils/random.py:154-162]().

### Public API Mapping

The following diagram maps the high-level API names to their internal implementations.

```mermaid
graph LR
    subgraph "Natural Language Space"
        VR["Volume Rendering"]
        RNG["Stateful RNG"]
        SV["Shape Validation"]
        TU["Tree Utilities"]
    end

    subgraph "Code Entity Space"
        VR_CODE["jax3d.math.volume_rendering"]
        RNG_CODE["jax3d.utils.random.RandomState"]
        SV_CODE["jax3d.utils.shape_validation.assert_typing"]
        TU_CODE["jax3d.utils.tree_utils"]
    end

    VR --- VR_CODE
    RNG --- RNG_CODE
    SV --- SV_CODE
    TU --- TU_CODE
```
Sources: [jax3d/public_api.py:18-35](), [jax3d/utils/random.py:26-36](), [jax3d/math/__init__.py:17-18]()

## Key Dependencies

The project relies on the JAX ecosystem and several specialized Google Research libraries:
*   **JAX / Flax:** For neural network layers and hardware-accelerated computations [requirements.txt:4-7]().
*   **etils:** For enhanced python utilities (epath, etree, array_types) [requirements.txt:20-20]().
*   **sunds:** For 3D dataset loading and scene representation [requirements.txt:19-19]().
*   **gin-config:** For modular configuration management [requirements.txt:5-5]().

## Navigation

To get started with `jax3d`, refer to the following pages:

*   **[Getting Started: Installation and Configuration](#1.1)**: Details on setting up the environment, including `pip` extras for specific projects like `nesf` [setup.py:67-70]().
*   **[Public API and Core Utilities](#1.2)**: Comprehensive guide to the shared tools available in the `jax3d` namespace [jax3d/public_api.py:1-35]().

Sources: [requirements.txt:1-21](), [setup.py:34-37](), [jax3d/public_api.py:18-35]()

---

