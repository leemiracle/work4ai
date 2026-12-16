<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VL · page 5 Fine-tuning · fetched 2026-11-18 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)

</details>



This document provides a comprehensive guide to fine-tuning the Qwen-VL models for downstream applications. Qwen-VL supports various fine-tuning approaches to accommodate different hardware constraints and use cases, including full-parameter fine-tuning, LoRA (Low-Rank Adaptation), and Q-LoRA (Quantized LoRA).

For data preparation specifics, see [Data Preparation](#5.1).

## Overview of Fine-tuning System

The Qwen-VL fine-tuning system offers a flexible framework for adapting pre-trained models to specific tasks or domains while addressing common constraints like GPU memory limitations.

### Fine-tuning Architecture

```mermaid
flowchart TD
    subgraph "Fine-tuning Methods"
        Full["Full-parameter Fine-tuning"]
        LoRA["LoRA Fine-tuning"]
        QLoRA["Q-LoRA Fine-tuning"]
    end
    
    subgraph "Main Components"
        finetuneScript["finetune.py"]
        datasets["SupervisedDataset/\nLazySupervisedDataset"]
        tokenizer["Tokenizer"]
        trainer["Trainer"]
    end
    
    subgraph "Shell Scripts"
        fullScript["finetune_ds.sh"]
        loraScript["finetune_lora_single_gpu.sh/\nfinetune_lora_ds.sh"]
        qloraScript["finetune_qlora_single_gpu.sh/\nfinetune_qlora_ds.sh"]
    end
    
    subgraph "Optimization"
        deepspeed["DeepSpeed"]
        fsdp["FSDP"]
        gradCheck["Gradient Checkpointing"]
    end
    
    finetuneScript --> datasets
    finetuneScript --> trainer
    
    fullScript --> Full
    loraScript --> LoRA
    qloraScript --> QLoRA
    
    deepspeed --> fullScript
    deepspeed --> loraScript
    deepspeed --> qloraScript
    
    fsdp --> finetuneScript
    gradCheck --> finetuneScript
```

Sources: [README.md:902-1068](), [finetune.py:1-368]()

### Fine-tuning Process Flow

```mermaid
flowchart TD
    subgraph "Input"
        jsonData["JSON Training Data"]
        modelPath["Pre-trained Model Path"]
    end
    
    subgraph "Processing"
        makeData["make_supervised_data_module"]
        dataset["SupervisedDataset"]
        preprocess["preprocess"]
        modelLoad["AutoModelForCausalLM.from_pretrained"]
    end
    
    subgraph "Training Configurations"
        modelArgs["ModelArguments"]
        dataArgs["DataArguments"]
        trainingArgs["TrainingArguments"]
        loraArgs["LoraArguments"]
    end
    
    subgraph "Training & Output"
        trainer["Trainer"]
        saveState["trainer.save_state"]
        saveModel["safe_save_model_for_hf_trainer"]
    end
    
    jsonData --> makeData
    makeData --> dataset
    dataset --> preprocess
    
    modelArgs --> modelLoad
    trainingArgs --> |"use_lora=True/False"| modelLoad
    loraArgs --> |"q_lora=True/False"| modelLoad
    
    modelPath --> modelLoad
    
    preprocess --> trainer
    modelLoad --> trainer
    
    trainer --> saveState
    trainer --> saveModel
    
    saveModel --> |"Full-parameter"| fullModel["Complete Model"]
    saveModel --> |"LoRA/Q-LoRA"| adapterModel["Adapter Parameters"]
```

Sources: [finetune.py:254-364]()

## Setup Requirements

Before fine-tuning, ensure you have the necessary dependencies installed:

```bash
pip install -r requirements.txt
```

For DeepSpeed-based fine-tuning methods, install DeepSpeed:

```bash
pip install deepspeed
```

Sources: [README.md:902-910]()

## Data Format

The training data should be formatted as a JSON file containing a list of samples. Each sample is a dictionary with an `id` and `conversations` list:

```json
[
  {
    "id": "sample_1",
    "conversations": [
      {
        "from": "user",
        "value": "Picture 1: <img>path/to/image.jpg</img>\nWhat's in this image?"
      },
      {
        "from": "assistant",
        "value": "The image shows a mountain landscape with a lake."
      }
    ]
  }
]
```

### Special Tokens for Vision-Language Tasks

For vision-language tasks, the following special tokens are used:

| Token | Purpose |
|-------|---------|
| `<img>...</img>` | Encloses image paths or URLs |
| `<ref>...</ref>` | Identifies text description for bounding boxes |
| `<box>...</box>` | Defines bounding box coordinates |

Images are referenced using the format: `Picture id: <img>img_path</img>\n{your prompt}`, where `id` indicates the position of the image in the conversation.

Bounding box coordinates use the format: `<box>(x1,y1),(x2,y2)</box>`, where coordinates are normalized values in the range `[0, 1000)`.

Sources: [README.md:911-970]()

## Fine-tuning Methods

### Full-parameter Fine-tuning

Full-parameter fine-tuning updates all parameters of the language model during training. In the Qwen-VL implementation, freezing the vision transformer (ViT) parameters while fine-tuning the language model has shown better performance.

To run full-parameter fine-tuning:

```bash
sh finetune/finetune_ds.sh
```

This script uses DeepSpeed for distributed training. The `--fix_vit` parameter (set to `True` by default) freezes the ViT parameters.

Sources: [README.md:977-986](), [finetune.py:310-315]()

### LoRA Fine-tuning

LoRA (Low-Rank Adaptation) only updates adapter layer parameters while keeping the original model layers frozen. This significantly reduces memory and computation costs.

To run LoRA fine-tuning:

```bash
# Single GPU training
sh finetune/finetune_lora_single_gpu.sh
# Distributed training
sh finetune/finetune_lora_ds.sh
```

LoRA configurations are defined through the `LoraArguments` class in `finetune.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lora_r` | 64 | Rank of the LoRA adapter |
| `lora_alpha` | 16 | Scaling factor for the adapter |
| `lora_dropout` | 0.05 | Dropout rate for the adapter |
| `lora_target_modules` | `["c_attn", "attn.c_proj", "w1", "w2"]` | Target modules for adaptation |

When fine-tuning base models (not chat models), the embedding and output layers are set as trainable to handle special tokens, but this increases memory usage.

Sources: [README.md:987-999](), [finetune.py:53-64]()

### Q-LoRA Fine-tuning

Q-LoRA (Quantized LoRA) uses a quantized language model along with techniques like paged attention to further reduce memory requirements.

To run Q-LoRA fine-tuning:

```bash
# Single GPU training
sh finetune/finetune_qlora_single_gpu.sh
# Distributed training
sh finetune/finetune_qlora_ds.sh
```

Q-LoRA works best with the provided quantized chat models (e.g., Qwen-VL-Chat-Int4). Unlike standard LoRA:
- Only supports FP16 precision (not BF16)
- Cannot effectively handle new special tokens since quantized model layers aren't trainable

Sources: [README.md:1001-1013](), [finetune.py:282-308]()

## Using Fine-tuned Models

### Loading LoRA/Q-LoRA Adapters

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,  # path to the output directory
    device_map="auto",
    trust_remote_code=True
).eval()
```

### Merging LoRA Adapters (Not Supported for Q-LoRA)

To merge LoRA adapters with the base model to create a standalone model:

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,
    device_map="auto",
    trust_remote_code=True
).eval()

merged_model = model.merge_and_unload()
merged_model.save_pretrained(new_model_directory, max_shard_size="2048MB", safe_serialization=True)
```

