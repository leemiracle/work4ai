<!-- source: DeepWiki mcp.deepwiki.com · repo CompVis/stable-diffusion · page 4 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Stable_Diffusion_v1_Model_Card.md](Stable_Diffusion_v1_Model_Card.md)
- [assets/modelfigure.png](assets/modelfigure.png)
- [assets/results.gif](assets/results.gif)
- [ldm/models/diffusion/ddpm.py](ldm/models/diffusion/ddpm.py)

</details>



This page provides a comprehensive technical overview of the Stable Diffusion v1 model architecture. Stable Diffusion is a latent diffusion model that combines an autoencoder with a diffusion model trained in the latent space of the autoencoder, making it more computationally efficient than pixel-space diffusion models while maintaining high-quality image generation.

For information about using the model, see [Usage Guide](#3). For detailed explanations of specific sampling methods, see [Sampling Methods](#4.2).

## High-Level Architecture Overview

Stable Diffusion operates by moving the diffusion process to a compressed latent space rather than working directly with pixels. This approach significantly reduces computational requirements without sacrificing generation quality.

```mermaid
graph TD
    subgraph "Input Processing"
        TextPrompt[/"Text Prompt"/] -->|"CLIP ViT-L/14"| TextEncoder["CondStageModel"]
        TextEncoder --> TextEmb["Text Embeddings"]
    end
    
    subgraph "Latent Diffusion Process"
        Noise[/"Random Noise"/] --> DiffusionUNet["UNet (DiffusionWrapper)"]
        TextEmb -->|"Cross-Attention"| DiffusionUNet
        Timestep[/"Timestep t"/] --> DiffusionUNet
        DiffusionUNet -->|"Denoised Latent"| LatentRep["Latent Representation"]
    end
    
    subgraph "Image Decoding"
        LatentRep --> Decoder["FirstStageModel.decode()"]
        Decoder --> Image[/"Generated Image"/]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:424-470]()

## Class Architecture

The system follows a class hierarchy that extends PyTorch Lightning's module system:

```mermaid
classDiagram
    class LightningModule {
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class DDPM {
        +register_schedule()
        +q_sample()
        +p_losses()
        +p_mean_variance()
        +p_sample()
        +p_sample_loop()
        -model: DiffusionWrapper
    }
    
    class LatentDiffusion {
        +first_stage_model: FirstStageModel
        +cond_stage_model: CondStageModel
        +scale_factor: float
        +encode_first_stage()
        +decode_first_stage()
        +get_learned_conditioning()
        +apply_model()
    }
    
    class DiffusionWrapper {
        +conditioning_key: str
        +forward()
    }
    
    class DDIMSampler {
        +sample()
        +p_sample_ddim()
    }
    
    LightningModule <|-- DDPM
    DDPM <|-- LatentDiffusion
    DDPM --> DiffusionWrapper
    LatentDiffusion ..> DDIMSampler: uses for sampling
```

Sources: [ldm/models/diffusion/ddpm.py:44-123](), [ldm/models/diffusion/ddpm.py:424-470]()

## Core Components

### 1. DDPM Base Class

The `DDPM` class implements the core Denoising Diffusion Probabilistic Model functionality:

- `register_schedule()`: Sets up the noise schedule parameters (betas, alphas, etc.)
- `q_sample()`: Implements the forward process (adding noise)
- `p_sample()`: Implements a single denoising step of the reverse process
- `p_sample_loop()`: Executes the full reverse diffusion process
- `p_losses()`: Calculates training losses

```mermaid
graph TD
    subgraph "DDPM Diffusion Process"
        direction LR
        Start["Start"] --> Register["register_schedule()"]
        Register --> AddNoise["q_sample(x_start, t, noise)"]
        AddNoise --> ModelPred["model(x_noisy, t)"]
        ModelPred --> Loss["p_losses()"]
        
        GenStart["Start (Generation)"] --> RandNoise["Random Noise"]
        RandNoise --> LoopSample["p_sample_loop()"]
        LoopSample --> SingleStep["p_sample(x, t)"]
        SingleStep --> MeanVar["p_mean_variance(x, t)"]
        MeanVar --> Out["Output Image"]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:44-123](), [ldm/models/diffusion/ddpm.py:204-250](), [ldm/models/diffusion/ddpm.py:252-272]()

### 2. Latent Diffusion Model

The `LatentDiffusion` class extends `DDPM` to operate in the latent space:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `first_stage_model` | Autoencoder (encoder/decoder) | Typically an `AutoencoderKL` instance |
| `cond_stage_model` | Text encoder | Typically a CLIP ViT-L/14 model |
| `scale_factor` | Scales latent representations | Used to normalize variance |
| `model` (inherited) | UNet backbone | Main diffusion model |

Key methods:

- `encode_first_stage()`: Converts images to latent representations
- `decode_first_stage()`: Converts latent representations to images
- `get_learned_conditioning()`: Gets conditioning embeddings from text
- `apply_model()`: Applies the UNet model to perform denoising

Sources: [ldm/models/diffusion/ddpm.py:424-564](), [ldm/models/diffusion/ddpm.py:706-824](), [ldm/models/diffusion/ddpm.py:825-992]()

### 3. UNet Architecture

The UNet is wrapped in a `DiffusionWrapper` class and is the backbone of the diffusion model:

```mermaid
graph TD
    subgraph "UNet Architecture"
        Input["Noisy Latent z_t"] --> InputBlocks["Input Blocks"]
        TimeEmb["Timestep Embedding t"] --> InputBlocks
        
        InputBlocks --> MiddleBlock["Middle Block"]
        
        TextEmb["Text Embeddings c"] --> CrossAttention["Cross-Attention Layers"]
        CrossAttention --> MiddleBlock
        CrossAttention --> InputBlocks
        CrossAttention --> OutputBlocks
        
        MiddleBlock --> OutputBlocks["Output Blocks"]
        TimeEmb --> OutputBlocks
        
        OutputBlocks --> Output["Predicted Noise ε or Clean Latent z_0"]
    end
```

The UNet processes the noisy latent representation and predicts either the noise that was added (in `eps` parameterization) or the clean latent (in `x0` parameterization). Cross-attention layers enable text conditioning by allowing text embeddings to influence the denoising process.

Sources: [ldm/models/diffusion/ddpm.py:86-87](), [ldm/models/diffusion/ddpm.py:231-241](), [ldm/models/diffusion/ddpm.py:891-992]()

### 4. Autoencoder

The autoencoder consists of an encoder and decoder:

- **Encoder**: Compresses images to a latent space with a downsampling factor of 8
- **Decoder**: Reconstructs images from latent representations

For a 512×512 image, the latent representation has a spatial dimension of 64×64.

```mermaid
graph LR
    subgraph "Autoencoder"
        Image["Image (H×W×3)"] --> Encoder["first_stage_model.encode()"]
        Encoder --> Latent["Latent (H/8×W/8×4)"]
        Latent --> Decoder["first_stage_model.decode()"]
        Decoder --> ReconImage["Reconstructed Image (H×W×3)"]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:502-508](), [ldm/models/diffusion/ddpm.py:706-763](), [ldm/models/diffusion/ddpm.py:825-863]()

### 5. Text Encoder

The text encoder is a pre-trained CLIP ViT-L/14 model:

```mermaid
graph LR
    subgraph "Text Encoding"
        Text["Text Prompt"] --> CLIPEncoder["cond_stage_model (CLIP ViT-L/14)"]
        CLIPEncoder --> Embeddings["Text Embeddings"]
        Embeddings --> CrossAttention["Used in UNet Cross-Attention"]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:509-529](), [ldm/models/diffusion/ddpm.py:551-562]()

