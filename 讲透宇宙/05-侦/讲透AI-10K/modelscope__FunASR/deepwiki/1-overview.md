<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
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
- [funasr/__init__.py](funasr/__init__.py)
- [funasr/models/campplus/__init__.py](funasr/models/campplus/__init__.py)
- [funasr/models/campplus/cluster_backend.py](funasr/models/campplus/cluster_backend.py)
- [funasr/models/campplus/components.py](funasr/models/campplus/components.py)
- [funasr/models/campplus/model.py](funasr/models/campplus/model.py)
- [funasr/models/campplus/template.yaml](funasr/models/campplus/template.yaml)
- [funasr/models/campplus/utils.py](funasr/models/campplus/utils.py)
- [funasr/version.txt](funasr/version.txt)
- [setup.py](setup.py)
- [tests/test_auto_model.py](tests/test_auto_model.py)
- [tests/test_openai_api_docker_validation.py](tests/test_openai_api_docker_validation.py)
- [tests/test_pypi_metadata.py](tests/test_pypi_metadata.py)
- [tests/test_release_package_data.py](tests/test_release_package_data.py)
- [tests/test_release_version_contract.py](tests/test_release_version_contract.py)
- [tests/test_top_level_import.py](tests/test_top_level_import.py)

</details>



## Purpose and Scope

FunASR is a fundamental end-to-end speech recognition toolkit designed to bridge academic research and industrial applications. It offers a comprehensive framework for developing, training, and deploying speech recognition models, covering the entire lifecycle from audio data preparation to scalable production.

Key design goals include:

- Industrial-grade performance with **up to 170x realtime** speed on GPU and **17x realtime** on CPU, far exceeding the speed of models like Whisper.
- Multilingual automatic speech recognition (ASR) with extensive language and dialect support.
- Advanced integration of voice activity detection (VAD), punctuation, speaker diarization, emotion recognition, and audio event detection within unified pipelines.
- Flexible deployment choices including Python APIs, WebSocket streaming servers, OpenAI-compatible API servers, vLLM-accelerated LLM-based ASR, and lightweight C++ runtimes for edge devices.

These capabilities facilitate researchers and developers to conveniently transition from experimental model training to smooth industrial production.

Current stable version: **v1.4.1** ([funasr/version.txt:1](), [funasr/__init__.py:9-12]()), with continuous updates and enhancements reflected in the active development branch.

Sources: [README.md:1-112](), [README_zh.md:1-112](), [funasr/__init__.py:9-12]()

---

## System Architecture Overview

FunASR is architected in modular layers segregating interface, core logic, model implementations, and infrastructure to simplify development and maintenance.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Interface Layer"
        AutoModel["AutoModel / AutoModelVLLM<br/>funasr/auto/"]
        CLI["funasr-server / funasr-train<br/>setup.py Entry Points"]
        OpenAI_API["OpenAI-Compatible API Server<br/>examples/openai_api/"]
    end
    
    subgraph "Core Logic"
        Task["Abstract Task (AbsTask) / ASRTask<br/>funasr/tasks/"]
        Trainer["Trainer / Distributed TrainerDS<br/>funasr/train/"]
        Export["Model Export Utilities<br/>funasr/export/"]
    end
    
    subgraph "Model Zoo"
        SenseVoice["SenseVoiceSmall Model<br/>funasr/models/sense_voice/"]
        Paraformer["Paraformer Models<br/>funasr/models/paraformer/"]
        LLM_ASR["LLM-based ASR: Fun-ASR-Nano (Qwen3)<br/>funasr/models/llm_asr/"]
        Diarization["Speaker Diarization: CAM++ / ERes2Net<br/>funasr/models/campplus/"]
    end
    
    subgraph "Infrastructure"
        Frontend["Audio Frontend (WavFrontend, Fbank)<br/>funasr/frontend/"]
        Dataset["Datasets and Samplers<br/>funasr/datasets/"]
        ModelHub["Model Download & Registry (ModelScope, HF)<br/>funasr/download/"]
    end

    AutoModel --> ModelHub
    AutoModel --> Task
    Task --> SenseVoice
    Task --> Paraformer
    Task --> LLM_ASR
    Task --> Diarization
    Trainer --> Task
    Task --> Dataset
    Dataset --> Frontend
    OpenAI_API --> AutoModel
