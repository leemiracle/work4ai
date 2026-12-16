<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/smart-turn · page 5 Integration Options · fetched 2026-11-25 -->

# Integration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the deployment and integration patterns available for Smart Turn v3.1 in production applications. It describes the three primary integration approaches, their architectural differences, performance characteristics, and selection criteria.

For detailed implementation instructions for each approach, see:
- Local Python integration: [Local Python Integration](#5.1)
- Pipecat framework usage: [Pipecat Framework Integration](#5.2)
- Hosted API service: [Fal Cloud Service](#5.3)

For information about the underlying inference implementation, see [Core Inference API](#4.1).

**Sources:** README.md, inference.py

---

## Overview of Integration Approaches

Smart Turn v3.1 supports three distinct integration patterns, each optimized for different deployment scenarios:

| Integration Type | Deployment Model | Primary Use Case | Control Level |
|-----------------|------------------|------------------|---------------|
| **Local Python** | Embedded library | Custom applications requiring maximum control | Full |
| **Pipecat Framework** | Framework component | Voice agent development with managed infrastructure | Medium |
| **Fal Cloud Service** | Hosted API | Applications without infrastructure management | Limited |

Each approach provides access to the same underlying model but differs in deployment complexity, operational requirements, and feature availability.

**Sources:** README.md:72-101

---

## Integration Architecture

The following diagram illustrates how the three integration approaches relate to the Smart Turn model runtime and external dependencies:

```mermaid
graph TB
    subgraph "Application Layer"
        App1["Custom Python Application"]
        App2["Pipecat Voice Agent"]
        App3["External Application<br/>(any language)"]
    end
    
    subgraph "Integration Layer"
        subgraph LocalInt["Local Python Integration"]
            PredictEndpoint["predict_endpoint()<br/>(inference.py)"]
            ModelPy["model.py<br/>SmartTurnModel class"]
        end
        
        subgraph PipecatInt["Pipecat Framework Integration"]
            LocalAnalyzer["LocalSmartTurnAnalyzerV3<br/>(Pipecat v0.0.85+)"]
            PipecatCloud["Pipecat Cloud Runtime<br/>~65ms inference"]
        end
        
        subgraph FalInt["Fal Cloud Service"]
            FalAPI["POST /fal-ai/smart-turn<br/>https://fal.run"]
        end
    end
    
    subgraph "Model Runtime"
        ONNX_CPU["ONNX Runtime (CPU)<br/>smart-turn-v3.1.onnx<br/>int8, 8MB"]
        ONNX_GPU["ONNX Runtime (GPU)<br/>smart-turn-v3.1-fp32.onnx<br/>fp32, 32MB"]
    end
    
    subgraph "External Dependencies"
        VAD["Silero VAD<br/>Voice Activity Detection"]
        HFHub["HuggingFace Hub<br/>Model Repository"]
    end
    
    App1 --> PredictEndpoint
    App2 --> LocalAnalyzer
    App3 --> FalAPI
    
    PredictEndpoint --> ModelPy
    ModelPy --> ONNX_CPU
    ModelPy --> ONNX_GPU
    
    LocalAnalyzer --> ONNX_CPU
    PipecatCloud --> ONNX_GPU
    
    FalAPI --> ONNX_GPU
    
    PredictEndpoint --> VAD
    LocalAnalyzer --> VAD
    
    ONNX_CPU --> HFHub
    ONNX_GPU --> HFHub
    
    style LocalInt fill:#f9f9f9
    style PipecatInt fill:#f9f9f9
    style FalInt fill:#f9f9f9
```

**Architecture Notes:**

- **Local Python Integration** provides direct access to `predict_endpoint()` function in [inference.py](), which loads models via [model.py]() and performs inference using ONNX Runtime
- **Pipecat Framework Integration** uses `LocalSmartTurnAnalyzerV3` class, which internally calls the same prediction logic but integrates with Pipecat's audio pipeline
- **Fal Cloud Service** exposes an HTTP API endpoint that runs inference on managed infrastructure
- All integration paths support both CPU (int8) and GPU (fp32) model variants
- VAD integration is handled differently: local/Pipecat integrations coordinate directly with Silero VAD, while Fal API accepts pre-segmented audio

**Sources:** README.md:72-101, inference.py

---

## Integration Selection Matrix

The following table provides detailed comparison criteria for selecting an integration approach:

| Criterion | Local Python | Pipecat Framework | Fal Cloud Service |
|-----------|--------------|-------------------|-------------------|
| **Deployment Complexity** | Medium - requires Python environment setup | Low - managed by Pipecat infrastructure | Minimal - HTTP API only |
| **Infrastructure Requirements** | Self-managed compute resources | Pipecat Cloud or self-hosted | None (managed) |
| **Model Download** | Manual or automatic from HuggingFace | Automatic | Not required |
| **Dependencies** | PyTorch, ONNX Runtime, numpy, scipy | Pipecat SDK (includes dependencies) | HTTP client only |
| **Latency Range** | 10-100ms (CPU) or 50-65ms (GPU) | 50-65ms (typical on Pipecat Cloud) | 65-150ms (includes network + cold start) |
| **Throughput Scaling** | Limited by local resources | Scales with Pipecat Cloud instances | Auto-scales with serverless functions |
| **Cost Model** | Self-hosted infrastructure costs | Pipecat Cloud pricing | Per-request pricing |
| **VAD Integration** | Manual coordination required | Built-in coordination | Pre-segment audio before API call |
| **Customization** | Full access to model and preprocessing | Framework-level configuration | API parameters only |
| **Language Support** | Python only | Python (Pipecat SDK) | Any language via HTTP |

**Sources:** README.md:17-22, README.md:72-101

---

## Model Variant Selection

Smart Turn v3.1 is distributed in two model variants, each optimized for different deployment scenarios:

### CPU Model (int8 quantized)

**File:** `smart-turn-v3.1.onnx`  
**Size:** 8MB  
**Precision:** INT8 quantized weights  
**Inference Time:** 10-100ms depending on CPU capabilities

**Recommended for:**
- Edge deployment (mobile, IoT devices)
- Desktop applications
- Server deployments without GPU access
- Cost-sensitive scenarios where GPU expense is prohibitive
- Applications where 8MB model size is critical constraint

### GPU Model (fp32 unquantized)

**File:** `smart-turn-v3.1-fp32.onnx`  
**Size:** 32MB  
**Precision:** FP32 full precision weights  
**Inference Time:** 50-65ms on typical GPUs

**Recommended for:**
- Server deployments with GPU acceleration
- Pipecat Cloud instances
- Hosted services (Fal)
- Applications requiring maximum accuracy (~1% improvement over CPU model)
- Latency-critical applications where consistent 50-65ms is required

### Model Selection by Integration Type

```mermaid
graph LR
    subgraph Integrations["Integration Approaches"]
        Local["Local Python Integration"]
        Pipecat["Pipecat Framework"]
        Fal["Fal Cloud Service"]
    end
    
    subgraph Models["Model Variants"]
        CPU["CPU Model<br/>smart-turn-v3.1.onnx<br/>8MB int8"]
        GPU["GPU Model<br/>smart-turn-v3.1-fp32.onnx<br/>32MB fp32"]
    end
    
    Local -->|"Supports both<br/>Auto-detect available"| CPU
    Local -->|"Supports both<br/>Auto-detect available"| GPU
    
    Pipecat -->|"Default choice<br/>Edge/desktop"| CPU
    Pipecat -->|"Pipecat Cloud<br/>GPU instances"| GPU
    
    Fal -->|"Always uses<br/>Managed GPU"| GPU
```

**Model Loading Logic:**

The model selection is typically automatic. In local integration, the system detects available hardware:

- If CUDA/GPU is available and `use_gpu=True` parameter is set, loads fp32 GPU model
- Otherwise, loads int8 CPU model
- Model files are downloaded from HuggingFace Hub on first use
- Subsequent runs load from local cache

**Sources:** README.md:20-22, inference.py

---

## Code Entry Points Reference

The following diagram maps integration approaches to specific code entities and execution paths:

```mermaid
graph TB
    subgraph LocalPython["Local Python Integration"]
        InferencePy["inference.py"]
        PredictFunc["predict_endpoint()<br/>Main inference function"]
        ModelClass["model.py<br/>SmartTurnModel class"]
        LoadModel["load_model()<br/>Initialization"]
        
        InferencePy --> PredictFunc
        PredictFunc --> ModelClass
        ModelClass --> LoadModel
    end
    
    subgraph PipecatFW["Pipecat Framework"]
        PipecatSDK["Pipecat SDK v0.0.85+"]
        AnalyzerClass["LocalSmartTurnAnalyzerV3<br/>Framework component"]
        PipecatDocs["docs.pipecat.ai/server/utilities/<br/>smart-turn/smart-turn-overview"]
        
        PipecatSDK --> AnalyzerClass
        AnalyzerClass -.->|"See documentation"| PipecatDocs
    end
    
    subgraph FalCloud["Fal Cloud Service"]
        FalEndpoint["POST https://fal.run/fal-ai/smart-turn"]
        FalDocs["fal.ai/models/fal-ai/<br/>smart-turn/api"]
        FalAuth["Authorization: Key FAL_KEY<br/>Header authentication"]
        
        FalEndpoint --> FalAuth
        FalEndpoint -.->|"See API docs"| FalDocs
    end
    
    subgraph Examples["Usage Examples"]
        PredictPy["predict.py<br/>File-based prediction"]
        RecordPy["record_and_predict.py<br/>Real-time audio"]
        CurlExample["curl command<br/>README.md:96-101"]
        
        PredictPy -->|"Imports"| PredictFunc
        RecordPy -->|"Imports"| PredictFunc
        CurlExample -->|"Demonstrates"| FalEndpoint
    end
    
    subgraph ModelFiles["Model Artifacts"]
        HFRepo["huggingface.co/pipecat-ai/smart-turn-v3"]
        CPUFile["smart-turn-v3.1.onnx<br/>8MB int8"]
        GPUFile["smart-turn-v3.1-fp32.onnx<br/>32MB fp32"]
        
        HFRepo --> CPUFile
        HFRepo --> GPUFile
    end
    
    LoadModel -.->|"Downloads from"| HFRepo
    AnalyzerClass -.->|"Downloads from"| HFRepo
    FalEndpoint -.->|"Uses models from"| HFRepo
```

**Key Code Locations:**

| Component | File Path | Primary Functions/Classes |
|-----------|-----------|---------------------------|
| Core inference logic | [inference.py]() | `predict_endpoint()`, `process_audio()` |
| Model definition | [model.py]() | `SmartTurnModel`, `load_model()` |
| File-based example | [predict.py]() | CLI entry point for batch processing |
| Real-time example | [record_and_predict.py]() | VAD integration and streaming example |
| Pipecat integration | Pipecat SDK (external) | `LocalSmartTurnAnalyzerV3` |
| Fal API documentation | External | https://fal.ai/models/fal-ai/smart-turn/api |

**Sources:** README.md:72-101, inference.py, model.py, predict.py, record_and_predict.py

---

## Integration Decision Flowchart

```mermaid
graph TD
    Start["Select Integration Approach"]
    
    Q1{"Do you need to<br/>manage infrastructure?"}
    Q2{"Are you building<br/>with Pipecat framework?"}
    Q3{"Do you need<br/>custom audio processing?"}
    Q4{"Do you have<br/>GPU available?"}
    Q5{"Is model size<br/>critical? (<10MB)"}
    
    UseFal["Use Fal Cloud Service<br/>Hosted API integration"]
    UsePipecat["Use Pipecat Framework<br/>LocalSmartTurnAnalyzerV3"]
    UseLocal["Use Local Python<br/>predict_endpoint()"]
    
    ChooseCPU["Choose CPU model<br/>smart-turn-v3.1.onnx<br/>8MB int8"]
    ChooseGPU["Choose GPU model<br/>smart-turn-v3.1-fp32.onnx<br/>32MB fp32"]
    
    Start --> Q1
    Q1 -->|"No, prefer<br/>managed service"| UseFal
    Q1 -->|"Yes, can self-host"| Q2
    
    Q2 -->|"Yes"| UsePipecat
    Q2 -->|"No"| Q3
    
    Q3 -->|"Yes, need full control"| UseLocal
    Q3 -->|"No, standard flow OK"| UsePipecat
    
    UseLocal --> Q4
    UsePipecat --> Q4
    
    Q4 -->|"Yes"| ChooseGPU
    Q4 -->|"No"| Q5
    
    Q5 -->|"Yes"| ChooseCPU
    Q5 -->|"No, 32MB OK"| ChooseGPU
    
    UseFal --> ChooseGPU
```

**Sources:** README.md:72-101

---

## Performance Characteristics by Integration

The following table summarizes typical performance metrics for each integration approach under standard production conditions:

| Metric | Local Python (CPU) | Local Python (GPU) | Pipecat Framework | Fal Cloud Service |
|--------|-------------------|-------------------|-------------------|-------------------|
| **Cold Start** | First model load ~30s | First model load ~30s | First model load ~30s | ~1-5s per request |
| **Warm Inference** | 10-100ms | 50-65ms | 50-65ms typical | 65-150ms |
| **Memory Usage** | ~100MB | ~200MB | Varies by instance | N/A (managed) |
| **Model Size** | 8MB download | 32MB download | 8MB or 32MB | N/A |
| **Concurrent Requests** | Limited by CPU cores | Limited by GPU memory | Scales with instances | Auto-scaling |
| **Network Latency** | 0ms (local) | 0ms (local) | Varies (cloud) or 0ms (local) | 20-100ms typical |

**Notes:**
- Cold start time includes model download from HuggingFace Hub (first run only)
- Warm inference time is per audio segment up to 8 seconds
- Local/Pipecat inference can use either CPU or GPU model variant
- Fal Cloud Service always uses GPU model variant
- Concurrent request handling depends on deployment configuration

**Sources:** README.md:17-19, README.md:80

---

## Audio Input Requirements

All integration approaches share the same audio input requirements:

**Format Specification:**
- **Sample Rate:** 16kHz mono PCM
- **Duration:** Up to 8 seconds supported
- **Recommended Usage:** Full audio of user's current turn
- **Preprocessing:** VAD-segmented audio (silence periods detected)

**VAD Coordination:**

Smart Turn is designed to work in conjunction with Voice Activity Detection (VAD):

1. VAD model (e.g., Silero) detects speech and silence periods
2. When VAD detects silence (typically 200ms threshold), trigger Smart Turn
3. Smart Turn analyzes the entire user turn recording
4. If user continues speaking, re-run Smart Turn with updated audio including new speech

**Important:** Smart Turn does not replace VAD. It provides turn completion detection during VAD-detected silence periods.

**Integration-Specific Input Handling:**

| Integration | Input Format | VAD Handling |
|-------------|--------------|--------------|
| Local Python | numpy array (float32) or bytes | Manual coordination via code |
| Pipecat Framework | Audio frames via pipeline | Built-in coordination |
| Fal Cloud Service | Audio file URL or base64 | Pre-segment before API call |

**Sources:** README.md:103-111, inference.py

---

## Common Integration Patterns

### Pattern 1: Embedded Real-time Processing

```
Application → VAD → Smart Turn (local) → Decision Logic
```

**Use Case:** Desktop applications, mobile apps with on-device processing  
**Integration:** Local Python with `predict_endpoint()`  
**Example Code Location:** [record_and_predict.py]()

### Pattern 2: Framework-Managed Pipeline

```
Pipecat Pipeline → LocalSmartTurnAnalyzerV3 → Turn Events
```

**Use Case:** Voice agents built with Pipecat framework  
**Integration:** Pipecat Framework with `LocalSmartTurnAnalyzerV3`  
**Documentation:** https://docs.pipecat.ai/server/utilities/smart-turn/smart-turn-overview

### Pattern 3: API-Based Serverless

```
Application → Audio Storage → Fal API → Webhook/Polling
```

**Use Case:** Multi-language applications, serverless architectures  
**Integration:** Fal Cloud Service HTTP API  
**API Documentation:** https://fal.ai/models/fal-ai/smart-turn/api

**Sources:** README.md:54-68, README.md:72-101, record_and_predict.py

---

## Migration Paths

Applications can migrate between integration approaches as requirements evolve:

| From | To | Migration Complexity | Rationale |
|------|----|--------------------|-----------|
| Fal API | Local Python | Medium | Reduce costs, eliminate network latency |
| Local Python | Pipecat Framework | Low | Gain framework features (TTS, LLM, etc.) |
| Local Python | Fal API | Low | Eliminate infrastructure management |
| Pipecat Framework | Local Python | Medium | Need custom audio processing logic |

**Migration Considerations:**
- Audio format requirements remain consistent across integrations
- Model weights are identical (same HuggingFace repository)
- Inference logic is the same, only deployment model changes
- VAD coordination logic may need adjustment

**Sources:** README.md:72-101

---

