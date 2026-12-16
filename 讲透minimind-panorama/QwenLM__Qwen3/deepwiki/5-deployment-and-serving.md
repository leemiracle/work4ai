<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3 · page 5 Deployment and Serving · fetched 2026-11-26 -->

# Deployment and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/deployment/tgi.po](docs/locales/zh_CN/LC_MESSAGES/deployment/tgi.po)
- [docs/source/deployment/tgi.rst](docs/source/deployment/tgi.rst)
- [docs/source/framework/LlamaIndex.rst](docs/source/framework/LlamaIndex.rst)

</details>



This document covers production deployment and high-performance serving solutions for Qwen3 models. It focuses on containerized deployment, distributed inference, API serving, and optimization techniques for production environments.

For local development and experimentation with Qwen3 models, see [Local Execution with llama.cpp](#4.1) and [Local Execution with Ollama](#4.2). For multi-cloud deployment strategies, see [Multi-Cloud Deployment with SkyPilot](#5.1). For specialized hardware deployment, see [Specialized Hardware Deployment](#5.2).

## Deployment Architecture Overview

Qwen3 models support multiple deployment patterns, from single-node serving to distributed multi-GPU deployments. The architecture provides OpenAI-compatible APIs across different serving frameworks.

```mermaid
flowchart TB
    subgraph "Client Applications"
        CLIENT_OPENAI["OpenAI Python Client"]
        CLIENT_HTTP["HTTP/REST Clients"]
        CLIENT_CURL["cURL/CLI Tools"]
    end
    
    subgraph "API Layer"
        OPENAI_API["OpenAI Compatible API<br/>/v1/chat/completions"]
        STREAM_API["Streaming API<br/>/generate_stream"]
    end
    
    subgraph "Serving Frameworks"
        TGI_SERVER["TGI Docker Container<br/>ghcr.io/huggingface/text-generation-inference"]
        VLLM_SERVER["vLLM Server<br/>--enable-auto-tool-choice"]
        SGLANG_SERVER["SGLang Server<br/>--reasoning-parser"]
        TRANSFORMERS_SERVER["HF Transformers<br/>Direct Integration"]
    end
    
    subgraph "Model Loading"
        MODEL_LOADER["Model Loader"]
        QUANTIZED_MODELS["Quantized Models<br/>GPTQ/AWQ/EETQ"]
        ORIGINAL_MODELS["Original Models<br/>FP16/BF16"]
    end
    
    subgraph "Hardware Layer"
        SINGLE_GPU["Single GPU<br/>Local Deployment"]
        MULTI_GPU["Multi-GPU<br/>--num-shard flag"]
        DISTRIBUTED["Distributed<br/>Tensor Parallelism"]
    end
    
    CLIENT_OPENAI --> OPENAI_API
    CLIENT_HTTP --> OPENAI_API
    CLIENT_CURL --> STREAM_API
    
    OPENAI_API --> TGI_SERVER
    OPENAI_API --> VLLM_SERVER
    STREAM_API --> SGLANG_SERVER
    
    TGI_SERVER --> MODEL_LOADER
    VLLM_SERVER --> MODEL_LOADER
    SGLANG_SERVER --> MODEL_LOADER
    
    MODEL_LOADER --> QUANTIZED_MODELS
    MODEL_LOADER --> ORIGINAL_MODELS
    
    TGI_SERVER --> SINGLE_GPU
    TGI_SERVER --> MULTI_GPU
    VLLM_SERVER --> DISTRIBUTED
```

**Sources:** [docs/source/deployment/tgi.rst:1-190]()

## Text Generation Inference (TGI) Deployment

TGI provides production-ready serving for Qwen3 models through Docker containers. The `ghcr.io/huggingface/text-generation-inference:2.0` image supports tensor parallelism, token streaming, and speculative decoding.

### Basic TGI Deployment

The standard deployment pattern uses Docker with GPU access and shared memory configuration:

```bash
model=Qwen/Qwen3-7B-Instruct
volume=$PWD/data

docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 --model-id $model
```

### API Endpoints and Usage

TGI exposes both native and OpenAI-compatible endpoints:

| Endpoint | Purpose | Format |
|----------|---------|---------|
| `/generate_stream` | Native streaming API | TGI-specific JSON |
| `/v1/chat/completions` | OpenAI Chat Completions | OpenAI format |
| `/v1/completions` | OpenAI Completions | OpenAI format |

The OpenAI-compatible endpoint follows standard patterns:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8080/v1/",
    api_key=""  # not used locally
)