```

### Description of Layers

| Layer           | Role                                            | Key Code Entities                          |
|-----------------|-------------------------------------------------|-------------------------------------------|
| **Interface**   | User-facing model loading, inference APIs and CLI utilities | `AutoModel` ([funasr/auto/auto_model.py]()), `AutoModelVLLM` ([funasr/auto/auto_model_vllm.py]()), `funasr-server` ([examples/openai_api/]()) |
| **Core Logic**  | Defining tasks, training loops, distributed training, and model export | `AbsTask` ([funasr/tasks/abs_task.py]()), `Trainer` ([funasr/train/trainer.py]()), `export` ([funasr/export/]) |
| **Model Zoo**   | Neural network implementations for ASR, VAD, diarization, punctuation, emotion | SenseVoice ([funasr/models/sense_voice/]), Paraformer ([funasr/models/paraformer/]), Fun-ASR-Nano ([funasr/models/llm_asr/]), CAM++ ([funasr/models/campplus/]) |
| **Infrastructure** | Audio input pipeline, dataset abstractions, and hub integration for model downloading | Frontend ([funasr/frontend/]), datasets ([funasr/datasets/]), model hub ([funasr/download/]) |

Sources: [setup.py:141-152](), [README.md:41-78](), [funasr/__init__.py:76-77]()

---

## Core Components

### AutoModel System

`AutoModel` is the primary Python interface for end users and developers. It encapsulates the complexities of model checkpoint downloading, device placement, preprocessing, and multi-model orchestration (such as VAD and speaker diarization).

#### Usage Example

```python
from funasr import AutoModel

model = AutoModel(
    model="iic/SenseVoiceSmall", 
    vad_model="fsmn-vad", 
    spk_model="cam++", 
    device="cuda"
)
result = model.generate(input="audio.wav")
```

- Takes inputs like raw audio file paths or URLs.
- Performs VAD segmentation, speech transcription, optional speaker diarization.
- Outputs structured results including text, timestamps, speaker labels, and optionally punctuation and emotion tags.

This pipeline abstracts the internal sequencing of multiple models, allowing a single user call to produce rich multi-modal output suitable for production needs.

Sources: [README.md:81-92](), [funasr/__init__.py:76-77]()

---

### Deployment Matrix

FunASR supports multiple deployment modes to balance ease, latency, throughput, and integration goals.

#### Natural Language Space to Code Entity Space Mapping

```mermaid
graph LR
    subgraph "Deployment Modes"
        PythonAPI["Python API (AutoModel.generate())"]
        OpenAIAPI["OpenAI-Compatible API Server"]
        VLLM["vLLM Acceleration for LLM-ASR"]
        WebSocket["Runtime WebSocket Streaming Server"]
        EdgeRuntime["Edge Runtime (llama.cpp/GGUF)"]
    end

    subgraph "Code Components"
        AutoModelCode["funasr.auto.auto_model.AutoModel"]
        OpenAI_Server["examples/openai_api/server.py"]
        AutoModelVLLM["funasr.auto.auto_model_vllm.AutoModelVLLM"]
        WsServer["runtime/websocket/funasr-wss-server"]
        LlamaCppRuntime["runtime/llamacpp/"]
    end

    PythonAPI --> AutoModelCode
    OpenAIAPI --> OpenAI_Server
    VLLM --> AutoModelVLLM
    WebSocket --> WsServer
    EdgeRuntime --> LlamaCppRuntime
