<!-- source: DeepWiki mcp.deepwiki.com · repo SparkAudio/Spark-TTS · extra page Docker Setup · fetched 2026-11-19 -->

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/Dockerfile.server](runtime/triton_trtllm/Dockerfile.server)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/client_http.py](runtime/triton_trtllm/client_http.py)
- [runtime/triton_trtllm/docker-compose.yml](runtime/triton_trtllm/docker-compose.yml)

</details>



## Purpose and Scope

This document provides detailed instructions for setting up and running Spark-TTS in a Docker environment using Triton Inference Server. Docker deployment is the recommended approach for production environments, offering isolation, reproducibility, and simplified deployment. For information about local deployment options, see [Local Deployment](#6.1), and for detailed Triton server configuration after Docker setup, see [Triton Server Configuration](#6.2.2).

## Docker Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Container"
        TritonServer["Triton Inference Server"]
        TRTLLMEngine["TensorRT-LLM Engine"]
        AudioTokenizer["Audio Tokenizer Model"]
        Vocoder["Vocoder Model"]
        SparkTTSModel["spark_tts Ensemble Model"]
    end

    Client["HTTP/gRPC Client"]
    DockerCompose["docker-compose.yml"]
    Dockerfile["Dockerfile.server"]
    
    DockerCompose -->|"defines service"| Docker
    Dockerfile -->|"builds"| Docker
    
    Docker["Docker Environment"] -->|"runs"| TritonServer
    TritonServer -->|"loads"| SparkTTSModel
    SparkTTSModel -->|"orchestrates"| TRTLLMEngine
    SparkTTSModel -->|"uses"| AudioTokenizer
    SparkTTSModel -->|"uses"| Vocoder
    
    Client -->|"HTTP/gRPC"| TritonServer
    TritonServer -->|"returns audio"| Client
```

Sources: [runtime/triton_trtllm/README.md:1-94](), [runtime/triton_trtllm/docker-compose.yml:1-21]()

## Quick Start with Docker Compose

The fastest way to get started with Spark-TTS using Docker is through the provided docker-compose configuration:

1. Navigate to the `runtime/triton_trtllm` directory
2. Run the following command:

```bash
docker compose up
```

This command will:
- Pull the pre-built Docker image `soar97/triton-spark-tts:25.02`
- Start a container with the proper GPU configuration
- Clone the Spark-TTS repository
- Run stages 0-3 of the `run.sh` script to download the model, convert it to TensorRT-LLM format, and launch the Triton server

Sources: [runtime/triton_trtllm/README.md:3-7](), [runtime/triton_trtllm/docker-compose.yml:1-21]()

## Manual Docker Setup

For more control over the Docker setup process, you can perform the following steps manually:

### Building the Docker Image

If you need to build the Docker image from scratch (rather than using the pre-built image):

```bash
docker build . -f Dockerfile.server -t soar97/triton-spark-tts:25.02
```

This command builds a Docker image based on NVIDIA's Triton server image with TensorRT-LLM support and installs necessary dependencies.

### Creating and Running the Docker Container

After building or pulling the image, create and run a Docker container:

```bash
your_mount_dir=/mnt:/mnt
docker run -it --name "spark-tts-server" --gpus all --net host -v $your_mount_dir --shm-size=2g soar97/triton-spark-tts:25.02
```

This command:
- Creates an interactive container named "spark-tts-server"
- Allocates all available GPUs to the container
- Uses host networking for easy access to network services
- Mounts your specified directory for data persistence
- Allocates 2GB of shared memory

Sources: [runtime/triton_trtllm/README.md:9-19]()

## Docker Components Explained

### Dockerfile Analysis

```mermaid
flowchart TD
    BaseImage["nvcr.io/nvidia/tritonserver:25.02-trtllm-python-py3"]
    Deps["Dependencies Installation"]
    PyTorchAudio["PyTorch Audio Library"]
    PythonDeps["Python Dependencies"]
    Workspace["Workspace Setup"]
    
    BaseImage -->|"FROM"| Deps
    Deps -->|"RUN apt-get"| PyTorchAudio
    PyTorchAudio -->|"git clone"| PythonDeps
    PythonDeps -->|"pip install"| Workspace
    Workspace -->|"WORKDIR /workspace"| FinalImage["Final Docker Image"]
```

The Dockerfile builds upon NVIDIA's Triton Server image with TensorRT-LLM support:

1. Base image: `nvcr.io/nvidia/tritonserver:25.02-trtllm-python-py3`
2. Installs system dependency: `cmake`
3. Clones and installs PyTorch Audio from a specific commit
4. Installs Python dependencies required for Spark-TTS:
   - `einx`, `omegaconf`, `soundfile`, `soxr`, `gradio`, `tritonclient`, `librosa`
5. Sets the working directory to `/workspace`

Sources: [runtime/triton_trtllm/Dockerfile.server:1-5]()

### Docker Compose Configuration

The `docker-compose.yml` file defines the Spark-TTS service with the following configuration:

- Image: `soar97/triton-spark-tts:25.02`
- Shared memory: 1GB
- Exposed ports:
  - 8000: HTTP interface
  - 8001: gRPC interface
  - 8002: Metrics interface
- Environment variables:
  - `PYTHONIOENCODING=utf-8`
  - `MODEL_ID`: Configurable via environment variable
- GPU resources: Requires an NVIDIA GPU (device 0)
- Command: Clones the Spark-TTS repository and runs initialization stages 0-3

Sources: [runtime/triton_trtllm/docker-compose.yml:1-21]()

## Running Triton Server with `run.sh`

The Docker container uses a script called `run.sh` that automates the setup and execution of Triton Server with Spark-TTS models. The script operates in stages:

| Stage | Description | Purpose |
|-------|-------------|---------|
| 0 | Download model | Downloads Spark-TTS-0.5B model from HuggingFace |
| 1 | Convert & build engines | Converts HF checkpoint to TensorRT-LLM format and builds optimized engines |
| 2 | Create model repository | Sets up Triton model repository structure for either streaming or offline mode |
| 3 | Launch Triton server | Starts the Triton Inference Server with the configured models |
| 4 | Run benchmark | (Optional) Executes a benchmark client against the server |
| 5 | Run single inference | (Optional) Executes a single inference request |

### Running Specific Stages

To run specific stages of the setup process:

```bash
bash run.sh <start_stage> <stop_stage> [service_type]
```

For example, to download the model, convert it, and launch the server:

```bash
bash run.sh 0 3
```

For stages 4 and 5, you need to specify the service type (`streaming` or `offline`):

```bash
# Run benchmark in streaming mode
bash run.sh 4 4 streaming

# Run single inference in offline mode
bash run.sh 5 5 offline
```

Sources: [runtime/triton_trtllm/README.md:21-46]()

## Client Interaction with Docker Container

After the Triton server is running in the Docker container, you can interact with it using HTTP or gRPC clients.

### HTTP Client Example

The HTTP client sends inference requests to the Triton server running in Docker:

```mermaid
sequenceDiagram
    participant Client as "client_http.py"
    participant Server as "Triton Server in Docker"
    
    Client->>Client: Load audio from file
    Client->>Client: Prepare request payload
    Client->>Server: POST to "/v2/models/spark_tts/infer"
    Server->>Server: Process request with TensorRT-LLM
    Server->>Client: Return generated audio
    Client->>Client: Save audio to output.wav
```

The client:
1. Reads reference audio
2. Prepares a request with:
   - Reference audio waveform
   - Reference text
   - Target text
3. Sends an HTTP POST request to the server
4. Receives and saves the generated audio

You can run the HTTP client (for offline mode) using:

```bash
python client_http.py \
    --server-url localhost:8000 \
    --reference-audio ../../example/prompt_audio.wav \
    --reference-text "Example reference text" \
    --target-text "Text to be synthesized" \
    --output-audio output.wav
```

Sources: [runtime/triton_trtllm/client_http.py:1-165](), [runtime/triton_trtllm/README.md:47-61]()

### gRPC Client for Streaming

For streaming TTS, the system uses gRPC instead of HTTP to enable chunk-by-chunk audio delivery:

```bash
# Run the streaming client
bash run.sh 5 5 streaming
```

This executes the `client_grpc.py` script with predefined example inputs.

Sources: [runtime/triton_trtllm/README.md:51-55]()

## Benchmark Performance

When running on a single L20 GPU, the Docker-based Triton deployment achieves the following performance:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

RTF (Real Time Factor) represents how many seconds of processing are needed per second of audio. Lower is better.

Sources: [runtime/triton_trtllm/README.md:84-94]()

---

