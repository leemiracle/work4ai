<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-cookbook · page 6 PEFT Methods and Optimization · fetched 2026-11-19 -->

# PEFT Methods and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/README.md](src/README.md)
- [src/docs/FAQ.md](src/docs/FAQ.md)
- [src/docs/multi_gpu.md](src/docs/multi_gpu.md)
- [src/docs/single_gpu.md](src/docs/single_gpu.md)
- [src/llama_cookbook/configs/fsdp.py](src/llama_cookbook/configs/fsdp.py)
- [src/llama_cookbook/configs/training.py](src/llama_cookbook/configs/training.py)
- [src/llama_cookbook/finetuning.py](src/llama_cookbook/finetuning.py)
- [src/llama_cookbook/utils/__init__.py](src/llama_cookbook/utils/__init__.py)
- [src/llama_cookbook/utils/config_utils.py](src/llama_cookbook/utils/config_utils.py)
- [src/llama_cookbook/utils/dataset_utils.py](src/llama_cookbook/utils/dataset_utils.py)
- [src/llama_cookbook/utils/fsdp_utils.py](src/llama_cookbook/utils/fsdp_utils.py)
- [src/llama_cookbook/utils/train_utils.py](src/llama_cookbook/utils/train_utils.py)

</details>



## Introduction

This document provides a comprehensive overview of Parameter-Efficient Fine-Tuning (PEFT) methods and optimization techniques available in the Llama Cookbook. PEFT methods enable efficient fine-tuning of large language models by updating only a small subset of parameters, drastically reducing memory requirements and computational costs. This page covers the supported PEFT methods, their configuration options, integration with distributed training, and complementary optimization techniques.

