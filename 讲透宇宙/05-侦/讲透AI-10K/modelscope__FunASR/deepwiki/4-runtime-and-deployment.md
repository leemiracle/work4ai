<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 4 Runtime and Deployment · fetched 2026-11-19 -->

# Runtime and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment_matrix.md](docs/deployment_matrix.md)
- [docs/deployment_matrix_zh.md](docs/deployment_matrix_zh.md)
- [docs/index.rst](docs/index.rst)
- [docs/model_selection.md](docs/model_selection.md)
- [docs/model_selection_zh.md](docs/model_selection_zh.md)
- [docs/use_case_showcase.md](docs/use_case_showcase.md)
- [docs/use_case_showcase_zh.md](docs/use_case_showcase_zh.md)
- [examples/openai_api/CLIENTS.md](examples/openai_api/CLIENTS.md)
- [examples/openai_api/README.md](examples/openai_api/README.md)
- [examples/openai_api/README_zh.md](examples/openai_api/README_zh.md)
- [examples/openai_api/WORKFLOWS.md](examples/openai_api/WORKFLOWS.md)
- [examples/openai_api/WORKFLOWS_zh.md](examples/openai_api/WORKFLOWS_zh.md)
- [examples/openai_api/validate_docker.sh](examples/openai_api/validate_docker.sh)
- [runtime/docs/SDK_advanced_guide_offline.md](runtime/docs/SDK_advanced_guide_offline.md)
- [runtime/docs/SDK_advanced_guide_offline_en.md](runtime/docs/SDK_advanced_guide_offline_en.md)
- [runtime/docs/SDK_advanced_guide_offline_en_zh.md](runtime/docs/SDK_advanced_guide_offline_en_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu.md](runtime/docs/SDK_advanced_guide_offline_gpu.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu_zh.md](runtime/docs/SDK_advanced_guide_offline_gpu_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_zh.md](runtime/docs/SDK_advanced_guide_offline_zh.md)
- [runtime/docs/SDK_advanced_guide_online.md](runtime/docs/SDK_advanced_guide_online.md)
- [runtime/docs/SDK_advanced_guide_online_zh.md](runtime/docs/SDK_advanced_guide_online_zh.md)
- [runtime/readme.md](runtime/readme.md)
- [runtime/readme_cn.md](runtime/readme_cn.md)
- [tests/test_openai_api_docker_validation.py](tests/test_openai_api_docker_validation.py)

</details>



**Purpose**: This page provides a high-level overview of FunASR’s production deployment options, including runtimes, server modes, containerization, and APIs. It acts as a parent guide linking to detailed child pages for each deployment mode, helping technical users choose and understand deployment paths best suited for their use cases.

---

## Overview

FunASR’s runtime architecture supports diverse deployment scenarios covering offline file transcription, real-time streaming, and hybrid 2-pass modes. The runtime layer is independent of the training framework, focusing on efficient, production-grade inference using multiple runtime technologies:

| Runtime Type          | Format           | Typical Use Cases                    | Reference for Details                         |
|-----------------------|------------------|------------------------------------|-----------------------------------------------|
| **C++ Runtime (ONNX)** | ONNX models      | High-concurrency CPU deployment    | [C++ Runtime (ONNX/LibTorch)](#4.2)        |
| **C++ Runtime (LibTorch)** | TorchScript  | GPU batch deployment                | [C++ Runtime (ONNX/LibTorch)](#4.2)        |
| **Python Runtime**     | ONNX/PyTorch     | Prototyping or quick deployments   | [Python Runtime](#4.3)                      |
| **OpenAI-Compatible API** | FastAPI backend | Private API service, large-scale LLM-based ASR | [OpenAI-Compatible API Server and vLLM](#4.5) |
| **vLLM Runtime**       | vLLM Engine      | High-throughput LLM ASR decoding   | [OpenAI-Compatible API Server and vLLM](#4.5) |
| **Edge Runtime**       | llama.cpp/GGUF   | CPU/Vulkan/CUDA edge inference     | [Edge Runtime (llama.cpp/GGUF)](#4.6)       |
| **Triton Runtime**    | Triton Inference | Specialized GPU serving             | [Triton GPU and Additional Runtimes](#4.7) |

Deployment modes supported by these runtimes include:

- **Offline mode:** Non-real-time file transcription for long audio/video files with features like punctuation, timestamps, ITN, and hotwords.
- **Online mode:** Real-time streaming speech recognition delivering incremental results with endpoint detection.
- **2pass mode:** Hybrid real-time and non-real-time workflow combining latency-sensitive streaming with subsequent accurate reprocessing.

Users choose runtimes and deployment modes based on latency, throughput, programming language preferences, model compatibility, and integration needs.

Sources: [runtime/docs/SDK_advanced_guide_offline.md:1-30](), [runtime/docs/SDK_advanced_guide_online.md:1-25](), [docs/deployment_matrix_zh.md:1-20]()

---

## WebSocket Server Architecture

FunASR’s WebSocket server wraps the C++ runtime to provide a high-concurrency, production-ready streaming ASR service supporting thousands of simultaneous clients. 

Key features:

- Separate IO and decoder thread pools avoid blocking during heavy inference load.
- SSL/TLS encryption and hotword integration supported.
- Multi-language client support (Python, C++, Java, C#, HTML5).
- Supports all service modes: offline, online, and 2pass (hybrid streaming + reprocess final results).

The interaction layers:

```mermaid
graph TB
    subgraph "Clients"
        PythonClient["Python Client<br/>funasr_wss_client.py"]
        CPPClient["Cpp Client<br/>funasr-wss-client"]
        WebClient["HTML5/Java/C# Clients"]
    end

    subgraph "WebSocket Server"
        SSL["SSL/TLS Layer<br/>certfile/keyfile"]
        IOThreads["I/O Thread Pool<br/>io-thread-num"]
        DecodeThreads["Decoder Thread Pool<br/>decoder-thread-num"]
        ONNX["ONNX Runtime<br/>model-thread-num"]
        VAD["FSMN-VAD Model"]
        ASR["Paraformer / SenseVoice"]
        PUNC["CT-Transformer"]
    end

    PythonClient & CPPClient & WebClient --> SSL
    SSL --> IOThreads
    IOThreads --> DecodeThreads
    DecodeThreads --> VAD
    VAD --> ASR
    ASR --> ONNX
    ONNX --> PUNC
```

For complete protocol specifications and multi-client connection management, see the detailed WebSocket server documentation [WebSocket Server Architecture](#4.1).

Sources: [runtime/docs/SDK_advanced_guide_offline_zh.md:186-195](), [runtime/docs/SDK_advanced_guide_online_zh.md:118-137]()

---

## C++ Runtime (ONNX / LibTorch)

The C++ runtime is the core production engine delivering high-performance inference:

- ONNX Runtime is used for CPU-based deployment offering extremely high concurrency and low latency.
- LibTorch runtime supports GPU accelerated batch processing.
- Implements a complete pipeline including audio decoding (using FFmpeg), VAD-based segmentation, ASR decoding, punctuation restoration, and output formatting.
- Threading parameters allow tuning concurrency:
  - `decoder-thread-num`: Number of concurrent decoding threads.
  - `io-thread-num`: Threads dedicated to network IO.
  - `model-thread-num`: ONNX runtime internal parallelism per request.

These parameters enable tuning throughput and latency according to server resources.

For full implementation details and usage, see the [C++ Runtime (ONNX/LibTorch)](#4.2) child page.

Sources: [runtime/docs/SDK_advanced_guide_offline_zh.md:24-31](), [runtime/docs/SDK_advanced_guide_online_zh.md:127-137]()

---

## Python Runtime and OpenAI-Compatible API Server

FunASR provides a flexible Python runtime with packages like `funasr_onnx` and `funasr_torch` for easier prototyping or lightweight deployment. Built on FastAPI, the `funasr-server` CLI launches an OpenAI-compatible API server exposing the standard `/v1/audio/transcriptions` endpoint for drop-in replacement of cloud ASR APIs.

Features:

- Supports integration with widely used AI agent frameworks (LangChain, Dify, AutoGen).
- Enables audio transcription with multiple models (sensevoice, paraformer variants, fun-asr-nano).
- Supports verbose JSON output with timestamps and segments.
- Allows usage of vLLM acceleration backend for LLM-based ASR models.

Simplified architecture:

```mermaid
graph LR
    subgraph "AI Agent / SDK"
        Agent["AI Agent / SDK (LangChain, Dify)"]
    end

    subgraph "FunASR API Server"
        API["FastAPI Application<br/>_server_app.py"]
        Route["/v1/audio/transcriptions"]
        ModelLoader["AutoModel / AutoModelVLLM"]
    end

    Agent --> |POST Audio| Route
    Route --> ModelLoader
    ModelLoader --> |Transcription JSON| Agent
```

Detailed Python runtime usage and OpenAI API server deployment are covered in [Python Runtime](#4.3) and [OpenAI-Compatible API Server and vLLM](#4.5).

Sources: [funasr/bin/server.py:156-156](), [funasr/bin/_server_app.py:1-50](), [examples/openai_api/README.md:3-71]()

---

## Docker Deployment

Prebuilt Docker images provide easy setup for FunASR runtimes on various hardware configurations (x86, ARM64), and support both CPU and GPU deployments.

Example quick start for offline CPU deployment:

```shell
# Pull the latest CPU offline transcription image
sudo docker pull registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.7

# Run the container mapping models directory and port
sudo docker run -p 10095:10095 -it --privileged=true \
  -v $PWD/models:/workspace/models \
  registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.7
```

Inside the container, the server is launched with scripts such as `run_server.sh`, specifying model directories and runtime options.

GPU-enabled images and detailed configuration options are documented in [Docker Deployment](#4.4).

Sources: [runtime/docs/SDK_advanced_guide_offline.md:36-42](), [runtime/docs/SDK_advanced_guide_online.md:32-38]()

---

## Hardware and Performance Guidance

FunASR scales well with available CPU cores and memory. Recommended server configurations that balance cost and throughput:

| Configuration  | CPU Cores | Memory | Typical Concurrent Streams Supported |
|----------------|-----------|--------|-------------------------------------|
| Entry          | 4 vCPU    | 8 GB   | ~32                                |
| Standard       | 16 vCPU   | 32 GB  | ~64                                |
| High Performance | 64 vCPU | 128 GB | ~200                               |

These capacity estimates reflect CPU-based ONNX runtime throughput with multi-threading. GPU runtime throughput and latencies vary with model and batch size.

Sources: [runtime/docs/SDK_advanced_guide_offline_zh.md:24-29](), [runtime/readme.md:31-50]()

---

## Further Reading and Child Pages

For detailed technical documentation on each deployment mode and runtime environment, please refer to the dedicated child pages:

- [WebSocket Server Architecture](#4.1) — Protocols, connection management, concurrency, and multi-mode service patterns.
- [C++ Runtime (ONNX/LibTorch)](#4.2) — Core inference engine, model loading, and thread pool design.
- [Python Runtime](#4.3) — Using funasr_onnx and funasr_torch packages for deployment.
- [Docker Deployment](#4.4) — Running FunASR with Docker across CPUs, GPUs, and ARM platforms.
- [OpenAI-Compatible API Server and vLLM](#4.5) — FastAPI server, OpenAI audio endpoint, vLLM acceleration, MCP server integration.
- [Edge Runtime (llama.cpp/GGUF)](#4.6) — Lightweight edge deployment for CPU, Vulkan, CUDA backends without Python.
- [Triton GPU and Additional Runtimes](#4.7) — NVIDIA Triton serving, gRPC runtime, HTML5 client, and multi-language SDKs.

These detailed guides cover installation, configuration, usage scenarios, and advanced customization for production environments.

---

# Summary

FunASR’s runtime and deployment architecture offers flexible, scalable options for production speech recognition. From lightweight Python runtimes and platform-agnostic Docker containers to performant C++ ONNX runtimes and cloud-ready OpenAI-compatible API servers, FunASR covers diverse needs from edge to cloud at varying workload scales. This page serves as the hub to navigate deployment documentation and select the right runtime approach.

---

**Sources:**  
- [runtime/docs/SDK_advanced_guide_offline.md:1-30]()  
- [runtime/docs/SDK_advanced_guide_online.md:1-25]()  
- [runtime/docs/SDK_advanced_guide_offline_zh.md:24-83]()  
- [runtime/docs/SDK_advanced_guide_online_zh.md:118-137]()  
- [examples/openai_api/README.md:3-71]()  
- [docs/deployment_matrix.md:1-90]()  
- [runtime/readme.md:1-50]()  
- [runtime/docs/SDK_advanced_guide_offline_en.md:1-110]()

---

