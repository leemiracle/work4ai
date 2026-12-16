<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · extra page RobustNeRF Masking · fetched 2026-11-24 -->

# RobustNeRF Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/360_robustnerf.gin](configs/360_robustnerf.gin)
- [internal/robustnerf.py](internal/robustnerf.py)

</details>



## Purpose and Scope

This document explains the RobustNeRF masking technique implemented in the MultiNeRF system. RobustNeRF masking is a method for automatically identifying and filtering out outlier pixels during NeRF training, improving the robustness and quality of the resulting models when training data contains inconsistencies or outliers. This page covers the masking algorithm implementation, its key components, parameters, and how it integrates with the broader training system. For information about the overall training loop, see [Training Loop](#3.3.1), and for information about other loss functions, see [Loss Functions](#3.3.2).

Sources: [internal/robustnerf.py:1-2]()

## Core Concept

RobustNeRF masking addresses a fundamental problem in NeRF training: real-world datasets often contain outliers such as moving objects, lighting changes, reflections, or registration errors that can degrade model quality. The masking technique automatically identifies these problematic regions and prevents them from contributing to the model optimization, allowing training to focus on consistent parts of the scene.

Sources: [internal/robustnerf.py:8-22]()

## RobustNeRF Masking Algorithm

The algorithm creates a binary mask for each training patch that identifies which pixels should contribute to the loss function and which should be ignored as potential outliers.

```mermaid
flowchart TD
    A["Input: per-pixel errors"] --> B["Compute error per pixel"]
    B --> C["Determine loss threshold"]
    C --> D["Create initial inlier mask"]
    D --> E["Apply smoothing with box filter"]
    E --> F["Check for inlier neighbors"]
    F --> G["Construct inner patch mask"]
    G --> H["Combine criteria for final mask"]
    H --> I["Output: binary mask & statistics"]

    classDef default stroke-width:2px;
```

Sources: [internal/robustnerf.py:8-86]()

## Implementation Details

The RobustNeRF masking system is implemented in the `robustnerf_mask` function in [internal/robustnerf.py]().

### Key Steps in the Masking Process

1. **Error Quantification**: Calculate mean error per pixel from per-subpixel errors.
2. **Inlier Determination**: Classify pixels as inliers or outliers based on a threshold.
3. **Spatial Smoothing**: Apply a box filter to consider neighboring pixels.
4. **Inner Patch Masking**: Create a special mask for the inner region of each patch.
5. **Mask Combination**: Combine individual criteria into a final binary mask.

```mermaid
graph TD
    A["robustnerf_mask()"] --> B["Compute mean error per pixel"]
    B --> C["Determine next_loss_threshold using quantile"]
    C --> D["Create initial all-ones mask"]
    
    subgraph "Only if enable_robustnerf_loss=True"
        E["Create is_inlier_pixel mask\n(error < threshold)"]
        F["Apply box filter for smoothing"]
        G["Binarize neighboring pixels"]
        H["Combine inlier and neighbor masks"]
        I["Create inner_patch_mask"]
        J["Calculate is_inlier_patch"]
        K["Combine patch and pixel masks for final result"]
    end
    
    D --> |"If enabled"| E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    
    D --> |"If disabled"| L["Return all-ones mask"]
    K --> L
    
    classDef default stroke-width:2px;
```

Sources: [internal/robustnerf.py:8-86]()

### Inner Patch Masking

The inner patch masking is a key component that treats a central region of each patch as a single entity—either all pixels in the inner patch are considered inliers or all are considered outliers. This helps maintain spatial coherence in the masking.

```mermaid
flowchart TD
    A["_robustnerf_inner_patch_mask()"] --> B["Calculate padding sizes"]
    B --> C["Create ones matrix for inner patch"]
    C --> D["Pad with zeros to reach outer patch size"]
    D --> E["Return binary mask"]

    classDef default stroke-width:2px;
```

Sources: [internal/robustnerf.py:89-115]()

## Key Parameters

RobustNeRF masking is controlled by several configuration parameters:

| Parameter | Description | Default/Example |
|-----------|-------------|----------------|
| `enable_robustnerf_loss` | Master switch to enable/disable RobustNeRF masking | `True` |
| `robustnerf_inlier_quantile` | Percentage of pixels to consider as inliers | `0.8` |
| `robustnerf_smoothed_filter_size` | Size of box filter for smoothing | Usually `3` |
| `robustnerf_smoothed_inlier_quantile` | Threshold for considering a pixel to have inlier neighbors | `0.5` |
| `robustnerf_inner_patch_size` | Size of inner patch region | Must be ≤ `patch_size` |
| `robustnerf_inner_patch_inlier_quantile` | Percentage of patch that must be inliers for the patch to be an inlier | Default depends on configuration |
| `patch_size` | Size of training patches | `16` in example config |

Sources: [configs/360_robustnerf.gin:6-9](), [internal/robustnerf.py:33-36](), [internal/robustnerf.py:42-43](), [internal/robustnerf.py:51-55](), [internal/robustnerf.py:62-67](), [internal/robustnerf.py:72-75]()

## Integration with Training System

The RobustNeRF masking technique integrates with the MultiNeRF training system as follows:

```mermaid
flowchart LR
    A["Training Loop"] --> B["Compute errors between\nrenderings and ground truth"]
    B --> C["Call robustnerf_mask()"]
    C --> D["Apply resulting mask\nto loss computation"]
    D --> E["Only backpropagate through\npixels marked as inliers"]
    E --> F["Update model weights"]
    F --> A

    classDef default stroke-width:2px;
```

The masking mechanism provides several statistics during training:

1. `loss_threshold`: The computed threshold for the next iteration
2. `is_inlier_loss`: Percentage of pixels considered inliers
3. `has_inlier_neighbors`: Percentage of pixels with inlier neighbors
4. `is_inlier_patch`: Percentage of patches considered inliers
5. `mask`: Average value of the final mask (percentage of pixels used for training)

These statistics can be monitored during training to understand how aggressively the masking is filtering the data.

Sources: [internal/robustnerf.py:30-32](), [internal/robustnerf.py:40](), [internal/robustnerf.py:56](), [internal/robustnerf.py:77](), [internal/robustnerf.py:85]()

## Example Configuration

To enable RobustNeRF masking in your training, you need to set the appropriate configuration parameters. Here's an example from the provided configuration file:

```gin
Config.patch_size = 16
Config.data_loss_type = 'robustnerf'
Config.robustnerf_inlier_quantile = 0.8
Config.enable_robustnerf_loss = True
```

Sources: [configs/360_robustnerf.gin:6-9]()

## Practical Considerations

- RobustNeRF masking is particularly useful for real-world captures where there might be inconsistencies between views (e.g., outdoor scenes with varying lighting, scenes with moving objects).
- The masking algorithm automatically adapts during training, with the inlier threshold dynamically computed from the current distribution of errors.
- The inner patch mechanism helps maintain spatial coherence in the training signal, avoiding situations where individual pixels might be inconsistently masked.
- The box filter smoothing helps propagate inlier/outlier status to neighboring pixels, producing more coherent masks.

Sources: [internal/robustnerf.py:8-86](), [internal/robustnerf.py:89-115]()

---

