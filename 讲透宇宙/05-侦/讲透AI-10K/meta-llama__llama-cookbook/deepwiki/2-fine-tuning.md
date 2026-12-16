<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-cookbook · page 2 Fine-tuning · fetched 2026-11-19 -->

# Fine-tuning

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



Fine-tuning in the Llama Cookbook provides capabilities for adapting Llama models to specific domains and tasks. This document covers the functionality, configuration options, and methods for fine-tuning Llama models using both single-GPU and multi-GPU setups, along with various optimization techniques like Parameter-Efficient Fine-Tuning (PEFT) methods and quantization.

For detailed instructions on specific fine-tuning setups, see:
- [Single-GPU Fine-tuning](#2.1)
- [Multi-GPU Fine-tuning](#2.2)
- [Dataset Preparation and Testing](#2.3)

## Fine-tuning System Architecture

The fine-tuning system in Llama Cookbook is centered around the `finetuning.py` script, which serves as the main entry point. This script integrates various components to provide a comprehensive fine-tuning pipeline.

**Fine-tuning System Architecture Diagram**

```mermaid
graph TD
    A["finetuning.py: Main Entry Point"] --> B["Model Loading"]
    A --> C["Dataset Loading"]
    A --> D["Configuration System"]
    
    subgraph "Configuration System"
        E["Training Config"]
        F["FSDP Config"]
        G["PEFT Config"]
        H["Dataset Config"]
    end
    
    subgraph "Optimization Techniques"
        I["PEFT Methods"]
        J["Quantization"]
        K["Mixed Precision"]
        L["FSDP Sharding"]
    end
    
    B --> M["Tokenizer Setup"]
    C --> N["Data Preprocessing"]
    N --> O["Data Collation"]
    O --> P["DataLoader Creation"]
    
    D --> I
    D --> J
    D --> K
    D --> L
    
    I --> Q["Training Loop"]
    J --> Q
    K --> Q
    L --> Q
    P --> Q
    
    Q --> R["Model Checkpoint"]
    Q --> S["Evaluation"]
    
    R --> T["PEFT Checkpoints"]
    R --> U["FSDP Checkpoints"]
    
    S --> V["Validation Metrics"]
```

Sources:
- [src/llama_cookbook/finetuning.py:1-427]()
- [src/llama_cookbook/utils/train_utils.py:1-587]()
- [src/llama_cookbook/utils/config_utils.py:1-122]()

## Configuration System

The fine-tuning system uses a comprehensive configuration system to control various aspects of the fine-tuning process. The configuration is managed through several dataclasses that can be updated via command-line arguments.

**Configuration System Components Diagram**

```mermaid
graph TD
    A["Configuration System"] --> B["TrainConfig"]
    A --> C["FSDPConfig"]
    A --> D["PEFTConfig"]
    A --> E["DatasetConfig"]
    A --> F["QuantizationConfig"]
    
    B --> G["update_config()"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["Command Line Arguments"]
    
    B --> I["finetuning.py Main"]
    C --> I
    D --> I
    E --> I
    F --> I
```

Key configuration files and their parameters:

| Configuration Type | Class Location | Key Parameters |
|-------------------|----------------|----------------|
| Training | `configs/training.py` | `model_name`, `batch_size_training`, `lr`, `num_epochs`, `use_peft`, `peft_method`, `quantization` |
| FSDP | `configs/fsdp.py` | `sharding_strategy`, `checkpoint_type`, `mixed_precision`, `pure_bf16` |
| Dataset | `configs/datasets.py` | Dataset-specific preprocessing parameters |
| PEFT | `configs/peft.py` | LoRA rank, alpha, dropout settings |

Sources:
- [src/llama_cookbook/configs/training.py:1-52]()
- [src/llama_cookbook/configs/fsdp.py:1-23]()
- [src/llama_cookbook/utils/config_utils.py:22-41]()

## Fine-tuning Methods

### Single-GPU Fine-tuning

Single-GPU fine-tuning in Llama Cookbook combines PEFT methods with quantization to enable fine-tuning large models on consumer-grade hardware:

**Single-GPU Fine-tuning Flowchart**

```mermaid
graph TD
    A["Single-GPU Fine-tuning"] --> B["Load Model"]
    B --> C["Apply Quantization"]
    C --> D["Apply PEFT Method"]
    D --> E["Load & Preprocess Dataset"]
    E --> F["Training Loop"]
    F --> G["Save PEFT Checkpoint"]
    
    subgraph "PEFT Methods"
        H["LoRA"]
        I["QLoRA"]
        J["Llama Adapter"]
    end
    
    subgraph "Quantization"
        K["8-bit Quantization"]
        L["4-bit Quantization"]
    end
    
    D --> H
    D --> I
    D --> J
    
    C --> K
    C --> L
```

To run single-GPU fine-tuning with LoRA and 8-bit quantization, use this command:

```
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --use_fp16 --model_name /path_to/model --output_dir /path/to/save/model
```

For QLoRA (LoRA with 4-bit quantization):

```
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 4bit --model_name /path_to/model --output_dir /path/to/save/model
```

Sources:
- [src/docs/single_gpu.md:1-129]()
- [src/llama_cookbook/finetuning.py:87-139]()
- [src/llama_cookbook/finetuning.py:207-220]()

### Multi-GPU Fine-tuning with FSDP

Multi-GPU fine-tuning leverages PyTorch's Fully Sharded Data Parallel (FSDP) to distribute the model across multiple GPUs, enabling fine-tuning of larger models:

**Multi-GPU Fine-tuning Architecture**

```mermaid
graph TD
    A["Multi-GPU Fine-tuning"] --> B["Setup Environment"]
    B --> C["Initialize Process Group"]
    C --> D["Load Model"]
    D --> E["Setup FSDP"]
    
    subgraph "FSDP Configuration"
        F["Wrapping Policy"]
        G["Sharding Strategy"]
        H["Mixed Precision Policy"]
        I["CPU Offload"]
    end
    
    E --> F
    E --> G
    E --> H
    E --> I
    
    E --> J["Apply PEFT (Optional)"]
    J --> K["Distributed Training Loop"]
    K --> L["Save Checkpoint"]
    
    subgraph "Checkpoint Types"
        M["FULL_STATE_DICT"]
        N["SHARDED_STATE_DICT"]
    end
    
    L --> M
    L --> N
```

To run multi-GPU fine-tuning with FSDP and LoRA:

```
torchrun --nnodes 1 --nproc_per_node 4 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --use_peft --peft_method lora --output_dir /path/to/save/model
```

For full parameter fine-tuning with FSDP:

```
torchrun --nnodes 1 --nproc_per_node 8 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --dist_checkpoint_root_folder model_checkpoints --dist_checkpoint_folder fine-tuned --fsdp_config.pure_bf16 --use_fast_kernels
```

Sources:
- [src/docs/multi_gpu.md:1-198]()
- [src/llama_cookbook/finetuning.py:222-299]()
- [src/llama_cookbook/utils/fsdp_utils.py:1-123]()

## Model and Tokenizer Handling

The fine-tuning system supports different model types and configures them appropriately:

**Model Loading and Configuration Flow**

```mermaid
graph TD
    A["Model Loading"] --> B{"Check Model Type"}
    B -->|"llama"| C["Load LlamaForCausalLM"]
    B -->|"mllama"| D["Load MllamaForConditionalGeneration"]
    
    C --> E["Setup Tokenizer"]
    D --> F["Setup Processor"]
    
    E --> G["Apply Quantization (if enabled)"]
    F --> G
    
    G --> H["Apply PEFT (if enabled)"]
    H --> I["FSDP Wrapping (if enabled)"]
    
    subgraph "Model Wrapping Policies"
        J["LlamaDecoderLayer"]
        K["MllamaSelfAttentionDecoderLayer"]
        L["MllamaCrossAttentionDecoderLayer"]
        M["MllamaVisionEncoderLayer"]
    end
    
    I --> J
    I --> K
    I --> L
    I --> M
```

The model loading process handles:
- Text-only models via `LlamaForCausalLM`
- Multi-modal models via `MllamaForConditionalGeneration`
- Automatic tokenizer setup with special token handling
- Application of quantization when specified
- Application of PEFT methods when specified
- FSDP wrapping with appropriate wrapping policies

Sources:
- [src/llama_cookbook/finetuning.py:138-196]()
- [src/llama_cookbook/finetuning.py:247-301]()

## Dataset System

The fine-tuning system supports various datasets and preprocessing methods:

**Dataset Processing Pipeline**

```mermaid
graph TD
    A["Dataset Configuration"] --> B["get_preprocessed_dataset()"]
    B --> C["DATASET_PREPROC Registry"]
    C --> D["Dataset-Specific Processing"]
    
    E["Dataset Loading"] --> F["Data Preprocessing"]
    F --> G["Tokenization/Encoding"]
    
    subgraph "Batching Strategies"
        H["Padding Strategy"]
        I["Packing Strategy"]
    end
    
    G --> H
    G --> I
    
    H --> J["LengthBasedBatchSampler"]
    I --> K["ConcatDataset"]
    
    J --> L["DataLoader Creation"]
    K --> L
    
    M["Custom Data Collator"] --> L
```

Currently supported datasets:
- `samsum_dataset`: Summarization dataset
- `alpaca_dataset`: Instruction tuning dataset
- `grammar_dataset`: Grammar checking dataset

To use a specific dataset:

```
python -m llama_cookbook.finetuning --use_peft --peft_method lora --dataset samsum_dataset --model_name /path_to/model --output_dir /path/to/save/model
```

Sources:
- [src/llama_cookbook/utils/dataset_utils.py:1-56]()
- [src/llama_cookbook/finetuning.py:309-380]()
- [src/docs/single_gpu.md:36-66]()
- [src/docs/multi_gpu.md:87-116]()

## Training and Optimization

The training process integrates all components into a unified pipeline with several optimization techniques:

**Training Loop Structure**

```mermaid
graph TD
    A["train() Function"] --> B["Setup Training Environment"]
    B --> C["Model Training Mode"]
    C --> D["Training Loop"]
    
    D --> E["Data Transfer to Device"]
    E --> F["Forward Pass"]
    F --> G["Loss Computation"]
    G --> H["Scale Loss (if FP16)"]
    H --> I["Backward Pass"]
    I --> J["Gradient Clipping (if enabled)"]
    J --> K["Optimizer Step"]
    K --> L["LR Scheduler Step"]
    
    M["Evaluation Function"] --> N["Model Eval Mode"]
    N --> O["Validation Loop"]
    O --> P["Compute Metrics"]
    
    D --> Q["Checkpoint Model"]
    Q --> R["PEFT Checkpoint"]
    Q --> S["FSDP Checkpoint"]
    
    subgraph "Optimization Features"
        T["Mixed Precision"]
        U["Gradient Accumulation"]
        V["Flash Attention"]
        W["Memory-Efficient Kernels"]
        X["FLOP Counter"]
        Y["PyTorch Profiler"]
    end
```

Advanced optimization features:
- Mixed precision training (BFloat16/Float16)
- Gradient accumulation
- Gradient clipping
- Flash Attention and memory-efficient kernels
- Performance profiling and FLOP counting

Sources:
- [src/llama_cookbook/utils/train_utils.py:69-326]()
- [src/llama_cookbook/utils/train_utils.py:327-404]()
- [src/docs/multi_gpu.md:40-46]()
- [src/docs/multi_gpu.md:194-198]()

## Advanced Features and Techniques

### PEFT Methods

Parameter-Efficient Fine-Tuning methods allow adapting large models with minimal trainable parameters:

| PEFT Method | Description | Configuration |
|-------------|-------------|---------------|
| LoRA | Low-Rank Adaptation adds trainable rank decomposition matrices | `--use_peft --peft_method lora` |
| QLoRA | Quantized LoRA combines 4-bit quantization with LoRA | `--use_peft --peft_method lora --quantization 4bit` |
| Llama Adapter | Adds trainable adapters to the model | `--use_peft --peft_method llama_adapter` (not supported with FSDP) |

### Quantization

Quantization reduces model precision to decrease memory usage:

| Quantization Method | Description | Configuration |
|---------------------|-------------|---------------|
| 8-bit | Reduces model to 8-bit precision | `--quantization 8bit` |
| 4-bit | Reduces model to 4-bit precision | `--quantization 4bit` |

### Hybrid Sharding for Distributed Training

The FSDP system supports advanced sharding strategies for efficient multi-node training:

**FSDP Sharding Strategies**

```mermaid
graph TD
    A["FSDP Sharding Strategies"] --> B["FULL_SHARD"]
    A --> C["SHARD_GRAD_OP"]
    A --> D["NO_SHARD"]
    A --> E["HYBRID_SHARD"]
    
    B --> F["Shards Parameters, Gradients, and Optimizer States"]
    C --> G["Shards Gradients and Optimizer States"]
    D --> H["No Sharding (similar to DDP)"]
    E --> I["FSDP within Node, DDP across Nodes"]
    
    J["hsdp_device_mesh()"] --> K["Setup Device Mesh"]
    K --> L["Replica Group Size"]
    K --> M["Sharding Group Size"]
    
    E --> J
```

To use Hybrid Sharding with a custom device mesh:

```
torchrun --nnodes 2 --nproc_per_node 8 -m llama_cookbook.finetuning --enable_fsdp --fsdp_config.sharding_strategy HYBRID_SHARD --fsdp_config.hsdp True --fsdp_config.sharding_group_size 4 --fsdp_config.replica_group_size 4 --model_name /path_to/model
```

Sources:
- [src/llama_cookbook/utils/fsdp_utils.py:37-88]()
- [src/llama_cookbook/finetuning.py:222-232]()
- [src/docs/multi_gpu.md:174-187]()
- [src/docs/FAQ.md:1-56]()

### Model Freezing Techniques

The system supports freezing parts of the model during fine-tuning:

- **Layer Freezing**: Freeze specific layers of the model
  ```python
  # Implemented in freeze_transformer_layers function
  freeze_transformer_layers(model, num_freeze_layers)
  ```

- **LLM-only Freezing**: For multi-modal models, freeze only the language model part
  ```python
  # Implemented in freeze_LLM_only function
  freeze_LLM_only(model)
  ```

Sources:
- [src/llama_cookbook/utils/train_utils.py:406-434]()
- [src/llama_cookbook/finetuning.py:237-245]()

## Common Scenarios and Examples

Here are some common fine-tuning scenarios and the commands to implement them:

### Basic LoRA Fine-tuning on Single GPU

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --model_name /path_to/model --output_dir /path/to/save/model
```

### QLoRA Fine-tuning on Single GPU

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 4bit --model_name /path_to/model --output_dir /path/to/save/model
```

### Multi-GPU Fine-tuning with FSDP and LoRA

```bash
torchrun --nnodes 1 --nproc_per_node 4 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --use_peft --peft_method lora --output_dir /path/to/save/model
```

### Full Parameter Fine-tuning with FSDP

```bash
torchrun --nnodes 1 --nproc_per_node 8 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --dist_checkpoint_root_folder model_checkpoints --dist_checkpoint_folder fine-tuned --fsdp_config.pure_bf16 --use_fast_kernels
```

### Fine-tuning 70B Model with Low CPU Memory Usage

```bash
FSDP_CPU_RAM_EFFICIENT_LOADING=1 ACCELERATE_USE_FSDP=1 torchrun --nnodes 1 --nproc_per_node 8 -m llama_cookbook.finetuning --enable_fsdp --low_cpu_fsdp --model_name /path_to/70B --batch_size_training 1 --dist_checkpoint_root_folder model_checkpoints --dist_checkpoint_folder fine-tuned
```

### Fine-tuning with Flash Attention and Memory-Efficient Kernels

```bash
torchrun --nnodes 1 --nproc_per_node 4 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --use_peft --peft_method lora --output_dir /path/to/save/model --use_fast_kernels
```

Sources:
- [src/docs/single_gpu.md:16-29]()
- [src/docs/multi_gpu.md:20-85]()

## Conclusion

The fine-tuning system in Llama Cookbook provides a comprehensive set of tools and techniques for adapting Llama models to specific domains and tasks. By leveraging PEFT methods, quantization, and distributed training, it enables efficient fine-tuning of large language models on a variety of hardware setups, from single GPUs to multi-node clusters.

For more detailed information on specific fine-tuning setups, refer to the linked pages at the top of this document.

---

