<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step · page 6 Deployment and Optimization · fetched 2026-12-09 -->

# Deployment and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [acestep/cpu_offload.py](acestep/cpu_offload.py)
- [docker-compose.yaml](docker-compose.yaml)
- [infer.py](infer.py)

</details>



This document covers deployment strategies for ACE-Step in production environments and optimization techniques to maximize inference performance. The system supports containerized deployment via Docker and provides multiple optimization strategies to reduce memory usage and increase throughput.

## Deployment Architecture

ACE-Step supports three primary deployment scenarios: local development, containerized deployment with Docker, and cloud deployment via Colab notebooks. Each scenario provides different trade-offs between ease of setup, resource management, and production readiness.

**Deployment Architecture Overview**

```mermaid
graph TB
    subgraph "Local Development"
        LocalPy["Python 3.10+"]
        LocalVenv["Virtual Environment"]
        LocalCkpt["Checkpoints Directory"]
        LocalPy --> LocalVenv
        LocalVenv --> LocalCkpt
    end
    
    subgraph "Docker Deployment"
        DockerFile["Dockerfile"]
        DockerCompose["docker-compose.yaml"]
        
        subgraph "Container Runtime"
            NvidiaRuntime["NVIDIA Runtime"]
            Volumes["Persistent Volumes"]
            GradioSrv["Gradio Server :7865"]
            HealthCheck["Health Check Endpoint"]
        end
        
        DockerFile --> DockerCompose
        DockerCompose --> NvidiaRuntime
        NvidiaRuntime --> Volumes
        NvidiaRuntime --> GradioSrv
        GradioSrv --> HealthCheck
    end
    
    subgraph "Model Distribution"
        HFHub["Hugging Face Hub"]
        LocalCache["~/.cache/ace-step/"]
    end
    
    LocalCkpt --> HFHub
    Volumes --> HFHub
    HFHub --> LocalCache
    
    style NvidiaRuntime fill:#e1f5ff
    style HFHub fill:#e1ffe1
```

Sources: [Dockerfile:1-64](), [docker-compose.yaml:1-34]()

All deployment scenarios rely on the Hugging Face Hub for model distribution. The 3.5B parameter model weights are downloaded automatically on first run rather than being bundled with the Python package.

## Docker Deployment

Docker deployment provides a production-ready containerized environment with GPU support and persistent storage. The provided Docker configuration uses NVIDIA's CUDA 12.6 runtime as the base image.

