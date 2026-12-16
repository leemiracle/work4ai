<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/radial-attention · page 4 Usage and Inference · fetched 2026-11-22 -->

# Usage and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prompt.txt](examples/prompt.txt)

</details>



This document provides a comprehensive guide for using the Radial Attention system to generate videos from text prompts. It covers the high-level workflow, supported models, configuration options, and command-line interfaces available for video generation.

For detailed model-specific inference instructions, see [HunyuanVideo Inference](#4.1) and [WAN Model Inference](#4.2). For installation and setup requirements, see [Installation and Setup](#5). For technical details about the core attention mechanism, see [Core Radial Attention System](#2).

## Supported Models and Inference Modes

The Radial Attention system supports multiple pre-trained video diffusion models with different inference modes:

| Model | Status | Default Resolution | Max Extension | Script Location |
|-------|--------|-------------------|---------------|-----------------|
| HunyuanVideo | ✅ Available | 720p | 4× length | `scripts/hunyuan_t2v_inference.sh` |
| Wan2.1-14B | ✅ Available | Various | 4× length | `scripts/wan_t2v_inference.sh` |
| Mochi-1 | 🔄 Future Support | TBD | TBD | TBD |

Each model supports two primary attention modes:
- **Dense Attention**: Traditional O(n²) attention for baseline comparison
- **Radial Attention**: Sparse O(n log n) attention for accelerated inference

Sources: [README.md:79-98]()

## Inference Workflow Overview

The following diagram illustrates the complete inference workflow from user input to video output:

### End-to-End Inference Pipeline

```mermaid
graph TD
    subgraph "User Input"
        PROMPT["Text Prompt<br/>examples/prompt.txt"]
        CONFIG["Configuration Parameters<br/>height, width, num_frames<br/>decay_factor, dense_layers"]
    end
    
    subgraph "Model Selection"
        HUNYUAN["HunyuanVideo Pipeline<br/>hunyuan_t2v_inference.py"]
        WAN["Wan2.1-14B Pipeline<br/>wan_t2v_inference.py"]
    end
    
    subgraph "Attention Mode Selection"
        PATTERN_CHECK{"pattern == 'radial'?"}
        RADIAL_MODE["Radial Attention Mode<br/>O(n log n) complexity"]
        DENSE_MODE["Dense Attention Mode<br/>O(n²) complexity"]
    end
    
    subgraph "Model Initialization"
        LOAD_BASE["Load Pre-trained Model"]
        LOAD_LORA["Load LoRA Weights<br/>(Optional 4× Extension)"]
        REPLACE_ATTN["Replace Attention Processors<br/>with Sparse Variants"]
    end
    
    subgraph "Video Generation"
        ENCODE_PROMPT["Encode Text Prompt"]
        DENOISE_LOOP["Denoising Loop<br/>with Configured Attention"]
        VAE_DECODE["VAE Decode to Video"]
    end
    
    subgraph "Output"
        VIDEO_FILE["Generated Video File<br/>output.mp4"]
        METRICS["Performance Metrics<br/>Speed, Memory Usage"]
    end
    
    PROMPT --> HUNYUAN
    PROMPT --> WAN
    CONFIG --> HUNYUAN
    CONFIG --> WAN
    
    HUNYUAN --> PATTERN_CHECK
    WAN --> PATTERN_CHECK
    
    PATTERN_CHECK -->|"Yes"| RADIAL_MODE
    PATTERN_CHECK -->|"No"| DENSE_MODE
    
    RADIAL_MODE --> LOAD_BASE
    DENSE_MODE --> LOAD_BASE
    
    LOAD_BASE --> LOAD_LORA
    LOAD_LORA --> REPLACE_ATTN
    REPLACE_ATTN --> ENCODE_PROMPT
    
    ENCODE_PROMPT --> DENOISE_LOOP
    DENOISE_LOOP --> VAE_DECODE
    VAE_DECODE --> VIDEO_FILE
    VIDEO_FILE --> METRICS
```

Sources: [README.md:77-93](), [examples/prompt.txt:1]()

## Command-Line Interface Structure

The system provides both shell scripts and Python scripts for different usage patterns:

### Script Architecture

```mermaid
graph TB
    subgraph "Shell Scripts (Entry Points)"
        HUNYUAN_SH["scripts/hunyuan_t2v_inference.sh<br/>Main HunyuanVideo Script"]
        WAN_SH["scripts/wan_t2v_inference.sh<br/>Main Wan2.1-14B Script"]
    end
    
    subgraph "Python Scripts (Core Logic)"
        HUNYUAN_PY["hunyuan_t2v_inference.py<br/>HunyuanVideo Implementation"]
        WAN_PY["wan_t2v_inference.py<br/>Wan2.1-14B Implementation"]
    end
    
    subgraph "Shared Configuration"
        PROMPT_FILE["examples/prompt.txt<br/>Default Text Prompts"]
        MODEL_ARGS["Model Arguments<br/>--height --width --num_frames<br/>--decay_factor --dense_layers"]
        ATTENTION_ARGS["Attention Arguments<br/>--pattern --dense_timesteps<br/>--sparsity_type"]
    end
    
    subgraph "Model Integration"
        HUNYUAN_ATTN["HunyuanVideoAttnSparseProcessor2_0<br/>Sparse Attention Processor"]
        WAN_ATTN["WanSparseAttnProcessor2_0<br/>Sparse Attention Processor"]
        MASK_GEN["RadialAttention + MaskMap<br/>Mask Generation System"]
    end
    
    HUNYUAN_SH --> HUNYUAN_PY
    WAN_SH --> WAN_PY
    
    PROMPT_FILE --> HUNYUAN_PY
    PROMPT_FILE --> WAN_PY
    
    MODEL_ARGS --> HUNYUAN_PY
    MODEL_ARGS --> WAN_PY
    ATTENTION_ARGS --> HUNYUAN_PY
    ATTENTION_ARGS --> WAN_PY
    
    HUNYUAN_PY --> HUNYUAN_ATTN
    WAN_PY --> WAN_ATTN
    
    HUNYUAN_ATTN --> MASK_GEN
    WAN_ATTN --> MASK_GEN
```

Sources: [README.md:79-93]()

## Core Configuration Parameters

The system accepts several key configuration parameters that control video generation and attention behavior:

### Video Generation Parameters

| Parameter | Type | Description | Default Range |
|-----------|------|-------------|---------------|
| `height` | int | Video height in pixels | 720-1280 |
| `width` | int | Video width in pixels | 1280-1920 |
| `num_frames` | int | Number of frames to generate | 16-500+ |
| `pattern` | str | Attention pattern ('radial' or 'dense') | 'radial' |

### Radial Attention Parameters

| Parameter | Type | Description | Impact |
|-----------|------|-------------|---------|
| `decay_factor` | float | Controls attention decay rate | Sparsity level |
| `dense_layers` | list | Layers to keep as dense attention | Quality vs Speed |
| `dense_timesteps` | list | Timesteps to use dense attention | Quality vs Speed |
| `sparsity_type` | str | Type of sparsity pattern | Attention behavior |

### Performance Configuration

```mermaid
graph LR
    subgraph "Quality vs Speed Trade-offs"
        HIGH_QUALITY["High Quality Mode<br/>More dense_layers<br/>Lower decay_factor"]
        BALANCED["Balanced Mode<br/>Default parameters<br/>Good quality/speed ratio"]
        HIGH_SPEED["High Speed Mode<br/>Fewer dense_layers<br/>Higher decay_factor"]
    end
    
    subgraph "Memory Management"
        STANDARD["Standard Memory<br/>Default num_frames<br/>Default resolution"]
        EXTENDED["Extended Length<br/>4× num_frames<br/>LoRA tuning required"]
        HIGH_RES["High Resolution<br/>Increased height/width<br/>More VRAM needed"]
    end
    
    HIGH_QUALITY --> STANDARD
    BALANCED --> STANDARD
    BALANCED --> EXTENDED
    HIGH_SPEED --> EXTENDED
    HIGH_SPEED --> HIGH_RES
```

Sources: [README.md:18-35]()

## Basic Usage Examples

### Quick Start Commands

For HunyuanVideo with default settings:
```bash
bash scripts/hunyuan_t2v_inference.sh
```

For Wan2.1-14B with default settings:
```bash
bash scripts/wan_t2v_inference.sh
```

### Common Usage Patterns

The system supports several common usage patterns:

1. **Default Video Generation**: Use pre-configured settings for standard video lengths
2. **Extended Video Generation**: Enable 4× longer videos with LoRA tuning
3. **High-Speed Generation**: Maximize inference speed with aggressive sparsity
4. **Quality-Focused Generation**: Preserve maximum quality with selective dense layers

Sources: [README.md:77-93]()

## Performance Characteristics

The Radial Attention system provides significant performance improvements over dense attention:

### Performance Metrics by Configuration

| Configuration | Speedup | Memory Savings | Quality Impact |
|---------------|---------|----------------|----------------|
| Default Length | 1.8-1.9× | 2-3× | Minimal |
| 4× Extended Length | 3.7× | 4.6× | Maintained |
| High-Speed Mode | Up to 4× | Up to 5× | Slight degradation |

### Cost Reduction Benefits

- **Tuning Costs**: Up to 4.4× reduction for extended video generation
- **Inference Costs**: Proportional to speedup improvements
- **Memory Costs**: Significant reduction enabling longer videos on same hardware

Sources: [README.md:31-44]()

---

