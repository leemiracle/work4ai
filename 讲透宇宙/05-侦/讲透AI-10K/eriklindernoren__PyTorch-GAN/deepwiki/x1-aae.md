<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page AAE · fetched 2026-11-19 -->

# AAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [implementations/aae/aae.py](implementations/aae/aae.py)

</details>



## Purpose and Scope

This document describes the Adversarial Autoencoder (AAE) implementation in the PyTorch-GAN repository. AAE combines elements of autoencoders with adversarial training to create a generative model that can both reconstruct input data and generate new samples from a learned latent space distribution. This page covers the architecture, implementation details, and training process of the AAE in the codebase.

For information about other basic image generation GANs, see [Image Generation GANs](#4.1).

## Overview of Adversarial Autoencoders

Adversarial Autoencoders are a type of generative model that combine traditional autoencoders with adversarial training. They consist of an encoder that maps input data to a latent representation, a decoder that reconstructs the input from the latent representation, and a discriminator that ensures the latent space follows a specific (typically Gaussian) distribution.

```mermaid
flowchart LR
    subgraph "Adversarial Autoencoder"
        A["Input Image"] --> B["Encoder"]
        B --> C["Latent Code z"]
        C --> D["Decoder"]
        D --> E["Reconstructed Image"]
        
        C --> F["Discriminator"]
        G["Random Noise z~N(0,1)"] --> F
    end
```

Sources: [implementations/aae/aae.py:46-105]()

## Architecture Components

The AAE implementation consists of three main neural network components:

### 1. Encoder

The encoder transforms input images into a latent code representation. It includes:
- Fully connected layers with LeakyReLU activations and BatchNorm
- Separate output layers for mean (μ) and log-variance (logvar) of the latent distribution
- Reparameterization trick to enable backpropagation through the sampling process

```mermaid
flowchart LR
    A["Input Image"] --> B["Flatten"]
    B --> C["Linear(input_size, 512)"]
    C --> D["LeakyReLU(0.2)"]
    D --> E["Linear(512, 512)"]
    E --> F["BatchNorm1d(512)"]
    F --> G["LeakyReLU(0.2)"]
    G --> H1["Linear(512, latent_dim) - μ"]
    G --> H2["Linear(512, latent_dim) - logvar"]
    H1 --> I["Reparameterization"]
    H2 --> I
    I --> J["Latent code z"]
```

Sources: [implementations/aae/aae.py:46-67](), [implementations/aae/aae.py:39-43]()

### 2. Decoder

The decoder reconstructs input images from the latent code:
- Fully connected layers with LeakyReLU activations and BatchNorm
- Tanh activation in the output layer to produce normalized pixel values

```mermaid
flowchart LR
    A["Latent code z"] --> B["Linear(latent_dim, 512)"]
    B --> C["LeakyReLU(0.2)"]
    C --> D["Linear(512, 512)"]
    D --> E["BatchNorm1d(512)"]
    E --> F["LeakyReLU(0.2)"]
    F --> G["Linear(512, output_size)"]
    G --> H["Tanh()"]
    H --> I["Reshape to image dimensions"]
    I --> J["Reconstructed Image"]
```

Sources: [implementations/aae/aae.py:70-87]()

### 3. Discriminator

The discriminator differentiates between latent codes produced by the encoder and randomly sampled latent codes from a prior distribution (typically Gaussian):
- Fully connected layers with LeakyReLU activations
- Sigmoid activation in the output layer to produce a probability

```mermaid
flowchart LR
    A["Latent code z"] --> B["Linear(latent_dim, 512)"]
    B --> C["LeakyReLU(0.2)"]
    C --> D["Linear(512, 256)"]
    D --> E["LeakyReLU(0.2)"]
    E --> F["Linear(256, 1)"]
    F --> G["Sigmoid()"]
    G --> H["Validity (0-1)"]
```

Sources: [implementations/aae/aae.py:90-105]()

## Loss Functions and Training Process

The AAE implementation uses two primary loss functions:

1. **Pixelwise Loss (L1)**: Measures reconstruction quality by comparing original and reconstructed images
2. **Adversarial Loss (BCE)**: Ensures the latent space distribution matches the target distribution

### Training Flow

The training process alternates between training the generator (encoder + decoder) and the discriminator:

```mermaid
flowchart TD
    A["Input Images"] --> B["Encoder"]
    B --> C["Encoded Latent Vectors"]
    C --> D["Decoder"]
    C --> E["Discriminator"]
    
    D --> F["Reconstructed Images"]
    A --> G["Pixelwise Loss"]
    F --> G
    
    E --> H["Adversarial Loss (Real)"]
    
    I["Random Noise z~N(0,1)"] --> J["Discriminator"]
    J --> K["Adversarial Loss (Fake)"]
    
    subgraph "Generator Update"
        G --> L1["Generator Loss = 0.999 * Pixelwise Loss + 0.001 * Adversarial Loss"]
        H --> L1
    end
    
    subgraph "Discriminator Update"
        K --> L2["Discriminator Loss = 0.5 * (Real Loss + Fake Loss)"]
        H --> L2
    end
```

Sources: [implementations/aae/aae.py:108-111](), [implementations/aae/aae.py:170-202]()

## Implementation Details

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| latent_dim | 10 | Dimensionality of the latent code |
| img_size | 32 | Size of each image dimension |
| lr | 0.0002 | Learning rate for Adam optimizer |
| b1 | 0.5 | Adam beta1 parameter |
| b2 | 0.999 | Adam beta2 parameter |
| batch_size | 64 | Number of samples per batch |
| n_epochs | 200 | Number of training epochs |
| sample_interval | 400 | Interval between image sampling |

Sources: [implementations/aae/aae.py:20-30]()

### Optimizers

The implementation uses separate Adam optimizers for the generator (encoder + decoder) and discriminator networks:

```python
optimizer_G = torch.optim.Adam(
    itertools.chain(encoder.parameters(), decoder.parameters()), 
    lr=opt.lr, betas=(opt.b1, opt.b2)
)
optimizer_D = torch.optim.Adam(
    discriminator.parameters(), 
    lr=opt.lr, betas=(opt.b1, opt.b2)
)
```

Sources: [implementations/aae/aae.py:139-143]()

### Loss Balancing

A key implementation detail is the weighting of the loss components for the generator:

```python
g_loss = 0.001 * adversarial_loss(discriminator(encoded_imgs), valid) + 
         0.999 * pixelwise_loss(decoded_imgs, real_imgs)
```

This heavily weights reconstruction quality (99.9%) over the adversarial component (0.1%), ensuring that image reconstruction remains the primary objective while still regularizing the latent space distribution.

Sources: [implementations/aae/aae.py:180-182]()

## Sample Generation

The implementation includes functionality to generate new images by sampling from the latent space distribution and running the samples through the decoder:

```mermaid
flowchart LR
    A["Random Noise z~N(0,1)"] --> B["Decoder"]
    B --> C["Generated Images"]
    C --> D["Save Images"]
```

This is implemented in the `sample_image` function, which is called at regular intervals during training to visualize the model's progress.

Sources: [implementations/aae/aae.py:148-153](), [implementations/aae/aae.py:209-211]()

## Training Loop

The training loop processes batches of MNIST images and performs the following steps for each batch:

1. Generate adversarial ground truths (real=1, fake=0)
2. Process the input images through the encoder and decoder
3. Calculate generator loss (weighted sum of reconstruction and adversarial losses)
4. Update generator parameters (encoder + decoder)
5. Sample random noise vectors from the target distribution
6. Calculate discriminator loss for real (random) and fake (encoded) latent vectors
7. Update discriminator parameters
8. Periodically generate and save sample images

Sources: [implementations/aae/aae.py:160-211]()

## Practical Applications

The AAE implementation can be used for:

1. **Image generation**: Sampling from the latent space to generate new images
2. **Representation learning**: Learning meaningful latent embeddings of input data
3. **Distribution transformation**: Transforming one data distribution into another
4. **Semi-supervised learning**: Using the learned embeddings for downstream tasks

The current implementation uses MNIST as the dataset, but the architecture can be adapted for other image datasets by modifying the network dimensions and hyperparameters.

---

