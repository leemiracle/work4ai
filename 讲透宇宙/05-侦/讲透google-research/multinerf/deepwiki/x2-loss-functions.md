<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · extra page Loss Functions · fetched 2026-11-24 -->

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/robustnerf.py](internal/robustnerf.py)
- [internal/train_utils.py](internal/train_utils.py)

</details>



This page documents the various loss functions used in the MultiNeRF training system. Loss functions are a critical component as they guide the optimization of the neural radiance field models by evaluating how closely the rendered outputs match the ground truth data. This document covers the primary loss functions, regularization terms, and their implementation within the codebase. For information about the overall training loop, see [Training Loop](#3.3.1).

## Overview of Loss Functions

MultiNeRF incorporates several loss functions to optimize different aspects of the neural radiance field. These include the primary data loss (comparing rendered versus ground truth images) and various regularizers that enforce specific properties on the model.

```mermaid
flowchart TD
    TL["Training Loss"] --> DL["Data Loss"]
    TL --> IL["Interlevel Loss"]
    TL --> DiL["Distortion Loss"]
    TL --> OL["Orientation Loss"]
    TL --> PNL["Predicted Normal Loss"]
    TL --> WD["Weight Decay"]
    
    DL --> MSE["MSE Loss"]
    DL --> Charb["Charbonnier Loss"]
    DL --> Raw["RawNeRF Loss"]
    DL --> Rob["RobustNeRF Loss"]
    
    Rob --> RobM["robustnerf_mask()"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:72-136](), [internal/train_utils.py:139-197](), [internal/train_utils.py:299-312]()

## Primary Data Loss

The data loss compares rendered pixel values with ground truth images. It is the primary objective function that drives the optimization process to produce realistic renderings.

```mermaid
flowchart LR
    R["Renderings"] --> |"rendering['rgb']"| SQE["Squared Error"]
    B["Batch Data"] --> |"batch.rgb"| SQE
    
    SQE --> |"config.data_loss_type"| LT["Loss Type Selection"]
    LT --> MSE["MSE Loss"]
    LT --> Charb["Charbonnier Loss"]
    LT --> Raw["RawNeRF Loss"]
    LT --> Rob["RobustNeRF Loss"]
    
    MSE --> |"weights"| FL["Final Loss"]
    Charb --> |"weights"| FL
    Raw --> |"weights"| FL
    Rob --> |"weights"| FL
    
    LM["lossmult"] --> |"pixel weighting"| FL
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:72-136]()

The `compute_data_loss` function supports four different types of data loss:

1. **Mean Squared Error (MSE)** - Standard L2 loss:
   ```
   data_loss = (rendering['rgb'] - batch.rgb[..., :3])**2
   ```

2. **Charbonnier Loss** - A differentiable approximation of L1 loss:
   ```
   data_loss = jnp.sqrt(resid_sq + config.charb_padding**2)
   ```

3. **RawNeRF Loss** - Specialized for raw image data that handles sensor overexposure:
   ```
   # Clip raw values against 1 to match sensor overexposure behavior
   rgb_render_clip = jnp.minimum(1., rendering['rgb'])
   resid_sq_clip = (rgb_render_clip - batch.rgb[..., :3])**2
   # Scale by gradient of log tonemapping curve
   scaling_grad = 1. / (1e-3 + jax.lax.stop_gradient(rgb_render_clip))
   # Reweighted L2 loss
   data_loss = resid_sq_clip * scaling_grad**2
   ```

4. **RobustNeRF Loss** - Uses a masking mechanism to handle outliers:
   ```
   mask, robust_stats = robustnerf.robustnerf_mask(resid_sq, loss_threshold, config)
   data_loss = resid_sq * mask
   ```

The final loss is computed as a weighted sum of losses from coarse and fine sampling levels:
```
loss = (
    config.data_coarse_loss_mult * jnp.sum(data_losses[:-1]) +
    config.data_loss_mult * data_losses[-1])
```

Sources: [internal/train_utils.py:85-111]()

### RobustNeRF Masking

The RobustNeRF loss uses a masking mechanism to identify and downweight outliers in the training data.

