<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 7 Fine-tuning · fetched 2026-11-18 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of fine-tuning Qwen3-VL models on custom multimodal datasets. The fine-tuning framework is contained within the `qwen-vl-finetune/` directory and supports training on images, videos, and grounding tasks using various optimization strategies like DeepSpeed and LoRA.

**Related Pages:**
- For basic model usage without training, see [Quick Start Guide](#3)
- For deployment of fine-tuned models, see [Deployment](#6)
- For evaluation metrics, see [Evaluation Framework](#8.2)

**Detailed Topics in Child Pages:**
- [Fine-tuning Overview](#7.1) — Introduce the fine-tuning framework, supported model variants, parameter-efficient methods (LoRA), and when to fine-tune which components (vision/MLP/LLM).
- [Dataset Preparation](#7.2) — Explain the required dataset format (JSON/JSONL), message structure, how to include images and videos, bounding box annotations, and registering datasets in `data/__init__.py`.
- [Data Processing Pipeline](#7.3) — Document the data processing workflow including `LazySupervisedDataset`, `_build_messages`, `preprocess_qwen_visual`, label generation, data collation, and optional data packing.
- [Position Encoding and RoPE](#7.4) — Explain the 3D RoPE implementation for multimodal data, including temporal, height, and width position IDs.
- [Training Configuration](#7.5) — Document training arguments (`ModelArguments`, `DataArguments`, `TrainingArguments`), learning rate scheduling for different components, LoRA configuration, and DeepSpeed settings.
- [Training Execution](#7.6) — Explain how to launch distributed training with `torchrun`, monitor training progress, and manage checkpoints.
- [Advanced Fine-tuning Topics](#7.7) — Cover advanced topics including Flash Attention integration, custom Trainer modifications, parameter freezing strategies, and MoE-specific considerations.

**Sources:** [qwen-vl-finetune/README.md:1-25]()

---

## Framework Architecture

The fine-tuning framework is designed to handle the complexities of multimodal inputs (images and videos) while providing flexible optimization options for different model sizes, including large Mixture-of-Experts (MoE) variants.

### Directory Structure and Key Components

```mermaid
graph TB
    subgraph "qwen-vl-finetune/"
        subgraph "qwenvl/train/"
            TRAIN_QWEN["train_qwen.py<br/>Main Training Entry"]
            TRAINER["trainer.py<br/>Custom Trainer Class"]
            ARGUMENT["argument.py<br/>Argument Dataclasses"]
        end
        
        subgraph "qwenvl/data/"
            INIT["__init__.py<br/>Dataset Registry"]
            DATA_PROC["data_processor.py<br/>make_supervised_data_module"]
            ROPE2D["rope2d.py<br/>RoPE Implementations"]
        end
        
        subgraph "qwenvl/tools/"
            PACK_DATA["pack_data.py<br/>Bucket Packing"]
            BBOX["process_bbox.ipynb<br/>Grounding Format"]
        end
        
        subgraph "scripts/"
            SFT_SCRIPTS["sft_*.sh<br/>Launch Scripts"]
        end
    end
    
    subgraph "Workflow"
        RAW["Raw Dataset<br/>JSON/JSONL"]
        PREPARED["Prepared Data<br/>Registered in __init__.py"]
        TRAINED["Fine-tuned Model<br/>Checkpoints"]
    end
    
    RAW --> PACK_DATA
    RAW --> BBOX
    
    PACK_DATA --> PREPARED
    BBOX --> PREPARED
    
    PREPARED --> INIT
    INIT --> DATA_PROC
    
    SFT_SCRIPTS --> TRAIN_QWEN
    TRAIN_QWEN --> ARGUMENT
    TRAIN_QWEN --> TRAINER
    TRAIN_QWEN --> DATA_PROC
    
    TRAINER --> TRAINED
    
    style TRAIN_QWEN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TRAINER fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DATA_PROC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [qwen-vl-finetune/README.md:8-25](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:28-42]()

### Training Pipeline Data Flow

This diagram maps the logical training flow to specific code entities in the `qwenvl` package.

```mermaid
graph LR
    subgraph "Data Input"
        JSON["Dataset JSON<br/>image/video paths"]
    end
    
    subgraph "Data Processing"
        REGISTRY["data_dict<br/>in qwenvl.data.__init__"]
        PROC["make_supervised_data_module<br/>in data_processor.py"]
        ROPE["get_rope_index_3<br/>in rope2d.py"]
    end
    
    subgraph "Training Engine"
        ARGS["ModelArguments<br/>in argument.py"]
        TRAIN_FUNC["train()<br/>in train_qwen.py"]
        TRAINER_CLS["Trainer<br/>in trainer.py"]
    end
    
    subgraph "Model Components"
        VISION["model.visual<br/>tune_mm_vision"]
        MLP["model.visual.merger<br/>tune_mm_mlp"]
        LLM["model.language_model<br/>tune_mm_llm"]
    end
    
    JSON --> REGISTRY
    REGISTRY --> PROC
    PROC --> ROPE
    
    ARGS --> TRAIN_FUNC
    PROC --> TRAIN_FUNC
    TRAIN_FUNC --> TRAINER_CLS
    
    TRAINER_CLS --> VISION
    TRAINER_CLS --> MLP
    TRAINER_CLS --> LLM
```

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90](), [qwen-vl-finetune/qwenvl/train/argument.py:7-46](), [qwen-vl-finetune/qwenvl/data/data_processor.py:19-20]()

---

## Quick Start

### Minimal Training Example

1. **Prepare your dataset** in the required JSON format (see [Dataset Preparation](#7.2)):
```json
{
    "image": "images/cat.jpg",
    "conversations": [
        {"from": "human", "value": "<image>\nWhat is this?"},
        {"from": "gpt", "value": "It is a cat."}
    ]
}
```

2. **Register the dataset** in `qwenvl/data/__init__.py`:
```python
MY_DATASET = {
    "annotation_path": "/path/to/annotations.json",
    "data_path": "/path/to/images/",
}
data_dict = {"my_dataset": MY_DATASET}
```

3. **Launch training** using a provided script or `torchrun`:
```bash
torchrun --nproc_per_node=8 \
    qwenvl/train/train_qwen.py \
    --model_name_or_path Qwen/Qwen2.5-VL-3B-Instruct \
    --dataset_use my_dataset \
    --tune_mm_llm True \
    --output_dir ./output
```

**Sources:** [qwen-vl-finetune/README.md:157-210](), [qwen-vl-finetune/README.md:218-238]()

---

## Core Components

### Configuration Dataclasses
The framework utilizes specialized dataclasses to manage the complexity of multimodal training parameters:

| Dataclass | Source | Key Responsibilities |
|:---|:---|:---|
| `ModelArguments` | [qwenvl/train/argument.py:7-11]() | Selection of base model and toggling gradients for `visual`, `merger` (MLP), and `language_model` components. |
| `DataArguments` | [qwenvl/train/argument.py:14-25]() | Configuration of dataset names, resolution (`max_pixels`), video frame sampling, and data packing/flattening. |
| `TrainingArguments` | [qwenvl/train/argument.py:28-46]() | Standard training hyperparameters plus component-specific learning rates (`vision_tower_lr`, `mm_projector_lr`) and LoRA settings. |

### Component Freezing and Tuning
The `set_model` function in `train_qwen.py` manages which parts of the architecture are updated during training based on `ModelArguments`:
- **Vision Tower**: `model.visual` [qwenvl/train/train_qwen.py:68-73]()
- **Multimodal Projector**: `model.visual.merger` [qwenvl/train/train_qwen.py:75-80]()
- **Language Model**: `model.language_model` and `model.lm_head` [qwenvl/train/train_qwen.py:82-89]()

---

## Optimization Strategies

### Parameter-Efficient Fine-tuning (LoRA)
The framework integrates `peft` to support LoRA, targeting attention layers (`q_proj`, `k_proj`, `v_proj`, `o_proj`) to reduce memory overhead.
- **Implementation**: [qwenvl/train/train_qwen.py:163-178]()
- **Arguments**: `lora_enable`, `lora_r`, `lora_alpha`, `lora_dropout` [qwenvl/train/argument.py:41-45]()

### Mixture-of-Experts (MoE) Considerations
For Qwen3-VL MoE variants (e.g., `Qwen3-VL-30B-A3B-Instruct`), specific configurations are required:
- **Model Loading**: Uses `Qwen3VLMoeForConditionalGeneration` [qwenvl/train/train_qwen.py:104-109]()
- **DeepSpeed**: MoE models currently only support ZeRO-2 optimization [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:9-11]()

### Data Packing and Flattening
To improve training efficiency, the framework supports:
- **Data Flattening**: Concatenating sequences to reduce padding [qwenvl/train/argument.py:16]()
- **Data Packing**: Grouping samples into even length buckets using `tools/pack_data.py` [qwen-vl-finetune/README.md:24]()
- **Attention Patching**: When using flattening or packing, the framework replaces the standard attention class via `replace_qwen2_vl_attention_class` [qwenvl/train/train_qwen.py:141-142]()

---

## Environment and Dependencies
Fine-tuning requires a specific environment to handle Flash Attention 2 and DeepSpeed optimizations.

| Dependency | Version |
|:---|:---|
| `torch` | `2.6.0` |
| `transformers` | `4.57.0.dev0` |
| `deepspeed` | `0.17.1` |
| `flash_attn` | `2.7.4.post1` |
| `peft` | `0.17.1` |

**Sources:** [qwen-vl-finetune/README.md:26-38]()

---

## Next Steps
For detailed implementation details, proceed to the child pages:
- **[Fine-tuning Overview](#7.1)** for a deep dive into the framework logic.
- **[Dataset Preparation](#7.2)** for formatting your data correctly.
- **[Training Configuration](#7.5)** for a full reference of available arguments.

---