chat_completion = client.chat.completions.create(
    model="",  # ignored by TGI
    messages=[
        {"role": "system", "content": "You are Qwen, created by Alibaba Cloud."},
        {"role": "user", "content": "Tell me about large language models."}
    ],
    stream=True,
    temperature=0.7,
    max_tokens=512
)
```

**Sources:** [docs/source/deployment/tgi.rst:42-103]()

## Quantization for Production Serving

TGI supports multiple quantization schemes to optimize memory usage and inference speed:

```mermaid
graph LR
    subgraph "Data-Dependent Quantization"
        GPTQ_MODEL["GPTQ Models<br/>--quantize gptq"]
        AWQ_MODEL["AWQ Models<br/>--quantize awq"]
        CALIBRATION_DATA["Calibration Dataset<br/>Required for training"]
    end
    
    subgraph "Data-Agnostic Quantization"
        EETQ_QUANT["EETQ Quantization<br/>--quantize eetq"]
        ORIGINAL_INPUT["Original Model<br/>No pre-quantization needed"]
    end
    
    subgraph "Model Collections"
        QWEN_GPTQ["Qwen/Qwen3-7B-Instruct-GPTQ-Int4"]
        QWEN_AWQ["Qwen/Qwen3-7B-Instruct-AWQ"]
        QWEN_ORIGINAL["Qwen/Qwen3-7B-Instruct"]
    end
    
    CALIBRATION_DATA --> GPTQ_MODEL
    CALIBRATION_DATA --> AWQ_MODEL
    ORIGINAL_INPUT --> EETQ_QUANT
    
    QWEN_GPTQ --> GPTQ_MODEL
    QWEN_AWQ --> AWQ_MODEL
    QWEN_ORIGINAL --> EETQ_QUANT
```

### GPTQ Deployment

Pre-quantized GPTQ models require the `--quantize gptq` flag:

```bash
model=Qwen/Qwen3-7B-Instruct-GPTQ-Int4
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model --quantize gptq
```

### EETQ Runtime Quantization

EETQ performs quantization at runtime without requiring pre-quantized models:

```bash
model=Qwen/Qwen3-7B-Instruct
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model --quantize eetq
```

**Sources:** [docs/source/deployment/tgi.rst:106-134]()

## Multi-GPU Deployment and Scaling

TGI supports tensor parallelism across multiple GPUs using the `--num-shard` parameter:

```mermaid
graph TB
    subgraph "Load Balancer Layer"
        LB["Load Balancer<br/>Request Distribution"]
    end
    
    subgraph "TGI Instance"
        COORDINATOR["Model Coordinator<br/>Tensor Parallel Coordinator"]
        
        subgraph "GPU Shards"
            SHARD0["GPU 0<br/>Model Shard 0"]
            SHARD1["GPU 1<br/>Model Shard 1"]
            SHARDN["GPU N<br/>Model Shard N"]
        end
        
        NCCL["NCCL Communication<br/>--shm-size 1g required"]
    end
    
    subgraph "Memory Configuration"
        BATCH_TOKENS["--max-batch-prefill-tokens<br/>Batch Processing Control"]
        TOTAL_TOKENS["--max-total-tokens<br/>Total Context Limit"]
        INPUT_TOKENS["--max-input-tokens<br/>Input Length Limit"]
    end
    
    LB --> COORDINATOR
    COORDINATOR --> SHARD0
    COORDINATOR --> SHARD1
    COORDINATOR --> SHARDN
    
    SHARD0 <--> NCCL
    SHARD1 <--> NCCL
    SHARDN <--> NCCL
    
    COORDINATOR --> BATCH_TOKENS
    COORDINATOR --> TOTAL_TOKENS
    COORDINATOR --> INPUT_TOKENS
```

### Multi-GPU Configuration

The `--num-shard` parameter distributes model layers across GPUs:

```bash
model=Qwen/Qwen3-32B-Instruct
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model --num-shard 4
```

### Memory Management

Large context windows require careful memory parameter tuning:

```bash
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model \
    --max-batch-prefill-tokens 4096 \
    --max-total-tokens 4096 \
    --max-input-tokens 2048
