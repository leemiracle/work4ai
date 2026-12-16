<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · page 5 Diffusion Models · fetched 2026-11-24 -->

# Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_diffusion_cifar10d.py](configs/config_diffusion_cifar10d.py)
- [models/image_diffusion_model.py](models/image_diffusion_model.py)

</details>



## Overview

This document describes the diffusion model implementations in the Pix2Seq repository. Diffusion models are a class of generative models that learn to gradually denoise data from a random noise distribution. In this codebase, diffusion models are implemented for image generation tasks and are designed with a flexible architecture to support various model designs and training configurations.

The Pix2Seq repository provides two main types of diffusion models:
1. Image Diffusion Models - operating directly on image pixels
2. Image Token Diffusion Models - operating on tokenized image patches

Sources: [models/image_diffusion_model.py:30-260](), [models/image_diffusion_model.py:303-392]()

## Architecture Overview

The diffusion models in Pix2Seq follow the standard diffusion model paradigm with forward and reverse processes. The forward process gradually adds noise to the data, while the reverse process learns to denoise and recover the original data.

### Diffusion Process

```mermaid
flowchart LR
    subgraph "Forward Process (Training)"
        x0["x₀ (Original Image)"] -->|"Add Noise"| xt["xₜ (Noisy Image)"]
        n["Noise Sample"] -->|"Scheduler"| xt
        t["Time Step t"] -->|"Schedule"| xt
    end

    subgraph "Reverse Process (Inference)"
        xT["xₜ (Noisy Image)"] -->|"Denoise"| x0pred["x₀ (Predicted Image)"]
        trev["Time Step t"] -->|"Input"| Denoiser
        Denoiser -->|"Predict"| x0pred
        cond["Conditional Input (Optional)"] -->|"Guide"| Denoiser
    end

    x0 --> Train
    xt --> Train
    Train -->|"Update"| Denoiser["Denoiser Network"]
    Denoiser --> xT
```

Sources: [models/image_diffusion_model.py:198-233](), [models/image_diffusion_model.py:165-197]()

### Model Components

```mermaid
classDiagram
    class Model {
        +sample_shape
        +scheduler
        +denoiser
        +denoiser_ema
        +noise_denoise()
        +denoise()
        +sample()
        +compute_loss()
    }
    
    class ModelT {
        +images2tokens()
        +tokens2images()
    }
    
    class Scheduler {
        +add_noise()
        +generate()
    }
    
    class TransUNet {
        +call()
    }
    
    class ImageTapeDenoiser {
        +call()
    }
    
    class FITDenoiser {
        +call()
    }
    
    class Trainer {
        +compute_loss()
        +train_step()
    }
    
    Model <|-- ModelT : extends
    Model --> Scheduler : uses
    Model --> TransUNet : may use
    Model --> ImageTapeDenoiser : may use
    ModelT --> FITDenoiser : may use
    Model <-- Trainer : trains
```

Sources: [models/image_diffusion_model.py:30-247](), [models/image_diffusion_model.py:303-390](), [models/image_diffusion_model.py:262-301]()

## Image Diffusion Model

The standard image diffusion model (`image_diffusion_model`) operates directly on image pixels. It supports multiple denoiser network architectures, including TransUNet and Tape-based architectures.

### Key Features:

1. **Flexible Architectures**: Supports TransUNet and Tape-based denoiser architectures
2. **Prediction Types**: Can predict either the denoised image directly (`x`) or the added noise (`eps`)
3. **Conditional Generation**: Supports class-conditional and text-conditional generation
4. **Self-Conditioning**: Implements various self-conditioning strategies to improve sample quality
5. **EMA Parameter Updates**: Uses Exponential Moving Average of parameters for better sampling stability

### Model Initialization and Configuration

The model is initialized with a configuration object that specifies the dataset properties, architecture, and diffusion process parameters:

```python
# Example initialization
model = Model(config)  # Where config contains model and dataset specifications
```

