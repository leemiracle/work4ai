<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 19 VAE and Upscaler Training · fetched 2026-11-19 -->

# VAE and Upscaler Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions_built_in/dataset_tools/DatasetTools.py](extensions_built_in/dataset_tools/DatasetTools.py)
- [jobs/process/TrainESRGANProcess.py](jobs/process/TrainESRGANProcess.py)
- [jobs/process/TrainVAEProcess.py](jobs/process/TrainVAEProcess.py)
- [jobs/process/models/critic.py](jobs/process/models/critic.py)
- [jobs/process/models/vgg19_critic.py](jobs/process/models/vgg19_critic.py)
- [toolkit/esrgan_utils.py](toolkit/esrgan_utils.py)
- [toolkit/llvae.py](toolkit/llvae.py)
- [toolkit/losses.py](toolkit/losses.py)
- [toolkit/models/RRDB.py](toolkit/models/RRDB.py)
- [toolkit/models/block.py](toolkit/models/block.py)
- [toolkit/style.py](toolkit/style.py)

</details>



## Purpose and Scope

This document provides an overview of the VAE (Variational Autoencoder) training system and the related ESRGAN upscaler training process within the AI Toolkit. These systems enable fine-tuning or training from scratch of models crucial for latent space compression and image super-resolution. The VAE training process (`TrainVAEProcess`) and ESRGAN training process (`TrainESRGANProcess`) are specialized training jobs distinct from the main diffusion model training. For information about standard diffusion model training, see [SDTrainer Implementation](#3.3). For LoRA and network training, see [LoRA and Low-Rank Networks](#9).

The VAE training system supports various autoencoder architectures, a comprehensive set of loss functions (including perceptual losses, adversarial losses, and regularization terms), and optional critic training for improved reconstruction quality. The ESRGAN training focuses on super-resolution using a Generative Adversarial Network (GAN) approach.

**Sources:**
- [jobs/process/TrainVAEProcess.py:76-118]()
- [jobs/process/TrainESRGANProcess.py:41-70]()

---

## VAE Architecture Options

The VAE training system supports several autoencoder types, configured via the `vae_type` parameter in the training configuration. These architectures are used within the `TrainVAEProcess`.

| Architecture | Class | Description |
|--------------|-------|-------------|
| `AutoencoderKL` | `diffusers.AutoencoderKL` | Standard VAE with KL divergence, typically used for stable diffusion models. |
| `AutoencoderTiny` | `diffusers.AutoencoderTiny` | A lightweight VAE designed for faster encoding and decoding. |
| `AutoencoderTinyWithPooledExits` | `toolkit.models.autoencoder_tiny_with_pooled_exits.AutoencoderTinyWithPooledExits` | A custom tiny VAE variant that includes pooled intermediate feature exits for additional loss calculations. |
| `llvae` | `toolkit.llvae.LosslessLatentVAE` | A "lossless" latent VAE, primarily used for pattern loss calculation. |
| `FakeVAE` | (Not a class, a configuration) | A placeholder or bypass VAE configuration, often used when VAE operations are not needed or are handled externally. |

For details on each VAE architecture and how they are configured, see [VAE Architecture Options](#19.1).

**Sources:**
- [jobs/process/TrainVAEProcess.py:117-126]()
- [toolkit/llvae.py:92-111]()

### Target Latent VAE Training

The `TrainVAEProcess` supports training a VAE to match the latent space of a reference VAE by setting `target_latent_vae_path`. This is useful for knowledge distillation, where a smaller or faster VAE learns to mimic the latent representations of a higher-quality, often larger, VAE.

```mermaid
graph LR
    A["Input Image"] --> B["TrainVAEProcess.vae (Current VAE)"]
    A --> C["TrainVAEProcess.target_latent_vae (Reference VAE, frozen)"]
    B --> D["Latents (Current)"]
    C --> E["Latents (Reference, frozen)"]
    D -- "Latent Pixel Matching Loss (lpm_weight)" --> F["Loss Calculation"]
    E -- "Latent Pixel Matching Loss (lpm_weight)" --> F
```

**Diagram: Target Latent VAE Training Flow**

**Sources:**
- [jobs/process/TrainVAEProcess.py:83-85]()
- [jobs/process/TrainVAEProcess.py:108]()

---

## VAE Loss Functions

The `TrainVAEProcess` employs a comprehensive set of loss functions to guide VAE training, each with a configurable weight. These losses can be broadly categorized into pixel-space, perceptual, and latent-space losses.

```mermaid
graph TD
    subgraph "Total VAE Loss"
        A[("Total Loss")]
    end

    subgraph "Pixel-Space Losses"
        B["MSE Loss (mse_weight)"]
        C["MAE Loss (mae_weight)"]
        D["Total Variation Loss (tv_weight)"]
        E["Pattern Loss (pattern_weight)"]
    end

    subgraph "Perceptual Losses"
        F["LPIPS Loss (lpips_weight)"]
        G["VGG19 Style Loss (style_weight)"]
        H["VGG19 Content Loss (content_weight)"]
        I["CLIP Loss (clip_weight)"]
    end

    subgraph "Latent-Space Losses"
        J["KLD Loss (kld_weight)"]
        K["Mean-Variance Loss (mv_loss_weight)"]
        L["Latent Total Variation Loss (ltv_weight)"]
        M["Latent Pixel Matching Loss (lpm_weight)"]
    end

    subgraph "Adversarial Loss"
        N["Critic Loss (critic_weight)"]
    end

    B --> A
    C --> A
    D --> A
    E --> A
    F --> A
    G --> A
    H --> A
    I --> A
    J --> A
    K --> A
    L --> A
    M --> A
    N --> A
```

**Diagram: VAE Loss Function Components**

For a detailed breakdown of each loss function, its purpose, and configuration, see [VAE Loss Functions](#19.2).

**Sources:**
- [jobs/process/TrainVAEProcess.py:99-111]()
- [toolkit/losses.py:5-111]()
- [toolkit/style.py:15-111]()

---

## Critic Training and ESRGAN

The AI Toolkit supports adversarial training for both VAEs and upscalers like ESRGAN. This involves a generator (the VAE or upscaler) and a discriminator (critic) working in opposition to produce more realistic outputs.

### Critic Model

The `Critic` class, implemented in `jobs/process/models/critic.py` and `jobs/process/models/vgg19_critic.py`, acts as the discriminator. It learns to distinguish between real images and images generated by the VAE or upscaler.

Two main critic architectures are available:
1.  **`CriticModel`**: A general-purpose discriminator with progressive downsampling and `SelfAttention2d` layers for improved long-range dependency modeling.
2.  **`Vgg19Critic`**: A discriminator that operates on VGG19 feature maps, often used in perceptual adversarial training.

Both critic models utilize `nn.utils.spectral_norm` for training stability.

```mermaid
graph TD
    subgraph "Critic Model (jobs/process/models/critic.py)"
        InputImageC["Input Image (3, H, W)"] --> Conv1["sn_conv(3, 64, 3, 2, 1)"]
        Conv1 --> LeakyReLU1["LeakyReLU"]
        LeakyReLU1 --> Conv2["sn_conv(64, 128, 3, 2, 1)"]
        Conv2 --> LeakyReLU2["LeakyReLU"]
        LeakyReLU2 --> Conv3["sn_conv(128, 256, 3, 2, 1)"]
        Conv3 --> LeakyReLU3["LeakyReLU"]
        LeakyReLU3 --> SelfAttention["SelfAttention2d(256)"]
        SelfAttention --> Conv4["sn_conv(256, 512, 3, 2, 1)"]
        Conv4 --> LeakyReLU4["LeakyReLU"]
        LeakyReLU4 --> Conv5["sn_conv(512, 1024, 3, 1, 1)"]
        Conv5 --> LeakyReLU5["LeakyReLU"]
        LeakyReLU5 --> FinalConv["sn_conv(1024, 1, 3, 1, 1)"]
        FinalConv --> MeanReduce["MeanReduce()"]
        MeanReduce --> Flatten["nn.Flatten()"]
        Flatten --> OutputScoreC["Output Score (B, 1)"]
    end

    subgraph "Vgg19Critic (jobs/process/models/vgg19_critic.py)"
        InputVGGFeat["Input VGG19 Pool4 Features (512, 32, 32)"] --> ConvV1["sn_conv(512, 1024, 3, 2, 1)"]
        ConvV1 --> LeakyV1["LeakyReLU"]
        LeakyV1 --> ConvV2["sn_conv(1024, 1024, 3, 2, 1)"]
        ConvV2 --> LeakyV2["LeakyReLU"]
        LeakyV2 --> ConvV3["sn_conv(1024, 1024, 3, 2, 1)"]
        ConvV3 --> MeanReduceV["MeanReduce()"]
        MeanReduceV --> FlattenV["nn.Flatten()"]
        FlattenV --> OutputScoreV["Output Score (B, 1)"]
    end
```

**Diagram: Critic Architectures**

**Sources:**
- [jobs/process/models/critic.py:51-96]()
- [jobs/process/models/vgg19_critic.py:25-61]()

### Adversarial Training Loop

During adversarial training, the generator (VAE or ESRGAN) tries to fool the critic, while the critic tries to accurately classify real vs. generated images. The `lambda_gp` parameter controls the weight of the gradient penalty, a regularization technique used to stabilize GAN training. The `num_critic_per_gen` parameter determines how many times the critic is updated for each generator update.

### ESRGAN Training (`TrainESRGANProcess`)

The `TrainESRGANProcess` is specifically designed for training ESRGAN models (`toolkit.models.RRDB.ESRGAN`) for super-resolution. It takes low-resolution images and trains the ESRGAN to output high-resolution versions. This process also leverages critic training to enhance the realism of the upscaled images. The `zoom` parameter specifies the upscaling factor.

For a detailed explanation of critic training, the adversarial loop, and the ESRGAN training process, see [Critic Training and ESRGAN](#19.3).

**Sources:**
- [jobs/process/TrainVAEProcess.py:151-160]()
- [jobs/process/TrainESRGANProcess.py:87-96]()
- [jobs/process/models/critic.py:103-136]()
- [jobs/process/models/vgg19_critic.py:69-103]()
- [toolkit/losses.py:44-73]()
- [toolkit/models/RRDB.py:15-16]()

---

## Child Pages
- [VAE Architecture Options](#19.1) — Detailed documentation of `AutoencoderKL`, `AutoencoderTiny`, `AutoencoderTinyWithPooledExits`, `llvae`, and `FakeVAE` configurations and their roles in the `TrainVAEProcess` workflow.
- [VAE Loss Functions](#19.2) — Detailed documentation of all VAE losses: MSE, MAE, KLD, LPIPS, CLIP, VGG19 style and content, Total Variation, Latent Pixel Matching, Pattern Loss, and their weight configuration.
- [Critic Training and ESRGAN](#19.3) — Detailed documentation of the `Critic` model, `Vgg19Critic`, the adversarial training loop, `lambda_gp`, `num_critic_per_gen`, and the `TrainESRGANProcess` for RRDB upscaler training.

---

