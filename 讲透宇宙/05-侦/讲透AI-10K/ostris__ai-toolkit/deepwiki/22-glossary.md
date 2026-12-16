<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 22 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/examples/train_lora_flux_24gb.yaml](config/examples/train_lora_flux_24gb.yaml)
- [config/examples/train_lora_flux_schnell_24gb.yaml](config/examples/train_lora_flux_schnell_24gb.yaml)
- [extensions_built_in/diffusion_models/__init__.py](extensions_built_in/diffusion_models/__init__.py)
- [extensions_built_in/sd_trainer/SDTrainer.py](extensions_built_in/sd_trainer/SDTrainer.py)
- [jobs/process/BaseSDTrainProcess.py](jobs/process/BaseSDTrainProcess.py)
- [requirements.txt](requirements.txt)
- [scripts/convert_diffusers_to_comfy_transformer_only.py](scripts/convert_diffusers_to_comfy_transformer_only.py)
- [testing/test_lora_compile_scalars.py](testing/test_lora_compile_scalars.py)
- [toolkit/config_modules.py](toolkit/config_modules.py)
- [toolkit/custom_adapter.py](toolkit/custom_adapter.py)
- [toolkit/data_loader.py](toolkit/data_loader.py)
- [toolkit/data_transfer_object/data_loader.py](toolkit/data_transfer_object/data_loader.py)
- [toolkit/dataloader_mixins.py](toolkit/dataloader_mixins.py)
- [toolkit/ip_adapter.py](toolkit/ip_adapter.py)
- [toolkit/kohya_lora.py](toolkit/kohya_lora.py)
- [toolkit/lora_special.py](toolkit/lora_special.py)
- [toolkit/lycoris_special.py](toolkit/lycoris_special.py)
- [toolkit/models/DoRA.py](toolkit/models/DoRA.py)
- [toolkit/models/LoRAFormer.py](toolkit/models/LoRAFormer.py)
- [toolkit/models/base_model.py](toolkit/models/base_model.py)
- [toolkit/models/ilora.py](toolkit/models/ilora.py)
- [toolkit/models/lokr.py](toolkit/models/lokr.py)
- [toolkit/models/te_adapter.py](toolkit/models/te_adapter.py)
- [toolkit/models/te_aug_adapter.py](toolkit/models/te_aug_adapter.py)
- [toolkit/models/vd_adapter.py](toolkit/models/vd_adapter.py)
- [toolkit/network_mixins.py](toolkit/network_mixins.py)
- [toolkit/stable_diffusion_model.py](toolkit/stable_diffusion_model.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the AI Toolkit. It serves as a technical reference for engineers to understand the underlying implementation and data structures.

## Core System Terms

### Job
The top-level unit of execution in the toolkit. A job is defined by a YAML configuration file and can contain one or more **Processes**.
*   **Implementation**: Managed by the `Job` class which parses the `config` dictionary and dispatches processes.
*   **Data Flow**: The `run.py` entry point loads a config, instantiates a `Job`, and iterates through its `process` list.
*   **Sources**: [jobs/process/BaseSDTrainProcess.py:83-85](), [toolkit/config_modules.py:23-34]()

### Process
A specific task within a Job, such as training a LoRA, generating samples, or extracting weights.
*   **Implementation**: All training processes inherit from `BaseSDTrainProcess`.
*   **Key Classes**: `SDTrainer`, `TrainSliderProcess`, `TrainVAEProcess`.
*   **Sources**: [jobs/process/BaseSDTrainProcess.py:81-81](), [extensions_built_in/sd_trainer/SDTrainer.py:52-52]()

### Config Module
A set of dataclasses that mirror the YAML configuration structure, providing type safety and default values.
*   **Key Classes**: `ModelConfig`, `TrainConfig`, `NetworkConfig`, `DatasetConfig`, `SampleConfig`, `SaveConfig`.
*   **Sources**: [toolkit/config_modules.py:23-114]()

---

## Training & Model Terms

### LoRA (Low-Rank Adaptation)
A technique to fine-tune large models by adding small, trainable rank-decomposition matrices to existing layers.
*   **Implementation**: Managed by `LoRASpecialNetwork` which injects `LoRAModule` instances into the UNet or Text Encoder.
*   **Mechanism**: The toolkit wraps original modules (Linear/Conv) and adds a parallel path: $Output = Original(x) + (Down(x) \times Up(x) \times \text{multiplier} \times \text{scale})$.
*   **Sources**: [toolkit/lora_special.py:46-131](), [toolkit/lora_special.py:148-187]()

### LoRM (Low-Rank Modules)
An advanced feature that replaces convolutional and linear layers with low-rank counterparts, often used for model compression or architectural modification.
*   **Implementation**: Configured via `LoRMConfig` and implemented through `convert_diffusers_unet_to_lorm`.
*   **Sources**: [toolkit/config_modules.py:133-147](), [jobs/process/BaseSDTrainProcess.py:38-39]()

### ARA (Accuracy Recovery Adapter)
A specialized LoRA or LoKr network applied after model quantization to recover performance lost during the bit-width reduction.
*   **Implementation**: Identified in the UI options as a strategy for specific model architectures (e.g., Flux). The `LoRAModule` can be marked as an ARA.
*   **Sources**: [toolkit/lora_special.py:63-64](), [toolkit/stable_diffusion_model.py:174-174]()

### Flow Matching
A training objective (used in FLUX.1 and Wan 2.1) where the model learns to predict the velocity of the data distribution transformation rather than the noise itself.
*   **Implementation**: Handled via `CustomFlowMatchEulerDiscreteScheduler` and specific loss preconditioning.
*   **Sources**: [toolkit/stable_diffusion_model.py:38-38](), [extensions_built_in/sd_trainer/SDTrainer.py:37-37]()

### Dual Transformer
A specialized architecture (e.g., in Wan 2.1) that uses two transformer instances to handle different noise levels.
*   **Implementation**: Managed in `DualWanTransformer3DModel`.
*   **Sources**: [toolkit/lora_special.py:10-10]()

### Assistant LoRA
A pre-trained LoRA (often a "schnell" or "distilled" version) used during training to provide guidance or allow for lower step counts during sampling.
*   **Implementation**: Loaded via `load_assistant_lora_from_path` and attached to the `StableDiffusion` instance.
*   **Sources**: [toolkit/stable_diffusion_model.py:24-24](), [toolkit/stable_diffusion_model.py:142-142]()

### MiniMax-H3
A 33B joint video+audio DiT model. It uses a packed-sequence geometry and bridges conventions by negating noise predictions and remapping audio sigmas.
*   **Implementation**: `MiniMaxH3Transformer` and `MiniMaxH3Pipeline`.
*   **Sources**: [README.md:64-66]()

---

## Data & Processing Terms

### FileItemDTO
A Data Transfer Object representing a single training item (image/video/audio + metadata). It inherits from multiple mixins to handle various data types.
*   **Fields**: `path`, `dataset_config`, `is_video`, `is_audio_model`, `width`, `height`.
*   **Sources**: [toolkit/data_transfer_object/data_loader.py:46-59](), [toolkit/data_transfer_object/data_loader.py:164-165]()

### Bucket
A mechanism to group training images by aspect ratio to minimize padding and maintain efficiency during batching.
*   **Implementation**: Managed by `BucketsMixin` and the `get_bucket_for_image_size` utility.
*   **Sources**: [toolkit/dataloader_mixins.py:22-23](), [toolkit/data_loader.py:20-20]()

### Latent Caching
The process of pre-encoding images into the VAE's latent space and saving them to RAM or disk to skip the VAE encoding step during training iterations.
*   **Sources**: [jobs/process/BaseSDTrainProcess.py:143-156](), [toolkit/data_loader.py:22-22]()

---

## System Architecture Diagrams

### From Natural Language (Config) to Code Entities
This diagram shows how a user's YAML configuration is mapped to specific Python classes and execution logic.

Title: Configuration to Execution Mapping
```mermaid
graph TD
    "YAML_Config_File" -->|Loaded_by| "Job_Class"
    "Job_Class" -->|Instantiates| "PC[ProcessConfig_config_modules.py]"
    "PC[ProcessConfig_config_modules.py]" -->|Contains| "MC[ModelConfig_config_modules.py]"
    "PC[ProcessConfig_config_modules.py]" -->|Contains| "TC[TrainConfig_config_modules.py]"
    "PC[ProcessConfig_config_modules.py]" -->|Contains| "NC[NetworkConfig_config_modules.py]"
    
    "Job_Class" -->|Dispatches| "SDT[SDTrainer_SDTrainer.py]"
    "SDT[SDTrainer_SDTrainer.py]" -->|Loads| "SD[StableDiffusion_stable_diffusion_model.py]"
    "SD[StableDiffusion_stable_diffusion_model.py]" -->|Initializes| "Comp[UNet/VAE/TE_diffusers]"
    "SDT[SDTrainer_SDTrainer.py]" -->|Attaches| "LSN[LoRASpecialNetwork_lora_special.py]"
    "LSN[LoRASpecialNetwork_lora_special.py]" -->|Injects| "LM[LoRAModule_lora_special.py]"
```
**Sources**: [toolkit/config_modules.py:112-118](), [jobs/process/BaseSDTrainProcess.py:83-130](), [toolkit/stable_diffusion_model.py:127-170](), [toolkit/lora_special.py:46-65]()

### Data Flow: From File to Training Batch
This diagram traces how a raw image file becomes a `DataLoaderBatchDTO` used in the `calculate_loss` function.

Title: Training Data Pipeline
```mermaid
graph LR
    "Folder[Image_Folder]" -->|Scanned_by| "DS[AiToolkitDataset_data_loader.py]"
    "DS[AiToolkitDataset_data_loader.py]" -->|Creates| "DTO[FileItemDTO_data_transfer_object/data_loader.py]"
    "DTO[FileItemDTO_data_transfer_object/data_loader.py]" -->|Augmented_by| "AUG[Augments_dataloader_mixins.py]"
    "DTO[FileItemDTO_data_transfer_object/data_loader.py]" -->|Captioning| "CM[CaptionMixin_dataloader_mixins.py]"
    
    "DS[AiToolkitDataset_data_loader.py]" -->|Grouped_by| "BKT[Buckets_buckets.py]"
    "BKT[Buckets_buckets.py]" -->|Batched_by| "DL[DataLoader]"
    "DL[DataLoader]" -->|Yields| "BDTO[DataLoaderBatchDTO]"
    
    "BDTO[DataLoaderBatchDTO]" -->|Input_to| "SDT[SDTrainer.calculate_loss]"
```
**Sources**: [toolkit/dataloader_mixins.py:50-53](), [toolkit/dataloader_mixins.py:130-131](), [toolkit/data_transfer_object/data_loader.py:46-59](), [extensions_built_in/sd_trainer/SDTrainer.py:18-18]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **TE** | Text Encoder | CLIP or T5 models that process prompts. [toolkit/stable_diffusion_model.py:84-87]() |
| **VAE** | Variational Autoencoder | Compresses images into latents. [toolkit/stable_diffusion_model.py:81-81]() |
| **DTO** | Data Transfer Object | Lightweight objects for passing data. [toolkit/data_transfer_object/data_loader.py:46-59]() |
| **SNR** | Signal-to-Noise Ratio | Used for loss weighting. [extensions_built_in/sd_trainer/SDTrainer.py:29-30]() |
| **CFG** | Classifier-Free Guidance | Scaling factor for prompt adherence. [toolkit/config_modules.py:89-89]() |
| **LPIPS** | Learned Perceptual Image Patch Similarity | Perceptual loss used in VAE training. [extensions_built_in/sd_trainer/SDTrainer.py:38-39]() |
| **EMA** | Exponential Moving Average | Maintains a stable set of weights for inference. [extensions_built_in/sd_trainer/SDTrainer.py:35-35]() |
| **DOP** | Diff Output Preservation | Prior preservation technique using trigger word replacement. [extensions_built_in/sd_trainer/SDTrainer.py:92-102]()

**Sources**: [toolkit/stable_diffusion_model.py:81-87](), [toolkit/config_modules.py:89-89](), [extensions_built_in/sd_trainer/SDTrainer.py:29-39](), [extensions_built_in/sd_trainer/SDTrainer.py:92-102]()