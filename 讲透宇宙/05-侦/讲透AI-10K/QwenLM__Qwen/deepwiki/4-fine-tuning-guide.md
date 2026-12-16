<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen · page 4 Fine-tuning Guide · fetched 2026-11-19 -->

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [finetune.py](finetune.py)

</details>



This guide explains how to fine-tune Qwen models to adapt them for specific tasks and domains. It covers the different fine-tuning approaches, data preparation, performance considerations, and working with fine-tuned models.

For information about using fine-tuned models for inference, see [Inference Guide](#3).

## Overview of Fine-tuning Methods

Qwen supports three primary fine-tuning approaches, each offering different trade-offs between performance, memory efficiency, and training speed:

```mermaid
flowchart TD
    Data["Training Data (JSON)"] --> FT["Fine-tuning Options"]
    
    FT --> Full["Full-parameter Tuning"]
    FT --> LoRA["LoRA Fine-tuning"]
    FT --> QLoRA["Q-LoRA Fine-tuning"]
    
    Full --> DS["DeepSpeed ZeRO-3"]
    LoRA --> Single["Single GPU"]
    LoRA --> Multi["Multi-GPU (DeepSpeed)"]
    QLoRA --> QSingle["Single GPU"]
    QLoRA --> QMulti["Multi-GPU (DeepSpeed)"]
    
    DS --> SaveFull["Save Full Model"]
    Single --> SaveAdapter["Save LoRA Adapter"]
    Multi --> SaveAdapter
    QSingle --> SaveAdapter
    QMulti --> SaveAdapter
    
    SaveAdapter --> MergeOption["Optional: Merge with Base Model"]
    
    SaveFull --> Deploy["Deployment"]
    SaveAdapter --> Deploy
    MergeOption --> Deploy
```

Sources: [README.md:620-647](), [finetune.py:256-371]()

### Methods Comparison

| Method | Updates | Memory Usage | Best For | Limitations |
|--------|---------|--------------|----------|-------------|
| Full-parameter | All model parameters | Highest | Maximum performance | Requires multiple high-memory GPUs |
| LoRA | Only adapter parameters | Medium | Balance of performance and efficiency | Slightly lower performance than full parameter |
| Q-LoRA | Adapter parameters with quantized base model | Lowest | Resource-constrained environments | Performance may be slightly compromised |

## Data Preparation

Before fine-tuning, you need to prepare your training data in the specific format expected by the Qwen fine-tuning scripts.

### Data Format

The training data should be organized as a JSON file containing a list of samples. Each sample includes:
- A unique `id`
- A `conversations` list containing message dictionaries with `from` and `value` fields

Example format:

```json
[
  {
    "id": "identity_0",
    "conversations": [
      {
        "from": "user",
        "value": "你好"
      },
      {
        "from": "assistant",
        "value": "我是一个语言模型，我叫通义千问。"
      }
    ]
  }
]
```

Sources: [README.md:628-644](), [finetune.py:125-176]()

### Data Processing Pipeline

```mermaid
graph TD
    subgraph "Data Preparation"
        JSON["JSON Training Data"] --> preprocess["preprocess()"]
        preprocess --> tokenize["Tokenize Conversations"]
        tokenize --> format["Format with Special Tokens"]
        format --> Dataset["SupervisedDataset or\nLazySupervisedDataset"]
    end
    
    subgraph "Training Pipeline"
        Dataset --> DataModule["make_supervised_data_module()"]
        DataModule --> Trainer["Trainer"]
        Trainer --> train["trainer.train()"]
    end
```

Sources: [finetune.py:125-254]()

## Fine-tuning Methods in Detail

### Full-parameter Fine-tuning

Full-parameter fine-tuning updates all parameters in the model during training. This approach typically yields the best performance but requires significant computational resources.

**Usage:**
```bash
bash finetune/finetune_ds.sh
```

**Key considerations:**
- Uses DeepSpeed ZeRO-3 for distributed training
- Requires multiple high-memory GPUs (e.g., at least 2 A100s for Qwen-7B)
- Supports both BF16 and FP16 for mixed-precision training
- BF16 is recommended if your hardware supports it

Sources: [README.md:654-661](), [finetune.py:283-293]()

### LoRA Fine-tuning

LoRA (Low-Rank Adaptation) fine-tunes only small adapter modules while keeping the base model frozen, significantly reducing memory requirements.

**Usage:**
```bash
# Single GPU training
bash finetune/finetune_lora_single_gpu.sh
# Distributed training
bash finetune/finetune_lora_ds.sh
```

**Key considerations:**
- When fine-tuning base models (non-chat), embedding and output layers will be automatically set as trainable
- Uses DeepSpeed ZeRO-2 by default for distributed training
- Not compatible with ZeRO-3 when fine-tuning base models with trainable embedding layers
- Absolute path for the model is recommended as LoRA saves adapter configurations referencing the original model

Sources: [README.md:663-674](), [finetune.py:330-356]()

### Q-LoRA Fine-tuning

Q-LoRA combines LoRA with 4-bit quantization, enabling fine-tuning in extremely memory-constrained environments.

**Usage:**
```bash
# Single GPU training
bash finetune/finetune_qlora_single_gpu.sh
# Distributed training
bash finetune/finetune_qlora_ds.sh
```

**Key considerations:**
- Only supports FP16 (not BF16)
- Requires loading a quantized model (like Qwen-7B-Chat-Int4)
- Not recommended if your fine-tuning introduces new special tokens
- For single-GPU training, may require installing `mpi4py`

Sources: [README.md:676-689](), [finetune.py:283-293]()

## Performance & Resource Requirements

### Memory Usage by Model Size and Method

The following table shows GPU memory requirements for different models, methods, and sequence lengths:

| Model Size | Method | Sequence Length |
|------------|--------|-----------------|
|            |        | 1024 | 2048 | 4096 | 8192 |
| 1.8B | LoRA | 6.7GB | 11.0GB | 16.2GB | 21.8GB |
| 1.8B | LoRA (emb) | 13.7GB | 15.1GB | 19.7GB | 27.7GB |
| 1.8B | Q-LoRA | 5.8GB | 7.8GB | 10.2GB | 15.8GB |
| 1.8B | Full-parameter | 43.5GB | 43.5GB | 47.1GB | 48.3GB |
| 7B | LoRA | 20.1GB | 23.8GB | 29.7GB | 36.6GB |
| 7B | LoRA (emb) | 33.7GB | 35.1GB | 39.2GB | 48.5GB |
| 7B | Q-LoRA | 11.5GB | 13.9GB | 16.9GB | 23.5GB |
| 7B | Full-parameter (2 GPUs) | 139.2GB | 162.0GB | - | - |
| 14B | LoRA | 34.6GB | 37.4GB | 42.5GB | 55.2GB |
| 14B | LoRA (emb) | 51.2GB | 54.1GB | 56.8GB | 67.7GB |
| 14B | Q-LoRA | 18.7GB | 19.9GB | 23.0GB | 27.9GB |
| 72B | LoRA + DS Zero3 (4 GPUs) | 215.4GB | 228.8GB | 249.0GB | 289.2GB |
| 72B | Q-LoRA | 61.4GB | 64.1GB | 68.0GB | 75.6GB |

Note: "LoRA (emb)" refers to LoRA with trainable embedding and output layers, needed when fine-tuning base models instead of chat models.

Sources: [README.md:796-878]()

### Training Speed Comparison

| Model Size | Method | Seconds per Iteration |
|------------|--------|----------------------|
|            |        | 1024 | 2048 | 4096 | 8192 |
| 7B | LoRA | 2.8s | 5.2s | 10.1s | 21.3s |
| 7B | Q-LoRA | 3.5s | 7.0s | 11.6s | 22.3s |
| 14B | LoRA | 4.4s | 8.4s | 17.0s | 36.0s |
| 14B | Q-LoRA | 8.2s | 11.8s | 20.1s | 38.3s |
| 72B | LoRA (4 GPUs) | 29.4s | 45.7s | 83.4s | 161.5s |
| 72B | Q-LoRA | 41.4s | 59.5s | 97.7s | 179.8s |

Sources: [README.md:796-878]()

### Hardware Recommendations

Based on the memory requirements:

| Model | Method | Minimum GPU Configuration |
|-------|--------|---------------------------|
| Qwen-1.8B | Q-LoRA | 1× 8GB GPU |
| Qwen-1.8B | LoRA | 1× 16GB GPU |
| Qwen-1.8B | Full-parameter | 1× 48GB GPU |
| Qwen-7B | Q-LoRA | 1× 16GB GPU |
| Qwen-7B | LoRA | 1× 24GB GPU |
| Qwen-7B | Full-parameter | 2× 80GB GPUs |
| Qwen-14B | Q-LoRA | 1× 24GB GPU |
| Qwen-14B | LoRA | 1× 40GB GPU |
| Qwen-72B | Q-LoRA | 1× 80GB GPU |
| Qwen-72B | LoRA | 4× 80GB GPUs |

## Working with Fine-tuned Models

### Loading Fine-tuned Models

#### Loading LoRA/Q-LoRA Adapters

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,  # path to the output directory
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:696-704]()

