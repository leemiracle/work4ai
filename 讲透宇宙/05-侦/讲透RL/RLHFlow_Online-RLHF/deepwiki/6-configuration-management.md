<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/Online-RLHF · page 6 Configuration Management · fetched 2026-12-07 -->

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/deepspeed_stage1.json](configs/deepspeed_stage1.json)
- [configs/deepspeed_stage2.json](configs/deepspeed_stage2.json)
- [configs/deepspeed_stage3.json](configs/deepspeed_stage3.json)
- [configs/training.yaml](configs/training.yaml)
- [configs/zero0.yaml](configs/zero0.yaml)
- [configs/zero2.yaml](configs/zero2.yaml)
- [configs/zero3.yaml](configs/zero3.yaml)

</details>



This page covers the configuration management system for the Online RLHF training pipeline. The system uses multiple configuration files to control training parameters, distributed computing settings, and memory optimization strategies. For specific details about DPO training parameters, see [Training Configuration](#6.1). For DeepSpeed optimization settings, see [DeepSpeed Configuration](#6.2). For distributed training setup, see [Distributed Training Configuration](#6.3).

## Configuration File Organization

The configuration system is organized into three main categories: training parameters, memory optimization, and distributed computing. Each category has dedicated configuration files that work together to orchestrate the RLHF training process.

### Configuration File Hierarchy

```mermaid
graph TD
    A["configs/"] --> B["training.yaml"]
    A --> C["deepspeed_stage1.json"]
    A --> D["deepspeed_stage2.json"]
    A --> E["deepspeed_stage3.json"]
    A --> F["zero0.yaml"]
    A --> G["zero2.yaml"]
    A --> H["zero3.yaml"]
    
    B --> I["Main Training Parameters"]
    C --> J["Stage 1 Memory Optimization"]
    D --> K["Stage 2 Memory Optimization"]
    E --> L["Stage 3 Memory Optimization"]
    F --> M["No ZeRO Optimization"]
    G --> N["ZeRO Stage 2 Distributed"]
    H --> O["ZeRO Stage 3 Distributed"]
    
    I --> P["run_dpo.py"]
    J --> P
    K --> P
    L --> P
    M --> P
    N --> P
    O --> P
```

Sources: [configs/training.yaml:1-25](), [configs/deepspeed_stage1.json:1-24](), [configs/deepspeed_stage2.json:1-28](), [configs/deepspeed_stage3.json:1-32](), [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

## Training Configuration Structure

The `training.yaml` file contains the core parameters for DPO training. It defines model paths, learning parameters, and evaluation settings that control the iterative RLHF process.

### Key Training Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_name_or_path` | `RLHFlow/LLaMA3-SFT` | Base model for training |
| `ref_model` | `RLHFlow/LLaMA3-SFT` | Reference model for DPO loss |
| `choose_type` | `max_min` | Response selection strategy |
| `loss_type` | `sigmoid` | DPO loss function type |
| `learning_rate` | `5.0e-7` | Training learning rate |
| `num_train_epochs` | `2` | Number of training epochs |
| `per_device_train_batch_size` | `1` | Batch size per GPU |
| `gradient_accumulation_steps` | `16` | Gradient accumulation |
| `max_length` | `2048` | Maximum sequence length |
| `max_prompt_length` | `1024` | Maximum prompt length |

Sources: [configs/training.yaml:1-25]()

## Memory Optimization Configuration

The system provides three levels of DeepSpeed memory optimization, each designed for different hardware constraints and memory requirements.

### DeepSpeed Stage Comparison

```mermaid
graph TD
    A["DeepSpeed Configuration"] --> B["Stage 1"]
    A --> C["Stage 2"]
    A --> D["Stage 3"]
    
    B --> E["Parameter Sharding Only"]
    B --> F["overlap_comm: true"]
    B --> G["Basic Memory Savings"]
    
    C --> H["Parameter + Optimizer Sharding"]
    C --> I["offload_optimizer: cpu"]
    C --> J["contiguous_gradients: true"]
    C --> K["Medium Memory Savings"]
    
    D --> L["Full Parameter Sharding"]
    D --> M["stage3_prefetch_bucket_size: auto"]
    D --> N["stage3_gather_16bit_weights_on_model_save: true"]
    D --> O["Maximum Memory Savings"]
    
    E --> P["deepspeed_stage1.json"]
    H --> Q["deepspeed_stage2.json"]
    L --> R["deepspeed_stage3.json"]
```

Sources: [configs/deepspeed_stage1.json:1-24](), [configs/deepspeed_stage2.json:1-28](), [configs/deepspeed_stage3.json:1-32]()

### Stage-Specific Settings

**Stage 1 Configuration**: Basic parameter sharding with communication overlap for modest memory reduction.

**Stage 2 Configuration**: Adds optimizer state offloading to CPU and contiguous gradients for better memory efficiency.

**Stage 3 Configuration**: Full parameter sharding with advanced features including:
- `stage3_prefetch_bucket_size`: Automatic bucket sizing for parameter prefetching
- `stage3_param_persistence_threshold`: Automatic threshold for parameter persistence
- `stage3_gather_16bit_weights_on_model_save`: Enables 16-bit weight gathering during model saving

Sources: [configs/deepspeed_stage1.json:2-5](), [configs/deepspeed_stage2.json:2-8](), [configs/deepspeed_stage3.json:2-12]()

## Distributed Training Configuration

The accelerate configuration files define distributed training settings that work with DeepSpeed optimization stages.

### ZeRO Stage Configuration Matrix

```mermaid
graph TD
    A["Accelerate Configuration"] --> B["zero0.yaml"]
    A --> C["zero2.yaml"]
    A --> D["zero3.yaml"]
    
    B --> E["zero_stage: 0"]
    B --> F["No Parameter Sharding"]
    B --> G["8 Processes"]
    
    C --> H["zero_stage: 2"]
    C --> I["offload_optimizer_device: none"]
    C --> J["offload_param_device: none"]
    
    D --> K["zero_stage: 3"]
    D --> L["zero3_init_flag: true"]
    D --> M["zero3_save_16bit_model: true"]
    
    E --> N["Standard Multi-GPU"]
    H --> O["Parameter + Optimizer Sharding"]
    K --> P["Full Parameter Sharding"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
```

Sources: [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

### Common Distributed Settings

All accelerate configurations share these common settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `compute_environment` | `LOCAL_MACHINE` | Local machine training |
| `distributed_type` | `DEEPSPEED` | DeepSpeed backend |
| `mixed_precision` | `bf16` | Brain floating point precision |
| `num_machines` | `1` | Single machine setup |
| `num_processes` | `8` | 8 GPU processes |
| `rdzv_backend` | `static` | Static rendezvous backend |

Sources: [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

## Configuration Selection and Usage

The configuration files are selected based on hardware constraints and memory requirements during training execution.

### Configuration Usage Pattern

```mermaid
graph TD
    A["run_dpo.py"] --> B["Load training.yaml"]
    B --> C["Select ZeRO Stage"]
    C --> D["zero0.yaml"]
    C --> E["zero2.yaml"]
    C --> F["zero3.yaml"]
    
    D --> G["Load deepspeed_stage1.json"]
    E --> H["Load deepspeed_stage2.json"]
    F --> I["Load deepspeed_stage3.json"]
    
    G --> J["Initialize Training"]
    H --> J
    I --> J
    
    J --> K["accelerate launch"]
    K --> L["DPO Training Process"]
    
    style A fill:#f9f9f9
    style B fill:#e8f5e8
    style C fill:#fff3e0
    style J fill:#f3e5f5
```

Sources: [configs/training.yaml:1-25](), [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23](), [configs/deepspeed_stage1.json:1-24](), [configs/deepspeed_stage2.json:1-28](), [configs/deepspeed_stage3.json:1-32]()

---

