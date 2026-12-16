<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page Community Accelerators · fetched 2026-11-19 -->

# Community Accelerators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document covers third-party acceleration projects developed by the open-source community to optimize ChatGLM2-6B inference performance beyond the official implementation. These accelerators target specific hardware platforms and use cases that differ from the standard deployment options.

For official deployment methods using the base repository, see:
- GPU deployment with quantization: [GPU Deployment & Quantization](#3.4.1)
- CPU deployment using the official implementation: [CPU Deployment](#3.4.2)
- Mac deployment with MPS backend: [Mac Deployment (MPS Backend)](#3.4.3)

**Sources:** [README.md:57-60](), [README_EN.md:51-55]()

---

## Overview

The ChatGLM2-6B community has developed three primary acceleration projects, each optimized for different deployment scenarios:

| Project | Target Platform | Primary Optimization | Repository |
|---------|----------------|---------------------|------------|
| **fastllm** | Cross-platform (GPU/CPU/Mobile) | Batch inference throughput | github.com/ztxz16/fastllm |
| **chatglm.cpp** | CPU (especially Mac) | Real-time CPU inference | github.com/li-plus/chatglm.cpp |
| **ChatGLM2-TPU** | TPU edge devices | Edge deployment on BM1684X | github.com/sophgo/ChatGLM2-TPU |

These projects provide alternative inference engines that replace the standard PyTorch-based implementation with specialized runtime systems.

**Sources:** [README.md:57-60](), [README_EN.md:51-55]()

---

## Accelerator Architecture Comparison

```mermaid
graph TB
    subgraph "Official Implementation"
        BaseModel["ChatGLM2-6B Model<br/>THUDM/chatglm2-6b"]
        BaseModel --> PyTorch["PyTorch Runtime<br/>transformers library"]
        PyTorch --> OfficialGPU["GPU: CUDA/MPS<br/>FP16/INT8/INT4"]
        PyTorch --> OfficialCPU["CPU: Float/INT4<br/>gcc + openmp"]
    end
    
    subgraph "fastllm Accelerator"
        FastLLMModel["ChatGLM2-6B Weights<br/>Converted format"]
        FastLLMModel --> FastLLMRuntime["fastllm Runtime<br/>Custom C++ engine"]
        FastLLMRuntime --> FastGPU["GPU Batch Inference<br/>10,000+ tok/s"]
        FastLLMRuntime --> FastMobile["Mobile Devices<br/>3GB+ RAM<br/>Snapdragon 865: 4-5 tok/s"]
    end
    
    subgraph "chatglm.cpp Accelerator"
        CPPModel["ChatGLM2-6B Weights<br/>GGML quantized"]
        CPPModel --> CPPRuntime["chatglm.cpp Runtime<br/>GGML-based"]
        CPPRuntime --> MacCPU["MacBook CPU<br/>Real-time dialogue<br/>INT4/INT8 quantization"]
    end
    
    subgraph "ChatGLM2-TPU Accelerator"
        TPUModel["ChatGLM2-6B Weights<br/>TPU-optimized"]
        TPUModel --> TPURuntime["TPU Runtime<br/>Sophgo SDK"]
        TPURuntime --> BM1684X["BM1684X Chip<br/>16T@FP16, 16GB<br/>~5 tok/s"]
    end
    
    BaseModel -.->|"Model weights<br/>source"| FastLLMModel
    BaseModel -.->|"Model weights<br/>source"| CPPModel
    BaseModel -.->|"Model weights<br/>source"| TPUModel
```

**Diagram: Community Accelerator Architectures** - Each accelerator provides a specialized runtime that replaces the official PyTorch implementation, converting and loading ChatGLM2-6B weights in optimized formats.

**Sources:** [README.md:57-60](), [README_EN.md:51-55]()

---

## fastllm: Cross-Platform Batch Inference Acceleration

### Overview

**fastllm** is a universal platform acceleration solution designed for high-throughput batch inference across GPU, CPU, and mobile devices.

### Key Characteristics

- **Cross-platform support**: Single codebase for GPU, CPU, and ARM mobile processors
- **Batch inference optimization**: Achieves 10,000+ tokens/second on single GPU with batched requests
- **Mobile deployment**: Runs on devices with minimum 3GB RAM
- **Custom C++ runtime**: Replaces PyTorch with optimized inference engine

### Performance Metrics

| Hardware | Memory Requirement | Throughput |
|----------|-------------------|------------|
| Single GPU (batch inference) | Varies by batch size | 10,000+ tokens/s |
| Snapdragon 865 (mobile) | 3GB minimum | 4-5 tokens/s |

### Use Cases

1. **High-throughput API servers**: Serving multiple concurrent requests
2. **Mobile applications**: On-device inference for edge AI applications
3. **Resource-constrained environments**: Deployment where PyTorch overhead is prohibitive

### Integration Approach

fastllm requires converting ChatGLM2-6B weights from the official format to fastllm's internal format. The conversion process:

1. Load official weights from `THUDM/chatglm2-6b` or local checkpoint
2. Convert to fastllm format using fastllm conversion tools
3. Load converted weights in fastllm runtime
4. Inference through fastllm API (differs from `model.chat()` interface)

**Sources:** [README.md:58](), [README_EN.md:53]()

---

## chatglm.cpp: CPU Quantization for Real-Time Inference

### Overview

**chatglm.cpp** is a CPU-optimized inference engine inspired by llama.cpp, focusing on real-time dialogue on MacBooks and other CPU-only systems.

### Key Characteristics

- **CPU-optimized**: Designed specifically for efficient CPU inference
- **GGML-based quantization**: Uses GGML framework for INT4/INT8 quantization
- **Mac optimization**: Particular focus on MacBook performance
- **Real-time capability**: Enables interactive dialogue on CPU without GPU

### Architecture

```mermaid
graph LR
    subgraph "chatglm.cpp Pipeline"
        OfficialWeights["Official Weights<br/>THUDM/chatglm2-6b"]
        OfficialWeights --> Converter["Weight Converter<br/>FP16 → GGML format"]
        Converter --> GGMLWeights["GGML Quantized Weights<br/>INT4/INT8"]
        GGMLWeights --> CPPRuntime["chatglm.cpp Runtime"]
        CPPRuntime --> CPUInference["CPU Inference<br/>Optimized kernels"]
        CPUInference --> RealtimeChat["Real-time Dialogue<br/>Interactive latency"]
    end
    
    subgraph "Official Mac Deployment"
        OfficialMacWeights["Official Weights"]
        OfficialMacWeights --> PyTorchMPS["PyTorch MPS Backend<br/>model.to('mps')"]
        PyTorchMPS --> MacGPU["Mac GPU Inference<br/>13GB memory required"]
    end
```

**Diagram: chatglm.cpp vs Official Mac Deployment** - chatglm.cpp provides CPU-based inference as an alternative to the official MPS backend GPU deployment.

**Sources:** [README.md:59](), [README.md:340](), [README_EN.md:54]()

### Performance Characteristics

- **Latency**: Optimized for real-time interactive dialogue (specific tokens/s not documented)
- **Memory**: Lower memory footprint than official implementation due to GGML quantization
- **Compatibility**: Works on any CPU, with special optimizations for Mac architectures

### Relationship to Official Mac Deployment

The official repository supports Mac deployment via:
- MPS backend: [README.md:327-340]() using `model.to('mps')`
- Requires PyTorch-Nightly
- Loads model from local path
- Requires ~13GB memory for FP16 model

chatglm.cpp offers an alternative that:
- Uses CPU instead of Mac GPU (MPS)
- Provides quantized models with lower memory requirements
- May offer better performance on CPU-only or memory-constrained Macs
- Replaces the `model.chat()` interface with chatglm.cpp API

**Sources:** [README.md:327-340](), [README.md:340](), [README_EN.md:54]()

### Use Cases

1. **MacBook users without GPU**: CPU-only inference without MPS backend
2. **Memory-constrained Macs**: Models that exceed MPS backend memory limits
3. **Cross-platform CPU deployment**: Consistent CPU inference across operating systems
4. **Offline applications**: Lightweight deployment without PyTorch dependency

**Sources:** [README.md:59](), [README.md:340]()

---

## ChatGLM2-TPU: Edge Deployment on Sophgo Chips

### Overview

**ChatGLM2-TPU** is a TPU-accelerated inference solution targeting Sophgo's BM1684X edge computing chip, enabling deployment on specialized edge hardware.

### Key Characteristics

- **TPU acceleration**: Leverages Tensor Processing Unit for efficient inference
- **Edge-optimized**: Designed for BM1684X chip (16T@FP16 compute, 16GB memory)
- **Real-time performance**: Achieves ~5 tokens/s on edge device
- **End-side deployment**: Enables AI inference on edge devices without cloud connectivity

### Hardware Target: BM1684X Chip

| Specification | Value |
|--------------|-------|
| Compute capability | 16 TOPS @ FP16 |
| Memory | 16GB DDR |
| Form factor | Edge/embedded chip |
| Performance (ChatGLM2-6B) | ~5 tokens/s |

### Deployment Architecture

```mermaid
graph TB
    subgraph "Cloud/Development Environment"
        DevModel["ChatGLM2-6B Model<br/>THUDM/chatglm2-6b"]
        DevModel --> TPUCompiler["TPU Compiler<br/>Sophgo toolchain"]
        TPUCompiler --> CompiledModel["TPU-optimized Model<br/>BM1684X format"]
    end
    
    subgraph "Edge Device: BM1684X"
        CompiledModel --> EdgeDeploy["Edge Deployment"]
        EdgeDeploy --> TPURuntime["TPU Runtime<br/>Sophgo SDK"]
        TPURuntime --> Inference["Inference Engine<br/>16T@FP16<br/>16GB DDR"]
        Inference --> Output["Output: ~5 tok/s<br/>Real-time generation"]
    end
    
    subgraph "Comparison: Standard GPU"
        GPUModel["ChatGLM2-6B<br/>Official implementation"]
        GPUModel --> A100["A100-SXM4-80G<br/>PyTorch 2.0"]
        A100 --> GPUPerf["44.62 tok/s<br/>(bf16 precision)"]
    end
```

**Diagram: ChatGLM2-TPU Edge Deployment Flow** - Model is compiled for TPU in development environment, then deployed to BM1684X edge devices.

**Sources:** [README.md:60](), [README_EN.md:55](), [README.md:124-131]()

### Performance Comparison

Comparing ChatGLM2-TPU edge deployment to official implementation:

| Metric | Official (A100 GPU) | ChatGLM2-TPU (BM1684X) | Ratio |
|--------|-------------------|----------------------|-------|
| Inference speed | 44.62 tok/s | ~5 tok/s | ~8.9x slower |
| Hardware cost | High (datacenter GPU) | Low (edge chip) | Significantly lower |
| Power consumption | High (~400W) | Low (edge device) | Much lower |
| Deployment location | Cloud/datacenter | Edge/on-device | Local processing |

The performance trade-off enables use cases where edge deployment is critical despite lower throughput.

**Sources:** [README.md:60](), [README.md:124-131](), [README_EN.md:55]()

### Use Cases

1. **IoT and edge AI**: Devices requiring on-device inference without cloud connectivity
2. **Privacy-sensitive applications**: Data processing must remain on edge device
3. **Low-power deployments**: Battery-powered or power-constrained environments
4. **Latency-critical edge applications**: Where network latency to cloud is prohibitive
5. **Distributed edge networks**: Multiple edge devices with local inference capabilities

**Sources:** [README.md:60](), [README_EN.md:55]()

---

## Performance Comparison Matrix

The following table compares the community accelerators against the official implementation across key metrics:

| Metric | Official (GPU) | Official (CPU) | fastllm | chatglm.cpp | ChatGLM2-TPU |
|--------|---------------|----------------|---------|-------------|--------------|
| **Single-request throughput** | 44.62 tok/s (A100) | Not specified | Varies by hardware | Real-time dialogue | ~5 tok/s |
| **Batch throughput** | Not optimized | N/A | 10,000+ tok/s | N/A | N/A |
| **Memory (GPU)** | 5.5-13.1GB (INT4-FP16) | 32GB RAM (FP16) | Varies | N/A | 16GB (BM1684X) |
| **Mobile support** | No | No | Yes (3GB+) | No | Edge devices |
| **Mac CPU optimization** | Via PyTorch | Via PyTorch | No | Yes | No |
| **Quantization formats** | INT4, INT8, FP16, BF16 | INT4, Float | Custom | GGML INT4/INT8 | TPU-optimized |
| **Runtime dependency** | PyTorch + transformers | PyTorch | fastllm engine | chatglm.cpp | Sophgo TPU SDK |
| **API compatibility** | `model.chat()` | `model.chat()` | Custom API | Custom API | Custom API |

**Sources:** [README.md:124-131](), [README.md:135-139](), [README.md:57-60](), [README_EN.md:51-55]()

---

## Selection Guide

### When to Use Official Implementation

Use the official repository deployment ([GPU Deployment](#3.4.1), [CPU Deployment](#3.4.2), [Mac Deployment](#3.4.3)) when:

- You need compatibility with the `model.chat()` and `model.stream_chat()` APIs
- You're using P-Tuning v2 or full fine-tuning from this repository
- You want to stay on the official update path
- You're deploying on standard CUDA GPUs or modern CPUs
- You need to integrate with the web demos, CLI, or API servers in this repository

**Sources:** [README.md:174-348]()

### When to Use fastllm

Choose fastllm when:

- **High-throughput batch inference**: Serving many concurrent requests (e.g., API server with 10,000+ tok/s requirement)
- **Mobile deployment**: Running on Snapdragon or other ARM mobile processors with 3GB+ RAM
- **Cross-platform needs**: Single deployment solution across GPU, CPU, and mobile
- **Production API servers**: Where batch throughput is more important than single-request latency

**Sources:** [README.md:58](), [README_EN.md:53]()

### When to Use chatglm.cpp

Choose chatglm.cpp when:

- **Mac CPU inference**: MacBook or Mac Mini without GPU, or GPU memory is insufficient
- **CPU-only environments**: Servers or workstations without GPU
- **Real-time dialogue on CPU**: Interactive applications requiring responsive CPU inference
- **Lightweight deployment**: Minimizing dependencies (no PyTorch required)
- **Similar to llama.cpp workflow**: Familiarity with GGML-based quantization

**Sources:** [README.md:59](), [README.md:340](), [README_EN.md:54]()

### When to Use ChatGLM2-TPU

Choose ChatGLM2-TPU when:

- **Edge device deployment**: Running on Sophgo BM1684X or compatible TPU chips
- **IoT applications**: Edge AI requiring on-device inference
- **Privacy requirements**: Data cannot leave the edge device
- **Power constraints**: Low-power edge computing scenarios
- **Network-disconnected**: Devices without reliable cloud connectivity

**Sources:** [README.md:60](), [README_EN.md:55]()

---

## Integration with Base Repository

### Model Weight Compatibility

All community accelerators start with the official ChatGLM2-6B weights from `THUDM/chatglm2-6b`. The integration flow:

```mermaid
graph TB
    subgraph "Official Repository"
        HFHub["Hugging Face Hub<br/>THUDM/chatglm2-6b"]
        LocalModel["Local Model<br/>Downloaded weights"]
        HFHub --> LocalModel
    end
    
    subgraph "Accelerator Conversion"
        LocalModel --> FastLLMConv["fastllm Converter<br/>→ fastllm format"]
        LocalModel --> CPPConv["chatglm.cpp Converter<br/>→ GGML format"]
        LocalModel --> TPUConv["TPU Compiler<br/>→ BM1684X format"]
        
        FastLLMConv --> FastLLMWeights["fastllm Weights"]
        CPPConv --> CPPWeights["GGML Weights"]
        TPUConv --> TPUWeights["TPU Weights"]
    end
    
    subgraph "Accelerator Runtimes"
        FastLLMWeights --> FastLLMRun["fastllm Runtime"]
        CPPWeights --> CPPRun["chatglm.cpp Runtime"]
        TPUWeights --> TPURun["TPU Runtime"]
    end
    
    subgraph "Official Runtime"
        LocalModel --> PyTorchLoad["PyTorch Load<br/>AutoModel.from_pretrained"]
        PyTorchLoad --> OfficialInf["Official Inference<br/>model.chat()"]
    end
```

**Diagram: Model Weight Flow** - Official weights are converted to accelerator-specific formats, requiring different conversion tools for each runtime.

**Sources:** [README.md:188-230](), [README.md:57-60]()

### API Interface Differences

| Interface Method | Official | fastllm | chatglm.cpp | ChatGLM2-TPU |
|-----------------|----------|---------|-------------|--------------|
| Model loading | `AutoModel.from_pretrained()` | fastllm API | chatglm.cpp API | Sophgo SDK |
| Inference call | `model.chat(tokenizer, prompt, history)` | Custom API | Custom API | Custom API |
| Streaming | `model.stream_chat()` | Depends on implementation | Depends on implementation | Depends on implementation |
| Quantization | `model.quantize(bits)` | Built-in | GGML quantization | TPU optimization |

Applications using community accelerators cannot directly use:
- Web demos: [web_demo.py](), [web_demo2.py]()
- CLI demo: [cli_demo.py]()
- API servers: [api.py](), [openai_api.py]()

These would need to be rewritten to use the accelerator-specific APIs.

**Sources:** [README.md:188-301]()

### Fine-Tuning Compatibility

Community accelerators currently focus on inference optimization. For fine-tuning:

1. **Use official repository for training**: Use P-Tuning v2 or full fine-tuning as documented in [P-Tuning](#4.1) and [Full Fine-Tuning](#4.2)
2. **Export trained weights**: Save checkpoint in standard format
3. **Convert to accelerator format**: Use accelerator-specific conversion tools
4. **Deploy with accelerator runtime**: Load converted weights in target accelerator

The fine-tuning pipeline remains in the official repository; accelerators are used for deployment of trained models.

**Sources:** [README.md:54]()

---

## External Resources

Each community accelerator is maintained in separate repositories:

- **fastllm**: https://github.com/ztxz16/fastllm/
- **chatglm.cpp**: https://github.com/li-plus/chatglm.cpp
- **ChatGLM2-TPU**: https://github.com/sophgo/ChatGLM2-TPU

For issues, feature requests, or documentation specific to an accelerator, refer to the respective repository. This documentation covers only the high-level overview and integration points with the official ChatGLM2-6B repository.

**Sources:** [README.md:57-60](), [README_EN.md:51-55]()

---

