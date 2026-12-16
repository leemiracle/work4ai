<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · extra page GPTQ 4-bit Quantization · fetched 2026-11-22 -->

# GPTQ 4-bit Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/gptq.md](FastChat/docs/gptq.md)

</details>



## Purpose and Scope

This document provides technical documentation for using GPTQ (Generalized Post-Training Quantization) 4-bit quantization in FastChat to reduce model memory requirements and improve inference performance. GPTQ enables running large language models like Vicuna-13B in approximately 8GB of VRAM compared to 26GB for FP16 weights, with minimal quality degradation.

For general information about quantization techniques, see [Model Quantization](#4.4). For alternative quantization methods, see [AWQ 4-bit Quantization](#4.4.2).

**Sources:** [FastChat/docs/gptq.md:1-60]()

## Overview

GPTQ is a post-training quantization technique that reduces model weights from 16-bit floating point to 4-bit integers. FastChat integrates with [GPTQ-for-LLaMa](https://github.com/qwopqwop200/GPTQ-for-LLaMa) to provide GPTQ inference support across its serving infrastructure.

### Key Benefits

| Aspect | FP16 Baseline | GPTQ 4-bit |
|--------|---------------|------------|
| Memory Usage (13B model) | 26,634 MiB | 8,448-8,699 MiB |
| Perplexity (C4 dataset) | 6.96 | 6.97-7.12 |
| Inference Speed | 1.0x | 0.89x-1.44x |
| Memory Reduction | - | ~67% |

**Sources:** [FastChat/docs/gptq.md:51-60]()

## Integration Architecture

### GPTQ Components in FastChat

```mermaid
graph TB
    subgraph "FastChat Serving Layer"
        CLI["fastchat.serve.cli<br/>CLI Interface"]
        ModelWorker["fastchat.serve.model_worker<br/>Worker Process"]
        Controller["fastchat.serve.controller<br/>Controller"]
    end
    
    subgraph "GPTQ Integration"
        GPTQRepo["GPTQ-for-LLaMa<br/>repositories/GPTQ-for-LLaMa"]
        QuantCUDA["quant-cuda<br/>CUDA Kernels"]
        Branches["Branch Selection<br/>old-cuda (Windows)<br/>fastest-inference-4bit (Linux)"]
    end
    
    subgraph "Model Artifacts"
        QuantModel["Quantized Model Weights<br/>.safetensors or .pt"]
        ModelConfig["Model Configuration<br/>--gptq-wbits<br/>--gptq-groupsize<br/>--gptq-act-order"]
    end
    
    subgraph "Hardware"
        GPU["CUDA GPU<br/>Compute Capability 6.1+"]
    end
    
    CLI --> GPTQRepo
    ModelWorker --> GPTQRepo
    GPTQRepo --> QuantCUDA
    GPTQRepo --> Branches
    QuantCUDA --> GPU
    
    CLI --> ModelConfig
    ModelWorker --> ModelConfig
    ModelConfig --> QuantModel
    
    ModelWorker --> Controller
    
    QuantModel --> GPU
```

**Diagram: GPTQ Integration Architecture in FastChat**

The GPTQ integration consists of three main layers:

1. **FastChat Serving Layer**: Standard FastChat components (`cli` and `model_worker`) that provide the user-facing interface
2. **GPTQ Integration Layer**: The GPTQ-for-LLaMa repository cloned into `repositories/GPTQ-for-LLaMa` with platform-specific branches and CUDA kernel compilation
3. **Model Artifacts**: Quantized model files and runtime configuration parameters

**Sources:** [FastChat/docs/gptq.md:1-20]()

## Installation and Setup

### Environment Setup

GPTQ integration requires cloning the GPTQ-for-LLaMa repository and compiling CUDA kernels within the FastChat environment.

```bash
# Navigate to FastChat root directory
cd /path/to/FastChat

# Clone GPTQ-for-LLaMa into repositories directory
git clone https://github.com/qwopqwop200/GPTQ-for-LLaMa.git repositories/GPTQ-for-LLaMa
cd repositories/GPTQ-for-LLaMa
```

### Branch Selection

| Platform | Branch | Reason |
|----------|--------|--------|
| Windows | `old-cuda` | Compatible with older CUDA toolchains on Windows |
| Linux | `fastest-inference-4bit` | Optimized kernels for maximum performance |

```bash
# Linux users (recommended)
git switch fastest-inference-4bit

# Windows users
git switch old-cuda
```

### CUDA Kernel Compilation

```bash
# Install quant-cuda package in FastChat's virtualenv
python3 setup_cuda.py install

# Install additional dependencies
pip3 install texttable
```

The `setup_cuda.py` script compiles custom CUDA kernels (`quant-cuda` package) that provide optimized 4-bit matrix multiplication operations.

**Sources:** [FastChat/docs/gptq.md:8-20]()

## Configuration Parameters

### GPTQ Command-Line Arguments

FastChat exposes GPTQ configuration through command-line arguments accepted by both `fastchat.serve.cli` and `fastchat.serve.model_worker`:

| Parameter | Type | Description | Common Values |
|-----------|------|-------------|---------------|
| `--gptq-wbits` | int | Weight quantization bits | `4` |
| `--gptq-groupsize` | int | Group size for quantization | `128`, `-1` (channelwise) |
| `--gptq-ckpt` | str | Path to quantized checkpoint file | `.safetensors` or `.pt` path |
| `--gptq-act-order` | flag | Enable activation order for better accuracy | Present or absent |

### Parameter Trade-offs

```mermaid
graph LR
    subgraph "Groupsize Trade-offs"
        GS128["--gptq-groupsize 128<br/>Balanced"]
        GSMinus1["--gptq-groupsize -1<br/>Channelwise"]
        
        GS128 --> Accuracy1["Higher Accuracy<br/>PPL: 6.97"]
        GS128 --> Memory1["Higher Memory<br/>8699 MiB"]
        
        GSMinus1 --> Accuracy2["Lower Accuracy<br/>PPL: 7.12"]
        GSMinus1 --> Memory2["Lower Memory<br/>8448 MiB"]
    end
    
    subgraph "Activation Order Trade-offs"
        ActTrue["--gptq-act-order<br/>Enabled"]
        ActFalse["--gptq-act-order<br/>Disabled"]
        
        ActTrue --> Speed1["Slower Inference<br/>0.89x speed"]
        ActTrue --> Quality1["Better Quality<br/>PPL: 6.97"]
        
        ActFalse --> Speed2["Faster Inference<br/>1.33x speed"]
        ActFalse --> Quality2["Slightly Lower Quality<br/>PPL: 7.03"]
    end
```

**Diagram: GPTQ Parameter Configuration Trade-offs**

**Sources:** [FastChat/docs/gptq.md:22-49](), [FastChat/docs/gptq.md:51-60]()

## Usage Examples

### CLI Inference

```mermaid
graph LR
    User["User"] --> CLICommand["python3 -m fastchat.serve.cli"]
    CLICommand --> Args["Arguments<br/>--model-path<br/>--gptq-wbits<br/>--gptq-groupsize"]
    Args --> ModelLoad["Load Quantized Model"]
    ModelLoad --> Inference["4-bit Inference"]
    Inference --> Output["Chat Output"]
```

**Diagram: CLI Inference Flow**

```bash
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-wbits 4 \
    --gptq-groupsize 128
```

This command loads the quantized Vicuna-7B model and starts an interactive CLI chat session using 4-bit weights with group size 128.

**Sources:** [FastChat/docs/gptq.md:22-28]()

### Model Worker Deployment

#### Basic Model Worker

```bash
# Download quantized model from Hugging Face
git lfs install
git clone https://huggingface.co/TheBloke/vicuna-7B-1.1-GPTQ-4bit-128g models/vicuna-7B-1.1-GPTQ-4bit-128g

# Start model worker with GPTQ
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-wbits 4 \
    --gptq-groupsize 128
```

The model worker registers with the controller and serves the quantized model through FastChat's distributed serving architecture.

#### Advanced Configuration with Specific Checkpoint

```bash
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-ckpt models/vicuna-7B-1.1-GPTQ-4bit-128g/vicuna-7B-1.1-GPTQ-4bit-128g.safetensors \
    --gptq-wbits 4 \
    --gptq-groupsize 128 \
    --gptq-act-order
```

The `--gptq-ckpt` parameter explicitly specifies which quantized checkpoint file to load (useful when multiple checkpoint files exist in the model directory), and `--gptq-act-order` enables activation order quantization for improved accuracy at the cost of inference speed.

**Sources:** [FastChat/docs/gptq.md:30-49]()

### Integration with Distributed Serving

```mermaid
graph TB
    Controller["fastchat.serve.controller<br/>:21001"]
    
    Worker1["model_worker<br/>Vicuna-7B GPTQ<br/>--gptq-wbits 4<br/>--gptq-groupsize 128<br/>:31000"]
    
    Worker2["model_worker<br/>Vicuna-13B GPTQ<br/>--gptq-wbits 4<br/>--gptq-groupsize -1<br/>--gptq-act-order<br/>:31001"]
    
    APIServer["openai_api_server<br/>:8000"]
    
    GradioWeb["gradio_web_server<br/>:7860"]
    
    Controller --> Worker1
    Controller --> Worker2
    APIServer --> Controller
    GradioWeb --> Controller
    
    Worker1 --> GPU1["GPU 0<br/>~8.7 GB VRAM"]
    Worker2 --> GPU2["GPU 1<br/>~8.5 GB VRAM"]
```

**Diagram: GPTQ Workers in Distributed Architecture**

GPTQ-quantized models can be deployed as standard model workers in FastChat's distributed serving architecture. Multiple quantized models can run on different GPUs, managed by the central controller and accessible through the OpenAI API server or Gradio web interface.

**Sources:** [FastChat/docs/gptq.md:30-49]()

## Performance Benchmarks

### LLaMA-13B Benchmark Results

The following benchmark compares different GPTQ configurations against FP16 baseline for LLaMA-13B:

| Configuration | Branch | Bits | Group Size | Memory (MiB) | PPL (C4) | Median (s/token) | Act-Order | Speed |
|---------------|--------|------|------------|--------------|----------|------------------|-----------|-------|
| FP16 Baseline | fastest-inference-4bit | 16 | - | 26,634 | 6.96 | 0.0383 | - | 1.0x |
| GPTQ Triton | triton | 4 | 128 | 8,590 | 6.97 | 0.0551 | - | 0.69x |
| GPTQ (Act-Order) | fastest-inference-4bit | 4 | 128 | 8,699 | 6.97 | 0.0429 | true | 0.89x |
| GPTQ (Optimized) | fastest-inference-4bit | 4 | 128 | 8,699 | 7.03 | 0.0287 | false | 1.33x |
| GPTQ (Channelwise) | fastest-inference-4bit | 4 | -1 | 8,448 | 7.12 | 0.0284 | false | 1.44x |

### Key Observations

1. **Memory Reduction**: GPTQ achieves ~67% memory reduction (26,634 MiB → ~8,500 MiB) enabling deployment on consumer GPUs
2. **Quality Preservation**: Perplexity increases from 6.96 to 6.97-7.12 (0.1-2.3% degradation), indicating minimal quality loss
3. **Speed Variations**: 
   - Triton backend: 0.69x speed (slower than FP16)
   - Optimized CUDA kernels: 1.33x-1.44x speed (faster than FP16)
   - Activation order enabled: 0.89x speed (accuracy vs. speed trade-off)
4. **Optimal Configuration**: `--gptq-wbits 4 --gptq-groupsize -1` without activation order provides the best speed (1.44x) with minimal memory (8,448 MiB) and acceptable quality (PPL 7.12)

**Sources:** [FastChat/docs/gptq.md:51-60]()

## Technical Details

### Quantization Process

```mermaid
graph LR
    FP16["FP16 Weights<br/>16 bits per parameter"]
    Calibration["Calibration Data<br/>C4 dataset samples"]
    Quantization["GPTQ Algorithm<br/>Layer-wise quantization<br/>Hessian matrix computation"]
    INT4["INT4 Weights<br/>4 bits per parameter"]
    Scales["Scaling Factors<br/>Per-group or per-channel"]
    
    FP16 --> Quantization
    Calibration --> Quantization
    Quantization --> INT4
    Quantization --> Scales
    
    INT4 --> Storage["Reduced Storage<br/>4x compression"]
    Scales --> Storage
```

**Diagram: GPTQ Quantization Process**

GPTQ performs layer-wise quantization using calibration data and Hessian matrix approximations to minimize quantization error. The process generates:
- 4-bit integer weights (INT4)
- Scaling factors (per-group or per-channel)
- Optionally, activation order metadata

**Sources:** [FastChat/docs/gptq.md:1-60]()

### Runtime Inference

During inference, the quantized weights are dequantized on-the-fly using custom CUDA kernels:

1. Load 4-bit weights from memory
2. Apply scaling factors per group/channel
3. Perform matrix multiplication using optimized kernels
4. Continue with standard transformer operations

The `quant-cuda` package provides optimized CUDA implementations for these operations, achieving speedups over FP16 despite the dequantization overhead.

### Group Size Impact

- **Group Size 128** (`--gptq-groupsize 128`): Weights are grouped into blocks of 128, with one scaling factor per group. Provides better accuracy with slightly higher memory.
- **Channelwise** (`--gptq-groupsize -1`): One scaling factor per output channel (entire weight vector). Minimizes memory overhead, slightly lower accuracy.

### Activation Order

The `--gptq-act-order` flag enables reordering of weights based on activation statistics during quantization, which:
- Improves quantization accuracy (lower perplexity)
- Requires additional metadata storage
- Slows down inference due to reordering overhead during runtime
- Recommended when quality is prioritized over speed

**Sources:** [FastChat/docs/gptq.md:51-60]()

## Platform-Specific Considerations

### Windows

```bash
cd repositories/GPTQ-for-LLaMa
git switch old-cuda
python3 setup_cuda.py install
```

Windows users must use the `old-cuda` branch due to compatibility with Windows CUDA toolchains. Performance may differ from Linux benchmarks.

### Linux

```bash
cd repositories/GPTQ-for-LLaMa
git switch fastest-inference-4bit
python3 setup_cuda.py install
```

Linux users should use the `fastest-inference-4bit` branch for optimal performance with the latest CUDA kernel optimizations.

### CUDA Requirements

- CUDA Toolkit 11.0 or higher
- GPU with Compute Capability 6.1 or higher (Pascal architecture or newer)
- Compatible PyTorch installation with CUDA support

**Sources:** [FastChat/docs/gptq.md:5-20]()

## Model Availability

Pre-quantized GPTQ models are available on Hugging Face, typically with naming patterns:
- `{model-name}-GPTQ-4bit-{groupsize}g`
- Example: `vicuna-7B-1.1-GPTQ-4bit-128g`

Common checkpoint file formats:
- `.safetensors` (recommended, faster loading)
- `.pt` (PyTorch pickle format)

Use `git lfs` to download these models efficiently:

```bash
git lfs install
git clone https://huggingface.co/TheBloke/vicuna-7B-1.1-GPTQ-4bit-128g
```

**Sources:** [FastChat/docs/gptq.md:30-36]()

## Comparison with Other Quantization Methods

| Method | Precision | Calibration | Speed | Memory | Quality |
|--------|-----------|-------------|-------|---------|---------|
| FP16 | 16-bit | None | Baseline | 100% | Baseline |
| GPTQ | 4-bit | Required | 0.89x-1.44x | ~33% | PPL +0.1-2.3% |
| AWQ | 4-bit | Required | ~1.5x | ~33% | PPL +0.1% |

For AWQ quantization details, see [AWQ 4-bit Quantization](#4.4.2).

**Sources:** [FastChat/docs/gptq.md:51-60]()

---

