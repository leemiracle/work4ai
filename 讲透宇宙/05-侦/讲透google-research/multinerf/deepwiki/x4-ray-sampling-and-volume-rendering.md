<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · extra page Ray Sampling and Volume Rendering · fetched 2026-11-24 -->

# Ray Sampling and Volume Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/train_utils.py](internal/train_utils.py)
- [tests/stepfun_test.py](tests/stepfun_test.py)

</details>



This page documents how ray sampling and volume rendering are implemented in the MultiNeRF codebase. These processes are central to the NeRF rendering pipeline, transforming 3D point predictions into rendered 2D images. For information about the MLPs that predict densities and colors at these sample points, see [PropMLP and NerfMLP](#3.2.1).

## 1. Overview

Ray sampling refers to the process of selecting points along rays cast from a camera, while volume rendering is the technique used to accumulate density and color predictions along these rays into final pixel values. MultiNeRF implements a hierarchical sampling approach with two stages:

1. **Coarse sampling**: Generate initial sample points and density proposals
2. **Fine sampling**: Use importance sampling to focus computation where content is likely present

```mermaid
flowchart LR
    A["Ray Casting"] --> B["Coarse Sampling"]
    B --> C["PropMLP"]
    C --> D["Density Proposals"]
    D --> E["Importance Sampling"]
    E --> F["Fine Sampling"]
    F --> G["NerfMLP"]
    G --> H["Density & Color Predictions"]
    H --> I["Volume Rendering"]
    I --> J["Rendered Pixel"]
```

Sources: [internal/train_utils.py:272-280](internal/train_utils.py:272-280)

## 2. Ray Sampling

### 2.1 Hierarchical Sampling Approach

MultiNeRF uses a two-stage hierarchical sampling strategy to efficiently allocate computation:

```mermaid
flowchart TD
    subgraph "Coarse Sampling Stage"
        A["Input Ray"] --> B["Uniform or Stratified Sampling"]
        B --> C["PropMLP"]
        C --> D["Density Weights"]
    end

    subgraph "Fine Sampling Stage"
        D --> E["Importance Sampling"]
        E --> F["Combined Sample Points"]
        F --> G["NerfMLP"]
    end

    style A fill:white,stroke:black
    style G fill:white,stroke:black
```

This hierarchical approach first identifies regions of interest along each ray, then focuses additional samples in those regions.

Sources: [internal/train_utils.py:139-150](internal/train_utils.py:139-150)

### 2.2 Sample Point Generation

Sample points along each ray are represented using:
- Sample positions (distances along the ray)
- Weights (importance of each sample) 

The `stepfun` module provides core functionality for manipulating these sample distributions:

```mermaid
classDiagram
    class Ray {
        origin
        direction
        viewdirs
    }
    
    class SamplePoints {
        t: distances along ray
        weights: importance of points
    }
    
    class StepFunction {
        sample(): Generate points
        resample(): Refine sampling
        importance_sampling()
    }
    
    Ray --> SamplePoints: "generates"
    StepFunction --> SamplePoints: "manipulates"
```

Sources: [tests/stepfun_test.py:201-225](tests/stepfun_test.py:201-225), [tests/stepfun_test.py:302-409](tests/stepfun_test.py:302-409)

### 2.3 Importance Sampling

After the PropMLP generates initial density predictions, importance sampling redistributes samples to focus on regions with high expected content. This is implemented through the `sample` and `sample_intervals` functions in the `stepfun` module:

```mermaid
flowchart LR
    A["Initial Samples"] --> B["Compute Weights"]
    B --> C["Build CDF"]
    C --> D["Inverse Transform Sampling"]
    D --> E["New Sample Points"]

    style A fill:white,stroke:black
    style E fill:white,stroke:black
```

The `sample` function in `stepfun` can generate samples using both deterministic and randomized approaches, with options for single or multiple jitter patterns.

Sources: [tests/stepfun_test.py:388-409](tests/stepfun_test.py:388-409), [tests/stepfun_test.py:442-473](tests/stepfun_test.py:442-473)

## 3. Volume Rendering

### 3.1 Rendering Equation

Volume rendering in MultiNeRF follows the classical volume rendering equation. For each ray, the rendered color is computed as a weighted sum of colors along the ray, where weights are determined by density values.

Mathematically:

```
Color(r) = ∑_i w_i × c_i
```

Where:
- `r` is the ray
- `w_i` is the weight for sample i (derived from density)
- `c_i` is the color at sample i

The weights `w_i` are computed using the formula:

```
w_i = T_i × (1 - exp(-σ_i × δ_i))
T_i = exp(-∑_{j<i} σ_j × δ_j)
```

Where:
- `σ_i` is the density at sample i
- `δ_i` is the distance between adjacent samples
- `T_i` is the accumulated transmittance

Sources: [internal/train_utils.py:272-280](internal/train_utils.py:272-280)

### 3.2 Alpha Compositing Implementation

The implementation uses alpha compositing to accumulate colors and densities along each ray:

```mermaid
flowchart TD
    A["Sample points with\ncolor and density"] --> B["Convert density to alpha"]
    B --> C["Compute transmittance"]
    C --> D["Calculate weights"]
    D --> E["Weighted sum of colors"]
    E --> F["Final pixel color"]
    
    style A fill:white,stroke:black
    style F fill:white,stroke:black
```

This rendering process is applied to each ray to produce the final rendered image.

Sources: [internal/train_utils.py:153-159](internal/train_utils.py:153-159)

## 4. Integration with Training

The ray sampling and volume rendering systems are tightly integrated with the training process. Several specialized loss functions ensure optimal sampling and rendering:

### 4.1 Interlevel Loss

The interlevel loss ensures consistency between the coarse and fine sampling levels:

```python
def interlevel_loss(ray_history, config):
  last_ray_results = ray_history[-1]
  c = jax.lax.stop_gradient(last_ray_results['sdist'])
  w = jax.lax.stop_gradient(last_ray_results['weights'])
  loss_interlevel = 0.
  for ray_results in ray_history[:-1]:
    cp = ray_results['sdist']
    wp = ray_results['weights']
    loss_interlevel += jnp.mean(stepfun.lossfun_outer(c, w, cp, wp))
  return config.interlevel_loss_mult * loss_interlevel
```

This loss encourages the coarse sampling level to focus on the same regions as the fine sampling level.

Sources: [internal/train_utils.py:139-150](internal/train_utils.py:139-150)

### 4.2 Distortion Loss

The distortion loss, a key contribution from mip-NeRF 360, improves sampling quality by penalizing non-uniform sample distributions:

```python
def distortion_loss(ray_history, config):
  last_ray_results = ray_history[-1]
  c = last_ray_results['sdist']
  w = last_ray_results['weights']
  loss = jnp.mean(stepfun.lossfun_distortion(c, w))
  return config.distortion_loss_mult * loss
```

This encourages more uniform sampling and reduces rendering artifacts.

Sources: [internal/train_utils.py:153-159](internal/train_utils.py:153-159), [tests/stepfun_test.py:201-225](tests/stepfun_test.py:201-225)

## 5. Ray Sample Manipulation

The `stepfun` module provides various utilities for manipulating ray samples, which are essential for the sampling and rendering operations:

### 5.1 Key Functions

| Function | Purpose |
|----------|---------|
| `sample` | Generate sample points from a given distribution |
| `resample` | Redistribute sample points along an interval |
| `searchsorted` | Find indices in a sorted array for query points |
| `query` | Evaluate a step function at arbitrary positions |
| `lossfun_distortion` | Compute distortion loss for regularization |
| `inner_outer` | Compute inner and outer measures between histograms |
| `weighted_percentile` | Calculate weighted percentiles of a distribution |

Sources: [tests/stepfun_test.py:54-147](tests/stepfun_test.py:54-147), [tests/stepfun_test.py:740-789](tests/stepfun_test.py:740-789)

### 5.2 Sample Efficiency Optimizations

MultiNeRF includes several optimizations to make ray sampling and volume rendering efficient:

```mermaid
flowchart LR
    A["Raw Sampled Points"] --> B["Sample Batching"]
    B --> C["GPU-accelerated Resampling"]
    C --> D["Importance Weights"]
    D --> E["Efficient Rendering"]

    style A fill:white,stroke:black
    style E fill:white,stroke:black
```

The code includes special handling for GPU and TPU processing with the `use_gpu_resampling` option.

Sources: [tests/stepfun_test.py:415-438](tests/stepfun_test.py:415-438)

## 6. Practical Considerations

### 6.1 Quality vs. Speed Tradeoffs

The number of sample points directly affects both rendering quality and computation time:

| Parameter | Effect on Quality | Effect on Speed |
|-----------|------------------|----------------|
| Number of coarse samples | Medium impact | Linear slowdown |
| Number of fine samples | High impact | Linear slowdown |
| Using randomized sampling | Reduces banding | Minimal impact |
| Single vs. multiple jitter | Affects noise pattern | Minimal impact |

Sources: [tests/stepfun_test.py:302-409](tests/stepfun_test.py:302-409)

### 6.2 Troubleshooting Rendering Issues

Common issues with ray sampling and volume rendering include:

1. **Floaters**: Isolated points in empty space, often fixed by adjusting distortion loss
2. **Missing thin structures**: May require more sample points
3. **Banding artifacts**: Can be reduced by using randomized sampling
4. **Blurry results**: May indicate insufficient sample resolution in important regions

These can typically be addressed by tuning sampling parameters and loss weights.

Sources: [internal/train_utils.py:153-159](internal/train_utils.py:153-159)

---

