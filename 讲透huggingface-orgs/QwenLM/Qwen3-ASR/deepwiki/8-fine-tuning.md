<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 8 Fine-tuning · fetched 2026-11-18 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/README.md](finetuning/README.md)
- [finetuning/qwen3_asr_sft.py](finetuning/qwen3_asr_sft.py)

</details>



This page documents the process of fine-tuning Qwen3-ASR models on custom datasets. Fine-tuning adapts the pre-trained ASR models to specific domains, accents, vocabularies, or languages by training on labeled audio-text pairs.

**Scope**: This page covers data preparation, training execution, and loading fine-tuned checkpoints. For inference with pre-trained models, see [Quick Start](#3) and [Core API Reference](#4). For production deployment strategies, see [Deployment](#9).

## Overview

The fine-tuning system is implemented in the `finetuning/` directory and uses the HuggingFace Transformers `Trainer` API. The process follows a standard supervised learning workflow: prepare JSONL data files, run the training script `qwen3_asr_sft.py`, and load the resulting checkpoints for inference.

**Key Components**:
- **Training Script**: [finetuning/qwen3_asr_sft.py]() orchestrates the entire training process
- **Data Format**: JSONL files with `audio` and `text` fields
- **Training Engine**: HuggingFace `Trainer` with custom data collator
- **Output**: Standard HuggingFace checkpoint directories containing model weights and configuration

### Fine-tuning Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Input Data"
        TrainJSON["train.jsonl<br/>audio + text pairs"]
        EvalJSON["eval.jsonl<br/>(optional)"]
    end
    
    subgraph "qwen3_asr_sft.py"
        Args["parse_args()<br/>CLI arguments"]
        LoadModel["Qwen3ASRModel.from_pretrained()<br/>Load base model"]
        Patch["patch_outer_forward()<br/>Training compatibility"]
        LoadDS["load_dataset()<br/>HF datasets"]
        Preprocess["make_preprocess_fn_prefix_only()<br/>Build prefix_text"]
        Collator["DataCollatorForQwen3ASRFinetuning<br/>Batch processing + labels"]
        Trainer["CastFloatInputsTrainer<br/>Training loop"]
    end
    
    subgraph "Training Process"
        Forward["Model forward pass<br/>thinker.forward()"]
        Loss["Compute loss<br/>masked labels"]
        Backward["Backpropagation"]
        Update["Optimizer step"]
    end
    
    subgraph "Output Checkpoints"
        CKPT["checkpoint-{step}/<br/>pytorch_model.bin<br/>config.json<br/>etc."]
        Callback["MakeEveryCheckpointInferableCallback<br/>Copy HF files"]
    end
    
    TrainJSON --> LoadDS
    EvalJSON --> LoadDS
    Args --> LoadModel
    Args --> Trainer
    
    LoadModel --> Patch
    LoadDS --> Preprocess
    Preprocess --> Collator
    
    Patch --> Trainer
    Collator --> Trainer
    
    Trainer --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Update
    Update --> CKPT
    
    Callback --> CKPT
    
    style Collator fill:#f9f9f9
    style Trainer fill:#f9f9f9
    style CKPT fill:#e8e8e8
```

**Sources**: [finetuning/qwen3_asr_sft.py:1-328](), [finetuning/README.md:1-155]()

---

## Prerequisites

Before fine-tuning, ensure the following dependencies are installed:

| Package | Purpose | Installation |
|---------|---------|--------------|
| `qwen-asr` | Base ASR package with models and processor | `pip install -U qwen-asr` |
| `datasets` | HuggingFace datasets for loading JSONL | `pip install -U datasets` |
| `flash-attn` | (Recommended) Memory optimization | `pip install -U flash-attn --no-build-isolation` |

**FlashAttention 2 Notes**:
- Reduces GPU memory usage and speeds up training
- Requires compatible hardware (Ampere or newer for NVIDIA)
- Only works with `torch.float16` or `torch.bfloat16` dtypes
- On systems with limited RAM (<96GB) and many CPU cores: `MAX_JOBS=4 pip install -U flash-attn --no-build-isolation`

**Sources**: [finetuning/README.md:5-26]()

---

## Data Preparation

Fine-tuning data must be provided as JSONL (JSON Lines) files, where each line is a JSON object representing one training example.

### JSONL Format Specification

Each JSON object must contain:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `audio` | string | Yes | Absolute or relative path to a WAV audio file |
| `text` | string | Yes | Target transcription text with optional language prefix |
| `prompt` | string | No | Custom system prompt (rarely used) |

**Example JSONL File**:
```jsonl
{"audio":"/data/wavs/utt0001.wav","text":"language English<asr_text>This is a test sentence."}
{"audio":"/data/wavs/utt0002.wav","text":"language English<asr_text>Another example."}
{"audio":"/data/wavs/utt0003.wav","text":"language Chinese<asr_text>中文测试数据。"}
```

### Text Format and Language Prefix

The `text` field follows a specific template format processed by the model's chat template:

**With Language Information**:
```
language English<asr_text>The actual transcription text.
language Chinese<asr_text>实际转录文本。
```

**Without Language Information**:
```
language None<asr_text>Transcription when language is unknown.
```

**Important**: The language prefix is optional but recommended:
- **Include language prefix** when you know the language - this improves model accuracy and language detection capability
- **Use `language None`** when the language is unknown or unlabeled - the model will not learn language detection from these examples

### Data Preprocessing in Code

The preprocessing pipeline is implemented in [finetuning/qwen3_asr_sft.py:89-111]():

```mermaid
flowchart LR
    subgraph "Raw JSONL"
        Raw["audio: path<br/>text: target<br/>prompt: (optional)"]
    end
    
    subgraph "make_preprocess_fn_prefix_only()"
        BuildMsg["build_prefix_messages()<br/>Create chat messages"]
        ApplyTemplate["processor.apply_chat_template()<br/>Generate prefix_text"]
    end
    
    subgraph "Preprocessed Data"
        Proc["audio: path<br/>text: target<br/>prefix_text: tokenized<br/>prompt: original"]
    end
    
    Raw --> BuildMsg
    BuildMsg --> ApplyTemplate
    ApplyTemplate --> Proc
    
    style ApplyTemplate fill:#f9f9f9
```

The `prefix_text` is the tokenized prompt that appears before the target transcription in the training sequence. During training, only tokens after the prefix are included in the loss calculation (see [finetuning/qwen3_asr_sft.py:142-150]()).

**Sources**: [finetuning/README.md:27-51](), [finetuning/qwen3_asr_sft.py:89-111]()

---

## Training Process

### Data Collation and Label Masking

The `DataCollatorForQwen3ASRFinetuning` class ([finetuning/qwen3_asr_sft.py:114-154]()) performs batch-level processing:

```mermaid
flowchart TD
    subgraph "Input Features"
        Features["List of examples<br/>audio, prefix_text, target"]
    end
    
    subgraph "DataCollatorForQwen3ASRFinetuning.__call__()"
        LoadAudio["load_audio()<br/>Load WAV files"]
        Concat["Concatenate<br/>prefix_text + target + EOS"]
        ProcessFull["processor(text=full, audio)<br/>Full sequence encoding"]
        ProcessPrefix["processor(text=prefix, audio)<br/>Prefix-only encoding"]
        MaskLabels["Mask prefix tokens<br/>labels[:prefix_len] = -100"]
        MaskPad["Mask padding tokens<br/>labels[labels==pad_id] = -100"]
    end
    
    subgraph "Output Batch"
        Batch["input_ids<br/>attention_mask<br/>input_features<br/>feature_attention_mask<br/>labels (masked)"]
    end
    
    Features --> LoadAudio
    LoadAudio --> Concat
    Concat --> ProcessFull
    Concat --> ProcessPrefix
    ProcessFull --> MaskLabels
    ProcessPrefix --> MaskLabels
    MaskLabels --> MaskPad
    MaskPad --> Batch
    
    style MaskLabels fill:#f9f9f9
    style MaskPad fill:#f9f9f9
```

**Label Masking Strategy**:
1. Encode the full sequence (prefix + target + EOS token)
2. Encode only the prefix to determine its length
3. Set `labels[:prefix_len] = -100` to exclude prefix from loss
4. Set `labels[pad_token_id] = -100` to exclude padding from loss

This ensures the model is only trained to predict the transcription text, not the prompt or padding.

**Sources**: [finetuning/qwen3_asr_sft.py:114-154]()

### Model Patching for Training

The base `Qwen3ASRModel` wrapper is designed for inference. To make it training-compatible, the script patches the model's forward method ([finetuning/qwen3_asr_sft.py:31-62]()):

```python
# Conceptual illustration - do not copy
def patch_outer_forward(model):
    # Redirect model.forward() to model.thinker.forward()
    # This exposes the underlying language model's training interface
```

The `thinker` attribute refers to the underlying language model component that supports the standard training interface with `labels` parameter for loss computation.

**Sources**: [finetuning/qwen3_asr_sft.py:31-62](), [finetuning/qwen3_asr_sft.py:257-258]()

### Single-GPU Training

**Basic Command**:
```bash
python qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --save_steps 200 \
  --save_total_limit 5
```

**Key Parameters**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model_path` | `Qwen/Qwen3-ASR-1.7B` | HuggingFace model ID or local path |
| `--train_file` | `train.jsonl` | Path to training JSONL file |
| `--eval_file` | `""` | Optional validation JSONL file |
| `--output_dir` | `./qwen3-asr-finetuning-out` | Directory for checkpoints |
| `--batch_size` | `32` | Per-device training batch size |
| `--grad_acc` | `4` | Gradient accumulation steps |
| `--lr` | `2e-5` | Learning rate |
| `--epochs` | `1` | Number of training epochs |
| `--save_steps` | `200` | Save checkpoint every N steps |
| `--save_total_limit` | `5` | Keep only last N checkpoints |

**Effective Batch Size**: `batch_size × grad_acc = 32 × 4 = 128` examples per optimization step.

**Sources**: [finetuning/README.md:52-65](), [finetuning/qwen3_asr_sft.py:203-239]()

### Multi-GPU Training with torchrun

For distributed training across multiple GPUs:

```bash
export CUDA_VISIBLE_DEVICES=0,1
torchrun --nproc_per_node=2 qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --save_steps 200
```

**Configuration**:
- `CUDA_VISIBLE_DEVICES=0,1` - Use GPUs 0 and 1
- `--nproc_per_node=2` - Launch 2 processes (one per GPU)
- Effective batch size: `2 GPUs × 32 batch_size × 4 grad_acc = 256`

The script automatically detects distributed training through PyTorch's distributed environment variables and configures the `Trainer` accordingly ([finetuning/qwen3_asr_sft.py:277-302]()).

**Sources**: [finetuning/README.md:70-83](), [finetuning/qwen3_asr_sft.py:277-302]()

### Advanced Training Options

**DataLoader Configuration**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--num_workers` | `4` | Number of data loading worker processes |
| `--pin_memory` | `1` | Pin memory for faster GPU transfer |
| `--persistent_workers` | `1` | Keep workers alive between epochs |
| `--prefetch_factor` | `2` | Samples prefetched per worker |

**Learning Rate Scheduling**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--lr_scheduler_type` | `linear` | Scheduler type (`linear`, `cosine`, etc.) |
| `--warmup_ratio` | `0.02` | Fraction of training for warmup |

**Checkpoint Management**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--save_strategy` | `steps` | Save policy (`steps` or `epoch`) |
| `--save_steps` | `200` | Checkpoint frequency |
| `--save_total_limit` | `5` | Maximum checkpoints to keep |

**Sources**: [finetuning/qwen3_asr_sft.py:224-233](), [finetuning/README.md:126-155]()

### Resume Training

The training script supports two methods for resuming interrupted training:

**Option A: Explicit Checkpoint Path**:
```bash
python qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --resume_from ./qwen3-asr-finetuning-out/checkpoint-200
```

**Option B: Automatic Latest Checkpoint**:
```bash
python qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --resume 1
```

The `find_latest_checkpoint()` function ([finetuning/qwen3_asr_sft.py:67-81]()) scans the output directory for checkpoint directories matching the pattern `checkpoint-{step}` and selects the one with the highest step number.

**Sources**: [finetuning/README.md:85-103](), [finetuning/qwen3_asr_sft.py:67-81](), [finetuning/qwen3_asr_sft.py:314-323]()

---

## Checkpoint Structure

### Directory Layout

After training, the output directory contains checkpoint subdirectories:

```
qwen3-asr-finetuning-out/
├── checkpoint-200/
│   ├── model.safetensors          # Model weights
│   ├── config.json                # Model configuration
│   ├── generation_config.json     # Generation parameters
│   ├── preprocessor_config.json   # Audio preprocessing config
│   ├── processor_config.json      # Processor configuration
│   ├── tokenizer_config.json      # Tokenizer configuration
│   ├── tokenizer.json             # Tokenizer vocabulary
│   ├── special_tokens_map.json    # Special token mappings
│   ├── chat_template.json         # Chat template
│   ├── merges.txt                 # BPE merges
│   ├── vocab.json                 # Vocabulary
│   ├── optimizer.pt               # Optimizer state
│   ├── scheduler.pt               # LR scheduler state
│   └── trainer_state.json         # Training state
├── checkpoint-400/
│   └── ...
└── runs/                          # TensorBoard logs (if enabled)
```

### Making Checkpoints Inferable

The `MakeEveryCheckpointInferableCallback` ([finetuning/qwen3_asr_sft.py:187-201]()) ensures each checkpoint is self-contained and can be loaded for inference. It copies required HuggingFace configuration files from the base model to each checkpoint:

```mermaid
flowchart LR
    subgraph "Training"
        Save["Trainer saves<br/>model weights"]
    end
    
    subgraph "MakeEveryCheckpointInferableCallback.on_save()"
        Detect["Process 0 only<br/>(avoid race conditions)"]
        CopyFiles["copy_required_hf_files_for_qwen_asr()<br/>Copy config files"]
    end
    
    subgraph "Checkpoint"
        Complete["checkpoint-{step}/<br/>Complete standalone checkpoint"]
    end
    
    Save --> Detect
    Detect --> CopyFiles
    CopyFiles --> Complete
    
    style CopyFiles fill:#f9f9f9
```

**Files Copied** ([finetuning/qwen3_asr_sft.py:167-185]()):
- `config.json`, `generation_config.json`
- `preprocessor_config.json`, `processor_config.json`
- `tokenizer_config.json`, `tokenizer.json`
- `special_tokens_map.json`, `chat_template.json`
- `merges.txt`, `vocab.json`

This allows checkpoints to be loaded directly with `Qwen3ASRModel.from_pretrained()` without referencing the original base model.

**Sources**: [finetuning/qwen3_asr_sft.py:167-201]()

---

## Using Fine-tuned Models

### Loading Checkpoints for Inference

Fine-tuned checkpoints are loaded using the same API as pre-trained models:

```python
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "qwen3-asr-finetuning-out/checkpoint-200",
    dtype=torch.bfloat16,
    device_map="cuda:0",
)

