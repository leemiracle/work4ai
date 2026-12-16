<!-- source: DeepWiki mcp.deepwiki.com · repo SWivid/F5-TTS · page 5 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [src/f5_tts/runtime/triton_trtllm/README.md](src/f5_tts/runtime/triton_trtllm/README.md)
- [src/f5_tts/runtime/triton_trtllm/run.sh](src/f5_tts/runtime/triton_trtllm/run.sh)

</details>



This page provides an overview of deployment options for F5-TTS in production environments. We'll cover the different deployment strategies, how to containerize the system using Docker, and how to leverage Triton Inference Server with TensorRT-LLM for high-performance production deployments. For training and fine-tuning setup, see [Training System](#4), and for inference options, see [Inference System](#3).

## Deployment Architecture Overview

F5-TTS offers multiple deployment options to suit different performance requirements and infrastructure constraints. The general deployment architecture follows a progression from development to optimization to production deployment.

```mermaid
graph LR
    subgraph "Development"
        PyTorchModel["PyTorch Model"]
        F5TTSAPI["F5TTS API"]
    end
    
    subgraph "Optimization"
        TRTConversion["TensorRT-LLM Conversion"]
        VocoderONNX["Vocoder ONNX Export"]
    end
    
    subgraph "Deployment"
        TritonServer["Triton Inference Server"]
        DockerContainer["Docker Container"]
        gRPCInterface["gRPC/HTTP Interface"]
    end
    
    PyTorchModel --> TRTConversion
    PyTorchModel --> F5TTSAPI
    F5TTSAPI --> DockerContainer
    TRTConversion --> TritonServer
    VocoderONNX --> TritonServer
    TritonServer --> gRPCInterface
    gRPCInterface --> "Client Applications"
    DockerContainer --> "Web Interface / CLI"
```

Sources: [README.md:110-123]()

## Docker Deployment

Docker provides an easy way to package and deploy F5-TTS with all its dependencies, ensuring consistent operation across different environments.

### Using Pre-built Images

F5-TTS provides pre-built Docker images that can be pulled directly from GitHub Container Registry.

```bash
# Run from GitHub Container Registry
docker container run --rm -it --gpus=all --mount 'type=volume,source=f5-tts,target=/root/.cache/huggingface/hub/' -p 7860:7860 ghcr.io/swivid/f5-tts:main
```

For quick access to the web interface:

```bash
# Quickstart if you want to just run the web interface (not CLI)
docker container run --rm -it --gpus=all --mount 'type=volume,source=f5-tts,target=/root/.cache/huggingface/hub/' -p 7860:7860 ghcr.io/swivid/f5-tts:main f5-tts_infer-gradio --host 0.0.0.0
```

Sources: [README.md:98-108]()

### Building Custom Docker Images

You can build your own Docker image with the provided Dockerfile:

```bash
# Build from Dockerfile
docker build -t f5tts:v1 .
```

The Dockerfile configuration:
- Base image: `pytorch/pytorch:2.4.0-cuda12.4-cudnn9-devel`
- Installs system dependencies including `sox`, `ffmpeg`, `libsndfile1-dev`
- Clones the F5-TTS repository and installs via `pip install -e .`
- Exposes port 7860 for Gradio interface
- Sets up HuggingFace cache volume at `/root/.cache/huggingface/hub/`

Sources: [Dockerfile:1-31]()

### Docker Compose Example

Here's a Docker Compose example for deploying F5-TTS with GPU support:

```yaml
services:
  f5-tts:
    image: ghcr.io/swivid/f5-tts:main
    ports:
      - "7860:7860"
    environment:
      GRADIO_SERVER_PORT: 7860
    entrypoint: ["f5-tts_infer-gradio", "--port", "7860", "--host", "0.0.0.0"]
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

volumes:
  f5-tts:
    driver: local
```

Sources: [README.md:151-173]()

## Triton and TensorRT-LLM Integration

For high-performance production environments, F5-TTS can be deployed using NVIDIA Triton Inference Server with TensorRT-LLM optimization. This approach offers significantly faster inference speeds compared to standard PyTorch deployment.

### Triton Deployment Architecture