For details on single-GPU fine-tuning, see [Single-GPU Fine-tuning](#2.1). For multi-GPU distributed training with PEFT, see [Multi-GPU Fine-tuning](#2.2).

Sources: [src/docs/single_gpu.md:1-129](), [src/docs/multi_gpu.md:1-199]()

## PEFT Methods Overview

PEFT methods aim to minimize the number of trainable parameters while maintaining model performance. The Llama Cookbook primarily supports the following PEFT methods:

1. **LoRA (Low-Rank Adaptation)** - Adds trainable low-rank matrices to existing weights
2. **QLoRA** - Combines LoRA with quantization for even more memory efficiency
3. **Llama Adapter** - Injects trainable parameters into specific model components (Note: not currently compatible with FSDP)

These methods reduce memory usage, enable fine-tuning on consumer-grade hardware, and facilitate faster training times compared to full parameter fine-tuning.

**PEFT Architecture in Llama Cookbook**

```mermaid
graph TD
    A["Llama Model"] --> B["PEFT Wrapper"]
    B --> C["Original Model Parameters<br>(Frozen)"]
    B --> D["PEFT Parameters<br>(Trainable)"]
    
    subgraph "PEFT Methods"
        E["LoRA<br>Module"]
        F["QLoRA<br>Module"]
        G["Llama Adapter<br>Module"]
    end
    
    D --> E
    D --> F
    D --> G
    
    H["get_peft_model()"] --> B
    I["PeftModel.from_pretrained()"] --> B
    
    J["Optimizer<br>(AdamW)"] --> D
    
    K["Original Memory Usage"] --> L["Full Fine-tuning<br>(100% parameters)"]
    K --> M["PEFT Fine-tuning<br>(<1% parameters)"]
```

Sources: [src/llama_cookbook/finetuning.py:196-221](), [src/docs/single_gpu.md:1-40]()

## Supported PEFT Methods

### LoRA (Low-Rank Adaptation)

LoRA updates pre-trained model weights by adding the product of two low-rank matrices to the original weights. This approach:
- Trains only the low-rank matrices while keeping original weights frozen
- Reduces memory requirements significantly
- Enables training on consumer hardware (e.g., a single A10 GPU)

Configuration options for LoRA include rank (default: 8), alpha (default: 16), and target modules to apply LoRA. These are specified through the `lora_config` in `peft_config.py`.

### QLoRA (Quantized LoRA)

QLoRA combines LoRA with 4-bit quantization for even greater efficiency:
- Original model weights are quantized to 4-bit precision
- LoRA parameters remain in 16-bit precision for training
- Can be enabled by setting `--peft_method lora` and `--quantization int4`

QLoRA allows fine-tuning of very large models (70B parameters) on consumer hardware that would otherwise be impossible.

### Llama Adapter

The Llama Adapter method (currently not supported with FSDP) inserts trainable adapters into the Llama model architecture.

**Note**: According to the code base, Llama Adapter is not currently compatible with FSDP distributed training.

Sources: [src/llama_cookbook/utils/config_utils.py:43-63](), [src/docs/single_gpu.md:20-22](), [src/docs/multi_gpu.md:35-37]()

## PEFT Configuration

PEFT methods are configured through the command line interface and configuration files in the Llama Cookbook. The main parameters controlling PEFT include:

```mermaid
graph LR
    A["PEFT Configuration"] --> B["--use_peft<br>Enable PEFT?"]
    A --> C["--peft_method<br>LoRA/Llama Adapter"]
    A --> D["--quantization<br>int4/int8/None"]
    A --> E["--output_dir<br>Save path"]
    
    B --> F["training.py<br>use_peft param"]
    C --> G["peft_config.py<br>Method configs"]
    D --> H["quantization_config.py<br>BitsAndBytesConfig"]
    
    G --> I["LoraConfig"]
    G --> J["AdaptionPromptConfig"]
    
    K["--from_peft_checkpoint<br>Resume training"] --> L["PeftModel.from_pretrained()"]
```

The main configuration files and their roles:

1. `training.py` - Contains the main training configuration including PEFT settings
2. `peft.py` - Contains specific configurations for different PEFT methods (LoRA parameters, etc.)
3. `quantization_config.py` - Configuration for quantization to complement PEFT methods

PEFT configuration is typically passed to the finetuning script:

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --model_name /path/to/model
```

Sources: [src/llama_cookbook/configs/training.py:8-51](), [src/llama_cookbook/finetuning.py:197-219](), [src/llama_cookbook/utils/config_utils.py:43-63]()

## Integration with Training Pipeline

PEFT methods integrate with the Llama Cookbook's training pipeline through the following mechanisms:

### PEFT Initialization Process

```mermaid
flowchart TD
    A["main() Entry Point"] --> B["Update configs"]
    B --> C{"--use_peft<br>enabled?"}
    
    C -->|"No"| D["Regular Model Loading"]
    C -->|"Yes"| E{"Resume from<br>checkpoint?"}
    
    E -->|"Yes"| F["PeftModel.from_pretrained()"]
    E -->|"No"| G["generate_peft_config()"]
    G --> H["get_peft_model()"]
    
    F --> I["Print trainable parameters"]
    H --> I
    
    I --> J["Continue Training Pipeline"]
    D --> J
    
    J --> K["Optimizer Setup"]
    K --> L["Training Loop"]
```

When initializing a model with PEFT:

1. The main script loads the base model first
2. If `use_peft` is enabled:
   - If `from_peft_checkpoint` is specified, it loads the PEFT checkpoint
   - Otherwise, it generates a new PEFT configuration and wraps the model
3. The model's trainable parameters are printed (typically <1% of total parameters)
4. The optimizer is set up to only update the trainable parameters
5. The training loop runs with the wrapped model

This process is handled in the `finetuning.py` file, which is the main entry point for fine-tuning in the Llama Cookbook.

Sources: [src/llama_cookbook/finetuning.py:196-221](), [src/llama_cookbook/utils/config_utils.py:43-63]()

## PEFT and Distributed Training

A significant feature of the Llama Cookbook is the ability to use PEFT methods with distributed training via Fully Sharded Data Parallel (FSDP). This combination enables efficient fine-tuning of large models across multiple GPUs.

```mermaid
graph TD
    A["PEFT + FSDP Architecture"] --> B["Base Model"]
    B --> C["FSDP Wrapper"]
    C --> D["Model Sharding"]
    C --> E["Auto-Wrap Policy"]
    
    E -->|"Without PEFT"| F["Wrap Transformer Layers"]
    E -->|"With PEFT"| G["Custom Auto-Wrap<br>fsdp_auto_wrap_policy()"]
    
    G --> H["Wrap PEFT Modules<br>Separately"]
    
    I["Gradient Communication"] --> J["FSDP All-Gather/Reduce"]
    J --> K["Update PEFT Parameters"]
    
    L["FSDP Sharding Strategies"] --> M["FULL_SHARD"]
    L --> N["SHARD_GRAD_OP"]
    L --> O["HYBRID_SHARD"]
    L --> P["NO_SHARD"]
```

Key aspects of PEFT with FSDP integration:

1. **Auto-Wrap Policy**: A custom auto-wrap policy is used when combining PEFT with FSDP to properly shard the model while keeping the PEFT modules together.

2. **Supported Sharding Strategies**:
   - `FULL_SHARD`: Shards model parameters, gradients, and optimizer states
   - `SHARD_GRAD_OP`: Shards gradients and optimizer states
   - `HYBRID_SHARD`: FSDP within a node, DDP between nodes
   - `NO_SHARD`: Equivalent to DDP (no sharding)

3. **Limitations**:
   - Llama Adapter is not currently supported with FSDP
   - 8-bit quantization is not supported with FSDP (use 4-bit instead)

Sources: [src/llama_cookbook/utils/fsdp_utils.py:13-34](), [src/llama_cookbook/finetuning.py:246-304](), [src/docs/multi_gpu.md:22-24]()

## Optimization Techniques

Besides PEFT methods, the Llama Cookbook offers several complementary optimization techniques to further improve efficiency:

### Quantization

Quantization reduces the precision of model weights to save memory and improve inference/training speed:

- **8-bit Quantization** - Works with single GPU training
- **4-bit Quantization** - More aggressive memory savings, works with FSDP

Quantization configuration is handled through the `BitsAndBytesConfig` and can be enabled with `--quantization 8bit` or `--quantization 4bit`.

### Mixed Precision Training

Mixed precision training uses lower precision (FP16/BF16) for certain operations while maintaining FP32 for sensitive calculations:

1. **BF16 Mixed Precision**:
   - Default when `--mixed_precision` is enabled and hardware supports BF16
   - More numerically stable than FP16
   
2. **FP16 Mixed Precision**:
   - Enabled with `--use_fp16`
   - Higher risk of numerical instability
   
3. **Pure BF16**:
   - Enabled with `--fsdp_config.pure_bf16`
   - Moves the entire model and optimizer states to BF16

### Other Optimizations

- **Fast Kernels**: Enable Flash Attention and Xformer memory-efficient kernels with `--use_fast_kernels`
- **Gradient Accumulation**: Simulate larger batch sizes with `--gradient_accumulation_steps`
- **Gradient Clipping**: Control gradient magnitudes with `--gradient_clipping` and `--gradient_clipping_threshold`

Sources: [src/llama_cookbook/finetuning.py:119-136](), [src/llama_cookbook/utils/fsdp_utils.py:90-123](), [src/docs/multi_gpu.md:40-46]()

## Practical Usage Examples

### Single-GPU Fine-tuning with LoRA

For fine-tuning a Llama 3 8B model on a single GPU using LoRA and 8-bit quantization:

```bash
python -m llama_cookbook.finetuning \
  --use_peft \
  --peft_method lora \
  --quantization 8bit \
  --use_fp16 \
  --model_name /path/to/model/8B \
  --output_dir /path/to/save/model
```

### Multi-GPU Fine-tuning with LoRA and FSDP

For distributed fine-tuning across 4 GPUs:

```bash
torchrun --nnodes 1 --nproc_per_node 4 \
  finetuning.py \
  --enable_fsdp \
  --model_name /path/to/model/8B \
  --use_peft \
  --peft_method lora \
  --output_dir /path/to/save/model
```

### QLoRA with FSDP (for larger models)

```bash
FSDP_CPU_RAM_EFFICIENT_LOADING=1 ACCELERATE_USE_FSDP=1 \
torchrun --nnodes 1 --nproc_per_node 4 \
  finetuning.py \
  --enable_fsdp \
  --quantization 4bit \
  --model_name /path/to/model/70B \
  --mixed_precision False \
  --low_cpu_fsdp \
  --use_peft \
  --peft_method lora \
  --output_dir /path/to/save/model
```

Sources: [src/docs/single_gpu.md:18-65](), [src/docs/multi_gpu.md:22-64]()

## Memory Efficiency Comparison

The following table compares memory requirements for different fine-tuning approaches with a Llama 7B model:

| Approach | Trainable Parameters | Peak GPU Memory | Min Hardware Requirement |
|----------|---------------------|----------------|--------------------------|
| Full Fine-tuning | 7B (100%) | ~28GB | Multiple A100s or H100s |
| LoRA | ~5-10M (<0.2%) | ~10GB | Single A10 |
| QLoRA (4-bit) | ~5-10M (<0.2%) | ~6GB | Single RTX 3090 |
| LoRA + FSDP (4 GPUs) | ~5-10M (<0.2%) | ~7GB per GPU | 4x A10 or similar |

This demonstrates how PEFT methods enable fine-tuning of large language models on consumer hardware that would otherwise require specialized datacenter GPUs.

## Best Practices and Troubleshooting

### PEFT Method Selection

- Use **LoRA** as the default PEFT method for most use cases
- Use **QLoRA** when memory is severely constrained or for very large models
- Consider full fine-tuning only when task requires extensive modification of the base model behavior

### Common Issues and Solutions

1. **OOM (Out of Memory) Errors**:
   - Try reducing batch size
   - Enable stronger quantization (4-bit instead of 8-bit)
   - Enable gradient accumulation to simulate larger batch sizes
   - When using FSDP, set environment variable `PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True'` to help with memory fragmentation

2. **FSDP+PEFT Compatibility**:
   - Llama Adapter is not supported with FSDP
   - 8-bit quantization is not supported with FSDP (use 4-bit instead)
   - Use PyTorch nightlies for PEFT+FSDP compatibility

3. **Slow Training**:
   - Enable Flash Attention with `--use_fast_kernels`
   - Use BF16 precision when hardware supports it
   - Consider batching strategy (packing vs padding)

Sources: [src/docs/FAQ.md:1-55](), [src/docs/multi_gpu.md:22-24]()

## Conclusion

PEFT methods are essential tools for fine-tuning large language models efficiently in the Llama Cookbook. They drastically reduce memory requirements and computational costs while maintaining most of the performance benefits of full fine-tuning. When combined with other optimization techniques like quantization and mixed precision, they enable fine-tuning even the largest models on relatively modest hardware.

The Llama Cookbook provides a comprehensive set of PEFT methods and optimization techniques that work together with both single-GPU and distributed training setups, making state-of-the-art LLM fine-tuning accessible to a wider range of users and hardware configurations.

---

