<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 7 Variational Autoencoder · fetched 2026-12-07 -->

# Variational Autoencoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoencoder/vae.py](autoencoder/vae.py)

</details>



## Purpose and Overview

This document describes the Variational Autoencoder (VAE) component used in the autonomous driving system. The VAE serves as a dimensionality reduction tool that compresses high-dimensional visual inputs from the CARLA simulator into a more manageable latent representation. This compression makes learning more efficient for the reinforcement learning agents by providing a compact state representation.

For information about how the VAE integrates with the PPO agent, see [VAE + PPO Pipeline](#2.1). For details on the reinforcement learning agents, see [Reinforcement Learning Agents](#6).

Sources: [README.md:91-97](), [README.md:107-112]()

## VAE in the System Architecture

```mermaid
flowchart TD
    subgraph "CARLA Simulator"
        Camera["Camera Sensor"]
    end

    subgraph "Preprocessing"
        SemanticSeg["Semantic Segmentation\n160x80 pixels\n38,400 dimensions"]
    end

    subgraph "VAE Components"
        Encoder["VariationalEncoder\n(encoder.py)"]
        Decoder["Decoder\n(decoder.py)"]
    end

    subgraph "Reinforcement Learning"
        LatentSpace["Latent Space\n(95 dimensions)"]
        RLAgent["RL Agent\n(PPO/DDQN)"]
    end

    Camera --> SemanticSeg
    SemanticSeg --> Encoder
    Encoder --> LatentSpace
    LatentSpace -- "During Training" --> Decoder
    LatentSpace --> RLAgent
    Decoder -- "Image Reconstruction" --> SemanticSeg
```

The VAE operates as a bridge between the raw visual input from the CARLA simulator and the reinforcement learning agents. The diagram above illustrates how the VAE processes semantically segmented images and produces a low-dimensional latent representation that is then used by the RL agents.

Sources: [README.md:91-97](), [autoencoder/vae.py:1-46]()

## Implementation Architecture

```mermaid
classDiagram
    class VariationalAutoencoder {
        +encoder: VariationalEncoder
        +decoder: Decoder
        +forward(x)
        +save()
        +load()
    }

    class VariationalEncoder {
        -encoder_layers: nn.Sequential
        -fc_mu: nn.Linear
        -fc_var: nn.Linear
        +kl: Tensor
        +forward(x)
        +reparameterize(mu, log_var)
        +save()
        +load()
    }

    class Decoder {
        -decoder_input: nn.Linear
        -decoder_layers: nn.Sequential
        +forward(z)
        +save()
        +load()
    }

    VariationalAutoencoder --> VariationalEncoder : contains
    VariationalAutoencoder --> Decoder : contains
```

The VAE consists of two main components:

1. **VariationalEncoder**: Compresses the input image into a latent representation with two outputs - mean (μ) and log-variance (log σ²) vectors, which are used to sample the latent vector z.

2. **Decoder**: Reconstructs the original image from the latent vector z.

The `VariationalAutoencoder` class wraps both components and provides methods for forward pass, saving, and loading the model.

Sources: [autoencoder/vae.py:25-45]()

## Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| Latent Space Dimension | 95 | The size of the latent vector that represents the compressed state |
| Input Dimensions | 160x80x3 | The dimensions of the input image (height x width x channels) |
| Batch Size | 32 | Number of samples processed in each training batch |
| Learning Rate | 1e-4 | The learning rate used for the Adam optimizer |
| Number of Epochs | 50 | The number of complete passes through the training dataset |

Sources: [autoencoder/vae.py:15-19]()

## Data Flow and Processing

```mermaid
flowchart LR
    subgraph "Input"
        RawImage["Raw Camera Image\n(RGB)"]
    end

    subgraph "Preprocessing"
        SemanticImage["Semantic Segmentation\n(160x80)"]
    end

    subgraph "VAE Processing"
        Encoding["Encoder Network"]
        MuVar["μ and log σ²\nVectors"]
        Sampling["Reparameterization\nTrick"]
        LatentZ["Latent Vector z\n(95 dimensions)"]
        Decoding["Decoder Network"]
        Reconstruction["Reconstructed Image\n(160x80)"]
    end

    subgraph "RL Integration"
        FrozenEncoder["Frozen Encoder"]
        RLInput["Input to RL Agent"]
    end

    RawImage --> SemanticImage
    SemanticImage --> Encoding
    Encoding --> MuVar
    MuVar --> Sampling
    Sampling --> LatentZ
    LatentZ --> Decoding
    Decoding --> Reconstruction
    
    LatentZ -- "During Training" --> FrozenEncoder
    FrozenEncoder --> RLInput
```

During training of the VAE:
1. Semantically segmented images are fed into the encoder
2. The encoder produces mean (μ) and log-variance (log σ²) vectors
3. The reparameterization trick is used to sample a latent vector z
4. The decoder reconstructs the image from z
5. Loss is computed as the sum of reconstruction loss and KL divergence

During RL training:
1. The VAE encoder (with frozen weights) processes new images
2. The latent vector z is passed to the RL agent as state representation

Sources: [README.md:91-97](), [autoencoder/vae.py:47-77]()

## Training Process

The VAE is trained separately from the reinforcement learning agents. The training process involves:

1. Collecting 12,000 semantically segmented images by driving in the CARLA environment
2. Splitting the dataset into training, validation, and test sets
3. Training the VAE to minimize both reconstruction error and KL divergence
4. Saving the trained model for later use with RL agents

The loss function combines two components:
- Reconstruction loss: Mean squared error between input and reconstructed images
- KL divergence: Regularization term that keeps the latent space distribution close to a standard normal distribution

Sources: [autoencoder/vae.py:47-77](), [autoencoder/vae.py:80-115]()

## Integration with RL Agents

Once trained, the VAE encoder is used to process visual inputs before they are fed to the reinforcement learning agents (PPO or DDQN). During this phase:

1. The VAE's weights are frozen, meaning they are not updated during RL training
2. Each new image from the CARLA environment is processed by the encoder to produce a latent vector
3. This latent vector (95 dimensions) serves as the state representation for the RL agent
4. The RL agent learns to map this compressed state to actions

This integration significantly reduces the dimensionality of the state space from 38,400 (160x80x3) to 95, making the learning task more manageable for the RL agents.

Sources: [README.md:91-97](), [README.md:107-112]()

## Visualizing Reconstructions

The system provides a way to visualize the reconstructed images to evaluate the quality of the VAE:

```
cd autoencoder && python reconstructor.py
```

This command runs a script that takes sample images, passes them through the VAE, and displays the original and reconstructed images side by side.

Sources: [README.md:98-104]()

## Conclusion

The Variational Autoencoder serves as a critical component in the autonomous driving system by providing an efficient state representation for the reinforcement learning agents. By compressing high-dimensional visual inputs into a compact latent space, it enables more efficient learning and better performance of the RL agents in the CARLA environment.

---