```mermaid
flowchart TB
    E["errors (squared)"] --> EPP["error_per_pixel"]
    T["loss_threshold"] --> |"threshold"| II["is_inlier_pixel"]
    EPP --> II
    
    II --> |"box filter"| IN["has_inlier_neighbors"]
    II --> IP["is_inlier_pixel"]
    
    IP --> |"mean"| IPa["is_inlier_patch"]
    IPM["inner_patch_mask"] --> IPa
    
    IN --> |"OR"| M["mask"]
    IP --> |"OR"| M
    IPa --> |"OR"| M
    
    M --> |"* errors"| FL["final_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/robustnerf.py:8-86]()

The `robustnerf_mask` function:

1. Computes mean error per pixel
2. Identifies inlier pixels based on threshold
3. Smooths the inlier mask with a box filter
4. Creates an inner patch mask
5. Combines these masks to identify reliable regions for training

The result is a binary mask that downweights outliers in the loss calculation, making training more robust to inconsistencies in the input data.

## Regularization Losses

MultiNeRF uses several regularization losses to encourage specific properties in the learned neural representation.

### Interlevel Loss

The interlevel loss ensures consistency between different sampling levels in the hierarchical model.

```mermaid
flowchart LR
    RH["ray_history"] --> |"last_ray_results"| LRR["sdist, weights"]
    RH --> |"previous levels"| PLR["sdist, weights"]
    
    LRR --> |"stop_gradient"| SG["jax.lax.stop_gradient"]
    SG --> |"c, w"| LFO["stepfun.lossfun_outer"]
    PLR --> |"cp, wp"| LFO
    
    LFO --> |"mean"| IL["interlevel_loss"]
    
    IL --> |"*config.interlevel_loss_mult"| FIL["final_interlevel_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:139-150]()

The interlevel loss encourages the coarse sampling levels to be consistent with the fine sampling levels, using the `stepfun.lossfun_outer` function to compare the sample distributions.

### Distortion Loss

The distortion loss regularizes the sampling weight distribution to reduce "floaters" (isolated density regions) in the scene.

```mermaid
flowchart LR
    RH["ray_history[-1]"] --> |"sdist"| C["c"]
    RH --> |"weights"| W["w"]
    
    C --> LD["stepfun.lossfun_distortion"]
    W --> LD
    
    LD --> |"mean"| DL["distortion_loss"]
    
    DL --> |"*config.distortion_loss_mult"| FDL["final_distortion_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:153-159]()

The distortion loss penalizes weight distributions that would lead to high-variance depth samples, which can cause floating artifacts in the rendered scene.

### Orientation Loss

The orientation loss encourages surface normals to face toward the camera, which helps create more realistic surfaces.

```mermaid
flowchart LR
    RH["ray_history"] --> |"weights"| W["w"]
    RH --> |"config.orientation_loss_target"| N["normals"]
    RYS["rays.viewdirs"] --> |"-1 *"| V["view_direction"]
    
    N --> DOT["n_dot_v"]
    V --> DOT
    
    DOT --> |"min(0, n_dot_v)^2"| PEN["penalty"]
    W --> |"weights"| WP["weighted_penalty"]
    PEN --> WP
    
    WP --> |"mean"| OL["orientation_loss"]
    OL --> |"*config.orientation_loss_mult"| FOL["final_orientation_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:162-178]()

The orientation loss penalizes normals that point away from the viewing direction, as these typically correspond to back-facing surfaces that should not be visible.

### Predicted Normal Loss

The predicted normal loss enforces consistency between predicted normals and those derived from density gradients.

```mermaid
flowchart LR
    RH["ray_history"] --> |"weights"| W["w"]
    RH --> |"normals"| N["gradient_normals"]
    RH --> |"normals_pred"| NP["predicted_normals"]
    
    N --> |"dot product"| DOT["n · n_pred"]
    NP --> DOT
    
    DOT --> |"1 - dot"| DIFF["difference"]
    W --> |"weights"| WD["weighted_difference"]
    DIFF --> WD
    
    WD --> |"mean"| PNL["predicted_normal_loss"]
    PNL --> |"*config.predicted_normal_loss_mult"| FPNL["final_predicted_normal_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:181-197]()

This loss is used in ref-NeRF to encourage the predicted normals (from an MLP) to align with the normals derived from density gradients, resulting in more accurate surface normals.

### Weight Decay

Weight decay (L2 regularization) is applied to the model parameters to prevent overfitting.

```
if config.weight_decay_mults:
  it = config.weight_decay_mults.items
  losses['weight'] = jnp.sum(
      jnp.array([m * stats['weight_l2s'][k] for k, m in it()]))
```

Sources: [internal/train_utils.py:306-309]()

## Loss Combination and Training

All losses are combined in the training step's loss function:

```mermaid
flowchart LR
    DL["data_loss"] --> TL["total_loss"]
    IL["interlevel_loss"] --> TL
    DiL["distortion_loss"] --> TL
    OL["orientation_loss"] --> TL
    PNL["predicted_normal_loss"] --> TL
    WD["weight_decay"] --> TL
    
    TL --> |"jax.value_and_grad"| G["gradients"]
    G --> |"clip_gradients"| CG["clipped_gradients"]
    CG --> |"state.apply_gradients"| NS["new_state"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:265-332]()

The training system:

1. Computes each loss component
2. Sums them to get the total loss
3. Computes gradients with respect to model parameters
4. Clips gradients to prevent unstable updates
5. Applies gradients to update the model state

Each loss component can be individually weighted via configuration parameters:
- `data_loss_mult` and `data_coarse_loss_mult` for data loss
- `interlevel_loss_mult` for interlevel loss
- `distortion_loss_mult` for distortion loss
- `orientation_loss_mult` and `orientation_coarse_loss_mult` for orientation loss
- `predicted_normal_loss_mult` and `predicted_normal_coarse_loss_mult` for predicted normal loss
- `weight_decay_mults` for weight decay on specific model components

The loss computation is performed in the `train_step` function through the `loss_fn` closure, which is passed to JAX's automatic differentiation system to compute gradients.

## Configuration Parameters

Key configuration parameters that control the loss functions:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data_loss_type` | Type of data loss (`mse`, `charb`, `rawnerf`, `robustnerf`) | `mse` |
| `data_loss_mult` | Weight for data loss (fine level) | 1.0 |
| `data_coarse_loss_mult` | Weight for data loss (coarse levels) | 0.1 |
| `interlevel_loss_mult` | Weight for interlevel loss | 0.0 |
| `distortion_loss_mult` | Weight for distortion loss | 0.01 |
| `orientation_loss_mult` | Weight for orientation loss (fine level) | 0.0 |
| `orientation_coarse_loss_mult` | Weight for orientation loss (coarse levels) | 0.0 |
| `predicted_normal_loss_mult` | Weight for predicted normal loss (fine level) | 0.0 |
| `predicted_normal_coarse_loss_mult` | Weight for predicted normal loss (coarse levels) | 0.0 |
| `charb_padding` | Padding value for Charbonnier loss | 0.001 |
| `enable_robustnerf_loss` | Whether to use RobustNeRF masking | False |
| `robustnerf_inlier_quantile` | Quantile threshold for inlier detection | 0.95 |

Sources: [internal/train_utils.py:72-312](), [internal/robustnerf.py:8-86]()

---