```mermaid
graph TD
    subgraph "Model Preparation"
        F5TTSModel["F5TTS_Base model_1200000.pt"]
        VocabFile["vocab.txt"]
        VocosModel["Vocos Vocoder"]
        ConvertScript["scripts/convert_checkpoint.py"]
        ExportScript["scripts/export_vocoder_to_onnx.py"]
    end
    
    subgraph "TensorRT Optimization"
        TRTLLMCheckpoint["F5_TTS_TRT_LLM_CHECKPOINT_PATH"]
        TRTLLMBuild["trtllm-build"]
        TRTLLMEngine["F5_TTS_TRT_LLM_ENGINE_PATH"]
        VocosPlan["vocos_vocoder.plan"]
    end
    
    subgraph "Triton Server Setup"
        ModelRepo["model_repo"]
        F5TTSConfig["f5_tts/config.pbtxt"]
        VocoderConfig["vocoder/config.pbtxt"]
        FillTemplate["scripts/fill_template.py"]
        TritonServer["tritonserver"]
    end
    
    subgraph "Client Interface"
        HTTPClient["client_http.py"]
        GRPCClient["client_grpc.py"]
        BenchmarkScript["benchmark.py"]
    end
    
    F5TTSModel --> ConvertScript
    ConvertScript --> TRTLLMCheckpoint
    TRTLLMCheckpoint --> TRTLLMBuild
    TRTLLMBuild --> TRTLLMEngine
    VocosModel --> ExportScript
    ExportScript --> VocosPlan
    
    TRTLLMEngine --> FillTemplate
    VocabFile --> FillTemplate
    F5TTSModel --> FillTemplate
    FillTemplate --> F5TTSConfig
    VocosPlan --> VocoderConfig
    
    F5TTSConfig --> ModelRepo
    VocoderConfig --> ModelRepo
    ModelRepo --> TritonServer
    
    TritonServer --> HTTPClient
    TritonServer --> GRPCClient
    TritonServer --> BenchmarkScript
```

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:1-110]()

### Quick Start with Docker Compose

The fastest way to deploy F5-TTS with Triton is using the provided Docker Compose configuration:

```bash
# Quick start with F5TTS_Base model
MODEL=F5TTS_Base docker compose up
```

This command automatically handles model download, conversion, and server startup.

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:4-8]()

### Manual Deployment Process

For custom deployments, the `run.sh` script provides a staged deployment process:

#### Stage 0: Model Download
```bash
bash run.sh 0 0 F5TTS_Base  # Download from HuggingFace
```

This stage downloads the model using `huggingface-cli download SWivid/F5-TTS`.

#### Stage 1: TensorRT-LLM Conversion
```bash
bash run.sh 1 1 F5TTS_Base  # Convert checkpoint and build TRT engine
```

This stage:
1. Runs `scripts/convert_checkpoint.py` to convert the PyTorch checkpoint
2. Executes `trtllm-build` to create the TensorRT-LLM engine with `max_batch_size 8`

#### Stage 2: Vocoder Export
```bash
bash run.sh 2 2 F5TTS_Base  # Export vocoder to ONNX/TensorRT
```

This stage exports the Vocos vocoder to ONNX format using `scripts/export_vocoder_to_onnx.py`.

#### Stage 3: Triton Model Repository Setup
```bash
bash run.sh 3 3 F5TTS_Base  # Build triton server model repository
```

This stage uses `scripts/fill_template.py` to configure the Triton model repository.

#### Stage 4: Server Launch
```bash
bash run.sh 4 4 F5TTS_Base  # Start triton server
```

This stage starts the Triton server with the configured model repository.

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:18-54]()

### Client Integration

#### HTTP Client
```bash
python3 client_http.py --reference-audio audio.wav --reference-text "text" --target-text "target"
```

#### gRPC Client with Benchmarking
```bash
python3 client_grpc.py --num-tasks 2 --huggingface-dataset yuekai/seed_tts --split-name wenetspeech4tts
```

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:28-37](), [src/f5_tts/runtime/triton_trtllm/run.sh:65-70]()

### Custom Docker Image Build

For custom deployments, build the Triton server image:

```bash
docker build . -f Dockerfile.server -t soar97/triton-f5-tts:24.12
```

Run the container with GPU support:

```bash
docker run -it --name "f5-server" --gpus all --net host -v /mnt:/mnt --shm-size=2g soar97/triton-f5-tts:24.12
```

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:10-21]()

## Performance Benchmarks

Benchmarks demonstrate significant performance improvements when using Triton with TensorRT-LLM compared to standard PyTorch deployment.

### Latency and Real-Time Factor (RTF) Comparison

The following table shows benchmark results for decoding on a single L20 GPU using 26 different prompt_audio & target_text pairs with 16 NFE (Neural Function Evaluations):

| Model | Concurrency | Avg Latency | RTF | Mode |
|-------|-------------|-------------|-----|------|
| F5-TTS Base (Vocos) | 2 | 253 ms | 0.0394 | Client-Server |
| F5-TTS Base (Vocos) | 1 (Batch_size) | - | 0.0402 | Offline TRT-LLM |
| F5-TTS Base (Vocos) | 1 (Batch_size) | - | 0.1467 | Offline Pytorch |

### Benchmark Execution

The benchmarks can be reproduced using the provided scripts:

#### TensorRT-LLM Benchmark
```bash
bash run.sh 7 7 F5TTS_Base  # TRT-LLM offline benchmark
```

This executes `benchmark.py` with `--backend-type trt` and measures RTF performance.

#### PyTorch Baseline Benchmark
```bash
bash run.sh 8 8 F5TTS_Base  # PyTorch offline benchmark
```

