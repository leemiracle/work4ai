<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/jax3d · page 2 Core Math: Volume Rendering · fetched 2026-11-24 -->

# Core Math: Volume Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/math/volume_rendering.py](jax3d/math/volume_rendering.py)
- [jax3d/math/volume_rendering_test.py](jax3d/math/volume_rendering_test.py)

</details>



The `jax3d/math` module provides the foundational mathematical primitives required for neural volumetric rendering. These utilities are shared across all research projects in the repository, ensuring consistent implementations of ray sampling and the volumetric rendering integral.

## Overview of Volumetric Primitives

The core of the rendering pipeline involves transforming discrete samples along a ray into a single aggregated value (such as color or depth). This process is governed by the volume rendering equation, which is implemented in JAX to support efficient hardware acceleration and automatic differentiation.

### System Architecture: Sampling to Integration

The following diagram illustrates how the mathematical entities in `jax3d/math/volume_rendering.py` interact to produce a rendered result.

**Volume Rendering Data Flow**
```mermaid
graph TD
    subgraph "Sampling Phase"
        A["ray_origins / ray_directions"] --> B["sample_along_rays()"]
        C["SamplingStrategy"] --> B
        B --> D["sample_depths"]
        B --> E["sample_positions"]
    end

    subgraph "Neural Field Evaluation"
        E --> F["Neural Network (MLP)"]
        F --> G["RGB / Density (sigma)"]
    end

    subgraph "Integration Phase"
        G --> H["volume_rendering()"]
        D --> H
        H --> I["VolumeRenderingResult"]
    end

    I --> J["accumulated_values (e.g. RGB)"]
    I --> K["alpha (opacity)"]
    I --> L["depth (expected distance)"]
```
**Sources:** [jax3d/math/volume_rendering.py:113-186](), [jax3d/math/volume_rendering.py:240-334]()

## Ray Sampling Strategies

Before integration can occur, the system must determine where to query the neural field along a ray. The library provides several strategies for 1D sampling within the range $[0, 1)$ and along world-space rays.

*   **Sampling Strategies**: Controlled by the `SamplingStrategy` enum [jax3d/math/volume_rendering.py:28-36](), supporting `STRATIFIED` (binned random) and `UNIFORM` (independent random) sampling.
*   **Grid Sampling**: `sample_1d_grid` generates deterministic, regularly spaced points [jax3d/math/volume_rendering.py:88-110]().
*   **Ray Sampling**: `sample_along_rays` maps 1D samples to 3D world coordinates using `near` and `far` planes [jax3d/math/volume_rendering.py:113-123](). It supports **Linear Disparity Sampling**, which spaces points more densely near the camera—a common technique for unbounded scenes [jax3d/math/volume_rendering.py:173-176]().

For a deep dive into sampling math and importance sampling (PDF-based), see **[Ray Sampling Strategies](#2.2)**.

**Sources:** [jax3d/math/volume_rendering.py:28-186]()

## Volumetric Integration

The `volume_rendering` function is the primary entry point for computing the integral of light along a ray. It uses the quadrature approximation commonly found in NeRF-based architectures.

### Key Components
| Entity | Description |
| :--- | :--- |
| `volume_rendering()` | The main function that computes transmittance and alpha-compositing [jax3d/math/volume_rendering.py:240](). |
| `VolumeRenderingResult` | A dataclass containing `accumulated_values`, `depth`, `alpha`, and `weights` [jax3d/math/volume_rendering.py:213-221](). |
| **Pytree Support** | The renderer can process arbitrary Pytrees of sample values (e.g., RGB, semantics, normals) simultaneously [jax3d/math/volume_rendering.py:254-256](). |

### Transmittance and Alpha
The module calculates the interval between samples to determine the "opacity" of a specific segment. If `opaque_final_sample` is enabled, the last sample is treated as a solid background to ensure the ray terminates [jax3d/math/volume_rendering.py:250-252]().

For details on the integration math, background compositing, and Pytree accumulation patterns, see **[Volume Rendering Integration](#2.1)**.

**Sources:** [jax3d/math/volume_rendering.py:213-334]()

## Mathematical Entity Mapping

This table maps natural language concepts to the specific identifiers used in the `jax3d/math` module.

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Quadrature Weights** | `weights` | [jax3d/math/volume_rendering.py:219]() |
| **Transmittance** | `transmittance` | [jax3d/math/volume_rendering.py:307]() |
| **Distance between samples** | `intervals` | [jax3d/math/volume_rendering.py:291]() |
| **Expected Depth** | `depth` | [jax3d/math/volume_rendering.py:326]() |
| **Inverse Depth Sampling** | `use_linear_disparity` | [jax3d/math/volume_rendering.py:122]() |

**Sources:** [jax3d/math/volume_rendering.py:1-350]()

---

