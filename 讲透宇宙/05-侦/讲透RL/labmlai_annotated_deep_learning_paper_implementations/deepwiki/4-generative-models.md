<!-- source: DeepWiki mcp.deepwiki.com · repo labmlai/annotated_deep_learning_paper_implementations · page 4 Generative Models · fetched 2026-11-13 -->

# Generative Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/diffusion/ddpm/experiment.html](docs/diffusion/ddpm/experiment.html)
- [docs/diffusion/ddpm/index.html](docs/diffusion/ddpm/index.html)
- [docs/diffusion/ddpm/readme.html](docs/diffusion/ddpm/readme.html)
- [docs/gan/index.html](docs/gan/index.html)
- [labml_nn/adaptive_computation/ponder_net/__init__.py](labml_nn/adaptive_computation/ponder_net/__init__.py)
- [labml_nn/capsule_networks/__init__.py](labml_nn/capsule_networks/__init__.py)
- [labml_nn/capsule_networks/mnist.py](labml_nn/capsule_networks/mnist.py)
- [labml_nn/diffusion/ddpm/__init__.py](labml_nn/diffusion/ddpm/__init__.py)
- [labml_nn/diffusion/ddpm/experiment.ipynb](labml_nn/diffusion/ddpm/experiment.ipynb)
- [labml_nn/diffusion/ddpm/experiment.py](labml_nn/diffusion/ddpm/experiment.py)
- [labml_nn/diffusion/ddpm/readme.md](labml_nn/diffusion/ddpm/readme.md)
- [labml_nn/experiments/cifar10.py](labml_nn/experiments/cifar10.py)
- [labml_nn/sketch_rnn/__init__.py](labml_nn/sketch_rnn/__init__.py)

</details>



## Introduction and Overview

This document covers the generative model implementations in the `labml_nn` repository, providing an overview of different approaches to generating new data that resembles training examples. Generative models learn the underlying distribution of data, enabling them to synthesize novel examples, unlike discriminative models that only learn boundaries between classes.

This repository implements four main types of generative models:

1. Diffusion Models - specifically Denoising Diffusion Probabilistic Models (DDPM)
2. Generative Adversarial Networks (GANs) - various architectures and improvements
3. SketchRNN - specialized for sketch drawing generation
4. Capsule Networks - a different approach to feature representation

