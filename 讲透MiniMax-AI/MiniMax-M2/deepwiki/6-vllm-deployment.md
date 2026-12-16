<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 6 vLLM Deployment · fetched 2026-12-14 -->

# vLLM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This document provides a comprehensive guide to deploying the MiniMax-M2 model using the vLLM inference engine. It covers environment setup, hardware configurations, and operational parameters specific to vLLM.

For choosing between deployment options, see [Deployment Options](#4.1). For SGLang deployment instead, see [SGLang Deployment](#5). For general hardware requirements across all deployment methods, see [Hardware Requirements](#4.2).

---

## Overview

vLLM is a high-performance inference engine recommended for MiniMax-M2 deployment. The system provides:

- **High serving throughput** with optimized request batching
- **Efficient memory management** with PagedAttention mechanism
- **OpenAI-compatible API** via `/v1/chat/completions` endpoint
- **Day-0 support** for MiniMax-M2 model architecture
- **Native tool calling** with `--tool-call-parser minimax_m2` support
- **Reasoning preservation** via `--reasoning-parser minimax_m2_append_think`

vLLM supports two primary deployment configurations:
- **4-GPU setup**: 4x 96GB GPUs supporting up to 400K context tokens
- **8-GPU setup**: 8x 144GB GPUs supporting up to 3M context tokens with expert parallelism

**Sources:** [docs/vllm_deploy_guide.md:1-31]()

---

## System Requirements

### Minimum Requirements

| Component | Specification |
|-----------|--------------|
| **Operating System** | Linux |
| **Python Version** | 3.9 - 3.12 |
| **GPU Compute Capability** | 7.0 or higher |
| **Model Weights Storage** | 220 GB |
| **Context Memory** | 240 GB per 1M tokens |

### Recommended Hardware Configurations

| Configuration | GPUs | Total VRAM | Max Context Length |
|---------------|------|------------|-------------------|
| **Standard** | 4x 96GB | 384 GB | 400K tokens |
| **Extended** | 8x 144GB | 1152 GB | 3M tokens |

**Important:** These configurations assume you need capacity for both model weights (220 GB) and active context. Actual VRAM usage scales with concurrent requests and context length.

**Sources:** [docs/vllm_deploy_guide.md:15-31]()

---

## vLLM Architecture for MiniMax-M2

```mermaid
graph TB
    subgraph "Client Layer"
        CurlClient["curl client"]
        OpenAISDK["OpenAI SDK client"]
        CustomClient["Custom HTTP client"]
    end
    
    subgraph "vLLM Server Process"
        APIServer["vllm serve<br/>OpenAI-compatible API<br/>Port 8000"]
        
        subgraph "Parser Layer"
            ToolParser["--tool-call-parser minimax_m2<br/>Extracts tool invocations"]
            ReasonParser["--reasoning-parser minimax_m2_append_think<br/>Preserves think tags"]
        end
        
        subgraph "Parallelism Layer"
            TPLayer["--tensor-parallel-size N<br/>Distributes layers across GPUs"]
            EPLayer["--enable_expert_parallel<br/>8-GPU only: distributes experts"]
        end
        
        subgraph "Model Loading"
            TrustCode["--trust-remote-code<br/>Enables custom model code"]
            FastGPU["SAFETENSORS_FAST_GPU=1<br/>Optimized weight loading"]
        end
        
        subgraph "Memory & Execution"
            CudaGraph["cudagraph_mode<br/>PIECEWISE for stability"]
            MemMgmt["PagedAttention<br/>Dynamic KV cache"]
        end
    end
    
    subgraph "Model Storage"
        HFCache["HuggingFace Cache<br/>~/.cache/huggingface"]
        ModelWeights["MiniMaxAI/MiniMax-M2<br/>220GB safetensors"]
    end
    
    subgraph "GPU Hardware"
        GPU4["4x 96GB GPUs<br/>tensor-parallel=4"]
        GPU8["8x 144GB GPUs<br/>tensor-parallel=8<br/>expert-parallel enabled"]
    end
    
    CurlClient --> APIServer
    OpenAISDK --> APIServer
    CustomClient --> APIServer
    
    APIServer --> ToolParser
    APIServer --> ReasonParser
    
    ToolParser --> TPLayer
    ReasonParser --> TPLayer
    TPLayer --> EPLayer
    
    EPLayer --> TrustCode
    TrustCode --> FastGPU
    FastGPU --> MemMgmt
    MemMgmt --> CudaGraph
    
    ModelWeights --> HFCache
    HFCache --> FastGPU
    
    TPLayer --> GPU4
    EPLayer --> GPU8
```

**vLLM Component Architecture for MiniMax-M2**: This diagram maps the vLLM deployment stack from client requests through parsing layers, parallelism configuration, and hardware utilization. Key configuration parameters like `--tensor-parallel-size` and `--enable_expert_parallel` directly control GPU distribution strategy.

**Sources:** [docs/vllm_deploy_guide.md:33-105]()

---

## Quick Start Commands

### 4-GPU Deployment

For systems with 4x 96GB GPUs, supporting up to 400K context tokens:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Key Parameters:**
- `SAFETENSORS_FAST_GPU=1`: Environment variable for optimized weight loading
- `MiniMaxAI/MiniMax-M2`: HuggingFace model identifier
- `--tensor-parallel-size 4`: Distributes model layers across 4 GPUs
- `--tool-call-parser minimax_m2`: Enables native tool call parsing
- `--reasoning-parser minimax_m2_append_think`: Preserves `` tags (preserved by `reasoning-parser`)
- Structured output if tool calls are invoked

For detailed message format requirements including `<think>` tag preservation, see [Message Format Requirements](#8.2). For tool calling integration, see [Tool Calling System](#7).

**Sources:** [docs/vllm_deploy_guide.md:65-79]()

---

## Key Differences from SGLang

| Aspect | vLLM | SGLang |
|--------|------|--------|
| **Installation** | `uv pip install triton-kernels vllm` | `pip install flashinfer-cu124 sglang` |
| **Tensor Parallelism Flag** | `--tensor-parallel-size N` | `--tp-size N` |
| **Expert Parallelism Flag** | `--enable_expert_parallel` | `--ep-size N` (explicit count) |
| **Tool Call Parser** | `--tool-call-parser minimax_m2` | `--tool-call-parser minimax-m2` (hyphen) |
| **Reasoning Parser** | `--reasoning-parser minimax_m2_append_think` | `--reasoning-parser minimax-append-think` |
| **Fast Loading** | `SAFETENSORS_FAST_GPU=1` environment variable | Native in recent versions |
| **CUDA Graph Mode** | `--compilation-config` JSON format | `--cuda-graph-max-batch-size` |
| **Default Port** | 8000 | 30000 |

Both engines provide OpenAI-compatible APIs at `/v1/chat/completions` and support the same message format.

**Sources:** [docs/vllm_deploy_guide.md:1-105](), [docs/sglang_deploy_guide.md:1-130]() (inferred from context)

---

## Common Deployment Patterns

### Pattern 1: Standard Serving with Tool Calling

**Use Case:** General purpose deployment with tool/function calling support and reasoning preservation.

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Characteristics:**
- Enables automatic tool selection with `--enable-auto-tool-choice`
- Preserves `<think>` tags for reasoning transparency
- 400K token context capacity

---

### Pattern 2: Extended Context with Expert Parallelism

**Use Case:** Large context applications requiring 1M+ token windows (document analysis, code repository processing).

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Characteristics:**
- Requires 8x 144GB GPUs
- Supports up to 3M token context
- Expert parallelism distributes MoE experts across GPUs
- Higher memory overhead per token: 240GB per 1M tokens

---

### Pattern 3: Stability-Optimized Configuration

**Use Case:** Deployments experiencing CUDA memory errors or stability issues.

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

**Characteristics:**
- Adds `--compilation-config` with `PIECEWISE` CUDA graph mode
- Resolves `torch.AcceleratorError: CUDA error: an illegal memory access` issues
- Slightly reduced performance but improved stability
- Recommended when standard configuration produces memory errors

**Sources:** [docs/vllm_deploy_guide.md:45-105]()

---

## Performance Considerations

### Memory Scaling

The MiniMax-M2 model with vLLM requires:

| Component | Memory Requirement |
|-----------|-------------------|
| **Model Weights** | 220 GB (fixed) |
| **KV Cache per 1M tokens** | 240 GB |
| **System Overhead** | ~10-20 GB per GPU |

**Example Calculations:**

**4-GPU Setup (384 GB total VRAM):**
- Model weights: 220 GB
- Available for KV cache: ~160 GB
- Max active context: ~650K tokens (accounting for overhead)
- **Practical limit: 400K tokens** (safe margin for concurrent requests)

**8-GPU Setup (1152 GB total VRAM):**
- Model weights: 220 GB
- Available for KV cache: ~900 GB
- Max active context: ~3.7M tokens (accounting for overhead)
- **Practical limit: 3M tokens** (safe margin)

### Throughput Optimization

- **Tensor Parallelism**: Use maximum GPU count available for your hardware
- **Batch Processing**: vLLM automatically batches compatible requests
- **KV Cache Management**: PagedAttention dynamically allocates memory blocks
- **Expert Parallelism**: Essential for 8-GPU deployments to distribute MoE expert computation

**Sources:** [docs/vllm_deploy_guide.md:24-31]()

---

## Integration with Inference Parameters

vLLM serves an OpenAI-compatible API. For optimal MiniMax-M2 performance, use these recommended inference parameters in your API requests:

```json
{
  "model": "MiniMaxAI/MiniMax-M2",
  "temperature": 1.0,
  "top_p": 0.95,
  "top_k": 40,
  "messages": [...]
}
```

See [Inference Parameters](#8.1) for detailed parameter explanations and [API Endpoints](#8.3) for complete API request/response schemas.

**Sources:** [docs/vllm_deploy_guide.md:65-79]()

---

## Subsections

This page has the following detailed subsections:

- **[6.1 Environment Setup](#6.1)**: Installation of vLLM, triton-kernels, and Python environment configuration
- **[6.2 4-GPU Configuration](#6.2)**: Step-by-step guide for 4x 96GB GPU deployment
- **[6.3 8-GPU Configuration](#6.3)**: Step-by-step guide for 8x 144GB GPU deployment with expert parallelism
- **[6.4 vLLM Configuration Parameters](#6.4)**: Complete reference for all `vllm serve` command-line parameters
- **[6.5 vLLM Troubleshooting](#6.5)**: Solutions for common deployment errors including CUDA, network, and version issues

---

## Getting Support

For vLLM deployment issues with MiniMax-M2:

1. **Technical Support**: Email [model@minimax.io](mailto:model@minimax.io)
2. **GitHub Issues**: Submit issues to [MiniMax-AI GitHub](https://github.com/MiniMax-AI)
3. **vLLM Documentation**: Review [official vLLM docs](https://docs.vllm.ai/en/stable/) for engine-specific questions

**Sources:** [docs/vllm_deploy_guide.md:107-115]()

---

