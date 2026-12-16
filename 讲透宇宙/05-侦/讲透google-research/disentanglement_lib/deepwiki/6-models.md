<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 6 Models · fetched 2026-11-24 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/methods/unsupervised/vae.py](disentanglement_lib/methods/unsupervised/vae.py)

</details>



This page describes the different model architectures for learning disentangled representations available in the `disentanglement_lib`. The library implements several state-of-the-art Variational Autoencoder (VAE) based models specifically designed for disentanglement learning. For information about training these models, see [Training](#7), and for evaluating them, see [Evaluation](#8).

## Model Architecture Overview

The models in `disentanglement_lib` share a common architectural foundation based on the Variational Autoencoder (VAE) framework. They differ primarily in their regularization strategies, which encourage different aspects of disentanglement.

```mermaid
flowchart TD
    subgraph "VAE Architecture"
        A["Input Data"] --> B["Encoder"]
        B --> C["Latent Distribution\n(z_mean, z_logvar)"]
        C --> D["Sampling\n(z_sampled)"]
        D --> E["Decoder"]
        E --> F["Reconstruction"]
        
        G["Regularizer"] --> H["Loss Function"]
        I["Reconstruction Error"] --> H
        H --> J["Optimizer"]
        J --> B
        J --> E
    end
    
    subgraph "Model Variants"
        K["BaseVAE"] --> L["BetaVAE"]
        K --> M["FactorVAE"]
        K --> N["BetaTCVAE"]
        K --> O["DIP-VAE"]
        K --> P["AnnealedVAE"]
    end
```

The diagram illustrates the general VAE architecture shared by all models, along with the model variants implemented in the library.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-101]()

## BaseVAE

The foundation of all model implementations is the `BaseVAE` class, which inherits from `GaussianEncoderModel`. This abstract base class implements the core functionality of a basic Gaussian encoder model.

```mermaid
classDiagram
    class BaseVAE {
        +model_fn(features, labels, mode, params)
        +gaussian_encoder(input_tensor, is_training)
        +decode(latent_tensor, observation_shape, is_training)
        +regularizer(kl_loss, z_mean, z_logvar, z_sampled)*
    }
    
    class GaussianEncoderModel {
        +sample_from_latent_distribution(z_mean, z_logvar)
    }
    
    GaussianEncoderModel <|-- BaseVAE
    BaseVAE <|-- BetaVAE
    BaseVAE <|-- FactorVAE
    BaseVAE <|-- BetaTCVAE
    BaseVAE <|-- DIPVAE
    BaseVAE <|-- AnnealedVAE
```

### Key Components

1. **Encoder**: Transforms input data into parameters of a latent distribution (mean and log variance)
2. **Sampling**: Samples from the latent distribution using the reparameterization trick
3. **Decoder**: Reconstructs the input from the sampled latent representation
4. **Loss Function**: Combines reconstruction loss with a regularization term

The `model_fn` method defines the computation graph for training and evaluation, while subclasses implement specific regularization strategies by overriding the `regularizer` method.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-101]()

## Model Variants

The library implements several VAE variants, each with a different approach to encouraging disentanglement.

### BetaVAE

```mermaid
flowchart LR
    subgraph "BetaVAE"
        A["Reconstruction Loss"] --> C["Total Loss"]
        B["KL Divergence × β"] --> C
    end
```

BetaVAE introduces a hyperparameter β that controls the weight of the KL divergence term in the loss function. Higher values of β encourage more disentangled representations at the cost of reconstruction quality.

**Implementation Details:**
- Configurable via `@gin.configurable("vae")`
- Regularizer simply scales the KL divergence by beta: `regularizer = beta * kl_loss`
- Based on the paper "beta-VAE: Learning Basic Visual Concepts with a Constrained Variational Framework"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-156]()

### AnnealedVAE

```mermaid
flowchart LR
    subgraph "AnnealedVAE"
        A["Reconstruction Loss"] --> D["Total Loss"]
        B["KL Divergence"] --> C["| KL - C(t) | × γ"]
        C --> D
        E["Training Step (t)"] --> F["Capacity C(t)\n(annealed from 0 to c_max)"]
        F --> C
    end
```

AnnealedVAE gradually increases the capacity of the bottleneck during training, allowing the model to learn more factors of variation as training progresses.

**Implementation Details:**
- Configurable via `@gin.configurable("annealed_vae")`
- Requires `gamma`, `c_max`, and `iteration_threshold` parameters
- Capacity `c` is annealed linearly from 0 to `c_max` over `iteration_threshold` steps
- Regularizer: `gamma * |kl_loss - c|`
- Based on "Understanding disentangling in beta-VAE"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:159-199]()

### FactorVAE

```mermaid
flowchart LR
    subgraph "FactorVAE"
        A["Reconstruction Loss"] --> C["VAE Loss"]
        B["KL Divergence"] --> C
        C --> E["Total Loss"]
        D["TC Loss × γ"] --> E
        
        F["z_sampled"] --> G["Discriminator"]
        H["z_shuffle"] --> G
        G --> I["Discriminator Loss"]
    end
```

