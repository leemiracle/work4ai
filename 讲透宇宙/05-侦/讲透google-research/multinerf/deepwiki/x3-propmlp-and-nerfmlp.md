<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · extra page PropMLP and NerfMLP · fetched 2026-11-24 -->

# PropMLP and NerfMLP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/360.gin](configs/360.gin)
- [configs/blender_256.gin](configs/blender_256.gin)
- [internal/train_utils.py](internal/train_utils.py)

</details>



## Purpose and Overview

This document provides a technical deep-dive into the two main Multi-Layer Perceptrons (MLPs) that form the backbone of the neural radiance field (NeRF) model in MultiNeRF: the PropMLP and NerfMLP. These networks work together in a hierarchical sampling architecture to efficiently render novel views from trained neural representations.

PropMLP serves as the proposal network for coarse density estimation, while NerfMLP handles the fine-grained color and density prediction. Understanding these components is essential for comprehending the overall model architecture discussed in [Model Architecture](#3.2).

## Two-Stage Architecture Overview

The MultiNeRF model uses a hierarchical two-stage approach to efficiently render 3D scenes:

```mermaid
flowchart TD
    subgraph "Stage 1: Coarse Sampling"
        A["Ray Input"] --> B["Initial Point Sampling"]
        B --> C["PropMLP"]
        C --> D["Density Proposals"]
    end
    
    subgraph "Stage 2: Fine Sampling"
        D --> E["Importance Sampling"]
        E --> F["NerfMLP"]
        F --> G1["Density"] & G2["RGB Color"]
        G1 & G2 --> H["Volume Rendering"]
    end
    
    H --> I["Final Rendered Output"]
```

Sources: [internal/train_utils.py:272-280](). [configs/blender_256.gin:9-12]().

## PropMLP: The Proposal Network

PropMLP is a lightweight MLP that provides coarse density estimation to determine where along a ray the model should focus computation. Its primary role is to identify regions in space that are likely to contain visible content.

### Architecture and Properties

```mermaid
classDiagram
    class PropMLP {
        +net_depth: int
        +net_width: int
        +warp_fn: function
        +max_deg_point: int
        +basis_shape: string
        +basis_subdivisions: int
        +disable_rgb: bool
        +disable_density_normals: bool
        +forward(positions) output
    }
    
    PropMLP --> "Output" : produces
    
    class "Output" {
        +density: float[]
        +normals~optional~: vector[]
    }
```

Sources: [configs/360.gin:9-13](). [configs/blender_256.gin:13-18]().

### Key Characteristics

- **Lightweight Design**: Typically configured with a shallower network depth (usually 4) and narrower width (256 neurons) compared to NerfMLP
- **Density-Focused**: Usually has RGB output disabled (`disable_rgb = True`) as it only needs to predict density
- **Spatial Optimization**: Often uses coordinate warping functions (like `coord.contract`) to better handle unbounded scenes
- **Configurable Sampling**: Determines where the follow-up fine sampling stage should focus

### Typical Configuration

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| net_depth | 4 | Number of hidden layers |
| net_width | 256 | Neurons per hidden layer |
| disable_rgb | True | Disables color output (only density needed) |
| warp_fn | coord.contract | Coordinate transformation for unbounded scenes |
| max_deg_point | 16 | Maximum degree for positional encoding |

Sources: [configs/360.gin:9-13](). [configs/blender_256.gin:13-18]().

## NerfMLP: The Fine Detail Network

NerfMLP is a more comprehensive MLP that handles the detailed rendering of both density and color. It operates on a more focused set of sample points determined by the PropMLP output.

### Architecture and Properties

```mermaid
classDiagram
    class NerfMLP {
        +net_depth: int
        +net_width: int
        +warp_fn: function
        +max_deg_point: int
        +basis_shape: string
        +basis_subdivisions: int
        +disable_density_normals: bool
        +forward(positions, viewdirs) output
    }
    
    NerfMLP --> "Output" : produces
    
    class "Output" {
        +density: float[]
        +rgb: float[3][]
        +normals~optional~: vector[]
        +normals_pred~optional~: vector[]
    }
```

Sources: [configs/360.gin:15-18](). [configs/blender_256.gin:20-24]().

### Key Characteristics

- **Complex Architecture**: Deeper network (typically 8 layers) and wider (up to 1024 neurons per layer)
- **View-Dependent Effects**: Incorporates viewing direction to model view-dependent appearance effects
- **Complete Rendering**: Produces both density and RGB color output
- **Optional Normal Prediction**: Can generate surface normals for additional supervision or rendering effects

### Typical Configuration

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| net_depth | 8 | Number of hidden layers |
| net_width | 256-1024 | Neurons per hidden layer |
| disable_density_normals | True/False | Controls normal computation from density |
| warp_fn | coord.contract | Coordinate transformation for unbounded scenes |
| max_deg_point | 16 | Maximum degree for positional encoding |

Sources: [configs/360.gin:15-18](). [configs/blender_256.gin:20-24]().

## Interaction Between PropMLP and NerfMLP

The two networks operate in sequence during both training and inference:

```mermaid
sequenceDiagram
    participant Ray as "Ray Input"
    participant Sampler1 as "Initial Sampler"
    participant PropMLP as "PropMLP"
    participant Sampler2 as "Importance Sampler"
    participant NerfMLP as "NerfMLP"
    participant Renderer as "Volume Renderer"
    
    Ray->>Sampler1: Ray origin and direction
    Sampler1->>PropMLP: Sample points along ray
    PropMLP->>Sampler2: Density predictions
    Sampler2->>NerfMLP: Focused sample points
    NerfMLP->>Renderer: Density and RGB values
    Renderer->>Ray: Final pixel color
    
    Note over PropMLP,Sampler2: Interlevel loss connects these outputs
```

Sources: [internal/train_utils.py:139-150]().

### Data Flow and Optimization

1. **Initial Sampling**: Coarse samples are generated along each ray
2. **PropMLP Evaluation**: PropMLP predicts density at these sample points
3. **Importance Sampling**: Based on PropMLP's output, a new set of samples is generated focusing on high-density regions
4. **NerfMLP Evaluation**: NerfMLP predicts both density and color at these refined sample points
5. **Volume Rendering**: The outputs are combined via volume rendering to produce the final pixel color

### Training Connection: Interlevel Loss

A special "interlevel loss" connects the outputs of both MLPs during training, ensuring consistency between the coarse and fine representations:

```python
def interlevel_loss(ray_history, config):
  """Computes the interlevel loss defined in mip-NeRF 360."""
  # Stop the gradient from the interlevel loss onto the NeRF MLP.
  last_ray_results = ray_history[-1]  # NerfMLP results
  c = jax.lax.stop_gradient(last_ray_results['sdist'])
  w = jax.lax.stop_gradient(last_ray_results['weights'])
  loss_interlevel = 0.
  for ray_results in ray_history[:-1]:  # PropMLP results
    cp = ray_results['sdist']
    wp = ray_results['weights']
    loss_interlevel += jnp.mean(stepfun.lossfun_outer(c, w, cp, wp))
  return config.interlevel_loss_mult * loss_interlevel
```

Sources: [internal/train_utils.py:139-150]().

## Usage in Model Training

During training, both MLPs are optimized together through a combination of loss functions:

```mermaid
flowchart TD
    A["Input Batch"] --> B["Ray Generation"]
    B --> C["Model Forward Pass"]
    C --> D["PropMLP Output"] & E["NerfMLP Output"]
    
    D & E --> F1["Data Loss"]
    D & E --> F2["Interlevel Loss"]
    D & E --> F3["Distortion Loss"]
    D & E --> F4["Orientation Loss"]
    D & E --> F5["Normal Loss"]
    
    F1 & F2 & F3 & F4 & F5 --> G["Total Loss"]
    G --> H["Gradient Computation"]
    H --> I["Parameter Updates"]
```

Sources: [internal/train_utils.py:242-314]().

### Loss Function Components

1. **Data Loss**: Measures the difference between rendered and ground truth pixels
2. **Interlevel Loss**: Ensures consistency between PropMLP and NerfMLP outputs
3. **Distortion Loss**: Regularizes the spacing of samples to avoid clustering
4. **Orientation Loss** (optional): Ensures normals face toward the camera
5. **Predicted Normal Loss** (optional): Aligns predicted normals with geometric normals

Sources: [internal/train_utils.py:139-197]().

## Configuration and Tuning

The behavior and performance of PropMLP and NerfMLP can be fine-tuned through configuration parameters:

### Common Configuration Patterns

| Scene Type | PropMLP Settings | NerfMLP Settings | Notes |
|------------|------------------|------------------|-------|
| Bounded (Blender) | Shallow (4×256), No RGB | Medium (8×256) | For contained scenes with controlled lighting |
| Unbounded (360°) | Shallow (4×256), No RGB, Coordinate contraction | Deep (8×1024), Coordinate contraction | For real-world, unbounded scenes |

Sources: [configs/360.gin:9-18](). [configs/blender_256.gin:13-24]().

### Performance Considerations

- **PropMLP Size**: Increasing the size of PropMLP can improve the accuracy of density proposals but with diminishing returns
- **NerfMLP Size**: The size of NerfMLP has a direct impact on the quality of rendered outputs but also increases memory usage and training time
- **Sampling Counts**: The number of samples for each network (`num_prop_samples` and `num_nerf_samples`) affects both quality and performance

Sources: [configs/blender_256.gin:9-12]().

## Conclusion

PropMLP and NerfMLP work together as a hierarchical system to efficiently model and render 3D scenes. The two-stage approach allows MultiNeRF to focus computational resources on the most relevant parts of the scene, resulting in higher quality renderings with reasonable computational requirements.

Understanding how these two networks interact is essential for effectively configuring, training, and debugging MultiNeRF models, as well as for extending the system with custom functionality.

---

