<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Large-Scale SFT Training · fetched 2026-11-19 -->

# Large-Scale SFT Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/fixed_lora_module.py](acestep/training_v2/fixed_lora_module.py)
- [acestep/training_v2/fixed_lora_module_precision_test.py](acestep/training_v2/fixed_lora_module_precision_test.py)
- [acestep/training_v2/model_loader.py](acestep/training_v2/model_loader.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/preprocess.py](acestep/training_v2/preprocess.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [acestep/training_v2/trainer_basic_loop.py](acestep/training_v2/trainer_basic_loop.py)
- [acestep/training_v2/trainer_fixed.py](acestep/training_v2/trainer_fixed.py)
- [acestep/training_v2/trainer_helpers.py](acestep/training_v2/trainer_helpers.py)
- [acestep/training_v2/trainer_helpers_test.py](acestep/training_v2/trainer_helpers_test.py)
- [acestep/training_v2/trainer_vanilla.py](acestep/training_v2/trainer_vanilla.py)
- [acestep/training_v2/ui/flows.py](acestep/training_v2/ui/flows.py)
- [acestep/training_v2/ui/wizard.py](acestep/training_v2/ui/wizard.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [train.py](train.py)

</details>



This section provides a comprehensive technical guide to performing large-scale supervised fine-tuning (SFT) on ACE-Step 1.5 models using the Muse dataset. It covers the end-to-end workflow including data preprocessing, model loading, multi-GPU distributed training, full-parameter fine-tuning (not just LoRA), and hardware/storage requirements to sustain large-scale SFT training.

---

## 1. Purpose and Scope

Large-scale supervised fine-tuning (SFT) is essential to improve ACE-Step's generation quality and adapt models to specific datasets or domains, such as the Muse music dataset. This guide explains how ACE-Step supports full fine-tuning of model parameters (including the entire decoder), leverages multi-GPU distributed data-parallel training, and structures data preprocessing and training at scale.

The training system has been designed with:

- Support for full-parameter supervised fine-tuning workflows (beyond adapter tuning).
- Efficient preprocessing pipeline converting raw audio to tensor datasets.
- Multi-GPU support via PyTorch Distributed Data Parallel (DDP), utilizing multiple GPUs and mixed precision training through Lightning Fabric or fallback loops.
- Careful VRAM and device precision management.
- CLI tools and interactive wizard for launching and monitoring training.
- Use of Muse dataset with rich metadata and text-conditioning pipelines.

---

## 2. Dataset Preparation: Muse Dataset and Preprocessing Pipeline

### Dataset Input

The training system expects dataset inputs in the form of preprocessed tensors. The Muse dataset is typically provided as raw audio files with associated captions, lyrics, and metadata stored in JSON files.

### Two-Pass Preprocessing Pipeline

Preprocessing converts raw audio plus metadata into tensor files (.pt) suitable for efficient training consumption.

- **Pass 1 (Light ~3 GB VRAM):** Loads only VAE and text encoders, encoding input audio into latent representations and tokenizing textual metadata. Produces intermediate `.tmp.pt` files.
- **Pass 2 (Heavy ~6 GB VRAM):** Loads full DIT encoder to generate final `.pt` training tensors from the intermediate files.

This sequential pass system is designed to minimize peak VRAM by loading only the necessary parts per pass.

### Key Functions and Flow

- Top-level entry: `preprocess_audio_files()` in `training_v2/preprocess.py` is called with:
  - Audio directory or dataset JSON path
  - Output directory for tensor files
  - Model checkpoint directory and variant (turbo/base/sft)
  - Device and precision settings
  - Progress and cancellation callbacks

- Internally, two private functions `_pass1_light()` and `_pass2_heavy()` implement the two stages sequentially.

- Audio discovery uses `_discover_audio_files()` scanning directories or parsing JSON entries.

- Metadata extraction and prompt building from textual captions and other dataset metadata enhance text conditioning.

- Model loading for the components used in each pass is handled by `loading_vae()`, `loading_text_encoder()` etc.

```mermaid
flowchart TD
  A[Start: Audio files (Muse Dataset)] --> B[Pass 1 - VAE + Text Encode (Light VRAM ~3GB)]
  B --> C[Intermediate ".tmp.pt" files]
  C --> D[Pass 2 - DIT Encoder (Heavy VRAM ~6GB)]
  D --> E[Final ".pt" tensors for training]
  E --> F[Training Dataset]
```

Sources: `training_v2/preprocess.py:47-159`(), `training_v2/preprocess_vae.py`(), `training_v2/preprocess_prompt.py`()

---

## 3. Model Loading for Training

Large-scale full-parameter fine-tuning requires loading the entire condition generation model, including the DiT decoder.

### Function: `load_decoder_for_training`

- Located in `training_v2/model_loader.py` lines 118-184.
- Loads the ACE-Step conditional generation model (`AceStepConditionGenerationModel`) from checkpoint directories using HuggingFace Transformers `AutoModel.from_pretrained()`.
- Supports selection among attention implementations, preferring Flash Attention 2 if available.
- Loads model into user-selected device (CPU/GPU) and precision (bf16/fp16/fp32).
- Freezes all parameters; gradients are enabled selectively by the trainer on parameters being tuned.
- Provides error handling and fallback scans for model variant folder names.

Usage example:

```python
model = load_decoder_for_training(
    checkpoint_dir="checkpoints",
    variant="sft",
    device="cuda",
    precision="bf16",
)
```

This function is the starting point for training, ensuring the full model is correctly instantiated with the right device/precision.

Sources: `training_v2/model_loader.py:118-184`()

---

## 4. Training Execution System

### Overview

The training pipeline supports:

- Full-parameter supervised fine-tuning (not limited to LoRA adapters).
- Multi-GPU distributed training using PyTorch DDP and Lightning Fabric.
- Mixed precision training with automatic selection based on hardware and user preferences.
- Continuous timestep sampling and CFG dropout as corrected training logic ("Fixed" trainer).
- CLI and wizard frontends for ease of launching and monitoring training.

### 4.1 Trainer Class: `FixedLoRATrainer`

- Found in `training_v2/trainer_fixed.py` (lines 71-377 approx.).
- Orchestrates the training process supporting both LoRA (PEFT) and LoKR (LyCORIS) adapters, with ability to do full fine-tuning.
- Uses `FixedLoRAModule` for the core per-step logic including corrected timestep sampling and CFG dropout.
- Decides automatically whether to use Lightning Fabric (preferred) for accelerator support or fallback to a basic PyTorch loop.
- Responsible for device configuration, seeding, dataset loading, checkpoint management, and progress reporting.

Typical usage pattern:

```python
trainer = FixedLoRATrainer(model, adapter_config, training_config)
for step, loss, message in trainer.train():
    print(f"Step {step}: Loss={loss} Message={message}")
```

### 4.2 Data Loading: `PreprocessedDataModule`

- Located at `training/data_module.py`, imported and used by `FixedLoRATrainer`.
- Loads preprocessed `.pt` tensors from dataset directories.
- Supports multi-worker batch loading with pin memory for efficiency.
- Configured dynamically based on CPU/GPU, num_workers, prefetch_factor, pin_memory, etc.

### 4.3 Training Configurations and Precision

- Training configuration parameters provided by `TrainingConfigV2` dataclass (defined in `training_v2/configs.py`).
- Parameters include learning rate, batch size, epochs, optimizer type, scheduler, gradient accumulation, precision, device, multi-gpu DDP strategy, etc.
- Precision selection logic is carefully designed for multi-device, mixed precision (bf16/fp16) working smoothly with automatic fallback.
- Compute dtype selection helpers (`_select_compute_dtype`) ensure hardware-optimal tensor precision.

### 4.4 Distributed Training Support

- Trainer supports multi-GPU training with the `--num-devices` argument.
- Strategy flag for "auto" or explicit "ddp" launches a distributed data parallel training session.
- Lightning Fabric simplifies distributed wrapping and scaling.
- In the absence of Lightning Fabric, falls back to basic synchronous loop.

### 4.5 Training CLI Entry Point

- The training run is typically launched via the CLI in `training_v2/cli/train_fixed.py`.
- The CLI uses the `FixedLoRATrainer`, configuring adapters, models, devices, and dataset paths from CLI flags.
- Supports user interaction prompts, confirmation dialog, banner display, and training progress monitoring.
- After training completes, final checkpoints and adapter weights are saved in output directories.
- GPU memory cleanup is performed explicitly on training exit.

---

## 5. Large-Scale SFT Workflow Diagram (Bridging Natural Language to Code Entities)

```mermaid
flowchart TD
  NL_Data["Muse Dataset (Raw Audio + Metadata JSON)"]
  PreprocessCLI["training_v2/cli/train_fixed.py --preprocess"]
  preprocess_func["preprocess_audio_files()\n(training_v2/preprocess.py)"]
  pass1["Pass 1: VAE + TextEnc → .tmp.pt"]
  pass2["Pass 2: DIT Encoder → .pt tensors"]
  DataModule["PreprocessedDataModule\n(training/data_module.py)"]
  loadModel["load_decoder_for_training()\n(training_v2/model_loader.py)"]
  adapterCfg["AdapterConfig (LoRA / LoKR)\n(training_v2/configs.py)"]
  trainingCfg["TrainingConfigV2\n(training_v2/configs.py)"]
  FixedTrainer["FixedLoRATrainer.train()\n(training_v2/trainer_fixed.py)"]
  LightningFabric["Lightning Fabric (optional)\n(multi-GPU, mixed precision)"]

  NL_Data --> PreprocessCLI
  PreprocessCLI --> preprocess_func
  preprocess_func --> pass1
  pass1 --> pass2
  pass2 --> DataModule
  DataModule --> FixedTrainer
  loadModel --> FixedTrainer
  adapterCfg --> FixedTrainer
  trainingCfg --> FixedTrainer
  FixedTrainer --> LightningFabric
```

This diagram shows the flow from the natural language Muse dataset through preprocessing, model loading, adapter and training configuration, into the fixed trainer and distributed training backends.

Sources: `training_v2/cli/train_fixed.py:49-132`(), `training_v2/preprocess.py:47-159`(), `training_v2/trainer_fixed.py:71-377`(), `training_v2/model_loader.py:118-184`(), `training_v2/configs.py`()

---

## 6. Storage and Hardware Requirements

### Storage

- The Muse dataset typically contains thousands of audio tracks and corresponding metadata. Preprocessing converts these into `.pt` tensors, which occupy significant disk space.
- Expect tens or hundreds of GBs of storage for preprocessed datasets.
- Output directories store adapter weights and checkpoints, which may be several hundred MBs per save.
- Frequent checkpointing (every few epochs) enables recovery but increases storage usage.

### Hardware

- VRAM requirements vary by model variant and training batch size:
  - Base ACE-Step 1.5 models (turbo/base/sft) typically require GPUs with 12+ GB VRAM for full-parameter finetuning.
  - XL variants and larger batch sizes need proportionally more VRAM.
- Multi-GPU setups (2 or more GPUs) are strongly recommended for large-scale training to reduce epoch times via distributed data parallel.
- Mixed precision (bf16/fp16) enabled by Lightning Fabric helps reduce VRAM usage and improve throughput.
- CPU-only training is possible but extremely slow and not recommended.
- VRAM monitoring and configuration logic is implemented in the CLI to prevent OOM errors.

---

## 7. Summary and Key Recommendations

- Use the provided two-pass preprocessing pipeline to prepare Muse datasets into `.pt` tensors optimized for training.
- Load models with `load_decoder_for_training()` ensuring correct device and precision.
- Configure your training with the `FixedLoRATrainer` class, using adapter configs suitable for your workflow (LoRA/LoKR/full fine-tune).
- For multi-GPU training, use the recommended Lightning Fabric backend and specify `--num-devices` and strategy options.
- Regularly checkpoint and monitor VRAM to prevent resource exhaustion.
- Use the interactive wizard or CLI for ease of configuration and launching training jobs.
- Plan hardware and storage accordingly as large-scale training can be demanding.

---

## 8. Commands and Configurations

Typical CLI invocation example for fixed (corrected) SFT training:

```bash
python -m acestep.training_v2.cli.train_fixed \
  --checkpoint-dir ./checkpoints \
  --dataset-dir ./preprocessed_tensors \
  --model-variant sft \
  --output-dir ./lora_output \
  --device cuda \
  --precision bf16 \
  --batch-size 4 \
  --epochs 50 \
  --num-devices 2 \
  --strategy ddp \
  --adapter-type lora \
  --rank 64 \
  --alpha 128 \
  --cfg-ratio 0.15 \
  --yes
```

Preprocessing command example:

```bash
python -m acestep.training_v2.cli.train_fixed --preprocess \
  --checkpoint-dir ./checkpoints \
  --audio-dir ./muse_audio \
  --tensor-output ./preprocessed_tensors \
  --model-variant sft \
  --device cuda \
  --precision bf16
```

---

# Supplemental Mermaid Diagram  
## ACE-Step Large-Scale SFT Training: Full Pipeline Code Map

```mermaid
stateDiagram-v2
    [*] --> CLI: 'training_v2/cli/train_fixed.py'
    CLI --> Preprocess: 'preprocess_audio_files() in preprocess.py'
    Preprocess --> Pass1: 'Pass 1: VAE + text encoder'
    Pass1 --> Pass2: 'Pass 2: DIT encoder'
    Pass2 --> DatasetMod: 'PreprocessedDataModule'
    CLI --> LoadModel: 'load_decoder_for_training in model_loader.py'
    CLI --> BuildConfigs: 'build_configs() in cli/config_builder.py'
    CLI --> Trainer: 'FixedLoRATrainer in trainer_fixed.py'
    Trainer --> Module: 'FixedLoRAModule in fixed_lora_module.py'
    Trainer --> Fabric: 'Lightning Fabric (optional)'
    Fabric --> DDP: 'DistributedDataParallel wrap'
    DDP --> MultiGPU: 'Multiple GPUs used'
    Trainer --> Checkpoint: 'Checkpoint saving/loading'
    Trainer --> Logger: 'TrainingLogger (tensorboard_utils.py)'
    [*] <-- Logger
```

---

## References to Key Code Files

| Area                         | Code File                                        | Lines/Sections Cited         |
|------------------------------|-------------------------------------------------|-----------------------------|
| CLI Parsing and Execution     | `training_v2/cli/train_fixed.py`                 | 49-132, 198-307             |
| Preprocessing Pipeline        | `training_v2/preprocess.py`                       | 47-159                      |
| Full Model Loading            | `training_v2/model_loader.py`                     | 118-184                     |
| Training Logic Orchestration  | `training_v2/trainer_fixed.py`                    | 71-377                      |
| Training Step Implementation  | `training_v2/fixed_lora_module.py`                | 139-513                     |
| CLI Config Builder            | `training_v2/cli/config_builder.py`               | 25-178                      |
| Training Utilities            | `training_v2/trainer_helpers.py`                   | Various                     |

---

# Summary

This completes the detailed technical documentation covering large-scale supervised fine-tuning (SFT) training workflows in ACE-Step 1.5, leveraging the Muse dataset, multi-GPU distributed training, comprehensive preprocessing, and full-parameter tuning. Users can employ the CLI or interactive wizard to preprocess datasets, configure models, and launch efficient large-scale training on modern hardware.

---

Sources:  
- `acestep/training_v2/cli/train_fixed.py:49-132`(), `acestep/training_v2/preprocess.py:47-159`(),  
- `acestep/training_v2/model_loader.py:118-184`(), `acestep/training_v2/trainer_fixed.py:71-377`(),  
- `acestep/training_v2/fixed_lora_module.py:139-513`(), `acestep/training_v2/cli/config_builder.py:25-178`()

---