FactorVAE explicitly penalizes the total correlation (TC) of the latent variables, encouraging independence between them. It uses a discriminator network to estimate the TC.

**Implementation Details:**
- Configurable via `@gin.configurable("factor_vae")`
- Introduces a discriminator that distinguishes between samples from the aggregate posterior and factorized posterior
- Uses two optimizers: one for the VAE and one for the discriminator
- Based on "Disentangling by Factorizing"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:202-283]()

### DIP-VAE

```mermaid
flowchart LR
    subgraph "DIP-VAE"
        A["Reconstruction Loss"] --> D["Total Loss"]
        B["KL Divergence"] --> D
        C["Covariance Regularizer"] --> D
        
        E["z_mean"] --> F["Compute Covariance Matrix"]
        F --> G["Diagonal Penalty × λd"]
        F --> H["Off-Diagonal Penalty × λod"]
        G --> C
        H --> C
    end
```

DIP-VAE (Disentangled Inferred Prior VAE) encourages disentanglement by regularizing the covariance matrix of the encoded representations to be diagonal, promoting independence between latent dimensions.

**Implementation Details:**
- Configurable via `@gin.configurable("dip_vae")`
- Has two variants: DIP-VAE-I and DIP-VAE-II
- DIP-VAE-I regularizes only the mean of the encoder
- DIP-VAE-II regularizes both the mean and variance of the encoder
- Based on "Variational Inference of Disentangled Latent Concepts from Unlabeled Observations"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:286-371]()

### BetaTCVAE

```mermaid
flowchart LR
    subgraph "BetaTCVAE"
        A["Reconstruction Loss"] --> D["Total Loss"]
        B["KL Divergence"] --> D
        C["Total Correlation × (β-1)"] --> D
        
        E["z_sampled"] --> F["Compute Total Correlation"]
        G["z_mean"] --> F
        H["z_logvar"] --> F
        F --> C
    end
```

BetaTCVAE explicitly decomposes the KL divergence term into the total correlation and other terms, then applies a specific weight to the total correlation.

**Implementation Details:**
- Configurable via `@gin.configurable("beta_tc_vae")`
- Estimates total correlation on a minibatch
- Regularizer: `tc + kl_loss` where `tc = (beta - 1) * total_correlation(...)`
- Based on "Isolating Sources of Disentanglement in Variational Autoencoders"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:374-439]()

## Training and Inference Flow

```mermaid
sequenceDiagram
    participant Data as "Dataset"
    participant Encoder as "Encoder"
    participant Latent as "Latent Space"
    participant Decoder as "Decoder"
    participant Loss as "Loss Function"
    participant Optimizer as "Optimizer"
    
    Data->>Encoder: Input batch
    Encoder->>Latent: Encode to z_mean, z_logvar
    Latent->>Latent: Sample z using reparameterization
    Latent->>Decoder: Latent representation z
    Decoder->>Loss: Reconstruction
    Data->>Loss: Original input
    Latent->>Loss: z_mean, z_logvar, z_sampled
    Loss->>Loss: Compute reconstruction loss
    Loss->>Loss: Compute KL divergence
    Loss->>Loss: Apply model-specific regularization
    Loss->>Optimizer: Gradients
    Optimizer->>Encoder: Update weights
    Optimizer->>Decoder: Update weights
```

The diagram shows the typical training flow for models in the library. During inference, only the encoding and decoding steps are performed (without the loss computation and optimization).

Sources: [disentanglement_lib/methods/unsupervised/vae.py:39-81]()

## Helper Functions

The library implements several helper functions that are used by multiple models:

1. `compute_gaussian_kl`: Computes KL divergence between the encoded Gaussian distribution and the standard normal prior
   
2. `shuffle_codes`: Shuffles latent variables across the batch dimension (used in FactorVAE)
   
3. `compute_covariance_z_mean`: Computes the covariance matrix of the encoder mean (used in DIP-VAE)
   
4. `regularize_diag_off_diag_dip`: Penalizes deviations of a covariance matrix from the identity matrix (used in DIP-VAE)
   
5. `total_correlation`: Estimates the total correlation on a batch (used in BetaTCVAE)

Sources: 
- [disentanglement_lib/methods/unsupervised/vae.py:102-115]() (shuffle_codes)
- [disentanglement_lib/methods/unsupervised/vae.py:118-123]() (compute_gaussian_kl)
- [disentanglement_lib/methods/unsupervised/vae.py:286-305]() (compute_covariance_z_mean)
- [disentanglement_lib/methods/unsupervised/vae.py:308-328]() (regularize_diag_off_diag_dip)
- [disentanglement_lib/methods/unsupervised/vae.py:382-417]() (total_correlation)

## Model Configuration

All models in the library are configurable via the Gin configuration system, which allows for easy specification of hyperparameters. Each model class is annotated with `@gin.configurable` and has required hyperparameters that must be specified in the configuration file.

For details on configuring models, see [Configuration](#12).

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-439]()

---

