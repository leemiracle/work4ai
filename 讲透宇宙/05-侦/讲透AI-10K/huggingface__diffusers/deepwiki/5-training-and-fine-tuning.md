<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/diffusers · page 5 Training and Fine-tuning · fetched 2026-11-19 -->

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/training/create_dataset.md](docs/source/en/training/create_dataset.md)
- [examples/instruct_pix2pix/train_instruct_pix2pix.py](examples/instruct_pix2pix/train_instruct_pix2pix.py)
- [examples/instruct_pix2pix/train_instruct_pix2pix_sdxl.py](examples/instruct_pix2pix/train_instruct_pix2pix_sdxl.py)
- [examples/text_to_image/train_text_to_image.py](examples/text_to_image/train_text_to_image.py)

</details>



## Purpose and Scope

This document covers the training and fine-tuning infrastructure in the `diffusers` library, including training scripts, dataset implementations, optimization techniques, and validation workflows. The training system enables users to:

- Fine-tune pre-trained diffusion models on custom datasets.
- Perform parameter-efficient fine-tuning using LoRA and DoRA.
- Personalize models with DreamBooth and Textual Inversion.
- Train specialized models like ControlNet and T2I-Adapter.

For detailed information on specific methods and architectures, see the following child pages:
- [Training Scripts Overview](#5.1) — Training script architecture, common patterns, Accelerate integration. For details, see [Training Scripts Overview](#5.1).
- [DreamBooth Training](#5.2) — DreamBooth fine-tuning, prior preservation, and class images. For details, see [DreamBooth Training](#5.2).
- [LoRA Training](#5.3) — LoRA training scripts across SDXL, SD3, Flux, and other architectures. For details, see [LoRA Training](#5.3).
- [Textual Inversion](#5.4) — Textual inversion training and custom token embeddings. For details, see [Textual Inversion](#5.4).
- [Training Infrastructure](#5.5) — EMA, data loading, logging, validation, distillation, and distributed training. For details, see [Training Infrastructure](#5.5).

Sources: [examples/dreambooth/train_dreambooth.py:1-60](), [examples/text_to_image/train_text_to_image.py:1-53]()

---

## Training Script Architecture

All training scripts in the `examples/` directory follow a consistent architecture pattern that integrates model loading, dataset preparation, training loop execution, and validation using the `accelerate` library.

### Common Script Structure

The following diagram maps the high-level training stages to specific code entities and functions found in the standard training scripts.

Diagram: Training Script Lifecycle
```mermaid
graph TB
    subgraph "Initialization Phase"
        ParseArgs["parse_args()<br/>argparse.ArgumentParser"]
        SetupAccel["Accelerator Setup<br/>accelerate.Accelerator"]
    end

    subgraph "Component Loading"
        LoadModels["DiffusionPipeline.from_pretrained()<br/>UNet2DConditionModel<br/>AutoencoderKL"]
        SetupOpt["diffusers.optimization.get_scheduler()<br/>torch.optim.AdamW"]
    end

    subgraph "Data Pipeline"
        PrepareData["Dataset Classes<br/>DreamBoothDataset<br/>TextualInversionDataset"]
        DataLoader["torch.utils.data.DataLoader"]
    end

    subgraph "Execution"
        PrepareAccel["accelerator.prepare()<br/>Model/Optimizer/Dataloader Wrap"]
        TrainLoop["Training Loop<br/>accelerator.backward(loss)<br/>optimizer.step()"]
        Validation["log_validation()<br/>Inference for Monitoring"]
    end

    subgraph "Output"
        SaveModel["save_pretrained()<br/>safetensors.torch.save_file()"]
        ModelCard["save_model_card()<br/>diffusers.utils.hub_utils"]
    end

    ParseArgs --> SetupAccel
    SetupAccel --> LoadModels
    LoadModels --> PrepareData
    PrepareData --> DataLoader
    DataLoader --> SetupOpt
    SetupOpt --> PrepareAccel
    PrepareAccel --> TrainLoop
    TrainLoop --> Validation
    Validation --> TrainLoop
    TrainLoop --> SaveModel
    SaveModel --> ModelCard
```

Sources: [examples/dreambooth/train_dreambooth.py:807-1200](), [examples/text_to_image/train_text_to_image.py:528-1045](), [examples/textual_inversion/textual_inversion.py:190-250]()

### Script Categories

| Script Type           | Purpose                           | Example Script                   | Parameters Trained                                           |
|----------------------|---------------------------------|---------------------------------|------------------------------------------------------------|
| **Full Fine-tuning**   | Train all model parameters       | `train_text_to_image.py`         | `UNet2DConditionModel`, optionally Text Encoder            |
| **DreamBooth**         | Few-shot subject personalization | `train_dreambooth.py`            | UNet + Text Encoder with prior preservation                 |
| **LoRA Fine-tuning**   | Parameter-efficient adaptation   | `train_text_to_image_lora.py`    | Low-rank matrices injected via `peft`                       |
| **DreamBooth LoRA**    | Personalization with LoRA        | `train_dreambooth_lora.py`       | LoRA adapters in UNet/Text Encoder                          |
| **Textual Inversion**  | Learn new concept embeddings     | `textual_inversion.py`           | `text_encoder.get_input_embeddings()`                       |
| **Unconditional**      | Train from scratch/Fine-tune     | `train_unconditional.py`         | `UNet2DModel`                                               |

Sources: [examples/dreambooth/train_dreambooth.py:1-60](), [examples/text_to_image/train_text_to_image_lora.py:16-58](), [examples/textual_inversion/textual_inversion.py:1-60]()

For further details, see [Training Scripts Overview](#5.1).

---

## Training Methods Overview

### Conceptual Model to Code Mapping

This diagram illustrates how different training strategies interact with the core code components of a diffusion system.

Diagram: Training Strategy Mapping
```mermaid
graph LR
    subgraph "Model Components (Code Entities)"
        UNet["UNet2DConditionModel"]
        TE["CLIPTextModel / T5EncoderModel"]
        VAE["AutoencoderKL"]
    end

    subgraph "Training Strategies"
        FT["Full Fine-tuning<br/>(unet.train())"]
        LoRA["LoRA Training<br/>(LoraConfig + peft)"]
        TI["Textual Inversion<br/>(Embedding weight updates)"]
    end

    FT --> UNet
    FT --> TE
    LoRA -.->|"Injects Adapters"| UNet
    LoRA -.->|"Injects Adapters"| TE
    TI -->|"Modifies"| TE
    VAE -.->|"Encodes/Decodes"| FT
```

Sources: [examples/dreambooth/train_dreambooth_lora.py:38-56](), [examples/textual_inversion/textual_inversion.py:175-188](), [src/diffusers/training_utils.py:22-24]()

### Method Comparison

| Method             | Parameters            | Memory            | Training Time | Use Case                              |
|--------------------|----------------------|-------------------|---------------|-------------------------------------|
| **Full Fine-tuning** | All (~1B)            | High (24GB+)      | Slow          | Domain adaptation (e.g., Anime, Medical) |
| **LoRA**            | ~1M - 10M             | Low (12GB)        | Fast          | Style transfer, specific character learning |
| **DreamBooth**      | All (~1B)              | High (24GB+)      | Medium        | Subject personalization (3-5 images)      |
| **Textual Inversion** | ~1k–4k params         | Minimal (8GB)      | Very Fast     | Single concept/object learning          |

For specific implementation details, refer to:
- [DreamBooth Training](#5.2)
- [LoRA Training](#5.3)
- [Textual Inversion](#5.4)

Sources: [examples/dreambooth/train_dreambooth.py:1-60](), [examples/text_to_image/train_text_to_image_lora.py:16-58]()

---

## Dataset Implementation

Datasets in `diffusers` training examples leverage 🤗 `datasets` and `torchvision.transforms` to prepare images and captions. 

- **DreamBoothDataset**: Loads instance images representing the subject and optional class images for prior preservation. For details, see [DreamBooth Training](#5.2) [examples/dreambooth/train_dreambooth.py:611-707]().
- **TextualInversionDataset**: Generates training samples by applying textual templates containing a `placeholder_token`. For details, see [Textual Inversion](#5.4) [examples/textual_inversion/textual_inversion.py:507-590]().

Sources: [docs/source/en/training/create_dataset.md:1-84](), [examples/dreambooth/train_dreambooth.py:611-707](), [examples/textual_inversion/textual_inversion.py:507-590]()

---

## Training Infrastructure

The training subsystem relies on robust infrastructure utilities provided in `diffusers.training_utils` and `accelerate`:

- **Accelerate Integration**: `accelerator.prepare()` handles multi-GPU and mixed-precision wrapping [examples/dreambooth/train_dreambooth.py:814-858]().
- **Signal-to-Noise Ratio Weighting**: `compute_snr` adjusts loss terms for improved training stability [src/diffusers/training_utils.py:81-115]().
- **Exponential Moving Average (EMA)**: `EMAModel` maintains smoothed weights for robust inference [src/diffusers/training_utils.py:26]().
- **Learning Rate Scheduling**: `get_scheduler` configures cosine, linear, and warmup schedules [examples/dreambooth/train_dreambooth.py:55]().

For deep dives into distributed setups, EMA, validation loops, and distillation pipelines, see [Training Infrastructure](#5.5).

Sources: [src/diffusers/training_utils.py:26-115](), [examples/dreambooth/train_dreambooth.py:55-858]()

---

## Validation and Monitoring

Training scripts periodically execute validation routines via functions like `log_validation()` to generate sample outputs using current checkpoints. Results are tracked via TensorBoard or Weights & Biases (`wandb`). Additionally, model cards are automatically populated and saved via `save_model_card()` to assist with Hugging Face Hub publication.

Sources: [examples/dreambooth/train_dreambooth.py:72-205](), [examples/text_to_image/train_text_to_image.py:69-197]()

For further information on child topics, consult the designated child pages:
- [Training Scripts Overview](#5.1)
- [DreamBooth Training](#5.2)
- [LoRA Training](#5.3)
- [Textual Inversion](#5.4)
- [Training Infrastructure](#5.5)

---

