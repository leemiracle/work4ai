<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 9 Visualization · fetched 2026-11-24 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/visualize/visualize_model.py](disentanglement_lib/visualize/visualize_model.py)

</details>



## Purpose and Scope

This document covers the visualization capabilities within DisentanglementLib, which are designed to help researchers interpret and understand learned disentangled representations. The visualization module provides tools to examine model outputs, latent space structures, and causal relationships between latent variables and ground truth factors.

For information about evaluating disentangled representations using metrics, see [Evaluation](#8).

## Visualization System Overview

The visualization system in DisentanglementLib offers several types of visualizations that help examine different aspects of trained models. The system takes a trained model and generates a comprehensive set of visualizations that are saved to a specified output directory.

```mermaid
flowchart TD
    subgraph "Visualization System"
        direction LR
        visualize_fn["visualize()"]
        model_viz["Model Visualization"]
        irs_viz["IRS Visualization"]

        visualize_fn --> reconstructions["Reconstructions"]
        visualize_fn --> samples["Random Samples"]
        visualize_fn --> traversals["Latent Traversals"]
        visualize_fn --> animations["Animated Traversals"]
        visualize_fn --> interv_effects["Interventional Effects"]
        
        interv_effects --> irs_viz
        reconstructions --> model_viz
        samples --> model_viz
        traversals --> model_viz
        animations --> model_viz
    end

    trained_model["Trained Model\n(TFHub Module)"]
    dataset["Ground Truth Dataset"]
    output_files["Visualization Files\n(Images & GIFs)"]

    trained_model --> visualize_fn
    dataset --> visualize_fn
    visualize_fn --> output_files
```

Sources: [disentanglement_lib/visualize/visualize_model.py:35-208]()

## Core Functions and Usage

The central function of the visualization system is `visualize()`, which takes a trained model and generates a set of visualizations. This function is typically called via the command-line tool `dlib_visualize_model`.

```mermaid
classDiagram
    class "visualize()" {
        +model_dir: path to trained model
        +output_dir: path to save visualizations
        +overwrite: bool to overwrite existing output
        +num_animations: number of animations to create
        +num_frames: frames per animation
        +fps: animation frame rate
        +num_points_irs: points for IRS visualization
    }

    class "latent_traversal_1d_multi_dim()" {
        +generator_fn: function to generate images
        +latent_vector: base latent vector
        +dimensions: dimensions to modify
        +values: values to use for modifications
        +transpose: whether to transpose grid
    }

    "visualize()" --> "latent_traversal_1d_multi_dim()"
    "visualize()" --> "vis_all_interventional_effects()"
```

Sources: [disentanglement_lib/visualize/visualize_model.py:35-208](), [disentanglement_lib/visualize/visualize_model.py:211-286]()

## Types of Visualizations

DisentanglementLib provides several types of visualizations to help understand different aspects of disentangled representations.

### Reconstructions

Reconstructions show how well the model can represent the original data by displaying pairs of original and reconstructed images side by side.

The visualization module generates a grid of these paired images, which helps assess the quality of the representation and the model's ability to capture important features.

Sources: [disentanglement_lib/visualize/visualize_model.py:87-99]()

### Random Samples

Random samples demonstrate the generative capabilities of the model by sampling random points from the latent space and decoding them into observable data.

The module generates these samples by drawing random codes from a standard normal distribution and passing them through the decoder network.

Sources: [disentanglement_lib/visualize/visualize_model.py:102-116]()

### Latent Traversals

Latent traversals are one of the most important visualizations for understanding disentanglement. They show how varying one dimension of the latent representation affects the generated outputs while keeping all other dimensions fixed.

```mermaid
flowchart TD
    subgraph "Latent Traversal Generation"
        latent_vec["Base Latent Vector"]
        dimensions["Dimensions to Traverse"]
        values["Traversal Values"]
        
        latent_vec --> traverse["Traverse Each Dimension"]
        dimensions --> traverse
        values --> traverse
        
        traverse --> decoder["Apply Decoder"]
        decoder --> grid["Generate Image Grid"]
    end
    
    subgraph "Output Structure"
        direction LR
        dim1["Dimension 1"]
        dim2["Dimension 2"]
        dim3["..."]
        dim4["Dimension N"]
        
        val1["Value 1"] --> dim1 & dim2 & dim3 & dim4
        val2["Value 2"] --> dim1 & dim2 & dim3 & dim4
        val3["..."] --> dim1 & dim2 & dim3 & dim4
        val4["Value M"] --> dim1 & dim2 & dim3 & dim4
    end
```

For each latent dimension, the visualization system creates a grid showing how changing that dimension affects the generated image.

Sources: [disentanglement_lib/visualize/visualize_model.py:127-132](), [disentanglement_lib/visualize/visualize_model.py:211-286]()

### Animated Latent Traversals

Animated traversals provide a dynamic view of the latent space by creating GIFs that show continuous changes along each latent dimension. The system creates several types of animations:

1. **Standard Gaussian Cycle**: Cycles through quantiles of a standard normal distribution
2. **Fitted Gaussian Cycle**: Cycles through quantiles of a Gaussian fitted to the encoded data
3. **Fixed Interval Cycle**: Cycles through a fixed interval ([-2, 2])
4. **Confidence Interval Cycle**: Cycles through ±2 standard deviations of a fitted Gaussian
5. **Min-Max Interval Cycle**: Cycles through the minimum and maximum values of encoded data

Each animation type offers a different perspective on the latent space structure.

Sources: [disentanglement_lib/visualize/visualize_model.py:134-197]()

### Interventional Effects Visualization

The Interventional Robustness Score (IRS) visualization shows the causal relationships between ground truth factors and learned latent variables. This helps determine whether the model has truly disentangled the underlying generative factors.

The visualization displays how changes in each ground truth factor affect each latent dimension, creating a matrix of causal effects that can be interpreted to understand the model's disentanglement properties.

For more details on IRS visualization, see [IRS Visualization](#9.2).

Sources: [disentanglement_lib/visualize/visualize_model.py:199-205]()

## Integration with Other Components

The visualization system integrates with several other components of DisentanglementLib:

```mermaid
flowchart TD
    subgraph "Visualization System Integration"
        direction LR
        viz["visualize_model.py"]
        viz_util["visualize_util.py"]
        viz_irs["visualize_irs.py"]
        
        viz --> viz_util
        viz --> viz_irs
    end
    
    subgraph "DisentanglementLib Components"
        data["Ground Truth Data\n(named_data.py)"]
        results["Results Utilities\n(results.py)"]
        models["Trained Models\n(TFHub)"]
        gin["Gin Configuration"]
    end
    
    data --> viz
    results --> viz
    models --> viz
    gin --> viz
```

The visualization system:
- Uses ground truth data to generate images and compute interventional effects
- Loads trained models from TensorFlow Hub
- Reads configuration information from Gin config files
- Saves results using the results utility functions

Sources: [disentanglement_lib/visualize/visualize_model.py:22-32]()

## Practical Usage

To use the visualization system, you typically:

1. Train a model using `dlib_train`
2. Run `dlib_visualize_model` with the model directory as input
3. Examine the generated visualizations in the output directory

The output directory structure is organized as follows:

| Directory | Contents |
|-----------|----------|
| `reconstructions/` | Paired original and reconstructed images |
| `sampled/` | Randomly sampled images from the latent space |
| `traversals/` | Static latent traversals for each dimension |
| `animated_traversals/` | GIF animations of latent traversals |
| `interventional_effects/` | IRS visualizations showing causal effects |

This organization makes it easy to navigate and interpret the different aspects of the model's learned representations.

Sources: [disentanglement_lib/visualize/visualize_model.py:57-61](), [disentanglement_lib/visualize/visualize_model.py:95-205]()

## Configuration and Customization

The visualization system automatically detects the appropriate activation function (sigmoid or tanh) from the model's Gin configuration. This ensures that the visualizations correctly represent the model's output distribution.

You can customize the visualization process by adjusting parameters such as:
- Number of animations to create
- Number of frames per animation
- Frame rate (fps) for animations
- Number of points used for IRS visualization

These parameters can be specified when calling the `visualize()` function or through command-line arguments to `dlib_visualize_model`.

Sources: [disentanglement_lib/visualize/visualize_model.py:72-80](), [disentanglement_lib/visualize/visualize_model.py:35-51]()

---

