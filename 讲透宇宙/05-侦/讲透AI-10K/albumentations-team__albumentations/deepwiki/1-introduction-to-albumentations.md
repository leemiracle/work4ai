<!-- source: DeepWiki mcp.deepwiki.com · repo albumentations-team/albumentations · page 1 Introduction to Albumentations · fetched 2026-11-19 -->

# Introduction to Albumentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [albumentations/__init__.py](albumentations/__init__.py)
- [setup.py](setup.py)
- [tests/aug_definitions.py](tests/aug_definitions.py)

</details>



## Purpose and Scope

This page provides an introduction to the Albumentations library, covering its purpose, key features, installation, and basic usage. It includes important information about the library's maintenance status and migration path to AlbumentationsX. For detailed information about the core architecture and composition system, see [Core Architecture](#2). For comprehensive transform documentation, see [Transforms](#3).

## What is Albumentations?

Albumentations is a Python library for fast and flexible image augmentation in deep learning and computer vision workflows. It provides a unified, composable API for applying diverse transformations to images and their associated annotations (masks, bounding boxes, keypoints) while maintaining consistency across all data types.

The library is built on a layered architecture that separates high-level composition logic from low-level functional implementations, enabling both ease of use and performance optimization. It integrates seamlessly with modern deep learning frameworks, particularly PyTorch, and is widely adopted in industry and research.

**Sources:** [README.md:89-90](), [README.md:94-101]()

## ⚠️ Important: Library Maintenance Status

**This repository is no longer actively maintained.** The last update was in June 2025, and no further bug fixes, features, or compatibility updates will be provided for the original Albumentations library.

### Migration to AlbumentationsX

All active development has moved to **AlbumentationsX**, the successor library with dual licensing:

| License Type | Use Case | Restrictions |
|--------------|----------|--------------|
| **AGPL-3.0** | Free for AGPL-3.0 projects | Viral copyleft - incompatible with MIT/Apache/BSD licenses; requires open-sourcing your entire codebase |
| **Commercial** | Proprietary software and permissive open-source projects | Requires paid license |

### Your Options