results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
)

print(results[0].language)  # e.g., "English"
print(results[0].text)      # Transcription text
```

**Key Points**:
- Use the checkpoint directory path (e.g., `checkpoint-200`) as the model path
- All standard inference features work: batch processing, timestamp generation, streaming (with vLLM backend)
- The checkpoint includes all necessary configuration files for standalone operation

**Sources**: [finetuning/README.md:105-123]()

### Checkpoint Selection

When multiple checkpoints exist, consider:

1. **Validation Loss**: If `--eval_file` was provided, check `trainer_state.json` for evaluation metrics
2. **Step Number**: Later checkpoints may perform better if training converged
3. **Domain Testing**: Evaluate on representative test data from your target domain

The `--save_total_limit` parameter ([finetuning/qwen3_asr_sft.py:233]()) automatically manages checkpoint disk usage by deleting older checkpoints when the limit is exceeded.

**Sources**: [finetuning/qwen3_asr_sft.py:233](), [finetuning/qwen3_asr_sft.py:277-302]()

### Integration with Production Systems

Fine-tuned checkpoints can be used in all deployment scenarios:

| Deployment Method | Checkpoint Usage |
|-------------------|------------------|
| **Python API** | Pass checkpoint path to `from_pretrained()` |
| **vLLM Backend** | Pass checkpoint path to `Qwen3ASRModel.LLM()` |
| **CLI Tools** | Use `--model-path checkpoint-200` argument |
| **API Server** | Start `qwen-asr-serve` with checkpoint path |

For deployment details, see [Deployment](#9).

**Sources**: [finetuning/README.md:105-123]()

---

## Complete Training Example

This script demonstrates a full training workflow with evaluation and optimized data loading:

```bash
#!/usr/bin/env bash
set -e

