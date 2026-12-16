<!-- source: DeepWiki mcp.deepwiki.com · repo albumentations-team/albumentations · page 2 Core Architecture · fetched 2026-11-19 -->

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

