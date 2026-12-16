<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/jax3d · page 4 Generative Neural Fields Project · fetched 2026-11-24 -->

# Generative Neural Fields Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/generative/README.md](jax3d/projects/generative/README.md)
- [jax3d/projects/generative/nerf/autoencoder/configs/celeba_hq.gin](jax3d/projects/generative/nerf/autoencoder/configs/celeba_hq.gin)
- [jax3d/projects/generative/nerf/metrics.py](jax3d/projects/generative/nerf/metrics.py)
- [jax3d/projects/generative/nerf/nerf.py](jax3d/projects/generative/nerf/nerf.py)
- [jax3d/projects/generative/nerf/positional_encoding.py](jax3d/projects/generative/nerf/positional_encoding.py)
- [jax3d/projects/generative/nerf/run_trainer.py](jax3d/projects/generative/nerf/run_trainer.py)

</details>



The **Generative Neural Fields** project (`jax3d/projects/generative/`) provides a suite of JAX-based implementations for generative 3D scene synthesis. It extends the core NeRF paradigm to handle multiple scenes or objects within a shared latent space, enabling tasks such as 3D-aware image generation, scene completion, and latent space interpolation.

The project is structured into several sub-modules, each exploring different generative architectures:
*   **GLO-NeRF**: Implements Generative Latent Optimization for learning a manifold of 3D scenes.
*   **Lightfield NeRF**: Utilizes transformer-based architectures for neural light field representation.
*   **Autoencoder NeRF**: Focuses on encoder-decoder structures for 3D-aware representations.

### System Architecture Overview

The project relies on a shared infrastructure for volume rendering, camera modeling, and training loops. The following diagram illustrates the relationship between the core generative components and the specialized sub-projects.

**Generative Project Entity Relationship**

```mermaid
graph TD
    subgraph "Core Infrastructure [jax3d/projects/generative/nerf/]"
        Runner["run_trainer.py"]
        ExpConfig["configs.py: ExperimentConfig"]
        BaseTrainer["trainer.py: Trainer"]
        NeRFMLP["nerf.py: NeRF"]
        PosEnc["nerf.py: PositionalEncoding"]
    end

    subgraph "Sub-Projects"
        GLO["glo_nerf/"]
        LF["lightfield/"]
        AE["autoencoder/"]
    end

    Runner -->|instantiates| ExpConfig
    ExpConfig -->|configures| BaseTrainer
    BaseTrainer -->|optimizes| NeRFMLP
    GLO -.->|extends| BaseTrainer
    LF -.->|uses| NeRFMLP
    AE -.->|wraps| NeRFMLP
```

**Sources:**
* [jax3d/projects/generative/nerf/run_trainer.py:52-59]()
* [jax3d/projects/generative/nerf/nerf.py:56-152]()
* [jax3d/projects/generative/README.md:1-4]()

---

### Core Generative Infrastructure

The foundation of the generative project is a highly configurable NeRF MLP and a standardized training pipeline. This shared core ensures consistency across different generative experiments.

*   **NeRF MLP**: A flexible `flax.linen` module (`NeRF`) that supports conditional features, view-dependent effects, and configurable skip connections [jax3d/projects/generative/nerf/nerf.py:56-152]().
*   **Positional Encoding**: Implements axis-aligned sinusoidal encodings via `sinusoidal` in `positional_encoding.py` [jax3d/projects/generative/nerf/positional_encoding.py:23-59](), wrapped in a Gin-configurable `PositionalEncoding` module [jax3d/projects/generative/nerf/nerf.py:26-53]().
*   **Training Loop**: Managed by `run_trainer.py`, which uses `ExperimentConfig` to initialize the appropriate trainer and dataset [jax3d/projects/generative/nerf/run_trainer.py:52-53]().

For details, see [Generative NeRF Core: Base Architecture and Training](#4.1).

**Sources:**
* [jax3d/projects/generative/nerf/nerf.py:26-53]()
* [jax3d/projects/generative/nerf/positional_encoding.py:23-59]()
* [jax3d/projects/generative/nerf/run_trainer.py:15-63]()

---

### Sub-Project Variants

The generative directory contains three primary research directions:

#### GLO-NeRF: Generative Latent Optimization
GLO-NeRF learns a latent code for every scene in a dataset, optimizing these codes alongside the NeRF weights. It supports various decoder architectures, including standard MLPs, Transformers, and HyperNetworks.
For details, see [GLO-NeRF: Generative Latent Optimization](#4.2).

#### Lightfield and Autoencoder NeRF
The `lightfield` sub-project explores 4D light field representations using `TransformerNeRF` to bypass expensive volumetric integration. The `autoencoder` sub-project implements traditional encoder-decoder pipelines, often used for datasets like CelebA-HQ [jax3d/projects/generative/nerf/autoencoder/configs/celeba_hq.gin:9-11]().
For details, see [Lightfield NeRF and Autoencoder NeRF](#4.3).

**Sources:**
* [jax3d/projects/generative/nerf/autoencoder/configs/celeba_hq.gin:1-14]()

---

### Shared Utilities

The generative projects share a common set of mathematical and visualization utilities tailored for 3D synthesis:
*   **Camera Models**: Differentiable camera implementations in `camera.py` for ray generation.
*   **Transforms**: Utilities in `transforms.py` for handling 3D rotations, including 6D representations and Euler conversions.
*   **Visualization**: Standardized tools for rendering view grids and identity interpolations.

For details, see [Generative NeRF Shared Utilities: Camera, Transforms, and Visualization](#4.4).

### Coding Conventions and Dimensions

The project uses strict `einops` and `etils.FloatArray` annotations to maintain clarity across complex tensor operations:

| Symbol | Description |
| :--- | :--- |
| `B` | Batch size |
| `I` | Number of identities |
| `V` | Number of views |
| `R` | Number of rays |
| `S` | Number of samples per ray |
| `Z` | Latent code dimension |

**Sources:**
* [jax3d/projects/generative/README.md:7-31]()

---