export CUDA_VISIBLE_DEVICES=0,1

MODEL_PATH="Qwen/Qwen3-ASR-1.7B"
TRAIN_FILE="./train.jsonl"
EVAL_FILE="./eval.jsonl"
OUTPUT_DIR="./qwen3-asr-finetuning-out"

torchrun --nproc_per_node=2 qwen3_asr_sft.py \
  --model_path ${MODEL_PATH} \
  --train_file ${TRAIN_FILE} \
  --eval_file ${EVAL_FILE} \
  --output_dir ${OUTPUT_DIR} \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --log_steps 10 \
  --save_strategy steps \
  --save_steps 200 \
  --save_total_limit 5 \
  --num_workers 2 \
  --pin_memory 1 \
  --persistent_workers 1 \
  --prefetch_factor 2
```

**Configuration Rationale**:
- **2 GPUs**: Doubles throughput with 2× effective batch size
- **32 batch size × 4 grad_acc**: Effective batch size of 256 per optimization step
- **2e-5 learning rate**: Conservative for stable fine-tuning
- **2 workers**: Balance between CPU overhead and data loading speed
- **pin_memory + persistent_workers**: Optimize GPU transfer and reduce startup overhead

**Sources**: [finetuning/README.md:125-155]()

---

## Training Configuration Reference

### Complete Parameter List

The `parse_args()` function ([finetuning/qwen3_asr_sft.py:203-239]()) defines all available command-line arguments:

| Category | Parameters |
|----------|------------|
| **Paths** | `--model_path`, `--train_file`, `--eval_file`, `--output_dir` |
| **Audio** | `--sr` (sampling rate, default: 16000) |
| **Training** | `--batch_size`, `--grad_acc`, `--lr`, `--epochs`, `--log_steps` |
| **Scheduling** | `--lr_scheduler_type`, `--warmup_ratio` |
| **DataLoader** | `--num_workers`, `--pin_memory`, `--persistent_workers`, `--prefetch_factor` |
| **Checkpointing** | `--save_strategy`, `--save_steps`, `--save_total_limit` |
| **Resume** | `--resume_from`, `--resume` |

### Training Arguments Mapping

The CLI arguments are mapped to HuggingFace `TrainingArguments` ([finetuning/qwen3_asr_sft.py:277-302]()):

```mermaid
flowchart LR
    subgraph "CLI Arguments"
        CLI["parse_args()<br/>Command-line params"]
    end
    
    subgraph "TrainingArguments"
        TA["output_dir<br/>per_device_train_batch_size<br/>gradient_accumulation_steps<br/>learning_rate<br/>num_train_epochs<br/>logging_steps<br/>save_strategy<br/>save_steps<br/>bf16/fp16<br/>ddp_find_unused_parameters"]
    end
    
    subgraph "CastFloatInputsTrainer"
        Trainer["Custom trainer<br/>Auto-cast inputs<br/>DDP support"]
    end
    
    CLI --> TA
    TA --> Trainer
    
    style TA fill:#f9f9f9
```

**Automatic Settings**:
- **`bf16`/`fp16`**: Automatically selected based on GPU capability (Ampere+ uses bf16) ([finetuning/qwen3_asr_sft.py:248](), [finetuning/qwen3_asr_sft.py:297-298]())
- **`ddp_find_unused_parameters=False`**: Optimization for faster distributed training ([finetuning/qwen3_asr_sft.py:299]())
- **`remove_unused_columns=False`**: Preserve all dataset columns for custom collator ([finetuning/qwen3_asr_sft.py:300]())

**Sources**: [finetuning/qwen3_asr_sft.py:203-239](), [finetuning/qwen3_asr_sft.py:277-302]()

---

