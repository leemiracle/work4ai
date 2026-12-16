<!-- source: DeepWiki mcp.deepwiki.com · repo SparkAudio/Spark-TTS · page 6 Deployment Options · fetched 2026-11-19 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)

</details>



## Purpose and Scope

This document outlines the deployment options available for Spark-TTS, an LLM-based text-to-speech system. It covers local deployment for development and personal use, as well as Triton Inference Server deployment for production environments. For details about using specific interfaces after deployment, see [Usage Interfaces](#4).

## Overview of Deployment Options

Spark-TTS supports two primary deployment methods, each designed for different use cases and performance requirements:

| Deployment Option | Best For | Key Features | Performance |
|-------------------|----------|--------------|-------------|
| Local Deployment | Development, personal use, testing | Simple setup, direct model loading | Lower throughput, single user |
| Triton Inference Server | Production, high-throughput services | Optimized inference, concurrency, streaming/offline modes | Higher throughput, multi-user support |

```mermaid
flowchart TB
    subgraph "Deployment Options"
        direction TB
        LocalDep["Local Deployment"]
        TritonDep["Triton Inference Server"]
    end

    subgraph "Use Cases"
        direction TB
        Development["Development & Testing"]
        Personal["Personal Use"]
        Production["Production Deployment"]
        HighThroughput["High-Throughput Services"]
    end

    LocalDep --> Development
    LocalDep --> Personal
    TritonDep --> Production
    TritonDep --> HighThroughput
```

Sources: [README.md:148-159]()

## Local Deployment

Local deployment runs the Spark-TTS model directly on your machine, loading the model into memory and performing inference through Python interfaces.

### Setup Process

1. Install the required dependencies
2. Download the model from HuggingFace
3. Run the model using CLI or Web UI

### Interfaces

Local deployment supports two main interfaces:

1. **Command Line Interface (CLI)**: For scripting and batch processing
2. **Web UI**: For interactive voice cloning and creation

```mermaid
graph TD
    subgraph "Local Deployment Architecture"
        User["User"]
        
        subgraph "Interfaces"
            CLI["CLI Interface\n(cli/inference.py)"]
            WebUI["Web UI\n(webui.py)"]
        end
        
        subgraph "Core Components"
            SparkTTS["SparkTTS Model\n(Qwen2.5-based)"]
            AudioTokenizer["Audio Tokenizer\n(BiCodecTokenizer)"]
            Vocoder["Vocoder\n(BiCodec)"]
        end
        
        User --> CLI
        User --> WebUI
        CLI --> SparkTTS
        WebUI --> SparkTTS
        SparkTTS <--> AudioTokenizer
        SparkTTS <--> Vocoder
    end
```

Sources: [README.md:109-137]()

### Running the CLI

The command-line interface is suitable for programmatic access and batch processing:

```
python -m cli.inference \
    --text "text to synthesis." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir pretrained_models/Spark-TTS-0.5B \
    --prompt_text "transcript of the prompt audio" \
    --prompt_speech_path "path/to/prompt_audio"
```

Sources: [README.md:117-127]()

### Running the Web UI

The Web UI provides an interactive interface for voice cloning and voice creation:

```
python webui.py --device 0
```

Sources: [README.md:129-137]()

## Triton Inference Server Deployment

Triton Inference Server deployment offers optimized performance for production environments through TensorRT-LLM acceleration and concurrent request handling.

```mermaid
graph TD
    subgraph "Triton Deployment Architecture"
        Client["Client Applications"]
        
        subgraph "Network Interfaces"
            HTTP["HTTP API"]
            GRPC["gRPC API"]
        end
        
        subgraph "Triton Server"
            SparkTTSModel["spark_tts Model"]
            TRTLLMModel["TensorRT-LLM Model"]
            TokenizerModel["Audio Tokenizer Model"]
            VocoderModel["Vocoder Model"]
        end
        
        Client --> HTTP
        Client --> GRPC
        HTTP --> SparkTTSModel
        GRPC --> SparkTTSModel
        SparkTTSModel --> TRTLLMModel
        SparkTTSModel --> TokenizerModel
        SparkTTSModel --> VocoderModel
    end
```

Sources: [runtime/triton_trtllm/README.md:1-19]()

### Docker Setup

The recommended way to deploy Spark-TTS with Triton is through Docker:

```
# Quick start with docker compose
docker compose up

# Alternatively, create a container manually
docker run -it --name "spark-tts-server" --gpus all --net host -v /mnt:/mnt --shm-size=2g soar97/triton-spark-tts:25.02
```

Sources: [runtime/triton_trtllm/README.md:4-19]()

### Deployment Process

The deployment process involves several stages as defined in the `run.sh` script:

1. Download the Spark-TTS-0.5B model
2. Convert the model to TensorRT-LLM format
3. Build the Triton model repository
4. Launch the Triton Inference Server

```mermaid
flowchart LR
    subgraph "Triton Deployment Process"
        direction LR
        Download["Stage 0:\nDownload Model"]
        Convert["Stage 1:\nConvert to TensorRT-LLM"]
        Build["Stage 2:\nBuild Model Repository"]
        Launch["Stage 3:\nLaunch Triton Server"]
        
        Download --> Convert --> Build --> Launch
    end
```

Sources: [runtime/triton_trtllm/README.md:21-45]()

### Service Modes

Triton deployment supports two service modes:

1. **Streaming Mode**: Sends audio chunks as they are generated (uses gRPC)
2. **Offline Mode**: Returns complete audio after full processing (uses HTTP)

```
# Launch server with appropriate configuration
bash run.sh 0 3

# Run streaming client (gRPC)
bash run.sh 5 5 streaming

# Run offline client (HTTP)
bash run.sh 5 5 offline
```

Sources: [runtime/triton_trtllm/README.md:46-61]()

### Performance Benchmarks

Performance benchmarks on a single L20 GPU, using 26 different prompt_audio/target_text pairs:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

Sources: [runtime/triton_trtllm/README.md:84-94]()

## Deployment Option Comparison

The following diagram illustrates the key differences between local and Triton Inference Server deployments:

```mermaid
graph TB
    subgraph "Deployment Comparison"
        subgraph "Local Deployment"
            LocalUser["User"]
            LocalPython["Python Process"]
            LocalModel["SparkTTS Model\n(PyTorch)"]
            
            LocalUser --> LocalPython
            LocalPython --> LocalModel
        end
        
        subgraph "Triton Deployment"
            TritonUser["User"]
            TritonClient["Client\n(HTTP/gRPC)"]
            TritonServer["Triton Server"]
            TritonModel["SparkTTS Model\n(TensorRT-LLM)"]
            
            TritonUser --> TritonClient
            TritonClient --> TritonServer
            TritonServer --> TritonModel
        end
    end
```

### Choosing the Right Deployment Option

| Consideration | Local Deployment | Triton Deployment |
|---------------|------------------|-------------------|
| Setup Complexity | Simple | More complex, requires Docker |
| Performance | Good for single user | Optimized for production use |
| Resource Requirements | Lower, suitable for development | Higher, designed for dedicated servers |
| Scalability | Limited to single machine | Supports higher concurrency |
| Interfaces | CLI, Web UI | HTTP API, gRPC API |
| Streaming Support | No | Yes |

Sources: [README.md:148-159](), [runtime/triton_trtllm/README.md:84-94]()

## Conclusion

The deployment option you choose should be based on your specific use case:

- **Local deployment** is ideal for development, testing, and personal use where simplicity is valued over performance.
- **Triton Inference Server deployment** is recommended for production environments that require optimized performance, scalability, and support for concurrent requests.

For more details on using specific interfaces, refer to the [Command Line Interface](#4.1) and [Web UI](#4.2) documentation. For information about Triton client interfaces, see [Client Interfaces](#6.2.3).

Sources: [README.md:148-159](), [runtime/triton_trtllm/README.md:1-19]()

---