For fine-tuning techniques, see [Fine-tuning Techniques](#3).

```mermaid
graph TD
    G["Generative Models"] --> D["Diffusion Models"]
    G --> GAN["Generative Adversarial Networks"]
    G --> S["SketchRNN"]
    G --> C["Capsule Networks"]
    
    D --> DDPM["DDPM - Denoising Diffusion\nProbabilistic Models"]
    
    GAN --> GAN1["Original GAN"]
    GAN --> GAN2["DCGAN"]
    GAN --> GAN3["CycleGAN"]
    GAN --> GAN4["Wasserstein GAN"]
    GAN --> GAN5["WGAN with Gradient Penalty"]
    GAN --> GAN6["StyleGAN 2"]
    
    S --> SEQ["Sequence-to-Sequence VAE\nfor Sketch Generation"]
    
    C --> CapsNet["Dynamic Routing\nBetween Capsules"]
```

Sources: [labml_nn/diffusion/ddpm/__init__.py](labml_nn/diffusion/ddpm/__init__.py), [docs/gan/index.html](docs/gan/index.html), [labml_nn/sketch_rnn/__init__.py](labml_nn/sketch_rnn/__init__.py), [labml_nn/capsule_networks/__init__.py](labml_nn/capsule_networks/__init__.py)

## Diffusion Models

Diffusion models are a class of generative models that work by gradually adding noise to data and then learning to reverse this process. The repository implements Denoising Diffusion Probabilistic Models (DDPM) based on the paper "Denoising Diffusion Probabilistic Models".

### DDPM Algorithm

The DDPM process involves:

1. **Forward Process**: Gradually adding noise to data over T timesteps
2. **Reverse Process**: Learning to predict and remove this noise to generate new samples
3. **Training**: Optimizing a noise prediction network using simplified loss

```mermaid
graph TD
    subgraph "DDPM Process"
        A["Data x₀"] -->|"Forward Process\nq(xₜ|x₀)"| B["Noisy Data xₜ"]
        B --> C["UNet Model\nε_θ(xₜ,t)"]
        C --> D["Noise Prediction"]
        E["Random Noise xT"] -->|"Sampling Process\np_sample"| F["Generated Sample x₀"]
    end
    
    subgraph "Code Implementation"
        DD["DenoiseDiffusion Class"] --> QS["q_sample()\nAdd noise to data"]
        DD --> PS["p_sample()\nRemove noise step"]
        DD --> LS["loss()\nTrain noise predictor"]
        UN["UNet Class"] --> TM["Time Embedding"]
        UN --> DN["Down/Up Sampling"]
        UN --> AT["Attention Blocks"]
    end
```

Sources: [labml_nn/diffusion/ddpm/__init__.py:172-287](labml_nn/diffusion/ddpm/__init__.py), [labml_nn/diffusion/ddpm/experiment.py:34-159](labml_nn/diffusion/ddpm/experiment.py)

### Key Components

The DDPM implementation consists of:

1. **DenoiseDiffusion Class** - Core algorithm managing forward and reverse processes
   - `q_xt_x0()` - Gets distribution of noisy data at time t
   - `q_sample()` - Samples noisy data by adding noise
   - `p_sample()` - Samples from the reverse process by predicting noise
   - `loss()` - Calculates the simplified loss for training

2. **UNet Model** - Neural network architecture for noise prediction
   - Time embedding to condition on diffusion step
   - Down/up sampling path with residual connections
   - Self-attention layers at specific resolutions

3. **Training Configuration**
   - Support for MNIST and CelebA datasets
   - Configurable hyperparameters like number of steps, learning rate
   - Visualization of generated samples during training

Sources: [labml_nn/diffusion/ddpm/__init__.py:172-287](labml_nn/diffusion/ddpm/__init__.py), [labml_nn/diffusion/ddpm/experiment.py:80-156](labml_nn/diffusion/ddpm/experiment.py)

## Generative Adversarial Networks (GANs)

The repository implements several GAN variants, each improving on the original adversarial training approach.

### GAN Architecture

GANs consist of two competing networks:
1. **Generator** - Creates fake samples from random noise
2. **Discriminator** - Attempts to distinguish real from fake samples

These networks train in an adversarial process where the generator improves at creating realistic samples as the discriminator improves at detection.

```mermaid
graph TD
    subgraph "GAN Training Process"
        A["Random Noise z"] --> B["Generator G(z)"]
        B --> C["Generated Samples"]
        C --> D["Discriminator D"]
        E["Real Samples"] --> D
        D --> F["Real/Fake Classification"]
        F -->|"Generator Loss"| B
        F -->|"Discriminator Loss"| D
    end
    
    subgraph "GAN Variants"
        OR["Original GAN"] --> FC["Fully Connected Nets"]
        DC["DCGAN"] --> CV["Convolutional Architecture"]
        CY["CycleGAN"] --> CYC["Cycle Consistency"]
        WG["Wasserstein GAN"] --> WD["Wasserstein Distance"]
        GP["WGAN-GP"] --> GRP["Gradient Penalty"]
        ST["StyleGAN2"] --> STY["Style-based Generator"]
    end
```

Sources: [docs/gan/index.html:74-79](docs/gan/index.html)

### Implemented GAN Variants

The repository includes these GAN architectures:

1. **Original GAN** - The foundational implementation with MLPs
2. **DCGAN** - Uses convolutional networks for better image generation
3. **CycleGAN** - For unpaired image-to-image translation with cycle consistency
4. **Wasserstein GAN** - Uses Wasserstein distance for more stable training
5. **WGAN with Gradient Penalty** - Improves WGAN with gradient penalty
6. **StyleGAN 2** - High-resolution image generation with style-based generator

Each implementation includes detailed annotations explaining the architecture and training methods.

Sources: [docs/gan/index.html:74-79](docs/gan/index.html)

## SketchRNN

SketchRNN is an implementation of the paper "A Neural Representation of Sketch Drawings". It's a sequence-to-sequence variational autoencoder that learns to generate sketch drawings by predicting a series of strokes.

### Architecture

The model consists of:
1. **Encoder** - Bidirectional LSTM processing input strokes
2. **Latent Space** - VAE sampling to create the latent representation
3. **Decoder** - LSTM decoder predicting strokes as mixture of bivariate Gaussians

```mermaid
graph TD
    subgraph "SketchRNN Architecture"
        A["Input Sketch\n(sequence of strokes)"] --> B["EncoderRNN\n(BiLSTM)"]
        B --> C["Latent Vector z\n(VAE sampling)"]
        C --> D["DecoderRNN\n(LSTM)"]
        D --> E["BivariateGaussianMixture"]
        E --> F["Generated Strokes"]
    end
    
    subgraph "Code Implementation"
        SD["StrokesDataset\nClass"] --> DP["Data Preprocessing"]
        ER["EncoderRNN"] --> LV["z, mu, sigma_hat\nLatent Variables"]
        DR["DecoderRNN"] --> BGM["BivariateGaussianMixture"]
        BGM --> QD["q Distribution\n(pen state)"]
        BGM --> GMD["Gaussian Mixture\n(coordinates)"]
        RL["ReconstructionLoss"] --> TL["Total Loss"]
        KL["KLDivLoss"] --> TL
    end
```

Sources: [labml_nn/sketch_rnn/__init__.py:50-126](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:197-238](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:241-307](labml_nn/sketch_rnn/__init__.py)

### Implementation Details

The SketchRNN implementation includes:

1. **StrokesDataset** - Loads and preprocesses stroke-based drawings
   - Handles sequence data of form (Δx, Δy, pen_state)
   - Scales and normalizes stroke data

2. **EncoderRNN** - Processes input strokes
   - Bidirectional LSTM encoder
   - Produces mean (μ) and log variance (σ̂) for latent space

3. **DecoderRNN** - Generates new strokes
   - LSTM decoder conditioned on latent vector z
   - Outputs mixture of Gaussian distributions for stroke coordinates
   - Predicts pen state probabilities (pen down, pen up, end-of-sequence)

4. **BivariateGaussianMixture** - Models stroke coordinates
   - Mixture of bivariate Gaussian distributions
   - Temperature adjustment for sampling

5. **Loss Functions**
   - Reconstruction loss for stroke coordinates and pen states
   - KL divergence loss for latent space regularization

6. **Sampler** - Generates new sketches from the model

Sources: [labml_nn/sketch_rnn/__init__.py:50-126](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:129-178](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:197-307](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:312-361](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:370-455](labml_nn/sketch_rnn/__init__.py)

## Capsule Networks

Capsule Networks represent a different approach to feature representation, using vectors of neurons (capsules) instead of scalar neurons. While not strictly generative in the traditional sense, they include a reconstruction network that acts as a regularizer.

### Architecture

The Capsule Network implementation includes:

1. **Squash Function** - Non-linear activation that preserves vector direction
2. **Router** - Dynamic routing algorithm between capsule layers
3. **MarginLoss** - Loss function for classification with capsules
4. **Reconstruction Network** - Decoder to reconstruct input from capsule outputs

```mermaid
graph TD
    subgraph "Capsule Network Architecture"
        A["Input Image"] --> B["Convolutional Layer"]
        B --> C["Primary Capsules"]
        C --> D["Router\n(Dynamic Routing)"]
        D --> E["Digit Capsules"]
        E --> F["Length Calculation"]
        F --> G["Classification"]
        
        E --> H["Reconstruction Network"]
        H --> I["Reconstructed Image"]
    end
    
    subgraph "Code Implementation"
        SQ["Squash Class"] --> VA["Vector Activation"]
        RT["Router Class"] --> DR["Dynamic Routing Algorithm"]
        RT --> WM["Weight Matrix W_ij"]
        ML["MarginLoss"] --> PL["Positive/Negative Terms"]
        MN["MNISTCapsuleNetworkModel"] --> CN["Conv1 (9×9)"]
        MN --> PC["Primary Capsules"]
        MN --> DC["Digit Capsules"]
        MN --> RN["Reconstruction Network"]
    end
```

Sources: [labml_nn/capsule_networks/__init__.py:39-71](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/__init__.py:73-134](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/__init__.py:136-186](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/mnist.py:29-97](labml_nn/capsule_networks/mnist.py)

### Key Components

1. **Squash Function** - Normalizes vector length while preserving direction
   ```
   v_j = (||s_j||² / (1 + ||s_j||²)) * (s_j / ||s_j||)
   ```

2. **Router** - Implements dynamic routing between capsules:
   - Calculates initial predictions û_j|i = W_ij u_i
   - Iteratively updates coupling coefficients c_ij
   - Computes weighted sum s_j = Σ_i c_ij û_j|i
   - Applies squash function to get v_j

3. **MarginLoss** - Classification loss function:
   ```
   L_k = T_k max(0, m⁺ - ||v_k||)² + λ(1-T_k)max(0, ||v_k|| - m⁻)²
   ```

4. **MNIST Model** - Complete implementation for MNIST digit classification:
   - Convolutional layer to extract initial features
   - Primary capsules created from convolutional features
   - Digit capsules connected via dynamic routing
   - Reconstruction network for regularization

Sources: [labml_nn/capsule_networks/__init__.py:39-71](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/__init__.py:73-134](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/__init__.py:136-186](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/mnist.py:29-97](labml_nn/capsule_networks/mnist.py)

## Training Infrastructure

Each generative model implementation is supported by the repository's training infrastructure, which includes:

1. **Configs Classes** - Configuration management for experiments
   - Hyperparameter settings
   - Dataset loading and preprocessing
   - Model initialization
   - Training loop management

2. **Loss Functions** - Model-specific loss functions
   - Reconstruction losses
   - KL divergence losses
   - Adversarial losses

3. **Visualization** - Tools to visualize generated samples
   - Image generation during training
   - Sample plotting and visualization
   - Interpolation in latent space

4. **Experiment Tracking** - Integration with labml for experiment tracking
   - Loss tracking
   - Sample visualization
   - Model checkpointing

```mermaid
graph TD
    subgraph "Training Infrastructure"
        A["Configs Classes"] --> B["Model Initialization"]
        A --> C["Dataset Loading"]
        A --> D["Training Loop"]
        
        E["Loss Functions"] --> F["Optimization"]
        F --> D
        
        D --> G["Visualization"]
        D --> H["Checkpoint Saving"]
        D --> I["Metric Tracking"]
    end
```

Sources: [labml_nn/sketch_rnn/__init__.py:458-611](labml_nn/sketch_rnn/__init__.py), [labml_nn/diffusion/ddpm/experiment.py:34-159](labml_nn/diffusion/ddpm/experiment.py), [labml_nn/capsule_networks/mnist.py:100-159](labml_nn/capsule_networks/mnist.py)

## Summary

The generative models in this repository represent a diverse set of approaches to data generation:

- **Diffusion Models (DDPM)** - Progressive denoising approach
- **GANs** - Adversarial training between generator and discriminator
- **SketchRNN** - Sequence-based VAE for sketch generation
- **Capsule Networks** - Alternative neural architecture with reconstruction capability

Each implementation provides detailed annotations explaining the theory, architecture, and training process, making them valuable resources for understanding and extending generative models.

---

