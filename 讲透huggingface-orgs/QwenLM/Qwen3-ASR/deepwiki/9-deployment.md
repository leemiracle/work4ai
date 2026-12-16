<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 9 Deployment · fetched 2026-11-18 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/cli/serve.py](qwen_asr/cli/serve.py)

</details>



This document provides an overview of deploying Qwen3-ASR in production environments. It covers the available deployment options, serving architectures, and considerations for choosing the right deployment method. For detailed guides on specific deployment methods, see [Docker Deployment](#9.1), [DashScope API](#9.2), and [Production Considerations](#9.3). For information about local development setup, see [Installation](#2).

## Deployment Options Overview

Qwen3-ASR provides three primary deployment strategies, each optimized for different use cases and infrastructure requirements:

| Deployment Method | Use Case | Infrastructure | Setup Complexity |
|-------------------|----------|----------------|------------------|
| **Docker Image** | Self-hosted, containerized deployment | Own GPU servers | Low |
| **DashScope API** | Cloud-managed, serverless | Alibaba Cloud | Minimal |
| **Custom Build** | Specialized environments, development | Any GPU infrastructure | Medium |

The Docker deployment is recommended for most production use cases where you control the infrastructure. DashScope provides a fully managed alternative with no infrastructure management required. Custom builds are appropriate when you need specific modifications or are running in specialized environments.

**Sources:** [README.md:578-608](), [README.md:316-324](), [README.md:97-143]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        API_CLIENT["API Clients<br/>(OpenAI SDK, cURL)"]
        WEB_CLIENT["Web Applications<br/>(Gradio, Custom UIs)"]
        PYTHON_CLIENT["Python Scripts<br/>(qwen_asr package)"]
    end
    
    subgraph "Deployment: Docker Container"
        DOCKER_IMAGE["qwenllm/qwen3-asr:cu128"]
        DOCKER_SERVER["qwen-asr-serve<br/>(vLLM backend)"]
        DOCKER_DEMO["qwen-asr-demo<br/>(Gradio UI)"]
        DOCKER_STREAM["qwen-asr-demo-streaming<br/>(Flask streaming)"]
        
        DOCKER_IMAGE --> DOCKER_SERVER
        DOCKER_IMAGE --> DOCKER_DEMO
        DOCKER_IMAGE --> DOCKER_STREAM
    end
    
    subgraph "Deployment: DashScope Cloud"
        DASHSCOPE_RT["Real-time API<br/>(Streaming)"]
        DASHSCOPE_FT["FileTrans API<br/>(Batch)"]
    end
    
    subgraph "Deployment: Custom Build"
        CUSTOM_VLLM["vllm serve<br/>Qwen/Qwen3-ASR-*"]
        CUSTOM_CLI["Custom CLI tools"]
        CUSTOM_PYTHON["Direct Python API"]
    end
    
    subgraph "GPU Infrastructure"
        GPU_DOCKER["CUDA 12.8+<br/>NVIDIA GPU"]
        GPU_CUSTOM["CUDA-compatible GPU"]
    end
    
    subgraph "Model Storage"
        HF["Hugging Face Hub<br/>Qwen/Qwen3-ASR-*"]
        MS["ModelScope<br/>Qwen/Qwen3-ASR-*"]
        LOCAL["Local Model Cache<br/>./Qwen3-ASR-*"]
    end
    
    API_CLIENT --> DOCKER_SERVER
    API_CLIENT --> DASHSCOPE_RT
    API_CLIENT --> DASHSCOPE_FT
    API_CLIENT --> CUSTOM_VLLM
    
    WEB_CLIENT --> DOCKER_DEMO
    WEB_CLIENT --> DOCKER_STREAM
    
    PYTHON_CLIENT --> CUSTOM_PYTHON
    
    DOCKER_SERVER --> GPU_DOCKER
    DOCKER_DEMO --> GPU_DOCKER
    DOCKER_STREAM --> GPU_DOCKER
    
    CUSTOM_VLLM --> GPU_CUSTOM
    CUSTOM_CLI --> GPU_CUSTOM
    CUSTOM_PYTHON --> GPU_CUSTOM
    
    DOCKER_SERVER --> HF
    DOCKER_SERVER --> MS
    DOCKER_SERVER --> LOCAL
    
    CUSTOM_VLLM --> HF
    CUSTOM_VLLM --> MS
    CUSTOM_VLLM --> LOCAL
```

**Deployment Architecture:** This diagram illustrates the three deployment strategies and how client applications interact with each. Docker deployments include pre-configured CLI tools and serving endpoints. DashScope provides managed cloud APIs. Custom builds offer flexibility for specialized environments.

**Sources:** [README.md:447-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

## Docker Deployment

The official Docker image `qwenllm/qwen3-asr:cu128` provides a pre-configured environment with all dependencies, including CUDA 12.8, Python 3, and the complete `qwen-asr[vllm]` package with optional FlashAttention support. This is the recommended deployment method for production self-hosted environments.

### Quick Start

```bash
docker run --gpus all --name qwen3-asr \
    -p 8000:80 \
    --shm-size=4gb \
    -it qwenllm/qwen3-asr:cu128
```

The image includes:
- CUDA 12.8.0 development environment
- Python 3 with `qwen-asr[vllm]` pre-installed
- FlashAttention 2 for optimized inference
- All CLI entry points: `qwen-asr-demo`, `qwen-asr-demo-streaming`, `qwen-asr-serve`
- System dependencies: git, git-lfs, ffmpeg, libsndfile1

For detailed Docker deployment instructions, including volume mounting, persistent containers, and service configuration, see [Docker Deployment](#9.1).

**Sources:** [README.md:578-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

## vLLM Server Deployment

The `qwen-asr-serve` command provides production-ready API serving using vLLM as the inference backend. This is the recommended method for high-throughput production deployments.

### Server Architecture

```mermaid
graph LR
    subgraph "Client Layer"
        OPENAI_SDK["OpenAI SDK"]
        CURL["cURL / HTTP"]
        CUSTOM["Custom Clients"]
    end
    
    subgraph "Server: qwen-asr-serve"
        VLLM_SERVER["vLLM Server Process"]
        API_CHAT["/v1/chat/completions"]
        API_TRANS["/v1/audio/transcriptions"]
        
        VLLM_SERVER --> API_CHAT
        VLLM_SERVER --> API_TRANS
    end
    
    subgraph "Model Layer"
        ASR_MODEL["Qwen3ASRForConditionalGeneration<br/>(vLLM backend)"]
        MODEL_WEIGHTS["Model Weights<br/>Qwen/Qwen3-ASR-1.7B or 0.6B"]
    end
    
    subgraph "GPU Resources"
        GPU_MEM["GPU Memory"]
        CUDA["CUDA Runtime"]
    end
    
    OPENAI_SDK --> API_CHAT
    OPENAI_SDK --> API_TRANS
    CURL --> API_CHAT
    CURL --> API_TRANS
    CUSTOM --> API_CHAT
    
    API_CHAT --> ASR_MODEL
    API_TRANS --> ASR_MODEL
    
    ASR_MODEL --> MODEL_WEIGHTS
    ASR_MODEL --> GPU_MEM
    ASR_MODEL --> CUDA
```

**vLLM Server Architecture:** The `qwen-asr-serve` command wraps `vllm serve` to provide OpenAI-compatible endpoints. The server automatically manages GPU memory, batching, and model loading.

### Starting the Server

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
    --gpu-memory-utilization 0.8 \
    --host 0.0.0.0 \
    --port 8000
```

The server exposes two OpenAI-compatible endpoints:
- `/v1/chat/completions` - Multimodal chat endpoint with audio support
- `/v1/audio/transcriptions` - Dedicated transcription endpoint

All standard `vllm serve` arguments are supported, enabling fine-grained control over GPU allocation, batching, and concurrency.

**Sources:** [README.md:243-283](), [README.md:447-571]()

## DashScope Cloud API

Alibaba Cloud's DashScope provides fully managed Qwen3-ASR inference without requiring infrastructure management. This is ideal for applications that prefer serverless deployment or need to minimize operational overhead.

### API Endpoints

| API Type | Purpose | Documentation (China) | Documentation (International) |
|----------|---------|----------------------|-------------------------------|
| Real-time API | Streaming transcription | [help.aliyun.com](https://help.aliyun.com/zh/model-studio/qwen-real-time-speech-recognition) | [alibabacloud.com](https://www.alibabacloud.com/help/en/model-studio/qwen-real-time-speech-recognition) |
| FileTrans API | Batch transcription | [help.aliyun.com](https://help.aliyun.com/zh/model-studio/qwen-speech-recognition) | [alibabacloud.com](https://www.alibabacloud.com/help/en/model-studio/qwen-speech-recognition) |

DashScope handles:
- Model hosting and versioning
- GPU resource allocation
- Automatic scaling
- API authentication and rate limiting
- Monitoring and logging

For detailed API usage and authentication setup, see [DashScope API](#9.2).

**Sources:** [README.md:316-324]()

## Custom Deployment from Source

For specialized environments or when developing custom extensions, you can build and deploy from source:

```bash
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR
pip install -e ".[vllm]"
```

This approach provides:
- Full control over dependencies and versions
- Ability to modify source code
- Integration with custom inference pipelines
- Support for experimental features

Custom deployments can use either the Python API directly or launch CLI tools. For development setup details, see [Building from Source](#10.2).

**Sources:** [README.md:120-128]()

## Model Download and Caching

All deployment methods support automatic model downloading from Hugging Face or ModelScope. For environments without internet access during runtime, pre-download models locally:

```bash
# Via ModelScope (recommended for China mainland)
pip install -U modelscope
modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B

# Via Hugging Face
pip install -U "huggingface_hub[cli]"
huggingface-cli download Qwen/Qwen3-ASR-1.7B --local-dir ./Qwen3-ASR-1.7B
```

Then reference the local path in deployment commands:

```bash
qwen-asr-serve ./Qwen3-ASR-1.7B --port 8000
```

**Sources:** [README.md:81-94]()

## Deployment Comparison Matrix

| Feature | Docker | DashScope | Custom Build |
|---------|--------|-----------|--------------|
| **Setup Time** | Minutes | Seconds | Hours |
| **Infrastructure Control** | Full | None | Full |
| **GPU Requirements** | Self-managed | None | Self-managed |
| **Customization** | Medium | Low | High |
| **Operational Overhead** | Medium | Minimal | High |
| **Cost Model** | Infrastructure costs | Pay-per-use | Infrastructure costs |
| **Scaling** | Manual | Automatic | Manual |
| **Offline Support** | Yes | No | Yes |
| **Version Control** | Docker tags | Managed | Git branches |
| **vLLM Backend** | ✓ Included | N/A | ✓ Available |
| **FlashAttention** | ✓ Included | N/A | ✓ Optional |
| **Streaming Support** | ✓ Full | ✓ Full | ✓ Full |
| **Batch Processing** | ✓ Full | ✓ Full | ✓ Full |

**Sources:** [README.md:97-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

## Performance Considerations

Different deployment methods achieve different performance characteristics:

### Throughput Comparison

- **vLLM Backend (0.6B model)**: 2000x throughput improvement at 128 concurrency
- **Transformers Backend**: Standard inference, suitable for single requests
- **DashScope API**: Managed scaling, variable based on plan

### GPU Memory Requirements

| Model | Minimum VRAM | Recommended VRAM | Max Batch Size |
|-------|--------------|------------------|----------------|
| Qwen3-ASR-0.6B | 4GB | 8GB | 128 |
| Qwen3-ASR-1.7B | 8GB | 16GB | 64 |
| With ForcedAligner | +2GB | +4GB | Reduced |

For detailed optimization strategies, memory management, and scaling best practices, see [Production Considerations](#9.3).

**Sources:** [README.md:59-60]()

## Security Considerations

Production deployments should implement:

### API Authentication

When deploying `qwen-asr-serve`, consider:
- Reverse proxy with authentication (nginx, Traefik)
- API key management for vLLM endpoints
- TLS/SSL encryption for data in transit

### HTTPS Configuration

For Gradio demos in production:

```bash
# Generate self-signed certificate (development)
openssl req -x509 -newkey rsa:2048 \
  -keyout key.pem -out cert.pem \
  -days 365 -nodes \
  -subj "/CN=localhost"

# Launch with HTTPS
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --ssl-certfile cert.pem \
  --ssl-keyfile key.pem
```

For production, use certificates from trusted certificate authorities.

**Sources:** [README.md:408-431]()

## Monitoring and Logging

All deployment methods support logging for debugging and monitoring:

### Docker Logs

```bash
docker logs qwen3-asr
docker logs -f qwen3-asr  # Follow mode
```

### vLLM Server Logs

The `qwen-asr-serve` command outputs vLLM server logs to stdout, including:
- Request processing times
- GPU utilization
- Batch sizes
- Error traces

Configure log levels via vLLM arguments:

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --log-level debug
```

**Sources:** [README.md:243-247]()

## Next Steps

For detailed deployment guides and best practices:

- **[Docker Deployment](#9.1)** - Complete guide to Docker image usage, volume management, and container configuration
- **[DashScope API](#9.2)** - Authentication, API usage, and integration examples for cloud deployment
- **[Production Considerations](#9.3)** - GPU memory optimization, batching strategies, and scaling recommendations

For setting up development environments, see [Installation](#2). For API usage after deployment, see [Core API](#4) and [CLI Tools](#6).

**Sources:** [README.md:1-1440]()

---