This executes `benchmark.py` with `--backend-type pytorch` for comparison.

#### Client-Server Benchmark
```bash
bash run.sh 5 5 F5TTS_Base  # Client-server concurrent benchmark
```

This runs `client_grpc.py` with configurable `--num-tasks` for concurrency testing.

Notes:
- RTF (Real-Time Factor) measures how quickly the system can generate audio compared to the audio duration (lower is better)
- TensorRT-LLM optimization provides approximately 3.6x performance improvement over PyTorch
- Client-server mode supports concurrent request handling

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:59-67](), [src/f5_tts/runtime/triton_trtllm/run.sh:72-110]()

## Deployment Considerations

When deploying F5-TTS for production, consider the following aspects:

### Production Deployment Decision Matrix

```mermaid
flowchart TD
    subgraph "Deployment Options"
        GradioUI["f5-tts_infer-gradio"]
        CLI["f5-tts_infer-cli"]
        DockerContainer["Docker Container"]
        TritonServer["Triton Inference Server"]
        SocketServer["Socket Server"]
    end
    
    subgraph "Performance Tiers"
        PyTorchBackend["PyTorch Backend<br>RTF: 0.1467"]
        TensorRTBackend["TensorRT-LLM Backend<br>RTF: 0.0402"]
        ClientServer["Client-Server Mode<br>RTF: 0.0394"]
    end
    
    subgraph "Hardware Requirements"
        NVIDIAGPU["NVIDIA GPU<br>CUDA 12.4+"]
        SystemDeps["System Dependencies<br>sox, ffmpeg, libsndfile1"]
        HuggingFaceCache["HuggingFace Cache<br>/root/.cache/huggingface/hub/"]
    end
    
    subgraph "Scaling Strategies"
        MaxBatchSize["max_batch_size: 8<br>trtllm-build"]
        ConcurrentTasks["--num-tasks N<br>client_grpc.py"]
        GPUSharing["--gpus all<br>Docker deployment"]
    end
    
    GradioUI --> PyTorchBackend
    CLI --> PyTorchBackend
    DockerContainer --> PyTorchBackend
    TritonServer --> TensorRTBackend
    TritonServer --> ClientServer
    
    TensorRTBackend --> NVIDIAGPU
    ClientServer --> NVIDIAGPU
    PyTorchBackend --> NVIDIAGPU
    
    TritonServer --> MaxBatchSize
    ClientServer --> ConcurrentTasks
    DockerContainer --> GPUSharing
    
    DockerContainer --> SystemDeps
    DockerContainer --> HuggingFaceCache
```

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:31-33](), [Dockerfile:1-31]()

### Hardware Requirements

F5-TTS supports various hardware platforms:

- NVIDIA GPUs with CUDA
- AMD GPUs with ROCm (Linux only)
- Intel GPUs with XPU or IPEX
- Apple Silicon

The choice of hardware will affect both performance and compatibility with different deployment methods. TensorRT-LLM optimization is currently available only for NVIDIA GPUs.

Sources: [README.md:33-79]()

### Choosing the Right Deployment Method

| Deployment Method | Entry Point | RTF Performance | Batch Support | Concurrent Requests | Use Case |
|-------------------|-------------|-----------------|---------------|-------------------|----------|
| PyTorch Direct | `f5-tts_infer-cli` | 0.1467 | No | No | Development, Testing |
| Docker Container | `f5-tts_infer-gradio` | 0.1467 | No | Limited | Interactive demos |
| Triton + TensorRT-LLM | `tritonserver` | 0.0402 | Yes (max_batch_size=8) | Yes | Production, High-volume |
| Client-Server | `client_grpc.py` | 0.0394 | Yes | Yes (configurable) | Production APIs |

### Configuration Parameters

| Parameter | File/Script | Purpose | Default Value |
|-----------|-------------|---------|---------------|
| `max_batch_size` | `trtllm-build` | TensorRT batch optimization | 8 |
| `--num-tasks` | `client_grpc.py` | Concurrent request limit | 1 |
| `--gpus all` | Docker run | GPU allocation | all available |
| `--shm-size` | Docker run | Shared memory size | 2g |
| `CUDA_VISIBLE_DEVICES` | `run.sh` | GPU device selection | 0 |

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:9-33](), [src/f5_tts/runtime/triton_trtllm/README.md:17-37]()

## Conclusion

F5-TTS offers flexible deployment options ranging from simple Docker containers to high-performance Triton Inference Server with TensorRT-LLM optimization. For most production environments, the Triton + TensorRT-LLM approach provides the best performance, with up to 3.6x speedup compared to standard PyTorch deployment.

For specific deployment scenarios:
- For quick deployment and testing: Use Docker containers
- For production with moderate load: Docker with GPU support
- For high-performance production: Triton + TensorRT-LLM

Detailed documentation for Triton and TensorRT-LLM integration is available in the runtime directory of the repository.

Sources: [README.md:110-123]()

---

