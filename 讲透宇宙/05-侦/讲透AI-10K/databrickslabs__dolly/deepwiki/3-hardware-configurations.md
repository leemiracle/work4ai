<!-- source: DeepWiki mcp.deepwiki.com · repo databrickslabs/dolly · page 3 Hardware Configurations · fetched 2026-11-19 -->

# Hardware Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/a100_config.json](config/a100_config.json)
- [config/a10_config.json](config/a10_config.json)
- [config/v100_config.json](config/v100_config.json)

</details>



## Purpose and Scope

This document details the hardware configuration options available in the Dolly repository for training and inference of instruction-tuned language models. It covers specific optimizations for different GPU types (A100, A10, and V100), explains the DeepSpeed configuration files, and provides guidance on selecting appropriate hardware for different model sizes. For information about the training process itself, see [Training System](#2).

## Overview of Hardware Support

Dolly supports multiple GPU types with different optimizations to accommodate various hardware constraints. The system includes specialized configuration files and parameter settings to maximize performance on each hardware platform.

```mermaid
flowchart TD
    A["Hardware Selection Process"] --> B{"GPU Type"}
    B -->|"A100 GPUs"| C["a100_config.json"]
    B -->|"A10 GPUs"| D["a10_config.json"]
    B -->|"V100 GPUs"| E["v100_config.json"]
    
    C --> F["Full precision training\n(BF16)"]
    D --> G["Memory optimization\n(CPU offloading)"]
    E --> H["FP16 precision\n+ CPU offloading"]
    
    F --> I["Optimal for all\nmodel sizes"]
    G --> J["Good for 2.8B/6.9B\nmodels"]
    H --> K["Limited to smaller\nmodel sizes"]
    
    I & J & K --> L["DeepSpeed ZeRO-3\nDistributed Training"]
    L --> M["train_dolly.py"]
```

Sources: [README.md:96-106](), [config/a100_config.json](), [config/a10_config.json](), [config/v100_config.json]()

## Supported GPU Types and Capabilities

The Dolly repository provides optimized configurations for three main GPU types, each with different capabilities for training and inference:

| GPU Type | Optimal Model Sizes | Precision | Memory Optimizations | Configuration File |
|----------|---------------------|-----------|----------------------|-------------------|
| A100     | All (2.8B to 12B)   | BF16      | None required        | a100_config.json  |
| A10      | 2.8B, 6.9B          | BF16      | CPU offloading       | a10_config.json   |
| V100     | 2.8B, limited 6.9B  | FP16      | CPU offloading       | v100_config.json  |

Sources: [README.md:69-139]()

## DeepSpeed Configuration Architecture

Dolly leverages DeepSpeed's ZeRO-3 optimization to enable efficient distributed training. Each GPU type has a dedicated configuration file that specifies precision, optimization parameters, and memory management techniques.

```mermaid
graph TD
    subgraph "DeepSpeed Configuration System"
        A["train_dolly.py"] -->|"selects based on\ngpu_family parameter"| B["Config Selection"]
        B -->|"A100"| C["a100_config.json"]
        B -->|"A10"| D["a10_config.json"]
        B -->|"V100"| E["v100_config.json"]
        
        C & D & E -->|"provides settings to"| F["DeepSpeed Engine"]
        
        subgraph "Common Settings"
            G["ZeRO Stage 3"]
            H["AdamW Optimizer"]
            I["WarmupLR Scheduler"]
        end
        
        subgraph "GPU-Specific Settings"
            J["Precision (FP16/BF16)"]
            K["Optimizer Offloading"]
            L["Batch Size Adjustments"]
        end
        
        F --> G & H & I
        F --> J & K & L
    end
```

Sources: [config/a100_config.json](), [config/a10_config.json](), [config/v100_config.json](), [README.md:96-106]()

## Detailed Configuration Comparison

### A100 Configuration

The A100 configuration is designed for NVIDIA A100 GPUs, which provide the highest performance for training large language models:

- Uses BF16 precision (`bf16.enabled: true`, `fp16.enabled: false`)
- No optimizer offloading required
- ZeRO Stage 3 optimization for distributed training
- Supports all model sizes (2.8B, 6.9B, and 12B parameters)

Key configuration excerpt:
```
"bf16": {
  "enabled": true
},
"zero_optimization": {
  "stage": 3,
  ...
}
```

Sources: [config/a100_config.json:2-36](), [README.md:107-111]()

### A10 Configuration

The A10 configuration is tailored for NVIDIA A10 GPUs, which have less memory than A100s:

- Uses BF16 precision like A100s
- Adds CPU offloading for optimizer state to reduce GPU memory requirements
- Requires reduced batch sizes for larger models
- Not recommended for the 12B parameter model

Key configuration excerpt with memory optimization:
```
"offload_optimizer": {
  "device": "cpu",
  "pin_memory": true
}
```

Sources: [config/a10_config.json:35-39](), [README.md:112-128]()

### V100 Configuration

The V100 configuration is designed for older NVIDIA V100 GPUs:

- Uses FP16 precision (`fp16.enabled: true`, `bf16.enabled: false`) as V100s don't support BF16
- Includes CPU offloading like the A10 configuration
- Requires further reduced batch sizes
- Limited to smaller model sizes (2.8B and potentially 6.9B)

Key configuration differences:
```
"fp16": {
  "enabled": true
},
"bf16": {
  "enabled": false
}
```

Sources: [config/v100_config.json:2-6](), [README.md:129-140]()

## Performance and Memory Optimization Techniques

Dolly employs several techniques to maximize training efficiency across different GPU types:

```mermaid
flowchart LR
    subgraph "Memory Optimization Techniques"
        A["ZeRO Stage 3\nOptimization"] -->|"partitions"| B["Model Parameters"]
        A -->|"partitions"| C["Optimizer States"]
        A -->|"partitions"| D["Gradients"]
        
        E["CPU Offloading"] -->|"moves to CPU"| F["Optimizer States"]
        E -->|"reduces"| G["GPU Memory Usage"]
        
        H["Precision Selection"] -->|"A100/A10"| I["BF16 Precision"]
        H -->|"V100"| J["FP16 Precision"]
        
        K["Batch Size Adjustment"] -->|"smaller for"| L["Limited GPU Memory"]
    end
```

Sources: [config/a100_config.json:25-36](), [config/a10_config.json:25-40](), [config/v100_config.json:25-40](), [README.md:96-140]()

### ZeRO Stage 3

All configurations use DeepSpeed's ZeRO Stage 3 optimization, which:
- Partitions model parameters, gradients, and optimizer states across GPUs
- Reduces memory redundancy in distributed training
- Enables training of larger models than would fit on a single GPU

Sources: [config/a100_config.json:25-36](), [config/a10_config.json:25-35](), [config/v100_config.json:25-35]()

### CPU Offloading

For GPUs with limited memory (A10, V100):
- Offloads optimizer states to CPU memory
- Uses pinned memory for efficient CPU-GPU transfers
- Reduces GPU memory requirements at the cost of some performance

Sources: [config/a10_config.json:36-39](), [config/v100_config.json:36-39]()

### Precision Selection

- A100 and A10 GPUs use BF16 precision for better performance and numeric stability
- V100 GPUs use FP16 precision as they lack hardware support for BF16
- Lower precision reduces memory requirements and increases computation speed

Sources: [config/a100_config.json:2-7](), [config/a10_config.json:2-7](), [config/v100_config.json:2-7]()

## Hardware Selection Guidelines

### Training Guidelines

| Model Size | Recommended Hardware | Alternative Hardware | Notes |
|------------|---------------------|---------------------|-------|
| 2.8B params | Any (A100, A10, V100) | Single GPU possible | Smallest model, most flexible |
| 6.9B params | A100 or multiple A10s | Multiple V100s | Reduced batch size for A10/V100 |
| 12B params | A100 only | Not recommended on others | A100s with 40GB+ memory preferred |

Sources: [README.md:96-140]()

### Inference Guidelines

| Model Size | Recommended Hardware | Memory Optimization | Notes |
|------------|---------------------|---------------------|-------|
| 2.8B params | Any (A100, A10, V100) | None required | Works on all supported GPUs |
| 6.9B params | A100, A10 | None for A100/A10 | Works well on mid-range GPUs |
| 12B params | A100 | 8-bit quantization for A10 | A10 requires `load_in_8bit=True` |

Sources: [README.md:50-86]()

## Common Configuration Parameters

All hardware configurations share common DeepSpeed parameters:

- `AdamW` optimizer with automatic learning rate and other parameters
- `WarmupLR` scheduler for learning rate warmup
- Automatic gradient accumulation steps
- Automatic gradient clipping
- Automatic batch size calculation

Sources: [config/a100_config.json:8-46](), [config/a10_config.json:8-46](), [config/v100_config.json:8-46]()

---

