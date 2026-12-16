<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page WGAN · fetched 2026-11-19 -->

# WGAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [implementations/wgan/wgan.py](implementations/wgan/wgan.py)

</details>



This document covers the Wasserstein GAN (WGAN) implementation in the PyTorch-GAN repository. WGAN is a variant of Generative Adversarial Networks that uses the Wasserstein distance as a loss function to improve training stability and quality of generated images. For information about WGAN with Gradient Penalty (an enhancement to WGAN), see [WGAN-GP](#4.1.3).

## 1. Introduction

Wasserstein GAN (WGAN) was introduced to address several training problems in original GANs, particularly mode collapse and training instability. The implementation in this repository applies WGAN to generate MNIST handwritten digits using a simple MLP-based architecture.

Key improvements of WGAN over traditional GANs:
- Provides a meaningful loss metric that correlates with image quality
- Improves training stability
- Reduces the need for careful architecture design and hyperparameter tuning
- Addresses the mode collapse problem

Sources: [implementations/wgan/wgan.py:1-168]()

## 2. Architecture Overview

WGAN maintains the same adversarial structure as traditional GANs but changes the loss function and training procedure significantly.

### WGAN Architecture Diagram

```mermaid
flowchart LR
    subgraph "Training Process"
        Z["Latent Vector z"]
        G["Generator"]
        D["Critic (Discriminator)"]
        RealData["Real Images"]
        WLoss["Wasserstein Loss"]
        Clip["Weight Clipping"]
        
        Z --> G
        G --> |"Fake Images"| D
        RealData --> D
        D --> WLoss
        WLoss --> |"Update"| D
        WLoss --> |"Update\n(every n_critic steps)"| G
        D --> Clip --> D
    end
```

Sources: [implementations/wgan/wgan.py:83-90](), [implementations/wgan/wgan.py:105-158]()

### Key Differences from Traditional GAN

```mermaid
flowchart LR
    subgraph "GAN vs WGAN"
        direction TB
        
        subgraph "Traditional GAN"
            G1["Generator"]
            D1["Discriminator"]
            L1["Binary Cross Entropy Loss"]
            A1["Sigmoid Activation"]
        end
        
        subgraph "WGAN"
            G2["Generator"]
            D2["Critic (no sigmoid)"]
            L2["Wasserstein Loss"]
            C2["Weight Clipping"]
            O2["RMSprop Optimizer"]
        end
    end
```

Sources: [implementations/wgan/wgan.py:65-80](), [implementations/wgan/wgan.py:105-106](), [implementations/wgan/wgan.py:134-141]()

## 3. Network Architecture

WGAN consists of two neural networks: a Generator and a Critic (Discriminator).

### Generator Architecture

```mermaid
flowchart TB
    z["Latent Vector (100)"] --> Linear1["Linear(100, 128)"]
    Linear1 --> LReLU1["LeakyReLU(0.2)"]
    LReLU1 --> Linear2["Linear(128, 256)"]
    Linear2 --> BN2["BatchNorm1d(256)"]
    BN2 --> LReLU2["LeakyReLU(0.2)"]
    LReLU2 --> Linear3["Linear(256, 512)"]
    Linear3 --> BN3["BatchNorm1d(512)"]
    BN3 --> LReLU3["LeakyReLU(0.2)"]
    LReLU3 --> Linear4["Linear(512, 1024)"]
    Linear4 --> BN4["BatchNorm1d(1024)"]
    BN4 --> LReLU4["LeakyReLU(0.2)"]
    LReLU4 --> Linear5["Linear(1024, 784)"]
    Linear5 --> Tanh["Tanh()"]
    Tanh --> Reshape["Reshape to (1, 28, 28)"]
```

Sources: [implementations/wgan/wgan.py:39-62]()

### Critic (Discriminator) Architecture

```mermaid
flowchart TB
    img["Input Image (1, 28, 28)"] --> Flatten["Flatten to (784)"]
    Flatten --> Linear1["Linear(784, 512)"]
    Linear1 --> LReLU1["LeakyReLU(0.2)"]
    LReLU1 --> Linear2["Linear(512, 256)"]
    Linear2 --> LReLU2["LeakyReLU(0.2)"]
    LReLU2 --> Linear3["Linear(256, 1)"]
    Linear3 --> Output["Raw Score (not sigmoid)"]
```

Sources: [implementations/wgan/wgan.py:65-80]()

## 4. Implementation Details

### 4.1 Key Components

| Component | Description |
|-----------|-------------|
| Generator | MLP with 4 hidden layers that transforms a random latent vector into an image |
| Critic (Discriminator) | MLP with 2 hidden layers that estimates Wasserstein distance between real and generated distributions |
| Weight Clipping | Enforces Lipschitz constraint on critic by clipping weights to `[-clip_value, clip_value]` |
| Optimizers | RMSprop optimizers for both networks (instead of Adam) |
| n_critic | Number of critic training iterations per generator update (default: 5) |

Sources: [implementations/wgan/wgan.py:39-80](), [implementations/wgan/wgan.py:105-106](), [implementations/wgan/wgan.py:140-141]()

### 4.2 Loss Functions

Unlike traditional GANs, WGAN uses a direct formulation of the Wasserstein distance:

#### Critic Loss
```
loss_D = -torch.mean(discriminator(real_imgs)) + torch.mean(discriminator(fake_imgs))
```

#### Generator Loss
```
loss_G = -torch.mean(discriminator(gen_imgs))
```

Note the negative signs and the absence of any log functions, which are typical in traditional GAN formulations.

Sources: [implementations/wgan/wgan.py:134](), [implementations/wgan/wgan.py:155]()

## 5. Training Process

```mermaid
sequenceDiagram
    participant G as Generator
    participant D as Critic
    participant W as Weight Clipper
    
    loop for each epoch
        loop for each batch
            D->>D: Zero gradients
            Note over G,D: Generate fake images
            G->>D: Forward fake images (detached)
            Note over D: Calculate Wasserstein loss
            D->>D: Backward pass
            D->>D: Update parameters
            D->>W: Clip weights to [-clip_value, clip_value]
            
            alt i % n_critic == 0
                G->>G: Zero gradients
                G->>G: Generate fake images
                G->>D: Forward fake images
                Note over G: Calculate generator loss
                G->>G: Backward pass
                G->>G: Update parameters
            end
        end
    end
```

The training process in WGAN has several key differences from traditional GANs:

1. The critic (discriminator) is trained more frequently than the generator (controlled by `n_critic` parameter, default is 5).
2. Weight clipping is applied after each critic update to enforce the Lipschitz constraint.
3. Both networks use RMSprop optimizers with a relatively low learning rate (0.00005).
4. The loss functions are formulated to approximate the Wasserstein distance.

Sources: [implementations/wgan/wgan.py:114-167]()

## 6. Hyperparameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| n_epochs | 200 | Number of training epochs |
| batch_size | 64 | Batch size for training |
| lr | 0.00005 | Learning rate for both networks |
| latent_dim | 100 | Dimension of latent space |
| n_critic | 5 | Number of critic updates per generator update |
| clip_value | 0.01 | Weight clipping value for critic |

Sources: [implementations/wgan/wgan.py:20-30]()

## 7. Usage

To run the WGAN implementation with default parameters:

```bash
python implementations/wgan/wgan.py
```

To customize parameters:

```bash
python implementations/wgan/wgan.py --n_epochs 500 --batch_size 128 --clip_value 0.02
```

Generated images are saved in the `images` directory at regular intervals (controlled by the `sample_interval` parameter).

Sources: [implementations/wgan/wgan.py:18](), [implementations/wgan/wgan.py:165-166]()

## 8. Limitations

While WGAN offers significant improvements over the original GAN formulation, it still has some limitations:

1. Weight clipping is a relatively crude way to enforce the Lipschitz constraint and can lead to capacity underuse or exploding/vanishing gradients.
2. Training can be slower due to the increased number of critic updates per generator update.
3. The simple MLP architecture used in this implementation may not be optimal for complex image generation tasks.

For more advanced implementations addressing some of these issues, see [WGAN-GP](#4.1.3), which replaces weight clipping with a gradient penalty.

Sources: [implementations/wgan/wgan.py:139-141]()

---

