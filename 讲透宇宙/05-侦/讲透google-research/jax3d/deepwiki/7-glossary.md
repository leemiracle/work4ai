<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/jax3d · page 7 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/math/volume_rendering.py](jax3d/math/volume_rendering.py)
- [jax3d/math/volume_rendering_test.py](jax3d/math/volume_rendering_test.py)
- [jax3d/projects/generative/nerf/camera.py](jax3d/projects/generative/nerf/camera.py)
- [jax3d/projects/generative/nerf/glo_nerf/models.py](jax3d/projects/generative/nerf/glo_nerf/models.py)
- [jax3d/projects/generative/nerf/transforms.py](jax3d/projects/generative/nerf/transforms.py)
- [jax3d/projects/generative/nerf/transforms_test.py](jax3d/projects/generative/nerf/transforms_test.py)
- [jax3d/projects/mobilenerf/README.md](jax3d/projects/mobilenerf/README.md)
- [jax3d/projects/mobilenerf/requirements.txt](jax3d/projects/mobilenerf/requirements.txt)
- [jax3d/projects/mobilenerf/stage1.py](jax3d/projects/mobilenerf/stage1.py)
- [jax3d/projects/mobilenerf/stage2.py](jax3d/projects/mobilenerf/stage2.py)
- [jax3d/projects/nesf/nerfstatic/datasets/dataset.py](jax3d/projects/nesf/nerfstatic/datasets/dataset.py)
- [jax3d/projects/nesf/nerfstatic/datasets/scene_understanding.py](jax3d/projects/nesf/nerfstatic/datasets/scene_understanding.py)
- [jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py](jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py)
- [jax3d/projects/nesf/nerfstatic/models/mlp.py](jax3d/projects/nesf/nerfstatic/models/mlp.py)
- [jax3d/projects/nesf/nerfstatic/models/model_utils.py](jax3d/projects/nesf/nerfstatic/models/model_utils.py)
- [jax3d/projects/nesf/nerfstatic/models/models.py](jax3d/projects/nesf/nerfstatic/models/models.py)
- [jax3d/projects/nesf/nerfstatic/models/nerf_renderer.py](jax3d/projects/nesf/nerfstatic/models/nerf_renderer.py)
- [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py](jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py)
- [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/render_utils.py](jax3d/projects/nesf/nerfstatic/utils/render_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py](jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/train_utils.py](jax3d/projects/nesf/nerfstatic/utils/train_utils.py)
- [jax3d/projects/nesf/utils/shape_utils.py](jax3d/projects/nesf/utils/shape_utils.py)
- [jax3d/public_api.py](jax3d/public_api.py)
- [jax3d/utils/random.py](jax3d/utils/random.py)
- [jax3d/utils/random_test.py](jax3d/utils/random_test.py)
- [jax3d/utils/shape_utils.py](jax3d/utils/shape_utils.py)

</details>



This page provides definitions for codebase-specific terms, mathematical concepts, and project-specific jargon used across the `jax3d` repository. It serves as a technical reference for engineers to understand the implementation details and data flow patterns.

## Core Mathematical Concepts

### Volume Rendering
The process of approximating the integral of light (radiance) along a ray as it passes through a volumetric field of density ($\sigma$) and color ($c$).
*   **Implementation**: The core logic resides in `jax3d.math.volume_rendering`.
*   **Key Function**: `volume_rendering` [jax3d/math/volume_rendering.py:246-348]().
*   **Data Structure**: `VolumeRenderingResult` [jax3d/math/volume_rendering.py:223-243]() contains the accumulated RGB, depth, and weights.

### Stratified Sampling
A sampling strategy where a 1D domain (like a ray) is divided into equally sized bins, and one sample is drawn uniformly from within each bin. This reduces variance compared to pure uniform sampling.
*   **Implementation**: `SamplingStrategy.STRATIFIED` [jax3d/math/volume_rendering.py:35-36]().
*   **Usage**: `sample_1d` [jax3d/math/volume_rendering.py:75-78]() and `sample_along_rays` [jax3d/math/volume_rendering.py:163-168]().

### Linear Disparity Sampling
Sampling points along a ray such that they are spaced linearly in inverse depth ($1/z$). This results in higher sample density closer to the camera, which is often desirable for perspective projections.
*   **Logic**: `sample_depths = 1.0 / (1.0 / near * (1.0 - t) + 1.0 / far * t)` [jax3d/math/volume_rendering.py:173-174]().

**Sources**: [jax3d/math/volume_rendering.py:28-185](), [jax3d/math/volume_rendering_test.py:30-128]()

---

## Data Pipeline Jargon

### DsState (Dataset State)
An opaque object representing the internal state of a dataset iterator. In `jax3d`, this typically wraps the RNG state of a `np.random.PCG64` generator to ensure determinism across restarts.
*   **Definition**: `DsState = Tree[Any]` [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:48-48]().
*   **Serialization**: Converted to bytes for checkpointing via `to_ds_state_bytes` [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:106-106]().

### SceneSelection
A flexible type used in `DatasetParams` to specify which scenes to load. It supports integer counts, NumPy-style slices (e.g., `":10"`), or explicit lists of IDs.
*   **Definition**: `SceneSelection = Union[int, str, Sequence[int]]` [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:54-54]().