```

**Sources:** [docs/source/deployment/tgi.rst:138-190]()

## Performance Optimization Features

### Speculative Decoding

Speculative decoding reduces per-token latency by predicting future tokens:

```bash
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model --speculate 2
```

The `--speculate` parameter controls the number of tokens to speculate. Performance gains vary by task type, with optimal results for code generation and repetitive text.

### Hardware-Specific Optimizations

TGI supports multiple hardware backends:

| Hardware | Configuration | Use Case |
|----------|---------------|----------|
| NVIDIA GPUs | `--gpus all` | Standard deployment |
| AMD GPUs | ROCm support | AMD hardware |
| Intel Gaudi | `tgi-gaudi` image | Intel accelerators |
| AWS Inferentia | Inferentia support | AWS deployment |

**Sources:** [docs/source/deployment/tgi.rst:151-167]()

## Framework Integration Patterns

Different serving frameworks provide specialized capabilities:

```mermaid
graph TB
    subgraph "Framework Capabilities"
        TGI_FEATURES["TGI Framework<br/>- Docker deployment<br/>- Tensor parallelism<br/>- Speculative decoding<br/>- HF ecosystem"]
        
        VLLM_FEATURES["vLLM Framework<br/>- High throughput<br/>- PagedAttention<br/>- Tool calling<br/>- Continuous batching"]
        
        SGLANG_FEATURES["SGLang Framework<br/>- Structured generation<br/>- Reasoning modes<br/>- Grammar constraints<br/>- Fast inference"]
    end
    
    subgraph "API Standards"
        OPENAI_COMPAT["OpenAI API<br/>/v1/chat/completions<br/>/v1/completions"]
    end
    
    subgraph "Deployment Targets"
        PROD_DEPLOY["Production Deployment<br/>Containerized services"]
        DEV_DEPLOY["Development Deployment<br/>Local testing"]
        CLOUD_DEPLOY["Cloud Deployment<br/>Managed services"]
    end
    
    TGI_FEATURES --> OPENAI_COMPAT
    VLLM_FEATURES --> OPENAI_COMPAT
    SGLANG_FEATURES --> OPENAI_COMPAT
    
    OPENAI_COMPAT --> PROD_DEPLOY
    OPENAI_COMPAT --> DEV_DEPLOY
    OPENAI_COMPAT --> CLOUD_DEPLOY
```

### Framework Selection Criteria

| Use Case | Recommended Framework | Key Benefits |
|----------|----------------------|--------------|
| Production serving | TGI | Docker packaging, enterprise features |
| High-throughput batch | vLLM | PagedAttention, continuous batching |
| Structured generation | SGLang | Grammar constraints, reasoning modes |
| Quick development | HF Transformers | Direct library integration |

**Sources:** [docs/source/deployment/tgi.rst:1-25](), [docs/source/framework/LlamaIndex.rst:1-142]()

## Container and Service Management

### Docker Configuration Best Practices

Essential Docker parameters for production deployment:

| Parameter | Purpose | Recommendation |
|-----------|---------|----------------|
| `--gpus all` | GPU access | Required for GPU inference |
| `--shm-size 1g` | Shared memory | Required for NCCL performance |
| `-p 8080:80` | Port mapping | Standard HTTP port mapping |
| `-v $volume:/data` | Model caching | Persistent model storage |

### Health Checks and Monitoring

TGI provides health endpoints for container orchestration:

```bash
# Health check endpoint
curl http://localhost:8080/health

# Metrics endpoint (if enabled)
curl http://localhost:8080/metrics
```

### Environment Variable Configuration

Common environment variables for TGI deployment:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | GPU selection | `0,1,2,3` |
| `NCCL_DEBUG` | NCCL debugging | `INFO` |
| `HF_TOKEN` | Hugging Face auth | `hf_xxxxx` |

**Sources:** [docs/source/deployment/tgi.rst:23-39](), [docs/source/deployment/tgi.rst:140-148]()

## Common Deployment Issues and Solutions

### Memory Management Issues

Long context support requires careful parameter tuning to avoid OOM errors:

```bash
# Conservative settings for large models
--max-batch-prefill-tokens 4096
--max-total-tokens 4096  
--max-input-tokens 2048

# Aggressive settings for smaller models
--max-batch-prefill-tokens 16384
--max-total-tokens 32768
--max-input-tokens 16384
```

### Multi-GPU Communication

NCCL requires shared memory configuration for optimal performance:

```bash
# Required for multi-GPU deployments
--shm-size 1g

# Alternative: use host IPC
--ipc=host
```

### Model Loading and Caching

Persistent volume mounting prevents repeated model downloads:

```bash
# Create persistent model cache
mkdir -p ./model_cache
volume=$PWD/model_cache

# Mount as data directory
-v $volume:/data
```

**Sources:** [docs/source/deployment/tgi.rst:181-190]()

---

