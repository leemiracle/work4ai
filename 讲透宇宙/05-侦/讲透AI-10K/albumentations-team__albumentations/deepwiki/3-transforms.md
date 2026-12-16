<!-- source: DeepWiki mcp.deepwiki.com · repo albumentations-team/albumentations · page 3 Transforms · fetched 2026-11-19 -->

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

