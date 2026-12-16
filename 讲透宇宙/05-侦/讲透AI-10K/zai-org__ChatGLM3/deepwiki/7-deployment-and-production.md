<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM3 · page 7 Deployment and Production · fetched 2026-11-19 -->

# Deployment and Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEPLOYMENT.md](DEPLOYMENT.md)
- [DEPLOYMENT_en.md](DEPLOYMENT_en.md)
- [openai_api_demo/.env](openai_api_demo/.env)
- [openai_api_demo/docker-compose.yml](openai_api_demo/docker-compose.yml)

</details>



This document covers production deployment strategies for ChatGLM3 systems, including containerized deployment, hardware-specific optimizations, and scaling considerations. The focus is on moving from development environments to production-ready configurations that can handle real-world workloads.

For Docker-specific deployment details, see [Docker Deployment](#7.1). For hardware optimization techniques during development, see [Hardware Optimization and Performance](#6.3).

## Production Deployment Architecture

ChatGLM3 supports multiple production deployment patterns, each optimized for different infrastructure requirements and performance constraints.

```mermaid
graph TB
    subgraph "Production Deployment Options"
        DOCKER["docker-compose.yml<br/>Containerized Deployment"]
        BARE_METAL["Direct Installation<br/>Bare Metal Deployment"]
        CLOUD["Cloud Deployment<br/>GPU/CPU Instances"]
    end
    
    subgraph "Hardware Configurations"
        SINGLE_GPU["Single GPU<br/>13GB VRAM Required"]
        MULTI_GPU["Multi-GPU<br/>load_model_on_gpus()"]
        CPU_ONLY["CPU Only<br/>32GB RAM Required"]
        QUANTIZED["Quantized Models<br/>model.quantize(4)"]
        MAC_MPS["Mac MPS<br/>.to('mps')"]
    end
    
    subgraph "Service Components"
        API_SERVER["api_server.py<br/>FastAPI Application"]
        MODEL_SERVICE["ChatGLM3-6B<br/>Language Model"]
        EMBEDDING_SERVICE["BGE-Large-ZH-v1.5<br/>Embedding Model"]
        NGINX["Load Balancer<br/>Optional Proxy"]
    end
    
    DOCKER --> SINGLE_GPU
    DOCKER --> MULTI_GPU
    DOCKER --> CPU_ONLY
    
    BARE_METAL --> SINGLE_GPU
    BARE_METAL --> MULTI_GPU
    BARE_METAL --> CPU_ONLY
    BARE_METAL --> QUANTIZED
    BARE_METAL --> MAC_MPS
    
    CLOUD --> SINGLE_GPU
    CLOUD --> MULTI_GPU
    CLOUD --> CPU_ONLY
    
    SINGLE_GPU --> API_SERVER
    MULTI_GPU --> API_SERVER
    CPU_ONLY --> API_SERVER
    QUANTIZED --> API_SERVER
    MAC_MPS --> API_SERVER
    
    API_SERVER --> MODEL_SERVICE
    API_SERVER --> EMBEDDING_SERVICE
    
    NGINX --> API_SERVER
```

Sources: [openai_api_demo/docker-compose.yml:1-44](), [DEPLOYMENT_en.md:1-42](), [DEPLOYMENT.md:1-39]()

## Docker Production Deployment

The Docker deployment provides a standardized, reproducible production environment with GPU acceleration support.

### Container Architecture

```mermaid
graph LR
    subgraph "Host System"
        HOST_MODELS["/host/models<br/>Model Storage"]
        HOST_CODE["/host/code<br/>Application Code"]
        NVIDIA_DRIVER["NVIDIA Driver<br/>GPU Access"]
    end
    
    subgraph "Docker Container: glm3_api"
        PYTHON_ENV["python:3.10.13-slim<br/>Base Environment"]
        WORK_DIR["/glm3<br/>Working Directory"]
        MODEL_MOUNT["/models/chatglm3-6b<br/>Model Mount"]
        EMBED_MOUNT["/models/bge-large-zh-v1.5<br/>Embedding Mount"]
        API_PROCESS["api_server.py<br/>Running Process"]
    end
    
    subgraph "Network Configuration"
        INTERNAL_PORT["8000<br/>Container Port"]
        EXTERNAL_PORT["8100<br/>Host Port"]
        BRIDGE_NET["v_glm3<br/>Bridge Network"]
    end
    
    HOST_MODELS --> MODEL_MOUNT
    HOST_MODELS --> EMBED_MOUNT
    HOST_CODE --> WORK_DIR
    NVIDIA_DRIVER --> PYTHON_ENV
    
    API_PROCESS --> INTERNAL_PORT
    INTERNAL_PORT --> EXTERNAL_PORT
    EXTERNAL_PORT --> BRIDGE_NET
```

Sources: [openai_api_demo/docker-compose.yml:4-41]()

### Environment Configuration

The Docker deployment uses environment variables for model path configuration:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `MODEL_PATH` | ChatGLM3 model location | `/models/chatglm3-6b` |
| `EMBEDDING_PATH` | BGE embedding model location | `/models/bge-large-zh-v1.5` |
| `LOCAL_MODEL_PATH` | Host model directory | Configured in `.env` |
| `LOCAL_EMBEDDING_MODEL_PATH` | Host embedding directory | Configured in `.env` |

The container configuration includes:
- GPU device reservation with `nvidia` driver
- Automatic restart policy (`unless-stopped`)
- Python optimization flags (`PYTHONDONTWRITEBYTECODE`, `PYTHONUNBUFFERED`)
- Timezone configuration (`TZ=Asia/Shanghai`)

Sources: [openai_api_demo/docker-compose.yml:19-31](), [openai_api_demo/.env:1-2]()

## Hardware-Specific Deployment Strategies

### GPU Memory Optimization

For production environments with limited GPU memory, ChatGLM3 supports quantization to reduce memory requirements:

```python
# 4-bit quantization reduces memory from 13GB to ~7GB
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).quantize(4).cuda()
```

### Multi-GPU Distribution

For high-throughput production deployments, models can be distributed across multiple GPUs:

```python
from utils import load_model_on_gpus
model = load_model_on_gpus("THUDM/chatglm3-6b", num_gpus=2)
```

### CPU-Only Production

CPU deployment requires approximately 32GB of RAM and provides slower inference suitable for low-volume production scenarios:

```python
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).float()
```

Sources: [DEPLOYMENT_en.md:5-18](), [DEPLOYMENT_en.md:35-41]()

## Production Scaling Considerations

```mermaid
graph TB
    subgraph "Load Balancing Layer"
        LB["Load Balancer<br/>nginx/haproxy"]
        HEALTH_CHECK["/health Endpoint<br/>Health Monitoring"]
    end
    
    subgraph "API Server Instances"
        API1["api_server.py:8000<br/>Instance 1"]
        API2["api_server.py:8001<br/>Instance 2"]
        API3["api_server.py:8002<br/>Instance 3"]
    end
    
    subgraph "Model Serving Strategy"
        SHARED_MODEL["Shared Model Storage<br/>NFS/Distributed FS"]
        LOCAL_MODEL["Local Model Copies<br/>Per-Instance Storage"]
        MODEL_CACHE["Model Caching<br/>Redis/Memcached"]
    end
    
    subgraph "Resource Management"
        GPU_POOL["GPU Resource Pool<br/>CUDA_VISIBLE_DEVICES"]
        MEM_MONITOR["Memory Monitoring<br/>OOM Prevention"]
        QUEUE_MGMT["Request Queuing<br/>Async Processing"]
    end
    
    LB --> HEALTH_CHECK
    LB --> API1
    LB --> API2
    LB --> API3
    
    API1 --> SHARED_MODEL
    API2 --> SHARED_MODEL
    API3 --> SHARED_MODEL
    
    API1 --> GPU_POOL
    API2 --> GPU_POOL
    API3 --> GPU_POOL
    
    SHARED_MODEL --> MODEL_CACHE
    GPU_POOL --> MEM_MONITOR
    MEM_MONITOR --> QUEUE_MGMT
```

Sources: [openai_api_demo/docker-compose.yml:26-27]()

### Performance Optimization Strategies

| Strategy | Implementation | Use Case |
|----------|---------------|----------|
| Model Quantization | `model.quantize(4)` | Memory-constrained environments |
| Multi-GPU Distribution | `load_model_on_gpus(num_gpus=N)` | High-throughput requirements |
| Request Batching | API server batching logic | Improved GPU utilization |
| Model Caching | Shared model instances | Reduced memory footprint |
| Async Processing | FastAPI async endpoints | Better concurrency handling |

### Monitoring and Observability

Production deployments should implement comprehensive monitoring:

- **Health Checks**: The `/health` endpoint for load balancer integration
- **Resource Monitoring**: GPU memory, CPU usage, and request queue length
- **Performance Metrics**: Response times, throughput, and error rates
- **Model Performance**: Token generation speed and quality metrics

Sources: [DEPLOYMENT_en.md:1-42](), [DEPLOYMENT.md:1-39]()

---