Sources: [README.md:1016-1045]()

## Memory and Performance Considerations

The fine-tuning system has been profiled to provide guidance on memory requirements and training speed for different methods.

### Memory Usage and Training Speed (A100-80G GPU)

| Method | Sequence Length | Memory Usage | Training Speed |
|--------|----------------|--------------|---------------|
| LoRA (Base) | 384 | 37.1GB | 2.3s/iteration |
| LoRA (Base) | 2048 | 38.7GB | 6.1s/iteration |
| LoRA (Chat) | 384 | 23.3GB | 2.2s/iteration |
| LoRA (Chat) | 2048 | 27.3GB | 5.9s/iteration |
| Q-LoRA | 384 | 17.0GB | 4.2s/iteration |
| Q-LoRA | 2048 | 19.3GB | 7.9s/iteration |

**Note**: "LoRA (Base)" refers to fine-tuning the base model which requires training the embedding and output layer. "LoRA (Chat)" has no trainable embedding and output layer, resulting in lower memory usage.

This profiling used a single A100-SXM4-80G GPU with batch size 1 and gradient accumulation of 8, with CUDA 11.8 and PyTorch 2.0.

Sources: [README.md:1048-1069]()

## Implementation Details

The fine-tuning system is implemented in `finetune.py`, with several key components:

1. **Argument Classes**: 
   - `ModelArguments`: Model path configuration
   - `DataArguments`: Training and evaluation data paths
   - `TrainingArguments`: Training parameters including max length, precision, etc.
   - `LoraArguments`: LoRA-specific parameters

2. **Dataset Classes**:
   - `SupervisedDataset`: Processes all data at initialization
   - `LazySupervisedDataset`: Processes data on-the-fly, useful for large datasets

3. **Core Functions**:
   - `preprocess()`: Formats conversations with proper tokens and templates
   - `make_supervised_data_module()`: Creates dataset objects
   - `train()`: Orchestrates the entire fine-tuning process

The initialization of the model (`AutoModelForCausalLM.from_pretrained()`) is configured differently based on the fine-tuning method, with special handling for Q-LoRA and ViT parameter freezing.

Sources: [finetune.py:23-66](), [finetune.py:178-251](), [finetune.py:297-323]()

## Tips for Optimal Fine-tuning

1. **Model Choice**:
   - For LoRA: Consider using chat models to avoid trainable embedding/output layers
   - For Q-LoRA: Use the provided Int4 models (Qwen-VL-Chat-Int4)

2. **Precision Settings**:
   - Full-parameter and LoRA: BF16 recommended if hardware supports it
   - Q-LoRA: Only FP16 is supported

3. **Memory Optimization**:
   - Adjust `--model_max_length` based on your data, memory constraints, and training speed requirements
   - For multi-GPU training, configure distributed training parameters appropriately

4. **Special Tokens**:
   - If your training involves new special tokens, avoid Q-LoRA as it cannot effectively learn them

Sources: [README.md:998-1013](), [README.md:1044-1047]()

---

