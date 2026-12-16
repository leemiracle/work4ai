<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 7 Deployment · fetched 2026-11-22 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docker/Dockerfile](FastChat/docker/Dockerfile)
- [FastChat/docker/docker-compose.yml](FastChat/docker/docker-compose.yml)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)

</details>



This page provides comprehensive guidance for deploying FastChat in various environments. It covers containerized deployment using Docker, multi-node GPU cluster setup, and production deployment considerations. For information about the core architecture of FastChat components, see [Core Architecture](#3). For development setup, see [Development Setup](#10.1).

## Overview

FastChat supports multiple deployment topologies, from single-container development setups to distributed multi-node GPU clusters serving multiple models. All deployment methods share the same three-tier architecture:

1. **Controller** - Central orchestrator managing worker registration and request routing
2. **Model Workers** - Compute nodes hosting models and handling inference requests
3. **API/Web Servers** - User-facing interfaces exposing OpenAI-compatible APIs or web UIs

The deployment strategy depends on:
- Available hardware (single GPU, multi-GPU, multi-node cluster)
- Scale requirements (number of concurrent users, models served)
- Infrastructure constraints (containerized vs. bare metal, cloud vs. on-premises)

## Deployment Architecture

The following diagram shows the standard deployment topology with network ports and component relationships:

```mermaid
graph TB
    subgraph "External Traffic"
        Users["Users"]
        APIClients["API Clients<br/>(OpenAI SDK, cURL)"]
    end
    
    subgraph "Frontend Layer"
        APIServer["fastchat.serve.openai_api_server<br/>Port 8000<br/>--controller-address"]
        WebServer["fastchat.serve.gradio_web_server<br/>Port 7860<br/>--controller-url"]
    end
    
    subgraph "Control Plane"
        Controller["fastchat.serve.controller<br/>Port 21001<br/>--host 0.0.0.0"]
    end
    
    subgraph "Data Plane - Worker Nodes"
        Worker1["fastchat.serve.model_worker<br/>Port 21002<br/>--worker-address<br/>--controller-address"]
        VLLMWorker["fastchat.serve.vllm_worker<br/>Port 31000-31003<br/>CUDA_VISIBLE_DEVICES"]
        MultiWorker["fastchat.serve.multi_model_worker<br/>Multiple Models<br/>--limit flag"]
    end
    
    subgraph "Model Storage"
        HFCache["~/.cache/huggingface<br/>Model Weights"]
    end
    
    Users --> WebServer
    APIClients --> APIServer
    
    APIServer -->|"HTTP"| Controller
    WebServer -->|"HTTP"| Controller
    
    Controller -->|"RPC"| Worker1
    Controller -->|"RPC"| VLLMWorker
    Controller -->|"RPC"| MultiWorker
    
    Worker1 -.->|"loads"| HFCache
    VLLMWorker -.->|"loads"| HFCache
    MultiWorker -.->|"loads"| HFCache
```

Sources: [FastChat/docker/docker-compose.yml:1-37](), [FastChat/docs/commands/local_cluster.md:1-39]()

### Component Communication

| Component | Default Port | Configuration Flag | Purpose |
|-----------|-------------|-------------------|---------|
| `controller` | 21001 | `--port 21001` | Worker registration and request routing |
| `model_worker` | 21002 | `--port 21002` | Standard model serving |
| `vllm_worker` | 31000-31003 | `--port 31000` | High-performance vLLM serving |
| `openai_api_server` | 8000 | `--port 8000` | OpenAI-compatible REST API |
| `gradio_web_server` | 7860 | `--server-port 7860` | Interactive web interface |

Workers register with the controller using the `--controller-address` flag, providing their own address via `--worker-address`. The controller maintains a registry of available workers and their hosted models.

Sources: [FastChat/docker/docker-compose.yml:10-34](), [FastChat/docs/commands/local_cluster.md:4-33]()

## Docker Deployment

Docker deployment containerizes all FastChat components, simplifying dependency management and enabling consistent deployments across environments. The official Docker setup uses `docker-compose` to orchestrate three services.

### Docker Image

The FastChat Docker image is built from the following configuration:

**Base Image**: `nvidia/cuda:11.7.1-runtime-ubuntu20.04`

The Dockerfile performs these steps:
1. Installs Python 3.9 and pip
2. Installs `fschat` package via pip

Sources: [FastChat/docker/Dockerfile:1-6]()

### Docker Compose Configuration

The `docker-compose.yml` defines a three-service architecture:

```mermaid
graph LR
    subgraph "Docker Compose Services"
        ControllerSvc["fastchat-controller<br/>Container<br/>Port 21001:21001"]
        WorkerSvc["fastchat-model-worker<br/>Container<br/>GPU Required<br/>Volume: huggingface:/root/.cache/huggingface"]
        APISvc["fastchat-api-server<br/>Container<br/>Port 8000:8000"]
    end
    
    subgraph "Host System"
        Port21001["Host Port 21001"]
        Port8000["Host Port 8000"]
        GPU["NVIDIA GPU"]
    end
    
    subgraph "Docker Volumes"
        HFVol["huggingface volume<br/>(persistent model cache)"]
    end
    
    Port21001 --> ControllerSvc
    Port8000 --> APISvc
    GPU -.->|"nvidia driver"| WorkerSvc
    HFVol --> WorkerSvc
    
    APISvc -->|"http://fastchat-controller:21001"| ControllerSvc
    WorkerSvc -->|"http://fastchat-controller:21001"| ControllerSvc
```

Sources: [FastChat/docker/docker-compose.yml:1-37]()

### Service Definitions

#### Controller Service

The controller runs with the following configuration:

```yaml
entrypoint: ["python3.9", "-m", "fastchat.serve.controller", 
             "--host", "0.0.0.0", "--port", "21001"]
ports:
  - "21001:21001"
```

The `--host 0.0.0.0` flag makes the controller accessible to other containers in the Docker network.

Sources: [FastChat/docker/docker-compose.yml:4-11]()

#### Model Worker Service

The model worker service includes GPU support and environment variable configuration:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
volumes:
  - huggingface:/root/.cache/huggingface
entrypoint: ["python3.9", "-m", "fastchat.serve.model_worker",
             "--model-names", "${FASTCHAT_WORKER_MODEL_NAMES:-vicuna-7b-v1.3}",
             "--model-path", "${FASTCHAT_WORKER_MODEL_PATH:-lmsys/vicuna-7b-v1.3}",
             "--worker-address", "http://fastchat-model-worker:21002",
             "--controller-address", "http://fastchat-controller:21001",
             "--host", "0.0.0.0", "--port", "21002"]
```

**Key configuration points**:
- `deploy.resources.reservations.devices` requests one NVIDIA GPU
- `volumes` mounts a persistent volume for Hugging Face model cache (avoids re-downloading)
- `FASTCHAT_WORKER_MODEL_NAMES` and `FASTCHAT_WORKER_MODEL_PATH` environment variables allow model customization
- `--worker-address` uses the Docker service name `fastchat-model-worker` for internal networking

Sources: [FastChat/docker/docker-compose.yml:12-26]()

#### API Server Service

The API server exposes the OpenAI-compatible REST API:

```yaml
ports:
  - "8000:8000"
entrypoint: ["python3.9", "-m", "fastchat.serve.openai_api_server",
             "--controller-address", "http://fastchat-controller:21001",
             "--host", "0.0.0.0", "--port", "8000"]
```

The API server connects to the controller using the internal Docker network address.

Sources: [FastChat/docker/docker-compose.yml:27-34]()

### Docker Deployment Steps

1. **Set environment variables** (optional):
   ```bash
   export FASTCHAT_WORKER_MODEL_NAMES="your-model-name"
   export FASTCHAT_WORKER_MODEL_PATH="path/to/model"
   ```

2. **Build and start services**:
   ```bash
   cd FastChat/docker
   docker-compose up -d
   ```

3. **Verify services**:
   ```bash
   docker-compose ps
   docker-compose logs fastchat-controller
   docker-compose logs fastchat-model-worker
   ```

4. **Test the deployment**:
   ```bash
   curl http://localhost:8000/v1/models
   ```

Sources: [FastChat/docker/docker-compose.yml:1-37]()

## Local GPU Cluster Deployment

For production deployments with multiple GPUs and nodes, FastChat supports distributed multi-node clusters. This setup allows horizontal scaling by adding worker nodes and load balancing across multiple models.

### Multi-Node Architecture

The following diagram shows a typical four-node cluster configuration:

```mermaid
graph TB
    subgraph "Node-01 (Controller + Workers)"
        N1Controller["controller<br/>Port 10002<br/>--host 0.0.0.0"]
        N1W1["vllm_worker<br/>vicuna-13b<br/>GPU 0 Port 31000<br/>CUDA_VISIBLE_DEVICES=0"]
        N1W2["vllm_worker<br/>vicuna-13b<br/>GPU 1 Port 31001<br/>CUDA_VISIBLE_DEVICES=1"]
        N1W3["vllm_worker<br/>vicuna-33b<br/>GPU 2,3 Port 31002<br/>CUDA_VISIBLE_DEVICES=2,3<br/>--num-gpus 2"]
    end
    
    subgraph "Node-02 (Workers)"
        N2W1["vllm_worker<br/>llama-2-13b-chat<br/>GPU 0 Port 31000"]
        N2W2["vllm_worker<br/>llama-2-13b-chat<br/>GPU 1 Port 31001"]
        N2W3["vllm_worker<br/>llama-2-7b-chat<br/>GPU 2 Port 31002"]
        N2W4["vllm_worker<br/>wizardlm-13b<br/>GPU 3 Port 31003"]
    end
    
    subgraph "Node-03 (Workers)"
        N3W1["vllm_worker<br/>mpt-30b-chat<br/>GPU 0,1 Port 31000<br/>--num-gpus 2"]
        N3W2["vllm_worker<br/>guanaco-33b<br/>GPU 2,3 Port 31002<br/>--num-gpus 2"]
    end
    
    subgraph "Node-04 (Multi-Model Workers)"
        N4W1["multi_model_worker<br/>RWKV-4, fastchat-t5<br/>GPU 0 Port 31000"]
        N4W2["multi_model_worker<br/>oasst-pythia, mpt-7b<br/>GPU 1 Port 31001"]
        N4W3["multi_model_worker<br/>vicuna-7b, chatglm-6b<br/>GPU 2 Port 31002"]
        N4W4["vllm_worker<br/>alpaca-13b<br/>GPU 3 Port 31003"]
    end
    
    N1W1 -.->|"--controller http://node-01:10002"| N1Controller
    N1W2 -.->|"--controller http://node-01:10002"| N1Controller
    N1W3 -.->|"--controller http://node-01:10002"| N1Controller
    
    N2W1 -.->|"--controller http://node-01:10002"| N1Controller
    N2W2 -.->|"--controller http://node-01:10002"| N1Controller
    N2W3 -.->|"--controller http://node-01:10002"| N1Controller
    N2W4 -.->|"--controller http://node-01:10002"| N1Controller
    
    N3W1 -.->|"--controller http://node-01:10002"| N1Controller
    N3W2 -.->|"--controller http://node-01:10002"| N1Controller
    
    N4W1 -.->|"--controller http://node-01:10002"| N1Controller
    N4W2 -.->|"--controller http://node-01:10002"| N1Controller
    N4W3 -.->|"--controller http://node-01:10002"| N1Controller
    N4W4 -.->|"--controller http://node-01:10002"| N1Controller
```

Sources: [FastChat/docs/commands/local_cluster.md:1-39]()

### Node-01: Controller + Workers

**Start Controller**:
```bash
python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002
```

The controller must use `--host 0.0.0.0` to accept connections from remote nodes.

**Start Workers**:

Single GPU per worker:
```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31000 \
  --worker-address http://$(hostname):31000

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31001 \
  --worker-address http://$(hostname):31001
```

Multi-GPU worker (for larger models):
```bash
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --model-name vicuna-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2
```

**Key parameters**:
- `CUDA_VISIBLE_DEVICES` - Selects which GPUs the worker can access
- `--controller` - Controller endpoint (must include hostname/IP for remote access)
- `--worker-address` - Worker's own address for controller registration (uses `$(hostname)` for dynamic resolution)
- `--num-gpus` - For models requiring tensor parallelism across multiple GPUs

Sources: [FastChat/docs/commands/local_cluster.md:1-11]()

### Node-02: Worker Nodes

Worker nodes run only worker processes, connecting to the controller on node-01:

```bash
# Llama-2 workers
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31000 \
  --worker-address http://$(hostname):31000 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31001 \
  --worker-address http://$(hostname):31001 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

# Additional model variants
CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-7b-chat-hf \
  --model-name llama-2-7b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31002 \
  --worker-address http://$(hostname):31002 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=3 python3 -m fastchat.serve.vllm_worker \
  --model-path WizardLM/WizardLM-13B-V1.1 \
  --model-name wizardlm-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31003 \
  --worker-address http://$(hostname):31003
```

**Note**: The `--tokenizer` flag allows using a different tokenizer than the model's default, useful for models with tokenizer compatibility issues.

Sources: [FastChat/docs/commands/local_cluster.md:13-19]()

### Node-03: Large Model Workers

Node-03 hosts larger models requiring multi-GPU parallelism:

```bash
# MPT-30B across 2 GPUs
python3 -m fastchat.serve.vllm_worker \
  --model-path mosaicml/mpt-30b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31000 \
  --worker-address http://$(hostname):31000 \
  --num-gpus 2

# Guanaco-33B across 2 GPUs
python3 -m fastchat.serve.vllm_worker \
  --model-path timdettmers/guanaco-33b-merged \
  --model-name guanaco-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2 \
  --tokenizer hf-internal-testing/llama-tokenizer
```

Sources: [FastChat/docs/commands/local_cluster.md:21-25]()

### Node-04: Multi-Model Workers

The `multi_model_worker` allows serving multiple models on a single GPU with request limits:

```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
  --model-path ~/model_weights/RWKV-4-Raven-14B-v12-Eng98%25-Other2%25-20230523-ctx8192.pth \
  --model-name RWKV-4-Raven-14B \
  --model-path lmsys/fastchat-t5-3b-v1.0 \
  --model-name fastchat-t5-3b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31000 \
  --worker http://$(hostname):31000 \
  --limit 4

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.multi_model_worker \
  --model-path OpenAssistant/oasst-sft-4-pythia-12b-epoch-3.5 \
  --model-name oasst-pythia-12b \
  --model-path mosaicml/mpt-7b-chat \
  --model-name mpt-7b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31001 \
  --worker http://$(hostname):31001 \
  --limit 4

CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b \
  --model-name chatglm-6b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31002 \
  --worker http://$(hostname):31002 \
  --limit 4
```

**Multi-model configuration**:
- Multiple `--model-path` and `--model-name` pairs can be specified
- `--limit` flag sets the maximum concurrent requests per model
- Models share GPU memory, so choose models that fit together

Sources: [FastChat/docs/commands/local_cluster.md:27-33]()

### Testing the Cluster

Verify the cluster setup using the test utility:

```bash
python3 -m fastchat.serve.test_message \
  --model vicuna-13b \
  --controller http://localhost:10002
```

This sends a test message to the specified model through the controller, verifying the entire request path.

Sources: [FastChat/docs/commands/local_cluster.md:35-38]()

## Command-Line Flags Reference

### Common Worker Flags

| Flag | Required | Description | Example |
|------|----------|-------------|---------|
| `--controller-address` | Yes | Controller HTTP endpoint | `http://node-01:10002` |
| `--worker-address` | Yes | Worker's own address for registration | `http://$(hostname):31000` |
| `--model-path` | Yes | HuggingFace model path or local directory | `lmsys/vicuna-13b-v1.5` |
| `--model-name` | No | Model name for client requests (defaults to model path) | `vicuna-13b` |
| `--host` | No | Bind address (default: 127.0.0.1) | `0.0.0.0` |
| `--port` | No | Worker port (default: 21002) | `31000` |
| `--num-gpus` | No | Number of GPUs for tensor parallelism | `2` |
| `--tokenizer` | No | Override tokenizer path | `meta-llama/Llama-2-7b-chat-hf` |

### vLLM Worker Specific Flags

vLLM workers support additional performance optimization flags. See [vLLM Integration](#4.5) for details.

### Multi-Model Worker Specific Flags

| Flag | Description | Example |
|------|-------------|---------|
| `--limit` | Max concurrent requests per model | `4` |
| `--worker` | Worker address (different syntax than standard worker) | `http://$(hostname):31000` |

Multiple model pairs are specified by repeating `--model-path` and `--model-name` flags.

Sources: [FastChat/docs/commands/local_cluster.md:1-39]()

## Production Deployment Considerations

### Network Configuration

**Port Requirements**:
- Controller: 1 port (default 21001 or 10002 in cluster examples)
- Workers: 1 port per worker process
- API Server: 1 port (default 8000)
- Web Server: 1 port (default 7860)

**Firewall Rules**:
- Workers must reach the controller
- API/Web servers must reach the controller
- External clients must reach API/Web servers
- Inter-worker communication not required (communication only through controller)

### Resource Allocation

**Memory Requirements**:
| Model Size | GPU Memory (FP16) | GPU Memory (GPTQ 4-bit) | CPU Memory |
|------------|------------------|------------------------|------------|
| 7B | ~14 GB | ~4 GB | ~20 GB |
| 13B | ~26 GB | ~8 GB | ~30 GB |
| 33B | ~66 GB | ~20 GB | ~70 GB |

Add 2-4 GB overhead for vLLM's PagedAttention KV cache.

**GPU Utilization**:
- Use `CUDA_VISIBLE_DEVICES` to isolate workers
- Multi-GPU models require `--num-gpus` flag
- vLLM workers provide better throughput than standard workers
- Multi-model workers optimize memory for multiple small models

### High Availability

**Controller Redundancy**:
The controller is a single point of failure. For production:
1. Deploy controller on a reliable node
2. Implement health checks and automatic restart
3. Workers will reconnect automatically on controller restart

**Worker Scaling**:
- Add workers dynamically without restarting controller
- Multiple workers can serve the same model (controller load balances)
- Workers register on startup and de-register on shutdown

**Model Replication**:
Deploy multiple workers with the same `--model-name` for horizontal scaling:
```bash
# Node-01
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 --model-name vicuna-13b \
  --controller http://controller:10002 --port 31000

# Node-02
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 --model-name vicuna-13b \
  --controller http://controller:10002 --port 31000
```

The controller distributes requests across both workers.

### Monitoring and Logging

**Worker Health**:
Workers send periodic heartbeats to the controller. Monitor controller logs for worker registration/deregistration events.

**Request Metrics**:
- Controller logs all routing decisions
- Workers log inference latency and throughput
- API server logs HTTP request statistics

**Log Locations**:
- Console output (stdout/stderr) for all components
- Use Docker logs for containerized deployments: `docker-compose logs -f`

### Security Considerations

**Network Isolation**:
- Controllers and workers should be on private networks
- Only API/Web servers need public exposure
- Use reverse proxy (nginx) for TLS termination and rate limiting

**Authentication**:
The OpenAI-compatible API server does not include built-in authentication. Implement authentication at the reverse proxy level or use API keys via custom middleware.

**Model Access Control**:
Workers load models from HuggingFace Hub or local filesystem. Ensure proper access controls on model weights and API tokens for private models.

### Performance Optimization

**vLLM Workers**:
Use `vllm_worker` instead of `model_worker` for 2-10x higher throughput on supported models. See [vLLM Integration](#4.5).

**Quantization**:
Deploy quantized models (GPTQ, AWQ) to reduce memory and increase batch size. See [Model Quantization](#4.4).

**Batch Processing**:
- vLLM automatically batches concurrent requests
- Standard workers process requests sequentially
- Use multiple worker replicas for parallelism

**Connection Pooling**:
For API clients, use persistent HTTP connections and connection pooling to reduce latency.

Sources: [FastChat/docker/docker-compose.yml:1-37](), [FastChat/docs/commands/local_cluster.md:1-39]()

## Deployment Workflow Summary

The following diagram summarizes the deployment decision tree:

```mermaid
graph TD
    Start["Deployment Planning"]
    
    Start --> Q1{"Single Node<br/>or Multi-Node?"}
    
    Q1 -->|"Single Node"| Q2{"Container or<br/>Bare Metal?"}
    Q1 -->|"Multi-Node"| BareMetal["Bare Metal Setup<br/>Required"]
    
    Q2 -->|"Container"| Docker["Docker Compose<br/>FastChat/docker/docker-compose.yml<br/>- Build image<br/>- Configure env vars<br/>- Start services"]
    
    Q2 -->|"Bare Metal"| Manual["Manual Setup<br/>- Install Python 3.9+<br/>- pip install fschat<br/>- Start controller<br/>- Start workers<br/>- Start API server"]
    
    BareMetal --> Cluster["GPU Cluster Setup<br/>FastChat/docs/commands/local_cluster.md<br/>- Start controller on node-01<br/>- Start workers on all nodes<br/>- Configure network connectivity"]
    
    Docker --> Test["Testing"]
    Manual --> Test
    Cluster --> Test
    
    Test --> Verify["Verify Deployment<br/>- Check controller logs<br/>- Test API endpoints<br/>- Monitor worker health"]
    
    Verify --> Prod{"Production?"}
    
    Prod -->|"Yes"| ProdSetup["Production Hardening<br/>- Configure monitoring<br/>- Set up logging<br/>- Implement HA<br/>- Configure security"]
    
    Prod -->|"No"| Complete["Deployment Complete"]
    ProdSetup --> Complete
```

Sources: [FastChat/docker/docker-compose.yml:1-37](), [FastChat/docs/commands/local_cluster.md:1-39]()

---

For detailed information about specific deployment components:
- Controller architecture: [Controller](#3.1)
- Worker types and configuration: [Model Workers](#3.2)
- API server endpoints: [OpenAI-Compatible API Server](#3.3)
- Docker image customization: [Development Setup](#10.1)
- Production scaling strategies: [Production Best Practices](#7.3)

---

