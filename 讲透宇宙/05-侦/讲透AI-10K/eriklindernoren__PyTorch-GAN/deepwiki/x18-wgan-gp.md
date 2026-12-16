<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page WGAN-GP · fetched 2026-11-19 -->

# WGAN-GP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [implementations/bgan/bgan.py](implementations/bgan/bgan.py)
- [implementations/wgan_gp/wgan_gp.py](implementations/wgan_gp/wgan_gp.py)

</details>



## Purpose and Scope

This document details the implementation of Wasserstein GAN with Gradient Penalty (WGAN-GP) in the PyTorch-GAN repository. WGAN-GP is an improved variant of Wasserstein GAN that addresses training stability issues through gradient penalty regularization instead of weight clipping. This page covers the architecture, implementation details, and training process of WGAN-GP for unconditional image generation.

For information about the original WGAN implementation, see [WGAN](#4.1.2).

## Architecture Overview

WGAN-GP follows the standard GAN framework with specific modifications to the loss function and training process. It uses a generator to create synthetic images from random noise and a discriminator (critic) that estimates the Wasserstein distance between real and generated data distributions.

```mermaid
flowchart LR
    subgraph "Generator"
        z["Latent Vector z"] --> G["Generator Network"]
        G --> fake["Fake Images"]
    end

    subgraph "Discriminator/Critic"
        real["Real Images"] --> D["Discriminator Network"]
        fake --> D
        D --> W["Wasserstein Estimate"]
    end

    subgraph "Gradient Penalty"
        real --> IP["Interpolated Points"]
        fake --> IP
        IP --> D
        D --> GP["Gradient Penalty"]
    end
```

Sources: [implementations/wgan_gp/wgan_gp.py:42-83](), [implementations/wgan_gp/wgan_gp.py:119-138]()

## Key Components

### Generator

The generator transforms random noise vectors into synthetic images. It consists of a series of fully connected layers with batch normalization and LeakyReLU activations.

```mermaid
flowchart LR
    z["Latent Vector (100)"] --> l1["Linear (100→128)"]
    l1 --> lr1["LeakyReLU"]
    lr1 --> l2["Linear (128→256)"]
    l2 --> bn1["BatchNorm1d"]
    bn1 --> lr2["LeakyReLU"]
    lr2 --> l3["Linear (256→512)"]
    l3 --> bn2["BatchNorm1d"]
    bn2 --> lr3["LeakyReLU"]
    lr3 --> l4["Linear (512→1024)"]
    l4 --> bn3["BatchNorm1d"]
    bn3 --> lr4["LeakyReLU"]
    lr4 --> l5["Linear (1024→784)"]
    l5 --> tanh["Tanh Activation"]
    tanh --> reshape["Reshape to (1,28,28)"]
```

Sources: [implementations/wgan_gp/wgan_gp.py:42-65]()

### Discriminator (Critic)

In WGAN-GP, the discriminator acts as a critic that estimates the Wasserstein distance between real and generated distributions. It has several key differences from traditional GAN discriminators:

1. No sigmoid activation in the final layer
2. Outputs an unbounded scalar value instead of a probability
3. Optimized with gradient penalty to enforce Lipschitz constraint

```mermaid
flowchart LR
    img["Input Image (1,28,28)"] --> flat["Flatten (784)"]
    flat --> l1["Linear (784→512)"]
    l1 --> lr1["LeakyReLU"]
    lr1 --> l2["Linear (512→256)"]
    l2 --> lr2["LeakyReLU"]
    lr2 --> l3["Linear (256→1)"]
    l3 --> score["Unbounded Scalar"]
```

Sources: [implementations/wgan_gp/wgan_gp.py:68-83]()

### Gradient Penalty

The defining feature of WGAN-GP is the gradient penalty term that enforces the 1-Lipschitz constraint on the discriminator. This replaces the weight clipping approach used in the original WGAN.

```mermaid
flowchart TD
    subgraph "compute_gradient_penalty"
        r["Real Samples"] --> alpha["Random Weight α"]
        f["Fake Samples"] --> alpha
        alpha --> interp["Interpolated Samples"]
        interp --> d["Discriminator"]
        d --> grad["Compute Gradients"]
        grad --> norm["L2 Norm of Gradients"]
        norm --> penalty["(||∇D(x)||₂ - 1)²"]
    end
```

Sources: [implementations/wgan_gp/wgan_gp.py:119-138]()

## Implementation Details

### Gradient Penalty Calculation

The gradient penalty is calculated on randomly interpolated points between real and fake samples. The loss penalizes the norm of gradients for deviating from 1, enforcing the Lipschitz constraint.

```python
def compute_gradient_penalty(D, real_samples, fake_samples):
    """Calculates the gradient penalty loss for WGAN GP"""
    # Random weight term for interpolation between real and fake samples
    alpha = Tensor(np.random.random((real_samples.size(0), 1, 1, 1)))
    # Get random interpolation between real and fake samples
    interpolates = (alpha * real_samples + ((1 - alpha) * fake_samples)).requires_grad_(True)
    d_interpolates = D(interpolates)
    fake = Variable(Tensor(real_samples.shape[0], 1).fill_(1.0), requires_grad=False)
    # Get gradient w.r.t. interpolates
    gradients = autograd.grad(...)[0]
    gradients = gradients.view(gradients.size(0), -1)
    gradient_penalty = ((gradients.norm(2, dim=1) - 1) ** 2).mean()
    return gradient_penalty
```

Sources: [implementations/wgan_gp/wgan_gp.py:119-138]()

### Loss Functions

WGAN-GP uses a Wasserstein-based loss function with gradient penalty:

1. **Discriminator Loss**: 
   ```
   d_loss = -torch.mean(real_validity) + torch.mean(fake_validity) + lambda_gp * gradient_penalty
   ```

2. **Generator Loss**: 
   ```
   g_loss = -torch.mean(fake_validity)
   ```

The discriminator tries to maximize the difference between real and fake scores while minimizing the gradient penalty. The generator tries to maximize the discriminator's score for fake images.

Sources: [implementations/wgan_gp/wgan_gp.py:171](), [implementations/wgan_gp/wgan_gp.py:190]()

## Training Process

The WGAN-GP training follows a specific procedure different from standard GANs:

```mermaid
flowchart TD
    start["Start Training"] --> epoch["For each epoch"]
    epoch --> batch["For each batch"]
    
    subgraph "Discriminator Training"
        batch --> doptim["Optimizer D Zero Grad"]
        doptim --> noise1["Sample Noise z"]
        noise1 --> genimg1["Generate Fake Images"]
        genimg1 --> realval["Compute Real Validity"]
        realval --> fakeval["Compute Fake Validity"]
        fakeval --> gradpen["Compute Gradient Penalty"]
        gradpen --> dloss["Compute D Loss"]
        dloss --> dback["D Backward"]
        dback --> dstep["Optimizer D Step"]
    end
    
    subgraph "Generator Training (every n_critic steps)"
        dstep --> checkstep{"i % n_critic == 0?"}
        checkstep -->|"Yes"| goptim["Optimizer G Zero Grad"]
        goptim --> noise2["Sample Noise z"]
        noise2 --> genimg2["Generate Fake Images"]
        genimg2 --> fakeval2["Compute Fake Validity"]
        fakeval2 --> gloss["Compute G Loss"]
        gloss --> gback["G Backward"]
        gback --> gstep["Optimizer G Step"]
        gstep --> nextbatch["Next Batch"]
        checkstep -->|"No"| nextbatch
    end
    
    nextbatch --> endbatch{"End of Batches?"}
    endbatch -->|"No"| batch
    endbatch -->|"Yes"| endepoch{"End of Epochs?"}
    endepoch -->|"No"| epoch
    endepoch -->|"Yes"| end["End Training"]
```

Key training aspects include:

1. Training the discriminator more frequently than the generator (controlled by `n_critic` parameter)
2. Using the gradient penalty to enforce the Lipschitz constraint
3. No sigmoid activation or binary cross-entropy loss as in traditional GANs

Sources: [implementations/wgan_gp/wgan_gp.py:144-203]()

## Configuration Parameters

WGAN-GP implementation includes several configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| n_epochs | 200 | Number of training epochs |
| batch_size | 64 | Size of the batches |
| lr | 0.0002 | Learning rate for Adam optimizer |
| b1 | 0.5 | Beta1 parameter for Adam |
| b2 | 0.999 | Beta2 parameter for Adam |
| n_critic | 5 | Number of discriminator training steps per generator step |
| latent_dim | 100 | Dimensionality of the latent space |
| img_size | 28 | Size of each image dimension |
| channels | 1 | Number of image channels |
| lambda_gp | 10 | Weight for gradient penalty term |
| sample_interval | 400 | Interval between image samples |

Sources: [implementations/wgan_gp/wgan_gp.py:21-35](), [implementations/wgan_gp/wgan_gp.py:87]()

## Usage

The implementation uses the MNIST dataset by default. The training process generates sample images at regular intervals, saving them to the "images" directory.

```mermaid
flowchart LR
    subgraph "Data Pipeline"
        mnist["MNIST Dataset"] --> transform["Transforms\n- Resize\n- ToTensor\n- Normalize"]
        transform --> loader["DataLoader\n- batch_size: 64\n- shuffle: true"]
        loader --> train["Training Loop"]
    end
    
    subgraph "Output"
        train --> samples["Generated Samples\n(saved every sample_interval)"]
    end
```

Sources: [implementations/wgan_gp/wgan_gp.py:97-110](), [implementations/wgan_gp/wgan_gp.py:200-201]()

## Advantages of WGAN-GP

1. **Improved Stability**: Gradient penalty provides better stability than weight clipping in the original WGAN
2. **Better Gradient Flow**: Avoids issues with vanishing/exploding gradients
3. **Meaningful Loss Metric**: The Wasserstein distance provides a meaningful measure of training progress
4. **Better Quality**: Often produces higher quality samples with more diverse outputs

Sources: [implementations/wgan_gp/wgan_gp.py:119-138](), [implementations/wgan_gp/wgan_gp.py:171]()

---