Key configuration parameters include:
- `train_schedule`: Defines the noise schedule for the forward process
- `arch_name`: Architecture to use ('transunet' or 'tape')
- `conditional`: Type of conditioning ('class', 'text', or 'none')
- `pred_type`: What the model predicts ('x' for direct image prediction or 'eps' for noise prediction)
- `self_cond`: Self-conditioning strategy to use

Sources: [models/image_diffusion_model.py:30-111](), [configs/config_diffusion_cifar10d.py:26-37]()

## Image Token Diffusion Model

The image token diffusion model (`image_token_diffusion_model`) operates on tokenized patches of the image rather than directly on pixels. This approach is inspired by the success of Vision Transformers, which operate on image patches.

### Key Differences from Standard Diffusion Model:

1. **Tokenization**: Images are first tokenized into patches before processing
2. **Architecture**: Uses FIT (Feature Interaction Transformer) architecture
3. **Structured Representation**: Organizes image tokens into groups for more efficient processing
4. **Reconstruction**: Includes methods to convert between token and image representations

### Tokenization Process

```mermaid
flowchart LR
    img["Input Image"]
    -->|"images2tokens"| tokens["Image Tokens
    [num_groups, tokens_per_group, channels]"]
    
    tokens -->|"Processing"| processed["Processed Tokens"]
    
    processed -->|"tokens2images"| output["Output Image"]
    
    subgraph "Tokenization Details"
        direction TB
        original["Original Image
        [H, W, 3]"]
        -->|"Split"| subimages["Sub-images
        [sqrt(G), sqrt(G), h, w, 3]"]
        -->|"Patch"| patched["Patched Sub-images
        [sqrt(G), sqrt(G), h/p, w/p, p*p*3]"]
        -->|"Flatten"| flattened["Tokens
        [G, h*w/p², p²*3]"]
    end
```

Sources: [models/image_diffusion_model.py:303-392](), [models/image_diffusion_model.py:362-373]()

## Diffusion Process Implementation

The diffusion process consists of a forward process (adding noise) and a reverse process (denoising). The implementation in Pix2Seq handles both processes with careful attention to numerical stability and optimization.

### Forward Process (Noise Addition)

The `noise_denoise` method handles the forward diffusion process:

1. Scale the input images from [0,1] to [-scale,scale] range
2. Sample a timestep t (or use provided timestep)
3. Add noise according to the diffusion schedule
4. Apply self-conditioning if configured
5. Pass the noisy images through the denoiser
6. Compute predictions for the denoised image or noise

### Reverse Process (Sampling)

The `sample` method implements the reverse diffusion process:

1. Start with random noise (or partially noised image)
2. Iteratively denoise the image using the trained model
3. Apply self-conditioning to improve sample quality
4. Apply classifier guidance if conditional generation is used
5. Convert the final denoised samples to the appropriate range

Sources: [models/image_diffusion_model.py:165-197](), [models/image_diffusion_model.py:198-233]()

## Training and Evaluation

### Training Process

The `Trainer` class handles the training of diffusion models with the following key features:

1. **Loss Computation**: Supports different loss types based on the prediction type
2. **EMA Updates**: Updates an Exponential Moving Average of the model weights for stable sampling
3. **Conditional Training**: Handles class-conditional and text-conditional training
4. **Self-Conditioning**: Implements various self-conditioning strategies during training

```mermaid
flowchart TB
    input["Input Batch (images, labels)"]
    -->|"Scale to [-scale, scale]"| scaled
    
    scaled["Scaled Images"]
    -->|"Add Noise"| noised["Noised Images"]
    
    noised -->|"Self-Condition (optional)"| cond["Self-Conditioned Input"]
    
    cond -->|"Denoiser Network"| pred["Predictions"]
    
    pred -->|"Compute Loss"| loss["Diffusion Loss"]
    
    loss -->|"Backprop"| update["Update Parameters"]
    
    update -->|"EMA Update"| ema["Update EMA Parameters"]
```