## Conditioning Mechanisms

Stable Diffusion supports different conditioning mechanisms controlled by the `conditioning_key` parameter:

| Conditioning Key | Mechanism | Internal Key |
|------------------|-----------|--------------|
| `'crossattn'` | Cross-attention conditioning | `'c_crossattn'` |
| `'concat'` | Concatenation conditioning | `'c_concat'` |
| `None` | Unconditional generation | N/A |

The most common mechanism is cross-attention, where text embeddings influence the UNet through cross-attention layers.

Sources: [ldm/models/diffusion/ddpm.py:29-31](), [ldm/models/diffusion/ddpm.py:442-448](), [ldm/models/diffusion/ddpm.py:891-901]()

## Diffusion Process

### Forward Process (Training)

During training, the forward diffusion process adds noise to the latent representations according to a predefined schedule:

```mermaid
graph LR
    Image["Input Image"] -->|"encode_first_stage()"| LatentZ["Clean Latent z₀"]
    LatentZ -->|"q_sample(x_start, t, noise)"| NoisyLatent["Noisy Latent z_t"]
    NoisyLatent -->|"apply_model()"| UNet["UNet"]
    Timestep["Timestep t"] --> UNet
    TextEmb["Text Embeddings c"] -->|"cross-attention"| UNet
    UNet --> PredictedNoise["Predicted Noise ε"]
    
    PredictedNoise --> Loss["p_losses()"]
    TrueNoise["True Noise ε"] --> Loss
```