For detailed instructions, see [Docker Deployment](#6.1).

**Docker Container Architecture**

```mermaid
graph TB
    subgraph "Base Image"
        CudaBase["nvidia/cuda:12.6.0-runtime-ubuntu22.04"]
    end
    
    subgraph "Container Setup"
        PythonInstall["Python 3.10 + Dependencies"]
        VenvSetup["/opt/venv Virtual Environment"]
        RepoClone["Git Clone ACE-Step Repo"]
        PipInstall["pip install -e ."]
    end
    
    subgraph "Runtime Configuration"
        NonRoot["Non-root User (appuser)"]
        VolumeMounts["Volume Mounts"]
        
        CheckpointsVol["/app/checkpoints"]
        OutputsVol["/app/outputs"]
        LogsVol["/app/logs"]
    end
    
    subgraph "Service Exposure"
        Port7865["Port 7865 (Gradio)"]
        HealthEndpoint["Health Check: curl localhost:7865/"]
    end
    
    CudaBase --> PythonInstall
    PythonInstall --> VenvSetup
    VenvSetup --> RepoClone
    RepoClone --> PipInstall
    PipInstall --> NonRoot
    NonRoot --> VolumeMounts
    VolumeMounts --> CheckpointsVol
    VolumeMounts --> OutputsVol
    VolumeMounts --> LogsVol
    VolumeMounts --> Port7865
    Port7865 --> HealthEndpoint
```

Sources: [Dockerfile:1-64](), [docker-compose.yaml:1-34]()

### Docker Compose Configuration

The `docker-compose.yaml` file defines the service configuration, including port mapping for the Gradio interface on `7865` [docker-compose.yaml:11-11]() and GPU resource reservations using the `nvidia` driver [docker-compose.yaml:26-33]().

### Volume Management

Three persistent volumes are mounted to preserve data across container restarts:
- `/app/checkpoints`: Model weights [docker-compose.yaml:13-13]()
- `/app/outputs`: Generated audio files [docker-compose.yaml:14-14]()
- `/app/logs`: System logs [docker-compose.yaml:15-15]()

### Health Monitoring

The container includes a health check that monitors service availability by attempting to `curl` the local Gradio endpoint [docker-compose.yaml:19-23]().

## Performance Optimization

ACE-Step provides multiple optimization strategies to improve inference speed and reduce memory usage. These can be toggled via CLI flags or during `ACEStepPipeline` initialization [infer.py:54-60]().

For detailed techniques, see [Performance Optimization](#6.2).

**Optimization Strategy Overview**

```mermaid
graph TB
    subgraph "Optimization Techniques"
        TorchCompile["torch.compile()"]
        CPUOffload["CPU Offloading"]
        OverlappedDecode["Overlapped Decoding"]
        BF16["BFloat16 Precision"]
    end
    
    subgraph "Performance Impact"
        Speed["Inference Speed"]
        Memory["Memory Usage"]
        Quality["Output Quality"]
    end
    
    TorchCompile --> Speed
    CPUOffload --> Memory
    OverlappedDecode --> Speed
    BF16 --> Memory
    BF16 --> Speed
```

Sources: [infer.py:35-51](), [acestep/cpu_offload.py:1-44]()

### Torch Compile
PyTorch 2.0's `torch.compile()` optimizes the model's computation graph. It is enabled via the `--torch_compile` flag [infer.py:41-42]().

### CPU Offloading
The `CpuOffloader` context manager [acestep/cpu_offload.py:6-23]() moves model components to CPU memory when not in use. This is triggered by the `@cpu_offload` decorator [acestep/cpu_offload.py:27-43]() and is controlled by the `--cpu_offload` flag [infer.py:43-45]().

### Overlapped Decoding
Enabled via `--overlapped_decode` [infer.py:46-48](), this technique uses sliding windows for the DCAE and vocoder to process long audio sequences without exceeding VRAM limits.

### BFloat16 Precision
The pipeline supports `bfloat16` for reduced memory footprint and faster computation on modern GPUs [infer.py:39-39]().

## Hardware Requirements and Benchmarks

ACE-Step's performance scales with available GPU memory and compute capability. For a full list of metrics across different GPUs (RTX 4090, A100, M2 Max), see [Hardware Requirements and Benchmarks](#6.3).

**Inference Execution Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt/Lyrics"]
    end

    subgraph "Inference Logic (Code Entity Space)"
        Pipeline["ACEStepPipeline"]
        Sampler["DataSampler"]
        Offloader["CpuOffloader"]
    end

    subgraph "Optimization Components"
        Compile["torch_compile flag"]
        Overlap["overlapped_decode flag"]
    end

    UserPrompt --> Sampler
    Sampler -->|json_data| Pipeline
    Pipeline -->|wraps calls| Offloader
    Pipeline -.->|configures| Compile
    Pipeline -.->|configures| Overlap
```

Sources: [infer.py:54-60](), [acestep/cpu_offload.py:6-10](), [infer.py:63-65]()

### Performance Characteristics

The `acestep` CLI allows users to balance speed and memory usage by toggling optimization flags. For example, using `--cpu_offload` allows the model to run on GPUs with as little as 8GB VRAM at the cost of slight transfer overhead [acestep/cpu_offload.py:30-40]().

Sources: [infer.py:35-51](), [acestep/cpu_offload.py:1-44]()

---

