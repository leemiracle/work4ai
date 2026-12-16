<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [demos/README.md](demos/README.md)
- [demos/README_cn.md](demos/README_cn.md)
- [demos/audio_searching/docker-compose.yaml](demos/audio_searching/docker-compose.yaml)
- [docs/source/asr/models_introduction.md](docs/source/asr/models_introduction.md)
- [docs/source/asr/quick_start.md](docs/source/asr/quick_start.md)
- [docs/source/install.md](docs/source/install.md)
- [docs/source/install_cn.md](docs/source/install_cn.md)
- [docs/source/released_model.md](docs/source/released_model.md)
- [docs/source/tts/models_introduction.md](docs/source/tts/models_introduction.md)
- [docs/source/tts/zh_text_frontend.md](docs/source/tts/zh_text_frontend.md)
- [docs/topic/package_release/python_package_release.md](docs/topic/package_release/python_package_release.md)
- [paddlespeech/cli/README.md](paddlespeech/cli/README.md)
- [paddlespeech/cli/README_cn.md](paddlespeech/cli/README_cn.md)
- [paddlespeech/cli/__init__.py](paddlespeech/cli/__init__.py)
- [paddlespeech/cli/asr/infer.py](paddlespeech/cli/asr/infer.py)
- [paddlespeech/cli/base_commands.py](paddlespeech/cli/base_commands.py)
- [paddlespeech/cli/cls/infer.py](paddlespeech/cli/cls/infer.py)
- [paddlespeech/cli/entry.py](paddlespeech/cli/entry.py)
- [paddlespeech/cli/executor.py](paddlespeech/cli/executor.py)
- [paddlespeech/cli/kws/infer.py](paddlespeech/cli/kws/infer.py)
- [paddlespeech/cli/st/infer.py](paddlespeech/cli/st/infer.py)
- [paddlespeech/cli/text/infer.py](paddlespeech/cli/text/infer.py)
- [paddlespeech/cli/tts/infer.py](paddlespeech/cli/tts/infer.py)
- [paddlespeech/cli/utils.py](paddlespeech/cli/utils.py)
- [paddlespeech/resource/pretrained_models.py](paddlespeech/resource/pretrained_models.py)
- [runtime/README.md](runtime/README.md)
- [runtime/tools/venv.sh](runtime/tools/venv.sh)
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)
- [third_party/README.md](third_party/README.md)
- [third_party/ctc_decoders/COPYING.APACHE2.0](third_party/ctc_decoders/COPYING.APACHE2.0)
- [third_party/ctc_decoders/COPYING.LESSER.3](third_party/ctc_decoders/COPYING.LESSER.3)
- [third_party/ctc_decoders/LICENSE](third_party/ctc_decoders/LICENSE)
- [third_party/install_win_ctc.bat](third_party/install_win_ctc.bat)
- [tools/extras/install_miniconda.sh](tools/extras/install_miniconda.sh)
- [tools/setup_anaconda.sh](tools/setup_anaconda.sh)

</details>



PaddleSpeech is an open-source toolkit built on the PaddlePaddle deep learning framework for a variety of speech and audio processing tasks. The toolkit provides state-of-the-art models, production-ready streaming systems, and a comprehensive pipeline from data preprocessing to model deployment for automatic speech recognition (ASR), text-to-speech synthesis (TTS), audio classification, speaker verification, and speech translation.