#### Merging LoRA Adapters with Base Models

For LoRA (not supported for Q-LoRA):

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,
    device_map="auto",
    trust_remote_code=True
).eval()

merged_model = model.merge_and_unload()
merged_model.save_pretrained(new_model_directory, max_shard_size="2048MB", safe_serialization=True)

# Save the tokenizer too
from transformers import AutoTokenizer
tokenizer = AutoTokenizer.from_pretrained(path_to_adapter, trust_remote_code=True)
tokenizer.save_pretrained(new_model_directory)
```

Sources: [README.md:710-735]()

### Quantizing Fine-tuned Models

To quantize a full-parameter fine-tuned model or a merged LoRA model:

```bash
python run_gptq.py \
    --model_name_or_path $YOUR_FINETUNED_MODEL_PATH \
    --data_path $DATA \
    --out_path $OUTPUT_PATH \
    --bits 4  # 4 for Int4; 8 for Int8
```

After quantization:
1. Copy all `*.py`, `*.cu`, `*.cpp` files and `generation_config.json` to the output path
2. Rename `gptq.safetensors` to `model.safetensors`

Sources: [README.md:742-779]()

## Multi-node Fine-tuning

For large models or to speed up training, Qwen supports multi-node fine-tuning across multiple machines.

### Configuration

To enable multi-node training, configure the following in your training script:
- `MASTER_ADDR`: IP address of the master node
- `MASTER_PORT`: Available port for communication
- `NNODES`: Total number of nodes
- `NODE_RANK`: Rank of the current node (0 for master)

### Best Practices

- DeepSpeed ZeRO-3 requires high inter-node communication bandwidth and may reduce training speed
- ZeRO-2 is recommended for multi-node fine-tuning
- Set batch size and gradient accumulation steps based on your network bandwidth
- Refer to [torchrun](https://pytorch.org/docs/stable/elastic/run.html) for more details on distributed training

Sources: [README.md:782-785]()

## Troubleshooting

### Common Issues

1. **Out of Memory Errors**
   - Reduce sequence length (`--model_max_length`)
   - Use a more memory-efficient method (e.g., switch from LoRA to Q-LoRA)
   - Enable gradient checkpointing
   - Reduce batch size or increase gradient accumulation steps

2. **Missing Files After Saving**
   - `.cu` and `.cpp` files may not be saved with the model
   - Manually copy these files from the original model directory

3. **PEFT Version Conflicts**
   - If using `peft>=0.8.0`, it may try to load the tokenizer without `trust_remote_code=True`
   - Either downgrade to `peft<0.8.0` or move tokenizer files elsewhere

4. **Training Issues with Base Models**
   - When fine-tuning base models (non-chat) with LoRA, embedding and output layers need to be trainable
   - This is handled automatically in the scripts but may need adjustment for custom setups

Sources: [README.md:699-707](), [README.md:734-736]()

### Fine-tuning Components and Flow

```mermaid
graph TD
    subgraph "Input Processing"
        JSON["JSON Training Data"] --> ParseData["JSON Parsing"]
        ParseData --> DataModule["make_supervised_data_module()"]
        DataModule --> Dataset["SupervisedDataset/\nLazySupervisedDataset"]
    end
    
    subgraph "Configuration"
        ModelArgs["ModelArguments\n- model_name_or_path"] --> Train["train()"]
        DataArgs["DataArguments\n- data_path\n- eval_data_path"] --> Train
        TrainingArgs["TrainingArguments\n- model_max_length\n- use_lora"] --> Train
        LoraArgs["LoraArguments\n- lora_r, lora_alpha\n- lora_target_modules\n- q_lora"] --> Train
    end
    
    subgraph "Model Loading & Preparation"
        Train --> LoadModel["AutoModelForCausalLM.from_pretrained()"]
        Train --> LoadTokenizer["AutoTokenizer.from_pretrained()"]
        
        LoadModel --> |"if use_lora"| ConfigLoRA["Configure LoRA"]
        ConfigLoRA --> |"if q_lora"| PrepareModel["prepare_model_for_kbit_training()"]
        PrepareModel --> ApplyPeft["get_peft_model()"]
        ConfigLoRA --> |"if not q_lora"| ApplyPeft
        
        LoadModel --> |"if not use_lora"| ModelReady["Model Ready for Training"]
        ApplyPeft --> ModelReady
    end
    
    subgraph "Training & Saving"
        Dataset --> HFTrainer["Trainer"]
        ModelReady --> HFTrainer
        LoadTokenizer --> HFTrainer
        
        HFTrainer --> RunTraining["trainer.train()"]
        RunTraining --> SaveModel["safe_save_model_for_hf_trainer()"]
    end
```

Sources: [finetune.py:40-374]()

By following this guide, you should be able to fine-tune Qwen models effectively for your specific applications, choosing the appropriate method based on your available resources and performance requirements.

---

