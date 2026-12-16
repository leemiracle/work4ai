<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page Image Augmentation · fetched 2026-11-19 -->

# Image Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/augment.py](fastai/vision/augment.py)
- [nbs/09_vision.augment.ipynb](nbs/09_vision.augment.ipynb)
- [nbs/_09a_rect_augment.ipynb](nbs/_09a_rect_augment.ipynb)

</details>



This page documents fastai's image augmentation capabilities (`fastai.vision.augment`), which are fundamental tools for improving computer vision model performance through data variation. Image augmentation creates modified versions of training images through various transformations, helping models generalize better to unseen data. 

For information on loading image data, see [Vision Data Loading](#3.1.1). For information on vision models and transfer learning, see [Vision Models and Transfer Learning](#3.1.3).

Sources: [nbs/09_vision.augment.ipynb:31-33](), [fastai/vision/augment.py:1-3]()

## 1. Overview and Key Concepts

The image augmentation system in fastai provides a comprehensive set of transformations that can be applied to images during training. These transformations can be broadly categorized into:

1. **Spatial & Geometric Transformations**: Modify the geometry of images (`Flip`, `Dihedral`, `Rotate`, `Zoom`, `Warp`).
2. **Color/Lighting Transformations**: Adjust color properties (`Brightness`, `Contrast`, `Saturation`, `Hue`).
3. **Cropping & Resizing Transformations**: Modify image dimensions and aspect ratios (`CropPad`, `RandomCrop`, `Resize`, `RandomResizedCrop`).
4. **Random Erasing / Cutout**: Randomly mask out portions of images (`RandomErasing`).

Augmentations can be applied individually or combined into pipelines via factory functions like `aug_transforms()`.

```mermaid
flowchart TD
    subgraph "Image Augmentation System"
        direction LR
        Input["Input Image"] --> SpatialTfms["Spatial / Affine Transforms"]
        SpatialTfms --> ColorTfms["Color/Lighting Transforms"]
        ColorTfms --> CropResize["Crop & Resize Transforms"]
        CropResize --> Erasing["Random Erasing"]
        Erasing --> Output["Augmented Image"]
    end
```

Sources: [fastai/vision/augment.py:12-18]()

## 2. Core Transform Classes

The image augmentation system is built on a hierarchy of transform classes that encapsulate different types of augmentations and their conditional random behavior.

```mermaid
classDiagram
    DisplayedTransform <|-- RandTransform
    RandTransform <|-- AffineCoordTfm
    RandTransform <|-- SpaceTfm
    AffineCoordTfm <|-- Flip
    AffineCoordTfm <|-- Rotate
    AffineCoordTfm <|-- Zoom
    AffineCoordTfm <|-- Warp
    SpaceTfm <|-- LightingTfm
    SpaceTfm <|-- HSVTfm
    LightingTfm <|-- Brightness
    LightingTfm <|-- Contrast
    LightingTfm <|-- Saturation
    HSVTfm <|-- Hue
    
    class RandTransform {
        +float p
        +bool do
        +before_call(b, split_idx)
        +__call__(b, split_idx, **kwargs)
    }
    class AffineCoordTfm {
        +list aff_fs
        +list coord_fs
        +_get_affine_mat(c)
        +compose()
    }
    class SpaceTfm {
        +list fs
        +space_fn
        +compose()
    }
```

### 2.1 Base Transform Classes

- **`RandTransform`**: Base class (`[fastai/vision/augment.py:26-53]()`) for all random transformations that determine whether to execute via `before_call()` based on probability `p`.
- **`AffineCoordTfm`**: Base class for affine and coordinate transformations, handling matrix compositions across inputs and spatial targets (like `TensorPoint` and `TensorBBox`).
- **`SpaceTfm`**: Base class for transformations operating across distinct color or tensor spaces.
- **`LightingTfm`**: Specialized class for brightness/contrast adjustments in logit space.

Sources: [fastai/vision/augment.py:26-53](), [fastai/vision/augment.py:457-506](), [fastai/vision/augment.py:913-949]()

## 3. Spatial Transformations

Spatial transformations modify the geometry of images by applying coordinate mappings, affine matrices, and perspective warping.

### 3.1 Key Spatial Transforms

| Transform | Description | Parameters | 
|-----------|-------------|------------|
| `FlipItem` / `Flip` | Horizontal flipping | `p`: probability of flipping |
| `DihedralItem` / `Dihedral` | 8 possible flip/rotation combinations | `p`: probability of applying transform |
| `Rotate` | Random rotation | `max_deg`: maximum rotation angle, `p`: probability |
| `Zoom` | Random zoom | `min_zoom`: minimum zoom factor, `max_zoom`: maximum zoom factor, `p`: probability |
| `Warp` | Perspective warping | `magnitude`: strength of warping, `p`: probability |

Sources: [fastai/vision/augment.py:72-76](), [fastai/vision/augment.py:108-115](), [fastai/vision/augment.py:689-702](), [fastai/vision/augment.py:744-757](), [fastai/vision/augment.py:891-906]()

### 3.2 Implementation Details

Spatial transforms rely on matrix generators (`rotate_mat`, `zoom_mat`, `flip_mat`, `dihedral_mat`) and grid sampling functions (`affine_grid`) to transform tensors (`TensorImage`, `TensorPoint`, `TensorBBox`) consistently.

```mermaid
flowchart TD
    Input["Input Image/Points"] --> MatrixGen["Matrix Generators"]
    MatrixGen --> CoordTfm["AffineCoordTfm / affine_grid"]
    CoordTfm --> GridSample["Grid Sampling / Interpolation"]
    GridSample --> Output["Transformed Spatial Output"]
    
    subgraph "Matrix Generators"
        direction TB
        flip_mat["flip_mat()"]
        rotate_mat["rotate_mat()"]
        zoom_mat["zoom_mat()"]
        dihedral_mat["dihedral_mat()"]
    end
    
    MatrixGen --> Matrix["Affine Matrices"]
```

Sources: [fastai/vision/augment.py:568-618](), [fastai/vision/augment.py:656-687]()

## 4. Crop and Resize Transforms

Cropping and resizing are fundamental operations for preparing images for neural networks requiring fixed-size inputs.

### 4.1 Key Crop and Resize Transforms

| Transform | Description | Key Parameters |
|-----------|-------------|----------------|
| `CropPad` | Center crop or pad | `sz`: target size, `pad_mode`: padding mode |
| `RandomCrop` | Random cropping | `sz`: target size |
| `Resize` | Resize with various methods | `sz`: target size, `method`: resize method |
| `RandomResizedCrop` | Random crop with resize | `sz`: target size, `min_scale`: minimum scale, `ratio`: aspect ratio range |
| `RatioResize` | Resize preserving aspect ratio | `max_sz`: maximum dimension |

Sources: [fastai/vision/augment.py:152-164](), [fastai/vision/augment.py:199-226](), [fastai/vision/augment.py:244-278](), [fastai/vision/augment.py:282-328](), [fastai/vision/augment.py:331-346]()

### 4.2 Resize Methods

Fastai defines `ResizeMethod` with choices `Squish`, `Crop`, and `Pad`:
- **`Squish`**: Directly resize to target dimensions, distorting aspect ratio if necessary.
- **`Crop`**: Resize maintaining aspect ratio until dimensions fit, then crop excess.
- **`Pad`**: Resize maintaining aspect ratio and pad remaining borders with specified `PadMode`.

```mermaid
flowchart LR
    subgraph "ResizeMethod" 
        Squish["Squish: Directly resize\n(may distort image)"]
        Crop["Crop: Resize + crop\n(preserves aspect ratio)"]
        Pad["Pad: Resize + pad\n(preserves aspect ratio)"]
    end
    
    Input["Original Image"] --> Method["Choose Method"]
    Method --> Squish
    Method --> Crop
    Method --> Pad
    
    Squish --> Output["Resized Image"]
    Crop --> Output
    Pad --> Output
```

Sources: [fastai/vision/augment.py:117-118](), [fastai/vision/augment.py:236-278]()

## 5. Color and Lighting Transformations

Color transformations adjust appearance by modifying pixel properties across alternative color spaces.

### 5.1 Key Color Transforms

| Transform | Description | Parameters | Color Space |
|-----------|-------------|------------|-------------|
| `Brightness` | Adjust image brightness | `max_lighting`: maximum adjustment, `p`: probability | Logit |
| `Contrast` | Adjust image contrast | `max_lighting`: maximum adjustment, `p`: probability | Logit |
| `Saturation` | Adjust color saturation | `max_lighting`: maximum adjustment, `p`: probability | HSV |
| `Hue` | Adjust color hue | `max_hue`: maximum adjustment, `p`: probability | HSV |

Sources: [fastai/vision/augment.py:973-982](), [fastai/vision/augment.py:1007-1016](), [fastai/vision/augment.py:1051-1061](), [fastai/vision/augment.py:1152-1161]()

### 5.2 Color Spaces & Conversion

Fastai implements color space conversions (`rgb2hsv`, `hsv2rgb`) to apply hue and saturation adjustments in HSV space, while brightness and contrast operate in logit space.

```mermaid
flowchart TD
    Input["Original Image\n(RGB Space)"] --> Space{"Choose Color Space"}
    
    Space --> LogitSpace["Logit Space\nBrightness, Contrast"]
    Space --> HSVSpace["HSV Space\nrgb2hsv -> Saturation, Hue"]
    
    LogitSpace --> Transform1["Apply Transform"]
    HSVSpace --> Transform2["Apply Transform -> hsv2rgb"]
    
    Transform1 --> Output["Transformed Image"]
    Transform2 --> Output
```

Sources: [fastai/vision/augment.py:1064-1123]()

## 6. Random Erasing

The `RandomErasing` transform (`[fastai/vision/augment.py:1164-1215]()`) masks rectangular regions of an image with Gaussian noise (`cutout_gaussian`), forcing models to learn robust features from partial visibility.

```mermaid
flowchart LR
    Input["Input Image"] --> SelectRegion["Select Random Region(s)\n(p, sl, sh, min_aspect)"]
    SelectRegion --> ReplaceWithNoise["Replace Region with cutout_gaussian"]
    ReplaceWithNoise --> Output["Augmented Image"]
```

Sources: [fastai/vision/augment.py:1164-1215]()

## 7. Creating and Optimizing Augmentation Pipelines

### 7.1 The `aug_transforms` Function

The `aug_transforms()` helper function (`[fastai/vision/augment.py:1237-1255]()`) returns a standard, configured list of item and batch augmentations with sensible defaults for training vision models.

```python
tfms = aug_transforms(
    mult=1.0,           # Multiplier for transformation magnitudes
    do_flip=True,       # Apply random flips
    flip_vert=False,    # Apply vertical flips
    max_rotate=10.,     # Maximum rotation degrees
    min_zoom=1.,        # Minimum zoom factor
    max_zoom=1.1,       # Maximum zoom factor
    max_lighting=0.2,   # Maximum lighting adjustment
    max_warp=0.2,       # Maximum warp magnitude
    p_affine=0.75,      # Probability of affine transforms
    p_lighting=0.75     # Probability of lighting transforms
)
```

Sources: [fastai/vision/augment.py:1237-1255]()

### 7.2 Pipeline Optimization

`setup_aug_tfms()` (`[fastai/vision/augment.py:1217-1234]()`) optimizes execution speed by composing compatible sequential matrix operations and flattening pipeline stages.

```mermaid
flowchart TD
    Transforms["List of Transforms"] --> Categorize["Categorize Transforms"]
    
    Categorize --> AffineGroup["Group Affine Transforms"]
    Categorize --> LightingGroup["Group Lighting Transforms"]
    Categorize --> OtherGroup["Other Transforms"]
    
    AffineGroup --> ComposeAffine["Compose into Single\nAffine Transform Matrix"]
    LightingGroup --> ComposeLighting["Compose into Single\nLighting Pass"]
    
    ComposeAffine --> CombinedList["Optimized Transform List"]
    ComposeLighting --> CombinedList
    OtherGroup --> CombinedList
```

Sources: [fastai/vision/augment.py:1217-1234]()

---
Sources: [nbs/09_vision.augment.ipynb:31-33](), [fastai/vision/augment.py:1-14]()

---