This page provides a high-level overview of PaddleSpeech's purpose, architecture, and supported functionalities. For detailed installation instructions, see [Installation & Setup](#1.1). For the system's architectural design, see [System Architecture](#1.2). For package organization details, see [Package Structure](#1.3).

**Sources:** [README.md:32-34](), [README_cn.md:35-37]()

## Key Features

PaddleSpeech is designed with the following core features:

| Feature | Description |
|---------|-------------|
| **Ease of Use** | Low installation barriers with pip/conda support, command-line interface via `paddlespeech` CLI, Python API via executor classes, and HTTP/WebSocket server deployment |
| **State-of-the-Art Models** | Provides high-speed and lightweight models (SpeedySpeech, FastSpeech2, Conformer) alongside cutting-edge research models (U2, U2++, VITS, ERNIE-SAT) |
| **Streaming Systems** | Production-ready streaming ASR and TTS with chunked processing, endpoint detection, and real-time synthesis capabilities |
| **Rule-Based Chinese Frontend** | Comprehensive text normalization (TN) and grapheme-to-phoneme (G2P) conversion with polyphone disambiguation, tone sandhi rules, and SSML support for Chinese |
| **Multiple Deployment Options** | Supports dynamic graphs (training/development), static graphs (Paddle Inference optimization), ONNX (cross-platform), and Paddle Lite (mobile/edge) |
| **End-to-End Training** | Complete training pipelines with data augmentation, learning rate schedulers, checkpoint management, and model evaluation metrics |

**Sources:** [README.md:168-185](), [README_cn.md:173-184]()

## System Architecture

PaddleSpeech follows a three-tier architecture that separates user interfaces, task-specific logic, and model infrastructure. The system is designed to bridge the gap between high-level user commands and low-level neural network operations.

### High-Level System Design

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["paddlespeech CLI<br/>(paddlespeech.cli.entry)"]
        PythonAPI["Executor Classes<br/>(ASRExecutor, TTSExecutor, etc.)"]
        Server["paddlespeech_server<br/>(FastAPI + WebSocket)"]
        Client["paddlespeech_client<br/>(HTTP/WS Client)"]
    end
    
    subgraph "Task Layer"
        ASRTask["ASR Task<br/>(paddlespeech.s2t)"]
        TTSTask["TTS Task<br/>(paddlespeech.t2s)"]
        CLSTask["CLS Task<br/>(paddlespeech.cls)"]
        VectorTask["Vector Task<br/>(paddlespeech.vector)"]
        TextTask["Text Task<br/>(paddlespeech.text)"]
        STTask["ST Task<br/>(paddlespeech.s2t.models.u2_st)"]
    end
    
    subgraph "Model Layer"
        U2Models["U2/Conformer Models<br/>(u2.py, conformer.py)"]
        TTSModels["TTS Pipeline<br/>(fastspeech2, tacotron2)<br/>(hifigan, pwgan)"]
        CLSModels["PANNS Models<br/>(panns.py)"]
        VectorModels["ECAPA-TDNN<br/>(ecapa_tdnn.py)"]
        TextModels["ERNIE Models<br/>(ernie_linear.py)"]
    end
    
    subgraph "Infrastructure Layer"
        Registry["Model Registry<br/>(pretrained_models.py)"]
        Frontend["Text Frontends<br/>(zh_frontend.py, en_frontend.py)"]
        Audio["Audio Processing<br/>(paddleaudio C++ extensions)"]
        Paddle["PaddlePaddle Framework<br/>(Dynamic/Static/ONNX)"]
    end
    
    CLI --> ASRTask
    CLI --> TTSTask
    CLI --> CLSTask
    CLI --> VectorTask
    CLI --> TextTask
    CLI --> STTask
    
    PythonAPI --> ASRTask
    PythonAPI --> TTSTask
    PythonAPI --> CLSTask
    PythonAPI --> VectorTask
    PythonAPI --> TextTask
    
    Server --> ASRTask
    Server --> TTSTask
    Server --> CLSTask
    Server --> VectorTask
    Server --> TextTask
    
    Client --> Server
    
    ASRTask --> U2Models
    TTSTask --> TTSModels
    TTSTask --> Frontend
    CLSTask --> CLSModels
    VectorTask --> VectorModels
    TextTask --> TextModels
    STTask --> U2Models
    
    U2Models --> Registry
    TTSModels --> Registry
    CLSModels --> Registry
    VectorModels --> Registry
    TextModels --> Registry
    
    U2Models --> Audio
    TTSModels --> Audio
    CLSModels --> Audio
    VectorModels --> Audio
    
    U2Models --> Paddle
    TTSModels --> Paddle
    CLSModels --> Paddle
    VectorModels --> Paddle
    TextModels --> Paddle
```

**Architecture Overview**

The three-tier design provides clear separation of concerns:

1. **User Interface Layer**: Provides three interaction methods:
   - `paddlespeech` command-line tool for quick experimentation, defined in `paddlespeech/cli/entry.py`.
   - Python API via executor classes (`ASRExecutor`, `TTSExecutor`, etc.) for programmatic access [paddlespeech/cli/executor.py:31-97]().
   - Server/client architecture using FastAPI for HTTP endpoints and WebSocket for streaming.

2. **Task Layer**: Contains task-specific logic organized by speech function:
   - Speech-to-text tasks in `paddlespeech.s2t`.
   - Text-to-speech tasks in `paddlespeech.t2s`.
   - Audio classification in `paddlespeech.cls`.
   - Speaker verification in `paddlespeech.vector`.
   - Text processing (punctuation restoration) in `paddlespeech.text`.

3. **Model Layer**: Implements neural network architectures, such as the `ASRExecutor` initializing models from pre-defined paths [paddlespeech/cli/asr/infer.py:132-180]().

4. **Infrastructure Layer**: Provides shared utilities like the `CommonTaskResource` for managing pretrained assets [paddlespeech/cli/executor.py:39-39]().

**Sources:** [paddlespeech/cli/executor.py:31-130](), [paddlespeech/cli/asr/infer.py:45-130](), [paddlespeech/cli/tts/infer.py:64-160]()

## Supported Tasks and Entry Points

Each speech task in PaddleSpeech is accessible through three interfaces: CLI, Python API, and Server. The following table summarizes the executors and their corresponding CLI commands:

| Task | Executor Class | CLI Command | Model Types |
|------|---------------|-------------|-------------|
| **Speech Recognition** | `ASRExecutor` | `paddlespeech asr` | DeepSpeech2, Conformer, Transformer, U2/U2++ [paddlespeech/cli/asr/infer.py:53-60]() |
| **Text-to-Speech** | `TTSExecutor` | `paddlespeech tts` | FastSpeech2, Tacotron2, SpeedySpeech + HiFiGAN, PWGAN [paddlespeech/cli/tts/infer.py:72-88]() |
| **Audio Classification** | `CLSExecutor` | `paddlespeech cls` | PANNS (CNN14, CNN6) [paddlespeech/cli/cls/infer.py:42-49]() |
| **Speaker Verification** | `VectorExecutor` | `paddlespeech vector` | ECAPA-TDNN |
| **Punctuation Restoration** | `TextExecutor` | `paddlespeech text` | ERNIE Linear |
| **Speech Translation** | `STExecutor` | `paddlespeech st` | FAT-ST [paddlespeech/cli/st/infer.py:57-64]() |
| **Whisper Tasks** | `WhisperExecutor` | `paddlespeech whisper` | Multilingual recognition/translation [docs/source/released_model.md:34-37]() |

### CLI Usage Pattern

All CLI commands follow a consistent pattern as demonstrated in the unit tests [tests/unit/cli/test_cli.sh:1-117]().

```bash
# ASR example
paddlespeech asr --input zh.wav --model conformer_u2pp_online_wenetspeech

# TTS example
paddlespeech tts --input "你好" --am fastspeech2_csmsc --voc hifigan_csmsc --output output.wav

# Whisper example
paddlespeech whisper --task transcribe --input zh.wav
```

### Python API Usage Pattern

The Python API provides a uniform interface through executor classes, inheriting from `BaseExecutor` [paddlespeech/cli/executor.py:31-40]().

```python
from paddlespeech.cli.asr.infer import ASRExecutor
from paddlespeech.cli.tts.infer import TTSExecutor

# ASR
asr_executor = ASRExecutor()
result = asr_executor(audio_file="zh.wav")

# TTS
tts_executor = TTSExecutor()
tts_executor(text="今天天气十分不错。", output="output.wav")
```

**Sources:** [paddlespeech/cli/asr/infer.py:45-120](), [paddlespeech/cli/tts/infer.py:64-145](), [tests/unit/cli/test_cli.sh:5-115]()

## Model Management and Registry

PaddleSpeech implements an automatic model management system that handles downloading, caching, and loading of pretrained models via `CommonTaskResource` [paddlespeech/resource/pretrained_models.py:32-37]().

```mermaid
graph LR
    subgraph "Model Request Flow"
        UserCode["User Code<br/>(CLI or API)"]
        Executor["Task Executor<br/>(BaseExecutor)"]
        Registry["Model Registry<br/>(pretrained_models.py)"]
        Cache["Local Cache<br/>(MODEL_HOME)"]
        CDN["CDN Storage<br/>(paddlespeech.cdn.bcebos.com)"]
    end
    
    UserCode -->|"1. Request model"| Executor
    Executor -->|"2. Query model_alias"| Registry
    Registry -->|"3. Check cache"| Cache
    Cache -->|"4. Download if missing"| CDN
    CDN -->|"5. Store locally"| Cache
    Cache -->|"6. Load model"| Executor
    Executor -->|"7. Return results"| UserCode
```

**Model Registry Components**

- **Model Alias Mapping**: Dictionaries like `asr_dynamic_pretrained_models` map tags to URLs and configurations [paddlespeech/resource/pretrained_models.py:173-200]().
- **Automatic Download**: Handled via `get_path_from_url` in the executor initialization [paddlespeech/cli/asr/infer.py:31-31]().
- **Format Support**: Supports Dynamic, Static, and ONNX models [paddlespeech/resource/pretrained_models.py:16-26]().

**Sources:** [paddlespeech/resource/pretrained_models.py:1-200](), [paddlespeech/cli/asr/infer.py:151-168](), [docs/source/released_model.md:1-40]()

## Installation & Package Structure

PaddleSpeech supports multiple installation methods to cater to different user needs, from simple CLI usage to full-scale development.

### Installation Overview
- **Easy**: CLI functions and AI Studio experience [docs/source/install.md:18-20]().
- **Medium**: Major functions including training models from examples [docs/source/install.md:75-76]().
- **Hard**: Full functionality including Kaldi integration and C++ extensions [docs/source/install.md:138-144]().

For detailed steps, see [Installation & Setup](#1.1).

### Package Organization
The codebase is divided into two primary packages:
1. `paddlespeech`: Contains core logic for ASR, TTS, CLS, and serving.
2. `paddleaudio`: Focuses on audio signal processing, feature extraction, and datasets.

For details on module organization, see [Package Structure](#1.3).

**Sources:** [docs/source/install.md:1-140](), [paddlespeech/cli/executor.py:31-40]()

---

