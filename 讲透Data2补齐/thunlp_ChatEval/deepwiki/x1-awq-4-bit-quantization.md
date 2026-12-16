<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · extra page AWQ 4-bit Quantization · fetched 2026-11-22 -->

# AWQ 4-bit Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/awq.md](FastChat/docs/awq.md)

</details>



## Purpose and Scope

This document covers AWQ (Activation-aware Weight Quantization) 4-bit quantization in FastChat, which enables efficient inference of large language models with reduced memory footprint and accelerated token generation. AWQ is integrated from the [MIT Han Lab's llm-awq repository](https://github.com/mit-han-lab/llm-awq) and provides an alternative quantization approach to GPTQ (see [GPTQ 4-bit Quantization](#4.4.1) for comparison).

This page documents AWQ installation, configuration, usage patterns, and performance characteristics within FastChat's serving infrastructure.

Sources: [FastChat/docs/awq.md:1-3]()

## Overview

AWQ implements activation-aware weight quantization that reduces model weights from 16-bit to 4-bit precision while maintaining accuracy through careful handling of activation distributions. Unlike uniform quantization, AWQ analyzes activation patterns to protect salient weights from quantization error.

**Key characteristics:**
- **Memory reduction**: ~3x reduction compared to FP16 models
- **Speed improvement**: 2-3x faster token generation on NVIDIA GPUs
- **Group-based quantization**: Typically uses group size of 128 for weight clustering
- **Model compatibility**: Supports Vicuna, LLaMA 2, and other models in the FastChat ecosystem

```mermaid
graph TB
    subgraph "AWQ Integration Architecture"
        CLI["fastchat.serve.cli<br/>CLI Interface"]
        Worker["fastchat.serve.model_worker<br/>Model Worker"]
        
        subgraph "AWQ Components"
            AWQLoader["AWQ Model Loader<br/>--awq-wbits, --awq-groupsize"]
            AWQKernels["AWQ CUDA Kernels<br/>repositories/llm-awq/awq/kernels"]
            AWQPackage["llm-awq Package<br/>4-bit Weight Ops"]
        end
        
        subgraph "Model Artifacts"
            QuantizedWeights["Quantized Model Weights<br/>4-bit INT format<br/>e.g., vicuna-7b-v1.3-4bit-g128-awq"]
            GroupScales["Per-Group Scales<br/>FP16 scale factors"]
        end
        
        CLI -->|"--awq-wbits 4"| AWQLoader
        Worker -->|"loads quantized model"| AWQLoader
        AWQLoader --> AWQPackage
        AWQPackage --> AWQKernels
        AWQLoader --> QuantizedWeights
        AWQLoader --> GroupScales
    end
    
    subgraph "Inference Pipeline"
        Input["User Prompt"]
        Output["Generated Tokens"]
        
        Input --> CLI
        CLI --> Output
    end
```

**Diagram: AWQ Integration in FastChat**

Sources: [FastChat/docs/awq.md:1-5]()

## Installation

AWQ requires separate installation of the llm-awq package and compilation of CUDA kernels. The installation must be performed in a dedicated conda environment due to specific PyTorch dependencies.

### Installation Steps

```mermaid
graph LR
    Step1["1. Create Conda Env<br/>python=3.10"]
    Step2["2. Install FastChat<br/>pip install -e ."]
    Step3["3. Clone llm-awq<br/>repositories/llm-awq"]
    Step4["4. Install AWQ Package<br/>pip install -e ."]
    Step5["5. Build CUDA Kernels<br/>awq/kernels/setup.py"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
```

**Diagram: AWQ Installation Sequence**

### Detailed Installation Commands

| Step | Command | Purpose |
|------|---------|---------|
| 1. Environment | `conda create -n fastchat-awq python=3.10 -y` | Create isolated Python 3.10 environment |
| 2. Activate | `conda activate fastchat-awq` | Activate AWQ environment |
| 3. Update pip | `pip install --upgrade pip` | Enable PEP 660 editable installs |
| 4. FastChat | `pip install -e .` | Install FastChat in editable mode |
| 5. Clone AWQ | `git clone https://github.com/mit-han-lab/llm-awq repositories/llm-awq` | Clone AWQ source repository |
| 6. Install AWQ | `cd repositories/llm-awq && pip install -e .` | Install AWQ Python package |
| 7. Build Kernels | `cd awq/kernels && python setup.py install` | Compile CUDA kernels for 4-bit operations |

**Prerequisites:**
- CUDA toolkit compatible with your PyTorch installation
- GCC/G++ compiler for kernel compilation
- Git LFS for downloading quantized model weights

Sources: [FastChat/docs/awq.md:5-21]()

## Using AWQ Models

### CLI Inference

AWQ models are invoked through FastChat's CLI with specific command-line arguments that configure the quantization parameters.

**Basic usage pattern:**

```bash
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7b-v1.3-4bit-g128-awq \
    --awq-wbits 4 \
    --awq-groupsize 128
```

**Command-line arguments:**

| Argument | Required | Description | Typical Value |
|----------|----------|-------------|---------------|
| `--model-path` | Yes | Path to quantized model directory | `models/vicuna-7b-v1.3-4bit-g128-awq` |
| `--awq-wbits` | Yes | Bit width for weights | `4` |
| `--awq-groupsize` | Yes | Group size for quantization | `128` |

### Downloading Pre-Quantized Models

FastChat supports AWQ models hosted on Hugging Face Hub. Models follow a naming convention indicating quantization configuration:

**Model naming pattern:** `{model-name}-{size}-{version}-{wbits}bit-g{groupsize}-awq`

**Example download:**

```bash
# Install git-lfs if not already present
git lfs install

# Clone pre-quantized model
git clone https://huggingface.co/mit-han-lab/vicuna-7b-v1.3-4bit-g128-awq
```

**Available pre-quantized models:**
- `vicuna-7b-v1.3-4bit-g128-awq`
- `llama2-7b-chat-4bit-g128-awq`
- `vicuna-13b-v1.3-4bit-g128-awq`
- `llama2-13b-chat-4bit-g128-awq`

Sources: [FastChat/docs/awq.md:23-36]()

## Performance Benchmarks

AWQ provides significant performance improvements through memory reduction and inference acceleration. All benchmarks use group size 128, which represents the optimal balance between accuracy and efficiency.

### Memory Consumption

Memory usage comparison shows ~3x reduction with AWQ quantization:

| Model | Precision | Memory (MiB) | Reduction |
|-------|-----------|--------------|-----------|
| vicuna-7b | FP16 | 13,543 | baseline |
| vicuna-7b | AWQ 4-bit | 5,547 | 2.4x |
| llama2-7b-chat | FP16 | 13,543 | baseline |
| llama2-7b-chat | AWQ 4-bit | 5,547 | 2.4x |
| vicuna-13b | FP16 | 25,647 | baseline |
| vicuna-13b | AWQ 4-bit | 9,355 | 2.7x |
| llama2-13b-chat | FP16 | 25,647 | baseline |
| llama2-13b-chat | AWQ 4-bit | 9,355 | 2.7x |

### Inference Speed - NVIDIA RTX A6000

Professional GPU workstation performance with detailed speed metrics:

| Model | Bits | Speed (ms/token) | Speedup |
|-------|------|------------------|---------|
| vicuna-7b | 16 | 26.06 | baseline |
| vicuna-7b | 4 | 12.43 | **2.1x** |
| llama2-7b-chat | 16 | 27.14 | baseline |
| llama2-7b-chat | 4 | 12.44 | **2.2x** |
| vicuna-13b | 16 | 44.91 | baseline |
| vicuna-13b | 4 | 17.30 | **2.6x** |
| llama2-13b-chat | 16 | 47.28 | baseline |
| llama2-13b-chat | 4 | 20.28 | **2.3x** |

### Inference Speed - NVIDIA RTX 4090

Consumer GPU performance showing ability to run larger models within 24GB VRAM:

| Model | AWQ 4-bit (ms/token) | FP16 (ms/token) | Speedup |
|-------|---------------------|-----------------|---------|
| vicuna-7b | 8.61 | 19.09 | **2.2x** |
| llama2-7b-chat | 8.66 | 19.97 | **2.3x** |
| vicuna-13b | 12.17 | OOM | **enables model** |
| llama2-13b-chat | 13.54 | OOM | **enables model** |

**Note:** 13B models cannot run in FP16 on RTX 4090's 24GB VRAM, demonstrating AWQ's critical role in enabling larger models on consumer hardware.

### Inference Speed - NVIDIA Jetson Orin

Edge device performance for deployment in resource-constrained environments:

| Model | AWQ 4-bit (ms/token) | FP16 (ms/token) | Speedup |
|-------|---------------------|-----------------|---------|
| vicuna-7b | 65.34 | 93.12 | **1.4x** |
| llama2-7b-chat | 75.11 | 104.71 | **1.4x** |
| vicuna-13b | 115.40 | OOM | **enables model** |
| llama2-13b-chat | 136.81 | OOM | **enables model** |

Sources: [FastChat/docs/awq.md:38-71]()

## Configuration Parameters

### Quantization Parameters

AWQ requires two primary configuration parameters that affect the quantization granularity and accuracy:

```mermaid
graph TB
    subgraph "AWQ Configuration Space"
        WBits["--awq-wbits<br/>Weight Bit Width"]
        GroupSize["--awq-groupsize<br/>Quantization Granularity"]
        
        subgraph "wbits Values"
            W4["4-bit<br/>Standard Configuration"]
            W3["3-bit<br/>Experimental"]
        end
        
        subgraph "groupsize Values"
            G32["32<br/>Fine-grained"]
            G64["64<br/>Balanced"]
            G128["128<br/>Standard<br/>Recommended"]
            G256["256<br/>Coarse-grained"]
        end
        
        WBits --> W4
        WBits --> W3
        GroupSize --> G32
        GroupSize --> G64
        GroupSize --> G128
        GroupSize --> G256
    end
    
    subgraph "Trade-offs"
        Accuracy["Model Accuracy"]
        Speed["Inference Speed"]
        Memory["Memory Usage"]
        
        G128 -.->|"optimal balance"| Accuracy
        W4 -.->|"3x reduction"| Memory
        W4 -.->|"2-3x faster"| Speed
    end
```

**Diagram: AWQ Parameter Configuration Space**

**Parameter details:**

| Parameter | Type | Range | Recommended | Impact |
|-----------|------|-------|-------------|--------|
| `--awq-wbits` | int | 2-8 | 4 | Lower values = more compression, faster inference |
| `--awq-groupsize` | int | 32, 64, 128, 256 | 128 | Smaller values = finer granularity, better accuracy |

**Group size trade-offs:**
- **32**: Highest accuracy, slower quantization, larger scale storage
- **64**: Good accuracy, moderate overhead
- **128**: **Recommended** - optimal accuracy/speed/memory balance
- **256**: Fastest quantization, reduced accuracy

### Model Compatibility

AWQ integration in FastChat works through the CLI and model worker infrastructure:

```mermaid
graph LR
    subgraph "FastChat Entry Points"
        CLI["fastchat.serve.cli"]
        Worker["fastchat.serve.model_worker"]
    end
    
    subgraph "AWQ Configuration"
        Args["Command-line Args<br/>--awq-wbits<br/>--awq-groupsize"]
    end
    
    subgraph "AWQ Backend"
        Loader["AWQ Model Loader"]
        Kernels["CUDA Kernels"]
        Inference["4-bit Inference Engine"]
    end
    
    CLI --> Args
    Worker --> Args
    Args --> Loader
    Loader --> Kernels
    Kernels --> Inference
```

**Diagram: AWQ Configuration Flow in FastChat**

Sources: [FastChat/docs/awq.md:31-36]()

## Integration with FastChat Architecture

AWQ integrates into FastChat's model serving infrastructure as a quantization backend, sitting between the model loading layer and the inference engine.

```mermaid
graph TB
    subgraph "User Layer"
        User["User Request"]
    end
    
    subgraph "FastChat Serving Layer"
        CLI["fastchat.serve.cli"]
        Worker["fastchat.serve.model_worker"]
        Controller["fastchat.serve.controller"]
    end
    
    subgraph "Model Loading Layer"
        Adapter["Model Adapter<br/>fastchat.model.model_adapter"]
        
        subgraph "Quantization Backends"
            AWQ["AWQ Backend<br/>llm-awq package"]
            GPTQ["GPTQ Backend"]
            FP16["Standard FP16"]
        end
    end
    
    subgraph "Hardware Layer"
        GPU["CUDA GPU<br/>AWQ Kernels"]
    end
    
    User --> CLI
    CLI --> Worker
    Worker --> Controller
    Controller --> Adapter
    
    Adapter -->|"--awq-wbits flag"| AWQ
    Adapter -->|"--gptq-wbits flag"| GPTQ
    Adapter -->|"default"| FP16
    
    AWQ --> GPU
    GPTQ --> GPU
    FP16 --> GPU
```

**Diagram: AWQ in FastChat Serving Stack**

**Integration points:**

1. **CLI layer** [fastchat/serve/cli.py](): Accepts AWQ configuration flags
2. **Model worker** [fastchat/serve/model_worker.py](): Initializes AWQ backend
3. **Model adapter**: Routes quantization requests to appropriate backend
4. **CUDA kernels**: Execute 4-bit matrix operations

Sources: [FastChat/docs/awq.md:1-36]()

## Comparison with Other Quantization Methods

### AWQ vs. GPTQ

Both AWQ and GPTQ provide 4-bit quantization, but differ in their approach and performance characteristics:

| Characteristic | AWQ | GPTQ |
|----------------|-----|------|
| **Quantization approach** | Activation-aware, protects salient weights | Layer-wise optimal brain quantization |
| **Speed** | 2-3x faster than FP16 | 2-3x faster than FP16 |
| **Memory** | ~3x reduction | ~3x reduction |
| **Accuracy preservation** | High (activation-based) | High (layer-wise optimization) |
| **Quantization time** | Faster | Slower |
| **Group size** | Typically 128 | Typically 128 |
| **CUDA kernel dependency** | Yes (custom kernels) | Yes (custom kernels) |

**When to use AWQ:**
- Fast quantization pipeline required
- Prioritize activation-aware weight protection
- Models with high activation variance

**When to use GPTQ (see [GPTQ 4-bit Quantization](#4.4.1)):**
- Maximum accuracy preservation needed
- Layer-wise optimization preferred
- Established production use cases

Sources: [FastChat/docs/awq.md:1-71]()

## Best Practices

### Environment Setup

1. **Dedicated environment**: Always use separate conda environment for AWQ to avoid dependency conflicts
2. **CUDA compatibility**: Ensure CUDA toolkit version matches PyTorch installation
3. **Git LFS**: Install before downloading quantized models to properly fetch large weight files

### Model Selection

1. **Group size 128**: Use recommended group size unless specific requirements dictate otherwise
2. **Pre-quantized models**: Download pre-quantized models from Hugging Face Hub rather than quantizing locally
3. **Model naming**: Follow naming convention to track quantization configuration

### Performance Optimization

1. **Batch size**: AWQ benefits from larger batch sizes due to reduced memory overhead
2. **Hardware selection**: AWQ shows best performance on NVIDIA GPUs with compute capability ≥ 7.0
3. **Context length**: Memory savings enable longer context windows within same VRAM budget

### Troubleshooting

**Common issues:**

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA kernel compilation fails | Incompatible GCC/CUDA versions | Use GCC 9-11 with CUDA 11.x |
| Import error: `llm_awq` not found | AWQ package not installed | Reinstall AWQ: `pip install -e .` in llm-awq directory |
| Slow inference despite quantization | CUDA kernels not built | Rebuild kernels: `python setup.py install` in awq/kernels |
| Model loading hangs | Git LFS weights not downloaded | Run `git lfs pull` in model directory |

Sources: [FastChat/docs/awq.md:5-71]()

## Summary

AWQ 4-bit quantization provides FastChat with efficient inference capabilities through:

- **Memory efficiency**: ~3x reduction enabling larger models on constrained hardware
- **Speed improvement**: 2-3x faster token generation across GPU platforms
- **Easy integration**: Simple command-line flags for AWQ activation
- **Production ready**: Pre-quantized models available for immediate deployment

For alternative quantization approaches, see [GPTQ 4-bit Quantization](#4.4.1). For high-performance serving without quantization, see [vLLM Integration](#4.5).

Sources: [FastChat/docs/awq.md:1-71]()

---

