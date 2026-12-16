# Page: jax3d Overview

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

# Page: Getting Started: Installation and Configuration

# Getting Started: Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [jax3d/math/__init__.py](jax3d/math/__init__.py)
- [jax3d/projects/generative/README.md](jax3d/projects/generative/README.md)
- [jax3d/projects/generative/nerf/autoencoder/configs/celeba_hq.gin](jax3d/projects/generative/nerf/autoencoder/configs/celeba_hq.gin)
- [jax3d/projects/mobilenerf/README.md](jax3d/projects/mobilenerf/README.md)
- [jax3d/projects/mobilenerf/requirements.txt](jax3d/projects/mobilenerf/requirements.txt)
- [jax3d/projects/mobilenerf/stage1.py](jax3d/projects/mobilenerf/stage1.py)
- [jax3d/projects/mobilenerf/stage2.py](jax3d/projects/mobilenerf/stage2.py)
- [jax3d/projects/nesf/README.md](jax3d/projects/nesf/README.md)
- [jax3d/projects/nesf/nerfstatic/configs/public/nerf.gin](jax3d/projects/nesf/nerfstatic/configs/public/nerf.gin)
- [jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin](jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin)
- [jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py](jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/img_utils.py](jax3d/projects/nesf/nerfstatic/utils/img_utils.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides technical instructions for setting up the `jax3d` environment, installing project-specific dependencies, and configuring the system for research and development.

## Environment Setup

The `jax3d` repository supports Python 3.8+ [setup.py:71-71](). It is recommended to use a virtual environment or Conda to manage dependencies and avoid version conflicts between sub-projects.

### Conda Environment (Recommended)
For projects like NeSF, a specific Conda environment can be initialized as follows:

```shell
conda create -n nesf python=3.10
conda activate nesf
```
Sources: [jax3d/projects/nesf/README.md:24-28]()

### Core Library Installation
The core library contains shared mathematical primitives and utilities. It can be installed in editable mode from the root directory:

```shell
git clone https://github.com/google-research/jax3d.git
cd jax3d
pip install -e .
```
Sources: [jax3d/projects/nesf/README.md:39-47]()

## Sub-Project Dependencies

The repository uses `setuptools` "extras" to manage dependencies for different research projects. This allows users to install only the requirements necessary for their specific focus.

| Project | Pip Extra | Key Dependencies |
| :--- | :--- | :--- |
| **Core** | `[dev]` | `pytest`, `pytest-xdist`, `pyink` |
| **NeSF** | `[nesf]` | `flax==0.5.3`, `sunds`, `etils` |
| **Generative** | N/A | Included in core `requirements.txt` |
| **MobileNeRF** | N/A | See `jax3d/projects/mobilenerf/requirements.txt` |

### Installing NeSF
NeSF requires specific versions of Flax and JAX (with CUDA support for GPU acceleration):
```shell
pip install -e .[nesf]
pip install --upgrade "jax[cuda]" -f https://storage.googleapis.com/jax-releases/jax_releases.html
pip install flax==0.5.3
```
Sources: [jax3d/projects/nesf/README.md:48-52](), [setup.py:67-70]()

### Dependency Data Flow
The following diagram illustrates how `setup.py` aggregates requirements from various project-specific files.

**System Dependency Mapping**
```mermaid
graph TD
  subgraph "Filespace"
    REQ["requirements.txt"]
    REQ_DEV["requirements-dev.txt"]
    REQ_NESF["jax3d/projects/nesf/requirements.txt"]
  end

  subgraph "Code Entity: setup.py"
    LOAD["_load_requirements()"]
    SETUP["setuptools.setup()"]
  end

  REQ --> LOAD
  REQ_DEV --> LOAD
  REQ_NESF --> LOAD

  LOAD -- "install_requires" --> SETUP
  LOAD -- "extras_require={'dev': ...}" --> SETUP
  LOAD -- "extras_require={'nesf': ...}" --> SETUP
```
Sources: [setup.py:26-37](), [setup.py:66-70]()

## Configuration with Gin

`jax3d` uses `gin-config` for dependency injection and hyperparameter management. Configuration files (`.gin`) are bundled as package data [setup.py:62-65]().

### Configuration Hierarchy
1.  **Base Configs**: Located in project `configs/` directories (e.g., `jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin`).
2.  **Gin Bindings**: Overrides passed via command line flags `--gin_bindings`.

### Example: Configuring NeSF Training
Training scripts like `jax3d.projects.nesf.nerfstatic.train` use `DatasetParams`, `TrainParams`, and `ModelParams` classes to capture configuration [jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin:16-34]().

```shell
python3 -m jax3d.projects.nesf.nerfstatic.train \
  --gin_file="jax3d/projects/nesf/nerfstatic/configs/public/nerf.gin" \
  --gin_bindings="DatasetParams.data_dir = '/path/to/data'" \
  --gin_bindings="TrainParams.train_dir = '/path/to/output'"
```
Sources: [jax3d/projects/nesf/README.md:95-101](), [jax3d/projects/nesf/nerfstatic/configs/public/nesf.gin:1-36]()

## CI/CD and Testing Pipeline

The repository utilizes GitHub Actions for automated testing and PyPI publishing.

### Automated Testing
The `test.yml` workflow executes `pytest` across the codebase. It uses `pytest-xdist` (`-n auto`) to parallelize execution [ .github/workflows/test.yml:60-60]().

**CI/CD Pipeline Architecture**
```mermaid
graph LR
  subgraph "GitHub Actions"
    PUSH["on: push"]
    WORKFLOW["test.yml"]
    PUBLISH["publish.yml"]
  end

  subgraph "Execution: pytest-job"
    INSTALL["pip install -e .[dev,nesf]"]
    RUN["pytest -vv -n auto"]
    IGNORE["--ignore=.../import_test.py"]
  end

  subgraph "Target: PyPI"
    BUILD["python -m build"]
    TWINE["twine upload"]
  end

  PUSH --> WORKFLOW
  WORKFLOW --> INSTALL
  INSTALL --> RUN
  RUN -- "on success" --> PUBLISH
  PUBLISH --> BUILD
  BUILD --> TWINE
```
Sources: [.github/workflows/test.yml:6-19](), [.github/workflows/test.yml:51-64](), [.github/workflows/publish.yml:29-32]()

### Manual Triggering
The publishing workflow `publish.yml` is restricted to the main repository and requires manual dispatch [ .github/workflows/publish.yml:3-14](). It automates the `build` and `twine` upload process using a PyPI API token [.github/workflows/publish.yml:30-35]().

Sources: [.github/workflows/test.yml:1-65](), [.github/workflows/publish.yml:1-36](), [requirements-dev.txt:1-2]()

---

# Page: Public API and Core Utilities

# Public API and Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/__init__.py](jax3d/__init__.py)
- [jax3d/projects/nesf/nerfstatic/utils/gin_utils.py](jax3d/projects/nesf/nerfstatic/utils/gin_utils.py)
- [jax3d/projects/nesf/utils/dataclass_utils.py](jax3d/projects/nesf/utils/dataclass_utils.py)
- [jax3d/projects/nesf/utils/shape_utils.py](jax3d/projects/nesf/utils/shape_utils.py)
- [jax3d/public_api.py](jax3d/public_api.py)
- [jax3d/utils/__init__.py](jax3d/utils/__init__.py)
- [jax3d/utils/chronometer.py](jax3d/utils/chronometer.py)
- [jax3d/utils/dataclass_utils.py](jax3d/utils/dataclass_utils.py)
- [jax3d/utils/geo_utils.py](jax3d/utils/geo_utils.py)
- [jax3d/utils/geo_utils_test.py](jax3d/utils/geo_utils_test.py)
- [jax3d/utils/jax_utils.py](jax3d/utils/jax_utils.py)
- [jax3d/utils/plot_segmentation.py](jax3d/utils/plot_segmentation.py)
- [jax3d/utils/py_utils.py](jax3d/utils/py_utils.py)
- [jax3d/utils/random.py](jax3d/utils/random.py)
- [jax3d/utils/random_test.py](jax3d/utils/random_test.py)
- [jax3d/utils/shape_utils.py](jax3d/utils/shape_utils.py)
- [jax3d/utils/shape_validation.py](jax3d/utils/shape_validation.py)
- [jax3d/utils/tree_utils.py](jax3d/utils/tree_utils.py)
- [jax3d/utils/typing.py](jax3d/utils/typing.py)

</details>



The `jax3d` library provides a centralized set of utilities and a public API designed to simplify 3D machine learning workflows in JAX. These core utilities handle common tasks such as stateful random number generation, shape validation, tree manipulations, and geometric grid generation, ensuring consistency across the various research projects (NeSF, Generative, and MobileNeRF).

## Public API Structure

The top-level public API is defined in `jax3d/public_api.py`. It serves as the primary entry point for users, exposing mathematical primitives and utility functions from internal modules.

### API Mapping

The following diagram illustrates how the `jax3d` public namespace maps to internal implementation files.

**Diagram: Public API Entity Mapping**
```mermaid
graph TD
    subgraph "Public Namespace (jax3d.*)"
        RS["RandomState"]
        AT["assert_typing"]
        SDL["shape_dtype_like"]
        TSL["tensor_spec_like"]
        GCG["get_coords_grid"]
        VR["volume_rendering"]
        TU["tree.*"]
    end

    subgraph "Internal Implementation"
        F_RAND["jax3d/utils/random.py"]
        F_VAL["jax3d/utils/shape_validation.py"]
        F_SHAPE["jax3d/utils/shape_utils.py"]
        F_GEO["jax3d/utils/geo_utils.py"]
        F_MATH["jax3d/math/volume_rendering.py"]
        F_TREE["jax3d/utils/tree_utils.py"]
    end

    RS --> F_RAND
    AT --> F_VAL
    SDL --> F_SHAPE
    TSL --> F_SHAPE
    GCG --> F_GEO
    VR --> F_MATH
    TU --> F_TREE
```
Sources: [jax3d/public_api.py:18-35]()

## Stateful Randomness: RandomState

While JAX uses stateless PRNGs, managing keys across complex models and training loops can be boilerplate-heavy. `jax3d.RandomState` provides a stateful wrapper around `jax.random` [jax3d/utils/random.py:26-36]().

### Key Features
*   **Automatic Splitting**: Calling `.next()` returns a new key and updates the internal state [jax3d/utils/random.py:55-63]().
*   **Forking**: `.fork()` creates a new `RandomState` instance initialized with a key from the current one [jax3d/utils/random.py:65-67]().
*   **Host/Device Binding**: Supports binding RNGs to specific processes or devices via `.bind_to_host_device()`, which is critical for SPMD (Single Program, Multiple Data) execution [jax3d/utils/random.py:87-123]().

### Spherical Sampling
The module also includes specialized utilities for 3D sampling:
*   `uniform_polar_points_on_sphere`: Generates $(\theta, \phi)$ coordinates [jax3d/utils/random.py:125-135]().
*   `uniform_points_on_sphere`: Generates $(x, y, z)$ Cartesian coordinates [jax3d/utils/random.py:154-162]().

Sources: [jax3d/utils/random.py:26-163](), [jax3d/utils/random_test.py:23-108]()

## Shape and Type Utilities

`jax3d` emphasizes strict shape and type checking to catch errors early in the JAX transformation pipeline.

### Runtime Shape Validation
The `@assert_typing` decorator allows developers to enforce shape and dtype constraints using `etils.array_types` annotations [jax3d/utils/shape_validation.py:34-67]().

**Data Flow: Shape Validation**
```mermaid
graph LR
    Input["Array Input (e.g., f32[H, W, 3])"] --> Decorator["@assert_typing"]
    Decorator --> Tracker["_ShapeTracker.track()"]
    Tracker --> Logic{"Match Annotation?"}
    Logic -- "Yes" --> Exec["Execute Function"]
    Logic -- "No" --> Error["ValueError (Dimension Mismatch)"]
    Exec --> Output["Validate Return Shape"]
```
Sources: [jax3d/utils/shape_validation.py:34-67](), [jax3d/utils/shape_validation.py:70-104]()

### Shape Conversion and Inspection
The `shape_utils` module provides tools to inspect and transform Pytrees of arrays:
*   `shape_dtype_like`: Converts a tree of arrays into a tree of `ShapeDtypeStruct` for compact visualization [jax3d/utils/shape_utils.py:116-138]().
*   `zeros_like`: Initializes a tree of JAX zeros matching the structure and shapes of the input (supports `tf.data.Dataset` element specs) [jax3d/utils/shape_utils.py:140-160]().
*   `tensor_spec_like`: Converts trees to `tf.TensorSpec`, useful for bridging JAX and TensorFlow data pipelines [jax3d/utils/shape_utils.py:189-214]().

Sources: [jax3d/utils/shape_utils.py:116-214](), [jax3d/utils/jax_utils.py:21-31]()

## Shared Core Utilities

### Geometric Utilities
The `geo_utils` module provides foundational coordinate operations.
*   `get_coords_grid(grid_shape)`: Generates a coordinate grid of a given shape. For instance, `(28, 28)` returns an array of shape `(28, 28, 2)` containing pixel coordinates [jax3d/utils/geo_utils.py:23-37]().

### Chronometer
For performance tracking, the `Chrono` class accumulates time across different "buckets" (e.g., "train", "eval", "io"). It supports:
*   **Warmup**: Skipping initial ticks to ignore compilation overhead [jax3d/utils/chronometer.py:140-157]().
*   **Checkpointing**: `ChronoState` is a Flax dataclass that allows the timer state to be saved and restored alongside model weights [jax3d/utils/chronometer.py:58-90]().

### Dataclass Extensions
The `DataclassField` system provides a descriptor-based approach to data validation within Python dataclasses, similar to `traitlets` but optimized for JAX-compatible structures [jax3d/utils/dataclass_utils.py:28-57]().
*   `EnumField`: Automatically converts string inputs to Enum members during assignment [jax3d/utils/dataclass_utils.py:194-212]().

### Python and Tree Helpers
*   **Pytree Manipulation**: `jax3d.utils.tree_utils` (exposed as `jax3d.tree`) contains optimized versions of tree mapping and filtering [jax3d/public_api.py:22]().
*   **Error Handling**: `py_utils.reraise` provides clean traceback management when wrapping functions [jax3d/utils/py_utils.py:81-82]().

Sources: [jax3d/utils/geo_utils.py:23-37](), [jax3d/utils/chronometer.py:92-136](), [jax3d/utils/dataclass_utils.py:28-212](), [jax3d/utils/py_utils.py:32-78]()

---

# Page: Core Math: Volume Rendering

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

# Page: Volume Rendering Integration

# Volume Rendering Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/math/volume_rendering.py](jax3d/math/volume_rendering.py)
- [jax3d/math/volume_rendering_test.py](jax3d/math/volume_rendering_test.py)

</details>



The `jax3d/math/volume_rendering.py` module provides the foundational mathematical primitives for volumetric integration, implementing the core equations used in Neural Radiance Fields (NeRF) and similar neural rendering architectures. It handles the conversion of per-sample densities and colors into ray-level pixel values, as well as the sampling strategies required to discretize continuous rays.

Sources: [jax3d/math/volume_rendering.py:15-17]()

## Core Data Flow and Architecture

The volume rendering pipeline follows a structured flow from ray definition to final pixel composition. The system uses a **Pytree accumulation pattern**, allowing the renderer to integrate arbitrary properties (RGB, semantic labels, depth, etc.) simultaneously.

### Natural Language to Code Mapping

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Sampling Strategy** | `SamplingStrategy` | Enum defining `STRATIFIED` vs `UNIFORM` logic [jax3d/math/volume_rendering.py:28-36](). |
| **Ray Generation** | `sample_along_rays` | Computes world-space positions and depths along rays [jax3d/math/volume_rendering.py:113-123](). |
| **Transmittance** | `compute_transmittance` | Calculates how much light reaches a point without being absorbed [jax3d/math/volume_rendering.py:218-223](). |
| **Integration** | `volume_rendering` | The main entry point for the volumetric rendering equation [jax3d/math/volume_rendering.py:288-301](). |
| **Result Container** | `VolumeRenderingResult` | Dataclass holding integrated values, alpha, and weights [jax3d/math/volume_rendering.py:270-285](). |

### System Integration Diagram

Title: Volumetric Rendering Integration Flow
```mermaid
graph TD
    subgraph "Sampling Phase"
        A["Ray Origins/Dirs"] --> B["sample_along_rays"]
        C["Near/Far Planes"] --> B
        D["SamplingStrategy"] --> B
        B --> E["sample_positions"]
        B --> F["sample_depths"]
    end

    subgraph "Integration Phase"
        E --> G["Neural Field (MLP)"]
        G --> H["sample_values (Pytree)"]
        G --> I["sample_densities"]
        F --> J["volume_rendering"]
        H --> J
        I --> J
        K["background_values"] -.-> J
    end

    subgraph "Output"
        J --> L["VolumeRenderingResult"]
        L --> M["integrated_values"]
        L --> N["ray_alpha"]
        L --> O["sample_weights"]
    end
```
Sources: [jax3d/math/volume_rendering.py:113-148](), [jax3d/math/volume_rendering.py:270-301]()

## Volume Rendering Integration

The `volume_rendering` function implements the discretized version of the volumetric rendering equation. It computes the weight for each sample based on its density and the distance between samples (intervals).

### Transmittance and Alpha Computation
The implementation uses `compute_transmittance` to determine the visibility of each sample point.
1.  **Intervals**: It calculates $\delta_i$ (the distance between adjacent samples) using `jnp.diff` on `sample_depths` [jax3d/math/volume_rendering.py:236-241]().
2.  **Alpha**: For each sample, $\alpha_i = 1 - \exp(-\sigma_i \delta_i)$ represents the probability that light is absorbed by that specific sample [jax3d/math/volume_rendering.py:243-243]().
3.  **Transmittance**: $T_i = \exp(-\sum_{j<i} \sigma_j \delta_j)$ is the probability that light travels to sample $i$ without being intercepted [jax3d/math/volume_rendering.py:244-245]().
4.  **Weights**: The final weight for a sample is $w_i = T_i \alpha_i$ [jax3d/math/volume_rendering.py:246-246]().

Sources: [jax3d/math/volume_rendering.py:218-267]()

### Background Compositing
The function supports an optional `background_values` parameter. If the total alpha along a ray is less than 1.0, the remaining light is filled using the background:
*   **Ray Alpha**: The total accumulated opacity is $\sum w_i$ [jax3d/math/volume_rendering.py:341-341]().
*   **Compositing**: `final_values = integrated_values + (1 - ray_alpha) * background_values` [jax3d/math/volume_rendering.py:350-353]().

Sources: [jax3d/math/volume_rendering.py:341-355]()

## Pytree Accumulation Pattern

A key feature of the `jax3d` implementation is the use of `jax.tree_util` to integrate arbitrary data structures. The `sample_values` argument to `volume_rendering` can be a single array (e.g., RGB) or a complex Pytree (e.g., a dictionary containing RGB, Normals, and Semantic logits).

Title: Pytree Accumulation Logic
```mermaid
graph LR
    subgraph "Input Pytree (sample_values)"
        V1["'rgb': [S, 3]"]
        V2["'semantics': [S, 21]"]
    end
    
    W["sample_weights: [S, 1]"] --> M["jax.tree_map"]
    V1 --> M
    V2 --> M
    
    M --> O["VolumeRenderingResult"]
    
    subgraph "Result Pytree (integrated_values)"
        R1["'rgb': [3]"]
        R2["'semantics': [21]"]
    end
    O --> R1
    O --> R2
```
Sources: [jax3d/math/volume_rendering.py:333-339](), [jax3d/math/volume_rendering.py:274-278]()

## Sampling Strategies

The module provides two primary ways to distribute samples along a ray:

1.  **Stratified Sampling**: Divides the ray into $N$ equal bins and draws one random sample from each bin. This ensures coverage while providing stochasticity for training [jax3d/math/volume_rendering.py:75-78]().
2.  **Uniform/Grid Sampling**: Places samples at the center of regularly spaced bins. This is typically used during evaluation for deterministic results [jax3d/math/volume_rendering.py:106-110]().

### Linear Disparity Sampling
For scenes with large depth ranges (e.g., unbounded outdoor scenes), the module supports `use_linear_disparity`. This spaces points more densely near the camera by interpolating in inverse-depth space ($1/z$) rather than linear depth space [jax3d/math/volume_rendering.py:173-176]().

Sources: [jax3d/math/volume_rendering.py:113-182]()

## API Reference: VolumeRenderingResult

The output of the rendering process is encapsulated in a `VolumeRenderingResult` dataclass:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `integrated_values` | `Tree` | The weighted sum of `sample_values` along the ray. Matches the structure of input `sample_values`. |
| `ray_alpha` | `FloatArray` | The total accumulated opacity (0.0 to 1.0) for the ray. |
| `sample_weights` | `FloatArray` | The individual weights ($w_i$) assigned to every sample point. |

Sources: [jax3d/math/volume_rendering.py:270-285]()

---

# Page: Ray Sampling Strategies

# Ray Sampling Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/math/volume_rendering.py](jax3d/math/volume_rendering.py)
- [jax3d/math/volume_rendering_test.py](jax3d/math/volume_rendering_test.py)

</details>



This page documents the mathematical primitives and strategies for sampling points along rays in the `jax3d` library. These functions are primarily used to discretize 1D ray segments into points where neural network models (like NeRF) are queried for density and color.

## Overview of Sampling Logic

Ray sampling in `jax3d` is built on top of 1D sampling primitives. The process typically involves generating normalized samples in the range $[0, 1)$ and then mapping these values to world-space coordinates based on ray origins, directions, and near/far bounds.

### Sampling Strategies

The library defines two primary strategies for drawing samples within a 1D domain:

| Strategy | Description | Implementation Detail |
| :--- | :--- | :--- |
| `STRATIFIED` | Divides the domain into $N$ equal bins and draws one random sample from each bin. | Results in sorted samples. [jax3d/math/volume_rendering.py:75-78]() |
| `UNIFORM` | Draws $N$ independent samples from the entire $[0, 1)$ domain. | Samples are not guaranteed to be sorted. [jax3d/math/volume_rendering.py:79-82]() |

The `SamplingStrategy` enum is defined in [jax3d/math/volume_rendering.py:28-36]().

### Data Flow: From RNG to World Space

The following diagram illustrates how random noise is transformed into 3D sample positions.

**Ray Sampling Data Flow**
```mermaid
graph TD
    subgraph "1D Domain [0, 1)"
        RNG["jax.Array (rng)"] --> S1D["sample_1d()"]
        STRAT["SamplingStrategy"] --> S1D
        S1D --> T["t (Normalized Samples)"]
        GRID["sample_1d_grid()"] --> T
    end

    subgraph "Ray Transformation"
        T --> DEPTH_MAP["Depth Mapping Logic"]
        NEAR["near"] --> DEPTH_MAP
        FAR["far"] --> DEPTH_MAP
        DISP["use_linear_disparity"] --> DEPTH_MAP
        
        DEPTH_MAP --> SD["sample_depths"]
    end

    subgraph "3D World Space"
        SD --> POS_CALC["Position Calculation"]
        ORIGIN["ray_origins"] --> POS_CALC
        DIR["ray_directions"] --> POS_CALC
        POS_CALC --> SP["sample_positions"]
    end
```
Sources: [jax3d/math/volume_rendering.py:39-181]()

## Core Sampling Functions

### `sample_1d` and `sample_1d_grid`

These functions generate the base samples used for all volumetric sampling.

*   **`sample_1d`**: Supports `STRATIFIED` and `UNIFORM` sampling. For stratified sampling, it initializes a linspace of bin edges and adds a random perturbation scaled by $1/\text{sample\_count}$ [jax3d/math/volume_rendering.py:71-78]().
*   **`sample_1d_grid`**: Generates a deterministic regular grid. It places samples at the center of each bin by calculating `linspace(0, 1) + 0.5 / sample_count` [jax3d/math/volume_rendering.py:106-107]().

### `sample_along_rays`

This is the primary entry point for generating samples for volume rendering [jax3d/math/volume_rendering.py:113-123]().

#### Linear vs. Disparity Sampling
The function supports two ways of mapping normalized $t$ values to depths:
1.  **Linear Depth**: `sample_depths = near + (far - near) * t`. This spaces points evenly in Euclidean distance [jax3d/math/volume_rendering.py:176]().
2.  **Linear Disparity**: `sample_depths = 1.0 / (1.0 / near * (1.0 - t) + 1.0 / far * t)`. This spaces points more densely near the camera, which is often preferred for unbounded scenes [jax3d/math/volume_rendering.py:174](). Note that `near` must be $> 0$ for this mode [jax3d/math/volume_rendering.py:155-156]().

#### Ray Scaling
If `ray_directions` are not normalized, the function scales the returned `sample_depths` by the magnitude of the direction vectors to ensure that the distances correctly represent the interval length for integration [jax3d/math/volume_rendering.py:185-186]().

Sources: [jax3d/math/volume_rendering.py:113-186]()

## Importance Sampling

The `sample_piecewise_constant_pdf` function implements the "Inverse Transform Sampling" logic used in NeRF's hierarchical sampling (the "fine" pass).

**Importance Sampling Logic**
```mermaid
graph TD
    subgraph "Input PDF"
        BINS["bins (Edges)"]
        WEIGHTS["weights (Mass)"]
    end

    subgraph "CDF Computation"
        WEIGHTS --> PDF["Normalize to PDF"]
        PDF --> CDF["Cumulative Sum (CDF)"]
    end

    subgraph "Inverse Transform"
        RNG["rng"] --> U["Uniform Samples [0, 1)"]
        U --> SEARCH["jax.vsearch (Find Indices)"]
        CDF --> SEARCH
        SEARCH --> INTERP["Linear Interpolation"]
        INTERP --> NEW_SAMPLES["Importance Samples"]
    end
```
Sources: [jax3d/math/volume_rendering.py:195-285]()

### Implementation Details
1.  **Normalization**: Weights are padded with a small epsilon to prevent division by zero and then normalized so they sum to 1.0 [jax3d/math/volume_rendering.py:236-241]().
2.  **CDF**: A cumulative sum is computed to create a mapping from the unit interval to the bin indices [jax3d/math/volume_rendering.py:243-244]().
3.  **Inversion**: For each random sample $u \in [0, 1)$, the function finds the corresponding bin using `jnp.searchsorted` and linearly interpolates within that bin to find the exact depth [jax3d/math/volume_rendering.py:263-282]().

## Summary Table of Sampling API

| Function | Key Inputs | Output | Purpose |
| :--- | :--- | :--- | :--- |
| `sample_1d` | `sample_count`, `strategy`, `rng` | `[*batch, S]` | Base random 1D samples. |
| `sample_1d_grid` | `sample_count` | `[*batch, S]` | Deterministic 1D grid. |
| `sample_along_rays` | `ray_origins`, `ray_directions`, `near`, `far` | `(depths, positions)` | 3D points for rendering. |
| `sample_piecewise_constant_pdf` | `bins`, `weights`, `sample_count` | `new_samples` | Focus samples in high-density areas. |

Sources: [jax3d/math/volume_rendering.py:39](), [jax3d/math/volume_rendering.py:88](), [jax3d/math/volume_rendering.py:113](), [jax3d/math/volume_rendering.py:195]()

---

# Page: NeSF: Neural Semantic Fields Project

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

# Page: NeSF Model Architecture

# NeSF Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [jax3d/math/__init__.py](jax3d/math/__init__.py)
- [jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py](jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py)
- [jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py](jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py)
- [jax3d/projects/nesf/nerfstatic/models/mlp.py](jax3d/projects/nesf/nerfstatic/models/mlp.py)
- [jax3d/projects/nesf/nerfstatic/models/model_utils.py](jax3d/projects/nesf/nerfstatic/models/model_utils.py)
- [jax3d/projects/nesf/nerfstatic/models/models.py](jax3d/projects/nesf/nerfstatic/models/models.py)
- [jax3d/projects/nesf/nerfstatic/models/nerf_renderer.py](jax3d/projects/nesf/nerfstatic/models/nerf_renderer.py)
- [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py](jax3d/projects/nesf/nerfstatic/models/nerf_utils.py)
- [jax3d/projects/nesf/nerfstatic/models/semantic_model.py](jax3d/projects/nesf/nerfstatic/models/semantic_model.py)
- [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py](jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py)
- [jax3d/projects/nesf/nerfstatic/utils/types.py](jax3d/projects/nesf/nerfstatic/utils/types.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



The NeSF (Neural Semantic Fields) model architecture implements a 3D semantic segmentation framework that operates on posed 2D inputs by leveraging pretrained NeRF geometry. The architecture is modular, consisting of a radiance field backbone (Vanilla NeRF or Mip-NeRF), a volumetric rendering engine, and a semantic segmentation stack that includes 3D UNets and trilinear voxel interpolation.

## System Overview

The following diagram illustrates the data flow from ray sampling through the NeRF MLP and the Semantic stack to the final rendered output.

### NeSF Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Input Space"
        R["Rays [jax3d/projects/nesf/nerfstatic/utils/types.py:54]"]
    end

    subgraph "Sampling & Rendering [jax3d/projects/nesf/nerfstatic/models/nerf_renderer.py]"
        NR["NerfRenderer"]
        SA["sample_along_rays [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py:33]"]
        VR["volumetric_rendering [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py:111]"]
    end

    subgraph "Backbone [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py]"
        VN["VanillaNerfMLP"]
        PE["posenc [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py:86]"]
    end

    subgraph "Semantic Stack [jax3d/projects/nesf/nerfstatic/models/semantic_model.py]"
        SM["SemanticModel"]
        UN["UNet3D [jax3d/projects/nesf/nerfstatic/models/unet3d.py]"]
        GI["GridInterpolator [jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py:180]"]
    end

    R --> SA
    SA --> VN
    VN --> PE
    VN --> SM
    SM --> UN
    UN --> GI
    VN --> VR
    SM --> VR
    VR --> Out["RenderedRays [jax3d/projects/nesf/nerfstatic/utils/types.py:118]"]
```
**Sources:** [jax3d/projects/nesf/nerfstatic/models/nerf_renderer.py](), [jax3d/projects/nesf/nerfstatic/models/semantic_model.py:29-56](), [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py:30-47](), [jax3d/projects/nesf/nerfstatic/utils/types.py:54-118]()

---

## Core Components

### 1. VanillaNerfMLP
The `VanillaNerfMLP` is the primary radiance field backbone. It processes `SamplePoints` to produce density (`sigma`) and color (`rgb`) values.

*   **Positional Encoding**: Uses `nerf_utils.posenc` to map spatial coordinates to a higher-dimensional frequency space [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py:69]().
*   **Scene Embeddings**: Supports multiple scenes via `nn.Embed` if `num_scene_features > 0` [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py:71-78]().
*   **Structure**: Composed of two MLPs: a `sigma_mlp` for density and an `rgb_mlp` that incorporates `viewdirs` [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py:81-114]().
*   **Semantic Integration**: If `enable_sigma_semantic` is True, it generates a `sigma_grid` using `model_utils.generate_sigma_grid` [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py:92-100]().

**Sources:** [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py:30-125]()

### 2. NerfRenderer
The `NerfRenderer` manages the hierarchical sampling process (coarse and fine) and integrates the outputs of the MLP into pixel values.

*   **Hierarchical Sampling**: First performs stratified sampling along rays, evaluates the coarse model, and then uses the resulting weights to perform importance sampling for the fine model via `piecewise_constant_pdf` [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py:181-197]().
*   **Integration**: Calls `volumetric_rendering` to compute the final `RenderedRays` including disparity, opacity, and semantics [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py:111-178]().

**Sources:** [jax3d/projects/nesf/nerfstatic/models/nerf_renderer.py](), [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py:111-197]()

### 3. SemanticModel & UNet3D
The `SemanticModel` is an add-on module that computes semantic logits for points in 3D space.

*   **3D UNet**: When `enable_sigma_semantic` is enabled, the model applies a `UNet3D` to the density grid (`sigma_grid`) to extract multi-scale spatial features [jax3d/projects/nesf/nerfstatic/models/semantic_model.py:72-77]().
*   **Data Flow**: It takes `SamplePoints`, an optional `sigma_grid`, and penultimate features from the sigma MLP [jax3d/projects/nesf/nerfstatic/models/semantic_model.py:53-56]().
*   **Stop Gradient**: During volumetric rendering, a `lax.stop_gradient` is applied to the weights when computing composite semantics to prevent semantic losses from affecting the geometry (sigma) [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py:161]().

**Sources:** [jax3d/projects/nesf/nerfstatic/models/semantic_model.py:29-97](), [jax3d/projects/nesf/nerfstatic/models/nerf_utils.py:161]()

### 4. GridInterpolator
The `GridInterpolator` performs trilinear interpolation on voxel grids (such as the latent features output by the UNet).

*   **Corner Computation**: `compute_corner_indices` finds the $2^d$ surrounding voxel corners for a given point [jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py:29-54]().
*   **Weighting**: `compute_corner_weights` calculates the trilinear interpolation weights based on the point's relative position within the voxel [jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py:75-91]().
*   **Interpolation**: The `TrilinearInterpolation` class uses `jnp.einsum` to efficiently combine corner latents and weights [jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py:151-177]().

**Sources:** [jax3d/projects/nesf/nerfstatic/models/grid_interpolator.py:1-203]()

---

## Model Factory and Parameters

NeSF uses `ModelParams` to configure the network architecture via `gin-config`.

### Model Configuration Mapping
| Parameter | Role | Code Entity |
| :--- | :--- | :--- |
| `num_coarse_samples` | Samples for coarse NeRF pass | `ModelParams.num_coarse_samples` [jax3d/projects/nesf/nerfstatic/models/model_utils.py:44]() |
| `num_fine_samples` | Samples for fine NeRF pass | `ModelParams.num_fine_samples` [jax3d/projects/nesf/nerfstatic/models/model_utils.py:46]() |
| `sigma_grid_size` | Resolution of the density voxel grid | `ModelParams.sigma_grid_size` [jax3d/projects/nesf/nerfstatic/models/model_utils.py:74]() |
| `unet_depth` | Number of downsampling layers in UNet | `ModelParams.unet_depth` [jax3d/projects/nesf/nerfstatic/models/model_utils.py:76]() |
| `enable_mipnerf` | Toggle for Mip-NeRF integrated PE | `ModelParams.enable_mipnerf` [jax3d/projects/nesf/nerfstatic/models/model_utils.py:105]() |

### Code Entity Relationship Diagram
```mermaid
classDiagram
    class ModelParams {
        +int num_coarse_samples
        +int num_fine_samples
        +tuple sigma_grid_size
        +bool enable_sigma_semantic
    }
    class VanillaNerfMLP {
        +MlpParams net_params
        +__call__(points, input_views)
    }
    class SemanticModel {
        +GridInterpolator interpolator
        +UNet3D unet
        +__call__(points, sigma_grid)
    }
    class NerfRenderer {
        +VanillaNerfMLP coarse_model
        +VanillaNerfMLP fine_model
        +render_rays(rays)
    }

    NerfRenderer *-- VanillaNerfMLP : contains
    NerfRenderer *-- SemanticModel : contains
    SemanticModel *-- GridInterpolator : uses
    ModelParams ..> VanillaNerfMLP : configures
    ModelParams ..> SemanticModel : configures
```
**Sources:** [jax3d/projects/nesf/nerfstatic/models/model_utils.py:35-109](), [jax3d/projects/nesf/nerfstatic/models/vanilla_nerf_mlp.py:30-41](), [jax3d/projects/nesf/nerfstatic/models/semantic_model.py:29-51]()

---

# Page: NeSF Data Pipeline

# NeSF Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/nesf/nerfstatic/datasets/dataset.py](jax3d/projects/nesf/nerfstatic/datasets/dataset.py)
- [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py](jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py)
- [jax3d/projects/nesf/nerfstatic/datasets/klevr.py](jax3d/projects/nesf/nerfstatic/datasets/klevr.py)
- [jax3d/projects/nesf/nerfstatic/datasets/klevr_test.py](jax3d/projects/nesf/nerfstatic/datasets/klevr_test.py)
- [jax3d/projects/nesf/nerfstatic/datasets/scene_understanding.py](jax3d/projects/nesf/nerfstatic/datasets/scene_understanding.py)
- [jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py)
- [jax3d/projects/nesf/utils/testing.py](jax3d/projects/nesf/utils/testing.py)
- [jax3d/utils/testing.py](jax3d/utils/testing.py)

</details>



The NeSF data pipeline is a robust, multi-modal system designed to feed both standard NeRF (radiance fields) and Volumetric Semantic Models. It supports high-performance streaming for large datasets and in-memory loading for smaller, iterative experiments. The pipeline is built around JAX-compatible Pytrees and integrates deeply with `sunds` and the `klevr` dataset format.

## Data Flow Architecture

The pipeline transforms raw scene data (images, poses, semantics) into structured `types.Batch` objects. It supports two primary consumption modes: `RAY` (for pixel-level training) and `IMAGE` (for full-frame evaluation or convolutional operations).

### Data Flow Diagram

Title: NeSF Data Processing and Batching
```mermaid
graph TD
    subgraph "Storage Layer"
        KLEVR["KLEVR (JSON + PNG)"]
        SUNDS["SunDs (TFDS)"]
    end

    subgraph "Loading Logic [dataset.py]"
        LOADER["_examples_loader"]
        STREAM["tf.data.Dataset (Streaming)"]
        MEM["_make_in_memory_dataset"]
    end

    subgraph "Transformation [dataset_utils.py]"
        SHUFFLE["_shuffle_deterministically"]
        BATCH_GEN["Batch Generator"]
    end

    KLEVR --> LOADER
    SUNDS --> LOADER
    LOADER --> STREAM
    LOADER --> MEM
    MEM --> SHUFFLE
    SHUFFLE --> BATCH_GEN
    STREAM --> BATCH_GEN

    BATCH_GEN -->|"ExampleType.RAY"| RAY_OUT["types.Batch [Devices, Scenes, Rays, ...]"]
    BATCH_GEN -->|"ExampleType.IMAGE"| IMG_OUT["types.Batch [Devices, H, W, ...]"]
```
Sources: [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:15-100](), [jax3d/projects/nesf/nerfstatic/datasets/dataset_utils.py:1-50](), [jax3d/projects/nesf/nerfstatic/datasets/klevr.py:32-60]()

## Key Configuration Entities

### DatasetParams
The central configuration object for the pipeline, managed via `gin`. It controls scene selection, downsampling factors, and specific dataset implementations.
*   `data_dir`: Root path for scene data [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:157-157]().
*   `batch_size`: A `BatchSize` object calculating global vs. per-device ray counts [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:159-159]().
*   `train_scenes` / `eval_scenes`: `SceneSelection` (int, slice string, or list) defining the split [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:170-171]().
*   `enable_mipnerf`: When True, populates `rays.base_radius` for multi-scale representation [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:152-154]().

### BatchSize
A utility class that normalizes batch sizes across multi-host and multi-device environments.
*   `total`: Global batch size across all hosts.
*   `per_process`: Batch size for a single host.
*   `per_device`: Batch size for a single JAX device.
[jax3d/projects/nesf/nerfstatic/datasets/dataset.py:58-82]()

## Example Types and Batching

The pipeline distinguishes between training and evaluation data through `ExampleType`.

| ExampleType | Purpose | Typical Batch Shape | Implementation Detail |
| :--- | :--- | :--- | :--- |
| `RAY` | Training MLP | `(Devices, Scenes, Rays_Per_Scene, ...)` | Rays are shuffled across images and scenes [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py:114-130](). |
| `IMAGE` | Evaluation / Rendering | `(Devices, Height, Width, ...)` | Maintains spatial structure for full-image metrics [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py:72-90](). |

### Scene Selection and Multi-Scene Batching
If `num_scenes_per_batch` is specified in `DatasetParams`, the iterator samples rays from multiple scenes simultaneously. This is critical for the **Semantic Generalization** mode where the model learns across diverse scene geometries [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:137-138]().

Title: Code Entity Relationship - Data Loading
```mermaid
classDiagram
    class DatasetParams {
        +Path data_dir
        +BatchSize batch_size
        +SceneSelection train_scenes
        +bool enable_mipnerf
    }
    class DatasetIterable {
        +ExampleType example_type
        +DsState ds_state
        +peek()
        +__iter__()
    }
    class BatchSize {
        +int total
        +int per_process
        +int per_device
    }
    class MetadataHandler {
        +scene_boundaries
        +segmentation_labels
        +make_cameras()
    }

    DatasetParams --> BatchSize : contains
    DatasetIterable --> DatasetParams : configured by
    MetadataHandler <.. klevr : implemented in
```
Sources: [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:107-160](), [jax3d/projects/nesf/nerfstatic/datasets/klevr.py:62-106]()

## Dataset Integrations

### KLEVR (Kubric)
The `klevr.py` module handles scenes generated via the Kubric/Unreal engine. It uses a `MetadataHandler` to parse `metadata.json`, providing:
*   **Cameras**: Initialized via `Camera.from_position_and_quaternion` [jax3d/projects/nesf/nerfstatic/datasets/klevr.py:132-149]().
*   **Semantics**: Loads segmentation maps as integer labels [jax3d/projects/nesf/nerfstatic/datasets/klevr.py:103-105]().
*   **Boundaries**: Provides `BoundingBox3d` for scene normalization [jax3d/projects/nesf/nerfstatic/datasets/klevr.py:96-101]().

### SunDs (Scene Understanding Datasets)
The `scene_understanding.py` module integrates with the `sunds` library for standardized 3D dataset access.
*   **Yield Modes**: Maps `sunds.tasks.YieldMode` to NeSF `ExampleType` [jax3d/projects/nesf/nerfstatic/datasets/scene_understanding.py:107-113]().
*   **Centering**: Supports `center_example` and `normalize_rays` for consistent coordinate spaces [jax3d/projects/nesf/nerfstatic/datasets/scene_understanding.py:96-105]().

## State and Determinism

### DsState
The dataset state (`DsState`) is a Pytree containing the random state (typically `np.random.PCG64`) of the data iterator [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:45-48](). 

### Checkpointing
The pipeline supports deterministic resumption. `train_utils.save_checkpoints_for_process` saves the `ds_state` alongside model weights, and `restore_ds_checkpoint_for_process` ensures the data stream resumes exactly where it left off, preventing data leakage or repetition during training [jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py:31-49]().

Sources: [jax3d/projects/nesf/nerfstatic/datasets/dataset.py:45-48](), [jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py:27-60](), [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py:191-205]()

---

# Page: NeSF Training Pipeline

# NeSF Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/nesf/nerfstatic/eval_semantic_lib.py](jax3d/projects/nesf/nerfstatic/eval_semantic_lib.py)
- [jax3d/projects/nesf/nerfstatic/integration_test/import_test.py](jax3d/projects/nesf/nerfstatic/integration_test/import_test.py)
- [jax3d/projects/nesf/nerfstatic/losses/losses.py](jax3d/projects/nesf/nerfstatic/losses/losses.py)
- [jax3d/projects/nesf/nerfstatic/train.py](jax3d/projects/nesf/nerfstatic/train.py)
- [jax3d/projects/nesf/nerfstatic/train_lib.py](jax3d/projects/nesf/nerfstatic/train_lib.py)
- [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py](jax3d/projects/nesf/nerfstatic/train_semantic_lib.py)
- [jax3d/projects/nesf/nerfstatic/utils/config.py](jax3d/projects/nesf/nerfstatic/utils/config.py)
- [jax3d/projects/nesf/nerfstatic/utils/stopwatch_utils.py](jax3d/projects/nesf/nerfstatic/utils/stopwatch_utils.py)
- [jax3d/projects/nesf/utils/typing.py](jax3d/projects/nesf/utils/typing.py)
- [jax3d/utils/shape_validation_test.py](jax3d/utils/shape_validation_test.py)

</details>



The NeSF training pipeline is responsible for optimizing either a standard Neural Radiance Field (NeRF) or a Volumetric Semantic Field. It supports multi-device execution via JAX's `pmap` and handles complex data flows involving pretrained geometry, semantic labels, and various regularization strategies.

## Training Entrypoints and Modes

The primary entrypoint for training is `train.py`, which routes the execution based on the `TrainMode` specified in the configuration [jax3d/projects/nesf/nerfstatic/train.py:31-45]().

| Mode | Entrypoint Library | Purpose |
| :--- | :--- | :--- |
| `TRAIN` | `train_lib.py` | Optimizes a standard NeRF (RGB + Density) with optional semantic heads [jax3d/projects/nesf/nerfstatic/train_lib.py:174-185](). |
| `SEMANTIC` | `train_semantic_lib.py` | Optimizes the 3D Volumetric Semantic Model using pretrained NeRF geometry [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:40-49](). |

### Configuration Management
The pipeline uses `gin` for configuration. `ConfigParams` aggregates parameters for models, datasets, training, and evaluation [jax3d/projects/nesf/nerfstatic/utils/config.py:160-171](). Key training parameters include `lr_init`, `lr_final`, `max_steps`, and various loss weights [jax3d/projects/nesf/nerfstatic/utils/config.py:41-88]().

**Sources:**
- [jax3d/projects/nesf/nerfstatic/train.py:31-45]()
- [jax3d/projects/nesf/nerfstatic/utils/config.py:41-171]()

---

## The Training Step (`train_step`)

Training logic is encapsulated in `pmap`-compiled functions to ensure efficient parallelization across available accelerators.

### NeRF Training (`train_lib.py`)
In standard training, `train_step` computes the reconstruction loss (L2 or Charbonnier) and semantic cross-entropy if applicable [jax3d/projects/nesf/nerfstatic/train_lib.py:42-171](). It handles both `coarse` and `fine` model outputs for hierarchical sampling [jax3d/projects/nesf/nerfstatic/train_lib.py:103-122]().

### Semantic Training (`train_semantic_lib.py`)
In semantic mode, `_apply_train_step` (mapped via `train_pstep`) focuses on the 3D semantic field. It selects pretrained NeRF variables and sigma grids for the specific scenes in the batch [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:129-159]().

### Data Flow Diagram: Training Execution
This diagram illustrates the flow from the main training loop into the device-parallelized execution.

**NeSF Training Data Flow**
```mermaid
graph TD
    subgraph Host ["Host (CPU)"]
        A["train.py:main"] --> B{"params.train.mode"}
        B -- "TRAIN" --> C["train_lib:train"]
        B -- "SEMANTIC" --> D["train_semantic_lib:train"]
        C --> E["jax.pmap(train_step)"]
        D --> F["jax.pmap(_apply_train_step)"]
    end

    subgraph Device ["Accelerator (GPU/TPU)"]
        E --> G["model.apply"]
        G --> H["losses.l2_loss"]
        G --> I["losses.softmax_cross_entropy_loss"]
        F --> J["volumetric_semantic_model.apply"]
        J --> K["losses.l1_smoothness_regularization"]
    end

    H & I & K --> L["jax.grad"]
    L --> M["optimizer.apply_gradient"]
```

**Sources:**
- [jax3d/projects/nesf/nerfstatic/train_lib.py:42-171]()
- [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:129-162]()

---

## Loss Functions and Regularization

The pipeline implements several loss components defined in `losses.py` to ensure high-quality reconstruction and spatially consistent semantics.

### Reconstruction Losses
- **L2 Loss**: Standard squared error between predicted and ground-truth RGB [jax3d/projects/nesf/nerfstatic/losses/losses.py:96-108]().
- **Charbonnier Loss**: Used primarily with Mip-NeRF; a robust loss function that is less sensitive to outliers than L2 [jax3d/projects/nesf/nerfstatic/losses/losses.py:169-184]().

### Semantic and Regularization Losses
- **Softmax Cross-Entropy**: Applied to semantic logits against ground-truth labels, supporting an optional `semantic_mask` [jax3d/projects/nesf/nerfstatic/losses/losses.py:111-139]().
- **L1 Smoothness**: Penalizes differences between semantic predictions at original and perturbed 3D points to encourage spatial consistency [jax3d/projects/nesf/nerfstatic/losses/losses.py:82-93]().
- **Ray Interval Regularization**: A Mip-NeRF specific loss that regularizes the distribution of weights along a ray to prevent "floater" artifacts [jax3d/projects/nesf/nerfstatic/losses/losses.py:142-166]().
- **L1/L2 Weight Regularization**: Standard weight decay applied to model variables [jax3d/projects/nesf/nerfstatic/losses/losses.py:25-61]().

**Sources:**
- [jax3d/projects/nesf/nerfstatic/losses/losses.py:25-184]()
- [jax3d/projects/nesf/nerfstatic/train_lib.py:77-156]()

---

## Learning Rate Scheduling

The pipeline uses an exponential decay schedule with an optional warmup period (delay). The schedule is defined by:
- `lr_init`: Starting learning rate.
- `lr_final`: Learning rate at `max_steps`.
- `lr_delay_steps`: Number of steps to apply the delay multiplier.
- `lr_delay_mult`: Multiplier applied during the delay period.

The scheduling logic is implemented in `jax3d.projects.nesf.nerfstatic.nerf.utils.learning_rate_decay` and integrated into the training loops [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:110-116]().

**Sources:**
- [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:110-116]()
- [jax3d/projects/nesf/nerfstatic/utils/config.py:45-50]()

---

## Optimization and State Management

NeSF uses the `flax.optim.Adam` optimizer [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:105](). The training state is encapsulated in `utils.TrainState`, which holds the optimizer (including model parameters and optimizer statistics) [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:106]().

### Checkpointing
Checkpoints are saved periodically based on the `save_every` parameter [jax3d/projects/nesf/nerfstatic/utils/config.py:55](). The state is "de-replicated" (moving from multi-device back to a single host copy) before being serialized to disk via `train_utils.save_checkpoints_for_process` [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:165-173]().

### System Entity Mapping
The following diagram maps high-level training concepts to their specific code implementations.

**Entity Mapping: Training Infrastructure**
```mermaid
graph LR
    subgraph "Logic Space"
        Step["Optimization Step"]
        Sched["LR Schedule"]
        Reg["Regularization"]
        Ckp["Checkpointing"]
    end

    subgraph "Code Entity Space"
        Step --> ST["train_lib.train_step"]
        Step --> SST["train_semantic_lib._apply_train_step"]
        Sched --> LRD["nerf.utils.learning_rate_decay"]
        Reg --> LSS["losses.scenes_l1_regularization"]
        Reg --> RIR["losses.ray_interval_regularization"]
        Ckp --> TU["train_utils.save_checkpoints_for_process"]
    end
```

**Sources:**
- [jax3d/projects/nesf/nerfstatic/train_semantic_lib.py:105-173]()
- [jax3d/projects/nesf/nerfstatic/losses/losses.py:63-80]()
- [jax3d/projects/nesf/nerfstatic/losses/losses.py:142-166]()

---

# Page: NeSF Evaluation, Rendering, and Checkpointing

# NeSF Evaluation, Rendering, and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/generative/nerf/lightfield/loss.py](jax3d/projects/generative/nerf/lightfield/loss.py)
- [jax3d/projects/generative/nerf/lightfield/trainer.py](jax3d/projects/generative/nerf/lightfield/trainer.py)
- [jax3d/projects/nesf/nerfstatic/NeSF_Visualization_Demo.ipynb](jax3d/projects/nesf/nerfstatic/NeSF_Visualization_Demo.ipynb)
- [jax3d/projects/nesf/nerfstatic/eval.py](jax3d/projects/nesf/nerfstatic/eval.py)
- [jax3d/projects/nesf/nerfstatic/eval_lib.py](jax3d/projects/nesf/nerfstatic/eval_lib.py)
- [jax3d/projects/nesf/nerfstatic/metrics/metrics.py](jax3d/projects/nesf/nerfstatic/metrics/metrics.py)
- [jax3d/projects/nesf/nerfstatic/metrics/metrics_test.py](jax3d/projects/nesf/nerfstatic/metrics/metrics_test.py)
- [jax3d/projects/nesf/nerfstatic/nerf/colormap.py](jax3d/projects/nesf/nerfstatic/nerf/colormap.py)
- [jax3d/projects/nesf/nerfstatic/nerf/utils.py](jax3d/projects/nesf/nerfstatic/nerf/utils.py)
- [jax3d/projects/nesf/nerfstatic/nerf/utils_test.py](jax3d/projects/nesf/nerfstatic/nerf/utils_test.py)
- [jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py](jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/img_log_utils.py](jax3d/projects/nesf/nerfstatic/utils/img_log_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/kubric_utils.py](jax3d/projects/nesf/nerfstatic/utils/kubric_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/render_utils.py](jax3d/projects/nesf/nerfstatic/utils/render_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py](jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/train_utils.py](jax3d/projects/nesf/nerfstatic/utils/train_utils.py)
- [jax3d/projects/nesf/requirements.txt](jax3d/projects/nesf/requirements.txt)
- [jax3d/projects/nesf/utils/tree_utils.py](jax3d/projects/nesf/utils/tree_utils.py)

</details>



This page documents the evaluation pipeline, rendering utilities, and state management systems for the Neural Semantic Fields (NeSF) project. It covers how the system evaluates trained models, generates visual outputs (images and videos), manages sigma grid recomputation for semantic consistency, and handles distributed checkpointing.

## Evaluation Pipeline

The NeSF evaluation pipeline is bifurcated based on the `TrainMode` (either `TRAIN` for NeRF reconstruction or `SEMANTIC` for semantic segmentation) [jax3d/projects/nesf/nerfstatic/eval.py:30-33](). The entry point `eval.py` dispatches to either `eval_lib.evaluate` or `eval_semantic_lib.evaluate` [jax3d/projects/nesf/nerfstatic/eval.py:19-20]().

### Image and Video Rendering
Rendering is handled by the `render_image` function, which manages the distribution of rays across multiple hosts and devices to avoid memory overflow [jax3d/projects/nesf/nerfstatic/nerf/utils.py:71-117]().

Key rendering features include:
*   **Chunking**: Rays are split into "bite-sized" bits (defined by `EvalParams.chunk`) to fit into device memory [jax3d/projects/nesf/nerfstatic/nerf/utils.py:130-137]().
*   **Parallelism**: Uses a multi-host setup where each host processes a subset of the image rays and aggregates the results [jax3d/projects/nesf/nerfstatic/nerf/utils.py:87-106]().
*   **Camera Paths**: `render_utils.py` provides functions for complex camera movements:
    *   `spiral`: Generates a spiral path around the z-axis [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:125-154]().
    *   `truck`: Simulates lateral camera movement (strafing) [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:156-192]().

### Code Entity Space: Rendering Flow
The following diagram maps the logical rendering process to specific code entities.

```mermaid
graph TD
    subgraph "Logic Space"
        Input["Image Rays"]
        Split["Chunking/Sharding"]
        Exec["Inference"]
        Agg["Aggregation"]
    end

    subgraph "Code Entity Space"
        R["types.Rays"]
        RI["render_image (nerf/utils.py)"]
        RF["render_fn (predict_fn_2d)"]
        RR["types.RenderedRays"]
    end

    Input --> R
    R --> RI
    RI -->|chunks| RF
    RF -->|shards| Exec
    Exec --> Agg
    Agg --> RR
```
**Sources:** [jax3d/projects/nesf/nerfstatic/nerf/utils.py:71-117](), [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:195-214]()

## Sigma Grid Recomputation

For semantic segmentation, NeSF often requires a high-resolution voxel grid of densities (sigma) to serve as input to the 3D UNet. `semantic_utils.py` provides the logic to recompute these grids from pretrained NeRF MLPs [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:175-184]().

*   **`RecomputeSigmaGridOptions`**: A dataclass that stores the target spatial shape and whether to apply transformations like `1-exp(-relu(x))` to the raw sigma values [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:54-66]().
*   **`recompute_sigma_grid`**: Iterates through the scene volume, queries the NeRF MLP at each voxel coordinate, and optionally concatenates RGB features [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:179-183]().

**Sources:** [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:54-80](), [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:175-183]()

## Checkpointing and Serialization

NeSF uses a hybrid checkpointing strategy to handle model weights (shared across hosts) and dataset states (unique per host).

### train_utils Checkpointing
*   **`save_checkpoints_for_process`**: Host 0 saves the `model_state` (optimizer and weights) with the prefix `checkpoint_opt_`. Every host saves its own `ds_state` (dataset iterator position) with a process-specific prefix `checkpoint_ds{process_id:03d}_` [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:65-112]().
*   **`restore_opt_checkpoint`**: Restores the global model state [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:150-169]().
*   **`restore_ds_checkpoint_for_process`**: Restores the host-specific dataset state, handling the conversion of variable-length byte strings that are often incompatible with standard JAX/Flax serialization [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:114-147]().

### NerfSaver Serialization
The `NerfSaver` class provides a specialized interface for saving and loading the full state of a pretrained NeRF scene, including its hyperparameters, MLP variables, and precomputed density grids [jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py:87-90]().

| File Suffix | Content |
| :--- | :--- |
| `.params` | NeRF architecture configuration (`NerfParams`) |
| `.variables` | Trained MLP weights |
| `.density_grid` | Voxelized sigma field |

**Sources:** [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:44-52](), [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:65-112](), [jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py:37-39]()

## Semantic Metrics

Evaluation of semantic fields relies on standard segmentation metrics implemented in `metrics.py` and visualized via `render_utils.py`.

*   **mIoU (Mean Intersection over Union)**: Calculated via the confusion matrix during semantic evaluation [jax3d/projects/nesf/nerfstatic/eval_semantic_lib.py]().
*   **`colorize_semantics`**: Converts raw logits or class indices into RGB images using the HLS palette for visualization [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:39-70](). It supports "blending" where colors are weighted by class probability [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:47-53]().

### System Architecture: Evaluation and State
The diagram below illustrates the relationship between the evaluation drivers and the state restoration utilities.

```mermaid
graph LR
    subgraph "Evaluation Entrypoints"
        E["eval.py"]
        EL["eval_lib.py (TRAIN)"]
        ESL["eval_semantic_lib.py (SEMANTIC)"]
    end

    subgraph "State Management"
        TU["train_utils.py"]
        NS["NerfSaver (serialization)"]
        SU["semantic_utils.py"]
    end

    E --> EL
    E --> ESL
    EL -->|Restore Opt| TU
    ESL -->|Load Variables| SU
    SU -->|Deserialize| NS
    TU -->|restore_opt_checkpoint| OptState["Optimizer State"]
```
**Sources:** [jax3d/projects/nesf/nerfstatic/eval.py:28-35](), [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:81-123](), [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:150-169]()

---

# Page: NeSF Utilities and Camera Model

# NeSF Utilities and Camera Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/nesf/nerfstatic/integration_test/import_test.py](jax3d/projects/nesf/nerfstatic/integration_test/import_test.py)
- [jax3d/projects/nesf/nerfstatic/nerf/utils.py](jax3d/projects/nesf/nerfstatic/nerf/utils.py)
- [jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py](jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/blender_utils.py](jax3d/projects/nesf/nerfstatic/utils/blender_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/camera_utils.py](jax3d/projects/nesf/nerfstatic/utils/camera_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/gin_utils.py](jax3d/projects/nesf/nerfstatic/utils/gin_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/render_utils.py](jax3d/projects/nesf/nerfstatic/utils/render_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py](jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/stopwatch_utils.py](jax3d/projects/nesf/nerfstatic/utils/stopwatch_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/train_utils.py](jax3d/projects/nesf/nerfstatic/utils/train_utils.py)
- [jax3d/projects/nesf/utils/dataclass_utils.py](jax3d/projects/nesf/utils/dataclass_utils.py)
- [jax3d/projects/nesf/utils/tree_utils.py](jax3d/projects/nesf/utils/tree_utils.py)
- [jax3d/projects/nesf/utils/typing.py](jax3d/projects/nesf/utils/typing.py)
- [jax3d/utils/dataclass_utils.py](jax3d/utils/dataclass_utils.py)

</details>



This page covers the specialized utility modules and the camera model implementation for the Neural Semantic Fields (NeSF) project. These utilities provide the foundational geometric transformations, tree manipulations, and camera projections required for 3D semantic segmentation from 2D views.

## Camera Model

The NeSF camera model is encapsulated in the `Camera` class, which handles the projection of pixel centers into 3D world rays. It supports both standard Blender-style coordinate systems and Unreal Engine axes.

### Camera Class Implementation
The `Camera` class stores intrinsic and extrinsic parameters to define a view [jax3d/projects/nesf/nerfstatic/utils/camera_utils.py:30-42]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `px2world_transform` | `f32['... 4, 4']` | Transformation matrix from pixel to world space. |
| `resolution` | `Tuple[int, int]` | Image height and width (h, w). |
| `focal_px_length` | `float` | Focal length expressed in pixels. |
| `use_unreal_axes` | `bool` | Toggle for Unreal Engine axis conventions. |

### Key Methods
*   **`from_position_and_quaternion`**: A factory method that builds a `Camera` instance using 3D positions and quaternions. It utilizes `blender_quat2rot` for standard conversions or `scipy.spatial.transform` for Unreal axes [jax3d/projects/nesf/nerfstatic/utils/camera_utils.py:45-81]().
*   **`pixel_centers2rays`**: Generates a `types.Rays` object by projecting grid coordinates through the camera's focal length and transform matrix [jax3d/projects/nesf/nerfstatic/utils/camera_utils.py:93-157]().
*   **`scale_rays`**: Normalizes ray origins and directions to fit within a `[-1, 1]` frame based on provided `scene_boundaries` [jax3d/projects/nesf/nerfstatic/utils/camera_utils.py:159-185]().

### Data Flow: Pixels to World Rays
The following diagram illustrates the transformation from discrete image coordinates to 3D rays.

**Camera Projection Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Image Pixels"]
        B["Camera Pose"]
        C["World Space Rays"]
    end

    subgraph "Code Entity Space"
        D["np.meshgrid"]
        E["camera_utils.Camera"]
        F["types.Rays"]
        G["coord_utils.make_transform_matrix"]
    end

    A --> D
    D --> E
    B --> G
    G --> E
    E -- "pixel_centers2rays()" --> F
    F --> C
```
Sources: [jax3d/projects/nesf/nerfstatic/utils/camera_utils.py:93-157](), [jax3d/projects/nesf/nerfstatic/utils/camera_utils.py:45-81]()

## Geometry Utilities

The `geometry_utils` module provides a set of classes for manipulating 3D objects and rays using forward and backward transformations. These are frequently used to create camera paths like spirals or lateral movements ("trucking") [jax3d/projects/nesf/nerfstatic/utils/render_utils.py:125-192]().

### Transform Types
All transforms implement `forward(rays)` and `backward(rays)` methods.

*   **`Scale`**: Rescales coordinates along specified axes [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py:31-40]().
*   **`Rotate`**: Applies rotation around a given axis by a specified angle in radians [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py:42-53]().
*   **`Translate`**: Shifts origins by a 3D offset vector [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py:55-66]().
*   **`Compose`**: Chains multiple transformations together, applying them in sequence [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py:68-83]().
*   **`Inverse`**: Wraps a transform to swap its forward and backward operations [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py:85-100]().

Sources: [jax3d/projects/nesf/nerfstatic/utils/geometry_utils_test.py:15-123]()

## Tree Utilities

NeSF relies heavily on JAX PyTrees for managing model variables and dataset states. The `tree_utils` module extends `jax.tree` functionality for parallel processing and filtering.

### Key Functions
*   **`parallel_map`**: Executes a function over PyTree leaves using a `ThreadPoolExecutor`. This is critical for high-latency operations like loading NeRF variables from disk [jax3d/projects/nesf/utils/tree_utils.py:35-68]().
*   **`unzip`**: The inverse of `jax.tree.map(zip, *trees)`. It converts a tree of iterables into an iterator of trees [jax3d/projects/nesf/utils/tree_utils.py:71-90]().
*   **`filter_tree`**: Creates a copy of a `flax.core.FrozenDict` containing only the keys that satisfy a predicate function [jax3d/projects/nesf/utils/tree_utils.py:99-123]().
*   **`merge_trees`**: Overlays values from a source tree onto a destination tree for keys that exist in both [jax3d/projects/nesf/utils/tree_utils.py:127-156]().

Sources: [jax3d/projects/nesf/utils/tree_utils.py:1-157]()

## Typing and Shape Validation

NeSF uses a sophisticated meta-programming approach to array aliasing, allowing for shape and dtype documentation directly in type hints.

### Array Aliasing
The `ArrayAliasMeta` metaclass allows defining arrays with named axes (e.g., `f32['h w c']`) [jax3d/projects/nesf/utils/typing.py:67-130]().

| Alias | JAX DType | Usage Example |
| :--- | :--- | :--- |
| `f32` | `jnp.float32` | `f32['batch 3']` |
| `ui8` | `jnp.uint8` | `ui8['h w 3']` |
| `i32` | `jnp.int32` | `i32['num_rays 1']` |
| `PRNGKey` | `ui32[2]` | Standard JAX random key [jax3d/projects/nesf/utils/typing.py:158-158]() |

### Shape Validation
The `ArrayAliasMeta.check(array)` method integrates with `shape_validation` to assert that runtime arrays match their type-hinted specifications [jax3d/projects/nesf/utils/typing.py:131-135]().

Sources: [jax3d/projects/nesf/utils/typing.py:1-168]()

## Training and Serialization Utilities

### Checkpoint Management
The `train_utils` module handles the complexities of multi-host checkpointing. Model state is typically saved only by the lead process (process 0), while dataset states are saved per process to ensure determinism upon restoration [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:65-112]().

**Serialization Architecture**
```mermaid
graph LR
    subgraph "Memory"
        TS["TrainState (Variables/Optimizer)"]
        DS["DsState (Dataset Iterator)"]
    end

    subgraph "Storage"
        CKPT_OPT["checkpoint_opt_ (Process 0)"]
        CKPT_DS["checkpoint_dsXXX_ (All Processes)"]
    end

    TS -- "save_checkpoint" --> CKPT_OPT
    DS -- "to_ds_state_bytes" --> CKPT_DS
    CKPT_OPT -- "restore_opt_checkpoint" --> TS
    CKPT_DS -- "to_ds_state_int" --> DS
```
Sources: [jax3d/projects/nesf/nerfstatic/utils/train_utils.py:65-147]()

### NeRF Model Recovery
The `RecoveredNeRFModel` dataclass is used during semantic training to hold pretrained NeRF weights and their corresponding density (sigma) grids [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:36-52]().

*   **`load_all_nerf_variables`**: Orchestrates the loading of multiple NeRF scenes using `parallel_map` [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:81-123]().
*   **`recompute_sigma_grid`**: Allows for on-the-fly generation of high-resolution voxel grids from pretrained MLPs, which are then used as input to the semantic segmentation model [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:175-184]().

Sources: [jax3d/projects/nesf/nerfstatic/utils/semantic_utils.py:15-184]()

## Miscellaneous Utilities

*   **`gin_utils`**: Provides `@dataclass_configurable`, a drop-in replacement for `gin.configurable` that supports inheritance for dataclasses, ensuring parent bindings are correctly injected into child classes [jax3d/projects/nesf/nerfstatic/utils/gin_utils.py:55-136]().
*   **`stopwatch_utils`**: A context manager for measuring execution time of code blocks, integrated with NeSF logging.
*   **`DataclassField`**: A descriptor-based system for adding validation and default factories to standard Python dataclasses [jax3d/projects/nesf/utils/dataclass_utils.py:28-57]().

Sources: [jax3d/projects/nesf/nerfstatic/utils/gin_utils.py:1-136](), [jax3d/projects/nesf/utils/dataclass_utils.py:1-213]()

---

# Page: Generative Neural Fields Project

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

# Page: Generative NeRF Core: Base Architecture and Training

# Generative NeRF Core: Base Architecture and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/generative/nerf/configs.py](jax3d/projects/generative/nerf/configs.py)
- [jax3d/projects/generative/nerf/gpu_utilization.py](jax3d/projects/generative/nerf/gpu_utilization.py)
- [jax3d/projects/generative/nerf/losses.py](jax3d/projects/generative/nerf/losses.py)
- [jax3d/projects/generative/nerf/metrics.py](jax3d/projects/generative/nerf/metrics.py)
- [jax3d/projects/generative/nerf/nerf.py](jax3d/projects/generative/nerf/nerf.py)
- [jax3d/projects/generative/nerf/positional_encoding.py](jax3d/projects/generative/nerf/positional_encoding.py)
- [jax3d/projects/generative/nerf/run_trainer.py](jax3d/projects/generative/nerf/run_trainer.py)
- [jax3d/projects/generative/nerf/trainer.py](jax3d/projects/generative/nerf/trainer.py)
- [jax3d/projects/generative/nerf/trainer_test.py](jax3d/projects/generative/nerf/trainer_test.py)

</details>



This section documents the shared infrastructure for the Generative Neural Fields project. It provides the foundational building blocks for training 3D generative models, including the base NeRF MLP architecture, sinusoidal positional encoding, a standardized training loop, and common loss functions.

## Core Architecture

The generative sub-project utilizes a modular NeRF implementation designed for flexibility across different generative tasks (GLO, Lightfields, etc.).

### NeRF MLP (nerf.py)
The `NeRF` class [jax3d/projects/generative/nerf/nerf.py:56-76]() is a `flax.linen.Module` that implements the standard radiance field MLP. It supports:
*   **Trunk and Branches**: A shared trunk [jax3d/projects/generative/nerf/nerf.py:120-129]() followed by separate density [jax3d/projects/generative/nerf/nerf.py:131-137]() and RGB [jax3d/projects/generative/nerf/nerf.py:139-150]() heads.
*   **Conditioning**: The model can be conditioned on per-sample features (latents) and view directions [jax3d/projects/generative/nerf/nerf.py:118-119]().
*   **Skip Connections**: Configurable residual connections in the trunk via `nerf_skips` [jax3d/projects/generative/nerf/nerf.py:121-125]().

### Positional Encoding (positional_encoding.py)
Spatial coordinates and view directions are mapped to higher dimensions using axis-aligned sinusoidal encoding [jax3d/projects/generative/nerf/positional_encoding.py:23-41](). The `sinusoidal` function computes:
$$ \gamma(p) = (\sin(2^0\pi p), \cos(2^0\pi p), \dots, \sin(2^{L-1}\pi p), \cos(2^{L-1}\pi p)) $$
The implementation allows for frequency filtering via `filter_fn` [jax3d/projects/generative/nerf/positional_encoding.py:48-50]() and optional inclusion of the identity mapping [jax3d/projects/generative/nerf/positional_encoding.py:56-58]().

**Sources:**
* [jax3d/projects/generative/nerf/nerf.py:56-152]()
* [jax3d/projects/generative/nerf/positional_encoding.py:23-59]()

---

## Training Infrastructure

The training system is built around an extendable `Trainer` class and a CLI entrypoint that leverages `gin-config` for hyperparameter management.

### Base Trainer (trainer.py)
The `Trainer` class [jax3d/projects/generative/nerf/trainer.py:72-80]() manages the lifecycle of an experiment, including:
*   **Checkpointing**: Automated saving and restoring via `save_checkpoint` [jax3d/projects/generative/nerf/trainer.py:166-174]() and `load_checkpoint` [jax3d/projects/generative/nerf/trainer.py:176-192]().
*   **Summaries**: Writing TensorBoard events [jax3d/projects/generative/nerf/trainer.py:162-164]().
*   **Device Management**: Logging accelerator configuration and local/global device counts [jax3d/projects/generative/nerf/trainer.py:106-113]().
*   **Monitoring**: Integrated `GPUMonitor` [jax3d/projects/generative/nerf/gpu_utilization.py:46-74]() which invokes `nvidia-smi` in a background process to track utilization [jax3d/projects/generative/nerf/trainer.py:228-232]().

### Execution Flow
The `run_trainer.py` script [jax3d/projects/generative/nerf/run_trainer.py:16-33]() serves as the main entry point. It parses `gin` configs, initializes the trainer through `ExperimentConfig` [jax3d/projects/generative/nerf/configs.py:25-31](), and triggers the training or evaluation loop.

#### Training Logic Diagram
The following diagram illustrates the relationship between the CLI entrypoint and the core training classes.

**Generative Training Entrypoint Flow**
```mermaid
graph TD
    subgraph "CLI Space (run_trainer.py)"
        START["main()"] --> PARSE["gin.parse_config_files_and_bindings()"]
        PARSE --> CFG["configs.ExperimentConfig()"]
        CFG --> TRAIN_CALL["trainer.train()"]
    end

    subgraph "Core Entity Space (trainer.py)"
        TRAIN_CALL --> INIT_DIR["initialize_experiment_directory()"]
        INIT_DIR --> LOAD_CKPT["load_checkpoint()"]
        LOAD_CKPT --> LOOP["Training Loop (max_steps)"]
        LOOP --> STEP["train_step()"]
        LOOP --> SAVE["save_checkpoint()"]
    end

    subgraph "Monitoring (gpu_utilization.py)"
        LOOP -.-> GPU["GPUMonitor.get_utilization()"]
    end
```
**Sources:**
* [jax3d/projects/generative/nerf/trainer.py:72-250]()
* [jax3d/projects/generative/nerf/run_trainer.py:36-63]()
* [jax3d/projects/generative/nerf/gpu_utilization.py:46-74]()

---

## Losses and Metrics

The framework provides a suite of common NeRF losses and evaluation metrics.

### Photometric Losses (losses.py)
*   **Reconstruction Loss**: Supports L1 or L2 norms [jax3d/projects/generative/nerf/losses.py:30-38](). It includes an optional `tri_mode_clipping` [jax3d/projects/generative/nerf/losses.py:41-80]() scheme to handle saturated pixels outside a specific range.
*   **Normal Consistency**: Penalizes the difference between analytic normals (derived from density gradients) and predicted normals [jax3d/projects/generative/nerf/losses.py:121-157]().
*   **Hard Surface Loss**: A regularizer applied to sample weights to encourage sharper surfaces [jax3d/projects/generative/nerf/losses.py:178-185]().

### Metrics (metrics.py)
*   **PSNR**: Peak Signal-to-Noise Ratio calculation for image quality assessment [jax3d/projects/generative/nerf/metrics.py:20-23]().

**Sources:**
* [jax3d/projects/generative/nerf/losses.py:83-185]()
* [jax3d/projects/generative/nerf/metrics.py:20-23]()

---

## Configuration Patterns

The project relies heavily on `gin-config` for dependency injection.

### Config Entity Mapping
This diagram maps `gin` configuration concepts to the code entities they instantiate.

**Gin Configuration to Code Mapping**
```mermaid
graph LR
    subgraph "Gin Configuration Space"
        GC1["@gin.configurable 'BaseTrainer'"]
        GC2["@gin.configurable 'NeRF'"]
        GC3["@gin.configurable 'reconstruction_loss'"]
    end

    subgraph "Code Entity Space"
        GC1 --> T_CLASS["trainer.Trainer"]
        GC2 --> M_CLASS["nerf.NeRF"]
        GC3 --> L_FUNC["losses.reconstruction"]
    end

    subgraph "Experiment Orchestration"
        EXP["configs.ExperimentConfig"] --> T_CLASS
    end
```

### Key Gin Parameters
| File | Configurable Name | Key Parameters |
| :--- | :--- | :--- |
| `trainer.py` | `BaseTrainer` | `max_steps`, `save_every`, `log_every` [jax3d/projects/generative/nerf/trainer.py:69-89]() |
| `nerf.py` | `NeRF` | `nerf_trunk_depth`, `nerf_skips`, `use_viewdirs` [jax3d/projects/generative/nerf/nerf.py:79-88]() |
| `losses.py` | `reconstruction_loss` | `norm` (L1/L2), `use_tri_mode`, `weight` [jax3d/projects/generative/nerf/losses.py:83-89]() |

**Sources:**
* [jax3d/projects/generative/nerf/configs.py:23-31]()
* [jax3d/projects/generative/nerf/trainer.py:69-89]()
* [jax3d/projects/generative/nerf/nerf.py:56-94]()

---

# Page: GLO-NeRF: Generative Latent Optimization

# GLO-NeRF: Generative Latent Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [jax3d/projects/generative/nerf/glo_nerf/data/LICENSE](jax3d/projects/generative/nerf/glo_nerf/data/LICENSE)
- [jax3d/projects/generative/nerf/glo_nerf/data/afhq-cats_camera_estimates.json](jax3d/projects/generative/nerf/glo_nerf/data/afhq-cats_camera_estimates.json)
- [jax3d/projects/generative/nerf/glo_nerf/data/afhq-dogs_camera_estimates.json](jax3d/projects/generative/nerf/glo_nerf/data/afhq-dogs_camera_estimates.json)
- [jax3d/projects/generative/nerf/glo_nerf/data/celeba-hq_camera_estimates.json](jax3d/projects/generative/nerf/glo_nerf/data/celeba-hq_camera_estimates.json)
- [jax3d/projects/generative/nerf/glo_nerf/data/ffhq_camera_estimates.json](jax3d/projects/generative/nerf/glo_nerf/data/ffhq_camera_estimates.json)
- [jax3d/projects/generative/nerf/glo_nerf/eval.py](jax3d/projects/generative/nerf/glo_nerf/eval.py)
- [jax3d/projects/generative/nerf/glo_nerf/loss.py](jax3d/projects/generative/nerf/glo_nerf/loss.py)
- [jax3d/projects/generative/nerf/glo_nerf/models.py](jax3d/projects/generative/nerf/glo_nerf/models.py)
- [jax3d/projects/generative/nerf/glo_nerf/trainer.py](jax3d/projects/generative/nerf/glo_nerf/trainer.py)
- [jax3d/projects/generative/nerf/lightfield/eval.py](jax3d/projects/generative/nerf/lightfield/eval.py)

</details>



The GLO-NeRF sub-project implements Generative Latent Optimization (GLO) for Neural Radiance Fields. It enables the learning of a shared 3D representation across multiple scenes or objects by optimizing a continuous latent space. This allows the model to synthesize novel views of learned identities and interpolate between different scenes within a single dataset.

## Model Architecture

The GLO-NeRF architecture consists of a centralized `Model` class that manages the volumetric rendering pipeline and delegates the neural field computation to various decoder backends.

### Decoder Variants
GLO-NeRF supports multiple decoder architectures to map spatial coordinates and latent tokens to density and color:

*   **MLPDecoder**: A standard multi-layer perceptron that concatenates latent codes with positional encodings [jax3d/projects/generative/nerf/glo_nerf/models.py:246-248]().
*   **TransformerDecoder**: Uses attention mechanisms to modulate the neural field. It maps latent tokens and spatial positions through multiple stages of cross-attention and LayerNorm [jax3d/projects/generative/nerf/glo_nerf/models.py:106-177]().
*   **HyperNetworkDecoder**: Implements a hypernetwork where latent tokens generate the weights (W) and biases (B) for a smaller primary MLP that processes the spatial coordinates [jax3d/projects/generative/nerf/glo_nerf/models.py:181-235]().

### Volumetric Rendering
The `Model` class utilizes the core `volume_rendering` function [jax3d/projects/generative/nerf/glo_nerf/models.py:35-35]() to integrate samples along rays. It handles background modeling via a `BackgroundModel` [jax3d/projects/generative/nerf/glo_nerf/models.py:65-102]() and manages hierarchical sampling if configured.

### Natural Language to Code Entity Mapping: Model Structure

```mermaid
graph TD
    subgraph "Logic Space"
        GLO["Generative Latent Optimization"]
        VR["Volumetric Rendering"]
        LAT["Latent Space"]
    end

    subgraph "Code Entity Space (jax3d/projects/generative/nerf/glo_nerf/models.py)"
        M["class Model"]
        MD["class MLPDecoder"]
        TD["class TransformerDecoder"]
        HD["class HyperNetworkDecoder"]
        BM["class BackgroundModel"]
        MI["struct ModelInputs"]
    end

    GLO --> M
    VR --> BM
    LAT --> MI
    M -- delegates to --> MD
    M -- delegates to --> TD
    M -- delegates to --> HD
```

**Sources:** [jax3d/projects/generative/nerf/glo_nerf/models.py:65-248](), [jax3d/projects/generative/nerf/glo_nerf/models.py:465-480]()

---

## Training Pipeline (trainer.py)

The training process is managed by the `TransformerNeRFTrainer`. Unlike standard NeRF which overfits a single scene, GLO-NeRF maintains a `latent_table` that is optimized alongside the network weights.

### Latent Table Management
*   **Initialization**: The `latent_table` is initialized as a NumPy array of zeros with dimensions `(identity_count, num_latent_tokens, latent_token_dim)` [jax3d/projects/generative/nerf/glo_nerf/trainer.py:99-101]().
*   **Optimization**: During the `train_step`, latent vectors for the current batch are retrieved by `identity_index` [jax3d/projects/generative/nerf/glo_nerf/trainer.py:176-178](). Gradients are computed for both the model parameters and the specific latents in the batch.
*   **Updates**: Latent updates are gathered across devices using `jax.lax.all_gather` and applied to the global `latent_table` [jax3d/projects/generative/nerf/glo_nerf/trainer.py:151-153]().

### Training Data Flow

```mermaid
sequenceDiagram
    participant D as DataReader
    participant T as TransformerNeRFTrainer
    participant L as LatentTable
    participant P as ParallelTrainStep
    participant M as Model (MLP/Transformer)

    T->>D: Get Batch (identity_index, rays)
    T->>L: Lookup latents[identity_index]
    T->>P: Dispatch (params, latents, rays)
    P->>M: Apply(rays, latents)
    M-->>P: Rendered RGB/Alpha
    P->>P: Compute Loss (transformer_nerf_loss_fn)
    P-->>T: Gradients (params_grad, latent_grad)
    T->>L: Update specific entries in LatentTable
    T->>T: Update Model Parameters (Adam)
```

**Sources:** [jax3d/projects/generative/nerf/glo_nerf/trainer.py:65-156](), [jax3d/projects/generative/nerf/glo_nerf/trainer.py:174-190]()

---

## Loss Functions

The main loss function is defined in `transformer_nerf_loss_fn` [jax3d/projects/generative/nerf/glo_nerf/loss.py:31-39](). It combines several terms:

1.  **Photometric Reconstruction**: L2 or Charbonnier loss between predicted and ground truth RGB. It can operate on linear or gamma-encoded values [jax3d/projects/generative/nerf/glo_nerf/loss.py:93-102]().
2.  **Alpha Supervision**: If `mask_mode` is set to `alpha_supervision`, the model's accumulated opacity is supervised by foreground masks [jax3d/projects/generative/nerf/glo_nerf/loss.py:121-127]().
3.  **Hard Surface Loss**: Regularizes the distribution of sample weights to encourage sharper surfaces [jax3d/projects/generative/nerf/glo_nerf/loss.py:129-132]().

**Sources:** [jax3d/projects/generative/nerf/glo_nerf/loss.py:86-134]()

---

## Evaluation and Visualization

The evaluation module provides tools to assess reconstruction quality and visualize the latent space.

### Key Functions
*   **`compute_eval_psnr`**: Iterates through the evaluation dataset to calculate the mean Peak Signal-to-Noise Ratio (PSNR) across all identities [jax3d/projects/generative/nerf/glo_nerf/eval.py:192-210]().
*   **`render_id_view_grid`**: Generates a composite image grid where rows represent different identities and columns represent different viewpoints [jax3d/projects/generative/nerf/glo_nerf/eval.py:80-96](). This is critical for verifying that the model has learned 3D consistency for multiple objects.

### Render Result Labels
The system visualizes various outputs mapped to human-readable labels:
| Internal Key | Label |
| :--- | :--- |
| `gamma_rgb` | Volumetric Reconstruction (gamma) |
| `shading_gamma_rgb` | Surface Reconstruction (gamma) |
| `depth` | Expected Depth |
| `analytic_normal` | Analytic Normal at Expected Depth |

**Sources:** [jax3d/projects/generative/nerf/glo_nerf/eval.py:36-49](), [jax3d/projects/generative/nerf/glo_nerf/eval.py:108-141]()

---

## Dataset Configurations

GLO-NeRF includes pre-defined camera estimates and configurations for several high-resolution generative datasets. These are stored as JSON files containing camera orientations, positions, and focal lengths for each image identity.

*   **SRN (ShapeNet)**: For object-centric reconstruction.
*   **HUMBI / AFHQ**: For human and animal face synthesis (e.g., `afhq-cats_camera_estimates.json`) [jax3d/projects/generative/nerf/glo_nerf/data/afhq-cats_camera_estimates.json:1-10]().
*   **FFHQ / CelebA-HQ**: For high-fidelity human face modeling [jax3d/projects/generative/nerf/glo_nerf/data/celeba-hq_camera_estimates.json:1-10]().

**Sources:** [jax3d/projects/generative/nerf/glo_nerf/data/afhq-cats_camera_estimates.json:1-20](), [jax3d/projects/generative/nerf/glo_nerf/data/ffhq_camera_estimates.json:1-20]()

---

# Page: Lightfield NeRF and Autoencoder NeRF

# Lightfield NeRF and Autoencoder NeRF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/generative/nerf/autoencoder/data.py](jax3d/projects/generative/nerf/autoencoder/data.py)
- [jax3d/projects/generative/nerf/autoencoder/eval.py](jax3d/projects/generative/nerf/autoencoder/eval.py)
- [jax3d/projects/generative/nerf/autoencoder/loss.py](jax3d/projects/generative/nerf/autoencoder/loss.py)
- [jax3d/projects/generative/nerf/autoencoder/models.py](jax3d/projects/generative/nerf/autoencoder/models.py)
- [jax3d/projects/generative/nerf/autoencoder/trainer.py](jax3d/projects/generative/nerf/autoencoder/trainer.py)
- [jax3d/projects/generative/nerf/lightfield/loss.py](jax3d/projects/generative/nerf/lightfield/loss.py)
- [jax3d/projects/generative/nerf/lightfield/trainer.py](jax3d/projects/generative/nerf/lightfield/trainer.py)
- [jax3d/projects/nesf/nerfstatic/NeSF_Visualization_Demo.ipynb](jax3d/projects/nesf/nerfstatic/NeSF_Visualization_Demo.ipynb)

</details>



The Generative Neural Fields project includes specialized architectures for efficient scene synthesis and representation. This page documents two key sub-projects: **Lightfield NeRF**, which uses a Transformer-based architecture to map rays directly to colors without volumetric integration, and **Autoencoder NeRF**, which implements an encoder-decoder framework to learn latent representations of 2D/3D fields.

## Lightfield NeRF

The Lightfield sub-project implements a non-volumetric approach to neural rendering. Instead of sampling points along a ray and integrating density, it maps a 6D ray (origin and direction) directly to an RGB value using a Transformer-based decoder.

### Architecture and Data Flow

The system utilizes a `latent_table` to store learnable embeddings for different scene identities. During training, these latents are optimized alongside the Transformer network weights.

```mermaid
graph TD
    subgraph "Input Processing"
        DATA["Data Dictionary"] --> CAM["jax_camera.pixels_to_rays"]
        CAM --> RAYS["Rays (Origins + Directions)"]
        DATA --> IDS["Identity Indices"]
    end

    subgraph "State Management"
        LT["latent_table (np.ndarray)"] -- "Index" --> BL["batch_latents"]
        BL --> MI["models.ModelInputs"]
    end

    subgraph "Model Execution"
        RAYS --> M_APP["models.Model().apply"]
        MI --> M_APP
        M_APP --> P_RGB["Predicted RGB"]
    end

    subgraph "Loss Computation"
        P_RGB --> LF_LOSS["lightfield_loss_fn"]
        GT["gt_rgb (gamma/linear)"] --> LF_LOSS
        LF_LOSS --> TOTAL["Total Loss"]
    end

    TOTAL --> GRAD["jax.value_and_grad"]
    GRAD --> OPT["Optimizer Update"]
```
**Sources:** [jax3d/projects/generative/nerf/lightfield/loss.py:62-81](), [jax3d/projects/generative/nerf/lightfield/trainer.py:127-154]()

### Key Components

*   **TransformerNeRFTrainer**: Manages the training loop, including the optimization of both network parameters and the `latent_table` [jax3d/projects/generative/nerf/lightfield/trainer.py:65-118]().
*   **lightfield_loss_fn**: Computes the photometric reconstruction loss. It supports masking modes (e.g., `alpha_supervision`, `reconstruction_weight`) and can operate on either gamma-encoded or linear RGB values [jax3d/projects/generative/nerf/lightfield/loss.py:32-60]().
*   **Latent Management**: The trainer initializes a `latent_table` of shape `(identity_count, num_latent_tokens, latent_token_dim)` [jax3d/projects/generative/nerf/lightfield/trainer.py:99-100](). During the `per_device_train_step`, gradients for these latents are collected and updated [jax3d/projects/generative/nerf/lightfield/trainer.py:137-154]().

**Sources:** [jax3d/projects/generative/nerf/lightfield/trainer.py:65-154](), [jax3d/projects/generative/nerf/lightfield/loss.py:32-60]()

---

## Autoencoder NeRF

The Autoencoder project focuses on learning a compact representation of images or fields using a `CNNEncoder` and various decoder architectures (`TransformerDecoder`, `MLPDecoder`, or `HyperNetworkDecoder`).

### System Architecture

The autoencoder follows a standard bottleneck architecture where the encoder produces `latent_tokens` that condition the decoder's prediction at specific pixel coordinates.

```mermaid
graph LR
    subgraph "Encoder Space"
        IMG["Input Image"] --> CNN["CNNEncoder"]
        CNN --> TOKENS["latent_tokens"]
    end

    subgraph "Decoder Space"
        TOKENS --> DEC["Decoder (MLP/Transformer/Hyper)"]
        COORDS["Pixel Coordinates (uv)"] --> DEC
        DEC --> RGB["Predicted RGB"]
    end

    subgraph "Training Logic"
        RGB --> T_LOSS["transformer_loss_fn"]
        SAMP["jax.random.randint (Pixel Sampling)"] --> T_LOSS
    end
```
**Sources:** [jax3d/projects/generative/nerf/autoencoder/models.py:217-232](), [jax3d/projects/generative/nerf/autoencoder/loss.py:57-79]()

### Implementation Details

| Component | Description | File Pointer |
| :--- | :--- | :--- |
| **CNNEncoder** | A Vision Transformer-style encoder that uses convolutions and Multi-Head Attention to extract tokens. | [jax3d/projects/generative/nerf/autoencoder/models.py:181-210]() |
| **TransformerDecoder** | Uses cross-attention between coordinate-based queries and latent tokens across multiple stages. | [jax3d/projects/generative/nerf/autoencoder/models.py:40-90]() |
| **HyperNetworkDecoder** | Predicts weights for a coordinate MLP based on the latent tokens. | [jax3d/projects/generative/nerf/autoencoder/models.py:94-138]() |
| **MLPDecoder** | Concatenates latent tokens with positional encodings at specified skip connections. | [jax3d/projects/generative/nerf/autoencoder/models.py:142-177]() |

### Data and Training Pipeline

The data pipeline is built on `tensorflow_datasets` (TFDS). It includes specialized readers like `TFDSImageDatasetReader` for standard datasets and `TiledMNISTDatasetReader` for synthetic grid-based training [jax3d/projects/generative/nerf/autoencoder/data.py:27-174]().

The training process uses a sampled loss strategy:
1.  **Pixel Sampling**: Instead of reconstructing the whole image, `transformer_loss_fn` samples a `pixel_batch_size` of coordinates per image [jax3d/projects/generative/nerf/autoencoder/loss.py:30-45]().
2.  **Loss Calculation**: The `losses.reconstruction` function is called within an `rgb` gin scope to compute the error between predicted and ground truth sampled pixels [jax3d/projects/generative/nerf/autoencoder/loss.py:87-92]().
3.  **Evaluation**: The `render_frames` function in `eval.py` performs a full-image forward pass to generate visual summaries for TensorBoard [jax3d/projects/generative/nerf/autoencoder/eval.py:28-42]().

**Sources:** [jax3d/projects/generative/nerf/autoencoder/data.py:27-174](), [jax3d/projects/generative/nerf/autoencoder/loss.py:30-98](), [jax3d/projects/generative/nerf/autoencoder/eval.py:28-42]()

## Configuration (Gin)

Both sub-projects rely heavily on Gin for configuration. Key parameters include:
*   `TransformerTrainer.learning_rate_start`: Initial learning rate for the Adam optimizer [jax3d/projects/generative/nerf/autoencoder/trainer.py:65-83]().
*   `TransformerDecoder.decoder_stages`: Number of attention stages in the transformer [jax3d/projects/generative/nerf/autoencoder/models.py:40-42]().
*   `transformer_loss_fn.pixel_batch_size`: Number of pixels sampled per training step [jax3d/projects/generative/nerf/autoencoder/loss.py:29-35]().

**Sources:** [jax3d/projects/generative/nerf/autoencoder/trainer.py:61-83](), [jax3d/projects/generative/nerf/autoencoder/models.py:39-42](), [jax3d/projects/generative/nerf/autoencoder/loss.py:29-35]()

---

# Page: Generative NeRF Shared Utilities: Camera, Transforms, and Visualization

# Generative NeRF Shared Utilities: Camera, Transforms, and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/generative/common/image_utility.py](jax3d/projects/generative/common/image_utility.py)
- [jax3d/projects/generative/nerf/attention.py](jax3d/projects/generative/nerf/attention.py)
- [jax3d/projects/generative/nerf/camera.py](jax3d/projects/generative/nerf/camera.py)
- [jax3d/projects/generative/nerf/transforms.py](jax3d/projects/generative/nerf/transforms.py)
- [jax3d/projects/generative/nerf/transforms_test.py](jax3d/projects/generative/nerf/transforms_test.py)
- [jax3d/projects/generative/nerf/visualization.py](jax3d/projects/generative/nerf/visualization.py)

</details>



This page documents the shared utility modules used across the Generative Neural Fields project. These utilities provide the mathematical and functional foundation for differentiable camera modeling, geometric transformations, attention mechanisms, and visualization of volumetric rendering results.

## Differentiable Camera Model

The `camera.py` module implements a comprehensive, differentiable camera model. It supports standard intrinsic and extrinsic parameters, as well as complex lens distortion models required for high-fidelity scene reconstruction.

### Camera Representation
Cameras are represented as a `CameraType` dictionary [jax3d/projects/generative/nerf/camera.py:24-24](). The function `make_camera` [jax3d/projects/generative/nerf/camera.py:147-196]() serves as the primary constructor, enforcing a consistent structure for:
*   **Extrinsics**: `orientation` (3x3 rotation matrix) and `position` (3D vector).
*   **Intrinsics**: `focal_length`, `principal_point`, `skew`, and `pixel_aspect_ratio`.
*   **Distortion**: Optional `radial_distortion` and `tangential_distortion`.

### Ray Generation and Distortion
The core of the NeRF data flow is converting pixel coordinates into 3D rays via `pixels_to_rays` [jax3d/projects/generative/nerf/camera.py:465-515](). This process accounts for lens distortion using an iterative solver.

*   **Undistortion**: The `_radial_and_tangential_undistort` function [jax3d/projects/generative/nerf/camera.py:96-145]() uses a Newton-Raphson solver to find undistorted $(x, y)$ coordinates from distorted $(x_d, y_d)$ inputs.
*   **Residuals**: `_compute_residual_and_jacobian` [jax3d/projects/generative/nerf/camera.py:27-93]() calculates the error and the Jacobian matrix for the distortion model, enabling the iterative refinement.

### Camera-to-Code Mapping
The following diagram illustrates how physical camera concepts map to specific dictionary keys and functions in `camera.py`.

**Camera Entity Mapping**
```mermaid
graph TD
    subgraph "Physical Concepts"
        PC1["Viewpoint/Pose"]
        PC2["Internal Optics"]
        PC3["Lens Imperfection"]
    end

    subgraph "Code Entities (camera.py)"
        CE1["orientation, position"]
        CE2["focal_length, principal_point"]
        CE3["radial_distortion, tangential_distortion"]
        F1["look_at()"]
        F2["pixels_to_rays()"]
    end

    PC1 --> CE1
    PC2 --> CE2
    PC3 --> CE3
    CE1 --> F1
    CE2 --> F2
    CE3 --> F2
```
**Sources:** [jax3d/projects/generative/nerf/camera.py:24-196](), [jax3d/projects/generative/nerf/camera.py:465-515]()

---

## Geometric Transformations

The `transforms.py` module provides JAX-compatible utilities for converting between various rotation representations. This is critical for optimizing camera poses or latent orientations.

### Rotation Representations
*   **Euler Angles**: `euler_to_rotation_matrix` [jax3d/projects/generative/nerf/transforms.py:21-38]() and `rotation_matrix_to_euler` [jax3d/projects/generative/nerf/transforms.py:41-60]() facilitate conversions, though the latter warns against gimbal lock issues.
*   **6D Continuous Representation**: Implements the representation from Zhou et al. (2019) via `rotation_six_dim_to_rotation_matrix` [jax3d/projects/generative/nerf/transforms.py:82-110]() and its inverse [jax3d/projects/generative/nerf/transforms.py:113-137](). This 6D format is often preferred for deep learning as it avoids the discontinuities found in quaternions or Euler angles.
*   **Normalization**: `normalize_safe` [jax3d/projects/generative/nerf/transforms.py:63-79]() uses `optax.safe_norm` to prevent division by zero during vector normalization, ensuring stable gradients.

**Sources:** [jax3d/projects/generative/nerf/transforms.py:21-137](), [jax3d/projects/generative/nerf/transforms_test.py:26-37]()

---

## Attention Mechanisms

The `attention.py` module provides Flax-based implementations for attention layers, used primarily in Transformer-based NeRF variants like Lightfield NeRF.

| Class | Description | Key Implementation Detail |
| :--- | :--- | :--- |
| `SingleHeadAttention` | Computes standard dot-product attention. | Uses `jnp.einsum` for query-key matching [jax3d/projects/generative/nerf/attention.py:23-48](). |
| `MultiHeadAttention` | Parallel attention heads for diverse feature learning. | Uses `einops.rearrange` to split and merge heads [jax3d/projects/generative/nerf/attention.py:52-90](). |

**Sources:** [jax3d/projects/generative/nerf/attention.py:23-90]()

---

## Visualization and Image Utilities

These modules handle the conversion of raw NeRF outputs (densities, radiances) into human-interpretable images and files.

### Rendering Visualization
The `visualization.py` module contains `convert_results_to_rgb` [jax3d/projects/generative/nerf/visualization.py:62-73](), which maps different output buffers to RGB space using specific transformation functions:
*   **Radiance**: Linear RGB is converted to sRGB gamma [jax3d/projects/generative/nerf/visualization.py:46-51]().
*   **Depth**: Mapped using the `turbo` colormap after normalization [jax3d/projects/generative/nerf/visualization.py:35-38]().
*   **Normals**: Mapped from $[-1, 1]$ to $[0, 1]$ for RGB visualization [jax3d/projects/generative/nerf/visualization.py:41-42]().
*   **Alpha**: Gamma corrected to simulate viewing "X-ray" slides [jax3d/projects/generative/nerf/visualization.py:26-32]().

### Image I/O and Processing
`image_utility.py` provides low-level image handling:
*   **Gamma Correction**: Utilities for `linear_to_srgb_gamma` and its inverse [jax3d/projects/generative/common/image_utility.py:41-56]().
*   **Format Support**: Functions to save/load byte arrays [jax3d/projects/generative/common/image_utility.py:59-70]() and export high-dynamic-range (HDR) data to **OpenEXR** format [jax3d/projects/generative/common/image_utility.py:72-114]().
*   **Manipulation**: `resize` [jax3d/projects/generative/common/image_utility.py:121-138]() and `pad_image_to_square` [jax3d/projects/generative/common/image_utility.py:141-168]() for preprocessing training data.

### Visualization Data Flow
The following diagram shows the transformation of raw model outputs into visual formats.

**Visualization Pipeline**
```mermaid
graph LR
    subgraph "Model Outputs"
        MO1["linear_rgb"]
        MO2["depth"]
        MO3["analytic_normal"]
    end

    subgraph "Visualization (visualization.py)"
        V1["linear_to_srgb_gamma()"]
        V2["_depth_to_rgb()"]
        V3["_normal_to_rgb()"]
    end

    subgraph "Final Image"
        I1["sRGB PNG"]
        I2["Turbo Color Map"]
        I3["Normal Map"]
    end

    MO1 --> V1 --> I1
    MO2 --> V2 --> I2
    MO3 --> V3 --> I3
```
**Sources:** [jax3d/projects/generative/nerf/visualization.py:26-73](), [jax3d/projects/generative/common/image_utility.py:41-168]()

---

# Page: MobileNeRF Project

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

# Page: MobileNeRF Training Stages

# MobileNeRF Training Stages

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
- [jax3d/projects/mobilenerf/view_unbounded.html](jax3d/projects/mobilenerf/view_unbounded.html)

</details>



The MobileNeRF training pipeline is a three-stage process designed to convert a volumetric radiance field into a set of textured meshes compatible with standard polygon rasterization pipelines [jax3d/projects/mobilenerf/README.md:33-35](). The architecture leverages a unified geometric representation called **UNDC** (Unified Neural Default Cloud) and utilizes 8 v100 GPUs for efficient JAX-based training [jax3d/projects/mobilenerf/stage1.py:55-57]().

## Pipeline Overview

The transition from a continuous volume to a discrete mesh is handled sequentially across three Python scripts: `stage1.py`, `stage2.py`, and `stage3.py` [jax3d/projects/mobilenerf/README.md:45-50]().

### Training Stage Data Flow

The following diagram illustrates the progression of data and model state through the three stages.

**MobileNeRF Training Data Flow**
```mermaid
graph TD
    subgraph "Stage 1: Continuous Training"
        S1_Data["Input Images/Poses"] --> S1_MLP["RadianceField MLP"]
        S1_MLP --> S1_Grid["point_grid & acc_grid"]
        S1_Grid --> S1_Weights["weights/shape_init.pkl"]
    end

    subgraph "Stage 2: Binarization"
        S1_Weights --> S2_Binarize["Binarization & Supersampling"]
        S2_Binarize --> S2_MLP["Refined RadianceField"]
        S2_MLP --> S2_Weights["weights/shape_binarize.pkl"]
    end

    subgraph "Stage 3: Extraction"
        S2_Weights --> S3_UNDC["UNDC Geometry Extraction"]
        S3_UNDC --> S3_Mesh["OBJ Mesh Generation"]
        S3_UNDC --> S3_Tex["Texture Atlas Generation"]
        S3_Mesh --> Final["obj_phone/ Output"]
        S3_Tex --> Final
    end

    style S1_Weights stroke-dasharray: 5 5
    style S2_Weights stroke-dasharray: 5 5
```
**Sources:** [jax3d/projects/mobilenerf/README.md:33-51](), [jax3d/projects/mobilenerf/stage1.py:58-63](), [jax3d/projects/mobilenerf/stage2.py:60-65]()

---

## Stage 1: Continuous Opacity and MLP Training

Stage 1 focuses on training a `RadianceField` MLP and establishing initial geometry through a `point_grid` and `acc_grid` [jax3d/projects/mobilenerf/stage1.py:16-57]().

*   **RadianceField MLP**: Implemented using `flax.linen`, this MLP maps 3D coordinates and view directions to opacity and color features [jax3d/projects/mobilenerf/stage1.py:45]().
*   **Scene Types**: Supports three configurations: `synthetic` (Blender), `forwardfacing` (LLFF), and `real360` (unbounded) [jax3d/projects/mobilenerf/stage1.py:16-28]().
*   **Initialization**: The system initializes a grid of points. The `acc_grid` (accumulation grid) is used to track occupied space and accelerate sampling [jax3d/projects/mobilenerf/stage1.py:59-63]().
*   **Duration**: Approximately 8 hours on 8 v100 GPUs [jax3d/projects/mobilenerf/README.md:57]().

**Sources:** [jax3d/projects/mobilenerf/stage1.py:16-63](), [jax3d/projects/mobilenerf/README.md:57]()

---

## Stage 2: Binarization and Supersampling

Stage 2 refines the continuous opacity from Stage 1 into binary transparency (0 or 1), which is required for standard rasterization [jax3d/projects/mobilenerf/stage2.py:31-32]().

*   **Binarization**: The training objective is modified to force the MLP's opacity output toward 0 or 1, minimizing the "semi-transparent" regions [jax3d/projects/mobilenerf/stage2.py:31]().
*   **Supersampling**: High-resolution refinement of the features to ensure that the resulting texture maps retain fine details [jax3d/projects/mobilenerf/stage2.py:31]().
*   **Duration**: Approximately 12-16 hours [jax3d/projects/mobilenerf/README.md:57]().

**Sources:** [jax3d/projects/mobilenerf/stage2.py:30-32](), [jax3d/projects/mobilenerf/README.md:57]()

---

## Stage 3: Mesh and Texture Extraction

The final stage extracts the actual geometry as an OBJ file and generates texture atlases that store the MLP features [jax3d/projects/mobilenerf/stage3.py:16-50]().

*   **UNDC Representation**: The Unified Neural Default Cloud representation is used to extract a surface mesh from the binarized grid [jax3d/projects/mobilenerf/README.md:35]().
*   **Unbounded Scenes**: For `real360` scenes, `stage3.py` extracts the center unit cube. To extract the full background, `stage3_with_box.py` is used [jax3d/projects/mobilenerf/README.md:54-55]().
*   **Output**: The resulting files are saved to the `obj_phone` directory, consisting of:
    1.  `mesh.obj`: The polygon mesh.
    2.  `texture_*.png`: PNG images containing the features used by the web viewer's fragment shader [jax3d/projects/mobilenerf/README.md:51-52]().
*   **Duration**: 1-3 hours [jax3d/projects/mobilenerf/README.md:57]().

**Sources:** [jax3d/projects/mobilenerf/stage3.py:16-63](), [jax3d/projects/mobilenerf/stage3_with_box.py:16-29](), [jax3d/projects/mobilenerf/README.md:51-57]()

---

## System Components and Code Entities

The following diagram maps the logical training stages to the specific code entities and file locations.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Code Logic"
        direction TB
        L1["Data Loading"]
        L2["MLP Definition"]
        L3["Optimization Loop"]
        L4["Mesh Export"]
    end

    subgraph "Implementation Entities"
        direction TB
        E1["load_blender / load_LLFF"]
        E2["flax.linen.Module"]
        E3["jax.jit(train_step)"]
        E4["write_floatpoint_image"]
    end

    subgraph "File Locations"
        direction TB
        F1["stage1.py:85 / stage1.py:216"]
        F2["stage1.py:45"]
        F3["stage1.py:54"]
        F4["stage1.py:64"]
    end

    L1 --- E1 --- F1
    L2 --- E2 --- F2
    L3 --- E3 --- F3
    L4 --- E4 --- F4
```
**Sources:** [jax3d/projects/mobilenerf/stage1.py:45-216](), [jax3d/projects/mobilenerf/stage1.py:54-64]()

### Scene Type Configuration
Training is configured via global variables at the top of each script:

| Parameter | Description | Supported Values |
| :--- | :--- | :--- |
| `scene_type` | Determines data loader and coordinate scaling | `synthetic`, `forwardfacing`, `real360` |
| `object_name` | The specific dataset subfolder | e.g., `chair`, `fern`, `bicycle` |
| `scene_dir` | Path to the downloaded dataset | `datasets/nerf_synthetic/chair` |

**Sources:** [jax3d/projects/mobilenerf/stage1.py:16-28](), [jax3d/projects/mobilenerf/README.md:37-43]()

---

# Page: MobileNeRF Web Viewer

# MobileNeRF Web Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/projects/mobilenerf/stage3.py](jax3d/projects/mobilenerf/stage3.py)
- [jax3d/projects/mobilenerf/stage3_with_box.py](jax3d/projects/mobilenerf/stage3_with_box.py)
- [jax3d/projects/mobilenerf/view_forwardfacing.html](jax3d/projects/mobilenerf/view_forwardfacing.html)
- [jax3d/projects/mobilenerf/view_synthetic.html](jax3d/projects/mobilenerf/view_synthetic.html)
- [jax3d/projects/mobilenerf/view_unbounded.html](jax3d/projects/mobilenerf/view_unbounded.html)

</details>



The MobileNeRF Web Viewer is a suite of HTML and JavaScript-based tools designed for real-time rendering of neural radiance fields on mobile devices and web browsers. By converting volumetric data into a mesh-based representation with associated textures, the viewer leverages standard graphics hardware via WebGL and the Three.js library.

## Viewer Architecture and Variants

MobileNeRF provides three specialized viewers tailored to different scene geometries. Each viewer implements a deferred rendering pipeline where geometry and features are first rendered to a G-Buffer, followed by a fragment shader pass that evaluates a small View-Dependence MLP.

| Viewer File | Scene Type | Characteristic |
| :--- | :--- | :--- |
| `view_synthetic.html` | Synthetic | Objects centered in a bounded volume (e.g., Blender dataset) [jax3d/projects/mobilenerf/view_synthetic.html:72](). |
| `view_forwardfacing.html` | Forward-Facing | Scenes with a dominant viewing direction (e.g., LLFF dataset) [jax3d/projects/mobilenerf/view_forwardfacing.html:216](). |
| `view_unbounded.html` | Unbounded/360 | Large-scale or outdoor scenes requiring coordinate warping [jax3d/projects/mobilenerf/view_unbounded.html:16](). |

### Data Flow: From Stage 3 to Browser

The viewer consumes the output of Stage 3 training, which exports the scene as a set of OBJ meshes and PNG textures containing feature vectors.

Title: MobileNeRF Export and Rendering Pipeline
```mermaid
graph TD
    subgraph "Stage 3 Export (Python/JAX)"
        S3["stage3.py"] --> OBJ["Scene Meshes (.obj)"]
        S3 --> TXT["Feature Textures (.png)"]
        S3 --> W["MLP Weights (json/bin)"]
    end

    subgraph "Web Viewer (Three.js/WebGL)"
        OBJ --> OL["OBJLoader"]
        TXT --> TL["TextureLoader"]
        W --> WT["createNetworkWeightTexture()"]
        
        OL --> G["G-Buffer Pass"]
        TL --> G
        
        G --> MLP["View-Dependence MLP (Shader)"]
        WT --> MLP
        MLP --> SC["Screen Output"]
    end
```
Sources: [jax3d/projects/mobilenerf/stage3.py:1-50](), [jax3d/projects/mobilenerf/view_synthetic.html:70-100]()

## Rendering Pipeline Implementation

The rendering process is split into two main phases: the **G-Buffer Pass** and the **MLP Evaluation Pass**.

### 1. G-Buffer Generation
The vertex shader `gbuffer-vert` transforms mesh positions and calculates the `rayDirection` from the camera to the vertex [jax3d/projects/mobilenerf/view_synthetic.html:9-28](). The fragment shader `gbuffer-frag` then writes the normalized ray direction and feature textures into multiple render targets (G-Buffer) [jax3d/projects/mobilenerf/view_synthetic.html:29-52]().

### 2. View-Dependence MLP
The core innovation is the `evaluateNetwork` function implemented directly in GLSL. It executes a small MLP (typically 3 layers) for every pixel on the screen [jax3d/projects/mobilenerf/view_synthetic.html:97-153]().

- **Inputs**: Feature vectors from textures (`f0`, `f1`) and the view direction (`viewdir`) [jax3d/projects/mobilenerf/view_synthetic.html:97]().
- **Weights**: Loaded as `DataTexture` objects via `createNetworkWeightTexture` [jax3d/projects/mobilenerf/view_synthetic.html:180-203]().
- **Activation**: Uses ReLU for hidden layers and Sigmoid for the final color output [jax3d/projects/mobilenerf/view_synthetic.html:127-149]().

Title: Shader-based MLP Execution
```mermaid
graph LR
    subgraph "Fragment Shader (evaluateNetwork)"
        V["View Direction"] --> L0["Layer 0 (weightsZero)"]
        F["Features (tDiffuse)"] --> L0
        L0 --> R1["ReLU"]
        R1 --> L1["Layer 1 (weightsOne)"]
        L1 --> R2["ReLU"]
        R2 --> L2["Layer 2 (weightsTwo)"]
        L2 --> S["Sigmoid"]
        S --> RGB["Final RGB Color"]
    end
```
Sources: [jax3d/projects/mobilenerf/view_synthetic.html:82-172](), [jax3d/projects/mobilenerf/view_synthetic.html:180-203]()

## Key Functions and Classes

### Weight Management
The function `createNetworkWeightTexture` converts the trained JAX weights into a `THREE.DataTexture` using `THREE.RedFormat` and `THREE.FloatType` [jax3d/projects/mobilenerf/view_synthetic.html:180-203](). This allows the shader to perform high-precision weight lookups using `texelFetch` [jax3d/projects/mobilenerf/view_synthetic.html:120]().

### Shader Generation
The `createViewDependenceFunctions` function dynamically generates GLSL code. It injects the MLP biases as compile-time constants (`BIAS_LIST_ZERO`, `BIAS_LIST_ONE`, etc.) into the shader string to optimize performance [jax3d/projects/mobilenerf/view_synthetic.html:215-225]().

## Output Format from Stage 3

The `stage3.py` script is responsible for generating the assets required by these viewers. It performs the following:

1.  **Mesh Extraction**: Uses the trained opacity field to extract polygon meshes [jax3d/projects/mobilenerf/stage3.py:16-18]().
2.  **Texture Baking**: Bakes the high-dimensional feature vectors into standard PNG files. Note that `diffuse0.a`, `diffuse1.a`, and `diffuse2.a` are often used to store additional feature components, with specific handling for mobile precision (e.g., "deal with iphone" range remapping) [jax3d/projects/mobilenerf/view_synthetic.html:163-166]().
3.  **Weight Export**: Serializes the `RadianceField` MLP weights into a format readable by the JavaScript `fetch` API.

Sources: [jax3d/projects/mobilenerf/stage3.py:1-60](), [jax3d/projects/mobilenerf/view_synthetic.html:158-171]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [jax3d/math/__init__.py](jax3d/math/__init__.py)
- [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py](jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py)
- [jax3d/projects/nesf/nerfstatic/losses/losses.py](jax3d/projects/nesf/nerfstatic/losses/losses.py)
- [jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py](jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py)
- [jax3d/projects/nesf/utils/testing.py](jax3d/projects/nesf/utils/testing.py)
- [jax3d/utils/dataclass_utils_test.py](jax3d/utils/dataclass_utils_test.py)
- [jax3d/utils/file_utils.py](jax3d/utils/file_utils.py)
- [jax3d/utils/file_utils_test.py](jax3d/utils/file_utils_test.py)
- [jax3d/utils/jax_utils_test.py](jax3d/utils/jax_utils_test.py)
- [jax3d/utils/py_utils_test.py](jax3d/utils/py_utils_test.py)
- [jax3d/utils/shape_utils_test.py](jax3d/utils/shape_utils_test.py)
- [jax3d/utils/shape_validation_test.py](jax3d/utils/shape_validation_test.py)
- [jax3d/utils/testing.py](jax3d/utils/testing.py)
- [jax3d/utils/tree_utils_test.py](jax3d/utils/tree_utils_test.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



The `jax3d` repository employs a robust testing strategy centered around `pytest` and `chex` to ensure the correctness of complex 3D mathematical operations, neural network architectures, and data pipelines. The infrastructure is designed to handle the unique challenges of JAX-based codebases, such as validating Pytree structures and ensuring deterministic behavior across distributed devices.

## Testing Configuration and Execution

The project uses `pytest` as its primary test runner. To manage the computational load of the test suite, execution is parallelized using `pytest-xdist`.

### CI/CD Integration
Tests are automatically triggered via GitHub Actions on every push and manual dispatch [`.github/workflows/test.yml`:1-7](). The CI environment is configured to:
*   Install dependencies for both the core library and specific projects like NeSF [`.github/workflows/test.yml`:51-52]().
*   Execute tests in parallel using the `-n auto` flag [`.github/workflows/test.yml`:60]().
*   Identify performance bottlenecks by logging the 10 longest-running tests via `--durations=10` [`.github/workflows/test.yml`:61]().

### Development Dependencies
Testing-specific requirements are managed in `requirements-dev.txt`, which includes `pytest`, `pytest-xdist`, and `pyink` for formatting [`requirements-dev.txt`:1-3]().

## The jax3d.testing Module

The `jax3d.utils.testing` module provides specialized assertion utilities built on top of `chex` and `numpy`. These utilities are essential for comparing JAX Pytrees and arrays that may contain non-numeric data (like strings).

| Function | Purpose |
| :--- | :--- |
| `assert_trees_all_close` | Asserts that two Pytrees are numerically close. Unlike standard JAX assertions, it handles `str` arrays by falling back to `np.testing.assert_equal` [`jax3d/utils/testing.py`:83-93](). |
| `assert_tree_all_equal_spec` | Validates that all corresponding arrays in multiple trees have matching `shape` and `dtype` [`jax3d/utils/testing.py`:50-58](). |
| `assert_tree_all` | A generic wrapper for `chex.assert_trees_all_equal_comparator` that provides automatic error messaging for custom comparator functions [`jax3d/utils/testing.py`:26-47](). |

### Infrastructure Overview
The following diagram illustrates the relationship between the CI environment, the test runner, and the specialized testing utilities.

**Testing System Architecture**
```mermaid
graph TD
    subgraph "CI_Environment"["CI Environment (GitHub Actions)"]
        workflow[".github/workflows/test.yml"]
    end

    subgraph "Test_Runner"["Test Runner"]
        pytest["pytest"]
        xdist["pytest-xdist (Parallel Exec)"]
    end

    subgraph "Testing_Utilities"["Testing Utilities"]
        j3d_test["jax3d.utils.testing"]
        chex["chex.assert_trees_all_equal_comparator"]
        np_test["np.testing.assert_allclose"]
        
        j3d_test --> chex
        j3d_test --> np_test
    end

    workflow --> pytest
    pytest --> xdist
    pytest --> j3d_test
```
Sources: [`.github/workflows/test.yml`:54-65](), [`jax3d/utils/testing.py`:15-93](), [`requirements-dev.txt`:1-3]()

## Organization and Patterns

Tests are organized alongside the source code, typically residing in `_test.py` files within the same directory as the module they validate.

### Project-Specific Testing
Each sub-project (e.g., NeSF) may implement its own testing utilities if specific logic is required. For instance, NeSF maintains a duplicate `assert_trees_all_close` in its own utility space to handle project-specific array types [`jax3d/projects/nesf/utils/testing.py`:84-93]().

### Common Test Patterns
*   **Parameterized Testing**: Extensive use of `pytest.mark.parametrize` to test functions across different input shapes and dtypes [`jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py`:31-32]().
*   **Determinism Checks**: Dataset tests often verify that iterators produce identical sequences when restored from a specific state [`jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py`:191-204]().
*   **Geometric Validation**: Math and camera utilities are validated against hardcoded expected values to ensure coordinate system consistency [`jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py`:39-55]().

**Entity Mapping: Test Logic to Code**
```mermaid
graph LR
    subgraph "Logic_Domain"["Logic Domain"]
        Shapes["Shape/Dtype Validation"]
        TreeComp["Pytree Comparison"]
        DataDet["Dataset Determinism"]
        Interp["Interpolation Correctness"]
    end

    subgraph "Code_Entity_Space"["Code Entity Space"]
        assert_spec["jax3d.testing.assert_tree_all_equal_spec"]
        assert_close["jax3d.testing.assert_trees_all_close"]
        ds_test["dataset_test.py:test_ds_iterator_deterministic"]
        grid_test["grid_interpolator_test.py:test_compute_corner_weights"]
    end

    Shapes --- assert_spec
    TreeComp --- assert_close
    DataDet --- ds_test
    Interp --- grid_test
```
Sources: [`jax3d/utils/testing.py`:50-58](), [`jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py`:191-204](), [`jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py`:63-80]()

## Unit and Integration Tests

The codebase distinguishes between granular unit tests for mathematical primitives and larger integration tests that validate the interaction between datasets, models, and training loops.

For details on specific test categories (such as volume rendering round-trips or model serialization), see [Unit and Integration Tests](#6.1).

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax3d/math/volume_rendering.py](jax3d/math/volume_rendering.py)
- [jax3d/math/volume_rendering_test.py](jax3d/math/volume_rendering_test.py)
- [jax3d/projects/generative/nerf/trainer_test.py](jax3d/projects/generative/nerf/trainer_test.py)
- [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py](jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py)
- [jax3d/projects/nesf/nerfstatic/integration_test/import_test.py](jax3d/projects/nesf/nerfstatic/integration_test/import_test.py)
- [jax3d/projects/nesf/nerfstatic/nerf/utils.py](jax3d/projects/nesf/nerfstatic/nerf/utils.py)
- [jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py](jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/stopwatch_utils.py](jax3d/projects/nesf/nerfstatic/utils/stopwatch_utils.py)
- [jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py)
- [jax3d/projects/nesf/utils/testing.py](jax3d/projects/nesf/utils/testing.py)
- [jax3d/projects/nesf/utils/tree_utils.py](jax3d/projects/nesf/utils/tree_utils.py)
- [jax3d/projects/nesf/utils/typing.py](jax3d/projects/nesf/utils/typing.py)
- [jax3d/utils/testing.py](jax3d/utils/testing.py)

</details>



This page details the testing patterns and infrastructure used across the `jax3d` codebase. The testing suite ensures mathematical correctness, data pipeline determinism, model serialization reliability, and cross-project integration stability.

## Core Testing Patterns

The repository employs several specialized test patterns to validate the complex interactions between JAX transformations, neural rendering math, and large-scale data loading.

### Shape and DType Validation
The `jax3d.projects.nesf.utils.typing` and `shape_validation` modules provide a meta-programming approach to validating JAX arrays. Instead of manual assertions, developers use `ArrayAliasMeta` to define expected shapes and types.

*   **Implementation**: The `ArrayAliasMeta` metaclass [jax3d/projects/nesf/utils/typing.py:67-130]() allows for syntax like `f32['h w c']`.
*   **Validation**: The `isinstance(array, f32['h w c'])` check triggers `shape_validation.assert_match_array_alias` [jax3d/projects/nesf/utils/typing.py:121-129]().
*   **Utility**: `assert_tree_all_equal_spec` in `jax3d.utils.testing` [jax3d/utils/testing.py:50-58]() compares entire Pytrees to ensure they share the same structure, shapes, and dtypes.

### Volume Rendering Round-Trip Tests
Tests for `jax3d/math/volume_rendering.py` verify that the volumetric integration logic correctly reconstructs known values.

*   **Deterministic Sampling**: Tests verify that `sample_1d_grid` produces perfectly uniform samples [jax3d/math/volume_rendering_test.py:90-111]().
*   **Stratified Sampling**: `test_sample_1d_random` validates that stratified samples conform to a uniform distribution within bins [jax3d/math/volume_rendering_test.py:59-87]().
*   **Ray/Point Consistency**: `test_sample_along_rays` ensures that world-space points generated from rays are consistent with their computed depths [jax3d/math/volume_rendering_test.py:133-179]().

### Dataset Determinism and Sharding
Given the distributed nature of training (TPU Pods), dataset tests ensure that shuffling and sharding behave identically across restarts and different host configurations.

*   **Shuffling**: `test_ds_iterator_deterministic` [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py:191-205]() validates that a dataset restored from a specific `DsState` produces the exact same sequence of examples as the original.
*   **Sharding**: `test_ds_iterator_ray_num_scenes_per_batch` [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py:131-166]() checks that rays are correctly sharded by `scene_id` across simulated devices.

### Model Serialization and Checkpointing
Tests in `serialization/` and `utils/train_utils_test.py` ensure that models can be saved and resumed without numerical drift.

*   **NerfSaver**: `test_nerf_saver_round_trip` [jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py:42-57]() verifies that `NerfState` (params, variables, and density grids) remains identical after a save/load cycle.
*   **TrainState**: `test_checkpoint_save_restore` [jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py:27-60]() validates the restoration of both the `flax.optim.Optimizer` state and the underlying dataset iterator state.

---

## Code-to-System Mapping: Test Utilities

The following diagram bridges the natural language concepts of testing to the specific code entities used to implement them.

**Testing Entity Relationship**
```mermaid
graph TD
    subgraph "Validation Logic"
        A["assert_trees_all_close"] -- "Uses" --> B["np.testing.assert_allclose"]
        C["assert_tree_all_equal_spec"] -- "Checks" --> D["Shape/DType"]
        E["ArrayAliasMeta"] -- "Implements" --> F["f32['h w c']"]
    end

    subgraph "Test Suites"
        G["volume_rendering_test.py"] -- "Tests" --> H["jax3d/math/"]
        I["dataset_test.py"] -- "Tests" --> J["jax3d/projects/nesf/nerfstatic/datasets/"]
        K["nerf_test.py (Serialization)"] -- "Tests" --> L["NerfSaver"]
    end

    B -.-> G
    F -.-> C
    L -.-> K
```
Sources: [jax3d/utils/testing.py:83-92](), [jax3d/projects/nesf/utils/typing.py:67-79](), [jax3d/math/volume_rendering_test.py:1-20](), [jax3d/projects/nesf/nerfstatic/serialization/nerf_test.py:29-57]().

---

## Data Flow: Integration Testing

The integration tests, particularly `import_test.py` and `trainer_test.py`, verify that disparate modules (Data, Model, Math) work together in a unified pipeline.

**Integration Test Data Flow**
```mermaid
graph LR
    subgraph "Setup Phase"
        A["gin.parse_config"] --> B["ExperimentConfig"]
        B --> C["BasicTrainer"]
    end

    subgraph "Execution Phase"
        D["RandomDataLoader"] -- "Yields" --> E["Batch Dict"]
        E -- "Inputs to" --> F["trainer.train()"]
        F -- "Calls" --> G["train_step"]
    end

    subgraph "Verification Phase"
        G -- "Produces" --> H["Checkpoint"]
        H -- "Loaded by" --> I["finetuner.load_checkpoint"]
        I -- "Asserts" --> J["Step Equality"]
    end
```
Sources: [jax3d/projects/generative/nerf/trainer_test.py:114-145](), [jax3d/projects/nesf/nerfstatic/integration_test/import_test.py:1-20]().

---

## Technical Details by Module

### jax3d.testing
The core testing utility module provides wrappers around `chex` and `numpy` to handle Pytrees and specific jax3d types.

| Function | Purpose | Key File |
| :--- | :--- | :--- |
| `assert_trees_all_close` | Compares two Pytrees of arrays; handles `str` arrays which standard `allclose` fails on. | [jax3d/utils/testing.py:83-92]() |
| `assert_tree_all_equal_spec` | Ensures two trees have identical structure, shapes, and dtypes. | [jax3d/utils/testing.py:50-58]() |
| `unzip` | Reverses a `jax.tree.map(zip, *trees)` operation for iterating over tree leaves. | [jax3d/projects/nesf/utils/tree_utils.py:71-91]() |

### NeSF Dataset Testing
Tests for the NeSF data pipeline focus on `ExampleType` branching (RAY vs IMAGE).

*   **IMAGE mode**: Validates that shuffling is deterministic and that `num_scenes_per_batch` does not interfere with image-level ray grouping [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py:72-113]().
*   **RAY mode**: Validates the sharding of tensors by `scene_id` and the final batch shape of `[num_devices, num_scenes, num_rays_per_scene, ...]` [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py:114-166]().

### Generative NeRF Trainer Testing
The `BasicTrainer` in `trainer_test.py` uses a `RandomDataLoader` to simulate the full training loop without requiring physical datasets.

*   **Config Injection**: Uses `gin` to bind `ExperimentConfig.trainer` to the test mock [jax3d/projects/generative/nerf/trainer_test.py:114-124]().
*   **Checkpoint Verification**: Explicitly checks that `finetuner.load_checkpoint` recovers the correct global step from the `pre_trained_checkpoint` directory [jax3d/projects/generative/nerf/trainer_test.py:135-145]().

Sources: [jax3d/utils/testing.py:1-98](), [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py:1-205](), [jax3d/projects/generative/nerf/trainer_test.py:1-149]().

---

# Page: Glossary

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