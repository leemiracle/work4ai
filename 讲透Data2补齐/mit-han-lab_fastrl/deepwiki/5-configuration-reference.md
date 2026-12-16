<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · page 5 Configuration Reference · fetched 2026-11-22 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/datagen_config.yaml](eagle-train/config/datagen_config.yaml)
- [eagle-train/config/deepspeed_config.json](eagle-train/config/deepspeed_config.json)

</details>



This document provides a comprehensive reference for all configuration files used in the FastRL framework and Eagle training system. Configuration files control key aspects of the training pipeline including data generation parameters, distributed training settings, and optimization strategies.

For detailed information about specific configuration systems:
- DeepSpeed distributed training settings: see [DeepSpeed Configuration](#5.1)
- Data generation pipeline parameters: see [Data Generation Configuration](#5.2)

For information about model-specific configurations (architecture parameters, attention heads, etc.), see [Eagle Model Configurations](#4.4).

## Configuration System Overview

The FastRL repository uses two primary configuration formats:

| Configuration File | Format | Primary Purpose | Consumed By |
|-------------------|--------|-----------------|-------------|
| `eagle-train/config/deepspeed_config.json` | JSON | Distributed training, ZeRO optimization, mixed precision | `eagle_trainer.py`, `eagle3_trainer.py` |
| `eagle-train/config/datagen_config.yaml` | YAML | Hidden state extraction, data processing parameters | `eagle_datagen.py` |

These configuration files are separate from the model configuration files located in `eagle-train/model/` directories, which define model architectures rather than training parameters.

Sources: [eagle-train/config/deepspeed_config.json](), [eagle-train/config/datagen_config.yaml]()

## Configuration File Locations and Usage

**Configuration File Dependency Graph**

```mermaid
graph TB
    subgraph "Configuration Files"
        DC["deepspeed_config.json<br/>[eagle-train/config/]"]
        DGC["datagen_config.yaml<br/>[eagle-train/config/]"]
    end
    
    subgraph "Training Scripts"
        ET["eagle_trainer.py<br/>[eagle-train/]"]
        E3T["eagle3_trainer.py<br/>[eagle-train/]"]
        DG["eagle_datagen.py<br/>[eagle-train/]"]
    end
    
    subgraph "Configuration Parameters"
        DC --> ZO["ZeRO Stage 2<br/>zero_optimization"]
        DC --> BF16["BF16 Precision<br/>bf16.enabled"]
        DC --> OPT["AdamW Optimizer<br/>optimizer.type"]
        DC --> SCHED["WarmupDecayLR<br/>scheduler.type"]
        DC --> GC["Gradient Clipping<br/>gradient_clipping"]
        
        DGC --> MP["max_length: 35768"]
        DGC --> MODE["mode: eagle2|eagle3"]
        DGC --> SR["sample_ratio: 0.15"]
        DGC --> DP["dp_size: 1"]
    end
    
    DC --> ET
    DC --> E3T
    DGC --> DG
    
    ZO --> ET
    ZO --> E3T
    BF16 --> ET
    BF16 --> E3T
    OPT --> ET
    OPT --> E3T
    
    MP --> DG
    MODE --> DG
    SR --> DG
```

Sources: [eagle-train/config/deepspeed_config.json](), [eagle-train/config/datagen_config.yaml](), [eagle-train/eagle_trainer.py](), [eagle-train/eagle3_trainer.py](), [eagle-train/eagle_datagen.py]()

## Configuration Workflow

The configuration files are used at different stages of the Eagle training pipeline:

**Configuration Usage in Training Pipeline**

```mermaid
graph LR
    subgraph "Stage 1: Data Generation"
        A["datagen_config.yaml"] --> B["eagle_datagen.py"]
        B --> C["Tokenized Data<br/>+ Hidden States"]
    end
    
    subgraph "Stage 2: Model Training"
        C --> D["eagle_trainer.py<br/>or eagle3_trainer.py"]
        E["deepspeed_config.json"] --> D
        D --> F["Trained Eagle Model"]
    end
    
    subgraph "Configuration Parameters Flow"
        A --> G["data.max_length<br/>data.mode<br/>data.sample_ratio"]
        E --> H["zero_optimization.stage<br/>optimizer.params.lr<br/>scheduler.params"]
        
        G --> B
        H --> D
    end
```

Sources: [eagle-train/config/datagen_config.yaml:1-12](), [eagle-train/config/deepspeed_config.json:1-41]()

## Configuration File Structure

### DeepSpeed Configuration Structure

The `deepspeed_config.json` follows DeepSpeed's standard configuration schema and controls:

- **Precision**: BF16 mixed precision training via `bf16.enabled` [eagle-train/config/deepspeed_config.json:2-4]()
- **Optimization**: AdamW optimizer with configurable learning rate, weight decay, and beta parameters [eagle-train/config/deepspeed_config.json:5-16]()
- **Learning Rate Schedule**: WarmupDecayLR scheduler with warmup and decay phases [eagle-train/config/deepspeed_config.json:17-25]()
- **ZeRO Optimization**: ZeRO Stage 2 for memory-efficient distributed training [eagle-train/config/deepspeed_config.json:26-35]()
- **Gradient Management**: Gradient accumulation steps and clipping [eagle-train/config/deepspeed_config.json:36-37]()
- **Batch Sizing**: Micro-batch size per GPU [eagle-train/config/deepspeed_config.json:39]()

### Data Generation Configuration Structure

The `datagen_config.yaml` contains two top-level sections:

**`data` section** [eagle-train/config/datagen_config.yaml:1-8]():
- Path configuration for input data and output directory
- Sequence length limits
- Processing parallelism settings
- Training mode selection (eagle2 vs eagle3)

**`model` section** [eagle-train/config/datagen_config.yaml:9-10]():
- Base model path for hidden state extraction

## Configuration Parameter Mapping

**Key Configuration Parameters and Their Effects**

| Parameter | Location | Default Value | Effect |
|-----------|----------|---------------|--------|
| `zero_optimization.stage` | `deepspeed_config.json` | `2` | Controls ZeRO optimization level (Stage 2 partitions gradients and optimizer states) |
| `bf16.enabled` | `deepspeed_config.json` | `true` | Enables BF16 mixed precision for faster training |
| `optimizer.params.lr` | `deepspeed_config.json` | `0` | Initial learning rate (overridden by scheduler) |
| `scheduler.params.warmup_max_lr` | `deepspeed_config.json` | `5e-05` | Maximum learning rate after warmup |
| `scheduler.params.warmup_num_steps` | `deepspeed_config.json` | `12000` | Number of warmup steps |
| `gradient_clipping` | `deepspeed_config.json` | `0.5` | Maximum gradient norm for stability |
| `train_micro_batch_size_per_gpu` | `deepspeed_config.json` | `4` | Batch size per GPU device |
| `data.max_length` | `datagen_config.yaml` | `35768` | Maximum token sequence length |
| `data.sample_ratio` | `datagen_config.yaml` | `0.15` | Ratio of data to process |
| `data.mode` | `datagen_config.yaml` | `eagle2` | Training mode: `eagle2` or `eagle3` |
| `data.dp_size` | `datagen_config.yaml` | `1` | Data parallelism degree |

Sources: [eagle-train/config/deepspeed_config.json:1-41](), [eagle-train/config/datagen_config.yaml:1-12]()

## Configuration Customization

To customize configurations for your training needs:

1. **For data generation parameters**: Copy and modify `eagle-train/config/datagen_config.yaml`
   - Update `data.data_path` to point to your dataset
   - Update `data.save_dir` for output location
   - Update `model.base_model_path` to your base model
   - Adjust `data.max_length` based on your memory constraints
   - Set `data.mode` to `eagle2` or `eagle3` depending on your model architecture

2. **For training parameters**: Copy and modify `eagle-train/config/deepspeed_config.json`
   - Adjust `scheduler.params.warmup_max_lr` for different learning rates
   - Modify `train_micro_batch_size_per_gpu` based on GPU memory
   - Change `zero_optimization.stage` (1, 2, or 3) for different memory/speed tradeoffs
   - Adjust `gradient_accumulation_steps` to simulate larger batch sizes

## Configuration Integration Points

**Code Modules That Load Configurations**

```mermaid
graph TB
    subgraph "Configuration Loading"
        DC["deepspeed_config.json"]
        DGC["datagen_config.yaml"]
    end
    
    subgraph "Python Modules"
        ET["eagle_trainer.py<br/>initialize_deepspeed()"]
        E3T["eagle3_trainer.py<br/>initialize_deepspeed()"]
        DG["eagle_datagen.py<br/>load_config()"]
    end
    
    subgraph "DeepSpeed Engine"
        DSE["deepspeed.initialize()<br/>with config dict"]
    end
    
    subgraph "Data Processing"
        DP["DataProcessor<br/>with config params"]
    end
    
    DC --> ET
    DC --> E3T
    ET --> DSE
    E3T --> DSE
    
    DGC --> DG
    DG --> DP
    
    DSE --> TL["Training Loop<br/>with optimized params"]
    DP --> HS["Hidden State<br/>Extraction"]
```

Sources: [eagle-train/eagle_trainer.py](), [eagle-train/eagle3_trainer.py](), [eagle-train/eagle_datagen.py](), [eagle-train/config/deepspeed_config.json](), [eagle-train/config/datagen_config.yaml]()

## Configuration Validation

Both configuration files require specific parameter formats and valid value ranges. Common configuration errors include:

- **Invalid learning rate**: `optimizer.params.lr` set to 0 in `deepspeed_config.json` is expected, as the scheduler controls the actual learning rate [eagle-train/config/deepspeed_config.json:8]()
- **Mode mismatch**: `data.mode` in `datagen_config.yaml` must match the training script used (eagle2 mode for `eagle_trainer.py`, eagle3 mode for `eagle3_trainer.py`) [eagle-train/config/datagen_config.yaml:7]()
- **Memory overflow**: Setting `train_micro_batch_size_per_gpu` too high can cause OOM errors [eagle-train/config/deepspeed_config.json:39]()
- **Path errors**: Placeholders like `your_data_path`, `your_save_dir`, and `your_model_path` in `datagen_config.yaml` must be replaced with valid paths [eagle-train/config/datagen_config.yaml:2-10]()

## Advanced Configuration Topics

For advanced configuration scenarios:

- **Multi-node distributed training**: See [Distributed Training](#8.1) for Slurm-specific configuration
- **Custom optimizer settings**: See [Performance Optimization](#8.3) for tuning optimizer parameters
- **ZeRO Stage 3**: For very large models, ZeRO Stage 3 can be enabled by changing `zero_optimization.stage` to 3, though this requires additional configuration parameters

Sources: [eagle-train/config/deepspeed_config.json:26-35]()

---