Sources: [models/image_diffusion_model.py:262-301](), [models/image_diffusion_model.py:234-248]()

### Evaluation and Sampling

Evaluation is performed by sampling from the trained model and measuring the quality of the generated samples. The sampling process supports different algorithms:

1. **DDPM**: Denoising Diffusion Probabilistic Models - the original sampling method
2. **DDIM**: Denoising Diffusion Implicit Models - faster sampling with fewer steps

Key parameters for sampling include:
- `iterations`: Number of denoising steps (more steps = better quality but slower)
- `method`: Sampling algorithm to use ('ddpm' or 'ddim')
- `infer_schedule`: Schedule for the reverse process (e.g., 'cosine')
- `guidance`: Strength of classifier guidance for conditional generation

Sources: [models/image_diffusion_model.py:165-197](), [configs/config_diffusion_cifar10d.py:71-92]()

## Configuration System

Diffusion models in Pix2Seq are highly configurable through a comprehensive configuration system. The example configuration for CIFAR-10 demonstrates the key parameters that can be adjusted.

### Key Configuration Categories

| Category | Description | Example Parameters |
|----------|-------------|-------------------|
| Model Architecture | Defines the denoiser network | `arch_name`: 'transunet', 'tape', or 'fit' |
| Diffusion Process | Controls noise schedule and params | `train_schedule`, `total_time_steps`, `b_scale` |
| Network Structure | Defines network dimensions and depth | `dim`, `n_res_blocks`, `latent_dim` |
| Training | Controls training parameters | `self_cond`, `udrop`, `pred_type` |
| Sampling | Defines inference parameters | `sampler_name`, `infer_schedule`, `infer_iterations` |
| Conditioning | Controls conditional generation | `conditional`, `cond_dropout` |

### Example Configuration

The CIFAR-10 configuration demonstrates setting up a discrete diffusion model with the TransUNet architecture:

```python
# Key components of the CIFAR-10 configuration
model.name = 'image_discrete_diffusion_model'
model.b_scale = 1.0  # Scaling factor for image values
model.pred_type = 'x'  # Predict the denoised image directly
model.conditional = 'class'  # Class-conditional generation
```

Sources: [configs/config_diffusion_cifar10d.py:26-37](), [configs/config_diffusion_cifar10d.py:42-66]()

## Supported Architectures

The diffusion models in Pix2Seq support multiple denoiser architectures, each with different characteristics:

### TransUNet

A hybrid architecture combining Transformer and U-Net designs:
- Image is processed through a series of downsampling and upsampling blocks
- Transformer blocks at certain resolutions for global context
- Residual connections for stable training
- Configurable depth and width

### Tape (Image Tape Denoiser)

A Transformer-based architecture:
- Processes the image as a sequence of patches
- Uses a latent space with cross-attention to image features
- Supports time conditioning and self-conditioning
- Configurable attention mechanisms and layer depths

### FIT (Feature Interaction Transformer)

Used primarily for the token-based diffusion model:
- Processes groups of image tokens
- Uses cross-attention between tokens and latent variables
- Supports conditional generation
- Configurable attention mechanisms

Sources: [models/image_diffusion_model.py:44-73](), [models/image_diffusion_model.py:73-106](), [models/image_diffusion_model.py:324-351]()

## Conclusion

The diffusion models in Pix2Seq provide a flexible framework for image generation tasks. By supporting multiple architectures and configuration options, they can be adapted to various domains and requirements. The implementation includes both standard image diffusion and token-based diffusion approaches, enabling different trade-offs between quality and computational efficiency.

Key strengths of the implementation include:
1. Support for multiple architectures
2. Flexible conditioning mechanisms
3. Self-conditioning for improved sample quality
4. Comprehensive configuration system
5. EMA parameter updates for stable sampling

For information about specific configurations for diffusion models, refer to [Diffusion Model Configs](#4.2).

---

