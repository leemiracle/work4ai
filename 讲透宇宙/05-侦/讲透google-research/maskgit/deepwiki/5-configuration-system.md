<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maskgit · page 5 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/configs/base_config.py](maskgit/configs/base_config.py)
- [maskgit/configs/maskgit_class_cond_config.py](maskgit/configs/maskgit_class_cond_config.py)
- [maskgit/configs/vqgan_config.py](maskgit/configs/vqgan_config.py)

</details>



The MaskGIT configuration system provides a structured approach to defining and managing parameters for model training, evaluation, and inference. This page explains how configurations are organized, inherited, and used across different components of the MaskGIT codebase.

For specific configuration details related to individual components, see:
- [MaskGIT Transformer](#2.2)
- [VQGAN Tokenizer](#2.1) 
- [Parallel Decoding](#2.3)

## Configuration Overview

MaskGIT uses `ml_collections.ConfigDict` objects to organize configuration parameters in a hierarchical structure. This approach allows for modular configuration management where specialized components can inherit from base configurations and override or extend them as needed.

```mermaid
graph TD
    A["Base Configuration<br>(base_config.py)"] --> B["VQGAN Configuration<br>(vqgan_config.py)"]
    A --> C["MaskGIT Configuration<br>(maskgit_class_cond_config.py)"]
    B -.-> C["MaskGIT Configuration<br>(imports VQGAN config)"]
```

Sources: [maskgit/configs/base_config.py](), [maskgit/configs/vqgan_config.py](), [maskgit/configs/maskgit_class_cond_config.py]()

## Configuration Components

The configuration system consists of three main components:

```mermaid
classDiagram
    class BaseConfig {
        +get_config()
        +get_hyper(h)
        -seed: 42
        -image_size: 256
        -batch_size: 256
        -optimizer: ConfigDict
        -num_train_steps: 1,000,000
    }
    
    class VQGANConfig {
        +get_config()
        +get_hyper(h)
        -model_class: "vqgan"
        -vqgan: ConfigDict
        -vqvae: ConfigDict
        -discriminator: ConfigDict
    }
    
    class MaskGITConfig {
        +get_config()
        +get_hyper(h)
        -model_class: "maskgit_class_cond"
        -transformer: ConfigDict
        -mask_scheduling_method: "cosine"
    }
    
    BaseConfig <|-- VQGANConfig
    BaseConfig <|-- MaskGITConfig
    VQGANConfig <.. MaskGITConfig: imports
```

Sources: [maskgit/configs/base_config.py](), [maskgit/configs/vqgan_config.py](), [maskgit/configs/maskgit_class_cond_config.py]()

Each configuration file defines a `get_config()` function that returns a complete configuration, and a `get_hyper()` function that enables parameter sweeping for experimentation.

## Base Configuration

The base configuration ([maskgit/configs/base_config.py]()) defines common parameters used by all models in the MaskGIT system.

Key parameters include:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `seed` | 42 | Random seed for reproducibility |
| `image_size` | 256 | Image dimensions (pixels) |
| `batch_size` | 256 | Training batch size |
| `eval_batch_size` | 64 | Evaluation batch size |
| `dataset` | "imagenet2012" | Dataset identifier |
| `num_train_steps` | 1,000,000 | Total training steps |
| `eval_every_steps` | 100 | Frequency of evaluations |
| `checkpoint_every_steps` | 10,000 | Frequency of checkpoints |

The base configuration also includes detailed optimizer settings:

```
config.optimizer = ml_collections.ConfigDict()
config.optimizer.type = "adam"
config.optimizer.lr = 0.0001
config.optimizer.beta1 = 0.0
config.optimizer.beta2 = 0.999
config.optimizer.lr_schedule = "constant"
```

Sources: [maskgit/configs/base_config.py:19-60]()

## VQGAN Configuration

The VQGAN configuration ([maskgit/configs/vqgan_config.py]()) extends the base configuration with parameters specific to the Vector Quantized GAN tokenizer.

```mermaid
flowchart TD
    subgraph "VQGAN Configuration"
        VQGANConfig["vqgan: ConfigDict"] --> LossType["loss_type: 'non-saturating'"]
        VQGANConfig --> AdversarialLoss["g_adversarial_loss_weight: 0.1"]
        VQGANConfig --> GradPenalty["gradient_penalty: 'r1'"]
        
        VQVAEConfig["vqvae: ConfigDict"] --> Quantizer["quantizer: 'vq'"]
        VQVAEConfig --> CodebookSize["codebook_size: 1024"]
        VQVAEConfig --> ArchParams["filters, num_res_blocks, etc."]
        
        DiscConfig["discriminator: ConfigDict"] --> ChannelMult["channel_multiplier: 1"]
        DiscConfig --> BlurResample["blur_resample: true"]
    end
```

Key sections of the VQGAN configuration include:

1. **VQGAN parameters** - Controls the Vector Quantized GAN training process:
   - Loss type and weights
   - Gradient penalty settings

2. **VQVAE parameters** - Defines the Vector Quantized Variational Autoencoder:
   - Codebook size (1024 tokens)
   - Quantizer type
   - Network architecture (filters, blocks, etc.)
   - Commitment cost and entropy loss settings

3. **Discriminator parameters** - Configures the discriminator network for adversarial training

Sources: [maskgit/configs/vqgan_config.py:21-75]()

## MaskGIT Configuration

The MaskGIT configuration ([maskgit/configs/maskgit_class_cond_config.py]()) extends the base configuration and incorporates the VQGAN configuration for class-conditional image generation.

```mermaid
flowchart TD
    subgraph "MaskGIT Configuration"
        MaskConfig["MaskGIT Class Conditional Config"] --> ModelClass["model_class: 'maskgit_class_cond'"]
        MaskConfig --> ClassParams["num_class: 1000"]
        MaskConfig --> MaskParams["mask_scheduling_method: 'cosine'"]
        
        TransConfig["transformer: ConfigDict"] --> NumLayers["num_layers: 24"]
        TransConfig --> PatchSize["patch_size: 16"]
        TransConfig --> NumEmbeds["num_embeds: 768"]
        TransConfig --> NumHeads["num_heads: 16"]
        TransConfig --> LatentSize["latent_size: 16"]
        
        MaskConfig --> ImportVQGAN["imports VQGAN config"]
    end
```

Key sections include:

1. **General parameters**:
   - Class conditioning (1000 classes for ImageNet)
   - Mask scheduling method ("cosine")
   - Sampling parameters (choice temperature: 4.5)

2. **Transformer architecture**:
   - Number of layers (24)
   - Patch size (16)
   - Embedding dimensions (768)
   - Number of attention heads (16)
   - Dropout rate (0.1)

3. **Imported VQGAN configuration**:
   - Inherits all VQGAN and VQVAE parameters

Sources: [maskgit/configs/maskgit_class_cond_config.py:22-68]()

## Configuration Usage

The configuration system follows these patterns throughout the codebase:

```mermaid
sequenceDiagram
    participant TrainScript as "Training Script"
    participant ConfigModule as "Config Module<br>(get_config)"
    participant ModelFactory as "Model Factory"
    participant Model as "Model Instance"
    
    TrainScript->>ConfigModule: get_config()
    ConfigModule->>ConfigModule: Set default values
    ConfigModule->>TrainScript: Return ConfigDict
    TrainScript->>TrainScript: Modify config if needed
    TrainScript->>ModelFactory: Create model with config
    ModelFactory->>Model: Initialize with config params
    Model->>Model: Access config values<br>during execution
```

Sources: [maskgit/configs/base_config.py:19-60](), [maskgit/configs/vqgan_config.py:21-75](), [maskgit/configs/maskgit_class_cond_config.py:22-68]()

## Configuration Parameter Types

The MaskGIT configuration system organizes parameters into several logical groups:

| Parameter Group | Description | Examples |
|-----------------|-------------|----------|
| Training Parameters | Controls the training process | `num_train_steps`, `batch_size`, `eval_every_steps` |
| Optimization Parameters | Defines optimization algorithms | `optimizer.type`, `optimizer.lr`, `optimizer.beta1` |
| Model Architecture | Defines network structures | `transformer.num_layers`, `vqvae.filters` |
| Loss Functions | Configures loss calculations | `vqgan.g_adversarial_loss_weight`, `vqvae.commitment_cost` |
| Generation Parameters | Controls image generation | `mask_scheduling_method`, `sample_choice_temperature` |

Sources: [maskgit/configs/base_config.py:19-60](), [maskgit/configs/vqgan_config.py:21-75](), [maskgit/configs/maskgit_class_cond_config.py:22-68]()

## Hyperparameter Sweeping

Each configuration file also provides a `get_hyper()` function that enables parameter sweeping for experimental exploration. This function defines which parameters to sweep and their ranges, facilitating systematic investigation of different configurations.

For example, the MaskGIT configuration's `get_hyper()` function sweeps over image sizes and loss computation strategies:

```python
def get_hyper(h):
  return h.product([
      h.sweep("image_size", [256, 512]),
      h.sweep("compute_loss_for_all", [True, False]),
  ], name="config")
```

Sources: [maskgit/configs/maskgit_class_cond_config.py:71-76]()

## Conclusion

The MaskGIT configuration system provides a flexible and modular approach to managing parameters across different components. By using a hierarchical structure, it enables code reuse while allowing specialized components to customize their behavior. The parameter sweeping functionality further supports experimental research by facilitating exploration of different hyperparameter settings.

---