#### Option 1: Continue Using Original Albumentations (MIT License)
- ✅ Forever free for all uses including commercial
- ✅ No licensing fees or restrictions
- ❌ No bug fixes (even critical bugs won't be addressed)
- ❌ No new features or performance improvements
- ❌ No Python/framework compatibility updates
- ❌ No official support

**Best for:** Stable projects that work with the current version and don't need updates.

#### Option 2: Migrate to AlbumentationsX
- ✅ Drop-in replacement with same API
- ✅ Active development and support
- ✅ Bug fixes and new features
- ⚠️ Must choose appropriate license for your use case

Migration is straightforward:
```bash
pip uninstall albumentations
pip install albumentationsx
```

No code changes are required - the import syntax and API remain identical.

**Sources:** [README.md:15-80]()

## Key Features

### Complete Computer Vision Support
Albumentations works with all major CV tasks defined in [README.md:96](). The library's transform type system ([albumentations/core/transforms_interface.py:1-200]()) distinguishes between:
- **ImageOnlyTransform**: Modifies pixel values without affecting spatial annotations
- **DualTransform**: Simultaneously transforms images and spatial targets (masks, bboxes, keypoints)
- **Transform3D**: Handles volumetric medical imaging data

### Rich Augmentation Library
The library provides 70+ production-ready augmentations organized into categories:
- **Pixel-level transforms** ([README.md:227-289]()): Color adjustments, blur, noise, weather effects
- **Spatial-level transforms** ([README.md:291-350]()): Geometric transformations, crops, flips, resizes
- **3D transforms** ([README.md:352-368]()): Volumetric operations for medical imaging

For detailed transform documentation, see [Transform Categories Overview](#3.1).

### Unified API for Multiple Data Types
A single pipeline handles heterogeneous data through the target system:

```mermaid
graph LR
    A["A.Compose Pipeline"] --> B["IMAGE"]
    A --> C["MASK"]
    A --> D["BBOXES"]
    A --> E["KEYPOINTS"]
    A --> F["VOLUME"]
    A --> G["MASK3D"]
    
    B --> H["apply()"]
    C --> I["apply_to_mask()"]
    D --> J["apply_to_bboxes()"]
    E --> K["apply_to_keypoints()"]
    F --> L["apply_to_volume()"]
    G --> M["apply_to_mask3d()"]
```

**Diagram: Target Dispatch System** - The composition system automatically routes each data type to the appropriate transform method.

**Sources:** [README.md:97](), [README.md:225-368]()

### Performance Optimized
Albumentations consistently outperforms other augmentation libraries through:
- Two-tiered architecture: High-level transform classes delegate to optimized functional implementations
- OpenCV-based operations for geometric transforms ([albumentations/augmentations/geometric/functional.py:1-500]())
- NumPy vectorization for pixel operations ([albumentations/augmentations/functional.py:1-800]())

Benchmark results ([README.md:388-471]()) show 1.1x to 16x speedups over competing libraries on common operations.

**Sources:** [README.md:99](), [README.md:388-471]()

## Supported Computer Vision Tasks

```mermaid
graph TB
    A["Computer Vision Tasks"]
    
    A --> B["Image Classification"]
    A --> C["Semantic Segmentation"]
    A --> D["Instance Segmentation"]
    A --> E["Object Detection"]
    A --> F["Keypoint Detection"]
    A --> G["Pose Estimation"]
    A --> H["Medical Imaging"]
    
    B --> I["DualTransform<br/>or ImageOnlyTransform"]
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> J["Transform3D<br/>for volumetric data"]
    
    I --> K["BboxParams<br/>for detection"]
    I --> L["KeypointParams<br/>for keypoints"]
    I --> M["Mask support<br/>for segmentation"]
```

**Diagram: Task Support Matrix** - Different CV tasks use different combinations of transform types and target processors.

The library supports all major computer vision tasks through its flexible target system:

| Task | Required Targets | Special Parameters | Example Transforms |
|------|------------------|-------------------|-------------------|
| Classification | `image` | None | `ImageOnlyTransform` for color/blur |
| Semantic Segmentation | `image`, `mask` | None | `DualTransform` for geometry |
| Object Detection | `image`, `bboxes` | `BboxParams` with format | `DualTransform` + bbox filtering |
| Keypoint Detection | `image`, `keypoints` | `KeypointParams` with format | `DualTransform` + keypoint transform |
| Instance Segmentation | `image`, `mask`, `bboxes` | `BboxParams` | Combined bbox and mask processing |
| Medical Imaging (3D) | `volume`, `mask3d` | None | `Transform3D` for volumetric ops |

For target processing details, see [Target Processing System](#2.3).

**Sources:** [README.md:96](), [README.md:195-198]()

## Architecture Overview

Albumentations uses a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Layer 1: User-Facing API"
        API["A.Compose<br/>A.OneOf, A.SomeOf"]
        TRANSFORMS["Transform Classes<br/>A.RandomCrop, A.HorizontalFlip, etc."]
    end
    
    subgraph "Layer 2: Core Framework"
        COMPOSITION["Composition Logic<br/>albumentations/core/composition.py<br/>BaseCompose, Compose"]
        INTERFACE["Transform Interface<br/>albumentations/core/transforms_interface.py<br/>BasicTransform, DualTransform"]
        SERIAL["Serialization<br/>albumentations/core/serialization.py<br/>to_dict, from_dict, save, load"]
    end
    
    subgraph "Layer 3: Transform Implementations"
        GEOMETRIC["Geometric Transforms<br/>albumentations/augmentations/geometric/"]
        PIXEL["Pixel Transforms<br/>albumentations/augmentations/"]
        DROPOUT["Dropout Transforms<br/>albumentations/augmentations/dropout/"]
    end
    
    subgraph "Layer 4: Functional Layer"
        FGEOMETRIC["fgeometric.py<br/>Pure geometric functions"]
        FPIXEL["functional.py<br/>Pure pixel functions"]
        FBLUR["fblur.py<br/>Blur operations"]
    end
    
    subgraph "Layer 5: Target Processing"
        BBOX["BboxProcessor<br/>albumentations/core/bbox_utils.py<br/>Format conversion, filtering"]
        KEYPOINT["KeypointProcessor<br/>albumentations/core/keypoints_utils.py<br/>Coordinate transformation"]
    end
    
    API --> COMPOSITION
    TRANSFORMS --> INTERFACE
    COMPOSITION --> INTERFACE
    INTERFACE --> SERIAL
    
    TRANSFORMS --> GEOMETRIC
    TRANSFORMS --> PIXEL
    TRANSFORMS --> DROPOUT
    
    GEOMETRIC --> FGEOMETRIC
    PIXEL --> FPIXEL
    PIXEL --> FBLUR
    DROPOUT --> FPIXEL
    
    COMPOSITION --> BBOX
    COMPOSITION --> KEYPOINT
```

**Diagram: Albumentations Layered Architecture** - Five distinct layers provide separation between user API, framework logic, transform implementations, functional operations, and target processing.

### Key Architectural Principles

1. **Separation of Concerns**: Transform classes ([albumentations/core/transforms_interface.py:50-400]()) define high-level behavior while functional modules ([albumentations/augmentations/geometric/functional.py:1-500]()) implement low-level operations.

2. **Composition Over Inheritance**: The `Compose` class ([albumentations/core/composition.py:100-300]()) chains transforms without requiring deep inheritance hierarchies.

3. **Target Dispatch System**: Each transform declares supported targets via the `_targets` attribute and maps data keys to methods via `_key2func` ([albumentations/core/transforms_interface.py:150-180]()).

4. **Format Normalization**: All bounding box formats (COCO, Pascal VOC, YOLO) are converted to a normalized internal format ([albumentations/core/bbox_utils.py:50-200]()) during preprocessing.

For detailed architectural documentation, see [Core Architecture](#2).

**Sources:** [albumentations/core/composition.py:1-500](), [albumentations/core/transforms_interface.py:1-400]()

## Installation

### Requirements

- Python 3.9 or higher ([README.md:155]())
- NumPy >= 1.24.4
- OpenCV >= 4.9.0.80
- PyYAML
- SciPy >= 1.10.0
- Pydantic >= 2.9.2
- albucore == 0.0.28

### Basic Installation

Install from PyPI:
```bash
pip install -U albumentations
```

### OpenCV Selection Logic

The installation process ([setup.py:32-54]()) intelligently detects existing OpenCV installations to prevent version conflicts:

```mermaid
graph TD
    A["setup.py installation"] --> B{"cv2 already<br/>installed?"}
    B -->|Yes| C["Detect package<br/>opencv-python<br/>opencv-contrib-python<br/>opencv-*-headless"]
    B -->|No| D["Install<br/>opencv-python-headless"]
    C --> E["Use detected<br/>package version"]
    E --> F["Add to<br/>INSTALL_REQUIRES"]
    D --> F
```

**Diagram: OpenCV Package Selection** - The setup.py script prevents conflicts by detecting and preserving existing OpenCV installations.

The library checks for OpenCV variants in order of preference:
1. `opencv-python` (standard with GUI support)
2. `opencv-contrib-python` (extra modules)
3. `opencv-contrib-python-headless` (extra modules, no GUI)
4. `opencv-python-headless` (default for new installs)

### Alternative Installation Methods

See the [official documentation](https://albumentations.ai/docs/1-introduction/installation/) for conda and development installation options.

**Sources:** [README.md:153-161](), [setup.py:1-60]()

## Quick Start

### Basic Usage Example

The following example demonstrates the core workflow from [README.md:167-187]():

```python
import albumentations as A
import cv2

# Declare an augmentation pipeline
transform = A.Compose([
    A.RandomCrop(width=256, height=256),
    A.HorizontalFlip(p=0.5),
    A.RandomBrightnessContrast(p=0.2),
])

# Read an image with OpenCV and convert it to RGB
image = cv2.imread("image.jpg")
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# Augment an image
transformed = transform(image=image)
transformed_image = transformed["image"]
```

### How It Works

```mermaid
sequenceDiagram
    participant User
    participant ACompose["A.Compose<br/>(composition.py)"]
    participant Transform["Transform Class<br/>(transforms_interface.py)"]
    participant Functional["Functional Layer<br/>(functional.py)"]
    
    User->>ACompose: "transform(image=img)"
    ACompose->>ACompose: "Check probability p"
    ACompose->>Transform: "get_params_dependent_on_data()"
    Transform-->>ACompose: "Random parameters"
    ACompose->>Transform: "apply(image, **params)"
    Transform->>Functional: "Call functional operation"
    Functional-->>Transform: "Transformed array"
    Transform-->>ACompose: "Transformed image"
    ACompose-->>User: "{'image': transformed_image}"
```

**Diagram: Single Transform Execution Flow** - Each transform in the pipeline follows this execution pattern.

### Pipeline Components

1. **A.Compose** ([albumentations/core/composition.py:100-150]()): The composition container that sequences transforms and manages data flow.

2. **Transform Classes** ([albumentations/augmentations/geometric/transforms.py:50-100](), [albumentations/augmentations/transforms.py:50-100]()): High-level transform definitions that specify parameters and call functional implementations.

3. **Probability Control**: Each transform accepts a `p` parameter ([albumentations/core/transforms_interface.py:80-100]()) controlling application probability.

4. **Return Format**: Transforms return a dictionary with keys matching input data types ([albumentations/core/composition.py:250-280]()).

### Working with Multiple Targets

For pipelines involving bounding boxes or keypoints:

```python
transform = A.Compose([
    A.RandomCrop(width=256, height=256),
    A.HorizontalFlip(p=0.5),
], bbox_params=A.BboxParams(format='coco'))

transformed = transform(
    image=image,
    bboxes=bboxes,
    category_ids=category_ids
)
```

The `BboxParams` class ([albumentations/core/bbox_utils.py:300-350]()) handles format conversion and validation. See [Target Processing System](#2.3) for details.

**Sources:** [README.md:167-187](), [albumentations/__init__.py:1-29]()

## Package Structure

The library is organized into logical modules imported through [albumentations/__init__.py:1-29]():

| Module | Purpose | Key Exports |
|--------|---------|-------------|
| `albumentations.core.composition` | Pipeline composition | `Compose`, `OneOf`, `SomeOf`, `Sequential` |
| `albumentations.core.transforms_interface` | Transform base classes | `BasicTransform`, `DualTransform`, `ImageOnlyTransform` |
| `albumentations.core.serialization` | Save/load pipelines | `save()`, `load()`, `to_dict()`, `from_dict()` |
| `albumentations.augmentations` | Transform implementations | 70+ transform classes |
| `albumentations.pytorch` | PyTorch integration | `ToTensorV2`, `ToTensor3D` |

All public APIs are re-exported at the top level, enabling the standard import pattern:
```python
import albumentations as A
```

**Sources:** [albumentations/__init__.py:18-24]()

## Version Management

Version information is dynamically retrieved using `importlib.metadata` ([albumentations/__init__.py:1-11]()):

```python
try:
    _metadata = metadata("albumentations")
    __version__ = _metadata["Version"]
except Exception:
    __version__ = "unknown"
```

The library performs automatic update checks on import ([albumentations/__init__.py:26-28]()) unless disabled by setting the `NO_ALBUMENTATIONS_UPDATE` environment variable to `"true"` or `"1"`.

**Sources:** [albumentations/__init__.py:1-29]()

## Next Steps

### For New Users
- **Learn about image augmentation fundamentals**: See the [introduction articles](https://albumentations.ai/docs/#learning-path) about why augmentation matters
- **Explore available transforms**: Visit the [online demo](https://explore.albumentations.ai/) to experiment with different augmentations
- **Understand the transform taxonomy**: See [Transform Categories Overview](#3.1)

### For Task-Specific Usage
- **Object detection**: See [Target Processing System](#2.3) for bbox handling
- **Segmentation**: Learn about mask processing in [Geometric Transforms](#3.3)
- **Keypoint detection**: See keypoint format conversions in [Target Processing System](#2.3)
- **Medical imaging**: See [3D Transforms](#3.6) for volumetric data

### For Advanced Users
- **Pipeline composition strategies**: See [Composition System](#2.1)
- **Custom transform development**: See [Transform Interface](#2.2)
- **Serialization and replay**: See [Serialization](#5)

### For Contributors
- **Development setup**: See [Development Setup](#6.1)
- **Testing practices**: See [Testing Framework](#6.2)
- **Code quality standards**: See [Code Quality and Tools](#6.3)

**Sources:** [README.md:189-202]()

---