### ExampleType
Defines the granularity of data yielded by the dataset.
*   **`RAY`**: Yields individual rays (origin, direction, color) for training.
*   **`IMAGE`**: Yields full images (H, W, C) for evaluation or specialized architectures like UNet3D.
*   **Code Pointer**: `dataset_utils.ExampleType` [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:31-31]().

**Sources**: [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:45-135](), [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:65-147]()

---

## NeSF (Neural Semantic Fields) Concepts

### Sigma Grid
A pre-computed 3D voxel grid of density values ($\sigma$) extracted from a trained NeRF model. It is used by NeSF to avoid expensive MLP queries during semantic training.
*   **Type**: `f32["n x y z c"]` [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:199-199]().
*   **Usage**: Interpolated via `GridInterpolator` during rendering [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:211-211]().

### TrainMode
An enumeration defining the training phase of NeSF.
*   **`TRAIN`**: Standard NeRF optimization (density and radiance).
*   **`SEMANTIC`**: Optimization of the semantic segmentation branch only, often keeping geometry fixed.
*   **Definition**: `TrainMode` [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:183-186]().

### Volumetric Semantic Model
A specialized model that renders semantic logits by accumulating class probabilities along rays, analogous to how RGB is rendered.
*   **Class**: `VolumetricSemanticModel` [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:25-25]().

**Sources**: [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:183-186](), [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:15-213]()

---

## Generative & Camera Concepts

### GLO (Generative Latent Optimization)
A technique where latent codes for each image in a dataset are optimized as learnable parameters (embeddings) during training, rather than being predicted by an encoder.
*   **Implementation**: Managed via `latent_codes` in the `Model` [jax3d/projects/generative/nerf/glo_nerf/models.py:81-81]().

### 6D Rotation Representation
A continuous rotation representation that is more suitable for neural network optimization than quaternions or Euler angles. It uses the first two columns of a rotation matrix.
*   **Function**: `rotation_six_dim_to_rotation_matrix` [jax3d/projects/generative/nerf/transforms.py:82-110]().

### Camera Model
A dictionary-based representation of camera intrinsics and extrinsics.
*   **Structure**: `CameraType` [jax3d/projects/generative/nerf/camera.py:24-24]().
*   **Creation**: `make_camera` [jax3d/projects/generative/nerf/camera.py:147-196]() and `look_at` [jax3d/projects/generative/nerf/camera.py:199-204]().

**Sources**: [jax3d/projects/generative/nerf/camera.py:15-204](), [jax3d/projects/generative/nerf/transforms.py:82-137](), [jax3d/projects/generative/nerf/glo_nerf/models.py:66-103]()

---

## System Architecture Diagrams

### NeRF Training Data Flow
This diagram bridges the conceptual "Dataset" to the specific code entities involved in the training loop.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DS["Dataset on Disk"]
        BATCH["Training Batch"]
        STATE["Iterator State"]
    end

    subgraph "Code Entity Space"
        Params["DatasetParams [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:107]"]
        Iterable["DatasetIterable [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:82]"]
        DsState["DsState [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:48]"]
        Batch["types.Batch [jax3d/projects/nesf/nerfstatic/datasets/scene_understanding.py:173]"]
        CKPT["save_checkpoints_for_process [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:65]"]
    end

    DS --> Params
    Params --> Iterable
    Iterable -->|yields| Batch
    Iterable -->|manages| DsState
    DsState --> CKPT
```
**Sources**: [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:48-159](), [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:65-112](), [jax3d/projects/nesf/nerfstatic/datasets/scene_understanding.py:169-182]()

### Volumetric Rendering Pipeline
Associates the mathematical concept of volume rendering with the specific JAX functions and classes.

```mermaid
graph LR
    subgraph "Mathematical Concept"
        Ray["Ray Sampling"]
        Int["Integration"]
        Res["Final Pixel"]
    end

    subgraph "Code Entity Space"
        SAR["sample_along_rays [jax3d/math/volume_rendering.py:113]"]
        VR["volume_rendering [jax3d/math/volume_rendering.py:246]"]
        VRR["VolumeRenderingResult [jax3d/math/volume_rendering.py:223]"]
        RS["SamplingStrategy [jax3d/math/volume_rendering.py:28]"]
    end

    Ray --> SAR
    SAR -->|depths/positions| VR
    RS --> SAR
    VR -->|accumulates| VRR
    VRR --> Res
```
**Sources**: [jax3d/math/volume_rendering.py:28-348]()

---

## Utility Functions

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| `shape_dtype_like` | Recursively converts a Pytree of arrays into `ShapeDtypeStruct` for visualization. | [jax3d/utils/shape_utils.py:118]() |
| `zeros_like` | Creates a Pytree of `jnp.zeros` matching the structure and shapes of the input. | [jax3d/utils/shape_utils.py:142]() |
| `RandomState` | A wrapper around `jax.random.PRNGKey` providing stateful-like splitting. | [jax3d/public_api.py:27]() |
| `tree.map` | Alias for `jax.tree.map`, used extensively for processing multi-view data. | [jax3d/public_api.py:22]() |
| `assert_typing` | Utility for runtime shape and type validation of JAX arrays. | [jax3d/public_api.py:34]() |

**Sources**: [jax3d/utils/shape_utils.py:15-160](), [jax3d/public_api.py:15-35]()