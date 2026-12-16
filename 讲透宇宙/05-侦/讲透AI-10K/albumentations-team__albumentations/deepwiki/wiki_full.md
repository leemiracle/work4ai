# Page: Introduction to Albumentations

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/core/composition.py](albumentations/core/composition.py)
- [albumentations/core/transforms_interface.py](albumentations/core/transforms_interface.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document describes the fundamental architectural components that power the Albumentations framework, including the transform class hierarchy, composition system, target type system, and pipeline execution flow. For specific transform implementations, see [Transforms](#3). For target processing details (bounding boxes and keypoints), see [Target Processing System](#2.3).

## Transform Base Classes

The transform interface defines a hierarchy of abstract base classes that all transforms inherit from. These classes establish the contract for how transforms operate on different data types.

```mermaid
graph TB
    BasicTransform["BasicTransform<br/>albumentations/core/transforms_interface.py:49"]
    DualTransform["DualTransform<br/>transforms_interface.py:545"]
    ImageOnlyTransform["ImageOnlyTransform<br/>transforms_interface.py:756"]
    Transform3D["Transform3D<br/>transforms_interface.py:935"]
    NoOp["NoOp<br/>transforms_interface.py:777"]
    
    BasicTransform --> DualTransform
    BasicTransform --> ImageOnlyTransform
    DualTransform --> Transform3D
    DualTransform --> NoOp
    
    BasicTransform -->|"_targets: tuple[Targets, ...]"| Targets["Target Type System"]
    BasicTransform -->|"_key2func: dict"| Dispatch["Target Dispatch"]
    BasicTransform -->|"p: float"| Probability["Probability Control"]
    BasicTransform -->|"random_generator: np.random.Generator"| Random["Random State"]
    
    DualTransform -->|"targets property"| DualTargets["image, mask, bboxes,<br/>keypoints, volume,<br/>mask3d, images, masks,<br/>volumes, masks3d"]
    ImageOnlyTransform -->|"targets property"| ImageTargets["image, images,<br/>volume, volumes"]
    Transform3D -->|"targets property"| VolumeTargets["volume, volumes,<br/>mask3d, masks3d,<br/>keypoints"]
    
    style BasicTransform fill:#f0e1ff
    style DualTransform fill:#e1f5ff
    style ImageOnlyTransform fill:#ffe1e1
    style Transform3D fill:#e1ffe1
```

**Sources:** [albumentations/core/transforms_interface.py:49-977]()

### BasicTransform

`BasicTransform` is the root class for all transforms. It provides core functionality for probability-based application, parameter generation, serialization, and target dispatching.

**Key attributes:**
- `p: float` - Probability of applying the transform (default: 0.5)
- `_targets: tuple[Targets, ...] | Targets` - Declares which target types this transform supports
- `_key2func: dict[str, Callable]` - Maps target keys (e.g., "image", "mask") to processing methods
- `random_generator: np.random.Generator` - NumPy random state
- `py_random: random.Random` - Python random state
- `params: dict[str, Any]` - Stores parameters used in the last application

**Key methods:**
- `__call__(**kwargs)` - Main entry point that checks probability and applies transform
- `apply(img, **params)` - Abstract method for image transformation (must be implemented by subclasses)
- `get_params()` - Returns random parameters independent of input data
- `get_params_dependent_on_data(params, data)` - Returns parameters that depend on input data
- `should_apply(force_apply)` - Determines whether to apply based on probability

**Sources:** [albumentations/core/transforms_interface.py:49-543]()

### DualTransform

`DualTransform` extends `BasicTransform` for transforms that modify both images and their spatial annotations (masks, bounding boxes, keypoints). All geometric transforms inherit from this class.

**Target processing methods:**
- `apply(img, **params)` - Transform image
- `apply_to_mask(mask, **params)` - Transform mask (defaults to `apply`)
- `apply_to_masks(masks, **params)` - Transform multiple masks
- `apply_to_bboxes(bboxes, **params)` - Transform bounding boxes
- `apply_to_keypoints(keypoints, **params)` - Transform keypoints
- `apply_to_volume(volume, **params)` - Transform 3D volume
- `apply_to_mask3d(mask3d, **params)` - Transform 3D mask

**Sources:** [albumentations/core/transforms_interface.py:545-754]()

### ImageOnlyTransform

`ImageOnlyTransform` is for pixel-level transforms that only modify image content without affecting spatial annotations. Examples include color adjustments, blur, noise, and normalization.

**Declared targets:** `(Targets.IMAGE, Targets.VOLUME)`

When an `ImageOnlyTransform` is applied to data containing masks, bboxes, or keypoints, those annotations pass through unchanged.

**Sources:** [albumentations/core/transforms_interface.py:756-774]()

### Transform3D

`Transform3D` extends `DualTransform` for volumetric data transformations. It operates on 4D arrays with shape `(D, H, W)` or `(D, H, W, C)`.

**Key methods:**
- `apply_to_volume(volume, **params)` - Must be implemented by subclasses
- `apply_to_volumes(volumes, **params)` - Batched volume processing
- `apply_to_mask3d(mask3d, **params)` - 3D mask processing (delegates to `apply_to_volume`)

**Sources:** [albumentations/core/transforms_interface.py:935-976]()

## Target Type System and Dispatch

Transforms declare which data types they can process using the `_targets` attribute and implement a dispatch mechanism via `_key2func` to route data to appropriate methods.

```mermaid
graph TB
    subgraph "Target Type Declaration"
        Targets["Targets Enum<br/>type_definitions.py"]
        IMAGE["IMAGE"]
        MASK["MASK"]
        BBOXES["BBOXES"]
        KEYPOINTS["KEYPOINTS"]
        VOLUME["VOLUME"]
        MASK3D["MASK3D"]
        
        Targets --> IMAGE
        Targets --> MASK
        Targets --> BBOXES
        Targets --> KEYPOINTS
        Targets --> VOLUME
        Targets --> MASK3D
    end
    
    subgraph "Transform Declaration"
        Transform["BasicTransform"]
        TransformTargets["_targets = (Targets.IMAGE, Targets.MASK)"]
        Transform --> TransformTargets
    end
    
    subgraph "Dispatch Mechanism"
        SetKeys["_set_keys()<br/>transforms_interface.py:433"]
        AvailableKeys["_available_keys: set[str]<br/>{'image', 'mask'}"]
        Key2Func["_key2func: dict<br/>{'image': self.apply,<br/> 'mask': self.apply_to_mask}"]
        TargetsProperty["targets property<br/>returns dict[str, Callable]"]
        
        SetKeys --> AvailableKeys
        SetKeys --> Key2Func
        TargetsProperty --> Key2Func
    end
    
    subgraph "Runtime Application"
        CallMethod["__call__(**kwargs)"]
        ApplyWithParams["apply_with_params(params, **kwargs)<br/>transforms_interface.py:299"]
        
        CallMethod --> ApplyWithParams
        ApplyWithParams -->|"for key in kwargs"| CheckKey["if key in _key2func"]
        CheckKey -->|"yes"| ExecuteFunc["target_function(data, **params)"]
        CheckKey -->|"no"| PassThrough["res[key] = data"]
    end
    
    TransformTargets -.->|"used by"| SetKeys
    Key2Func -.->|"used by"| ApplyWithParams
    
    style Targets fill:#f0e1ff
    style Transform fill:#e1f5ff
    style ApplyWithParams fill:#ffe1e1
```

**Sources:** [albumentations/core/transforms_interface.py:433-443](), [albumentations/core/transforms_interface.py:299-314](), [albumentations/core/type_definitions.py]()

### Target Dispatch Flow

1. **Declaration Phase** (class definition):
   - Transform sets `_targets = (Targets.IMAGE, Targets.MASK, ...)`
   - `targets` property returns `{"image": self.apply, "mask": self.apply_to_mask, ...}`

2. **Initialization Phase** (`__init__`):
   - `_set_keys()` is called [transforms_interface.py:433-443]()
   - Populates `_available_keys` set from `_targets` enum values
   - Populates `_key2func` dict mapping keys to target methods

3. **Execution Phase** (`__call__`):
   - `apply_with_params(params, **kwargs)` iterates over input data [transforms_interface.py:299-314]()
   - For each key in kwargs, checks `if key in self._key2func`
   - If found, calls corresponding function: `target_function(arg, **params)`
   - If not found, passes data through unchanged

### Additional Targets

Transforms support dynamic target registration via `add_targets()` method:

```python
transform.add_targets({"image2": "image", "mask2": "mask"})
```

This adds new keys to `_key2func` that map to existing target methods, allowing multiple images/masks to be processed identically.

**Sources:** [albumentations/core/transforms_interface.py:450-470]()

## Composition System

The composition system allows multiple transforms to be chained together with various strategies. All composition classes inherit from `BaseCompose`.

```mermaid
graph TB
    BaseCompose["BaseCompose<br/>composition.py:75"]
    Compose["Compose<br/>composition.py:609"]
    OneOf["OneOf<br/>composition.py:1327"]
    SomeOf["SomeOf<br/>composition.py:1371"]
    Sequential["Sequential<br/>composition.py:1580"]
    RandomOrder["RandomOrder<br/>composition.py:1506"]
    ReplayCompose["ReplayCompose<br/>composition.py:1638"]
    OneOrOther["OneOrOther<br/>composition.py:1758"]
    SelectiveChannelTransform["SelectiveChannelTransform<br/>composition.py:1801"]
    
    BaseCompose --> Compose
    BaseCompose --> OneOf
    BaseCompose --> SomeOf
    BaseCompose --> Sequential
    SomeOf --> RandomOrder
    Compose --> ReplayCompose
    BaseCompose --> OneOrOther
    BaseCompose --> SelectiveChannelTransform
    
    BaseCompose -->|"transforms: list"| TransformsList["List of transforms"]
    BaseCompose -->|"p: float"| ComposeProbability["Overall probability"]
    BaseCompose -->|"operators"| Operators["+, -, __radd__<br/>composition.py:456-538"]
    
    Compose -->|"bbox_params"| BboxParams["BboxParams<br/>bbox_utils.py"]
    Compose -->|"keypoint_params"| KeypointParams["KeypointParams<br/>keypoints_utils.py"]
    Compose -->|"processors"| Processors["dict[str, DataProcessor]"]
    Compose -->|"is_check_shapes"| ShapeCheck["Shape validation"]
    Compose -->|"strict"| StrictMode["Parameter validation"]
    
    OneOf -->|"transforms_ps"| Weights["Normalized weights"]
    SomeOf -->|"n: int"| NSamples["Number to select"]
    SomeOf -->|"replace: bool"| Replacement["With/without replacement"]
    
    style BaseCompose fill:#f0e1ff
    style Compose fill:#e1f5ff
    style OneOf fill:#ffe1e1
    style SomeOf fill:#e1ffe1
```

**Sources:** [albumentations/core/composition.py:75-2473]()

### BaseCompose

`BaseCompose` provides the foundation for all composition classes with:

**Key attributes:**
- `transforms: list[TransformType]` - Sequence of transforms to apply
- `p: float` - Probability of applying this composition
- `_additional_targets: dict[str, str]` - Maps custom target names to standard types
- `processors: dict[str, BboxProcessor | KeypointsProcessor]` - Target-specific processors
- `random_generator: np.random.Generator` - NumPy random state
- `py_random: random.Random` - Python random state

**Key methods:**
- `__call__(**data)` - Abstract method implemented by subclasses
- `set_random_seed(seed)` - Sets random state from seed
- `set_random_state(generator, py_random)` - Sets random state from generators
- `add_targets(additional_targets)` - Registers additional target mappings
- `check_data_post_transform(data)` - Filters invalid targets after each transform

**Pipeline modification operators:**
- `compose + transform` - Appends transform(s) to the end [composition.py:456-473]()
- `transform + compose` - Prepends transform(s) to the beginning [composition.py:475-492]()
- `compose - TransformClass` - Removes first matching transform by class [composition.py:494-538]()

**Sources:** [albumentations/core/composition.py:75-607]()

### Compose

`Compose` is the primary composition class for sequential transform application. It adds preprocessing, postprocessing, and validation capabilities.

**Constructor parameters:**
```python
Compose(
    transforms: list[BasicTransform | BaseCompose],
    bbox_params: BboxParams | None = None,
    keypoint_params: KeypointParams | None = None,
    additional_targets: dict[str, str] | None = None,
    p: float = 1.0,
    is_check_shapes: bool = True,
    strict: bool = False,
    mask_interpolation: int | None = None,
    seed: int | None = None,
    save_applied_params: bool = False,
)
```

**Execution flow:**
1. **Worker seed synchronization** - `_check_worker_seed()` ensures reproducibility in DataLoader workers [composition.py:869-904]()
2. **Probability check** - `force_apply or self.py_random.random() < self.p` [composition.py:856]()
3. **Preprocessing** - `preprocess(data)` [composition.py:947-980]()
   - Shape validation (if `is_check_shapes=True`)
   - Strict mode validation (if `strict=True`)
   - Processor preprocessing (BboxProcessor, KeypointsProcessor)
   - Convert lists to numpy arrays
4. **Transform loop** - Applies each transform sequentially [composition.py:862-866]()
   - Track applied params (if `save_applied_params=True`)
   - Check data validity after each transform (if `check_each_transform=True`)
5. **Postprocessing** - `postprocess(data)` [composition.py:1040-1061]()
   - Processor postprocessing
   - Convert arrays back to lists (if input was list)

**Sources:** [albumentations/core/composition.py:609-1325]()

### OneOf

`OneOf` selects exactly one transform from the list and applies it. Transform selection is weighted by individual transform probabilities normalized to sum to 1.

**Selection logic:**
```python
# Transform probabilities are normalized
transforms_ps = [t.p for t in transforms]
s = sum(transforms_ps)
self.transforms_ps = [t / s for t in transforms_ps]

# Select one transform using normalized weights
idx = self.random_generator.choice(len(transforms), p=self.transforms_ps)
selected_transform = transforms[idx]
selected_transform(force_apply=True, **data)
```

**Sources:** [albumentations/core/composition.py:1327-1369]()

### SomeOf

`SomeOf` selects exactly `n` transforms uniformly at random and applies them in order. Each selected transform is applied based on its individual probability `p`.

**Key parameters:**
- `n: int` - Number of transforms to select
- `replace: bool` - Whether to sample with replacement (default: False)
- `p: float` - Probability of applying this SomeOf composition

**Selection logic:**
```python
# Select n indices uniformly (ignoring individual transform probabilities)
indices = self.random_generator.choice(
    len(self.transforms),
    size=self.n,
    replace=self.replace
)

# Apply each selected transform respecting its own probability p
for i in indices:
    t = self.transforms[i]
    data = t(**data)  # t.p determines if it actually applies
```

**Sources:** [albumentations/core/composition.py:1371-1504]()

### Sequential

`Sequential` applies all transforms in order with overall probability `p`. When applied, all transforms are executed sequentially.

**Sources:** [albumentations/core/composition.py:1580-1636]()

### RandomOrder

`RandomOrder` extends `SomeOf` by shuffling the selected transforms before application.

**Sources:** [albumentations/core/composition.py:1506-1578]()

## Random State Management

Albumentations uses independent random state management to ensure reproducibility and proper behavior in multi-worker data loading scenarios.

```mermaid
graph TB
    subgraph "Seed Initialization"
        UserSeed["User provides seed<br/>Compose(..., seed=137)"]
        BaseSeed["_base_seed = seed<br/>composition.py:713"]
        GetEffectiveSeed["_get_effective_seed(seed)<br/>composition.py:579-606"]
        WorkerInfo["torch.utils.data.get_worker_info()"]
        TorchSeed["torch.initial_seed()"]
        EffectiveSeed["effective_seed = (base + torch_seed) % 2^32"]
        
        UserSeed --> BaseSeed
        BaseSeed --> GetEffectiveSeed
        GetEffectiveSeed --> WorkerInfo
        WorkerInfo -->|"if worker"| TorchSeed
        TorchSeed --> EffectiveSeed
        WorkerInfo -->|"if not worker"| ReturnBase["return base_seed"]
    end
    
    subgraph "Random State Creation"
        CreateNumpyRNG["random_generator =<br/>np.random.default_rng(effective_seed)"]
        CreatePyRandom["py_random =<br/>random.Random(effective_seed)"]
        
        EffectiveSeed --> CreateNumpyRNG
        EffectiveSeed --> CreatePyRandom
    end
    
    subgraph "State Propagation"
        SetRandomState["set_random_state(generator, py_random)<br/>composition.py:169-187"]
        PropagateToTransforms["for t in transforms:<br/>    t.set_random_state(...)"]
        
        CreateNumpyRNG --> SetRandomState
        CreatePyRandom --> SetRandomState
        SetRandomState --> PropagateToTransforms
    end
    
    subgraph "Worker Synchronization"
        CheckWorkerSeed["_check_worker_seed()<br/>composition.py:869-904"]
        LastTorchSeed["_last_torch_seed: int | None"]
        CurrentTorchSeed["current_torch_seed =<br/>torch.initial_seed()"]
        NeedsUpdate["if current != last"]
        RecalculateSeed["effective_seed =<br/>_get_effective_seed(_base_seed)"]
        UpdateState["Update random_generator<br/>and py_random"]
        
        CheckWorkerSeed --> LastTorchSeed
        CheckWorkerSeed --> CurrentTorchSeed
        CurrentTorchSeed --> NeedsUpdate
        NeedsUpdate -->|"yes"| RecalculateSeed
        RecalculateSeed --> UpdateState
        UpdateState --> PropagateToTransforms
    end
    
    style UserSeed fill:#f0e1ff
    style CheckWorkerSeed fill:#e1f5ff
    style SetRandomState fill:#ffe1e1
```

**Sources:** [albumentations/core/composition.py:169-207](), [albumentations/core/composition.py:579-606](), [albumentations/core/composition.py:869-904](), [albumentations/core/composition.py:921-946]()

### Seed vs Random State

Albumentations provides two methods for setting randomness:

1. **`set_random_seed(seed: int | None)`** - Creates new random generators from a seed
   - Used at initialization: `Compose(..., seed=137)`
   - Calls `np.random.default_rng(seed)` and `random.Random(seed)`
   - Propagates seed to all transforms recursively

2. **`set_random_state(random_generator, py_random)`** - Sets random generators directly
   - Used for sharing random state between transforms
   - Propagates the exact generator instances to child transforms
   - Allows fine-grained control over randomness

**Sources:** [albumentations/core/composition.py:169-207](), [albumentations/core/transforms_interface.py:140-164]()

### Worker-Aware Seeding

When using PyTorch's `DataLoader` with `num_workers > 0`, each worker process is forked with the same initial random state. To ensure different workers produce different augmentations, Albumentations implements worker-aware seeding:

1. **Store base seed** - `_base_seed` is stored separately from the effective seed [composition.py:713]()

2. **Calculate effective seed** - In worker context, combine base seed with worker-specific torch seed:
   ```python
   torch_seed = torch.initial_seed() % (2**32)
   effective_seed = (base_seed + torch_seed) % (2**32)
   ```
   [composition.py:579-606]()

3. **Synchronization check** - On each `__call__`, check if worker state changed:
   - Store `_last_torch_seed` after synchronization [composition.py:889]()
   - Compare with current `torch.initial_seed()` [composition.py:882]()
   - Recalculate effective seed if changed [composition.py:890]()
   - Update random generators and propagate to transforms [composition.py:893-902]()

4. **Pickle handling** - After unpickling (e.g., when workers are respawned), reset sync state:
   ```python
   self._last_torch_seed = None  # Force resync on next call
   ```
   [composition.py:906-919]()

**Sources:** [albumentations/core/composition.py:579-606](), [albumentations/core/composition.py:869-904](), [albumentations/core/composition.py:906-919]()

## Transform Lifecycle and Parameter Flow

Understanding the complete lifecycle of a transform from instantiation to application is crucial for creating custom transforms or debugging behavior.

```mermaid
sequenceDiagram
    participant User
    participant Compose
    participant Transform as "BasicTransform"
    participant Apply as "apply() method"
    
    Note over User,Apply: INITIALIZATION PHASE
    User->>Transform: __init__(p=0.5, param1=value1)
    Transform->>Transform: Store parameters as attributes
    Transform->>Transform: _set_keys() - populate _key2func
    Transform->>Transform: set_random_seed(None)
    Transform->>Transform: Create random_generator, py_random
    
    Note over User,Apply: COMPOSITION PHASE
    User->>Compose: Compose([transform], seed=137)
    Compose->>Compose: _base_seed = 137
    Compose->>Compose: effective_seed = _get_effective_seed(137)
    Compose->>Compose: Create random_generator, py_random
    Compose->>Transform: set_random_state(generator, py_random)
    Transform->>Transform: self.random_generator = generator
    Transform->>Transform: self.py_random = py_random
    
    Note over User,Apply: EXECUTION PHASE - First Call
    User->>Compose: __call__(image=img, mask=mask)
    Compose->>Compose: _check_worker_seed() - sync if needed
    Compose->>Compose: Check p probability
    Compose->>Compose: preprocess(data)
    Compose->>Transform: __call__(image=img, mask=mask)
    Transform->>Transform: self.params = {} - reset
    Transform->>Transform: should_apply(force_apply=False)
    Transform->>Transform: Check self.py_random.random() < self.p
    alt Transform should apply
        Transform->>Transform: get_params()
        Note over Transform: Returns random parameters<br/>e.g., {"angle": 45}
        Transform->>Transform: update_transform_params(params, data)
        Note over Transform: Adds shape, interpolation, fill
        Transform->>Transform: get_params_dependent_on_data(params, data)
        Note over Transform: Can inspect data to generate params
        Transform->>Transform: self.params = final_params
        Transform->>Transform: apply_with_params(params, image=img, mask=mask)
        loop For each key in kwargs
            Transform->>Transform: Check if key in _key2func
            alt Key is in _key2func
                Transform->>Apply: target_function(data, **params)
                Apply-->>Transform: transformed_data
            else Key not in _key2func
                Transform->>Transform: Pass through unchanged
            end
        end
        Transform-->>Compose: {"image": transformed_img, "mask": transformed_mask}
    else Transform should not apply
        Transform-->>Compose: {"image": img, "mask": mask}
    end
    Compose->>Compose: check_data_post_transform(data)
    Compose->>Compose: postprocess(data)
    Compose-->>User: {"image": final_img, "mask": final_mask}
    
    Note over User,Apply: PARAMETER RETRIEVAL
    User->>Transform: get_applied_params()
    Transform-->>User: self.params - parameters from last call
```

**Sources:** [albumentations/core/transforms_interface.py:92-275](), [albumentations/core/composition.py:830-867]()

### Parameter Generation Methods

Transforms use three methods to generate parameters, called in sequence:

1. **`get_params() -> dict`** - Returns random parameters independent of input data
   - Called first during transform application
   - Example: `{"angle": random.uniform(-45, 45)}`
   - Default implementation returns `{}` [transforms_interface.py:377-379]()

2. **`update_transform_params(params, data) -> dict`** - Adds shape and transform-specific params
   - Extracts shape from `data["image"]` or `data["volume"]`
   - Adds `interpolation`, `fill`, `fill_mask` if defined
   - Returns updated params dict [transforms_interface.py:381-413]()

3. **`get_params_dependent_on_data(params, data) -> dict`** - Returns parameters that depend on input
   - Called after `get_params()` and `update_transform_params()`
   - Can inspect data to generate parameters (e.g., crop position based on mask content)
   - Default implementation returns params unchanged [transforms_interface.py:415-417]()

**Final parameter dict** contains all three merged together and is stored in `self.params`.

**Sources:** [albumentations/core/transforms_interface.py:229-273](), [albumentations/core/transforms_interface.py:377-417]()

## Strict Mode and Validation

Albumentations provides multiple levels of validation to catch errors early and ensure data consistency.

### Strict Mode

The `strict` parameter enables parameter validation at initialization and runtime:

**Transform-level strict mode:**
```python
# Raises ValueError immediately if invalid_param is not valid
transform = A.Blur(strict=True, blur_limit=3, invalid_param=123)
```

When `strict=False` (default), invalid parameters generate warnings instead of errors [transforms_interface.py:114-138]()

**Compose-level strict mode:**
```python
compose = A.Compose([...], strict=True)
```

Enables three validations:
1. **Parameter validation** - Checks all transforms for invalid arguments [composition.py:787-802]()
2. **Key validation** - Ensures all input keys are known/expected [composition.py:981-991]()
3. **Shape validation** - Validates data shapes (also controlled by `is_check_shapes`)

**Sources:** [albumentations/core/composition.py:698-760](), [albumentations/core/composition.py:787-802](), [albumentations/core/transforms_interface.py:104-138]()

### Shape Validation

Controlled by `is_check_shapes` parameter (default: `True`):

```python
compose = A.Compose([...], is_check_shapes=True)
```

**Validation logic** [composition.py:950-972]():
1. Extract shapes from all data items
2. Group by type:
   - 2D data: `(H, W)` from images, masks
   - 3D data: `(D, H, W)` from volumes, mask3d
3. Check consistency:
   - All 2D shapes must match: `shapes.count(shapes[0]) == len(shapes)`
   - All 3D shapes must match: `volume_shapes.count(volume_shapes[0]) == len(volume_shapes)`
4. Raise `ValueError` if inconsistent

**Sources:** [albumentations/core/composition.py:950-972](), [albumentations/core/composition.py:1177-1184](), [albumentations/core/composition.py:1266-1276]()

### Bounding Box and Keypoint Validation

Processors validate targets during preprocessing and postprocessing:

**BboxProcessor validation** (see [Target Processing System](#2.3)):
- Format conversion correctness
- Coordinate ranges `[0, 1]`
- `x_max > x_min` and `y_max > y_min`
- Filtering by `min_area`, `min_visibility`, `min_width`, `min_height`, `max_aspect_ratio`

**KeypointsProcessor validation:**
- Format conversion correctness
- Coordinate ranges within image bounds
- Removal of out-of-bounds keypoints

**Sources:** [albumentations/core/bbox_utils.py](), [albumentations/core/keypoints_utils.py]()

### check_each_transform

When `check_each_transform=True` in `BboxParams` or `KeypointParams`, targets are validated and filtered after every transform instead of only at the end:

```python
bbox_params = A.BboxParams(format='pascal_voc', check_each_transform=True)
compose = A.Compose([
    A.RandomCrop(100, 100),  # Bboxes filtered here
    A.HorizontalFlip(),       # Bboxes filtered here
], bbox_params=bbox_params)
```

This prevents invalid targets from propagating through the pipeline, which is important for operations that can make targets invalid (crops, rotations).

**Implementation:**
1. `Compose.__init__` creates tuple of processors with `check_each_transform=True` [composition.py:757-759]()
2. After each transform, `check_data_post_transform()` is called [composition.py:865]()
3. Processor's `filter()` method removes invalid targets [composition.py:393-413]()

**Sources:** [albumentations/core/composition.py:393-413](), [albumentations/core/composition.py:757-759](), [albumentations/core/composition.py:865]()

## Applied Parameters Tracking

When `save_applied_params=True`, Compose tracks which transforms were applied and with what parameters:

```python
compose = A.Compose([
    A.HorizontalFlip(p=0.5),
    A.Blur(p=0.5),
], save_applied_params=True)

result = compose(image=image)
print(result['applied_transforms'])
# [('HorizontalFlip', {'shape': (100, 100, 3)}),
#  ('Blur', {'shape': (100, 100, 3), 'ksize': 5})]
```

**Implementation:**
1. Initialize tracking list in top-level Compose [composition.py:853-854]()
2. After each transform, call `_track_transform_params()` [composition.py:864]()
3. Append `(transform_name, params_copy)` to `data['applied_transforms']` [composition.py:164-167]()

**Sources:** [albumentations/core/composition.py:164-167](), [albumentations/core/composition.py:853-854](), [albumentations/core/composition.py:864]()

## Operator-Based Pipeline Modification

Compose and all composition classes support mathematical operators for dynamic pipeline modification:

```python
# Create base pipeline
base = A.Compose([A.HorizontalFlip(p=1.0)])

# Add transforms to end
extended = base + A.Blur(p=0.5)
extended = base + [A.Blur(), A.Rotate()]

# Add transforms to beginning  
prepended = A.Resize(256, 256) + base

# Remove transforms by class
reduced = base - A.HorizontalFlip
```

**Implementation:**

1. **`__add__(other)`** - Append transform(s) [composition.py:456-473]()
   ```python
   new_transforms = [*self.transforms, *other_list]
   return self._create_new_instance(new_transforms)
   ```

2. **`__radd__(other)`** - Prepend transform(s) [composition.py:475-492]()
   ```python
   new_transforms = [*other_list, *self.transforms]
   return self._create_new_instance(new_transforms)
   ```

3. **`__sub__(other)`** - Remove first matching transform by class [composition.py:494-538]()
   ```python
   for i, transform in enumerate(transforms):
       if type(transform) is other:
           new_transforms.pop(i)
           return self._create_new_instance(new_transforms)
   ```

**Key properties:**
- All operations return new instances without modifying originals
- Validation ensures only `BasicTransform` instances are added [composition.py:415-429]()
- `_create_new_instance()` preserves all parameters (bbox_params, seed, etc.) [composition.py:540-561]()
- Random state is copied to new instance [composition.py:558-559]()
- Each composition subclass overrides `_get_init_params()` to specify which parameters to preserve [composition.py:563-577]()

**Sources:** [albumentations/core/composition.py:415-577]()

## Data Flow Through Compose Pipeline

```mermaid
graph TB
    subgraph "Input"
        UserData["User data<br/>image, mask, bboxes, keypoints"]
    end
    
    subgraph "Compose.__call__()"
        WorkerSync["_check_worker_seed()<br/>Sync worker state<br/>composition.py:869"]
        CheckP["Check probability<br/>random() < self.p<br/>composition.py:856"]
        
        UserData --> WorkerSync
        WorkerSync --> CheckP
    end
    
    subgraph "preprocess(data)"
        ShapeCheck["Shape validation<br/>if is_check_shapes<br/>composition.py:950-972"]
        StrictCheck["Strict validation<br/>if strict<br/>composition.py:975-976"]
        ProcessorPre["Processor preprocessing<br/>BboxProcessor.preprocess()<br/>KeypointsProcessor.preprocess()<br/>composition.py:997-1005"]
        ArrayConversion["Convert lists to arrays<br/>images, masks<br/>composition.py:1007-1038"]
        
        CheckP -->|"if p satisfied"| ShapeCheck
        ShapeCheck --> StrictCheck
        StrictCheck --> ProcessorPre
        ProcessorPre --> ArrayConversion
    end
    
    subgraph "Transform Loop"
        Transform1["Transform 1<br/>__call__(**data)"]
        TrackParams1["_track_transform_params()<br/>if save_applied_params<br/>composition.py:864"]
        CheckData1["check_data_post_transform()<br/>if check_each_transform<br/>composition.py:865"]
        
        Transform2["Transform 2<br/>__call__(**data)"]
        TrackParams2["_track_transform_params()"]
        CheckData2["check_data_post_transform()"]
        
        ArrayConversion --> Transform1
        Transform1 --> TrackParams1
        TrackParams1 --> CheckData1
        CheckData1 --> Transform2
        Transform2 --> TrackParams2
        TrackParams2 --> CheckData2
    end
    
    subgraph "postprocess(data)"
        ProcessorPost["Processor postprocessing<br/>BboxProcessor.postprocess()<br/>KeypointsProcessor.postprocess()<br/>composition.py:1050-1052"]
        ListConversion["Convert arrays to lists<br/>if input was list<br/>composition.py:1055-1059"]
        
        CheckData2 --> ProcessorPost
        ProcessorPost --> ListConversion
    end
    
    subgraph "Output"
        Result["Transformed data<br/>image, mask, bboxes, keypoints<br/>+ applied_transforms (optional)"]
        ListConversion --> Result
    end
    
    CheckP -->|"if p not satisfied"| Result
    
    style WorkerSync fill:#f0e1ff
    style ProcessorPre fill:#e1f5ff
    style Transform1 fill:#ffe1e1
    style ProcessorPost fill:#e1ffe1
```

**Sources:** [albumentations/core/composition.py:830-867](), [albumentations/core/composition.py:947-1061]()

---

# Page: Composition System

# Composition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/core/composition.py](albumentations/core/composition.py)
- [albumentations/core/transforms_interface.py](albumentations/core/transforms_interface.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The Composition System is the core architecture in Albumentations that enables users to combine multiple transforms into flexible augmentation pipelines. This system provides various ways to organize and apply transforms with features like random selection, sequential application, probability control, and data validation.

Sources: [albumentations/core/composition.py:1-14]()

## Overview

The Composition System serves as the orchestration layer that connects individual transforms and manages data flow through the augmentation pipeline. It provides classes that control how and when transforms are applied to input data.

```mermaid
graph TD
    User["User Application"] --> Compose["Compose Pipeline"]
    
    subgraph "Composition Classes"
        Compose --> |"Sequential\napplication"| Transform["Transforms"]
        Compose --> |"Configure"| Processors["Data Processors"]
        
        OneOf["OneOf"] --> |"Select one\nrandomly"| Transform
        SomeOf["SomeOf"] --> |"Select n\nrandomly"| Transform
        Sequential["Sequential"] --> |"Apply in\norder"| Transform
        RandomOrder["RandomOrder"] --> |"Random\nsubset & order"| Transform
    end
    
    subgraph "Transform Types"
        Transform --> DualTransform["DualTransform"]
        Transform --> ImageOnlyTransform["ImageOnlyTransform"]
    end
    
    subgraph "Data Types"
        DualTransform --> |"Apply to"| Images["Images"]
        DualTransform --> |"Apply to"| Masks["Masks"]
        DualTransform --> |"Apply to"| BBoxes["BBoxes"]
        DualTransform --> |"Apply to"| Keypoints["Keypoints"]
        ImageOnlyTransform --> |"Apply to"| Images
    end
    
    Processors --> BBoxProcessor["BBoxProcessor"]
    Processors --> KeypointsProcessor["KeypointsProcessor"]
    
    BBoxProcessor --> BBoxes
    KeypointsProcessor --> Keypoints
```

Sources: 
- [albumentations/core/composition.py:33-45]()
- [albumentations/core/composition.py:74-207]()

## Core Composition Classes

The Composition System is built around several key classes that provide different strategies for combining transforms.

### BaseCompose

`BaseCompose` is the foundation class for all composition types. It provides basic functionality for managing transforms, including common methods like:
- Handling random states
- Managing additional targets
- Setting processors for data types
- Setting interpolation methods
- Supporting serialization

```mermaid
classDiagram
    class BaseCompose {
        +transforms: list
        +p: float
        +processors: dict
        +_additional_targets: dict
        +set_random_seed(seed)
        +set_mask_interpolation(mask_interpolation)
        +__call__(*args, **data)
        +check_data_post_transform(data)
    }
    
    BaseCompose <|-- Compose
    BaseCompose <|-- OneOf
    BaseCompose <|-- SomeOf
    BaseCompose <|-- RandomOrder
    BaseCompose <|-- Sequential
    
    class Compose {
        +bbox_params: BboxParams
        +keypoint_params: KeypointParams
        +is_check_shapes: bool
        +preprocess(data)
        +postprocess(data)
    }
    
    class OneOf {
        +transforms_ps: list
    }
    
    class SomeOf {
        +n: int
        +replace: bool
        +_get_idx()
    }
    
    class RandomOrder {
        +_get_idx()
    }
    
    class Sequential {
    }
```

Sources:
- [albumentations/core/composition.py:74-207]()
- [albumentations/core/composition.py:386-947]()

### Compose

`Compose` is the primary composition class used to create sequential transform pipelines. It applies transforms one after another, with each transform receiving the output of the previous one.

Key features of `Compose`:
- Data validation and shape checking
- Support for bounding box and keypoint transformations
- Additional target mapping (applying the same transform to different inputs)
- Pre-processing and post-processing of data

Example usage:
```python
transform = Compose([
    HorizontalFlip(p=0.5),
    RandomBrightnessContrast(p=0.3),
    Resize(height=256, width=256)
], bbox_params=BboxParams('pascal_voc'))
```

Sources:
- [albumentations/core/composition.py:386-724]()

### OneOf

`OneOf` selects exactly one transform from a list of transforms, with selection probability weighted by the individual transform probabilities.

Example usage:
```python
transform = OneOf([
    HorizontalFlip(p=0.3),  # 30% weight
    VerticalFlip(p=0.7),    # 70% weight
], p=0.5)  # 50% chance to apply selected transform
```

Sources:
- [albumentations/core/composition.py:949-990]()

### SomeOf

`SomeOf` selects exactly `n` transforms from a list and applies them sequentially, respecting each transform's individual probability.

Example usage:
```python
transform = SomeOf([
    HorizontalFlip(p=0.5),
    VerticalFlip(p=0.5),
    RandomBrightnessContrast(p=1.0),
    Blur(p=0.8)
], n=2, p=1.0)  # Always select 2 transforms
```

Sources:
- [albumentations/core/composition.py:993-1100]()

### RandomOrder

`RandomOrder` selects `n` transforms like `SomeOf` but applies them in a random order instead of the original order.

Example usage:
```python
transform = RandomOrder([
    HorizontalFlip(p=1.0),
    RandomBrightnessContrast(p=1.0),
    Blur(p=1.0)
], n=2, p=0.5)  # 50% chance to apply 2 transforms in random order
```

Sources:
- [albumentations/core/composition.py:1103-1146]()

### Sequential

`Sequential` applies transforms in the order they are specified, similar to `Compose` but designed to be used within other composition types.

Example usage:
```python
transform = Compose([
    Sequential([
        HorizontalFlip(p=1.0),
        RandomBrightnessContrast(p=1.0)
    ], p=0.5),  # 50% chance to apply this sequence
    Blur(p=0.3)
])
```

Sources:
- [albumentations/core/composition.py:1147-1200]() (Note: This is an approximate reference as Sequential was not fully visible in the provided files)

## Transform Selection and Probability Handling

The Composition System provides flexible ways to control which transforms are applied and with what probability.

```mermaid
graph TD
    subgraph "Probability Flow"
        Input["Input Data"] --> ComposeP{"Compose\np=0.8"}
        
        ComposeP -->|"p < random()\nSkip"| NoChange["No Change\nReturn Original"]
        ComposeP -->|"p >= random()\nApply"| Pipeline["Transform Pipeline"]
        
        Pipeline --> T1{"Transform 1\np=0.5"}
        T1 -->|"p < random()\nSkip"| T2
        T1 -->|"p >= random()\nApply"| Apply1["Apply\nTransform 1"] --> T2
        
        T2{"Transform 2\np=1.0"} -->|"Always Apply"| Apply2["Apply\nTransform 2"] --> OneOfBlock
        
        OneOfBlock{"OneOf\np=0.7"} -->|"p < random()\nSkip"| Output
        OneOfBlock -->|"p >= random()\nApply"| Selection["Select One Transform\nBased on Weights"]
        
        Selection --> T3{"Transform 3\np=0.3\nweight=30%"}
        Selection --> T4{"Transform 4\np=0.7\nweight=70%"}
        
        T3 -->|"Selected & p >= random()"| Apply3["Apply\nTransform 3"] --> Output
        T4 -->|"Selected & p >= random()"| Apply4["Apply\nTransform 4"] --> Output
        
        Output["Output Data"]
    end
```

Key concepts in probability handling:

1. **Composition Probability**: Each composition has a probability `p` that determines whether the entire block is applied.
2. **Transform Probability**: Individual transforms also have a probability `p` that controls whether they're applied when selected.
3. **Weighted Selection**: In `OneOf`, transform probabilities are normalized and used as weights for random selection.
4. **Uniform Selection**: In `SomeOf` and `RandomOrder`, transforms are selected with equal probability regardless of their individual `p` values.

Sources:
- [albumentations/core/composition.py:949-990]() (OneOf)
- [albumentations/core/composition.py:993-1100]() (SomeOf)
- [albumentations/core/composition.py:1103-1146]() (RandomOrder)
- [albumentations/core/transforms_interface.py:283-297]() (should_apply method)

## Data Flow and Processing Stages

The `Compose` class manages the flow of data through the transform pipeline with distinct processing stages:

```mermaid
flowchart TD
    Input["Input Data"] --> ComposeCheck{"Compose\np Check"}
    ComposeCheck -->|"Skip"| Output
    ComposeCheck -->|"Apply"| Preprocess["Preprocess"]
    
    Preprocess --> |"Shape Validation"| ValidateShapes{"Validate\nShapes"}
    Preprocess --> |"Array Conversion"| ConvertArrays["Convert Lists\nto Arrays"]
    Preprocess --> |"Process Initial\nBBoxes/Keypoints"| ProcessData["Process\nSpecial Data"]
    
    ValidateShapes --> FirstTransform
    ConvertArrays --> FirstTransform
    ProcessData --> FirstTransform
    
    FirstTransform["Apply\nFirst Transform"] --> |"Transform Outputs"| CheckTransform["Check Data\nAfter Transform"]
    CheckTransform --> NextTransform["Apply\nNext Transform"]
    NextTransform --> |"Loop until\nall transforms\napplied"| CheckTransform
    
    CheckTransform -->|"All transforms\napplied"| Postprocess["Postprocess"]
    
    Postprocess --> |"Process Final\nBBoxes/Keypoints"| FinalProcess["Process\nSpecial Data"]
    Postprocess --> |"Convert Arrays\nBack to Lists"| ConvertBack["Convert Arrays\nto Lists"]
    
    FinalProcess --> Output["Output Data"]
    ConvertBack --> Output
```

The key stages in data processing are:

1. **Preprocess**: Prepares input data before applying transforms
   - Validates shapes of images, masks, etc.
   - Converts lists to numpy arrays for efficient processing
   - Initializes processors for special data types (bboxes, keypoints)

2. **Transform Application**: Applies each transform sequentially
   - Checks data after each transform for validity
   - Handles probability decisions for each transform
   - Tracks applied parameters when requested

3. **Postprocess**: Finalizes data after all transforms
   - Processes final bounding box and keypoint data
   - Converts arrays back to lists if necessary
   - Returns the transformed data dictionary

Sources:
- [albumentations/core/composition.py:576-614]() (main `__call__` method)
- [albumentations/core/composition.py:616-705]() (preprocess)
- [albumentations/core/composition.py:706-724]() (postprocess)

## Special Data Types and Processors

The Composition System includes specialized handling for different data types:

### Bounding Boxes

Bounding boxes (bboxes) require special handling during transformations to ensure they remain aligned with the image content:

- Configured through `BboxParams` which specifies format (pascal_voc, albumentations, coco, yolo)
- Processed by `BboxProcessor` which handles format conversions and validations
- Checked for validity after geometric transformations

Example:
```python
transform = Compose(
    [HorizontalFlip(p=0.5), RandomCrop(height=200, width=200)],
    bbox_params=BboxParams(format='pascal_voc', label_fields=['class_labels'])
)
```

### Keypoints

Keypoints (landmarks, points of interest) are also specially handled:

- Configured through `KeypointParams` which specifies format (xy, yx, xya, xys, etc.)
- Processed by `KeypointsProcessor` which ensures proper transformation
- Can have associated labels through label fields

Example:
```python
transform = Compose(
    [HorizontalFlip(p=0.5), RandomRotate90()],
    keypoint_params=KeypointParams(format='xy', label_fields=['class_labels'])
)
```

### 3D Data (Volumes)

The system supports volumetric (3D) data through:

- Special handling in transform application for volumes and 3D masks
- Proper preprocessing and postprocessing of 3D arrays
- Support for both single volumes and batches of volumes

Sources:
- [albumentations/core/composition.py:453-491]() (bbox and keypoint initialization)
- [albumentations/core/composition.py:647-675]() (processor handling in preprocess)
- [albumentations/core/transforms_interface.py:541-927]() (DualTransform and Transform3D)

## Additional Features

### Strict Mode

The Composition System provides a strict mode for enhanced validation:

- Validates that all input keys are known/expected
- Ensures no transforms have invalid arguments
- Raises errors instead of warnings for invalid configurations

Example:
```python
transform = Compose([
    HorizontalFlip(p=0.5),
    Resize(height=256, width=256)
], strict=True)
```

Sources:
- [albumentations/core/composition.py:516-548]()

### Random Seed Control

The system provides control over random number generation for reproducibility:

- Each composition has its own internal random state
- Seeds can be set to achieve reproducible results
- Random states are propagated to all child transforms

Example:
```python
transform = Compose([
    HorizontalFlip(p=0.5),
    RandomRotate90(),
], seed=42)  # Fixed seed for reproducibility
```

Sources:
- [albumentations/core/composition.py:143-177]()
- [albumentations/core/transforms_interface.py:140-164]()

### Transform Parameter Tracking

The system can track which transforms were applied and what parameters were used:

- Useful for debugging and analysis
- Records transform names and parameters in the output dictionary
- Controlled by the `save_applied_params` flag

Example:
```python
transform = Compose([
    HorizontalFlip(p=0.5),
    RandomBrightnessContrast(p=0.3),
], save_applied_params=True)

result = transform(image=image)
# result contains 'applied_transforms' with list of applied transforms and parameters
```

Sources:
- [albumentations/core/composition.py:138-141]()
- [albumentations/core/composition.py:600-601]()

## Best Practices

### Efficient Pipeline Construction

1. **Order matters**: Put expensive transforms later in the pipeline
   ```python
   # Good: cheap operation first
   transform = Compose([
       HorizontalFlip(p=0.5),  # Cheap
       Blur(p=0.3)             # More expensive
   ])
   ```

2. **Use OneOf for mutually exclusive transforms**
   ```python
   # Instead of multiple transforms with low probability
   transform = Compose([
       OneOf([
           HorizontalFlip(p=1.0),
           VerticalFlip(p=1.0),
           RandomRotate90(p=1.0)
       ], p=0.5)
   ])
   ```

3. **Group related transforms in Sequential blocks**
   ```python
   transform = Compose([
       Sequential([
           RandomCrop(height=200, width=200),
           Resize(height=256, width=256)
       ], p=0.5),
       HorizontalFlip(p=0.5)
   ])
   ```

4. **Use SomeOf for controlled variety**
   ```python
   # Apply exactly 2 color transforms
   transform = Compose([
       SomeOf([
           RandomBrightnessContrast(p=1.0),
           HueSaturationValue(p=1.0),
           RGBShift(p=1.0),
           ChannelShuffle(p=1.0)
       ], n=2, p=0.7)
   ])
   ```

5. **Set appropriate probabilities**
   ```python
   # High-level composition controls the overall probability
   # Individual transforms can have p=1.0 when in OneOf or SomeOf
   transform = Compose([
       OneOf([
           HorizontalFlip(p=1.0),  # Always apply if selected
           VerticalFlip(p=1.0)     # Always apply if selected  
       ], p=0.5)                   # 50% chance to apply one of these
   ])
   ```

Sources:
- [albumentations/core/composition.py:949-1146]()
- [tests/test_core.py:77-113]()

## Common Patterns and Examples

### Basic Sequential Pipeline

```python
transform = Compose([
    Resize(height=256, width=256, p=1.0),
    HorizontalFlip(p=0.5),
    RandomBrightnessContrast(p=0.3),
])
```

### Pipeline with Bounding Boxes

```python
transform = Compose([
    RandomSizedBBoxSafeCrop(height=256, width=256, p=0.5),
    HorizontalFlip(p=0.5),
    RandomBrightnessContrast(p=0.3),
], bbox_params=BboxParams(format='pascal_voc', label_fields=['class_labels']))
```

### Complex Nested Pipeline

```python
transform = Compose([
    OneOf([
        Sequential([
            RandomCrop(height=200, width=200),
            Resize(height=256, width=256)
        ], p=1.0),
        RandomResizedCrop(height=256, width=256, p=1.0)
    ], p=0.7),
    OneOf([
        HorizontalFlip(p=1.0),
        VerticalFlip(p=1.0),
        RandomRotate90(p=1.0)
    ], p=0.5),
    SomeOf([
        Blur(p=1.0),
        GaussNoise(p=1.0),
        RandomBrightnessContrast(p=1.0)
    ], n=2, p=0.3)
])
```

Sources:
- [tests/test_serialization.py:345-378]()
- [tests/test_serialization.py:470-497]()

---

# Page: Transform Interface

# Transform Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/core/composition.py](albumentations/core/composition.py)
- [albumentations/core/transforms_interface.py](albumentations/core/transforms_interface.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_transforms.py](tests/test_transforms.py)

</details>



## Purpose and Scope

This document explains the transform interface layer that defines the base classes and contracts for all image augmentation transforms in Albumentations. It covers the class hierarchy (`BasicTransform`, `DualTransform`, `ImageOnlyTransform`, `Transform3D`), the transform execution lifecycle, the target declaration system, and parameter validation mechanisms.

For information about how transforms are composed into pipelines, see [Composition System](#2.1). For details on how bounding boxes and keypoints are processed, see [Target Processing System](#2.3).

## Transform Class Hierarchy

### Overview

All transforms in Albumentations inherit from one of four base classes, each designed for specific augmentation scenarios:

| Class | Purpose | Supported Targets | Use Case |
|-------|---------|-------------------|----------|
| `BasicTransform` | Abstract base class | Varies by subclass | Foundation for all transforms |
| `ImageOnlyTransform` | Pixel-level transforms | IMAGE, VOLUME | Color adjustments, noise, blur - spatial information unchanged |
| `DualTransform` | Spatial transforms | IMAGE, MASK, BBOX, KEYPOINTS, VOLUME, MASK3D | Geometric operations that affect both images and annotations |
| `Transform3D` | Volumetric transforms | VOLUME, MASK3D, KEYPOINTS | 3D medical imaging and video data |

**Sources:** [albumentations/core/transforms_interface.py:49-976]()

### Class Hierarchy Diagram

```mermaid
graph TB
    BasicTransform["BasicTransform<br/>(abstract base)<br/>transforms_interface.py:49"]
    
    ImageOnlyTransform["ImageOnlyTransform<br/>transforms_interface.py:756"]
    DualTransform["DualTransform<br/>transforms_interface.py:545"]
    NoOp["NoOp<br/>transforms_interface.py:777"]
    
    Transform3D["Transform3D<br/>transforms_interface.py:935"]
    
    PixelTransforms["Pixel-Level Transforms<br/>• Blur<br/>• ColorJitter<br/>• GaussNoise<br/>• RandomBrightnessContrast"]
    
    SpatialTransforms["Spatial Transforms<br/>• HorizontalFlip<br/>• Rotate<br/>• Affine<br/>• Crop"]
    
    VolumeTransforms["3D Transforms<br/>• CenterCrop3D<br/>• RandomCrop3D<br/>• CoarseDropout3D"]
    
    BasicTransform --> ImageOnlyTransform
    BasicTransform --> DualTransform
    BasicTransform --> NoOp
    
    DualTransform --> Transform3D
    
    ImageOnlyTransform -.implements.-> PixelTransforms
    DualTransform -.implements.-> SpatialTransforms
    Transform3D -.implements.-> VolumeTransforms
    
    style BasicTransform fill:#f9f9f9,stroke:#333,stroke-width:3px
    style ImageOnlyTransform fill:#e8f4f8,stroke:#333,stroke-width:2px
    style DualTransform fill:#fef5e7,stroke:#333,stroke-width:2px
    style Transform3D fill:#e8f8f5,stroke:#333,stroke-width:2px
```

**Sources:** [albumentations/core/transforms_interface.py:49-976]()

### BasicTransform

The foundation class that implements core functionality shared by all transforms.

**Key Attributes:**
- `_targets`: Tuple of `Targets` enum values declaring supported target types
- `_available_keys`: Set of string keys for available targets (e.g., `{"image", "mask"}`)
- `_key2func`: Dictionary mapping target keys to their processing methods
- `p`: Probability of applying the transform (0.0 to 1.0)
- `random_generator`: NumPy random generator for reproducible randomness
- `py_random`: Python random generator
- `params`: Dictionary storing parameters from last application

**Core Responsibilities:**
1. Target declaration and key management
2. Probability-based execution control
3. Random state management
4. Parameter generation and storage
5. Serialization support
6. Strict mode parameter validation

**Sources:** [albumentations/core/transforms_interface.py:49-543]()

### ImageOnlyTransform

Specialized for transforms that modify only pixel values without affecting spatial layout. Masks, bounding boxes, and keypoints pass through unchanged.

**Target Declaration:**
```python
_targets = (Targets.IMAGE, Targets.VOLUME)
```

**Targets Mapping:**
- `image` → `apply()`
- `images` → `apply_to_images()`
- `volume` → `apply_to_volume()`
- `volumes` → `apply_to_volumes()`

**Example Use Cases:**
- Color space transformations (HSV, RGB shifts)
- Blur operations (Gaussian, Motion, Glass)
- Noise addition (Gaussian, ISO, Multiplicative)
- Brightness/contrast adjustments
- Weather effects (rain, snow, fog)

**Sources:** [albumentations/core/transforms_interface.py:756-774]()

### DualTransform

Designed for transforms that modify both images and their spatial annotations. Ensures consistency between transformed images and their corresponding masks, bounding boxes, and keypoints.

**Target Declaration:**
All targets implicitly supported (IMAGE, MASK, BBOX, KEYPOINTS, VOLUME, MASK3D)

**Required Method Implementations:**
- `apply(img, **params)` - Transform image
- `apply_to_mask(mask, **params)` - Transform mask (default: calls `apply()`)
- `apply_to_bboxes(bboxes, **params)` - Transform bounding boxes
- `apply_to_keypoints(keypoints, **params)` - Transform keypoints

**Optional Method Implementations:**
- `apply_to_masks(masks, **params)` - Batch mask processing
- `apply_to_mask3d(mask3d, **params)` - 3D mask processing
- `apply_to_masks3d(masks3d, **params)` - Batch 3D mask processing

**Example Use Cases:**
- Geometric transformations (rotation, flipping, perspective)
- Cropping and padding operations
- Elastic deformations
- Grid-based operations

**Sources:** [albumentations/core/transforms_interface.py:545-754]()

### Transform3D

Specialized for volumetric data processing, inheriting from `DualTransform` to support both volumes and 3D masks.

**Target Declaration:**
- `volume` → `apply_to_volume()`
- `volumes` → `apply_to_volumes()`
- `mask3d` → `apply_to_mask3d()`
- `masks3d` → `apply_to_masks3d()`
- `keypoints` → `apply_to_keypoints()`

**Data Format:**
- Volumes: `(D, H, W)` or `(D, H, W, C)` where D is depth
- Batch volumes: `(N, D, H, W)` or `(N, D, H, W, C)`

**Example Use Cases:**
- 3D medical image augmentation (CT, MRI scans)
- Video data processing
- Volumetric cropping and padding

**Sources:** [albumentations/core/transforms_interface.py:935-976]()

## Transform Execution Lifecycle

### Execution Flow Overview

```mermaid
sequenceDiagram
    participant User
    participant Transform as "BasicTransform<br/>(__call__)"
    participant ParamGen as "Parameter<br/>Generation"
    participant Dispatch as "Target<br/>Dispatch"
    participant Apply as "Apply Methods"
    
    User->>Transform: transform(image=img, mask=mask)
    
    rect rgb(245, 245, 245)
        Note over Transform: PROBABILITY CHECK
        Transform->>Transform: should_apply(force_apply)
        Transform->>Transform: py_random.random() < p
        
        alt p=0 or random fails
            Transform-->>User: Return data unchanged
        end
    end
    
    rect rgb(250, 250, 240)
        Note over Transform,ParamGen: PARAMETER GENERATION
        Transform->>ParamGen: get_params()
        ParamGen-->>Transform: Base random parameters
        
        Transform->>ParamGen: update_transform_params(params, data)
        Note over ParamGen: Add shape, interpolation, fill
        ParamGen-->>Transform: Updated params
        
        Transform->>ParamGen: get_params_dependent_on_data(params, data)
        Note over ParamGen: Parameters that depend on input
        ParamGen-->>Transform: Data-dependent params
        
        Transform->>Transform: Store final params in self.params
    end
    
    rect rgb(240, 250, 250)
        Note over Transform,Apply: APPLY PHASE
        Transform->>Dispatch: apply_with_params(params, **data)
        
        loop For each key in data
            Dispatch->>Dispatch: Check if key in _key2func
            
            alt key is valid target
                Dispatch->>Apply: _key2func[key](value, **params)
                Note over Apply: e.g., apply(image, **params)<br/>apply_to_mask(mask, **params)
                Apply-->>Dispatch: Transformed value
            else not a target
                Dispatch->>Dispatch: Pass through unchanged
            end
        end
        
        Dispatch-->>Transform: Transformed data dict
    end
    
    Transform-->>User: Return transformed data
```

**Sources:** [albumentations/core/transforms_interface.py:229-315](), [tests/test_core.py:134-173]()

### Lifecycle Phases

#### 1. Probability Check

The transform first determines whether to apply based on its `p` parameter:

```python
def should_apply(self, force_apply: bool = False) -> bool:
    if self.p <= 0.0:
        return False
    if self.p >= 1.0 or force_apply:
        return True
    return self.py_random.random() < self.p
```

- `p=0.0`: Never applies
- `p=1.0`: Always applies
- `0.0 < p < 1.0`: Random application based on probability
- `force_apply=True`: Bypasses probability check

**Sources:** [albumentations/core/transforms_interface.py:283-297]()

#### 2. Parameter Generation

Three-stage parameter generation process:

**Stage 1: `get_params()`**
- Returns random parameters independent of input data
- Called once per transform application
- Example: Random rotation angle, blur kernel size

**Stage 2: `update_transform_params(params, data)`**
- Adds shape information from input
- Adds transform-specific settings (interpolation, fill values)
- Automatically extracts shape from `image`, `images`, `volume`, or `volumes`

**Stage 3: `get_params_dependent_on_data(params, data)`**
- Generates parameters that depend on input data
- Example: Random crop coordinates based on image size
- Has access to both base params and input data

**Sources:** [albumentations/core/transforms_interface.py:377-417]()

#### 3. Target Dispatch and Application

The `apply_with_params()` method dispatches to appropriate apply methods:

```python
def apply_with_params(self, params: dict[str, Any], *args: Any, **kwargs: Any) -> dict[str, Any]:
    res = {}
    for key, arg in kwargs.items():
        if key in self._key2func and arg is not None:
            target_function = self._key2func[key]
            res[key] = ensure_contiguous_output(
                target_function(ensure_contiguous_output(arg), **params),
            )
        else:
            res[key] = arg
    return res
```

- Iterates through all input keys
- Checks if key is in `_key2func` mapping
- Calls appropriate apply method with parameters
- Passes through non-target keys unchanged
- Ensures output memory is contiguous

**Sources:** [albumentations/core/transforms_interface.py:299-314]()

## Target Declaration System

### Target Types

Albumentations uses the `Targets` enum to declare which data types a transform can process:

| Target | Value | Data Format | Example |
|--------|-------|-------------|---------|
| `IMAGE` | "image" | `(H, W)` or `(H, W, C)` | RGB image, grayscale image |
| `MASK` | "mask" | `(H, W)` or `(H, W, C)` | Segmentation mask |
| `BBOXES` | "bboxes" | `(N, 4+)` | Bounding boxes with optional labels |
| `KEYPOINTS` | "keypoints" | `(N, 2+)` | Key points with optional metadata |
| `VOLUME` | "volume" | `(D, H, W)` or `(D, H, W, C)` | 3D volume |
| `MASK3D` | "mask3d" | `(D, H, W)` | 3D mask |

**Sources:** [albumentations/core/type_definitions.py]()

### Target Declaration Mechanism

```mermaid
graph LR
    subgraph "Transform Class"
        Targets["_targets attribute<br/>Tuple[Targets, ...]<br/>e.g., (Targets.IMAGE, Targets.MASK)"]
        
        TargetsProperty["targets property<br/>Returns dict mapping<br/>key → apply method"]
        
        SetKeys["_set_keys()<br/>Populates _available_keys<br/>and _key2func"]
    end
    
    subgraph "Runtime Dispatch"
        AvailableKeys["_available_keys<br/>Set[str]<br/>e.g., {'image', 'mask'}"]
        
        Key2Func["_key2func<br/>Dict[str, Callable]<br/>e.g., {'image': apply,<br/>'mask': apply_to_mask}"]
        
        ApplyWithParams["apply_with_params()<br/>Uses _key2func<br/>to dispatch"]
    end
    
    Targets --> TargetsProperty
    TargetsProperty --> SetKeys
    SetKeys --> AvailableKeys
    SetKeys --> Key2Func
    Key2Func --> ApplyWithParams
    
    style Targets fill:#e8f4f8,stroke:#333,stroke-width:2px
    style Key2Func fill:#fef5e7,stroke:#333,stroke-width:2px
```

**Sources:** [albumentations/core/transforms_interface.py:433-443]()

### Implementation Example: DualTransform

```python
class DualTransform(BasicTransform):
    @property
    def targets(self) -> dict[str, Callable[..., Any]]:
        return {
            "image": self.apply,
            "images": self.apply_to_images,
            "mask": self.apply_to_mask,
            "masks": self.apply_to_masks,
            "mask3d": self.apply_to_mask3d,
            "masks3d": self.apply_to_masks3d,
            "bboxes": self.apply_to_bboxes,
            "keypoints": self.apply_to_keypoints,
            "volume": self.apply_to_volume,
            "volumes": self.apply_to_volumes,
        }
```

This mapping is used by `_set_keys()` to populate:
- `_available_keys`: Set of valid input keys
- `_key2func`: Dictionary for runtime dispatch

**Sources:** [albumentations/core/transforms_interface.py:641-660]()

### Additional Targets

Transforms support custom target names via `add_targets()`:

```python
# Map 'image2' to be processed like 'image'
transform.add_targets({"image2": "image"})

# Now 'image2' will be processed by the same method as 'image'
result = transform(image=img1, image2=img2)
```

This enables:
- Multiple images with different names
- Multiple masks for different segmentation tasks
- Custom target naming while reusing processing logic

**Sources:** [albumentations/core/transforms_interface.py:450-470](), [tests/test_core.py:175-194]()

## Apply Methods

### Method Signatures and Responsibilities

Each transform class implements specific `apply_*` methods for different target types. These methods contain the actual transformation logic.

### Core Apply Methods

| Method | Input Shape | Output Shape | Purpose |
|--------|-------------|--------------|---------|
| `apply(img, **params)` | `(H, W)` or `(H, W, C)` | `(H, W)` or `(H, W, C)` | Transform single image |
| `apply_to_images(images, **params)` | `(N, H, W, C)` | `(N, H', W', C)` | Batch image processing |
| `apply_to_mask(mask, **params)` | `(H, W)` or `(H, W, C)` | `(H', W')` or `(H', W', C)` | Transform single mask |
| `apply_to_masks(masks, **params)` | `(N, H, W)` or `(N, H, W, C)` | `(N, H', W')` or `(N, H', W', C)` | Batch mask processing |
| `apply_to_bboxes(bboxes, **params)` | `(N, 4+)` | `(M, 4+)` where M ≤ N | Transform bounding boxes |
| `apply_to_keypoints(keypoints, **params)` | `(N, 2+)` | `(M, 2+)` where M ≤ N | Transform keypoints |
| `apply_to_volume(volume, **params)` | `(D, H, W)` or `(D, H, W, C)` | `(D', H', W')` or `(D', H', W', C)` | Transform 3D volume |

**Sources:** [albumentations/core/transforms_interface.py:337-375](), [albumentations/core/transforms_interface.py:662-753]()

### Default Implementations

#### BasicTransform Defaults

```python
# Default batch processing: stack individual results
def apply_to_images(self, images: np.ndarray, *args: Any, **params: Any) -> np.ndarray:
    transformed = np.stack([self.apply(image, **params) for image in images])
    return np.require(transformed, requirements=["C_CONTIGUOUS"])

# Default volume processing: apply slice-by-slice
def apply_to_volume(self, volume: np.ndarray, *args: Any, **params: Any) -> np.ndarray:
    return self.apply_to_images(volume, *args, **params)
```

**Sources:** [albumentations/core/transforms_interface.py:341-371]()

#### DualTransform Defaults

```python
# Masks use same transformation as images by default
def apply_to_mask(self, mask: np.ndarray, *args: Any, **params: Any) -> np.ndarray:
    return self.apply(mask, *args, **params)

# Batch masks: stack individual results
def apply_to_masks(self, masks: np.ndarray, *args: Any, **params: Any) -> np.ndarray:
    return np.stack([self.apply_to_mask(mask, **params) for mask in masks])

# Bounding boxes and keypoints: must be implemented by subclass
def apply_to_bboxes(self, bboxes: np.ndarray, *args: Any, **params: Any) -> np.ndarray:
    raise NotImplementedError(f"BBoxes not implemented for {self.__class__.__name__}")

def apply_to_keypoints(self, keypoints: np.ndarray, *args: Any, **params: Any) -> np.ndarray:
    msg = f"Method apply_to_keypoints is not implemented in class {self.__class__.__name__}"
    raise NotImplementedError(msg)
```

**Sources:** [albumentations/core/transforms_interface.py:697-723]()

### Memory Contiguity

All apply methods ensure output arrays are C-contiguous for performance:

```python
def apply_with_params(self, params, *args, **kwargs):
    res = {}
    for key, arg in kwargs.items():
        if key in self._key2func and arg is not None:
            target_function = self._key2func[key]
            res[key] = ensure_contiguous_output(
                target_function(ensure_contiguous_output(arg), **params),
            )
        else:
            res[key] = arg
    return res
```

This ensures:
- Efficient memory access patterns
- Compatibility with OpenCV and other libraries
- Consistent output format

**Sources:** [albumentations/core/transforms_interface.py:299-314](), [tests/test_core.py:707-768]()

### Interpolation Handling

Transforms that resize or warp images support separate interpolation modes for images and masks:

```python
# In update_transform_params
if hasattr(self, "interpolation"):
    params["interpolation"] = self.interpolation  # For images
if hasattr(self, "fill"):
    params["fill"] = self.fill
if hasattr(self, "fill_mask"):
    params["fill_mask"] = self.fill_mask  # For masks
```

Common pattern in `Compose`:
```python
# Override mask interpolation for entire pipeline
transform = A.Compose([
    A.Rotate(p=1),
    A.Affine(p=1)
], mask_interpolation=cv2.INTER_NEAREST)  # All masks use nearest neighbor
```

**Sources:** [albumentations/core/transforms_interface.py:406-411](), [tests/test_core.py:1249-1308]()

## Random State Management

### Reproducibility Architecture

Albumentations uses independent random generators to ensure reproducibility regardless of global random state:

```mermaid
graph TB
    subgraph "Transform Random State"
        Seed["seed: int | None<br/>Initial seed value"]
        NPGen["random_generator<br/>np.random.Generator<br/>NumPy randomness"]
        PyRand["py_random<br/>random.Random<br/>Python randomness"]
    end
    
    subgraph "State Initialization"
        SetSeed["set_random_seed(seed)<br/>Creates new generators"]
        SetState["set_random_state(generator, py_random)<br/>Uses existing generators"]
    end
    
    subgraph "Usage"
        GetParams["get_params()<br/>Uses self.random_generator<br/>and self.py_random"]
        ShouldApply["should_apply()<br/>Uses self.py_random"]
    end
    
    Seed --> SetSeed
    SetSeed --> NPGen
    SetSeed --> PyRand
    
    NPGen --> SetState
    PyRand --> SetState
    
    NPGen --> GetParams
    PyRand --> GetParams
    PyRand --> ShouldApply
    
    style Seed fill:#e8f4f8,stroke:#333,stroke-width:2px
    style NPGen fill:#fef5e7,stroke:#333,stroke-width:2px
    style PyRand fill:#fef5e7,stroke:#333,stroke-width:2px
```

**Sources:** [albumentations/core/transforms_interface.py:140-164]()

### Setting Random State

#### Method 1: set_random_seed(seed)

Creates fresh random generators from a seed:

```python
def set_random_seed(self, seed: int | None) -> None:
    self.seed = seed
    self.random_generator = np.random.default_rng(seed)
    self.py_random = random.Random(seed)
```

**Use Case:** Initialize transform with reproducible randomness

```python
# Two transforms with same seed produce identical results
transform1 = A.HorizontalFlip(p=0.5)
transform1.set_random_seed(42)

transform2 = A.HorizontalFlip(p=0.5)
transform2.set_random_seed(42)
```

**Sources:** [albumentations/core/transforms_interface.py:155-164]()

#### Method 2: set_random_state(random_generator, py_random)

Uses existing generator instances:

```python
def set_random_state(
    self,
    random_generator: np.random.Generator,
    py_random: random.Random,
) -> None:
    self.random_generator = random_generator
    self.py_random = py_random
```

**Use Case:** Share random state across multiple transforms (used by `Compose`)

**Sources:** [albumentations/core/transforms_interface.py:140-153]()

### Random State Propagation

When transforms are composed, `Compose` propagates its random state to all child transforms:

```python
class Compose(BaseCompose):
    def __init__(self, transforms, ..., seed=None):
        # Create generators
        self.random_generator = np.random.default_rng(seed)
        self.py_random = random.Random(seed)
        
        # Propagate to all transforms
        for transform in self.transforms:
            if isinstance(transform, (BasicTransform, BaseCompose)):
                transform.set_random_state(self.random_generator, self.py_random)
```

This ensures:
- All transforms in a pipeline share the same random state
- Reproducible sequences across pipeline executions
- Independence from global random state (`np.random.seed()` has no effect)

**Sources:** [albumentations/core/composition.py:169-207]()

### Usage in Transforms

Transforms use these generators for all randomness:

```python
class RandomBrightnessContrast(ImageOnlyTransform):
    def get_params(self):
        return {
            "alpha": 1.0 + self.random_generator.uniform(self.contrast_limit[0], self.contrast_limit[1]),
            "beta": self.random_generator.uniform(self.brightness_limit[0], self.brightness_limit[1])
        }
    
    def should_apply(self, force_apply=False):
        if self.p >= 1.0 or force_apply:
            return True
        return self.py_random.random() < self.p  # Uses py_random for probability
```

**Guidelines:**
- Use `self.random_generator` for NumPy operations (sampling, distributions)
- Use `self.py_random` for Python operations (choice, shuffle)
- Never use global `np.random` or `random` module functions

**Sources:** [albumentations/core/transforms_interface.py:283-297]()

## Strict Mode Validation

### Overview

Strict mode provides parameter validation to catch configuration errors early. It operates at two levels: transform-level and compose-level.

### Transform-Level Strict Mode

```mermaid
graph TB
    subgraph "Transform Initialization"
        Init["__init__(p=0.5, blur_limit=7,<br/>invalid_param=123)"]
        StoreArgs["Store all args in _init_args"]
    end
    
    subgraph "Validation Trigger"
        SetStrict["strict.setter called"]
        CheckValue["if strict == True"]
    end
    
    subgraph "Validation Process"
        GetValid["Get valid args from InitSchema"]
        Compare["Compare _init_args vs valid args"]
        FindInvalid["invalid_args = set difference"]
    end
    
    subgraph "Action"
        StrictTrue["strict=True<br/>Raise ValueError"]
        StrictFalse["strict=False<br/>Issue Warning"]
        StoreInvalid["Store in self.invalid_args"]
    end
    
    Init --> StoreArgs
    StoreArgs --> SetStrict
    SetStrict --> CheckValue
    
    CheckValue -->|True| GetValid
    CheckValue -->|False| StoreInvalid
    
    GetValid --> Compare
    Compare --> FindInvalid
    FindInvalid --> StrictTrue
    FindInvalid --> StoreInvalid
    
    StrictFalse --> StoreInvalid
    
    style StrictTrue fill:#ffcccc,stroke:#333,stroke-width:2px
    style StrictFalse fill:#ffffcc,stroke:#333,stroke-width:2px
```

**Sources:** [albumentations/core/transforms_interface.py:104-138]()

### Parameter Validation Logic

```python
@property
def strict(self) -> bool:
    return self._strict

@strict.setter
def strict(self, value: bool) -> None:
    if value == self._strict:
        return  # No change needed
    
    # Only validate if strict is being set to True and we have stored init args
    if value and hasattr(self, "_init_args"):
        # Get the list of valid arguments for this transform
        valid_args = {"p", "strict"}  # Base valid args
        if hasattr(self, "InitSchema"):
            valid_args.update(self.InitSchema.model_fields.keys())
        
        # Check for invalid arguments
        invalid_args = [name_arg for name_arg in self._init_args if name_arg not in valid_args]
        
        if invalid_args:
            message = (
                f"Argument(s) '{', '.join(invalid_args)}' are not valid for transform {self.__class__.__name__}"
            )
            if value:  # In strict mode
                raise ValueError(message)
            warn(message, stacklevel=2)
    
    self._strict = value
```

**Sources:** [albumentations/core/transforms_interface.py:104-138]()

### InitSchema Pattern

Transforms define valid parameters using Pydantic schemas:

```python
class Affine(DualTransform):
    class InitSchema(BaseTransformInitSchema):
        rotate: tuple[float, float] | float
        scale: ScaleFloatType | dict[str, Any] | None
        translate_percent: dict[str, ScaleFloatType] | None
        interpolation: int
        mask_interpolation: int
        # ... more parameters
        
        @field_validator("rotate")
        def check_rotate(cls, v):
            return to_tuple(v, v)
        
        @field_validator("p")
        def check_p(cls, v):
            if not 0 <= v <= 1:
                raise ValueError("p must be in [0, 1]")
            return v
```

This enables:
- Automatic type checking
- Value range validation
- Custom validation logic
- Clear error messages

**Sources:** [albumentations/core/validation.py]()

### Compose-Level Strict Mode

When `Compose` is initialized with `strict=True`, it validates all nested transforms:

```python
def _validate_strict(self) -> None:
    def check_transform(transform: TransformType) -> None:
        if hasattr(transform, "invalid_args") and transform.invalid_args:
            message = (
                f"Argument(s) '{', '.join(transform.invalid_args)}' "
                f"are not valid for transform {transform.__class__.__name__}"
            )
            raise ValueError(message)
        if isinstance(transform, BaseCompose):
            for t in transform.transforms:
                check_transform(t)
    
    for transform in self.transforms:
        check_transform(transform)
```

This recursively validates:
- Top-level transforms in the compose
- Nested transforms in `OneOf`, `Sequential`, etc.
- Transforms in nested `Compose` instances

**Sources:** [albumentations/core/composition.py:787-802]()

### Validation Behavior Examples

#### Strict Mode Enabled

```python
# Raises ValueError immediately
transform = A.Blur(strict=True, invalid_param=123)
# ValueError: Argument(s) 'invalid_param' are not valid for transform Blur

# Also validated at Compose level
pipeline = A.Compose([
    A.HorizontalFlip(p=0.5),
    A.Blur(invalid_param=123)  # Error caught even without strict on Blur
], strict=True)
# ValueError: Argument(s) 'invalid_param' are not valid for transform Blur
```

**Sources:** [tests/test_core.py:1553-1556](), [tests/test_core.py:1723-1738]()

#### Strict Mode Disabled (Default)

```python
# Issues UserWarning but continues
import warnings
with warnings.catch_warnings(record=True) as w:
    transform = A.Blur(invalid_param=123)  # strict=False by default
    # Warning: Argument(s) 'invalid_param' are not valid for transform Blur
    assert len(w) == 1
    assert transform.p == 0.5  # Transform still created with defaults
```

**Sources:** [tests/test_core.py:1559-1562]()

### Invalid Parameter Storage

Invalid parameters are stored for later inspection:

```python
transform = A.Blur(invalid1=123, invalid2=456)
print(transform.invalid_args)  # ['invalid1', 'invalid2']
```

This allows:
- Deferred validation
- Compose-level error reporting
- Debugging parameter issues

**Sources:** [albumentations/core/transforms_interface.py:102]()

## Serialization Support

### Overview

All transforms support serialization to/from dictionaries, enabling pipeline persistence and sharing.

### Serialization Methods

#### to_dict_private()

Converts transform to dictionary representation:

```python
def to_dict_private(self) -> dict[str, Any]:
    state = {"__class_fullname__": self.get_class_fullname()}
    state.update(self.get_base_init_args())  # {"p": 0.5}
    state.update(self.get_transform_init_args())  # All other init args
    state.pop("strict", None)  # Don't serialize strict mode
    return state
```

**Example Output:**
```python
{
    "__class_fullname__": "Blur",
    "p": 0.5,
    "blur_limit": (3, 7)
}
```

**Sources:** [albumentations/core/transforms_interface.py:528-542]()

#### get_transform_init_args()

Extracts initialization parameters from transform instance:

```python
def get_transform_init_args(self) -> dict[str, Any]:
    arg_names = self.get_transform_init_args_names()
    args = {}
    for name in arg_names:
        if hasattr(self, name):
            value = getattr(self, name)
            # Skip empty containers
            if not (isinstance(value, (list, dict, tuple, set)) and len(value) == 0):
                args[name] = value
    args.pop("seed", None)  # Don't serialize seed
    return args
```

**Sources:** [albumentations/core/transforms_interface.py:503-526]()

#### get_transform_init_args_names()

Introspects class hierarchy to find all valid parameter names:

```python
def get_transform_init_args_names(self) -> tuple[str, ...]:
    import inspect
    all_param_names = set()
    
    for cls in self.__class__.__mro__:
        if cls is object or "__init__" not in cls.__dict__:
            continue
        
        init_method = cls.__dict__["__init__"]
        signature = inspect.signature(init_method)
        for name, param in signature.parameters.items():
            if param.kind in {inspect.Parameter.POSITIONAL_OR_KEYWORD, 
                            inspect.Parameter.KEYWORD_ONLY}:
                all_param_names.add(name)
    
    return tuple(sorted(all_param_names - {"self", "strict"}))
```

This walks the Method Resolution Order (MRO) to collect parameters from:
- The transform class itself
- All parent classes
- Any mixins

**Sources:** [albumentations/core/transforms_interface.py:177-205]()

### Deserialization

Transforms can be reconstructed from dictionaries using `from_dict()`:

```python
# Serialize
transform = A.Blur(blur_limit=(5, 9), p=0.7)
config = transform.to_dict()

# Deserialize
restored = A.from_dict(config)
assert isinstance(restored, A.Blur)
assert restored.blur_limit == (5, 9)
assert restored.p == 0.7
```

**Sources:** [albumentations/core/serialization.py]()

### Class Name Resolution

The `get_class_fullname()` method returns the shortest unique class path:

```python
@classmethod
def get_class_fullname(cls) -> str:
    return get_shortest_class_fullname(cls)

# Examples:
# "Blur" instead of "albumentations.augmentations.blur.transforms.Blur"
# "A.Blur" if there's a naming conflict
```

This enables:
- Compact serialization
- Human-readable configs
- Automatic conflict resolution

**Sources:** [albumentations/core/transforms_interface.py:479-487](), [albumentations/core/serialization.py]()

### Replay Mode Support

Transforms support deterministic replay via `get_dict_with_id()`:

```python
def get_dict_with_id(self) -> dict[str, Any]:
    d = self.to_dict_private()
    d.update({"id": id(self)})
    return d
```

Used by `ReplayCompose` to:
- Track which transforms were applied
- Store their exact parameters
- Replay the same sequence on different data

**Sources:** [albumentations/core/transforms_interface.py:166-175]()

## Targets as Parameters

### Concept

Some transforms need to examine input data to generate appropriate parameters. The `targets_as_params` property declares which targets are required for parameter generation.

### Implementation

```python
class CropNonEmptyMaskIfExists(DualTransform):
    @property
    def targets_as_params(self) -> list[str]:
        return ["mask"]  # Need mask to find non-empty region
    
    def get_params_dependent_on_data(self, params: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
        mask = data["mask"]
        # Find random non-empty region in mask
        non_zero_coords = np.argwhere(mask != 0)
        if len(non_zero_coords) == 0:
            # Handle empty mask case
            return {"x_min": 0, "y_min": 0, "x_max": mask.shape[1], "y_max": mask.shape[0]}
        
        # Sample random crop around non-zero region
        # ... crop logic ...
        return {"x_min": x_min, "y_min": y_min, "x_max": x_max, "y_max": y_max}
```

### Validation

The transform validates that required targets are present:

```python
def __call__(self, *args, **kwargs):
    # ... probability check ...
    
    if self.targets_as_params:
        missing_keys = set(self.targets_as_params).difference(kwargs.keys())
        if missing_keys and not (missing_keys == {"image"} and "images" in kwargs):
            msg = f"{self.__class__.__name__} requires {self.targets_as_params} missing keys: {missing_keys}"
            raise ValueError(msg)
```

Special case: `"image"` can be satisfied by `"images"` for batch processing.

**Sources:** [albumentations/core/transforms_interface.py:259-263](), [albumentations/core/transforms_interface.py:472-477]()

### Common Use Cases

| Transform | Required Target | Reason |
|-----------|----------------|---------|
| `CropNonEmptyMaskIfExists` | `mask` | Find non-empty regions to crop |
| `RandomCropNearBBox` | `bboxes` | Crop around a random bbox |
| `MaskDropout` | `mask` | Drop regions based on mask values |
| `FDA` | `reference_image` | Style transfer from reference |

**Sources:** [tests/test_transforms.py:367-425]()

## Additional Features

### Processor Integration

Transforms can access bbox and keypoint processors for coordinate transformations:

```python
def set_processors(self, processors: dict[str, BboxProcessor | KeypointsProcessor]) -> None:
    self.processors = processors

def get_processor(self, key: str) -> BboxProcessor | KeypointsProcessor | None:
    return self.processors.get(key)
```

This allows transforms to:
- Query bbox format (COCO, Pascal VOC, YOLO)
- Access label fields
- Use processor validation logic

**Sources:** [albumentations/core/transforms_interface.py:207-227]()

### Applied Parameters Tracking

Transforms store their applied parameters for inspection:

```python
def get_applied_params(self) -> dict[str, Any]:
    return self.params
```

Usage:
```python
transform = A.Rotate(limit=45, p=1)
result = transform(image=img)
params = transform.get_applied_params()
print(params)  # {"angle": 23.4, "matrix": [...], ...}
```

Can also be tracked through entire pipeline with `save_applied_params=True` in `Compose`.

**Sources:** [albumentations/core/transforms_interface.py:277-281](), [tests/test_core.py:1381-1439]()

### Force Apply

Override probability check to always apply transform:

```python
transform = A.HorizontalFlip(p=0.1)  # Low probability
result = transform(image=img, force_apply=True)  # Always applies
```

Useful for:
- Testing transforms
- Conditional application logic
- Debugging pipelines

**Sources:** [albumentations/core/transforms_interface.py:229-246]()

### Transform Chaining with Operators

While not part of the transform interface itself, transforms can be combined using operators in `Compose`:

```python
# Append transform
pipeline = pipeline + A.Blur(p=1)

# Prepend transform
pipeline = A.Resize(512, 512) + pipeline

# Remove transform by class
pipeline = pipeline - A.HorizontalFlip
```

**Sources:** [albumentations/core/composition.py:456-538]()

---

## Summary

The transform interface provides a robust foundation for image augmentation in Albumentations through:

1. **Clear Class Hierarchy**: Four base classes (`BasicTransform`, `ImageOnlyTransform`, `DualTransform`, `Transform3D`) serve distinct use cases
2. **Lifecycle Management**: Three-phase parameter generation (base → shape-aware → data-dependent) enables flexible randomization
3. **Target System**: Declarative target support with automatic dispatch to appropriate apply methods
4. **Reproducibility**: Independent random state management ensures deterministic behavior regardless of global state
5. **Validation**: Strict mode catches parameter errors early through Pydantic schemas and MRO introspection
6. **Serialization**: Complete pipeline persistence via dictionary representation

This architecture enables the 70+ transforms in Albumentations to share common infrastructure while maintaining flexibility for specialized operations.

**Sources:** [albumentations/core/transforms_interface.py:1-976]()

---

# Page: Target Processing System

# Target Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/core/bbox_utils.py](albumentations/core/bbox_utils.py)
- [albumentations/core/composition.py](albumentations/core/composition.py)
- [albumentations/core/pydantic.py](albumentations/core/pydantic.py)
- [albumentations/core/transforms_interface.py](albumentations/core/transforms_interface.py)
- [albumentations/core/utils.py](albumentations/core/utils.py)
- [tests/test_bbox.py](tests/test_bbox.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

The Target Processing System manages the transformation of spatial annotations (bounding boxes and keypoints) during image augmentation pipelines. This system handles format conversions between various annotation standards, coordinate normalization, filtering of invalid targets, and synchronization of spatial transformations with image modifications.

For information about the composition of transforms and pipeline execution, see [Composition System](#2.1). For details about transform interfaces and target dispatch, see [Transform Interface](#2.2).

## Architecture Overview

The target processing system consists of two parallel processor hierarchies that share a common interface but handle different annotation types:

```mermaid
graph TB
    subgraph "Abstract Base Layer"
        Params["Params (abstract)<br/>albumentations/core/utils.py:124"]
        DataProcessor["DataProcessor (abstract)<br/>albumentations/core/utils.py:147"]
    end
    
    subgraph "Bounding Box Hierarchy"
        BboxParams["BboxParams<br/>albumentations/core/bbox_utils.py:37"]
        BboxProcessor["BboxProcessor<br/>albumentations/core/bbox_utils.py:186"]
    end
    
    subgraph "Keypoint Hierarchy"
        KeypointParams["KeypointParams<br/>albumentations/core/keypoints_utils.py"]
        KeypointsProcessor["KeypointsProcessor<br/>albumentations/core/keypoints_utils.py"]
    end
    
    subgraph "Integration Point"
        Compose["Compose<br/>albumentations/core/composition.py:609"]
        processors["processors: dict[str, BboxProcessor | KeypointsProcessor]<br/>composition.py:158"]
    end
    
    Params --> BboxParams
    Params --> KeypointParams
    DataProcessor --> BboxProcessor
    DataProcessor --> KeypointsProcessor
    
    BboxParams -.->|"stored in"| BboxProcessor
    KeypointParams -.->|"stored in"| KeypointsProcessor
    
    BboxProcessor --> processors
    KeypointsProcessor --> processors
    processors --> Compose
    
    style Params fill:#f0f0f0
    style DataProcessor fill:#f0f0f0
    style Compose fill:#e1f5ff
```

**Sources:** [albumentations/core/utils.py:124-420](), [albumentations/core/bbox_utils.py:37-391](), [albumentations/core/composition.py:609-761]()

## BboxParams and BboxProcessor

### BboxParams Configuration

`BboxParams` defines the configuration for bounding box processing during augmentation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `format` | `"coco" \| "pascal_voc" \| "albumentations" \| "yolo"` | Required | Input/output bbox format |
| `label_fields` | `Sequence[str] \| None` | `None` | List of fields joined with bboxes (e.g., class labels, scores) |
| `min_area` | `float` | `0.0` | Minimum bbox area in pixels to retain |
| `min_visibility` | `float` | `0.0` | Minimum visible fraction (0-1) to retain |
| `min_width` | `float` | `0.0` | Minimum bbox width to retain |
| `min_height` | `float` | `0.0` | Minimum bbox height to retain |
| `check_each_transform` | `bool` | `True` | Filter invalid bboxes after each transform |
| `clip` | `bool` | `False` | Clip bboxes to image boundaries before transforms |
| `filter_invalid_bboxes` | `bool` | `False` | Remove invalid bboxes at pipeline start |
| `max_accept_ratio` | `float \| None` | `None` | Maximum aspect ratio (max(w/h, h/w)) allowed |

**Sources:** [albumentations/core/bbox_utils.py:37-184]()

### BboxProcessor Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Compose
    participant BboxProcessor
    participant Converter as "Format Converters"
    participant Filter as "Filter Functions"
    participant Validator as "check_bboxes"
    
    Note over User,Validator: INITIALIZATION
    User->>Compose: __init__(bbox_params=BboxParams(...))
    Compose->>BboxProcessor: __init__(params, additional_targets)
    BboxProcessor->>BboxProcessor: Store params<br/>Initialize data_fields
    
    Note over User,Validator: PREPROCESSING PHASE
    User->>Compose: __call__(image=img, bboxes=bboxes, labels=labels)
    Compose->>BboxProcessor: preprocess(data)
    BboxProcessor->>BboxProcessor: Convert list to numpy array<br/>if needed
    BboxProcessor->>BboxProcessor: add_label_fields_to_data()<br/>Join labels with bboxes
    BboxProcessor->>BboxProcessor: check_and_convert(direction="to")
    
    alt format != "albumentations"
        BboxProcessor->>Converter: convert_bboxes_to_albumentations()<br/>source_format, image_shape
        Converter-->>BboxProcessor: Normalized Pascal VOC format
    end
    
    alt clip=True
        BboxProcessor->>BboxProcessor: np.clip(bboxes[:, :4], 0, 1)
    end
    
    alt filter_invalid_bboxes=True
        BboxProcessor->>Filter: filter_bboxes()<br/>Remove invalid boxes
        Filter-->>BboxProcessor: Valid bboxes only
    end
    
    BboxProcessor->>Validator: check_bboxes(data)
    Validator-->>BboxProcessor: Validation passed
    BboxProcessor-->>Compose: Preprocessed bboxes
    
    Note over User,Validator: TRANSFORMATION PHASE
    loop For each transform
        Compose->>Transform: apply_to_bboxes(bboxes, **params)
        Transform-->>Compose: Transformed bboxes
        
        alt check_each_transform=True
            Compose->>BboxProcessor: filter(bboxes, shape)
            BboxProcessor->>Filter: filter_bboxes()<br/>min_area, min_visibility, etc.
            Filter-->>BboxProcessor: Filtered bboxes
            BboxProcessor-->>Compose: Valid bboxes only
        end
    end
    
    Note over User,Validator: POSTPROCESSING PHASE
    Compose->>BboxProcessor: postprocess(data)
    BboxProcessor->>Filter: filter_bboxes()<br/>Apply all filtering criteria
    Filter-->>BboxProcessor: Final valid bboxes
    
    BboxProcessor->>BboxProcessor: check_and_convert(direction="from")
    BboxProcessor->>Validator: check_bboxes(data)
    
    alt format != "albumentations"
        BboxProcessor->>Converter: convert_bboxes_from_albumentations()<br/>target_format, image_shape
        Converter-->>BboxProcessor: Original format restored
    end
    
    BboxProcessor->>BboxProcessor: remove_label_fields_from_data()<br/>Extract labels back
    BboxProcessor-->>Compose: Final bboxes + labels
    Compose-->>User: Augmented data dict
```

**Sources:** [albumentations/core/bbox_utils.py:186-391](), [albumentations/core/composition.py:830-1002](), [albumentations/core/utils.py:147-420]()

## Format Conversion System

### Supported Formats

The system supports four bounding box formats:

```mermaid
graph LR
    subgraph "Input Formats"
        COCO["COCO Format<br/>[x_min, y_min, width, height]<br/>Pixel coordinates<br/>Example: [97, 12, 150, 200]"]
        PASCAL["Pascal VOC Format<br/>[x_min, y_min, x_max, y_max]<br/>Pixel coordinates<br/>Example: [97, 12, 247, 212]"]
        YOLO["YOLO Format<br/>[x_center, y_center, width, height]<br/>Normalized (0-1)<br/>Example: [0.5, 0.3, 0.4, 0.2]"]
    end
    
    subgraph "Internal Format"
        ALBU["Albumentations Format<br/>[x_min, y_min, x_max, y_max]<br/>Normalized (0-1)<br/>Example: [0.15, 0.27, 0.67, 0.5]"]
    end
    
    COCO -->|"convert_bboxes_to_albumentations"| ALBU
    PASCAL -->|"convert_bboxes_to_albumentations"| ALBU
    YOLO -->|"convert_bboxes_to_albumentations"| ALBU
    
    ALBU -->|"convert_bboxes_from_albumentations"| COCO
    ALBU -->|"convert_bboxes_from_albumentations"| PASCAL
    ALBU -->|"convert_bboxes_from_albumentations"| YOLO
    
    style ALBU fill:#f0e1ff
```

**Sources:** [albumentations/core/bbox_utils.py:481-589]()

### Conversion Implementation

The conversion functions handle coordinate transformation and preservation of additional columns (labels, scores, etc.):

```mermaid
graph TB
    subgraph "convert_bboxes_to_albumentations"
        Input["Input: bboxes, source_format, shape"]
        CheckFormat{{"source_format?"}}
        
        Input --> CheckFormat
        
        CheckFormat -->|"coco"| COCOConv["x_min = x<br/>y_min = y<br/>x_max = x + width<br/>y_max = y + height"]
        CheckFormat -->|"pascal_voc"| PASSCALConv["Direct copy<br/>x_min, y_min, x_max, y_max"]
        CheckFormat -->|"yolo"| YOLOConv["w_half = width / 2<br/>h_half = height / 2<br/>x_min = x_center - w_half<br/>y_min = y_center - h_half<br/>x_max = x_center + w_half<br/>y_max = y_center + h_half"]
        
        COCOConv --> Normalize["normalize_bboxes()<br/>coords / image_shape"]
        PASSCALConv --> Normalize
        YOLOConv --> SkipNormalize["Already normalized<br/>Skip normalization"]
        
        Normalize --> Check["check_bboxes() if<br/>check_validity=True"]
        SkipNormalize --> Check
        Check --> Output["Output: Albumentations format<br/>[x_min, y_min, x_max, y_max]<br/>normalized to [0, 1]"]
    end
    
    style Output fill:#e1ffe1
```

**Sources:** [albumentations/core/bbox_utils.py:481-537]()

## Normalization and Denormalization

### Coordinate Space Transformations

```mermaid
graph LR
    subgraph "Pixel Space"
        PixelCoords["Pixel Coordinates<br/>Absolute values<br/>Depend on image size<br/><br/>Example (100x200 image):<br/>[10, 20, 40, 60]"]
    end
    
    subgraph "Normalized Space"
        NormCoords["Normalized Coordinates<br/>Range: [0, 1]<br/>Resolution-independent<br/><br/>Same example:<br/>[0.05, 0.2, 0.2, 0.6]"]
    end
    
    PixelCoords -->|"normalize_bboxes()<br/>coords / [width, height, width, height]"| NormCoords
    NormCoords -->|"denormalize_bboxes()<br/>coords * [width, height, width, height]"| PixelCoords
    
    style NormCoords fill:#fff4e1
```

The normalization functions preserve additional columns beyond the first four coordinates:

```python
# normalize_bboxes implementation (simplified)
normalized[:, [0, 2]] /= width   # x coordinates
normalized[:, [1, 3]] /= height  # y coordinates
normalized[:, 4:] = bboxes[:, 4:]  # Preserve labels, scores, etc.
```

**Sources:** [albumentations/core/bbox_utils.py:393-434]()

## Filtering and Validation

### Filter Criteria

The `filter_bboxes` function applies multiple criteria to determine which bounding boxes to retain:

```mermaid
graph TB
    Input["Input: Bounding boxes<br/>in normalized format"]
    
    Input --> Clip["1. Clip to bounds<br/>np.clip(bboxes, 0, 1)"]
    Clip --> AreaCalc["2. Calculate areas<br/>calculate_bbox_areas_in_pixels()"]
    
    AreaCalc --> CheckMinArea{{"min_area > 0?"}}
    CheckMinArea -->|Yes| FilterArea["Filter: area >= min_area"]
    CheckMinArea -->|No| CheckMinVis
    FilterArea --> CheckMinVis
    
    CheckMinVis{{"min_visibility > 0?"}}
    CheckMinVis -->|Yes| FilterVis["Filter: visible_area / original_area<br/>>= min_visibility"]
    CheckMinVis -->|No| CheckDims
    FilterVis --> CheckDims
    
    CheckDims{{"min_width or min_height > 0?"}}
    CheckDims -->|Yes| FilterDims["Filter:<br/>width >= min_width<br/>height >= min_height"]
    CheckDims -->|No| CheckRatio
    FilterDims --> CheckRatio
    
    CheckRatio{{"max_accept_ratio?"}}
    CheckRatio -->|Yes| FilterRatio["Filter:<br/>max(width/height, height/width)<br/><= max_accept_ratio"]
    CheckRatio -->|No| Output
    FilterRatio --> Output
    
    Output["Output: Filtered bounding boxes"]
    
    style Output fill:#e1ffe1
```

**Sources:** [albumentations/core/bbox_utils.py:630-717]()

### Validation Rules

The `check_bboxes` function enforces structural validity:

| Rule | Error Message |
|------|---------------|
| All coordinates in [0, 1] | "Expected {coord} for bbox {bbox} to be in range [0.0, 1.0], got {value}" |
| x_max > x_min | "x_max is less than or equal to x_min for bbox {bbox}" |
| y_max > y_min | "y_max is less than or equal to y_min for bbox {bbox}" |

**Sources:** [albumentations/core/bbox_utils.py:593-628]()

## KeypointParams and KeypointsProcessor

### Keypoint Format System

Keypoints support four format variations:

| Format | Components | Description |
|--------|------------|-------------|
| `"xy"` | `[x, y]` | Basic 2D coordinates |
| `"xya"` | `[x, y, angle]` | Coordinates with rotation angle |
| `"xys"` | `[x, y, scale]` | Coordinates with scale factor |
| `"xyas"` | `[x, y, angle, scale]` | Full affine parameters |

Like bounding boxes, keypoints:
- Are normalized to [0, 1] range during preprocessing
- Support `label_fields` for associating metadata
- Can be filtered after transforms with `check_each_transform`
- Are denormalized and restored to original format during postprocessing

**Sources:** [albumentations/core/keypoints_utils.py]() (referenced in composition.py), [albumentations/core/composition.py:736-744]()

## Processing Pipeline Integration

### Three-Phase Processing

```mermaid
sequenceDiagram
    participant Data as "Input Data Dict"
    participant Compose
    participant Processor as "BboxProcessor/<br/>KeypointsProcessor"
    participant Transform
    
    rect rgb(240, 240, 240)
        Note over Data,Transform: PHASE 1: PREPROCESSING
        Data->>Compose: image, bboxes, labels
        Compose->>Processor: preprocess(data)
        
        Processor->>Processor: 1. Convert list to np.array<br/>if isinstance(data, Sequence)
        Processor->>Processor: 2. add_label_fields_to_data()<br/>Join labels with targets:<br/>bboxes = np.hstack([bboxes, labels])
        Processor->>Processor: 3. check_and_convert(direction="to")<br/>Convert to albumentations format<br/>Normalize to [0, 1]
        
        alt clip=True
            Processor->>Processor: 4. Clip to image bounds
        end
        
        alt filter_invalid_bboxes=True
            Processor->>Processor: 5. Filter invalid targets
        end
        
        Processor->>Processor: 6. check() - Validate structure
        Processor-->>Compose: Preprocessed targets
    end
    
    rect rgb(250, 250, 250)
        Note over Data,Transform: PHASE 2: TRANSFORMATION
        loop Each transform
            Compose->>Transform: apply_to_bboxes(bboxes, **params)
            Transform->>Transform: Geometric transformation<br/>in normalized space
            Transform-->>Compose: Transformed bboxes
            
            alt check_each_transform=True
                Compose->>Processor: filter(bboxes, shape)
                Processor->>Processor: Remove out-of-bounds<br/>or too-small targets
                Processor-->>Compose: Valid targets only
            end
        end
    end
    
    rect rgb(240, 240, 240)
        Note over Data,Transform: PHASE 3: POSTPROCESSING
        Compose->>Processor: postprocess(data)
        
        Processor->>Processor: 1. filter(data, shape)<br/>Apply min_area, min_visibility,<br/>min_width, min_height, max_accept_ratio
        Processor->>Processor: 2. check_and_convert(direction="from")<br/>Convert from albumentations format<br/>Denormalize from [0, 1]
        Processor->>Processor: 3. remove_label_fields_from_data()<br/>Extract labels back:<br/>labels = bboxes[:, 4:]<br/>bboxes = bboxes[:, :4]
        Processor->>Processor: 4. Convert np.array to list<br/>if originally was Sequence
        
        Processor-->>Compose: Final targets + labels
        Compose-->>Data: Augmented data dict
    end
```

**Sources:** [albumentations/core/utils.py:238-420](), [albumentations/core/composition.py:939-1002]()

### Compose Integration

The `Compose` class integrates target processors through its `processors` dictionary:

```mermaid
graph TB
    subgraph "Compose.__init__"
        ComposeInit["Compose initialization"]
        
        CheckBbox{{"bbox_params<br/>provided?"}}
        CheckKeypoint{{"keypoint_params<br/>provided?"}}
        
        ComposeInit --> CheckBbox
        
        CheckBbox -->|Yes| CreateBbox["processors['bboxes'] =<br/>BboxProcessor(bbox_params)"]
        CheckBbox -->|No| CheckKeypoint
        CreateBbox --> CheckKeypoint
        
        CheckKeypoint -->|Yes| CreateKeypoint["processors['keypoints'] =<br/>KeypointsProcessor(keypoint_params)"]
        CheckKeypoint -->|No| ValidateTransforms
        CreateKeypoint --> ValidateTransforms
        
        ValidateTransforms["for proc in processors.values():<br/>proc.ensure_transforms_valid(transforms)"]
        ValidateTransforms --> SetCheckEach
        
        SetCheckEach["check_each_transform = tuple(<br/>proc for proc if<br/>proc.params.check_each_transform)"]
    end
    
    subgraph "Compose.__call__"
        PreProcess["self.preprocess(data)<br/>Calls processor.preprocess()<br/>for each data field"]
        TransformLoop["for t in self.transforms:<br/>data = t(**data)<br/>data = check_data_post_transform(data)"]
        PostProcess["self.postprocess(data)<br/>Calls processor.postprocess()<br/>for each data field"]
        
        PreProcess --> TransformLoop
        TransformLoop --> PostProcess
    end
    
    SetCheckEach --> PreProcess
    
    style CreateBbox fill:#ffe1e1
    style CreateKeypoint fill:#ffe1e1
```

**Sources:** [albumentations/core/composition.py:699-867]()

## Label Field Management

### Label Integration System

Target processors use `LabelManager` to handle the joining and separation of label fields:

```mermaid
graph TB
    subgraph "Preprocessing: Join Labels"
        BboxesIn["Input:<br/>bboxes = [[x1, y1, x2, y2],<br/>        [x3, y3, x4, y4]]<br/>class_labels = [0, 2]<br/>scores = [0.9, 0.8]"]
        
        Process1["LabelManager.process_field()<br/>For each label_field"]
        Encode1["Encode labels to float array"]
        Hstack["np.hstack([bboxes, labels])<br/>for each label field"]
        
        BboxesOut["Output:<br/>bboxes = [[x1, y1, x2, y2, 0, 0.9],<br/>        [x3, y3, x4, y4, 2, 0.8]]<br/>(labels removed from dict)"]
        
        BboxesIn --> Process1
        Process1 --> Encode1
        Encode1 --> Hstack
        Hstack --> BboxesOut
    end
    
    subgraph "Postprocessing: Separate Labels"
        BboxesIn2["Input:<br/>bboxes = [[x1, y1, x2, y2, 0, 0.9],<br/>        [x3, y3, x4, y4, 2, 0.8]]"]
        
        Extract["Extract label columns:<br/>non_label_columns = bboxes.shape[1] - num_label_fields<br/>for idx, label_field in enumerate(label_fields):<br/>    encoded = bboxes[:, non_label_columns + idx]"]
        Restore["LabelManager.restore_field()<br/>Decode labels back to original type"]
        Split["Split bboxes and labels:<br/>bboxes = bboxes[:, :non_label_columns]"]
        
        BboxesOut2["Output:<br/>bboxes = [[x1, y1, x2, y2],<br/>        [x3, y3, x4, y4]]<br/>class_labels = [0, 2]<br/>scores = [0.9, 0.8]"]
        
        BboxesIn2 --> Extract
        Extract --> Restore
        Restore --> Split
        Split --> BboxesOut2
    end
    
    style BboxesOut fill:#e1ffe1
    style BboxesOut2 fill:#e1ffe1
```

This approach ensures that labels "travel with" the bounding boxes through all transformations, maintaining consistency even when boxes are filtered or reordered.

**Sources:** [albumentations/core/utils.py:342-420](), [albumentations/core/label_manager.py]() (referenced)

## Empty Array Handling

The system uses the `@handle_empty_array` decorator to gracefully handle empty bbox/keypoint arrays:

```python
@handle_empty_array("bboxes")
def normalize_bboxes(bboxes: np.ndarray, shape: ShapeType) -> np.ndarray:
    # If bboxes is empty, decorator returns empty array immediately
    # Otherwise, proceeds with normalization
    ...
```

This pattern appears throughout the module for functions like:
- `normalize_bboxes` / `denormalize_bboxes`
- `convert_bboxes_to_albumentations` / `convert_bboxes_from_albumentations`
- `check_bboxes`
- `filter_bboxes`

**Sources:** [albumentations/core/bbox_utils.py:393-717](), [albumentations/augmentations/utils.py]() (decorator definition)

## Advanced Features

### Aspect Ratio Filtering

The `max_accept_ratio` parameter filters extremely elongated boxes:

```python
# In filter_bboxes
if max_accept_ratio is not None:
    aspect_ratios = np.maximum(widths / heights, heights / widths)
    valid_ratio = aspect_ratios <= max_accept_ratio
    # Only keep boxes meeting aspect ratio constraint
```

This prevents pathological cases where transforms create thin, elongated boxes that may not be useful for detection tasks.

**Sources:** [albumentations/core/bbox_utils.py:684-688]()

### Visibility-Based Filtering

The `min_visibility` parameter requires boxes to maintain a minimum fraction of their original area:

```python
# During filtering
if min_visibility > 0:
    visible_areas = calculate_bbox_areas_in_pixels(bboxes, shape)
    visibility_ratio = visible_areas / original_areas
    valid = visibility_ratio >= min_visibility
```

This is particularly useful after occlusion transforms (like `CoarseDropout`) where boxes may be partially covered.

**Sources:** [albumentations/core/bbox_utils.py:659-666]()

### Clipping vs. Filtering

The system provides two strategies for handling out-of-bounds boxes:

| Strategy | Parameter | Behavior | Use Case |
|----------|-----------|----------|----------|
| Clipping | `clip=True` | Constrains coordinates to [0, 1] | Preserve all boxes, adjust to valid range |
| Filtering | `filter_invalid_bboxes=True` | Removes boxes with invalid coordinates | Remove malformed annotations |

These can be combined for robust preprocessing:

```python
bbox_params = A.BboxParams(
    format='pascal_voc',
    clip=True,              # First clip to bounds
    filter_invalid_bboxes=True,  # Then remove any still-invalid boxes
    min_area=100           # Finally apply size threshold
)
```

**Sources:** [albumentations/core/bbox_utils.py:282-346](), [albumentations/core/bbox_utils.py:119-135]()

## Usage Examples

### Basic Bounding Box Pipeline

```python
import albumentations as A

transform = A.Compose([
    A.RandomCrop(width=512, height=512),
    A.HorizontalFlip(p=0.5),
], bbox_params=A.BboxParams(
    format='coco',
    label_fields=['class_labels'],
    min_area=1000,
    min_visibility=0.3
))

# Input in COCO format: [x, y, width, height]
transformed = transform(
    image=image,
    bboxes=[[10, 20, 100, 150], [200, 50, 80, 120]],
    class_labels=[1, 2]
)
# Output in COCO format with filtered boxes
```

### Multi-Field Annotations

```python
transform = A.Compose([
    A.Rotate(limit=45, p=1.0),
], bbox_params=A.BboxParams(
    format='pascal_voc',
    label_fields=['class_labels', 'scores', 'is_difficult'],
    check_each_transform=True
))

transformed = transform(
    image=image,
    bboxes=[[10, 10, 50, 50], [60, 60, 100, 100]],
    class_labels=[0, 1],
    scores=[0.95, 0.87],
    is_difficult=[False, True]
)
```

### Keypoint Pipeline

```python
transform = A.Compose([
    A.Affine(scale=1.2, rotate=15),
    A.CenterCrop(400, 400),
], keypoint_params=A.KeypointParams(
    format='xya',  # x, y, angle
    label_fields=['keypoint_labels'],
    check_each_transform=True
))

transformed = transform(
    image=image,
    keypoints=[[100, 150, 45], [200, 250, 90]],
    keypoint_labels=['left_eye', 'right_eye']
)
```

**Sources:** [tests/test_bbox.py:750-866](), [tests/test_core.py:299-385]()

---

# Page: Transforms

# Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/aug_definitions.py](tests/aug_definitions.py)

</details>



This page provides a comprehensive guide to transforms in Albumentations - the core building blocks for image augmentation pipelines. Transforms are classes that define specific augmentation operations (e.g., rotation, blur, color adjustment) that can be applied to images and associated data such as masks, bounding boxes, and keypoints.

For information about how transforms are composed into pipelines, see [Composition System](#2.1). For details on how transforms process bounding boxes and keypoints, see [Target Processing System](#2.3). For the base transform interfaces and lifecycle methods, see [Transform Interface](#2.2).

## Transform Class Hierarchy

All transforms inherit from a common base class and are categorized into three primary types based on what data they modify:

```mermaid
graph TB
    subgraph "Base Class"
        BasicTransform["BasicTransform<br/>albumentations/core/transforms_interface.py"]
    end
    
    subgraph "Transform Categories"
        ImageOnlyTransform["ImageOnlyTransform<br/>Modifies only pixel values"]
        DualTransform["DualTransform<br/>Modifies images and spatial targets"]
        Transform3D["Transform3D<br/>Modifies volumetric data"]
    end
    
    subgraph "Pixel-Level Transforms (60+)"
        ColorTransforms["Color Adjustments:<br/>HueSaturationValue<br/>RGBShift<br/>ColorJitter<br/>RandomBrightnessContrast"]
        BlurTransforms["Blur Operations:<br/>Blur, GaussianBlur<br/>MotionBlur, MedianBlur<br/>AdvancedBlur, Defocus"]
        NoiseTransforms["Noise Operations:<br/>GaussNoise, ISONoise<br/>MultiplicativeNoise<br/>SaltAndPepper"]
        WeatherTransforms["Weather Effects:<br/>RandomSnow, RandomRain<br/>RandomFog, RandomSunFlare<br/>RandomShadow, RandomGravel"]
        OtherPixel["Other Pixel Ops:<br/>Normalize, Solarize<br/>Posterize, Equalize<br/>CLAHE, ToGray"]
    end
    
    subgraph "Spatial-Level Transforms (50+)"
        GeometricTransforms["Geometric:<br/>Rotate, Affine, Perspective<br/>ShiftScaleRotate<br/>ElasticTransform"]
        CropTransforms["Crop:<br/>RandomCrop, CenterCrop<br/>RandomResizedCrop<br/>CropNonEmptyMaskIfExists"]
        FlipTransforms["Flip/Transpose:<br/>HorizontalFlip, VerticalFlip<br/>Transpose, RandomRotate90<br/>D4"]
        ResizeTransforms["Resize:<br/>Resize, RandomScale<br/>LongestMaxSize<br/>SmallestMaxSize"]
        DropoutTransforms["Dropout:<br/>CoarseDropout<br/>GridDropout<br/>MaskDropout"]
        PadTransforms["Padding:<br/>Pad, PadIfNeeded<br/>CropAndPad"]
    end
    
    subgraph "3D Transforms (6)"
        Crop3D["CenterCrop3D<br/>RandomCrop3D"]
        Pad3D["Pad3D<br/>PadIfNeeded3D"]
        Dropout3D["CoarseDropout3D"]
        Symmetry3D["CubicSymmetry"]
    end
    
    BasicTransform --> ImageOnlyTransform
    BasicTransform --> DualTransform
    BasicTransform --> Transform3D
    
    ImageOnlyTransform --> ColorTransforms
    ImageOnlyTransform --> BlurTransforms
    ImageOnlyTransform --> NoiseTransforms
    ImageOnlyTransform --> WeatherTransforms
    ImageOnlyTransform --> OtherPixel
    
    DualTransform --> GeometricTransforms
    DualTransform --> CropTransforms
    DualTransform --> FlipTransforms
    DualTransform --> ResizeTransforms
    DualTransform --> DropoutTransforms
    DualTransform --> PadTransforms
    
    Transform3D --> Crop3D
    Transform3D --> Pad3D
    Transform3D --> Dropout3D
    Transform3D --> Symmetry3D
```

**Sources**: [README.md:227-368](), [tests/aug_definitions.py:13-449]()

### Transform Category Characteristics

| Transform Type | Base Class | Modifies Image | Modifies Spatial Targets | Typical Use Cases | Target Declaration |
|----------------|------------|----------------|-------------------------|-------------------|-------------------|
| **Pixel-Level** | `ImageOnlyTransform` | ✓ | ✗ | Color adjustment, blur, noise, weather effects, normalization | `IMAGE`, `VOLUME` |
| **Spatial-Level** | `DualTransform` | ✓ | ✓ | Rotation, cropping, flipping, resizing, geometric distortions | `IMAGE`, `MASK`, `BBOXES`, `KEYPOINTS`, `VOLUME`, `MASK3D` |
| **3D-Specific** | `Transform3D` | ✓ (volumes) | ✓ (3D masks) | Medical imaging, video augmentation | `VOLUME`, `MASK3D` |

The key distinction is that **pixel-level transforms** leave spatial coordinates unchanged (masks, bboxes, keypoints pass through unmodified), while **spatial-level transforms** must update all spatial targets to maintain consistency with the transformed image.

**Sources**: [README.md:227-368]()

## Target System and Dispatch Mechanism

Transforms declare which data types they support via the `_targets` attribute and use the `_key2func` mapping to route data to appropriate methods:

```mermaid
graph LR
    subgraph "Target Types (Targets Enum)"
        T_IMAGE["IMAGE"]
        T_MASK["MASK"]
        T_BBOX["BBOXES"]
        T_KEYPOINT["KEYPOINTS"]
        T_VOLUME["VOLUME"]
        T_MASK3D["MASK3D"]
    end
    
    subgraph "Transform Declares Targets"
        TransformClass["Transform Class<br/>_targets attribute"]
    end
    
    subgraph "Dispatch Mechanism"
        KEY2FUNC["_key2func mapping<br/>Dict[str, str]"]
        APPLY["apply(image, **params)"]
        APPLY_MASK["apply_to_mask(mask, **params)"]
        APPLY_BBOX["apply_to_bboxes(bboxes, **params)"]
        APPLY_KP["apply_to_keypoints(kps, **params)"]
        APPLY_VOL["apply_to_volume(volume, **params)"]
        APPLY_M3D["apply_to_mask3d(mask3d, **params)"]
    end
    
    T_IMAGE --> TransformClass
    T_MASK --> TransformClass
    T_BBOX --> TransformClass
    T_KEYPOINT --> TransformClass
    T_VOLUME --> TransformClass
    T_MASK3D --> TransformClass
    
    TransformClass --> KEY2FUNC
    
    KEY2FUNC -->|"image"| APPLY
    KEY2FUNC -->|"mask"| APPLY_MASK
    KEY2FUNC -->|"bboxes"| APPLY_BBOX
    KEY2FUNC -->|"keypoints"| APPLY_KP
    KEY2FUNC -->|"volume"| APPLY_VOL
    KEY2FUNC -->|"mask3d"| APPLY_M3D
```

**Example: ImageOnlyTransform Target Declaration**

```python
# ImageOnlyTransform declares only IMAGE and VOLUME targets
_targets = (Targets.IMAGE, Targets.VOLUME)

# _key2func mapping routes data keys to methods
_key2func = {
    "image": "apply",
    "volume": "apply_to_volume"
}
```

**Example: DualTransform Target Declaration**

```python
# DualTransform declares all target types
_targets = (Targets.IMAGE, Targets.MASK, Targets.BBOXES, 
            Targets.KEYPOINTS, Targets.VOLUME, Targets.MASK3D)

# _key2func mapping routes data keys to methods
_key2func = {
    "image": "apply",
    "mask": "apply_to_mask",
    "bboxes": "apply_to_bboxes",
    "keypoints": "apply_to_keypoints",
    "volume": "apply_to_volume",
    "mask3d": "apply_to_mask3d"
}
```

This design allows the composition system to automatically apply transforms to all relevant data types by iterating over the keys present in the input dictionary and calling the appropriate method via `_key2func`.

**Sources**: High-level diagrams (Diagram 3), [albumentations/core/transforms_interface.py]()

## Transform Categories

Albumentations provides 70+ transforms organized into three categories. Each category is documented in detail in its respective sub-page:

| Category | Count | Sub-Page | Description |
|----------|-------|----------|-------------|
| **Pixel-Level** | 60+ | [Pixel-Level Transforms](#3.2) | Modify only pixel values without changing spatial coordinates |
| **Spatial-Level** | 50+ | [Geometric Transforms](#3.3), [Blur Transforms](#3.4), [Dropout Transforms](#3.5) | Modify both image and spatial targets simultaneously |
| **3D-Specific** | 6 | [3D Transforms](#3.6) | Specialized transforms for volumetric data |

## Pixel-Level Transform Catalog

Pixel-level transforms inherit from `ImageOnlyTransform` and modify only pixel values. These transforms are applied independently to each slice along the Z-axis for volumetric data.

### Color Adjustments

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `HueSaturationValue` | Adjust hue, saturation, and value | `hue_shift_limit`, `sat_shift_limit`, `val_shift_limit` |
| `RGBShift` | Shift RGB channels independently | `r_shift_limit`, `g_shift_limit`, `b_shift_limit` |
| `ColorJitter` | Random brightness, contrast, saturation, hue | `brightness`, `contrast`, `saturation`, `hue` |
| `RandomBrightnessContrast` | Random brightness and contrast | `brightness_limit`, `contrast_limit` |
| `RandomGamma` | Random gamma correction | `gamma_limit` |
| `ToGray` | Convert to grayscale | `method` (weighted, pca, from_lab) |
| `ToRGB` | Convert to RGB from grayscale | - |
| `ToSepia` | Apply sepia tone | - |
| `ChannelShuffle` | Randomly shuffle image channels | - |
| `ChannelDropout` | Drop color channels | `channel_drop_range`, `fill` |
| `InvertImg` | Invert pixel values | - |
| `Solarize` | Invert pixels above threshold | `threshold_range` |
| `Posterize` | Reduce bits per channel | `num_bits` |
| `Equalize` | Histogram equalization | `mode` (cv, pil), `by_channels` |
| `AutoContrast` | Maximize image contrast | `cutoff`, `ignore` |
| `CLAHE` | Contrast Limited Adaptive Histogram Equalization | `clip_limit`, `tile_grid_size` |
| `PlanckianJitter` | Simulate temperature shifts | `mode`, `temperature` |
| `FancyPCA` | PCA-based color augmentation | `alpha` |

### Blur Operations

Detailed in [Blur Transforms](#3.4). Summary:

| Transform | Purpose |
|-----------|---------|
| `Blur` | Average blur with rectangular kernel |
| `GaussianBlur` | Gaussian blur with specified sigma |
| `MedianBlur` | Median filter blur |
| `MotionBlur` | Directional motion blur |
| `GlassBlur` | Frosted glass effect |
| `AdvancedBlur` | Combination of blur types with rotation |
| `Defocus` | Bokeh defocus blur |
| `ZoomBlur` | Radial zoom blur effect |

### Noise Operations

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `GaussNoise` | Add Gaussian noise | `std_range`, `mean_range`, `per_channel` |
| `ISONoise` | Simulate camera sensor noise | `color_shift`, `intensity` |
| `MultiplicativeNoise` | Multiply by random noise | `multiplier`, `per_channel`, `elementwise` |
| `SaltAndPepper` | Salt-and-pepper noise | `amount`, `salt_vs_pepper` |
| `ShotNoise` | Poisson noise | `scale_range` |
| `AdditiveNoise` | Add various noise types | - |

### Weather Effects

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `RandomSnow` | Add snow effect | `snow_point_range`, `brightness_coeff` |
| `RandomRain` | Add rain effect | `slant_range`, `drop_length`, `drop_width`, `rain_type` |
| `RandomFog` | Add fog effect | `fog_coef_range`, `alpha_coef` |
| `RandomSunFlare` | Add sun flare effect | `flare_roi`, `angle_range`, `num_flare_circles_range` |
| `RandomShadow` | Add random shadows | `shadow_roi`, `num_shadows_limit`, `shadow_dimension` |
| `RandomGravel` | Add gravel effect to road | `gravel_roi`, `number_of_patches` |
| `Spatter` | Rain or mud spatter effect | `mode`, `mean`, `std`, `intensity` |

### Compression and Distortion

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `ImageCompression` | JPEG/WebP compression artifacts | `quality_range`, `compression_type` |
| `Downscale` | Downscale then upscale | `scale_range`, `interpolation_pair` |
| `RingingOvershoot` | Compression ringing artifacts | `blur_limit`, `cutoff` |
| `ChromaticAberration` | Color fringing effect | `primary_distortion_limit`, `mode` |

### Sharpening and Edge Effects

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `Sharpen` | Sharpen image | `alpha`, `lightness` |
| `UnsharpMask` | Unsharp masking | `blur_limit`, `sigma_limit`, `alpha`, `threshold` |
| `Emboss` | Emboss effect | `alpha`, `strength` |

### Other Pixel Operations

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `Normalize` | Normalize with mean/std | `mean`, `std`, `max_pixel_value` |
| `ToFloat` | Convert to float | `max_value` |
| `FromFloat` | Convert from float | `dtype`, `max_value` |
| `RandomToneCurve` | Apply random tone curve | `scale`, `per_channel` |
| `HistogramMatching` | Match histogram to reference | `reference_images`, `blend_ratio` |
| `FDA` | Fourier Domain Adaptation | `reference_images`, `beta_limit` |
| `PixelDistributionAdaptation` | Match pixel distributions | `reference_images` |
| `Superpixels` | Superpixel segmentation effect | `p_replace`, `n_segments` |
| `TextImage` | Overlay random text | `font_path`, `font_size_fraction_range` |
| `HEStain` | H&E staining for histopathology | `method`, `intensity_scale_range` |
| `Illumination` | Simulate illumination changes | - |
| `PlasmaBrightnessContrast` | Plasma-based brightness/contrast | `brightness_range`, `contrast_range` |
| `PlasmaShadow` | Plasma-based shadows | - |

**Sources**: [README.md:227-289](), [tests/aug_definitions.py:13-449]()

## Spatial-Level Transform Catalog

Spatial-level transforms inherit from `DualTransform` and modify both images and spatial targets. These transforms are applied independently to each slice along the Z-axis for volumetric data.

### Geometric Transforms

Detailed in [Geometric Transforms](#3.3). Summary:

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `Rotate` | Rotate by angle | `limit`, `interpolation`, `border_mode`, `fill`, `crop_border` |
| `SafeRotate` | Rotate without cropping | `limit`, `interpolation`, `border_mode`, `fill` |
| `Affine` | Affine transformation | `scale`, `translate_percent`, `rotate`, `shear`, `interpolation` |
| `ShiftScaleRotate` | Combined shift, scale, rotate | `shift_limit`, `scale_limit`, `rotate_limit`, `interpolation` |
| `Perspective` | Perspective transformation | `scale`, `keep_size`, `fit_output`, `interpolation` |
| `ElasticTransform` | Elastic deformation | `alpha`, `sigma`, `interpolation` |
| `GridDistortion` | Grid-based distortion | `num_steps`, `distort_limit`, `interpolation` |
| `OpticalDistortion` | Optical lens distortion | `distort_limit`, `interpolation` |
| `PiecewiseAffine` | Piecewise affine transformation | `scale`, `nb_rows`, `nb_cols`, `interpolation` |
| `ThinPlateSpline` | Thin plate spline deformation | `scale` |
| `GridElasticDeform` | Grid-based elastic deformation | `num_grid_xy`, `magnitude` |

### Flip and Rotation

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `HorizontalFlip` | Flip horizontally | - |
| `VerticalFlip` | Flip vertically | - |
| `Transpose` | Transpose image (swap H and W) | - |
| `RandomRotate90` | Rotate by 90° multiples | - |
| `D4` | Random D4 dihedral group transformation | - |
| `SquareSymmetry` | Apply square symmetry | - |

### Crop Transforms

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `RandomCrop` | Crop random region | `height`, `width` |
| `CenterCrop` | Crop center region | `height`, `width` |
| `Crop` | Crop specific coordinates | `x_min`, `y_min`, `x_max`, `y_max` |
| `RandomResizedCrop` | Crop and resize to fixed size | `size`, `scale`, `ratio`, `interpolation` |
| `RandomSizedCrop` | Crop with random size | `min_max_height`, `size`, `interpolation` |
| `CropNonEmptyMaskIfExists` | Crop region with non-empty mask | `height`, `width`, `ignore_values` |
| `RandomCropNearBBox` | Crop near bounding box | `max_part_shift`, `cropping_bbox_key` |
| `RandomCropFromBorders` | Crop from image borders | `crop_left`, `crop_right`, `crop_top`, `crop_bottom` |
| `AtLeastOneBBoxRandomCrop` | Crop ensuring at least one bbox | `height`, `width`, `erosion_factor` |
| `BBoxSafeRandomCrop` | Crop without cutting bboxes | `height`, `width`, `erosion_rate` |
| `RandomSizedBBoxSafeCrop` | Random-sized bbox-safe crop | `height`, `width`, `erosion_rate` |

### Resize Transforms

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `Resize` | Resize to fixed size | `height`, `width`, `interpolation` |
| `RandomScale` | Random scaling | `scale_limit`, `interpolation` |
| `LongestMaxSize` | Resize with max on longest side | `max_size`, `max_size_hw`, `interpolation` |
| `SmallestMaxSize` | Resize with max on smallest side | `max_size`, `interpolation` |

### Padding Transforms

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `Pad` | Add padding | `padding`, `border_mode`, `fill`, `fill_mask` |
| `PadIfNeeded` | Pad to minimum size | `min_height`, `min_width`, `position`, `border_mode`, `fill` |
| `CropAndPad` | Crop or pad | `px`, `percent`, `keep_size`, `interpolation` |

### Dropout Transforms

Detailed in [Dropout Transforms](#3.5). Summary:

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `CoarseDropout` | Drop rectangular regions | `num_holes_range`, `hole_height_range`, `hole_width_range`, `fill` |
| `GridDropout` | Drop grid cells | `ratio`, `holes_number_xy`, `shift_xy`, `fill` |
| `MaskDropout` | Drop regions from mask | `max_objects`, `fill`, `fill_mask` |
| `PixelDropout` | Drop individual pixels | `dropout_prob`, `per_channel`, `drop_value` |
| `ConstrainedCoarseDropout` | Coarse dropout on specific mask indices | `mask_indices` |

### Other Spatial Transforms

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `RandomGridShuffle` | Shuffle grid tiles | `grid` |
| `Morphological` | Morphological operations | `operation`, `kernel_size` |
| `Lambda` | Custom transform function | `image`, `mask`, `bbox`, `keypoint` functions |
| `NoOp` | No operation (passthrough) | - |
| `Erasing` | Random erasing | `scale`, `ratio`, `fill` |
| `OverlayElements` | Overlay image elements | `metadata_key` |
| `Mosaic` | Mosaic augmentation (YOLO-style) | `height`, `width`, `fill_value` |
| `XYMasking` | Mask X and Y axes regions | `num_masks_x`, `num_masks_y`, `mask_x_length`, `mask_y_length` |
| `TimeMasking` | Mask time dimension | `time_mask_param`, `num_masks` |
| `FrequencyMasking` | Mask frequency dimension | `freq_mask_param`, `num_masks` |
| `TimeReverse` | Reverse time dimension | - |

**Sources**: [README.md:291-350](), [tests/aug_definitions.py:13-449]()

## 3D Transform Catalog

3D transforms inherit from `Transform3D` and operate on volumetric data with shape `(D, H, W)` or `(D, H, W, C)` where D is depth.

| Transform | Purpose | Key Parameters | Targets |
|-----------|---------|----------------|---------|
| `CenterCrop3D` | Crop center of volume | `size` (depth, height, width) | VOLUME, MASK3D, KEYPOINTS |
| `RandomCrop3D` | Crop random region of volume | `size` (depth, height, width) | VOLUME, MASK3D, KEYPOINTS |
| `Pad3D` | Add 3D padding | `padding`, `fill`, `fill_mask` | VOLUME, MASK3D, KEYPOINTS |
| `PadIfNeeded3D` | Pad to minimum 3D size | `min_zyx`, `pad_divisor_zyx`, `position`, `fill` | VOLUME, MASK3D, KEYPOINTS |
| `CoarseDropout3D` | Drop 3D rectangular regions | `num_holes_range`, `hole_depth_range`, `hole_height_range`, `hole_width_range`, `fill` | VOLUME, MASK3D, KEYPOINTS |
| `CubicSymmetry` | Apply cubic symmetry operations | - | VOLUME, MASK3D, KEYPOINTS |

**Example 3D Transform Usage**:

```python
import albumentations as A

transform = A.Compose([
    A.RandomCrop3D(size=(32, 128, 128), p=0.5),
    A.CoarseDropout3D(
        num_holes_range=(1, 3),
        hole_depth_range=(0.1, 0.2),
        hole_height_range=(0.1, 0.2),
        hole_width_range=(0.1, 0.2),
        fill=0,
        p=0.5
    ),
    A.PadIfNeeded3D(min_zyx=(40, 256, 256), fill=0, p=1.0)
])

# Apply to volume and 3D mask
result = transform(volume=volume, mask3d=mask3d)
```

**Sources**: [README.md:352-368](), [tests/aug_definitions.py:434-439]()

## Common Transform Parameters

Most transforms share common parameters that control their behavior:

### Probability Parameter

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `p` | `float` | `0.5` | Probability of applying the transform (range: 0.0 to 1.0) |

**Example**:
```python
# Apply horizontal flip with 80% probability
A.HorizontalFlip(p=0.8)

# Always apply normalization
A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225], p=1.0)
```

### Interpolation Parameter

Used by geometric transforms to control resampling quality:

| Value | OpenCV Constant | Description | Speed | Quality |
|-------|----------------|-------------|-------|---------|
| 0 | `cv2.INTER_NEAREST` | Nearest neighbor | Fastest | Lowest |
| 1 | `cv2.INTER_LINEAR` | Bilinear | Fast | Good |
| 2 | `cv2.INTER_CUBIC` | Bicubic | Medium | Better |
| 3 | `cv2.INTER_AREA` | Area-based | Medium | Better for downsampling |
| 4 | `cv2.INTER_LANCZOS4` | Lanczos | Slowest | Best |

**Example**:
```python
# High-quality rotation
A.Rotate(limit=45, interpolation=cv2.INTER_CUBIC, p=1.0)

# Fast resize for real-time applications
A.Resize(height=256, width=256, interpolation=cv2.INTER_NEAREST, p=1.0)
```

### Border Mode Parameter

Controls how pixels outside image boundaries are handled:

| Value | OpenCV Constant | Description |
|-------|----------------|-------------|
| 0 | `cv2.BORDER_CONSTANT` | Fill with constant value (specified by `fill`) |
| 1 | `cv2.BORDER_REPLICATE` | Replicate edge pixels |
| 2 | `cv2.BORDER_REFLECT` | Reflect pixels at border |
| 3 | `cv2.BORDER_WRAP` | Wrap around to opposite edge |
| 4 | `cv2.BORDER_REFLECT_101` | Reflect without repeating edge pixel |

**Example**:
```python
# Rotate with constant border fill
A.Rotate(
    limit=30,
    border_mode=cv2.BORDER_CONSTANT,
    fill=0,  # Fill with black
    p=1.0
)

# Rotate with edge reflection
A.Rotate(
    limit=30,
    border_mode=cv2.BORDER_REFLECT_101,
    p=1.0
)
```

### Fill Parameters

| Parameter | Type | Description | Applies To |
|-----------|------|-------------|------------|
| `fill` | `int` or `tuple` | Value to fill empty regions in image | Images |
| `fill_mask` | `int` or `tuple` | Value to fill empty regions in mask | Masks |
| `mask_fill_value` | `int` | Value to fill empty regions (alternative name) | Masks |

**Example**:
```python
# RGB image with gray border
A.Rotate(
    limit=30,
    border_mode=cv2.BORDER_CONSTANT,
    fill=(128, 128, 128),  # Gray in RGB
    fill_mask=255,  # White in mask
    p=1.0
)
```

**Sources**: [tests/aug_definitions.py:13-449]()

## Transform Lifecycle and Execution

The following diagram shows how a transform is executed when called by the composition system:

```mermaid
sequenceDiagram
    participant Compose as "A.Compose"
    participant Transform as "Transform Instance"
    participant GetParams as "get_params_dependent_on_data()"
    participant GetTransformInit as "get_params()"
    participant ApplyImage as "apply(image, **params)"
    participant ApplyMask as "apply_to_mask(mask, **params)"
    participant ApplyBBox as "apply_to_bboxes(bboxes, **params)"
    participant ApplyKP as "apply_to_keypoints(kps, **params)"
    participant Functional as "Functional Layer<br/>(fgeometric, fpixel, etc.)"
    
    Compose->>Transform: __call__(force_apply=False, **data)
    
    Note over Transform: Check probability p<br/>Generate random number
    
    alt Transform should apply
        Transform->>GetParams: Generate random parameters
        Note over GetParams: Called once per transform application<br/>e.g., random angle, scale, shift
        GetParams-->>Transform: params dict
        
        Transform->>GetTransformInit: get_params()
        Note over GetTransformInit: Get image-dependent params<br/>e.g., image shape, dtype
        GetTransformInit-->>Transform: additional params
        
        Note over Transform: Merge params
        
        loop For each target in data
            alt target == "image"
                Transform->>ApplyImage: apply(image, **params)
                ApplyImage->>Functional: Call functional implementation
                Functional-->>ApplyImage: transformed_image
                ApplyImage-->>Transform: transformed_image
            else target == "mask"
                Transform->>ApplyMask: apply_to_mask(mask, **params)
                ApplyMask->>Functional: Call functional implementation
                Functional-->>ApplyMask: transformed_mask
                ApplyMask-->>Transform: transformed_mask
            else target == "bboxes"
                Transform->>ApplyBBox: apply_to_bboxes(bboxes, **params)
                ApplyBBox->>Functional: Call functional implementation
                Functional-->>ApplyBBox: transformed_bboxes
                ApplyBBox-->>Transform: transformed_bboxes
            else target == "keypoints"
                Transform->>ApplyKP: apply_to_keypoints(kps, **params)
                ApplyKP->>Functional: Call functional implementation
                Functional-->>ApplyKP: transformed_kps
                ApplyKP-->>Transform: transformed_kps
            end
        end
        
        Transform-->>Compose: transformed_data
    else Transform should not apply
        Transform-->>Compose: original_data (unchanged)
    end
```

### Parameter Generation Methods

| Method | When Called | Purpose | Example |
|--------|-------------|---------|---------|
| `get_params_dependent_on_data()` | Once per transform application | Generate random parameters that depend on input data | `RandomCrop` calculates valid crop coordinates based on image size |
| `get_params()` | Once per transform application | Generate random parameters independent of data | `Rotate` generates random angle within `limit` range |
| `get_transform_init_args_names()` | During serialization | Return list of constructor argument names | Used by `to_dict()` for serialization |

**Example: HorizontalFlip**

```python
class HorizontalFlip(DualTransform):
    # No parameters to generate - deterministic flip
    
    def apply(self, img, **params):
        return fgeometric.hflip(img)
    
    def apply_to_bbox(self, bbox, **params):
        return fgeometric.bbox_hflip(bbox, **params)
    
    def apply_to_keypoint(self, keypoint, **params):
        return fgeometric.keypoint_hflip(keypoint, **params)
```

**Example: Rotate**

```python
class Rotate(DualTransform):
    def __init__(self, limit=90, interpolation=cv2.INTER_LINEAR,
                 border_mode=cv2.BORDER_REFLECT_101, fill=0, 
                 crop_border=False, p=0.5):
        super().__init__(p=p)
        self.limit = to_tuple(limit)
        self.interpolation = interpolation
        self.border_mode = border_mode
        self.fill = fill
        self.crop_border = crop_border
    
    def get_params(self):
        # Generate random angle within limit range
        return {"angle": random.uniform(self.limit[0], self.limit[1])}
    
    def apply(self, img, angle=0, interpolation=cv2.INTER_LINEAR, **params):
        return fgeometric.rotate(img, angle, interpolation, 
                                self.border_mode, self.fill)
    
    def apply_to_bbox(self, bbox, angle=0, **params):
        return fgeometric.bbox_rotate(bbox, angle, **params)
    
    def apply_to_keypoint(self, keypoint, angle=0, **params):
        return fgeometric.keypoint_rotate(keypoint, angle, **params)
```

**Sources**: High-level diagrams (Diagram 2), [albumentations/core/transforms_interface.py]()

## Transform Application Examples

### Example 1: Basic Pixel-Level Transform Pipeline

```python
import albumentations as A

# Pixel-level transforms don't modify spatial targets
transform = A.Compose([
    A.RandomBrightnessContrast(
        brightness_limit=0.2,
        contrast_limit=0.2,
        p=0.8
    ),
    A.HueSaturationValue(
        hue_shift_limit=20,
        sat_shift_limit=30,
        val_shift_limit=20,
        p=0.8
    ),
    A.GaussianBlur(blur_limit=(3, 7), p=0.5),
    A.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
        p=1.0
    )
])

# Bboxes and keypoints pass through unchanged
result = transform(image=image, bboxes=bboxes, keypoints=keypoints)
# result["bboxes"] == bboxes (unchanged)
# result["keypoints"] == keypoints (unchanged)
```

### Example 2: Spatial-Level Transform Pipeline

```python
import albumentations as A

# Spatial-level transforms modify all targets
transform = A.Compose([
    A.RandomResizedCrop(
        size=(512, 512),
        scale=(0.8, 1.0),
        ratio=(0.9, 1.1),
        p=1.0
    ),
    A.HorizontalFlip(p=0.5),
    A.Rotate(limit=15, border_mode=cv2.BORDER_CONSTANT, fill=0, p=0.5),
    A.CoarseDropout(
        num_holes_range=(1, 3),
        hole_height_range=(0.1, 0.2),
        hole_width_range=(0.1, 0.2),
        fill=0,
        p=0.5
    )
], bbox_params=A.BboxParams(format='coco', min_visibility=0.3))

# All targets are transformed consistently
result = transform(image=image, mask=mask, bboxes=bboxes, keypoints=keypoints)
# All outputs are transformed versions of inputs
```

### Example 3: Mixed Pipeline

```python
import albumentations as A

# Combine pixel-level and spatial-level transforms
transform = A.Compose([
    # Spatial transforms first
    A.RandomCrop(height=256, width=256, p=1.0),
    A.HorizontalFlip(p=0.5),
    A.ShiftScaleRotate(
        shift_limit=0.1,
        scale_limit=0.1,
        rotate_limit=30,
        border_mode=cv2.BORDER_REFLECT_101,
        p=0.8
    ),
    
    # Pixel-level transforms after
    A.RandomBrightnessContrast(p=0.8),
    A.GaussianBlur(blur_limit=(3, 7), p=0.3),
    A.RandomSnow(snow_point_range=(0.1, 0.3), p=0.2),
    
    # Normalization last
    A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225], p=1.0)
])
```

**Sources**: [README.md:169-187](), [tests/aug_definitions.py:13-449]()

## Transform Selection Guide

The following table helps choose appropriate transforms based on your use case:

| Use Case | Recommended Categories | Example Transforms |
|----------|----------------------|-------------------|
| **Classification** | Pixel-level, basic spatial | `RandomBrightnessContrast`, `HorizontalFlip`, `RandomCrop`, `Normalize` |
| **Object Detection** | Spatial-level preserving objects | `RandomResizedCrop`, `HorizontalFlip`, `ShiftScaleRotate`, `RandomBrightnessContrast` |
| **Semantic Segmentation** | All DualTransforms | `RandomCrop`, `Rotate`, `ElasticTransform`, `RandomBrightnessContrast` |
| **Instance Segmentation** | Spatial-level with careful bbox handling | `RandomResizedCrop`, `Affine`, `CoarseDropout` with bbox filtering |
| **Keypoint Detection** | Spatial-level with keypoint support | `Affine`, `Perspective`, `ElasticTransform`, `HorizontalFlip` |
| **Medical Imaging (2D)** | Pixel-level + conservative spatial | `CLAHE`, `Normalize`, `HorizontalFlip`, `VerticalFlip`, `RandomRotate90` |
| **Medical Imaging (3D)** | 3D transforms | `RandomCrop3D`, `PadIfNeeded3D`, `CoarseDropout3D`, `CubicSymmetry` |
| **Weather Robustness** | Weather effects | `RandomSnow`, `RandomRain`, `RandomFog`, `RandomSunFlare` |
| **Noise Robustness** | Noise and blur | `GaussNoise`, `ISONoise`, `GaussianBlur`, `MotionBlur` |
| **Domain Adaptation** | Advanced pixel-level | `FDA`, `HistogramMatching`, `PixelDistributionAdaptation` |

### Transform Compatibility Matrix

| Transform Type | Works with Images | Works with Masks | Works with BBoxes | Works with Keypoints | Works with Volumes | Works with Mask3D |
|----------------|------------------|------------------|-------------------|----------------------|-------------------|-------------------|
| **Pixel-Level** (ImageOnlyTransform) | ✓ | Pass-through | Pass-through | Pass-through | ✓ | Pass-through |
| **Spatial-Level** (DualTransform) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **3D-Specific** (Transform3D) | - | - | - | ✓ | ✓ | ✓ |

**Sources**: [README.md:94-201]()

## Performance Considerations

Transform performance varies significantly based on implementation:

### Fast Transforms (>10,000 images/sec)
- Simple operations: `HorizontalFlip`, `VerticalFlip`, `Transpose`
- Channel operations: `ChannelShuffle`, `ToGray`
- Brightness/Contrast: `RandomBrightnessContrast`, `Contrast`
- Crops without resize: `RandomCrop`, `CenterCrop`

### Medium Transforms (1,000-10,000 images/sec)
- Geometric: `Rotate`, `Affine`, `Perspective`
- Resize operations: `Resize`, `RandomScale`
- Blur: `GaussianBlur`, `MotionBlur`
- Noise: `GaussNoise`

### Slow Transforms (<1,000 images/sec)
- Complex geometric: `ElasticTransform`, `PiecewiseAffine`
- Advanced blur: `GlassBlur`, `AdvancedBlur`
- Weather effects: `RandomSnow`, `RandomRain`, `RandomFog`
- Domain adaptation: `FDA`, `HistogramMatching`

**Tip**: Place slow transforms early in the pipeline with lower probabilities to maximize throughput.

**Sources**: [README.md:388-472]()

## Related Pages

- [Transform Categories Overview](#3.1) - Detailed taxonomy and selection guidance
- [Pixel-Level Transforms](#3.2) - Complete documentation of pixel-level transforms
- [Geometric Transforms](#3.3) - Detailed geometric transform documentation
- [Blur Transforms](#3.4) - Blur-specific transforms
- [Dropout Transforms](#3.5) - Dropout and occlusion transforms
- [3D Transforms](#3.6) - Volumetric data transforms
- [Transform Interface](#2.2) - Base classes and lifecycle methods
- [Composition System](#2.1) - How to combine transforms into pipelines
- [Target Processing System](#2.3) - Bbox and keypoint processing details

---

# Page: Transform Categories Overview

# Transform Categories Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/aug_definitions.py](tests/aug_definitions.py)
- [tests/test_transforms.py](tests/test_transforms.py)

</details>



## Purpose and Scope

This document provides a comprehensive taxonomy of transforms in Albumentations, organized by their functional categories and target compatibility. It explains the distinction between pixel-level, spatial-level, and 3D transforms, describes the target type system (IMAGE, MASK, BBOX, KEYPOINTS, VOLUME, MASK3D), documents common transform parameters, and provides guidance on selecting appropriate transforms for different augmentation tasks.

For details on the transform interface and lifecycle methods, see [Transform Interface](#2.2). For specific transform implementations, see sections [Pixel-Level Transforms](#3.2), [Geometric Transforms](#3.3), [Blur Transforms](#3.4), [Dropout Transforms](#3.5), and [3D Transforms](#3.6).

## Transform Class Hierarchy

Albumentations organizes transforms into a three-level class hierarchy based on their fundamental behavior and target compatibility.

```mermaid
graph TB
    BasicTransform["BasicTransform<br/>albumentations/core/transforms_interface.py"]
    
    ImageOnlyTransform["ImageOnlyTransform<br/>Modifies pixels only"]
    DualTransform["DualTransform<br/>Modifies images + spatial targets"]
    Transform3D["Transform3D<br/>Volumetric operations"]
    
    BasicTransform --> ImageOnlyTransform
    BasicTransform --> DualTransform
    BasicTransform --> Transform3D
    
    PixelExamples["Color/Blur/Noise Transforms<br/>~60+ transforms<br/>- HueSaturationValue<br/>- GaussianBlur<br/>- GaussNoise<br/>- RandomFog<br/>- CLAHE"]
    
    SpatialExamples["Geometric/Crop/Flip Transforms<br/>~50+ transforms<br/>- Rotate, Affine<br/>- RandomCrop, CenterCrop<br/>- HorizontalFlip<br/>- CoarseDropout<br/>- Perspective"]
    
    VolumeExamples["3D Volume Transforms<br/>6 transforms<br/>- CenterCrop3D<br/>- RandomCrop3D<br/>- CoarseDropout3D<br/>- Pad3D<br/>- CubicSymmetry"]
    
    ImageOnlyTransform --> PixelExamples
    DualTransform --> SpatialExamples
    Transform3D --> VolumeExamples
    
    TargetsImage["_targets = {Targets.IMAGE,<br/>Targets.VOLUME}"]
    TargetsAll["_targets = {Targets.IMAGE,<br/>Targets.MASK,<br/>Targets.BBOXES,<br/>Targets.KEYPOINTS,<br/>Targets.VOLUME,<br/>Targets.MASK3D}"]
    Targets3D["_targets = {Targets.VOLUME,<br/>Targets.MASK3D}"]
    
    ImageOnlyTransform -.-> TargetsImage
    DualTransform -.-> TargetsAll
    Transform3D -.-> Targets3D
```

**Sources:** [README.md:227-368](), [albumentations/core/transforms_interface.py]()

### BasicTransform

The root base class that defines the common interface for all transforms. It provides:
- Probability control via the `p` parameter
- Random state management (`random_generator`, `py_random`)
- Target dispatch mechanism via `_targets` and `_key2func`
- Serialization support (`to_dict()`, `from_dict()`)

**Sources:** [albumentations/core/transforms_interface.py]()

### ImageOnlyTransform

Transforms that modify only pixel values, leaving spatial annotations unchanged. These transforms:
- Declare support for `Targets.IMAGE` and `Targets.VOLUME`
- Pass through masks, bounding boxes, and keypoints unmodified
- Include color adjustments, blur operations, noise additions, and weather effects
- Are applied slice-by-slice for volumetric data along the Z-axis

**Sources:** [README.md:227-289](), [tests/test_transforms.py:232-272]()

### DualTransform

Transforms that modify both images and spatial targets simultaneously to maintain geometric consistency. These transforms:
- Declare support for all six target types
- Implement specialized methods: `apply_to_mask()`, `apply_to_bboxes()`, `apply_to_keypoints()`
- Include geometric operations, crops, resizes, flips, and spatial dropout
- Must maintain coordinate correspondence between images and annotations

**Sources:** [README.md:291-350](), [tests/test_transforms.py:53-96]()

### Transform3D

Specialized transforms for volumetric medical imaging and video data. These transforms:
- Operate on `(D,H,W,C)` volumes and `(D,H,W)` 3D masks
- Declare support for `Targets.VOLUME` and `Targets.MASK3D`
- Include 3D-specific operations like `CubicSymmetry` and volumetric crops
- Currently limited to 6 transforms

**Sources:** [README.md:352-368](), [tests/aug_definitions.py:434-439]()

## Transform Categories

### Pixel-Level Transforms (ImageOnlyTransform)

Pixel-level transforms modify image intensities without changing spatial structure. The key property is that **masks, bounding boxes, and keypoints pass through unmodified**.

#### Categories by Visual Effect

| Category | Transforms | Primary Use Cases |
|----------|-----------|-------------------|
| **Color** | `HueSaturationValue`, `RGBShift`, `ColorJitter`, `RandomBrightnessContrast`, `RandomGamma`, `ToGray` | Color-invariant model training, simulating lighting variations |
| **Blur** | `Blur`, `GaussianBlur`, `MotionBlur`, `MedianBlur`, `GlassBlur`, `AdvancedBlur`, `Defocus`, `ZoomBlur` | Simulating focus issues, motion artifacts, image quality degradation |
| **Noise** | `GaussNoise`, `ISONoise`, `MultiplicativeNoise`, `ShotNoise`, `SaltAndPepper`, `AdditiveNoise` | Sensor noise simulation, robustness to noisy inputs |
| **Weather** | `RandomSnow`, `RandomRain`, `RandomFog`, `RandomSunFlare`, `RandomShadow`, `RandomGravel` | Outdoor scene robustness, autonomous vehicle applications |
| **Compression** | `ImageCompression`, `Downscale` | Simulating low-quality images, JPEG artifacts |
| **Histogram** | `CLAHE`, `Equalize`, `AutoContrast`, `Posterize`, `Solarize` | Enhancing contrast, histogram manipulation |
| **Advanced** | `FancyPCA`, `PlanckianJitter`, `ChannelShuffle`, `ChannelDropout`, `Sharpen`, `Emboss` | Domain-specific augmentations |

**Sources:** [README.md:227-289](), [tests/aug_definitions.py:13-36]()

#### Volumetric Data Behavior

For volumetric data, pixel-level transforms are applied independently to each slice along the Z-axis (depth dimension). This maintains slice-by-slice consistency while allowing different augmentations per slice.

**Sources:** [README.md:229]()

#### Implementation Example

```python
# Pixel-level transforms modify only image pixels
transform = A.Compose([
    A.RandomBrightnessContrast(p=0.5),
    A.GaussianBlur(blur_limit=(3, 7), p=0.3),
    A.GaussNoise(std_range=(0.0, 0.05), p=0.2),
])

# Bboxes and keypoints pass through unchanged
result = transform(image=image, mask=mask, bboxes=bboxes, keypoints=keypoints)
# result["bboxes"] == bboxes  (unchanged)
# result["keypoints"] == keypoints  (unchanged)
# result["mask"] == mask  (unchanged for ImageOnlyTransform)
```

**Sources:** [tests/test_transforms.py:232-272]()

### Spatial-Level Transforms (DualTransform)

Spatial-level transforms modify both images and spatial targets to maintain geometric consistency. All annotations (masks, bboxes, keypoints) are transformed alongside the image.

```mermaid
graph TB
    subgraph "DualTransform Subgraph"
        Input["Input Data<br/>image, mask, bboxes, keypoints"]
        
        Apply["apply(image)<br/>Transform image pixels"]
        ApplyMask["apply_to_mask(mask)<br/>Transform mask with interpolation"]
        ApplyBbox["apply_to_bboxes(bboxes)<br/>Transform box coordinates"]
        ApplyKP["apply_to_keypoints(keypoints)<br/>Transform point coordinates"]
        
        Output["Output Data<br/>All geometrically consistent"]
    end
    
    Input --> Apply
    Input --> ApplyMask
    Input --> ApplyBbox
    Input --> ApplyKP
    
    Apply --> Output
    ApplyMask --> Output
    ApplyBbox --> Output
    ApplyKP --> Output
    
    ParamsNode["get_params_dependent_on_data()<br/>Generate random parameters"]
    ParamsNode --> Apply
    ParamsNode --> ApplyMask
    ParamsNode --> ApplyBbox
    ParamsNode --> ApplyKP
```

**Sources:** [albumentations/core/transforms_interface.py](), [tests/test_transforms.py:1285-1312]()

#### Categories by Geometric Operation

| Category | Transforms | Key Properties |
|----------|-----------|----------------|
| **Rotation** | `Rotate`, `SafeRotate`, `RandomRotate90` | Angle-based transformations, border handling |
| **Affine** | `Affine`, `ShiftScaleRotate`, `PiecewiseAffine` | Combined translation/scale/rotation/shear |
| **Perspective** | `Perspective`, `ThinPlateSpline` | Non-affine distortions |
| **Flip** | `HorizontalFlip`, `VerticalFlip`, `Transpose`, `D4` | Deterministic mirroring operations |
| **Crop** | `RandomCrop`, `CenterCrop`, `RandomResizedCrop`, `CropNonEmptyMaskIfExists`, `RandomCropNearBBox` | Region extraction with annotation updates |
| **Resize** | `Resize`, `LongestMaxSize`, `SmallestMaxSize`, `RandomScale` | Resolution changes |
| **Padding** | `PadIfNeeded`, `Pad`, `CropAndPad` | Border expansion |
| **Distortion** | `ElasticTransform`, `GridDistortion`, `OpticalDistortion`, `GridElasticDeform` | Local warping effects |
| **Dropout** | `CoarseDropout`, `GridDropout`, `MaskDropout`, `ConstrainedCoarseDropout` | Regional masking with spatial awareness |

**Sources:** [README.md:291-350](), [tests/aug_definitions.py:93-274]()

#### Interpolation and Border Modes

Spatial transforms require careful handling of image resampling and border regions:

| Parameter | Common Values | Purpose |
|-----------|--------------|---------|
| `interpolation` | `cv2.INTER_LINEAR` (default), `cv2.INTER_NEAREST`, `cv2.INTER_CUBIC`, `cv2.INTER_AREA` | Controls pixel resampling quality |
| `mask_interpolation` | `cv2.INTER_NEAREST` (recommended) | Prevents interpolation artifacts in masks |
| `border_mode` | `cv2.BORDER_CONSTANT`, `cv2.BORDER_REFLECT_101`, `cv2.BORDER_REFLECT`, `cv2.BORDER_WRAP` | Defines out-of-bounds pixel behavior |
| `fill` | Integer or tuple | Constant value for `BORDER_CONSTANT` mode (image) |
| `fill_mask` | Integer | Constant value for `BORDER_CONSTANT` mode (mask) |

**Sources:** [tests/test_transforms.py:73-96](), [tests/aug_definitions.py:93-274]()

#### Critical: Mask Interpolation

**Always use `cv2.INTER_NEAREST` for masks** to prevent interpolation artifacts that introduce invalid class labels:

```python
# Correct: Binary/semantic masks remain discrete
transform = A.Compose([
    A.Rotate(limit=45, interpolation=cv2.INTER_LINEAR, 
             mask_interpolation=cv2.INTER_NEAREST, p=1),
])

# After transformation, mask contains only original class values
mask = np.array([[0, 1], [1, 0]])  # Binary mask
result = transform(image=image, mask=mask)["mask"]
np.unique(result["mask"])  # [0, 1] - no intermediate values
```

**Sources:** [tests/test_transforms.py:73-96, 136-148]()

### 3D Transforms (Transform3D)

3D transforms operate on volumetric data with shape `(D, H, W)` or `(D, H, W, C)` for volumes and `(D, H, W)` for 3D masks, where D is depth, H is height, W is width, and C is channels.

#### Available 3D Transforms

| Transform | Purpose | Key Parameters |
|-----------|---------|----------------|
| `CenterCrop3D` | Extract centered region from volume | `size=(d, h, w)` |
| `RandomCrop3D` | Extract random region from volume | `size=(d, h, w)` |
| `Pad3D` | Add padding to volume | `padding=(d, h, w)` or single value |
| `PadIfNeeded3D` | Conditional padding to minimum size | `min_zyx=(d, h, w)`, `pad_divisor_zyx` |
| `CoarseDropout3D` | 3D hole masking | `num_holes_range`, `hole_depth_range`, `hole_height_range`, `hole_width_range` |
| `CubicSymmetry` | Apply cubic symmetry operations | Rotation/reflection in 3D |

**Sources:** [README.md:352-368](), [tests/aug_definitions.py:434-439]()

#### 3D Transform Example

```python
# 3D volume augmentation pipeline
transform = A.Compose([
    A.RandomCrop3D(size=(32, 128, 128), p=1.0),
    A.CoarseDropout3D(
        num_holes_range=(1, 3),
        hole_depth_range=(0.1, 0.2),
        hole_height_range=(0.1, 0.2),
        hole_width_range=(0.1, 0.2),
        fill=0,
        p=0.5
    ),
    A.CubicSymmetry(p=0.3),
])

# Apply to volume and mask3d
result = transform(volume=volume, mask3d=mask3d)
```

**Sources:** [tests/aug_definitions.py:434-439]()

## Target Type System

Albumentations uses an enum-based target system to declare which data types each transform supports. This enables automatic dispatch and validation.

```mermaid
graph LR
    subgraph "Target Types Enum"
        IMAGE["Targets.IMAGE"]
        MASK["Targets.MASK"]
        BBOXES["Targets.BBOXES"]
        KEYPOINTS["Targets.KEYPOINTS"]
        VOLUME["Targets.VOLUME"]
        MASK3D["Targets.MASK3D"]
    end
    
    subgraph "Transform Classes"
        ImageOnly["ImageOnlyTransform<br/>_targets = {IMAGE, VOLUME}"]
        Dual["DualTransform<br/>_targets = {IMAGE, MASK,<br/>BBOXES, KEYPOINTS,<br/>VOLUME, MASK3D}"]
        T3D["Transform3D<br/>_targets = {VOLUME, MASK3D}"]
    end
    
    subgraph "Apply Methods"
        ApplyImage["apply(image)"]
        ApplyMask["apply_to_mask(mask)"]
        ApplyBboxes["apply_to_bboxes(bboxes)"]
        ApplyKeypoints["apply_to_keypoints(keypoints)"]
        ApplyVolume["apply_to_volume(volume)"]
        ApplyMask3D["apply_to_mask3d(mask3d)"]
    end
    
    IMAGE -.-> ApplyImage
    MASK -.-> ApplyMask
    BBOXES -.-> ApplyBboxes
    KEYPOINTS -.-> ApplyKeypoints
    VOLUME -.-> ApplyVolume
    MASK3D -.-> ApplyMask3D
    
    ImageOnly --> IMAGE
    ImageOnly --> VOLUME
    
    Dual --> IMAGE
    Dual --> MASK
    Dual --> BBOXES
    Dual --> KEYPOINTS
    Dual --> VOLUME
    Dual --> MASK3D
    
    T3D --> VOLUME
    T3D --> MASK3D
```

**Sources:** [albumentations/core/transforms_interface.py]()

### Target Dispatch Mechanism

Each transform declares its supported targets via the `_targets` class attribute. The base class uses the `_key2func` mapping to route data keys to appropriate `apply_*` methods:

```python
# Example: DualTransform declaration
class DualTransform(BasicTransform):
    _targets = (Targets.IMAGE, Targets.MASK, Targets.BBOXES, 
                Targets.KEYPOINTS, Targets.VOLUME, Targets.MASK3D)
    
    @property
    def _key2func(self):
        return {
            "image": self.apply,
            "mask": self.apply_to_mask,
            "masks": self.apply_to_masks,
            "bboxes": self.apply_to_bboxes,
            "keypoints": self.apply_to_keypoints,
            "volume": self.apply_to_volume,
            "mask3d": self.apply_to_mask3d,
        }
```

**Sources:** [albumentations/core/transforms_interface.py]()

### Target Compatibility Table

The table below shows which transforms support which targets. Most spatial transforms support all targets, while pixel-level transforms only support IMAGE and VOLUME:

| Transform Category | IMAGE | MASK | BBOXES | KEYPOINTS | VOLUME | MASK3D |
|-------------------|:-----:|:----:|:------:|:---------:|:------:|:------:|
| Pixel-level (ImageOnlyTransform) | ✓ | — | — | — | ✓ | — |
| Spatial-level (DualTransform) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 3D-specific (Transform3D) | — | — | — | — | ✓ | ✓ |

**Note:** Some specialized transforms like `Mosaic` and `OverlayElements` have limited target support. Consult the individual transform documentation for details.

**Sources:** [README.md:291-368]()

## Common Transform Parameters

### Universal Parameters (All Transforms)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `p` | `float` | `1.0` | Probability of applying the transform (0.0 to 1.0) |
| `always_apply` | `bool` | `False` | If `True`, apply regardless of `p` (deprecated, use `p=1.0`) |

**Sources:** [albumentations/core/transforms_interface.py]()

### Spatial Transform Parameters

| Parameter | Type | Common Values | Description |
|-----------|------|---------------|-------------|
| `interpolation` | `int` | `cv2.INTER_LINEAR` | Resampling method for images |
| `mask_interpolation` | `int` | `cv2.INTER_NEAREST` | Resampling method for masks (use NEAREST!) |
| `border_mode` | `int` | `cv2.BORDER_REFLECT_101` | Out-of-bounds pixel handling |
| `fill` | `int` or `tuple` | `0` | Fill value for `BORDER_CONSTANT` (images) |
| `fill_mask` | `int` | `0` | Fill value for `BORDER_CONSTANT` (masks) |

**Sources:** [tests/aug_definitions.py:93-274]()

### Interpolation Methods

```mermaid
graph TD
    Choice["Interpolation Method Choice"]
    
    Quality["High Quality Needed?"]
    Speed["Speed Critical?"]
    Semantic["Semantic/Binary Data?"]
    
    Choice --> Quality
    Choice --> Speed
    Choice --> Semantic
    
    Quality -->|Yes| CUBIC["cv2.INTER_CUBIC<br/>Bicubic interpolation<br/>Smooth, high quality"]
    Quality -->|No| LINEAR["cv2.INTER_LINEAR<br/>Bilinear interpolation<br/>Default, balanced"]
    
    Speed -->|Yes| NEAREST["cv2.INTER_NEAREST<br/>Nearest neighbor<br/>Fast, aliased"]
    Speed -->|No| LINEAR2["cv2.INTER_LINEAR<br/>or INTER_CUBIC"]
    
    Semantic -->|Yes| NEAREST2["cv2.INTER_NEAREST<br/>REQUIRED for masks<br/>Preserves discrete values"]
    Semantic -->|No| LINEAR3["Any interpolation OK"]
```

**Sources:** [tests/test_transforms.py:73-96]()

### Border Mode Options

| Mode | OpenCV Constant | Behavior | Use Case |
|------|----------------|----------|----------|
| Constant | `cv2.BORDER_CONSTANT` | Fill with `fill` value | Padding, rotations with background |
| Reflect | `cv2.BORDER_REFLECT` | Mirror reflection | Natural-looking borders |
| Reflect 101 | `cv2.BORDER_REFLECT_101` | Mirror without edge duplication | Default, most natural |
| Wrap | `cv2.BORDER_WRAP` | Tiled repetition | Texture augmentation |
| Replicate | `cv2.BORDER_REPLICATE` | Edge pixel extension | Minimize border artifacts |

**Sources:** [tests/aug_definitions.py:93-274]()

### Blur Parameters

Many blur transforms share common parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `blur_limit` | `int` or `tuple` | Maximum kernel size (must be odd) |
| `sigma_limit` | `float` or `tuple` | Gaussian sigma range (for GaussianBlur) |

**Sources:** [tests/aug_definitions.py:27-30]()

### Dropout Parameters

Dropout transforms share parameters for hole generation:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_holes_range` | `tuple[int, int]` | Range for number of holes |
| `hole_height_range` | `tuple[float, float]` | Height as pixels or fraction |
| `hole_width_range` | `tuple[float, float]` | Width as pixels or fraction |
| `fill` | `int` or `tuple` | Value to fill holes (image) |
| `fill_mask` | `int` | Value to fill holes (mask) |

**Sources:** [tests/aug_definitions.py:38-48]()

## Choosing the Right Transform Category

### Decision Tree

```mermaid
graph TD
    Start["What do you want to augment?"]
    
    Data3D["Working with 3D<br/>volumetric data?"]
    SpatialChange["Need to change<br/>spatial structure?"]
    
    Start --> Data3D
    Data3D -->|Yes| Use3D["Use Transform3D<br/>- CenterCrop3D<br/>- RandomCrop3D<br/>- CoarseDropout3D<br/>- Pad3D<br/>- CubicSymmetry"]
    
    Data3D -->|No| SpatialChange
    
    SpatialChange -->|Yes| HasAnnotations["Have spatial annotations?<br/>masks/bboxes/keypoints"]
    SpatialChange -->|No| UsePixel["Use ImageOnlyTransform<br/>- Color adjustments<br/>- Blur effects<br/>- Noise<br/>- Weather effects"]
    
    HasAnnotations -->|Yes| UseDual["Use DualTransform<br/>- Rotate, Affine, Perspective<br/>- Crops, Resize, Flip<br/>- CoarseDropout, GridDropout<br/>- ElasticTransform"]
    
    HasAnnotations -->|No| UsePixelOrDual["Can use either<br/>DualTransform or<br/>ImageOnlyTransform<br/>(targets will pass through)"]
```

**Sources:** [README.md:227-368]()

### Guidelines by Use Case

#### Classification Tasks (No Spatial Annotations)

Use **ImageOnlyTransform** extensively:
- Color: `RandomBrightnessContrast`, `HueSaturationValue`, `ColorJitter`
- Quality: `ImageCompression`, `Downscale`, `GaussNoise`
- Environment: `RandomSnow`, `RandomRain`, `RandomFog`
- Can also use `DualTransform` (spatial targets just pass through)

**Sources:** [README.md:227-289]()

#### Segmentation Tasks (Pixel Masks)

Use **DualTransform** for spatial augmentations:
- Essential: `HorizontalFlip`, `VerticalFlip`, `RandomRotate90`
- Crops: `RandomCrop`, `CenterCrop`, `RandomResizedCrop`
- Geometric: `Rotate`, `Affine`, `ShiftScaleRotate`, `ElasticTransform`
- **Important:** Always use `mask_interpolation=cv2.INTER_NEAREST`

Combine with **ImageOnlyTransform** for appearance:
- `RandomBrightnessContrast`, `GaussianBlur`, `GaussNoise`

**Sources:** [README.md:291-350](), [tests/test_transforms.py:136-148]()

#### Object Detection (Bounding Boxes)

Use **DualTransform** with BboxParams:
- Safe crops: `RandomSizedBBoxSafeCrop`, `BBoxSafeRandomCrop`
- Flips: `HorizontalFlip`, `VerticalFlip`
- Affine: `Rotate`, `Affine`, `ShiftScaleRotate`
- Resize: `Resize`, `LongestMaxSize`, `SmallestMaxSize`

**Critical:** Configure bbox filtering:
```python
transform = A.Compose([
    A.RandomSizedBBoxSafeCrop(height=512, width=512),
    A.HorizontalFlip(p=0.5),
    A.Rotate(limit=15, p=0.5),
], bbox_params=A.BboxParams(
    format='pascal_voc',
    min_visibility=0.3,  # Keep boxes with 30%+ visibility
    min_area=20,  # Minimum 20 pixels
    label_fields=['class_labels']
))
```

**Sources:** [README.md:291-350](), [tests/test_transforms.py:1688-1724]()

#### Keypoint/Pose Estimation

Use **DualTransform** with KeypointParams:
- Affine: `Affine`, `ShiftScaleRotate`, `Perspective`
- Crops: `CenterCrop`, `RandomCrop`, `Resize`
- Flips: `HorizontalFlip`, `VerticalFlip` (with angle adjustment)

**Critical:** Handle keypoint visibility:
```python
transform = A.Compose([
    A.RandomResizedCrop(height=256, width=256),
    A.Affine(rotate=(-30, 30), p=0.5),
], keypoint_params=A.KeypointParams(
    format='xy',  # or 'xya', 'xyas', 'xysa'
    remove_invisible=True,  # Filter out-of-frame keypoints
    angle_in_degrees=True
))
```

**Sources:** [README.md:291-350](), [tests/test_transforms.py:1796-1827]()

#### Medical Imaging (3D Volumes)

Use **Transform3D** for volumetric operations:
- Crops: `CenterCrop3D`, `RandomCrop3D`
- Padding: `Pad3D`, `PadIfNeeded3D`
- Augmentation: `CoarseDropout3D`, `CubicSymmetry`

Combine with **ImageOnlyTransform** applied slice-wise:
- `RandomBrightnessContrast`, `GaussianBlur`, `GaussNoise`
- Applied independently to each Z-slice

**Sources:** [README.md:352-368](), [tests/aug_definitions.py:434-439]()

### Mixing Transform Categories

You can freely mix transform categories in a pipeline:

```python
transform = A.Compose([
    # Pixel-level (ImageOnlyTransform)
    A.RandomBrightnessContrast(p=0.5),
    A.GaussianBlur(blur_limit=(3, 7), p=0.3),
    
    # Spatial-level (DualTransform)
    A.HorizontalFlip(p=0.5),
    A.RandomCrop(height=512, width=512),
    A.Rotate(limit=15, p=0.5),
    
    # More pixel-level
    A.GaussNoise(std_range=(0, 0.05), p=0.2),
])
```

The composition system automatically routes each target to the appropriate transforms based on their `_targets` declarations.

**Sources:** [albumentations/core/composition.py](), [tests/test_transforms.py:187-230]()

## Performance Considerations

### Transform Efficiency

Different transform categories have different computational costs:

| Category | Relative Cost | Notes |
|----------|--------------|-------|
| **Pixel-level** | Low to Medium | Pure NumPy/OpenCV operations, vectorized |
| **Flips** | Very Low | Array transposition/reversal only |
| **Crops** | Very Low | Array slicing only |
| **Resize** | Low to Medium | Depends on interpolation method |
| **Rotation/Affine** | Medium | Requires interpolation across entire image |
| **Distortion** | High | Grid computation + interpolation |
| **3D Transforms** | Medium to High | Larger data volumes |

**Sources:** [README.md:413-471]()

### Optimization Tips

1. **Place cheap transforms first:** Flips and pixel adjustments before expensive operations
2. **Use `p < 1.0` for expensive transforms:** Reduce overhead
3. **Batch similar operations:** Multiple crops vs. crop then rotate
4. **Prefer INTER_LINEAR over INTER_CUBIC:** 2-3x faster with minimal quality loss
5. **For masks, always use INTER_NEAREST:** Fastest and required for correctness

**Sources:** [README.md:413-471](), [tests/test_transforms.py:73-96]()

---

**Related Pages:**
- [Transform Interface](#2.2) - Lifecycle methods and parameter generation
- [Target Processing System](#2.3) - BboxParams, KeypointParams, format conversion
- [Pixel-Level Transforms](#3.2) - Detailed color, blur, noise, weather transforms
- [Geometric Transforms](#3.3) - Rotation, affine, perspective, crop details
- [3D Transforms](#3.6) - Volumetric augmentation details

---

# Page: Pixel-Level Transforms

# Pixel-Level Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albumentations/augmentations/pixel/functional.py](albumentations/augmentations/pixel/functional.py)
- [albumentations/augmentations/pixel/transforms.py](albumentations/augmentations/pixel/transforms.py)
- [tests/aug_definitions.py](tests/aug_definitions.py)
- [tests/functional/test_functional.py](tests/functional/test_functional.py)

</details>



Pixel-Level Transforms in Albumentations are a category of image augmentations that modify pixel values without altering the image's geometric structure. Unlike [Geometric Transforms](#3.2) which change spatial relationships through operations like rotation or scaling, pixel-level transforms preserve the spatial arrangement of pixels while modifying properties such as color, brightness, contrast, or adding effects like noise and weather phenomena.

## Overview of Pixel-Level Transforms

Pixel-level transforms operate on individual pixel values rather than pixel positions. They can be used to:

- Normalize images for neural network training
- Simulate different lighting conditions
- Add noise or compression artifacts
- Create weather effects like rain, fog, or snow
- Adjust color properties (hue, saturation, brightness)
- Apply artistic effects (posterization, solarization)

```mermaid
flowchart TD
    subgraph "Albumentations Transforms"
        Transforms["All Transforms"]
        Transforms --> PixelLevel["Pixel-Level Transforms"]
        Transforms --> Geometric["Geometric Transforms"]
        Transforms --> Dropout["Dropout Transforms"]
        Transforms --> Mixing["Mixing Transforms"]
        Transforms --> Other["Other Transforms"]
    end
    
    subgraph "Pixel-Level Categories"
        PixelLevel --> ColorAdjustment["Color Adjustment"]
        PixelLevel --> Noise["Noise & Compression"]
        PixelLevel --> Weather["Weather Effects"]
        PixelLevel --> Normalization["Normalization"]
        PixelLevel --> Artistic["Artistic Effects"]
    end
    
    subgraph "Implementation"
        TransformClasses["Transform Classes\n(augmentations/transforms.py)"]
        FunctionalImplementations["Functional Implementations\n(augmentations/functional.py)"]
        TransformClasses --> FunctionalImplementations
    end
    
    PixelLevel --- TransformClasses
```

Sources: 
- [albumentations/augmentations/transforms.py:1-130](albumentations/augmentations/transforms.py:1-130)
- [albumentations/augmentations/functional.py:1-57](albumentations/augmentations/functional.py:1-57)

## Architecture and Implementation

Pixel-level transforms in Albumentations follow a two-layer architecture:

1. **Transform Classes**: Defined in `transforms.py`, these classes handle the interface, parameter validation, and randomization logic. Most inherit from `ImageOnlyTransform`.

2. **Functional Implementations**: Found in `functional.py`, these functions contain the actual image processing code, often leveraging OpenCV.

This separation of concerns keeps the codebase modular and maintainable, while allowing optimization of the underlying image processing functions.

```mermaid
classDiagram
    class BasicTransform {
        +__call__()
        +apply()
        +get_params()
        +get_params_dependent_on_data()
    }
    
    class ImageOnlyTransform {
        +apply()
    }
    
    class DualTransform {
        +apply_to_mask()
        +apply_to_bboxes()
        +apply_to_keypoints()
    }
    
    BasicTransform <|-- ImageOnlyTransform
    BasicTransform <|-- DualTransform
    
    ImageOnlyTransform <|-- Normalize
    ImageOnlyTransform <|-- RandomSnow
    ImageOnlyTransform <|-- RandomRain
    ImageOnlyTransform <|-- RandomFog
    ImageOnlyTransform <|-- ImageCompression
    ImageOnlyTransform <|-- HueSaturationValue
    ImageOnlyTransform <|-- RGBShift
    ImageOnlyTransform <|-- Solarize
    
    class Normalize {
        +apply()
        +apply_to_images()
        +apply_to_volume()
        +apply_to_volumes()
    }
    
    class ImageProcessor {
        +shift_hsv()
        +solarize()
        +add_rain()
        +add_fog()
        +add_snow_texture()
    }
    
    Normalize ..> "uses" ImageProcessor
    RandomSnow ..> "uses" ImageProcessor
    RandomRain ..> "uses" ImageProcessor
    RandomFog ..> "uses" ImageProcessor
```

Sources:
- [albumentations/augmentations/transforms.py:67-71](albumentations/augmentations/transforms.py:67-71)
- [albumentations/augmentations/functional.py:9-18](albumentations/augmentations/functional.py:9-18)

## Categories of Pixel-Level Transforms

### 1. Normalization Transforms

Normalization transforms standardize pixel values, typically for neural network input preparation.

#### Normalize

The `Normalize` transform offers multiple normalization techniques:

- **Standard normalization**: `(img - mean * max_pixel_value) / (std * max_pixel_value)`
- **Image normalization**: Normalize using global image statistics
- **Min-max normalization**: Scale pixels to a [0, 1] range
- **Per-channel normalization**: Apply normalization independently to each channel

```python
# Standard ImageNet normalization
transform = A.Normalize(
    mean=(0.485, 0.456, 0.406),
    std=(0.229, 0.224, 0.225),
    max_pixel_value=255.0
)

# Min-max normalization
transform = A.Normalize(normalization="min_max")
```

Sources:
- [albumentations/augmentations/transforms.py:136-310](albumentations/augmentations/transforms.py:136-310)
- [albumentations/augmentations/functional.py:252-372](albumentations/augmentations/functional.py:252-372)

### 2. Weather Effect Transforms

These transforms simulate various weather conditions by modifying pixel values.

#### RandomRain

Simulates rainfall by adding semi-transparent streaks to an image.

```python
# Default rain effect
transform = A.RandomRain(p=0.5)

# Heavy rain with custom parameters
transform = A.RandomRain(
    slant_range=(-15, 15),  # Controls rain direction
    drop_length=30,         # Length of raindrops
    drop_width=2,           # Width of raindrops
    rain_type="heavy",      # Options: drizzle, heavy, torrential
    p=0.5
)
```

Sources:
- [albumentations/augmentations/transforms.py:790-982](albumentations/augmentations/transforms.py:790-982)
- [albumentations/augmentations/functional.py:755-816](albumentations/augmentations/functional.py:755-816)

#### RandomSnow

Adds snow effects by either bleaching pixel values or adding a texture overlay.

```python
# Default snow effect
transform = A.RandomSnow(p=0.5)

# Custom snow parameters
transform = A.RandomSnow(
    snow_point_range=(0.2, 0.4),  # Threshold for snow intensity
    brightness_coeff=2.0,         # Controls brightness of snow
    method="texture",             # "bleach" or "texture"
    p=0.5
)
```

Sources:
- [albumentations/augmentations/transforms.py:425-594](albumentations/augmentations/transforms.py:425-594)
- [albumentations/augmentations/functional.py:544-751](albumentations/augmentations/functional.py:544-751)

#### RandomFog

Creates a fog effect by adding semi-transparent overlays.

```python
# Default fog effect
transform = A.RandomFog(p=0.5)

# Custom fog density
transform = A.RandomFog(
    fog_coef_range=(0.4, 0.8),  # Controls fog intensity
    alpha_coef=0.1,             # Controls transparency
    p=0.5
)
```

Sources:
- [albumentations/augmentations/transforms.py:984-1177](albumentations/augmentations/transforms.py:984-1177)
- [albumentations/augmentations/functional.py:845-893](albumentations/augmentations/functional.py:845-893)

#### RandomSunFlare

Adds sun flare effects by overlaying circles with varying opacity.

```python
# Default sun flare effect
transform = A.RandomSunFlare(p=0.5)

# Custom sun flare with physics-based method
transform = A.RandomSunFlare(
    flare_roi=(0, 0, 1, 0.5),     # Region where sun can appear
    angle_range=(0, 1),           # Direction of flare
    src_radius=100,               # Size of sun circle
    src_color=(255, 255, 255),    # Color of sun
    method="physics_based",       # "overlay" or "physics_based"
    p=0.5
)
```

Sources:
- [albumentations/augmentations/transforms.py:1180-1310](albumentations/augmentations/transforms.py:1180-1310)
- [albumentations/augmentations/functional.py:900-1115](albumentations/augmentations/functional.py:900-1115)

### 3. Color Adjustment Transforms

These transforms modify color properties of images.

#### HueSaturationValue

Adjusts the hue, saturation, and value channels in the HSV color space.

```python
# Adjust hue, saturation and value
transform = A.HueSaturationValue(
    hue_shift_limit=20,      # Hue shift in degrees
    sat_shift_limit=30,      # Saturation shift
    val_shift_limit=20,      # Value (brightness) shift
    p=0.5
)
```

The transform uses `shift_hsv` function which converts the image to HSV color space, modifies each channel, and converts back to RGB.

Sources:
- [albumentations/augmentations/functional.py:93-154](albumentations/augmentations/functional.py:93-154)

### 4. Noise and Compression Transforms

These transforms add noise or compression artifacts to images.

#### ImageCompression

Simulates JPEG or WebP compression artifacts.

```python
# Simulate JPEG compression
transform = A.ImageCompression(
    quality_range=(50, 90),       # Lower quality = more compression
    compression_type="jpeg",      # "jpeg" or "webp" 
    p=0.5
)
```

Sources:
- [albumentations/augmentations/transforms.py:313-422](albumentations/augmentations/transforms.py:313-422)
- [albumentations/augmentations/functional.py:495-541](albumentations/augmentations/functional.py:495-541)

#### RandomGravel

Adds gravel-like artifacts to specific regions of an image.

```python
# Default gravel effect
transform = A.RandomGravel(p=0.5)

# Custom gravel parameters
transform = A.RandomGravel(
    gravel_roi=(0.2, 0.2, 0.8, 0.8),  # Region to add gravel
    number_of_patches=5,               # Number of gravel patches
    p=0.5
)
```

Sources:
- [albumentations/augmentations/transforms.py:596-788](albumentations/augmentations/transforms.py:596-788)
- [albumentations/augmentations/functional.py:1166-1191](albumentations/augmentations/functional.py:1166-1191)

### 5. Artistic Effect Transforms

These transforms apply various artistic effects to images.

#### Solarize

Inverts all pixel values above a threshold, creating a solarization effect.

```python
# Invert pixels above threshold
transform = A.Solarize(
    threshold_range=(0.4, 0.6),  # Normalized threshold range
    p=0.5
)
```

Sources:
- [albumentations/augmentations/functional.py:157-186](albumentations/augmentations/functional.py:157-186)

#### Posterize

Reduces the number of bits for each color channel, creating a poster-like effect.

```python
# Reduce color depth
transform = A.Posterize(
    num_bits=(4, 4),  # Number of bits to keep (lower = fewer colors)
    p=0.5
)
```

Sources:
- [albumentations/augmentations/functional.py:190-240](albumentations/augmentations/functional.py:190-240)

## Common Implementation Patterns

Most pixel-level transforms follow these implementation patterns:

1. **Parameter Validation**: Using Pydantic models for robust validation
2. **Random Parameter Generation**: Methods like `get_params()` and `get_params_dependent_on_data()`
3. **Apply Method**: The core transform implementation that calls functional code
4. **Input/Output Type Handling**: Decorators like `@uint8_io` and `@clipped` to handle different image types

```mermaid
flowchart TD
    subgraph "Transform Execution Flow"
        Call["__call__()"] --> GetParams["get_params() or\nget_params_dependent_on_data()"]
        GetParams --> Apply["apply()"]
        Apply --> Functional["Functional Implementation\n(e.g., add_rain(), shift_hsv())"]
        Functional --> Return["Return transformed image"]
    end
    
    subgraph "Decorators"
        dec1["@uint8_io"] --> |"Converts to uint8\nfor processing"| Apply
        dec2["@clipped"] --> |"Ensures values\nstay in valid range"| Apply
        dec3["@preserve_channel_dim"] --> |"Maintains\nchannel dimension"| Apply
    end
```

Sources:
- [albumentations/augmentations/transforms.py:203-226](albumentations/augmentations/transforms.py:203-226)
- [albumentations/augmentations/functional.py:93-100](albumentations/augmentations/functional.py:93-100)

## Usage Examples

### Basic Usage

```python
import albumentations as A
import cv2
import numpy as np

# Load an image
image = cv2.imread('image.jpg')
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# Create a transform with a single pixel-level transform
transform = A.Normalize(
    mean=(0.485, 0.456, 0.406),
    std=(0.229, 0.224, 0.225),
    max_pixel_value=255.0
)

# Apply the transform
transformed = transform(image=image)
normalized_image = transformed['image']
```

### Combining Multiple Transforms

```python
# Create a pipeline with multiple pixel-level transforms
transform = A.Compose([
    A.RandomBrightnessContrast(p=0.5),
    A.HueSaturationValue(p=0.3),
    A.OneOf([
        A.RandomRain(p=0.5),
        A.RandomSnow(p=0.5),
        A.RandomFog(p=0.5),
    ], p=0.3),
    A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Apply the transforms
transformed = transform(image=image)
transformed_image = transformed['image']
```

## Testing and Verification

The Albumentations library includes extensive tests for pixel-level transforms, ensuring they work correctly with:

- Different image types (uint8, float32)
- Different channel configurations (1, 3, multi-channel)
- Various parameter combinations
- Edge cases (empty images, extreme parameter values)

These tests can be found in `tests/test_augmentations.py` and provide good examples of expected behavior.

Sources:
- [tests/test_augmentations.py:20-132](tests/test_augmentations.py:20-132)
- [tests/test_augmentations.py:203-285](tests/test_augmentations.py:203-285)

## Performance Considerations

When using pixel-level transforms, consider:

1. Most pixel-level transforms are computationally less expensive than geometric transforms, as they don't require interpolation.
2. Complex weather simulations (RandomRain, RandomSunFlare) are more computationally intensive.
3. For on-the-fly augmentation during training, balance augmentation complexity with training speed.
4. Many functions use optimized NumPy/OpenCV operations for better performance.
5. Order matters: applying normalization after other transforms is usually the best practice.

## Summary

Pixel-Level Transforms are a powerful category of augmentations in Albumentations that modify pixel values without changing image geometry. They enable simulation of diverse imaging conditions and preprocessing techniques essential for robust computer vision model training. The library provides a wide range of pixel-level transforms with a consistent interface, making them easy to use and combine in augmentation pipelines.

---

# Page: Geometric Transforms

# Geometric Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albumentations/augmentations/crops/transforms.py](albumentations/augmentations/crops/transforms.py)
- [albumentations/augmentations/geometric/functional.py](albumentations/augmentations/geometric/functional.py)
- [albumentations/augmentations/geometric/resize.py](albumentations/augmentations/geometric/resize.py)
- [albumentations/augmentations/geometric/rotate.py](albumentations/augmentations/geometric/rotate.py)
- [albumentations/augmentations/geometric/transforms.py](albumentations/augmentations/geometric/transforms.py)
- [tests/aug_definitions.py](tests/aug_definitions.py)

</details>



This page documents the geometric transformation capabilities in the Albumentations library. Geometric transforms modify the spatial arrangement of pixels in images and corresponding coordinates in masks, bounding boxes, and keypoints. These transforms are essential for data augmentation in computer vision tasks, helping models learn spatial invariances.

For pixel-level transforms that modify pixel values without changing geometry, see [Pixel-Level Transforms](#3.1).

## Overview

Geometric transforms in Albumentations encompass a wide range of spatial operations from simple flips and rotations to complex distortions and perspective changes. All geometric transforms inherit from the `DualTransform` base class, allowing them to modify both images and associated data (masks, bounding boxes, keypoints) consistently.

```mermaid
classDiagram
    class DualTransform {
        +apply()
        +apply_to_mask()
        +apply_to_bboxes()
        +apply_to_keypoints()
    }
    
    DualTransform <|-- BaseDistortion
    DualTransform <|-- Affine
    DualTransform <|-- Perspective
    DualTransform <|-- BaseCrop
    DualTransform <|-- RandomRotate90
    
    BaseDistortion <|-- ElasticTransform
    BaseDistortion <|-- GridDistortion
    BaseDistortion <|-- OpticalDistortion
    
    BaseCrop <|-- BaseCropAndPad
    BaseCrop <|-- CropNonEmptyMaskIfExists
    
    BaseCropAndPad <|-- RandomCrop
    BaseCropAndPad <|-- CenterCrop
    BaseCropAndPad <|-- Crop
    
    Affine <|-- ShiftScaleRotate
    Affine <|-- SafeRotate
    
    class BaseDistortion {
        +apply()
        +apply_to_mask()
        +apply_to_bboxes()
        +apply_to_keypoints()
        +get_params_dependent_on_data()
    }
    
    class ElasticTransform {
        +alpha
        +sigma
        +get_params_dependent_on_data()
    }
    
    class RandomRotate90 {
        +apply()
        +apply_to_bboxes()
        +apply_to_keypoints()
    }
    
    class Affine {
        +scale
        +translate
        +rotate
        +shear
        +get_params_dependent_on_data()
    }
    
    class ShiftScaleRotate {
        +shift_limit
        +scale_limit
        +rotate_limit
    }
    
    class Perspective {
        +scale
        +keep_size
        +fit_output
    }
```

Sources: [albumentations/augmentations/geometric/transforms.py:76-342](). [albumentations/augmentations/geometric/transforms.py:855-947](). [albumentations/augmentations/geometric/rotate.py:33-206]().

## Transform Architecture and Data Flow

Geometric transforms follow a consistent pattern for transforming different types of data. Each transform has both class-based interface and functional implementation:

```mermaid
flowchart LR
    subgraph "Transform Object"
        init["__init__()
        Store parameters"]
        get_params["get_params()
        Generate random values"]
        get_data_params["get_params_dependent_on_data()
        Calculate transform matrix"]
        apply["apply() 
        Transform image"]
        apply_mask["apply_to_mask()"]
        apply_bbox["apply_to_bboxes()"]
        apply_kp["apply_to_keypoints()"]
    end
    
    subgraph "Functional Module"
        func_transform["geometric.functional
        Low-level transform functions"]
    end
    
    init --> get_params --> get_data_params
    get_data_params --> apply & apply_mask & apply_bbox & apply_kp
    apply --> func_transform
    apply_mask --> func_transform
    apply_bbox --> func_transform
    apply_kp --> func_transform
    
    Data[("Input Data
    (image, mask, bboxes, keypoints)")] --> get_data_params
    
    apply & apply_mask & apply_bbox & apply_kp --> Result[("Transformed Data")]
```

Sources: [albumentations/augmentations/geometric/transforms.py:143-341](). [albumentations/augmentations/geometric/functional.py:1-72]().

## Categories of Geometric Transforms

The library provides several categories of geometric transforms:

### 1. Flipping and Transposition

Simple but effective transforms that flip or transpose images:

- **HorizontalFlip**: Flips the input horizontally.
- **VerticalFlip**: Flips the input vertically.
- **Transpose**: Transposes the input by swapping rows and columns.
- **D4**: Applies a random transformation from the D4 symmetry group (including flips, rotations, and transpositions).

### 2. Rotation Transforms

Transforms that rotate the input:

- **RandomRotate90**: Rotates the input by 0, 90, 180, or 270 degrees with equal probability.
- **Rotate**: Rotates the input by a random angle within a specified range.
- **SafeRotate**: Rotates the input inside the original frame, ensuring no information is lost.

### 3. Affine Transforms

Transforms that apply affine transformations:

- **Affine**: General affine transformation with scale, translation, rotation, and shear.
- **ShiftScaleRotate**: Combined translation, scaling, and rotation.

### 4. Perspective Transforms

- **Perspective**: Applies a random four-point perspective transformation.

### 5. Distortion Transforms

Transforms that apply non-linear distortions:

- **ElasticTransform**: Applies elastic deformation using random displacement fields.
- **GridDistortion**: Distorts the input by applying random displacement to grid points.
- **OpticalDistortion**: Simulates optical distortion like that of a camera lens.
- **PiecewiseAffine**: Applies local piecewise affine transformations.
- **ThinPlateSpline**: Performs smooth interpolation using thin plate splines.

### 6. Crop Transforms

Transforms that crop portions of the input:

- **RandomCrop**: Crops a random part of the input.
- **CenterCrop**: Crops the central part of the input.
- **Crop**: Crops a specific region from the input.
- **RandomSizedCrop**: Crops a random part and resizes it to a specified size.
- **RandomResizedCrop**: Similar to RandomSizedCrop but with different parameterization.

Sources: [albumentations/augmentations/geometric/transforms.py:52-70](). [albumentations/augmentations/geometric/rotate.py:28]().

## Implementation Details

### Transform Base Classes

The foundation for geometric transforms is the `DualTransform` class, which provides the interface for applying transformations to images, masks, bounding boxes, and keypoints. Specialized base classes like `BaseDistortion` add functionality for specific types of transforms.

```mermaid
flowchart TD
    subgraph "Transform Application Process"
        direction TB
        A["Input (image, mask, bboxes, keypoints)"] --> B["Calculate transform parameters
        (get_params)"]
        B --> C["Calculate data-dependent parameters
        (get_params_dependent_on_data)"]
        C --> D["Apply to image
        (apply)"]
        C --> E["Apply to mask
        (apply_to_mask)"]
        C --> F["Apply to bboxes
        (apply_to_bboxes)"]
        C --> G["Apply to keypoints
        (apply_to_keypoints)"]
        D & E & F & G --> H["Output (transformed data)"]
    end
```

Sources: [albumentations/augmentations/geometric/transforms.py:76-343]().

### Transform Parameters

Most geometric transforms have parameters that control their behavior:

| Parameter | Description | Example Transforms |
|-----------|-------------|-------------------|
| `interpolation` | Method for interpolating pixel values (e.g., nearest neighbor, linear, cubic) | Most transforms |
| `border_mode` | How to handle areas outside the image (e.g., constant, reflect, wrap) | Most transforms |
| `fill` | Value to use for padding when `border_mode` is constant | Most transforms |
| `limit` | Range of values for random parameters | Rotate, ShiftScaleRotate |
| `scale` | Factor to scale the input | Affine, Perspective |
| `keep_size` | Whether to resize back to original size | Perspective |
| `alpha`, `sigma` | Parameters for controlling distortion magnitude | ElasticTransform |

Sources: [albumentations/augmentations/geometric/transforms.py:410-465](). [albumentations/augmentations/geometric/rotate.py:233-276]().

### Coordinate Transformations

Handling different coordinate systems is crucial for geometric transforms. For example, bounding boxes use normalized coordinates (0 to 1), while keypoints use absolute coordinates:

```mermaid
flowchart LR
    subgraph "Coordinate Handling Flow"
        A["Input Coordinates
        (normalized bboxes, absolute keypoints)"] --> B["Denormalize bboxes
        to pixel coordinates"]
        B --> C["Apply geometric transformation
        to pixel coordinates"]
        C --> D["Normalize bboxes back
        to 0-1 range"]
        D --> E["Output Coordinates"]
    end
```

Sources: [albumentations/augmentations/geometric/functional.py:79-113](). [albumentations/augmentations/geometric/functional.py:494-568]().

## Common Geometric Transforms

Let's examine some of the most frequently used geometric transforms in detail:

### Affine

```python
A.Affine(
    scale=(0.8, 1.2),              # Random scale factor
    translate_percent=(-0.1, 0.1),  # Random translation as percent of image size
    rotate=(-45, 45),              # Random rotation angle in degrees
    shear=(-10, 10),               # Random shear angle in degrees
    interpolation=cv2.INTER_LINEAR,
    border_mode=cv2.BORDER_REFLECT_101,
    p=0.5                          # Probability of applying the transform
)
```

Affine transforms combine scaling, translation, rotation, and shear operations in a single transform. They preserve lines and parallelism but not necessarily angles or distances.

Sources: [albumentations/augmentations/geometric/transforms.py:855-947]().

### ElasticTransform

```python
A.ElasticTransform(
    alpha=1,                       # Scaling factor for displacement fields
    sigma=50,                      # Smoothing factor for displacement fields
    interpolation=cv2.INTER_LINEAR,
    border_mode=cv2.BORDER_REFLECT_101,
    p=0.5
)
```

ElasticTransform applies random elastic deformations to the input, providing realistic distortions that can help models learn invariance to small local deformations.

Sources: [albumentations/augmentations/geometric/transforms.py:344-501]().

### Perspective

```python
A.Perspective(
    scale=(0.05, 0.1),             # Controls the strength of the transform
    keep_size=True,                # Whether to resize back to original size
    interpolation=cv2.INTER_LINEAR,
    border_mode=cv2.BORDER_CONSTANT,
    p=0.5
)
```

Perspective transforms change the viewpoint of an image, creating a 3D-like effect. They're useful for training models that need to recognize objects from different angles.

Sources: [albumentations/augmentations/geometric/transforms.py:504-854]().

### Rotate

```python
A.Rotate(
    limit=(-90, 90),               # Range of rotation angles
    interpolation=cv2.INTER_LINEAR,
    border_mode=cv2.BORDER_REFLECT_101,
    crop_border=False,             # Whether to crop black borders after rotation
    p=0.5
)
```

Rotate performs arbitrary angle rotation. When `crop_border=True`, it crops the rotated image to remove black triangles that appear at the corners.

Sources: [albumentations/augmentations/geometric/rotate.py:233-587]().

### RandomResizedCrop

```python
A.RandomResizedCrop(
    height=224,                    # Target height
    width=224,                     # Target width
    scale=(0.08, 1.0),             # Range of random scale for crop size
    ratio=(0.75, 1.33),            # Range of random aspect ratio for crop
    interpolation=cv2.INTER_LINEAR,
    p=1.0
)
```

RandomResizedCrop first crops a random portion of the input based on the scale and ratio parameters, then resizes it to the specified height and width. It's widely used in classification tasks.

Sources: [albumentations/augmentations/crops/transforms.py:1115-1367]().

## Implementation of Transform Application

Let's dive deeper into how geometric transforms are applied to different data types:

### 1. Image Transformation

Images are transformed using OpenCV functions like `warpAffine`, `warpPerspective`, or `remap`. The transform class defines parameters like interpolation method, border mode, and padding value.

### 2. Mask Transformation

Masks are transformed similarly to images but typically use nearest-neighbor interpolation to preserve class labels. This is controlled by the `mask_interpolation` parameter.

### 3. Bounding Box Transformation

Bounding boxes are transformed by:
1. Denormalizing to pixel coordinates
2. Transforming the coordinates using the same transformation matrix as the image
3. Normalizing back to the 0-1 range

For rotations and complex transformations, there are two methods:
- `largest_box`: Computes an axis-aligned bounding box that fully encloses the transformed original box
- `ellipse`: Uses an elliptical approximation for a tighter bounding box

### 4. Keypoint Transformation

Keypoints are transformed by applying the transformation matrix to their coordinates. For complex distortions, there are two methods:
- `direct`: Directly transforms keypoint coordinates using the inverse mapping
- `mask`: Uses a mask-based remapping approach which is faster for large numbers of keypoints

```mermaid
flowchart TB
    subgraph "Geometric Transform Data Flow"
        Raw["Raw Input Data"] --> Parser["Parse and Validate Inputs"]
        Parser --> |"Image"| ImgTrans["Apply transform to image
        (e.g., warpAffine, remap)"]
        Parser --> |"Mask"| MaskTrans["Apply transform to mask
        (with mask_interpolation)"]
        Parser --> |"Bounding Boxes"| BBoxTrans["Transform bounding boxes
        (denormalize → transform → normalize)"]
        Parser --> |"Keypoints"| KeyTrans["Transform keypoints
        (apply matrix directly)"]
        
        ImgTrans --> Output["Transformed Output Data"]
        MaskTrans --> Output
        BBoxTrans --> Output
        KeyTrans --> Output
    end
```

Sources: [albumentations/augmentations/geometric/transforms.py:179-342](). [albumentations/augmentations/geometric/functional.py:350-405](). [albumentations/augmentations/geometric/functional.py:494-568]().

## Border Handling and Interpolation

When transforming images, two critical parameters control the quality and appearance:

### Border Modes

Border modes determine how to handle pixels that fall outside the image after transformation:

| Border Mode | Description |
|-------------|-------------|
| `cv2.BORDER_CONSTANT` | Fill with a constant value (`fill` parameter) |
| `cv2.BORDER_REFLECT` | Reflect the image at the border |
| `cv2.BORDER_REFLECT_101` | Reflect with the border pixels doubled |
| `cv2.BORDER_REPLICATE` | Repeat the edge pixels |
| `cv2.BORDER_WRAP` | Wrap the image around |

### Interpolation Methods

Interpolation methods determine how to calculate pixel values at non-integer coordinates:

| Interpolation Method | Description | Best for |
|----------------------|-------------|----------|
| `cv2.INTER_NEAREST` | Nearest neighbor | Masks, categorical data |
| `cv2.INTER_LINEAR` | Bilinear interpolation | General purpose |
| `cv2.INTER_CUBIC` | Bicubic interpolation | High-quality resizing |
| `cv2.INTER_AREA` | Pixel area relation | Downsampling |
| `cv2.INTER_LANCZOS4` | Lanczos interpolation | High-quality upsampling |

Sources: [albumentations/augmentations/geometric/transforms.py:124-142](). [albumentations/augmentations/geometric/transforms.py:567-589]().

## Best Practices and Tips

### 1. Choosing the Right Transforms

Different tasks benefit from different geometric transforms:

- **Classification**: RandomResizedCrop, RandomRotate90, ShiftScaleRotate
- **Object Detection**: Flip, Rotate with moderate angles, Affine with small deformations
- **Semantic Segmentation**: Flip, Rotate, ElasticTransform
- **Medical Imaging**: ElasticTransform, GridDistortion, OpticalDistortion
- **Document Analysis**: Perspective, SafeRotate, ShiftScaleRotate

### 2. Parameter Selection

- Start with conservative parameters and gradually increase them
- Use `p` parameter to control the probability of applying each transform
- Consider the physical properties of what you're trying to model (e.g., how objects appear in real life)

### 3. Combining Transforms

Use Albumentations Compose to combine multiple geometric transforms:

```python
transform = A.Compose([
    A.RandomRotate90(p=0.5),
    A.Flip(p=0.5),
    A.ShiftScaleRotate(
        shift_limit=0.05, scale_limit=0.05, rotate_limit=15, p=0.5
    ),
    A.ElasticTransform(p=0.3),
    # Other transforms
])
```

### 4. Performance Considerations

- Some transforms like ElasticTransform can be computationally expensive
- Consider using approximation parameters where available (e.g., `approximate=True` in ElasticTransform)
- For large datasets, use more efficient transforms like RandomRotate90 instead of arbitrary angle rotations

## Conclusion

Geometric transforms are essential tools for data augmentation in computer vision. Albumentations provides a comprehensive set of geometric transforms with a consistent interface for transforming images, masks, bounding boxes, and keypoints. By understanding the different types of transforms and their parameters, you can create effective augmentation pipelines tailored to your specific tasks.

For more information on combining geometric transforms with other types of augmentations, see the [Composition System](#2.1) page.

---

# Page: Blur Transforms

# Blur Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albumentations/augmentations/blur/functional.py](albumentations/augmentations/blur/functional.py)
- [albumentations/augmentations/blur/transforms.py](albumentations/augmentations/blur/transforms.py)
- [tests/aug_definitions.py](tests/aug_definitions.py)
- [tests/functional/test_blur.py](tests/functional/test_blur.py)
- [tests/test_blur.py](tests/test_blur.py)

</details>



This page documents the blur transform capabilities in Albumentations, a class of augmentations that modify pixel neighborhoods through convolution operations without changing image geometry. These transforms simulate various camera and optical effects like defocus, motion blur, and lens aberrations, helping models become more robust to such variations in real-world images.

For transforms that modify individual pixel values without considering neighborhoods, see [Pixel-Level Transforms](page:3.2). For transforms that drop or zero out rectangular regions, see [Dropout Transforms](page:3.5).

## Overview and Taxonomy

Albumentations provides eight blur transforms that can be categorized by their kernel characteristics and intended simulation effects:

```mermaid
flowchart TD
    root["Blur Transforms"]
    
    simple["Uniform Blurs"]
    gaussian["Gaussian-based Blurs"]
    motion["Motion-based Blurs"]
    special["Special Effects"]
    
    root --- simple
    root --- gaussian
    root --- motion
    root --- special
    
    simple --> Blur["Blur\nbox filter"]
    simple --> MedianBlur["MedianBlur\nedge-preserving"]
    
    gaussian --> GaussianBlur["GaussianBlur\nnatural smoothing"]
    gaussian --> Defocus["Defocus\nlens defocus"]
    gaussian --> AdvancedBlur["AdvancedBlur\nGeneralized Gaussian"]
    
    motion --> MotionBlur["MotionBlur\ndirectional blur"]
    motion --> ZoomBlur["ZoomBlur\nradial blur"]
    
    special --> GlassBlur["GlassBlur\npixel shuffling"]
```

Sources:
- [albumentations/augmentations/blur/transforms.py:1-52]()
- [albumentations/augmentations/blur/functional.py:1-26]()

## Class Hierarchy and Architecture

All blur transforms in Albumentations inherit from `ImageOnlyTransform`, meaning they modify only pixel values and do not affect masks, bounding boxes, or keypoints. The inheritance hierarchy shows shared patterns between related blur types:

```mermaid
classDiagram
    class BasicTransform {
        +p: float
        +__call__(image, **data)
        +apply(img, **params)
        +get_params()
    }
    
    class ImageOnlyTransform {
        +_targets: IMAGE, VOLUME
        +apply(img, **params)
    }
    
    BasicTransform <|-- ImageOnlyTransform
    
    class BlurInitSchema {
        +blur_limit: tuple_int_int_or_int
        +process_blur(value, info)
    }
    
    class Blur {
        +blur_limit: tuple[int,int]
        +apply(img, kernel)
        +get_params()
    }
    
    class MotionBlur {
        +angle_range: tuple[float,float]
        +direction_range: tuple[float,float]
        +allow_shifted: bool
        +apply(img, kernel)
    }
    
    class MedianBlur {
        +apply(img, kernel)
    }
    
    class GaussianBlur {
        +sigma_limit: tuple[float,float]
        +blur_limit: tuple[int,int]
        +apply(img, kernel)
        +get_params_dependent_on_data()
    }
    
    class GlassBlur {
        +sigma: float
        +max_delta: int
        +iterations: int
        +mode: Literal_fast_exact
        +apply(img, dxy)
    }
    
    class AdvancedBlur {
        +sigma_x_limit: tuple[float,float]
        +sigma_y_limit: tuple[float,float]
        +rotate_limit: tuple[int,int]
        +beta_limit: tuple[float,float]
        +noise_limit: tuple[float,float]
        +apply(img, kernel)
    }
    
    class Defocus {
        +radius: tuple[int,int]
        +alias_blur: tuple[float,float]
        +apply(img, radius, alias_blur)
    }
    
    class ZoomBlur {
        +max_factor: tuple[float,float]
        +step_factor: tuple[float,float]
        +apply(img, zoom_factors)
    }
    
    ImageOnlyTransform <|-- Blur
    ImageOnlyTransform <|-- GaussianBlur
    ImageOnlyTransform <|-- GlassBlur
    ImageOnlyTransform <|-- AdvancedBlur
    ImageOnlyTransform <|-- Defocus
    ImageOnlyTransform <|-- ZoomBlur
    Blur <|-- MotionBlur
    Blur <|-- MedianBlur
    
    BlurInitSchema <.. Blur
    BlurInitSchema <.. MotionBlur
    BlurInitSchema <.. MedianBlur
```

Sources:
- [albumentations/augmentations/blur/transforms.py:42-51]()
- [albumentations/augmentations/blur/transforms.py:58-65]()
- [albumentations/augmentations/blur/transforms.py:67-189]()
- [albumentations/augmentations/blur/transforms.py:191-466]()
- [albumentations/augmentations/blur/transforms.py:468-614]()
- [albumentations/augmentations/blur/transforms.py:616-811]()
- [albumentations/augmentations/blur/transforms.py:813-951]()
- [albumentations/augmentations/blur/transforms.py:953-1171]()
- [albumentations/augmentations/blur/transforms.py:1173-1325]()
- [albumentations/augmentations/blur/transforms.py:1327-1448]()

## Blur Transforms

### Simple Blurs

#### Blur

The `Blur` transform applies a basic box filter to the image, creating a simple blurring effect. It's computationally efficient but produces less natural results than Gaussian blur.

```python
import albumentations as A
import cv2
import numpy as np

# Create a simple blur with kernel size between 3 and 7
transform = A.Blur(blur_limit=(3, 7), p=1.0)

# Apply to an image
result = transform(image=image)
blurred_image = result["image"]
```

Key parameters:
- `blur_limit`: Range of kernel sizes to use (odd numbers only, ≥ 3)
- `p`: Probability of applying the transform

Sources:
- [albumentations/augmentations/blur/transforms.py:67-147](albumentations/augmentations/blur/transforms.py:67-147)
- [albumentations/augmentations/blur/functional.py:29-45](albumentations/augmentations/blur/functional.py:29-45)

#### MedianBlur

`MedianBlur` applies a median filter to the image, which is particularly effective at removing salt-and-pepper noise while preserving edges.

```python
import albumentations as A

# Create a median blur with kernel size between 3 and 7
transform = A.MedianBlur(blur_limit=(3, 7), p=1.0)

# Apply to an image
result = transform(image=image)
median_blurred_image = result["image"]
```

Key parameters:
- `blur_limit`: Range of kernel sizes to use (odd numbers only, ≥ 3)
- `p`: Probability of applying the transform

Sources:
- [albumentations/augmentations/blur/transforms.py:328-401](albumentations/augmentations/blur/transforms.py:328-401)
- [albumentations/augmentations/blur/functional.py:47-64](albumentations/augmentations/blur/functional.py:47-64)

### Gaussian-based Blurs

#### GaussianBlur

`GaussianBlur` applies a Gaussian filter to create a more natural blur effect. It uses a bell-shaped kernel that gives more weight to central pixels, resulting in smoother and more visually pleasant blurring.

```python
import albumentations as A

# Create a Gaussian blur with sigma between 0.5 and 3.0
transform = A.GaussianBlur(sigma_limit=(0.5, 3.0), p=1.0)

# Or specify both sigma and kernel size
transform = A.GaussianBlur(blur_limit=(3, 7), sigma_limit=(0.5, 3.0), p=1.0)
```

Key parameters:
- `sigma_limit`: Range of standard deviation values for Gaussian kernel
- `blur_limit`: Optional range of kernel sizes (if 0, calculated from sigma)
- `p`: Probability of applying the transform

Sources:
- [albumentations/augmentations/blur/transforms.py:403-523](albumentations/augmentations/blur/transforms.py:403-523)
- [albumentations/augmentations/blur/functional.py:347-422](albumentations/augmentations/blur/functional.py:347-422)

#### AdvancedBlur

`AdvancedBlur` provides a highly configurable blur effect based on the Generalized Gaussian distribution. It can create a wide range of blur types, from box-like to peaked blurs, and supports anisotropic blurring and kernel noise.

```python
import albumentations as A

transform = A.AdvancedBlur(
    blur_limit=(3, 7),
    sigma_x_limit=(0.2, 1.0),
    sigma_y_limit=(0.2, 1.0),
    rotate_limit=(-90, 90),
    beta_limit=(0.5, 8.0),
    noise_limit=(0.9, 1.1),
    p=1.0
)
```

Key parameters:
- `blur_limit`: Range of kernel sizes
- `sigma_x_limit`/`sigma_y_limit`: Blur strength in x/y directions
- `rotate_limit`: Range of kernel rotation angles (degrees)
- `beta_limit`: Shape parameter for Generalized Gaussian (β=1 is standard Gaussian)
- `noise_limit`: Range for multiplicative noise to kernel
- `p`: Probability of applying the transform

Sources:
- [albumentations/augmentations/blur/transforms.py:665-811](albumentations/augmentations/blur/transforms.py:665-811)

### Motion-based Blurs

#### MotionBlur

`MotionBlur` simulates the effect of movement during image capture by applying a directional blur. This can represent either camera shake or object motion.

```python
import albumentations as A

# Create a motion blur with random angle
transform = A.MotionBlur(blur_limit=(3, 7), p=1.0)

# Motion blur with specified angle and direction ranges
transform = A.MotionBlur(
    blur_limit=(3, 7),
    angle_range=(0, 45),  # Only blur in directions 0-45 degrees
    direction_range=(0.5, 1.0),  # Forward-biased motion
    p=1.0
)
```

Key parameters:
- `blur_limit`: Range of kernel sizes
- `angle_range`: Range of motion directions in degrees
- `direction_range`: Range for motion bias (-1.0 to 1.0)
- `allow_shifted`: Allow random kernel position shifts
- `p`: Probability of applying the transform

The `angle_range` and `direction_range` provide fine control over motion simulation:
- `angle` controls the orientation of the motion line (0° = horizontal, 90° = vertical)
- `direction` controls how the blur extends from center point:
  - -1.0: Backward only (←•)
  - 0.0: Equal in both directions (←•→)
  - 1.0: Forward only (•→)

Sources:
- [albumentations/augmentations/blur/transforms.py:149-326](albumentations/augmentations/blur/transforms.py:149-326)
- [albumentations/augmentations/blur/functional.py:246-309](albumentations/augmentations/blur/functional.py:246-309)

#### Defocus

`Defocus` simulates camera lens defocus by applying a disk-shaped blur kernel that mimics the bokeh effect from out-of-focus lenses.

```python
import albumentations as A

# Basic defocus with default parameters
transform = A.Defocus(p=1.0)

# Custom defocus with specified radius and alias blur
transform = A.Defocus(
    radius=(3, 10),      # Defocus strength
    alias_blur=(0.1, 0.5),  # Gaussian smoothing of disk edge
    p=1.0
)
```

Key parameters:
- `radius`: Range for defocus disk radius (larger = stronger blur)
- `alias_blur`: Range for Gaussian smoothing of the disk edge (reduces aliasing)
- `p`: Probability of applying the transform

The defocus effect is created by:
1. Creating a circular disk kernel of specified radius
2. Applying Gaussian blur to smooth the disk edges (controlled by `alias_blur`)
3. Convolving the image with the normalized kernel

Sources:
- [albumentations/augmentations/blur/transforms.py:1173-1325]()
- [albumentations/augmentations/blur/functional.py:122-146]()

#### ZoomBlur

`ZoomBlur` creates the effect of camera zooming during image capture by combining multiple scaled versions of the image centered at the image center. This produces a radial blur effect emanating from the center point.

```python
import albumentations as A

# Basic zoom blur
transform = A.ZoomBlur(p=1.0)

# Custom zoom blur with specified range
transform = A.ZoomBlur(
    max_factor=(1.0, 1.5),  # Maximum zoom factor
    step_factor=(0.01, 0.03),  # Step size between zoom levels
    p=1.0
)
```

Key parameters:
- `max_factor`: Range for maximum zoom factor (1.0 = no zoom, higher = stronger effect)
- `step_factor`: Range for step size between zoom levels (smaller = smoother but slower)
- `p`: Probability of applying the transform

The zoom blur effect is created by:
1. Generating a sequence of zoom factors from 1.0 to `max_factor` with `step_factor` increments
2. Creating cropped and scaled versions of the image for each zoom factor
3. Averaging all zoomed versions with the original image

Sources:
- [albumentations/augmentations/blur/transforms.py:1327-1448]()
- [albumentations/augmentations/blur/functional.py:148-190]()

### Special Effect Blurs

#### GlassBlur

`GlassBlur` simulates the effect of looking through textured glass by locally shuffling pixels in the image. This creates a distorted, frosted glass-like appearance.

```python
import albumentations as A

transform = A.GlassBlur(
    sigma=0.7,
    max_delta=4,
    iterations=2,
    mode="fast",
    p=1.0
)
```

Key parameters:
- `sigma`: Standard deviation of Gaussian blur
- `max_delta`: Maximum pixel displacement
- `iterations`: Number of shuffle iterations
- `mode`: "fast" or "exact" computation method
- `p`: Probability of applying the transform

Sources:
- [albumentations/augmentations/blur/transforms.py:525-662](albumentations/augmentations/blur/transforms.py:525-662)
- [albumentations/augmentations/blur/functional.py:66-120](albumentations/augmentations/blur/functional.py:66-120)

## Kernel Creation Strategies

Blur transforms use different kernel creation strategies depending on the desired effect:

### Box Filter (Blur)

The simplest blur kernel is a uniform box filter where all elements have equal weight:

```
Kernel = [1 1 1]  (for ksize=3)
         [1 1 1]
         [1 1 1]
```

This is implemented by OpenCV's `cv2.blur()` function and provides fast but less natural blurring.

Sources:
- [albumentations/augmentations/blur/functional.py:29-45]()

### Gaussian Kernel (GaussianBlur)

Gaussian kernels are created using the formula:

```
K(x, y) = exp(-0.5 * ((x/σ)² + (y/σ)²))
```

Where σ (sigma) controls the spread. The kernel size is computed as `int(sigma * 3.5) * 2 + 1` when `blur_limit=0`, matching PIL's implementation.

The implementation uses separable 1D convolutions for efficiency:
1. Create 1D Gaussian kernel: `kernel_1d = exp(-0.5 * (x/σ)²)`
2. Normalize: `kernel_1d = kernel_1d / sum(kernel_1d)`
3. Apply as separable convolution (horizontal then vertical)

Sources:
- [albumentations/augmentations/blur/functional.py:365-418]()
- [albumentations/augmentations/blur/functional.py:420-439]()

### Motion Kernel (MotionBlur)

Motion blur kernels simulate directional motion by creating a line of pixels:

```mermaid
flowchart LR
    params["Input Parameters"] --> angle["angle: orientation"]
    params --> direction["direction: bias -1 to 1"]
    params --> ksize["kernel_size: length"]
    
    angle --> line["Create line coordinates"]
    direction --> bias["Apply direction bias"]
    ksize --> line
    
    bias --> line
    line --> clip["Clip to kernel bounds"]
    clip --> unique["Remove duplicate points"]
    unique --> normalize["Normalize kernel sum"]
    
    normalize --> output["Motion Kernel"]
```

The algorithm:
1. Calculate line direction from angle (in radians)
2. Generate points along the line with direction bias:
   - `direction = -1.0`: Only backward from center
   - `direction = 0.0`: Symmetric around center
   - `direction = 1.0`: Only forward from center
3. Optionally shift the entire line if `allow_shifted=True`
4. Convert to discrete pixel coordinates and normalize

Sources:
- [albumentations/augmentations/blur/functional.py:246-327]()
- [tests/functional/test_blur.py:149-451]()

### Defocus Disk Kernel

Defocus kernels simulate lens bokeh using a circular disk:

```
1. Create disk: (x² + y²) ≤ radius²
2. Apply Gaussian smoothing to disk edges
3. Normalize disk sum to 1.0
```

The `alias_blur` parameter controls edge smoothness, reducing aliasing artifacts.

Sources:
- [albumentations/augmentations/blur/functional.py:122-146]()

### Generalized Gaussian Kernel (AdvancedBlur)

`AdvancedBlur` uses a Generalized Gaussian distribution with shape parameter β:

```
K(x, y) = exp(-((x/σ_x)² + (y/σ_y)²)^(β/2))
```

- β = 1: Standard Gaussian (smooth blur)
- β < 1: Flatter distribution (wider blur)
- β > 1: Peaked distribution (sharper blur)

The kernel can be rotated and have multiplicative noise added for more complex effects.

Sources:
- [albumentations/augmentations/blur/transforms.py:953-1171]()

## Parameter Ranges and Validation

### blur_limit Parameter

Most blur transforms use `blur_limit` to control kernel size:

```python
transform = A.Blur(blur_limit=7)           # Range: (3, 7)
transform = A.Blur(blur_limit=(5, 9))      # Range: (5, 9)
```

The `process_blur_limit()` function enforces these constraints:

| Constraint | Behavior | Example |
|------------|----------|---------|
| Minimum value | Values < min_value are adjusted to min_value | `(1, 5)` → `(3, 5)` (if min=3) |
| Odd values only | Even values are rounded up | `(3, 4)` → `(3, 5)` |
| Range validation | If min > max, both set to max | `(7, 5)` → `(5, 5)` |
| Single value | Converted to range | `7` → `(3, 7)` |

Warnings are issued for automatic adjustments.

Sources:
- [albumentations/augmentations/blur/functional.py:193-244]()
- [tests/test_blur.py:100-181]()

### sigma_limit Parameter (GaussianBlur)

Controls Gaussian kernel spread:

```python
transform = A.GaussianBlur(sigma_limit=(0.5, 3.0))
```

- Must be non-negative
- Larger sigma = stronger blur
- When `blur_limit=0`, kernel size is computed as `int(sigma * 3.5) * 2 + 1`

Sources:
- [albumentations/augmentations/blur/transforms.py:616-811]()
- [tests/test_blur.py:207-244]()

### Angle and Direction Parameters (MotionBlur)

Control motion blur characteristics:

| Parameter | Range | Effect |
|-----------|-------|--------|
| `angle_range` | `(0, 360)` degrees | Orientation of motion line |
| `direction_range` | `(-1.0, 1.0)` | Blur direction bias |
| `allow_shifted` | Boolean | Allow kernel offset from center |

Direction examples:
- `-1.0`: Blur only backward (←•)
- `0.0`: Symmetric blur (←•→)
- `1.0`: Blur only forward (•→)

Sources:
- [albumentations/augmentations/blur/transforms.py:191-466]()
- [tests/functional/test_blur.py:189-229]()

### Sampling Odd Values

The `sample_odd_from_range()` function ensures kernel sizes are always odd:

```python
# Samples odd values from range [low, high]
value = sample_odd_from_range(random_state, low=3, high=9)
# Possible values: 3, 5, 7, 9
```

Implementation:
1. Normalize `low` to nearest odd ≥ 3
2. Normalize `high` to nearest odd ≥ 3
3. Calculate number of odd values in range: `(high - low) // 2 + 1`
4. Sample uniformly from odd values

Sources:
- [albumentations/augmentations/blur/functional.py:329-363]()
- [tests/functional/test_blur.py:6-41]()

### Transform Application Flow

The diagram below shows how blur transforms process images:

```mermaid
sequenceDiagram
    participant User
    participant Transform as "Blur Transform"
    participant GetParams as "get_params()"
    participant Apply as "apply()"
    participant Functional as "fblur module"
    
    User->>Transform: __call__(image=img)
    Transform->>Transform: Check probability p
    
    alt probability passed
        Transform->>GetParams: Generate random parameters
        
        alt Simple blur (Blur, MedianBlur)
            GetParams->>GetParams: sample_odd_from_range()
            GetParams-->>Transform: kernel_size
        end
        
        alt Gaussian blur
            GetParams->>GetParams: Random sigma
            GetParams->>Functional: create_gaussian_kernel_1d()
            Functional-->>GetParams: kernel_1d
            GetParams-->>Transform: kernel
        end
        
        alt Motion blur
            GetParams->>GetParams: Random angle, direction
            GetParams->>Functional: create_motion_kernel()
            Functional-->>GetParams: kernel
            GetParams-->>Transform: kernel
        end
        
        Transform->>Apply: apply(img, **params)
        Apply->>Functional: box_blur() / median_blur() / convolve()
        Functional-->>Apply: blurred_img
        Apply-->>Transform: blurred_img
    end
    
    Transform-->>User: transformed result
```

Key steps:
1. Transform checks if probability `p` is satisfied
2. `get_params()` or `get_params_dependent_on_data()` generates random parameters
3. For kernel-based blurs, appropriate kernel generation function is called
4. `apply()` method dispatches to functional implementation
5. Functional layer performs actual image processing (OpenCV operations)
6. Transformed image is returned

Sources:
- [albumentations/augmentations/blur/transforms.py:176-189]()
- [albumentations/augmentations/blur/transforms.py:440-466]()
- [albumentations/augmentations/blur/transforms.py:797-811]()
- [albumentations/augmentations/blur/functional.py:29-45]()
- [albumentations/augmentations/blur/functional.py:47-64]()

## Transform Characteristics and Use Cases

Different blur transforms produce distinct visual effects that simulate various real-world phenomena:

| Transform | Visual Effect | Kernel Type | Common Use Cases |
|-----------|---------------|-------------|------------------|
| Blur | Uniform smoothing | Box filter | Fast general blur, slight defocus |
| MedianBlur | Edge-preserving | Median filter | Salt-and-pepper noise removal, boundary preservation |
| GaussianBlur | Natural smooth blur | Gaussian | Camera defocus, background blur, bokeh simulation |
| MotionBlur | Directional streaking | Motion line | Camera shake, moving objects, action photography |
| Defocus | Circular bokeh | Defocus disk | Out-of-focus lens simulation, depth-of-field effects |
| ZoomBlur | Radial streaking | Multi-scale | Camera zoom during exposure, speed effects |
| GlassBlur | Pixelated distortion | Pixel shuffle + Gaussian | Frosted glass, privacy blur, underwater refraction |
| AdvancedBlur | Complex directional | Generalized Gaussian | Anisotropic blur, advanced camera effects, realistic simulation |

Sources:
- [albumentations/augmentations/blur/transforms.py:67-150]()
- [albumentations/augmentations/blur/transforms.py:191-397]()
- [albumentations/augmentations/blur/transforms.py:468-614]()
- [albumentations/augmentations/blur/transforms.py:616-811]()
- [albumentations/augmentations/blur/transforms.py:813-951]()
- [albumentations/augmentations/blur/transforms.py:953-1171]()
- [albumentations/augmentations/blur/transforms.py:1173-1325]()
- [albumentations/augmentations/blur/transforms.py:1327-1448]()

## Usage Guidelines

### Choosing the Right Blur Transform

Selection criteria based on use case:

**For general image augmentation:**
- `GaussianBlur` - Most natural-looking, good default choice
- `Blur` - Faster but less natural appearance
- `MotionBlur` - For datasets with motion artifacts

**For simulating specific camera effects:**
- `Defocus` - Out-of-focus regions, bokeh effects
- `MotionBlur` - Camera shake or moving subjects
- `ZoomBlur` - Zoom during exposure

**For specialized applications:**
- `MedianBlur` - When edge preservation is important
- `GlassBlur` - Privacy applications, artistic effects
- `AdvancedBlur` - Complex blur patterns, research

### Combining Multiple Blur Effects

Multiple blur effects can be combined using composition transforms:

```python
import albumentations as A

# Apply one random blur type
transform = A.Compose([
    A.OneOf([
        A.GaussianBlur(blur_limit=(3, 7), sigma_limit=0, p=1),
        A.MotionBlur(blur_limit=(3, 7), p=1),
        A.MedianBlur(blur_limit=(3, 7), p=1),
    ], p=0.3),  # 30% chance of applying some blur
])

# Sequential blur application (creates stronger effects)
transform = A.Compose([
    A.GaussianBlur(sigma_limit=(0.1, 0.5), p=0.2),
    A.MotionBlur(blur_limit=(3, 5), p=0.1),
])
```

### Performance Considerations

Blur transform performance characteristics:

| Transform | Relative Speed | Notes |
|-----------|---------------|-------|
| Blur | Fastest | Box filter is highly optimized |
| MedianBlur | Fast | Single-pass algorithm |
| GaussianBlur | Fast | Separable convolution (2 passes) |
| MotionBlur | Fast | Small kernel, simple convolution |
| Defocus | Medium | Convolution with larger kernel |
| AdvancedBlur | Slow | Complex kernel generation |
| GlassBlur | Slow | Multiple iterations, pixel shuffling |
| ZoomBlur | Slowest | Multiple image resizes and blends |

For production pipelines, prefer `GaussianBlur`, `Blur`, or `MedianBlur` when speed matters.

Sources:
- [README.md:419-472]()
- [tests/aug_definitions.py:27-30]()

## Implementation Notes

### Image Type Handling

All blur and noise transforms support both uint8 and float32 image types. The transforms preserve the input image type in the output:

```python
# Works with uint8 images (0-255 values)
result = transform(image=uint8_image)

# Also works with float32 images (0.0-1.0 values)
result = transform(image=float32_image)
```

The internal implementations handle type conversions as needed, ensuring consistent results across image types.

Sources:
- [tests/test_augmentations.py:986-1009](tests/test_augmentations.py:986-1009)

### Channel Support

Most blur transforms support both grayscale (single-channel) and RGB/multi-channel images. Some transforms like MotionBlur have specific behavior for different channel counts:

```python
# Works with grayscale images
result = transform(image=grayscale_image)

# Works with RGB images
result = transform(image=rgb_image)

# Many also work with multi-channel images (>3 channels)
result = transform(image=multi_channel_image)
```

Sources:
- [tests/test_augmentations.py:502-524](tests/test_augmentations.py:502-524)
- [tests/test_augmentations.py:576-597](tests/test_augmentations.py:576-597)

## Conclusion

Blur and noise transforms provide essential tools for image augmentation, simulating real-world camera effects and image degradations. These transforms help in creating robust computer vision models by exposing them to a wide range of image quality variations during training.

For related transformations, see:
- [Pixel-Level Transforms](#3.1) for color and intensity modifications
- [Dropout Transforms](#3.4) for region-based dropouts
- [Mixing Transforms](#3.5) for combining multiple images

---

# Page: Dropout Transforms

# Dropout Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albumentations/augmentations/crops/functional.py](albumentations/augmentations/crops/functional.py)
- [albumentations/augmentations/dropout/functional.py](albumentations/augmentations/dropout/functional.py)
- [albumentations/augmentations/dropout/transforms.py](albumentations/augmentations/dropout/transforms.py)
- [albumentations/augmentations/utils.py](albumentations/augmentations/utils.py)
- [tests/aug_definitions.py](tests/aug_definitions.py)
- [tests/functional/test_dropout.py](tests/functional/test_dropout.py)

</details>



Dropout transforms are a collection of augmentation techniques that selectively remove portions of image data to help neural networks become more robust to occlusions, missing data, and variable object completeness. These transforms simulate real-world situations where objects may be partially visible, corrupted, or occluded, thereby improving model generalization.

This document covers the various dropout transform implementations in the Albumentations library, their parameters, and how they can be applied in image augmentation pipelines.

## Overview of Dropout Transforms

Dropout transforms in Albumentations provide several different strategies for selectively removing or masking portions of image data:

```mermaid
graph TD
    subgraph "Dropout Transforms"
        CD["CoarseDropout"] --> |"Random rectangular regions"| img
        GD["GridDropout"] --> |"Grid-based regions"| img
        XY["XYMasking"] --> |"Strips along X/Y axes"| img
        ChanD["ChannelDropout"] --> |"Entire color channels"| img
        MD["MaskDropout"] --> |"Object-level regions"| img
        E["Erasing"] --> |"Random rectangular regions"| img
        CCD["ConstrainedCoarseDropout"] --> |"Object-constrained regions"| img
        img[("Input Image")]
    end
```

**Diagram: Types of Dropout Transforms in Albumentations**

Sources: 
- [albumentations/augmentations/dropout/coarse_dropout.py:26-568]()
- [albumentations/augmentations/dropout/grid_dropout.py:22-166]()
- [albumentations/augmentations/dropout/xy_masking.py:24-186]()
- [albumentations/augmentations/dropout/channel_dropout.py:27-134]()
- [albumentations/augmentations/dropout/mask_dropout.py:26-241]()

## Transform Hierarchy

The dropout transforms in Albumentations follow a clear inheritance hierarchy, with most dropout transforms inheriting from a common base class:

```mermaid
classDiagram
    class "BaseTransform" {
        +__call__()
        +apply()
        +get_params()
    }
    
    class "DualTransform" {
        +apply_to_mask()
        +apply_to_bboxes()
        +apply_to_keypoints()
    }
    
    class "ImageOnlyTransform" {
        +apply()
    }
    
    class "BaseDropout" {
        +fill
        +fill_mask
        +apply()
    }
    
    class "CoarseDropout" {
        +num_holes_range
        +hole_height_range
        +hole_width_range
    }
    
    class "GridDropout" {
        +ratio
        +unit_size_range
        +holes_number_xy
    }
    
    class "Erasing" {
        +scale
        +ratio
    }
    
    class "ConstrainedCoarseDropout" {
        +mask_indices
        +bbox_labels
    }
    
    class "XYMasking" {
        +num_masks_x
        +num_masks_y
        +mask_x_length
        +mask_y_length
    }
    
    class "ChannelDropout" {
        +channel_drop_range
    }
    
    class "MaskDropout" {
        +max_objects
    }
    
    BaseTransform <|-- DualTransform
    BaseTransform <|-- ImageOnlyTransform
    DualTransform <|-- BaseDropout
    ImageOnlyTransform <|-- ChannelDropout
    DualTransform <|-- MaskDropout
    BaseDropout <|-- CoarseDropout
    BaseDropout <|-- GridDropout
    BaseDropout <|-- Erasing
    BaseDropout <|-- ConstrainedCoarseDropout
    BaseDropout <|-- XYMasking
```

**Diagram: Dropout Transform Class Hierarchy**

Sources:
- [albumentations/augmentations/dropout/coarse_dropout.py:26-568]()
- [albumentations/augmentations/dropout/grid_dropout.py:22-166]()
- [albumentations/augmentations/dropout/xy_masking.py:24-186]()
- [albumentations/augmentations/dropout/channel_dropout.py:27-134]()
- [albumentations/augmentations/dropout/mask_dropout.py:26-241]()

## Key Transforms and Usage

### CoarseDropout

`CoarseDropout` randomly drops out rectangular regions from the image. It is an evolution of CutOut and Random Erasing techniques, offering flexibility in the size, number, and fill values for dropout regions.

```python
# Example usage
import albumentations as A
import numpy as np

image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)

# Basic usage with default parameters
transform = A.CoarseDropout(p=1.0)

# Custom configuration
transform = A.CoarseDropout(
    num_holes_range=(3, 7),            # 3-7 holes
    hole_height_range=(10, 20),        # 10-20 pixel height
    hole_width_range=(10, 20),         # 10-20 pixel width
    fill="random_uniform",             # Random color for each hole
    p=1.0
)

transformed = transform(image=image)
transformed_image = transformed["image"]
```

Key parameters:
- `num_holes_range`: Range for the number of regions to drop out
- `hole_height_range`: Range for the height of dropout regions (pixels or fraction)
- `hole_width_range`: Range for the width of dropout regions (pixels or fraction)
- `fill`: Value or method for filling dropped regions
- `fill_mask`: Value for filling dropped regions in the mask (if applicable)

Sources:
- [albumentations/augmentations/dropout/coarse_dropout.py:26-193]()

### GridDropout

`GridDropout` applies dropout to image regions in a grid pattern, creating a structured form of occlusion that differs from the random placement in `CoarseDropout`.

```python
# Example usage
import albumentations as A
import numpy as np

image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)

transform = A.GridDropout(
    ratio=0.3,                 # Ratio of holes to unit size
    unit_size_range=(10, 20),  # Size range of grid units
    random_offset=True,        # Random offset for grid
    p=1.0
)

transformed = transform(image=image)
transformed_image = transformed["image"]
```

Key parameters:
- `ratio`: Ratio of the dropout area to the grid unit size
- `unit_size_range`: Range for sampling grid size
- `holes_number_xy`: Number of grid units in x and y directions
- `random_offset`: Whether to offset the grid randomly
- `fill`: Value for dropped pixels
- `fill_mask`: Value for dropped pixels in mask

Sources:
- [albumentations/augmentations/dropout/grid_dropout.py:22-166]()

### ChannelDropout

`ChannelDropout` randomly drops one or more color channels in the image. This helps models become more robust to missing or corrupted channel information.

```python
# Example usage
import albumentations as A
import numpy as np

image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)

transform = A.ChannelDropout(
    channel_drop_range=(1, 2),  # Randomly drop 1-2 channels
    fill=128,                   # Fill with gray
    p=1.0
)

transformed = transform(image=image)
transformed_image = transformed["image"]
```

Key parameters:
- `channel_drop_range`: Range for the number of channels to drop
- `fill`: Value to fill the dropped channels with

Sources:
- [albumentations/augmentations/dropout/channel_dropout.py:27-134]()

### MaskDropout

`MaskDropout` operates at the object level, dropping out entire objects identified in a segmentation mask. This helps models become robust to variable object counts and positions.

```python
# Example usage
import albumentations as A
import numpy as np

image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
mask = np.zeros((100, 100), dtype=np.uint8)
mask[20:40, 20:40] = 1  # Object 1
mask[60:80, 60:80] = 2  # Object 2

transform = A.MaskDropout(
    max_objects=1,   # Drop at most 1 object
    fill=0,          # Fill with black
    fill_mask=0,     # Fill mask with 0
    p=1.0
)

transformed = transform(image=image, mask=mask)
transformed_image = transformed["image"]
transformed_mask = transformed["mask"]
```

Key parameters:
- `max_objects`: Maximum number of objects to drop out
- `fill`: Value for dropped pixels in the image
- `fill_mask`: Value for dropped pixels in the mask

Sources:
- [albumentations/augmentations/dropout/mask_dropout.py:26-242]()

### XYMasking

`XYMasking` applies masking strips along the X and Y axes of an image. This is particularly useful for audio spectrograms, time-series data visualizations, and other grid-like data representations.

```python
# Example usage
import albumentations as A
import numpy as np

image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)

transform = A.XYMasking(
    num_masks_x=(1, 3),     # 1-3 horizontal strips
    num_masks_y=(1, 3),     # 1-3 vertical strips
    mask_x_length=(5, 20),  # 5-20 pixels width
    mask_y_length=(5, 20),  # 5-20 pixels height
    fill=0,                 # Fill with black
    p=1.0
)

transformed = transform(image=image)
transformed_image = transformed["image"]
```

Key parameters:
- `num_masks_x`: Number of horizontal strips to mask
- `num_masks_y`: Number of vertical strips to mask
- `mask_x_length`: Width of horizontal masks
- `mask_y_length`: Height of vertical masks
- `fill`: Value for dropped pixels
- `fill_mask`: Value for dropped pixels in mask

Sources:
- [albumentations/augmentations/dropout/xy_masking.py:24-186]()

### Erasing

`Erasing` implements the Random Erasing Data Augmentation technique, which randomly masks out rectangular regions in the image.

```python
# Example usage
import albumentations as A
import numpy as np

image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)

transform = A.Erasing(
    scale=(0.02, 0.33),  # Scale range for erased area
    ratio=(0.3, 3.3),    # Aspect ratio range
    p=1.0
)

transformed = transform(image=image)
transformed_image = transformed["image"]
```

Key parameters:
- `scale`: Range for the proportion of image area to erase
- `ratio`: Range for the aspect ratio of the erased region
- `fill`: Value for dropped pixels
- `fill_mask`: Value for dropped pixels in mask

Sources:
- [albumentations/augmentations/dropout/coarse_dropout.py:195-348]()

### ConstrainedCoarseDropout

`ConstrainedCoarseDropout` applies coarse dropout to regions containing specific objects in the image. Objects can be specified either by class indices in a segmentation mask or by labels in bounding box annotations.

```python
# Example usage with segmentation mask
import albumentations as A
import numpy as np

image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
mask = np.zeros((100, 100), dtype=np.uint8)
mask[10:30, 10:30] = 1  # Object of class 1
mask[40:60, 40:60] = 2  # Object of class 2

transform = A.ConstrainedCoarseDropout(
    num_holes_range=(2, 4),       # 2-4 holes per object
    hole_height_range=(0.2, 0.4), # 20-40% of object height/size
    hole_width_range=(0.2, 0.4),  # 20-40% of object width/size
    mask_indices=[1, 2],          # Target objects of class 1 and 2
    fill=0,                       # Fill holes with black
    p=1.0
)

transformed = transform(image=image, mask=mask)
transformed_image = transformed["image"]
transformed_mask = transformed["mask"]
```

Key parameters:
- `num_holes_range`: Range for number of holes per object
- `hole_height_range`: Range for hole height as proportion of object height/size
- `hole_width_range`: Range for hole width as proportion of object width/size
- `mask_indices`: List of class indices in segmentation mask to target
- `bbox_labels`: List of object labels in bbox annotations to target
- `fill`: Value for dropped pixels
- `fill_mask`: Value for dropped pixels in mask

Sources:
- [albumentations/augmentations/dropout/coarse_dropout.py:351-567]()

## Visual Comparison of Dropout Techniques

The following diagram illustrates how different dropout transforms affect an input image:

```mermaid
graph TD
    subgraph "Input"
        original["Original Image"]
    end
    
    subgraph "Dropout Transforms"
        cd["CoarseDropout"]
        gd["GridDropout"]
        ch["ChannelDropout"]
        md["MaskDropout"]
        xy["XYMasking"]
        er["Erasing"]
        cc["ConstrainedCoarseDropout"]
    end
    
    subgraph "Results"
        res1["Random rectangular\ndropout regions"]
        res2["Grid pattern\ndropout regions"]
        res3["One or more\nchannels dropped"]
        res4["Entire objects\ndropped"]
        res5["Horizontal/Vertical\nstrips dropped"]
        res6["Single large\nrandom region dropped"]
        res7["Object-specific\ndropout regions"]
    end
    
    original --> cd --> res1
    original --> gd --> res2
    original --> ch --> res3
    original --> md --> res4
    original --> xy --> res5
    original --> er --> res6
    original --> cc --> res7
```

**Diagram: Visual Effect of Different Dropout Transforms**

Sources:
- [albumentations/augmentations/dropout/coarse_dropout.py:26-567]()
- [albumentations/augmentations/dropout/grid_dropout.py:22-166]()
- [albumentations/augmentations/dropout/xy_masking.py:24-186]()
- [albumentations/augmentations/dropout/channel_dropout.py:27-134]()
- [albumentations/augmentations/dropout/mask_dropout.py:26-241]()

## Common Parameters and Fill Options

Most dropout transforms in Albumentations share common parameters for controlling the fill values of the dropped regions:

| Fill Value | Description | Supported by |
|------------|-------------|--------------|
| Numeric (0, 255, etc.) | Constant value fills | All dropout transforms |
| Tuple (R, G, B) | Channel-specific values | All dropout transforms |
| "random" | Random values per pixel | CoarseDropout, GridDropout, XYMasking, Erasing, ConstrainedCoarseDropout |
| "random_uniform" | Single random color per hole | CoarseDropout, GridDropout, XYMasking, Erasing, ConstrainedCoarseDropout |
| "inpaint_telea" | OpenCV Telea inpainting method | CoarseDropout, GridDropout, XYMasking, Erasing, ConstrainedCoarseDropout, MaskDropout |
| "inpaint_ns" | OpenCV Navier-Stokes inpainting method | CoarseDropout, GridDropout, XYMasking, Erasing, ConstrainedCoarseDropout, MaskDropout |

Sources:
- [albumentations/augmentations/dropout/coarse_dropout.py:43-51]()
- [albumentations/augmentations/dropout/grid_dropout.py:40-48]()
- [albumentations/augmentations/dropout/xy_masking.py:46-54]()
- [albumentations/augmentations/dropout/mask_dropout.py:36-40]()

## Transform Pipeline Integration

Dropout transforms can be integrated into the Albumentations composition pipeline like any other transform:

```mermaid
flowchart LR
    subgraph "Augmentation Pipeline"
        direction LR
        compose["A.Compose"] --> transformList["Transform List"]
        transformList --> geometricTransforms["Geometric Transforms"]
        transformList --> pixelTransforms["Pixel-Level Transforms"] 
        transformList --> dropoutTransforms["Dropout Transforms"]
        
        dropoutTransforms --> cd["CoarseDropout"]
        dropoutTransforms --> gd["GridDropout"]
        dropoutTransforms --> chd["ChannelDropout"]
        dropoutTransforms --> md["MaskDropout"]
        dropoutTransforms --> xy["XYMasking"]
        dropoutTransforms --> er["Erasing"]
    end
    
    inputData["Input Data\n(image, mask, bbox, etc.)"] --> compose
    compose --> outputData["Transformed Data"]
```

**Diagram: Integration of Dropout Transforms in Augmentation Pipeline**

Sources:
- [tests/test_augmentations.py:49-62]()
- [tests/test_augmentations.py:88-99]()
- [tests/test_augmentations.py:242-254]()

## Usage Example with Composition

```python
import albumentations as A
import cv2
import numpy as np

# Create a sample image and mask
image = np.random.randint(0, 256, (300, 300, 3), dtype=np.uint8)
mask = np.zeros((300, 300), dtype=np.uint8)
mask[50:100, 50:100] = 1  # Object 1
mask[150:200, 150:200] = 2  # Object 2
bboxes = [[50, 50, 100, 100], [150, 150, 200, 200]]
labels = ['cat', 'dog']

# Create a transform pipeline with dropout transforms
transform = A.Compose([
    # Geometric transform
    A.RandomRotate90(p=0.5),
    
    # Pixel-level transform
    A.RandomBrightnessContrast(p=0.5),
    
    # Dropout transforms
    A.OneOf([
        A.CoarseDropout(num_holes_range=(3, 6), hole_height_range=(10, 20), hole_width_range=(10, 20), p=1.0),
        A.GridDropout(ratio=0.3, unit_size_range=(10, 40), p=1.0),
        A.ChannelDropout(channel_drop_range=(1, 2), p=1.0),
    ], p=0.5),
    
    # Conditional mask dropout
    A.MaskDropout(max_objects=1, p=0.5),
    
    # Resize to target size
    A.Resize(height=224, width=224)
], bbox_params=A.BboxParams(format='pascal_voc', label_fields=['labels']))

# Apply the transforms
transformed = transform(image=image, mask=mask, bboxes=bboxes, labels=labels)
```

Sources:
- [tests/test_augmentations.py:1087-1119]()
- [tests/test_augmentations.py:423-450]()

## Considerations When Using Dropout Transforms

1. **Selection and Probability**: Dropout transforms can significantly alter the image content, so adjust the probability (`p` parameter) based on your dataset and task. Using `A.OneOf([...])` with multiple dropout options can add diversity.

2. **Fill Values**: The fill value significantly impacts the transform's effect:
   - `0` (black) or `255` (white) are common choices for simple masking
   - Channel-specific values can be used for more control
   - "random" or "random_uniform" fill adds noise-like occlusion
   - Inpainting options preserve image structure while removing content

3. **Target Data Types**: Most dropout transforms work with:
   - Images (RGB, grayscale)
   - Masks (segmentation masks)
   - Bounding boxes (may be preserved or modified depending on the transform)
   - Keypoints (may be preserved or modified depending on the transform)

4. **Performance Impact**: Dropout transforms can be computationally intensive, especially with inpainting options or with large numbers of holes/regions.

Sources:
- [tests/test_augmentations.py:1025-1060]()
- [tests/test_augmentations.py:986-1008]()
- [albumentations/augmentations/dropout/mask_dropout.py:189-221]()

## Summary

Dropout transforms in Albumentations provide a diverse set of techniques for introducing controlled dropout effects in image data. These transforms help models become more robust to occlusions, missing data, and variable object completeness.

Key transform types include:
- Region-based dropouts (`CoarseDropout`, `GridDropout`, `XYMasking`)
- Channel-based dropouts (`ChannelDropout`)
- Object-based dropouts (`MaskDropout`, `ConstrainedCoarseDropout`)
- Specialized techniques (`Erasing`)

By incorporating these transforms into your augmentation pipeline, you can improve model generalization and robustness to real-world imaging conditions and variations.

---

# Page: 3D Transforms

# 3D Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albumentations/pytorch/transforms.py](albumentations/pytorch/transforms.py)
- [tests/aug_definitions.py](tests/aug_definitions.py)
- [tests/test_crop.py](tests/test_crop.py)
- [tests/test_pytorch.py](tests/test_pytorch.py)

</details>



## Purpose and Scope

3D transforms operate on volumetric data, such as medical imaging scans (CT, MRI) and video sequences. These transforms work directly with 3D arrays and their associated 3D masks, preserving the spatial relationships across the depth dimension. This page documents the transforms specifically designed for volumetric data that inherit from `Transform3D` and operate natively on 3D structures.

For information about 2D transforms that can be applied slice-by-slice to volumes, see [Spatial-Level Transforms](#3.3). For PyTorch tensor conversion, see [PyTorch Integration](#4).

**Sources:** [README.md:352-369]()

## Data Format and Target Types

3D transforms in Albumentations work with two primary target types:

| Target Type | Description | Shape |
|-------------|-------------|-------|
| `VOLUME` | 3D volumetric data with optional channels | `(D, H, W)` or `(D, H, W, C)` |
| `MASK3D` | Binary or multi-class 3D segmentation masks | `(D, H, W)` |

Where:
- `D` = Depth (number of slices/frames)
- `H` = Height (image height)
- `W` = Width (image width)  
- `C` = Channels (optional, e.g., RGB or multi-modal data)

**Sources:** [README.md:295-297](), [README.md:357-359]()

## Transform Taxonomy

```mermaid
graph TB
    subgraph "Transform Class Hierarchy"
        BasicTransform["BasicTransform<br/>Base class for all transforms"]
        Transform3D["Transform3D<br/>_targets = (VOLUME, MASK3D, KEYPOINTS)"]
        BasicTransform --> Transform3D
    end
    
    subgraph "3D Crop Transforms"
        Transform3D --> CenterCrop3D["CenterCrop3D<br/>size: tuple[int, int, int]"]
        Transform3D --> RandomCrop3D["RandomCrop3D<br/>size: tuple[int, int, int]"]
    end
    
    subgraph "3D Padding Transforms"
        Transform3D --> Pad3D["Pad3D<br/>padding: int or tuple"]
        Transform3D --> PadIfNeeded3D["PadIfNeeded3D<br/>min_zyx: tuple[int, int, int]<br/>pad_divisor_zyx: tuple[int, int, int]<br/>position: str"]
    end
    
    subgraph "3D Dropout Transforms"
        Transform3D --> CoarseDropout3D["CoarseDropout3D<br/>num_holes_range: tuple[int, int]<br/>hole_depth_range: tuple[float, float]<br/>hole_height_range: tuple[float, float]<br/>hole_width_range: tuple[float, float]"]
    end
    
    subgraph "3D Symmetry Transforms"
        Transform3D --> CubicSymmetry["CubicSymmetry<br/>Applies cubic symmetry operations"]
    end
    
    subgraph "Target Application Methods"
        Methods["apply_to_volume()<br/>apply_to_mask3d()<br/>apply_to_keypoints()"]
    end
    
    Transform3D --> Methods
```

**Sources:** [README.md:361-368](), [tests/aug_definitions.py:434-439]()

## Transform3D Base Class

`Transform3D` is the base class for all 3D-specific transforms. It defines the target types and dispatch mechanism for volumetric data.

### Key Characteristics

- **Supported Targets:** `VOLUME`, `MASK3D`, `KEYPOINTS`
- **Dimension Requirements:** Operates on 3D and 4D arrays
- **Target Methods:**
  - `apply_to_volume()` - Transforms volumetric data
  - `apply_to_mask3d()` - Transforms 3D segmentation masks
  - `apply_to_keypoints()` - Transforms 3D keypoint coordinates

### Difference from DualTransform

Unlike `DualTransform` which operates on 2D images/masks and associated bboxes/keypoints, `Transform3D`:
- Works with 3D volumetric structures (`D, H, W, C`)
- Does not support bounding boxes (3D bounding boxes are not yet implemented)
- Applies transformations across all three spatial dimensions simultaneously

**Sources:** [README.md:361-368](), [albumentations/pytorch/transforms.py:140-189]()

## Available 3D Transforms

### Crop Transforms

#### CenterCrop3D

Crops a fixed-size region from the center of a 3D volume.

**Parameters:**
- `size` (tuple[int, int, int]): Target crop size as `(depth, height, width)`
- `p` (float): Probability of applying the transform

**Behavior:**
- Calculates center coordinates along each axis
- Extracts a `size`-shaped region from the volume center
- If volume is smaller than `size`, the crop may extend beyond boundaries (consider using with `PadIfNeeded3D`)

**Example Usage:**
```python
import albumentations as A

transform = A.Compose([
    A.CenterCrop3D(size=(64, 128, 128), p=1.0)
])

result = transform(volume=volume, mask3d=mask3d)
```

**Sources:** [tests/aug_definitions.py:436](), [README.md:363]()

#### RandomCrop3D

Randomly crops a fixed-size region from a 3D volume.

**Parameters:**
- `size` (tuple[int, int, int]): Target crop size as `(depth, height, width)`
- `p` (float): Probability of applying the transform

**Behavior:**
- Randomly selects crop origin coordinates within valid bounds
- Extracts a `size`-shaped region from the random location
- Maintains spatial correspondence between volume and mask3d

**Example Usage:**
```python
transform = A.Compose([
    A.RandomCrop3D(size=(32, 64, 64), p=1.0)
])

result = transform(volume=volume, mask3d=mask3d)
```

**Sources:** [tests/aug_definitions.py:437](), [README.md:368]()

### Padding Transforms

#### Pad3D

Adds padding to all sides of a 3D volume.

**Parameters:**
- `padding` (int | tuple): Padding amount
  - If int: Same padding on all sides of all dimensions
  - If tuple of 3 ints: `(pad_z, pad_y, pad_x)` for each dimension
  - If tuple of 6 ints: `(pad_z_front, pad_z_back, pad_y_top, pad_y_bottom, pad_x_left, pad_x_right)`
- `fill` (int | float): Fill value for volume padding (default: 0)
- `fill_mask` (int | float): Fill value for mask3d padding (default: 0)
- `p` (float): Probability of applying the transform

**Behavior:**
- Pads volume and mask3d using specified padding amounts
- Supports symmetric and asymmetric padding
- Adjusts keypoint coordinates to account for padding offset

**Example Usage:**
```python
# Symmetric padding
transform = A.Compose([
    A.Pad3D(padding=10, fill=0, fill_mask=0, p=1.0)
])

# Asymmetric padding
transform = A.Compose([
    A.Pad3D(padding=(5, 5, 10, 10, 15, 15), fill=0, p=1.0)
])
```

**Sources:** [tests/aug_definitions.py:435](), [README.md:366]()

#### PadIfNeeded3D

Conditionally pads a 3D volume to ensure minimum dimensions or divisibility requirements.

**Parameters:**
- `min_zyx` (tuple[int, int, int] | None): Minimum `(depth, height, width)` dimensions
- `pad_divisor_zyx` (tuple[int, int, int] | None): Ensure dimensions are divisible by these values
- `position` (str): Padding position - `"center"`, `"top_left"`, `"top_right"`, `"bottom_left"`, `"bottom_right"` (default: `"center"`)
- `fill` (int | float): Fill value for volume (default: 0)
- `fill_mask` (int | float): Fill value for mask3d (default: 0)
- `p` (float): Probability of applying the transform

**Behavior:**
- Only applies padding if current dimensions are smaller than `min_zyx` or not divisible by `pad_divisor_zyx`
- Position parameter controls where the original data is placed within the padded volume
- Useful for ensuring input dimensions match model requirements (e.g., powers of 2 for U-Net architectures)

**Example Usage:**
```python
# Ensure minimum size
transform = A.Compose([
    A.PadIfNeeded3D(
        min_zyx=(64, 256, 256),
        position="center",
        fill=10,
        fill_mask=20,
        p=1.0
    )
])

# Ensure divisibility (common for encoder-decoder architectures)
transform = A.Compose([
    A.PadIfNeeded3D(
        pad_divisor_zyx=(16, 16, 16),
        position="center",
        fill=0,
        p=1.0
    )
])
```

**Sources:** [tests/aug_definitions.py:434](), [README.md:367]()

### Dropout Transforms

#### CoarseDropout3D

Randomly drops rectangular 3D regions (cuboids) from the volume, similar to Cutout augmentation but in 3D.

**Parameters:**
- `num_holes_range` (tuple[int, int]): Range for number of cuboid holes to create
- `hole_depth_range` (tuple[float, float]): Range for hole depth as fraction of volume depth (0.0-1.0) or pixel values if > 1
- `hole_height_range` (tuple[float, float]): Range for hole height as fraction or pixels
- `hole_width_range` (tuple[float, float]): Range for hole width as fraction or pixels
- `fill` (int | float): Fill value for dropped regions in volume (default: 0)
- `fill_mask` (int | None): Fill value for dropped regions in mask3d (default: None, which means mask is not modified)
- `p` (float): Probability of applying the transform

**Behavior:**
- Randomly generates cuboid holes within the volume
- Can specify dimensions as fractions (0.0-1.0) or absolute pixels (> 1)
- Useful for preventing overfitting by forcing model to use context beyond occluded regions
- If `fill_mask=None`, the mask remains unmodified (dropout only affects volume)

**Example Usage:**
```python
transform = A.Compose([
    A.CoarseDropout3D(
        num_holes_range=(1, 3),
        hole_depth_range=(0.1, 0.2),   # 10-20% of depth
        hole_height_range=(0.1, 0.2),  # 10-20% of height
        hole_width_range=(0.1, 0.2),   # 10-20% of width
        fill=0,
        fill_mask=None,  # Don't modify mask
        p=0.5
    )
])
```

**Sources:** [tests/aug_definitions.py:438](), [README.md:364]()

### Symmetry Transforms

#### CubicSymmetry

Applies cubic symmetry operations to volumetric data, including rotations and reflections that preserve cubic symmetry.

**Parameters:**
- `p` (float): Probability of applying the transform

**Behavior:**
- Randomly selects from 48 possible cubic symmetry operations (rotations and reflections)
- Maintains volumetric structure and relationships
- Particularly useful for crystallography, materials science, or any domain where cubic symmetry is relevant
- Applies the same transformation to both volume and mask3d

**Example Usage:**
```python
transform = A.Compose([
    A.CubicSymmetry(p=0.5)
])

result = transform(volume=volume, mask3d=mask3d)
```

**Sources:** [tests/aug_definitions.py:439](), [README.md:365]()

## 3D Transform Application Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Compose as "A.Compose"
    participant Transform3D as "Transform3D Instance"
    participant FunctionalLayer as "Functional Layer"
    
    User->>Compose: "transform(volume=vol,<br/>mask3d=mask)"
    
    rect rgb(240, 240, 240)
        Note over Compose,Transform3D: PARAMETER GENERATION
        Compose->>Transform3D: "get_params_dependent_on_data()"
        Transform3D->>Transform3D: "Generate random parameters<br/>(crop coords, hole positions, etc.)"
        Transform3D-->>Compose: "Random parameters dict"
    end
    
    rect rgb(240, 240, 240)
        Note over Compose,FunctionalLayer: VOLUME TRANSFORMATION
        Compose->>Transform3D: "apply_to_volume(volume, **params)"
        Transform3D->>FunctionalLayer: "Call functional implementation<br/>(e.g., crop_3d, pad_3d)"
        FunctionalLayer-->>Transform3D: "Transformed volume"
        Transform3D-->>Compose: "Transformed volume"
    end
    
    rect rgb(240, 240, 240)
        Note over Compose,FunctionalLayer: MASK3D TRANSFORMATION
        Compose->>Transform3D: "apply_to_mask3d(mask3d, **params)"
        Transform3D->>FunctionalLayer: "Call functional implementation<br/>(use same params as volume)"
        FunctionalLayer-->>Transform3D: "Transformed mask3d"
        Transform3D-->>Compose: "Transformed mask3d"
    end
    
    rect rgb(240, 240, 240)
        Note over Compose,Transform3D: KEYPOINTS TRANSFORMATION
        Compose->>Transform3D: "apply_to_keypoints(keypoints, **params)"
        Transform3D->>Transform3D: "Adjust 3D coordinates<br/>(account for crops, pads, etc.)"
        Transform3D-->>Compose: "Transformed keypoints"
    end
    
    Compose-->>User: "Return dict with transformed targets"
```

**Sources:** [README.md:352-369]()

## Integration with 2D Spatial Transforms

Most 2D spatial transforms (those inheriting from `DualTransform`) can also work with volumetric data by applying slice-by-slice transformations along the depth axis.

### Slice-by-Slice Behavior

For 2D transforms applied to 3D data:
- Volume shape `(D, H, W, C)` is processed as D separate 2D slices
- Each slice at depth index `d` has shape `(H, W, C)` and is transformed independently
- Transformations maintain consistency across slices (same parameters applied to all)
- Useful for applying 2D augmentations like rotation, blur, color jitter to each frame

### Transform Compatibility Table

| Transform Category | Native 3D Support | Slice-by-Slice Support | Example |
|-------------------|-------------------|----------------------|---------|
| **Crop Transforms** | ✓ (CenterCrop3D, RandomCrop3D) | ✓ (crops D dimension to 1 slice) | `CenterCrop(height=128, width=128)` |
| **Pad Transforms** | ✓ (Pad3D, PadIfNeeded3D) | ✓ | `PadIfNeeded(min_height=256, min_width=256)` |
| **Flip Transforms** | ✗ | ✓ | `HorizontalFlip()`, `VerticalFlip()` |
| **Rotation Transforms** | ✗ | ✓ | `Rotate()`, `SafeRotate()` |
| **Pixel Transforms** | ✗ | ✓ | `Blur()`, `GaussianNoise()`, `ColorJitter()` |
| **Dropout Transforms** | ✓ (CoarseDropout3D) | ✓ (CoarseDropout works 2D) | `GridDropout()` |

**Important Notes:**
- 2D transforms operating slice-by-slice may break temporal/depth coherence
- Use native 3D transforms when depth relationships are critical
- For video data, temporal coherence is important—use 3D transforms or transforms that maintain consistency

**Example: Mixed 2D and 3D Pipeline**
```python
transform = A.Compose([
    # Native 3D transforms
    A.RandomCrop3D(size=(64, 128, 128), p=1.0),
    A.PadIfNeeded3D(min_zyx=(64, 128, 128), p=1.0),
    
    # 2D transforms applied slice-by-slice
    A.HorizontalFlip(p=0.5),
    A.RandomBrightnessContrast(p=0.5),
    A.GaussianBlur(blur_limit=(3, 7), p=0.3),
    
    # Native 3D transforms
    A.CoarseDropout3D(
        num_holes_range=(1, 3),
        hole_depth_range=(0.1, 0.2),
        hole_height_range=(0.1, 0.2),
        hole_width_range=(0.1, 0.2),
        p=0.3
    ),
])
```

**Sources:** [README.md:229-230](), [README.md:291-350]()

## PyTorch Integration

### ToTensor3D

The `ToTensor3D` transform converts NumPy volumetric arrays to PyTorch tensors with channels-first format.

```mermaid
graph LR
    subgraph "Input Format (NumPy)"
        Input3D["(D, H, W)<br/>3D grayscale"]
        Input4D["(D, H, W, C)<br/>3D multi-channel"]
    end
    
    subgraph "ToTensor3D Transform"
        ToTensor3D["ToTensor3D<br/>transpose(3,0,1,2) or<br/>newaxis for C=1"]
    end
    
    subgraph "Output Format (PyTorch)"
        Output3D["(1, D, H, W)<br/>Adds channel dimension"]
        Output4D["(C, D, H, W)<br/>Channels-first"]
    end
    
    Input3D --> ToTensor3D
    Input4D --> ToTensor3D
    ToTensor3D --> Output3D
    ToTensor3D --> Output4D
```

**Key Features:**
- **Channels-First Conversion:** Transforms from `(D, H, W, C)` to `(C, D, H, W)`
- **Single-Channel Handling:** Adds channel dimension for `(D, H, W)` → `(1, D, H, W)`
- **Target Support:** Works with both `volume` and `mask3d` targets
- **Maintains Precision:** Preserves original data type (uint8, float32, etc.)

**Usage:**
```python
import albumentations as A

# Define augmentation pipeline
transform = A.Compose([
    A.RandomCrop3D(size=(64, 128, 128)),
    A.CoarseDropout3D(
        num_holes_range=(1, 2),
        hole_depth_range=(0.1, 0.2),
        hole_height_range=(0.1, 0.2),
        hole_width_range=(0.1, 0.2),
    ),
    A.ToTensor3D(p=1.0),
])

# Apply to volume and mask
result = transform(volume=volume, mask3d=mask3d)

# result["volume"]: torch.Tensor with shape (C, D, H, W)
# result["mask3d"]: torch.Tensor with shape (1, D, H, W) or (C, D, H, W)
```

**Implementation Details:**
- Located in: [albumentations/pytorch/transforms.py:140-189]()
- Inherits from: `BasicTransform`
- Target mapping:
  - `"volume"` → `apply_to_volume()`
  - `"mask3d"` → `apply_to_mask3d()`

**Dimension Validation:**
```python
# Valid inputs
volume_3d = np.random.rand(32, 64, 64)         # (D, H, W) → (1, 32, 64, 64)
volume_4d = np.random.rand(32, 64, 64, 3)      # (D, H, W, C) → (3, 32, 64, 64)

# Invalid input
volume_2d = np.random.rand(64, 64)              # Raises ValueError
```

**Sources:** [albumentations/pytorch/transforms.py:140-189](), [tests/test_pytorch.py:1-299]()

## Complete Usage Example

### Medical Imaging Pipeline

```python
import numpy as np
import albumentations as A

# Load 3D CT scan and segmentation mask
ct_volume = np.load("ct_scan.npy")       # Shape: (128, 256, 256, 1)
seg_mask = np.load("segmentation.npy")   # Shape: (128, 256, 256)

# Define 3D augmentation pipeline
transform = A.Compose([
    # Ensure minimum dimensions for model input
    A.PadIfNeeded3D(
        min_zyx=(128, 256, 256),
        pad_divisor_zyx=(16, 16, 16),  # Ensure divisible by 16 for U-Net
        position="center",
        fill=-1000,  # HU value for air in CT
        fill_mask=0,
        p=1.0
    ),
    
    # Random cropping for data augmentation
    A.RandomCrop3D(size=(96, 224, 224), p=1.0),
    
    # 3D dropout for regularization
    A.CoarseDropout3D(
        num_holes_range=(1, 4),
        hole_depth_range=(0.05, 0.15),
        hole_height_range=(0.05, 0.15),
        hole_width_range=(0.05, 0.15),
        fill=-1000,
        fill_mask=None,  # Don't modify mask
        p=0.5
    ),
    
    # Apply 2D augmentations slice-by-slice
    A.RandomBrightnessContrast(
        brightness_limit=0.2,
        contrast_limit=0.2,
        p=0.5
    ),
    
    # Convert to PyTorch tensors
    A.ToTensor3D(p=1.0),
])

# Apply augmentation
augmented = transform(volume=ct_volume, mask3d=seg_mask)

# Use in PyTorch DataLoader
import torch
from torch.utils.data import Dataset, DataLoader

class VolumeDataset(Dataset):
    def __init__(self, volume_paths, mask_paths, transform=None):
        self.volume_paths = volume_paths
        self.mask_paths = mask_paths
        self.transform = transform
    
    def __len__(self):
        return len(self.volume_paths)
    
    def __getitem__(self, idx):
        volume = np.load(self.volume_paths[idx])
        mask = np.load(self.mask_paths[idx])
        
        if self.transform:
            augmented = self.transform(volume=volume, mask3d=mask)
            volume = augmented["volume"]
            mask = augmented["mask3d"]
        
        return volume, mask

# Create dataset and dataloader
dataset = VolumeDataset(
    volume_paths=["vol1.npy", "vol2.npy"],
    mask_paths=["mask1.npy", "mask2.npy"],
    transform=transform
)

dataloader = DataLoader(
    dataset,
    batch_size=2,
    shuffle=True,
    num_workers=4
)
```

**Sources:** [tests/aug_definitions.py:434-439](), [albumentations/pytorch/transforms.py:140-189](), [tests/test_pytorch.py:1-299]()

## Best Practices

### Choosing Between Native 3D and Slice-by-Slice

| Use Native 3D Transforms When | Use Slice-by-Slice (2D) When |
|-------------------------------|------------------------------|
| Depth relationships are critical (e.g., anatomical continuity) | Each slice is independent (e.g., natural images stacked) |
| Working with true volumetric data (CT, MRI) | Processing video frames where temporal jumps are acceptable |
| Need consistent spatial operations across all dimensions | Want to leverage 2D augmentations (more variety available) |
| Computational efficiency matters (fewer operations) | Need pixel-level effects (blur, noise, color) |

### Memory Considerations

3D volumes consume significantly more memory than 2D images:

```python
# Memory comparison
image_2d = np.zeros((256, 256, 3), dtype=np.float32)   # ~0.75 MB
volume_3d = np.zeros((128, 256, 256, 3), dtype=np.float32)  # ~96 MB

# Strategies for large volumes:
# 1. Use smaller crop sizes during training
transform = A.Compose([
    A.RandomCrop3D(size=(32, 64, 64), p=1.0),  # Smaller patches
])

# 2. Use uint8 instead of float32 when possible
volume_uint8 = volume.astype(np.uint8)  # 4x memory reduction

# 3. Apply ToTensor3D as final step to avoid duplicate memory
transform = A.Compose([
    # ... other transforms ...
    A.ToTensor3D(p=1.0),  # Only at the end
])
```

### Transform Order

Recommended transform ordering for 3D pipelines:

1. **Spatial transforms first** (crops, pads, resizes)
2. **Dropout/occlusion** (CoarseDropout3D, MaskDropout)
3. **2D pixel transforms** (brightness, contrast, blur)
4. **Normalization** (if needed)
5. **ToTensor3D** (final step)

```python
transform = A.Compose([
    # 1. Spatial
    A.PadIfNeeded3D(min_zyx=(64, 128, 128)),
    A.RandomCrop3D(size=(64, 128, 128)),
    
    # 2. Dropout
    A.CoarseDropout3D(num_holes_range=(1, 3), ...),
    
    # 3. Pixel-level
    A.RandomBrightnessContrast(p=0.5),
    A.GaussianBlur(p=0.3),
    
    # 4. Normalization
    A.Normalize(mean=..., std=...),
    
    # 5. ToTensor
    A.ToTensor3D(p=1.0),
])
```

**Sources:** [README.md:352-369](), [tests/aug_definitions.py:434-439](), [albumentations/pytorch/transforms.py:140-189]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/pytorch/transforms.py](albumentations/pytorch/transforms.py)
- [tests/test_crop.py](tests/test_crop.py)
- [tests/test_pytorch.py](tests/test_pytorch.py)

</details>



This document explains how to integrate Albumentations with PyTorch. While Albumentations internally operates on NumPy arrays, PyTorch models require tensor inputs with specific dimension ordering. The transforms covered in this page convert augmented data from NumPy arrays to PyTorch tensors, serving as the bridge between Albumentations augmentations and PyTorch models.

## Tensor Conversion Transforms

Albumentations provides two specialized transforms for converting data to PyTorch tensors:

### ToTensorV2

`ToTensorV2` is the primary transform for converting 2D image data to PyTorch tensors. It handles both single and multi-channel images as well as masks.

**Key features:**
- Converts images from HWC format (Height×Width×Channels) to CHW format (Channels×Height×Width)
- For grayscale images (HW format), adds a channel dimension to create 1HW format
- Preserves the original data type (e.g., uint8 remains uint8)
- Can optionally transpose masks with the `transpose_mask` parameter

**Parameters:**
- `transpose_mask` (bool): Whether to transpose 3D mask dimensions (default: False)
- `p` (float): Probability of applying the transform (default: 1.0)

Sources: [albumentations/pytorch/transforms.py:28-137]()

### ToTensor3D

`ToTensor3D` is specialized for 3D volumetric data, commonly used in medical imaging.

**Key features:**
- Converts volumes from DHWC format (Depth×Height×Width×Channels) to CDHW format (Channels×Depth×Height×Width)
- For single-channel volumes (DHW), adds a channel dimension (1DHW)
- Works with both volumes and 3D masks

**Parameters:**
- `p` (float): Probability of applying the transform (default: 1.0)

Sources: [albumentations/pytorch/transforms.py:140-189]()

## Tensor Dimension Transformations

The following diagram illustrates how dimensions are transformed when converting from NumPy arrays to PyTorch tensors:

```mermaid
flowchart LR
    subgraph "Image Transformation"
        img_numpy["NumPy Image\n(H, W, C)"] --> totensor2["ToTensorV2"] --> img_torch["PyTorch Tensor\n(C, H, W)"]
        img_gray["NumPy Grayscale\n(H, W)"] --> totensor2 --> img_gray_torch["PyTorch Tensor\n(1, H, W)"]
    end
    
    subgraph "3D Volume Transformation"
        vol_numpy["NumPy Volume\n(D, H, W, C)"] --> totensor3["ToTensor3D"] --> vol_torch["PyTorch Tensor\n(C, D, H, W)"]
        vol_gray["NumPy Volume\n(D, H, W)"] --> totensor3 --> vol_gray_torch["PyTorch Tensor\n(1, D, H, W)"]
    end
```

Sources: [albumentations/pytorch/transforms.py:62-86](), [albumentations/pytorch/transforms.py:179-185]()

## Augmentation Pipeline with PyTorch Integration

In a typical workflow, `ToTensorV2` or `ToTensor3D` is used as the final transform in a pipeline:

```mermaid
graph TD
    Original["Original Image\n(NumPy: H×W×C)"] --> 
    Geometric["Geometric Transforms\nResize, Rotate, Crop, etc."] -->
    PixelLevel["Pixel-Level Transforms\nColorJitter, CLAHE, etc."] -->
    Normalize["Normalize\nMean/Std Normalization"] -->
    ToTensor["ToTensorV2\nNumPy → PyTorch"] -->
    Tensor["PyTorch Tensor\n(C×H×W)"] -->
    PyTorchModel["PyTorch Model"]
```

Sources: [tests/test_pytorch.py:12-20](), [tests/test_crop.py:188-217]()

## Usage Examples

### Basic Pipeline

```python
import albumentations as A
from albumentations.pytorch import ToTensorV2

transform = A.Compose([
    A.RandomCrop(height=256, width=256),
    A.HorizontalFlip(p=0.5),
    A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ToTensorV2(),
])

# Apply transforms
augmented = transform(image=image)
image_tensor = augmented["image"]  # PyTorch tensor ready for model input
```

Sources: [tests/test_pytorch.py:12-20]()

### Multiple Data Types

```python
transform = A.Compose(
    [
        A.RandomCrop(height=256, width=256),
        A.HorizontalFlip(p=0.5),
        A.Normalize(),
        ToTensorV2(),
    ],
    bbox_params=A.BboxParams(format='pascal_voc'),
    keypoint_params=A.KeypointParams(format='xy'),
)

augmented = transform(image=image, mask=mask, bboxes=bboxes, keypoints=keypoints)
```

Sources: [tests/test_crop.py:188-217]()

### Working with Masks

For single-channel masks:

```python
transform = A.Compose([
    A.RandomCrop(height=256, width=256),
    A.ToTensorV2(),  # By default, doesn't transpose masks
])
```

For multi-channel masks that need transposition:

```python
transform = A.Compose([
    A.RandomCrop(height=256, width=256),
    A.ToTensorV2(transpose_mask=True),  # Will transpose HWC to CHW
])
```

Sources: [tests/test_pytorch.py:23-62]()

### Batch Processing

`ToTensorV2` can handle batches of images and masks:

```python
transform = A.Compose([A.ToTensorV2()])
result = transform(
    image=image,          # Single image (H, W, C)
    masks=batch_of_masks, # Multiple masks (N, H, W) or (N, H, W, C)
    images=batch_of_images # Multiple images (N, H, W, C)
)
# result["images"] will have shape (N, C, H, W)
```

Sources: [tests/test_pytorch.py:276-298]()

## Integration with PyTorch DataLoaders

To use Albumentations with PyTorch's DataLoader system:

```python
import torch
import albumentations as A
from albumentations.pytorch import ToTensorV2

class Dataset(torch.utils.data.Dataset):
    def __init__(self, images, masks=None, transforms=None):
        self.images = images
        self.masks = masks
        self.transforms = transforms
        
    def __len__(self):
        return len(self.images)
        
    def __getitem__(self, idx):
        image = self.images[idx]
        mask = self.masks[idx] if self.masks is not None else None
        
        if self.transforms:
            augmented = self.transforms(image=image, mask=mask)
            image = augmented["image"]
            if mask is not None:
                mask = augmented["mask"]
                
        return image, mask if mask is not None else image

# Create dataloader
dataset = Dataset(images, masks, transforms=transform)
dataloader = torch.utils.data.DataLoader(dataset, batch_size=32)
```

## Advanced Usage

### ReplayCompose Compatibility

`ToTensorV2` works with `ReplayCompose`, allowing you to replay the same transformations:

```python
aug = A.ReplayCompose([A.ToTensorV2()])
result = aug(image=image, mask=mask)

# Later, apply the same transforms to new data
replayed = A.ReplayCompose.replay(result["replay"], image=new_image, mask=new_mask)
```

Sources: [tests/test_pytorch.py:128-143]()

### Working with Non-Contiguous Arrays

`ToTensorV2` correctly handles non-contiguous arrays that might result from operations like slicing:

```python
img = np.random.randint(0, 256, [100, 100, 3], dtype=np.uint8)
non_contiguous_img = img[::2, ::2, :]  # Non-contiguous due to slicing

transform = A.Compose([A.ToTensorV2()])
result = transform(image=non_contiguous_img)
# result["image"] is a valid tensor with shape (3, 50, 50)
```

Sources: [tests/test_pytorch.py:217-236]()

## Best Practices

1. **Normalization before Tensor Conversion**: Place `Normalize` before `ToTensorV2` in your pipeline
   ```python
   A.Compose([
       # Geometric and pixel transforms
       A.Normalize(),  # Normalize before tensor conversion
       A.ToTensorV2()
   ])
   ```

2. **Data Type Handling**: `ToTensorV2` preserves the input data type. For float tensors, use `ToFloat` before `ToTensorV2`:
   ```python
   A.Compose([
       A.Normalize(),
       A.ToFloat(max_value=255),  # Convert to float [0.0, 1.0]
       A.ToTensorV2()
   ])
   ```

3. **Transform Order**: Follow this general order for optimal results:
   ```python
   A.Compose([
       # 1. Spatial/geometric transforms
       A.RandomCrop(height=256, width=256),
       A.HorizontalFlip(p=0.5),
       
       # 2. Pixel-level transforms
       A.ColorJitter(),
       
       # 3. Normalization
       A.Normalize(),
       
       # 4. Tensor conversion (always last)
       A.ToTensorV2()
   ])
   ```

Sources: [tests/test_pytorch.py:239-254](), [tests/test_crop.py:188-217]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/core/composition.py](albumentations/core/composition.py)
- [albumentations/core/transforms_interface.py](albumentations/core/transforms_interface.py)
- [tests/test_augmentations.py](tests/test_augmentations.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_targets.py](tests/test_targets.py)

</details>



## Purpose and Overview

This document details the serialization system in the Albumentations library, which allows users to save and load augmentation pipelines for reproducibility. The serialization system enables persistence of complex augmentation pipelines including their parameters, probability values, and composition structure.

Serialization is essential for:
- Ensuring reproducibility of experiments
- Sharing augmentation pipelines between projects
- Storing and versioning augmentation configurations
- Deploying consistent data preprocessing across development and production environments

## Serialization System Architecture

```mermaid
flowchart TD
    User([User Code]) --> SerializationAPI

    subgraph SerializationAPI["Serialization API"]
        ToDict["to_dict()"] --> Transform2Dict
        FromDict["from_dict()"] --> Dict2Transform
        Save["save()"] --> SerializeToFile
        Load["load()"] --> DeserializeFromFile
    end

    subgraph SerializationCore["Serialization Core"]
        Transform2Dict --> SERIALIZABLE_REGISTRY
        Dict2Transform --> SERIALIZABLE_REGISTRY
        SerializeToFile --> FormatHandlers
        DeserializeFromFile --> FormatHandlers
    end

    subgraph Storage["Storage Formats"]
        FormatHandlers --> JSON
        FormatHandlers --> YAML
    end

    subgraph Registry["Transform Registry"]
        SERIALIZABLE_REGISTRY["SERIALIZABLE_REGISTRY"]
        RegisterTransform["Register Transforms"]
        RegisterTransform --> SERIALIZABLE_REGISTRY
    end

    Transform([Albumentations Transform]) <--> SerializationAPI
    TransformPipeline([Transform Pipeline]) <--> SerializationAPI
```

Sources: [tests/test_serialization.py:11-14]()

## Core API Functions

The serialization system provides four main functions:

| Function | Description | Example Use Case |
|----------|-------------|-----------------|
| `to_dict(transform)` | Converts a transform or pipeline to a dictionary | Preparing for JSON/YAML serialization |
| `from_dict(dict_data)` | Creates a transform or pipeline from a dictionary | Loading from parsed JSON/YAML data |
| `save(transform, filepath, data_format)` | Saves a transform to a file in specified format | Persisting pipelines to disk |
| `load(filepath, data_format)` | Loads a transform from a file | Loading previously saved pipelines |

The `data_format` parameter accepts either "json" or "yaml" to specify the serialization format.

Sources: [tests/test_serialization.py:71-72](), [tests/test_serialization.py:164-170]()

## Transform Serialization Format

Transforms are serialized into a structured dictionary format that preserves their class type and parameters. The serialization uses a special key `__class_fullname__` to identify the transform type.

```mermaid
classDiagram
    class SerializedTransform {
        __class_fullname__: String
        p: Float
        param1: Any
        param2: Any
        ...additional parameters
    }
    
    class SerializedCompose {
        __class_fullname__: "Compose"
        p: Float
        transforms: List~SerializedTransform~
        bbox_params: Dict
        keypoint_params: Dict
        additional_targets: Dict
    }
    
    SerializedCompose "1" --> "*" SerializedTransform: contains
```

Sources: [tests/test_serialization.py:704-716]()

## Serializing Individual Transforms

All transform classes in Albumentations can be serialized, with their parameters preserved. This allows for exact reproduction of the transform behavior when deserialized.

```python
# Serialization of a single transform
transform = A.HorizontalFlip(p=0.5)
serialized = A.to_dict(transform)
deserialized = A.from_dict(serialized)
```

The serialized format preserves all parameters that were used to initialize the transform:

```json
{
  "__version__": "0.5.2",
  "transform": {
    "__class_fullname__": "HorizontalFlip",
    "p": 0.5
  }
}
```

Sources: [tests/test_serialization.py:704-716](), [tests/test_serialization.py:65-79]()

## Serializing Transform Pipelines

Complex pipelines with nested composition structures are fully supported by the serialization system. This includes:

1. Sequential pipelines with `Compose`
2. Random selection with `OneOf`
3. Partial selection with `SomeOf`
4. Alternative selection with `OneOrOther`
5. Randomized order with `RandomOrder`

```mermaid
flowchart TD
    subgraph "Pipeline Serialization"
        Compose["Compose"] --> Transform1["Transform A"]
        Compose --> OneOf["OneOf"]
        Compose --> SomeOf["SomeOf(n=2)"]
        
        OneOf --> Option1["Transform B"]
        OneOf --> Option2["Transform C"]
        
        SomeOf --> SomeOption1["Transform D"]
        SomeOf --> SomeOption2["Transform E"]
        SomeOf --> SomeOption3["Transform F"]
    end
    
    SerializedPipeline["Serialized JSON/YAML"] <--> Compose
```

Sources: [tests/test_serialization.py:342-398]()

## Special Parameters

### Bounding Box Parameters

When a pipeline works with bounding boxes, the bounding box parameters are also serialized, including:
- Format (`coco`, `pascal_voc`, `yolo`, etc.)
- Label fields

```python
# Pipeline with bbox parameters
pipeline = A.Compose(
    [A.HorizontalFlip(p=0.5)],
    bbox_params={"format": "pascal_voc", "label_fields": ["labels"]}
)
serialized = A.to_dict(pipeline)
deserialized = A.from_dict(serialized)
```

Sources: [tests/test_serialization.py:414-453]()

### Keypoint Parameters

Similar to bounding boxes, keypoint parameters are also preserved during serialization:

```python
# Pipeline with keypoint parameters
pipeline = A.Compose(
    [A.HorizontalFlip(p=0.5)],
    keypoint_params={"format": "xy", "label_fields": ["labels"]}
)
serialized = A.to_dict(pipeline)
deserialized = A.from_dict(serialized)
```

Sources: [tests/test_serialization.py:466-512]()

### Additional Targets

The `additional_targets` parameter used to apply the same transform to multiple images or masks is also serialized:

```python
# Pipeline with additional targets
pipeline = A.Compose(
    [A.HorizontalFlip(p=0.5)],
    additional_targets={"image2": "image"}
)
serialized = A.to_dict(pipeline)
deserialized = A.from_dict(serialized)
```

Sources: [tests/test_serialization.py:527-550]()

## File Formats and I/O

Albumentations supports serialization to two file formats:

1. **JSON** - A widely used text-based data interchange format
2. **YAML** - A human-friendly data serialization format

Both in-memory and file-based serialization are supported:

```python
# File-based serialization
A.save(transform, "transform.json", data_format="json")
loaded_transform = A.load("transform.json", data_format="json")

# In-memory serialization
buffer = io.StringIO()
A.save(transform, buffer, data_format="json")
buffer.seek(0)  # Reset buffer position
loaded_transform = A.load(buffer, data_format="json")
```

Sources: [tests/test_serialization.py:617-626](), [tests/test_serialization.py:666-673]()

## Handling Non-Serializable Components

Some transforms like `Lambda` contain non-serializable Python functions. For these cases, Albumentations provides a special `nonserializable` parameter to `from_dict`:

```python
# Handling Lambda transform
def custom_func(image, **kwargs):
    # Custom transformation
    return transformed_image

transform = A.Lambda(
    name="custom_transform",
    image=custom_func,
    p=1.0
)

serialized = A.to_dict(transform)
# When deserializing, provide the non-serializable components
deserialized = A.from_dict(serialized, nonserializable={"custom_transform": transform})
```

Sources: [tests/test_serialization.py:557-594]()

## Random State Handling

To ensure reproducibility, Albumentations also provides mechanisms to handle random states:

```python
# Setting random seed for deterministic behavior
transform = A.Compose([A.HorizontalFlip(p=0.5)])
transform.set_random_seed(42)  # Set seed

# Serialize and deserialize
serialized = A.to_dict(transform)
deserialized = A.from_dict(serialized)
deserialized.set_random_seed(42)  # Set the same seed

# Results will be identical
result1 = transform(image=img)
result2 = deserialized(image=img)
# result1["image"] and result2["image"] are identical
```

Sources: [tests/test_serialization.py:69-74]()

## Transform Registry

Albumentations maintains a registry of serializable transforms called `SERIALIZABLE_REGISTRY`. This registry maps class names to their actual implementations, allowing proper deserialization:

```mermaid
classDiagram
    class SERIALIZABLE_REGISTRY {
        Dict[str, Type]
        Maps class names to transform classes
    }

    SERIALIZABLE_REGISTRY --> "HorizontalFlip" : "HorizontalFlip"
    SERIALIZABLE_REGISTRY --> "Compose" : "Compose"
    SERIALIZABLE_REGISTRY --> "OneOf" : "OneOf"
    SERIALIZABLE_REGISTRY --> "CustomTransform" : "module.CustomTransform"
```

Custom transforms can be registered to ensure they can be properly serialized and deserialized.

Sources: [tests/test_serialization.py:13-13](), [tests/test_serialization.py:693-701]()

## Examples of Serialized Transforms

Albumentations provides comprehensive serialization of all transform parameters. Here are examples of how different transforms look when serialized:

### Simple Transform

```json
{
  "__class_fullname__": "HorizontalFlip",
  "p": 0.5
}
```

### Transform with Parameters

```json
{
  "__class_fullname__": "Blur",
  "p": 0.5,
  "blur_limit": [3, 7]
}
```

### Complex Nested Pipeline

```json
{
  "__class_fullname__": "Compose",
  "p": 1.0,
  "transforms": [
    {
      "__class_fullname__": "Resize",
      "p": 1.0,
      "height": 256,
      "width": 256
    },
    {
      "__class_fullname__": "OneOf",
      "p": 1.0,
      "transforms": [
        {
          "__class_fullname__": "HorizontalFlip",
          "p": 0.5
        },
        {
          "__class_fullname__": "VerticalFlip",
          "p": 0.5
        }
      ]
    }
  ],
  "bbox_params": null,
  "keypoint_params": null,
  "additional_targets": {}
}
```

Sources: [tests/files/transform_serialization_v2_without_totensor.json:1-434](), [tests/files/transform_serialization_v2_with_totensor.json:1-437]()

## Version Compatibility

When serializing transforms, Albumentations includes a version identifier to handle potential backwards compatibility issues:

```json
{
  "__version__": "0.5.2",
  "transform": {
    // transform details
  }
}
```

This allows the library to appropriately handle the loading of transforms serialized with different versions of Albumentations.

Sources: [tests/files/transform_serialization_v2_without_totensor.json:2-2](), [tests/files/transform_serialization_v2_with_totensor.json:2-2]()

## Best Practices

1. **Always set random seeds** when reproducibility is important
2. **Use the same version** of Albumentations for serialization and deserialization when possible
3. **Handle non-serializable components** explicitly
4. **Test deserialized pipelines** to ensure they behave as expected
5. **Store format information** alongside serialized data for proper loading

Sources: [tests/test_serialization.py:46-46](), [tests/test_serialization.py:69-74]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [tools/check_albucore_version.py](tools/check_albucore_version.py)
- [tools/check_defaults.py](tools/check_defaults.py)
- [tools/check_docstrings.py](tools/check_docstrings.py)
- [tools/check_naming_conflicts.py](tools/check_naming_conflicts.py)
- [tools/make_transforms_docs.py](tools/make_transforms_docs.py)

</details>



This guide provides essential information for developers contributing to Albumentations. It covers development environment setup, testing practices, code quality enforcement tools, and release processes. The guide assumes familiarity with Python development and Git workflows.

For user documentation, refer to [Introduction to Albumentations](#1). For transform implementation details, see [Transforms](#3). For core architecture concepts, see [Core Architecture](#2).

## Development Setup

### Prerequisites

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.9 | Core runtime |
| Git | Any recent | Version control |
| pip | 20.0+ | Package management |

### Installation Steps

1. **Fork and clone the repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/albumentations.git
   cd albumentations
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install package in editable mode**:
   ```bash
   pip install -e .
   ```

4. **Install development dependencies**:
   ```bash
   pip install -r requirements-dev.txt
   ```

The development dependencies include:
- `pytest>=8.3.3`: Test framework
- `pytest_cov>=5.0.0`: Coverage reporting
- `pytest_mock>=3.14.0`: Mocking utilities
- `pre_commit>=3.5.0`: Git hook framework
- `torch>=2.3.1`, `torchvision>=0.18.1`: PyTorch integration testing
- `scikit-image`, `scikit-learn`: Additional testing utilities
- `deepdiff>=8.0.1`: Deep comparison for tests
- Type checking tools: `types-PyYAML`, `types-setuptools`

Sources: [requirements-dev.txt:1-16]()

### Pre-commit Hook Configuration

Pre-commit hooks enforce code quality standards before commits. Install them with:

```bash
pre-commit install
```

The hooks run automatically on `git commit`. To run manually on all files:

```bash
pre-commit run --all-files
```

**Pre-commit Hook Stages**:

```mermaid
graph TB
    subgraph "File Checks"
        A["check-added-large-files"]
        B["check-ast"]
        C["check-json/toml/xml"]
        D["detect-private-key"]
        E["trailing-whitespace"]
        F["end-of-file-fixer"]
    end
    
    subgraph "Code Quality"
        G["ruff (lint & format)"]
        H["mypy (type check)"]
        I["codespell"]
        J["markdownlint"]
    end
    
    subgraph "Custom Validators"
        K["check-docstrings"]
        L["check-naming-conflicts"]
        M["check-albucore-version"]
        N["check-example-docstrings"]
        O["check-no-defaults-in-schemas"]
    end
    
    P["Git Commit"] --> A & B & C & D & E & F
    P --> G & H & I & J
    P --> K & L & M & N & O
    
    A & B & C & D & E & F --> Q["Commit Allowed"]
    G & H & I & J --> Q
    K & L & M & N & O --> Q
```

Sources: [.pre-commit-config.yaml:13-114]()

### Tool Configuration in pyproject.toml

The [pyproject.toml:1-302]() file centralizes tool configurations:

**Ruff Configuration** (lines 151-235):
- Line length: 120 characters
- Target: Python 3.9+
- Linting: Select ALL rules, ignore specific codes (see file for list)
- Formatting: Double quotes, space indentation, auto line endings

**Mypy Configuration** (lines 247-261):
- Python version: 3.9
- Pydantic plugin enabled for schema validation
- Strict mode: `disallow_untyped_defs = true`
- Type checking for all function definitions

**Pydocstyle Configuration** (lines 263-273):
- Convention: Google style
- Magic methods ignored
- Explicit preview rules enabled

**Build System** (lines 1-4):
- Backend: `setuptools.build_meta`
- Requires: `setuptools>=45`, `wheel`

Sources: [pyproject.toml:1-302]()

### CI/CD Pipeline

GitHub Actions runs three parallel job streams on every pull request:

```mermaid
graph TB
    PR["Pull Request"]
    
    subgraph "test_and_lint"
        T1["Ubuntu Python 3.9/3.10/3.11/3.12/3.13"]
        T2["macOS Python 3.11"]
        T3["Windows Python 3.11"]
        T1 & T2 & T3 --> T4["pytest execution"]
        T4 --> T5["Coverage report"]
    end
    
    subgraph "check_code_formatting_types"
        F1["pre-commit run --all-files"]
        F2["custom tool checks"]
    end
    
    subgraph "check_transforms_docs"
        D1["make_transforms_docs.py check"]
        D2["Verify README sync"]
    end
    
    PR --> T1 & T2 & T3
    PR --> F1 & F2
    PR --> D1 & D2
    
    T5 & F2 & D2 --> MERGE["Ready for Merge"]
```

**Matrix Testing Strategy**:
- Linux: All Python versions (3.9-3.13)
- macOS/Windows: Python 3.11 only (for CI time optimization)
- PyTorch: Installed conditionally (CPU version on Linux/Windows)

The CI configuration is defined in [.github/workflows/ci.yml]() and validates:
1. All tests pass across platforms
2. Code formatting meets standards
3. Type hints are correct
4. Documentation is synchronized

Sources: [.pre-commit-config.yaml:1-115](), [pyproject.toml:1-302]()

### Dependency Management and OpenCV Selection

The `setup.py` file implements intelligent OpenCV package selection to avoid version conflicts. When installing Albumentations, it automatically detects existing OpenCV installations and selects compatible packages.

**OpenCV Selection Logic**:
1. Checks if `opencv-python`, `opencv-contrib-python`, `opencv-python-headless`, or `opencv-contrib-python-headless` is already installed
2. If found, skips OpenCV in requirements (assumes user's version is compatible)
3. If not found, installs `opencv-python-headless>=4.9.0` by default

**Core Dependencies** (from `setup.py`):
```python
INSTALL_REQUIRES = [
    "numpy>=1.24.4",
    "scipy>=1.10.0", 
    "PyYAML",
    "typing-extensions>=4.9.0; python_version<'3.10'",
    "pydantic>=2.9.2",
    "albucore==0.0.24",  # Pinned to exact version
    "eval-type-backport; python_version<'3.10'",
]
```

The `albucore` dependency is pinned to an exact version (`==0.0.24`) to ensure compatibility with core functional implementations. This is enforced by [tools/check_albucore_version.py:1-28](), which validates the exact version syntax in CI.

Sources: [pyproject.toml:127-131](), [tools/check_albucore_version.py:1-28]()

## Testing Framework

### Test Suite Organization

The test suite is organized into focused modules, each validating specific aspects of the library:

| Test Module | Purpose | Key Areas |
|------------|---------|-----------|
| `test_transforms.py` | Transform behavior validation | Shape preservation, target consistency, probability handling |
| `test_functional.py` | Functional layer correctness | Low-level operations, edge cases, dtype compatibility |
| `test_augmentations.py` | High-level augmentation patterns | Pipeline composition, multi-target scenarios |
| `test_serialization.py` | Serialization system | `to_dict`/`from_dict`, `save`/`load`, replay functionality |
| `test_targets.py` | Target system validation | `_targets` declarations, docstring consistency |
| `test_bbox.py` | Bounding box processing | Format conversions, filtering, normalization |

**Test Execution**:
```bash
# Run all tests
pytest

# Run specific module
pytest tests/test_transforms.py

# Run with coverage
pytest --cov=albumentations --cov-report=html

# Run specific test
pytest tests/test_transforms.py::test_transform_name
```

Sources: [requirements-dev.txt:4-6]()

### Parametrized Testing Patterns

Albumentations uses pytest's parametrization extensively to test transforms across multiple configurations:

```mermaid
graph TB
    subgraph "Test Parameters"
        A["@pytest.mark.parametrize"]
        A --> B["Input dtypes<br/>(uint8, float32, float64)"]
        A --> C["Image shapes<br/>(H, W, C) combinations"]
        A --> D["Target types<br/>(image, mask, bbox, keypoint)"]
        A --> E["Transform parameters<br/>(ranges, modes, flags)"]
    end
    
    subgraph "Validation Layers"
        B & C & D & E --> F["Output dtype validation"]
        B & C & D & E --> G["Output shape validation"]
        B & C & D & E --> H["Value range validation"]
        B & C & D & E --> I["Target consistency validation"]
    end
    
    F & G & H & I --> J["Test Pass/Fail"]
```

**Example Parametrization Pattern**:
```python
@pytest.mark.parametrize("dtype", [np.uint8, np.float32])
@pytest.mark.parametrize("image_shape", [(100, 100, 3), (50, 50, 1)])
def test_transform(dtype, image_shape):
    image = np.random.randint(0, 256, image_shape).astype(dtype)
    transform = A.SomeTransform(p=1.0)
    result = transform(image=image)
    
    assert result["image"].dtype == dtype
    assert result["image"].shape == image_shape
```

### Test Fixtures

Common test fixtures provide reusable test data and utilities:

**Data Type Fixtures**:
- `UINT8_IMAGES`: Standard uint8 test images (various shapes, channel counts)
- `FLOAT_IMAGES`: Float32/float64 test images (normalized [0,1] range)
- `SQUARE_FLOAT_IMAGE`: Standard square float image for geometric tests

**Shape Fixtures**:
- Single-channel images: `(H, W, 1)`
- RGB images: `(H, W, 3)`
- Multi-channel images: `(H, W, N)` where N > 3
- 3D volumes: `(D, H, W, C)`

**Target Fixtures**:
- `bboxes`: Normalized bounding boxes in various formats
- `keypoints`: Keypoint arrays with different attribute counts
- `masks`: Binary and multi-class segmentation masks

### Dtype and Shape Validation Strategy

Every transform test must validate:

1. **Dtype Preservation**: Output dtype matches input dtype unless explicitly documented
   ```python
   assert output_image.dtype == input_image.dtype
   ```

2. **Shape Consistency**: 
   - ImageOnlyTransform: `output_shape == input_shape` (for non-geometric transforms)
   - DualTransform: Geometric transforms may change shape, but consistency across targets
   ```python
   assert output_image.shape == expected_shape
   assert output_mask.shape[:2] == output_image.shape[:2]  # Spatial dims match
   ```

3. **Value Range Validation**:
   - uint8: `[0, 255]`
   - float32/float64: Typically `[0, 1]` (unless transform explicitly modifies range)
   ```python
   if dtype == np.uint8:
       assert output.min() >= 0 and output.max() <= 255
   elif dtype in (np.float32, np.float64):
       assert output.min() >= 0 and output.max() <= 1
   ```

4. **Target Coordination**: For DualTransform, verify geometric consistency
   ```python
   # After transform, bboxes should still correspond to objects in image/mask
   for bbox in output_bboxes:
       x_min, y_min, x_max, y_max = bbox[:4]
       # Validate bbox is within image bounds
       assert 0 <= x_min < x_max <= 1
       assert 0 <= y_min < y_max <= 1
   ```

### Coverage Requirements

Code coverage is tracked via `pytest-cov`. Key metrics:

- **Minimum Coverage**: Target 90%+ for new code
- **Critical Paths**: 100% coverage for core composition and target processing
- **Edge Cases**: Explicit tests for boundary conditions (empty inputs, extreme values)

**Generate Coverage Report**:
```bash
pytest --cov=albumentations --cov-report=html --cov-report=term
# Open htmlcov/index.html to view detailed coverage
```

Sources: [requirements-dev.txt:4-6]()

## Code Quality and Tools

### Automated Documentation Generation

The `make_transforms_docs.py` tool generates synchronized documentation for all transforms in the library.

**Tool Architecture**:

```mermaid
graph TB
    subgraph "Source Analysis"
        A["inspect.getmembers(albumentations)"]
        A --> B["Filter ImageOnlyTransform"]
        A --> C["Filter DualTransform"]
        A --> D["Filter Transform3D"]
        B --> E["get_image_only_transforms_info()"]
        C --> F["get_dual_transforms_info()"]
        D --> G["get_3d_transforms_info()"]
    end
    
    subgraph "Documentation Generation"
        E --> H["make_transforms_targets_links()"]
        F --> I["make_transforms_targets_table()"]
        G --> J["make_transforms_targets_table()"]
        H --> K["Pixel-level transforms list"]
        I --> L["Spatial-level transforms table"]
        J --> M["3D transforms table"]
    end
    
    subgraph "Validation"
        N["README.md sections"]
        K & L & M --> O["check_docs()"]
        N --> O
        O --> P["Validate sync"]
        P --> Q["CI Pass/Fail"]
    end
```

**Usage**:
```bash
# Generate new documentation tables
python -m tools.make_transforms_docs make

# Check if README is synchronized (used in CI)
python -m tools.make_transforms_docs check README.md
```

**Key Functions**:
- `get_image_only_transforms_info()` [tools/make_transforms_docs.py:55-68](): Extracts all `ImageOnlyTransform` subclasses
- `get_dual_transforms_info()` [tools/make_transforms_docs.py:71-85](): Extracts all `DualTransform` subclasses with target info
- `get_3d_transforms_info()` [tools/make_transforms_docs.py:88-102](): Extracts all `Transform3D` subclasses
- `is_deprecated()` [tools/make_transforms_docs.py:41-52](): Filters out deprecated transforms
- `check_docs()` [tools/make_transforms_docs.py:136-216](): Validates README sections match generated docs

The tool ignores base classes (`BasicTransform`, `DualTransform`, `ImageOnlyTransform`, `Transform3D`) and deprecated transforms (those with "deprecated" in their main docstring section before "Args:").

Sources: [tools/make_transforms_docs.py:1-264]()

### Dependency Version Validation

The `check_albucore_version.py` tool enforces exact version pinning for the critical `albucore` dependency.

**Validation Logic**:
```mermaid
graph LR
    A["setup.py"] --> B["Read file content"]
    B --> C["Search for albucore in INSTALL_REQUIRES"]
    C --> D{"Found?"}
    D -->|No| E["Error: albucore not found"]
    D -->|Yes| F["Extract version string"]
    F --> G{"Exact version (==)?"}
    G -->|No| H["Error: Must use == operator"]
    G -->|Yes| I["Success"]
```

**Implementation** [tools/check_albucore_version.py:8-23]():
```python
def check_albucore_version(filename: str) -> int:
    # Search for albucore requirement
    match = re.search(r'("albucore[^"]*")', content)
    
    # Validate exact version syntax: "albucore==X.Y.Z"
    if not re.match(r'"albucore==\d+\.\d+\.\d+"', albucore_req):
        return 1  # Error
    return 0  # Success
```

This ensures `albucore` (the low-level functional operations library) is pinned to prevent breaking changes from affecting Albumentations.

Sources: [tools/check_albucore_version.py:1-28]()

### Apply Method Validation

The `check_defaults.py` tool prevents default arguments in `apply*` methods, which could cause inconsistent behavior.

**Validation Process**:
```mermaid
graph TB
    A["Scan all classes in albumentations"]
    A --> B["Filter BasicTransform subclasses"]
    B --> C["For each class"]
    C --> D["Inspect all methods"]
    D --> E{"Method name starts with 'apply'?"}
    E -->|No| D
    E -->|Yes| F["Check parameters"]
    F --> G{"Has default arguments?"}
    G -->|Yes| H["Record issue"]
    G -->|No| D
    H --> I["All classes checked?"]
    I -->|No| C
    I -->|Yes| J{"Any issues found?"}
    J -->|Yes| K["Exit with error"]
    J -->|No| L["Success"]
```

**Checked Methods**:
- `apply()`
- `apply_to_mask()`
- `apply_to_bboxes()`
- `apply_to_keypoints()`
- `apply_to_volume()`
- `apply_to_mask3d()`

**Why This Matters**: Default arguments in apply methods could lead to parameters not being explicitly passed through the pipeline, causing transforms to behave differently than their declared parameters suggest.

Sources: [tools/check_defaults.py:1-44]()

### Docstring Validation

The `check_docstrings.py` tool enforces Google-style docstring conventions.

**Validation Rule** [tools/check_docstrings.py:8-18]():
- Scans all docstrings (triple-quoted strings) in Python files
- Detects sequences of 3+ dashes (`---`, `----`, etc.)
- These sequences are forbidden in Google-style docstrings
- Google style uses section headers like "Args:", "Returns:", "Raises:" without underlines

**Example**:
```python
# ❌ Incorrect (uses dashes to underline sections)
"""
Args:
----
param1: Description
"""

# ✅ Correct (Google style)
"""
Args:
    param1: Description
"""
```

The tool prevents documentation format inconsistencies that could confuse documentation parsers.

Sources: [tools/check_docstrings.py:1-36]()

### Naming Conflict Detection

The `check_naming_conflicts.py` tool detects conflicts between module names and exported function/class names that could break tools like Hydra.

**Conflict Detection Strategy**:

```mermaid
graph TB
    subgraph "Module Analysis"
        A["Walk directory tree"]
        A --> B["Find directories with __init__.py"]
        B --> C["Extract module names"]
    end
    
    subgraph "Name Analysis"
        D["Parse all .py files with AST"]
        D --> E["Extract top-level class names"]
        D --> F["Extract top-level function names"]
        D --> G["Extract top-level variable names"]
        E & F & G --> H["Filter non-private names<br/>(not starting with _)"]
    end
    
    subgraph "Conflict Check"
        C --> I["Set intersection"]
        H --> I
        I --> J{"Conflicts exist?"}
        J -->|Yes| K["Report conflicts"]
        J -->|No| L["Success"]
    end
```

**Why This Matters**: Frameworks like Hydra use module paths to access classes/functions. If a module named `foo` exists alongside a class named `foo` in the parent module, the class shadows the module, making the module's contents inaccessible via `parent.foo`.

**Example Conflict**:
```python
# In albumentations/
# - transforms/ directory (module named "transforms")
# - __init__.py contains: class transforms: ...  # Name conflict!

# Hydra would fail to access: albumentations.transforms.SomeTransform
```

Sources: [tools/check_naming_conflicts.py:1-130]()

### Pre-commit Hook Integration

All custom tools are integrated into the pre-commit pipeline [.pre-commit-config.yaml:38-64]():

**Local Hooks** (custom validators):
```yaml
- repo: local
  hooks:
    - id: check-docstrings
      entry: python tools/check_docstrings.py
      language: python
      types: [python]
      
    - id: check-naming-conflicts
      entry: python -m tools.check_naming_conflicts
      language: python
      pass_filenames: false
      
    - id: check-example-docstrings
      entry: python tools/check_example_docstrings.py
      language: python
      types: [python]
      
    - id: check-no-defaults-in-schemas
      entry: python tools/check_no_defaults_in_schemas.py
      language: python
      types: [python]
```

**Dependency Validation**:
```yaml
- id: check-albucore-version
  entry: python ./tools/check_albucore_version.py
  language: system
  files: setup.py
```

These hooks run on every commit (or on `pre-commit run --all-files`) and fail the commit if any issues are detected, ensuring code quality before changes reach CI.

Sources: [.pre-commit-config.yaml:38-71]()

### Ruff Configuration

Ruff is the primary linting and formatting tool, configured in [pyproject.toml:151-235]():

**Key Settings**:
- **Line Length**: 120 characters
- **Target Python Version**: 3.9
- **Linting**: `select = ["ALL"]` (all rules enabled by default)
- **Ignored Rules**: 50+ specific rules disabled (see file for complete list)
- **Per-file Ignores**: Tools directory has relaxed rules (prints allowed, less strict docstring requirements)

**Common Ignored Rules**:
- `ANN001`: Type annotation for function arguments (not enforced everywhere)
- `D104-D107`: Docstring requirements for modules, classes, methods
- `PLR0913`: Too many function arguments
- `FBT001-003`: Boolean trap warnings

**Formatting Style**:
- Double quotes for strings
- Space indentation (4 spaces)
- Auto-detect line endings
- Respect magic trailing commas

Sources: [pyproject.toml:151-235]()

### Mypy Type Checking

Mypy configuration enforces strict type checking [pyproject.toml:247-261]():

**Strict Mode Settings**:
- `disallow_untyped_defs = true`: All functions must have type annotations
- `check_untyped_defs = true`: Type-check bodies of untyped functions
- `disallow_any_generics = true`: Generic types must specify type parameters
- `warn_redundant_casts = true`: Warn about unnecessary type casts
- `warn_unused_ignores = true`: Warn about unnecessary `# type: ignore` comments

**Pydantic Integration**:
- Plugin: `pydantic.mypy`
- Settings: `init_forbid_extra = true`, `init_typed = true`, `warn_required_dynamic_aliases = true`
- Enables type checking for Pydantic schema classes used in transform parameter validation

Sources: [pyproject.toml:247-286]()

## Common Development Tasks

### Adding a New Transform

1. **Identify the Transform Type**: Determine whether it's an `ImageOnlyTransform` or `DualTransform`.
2. **Create a Class**: Implement the transform in the appropriate module.
3. **Define Parameters**: Create an `InitSchema` class for parameter validation.
4. **Implement Methods**:
   - `__init__`: Initialize parameters
   - `get_params`: Define parameter sampling
   - `apply`: Implement the core transformation
   - `apply_to_mask`/`apply_to_bboxes`/`apply_to_keypoints`: For dual transforms
5. **Write Tests**: Add comprehensive tests for the transform.
6. **Update Documentation**: Run the documentation generator to update the transforms list.

### Updating Documentation

When adding or modifying transforms, you need to update the documentation:

```bash
python -m tools.make_transforms_docs make
```

This will generate documentation for all transforms which should be updated in the README.

Sources: [docs/contributing/coding_guidelines.md](), [.github/workflows/ci.yml]()

## Release Process

The release process for Albumentations involves several steps to ensure quality and consistency.

### Version Management

Albumentations follows semantic versioning (MAJOR.MINOR.PATCH):
- MAJOR: Incompatible API changes
- MINOR: Backwards-compatible functionality
- PATCH: Backwards-compatible bug fixes

Version information is stored in the package metadata and can be accessed via:

```python
import albumentations
print(albumentations.__version__)
```

Sources: [albumentations/__init__.py](), [setup.py]()

### Dependencies Management

Dependencies are managed in `setup.py`. Key dependencies include:

```python
INSTALL_REQUIRES = [
    "numpy>=1.24.4",
    "scipy>=1.10.0",
    "PyYAML",
    "typing-extensions>=4.9.0; python_version<'3.10'",
    "pydantic>=2.9.2",
    "albucore==0.0.24",
    "eval-type-backport; python_version<'3.10'",
]
```

The OpenCV dependency is handled dynamically based on what's already installed.

Sources: [setup.py]()

## Getting Help

### Community Resources

- **Discord**: Join the [Albumentations Discord community](https://discord.gg/e6zHCXTvaN) for direct help.
- **GitHub Issues**: Report bugs or ask questions through [GitHub issues](https://github.com/albumentations-team/albumentations/issues).
- **Pull Requests**: Ask specific code-related questions in your pull request.

### Common Issues

- **Pre-commit Hook Failures**: Run hooks manually to see detailed error messages.
- **Import Errors**: Verify that you're using the correct virtual environment.
- **Test Failures**: Check if your changes break existing functionality.
- **Documentation Errors**: Ensure docstrings follow the Google style format.

Sources: [CONTRIBUTING.md](), [docs/contributing/environment_setup.md](), [docs/contributing/coding_guidelines.md]()

## License Information

Albumentations is released under the MIT License, which allows for free use, modification, and distribution, provided the copyright notice and permission notice are preserved.

```
MIT License

Copyright (c) 2017 Vladimir Iglovikov, Alexander Buslaev, Alexander Parinov
```

All contributions to the project must be compatible with this license.

Sources: [LICENSE]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [albumentations/__init__.py](albumentations/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides detailed instructions for setting up a development environment for contributing to the Albumentations library. It covers the necessary steps from forking the repository to running tests and pre-commit hooks. For information about coding standards and best practices, see [Coding Standards](#6.2). For release process details, see [Release Process](#6.3).

## Prerequisites

Before setting up your development environment, ensure you have the following installed:

- Python 3.9 or higher (the library supports Python 3.9-3.13 as specified in [pyproject.toml:101-108]())
- Git
- A GitHub account

Sources: [pyproject.toml:101-108](), [docs/contributing/environment_setup.md:5-10]()

## Development Setup Process

The following diagram illustrates the overall process for setting up a development environment for Albumentations:

```mermaid
flowchart TD
    subgraph "Step 1: Repository Setup"
        A["Fork Repository"] --> B["Clone Repository"]
        B --> C["Add Upstream Remote"]
    end
    
    subgraph "Step 2: Environment Setup"
        D["Create Virtual Environment"] --> E["Activate Environment"]
        E --> F["Install Dependencies"]
        F --> G["Install Development Requirements"]
    end
    
    subgraph "Step 3: Dev Tools Setup"
        H["Install Pre-commit"] --> I["Setup Pre-commit Hooks"]
        I --> J["Run Pre-commit on All Files (Optional)"]
    end
    
    subgraph "Step 4: Verification"
        K["Run Tests"] --> L["Verify Import Works"]
    end
    
    C --> D
    G --> H
    J --> K
```

Sources: [docs/contributing/environment_setup.md:12-83](), [CONTRIBUTING.md:24-28]()

### Fork and Clone the Repository

1. Fork the [Albumentations repository](https://github.com/albumentations-team/albumentations) on GitHub
2. Clone your fork locally:

```bash
git clone https://github.com/YOUR_USERNAME/albumentations.git
cd albumentations
```

3. (Optional but recommended) Add the original repository as an upstream remote:

```bash
git remote add upstream https://github.com/albumentations-team/albumentations.git
```

Sources: [docs/contributing/environment_setup.md:14-21](), [CONTRIBUTING.md:25]()

### Create a Virtual Environment

Choose the appropriate commands for your operating system:

#### Linux / macOS

```bash
python3 -m venv env
source env/bin/activate
```

#### Windows (cmd.exe)

```bash
python -m venv env
env\Scripts\activate.bat
```

#### Windows (PowerShell)

```bash
python -m venv env
env\Scripts\activate.ps1
```

Sources: [docs/contributing/environment_setup.md:23-46]()

### Install Dependencies

1. Install the project in editable mode:

```bash
pip install -e .
```

2. Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

Sources: [docs/contributing/environment_setup.md:48-60]()

### Set Up Pre-commit Hooks

Pre-commit hooks help maintain code quality by automatically checking your changes before each commit. The hooks apply linting, formatting, and type checking according to the project's coding standards.

```mermaid
flowchart LR
    subgraph "Pre-commit Hooks"
        Ruff["Ruff Linter"]
        Mypy["MyPy Type Checker"]
        Docstring["Docstring Validator"]
        Format["Code Formatter"]
    end
    
    subgraph "Repository Files"
        PythonFiles["Python Files"]
    end
    
    GitCommit["Git Commit"] --> PreCommit["Pre-commit"]
    PreCommit --> Ruff & Mypy & Docstring & Format
    Ruff & Mypy & Docstring & Format --> PythonFiles
    PythonFiles --> SuccessfulCommit["Successful Commit"]
```

1. Install pre-commit:

```bash
pip install pre-commit
```

2. Set up the hooks:

```bash
pre-commit install
```

3. (Optional) Run hooks manually on all files:

```bash
pre-commit run --files $(find albumentations -type f)
```

Sources: [docs/contributing/environment_setup.md:62-82](), [docs/contributing/coding_guidelines.md:24-38](), [pyproject.toml:148-261]()

## Project Structure

The following diagram shows the key directories and files relevant to development:

```mermaid
flowchart TD
    Root["albumentations Repository"] --> Source["albumentations/"]
    Root --> Tests["tests/"]
    Root --> Docs["docs/"]
    Root --> Tools["tools/"]
    Root --> ConfigFiles["Configuration Files"]
    
    Source --> Core["Core Components"]
    Source --> Augmentations["Augmentations"]
    Source --> PyTorch["PyTorch Integration"]
    
    Tests --> UnitTests["Unit Tests"]
    Tests --> FunctionalTests["Functional Tests"]
    
    Docs --> Contributing["contributing/"]
    
    ConfigFiles --> PyprojectToml["pyproject.toml"]
    ConfigFiles --> PreCommitConfig[".pre-commit-config.yaml"]
    ConfigFiles --> SetupPy["setup.py"]
    
    Contributing --> EnvSetup["environment_setup.md"]
    Contributing --> CodingGuidelines["coding_guidelines.md"]
```

Sources: [pyproject.toml:134-146](), [CONTRIBUTING.md:36-41]()

## Verifying Your Setup

### Run Tests

Ensure everything is set up correctly by running the test suite:

```bash
pytest
```

For more detailed testing, you can specify particular test modules or run with coverage:

```bash
pytest tests/test_transforms.py
pytest --cov=albumentations
```

Sources: [docs/contributing/environment_setup.md:87-92](), [docs/contributing/coding_guidelines.md:417-431]()

## Code Quality Tools

Albumentations uses several tools to maintain code quality, which are configured in `pyproject.toml`:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| Ruff | Linting and formatting | [pyproject.toml:148-261]() |
| MyPy | Type checking | [pyproject.toml:234-249]() |
| pydocstyle | Docstring validation | [pyproject.toml:250-260]() |
| pre-commit | Automated checks | See `.pre-commit-config.yaml` |

Sources: [pyproject.toml:148-261](), [docs/contributing/coding_guidelines.md:22-39]()

## Troubleshooting Common Issues

### Permission Errors

- **Linux/macOS**: If you encounter permission errors, try using `sudo` for system-wide installations or consider using `--user` flag with pip
- **Windows**: Run your terminal as administrator if you encounter permission issues

### Virtual Environment Not Activating

- Ensure you're in the correct directory
- Check that Python is properly installed and in your system PATH
- Try creating the virtual environment with the full Python path

### Import Errors After Installation

- Verify that you're using the correct virtual environment
- Confirm that all dependencies were installed successfully
- Try reinstalling the package in editable mode

Sources: [docs/contributing/environment_setup.md:94-112]()

## Development Workflow

After setting up your environment, follow this workflow for contributing to Albumentations:

```mermaid
flowchart LR
    Setup["Development Setup"] --> CreateBranch["Create Feature Branch"]
    CreateBranch --> Implement["Implement Changes"]
    Implement --> Run["Run Tests"]
    Run --> PreCommit["Run Pre-commit"]
    PreCommit --> Push["Push Changes"]
    Push --> PR["Submit Pull Request"]
    PR --> Review["Code Review"]
    Review --> |"Changes Requested"| Implement
    Review --> |"Approved"| Merge["Merge to Main"]
```

1. Create a new branch for your feature or bugfix:
   ```bash
   git checkout -b feature/my-new-feature
   ```

2. Make changes following the [Coding Standards](#6.2)

3. Run tests to verify your changes:
   ```bash
   pytest
   ```

4. Submit a pull request with a clear description of your changes

Sources: [CONTRIBUTING.md:22-34](), [docs/contributing/environment_setup.md:113-122]()

## Python Version Support

Albumentations supports Python 3.9 and above. The specific supported versions are:

- Python 3.9
- Python 3.10
- Python 3.11
- Python 3.12
- Python 3.13

When developing, ensure compatibility with all supported Python versions.

Sources: [pyproject.toml:82-108]()

## Getting Help

If you encounter issues with your development setup:

1. Join the [Discord community](https://discord.gg/e6zHCXTvaN)
2. Open an issue on [GitHub](https://github.com/albumentations-team/albumentations/issues)
3. Review existing issues for similar problems and solutions

Sources: [docs/contributing/environment_setup.md:124-130](), [CONTRIBUTING.md:42-46]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/core/bbox_utils.py](albumentations/core/bbox_utils.py)
- [albumentations/core/pydantic.py](albumentations/core/pydantic.py)
- [albumentations/core/utils.py](albumentations/core/utils.py)
- [tests/test_augmentations.py](tests/test_augmentations.py)
- [tests/test_bbox.py](tests/test_bbox.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_targets.py](tests/test_targets.py)
- [tests/test_transforms.py](tests/test_transforms.py)

</details>



This document describes the testing framework used in Albumentations, covering how tests are organized, executed, and written. It provides essential guidance for contributors who want to understand the test suite or add new tests for functionality they develop.

## Overview

Albumentations uses a comprehensive testing framework built on pytest with additional tools for code quality assurance and continuous integration. The testing strategy ensures that augmentation transforms work correctly across different image types, data formats, and edge cases.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        PT["Pytest Test Suite"] --> |runs| UnitTests["Unit Tests"]
        PT --> |runs| IntegrationTests["Integration Tests"]
        PT --> |runs| RegressionTests["Regression Tests"]
        
        PreCommit["Pre-commit Hooks"] --> |run before commit| Linting["Code Linting"]
        PreCommit --> |run before commit| DocCheck["Docstring Validation"]
        PreCommit --> |run before commit| TypeCheck["Type Checking"]
        
        CI["GitHub Actions CI"] --> |runs on PR| TestMatrix["Test Matrix\n(OS × Python versions)"]
        CI --> |verifies| DocGeneration["Documentation Generation"]
    end
    
    Developer([Developer]) --> |writes| UnitTests
    Developer --> |triggers| PreCommit
    Developer --> |submits PR| CI
```

Sources: [.github/workflows/ci.yml:1-109](), [.pre-commit-config.yaml:1-98](), [requirements-dev.txt:1-16]()

## Test Suite Structure

Tests in Albumentations are organized into specialized files, each covering a different aspect of the library. The main test files are located in the `tests/` directory.

### Test Files Overview

| File | Purpose | Key Test Areas |
|------|---------|---------------|
| `test_transforms.py` | Transform behavior validation | Mask interpolation, multiprocessing, shape preservation, parameter effects |
| `test_augmentations.py` | Augmentation pipeline testing | Data type handling, input immutability, multichannel support |
| `test_serialization.py` | Pipeline serialization | `to_dict`/`from_dict`, `save`/`load`, replay functionality |
| `test_bbox.py` | Bounding box operations | Format conversion, normalization, filtering, `BboxProcessor` |
| `test_targets.py` | Target system validation | `_targets` attribute consistency, docstring accuracy |
| `test_functional.py` | Functional layer operations | Low-level image operations, edge cases |

### Test Organization Diagram

**Diagram: Test Suite Architecture**

```mermaid
graph TB
    subgraph "Test Fixtures [tests/conftest.py]"
        IMAGES["IMAGES<br/>Various test images"]
        UINT8["SQUARE_UINT8_IMAGE<br/>100×100 uint8"]
        FLOAT["SQUARE_FLOAT_IMAGE<br/>100×100 float32"]
        RECT["RECTANGULAR_UINT8_IMAGE<br/>Non-square"]
        MULTI["SQUARE_MULTI_UINT8_IMAGE<br/>6-channel"]
    end
    
    subgraph "Test Utilities [tests/utils.py]"
        GET2D["get_2d_transforms()"]
        GETDUAL["get_dual_transforms()"]
        GETIO["get_image_only_transforms()"]
        SEED["set_seed()"]
    end
    
    subgraph "test_transforms.py"
        BINMASK["test_binary_mask_interpolation<br/>Verifies INTER_NEAREST behavior"]
        SEMMASK["test_semantic_mask_interpolation<br/>Checks discrete mask values"]
        MULTI_P["test_multiprocessing_support<br/>Pool.map compatibility"]
        CHANGE["test_change_image<br/>Output differs from input"]
        SHAPE["test_augmentations_wont_change_shape<br/>Preserves dimensions"]
    end
    
    subgraph "test_augmentations.py"
        IMGONLY["test_image_only_augmentations<br/>Mask pass-through"]
        DUAL["test_dual_augmentations<br/>Image+mask transform"]
        NOCHG["test_augmentations_wont_change_input<br/>Input immutability"]
        MCHAN["test_multichannel_image_augmentations<br/>N-channel support"]
    end
    
    subgraph "test_serialization.py"
        SERIAL["test_augmentations_serialization<br/>to_dict/from_dict"]
        FILEBASED["test_augmentations_serialization_to_file<br/>save/load JSON/YAML"]
        BBOX_S["test_augmentations_for_bboxes_serialization"]
        KP_S["test_augmentations_for_keypoints_serialization"]
    end
    
    subgraph "test_bbox.py"
        NORM["test_normalize_bboxes<br/>Coordinate normalization"]
        CONV["test_convert_bboxes_to_albumentations<br/>COCO/Pascal VOC/YOLO"]
        FILT["test_filter_bboxes<br/>min_area, min_visibility"]
        PROC["test_bbox_processor<br/>BboxProcessor lifecycle"]
    end
    
    IMAGES --> BINMASK
    IMAGES --> IMGONLY
    UINT8 --> SERIAL
    FLOAT --> DUAL
    
    GET2D --> CHANGE
    GETDUAL --> SEMMASK
    GETIO --> IMGONLY
```

Sources: [tests/test_transforms.py:15-21](), [tests/test_augmentations.py:8-20](), [tests/test_serialization.py:1-29](), [tests/test_bbox.py:1-32](), [tests/test_targets.py:1-14]()

## Test Fixtures

Test fixtures defined in `tests/conftest.py` provide standardized test data objects that can be reused across all test files:

| Fixture | Description | Shape | DType | Usage |
|---------|-------------|-------|-------|-------|
| `IMAGES` | Collection of varied images | Various | Mixed | General-purpose testing |
| `SQUARE_UINT8_IMAGE` | Standard square image | (100, 100, 3) | uint8 | Default transform testing |
| `SQUARE_FLOAT_IMAGE` | Normalized square image | (100, 100, 3) | float32 | Float-based transforms |
| `RECTANGULAR_UINT8_IMAGE` | Non-square image | Variable | uint8 | Aspect ratio testing |
| `SQUARE_MULTI_UINT8_IMAGE` | Multichannel image | (100, 100, 6) | uint8 | N-channel support |
| `UINT8_IMAGES` | Collection of uint8 images | Various | uint8 | Integer-based tests |
| `FLOAT32_IMAGES` | Collection of float images | Various | float32 | Float-based tests |

**Diagram: Fixture Usage in Test Suite**

```mermaid
graph LR
    subgraph "conftest.py Fixtures"
        IMAGES["IMAGES<br/>[uint8, float32]"]
        UINT8_IMG["SQUARE_UINT8_IMAGE<br/>100×100×3 uint8"]
        FLOAT_IMG["SQUARE_FLOAT_IMAGE<br/>100×100×3 float32"]
        RECT_IMG["RECTANGULAR_UINT8_IMAGE<br/>Variable dims"]
        MULTI_IMG["SQUARE_MULTI_UINT8_IMAGE<br/>100×100×6 uint8"]
    end
    
    subgraph "Test Functions"
        BINMASK["test_binary_mask_interpolation<br/>@parametrize(image)"]
        SERIAL["test_augmentations_serialization<br/>@parametrize(image)"]
        DTYPE["test_augmentations_wont_change_float_input"]
        MULTI["test_multichannel_image_augmentations"]
    end
    
    IMAGES --> BINMASK
    IMAGES --> SERIAL
    UINT8_IMG --> BINMASK
    FLOAT_IMG --> DTYPE
    FLOAT_IMG --> SERIAL
    MULTI_IMG --> MULTI
    RECT_IMG --> BINMASK
```

Sources: [tests/conftest.py:1-100](), [tests/test_transforms.py:15-21](), [tests/test_serialization.py:15-21]()

## Parametrized Testing Patterns

Albumentations uses `pytest.mark.parametrize` extensively to test transforms against multiple configurations. Three utility functions generate transform lists for parametrization:

### Transform Selection Utilities

**`get_2d_transforms(custom_arguments, except_augmentations)`**
- Returns all 2D transforms (both `ImageOnlyTransform` and `DualTransform`)
- Located in `tests/utils.py`
- Accepts `custom_arguments` dict to override default parameters
- Accepts `except_augmentations` set to exclude specific transforms

**`get_dual_transforms(custom_arguments, except_augmentations)`**
- Returns only `DualTransform` subclasses (affect image, mask, bbox, keypoints)
- Used for testing spatial consistency

**`get_image_only_transforms(custom_arguments, except_augmentations)`**
- Returns only `ImageOnlyTransform` subclasses (affect only pixel values)
- Used for testing mask pass-through behavior

**Diagram: Parametrized Test Pattern**

```mermaid
graph TB
    subgraph "Test Utilities [tests/utils.py]"
        GET_TRANSFORMS["get_2d_transforms()<br/>get_dual_transforms()<br/>get_image_only_transforms()"]
        CUSTOM_ARGS["custom_arguments<br/>Override default params"]
        EXCEPT["except_augmentations<br/>Skip specific transforms"]
    end
    
    subgraph "Test Generation"
        PARAMS["@pytest.mark.parametrize<br/>[augmentation_cls, params]"]
        LOOP["pytest generates<br/>N test instances"]
    end
    
    subgraph "Test Execution"
        INST["test_function(augmentation_cls, params)"]
        CREATE["aug = augmentation_cls(p=1, **params)"]
        RUN["result = aug(image=image, mask=mask)"]
        ASSERT["np.testing.assert_array_equal()"]
    end
    
    GET_TRANSFORMS --> PARAMS
    CUSTOM_ARGS --> GET_TRANSFORMS
    EXCEPT --> GET_TRANSFORMS
    PARAMS --> LOOP
    LOOP --> INST
    INST --> CREATE
    CREATE --> RUN
    RUN --> ASSERT
```

### Example Usage Pattern

```python
# From tests/test_transforms.py:53-72
@pytest.mark.parametrize(
    ["augmentation_cls", "params"],
    get_dual_transforms(
        custom_arguments={
            A.GridDropout: {"fill_mask": 0},
        },
        except_augmentations={
            A.RandomCropNearBBox,
            A.RandomSizedBBoxSafeCrop,
            # ... more exclusions
        },
    ),
)
def test_binary_mask_interpolation(augmentation_cls, params, image):
    params["mask_interpolation"] = cv2.INTER_NEAREST
    params["fill_mask"] = 0
    aug = augmentation_cls(p=1, **params)
    mask = cv2.randu(np.zeros((100, 100), dtype=np.uint8), 0, 2)
    result = aug(image=image, mask=mask)
    np.testing.assert_array_equal(np.unique(result["mask"]), np.array([0, 1]))
```

This pattern generates one test case for each transform returned by `get_dual_transforms()`, ensuring comprehensive coverage.

Sources: [tests/utils.py:1-50](), [tests/test_transforms.py:53-96](), [tests/test_augmentations.py:23-55]()

## Continuous Integration

Albumentations uses GitHub Actions for continuous integration, which automatically runs tests on all pull requests.

### CI Workflow

The CI workflow includes:

1. **Test Matrix**: Tests run on multiple operating systems (Ubuntu, Windows, macOS) and Python versions (3.9, 3.10, 3.11, 3.12)
2. **Code Formatting**: Checks code formatting with ruff
3. **Type Checking**: Verifies type annotations with mypy
4. **Documentation**: Ensures documentation is up-to-date

```mermaid
flowchart TD
    PR([Pull Request]) --> |triggers| GHA["GitHub Actions"]
    
    subgraph "GitHub Actions CI"
        GHA --> Job1["Test and Lint Job"]
        GHA --> Job2["Code Formatting Job"]
        GHA --> Job3["Documentation Check Job"]
        
        Job1 --> |runs on| Matrix["Matrix:\nOS × Python Version"]
        Matrix --> |includes| Ubuntu["Ubuntu"]
        Matrix --> |includes| Windows["Windows"]
        Matrix --> |includes| MacOS["macOS"]
        
        Matrix --> |runs| PyTest["pytest"]
        
        Job2 --> Ruff["ruff"]
        Job2 --> MyPy["mypy"]
        
        Job3 --> DocTools["Documentation Tools"]
    end
    
    PyTest --> |reports| Results["Test Results"]
    Ruff --> |reports| FormatResults["Format Results"]
    MyPy --> |reports| TypeResults["Type Check Results"]
    DocTools --> |reports| DocResults["Documentation Results"]
    
    Results & FormatResults & TypeResults & DocResults --> |determine| PRStatus["PR Status"]
```

Sources: [.github/workflows/ci.yml:1-109]()

## Pre-commit Hooks

Albumentations uses pre-commit hooks to automate code quality checks before commits. These hooks detect issues early in the development process.

### Available Hooks

| Hook | Description |
|------|-------------|
| Code Linting | Checks code style with ruff |
| Type Checking | Verifies type annotations with mypy |
| Docstring Validation | Ensures docstrings follow Google format |
| Code Format | Standardizes code formatting |
| Dependency Checks | Verifies albucore version compatibility |

Sources: [.pre-commit-config.yaml:13-97]()

## Target System Validation

Tests in `test_targets.py` validate that transforms correctly declare their supported targets.

### Target Declaration Tests

**Test Functions**:
- `test_image_only` ([tests/test_targets.py:74-77]()): Verifies `ImageOnlyTransform._targets == (Targets.IMAGE, Targets.VOLUME)`
- `test_dual` ([tests/test_targets.py:106-113]()): Verifies `DualTransform._targets` matches implemented methods and docstrings

**Validation Logic**:

```python
# From test_targets.py:13-30
def get_targets_from_methods(cls):
    targets = {Targets.IMAGE, Targets.MASK, Targets.VOLUME, Targets.MASK3D}
    
    has_bboxes_method = any(
        hasattr(cls, attr) and getattr(cls, attr) is not getattr(A.DualTransform, attr, None)
        for attr in ["apply_to_bbox", "apply_to_bboxes"]
    )
    if has_bboxes_method:
        targets.add(Targets.BBOXES)
    
    has_keypoints_method = any(
        hasattr(cls, attr) and getattr(cls, attr) is not getattr(A.DualTransform, attr, None)
        for attr in ["apply_to_keypoint", "apply_to_keypoints"]
    )
    if has_keypoints_method:
        targets.add(Targets.KEYPOINTS)
    
    return targets
```

This ensures that:
1. `_targets` attribute matches implemented `apply_to_*` methods
2. Docstring "Targets:" section matches `_targets` attribute
3. No transforms declare unsupported targets

Sources: [tests/test_targets.py:1-114](), [albumentations/core/type_definitions.py:1-50]()

## Coverage Requirements

While Albumentations does not enforce strict coverage percentages, the test suite aims for comprehensive coverage of:

### Core Functionality Coverage

| Component | Coverage Goal | Validation Method |
|-----------|---------------|-------------------|
| Transform classes | All public methods | Parametrized tests with `get_*_transforms()` |
| Functional layer | All functions in `f*.py` modules | Direct function tests in `test_functional.py` |
| Format conversions | All bbox/keypoint formats | Round-trip tests |
| Serialization | All serializable transforms | Deterministic replay tests |
| Target system | All target types | Target declaration validation |

### Test Execution Matrix

The CI pipeline ([.github/workflows/ci.yml]()) runs tests across:

| Dimension | Values |
|-----------|--------|
| Operating Systems | Ubuntu, Windows, macOS |
| Python Versions | 3.9, 3.10, 3.11, 3.12 |
| Image Types | uint8, float32, multichannel |
| Transform Categories | ImageOnly, Dual, 3D |

**Total Combinations**: 3 OS × 4 Python versions × Multiple image types × Multiple transform categories

### Critical Test Coverage

Tests marked as critical (must pass on all platforms):

1. **Binary mask interpolation**: Prevents regression in mask handling
2. **Serialization determinism**: Ensures reproducible pipelines
3. **Bbox format conversions**: Validates coordinate transformation accuracy
4. **Input immutability**: Guarantees transforms don't modify inputs

Sources: [.github/workflows/ci.yml:1-109](), [tests/test_transforms.py:73-148](), [tests/test_serialization.py:49-80]()

## Writing Tests for New Transforms

When adding a new transform to Albumentations, follow this checklist to ensure comprehensive test coverage.

### Basic Transform Test Checklist

| Test Category | Required Tests | Example Reference |
|---------------|----------------|-------------------|
| **Dtype Support** | uint8 and float32 inputs | `test_augmentations_wont_change_float_input` |
| **Shape Preservation** | Output shape matches expected | `test_augmentations_wont_change_shape_rgb` |
| **Input Immutability** | Input arrays not modified | `test_augmentations_wont_change_input` |
| **Multiprocessing** | Works with Pool.map() | `test_multiprocessing_support` |
| **Serialization** | to_dict/from_dict determinism | `test_augmentations_serialization` |

### DualTransform Additional Tests

If your transform inherits from `DualTransform`:

| Test Category | Required Tests | Example Reference |
|---------------|----------------|-------------------|
| **Mask Handling** | Binary mask interpolation | `test_binary_mask_interpolation` |
| **Mask Handling** | Semantic mask interpolation | `test_semantic_mask_interpolation` |
| **Bbox Handling** | Correct bbox transformation | `test_augmentations_for_bboxes_serialization` |
| **Keypoint Handling** | Correct keypoint transformation | `test_augmentations_for_keypoints_serialization` |
| **Target Declaration** | `_targets` matches methods | `test_dual` |

### Example Test Implementation

**Diagram: New Transform Test Flow**

```mermaid
flowchart TD
    NEW_TRANSFORM["New Transform:<br/>MyNewTransform"]
    
    ADD_TO_UTILS["Add to get_transforms()<br/>in tests/utils.py"]
    
    AUTO_TESTS["Automatic Coverage:<br/>Parametrized tests"]
    CUSTOM_TESTS["Custom Tests:<br/>Transform-specific behavior"]
    
    CHECK_DTYPE["test_augmentations_wont_change_float_input"]
    CHECK_SHAPE["test_augmentations_wont_change_shape"]
    CHECK_SERIAL["test_augmentations_serialization"]
    CHECK_MULTI["test_multiprocessing_support"]
    
    CUSTOM_PARAMS["Test parameter edge cases"]
    CUSTOM_BEHAVIOR["Test expected output"]
    
    NEW_TRANSFORM --> ADD_TO_UTILS
    ADD_TO_UTILS --> AUTO_TESTS
    NEW_TRANSFORM --> CUSTOM_TESTS
    
    AUTO_TESTS --> CHECK_DTYPE
    AUTO_TESTS --> CHECK_SHAPE
    AUTO_TESTS --> CHECK_SERIAL
    AUTO_TESTS --> CHECK_MULTI
    
    CUSTOM_TESTS --> CUSTOM_PARAMS
    CUSTOM_TESTS --> CUSTOM_BEHAVIOR
```

**Minimal Test Template**:

```python
# Add transform to auto-generated tests (no code needed if already in module)

# Add custom tests for transform-specific behavior
@pytest.mark.parametrize("param_value", [0.1, 0.5, 0.9])
def test_my_new_transform_parameter_effect(param_value):
    aug = A.MyNewTransform(param=param_value, p=1)
    image = SQUARE_UINT8_IMAGE.copy()
    result = aug(image=image)["image"]
    
    # Verify parameter effect
    assert verify_expected_behavior(result, param_value)
    
    # Verify dtype preservation
    assert result.dtype == image.dtype
```

Sources: [tests/test_transforms.py:1063-1123](), [tests/test_augmentations.py:172-204](), [tests/utils.py:1-100]()

## Common Test Patterns

The test suite uses several standardized patterns to validate transform behavior consistently across the codebase.

### Image-Only Transform Pattern

**Purpose**: Verify that `ImageOnlyTransform` subclasses don't modify masks or spatial targets.

**Test Function**: `test_image_only_augmentations_mask_persists` ([tests/test_augmentations.py:23-55]())

**Validation**:
```python
# Verify mask remains unchanged
np.testing.assert_array_equal(data["mask"], original_mask)
# Verify dtype preservation
assert data["image"].dtype == image.dtype
assert data["mask"].dtype == mask.dtype
```

### Dual Transform Pattern

**Purpose**: Verify that `DualTransform` subclasses correctly transform both image and spatial targets.

**Test Function**: `test_dual_augmentations` ([tests/test_augmentations.py:97-126]())

**Validation**:
- Image and mask both transformed
- Dtype preservation for both outputs
- Optional bbox/keypoint transformation

**Diagram: Dual Transform Test Flow**

```mermaid
flowchart TD
    INPUT["Input:<br/>image, mask, bboxes, keypoints"]
    COMPOSE["A.Compose([transform], bbox_params, keypoint_params)"]
    APPLY["result = aug(image=..., mask=..., bboxes=..., keypoints=...)"]
    
    CHECK_IMG["assert result['image'].dtype == input dtype"]
    CHECK_MASK["assert result['mask'].dtype == input dtype"]
    CHECK_BBOX["assert bboxes transformed consistently"]
    CHECK_KP["assert keypoints transformed consistently"]
    
    INPUT --> COMPOSE
    COMPOSE --> APPLY
    APPLY --> CHECK_IMG
    APPLY --> CHECK_MASK
    APPLY --> CHECK_BBOX
    APPLY --> CHECK_KP
```

### Dtype and Shape Validation Pattern

**Purpose**: Ensure transforms preserve data types and handle shape changes correctly.

| Test Pattern | Location | Validation |
|--------------|----------|------------|
| Input immutability | `test_augmentations_wont_change_input` | `np.testing.assert_array_equal(image, image_copy)` |
| Float input handling | `test_augmentations_wont_change_float_input` | Verifies float32 inputs remain float32 |
| Shape preservation | `test_augmentations_wont_change_shape_grayscale` | Verifies output shape matches input |
| Multichannel support | `test_multichannel_image_augmentations` | Tests with 6-channel images |

### Binary Mask Interpolation Pattern

**Purpose**: Verify that mask transformations don't introduce interpolation artifacts.

**Test Function**: `test_binary_mask_interpolation` ([tests/test_transforms.py:73-96]())

**Key Steps**:
1. Set `mask_interpolation=cv2.INTER_NEAREST`
2. Create binary mask with only values `[0, 1]`
3. Apply transform
4. Assert output contains only `[0, 1]` values

```python
mask = cv2.randu(np.zeros((100, 100), dtype=np.uint8), 0, 2)  # Binary mask
result = aug(image=image, mask=mask)
np.testing.assert_array_equal(np.unique(result["mask"]), np.array([0, 1]))
```

### Semantic Mask Interpolation Pattern

**Purpose**: Verify that semantic segmentation masks preserve discrete label values.

**Test Function**: `test_semantic_mask_interpolation` ([tests/test_transforms.py:136-148]())

**Validation**:
```python
mask = cv2.randu(np.zeros((100, 100), dtype=np.uint8), 0, 4) * 64  # Values: [0, 64, 128, 192]
result = aug(image=image, mask=mask)
np.testing.assert_array_equal(np.unique(result["mask"]), np.array([0, 64, 128, 192]))
```

### Multiprocessing Support Pattern

**Purpose**: Verify transforms work in multiprocessing environments (e.g., PyTorch DataLoader with `num_workers > 0`).

**Test Function**: `test_multiprocessing_support` ([tests/test_transforms.py:175-185]())

**Implementation**:
```python
def __test_multiprocessing_support_proc(args):
    x, transform = args
    return transform(image=x)

def test_multiprocessing_support(mp_pool, augmentation_cls, params):
    aug = augmentation_cls(p=1, **params)
    mp_pool.map(__test_multiprocessing_support_proc, 
                map(lambda x: (x, aug), [image] * 10))
```

Sources: [tests/test_augmentations.py:23-126](), [tests/test_transforms.py:73-185]()

## Bounding Box Testing Patterns

Bounding box tests in `test_bbox.py` validate the coordinate transformation pipeline described in page 2.3.

### Format Conversion Tests

**Test Functions**:
- `test_normalize_bboxes` ([tests/test_bbox.py:60-73]()): Verifies pixel → normalized conversion
- `test_denormalize_bboxes` ([tests/test_bbox.py:110-133]()): Verifies normalized → pixel conversion
- `test_convert_bboxes_to_albumentations` ([tests/test_bbox.py:267-290]()): Tests COCO/Pascal VOC/YOLO → albumentations
- `test_convert_bboxes_from_albumentations` ([tests/test_bbox.py:371-395]()): Tests albumentations → original format

### Round-Trip Conversion Tests

Verify that format conversions are lossless:

```python
# From test_bbox.py:436-448
def test_round_trip_to_from_albumentations(original_format, image_shape):
    original_bboxes = np.array([[10, 20, 30, 40], [50, 60, 70, 80]])
    
    # Convert to albumentations format
    albu_bboxes = convert_bboxes_to_albumentations(original_bboxes, original_format, image_shape)
    
    # Convert back to original format
    converted_bboxes = convert_bboxes_from_albumentations(albu_bboxes, original_format, image_shape)
    
    np.testing.assert_allclose(converted_bboxes, original_bboxes, rtol=1e-5)
```

### Filtering Tests

**Test Functions**:
- `test_filter_bboxes` ([tests/test_bbox.py:560-650]()): Tests `min_area`, `min_visibility`, `min_width`, `min_height` filtering
- `test_bbox_processor` ([tests/test_bbox.py:1000+]()): Tests full `BboxProcessor` preprocessing and postprocessing pipeline

**Diagram: BboxProcessor Test Coverage**

```mermaid
graph TB
    subgraph "BboxProcessor Tests"
        NORM_TEST["test_normalize_bboxes<br/>Pixel → [0,1]"]
        DENORM_TEST["test_denormalize_bboxes<br/>[0,1] → Pixel"]
        CONV_TO["test_convert_bboxes_to_albumentations<br/>COCO/VOC/YOLO → albu"]
        CONV_FROM["test_convert_bboxes_from_albumentations<br/>albu → COCO/VOC/YOLO"]
        FILTER_TEST["test_filter_bboxes<br/>min_area, min_visibility"]
        ROUND_TRIP["test_round_trip_to_from_albumentations<br/>Lossless conversion"]
        PROC_TEST["test_bbox_processor<br/>Full pipeline"]
    end
    
    subgraph "BboxProcessor Implementation"
        PROC["BboxProcessor"]
        PREPROCESS["preprocess()"]
        POSTPROCESS["postprocess()"]
        FILTER["filter()"]
        CHECK["check_and_convert()"]
    end
    
    PROC_TEST --> PROC
    NORM_TEST --> PREPROCESS
    DENORM_TEST --> POSTPROCESS
    CONV_TO --> CHECK
    CONV_FROM --> CHECK
    FILTER_TEST --> FILTER
    ROUND_TRIP -.->|validates| CONV_TO
    ROUND_TRIP -.->|validates| CONV_FROM
```

Sources: [tests/test_bbox.py:35-650](), [albumentations/core/bbox_utils.py:186-391]()

## Serialization Testing Patterns

Serialization tests in `test_serialization.py` validate the `to_dict`/`from_dict` and `save`/`load` functionality.

### Deterministic Replay Pattern

**Purpose**: Verify that deserialized transforms produce identical results given the same random seed.

**Test Function**: `test_augmentations_serialization` ([tests/test_serialization.py:49-80]())

**Pattern**:
```python
# Create and seed original transform
aug = augmentation_cls(p=p, **params)
aug.random_generator = np.random.default_rng(seed)

# Serialize and deserialize
serialized_aug = A.to_dict(aug)
deserialized_aug = A.from_dict(serialized_aug)
deserialized_aug.random_generator = np.random.default_rng(seed)

# Apply both transforms
aug_data = aug(image=image, mask=mask)
deserialized_aug_data = deserialized_aug(image=image, mask=mask)

# Verify identical results
np.testing.assert_array_equal(aug_data["image"], deserialized_aug_data["image"])
np.testing.assert_array_equal(aug_data["mask"], deserialized_aug_data["mask"])
```

### File-Based Serialization Pattern

**Test Function**: `test_augmentations_serialization_to_file_with_custom_parameters` ([tests/test_serialization.py:143-199]())

**Validates**:
- JSON format serialization (`data_format="json"`)
- YAML format serialization (`data_format="yaml"`)
- In-memory buffer I/O (using `StringIO`)
- File path I/O

### Pipeline Serialization Pattern

**Test Function**: `test_transform_pipeline_serialization` ([tests/test_serialization.py:342-401]())

**Tests complex compositions**:
- `A.Compose` with nested transforms
- `A.OneOrOther` branching logic
- `A.SomeOf` random selection
- Nested `A.Compose` within `A.OneOrOther`

Sources: [tests/test_serialization.py:49-401]()

## Test Execution

### Running the Test Suite

To run the complete test suite:

```bash
pytest
```

To run a specific test file:

```bash
pytest tests/test_transforms.py
```

To run a specific test:

```bash
pytest tests/test_transforms.py::test_binary_mask_interpolation
```

### Test Dependencies

The testing framework requires several dependencies, which are specified in `requirements-dev.txt`, including:

- pytest
- pytest_cov (for coverage reporting)
- pytest_mock (for mocking)
- deepdiff (for comparing complex nested structures)
- torch and torchvision (for PyTorch integration tests)

Sources: [requirements-dev.txt:1-16](), [setup.py:5-54]()

## Debugging Tests

When a test fails, the pytest output provides detailed information about what went wrong. Common debugging strategies include:

1. **Use verbose output**: `pytest -v` for more detailed output
2. **Run specific failing tests**: Target specific failing tests rather than the entire suite
3. **Use pytest's debugging features**: Add `--pdb` to drop into the debugger on failure
4. **Check recent changes**: Review recent code changes that might have affected the failing test

For further guidance on development practices in the Albumentations project, refer to [Developer Guide](#6) and [Development Setup](#6.1).

---

# Page: Code Quality and Tools

# Code Quality and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [tools/check_albucore_version.py](tools/check_albucore_version.py)
- [tools/check_defaults.py](tools/check_defaults.py)
- [tools/check_docstrings.py](tools/check_docstrings.py)
- [tools/check_naming_conflicts.py](tools/check_naming_conflicts.py)
- [tools/make_transforms_docs.py](tools/make_transforms_docs.py)

</details>



This document describes the code quality enforcement infrastructure in Albumentations, including pre-commit hooks, linting/formatting tools, type checking, and custom validation scripts that ensure documentation consistency, API correctness, and framework compatibility.

For information about the testing framework and test organization, see [Testing Framework](#6.2). For general development setup instructions, see [Development Setup](#6.1).

## Purpose and Scope

Albumentations maintains high code quality through a comprehensive ecosystem of automated tools that validate code before it enters version control. This system includes:

- **Pre-commit hooks**: Automated validation that runs before every commit
- **Linting and formatting**: `ruff` for code style, `mypy` for type checking
- **Custom validation tools**: Five specialized scripts that enforce library-specific requirements
- **CI/CD integration**: Automated checks in GitHub Actions that mirror local validation

The tools enforce standards for code style, documentation consistency, API design, dependency management, and framework compatibility.

## Pre-commit Hook System Architecture

```mermaid
graph TB
    subgraph "Developer Workflow"
        DEV["Developer runs:<br/>git commit"]
        PRECOMMIT["pre-commit framework<br/>.pre-commit-config.yaml"]
    end
    
    subgraph "Standard Hooks (pre-commit-hooks)"
        STD_FILE["check-added-large-files<br/>check-ast<br/>check-builtin-literals"]
        STD_CASE["check-case-conflict<br/>check-docstring-first<br/>check-executables-have-shebangs"]
        STD_FORMAT["check-toml<br/>check-xml<br/>check-json"]
        STD_SEC["detect-private-key<br/>forbid-new-submodules"]
        STD_FIX["end-of-file-fixer<br/>trailing-whitespace<br/>fix-byte-order-marker"]
    end
    
    subgraph "Custom Local Hooks"
        CHECK_DOC["check-docstrings<br/>tools/check_docstrings.py<br/>Validates no --- sequences"]
        CHECK_NAMING["check-naming-conflicts<br/>tools/check_naming_conflicts.py<br/>Detects module/name collisions"]
        CHECK_EXAMPLE["check-example-docstrings<br/>tools/check_example_docstrings.py<br/>Enforces plural 'Examples'"]
        CHECK_SCHEMA["check-no-defaults-in-schemas<br/>tools/check_no_defaults_in_schemas.py<br/>Validates BaseModel schemas"]
        CHECK_ALBUCORE["check-albucore-version<br/>tools/check_albucore_version.py<br/>Enforces exact version pinning"]
    end
    
    subgraph "Code Quality Tools"
        RUFF_LINT["ruff (lint)<br/>Fast Python linter<br/>Replaces flake8, pylint"]
        RUFF_FMT["ruff-format<br/>Code formatter<br/>Replaces black"]
        PYGREP["pygrep-hooks<br/>Regex-based checks<br/>mock methods, type hints"]
        CODESPELL["codespell<br/>Spell checker<br/>with tomli for config"]
        MARKDOWNLINT["markdownlint<br/>Markdown validation"]
        PYPROJECT_FMT["pyproject-fmt<br/>Format pyproject.toml"]
    end
    
    subgraph "Type Checking"
        MYPY["mypy<br/>Static type checker<br/>Pydantic plugin enabled"]
        GOOGLE_DOC["check-google-docstrings<br/>Google style validation<br/>with google-docstring-parser"]
    end
    
    subgraph "Validation Results"
        PASS["All checks pass<br/>Commit proceeds"]
        FAIL["Checks fail<br/>Commit blocked"]
        AUTOFIX["Auto-fixable issues<br/>Files modified"]
    end
    
    DEV --> PRECOMMIT
    
    PRECOMMIT --> STD_FILE
    PRECOMMIT --> STD_CASE
    PRECOMMIT --> STD_FORMAT
    PRECOMMIT --> STD_SEC
    PRECOMMIT --> STD_FIX
    
    PRECOMMIT --> CHECK_DOC
    PRECOMMIT --> CHECK_NAMING
    PRECOMMIT --> CHECK_EXAMPLE
    PRECOMMIT --> CHECK_SCHEMA
    PRECOMMIT --> CHECK_ALBUCORE
    
    PRECOMMIT --> RUFF_LINT
    PRECOMMIT --> RUFF_FMT
    PRECOMMIT --> PYGREP
    PRECOMMIT --> CODESPELL
    PRECOMMIT --> MARKDOWNLINT
    PRECOMMIT --> PYPROJECT_FMT
    
    PRECOMMIT --> MYPY
    PRECOMMIT --> GOOGLE_DOC
    
    STD_FILE --> PASS
    STD_CASE --> PASS
    STD_FORMAT --> PASS
    STD_SEC --> FAIL
    STD_FIX --> AUTOFIX
    
    CHECK_DOC --> FAIL
    CHECK_NAMING --> FAIL
    CHECK_EXAMPLE --> FAIL
    CHECK_SCHEMA --> FAIL
    CHECK_ALBUCORE --> FAIL
    
    RUFF_LINT --> AUTOFIX
    RUFF_FMT --> AUTOFIX
    PYGREP --> FAIL
    CODESPELL --> FAIL
    MARKDOWNLINT --> FAIL
    PYPROJECT_FMT --> AUTOFIX
    
    MYPY --> FAIL
    GOOGLE_DOC --> FAIL
    
    AUTOFIX --> PASS
```

The pre-commit hook system consists of 20+ individual checks organized into four categories:

1. **Standard hooks** ([.pre-commit-config.yaml:14-37]()): File hygiene, syntax validation, security checks
2. **Custom local hooks** ([.pre-commit-config.yaml:38-64]()): Library-specific validation scripts
3. **Code quality tools** ([.pre-commit-config.yaml:72-99]()): Linting, formatting, spell checking
4. **Type checking** ([.pre-commit-config.yaml:100-114]()): Static analysis and docstring validation

Sources: [.pre-commit-config.yaml:1-115](), [pyproject.toml:1-302]()

## Linting and Formatting Configuration

### Ruff Configuration

Albumentations uses `ruff` as its primary linting and formatting tool, configured in [pyproject.toml:151-274]():

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `target-version` | `py39` | Python 3.9 minimum compatibility |
| `line-length` | `120` | Maximum line length (wider than default 88) |
| `indent-width` | `4` | Standard Python indentation |
| `lint.select` | `["ALL"]` | Enable all linting rules by default |
| `lint.ignore` | 30+ rules | Selectively disable incompatible rules |
| `format.quote-style` | `"double"` | Use double quotes for strings |
| `format.line-ending` | `"auto"` | Auto-detect line endings |

Key ignored rules include:
- **ANN001, ANN204, ANN401**: Relaxed type annotation requirements
- **D104, D105, D106, D107**: Skip docstrings for magic methods and modules  
- **FBT001, FBT002, FBT003**: Allow boolean traps (necessary for transform API)
- **PLR0913**: Allow many arguments (common in transform constructors)

The `tools/*` directory has relaxed rules ([pyproject.toml:237-245]()):
```python
lint.per-file-ignores."tools/*" = [
  "ANN201",  # Missing return type annotation
  "D100",    # Missing docstring in public module
  "D101",    # Missing docstring in public class
  "D103",    # Missing docstring in public function
  "INP001",  # File is part of an implicit namespace package
  "SLF001",  # Private member accessed
  "T201",    # print() statements allowed
]
```

Sources: [pyproject.toml:151-274](), [.pre-commit-config.yaml:72-78]()

### Mypy Type Checking

Mypy is configured with strict settings ([pyproject.toml:247-261]()):

```python
[tool.mypy]
plugins = [ "pydantic.mypy" ]
python_version = "3.9"
ignore_missing_imports = true
follow_imports = "silent"
warn_redundant_casts = true
warn_unused_ignores = true
disallow_any_generics = true
check_untyped_defs = true
no_implicit_reexport = true
disallow_untyped_defs = true  # Strictest setting
```

The Pydantic plugin integration ([pyproject.toml:283-286]()) enables:
- `init_forbid_extra = true`: Reject unexpected keyword arguments in models
- `init_typed = true`: Validate types in model constructors
- `warn_required_dynamic_aliases = true`: Warn about missing dynamic aliases

Mypy runs only on the `albumentations/` directory with additional type stubs for PyYAML and setuptools ([.pre-commit-config.yaml:103-107]()).

Sources: [pyproject.toml:247-286](), [.pre-commit-config.yaml:100-107]()

### Google Style Docstring Enforcement

The `google-docstring-parser` hook validates docstring formatting ([.pre-commit-config.yaml:108-114]()):

```yaml
- id: check-google-docstrings
  files: ^albumentations/
  exclude: ^build/
  additional_dependencies: ["tomli>=2.0.0"]
```

Configuration in [pyproject.toml:296-302]():
- `require_param_types = true`: All parameters must have type annotations
- `exclude_files = ["__init__.py"]`: Skip package initialization files
- `check_references = true`: Validate cross-references in docstrings

Sources: [.pre-commit-config.yaml:108-114](), [pyproject.toml:296-302]()

## Custom Validation Tools

### make_transforms_docs.py: Documentation Synchronization

```mermaid
graph LR
    subgraph "Source Code"
        TRANSFORMS["Transform classes<br/>albumentations/"]
        METADATA["_targets attribute<br/>Targets enum"]
    end
    
    subgraph "make_transforms_docs.py"
        INTROSPECT["inspect.getmembers()<br/>Find all transforms"]
        CATEGORIZE["Categorize transforms:<br/>ImageOnlyTransform<br/>DualTransform<br/>Transform3D"]
        GENERATE["Generate tables:<br/>make_transforms_targets_table()<br/>make_transforms_targets_links()"]
    end
    
    subgraph "Output Formats"
        LINKS["Pixel-level list:<br/>- Transform1<br/>- Transform2"]
        TABLE["Spatial-level table:<br/>Transform | IMAGE | MASK | BBOX"]
        TABLE3D["3D table:<br/>Transform | VOLUME | MASK3D"]
    end
    
    subgraph "Validation"
        README["README.md"]
        CHECK["check_docs()<br/>Regex pattern matching"]
        RESULT["Pass/Fail with<br/>detailed diff output"]
    end
    
    TRANSFORMS --> INTROSPECT
    METADATA --> INTROSPECT
    
    INTROSPECT --> CATEGORIZE
    CATEGORIZE --> GENERATE
    
    GENERATE --> LINKS
    GENERATE --> TABLE
    GENERATE --> TABLE3D
    
    LINKS --> CHECK
    TABLE --> CHECK
    TABLE3D --> CHECK
    README --> CHECK
    
    CHECK --> RESULT
```

This tool ensures documentation stays synchronized with code by:

1. **Introspecting transform classes** ([tools/make_transforms_docs.py:55-102]()):
   - Uses `inspect.getmembers()` to find all transform classes
   - Filters by base class (`ImageOnlyTransform`, `DualTransform`, `Transform3D`)
   - Excludes deprecated transforms via docstring analysis
   - Excludes abstract base classes (IGNORED_CLASSES)

2. **Generating documentation tables** ([tools/make_transforms_docs.py:105-129]()):
   - Creates markdown tables showing which targets each transform supports
   - Links to documentation at `explore.albumentations.ai`
   - Formats with dynamic column widths

3. **Validating README.md** ([tools/make_transforms_docs.py:136-217]()):
   - Extracts sections using regex: `r"### Pixel-level transforms\n\n(.*?)(?=###|\Z)"`
   - Compares generated content against actual README content
   - Reports detailed diffs showing missing lines when validation fails

The tool has two modes:
- `make`: Prints generated tables to stdout for manual copying
- `check`: Validates README.md matches current code, exits 1 on mismatch

**CI Integration**: The `check_transforms_docs` job in [.github/workflows/ci.yml]() runs this tool to ensure documentation stays current.

Sources: [tools/make_transforms_docs.py:1-264](), [.pre-commit-config.yaml:1-115]()

### check_albucore_version.py: Dependency Version Enforcement

```mermaid
graph TB
    SETUP["setup.py<br/>INSTALL_REQUIRES list"]
    
    CHECK_SCRIPT["check_albucore_version.py"]
    
    REGEX["Regex pattern:<br/>albucore==\\d+\\.\\d+\\.\\d+"]
    
    VALIDATE{"Exact version<br/>pinning?"}
    
    PASS["✓ Exit 0<br/>Version pinned correctly"]
    FAIL["✗ Exit 1<br/>Must use == operator"]
    
    SETUP --> CHECK_SCRIPT
    CHECK_SCRIPT --> REGEX
    REGEX --> VALIDATE
    
    VALIDATE -->|"albucore==0.0.18"| PASS
    VALIDATE -->|"albucore>=0.0.18"| FAIL
    VALIDATE -->|"albucore~=0.0.18"| FAIL
```

This tool enforces exact version pinning for the critical `albucore` dependency ([tools/check_albucore_version.py:8-23]()):

```python
def check_albucore_version(filename: str) -> int:
    with Path(filename).open() as file:
        content = file.read()
    
    # Look for albucore in INSTALL_REQUIRES
    match = re.search(r'("albucore[^"]*")', content)
    if not match:
        print(f"Error: albucore not found in {filename}")
        return 1
    
    albucore_req = match[1]
    if not re.match(r'"albucore==\d+\.\d+\.\d+"', albucore_req):
        print(f"Error: albucore version must be exact (==) in {filename}")
        return 1
    
    return 0
```

**Why exact pinning?** The `albucore` library contains low-level functional implementations that Albumentations depends on. Using range operators (`>=`, `~=`) could allow incompatible versions to be installed, breaking transforms.

The hook triggers on changes to `setup.py` ([.pre-commit-config.yaml:67-71]()):
```yaml
- id: check-albucore-version
  name: Check albucore version
  entry: python ./tools/check_albucore_version.py
  language: system
  files: setup.py
```

Sources: [tools/check_albucore_version.py:1-28](), [.pre-commit-config.yaml:67-71]()

### check_defaults.py: Apply Method Validation

```mermaid
graph TB
    subgraph "Code Analysis"
        IMPORTS["import albumentations<br/>from BasicTransform"]
        MEMBERS["inspect.getmembers()<br/>Find all transform classes"]
        FILTER["Filter: issubclass(BasicTransform)"]
    end
    
    subgraph "Method Inspection"
        METHODS["Find methods starting with 'apply':<br/>apply()<br/>apply_to_mask()<br/>apply_to_bboxes()"]
        SIGNATURE["inspect.signature(method)<br/>Get parameter info"]
        PARAMS["Check each parameter"]
    end
    
    subgraph "Validation"
        CHECK{"param.default<br/>!= empty?"}
        ISSUE["Record issue:<br/>Default argument found in<br/>ClassName.method_name"]
    end
    
    subgraph "Result"
        REPORT["Print all issues"]
        EXIT{"Any issues?"}
        FAIL["sys.exit(1)"]
        PASS["sys.exit(0)"]
    end
    
    IMPORTS --> MEMBERS
    MEMBERS --> FILTER
    FILTER --> METHODS
    
    METHODS --> SIGNATURE
    SIGNATURE --> PARAMS
    PARAMS --> CHECK
    
    CHECK -->|"Yes"| ISSUE
    CHECK -->|"No"| REPORT
    ISSUE --> REPORT
    
    REPORT --> EXIT
    EXIT -->|"Yes"| FAIL
    EXIT -->|"No"| PASS
```

This tool prevents default arguments in transform `apply` methods ([tools/check_defaults.py:10-22]()):

```python
def check_apply_methods(cls):
    """Check for issues in 'apply' methods related to default arguments."""
    issues = []
    for name, method in inspect.getmembers(cls, predicate=inspect.isfunction):
        if name.startswith("apply"):
            signature = inspect.signature(method)
            issues.extend(
                f"Default argument found in {cls.__name__}.{name} for parameter "
                f"{param.name} with default value {param.default}"
                for param in signature.parameters.values()
                if param.default is not inspect.Parameter.empty
            )
    return issues
```

**Why no defaults?** Transform parameters are generated at runtime by `get_params_dependent_on_data()`. Default arguments would:
1. Make parameters implicit rather than explicit
2. Create inconsistencies between parameter generation and application
3. Make replay/serialization harder to reason about

All `apply*` methods must have signatures like:
```python
def apply(self, img: np.ndarray, angle: float, **params) -> np.ndarray:
    # angle must be passed explicitly, no default
```

Sources: [tools/check_defaults.py:1-44]()

### check_docstrings.py: Google Style Enforcement

This tool prevents a specific docstring anti-pattern ([tools/check_docstrings.py:8-18]()):

```python
def check_docstrings_for_dashes(file_path: str) -> bool:
    pattern = re.compile(r'["\']{3}[\s\S]+?["\']{3}')  # Match docstrings
    dash_pattern = re.compile(r"---{2,}")  # Match sequences of ---
    
    with Path(file_path).open(encoding="utf-8") as file:
        content = file.read()
        matches = pattern.findall(content)
        for match in matches:
            if dash_pattern.search(match):
                return False  # Found forbidden sequence
    return True
```

**Why forbid `---`?** The Google Python Style Guide uses section headers without underlines:
```python
# ✓ Correct (Google style)
"""
Args:
    param1: Description
"""

# ✗ Incorrect (reStructuredText style)
"""
Args
----
param1 : Description
"""
```

The hook runs on all Python files ([.pre-commit-config.yaml:40-44]()):
```yaml
- id: check-docstrings
  name: Check Docstrings for '---' sequences
  entry: python tools/check_docstrings.py
  language: python
  types: [python]
```

Sources: [tools/check_docstrings.py:1-36](), [.pre-commit-config.yaml:40-44]()

### check_naming_conflicts.py: Framework Compatibility

```mermaid
graph TB
    subgraph "Module Discovery"
        WALK1["os.walk(albumentations/)<br/>Find directories"]
        INIT["Filter: contains __init__.py"]
        MOD_NAMES["Extract module names:<br/>augmentations, core, etc."]
    end
    
    subgraph "Name Discovery"
        WALK2["os.walk(albumentations/)<br/>Find .py files"]
        PARSE["ast.parse(file)<br/>Get AST"]
        EXTRACT["Extract top-level names:<br/>ClassDef, FunctionDef, Assign"]
        DEF_NAMES["Defined names:<br/>Compose, Rotate, etc."]
    end
    
    subgraph "Conflict Detection"
        INTERSECT["module_names ∩ defined_names"]
        CHECK{"Conflicts<br/>found?"}
        REPORT["Print conflicts:<br/>⚠️ name is both module and class"]
        EXIT1["sys.exit(1)"]
        EXIT0["sys.exit(0)"]
    end
    
    WALK1 --> INIT
    INIT --> MOD_NAMES
    
    WALK2 --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> DEF_NAMES
    
    MOD_NAMES --> INTERSECT
    DEF_NAMES --> INTERSECT
    
    INTERSECT --> CHECK
    CHECK -->|"Yes"| REPORT
    CHECK -->|"No"| EXIT0
    REPORT --> EXIT1
```

This tool detects naming conflicts that break framework integrations like Hydra ([tools/check_naming_conflicts.py:1-130]()).

**The Problem**: Frameworks like Hydra use module paths to instantiate objects:
```yaml
# Hydra config
transform:
  _target_: albumentations.augmentations.Rotate  # Works
  _target_: albumentations.Rotate  # Fails if 'augmentations' class exists
```

The script performs two scans:

1. **Module name collection** ([tools/check_naming_conflicts.py:18-35]()):
   - Walks directory tree
   - Identifies directories with `__init__.py`
   - Extracts last path component as module name

2. **Defined name collection** ([tools/check_naming_conflicts.py:53-84]()):
   - Parses Python files with `ast.parse()`
   - Extracts top-level classes, functions, and variables
   - Excludes private names (starting with `_`)

3. **Conflict detection** ([tools/check_naming_conflicts.py:87-102]()):
   - Computes set intersection
   - Reports conflicts with recommendations

**Example conflict**:
```
⚠️ Naming conflicts detected:
  - 'augmentations' is both a module name and a function/class

These conflicts can cause problems with tools like Hydra.
Consider renaming either the module or the function/class.
```

The hook runs without filenames ([.pre-commit-config.yaml:45-49]()):
```yaml
- id: check-naming-conflicts
  name: Check for naming conflicts
  entry: python -m tools.check_naming_conflicts
  language: python
  pass_filenames: false
```

Sources: [tools/check_naming_conflicts.py:1-130](), [.pre-commit-config.yaml:45-49]()

## Tool Integration and Workflow

```mermaid
graph TB
    subgraph "Local Development"
        DEV_INSTALL["pip install -r<br/>requirements-dev.txt"]
        PRECOMMIT_INSTALL["pre-commit install"]
        DEV_CODE["Developer writes code"]
        DEV_COMMIT["git commit"]
    end
    
    subgraph "Pre-commit Execution"
        HOOK_RUN["pre-commit run<br/>--all-files"]
        
        STANDARD["Standard hooks<br/>18 checks"]
        CUSTOM["Custom tools<br/>5 validators"]
        RUFF["Ruff<br/>lint + format"]
        MYPY["Mypy<br/>type check"]
        CODESPELL["Codespell<br/>spell check"]
        
        HOOK_RUN --> STANDARD
        HOOK_RUN --> CUSTOM
        HOOK_RUN --> RUFF
        HOOK_RUN --> MYPY
        HOOK_RUN --> CODESPELL
    end
    
    subgraph "CI/CD Pipeline"
        GH_TRIGGER["GitHub Actions<br/>.github/workflows/ci.yml"]
        
        JOB1["test_and_lint<br/>Matrix: OS × Python"]
        JOB2["check_code_formatting_types<br/>All pre-commit hooks"]
        JOB3["check_transforms_docs<br/>make_transforms_docs.py check"]
        
        GH_TRIGGER --> JOB1
        GH_TRIGGER --> JOB2
        GH_TRIGGER --> JOB3
    end
    
    subgraph "Quality Gates"
        LOCAL_GATE{"All hooks<br/>pass?"}
        CI_GATE{"All jobs<br/>pass?"}
        
        COMMIT_BLOCK["Commit blocked"]
        COMMIT_OK["Commit proceeds"]
        PR_BLOCK["PR merge blocked"]
        PR_OK["PR mergeable"]
    end
    
    DEV_INSTALL --> PRECOMMIT_INSTALL
    PRECOMMIT_INSTALL --> DEV_CODE
    DEV_CODE --> DEV_COMMIT
    DEV_COMMIT --> HOOK_RUN
    
    STANDARD --> LOCAL_GATE
    CUSTOM --> LOCAL_GATE
    RUFF --> LOCAL_GATE
    MYPY --> LOCAL_GATE
    CODESPELL --> LOCAL_GATE
    
    LOCAL_GATE -->|"Fail"| COMMIT_BLOCK
    LOCAL_GATE -->|"Pass"| COMMIT_OK
    
    COMMIT_OK --> GH_TRIGGER
    
    JOB1 --> CI_GATE
    JOB2 --> CI_GATE
    JOB3 --> CI_GATE
    
    CI_GATE -->|"Fail"| PR_BLOCK
    CI_GATE -->|"Pass"| PR_OK
```

The quality enforcement workflow operates at two levels:

### Local Development Workflow

1. **Setup** ([requirements-dev.txt:1-15]()):
   ```bash
   pip install -r requirements-dev.txt
   pre-commit install
   ```
   
2. **Development**:
   - Developer writes code
   - Runs `git commit`
   - Pre-commit automatically executes all hooks
   
3. **Auto-fixing**:
   - `ruff --fix` automatically corrects style violations
   - `ruff-format` reformats code
   - Files are modified in place
   - Developer reviews and re-commits

4. **Manual fixes**:
   - Type errors from mypy require code changes
   - Custom tool violations require specific fixes
   - Commit is blocked until all checks pass

### CI/CD Integration

The [.github/workflows/ci.yml]() workflow mirrors local checks:

| Job | Purpose | When It Runs |
|-----|---------|--------------|
| `test_and_lint` | Runs pytest suite with coverage | All pushes, PRs |
| `check_code_formatting_types` | Runs all pre-commit hooks | All pushes, PRs |
| `check_transforms_docs` | Validates README.md sync | All pushes, PRs |

**Pre-commit.ci Integration**: The `.pre-commit-config.yaml` configures automatic updates:
```yaml
ci:
  autoupdate_schedule: weekly
  autofix_prs: true
  autofix_commit_msg: |
    [pre-commit.ci] auto fixes from pre-commit.com hooks
```

This enables:
- Automatic weekly updates of hook versions
- Auto-fixing of issues in pull requests
- Standardized commit messages for automated fixes

Sources: [.pre-commit-config.yaml:1-115](), [requirements-dev.txt:1-15]()

## Configuration Reference

### Development Dependencies

The [requirements-dev.txt:1-15]() file includes:

| Package | Version | Purpose |
|---------|---------|---------|
| `pre_commit` | >=3.5.0 | Pre-commit hook framework |
| `pytest` | >=8.3.3 | Test execution |
| `pytest_cov` | >=5.0.0 | Coverage reporting |
| `deepdiff` | >=8.0.1 | Deep object comparison in tests |
| `scikit-image` | latest | Image processing reference |
| `torch` | >=2.3.1 | PyTorch integration testing |
| `types-PyYAML` | latest | Type stubs for YAML parsing |
| `types-setuptools` | latest | Type stubs for setup.py |
| `tomli` | >=2.0.1 | TOML parsing for Python <3.11 |

### Pyproject.toml Tool Sections

The [pyproject.toml:1-302]() contains configurations for:

1. **Build system** ([pyproject.toml:1-4]()):
   - Uses `setuptools>=45` with `build_meta` backend
   - Package discovery excludes tests, tools, docs

2. **Project metadata** ([pyproject.toml:6-132]()):
   - 70+ keywords for PyPI discoverability
   - Python 3.9+ requirement
   - Optional dependencies: `hub`, `pytorch`, `text`

3. **Ruff** ([pyproject.toml:151-245]()):
   - Line length: 120 characters
   - Select ALL rules, ignore 30+ specific codes
   - Custom settings for `tools/` directory

4. **Mypy** ([pyproject.toml:247-261]()):
   - Strict mode enabled (`disallow_untyped_defs`)
   - Pydantic plugin integration
   - Python 3.9 target

5. **Pydocstyle** ([pyproject.toml:263-273]()):
   - Google convention
   - Ignore magic methods
   - All fixable rules enabled

6. **Pydantic-mypy** ([pyproject.toml:283-286]()):
   - Strict initialization validation
   - Required dynamic aliases warning

Sources: [pyproject.toml:1-302](), [requirements-dev.txt:1-15]()

## Tool Execution Examples

### Running Individual Tools

```bash
# Check documentation synchronization
python -m tools.make_transforms_docs check README.md

# Validate albucore version pinning
python tools/check_albucore_version.py

# Check for default arguments in apply methods
python tools/check_defaults.py

# Validate docstring formatting
python tools/check_docstrings.py albumentations/**/*.py

# Detect naming conflicts
python -m tools.check_naming_conflicts
```

### Running Pre-commit Hooks

```bash
# Run all hooks on staged files
pre-commit run

# Run all hooks on all files
pre-commit run --all-files

# Run specific hook
pre-commit run ruff --all-files
pre-commit run mypy --all-files
pre-commit run check-albucore-version

# Update hook versions
pre-commit autoupdate
```

### Ruff Commands

```bash
# Lint with auto-fix
ruff check --fix albumentations/

# Format code
ruff format albumentations/

# Check without modifying
ruff check albumentations/
ruff format --check albumentations/

# Show specific rule documentation
ruff rule D400  # First line should end with a period
```

### Mypy Commands

```bash
# Type check albumentations/ directory
mypy albumentations/

# Type check with verbose output
mypy --verbose albumentations/

# Generate HTML report
mypy albumentations/ --html-report mypy-report/
```

Sources: [.pre-commit-config.yaml:1-115](), [pyproject.toml:151-302]()