```

| Deployment Mode                   | Implementation                                  | Use Case Description                             |
|---------------------------------|------------------------------------------------|-------------------------------------------------|
| **Python API**                  | `AutoModel.generate()`                          | For batch scripts, research experiments, and minimal setup [docs/deployment_matrix.md:10]() |
| **OpenAI-Compatible API Server** | `funasr-server` (FastAPI)                      | Production-ready API for private speech services, AI/voice agents, SDK integrations [examples/openai_api/README.md:5-12]() |
| **vLLM Acceleration**           | `AutoModelVLLM`                                | High throughput LLM-based ASR decoding using tensor parallelism [docs/vllm_guide.md]() |
| **Runtime WebSocket Server**    | `funasr-wss-server`                            | Real-time streaming transcription, live captions [runtime/readme.md]() |
| **Edge Runtime (llama.cpp)**    | `llama.cpp` based GGUF quantized model runtime | CPU/GPU/Vulkan embedded scenarios without Python dependencies |

Sources: [docs/deployment_matrix.md:5-20](), [examples/openai_api/README.md:5-12]()

---

## Model Ecosystem

FunASR integrates diverse model architectures tailored for different tasks related to speech recognition and beyond.

| Model Family              | Capabilities                                        | Source Directory                              |
|---------------------------|---------------------------------------------------|-----------------------------------------------|
| **SenseVoiceSmall**       | Multilingual ASR with built-in emotion and audio event recognition support | `funasr/models/sense_voice/`                    |
| **Paraformer**            | Non-autoregressive efficient ASR with punctuation restoration and streaming support | `funasr/models/paraformer/`                      |
| **Fun-ASR-Nano (LLM-ASR)** | Large Language Model powered ASR (Qwen3-based), multilingual including dialects | `funasr/models/llm_asr/`                         |
| **FSMN-VAD**              | Voice Activity Detection                            | `funasr/models/fsmn_vad/`                        |
| **CAM++ / ERes2Net**      | Speaker diarization and verification               | `funasr/models/campplus/`                        |
| **CT-Transformer**        | Punctuation Restoration                             | `funasr/models/punc/`                            |
| **Emotion2Vec**           | Speech emotion embedding and self-supervised training | `funasr/models/emotion2vec/`                      |

These models provide pipelines supporting tasks from raw speech recognition to complex audio event tagging, speaker labeling, and punctuation generation.

Sources: [README.md:156-170](), [README_zh.md:156-170]()

---

## Code Structure and Entry Points

The repository is structured to support both academic research and industry-scale applications.

### Repository Map

```mermaid
graph LR
    Root["FunASR/ (Root)"]
    Root --> CorePkg["funasr/ (Core Python Package)"]
    Root --> Runtime["runtime/ (C++ / ONNX runtimes)"]
    Root --> Examples["examples/ (Example Apps and Notebooks)"]
    
    CorePkg --> Auto["auto/ (AutoModel interfaces)"]
    CorePkg --> Models["models/ (Model implementations)"]
    CorePkg --> Train["train/ (Training code)"]
    CorePkg --> Tasks["tasks/ (Task abstractions)"]
    CorePkg --> Datasets["datasets/ (Audio datasets and samplers)"]
    CorePkg --> Frontend["frontend/ (Audio feature extraction)"]
    CorePkg --> Download["download/ (Model Hub integration)"]

    Examples --> OpenAIAPI["openai_api/ (OpenAI-Compatible API server)"]
    Examples --> MCPServer["mcp_server/ (Agent integration server)"]
```

### Command Line Interface (CLI) Brief

- `funasr-server` — Launches the OpenAI-compatible FastAPI speech API server [examples/openai_api/README.md:11]().
- `funasr-train` — Entrypoint for training and fine-tuning models [setup.py:178-184]().
- `funasr-export` — Convert PyTorch models to ONNX or TorchScript for optimized deployment [setup.py:185]().

These CLI entry points invoke modules in `funasr` core to load models, run training loops, serve real-time or batch transcription services.

Sources: [setup.py:141-154](), [funasr/__init__.py:1-80]()

---

## Getting Started Summary

Minimal installation and quickstart:

```bash
pip install funasr
```

Basic inference program:

```python
from funasr import AutoModel

model = AutoModel(model="FunAudioLLM/Fun-ASR-Nano-2512", device="cuda")
result = model.generate(input="https://isv-data.oss-cn-hangzhou.aliyuncs.com/ics/MaaS/ASR/test_audio/asr_example_zh.wav")
print(result[0]["text"])
```

Users can then explore related tutorial pages:

- **[Getting Started](2)**: Installation, setup, and first runs.
- **[Core Architecture](3)**: Design details of AutoModel, training, inference, and model hub integration.
- **[Runtime and Deployment](4)**: Details on deployment modes including API server, WebSocket streaming, C++ runtimes, Docker, and OpenAI-compatible services.
- **[Model Architectures](5)**: Deep dives into SenseVoice, Paraformer, LLM-ASR, VAD, emotion, and diarization models.
- **[Data Processing Pipeline](6)**: Audio loading, feature extraction, dataset samplers, and postprocessing.

This page serves as the technical compass for navigating the FunASR codebase, helping users bridge from research concepts to robust production deployment.

Sources: [README.md:35-45](), [README.md:136-140]()

---

# End of Overview

---