Sources: [ldm/models/diffusion/ddpm.py:274-278](), [ldm/models/diffusion/ddpm.py:1012-1016]()

### Reverse Process (Inference)

During inference, the reverse diffusion process gradually denoises random noise into a clean latent representation:

```mermaid
graph LR
    RandomNoise["Random Noise z_T"] -->|"p_sample_loop()"| UNet["UNet"]
    Timestep["Timestep t"] --> UNet
    TextEmb["Text Embeddings c"] -->|"cross-attention"| UNet
    UNet --> Denoised["Denoised Latent z_{t-1}"]
    Denoised --> RepeatProcess["Repeat Process"]
    RepeatProcess --> FinalLatent["Final Latent z₀"]
    FinalLatent -->|"decode_first_stage()"| Image["Generated Image"]
```

Sources: [ldm/models/diffusion/ddpm.py:252-265]()

## Parameterization

The model supports two parameterization modes:

1. **`eps` parameterization** (default): The UNet predicts the noise that was added
2. **`x0` parameterization**: The UNet directly predicts the clean latent

```python
# Simplified from p_losses method
if self.parameterization == "eps":
    target = noise  # UNet predicts the noise
elif self.parameterization == "x0":
    target = x_start  # UNet predicts the clean latent
```

Sources: [ldm/models/diffusion/ddpm.py:76-78](), [ldm/models/diffusion/ddpm.py:300-305]()

## Training Configuration

The model is trained with the following configuration:

- **Optimizer**: AdamW
- **Learning Rate**: Warmed up to 0.0001 for 10,000 steps, then constant
- **Batch Size**: 2048 (32 × 8 × 2 × 4)
- **Hardware**: 32 × 8 × A100 GPUs
- **Loss Function**: Default is L2 (MSE) loss

Sources: [Stable_Diffusion_v1_Model_Card.md:91-113]()

## Generation Pipeline

The complete image generation pipeline involves:

1. **Text Encoding**: The text prompt is encoded to produce text embeddings
2. **Random Noise Initialization**: Start with random noise in the latent space
3. **Iterative Denoising**: Apply the UNet to gradually denoise the latent
4. **Decoding**: The final denoised latent is decoded to produce the output image

Different sampling strategies can be used for the iterative denoising step, offering different trade-offs between speed and quality. See [Sampling Methods](#4.2) for details.

```mermaid
graph TD
    Start["Start"] --> EncodeText["Get text embeddings from prompt"]
    EncodeText --> InitNoise["Initialize random noise"]
    InitNoise --> DenoiseLoop["Iteratively denoise using UNet (p_sample_loop)"]
    DenoiseLoop --> Decode["Decode final latent to image"]
    Decode --> End["Generated Image"]
```

Sources: [ldm/models/diffusion/ddpm.py:252-272]()

## Technical Implementation Details

### Noise Schedule

The model uses a predefined noise schedule that determines how noise is added during the forward process:

```python
# Schedule types
beta_schedule = "linear"  # Options: "linear", "cosine", etc.
linear_start = 1e-4
linear_end = 2e-2
```

The `register_schedule` method calculates various coefficients used in the diffusion process, including alphas, betas, and posterior parameters.

Sources: [ldm/models/diffusion/ddpm.py:117-169]()

### EMA (Exponential Moving Average)

The model optionally maintains an exponential moving average (EMA) of model weights for more stable performance:

```python
if self.use_ema:
    self.model_ema = LitEma(self.model)
```

Sources: [ldm/models/diffusion/ddpm.py:88-91](), [ldm/models/diffusion/ddpm.py:171-184]()

### Scaling Factor

The model applies a scaling factor to latent representations to normalize their variance:

```python
# Scaling latent representations
z = self.scale_factor * encoder_posterior
```

This can be a fixed value or automatically determined from the data.

Sources: [ldm/models/diffusion/ddpm.py:456-459](), [ldm/models/diffusion/ddpm.py:477-491](), [ldm/models/diffusion/ddpm.py:543-549]()

## Limitations

The Stable Diffusion v1 model has several limitations:

- Limited photorealism compared to larger models
- Cannot render legible text
- Poor performance on compositional tasks (e.g., "A red cube on top of a blue sphere")
- Issues with face generation
- Primarily works with English prompts
- May exhibit memorization of training data

For a full list of limitations, see [License and Usage Restrictions](#7).

Sources: [Stable_Diffusion_v1_Model_Card.md:58-71]()

This wiki page provides an overview of the Stable Diffusion v1 model architecture. For more specific details about individual components, please refer to the linked wiki pages.

---

