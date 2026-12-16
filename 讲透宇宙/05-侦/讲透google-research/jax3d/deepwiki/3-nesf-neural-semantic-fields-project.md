<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/jax3d · page 3 NeSF: Neural Semantic Fields Project · fetched 2026-11-24 -->

# NeSF: Neural Semantic Fields Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/generative/nerf/lightfield/loss.py](jax3d/projects/generative/nerf/lightfield/loss.py)
- [jax3d/projects/generative/nerf/lightfield/trainer.py](jax3d/projects/generative/nerf/lightfield/trainer.py)
- [jax3d/projects/nesf/README.md](jax3d/projects/nesf/README.md)
- [jax3d/projects/nesf/nerfstatic/NeSF_Visualization_Demo.ipynb](jax3d/projects/nesf/nerfstatic/NeSF_Visualization_Demo.ipynb)
- [jax3d/projects/nesf/nerfstatic/configs/public/nerf.gin](jax3d/projects/nesf/nerfstatic/configs/public/nerf.gin)
- [jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin](jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin)
- [jax3d/projects/nesf/nerfstatic/utils/img_utils.py](jax3d/projects/nesf/nerfstatic/utils/img_utils.py)

</details>



The **Neural Semantic Fields (NeSF)** project implements a method for 3D semantic segmentation from posed 2D inputs. It leverages pretrained Neural Radiance Fields (NeRF) to extract geometric information, which is then processed by a 3D convolutional network to produce a dense semantic field. This approach allows for 3D supervision using only 2D semantic labels and camera poses [jax3d/projects/nesf/README.md:1-5]().

## System Overview

NeSF operates in two distinct stages:
1.  **NeRF Pretraining**: A vanilla NeRF model is trained on individual scenes to recover density and radiance fields [jax3d/projects/nesf/nerfstatic/configs/public/nerf.gin:1-10]().
2.  **Semantic Training**: The density fields from the pretrained NeRFs are used to train a `VolumetricSemanticModel`. This model utilizes a 3D U-Net to predict semantic labels across the scene volume [jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin:3-7]().

### Conceptual Architecture to Code Mapping

The following diagram maps high-level NeSF concepts to their respective implementations within the `jax3d/projects/nesf/nerfstatic/` directory.

```mermaid
graph TD
    subgraph "Data & Configuration"
        A["DatasetParams"] -->|"configures"| B["klevr.py / sunds.py"]
        C["TrainParams"] -->|"defines mode"| D["TRAIN vs SEMANTIC"]
    end

    subgraph "Neural Architectures"
        E["VanillaNerfMLP"] -->|"geometry source"| F["VolumetricSemanticModel"]
        G["UNet3D"] -->|"3D Feature Extraction"| F
    end

    subgraph "Execution Logic"
        H["train.py"] -->|"calls"| I["train_step"]
        J["eval.py"] -->|"calls"| K["Renderer"]
    end

    B -.->|"provides data to"| H
    F -.->|"model used in"| I
    F -.->|"model used in"| K
```
**Sources:** [jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin:16-63](), [jax3d/projects/nesf/nerfstatic/nerfstatic/NeSF_Visualization_Demo.ipynb:132-147]()

## Project Structure and Components

The NeSF project is organized into several functional areas, each covered in detail in its respective child page.

### [NeSF Model Architecture](#3.1)
The core of NeSF is the `VolumetricSemanticModel`. It integrates a `VanillaNerfMLP` for density extraction and a `UNet3D` for processing voxelized features. Key components include `NerfRenderer` for hierarchical sampling and `GridInterpolator` for trilinear interpolation of density grids.
*   **Key Files:** `models/models.py`, `models/unet.py`.

### [NeSF Data Pipeline](#3.2)
The pipeline supports various datasets like `klevr` and `sunds`. It manages `DatasetParams` such as batch size and scene selection. The system handles two primary example types: `RAY` (for NeRF training) and `IMAGE` (for semantic evaluation/rendering).
*   **Key Files:** `datasets/klevr.py`, `datasets/dataset_utils.py`.

### [NeSF Training Pipeline](#3.3)
Training is controlled via `train.py` and supports two modes defined in `TrainParams`: `TRAIN` (standard NeRF) and `SEMANTIC` (NeSF semantic module). The pipeline includes specialized losses like `semantic_smoothness_regularization`.
*   **Key Files:** `train.py`, `train_lib.py`, `train_semantic_lib.py`.

### [NeSF Evaluation, Rendering, and Checkpointing](#3.4)
Evaluation involves recomputing sigma (density) grids from pretrained NeRFs and calculating semantic metrics like mIoU. The `Renderer` class provides methods for generating novel view semantic segmentations and depth maps.
*   **Key Files:** `eval.py`, `eval_lib.py`, `utils/eval_utils.py`.

### [NeSF Utilities and Camera Model](#3.5)
Contains the mathematical and geometric foundations, including a custom `Camera` model, `geometry_utils` for 3D transformations, and `tree_utils` for JAX Pytree manipulations.
*   **Key Files:** `utils/camera_utils.py`, `utils/geometry_utils.py`.

## Data Flow Diagram

This diagram illustrates how data moves from raw inputs through the pretrained NeRF components into the Semantic Field.

```mermaid
graph LR
    subgraph "Input Space"
        Input["Posed Images"] --> NeRF["VanillaNerfMLP"]
    end

    subgraph "Geometric Space"
        NeRF --> SigmaGrid["Sigma/Density Grid"]
        SigmaGrid --> Interp["GridInterpolator"]
    end

    subgraph "Semantic Space"
        Interp --> UNet["UNet3D"]
        UNet --> SemField["Semantic Field"]
        SemField --> Render["Volumetric Rendering"]
        Render --> Output["3D Semantic Segmentation"]
    end
```
**Sources:** [jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin:46-63](), [jax3d/projects/nesf/nerfstatic/nerfstatic/NeSF_Visualization_Demo.ipynb:186-207]()

## Getting Started

To use NeSF, you must first install the specific dependencies:
```shell
pip install .
pip install --upgrade "jax3d[nesf]"
pip install flax==0.5.3
```
[jax3d/projects/nesf/README.md:47-52]()

The project relies heavily on `gin` for configuration. Example configurations for both vanilla NeRF training and NeSF semantic training are provided in the `configs/public/` directory [jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin:1-10]().

**Sources:** [jax3d/projects/nesf/README.md:1-143](), [jax3d/projects/nesf/nerfstatic/nerfstatic/NeSF_Visualization_Demo.ipynb:1-151]()

---

