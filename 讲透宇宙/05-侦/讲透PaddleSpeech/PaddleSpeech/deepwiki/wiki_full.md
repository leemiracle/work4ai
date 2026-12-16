# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.style.yapf](.style.yapf)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [audio/README.md](audio/README.md)
- [audio/paddleaudio/__init__.py](audio/paddleaudio/__init__.py)
- [audio/paddleaudio/backends/__init__.py](audio/paddleaudio/backends/__init__.py)
- [audio/paddleaudio/datasets/__init__.py](audio/paddleaudio/datasets/__init__.py)
- [audio/paddleaudio/features/__init__.py](audio/paddleaudio/features/__init__.py)
- [audio/paddleaudio/src/pybind/pybind.cpp](audio/paddleaudio/src/pybind/pybind.cpp)
- [audio/paddleaudio/utils/env.py](audio/paddleaudio/utils/env.py)
- [audio/setup.py](audio/setup.py)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/asr/models_introduction.md](docs/source/asr/models_introduction.md)
- [docs/source/asr/quick_start.md](docs/source/asr/quick_start.md)
- [docs/source/install.md](docs/source/install.md)
- [docs/source/install_cn.md](docs/source/install_cn.md)
- [docs/source/tts/models_introduction.md](docs/source/tts/models_introduction.md)
- [docs/source/tts/zh_text_frontend.md](docs/source/tts/zh_text_frontend.md)
- [docs/topic/package_release/python_package_release.md](docs/topic/package_release/python_package_release.md)
- [examples/other/g2p/README.md](examples/other/g2p/README.md)
- [examples/other/tn/README.md](examples/other/tn/README.md)
- [paddlespeech/cli/download.py](paddlespeech/cli/download.py)
- [paddlespeech/cli/log.py](paddlespeech/cli/log.py)
- [paddlespeech/s2t/frontend/augmentor/spec_augment.py](paddlespeech/s2t/frontend/augmentor/spec_augment.py)
- [paddlespeech/s2t/utils/log.py](paddlespeech/s2t/utils/log.py)
- [runtime/README.md](runtime/README.md)
- [runtime/tools/venv.sh](runtime/tools/venv.sh)
- [setup.py](setup.py)
- [tools/extras/install_miniconda.sh](tools/extras/install_miniconda.sh)
- [tools/setup_anaconda.sh](tools/setup_anaconda.sh)

</details>



This guide provides detailed instructions for installing PaddleSpeech, an open-source toolkit for speech and audio processing tasks. The installation process is divided into three difficulty levels: Easy, Medium, and Hard, depending on your requirements and technical expertise.

## Overview of Installation Options

PaddleSpeech offers three installation methods with increasing functionality and complexity:

| Method | Functionality | Supported Systems |
| :--- | :--- | :--- |
| Easy | Basic CLI usage and demos | Linux, Mac (not M1), Windows |
| Medium | Major features including examples and training | Linux, Mac (not M1, no training), Windows (no training) |
| Hard | Full functionality with all features | Ubuntu (recommended) |

### System Compatibility & Prerequisites
The codebase relies on Python 3.8+ [README.md:10]() and requires a C++ compilation environment for several components, including C++ extensions for audio processing and decoders [docs/source/install.md:12-14]().

```mermaid
graph TD
    subgraph "Installation_Methods"
        Easy["Easy: CLI & AI Studio"]
        Medium["Medium: Training & Examples"]
        Hard["Hard: Full Dev & Kaldi"]
    end
    
    subgraph "Prerequisites"
        Py["Python >= 3.8"]
        Paddle["PaddlePaddle >= 2.2.2"]
        Cpp["C++ (GCC/G++)"]
        Conda["Conda Env"]
    end
    
    Easy --> Py
    Easy --> Paddle
    Easy --> Cpp
    
    Medium --> Py
    Medium --> Paddle
    Medium --> Cpp
    Medium --> Conda
    
    Hard --> Py
    Hard --> Paddle
    Hard --> Cpp
    Hard --> Conda
```
Sources: [README.md:9-15](), [docs/source/install.md:5-15](), [docs/source/install_cn.md:4-14]()

## Prerequisites

### Python Environment
PaddleSpeech requires Python 3.8 or higher [README.md:10](). The `setup.py` script dynamically determines the Python version to adjust dependencies like `scipy` and `matplotlib` [setup.py:35-80]().

### PaddlePaddle Installation
PaddlePaddle is the core engine. It is recommended to install it from the Baidu mirror:
```bash
pip install paddlepaddle -i https://mirror.baidu.com/pypi/simple
```
For specific versions or development builds (e.g., 0.0.0 for experimental features):
```bash
pip install paddlepaddle==0.0.0 -f https://www.paddlepaddle.org.cn/whl/linux/cpu-mkl/develop.html
```
Sources: [docs/source/install.md:61-70](), [setup.py:101-103]()

## Installation Methods

### Easy Installation (Basic Functionality)
Suitable for quick CLI usage.

1.  **Install Conda Dependencies**:
    ```bash
    conda install -y -c conda-forge sox libsndfile bzip2
    ```
2.  **C++ Environment**:
    *   **Linux (Ubuntu)**: `sudo apt install build-essential` [docs/source/install.md:49]()
    *   **Windows**: Install Visual Studio Build Tools [docs/source/install.md:31-33]()
3.  **Install via Pip**:
    ```bash
    pip install pytest-runner
    pip install paddlespeech
    ```
Sources: [docs/source/install.md:18-63](), [docs/source/install_cn.md:16-60]()

### Medium Installation (Major Functionality)
Recommended for users wanting to run training examples.

1.  **Clone Repository**:
    ```bash
    git clone https://github.com/PaddlePaddle/PaddleSpeech.git
    cd PaddleSpeech
    ```
2.  **Setup Virtual Environment**:
    ```bash
    conda create -y -p tools/venv python=3.8
    conda activate tools/venv
    conda install -y -c conda-forge sox libsndfile swig bzip2
    ```
3.  **Install Requirements**:
    The `setup.py` defines `base` requirements including `librosa>=0.9`, `onnxruntime`, and `paddlenlp` [setup.py:82-132]().
    ```bash
    pip install .
    ```
Sources: [docs/source/install.md:75-137](), [setup.py:82-153]()

### Hard Installation (Full Functionality)
Required for advanced tasks like `asr2` with Kaldi decoders or training N-gram models.

#### Option 1: Docker (Recommended)
Pre-configured images are available on Docker Hub (`paddlecloud/paddlespeech`).
```bash
docker pull paddlecloud/paddlespeech:latest-gpu
```
Sources: [docs/source/install_cn.md:145-153]()

#### Option 2: Ubuntu Root Install
This involves building C++ extensions and tools. The `setup.py` includes a `_post_install` function that triggers `make` in the `tools` directory and sets up `third_party/ctc_decoders` [setup.py:208-221]().

```bash
pip install -e .[develop]
```
The `develop` key in `extras_require` includes tools like `pypi-kenlm`, `soxbindings`, and `paddlespeech_ctcdecoders` [setup.py:139-153]().

## Code Entity Association

The following diagram bridges the installation logic found in `setup.py` and the required system-level libraries.

```mermaid
graph TD
    subgraph "Python_Space (setup.py)"
        BaseReq["base list [setup.py:82]"]
        DevReq["develop list [setup.py:139]"]
        PostInst["_post_install() [setup.py:208]"]
    end
    
    subgraph "System_Space"
        Sox["sox (System lib)"]
        SndFile["libsndfile (System lib)"]
        Gcc["gcc/g++ (Compiler)"]
        Kaldi["Kaldi (Third Party)"]
    end
    
    BaseReq --> Sox
    BaseReq --> SndFile
    DevReq --> Gcc
    PostInst --> Kaldi
    PostInst -->|"calls make"| ToolsDir["/tools/ [setup.py:210]"]
```
Sources: [setup.py:82-221](), [docs/source/install.md:25-53]()

## Platform-Specific Considerations

| Platform | PaddleAudio Support | C++ Extension Support |
| :--- | :--- | :--- |
| **Linux** | Full | Supported (gcc/g++ >= 8.2.0) [audio/README.md:12-14] |
| **Mac** | Supported (not M1) | Supported (gcc/g++ >= 12.2.0) [audio/README.md:17-20] |
| **Windows** | Limited | No support for `sox io` or `kaldi native fbank` [audio/README.md:22-23] |

### Specialized Audio Processing
The `paddleaudio` package handles low-level signal processing. Its setup requires `librosa==0.8.1` and `numpy==1.23.5` to maintain compatibility with C++ backends [audio/setup.py:40-48]().

## Troubleshooting

*   **nltk_data**: If automatic download fails, extract [nltk_data.tar.gz](https://paddlespeech.cdn.bcebos.com/Parakeet/tools/nltk_data.tar.gz) to `${HOME}` [docs/source/install.md:71]().
*   **ctcdecoders**: Failure to install `paddlespeech-ctcdecoders` only prevents the use of the `deepspeech2` model; other models remain functional [docs/source/install.md:73]().
*   **OpenCC Versioning**: The installer automatically selects `opencc==1.1.6` if the system GCC version is less than 9 to ensure compatibility [setup.py:43-59]().

Sources: [setup.py:43-59](), [docs/source/install.md:67-73](), [audio/README.md:22-24]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [audio/README.md](audio/README.md)
- [audio/paddleaudio/__init__.py](audio/paddleaudio/__init__.py)
- [audio/paddleaudio/backends/__init__.py](audio/paddleaudio/backends/__init__.py)
- [audio/paddleaudio/datasets/__init__.py](audio/paddleaudio/datasets/__init__.py)
- [audio/paddleaudio/features/__init__.py](audio/paddleaudio/features/__init__.py)
- [audio/paddleaudio/src/pybind/pybind.cpp](audio/paddleaudio/src/pybind/pybind.cpp)
- [audio/paddleaudio/utils/env.py](audio/paddleaudio/utils/env.py)
- [audio/setup.py](audio/setup.py)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/asr/models_introduction.md](docs/source/asr/models_introduction.md)
- [docs/source/asr/quick_start.md](docs/source/asr/quick_start.md)
- [docs/source/install.md](docs/source/install.md)
- [docs/source/install_cn.md](docs/source/install_cn.md)
- [docs/source/tts/models_introduction.md](docs/source/tts/models_introduction.md)
- [docs/source/tts/zh_text_frontend.md](docs/source/tts/zh_text_frontend.md)
- [docs/topic/package_release/python_package_release.md](docs/topic/package_release/python_package_release.md)
- [examples/other/g2p/README.md](examples/other/g2p/README.md)
- [examples/other/tn/README.md](examples/other/tn/README.md)
- [paddlespeech/__init__.py](paddlespeech/__init__.py)
- [paddlespeech/audiotools/core/__init__.py](paddlespeech/audiotools/core/__init__.py)
- [paddlespeech/audiotools/core/_julius.py](paddlespeech/audiotools/core/_julius.py)
- [paddlespeech/audiotools/core/util.py](paddlespeech/audiotools/core/util.py)
- [paddlespeech/cli/download.py](paddlespeech/cli/download.py)
- [paddlespeech/cli/log.py](paddlespeech/cli/log.py)
- [paddlespeech/s2t/frontend/augmentor/spec_augment.py](paddlespeech/s2t/frontend/augmentor/spec_augment.py)
- [paddlespeech/s2t/utils/log.py](paddlespeech/s2t/utils/log.py)
- [runtime/README.md](runtime/README.md)
- [runtime/tools/venv.sh](runtime/tools/venv.sh)
- [setup.py](setup.py)
- [tests/unit/audiotools/core/test_util.py](tests/unit/audiotools/core/test_util.py)
- [tests/unit/audiotools/test_audiotools.sh](tests/unit/audiotools/test_audiotools.sh)
- [tests/unit/ci.sh](tests/unit/ci.sh)
- [tests/unit/tts/test_losses.py](tests/unit/tts/test_losses.py)
- [tools/Dockerfile](tools/Dockerfile)
- [tools/extras/install_miniconda.sh](tools/extras/install_miniconda.sh)
- [tools/pre_commit.sh](tools/pre_commit.sh)
- [tools/setup_anaconda.sh](tools/setup_anaconda.sh)

</details>



This document provides a comprehensive overview of the PaddleSpeech system architecture, explaining how different components interact to deliver speech processing capabilities including speech recognition (ASR), text-to-speech (TTS), audio classification, speaker verification, and speech translation.

## High-Level Architecture Overview

PaddleSpeech is built as a modular system with several layers that work together to provide speech technology services. The system is designed to be flexible, scalable, and efficient, supporting both research and production environments.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br/>(paddlespeech)"]
        Server["Server System<br/>(paddlespeech_server)"]
        Client["Client System<br/>(paddlespeech_client)"]
        PythonAPI["Python API"]
    end

    subgraph "Core Components"
        EnginePool["Engine Pool"]
        ModelManager["Model Manager"]
        
        subgraph "Speech Technologies"
            ASR["Automatic Speech Recognition"]
            TTS["Text-to-Speech"]
            CLS["Audio Classification"]
            VEC["Speaker Verification"]
            TEXT["Text Processing"]
            ST["Speech Translation"]
        end
    end

    subgraph "Model Infrastructure"
        PaddlePaddle["PaddlePaddle Framework"]
        ONNXRuntime["ONNX Runtime"]
        PaddleInference["Paddle Inference"]
    end

    CLI --> EnginePool
    Server --> EnginePool
    Client --> Server
    PythonAPI --> EnginePool
    
    EnginePool --> ASR
    EnginePool --> TTS
    EnginePool --> CLS
    EnginePool --> VEC
    EnginePool --> TEXT
    EnginePool --> ST
    
    EnginePool --> ModelManager
    ModelManager --> PaddlePaddle
    ModelManager --> ONNXRuntime
    ModelManager --> PaddleInference

    ASR --> PaddlePaddle
    TTS --> PaddlePaddle
    CLS --> PaddlePaddle
    VEC --> PaddlePaddle
    TEXT --> PaddlePaddle
    ST --> PaddlePaddle
```

Sources:
- [README.md:32-35]() PaddleSpeech description
- [README.md:170-184]() Features and capabilities
- [setup.py:379-385]() Entry points

## Key Components

### 1. User Interfaces

PaddleSpeech provides multiple interfaces to interact with its functionality:

- **Command Line Interface (CLI)**: Provides command-line tools for common speech processing tasks.
- **Server System**: Provides HTTP and WebSocket services for speech processing.
- **Client System**: Offers client tools to interact with PaddleSpeech servers.
- **Python API**: Enables direct integration with Python applications.

The entry points for these interfaces are defined in `setup.py`:

```python
entry_points={
    'console_scripts': [
        'paddlespeech=paddlespeech.cli.entry:_execute',
        'paddlespeech_server=paddlespeech.server.entry:server_execute',
        'paddlespeech_client=paddlespeech.server.entry:client_execute'
    ]
}
```

Sources:
- [setup.py:379-385]() Entry points definition
- [docs/source/install.md:18-20]() CLI function overview

### 2. Engine System

The Engine System is the core of PaddleSpeech, managing various speech processing engines. The system uses a factory pattern to create appropriate engines based on the task and engine type.

```mermaid
graph TD
    subgraph "Engine Factory"
        EF["EngineFactory<br/>get_engine()"]
    end

    subgraph "Engine Pool"
        EP["Engine Pool"]
    end

    subgraph "Engines"
        subgraph "ASR Engines"
            ASR_PY["ASREngine<br/>(Python)"]
            ASR_INF["ASREngine<br/>(Inference)"]
            ASR_ONL["ASREngine<br/>(Online)"]
            ASR_ONL_INF["ASREngine<br/>(Online-Inference)"]
            ASR_ONL_ONNX["ASREngine<br/>(Online-ONNX)"]
        end
        
        subgraph "TTS Engines"
            TTS_PY["TTSEngine<br/>(Python)"]
            TTS_INF["TTSEngine<br/>(Inference)"]
            TTS_ONL["TTSEngine<br/>(Online)"]
            TTS_ONL_ONNX["TTSEngine<br/>(Online-ONNX)"]
        end
        
        subgraph "Other Engines"
            CLS_PY["CLSEngine<br/>(Python)"]
            CLS_INF["CLSEngine<br/>(Inference)"]
            TEXT_PY["TextEngine<br/>(Python)"]
            VEC_PY["VectorEngine<br/>(Python)"]
            ACS_PY["ACSEngine<br/>(Python)"]
        end
    end

    EF --> ASR_PY
    EF --> ASR_INF
    EF --> ASR_ONL
    EF --> ASR_ONL_INF
    EF --> ASR_ONL_ONNX
    EF --> TTS_PY
    EF --> TTS_INF
    EF --> TTS_ONL
    EF --> TTS_ONL_ONNX
    EF --> CLS_PY
    EF --> CLS_INF
    EF --> TEXT_PY
    EF --> VEC_PY
    EF --> ACS_PY

    EP --> EF
```

Sources:
- [paddlespeech/server/engine/engine_factory.py:21-69]() Engine factory implementation (Reference)
- [paddlespeech/server/conf/application.yaml:10-12]() Engine configurations (Reference)

### 3. Server Architecture

PaddleSpeech Server provides both HTTP and WebSocket APIs. The server uses a configuration-driven design where engines are loaded into a registry.

```mermaid
graph TD
    subgraph "Server Entry Point"
        SE["paddlespeech_server"]
    end

    subgraph "Server System"
        SS["Server System"]
        CE["Configuration Engine"]
        ER["Engine Registry"]
    end

    subgraph "API Routers"
        AR_REST["RESTful API Router"]
        AR_WS["WebSocket Router"]
        
        AR_ASR["ASR API"]
        AR_TTS["TTS API"]
        AR_CLS["CLS API"]
        AR_TEXT["Text API"]
        AR_VEC["Vector API"]
        AR_ACS["ACS API"]
    end

    subgraph "Engines"
        EP["Engine Pool"]
        ASR_ENG["ASR Engines"]
        TTS_ENG["TTS Engines"]
        CLS_ENG["CLS Engines"]
        TEXT_ENG["Text Engines"]
        VEC_ENG["Vector Engines"]
    end

    SE --> SS
    SS --> CE
    SS --> ER
    
    SS --> AR_REST
    SS --> AR_WS
    
    AR_REST --> AR_ASR
    AR_REST --> AR_TTS
    AR_REST --> AR_CLS
    AR_REST --> AR_TEXT
    AR_REST --> AR_VEC
    AR_REST --> AR_ACS
    
    AR_WS --> ASR_STREAM["ASR Streaming API"]
    AR_WS --> TTS_STREAM["TTS Streaming API"]
    
    AR_ASR --> EP
    AR_TTS --> EP
    AR_CLS --> EP
    AR_TEXT --> EP
    AR_VEC --> EP
    AR_ACS --> EP
    
    ASR_STREAM --> EP
    TTS_STREAM --> EP
    
    EP --> ASR_ENG
    EP --> TTS_ENG
    EP --> CLS_ENG
    EP --> TEXT_ENG
    EP --> VEC_ENG
```

Sources:
- [paddlespeech/server/conf/application.yaml:1-162]() Server configuration (Reference)
- [paddlespeech/server/restful/api.py:1-31]() RESTful API routers (Reference)
- [paddlespeech/server/ws/asr_api.py:26-107]() WebSocket ASR API (Reference)
- [paddlespeech/server/ws/tts_api.py:27-113]() WebSocket TTS API (Reference)

### 4. Client Architecture

PaddleSpeech Client interacts with the server using specific handlers for different protocols.

```mermaid
graph TD
    subgraph "Client Entry Point"
        CE["paddlespeech_client"]
    end

    subgraph "Client Executors"
        ASR_CLI["ASRClientExecutor"]
        ASR_ONL_CLI["ASROnlineClientExecutor"]
        TTS_CLI["TTSClientExecutor"]
        TTS_ONL_CLI["TTSOnlineClientExecutor"]
        CLS_CLI["CLSClientExecutor"]
        VEC_CLI["VectorClientExecutor"]
    end

    subgraph "Client Handlers"
        ASR_HTTP["ASRHttpHandler"]
        ASR_WS["ASRWsAudioHandler"]
        TTS_HTTP["TTSHttpHandler"]
        TTS_WS["TTSWsHandler"]
        CLS_HTTP["CLSHttpHandler"]
        TEXT_HTTP["TextHttpHandler"]
    end

    subgraph "Server"
        REST_SRV["RESTful Server API"]
        WS_SRV["WebSocket Server API"]
    end

    CE --> ASR_CLI
    CE --> ASR_ONL_CLI
    CE --> TTS_CLI
    CE --> TTS_ONL_CLI
    CE --> CLS_CLI
    CE --> VEC_CLI
    
    ASR_CLI --> ASR_HTTP
    ASR_ONL_CLI --> ASR_WS
    TTS_CLI --> TTS_HTTP
    TTS_ONL_CLI --> TTS_WS
    
    ASR_HTTP --> REST_SRV
    TTS_HTTP --> REST_SRV
    CLS_HTTP --> REST_SRV
    TEXT_HTTP --> REST_SRV
    
    ASR_WS --> WS_SRV
    TTS_WS --> WS_SRV
```

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:40-43]() Client executors (Reference)
- [paddlespeech/server/utils/audio_handler.py:30-588]() Client handlers (Reference)

### 5. Infrastructure & Audio Processing

The toolkit relies on `paddleaudio` for core audio signal processing and feature extraction. It includes C++ extensions for performance.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| Audio Processing | `paddleaudio` | Package for audio IO and features [audio/setup.py:190]() |
| Resampling | `ResampleFrac` | FFT-based resampling [paddlespeech/audiotools/core/_julius.py:72]() |
| Feature Extraction | `paddlespeech_feat` | Dependency for acoustic features [setup.py:104]() |
| CTC Decoding | `paddlespeech_ctcdecoders` | C++ based decoders for ASR [setup.py:143]() |

Sources:
- [audio/setup.py:37-48]() paddleaudio dependencies
- [paddlespeech/audiotools/core/_julius.py:72-108]() ResampleFrac implementation
- [setup.py:104-143]() Infrastructure dependencies

## Installation Tiers

PaddleSpeech uses a tiered design to manage complexity:

1.  **Easy**: CLI usage via `pip install paddlespeech`.
2.  **Medium**: Training and model usage via `git clone` and local `pip install .`.
3.  **Hard**: Full functionality including Kaldi integration and C++ runtime.

Sources:
- [docs/source/install.md:5-9]() Installation way comparison
- [docs/source/install_cn.md:4-8]() Chinese installation way comparison

## Data Flow Architecture

### Speech-to-Text (ASR) Flow
1.  **Audio Input**: `paddlespeech asr` command or API call.
2.  **Preprocessing**: Resampling via `ResampleFrac` if needed [paddlespeech/audiotools/core/_julius.py:147]().
3.  **Feature Extraction**: Log-mel spectrogram or MFCC.
4.  **Inference**: Model (e.g., Conformer) execution on PaddlePaddle or ONNXRuntime.
5.  **Decoding**: CTC or Attention decoding, potentially using `paddlespeech_ctcdecoders`.

### Text-to-Speech (TTS) Flow
1.  **Text Input**: Raw string or SSML.
2.  **Frontend**: Text normalization and G2P (Grapheme-to-Phoneme) [examples/other/g2p/README.md:1]().
3.  **Acoustic Model**: Generates mel-spectrogram (e.g., FastSpeech2).
4.  **Vocoder**: Generates waveform (e.g., HiFiGAN).

Sources:
- [docs/source/tts/models_introduction.md:1-18]() TTS pipeline
- [examples/other/g2p/README.md:1-5]() G2P role
- [paddlespeech/audiotools/core/_julius.py:147-164]() Resampling logic

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [audio/README.md](audio/README.md)
- [audio/paddleaudio/__init__.py](audio/paddleaudio/__init__.py)
- [audio/paddleaudio/backends/__init__.py](audio/paddleaudio/backends/__init__.py)
- [audio/paddleaudio/datasets/__init__.py](audio/paddleaudio/datasets/__init__.py)
- [audio/paddleaudio/features/__init__.py](audio/paddleaudio/features/__init__.py)
- [audio/paddleaudio/src/pybind/pybind.cpp](audio/paddleaudio/src/pybind/pybind.cpp)
- [audio/paddleaudio/utils/env.py](audio/paddleaudio/utils/env.py)
- [audio/setup.py](audio/setup.py)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/other/g2p/README.md](examples/other/g2p/README.md)
- [examples/other/tn/README.md](examples/other/tn/README.md)
- [paddlespeech/__init__.py](paddlespeech/__init__.py)
- [paddlespeech/audio/compliance/kaldi.py](paddlespeech/audio/compliance/kaldi.py)
- [paddlespeech/audiotools/core/__init__.py](paddlespeech/audiotools/core/__init__.py)
- [paddlespeech/audiotools/core/_julius.py](paddlespeech/audiotools/core/_julius.py)
- [paddlespeech/audiotools/core/util.py](paddlespeech/audiotools/core/util.py)
- [paddlespeech/cli/download.py](paddlespeech/cli/download.py)
- [paddlespeech/cli/log.py](paddlespeech/cli/log.py)
- [paddlespeech/s2t/frontend/augmentor/spec_augment.py](paddlespeech/s2t/frontend/augmentor/spec_augment.py)
- [paddlespeech/s2t/modules/cmvn.py](paddlespeech/s2t/modules/cmvn.py)
- [paddlespeech/s2t/modules/fbank.py](paddlespeech/s2t/modules/fbank.py)
- [paddlespeech/s2t/utils/log.py](paddlespeech/s2t/utils/log.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/unit/audiotools/core/test_util.py](tests/unit/audiotools/core/test_util.py)
- [tests/unit/audiotools/test_audiotools.sh](tests/unit/audiotools/test_audiotools.sh)
- [tests/unit/ci.sh](tests/unit/ci.sh)
- [tests/unit/tts/test_losses.py](tests/unit/tts/test_losses.py)
- [tools/Dockerfile](tools/Dockerfile)
- [tools/Makefile](tools/Makefile)
- [tools/extras/install_autolog.sh](tools/extras/install_autolog.sh)
- [tools/pre_commit.sh](tools/pre_commit.sh)
- [utils/README.md](utils/README.md)
- [utils/filter.py](utils/filter.py)
- [utils/score_sclite.sh](utils/score_sclite.sh)

</details>



## Purpose and Scope

This document describes the organization of the PaddleSpeech codebase into packages and modules. It covers the two main Python packages (`paddlespeech` and `paddleaudio`), their internal module hierarchies, the role of C++ extensions for performance-critical operations, and the specialized `audiotools` library for audio signal processing. For installation procedures, see [Installation & Setup](). For the high-level system architecture, see [System Architecture]().

## Top-Level Package Organization

The PaddleSpeech project consists of two primary Python packages that can be installed independently or together:

| Package | Location | Purpose | Installation |
|---------|----------|---------|--------------|
| `paddlespeech` | [./]() | Main speech processing toolkit with CLI, server, and task implementations | `pip install paddlespeech` |
| `paddleaudio` | [audio/]() | Audio I/O and feature extraction with C++ extensions for performance | `pip install paddleaudio` |

The `paddlespeech` package depends on `paddleaudio` for audio processing operations, while `paddleaudio` can be used independently for audio processing tasks without the full speech toolkit.

```mermaid
graph TB
    subgraph "PaddleSpeech Repository"
        Root["/"]
        AudioDir["audio/"]
        SetupPy["setup.py<br/>Main package setup"]
        AudioSetup["audio/setup.py<br/>Audio package setup"]
        
        Root --> SetupPy
        Root --> AudioDir
        AudioDir --> AudioSetup
    end
    
    subgraph "Installed Packages"
        PSInstall["paddlespeech<br/>Speech toolkit"]
        PAInstall["paddleaudio<br/>Audio processing"]
    end
    
    SetupPy -.builds.-> PSInstall
    AudioSetup -.builds.-> PAInstall
    PSInstall -->|depends on| PAInstall
    
    style PSInstall fill:#f9f9f9
    style PAInstall fill:#f9f9f9
```

**Sources:** [setup.py:29-153](), [audio/setup.py:35-57]()

## PaddleSpeech Package Structure

The `paddlespeech` package is organized into task-specific modules and cross-cutting infrastructure components:

```mermaid
graph TB
    PS["paddlespeech/"]
    
    subgraph "User-Facing Interfaces"
        CLI["cli/<br/>Command-line tools"]
        Server["server/<br/>HTTP/WebSocket services"]
    end
    
    subgraph "Task Implementations"
        S2T["s2t/<br/>Speech-to-Text"]
        T2S["t2s/<br/>Text-to-Speech"]
        Vector["vector/<br/>Speaker Verification"]
        AudioTools["audiotools/<br/>Signal Processing"]
    end
    
    subgraph "Shared Infrastructure"
        Resource["resource/<br/>Model registry & download"]
        Utils["utils/<br/>Common utilities"]
    end
    
    PS --> CLI
    PS --> Server
    PS --> S2T
    PS --> T2S
    PS --> Vector
    PS --> AudioTools
    PS --> Resource
    PS --> Utils
    
    CLI --> S2T
    CLI --> T2S
    CLI --> Vector
    CLI --> Resource
    
    Server --> S2T
    Server --> T2S
    Server --> Vector
    Server --> Resource
```

**Module Descriptions:**

| Module | Path | Primary Classes/Functions | Purpose |
|--------|------|---------------------------|---------|
| CLI | [paddlespeech/cli/]() | `ASRExecutor`, `TTSExecutor` | Command-line interface for all tasks |
| Server | [paddlespeech/server/]() | `EngineFactory`, `FastAPI` | Production-ready service layer |
| S2T | [paddlespeech/s2t/]() | `U2Model`, `DeepSpeech2Model` | ASR and speech translation models |
| T2S | [paddlespeech/t2s/]() | `FastSpeech2`, `Vocoder` | TTS acoustic models and vocoders |
| AudioTools | [paddlespeech/audiotools/]() | `ResampleFrac`, `SplitBands` | Specialized signal processing |
| Resource | [paddlespeech/resource/]() | `pretrained_models.py` | Model registry and cache management |

**Sources:** [setup.py:82-132](), [paddlespeech/audiotools/core/_julius.py:25-29](), [paddlespeech/cli/download.py:1-50]()

## PaddleAudio and C++ Extensions

The `paddleaudio` package provides audio I/O, feature extraction, and dataset utilities. It includes C++ extensions compiled for performance-critical operations, though these are not supported on Windows [audio/README.md:22-24]().

### Package Hierarchy

```mermaid
graph TB
    PA["paddleaudio/"]
    
    subgraph "Python Modules"
        Backends["backends/<br/>Audio I/O abstraction"]
        Features["features/<br/>Spectrogram, MFCC"]
        Datasets["datasets/<br/>ESC50, TESS"]
        Functional["functional/<br/>Signal processing"]
    end
    
    subgraph "C++ Extension Layer"
        Pybind["src/pybind/<br/>pybind11 wrappers"]
        Native["Native Backends<br/>Sox, Kaldi Native Fbank"]
    end
    
    PA --> Backends
    PA --> Features
    PA --> Datasets
    PA --> Functional
    
    Backends --> Pybind
    Features --> Pybind
    Pybind --> Native
```

**Module Descriptions:**

| Module | Path | Key Components | Purpose |
|--------|------|----------------|---------|
| backends | [audio/paddleaudio/backends/]() | `sox_backend` | Audio file I/O using LibSox |
| features | [audio/paddleaudio/features/]() | `Spectrogram`, `MFCC` | Audio feature extraction layers |
| datasets | [audio/paddleaudio/datasets/]() | `ESC50`, `VoxCeleb` | Dataset loaders for common audio data |
| compliance | [paddlespeech/audio/compliance/kaldi.py]() | `fbank`, `mfcc`, `spectrogram` | Kaldi-compatible feature extraction |

**Sources:** [audio/paddleaudio/backends/__init__.py:1-26](), [audio/paddleaudio/features/__init__.py:1-18](), [audio/paddleaudio/datasets/__init__.py:1-21](), [paddlespeech/audio/compliance/kaldi.py:24-28]()

## AudioTools Library

The `audiotools` library within `paddlespeech` provides efficient FFT-based signal processing operations, largely modified from the `julius` library [paddlespeech/audiotools/core/_julius.py:1-5]().

### Key Components

*   **ResampleFrac**: Implements resampling between two sample rates using a sinc filter [paddlespeech/audiotools/core/_julius.py:72-108]().
*   **FFT Convolution**: Efficient 1D convolution using Fast Fourier Transforms for long kernel sizes [paddlespeech/audiotools/core/_julius.py:5-11]().
*   **Filters**: Highpass and lowpass filters (`highpass_filter`, `lowpass_filter`) for frequency manipulation [paddlespeech/audiotools/core/_julius.py:25-28]().

**Sources:** [paddlespeech/audiotools/core/_julius.py:1-108](), [tests/unit/ci.sh:37-40]()

## Dependency Management

PaddleSpeech manages dependencies via `setup.py`, distinguishing between base installation and development requirements.

### Dependency Categories

| Category | Source | Key Packages |
|----------|--------|--------------|
| **Base** | [setup.py:82-132]() | `librosa`, `paddlenlp`, `numpy`, `scipy`, `matplotlib` |
| **Server** | [setup.py:134]() | `pattern_singleton`, `websockets` |
| **Develop** | [setup.py:139-153]() | `paddlespeech_ctcdecoders`, `pypi-kenlm`, `sox`, `pre-commit` |

### Version Constraints
The build system includes logic to handle specific version requirements based on the environment:
*   **Python 3.8**: Constrains `scipy` to `1.4.0 <= v <= 1.12.0` [setup.py:62-69]().
*   **GCC < 9**: Constrains `opencc` to `1.1.6` [setup.py:43-59]().
*   **PaddleAudio**: Aligns with `librosa==0.8.1` and `numpy==1.23.5` [audio/setup.py:40-48]().

**Sources:** [setup.py:43-153](), [audio/setup.py:40-57](), [docs/requirements.txt:1-47]()

## Build System and External Tools

The project uses a `Makefile` in the `tools/` directory to manage non-Python dependencies and external toolkits.

```mermaid
graph LR
    subgraph "tools/Makefile"
        All["all"]
        Apt["apt.done"]
        KenLM["kenlm.done"]
        MFA["mfa.done"]
        SCTK["sctk.done"]
    end
    
    subgraph "External Toolkits"
        Sox["SoX"]
        KenLM_Bin["KenLM Binaries"]
        MFA_Bin["Montreal Forced Aligner"]
        Sclite["SCTK / Sclite"]
    end
    
    All --> Apt
    All --> KenLM
    All --> MFA
    All --> SCTK
    
    Apt --> Sox
    KenLM --> KenLM_Bin
    MFA --> MFA_Bin
    SCTK --> Sclite
```

**Build Targets:**
*   **kenlm.done**: Downloads and compiles the KenLM language modeling toolkit [tools/Makefile:33-41]().
*   **mfa.done**: Downloads the Montreal Forced Aligner for TTS data preparation [tools/Makefile:44-47]().
*   **sctk.done**: Installs the SCTK scoring toolkit (sclite) for ASR evaluation [tools/Makefile:57-59]().
*   **ctcdecoder**: Built via `third_party/ctc_decoders/setup.sh` during post-installation [setup.py:216-220]().

**Sources:** [tools/Makefile:1-65](), [setup.py:208-221](), [examples/other/g2p/README.md:11-14]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/audio_tagging/README.md](demos/audio_tagging/README.md)
- [demos/audio_tagging/README_cn.md](demos/audio_tagging/README_cn.md)
- [demos/automatic_video_subtitiles/README.md](demos/automatic_video_subtitiles/README.md)
- [demos/automatic_video_subtitiles/README_cn.md](demos/automatic_video_subtitiles/README_cn.md)
- [demos/punctuation_restoration/README.md](demos/punctuation_restoration/README.md)
- [demos/punctuation_restoration/README_cn.md](demos/punctuation_restoration/README_cn.md)
- [demos/speech_recognition/README.md](demos/speech_recognition/README.md)
- [demos/speech_recognition/README_cn.md](demos/speech_recognition/README_cn.md)
- [demos/speech_translation/README.md](demos/speech_translation/README.md)
- [demos/speech_translation/README_cn.md](demos/speech_translation/README_cn.md)
- [demos/text_to_speech/README.md](demos/text_to_speech/README.md)
- [demos/text_to_speech/README_cn.md](demos/text_to_speech/README_cn.md)
- [docs/source/released_model.md](docs/source/released_model.md)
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
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)

</details>



This document describes the Command Line Interface (CLI) of PaddleSpeech, which provides access to various speech processing tasks through a unified command-line tool. The CLI allows users to perform tasks such as speech recognition, text-to-speech synthesis, audio classification, speaker verification, and more using simple commands without writing code.

For information about server deployment, see [Server & Client](#7).

## Overview

PaddleSpeech CLI follows a consistent command structure:

```bash
paddlespeech <task> [options]
```

Where `<task>` is one of the available speech processing tasks (asr, tts, cls, vector, text, st, whisper, ssl), and `[options]` are specific arguments for that task.

## CLI Architecture

The CLI is designed with a modular architecture where each speech processing task has a dedicated executor class that implements the specific functionality.

### CLI Task Mapping
The following diagram shows how CLI commands map to their respective implementation classes in the codebase.

```mermaid
graph TD
    subgraph "CLI Entry Point"
        CLI["paddlespeech command"]
    end
    
    subgraph "Task Commands"
        ASR["asr (Speech Recognition)"]
        TTS["tts (Text-to-Speech)"]
        CLS["cls (Audio Classification)"]
        VECTOR["vector (Speaker Verification)"]
        TEXT["text (Punctuation)"]
        ST["st (Speech Translation)"]
        SSL["ssl (Self-Supervised Learning)"]
        WHISPER["whisper (OpenAI Whisper)"]
    end
    
    CLI --> ASR
    CLI --> TTS
    CLI --> CLS
    CLI --> VECTOR
    CLI --> TEXT
    CLI --> ST
    CLI --> SSL
    CLI --> WHISPER
    
    ASR --> ASRExecutor["ASRExecutor [paddlespeech/cli/asr/infer.py]"]
    TTS --> TTSExecutor["TTSExecutor [paddlespeech/cli/tts/infer.py]"]
    CLS --> CLSExecutor["CLSExecutor [paddlespeech/cli/cls/infer.py]"]
    VECTOR --> VectorExecutor["VectorExecutor [paddlespeech/cli/vector/infer.py]"]
    TEXT --> TextExecutor["TextExecutor [paddlespeech/cli/text/infer.py]"]
    ST --> STExecutor["STExecutor [paddlespeech/cli/st/infer.py]"]
    SSL --> SSLExecutor["SSLExecutor [paddlespeech/cli/ssl/infer.py]"]
    WHISPER --> WhisperExecutor["WhisperExecutor [paddlespeech/cli/whisper/infer.py]"]
    
    subgraph "Base Class"
        BaseExecutor["BaseExecutor (Abstract)"]
    end
    
    ASRExecutor -.->|inherits| BaseExecutor
    TTSExecutor -.->|inherits| BaseExecutor
    CLSExecutor -.->|inherits| BaseExecutor
    TextExecutor -.->|inherits| BaseExecutor
    STExecutor -.->|inherits| BaseExecutor
```

Sources: [paddlespeech/cli/executor.py:31-97](), [paddlespeech/cli/asr/infer.py:45-47](), [paddlespeech/cli/tts/infer.py:64-66](), [paddlespeech/cli/cls/infer.py:34-36](), [paddlespeech/cli/text/infer.py:34-36](), [paddlespeech/cli/st/infer.py:47-49]()

## Command Execution Flow

Each CLI command follows the same execution pattern managed by the `BaseExecutor` class.

### Executor Pipeline
The diagram below illustrates the internal logic flow from Natural Language Space (User Command) to Code Entity Space (Executor Methods).

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Entry Point (entry.py)"
    participant Executor as "Task Executor (BaseExecutor)"
    participant Resource as "CommonTaskResource"
    
    User->>CLI: paddlespeech <task> --input <file>
    CLI->>Executor: execute(argv)
    activate Executor
    
    Executor->>Resource: set_task_model(tag)
    Resource-->>Executor: model_path, cfg_path
    
    Executor->>Executor: _init_from_path()
    Note over Executor: Loads self.model using paddle.load()
    
    Executor->>Executor: preprocess(input)
    Note over Executor: Converts input to paddle.Tensor
    
    Executor->>Executor: infer()
    Note over Executor: Executes self.model(self._inputs)
    
    Executor->>Executor: postprocess()
    Note over Executor: Converts self._outputs to text/audio
    
    Executor-->>CLI: return result
    deactivate Executor
    CLI-->>User: Display result (stdout)
```

Sources: [paddlespeech/cli/executor.py:31-97](), [paddlespeech/cli/asr/infer.py:132-176](), [paddlespeech/cli/tts/infer.py:200-240]()

## Available Commands

### Speech Recognition (ASR)
The `asr` command converts audio to text. It supports multiple architectures including Conformer and DeepSpeech2. For details, see [ASR Commands](#2.1).

```bash
# Basic usage
paddlespeech asr --input ./zh.wav
```
Sources: [paddlespeech/cli/asr/infer.py:48-130](), [demos/speech_recognition/README.md:24-52]()

### Text-to-Speech (TTS)
The `tts` command synthesizes speech. It allows selecting acoustic models (e.g., FastSpeech2) and vocoders (e.g., HiFiGAN). For details, see [TTS Commands](#2.2).

```bash
# Basic usage
paddlespeech tts --input "你好，欢迎使用百度飞桨深度学习框架！"
```
Sources: [paddlespeech/cli/tts/infer.py:67-199](), [demos/text_to_speech/README.md:18-92]()

### Other Speech Commands
PaddleSpeech provides specialized commands for various audio and text tasks. For details, see [Other Speech Commands](#2.3).

*   **CLS**: Audio classification using PANNs models [paddlespeech/cli/cls/infer.py:37-84]().
*   **Vector**: Speaker verification and embedding extraction [paddlespeech/cli/vector/infer.py:33-80]().
*   **Text**: Punctuation restoration for ASR results [paddlespeech/cli/text/infer.py:37-91]().
*   **ST**: End-to-end speech translation [paddlespeech/cli/st/infer.py:52-105]().
*   **Whisper**: Integration with OpenAI Whisper models for multilingual transcription [paddlespeech/cli/whisper/infer.py:40-100]().
*   **SSL**: Self-supervised learning feature extraction (Wav2Vec2, HuBERT) [paddlespeech/cli/ssl/infer.py:34-85]().

Sources: [tests/unit/cli/test_cli.sh:5-117]()

## Pretrained Models

The CLI automatically manages model downloads through the `CommonTaskResource` class [paddlespeech/cli/executor.py:39](). Available models are defined in a central registry.

| Task | Example Model Tags | Languages |
| :--- | :--- | :--- |
| **ASR** | `conformer_wenetspeech-zh-16k`, `transformer_librispeech-en-16k` | zh, en, zh_en |
| **TTS** | `fastspeech2_csmsc-zh`, `fastspeech2_ljspeech-en` | zh, en, mix, canton |
| **CLS** | `panns_cnn14-32k`, `panns_cnn10-32k` | N/A |
| **Text** | `ernie_linear_p7_wudao-punc-zh` | zh, en |

Sources: [paddlespeech/resource/pretrained_models.py:41-198](), [docs/source/released_model.md:1-37]()

## Common CLI Patterns

### Batch Processing
The CLI supports batch processing via job files (`.job`, `.scp`, `.txt`) or standard input.
```bash
# Using a job file
paddlespeech asr --input vec.job

# Using stdin pipe
echo -e "1 欢迎光临。\n2 谢谢惠顾。" | paddlespeech tts
```
Sources: [paddlespeech/cli/executor.py:163-176](), [tests/unit/cli/test_cli.sh:87-95]()

### Pipeline Processing
Commands can be chained to form a full speech processing pipeline.
```bash
# ASR followed by Punctuation Restoration
paddlespeech asr --input ./zh.wav | paddlespeech text --task punc
```
Sources: [tests/unit/cli/test_cli.sh:98](), [demos/speech_recognition/README.md:32-34]()

### Performance Stats
Users can inspect performance metrics (RTF, latency) using the `stats` command.
```bash
paddlespeech stats --task asr
```
Sources: [tests/unit/cli/test_cli.sh:101-106](), [paddlespeech/cli/utils.py:215-240]()

---

# Page: ASR Commands

# ASR Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/audio_tagging/README.md](demos/audio_tagging/README.md)
- [demos/audio_tagging/README_cn.md](demos/audio_tagging/README_cn.md)
- [demos/automatic_video_subtitiles/README.md](demos/automatic_video_subtitiles/README.md)
- [demos/automatic_video_subtitiles/README_cn.md](demos/automatic_video_subtitiles/README_cn.md)
- [demos/punctuation_restoration/README.md](demos/punctuation_restoration/README.md)
- [demos/punctuation_restoration/README_cn.md](demos/punctuation_restoration/README_cn.md)
- [demos/speech_recognition/README.md](demos/speech_recognition/README.md)
- [demos/speech_recognition/README_cn.md](demos/speech_recognition/README_cn.md)
- [demos/speech_translation/README.md](demos/speech_translation/README.md)
- [demos/speech_translation/README_cn.md](demos/speech_translation/README_cn.md)
- [demos/text_to_speech/README.md](demos/text_to_speech/README.md)
- [demos/text_to_speech/README_cn.md](demos/text_to_speech/README_cn.md)
- [docs/source/released_model.md](docs/source/released_model.md)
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
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)

</details>



This page documents the Automatic Speech Recognition (ASR) commands available in PaddleSpeech. These commands allow you to transcribe spoken language from audio files to text through both a command-line interface and a Python API.

For information about Speech Translation (ST), see [Speech Translation](#5).

## Overview

The ASR command provides speech recognition functionality through the `ASRExecutor` class defined in [paddlespeech/cli/asr/infer.py:44-52](). The executor implements the `BaseExecutor` interface and orchestrates:
1. Model initialization via `_init_from_path()` [paddlespeech/cli/asr/infer.py:132-233]()
2. Audio preprocessing via `preprocess()` [paddlespeech/cli/asr/infer.py:235-287]()
3. Model inference via `infer()` [paddlespeech/cli/asr/infer.py:289-330]()
4. Result postprocessing via `postprocess()` [paddlespeech/cli/asr/infer.py:331-335]()

Supported model architectures include DeepSpeech2, Conformer (U2 family), and Transformer models from [paddlespeech/resource/pretrained_models.py:173-426](). Languages supported are Chinese (`zh`), English (`en`), and Chinese-English code-switching (`zh_en`).

Sources: [paddlespeech/cli/asr/infer.py:44-52](), [paddlespeech/cli/executor.py:31-98]()

## ASR Command Line Interface

### Basic Usage

```bash
paddlespeech asr --input audio_file.wav
```

This command uses the default Chinese ASR model (`conformer_u2pp_online_wenetspeech`) to transcribe the specified audio file.

### Command Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--input` | str | Required | Audio file path to recognize |
| `--model` | str | `conformer_u2pp_online_wenetspeech` | Model type extracted from `task_resource.pretrained_models.keys()` |
| `--lang` | str | `zh` | Model language: `zh`, `en`, `zh_en` |
| `--codeswitch` | bool | `False` | Enable Chinese-English code-switching (requires `lang='zh_en'`) |
| `--sample_rate` | int | `16000` | Audio sample rate: `8000` or `16000` Hz |
| `--config` | str | `None` | Path to model config YAML. Uses pretrained config if `None` |
| `--decode_method` | str | `attention_rescoring` | Decoding: `ctc_greedy_search`, `ctc_prefix_beam_search`, `attention`, `attention_rescoring` |
| `--num_decoding_left_chunks` | int | `-1` | Streaming left context chunks. `-1` for full context, `>=0` for limited |
| `--ckpt_path` | str | `None` | Model checkpoint file (`.pdparams`). Downloads pretrained if `None` |
| `--yes`, `-y` | bool | `False` | Auto-accept audio resampling without prompt |
| `--rtf` | bool | `False` | Display Real-Time Factor (audio_duration/processing_time) |
| `--device` | str | `paddle.get_device()` | Execution device: `cpu`, `gpu:0`, etc. |
| `-v`, `--verbose` | bool | `False` | Enable verbose logging |
| `-d`, `--job_dump_result` | bool | `False` | Save results to `.job.done` file for batch processing |

Sources: [paddlespeech/cli/asr/infer.py:48-131]()

### Examples

```bash
# Chinese recognition with default model
paddlespeech asr --input ./zh.wav

# English recognition
paddlespeech asr --model transformer_librispeech --lang en --input ./en.wav

# Code-switching (Chinese-English mixed)
paddlespeech asr --model conformer_talcs --lang zh_en --codeswitch True --input ./ch_zh_mix.wav

# Online streaming model with controlled left context
paddlespeech asr --model conformer_online_wenetspeech --num_decoding_left_chunks 3 --input ./zh.wav

# Different model architectures
paddlespeech asr --model conformer_aishell --input ./zh.wav
paddlespeech asr --model deepspeech2online_wenetspeech --input ./zh.wav
paddlespeech asr --model conformer_u2pp_online_wenetspeech --input ./zh.wav

# Show performance metrics
paddlespeech asr --input ./zh.wav --rtf -v

# Pipe to punctuation restoration
paddlespeech asr --input ./zh.wav | paddlespeech text --task punc

# Batch processing from job file
echo -e "id1 audio1.wav\nid2 audio2.wav" > asr.job
paddlespeech asr --input asr.job -d  # Results saved to asr.job.done
```

Sources: [tests/unit/cli/test_cli.sh:17-46](), [demos/speech_recognition/README.md:24-34]()

## Python API

### Basic Usage

```python
import paddle
from paddlespeech.cli.asr import ASRExecutor

asr_executor = ASRExecutor()
text = asr_executor(
    audio_file='./zh.wav',
    model='conformer_wenetspeech',
    lang='zh',
    sample_rate=16000,
    device=paddle.get_device())
print('ASR Result:', text)
```

### Full API Parameters

```python
text = asr_executor(
    audio_file='./audio_file.wav',  # Audio file path
    model='model_name',             # ASR model to use
    lang='language',                # Model language (zh, en, zh_en)
    codeswitch=False,               # Whether to use code-switching
    sample_rate=16000,              # Audio sample rate
    config=None,                    # Config file path (None for default)
    ckpt_path=None,                 # Checkpoint path (None for pretrained)
    decode_method='attention_rescoring',  # Decoding method
    num_decoding_left_chunks=-1,    # For streaming models
    force_yes=False,                # Accept all requests
    rtf=False,                      # Show Real-time Factor
    device=paddle.get_device())     # Execution device
```

Sources: [paddlespeech/cli/asr/infer.py:483-496](), [demos/speech_recognition/README.md:61-76]()

## Available Pretrained Models

Models are defined in `asr_dynamic_pretrained_models` dictionary [paddlespeech/resource/pretrained_models.py:173-426](). Each model tag follows format: `{model_name}[_{dataset}][-lang][-sample_rate]`.

### Conformer (U2 Architecture) Models

| Model Tag | Language | Dataset | SR | Type | CER | Architecture |
|-----------|----------|---------|----|----|-----|--------------|
| `conformer_wenetspeech` | zh | WenetSpeech | 16k | Offline | 0.152 (test_net) | Conformer Encoder + Transformer Decoder |
| `conformer_online_wenetspeech` | zh | WenetSpeech | 16k | Streaming | 0.11 (test_net) | Chunk Conformer |
| `conformer_u2pp_online_wenetspeech` | zh | WenetSpeech | 16k | Streaming | 0.047 (aishell test) | U2++ BiTransformer Decoder |
| `conformer_online_multicn` | zh | Multi-CN | 16k | Streaming | - | Multiple Chinese datasets |
| `conformer_aishell` | zh | AISHELL-1 | 16k | Offline | 0.0460 | 151h training data |
| `conformer_online_aishell` | zh | AISHELL-1 | 16k | Streaming | 0.0520 | Chunk Conformer |
| `conformer_talcs` | zh_en | TALCS | 16k | Streaming | WER 0.0844 | Code-switching support |

### DeepSpeech2 Models

| Model Tag | Language | Dataset | SR | Type | CER/WER | Architecture |
|-----------|----------|---------|----|----|---------|--------------|
| `deepspeech2online_wenetspeech` | zh | WenetSpeech | 16k | Streaming | 0.152 | 2 Conv + 5 LSTM |
| `deepspeech2offline_aishell` | zh | AISHELL-1 | 16k | Offline | 0.0554 | 2 Conv + 5 BiLSTM |
| `deepspeech2online_aishell` | zh | AISHELL-1 | 16k | Streaming | 0.0666 | 2 Conv + 5 LSTM |
| `deepspeech2offline_librispeech` | en | LibriSpeech | 16k | Offline | WER 0.0467 | 960h training data |

### Transformer Models

| Model Tag | Language | Dataset | SR | Type | WER | Architecture |
|-----------|----------|---------|----|----|-----|--------------|
| `transformer_librispeech` | en | LibriSpeech | 16k | Offline | 0.0381 | Transformer Encoder + Decoder |

Model URLs and checksums are in [paddlespeech/resource/pretrained_models.py:173-426](). Accuracy and hours of speech data are documented in [docs/source/released_model.md:8-22]().

Sources: [paddlespeech/resource/pretrained_models.py:173-426](), [docs/source/released_model.md:8-22]()

## ASRExecutor Architecture

### ASRExecutor Class Hierarchy

```mermaid
graph TD
    BaseExecutor["BaseExecutor<br/>[cli/executor.py:31]"]
    ASRExecutor["ASRExecutor<br/>[cli/asr/infer.py:45]"]
    
    BaseExecutor --> ASRExecutor
    
    subgraph "Abstract Methods (BaseExecutor)"
        BE_init["_init_from_path()"]
        BE_pre["preprocess()"]
        BE_infer["infer()"]
        BE_post["postprocess()"]
        BE_exec["execute()"]
        BE_call["__call__()"]
    end
    
    subgraph "ASRExecutor Implementation"
        AE_init["_init_from_path()<br/>[lines 132-233]"]
        AE_pre["preprocess()<br/>[lines 235-287]"]
        AE_infer["infer()<br/>[lines 289-330]"]
        AE_post["postprocess()<br/>[lines 331-335]"]
        AE_exec["execute()<br/>[lines 429-481]"]
        AE_call["__call__()<br/>[lines 483-520]"]
        AE_check["_check()<br/>[lines 358-427]"]
    end
    
    subgraph "Helper Methods"
        pcm16to32["_pcm16to32()<br/>[lines 344-349]"]
        pcm32to16["_pcm32to16()<br/>[lines 351-356]"]
        download_lm["download_lm()<br/>[lines 337-342]"]
    end
    
    ASRExecutor --> AE_init
    ASRExecutor --> AE_pre
    ASRExecutor --> AE_infer
    ASRExecutor --> AE_post
    ASRExecutor --> AE_exec
    ASRExecutor --> AE_call
    ASRExecutor --> AE_check
    ASRExecutor --> pcm16to32
    ASRExecutor --> pcm32to16
    ASRExecutor --> download_lm
```

### ASR Processing Pipeline

```mermaid
graph LR
    subgraph "Entry Points"
        CLI["CLI Command<br/>execute(argv)"]
        API["Python API<br/>__call__(...)"]
    end
    
    subgraph "Initialization Phase"
        Init["_init_from_path()<br/>- task_resource.set_task_model()<br/>- Load config (CfgNode)<br/>- TextFeaturizer<br/>- Load model weights"]
    end
    
    subgraph "Validation Phase"
        Check["_check()<br/>- soundfile.read()<br/>- Verify sample rate<br/>- Check duration < max_len<br/>- Prompt user if resample needed"]
    end
    
    subgraph "Preprocessing Phase"
        Pre["preprocess()<br/>- Load audio with soundfile<br/>- Convert to mono if needed<br/>- Resample via librosa<br/>- Transformation (FBank)<br/>- Convert to paddle.Tensor"]
    end
    
    subgraph "Inference Phase"
        Inf["infer()<br/>- self.model.decode()<br/>- Apply decode_method<br/>- CTC/Attention decoding<br/>- text_feature for vocab"]
    end
    
    subgraph "Output Phase"
        Post["postprocess()<br/>- Return string result"]
    end
    
    CLI --> Init
    API --> Init
    Init --> Check
    Check --> Pre
    Pre --> Inf
    Inf --> Post
    Post --> Result["Recognized Text"]
```

Sources: [paddlespeech/cli/asr/infer.py:44-520](), [paddlespeech/cli/executor.py:31-98]()

### ASR Model Selection Diagram

```mermaid
graph TD
    subgraph "ASR Models"
        root["ASR Models"]
        
        root --> Conformer["Conformer Models"]
        root --> DeepSpeech2["DeepSpeech2 Models"]
        root --> Transformer["Transformer Models"]
        
        Conformer --> C1["conformer_wenetspeech"]
        Conformer --> C2["conformer_online_wenetspeech"]
        Conformer --> C3["conformer_u2pp_online_wenetspeech"]
        Conformer --> C4["conformer_online_multicn"]
        Conformer --> C5["conformer_aishell"]
        Conformer --> C6["conformer_online_aishell"]
        Conformer --> C7["conformer_talcs"]
        
        DeepSpeech2 --> D1["deepspeech2online_wenetspeech"]
        DeepSpeech2 --> D2["deepspeech2offline_aishell"]
        DeepSpeech2 --> D3["deepspeech2online_aishell"]
        DeepSpeech2 --> D4["deepspeech2offline_librispeech"]
        
        Transformer --> T1["transformer_librispeech"]
    end
    
    subgraph "Decoding Methods"
        Decode["Decoding Methods"]
        
        Decode --> M1["ctc_greedy_search"]
        Decode --> M2["ctc_prefix_beam_search"]
        Decode --> M3["attention"]
        Decode --> M4["attention_rescoring"]
    end
    
    subgraph "Languages"
        L1["Chinese (zh)"]
        L2["English (en)"]
        L3["Chinese-English (zh_en)"]
    end
    
    C1 --> L1
    C2 --> L1
    C3 --> L1
    C4 --> L1
    C5 --> L1
    C6 --> L1
    C7 --> L3
    
    D1 --> L1
    D2 --> L1
    D3 --> L1
    D4 --> L2
    
    T1 --> L2
```

Sources: [paddlespeech/resource/pretrained_models.py:173-410](), [paddlespeech/cli/asr/infer.py:83-91]()

## Implementation Details

### Initialization: `_init_from_path()`

Model loading process [paddlespeech/cli/asr/infer.py:132-233]():

1. **Model Tag Construction**: Combines `model_type`, `lang`, `sample_rate` into tag like `conformer_wenetspeech-zh-16k` [paddlespeech/cli/asr/infer.py:152-158]().
2. **Resource Setup**: `task_resource.set_task_model(tag)` resolves to download URL and paths [paddlespeech/cli/asr/infer.py:159]().
3. **Config Loading**: `CfgNode` parses YAML from `cfg_path` [paddlespeech/cli/asr/infer.py:178-179]().
4. **Text Featurizer**: `TextFeaturizer` initialized with vocab and optional SentencePiece model [paddlespeech/cli/asr/infer.py:185-187]().
5. **Model Instantiation**: `model_class.from_config(model_conf)` creates model instance [paddlespeech/cli/asr/infer.py:207]().
6. **Weight Loading**: `paddle.load(ckpt_path)` and `model.set_state_dict(model_dict)` [paddlespeech/cli/asr/infer.py:213-215]().

### Audio Preprocessing: `preprocess()`

Audio pipeline [paddlespeech/cli/asr/infer.py:235-287]():

```python
# 1. Load audio with soundfile
audio, audio_sample_rate = soundfile.read(audio_file, dtype="int16", always_2d=True)

# 2. Convert to mono and resample if needed
if self.change_format:
    audio = audio.mean(axis=1, dtype=np.int16)  # Stereo to mono
    audio = self._pcm16to32(audio)              # int16 to float32
    audio = librosa.resample(audio, orig_sr=audio_sample_rate, target_sr=self.sample_rate)
    audio = self._pcm32to16(audio)              # float32 back to int16

# 3. Feature extraction via Transformation
preprocessing = Transformation(preprocess_conf)
audio = preprocessing(audio, **preprocess_args)  # Outputs FBank features

# 4. Convert to paddle.Tensor
audio = paddle.to_tensor(audio, dtype='float32').unsqueeze(axis=0)
audio_len = paddle.to_tensor(audio.shape[0]).unsqueeze(axis=0)
```

The `Transformation` class [paddlespeech/audio/transform/transformation.py]() applies feature extraction defined in `preprocess_config` (typically FBank with 80 bins).

### Model Inference: `infer()`

Inference dispatch [paddlespeech/cli/asr/infer.py:289-330]():

**For DeepSpeech2** [paddlespeech/cli/asr/infer.py:298-308]():
```python
self.model.decoder.init_decoder(
    batch_size, vocab_list, decoding_method, 
    lang_model_path, alpha, beta, beam_size, ...)
result_transcripts = self.model.decode(audio, audio_len)
self.model.decoder.del_decoder()
```

**For Conformer/Transformer** [paddlespeech/cli/asr/infer.py:310-327]():
```python
result_transcripts = self.model.decode(
    audio, audio_len,
    text_feature=self.text_feature,
    decoding_method=cfg.decoding_method,
    beam_size=cfg.beam_size,
    ctc_weight=cfg.ctc_weight,
    decoding_chunk_size=cfg.decoding_chunk_size,
    num_decoding_left_chunks=cfg.num_decoding_left_chunks,
    simulate_streaming=cfg.simulate_streaming)
```

The `model.decode()` method returns a list of transcripts. Result is extracted from `result_transcripts[0][0]` for U2 models or `result_transcripts[0]` for DS2 [paddlespeech/cli/asr/infer.py:326-330]().

### Decoding Methods

Available in `decode_method` parameter [paddlespeech/cli/asr/infer.py:84-91]():

- **`ctc_greedy_search`**: Fastest, greedy CTC decoding.
- **`ctc_prefix_beam_search`**: Beam search over CTC prefix.
- **`attention`**: Pure attention decoder.
- **`attention_rescoring`**: CTC beam search + attention rescoring (default, best accuracy).

Sources: [paddlespeech/cli/asr/infer.py:132-330](), [paddlespeech/audio/transform/transformation.py]()

## Usage Guidelines

### Audio Format Requirements

- **Sample Rate**: 16kHz or 8kHz (must match model sample rate).
- **Format**: WAV (`.wav`) files, 16-bit PCM.
- **Channels**: Mono preferred; stereo is auto-converted via `audio.mean(axis=1)` [paddlespeech/cli/asr/infer.py:258]().
- **Duration Limit**: Configured via `max_len` (default 50 seconds) [paddlespeech/cli/asr/infer.py:146]().

Auto-resampling is available but requires user confirmation unless the `--yes` flag is set [paddlespeech/cli/asr/infer.py:401-420]().

### Model Selection Strategy

| Use Case | Recommended Model | Reason |
|----------|-------------------|--------|
| Chinese, best accuracy | `conformer_u2pp_online_wenetspeech` | U2++ architecture, 10K hours training |
| Chinese, lower latency | `conformer_online_aishell` | Smaller dataset, faster inference |
| English | `transformer_librispeech` | 960h LibriSpeech training |
| Code-switching | `conformer_talcs` | TALCS dataset with mixed Chinese-English |
| Offline batch | `conformer_wenetspeech` | Non-streaming, full context |
| Low-resource | `deepspeech2online_aishell` | Simpler architecture |

### Decoding Method Selection

| Method | Speed | Accuracy | Use Case |
|--------|-------|----------|----------|
| `ctc_greedy_search` | Fastest | Lowest | Real-time preview |
| `ctc_prefix_beam_search` | Fast | Medium | Balanced streaming |
| `attention` | Medium | High | Offline transcription |
| `attention_rescoring` | Slowest | Highest | Best quality needed |

Default is `attention_rescoring` [paddlespeech/cli/asr/infer.py:86](). For U2 models, this uses CTC prefix beam search followed by attention rescoring.

### Streaming Configuration

For online models, `num_decoding_left_chunks` controls the latency-accuracy tradeoff [paddlespeech/cli/asr/infer.py:93-97]():

- `-1`: Full context (non-streaming mode, best accuracy).
- `>=0`: Limited left context chunks (streaming mode, lower latency).
- Recommended: `3-5` chunks for good balance.

Sources: [paddlespeech/cli/asr/infer.py:86-97, 146, 258, 401-420](), [demos/speech_recognition/README.md:42-51]()

## Performance and Batch Processing

### Real-Time Factor (RTF)

Use the `--rtf` flag to measure performance [paddlespeech/cli/asr/infer.py:112-115]():

```bash
paddlespeech asr --input audio.wav --rtf
```

RTF calculation is performed by the stats wrapper [paddlespeech/cli/utils.py:224-238]():
```
RTF = processing_time / audio_duration
```
Values < 1.0 indicate faster-than-realtime processing.

### Duration Limits

Maximum audio duration is dynamically calculated based on model architecture [paddlespeech/cli/asr/infer.py:220-233]():

```python
# For U2-like models
subsample_rate = model.subsampling_rate()
frame_shift_ms = config.preprocess_config.process[0]['n_shift'] / config.sample_rate
max_len = frame_shift_ms * model.encoder.embed.pos_enc.max_len * subsample_rate
```

Typically 50 seconds for Conformer models. Exceeding this returns an error code 255 in testing [tests/unit/cli/test_cli.sh:36-42]().

### Batch Processing

Process multiple files using job format [paddlespeech/cli/executor.py:110-130]():

```bash
# Create job file (format: id filepath)
echo -e "utterance1 /path/to/audio1.wav\nutterance2 /path/to/audio2.wav" > asr.job

# Process batch
paddlespeech asr --input asr.job -d

# Results saved to asr.job.done
```

Job files can have `.job`, `.txt`, or `.scp` extension. Results maintain ID mapping [paddlespeech/cli/executor.py:163-176]().

### Device Selection

Specify execution device [paddlespeech/cli/asr/infer.py:117-120]():

```bash
# CPU
paddlespeech asr --input audio.wav --device cpu

# GPU
paddlespeech asr --input audio.wav --device gpu:0
```

Default uses `paddle.get_device()` which auto-selects available GPU or falls back to CPU.

Sources: [paddlespeech/cli/asr/infer.py:112-120, 220-233](), [paddlespeech/cli/executor.py:110-176](), [paddlespeech/cli/utils.py:224-238](), [tests/unit/cli/test_cli.sh:36-46]()

## Integration with Other Components

ASR commands can be integrated with other PaddleSpeech components for more complex workflows:

```bash
# ASR + Punctuation Restoration
paddlespeech asr --input ./zh.wav | paddlespeech text --task punc

# Processing multiple files
echo -e "file1 audio1.wav\nfile2 audio2.wav" > asr.job
paddlespeech asr --input asr.job
```

Sources: [tests/unit/cli/test_cli.sh:98-99]()

---

# Page: TTS Commands

# TTS Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/audio_tagging/README.md](demos/audio_tagging/README.md)
- [demos/audio_tagging/README_cn.md](demos/audio_tagging/README_cn.md)
- [demos/automatic_video_subtitiles/README.md](demos/automatic_video_subtitiles/README.md)
- [demos/automatic_video_subtitiles/README_cn.md](demos/automatic_video_subtitiles/README_cn.md)
- [demos/punctuation_restoration/README.md](demos/punctuation_restoration/README.md)
- [demos/punctuation_restoration/README_cn.md](demos/punctuation_restoration/README_cn.md)
- [demos/speech_recognition/README.md](demos/speech_recognition/README.md)
- [demos/speech_recognition/README_cn.md](demos/speech_recognition/README_cn.md)
- [demos/speech_translation/README.md](demos/speech_translation/README.md)
- [demos/speech_translation/README_cn.md](demos/speech_translation/README_cn.md)
- [demos/text_to_speech/README.md](demos/text_to_speech/README.md)
- [demos/text_to_speech/README_cn.md](demos/text_to_speech/README_cn.md)
- [docs/source/released_model.md](docs/source/released_model.md)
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
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)

</details>



This document explains the Text-to-Speech (TTS) command-line interface provided by PaddleSpeech. The TTS commands allow you to synthesize speech from text inputs using various acoustic models and vocoders, supporting multiple languages, multi-speaker synthesis, and different inference acceleration options.

For information about the TTS models and architecture, see [Text-to-Speech (TTS)]().

## Overview of TTS Command-Line Interface

The PaddleSpeech TTS command-line interface enables users to convert text into natural-sounding speech using state-of-the-art neural models. The basic command structure is:

```bash
paddlespeech tts --input "text to synthesize" [other options]
```

The command processes text through a pipeline consisting of three main components:

```mermaid
flowchart LR
    subgraph "TTS Pipeline"
        A["Text Frontend"] --> B["Acoustic Model"]
        B --> C["Vocoder"]
        C --> D["Audio Output"]
    end
    
    subgraph "Input/Output"
        Text["Input Text"] --> A
        D --> Waveform["Output WAV File"]
    end
```

Sources: [paddlespeech/cli/tts/infer.py:460-507](), [demos/text_to_speech/README.md:19-23]().

## Basic Usage

### Simple Chinese TTS

The default configuration uses the FastSpeech2 acoustic model and HiFiGAN vocoder for Chinese:

```bash
paddlespeech tts --input "你好，欢迎使用百度飞桨深度学习框架！" --output output.wav
```

### English TTS

For English synthesis:

```bash
paddlespeech tts --am fastspeech2_ljspeech --voc pwgan_ljspeech --lang en \
                 --input "Hello, welcome to PaddleSpeech." --output output_en.wav
```

### Batch Processing

Process multiple texts at once via standard input:

```bash
echo -e "1 欢迎光临。\n2 谢谢惠顾。" | paddlespeech tts
```

Sources: [tests/unit/cli/test_cli.sh:49-50](), [demos/text_to_speech/README.md:21-28]().

## Command-Line Arguments

The `TTSExecutor` class handles the parsing and execution of these parameters:

| Argument | Description | Default Value | Possible Values |
|----------|-------------|---------------|-----------------|
| `--input` | Input text to synthesize | `None` | Any text string |
| `--am` | Acoustic model type | `fastspeech2_csmsc` | `speedyspeech_csmsc`, `fastspeech2_aishell3`, etc. |
| `--voc` | Vocoder type | `hifigan_csmsc` | `pwgan_csmsc`, `mb_melgan_csmsc`, etc. |
| `--lang` | Language | `zh` | `zh`, `en`, `mix`, `canton` |
| `--spk_id` | Speaker ID for multi-speaker models | `0` | Integer ID |
| `--output` | Output audio filepath | `output.wav` | Path string |
| `--use_onnx` | Use ONNX runtime for inference | `False` | `True`, `False` |
| `--device` | Device for inference | `paddle.get_device()` | `cpu`, `gpu`, `npu:0` |

Sources: [paddlespeech/cli/tts/infer.py:67-118](), [paddlespeech/cli/tts/infer.py:165-178](), [paddlespeech/cli/tts/infer.py:190-194]().

## TTS System Architecture

The TTS system in PaddleSpeech follows a modular architecture where the `TTSExecutor` coordinates specialized frontend, acoustic model (AM), and vocoder entities.

```mermaid
flowchart TD
    subgraph "Natural Language Space (User Input)"
        InputText["--input 'Text'"]
        AMParam["--am 'fastspeech2_csmsc'"]
        VocParam["--voc 'hifigan_csmsc'"]
    end

    subgraph "Code Entity Space (paddlespeech.cli.tts.infer)"
        Executor["TTSExecutor (BaseExecutor)"]
        Res["CommonTaskResource"]
        AMInfer["get_am_inference()"]
        VocInfer["get_voc_inference()"]
        Front["get_frontend()"]
    end

    InputText --> Executor
    AMParam --> Res
    VocParam --> Res
    Executor --> Front
    Executor --> AMInfer
    Executor --> VocInfer
    
    subgraph "Inference Engines"
        AM_Obj["AM Model Object"]
        Voc_Obj["Vocoder Model Object"]
        Sess["ONNX Runtime Session (get_sess)"]
    end
    
    AMInfer --> AM_Obj
    VocInfer --> Voc_Obj
    Executor -- "if use_onnx" --> Sess
```

Sources: [paddlespeech/cli/tts/infer.py:64-118](), [paddlespeech/cli/tts/infer.py:32-36](), [paddlespeech/cli/executor.py:31-39]().

## Supported Models

### Acoustic Models (AM)

Acoustic models generate mel-spectrograms from phonetic features.

| Model Name | Dataset | Lang | Multi-Speaker |
|------------|---------|------|---------------|
| `fastspeech2_csmsc` | CSMSC | zh | No |
| `fastspeech2_aishell3`| AISHELL-3 | zh | Yes |
| `fastspeech2_ljspeech`| LJSpeech | en | No |
| `fastspeech2_vctk` | VCTK | en | Yes |
| `fastspeech2_mix` | Mixed | mix | Yes |
| `fastspeech2_canton` | Cantonese | canton | Yes |
| `speedyspeech_csmsc` | CSMSC | zh | No |
| `tacotron2_csmsc` | CSMSC | zh | No |

### Vocoders (VOC)

Vocoders synthesize high-fidelity audio from mel-spectrograms.

| Model Name | Dataset | Description |
|------------|---------|-------------|
| `hifigan_csmsc` | CSMSC | High-fidelity GAN-based |
| `pwgan_csmsc` | CSMSC | Parallel WaveGAN |
| `mb_melgan_csmsc` | CSMSC | Multi-band MelGAN (Fast) |
| `style_melgan_csmsc`| CSMSC | Style MelGAN |
| `wavernn_csmsc` | CSMSC | Autoregressive WaveRNN |

Sources: [paddlespeech/cli/tts/infer.py:72-88](), [paddlespeech/cli/tts/infer.py:126-144](), [docs/source/released_model.md:57-89]().

## Technical Pipeline Implementation

The execution flow within `TTSExecutor` maps CLI arguments to specific code functions for processing.

```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant E as TTSExecutor
    participant F as Frontend (get_frontend)
    participant AM as AM (get_am_inference)
    participant V as Vocoder (get_voc_inference)

    U->>E: execute(argv)
    E->>E: _init_from_path()
    E->>F: run_frontend(input_text)
    F-->>E: phones, tones
    E->>AM: am_inference(phones, tones, spk_id)
    AM-->>E: mel_spectrogram
    E->>V: voc_inference(mel_spectrogram)
    V-->>E: audio_waveform
    E->>U: save_to_file(output.wav)
```

Sources: [paddlespeech/cli/tts/infer.py:456-506](), [paddlespeech/cli/tts/infer.py:33-37]().

## Language and Speaker Selection

### Multi-Speaker Support
For multi-speaker models like `fastspeech2_aishell3` or `fastspeech2_vctk`, use the `--spk_id` argument to select a specific voice:
```bash
paddlespeech tts --am fastspeech2_aishell3 --voc pwgan_aishell3 --input "你好" --spk_id 5
```

### Mixed Chinese-English (Mix)
The `mix` language option allows synthesizing text containing both Chinese and English:
```bash
paddlespeech tts --am fastspeech2_mix --voc hifigan_csmsc --lang mix --input "Hello 欢迎使用 PaddleSpeech" --spk_id 174
```
*   **Speaker 174**: CSMSC-based voice.
*   **Speaker 175**: LJSpeech-based voice.

Sources: [demos/text_to_speech/README.md:36-37](), [demos/text_to_speech/README.md:52-56](), [tests/unit/cli/test_cli.sh:71-75]().

## ONNX Runtime Acceleration

PaddleSpeech provides optimized inference via ONNX. To enable it, set `--use_onnx True`.

**Supported ONNX Model Set:**
The following models are included in `ONNX_SUPPORT_SET`:
*   **AM**: `speedyspeech_csmsc`, `fastspeech2_csmsc`, `fastspeech2_ljspeech`, `fastspeech2_aishell3`, `fastspeech2_vctk`, `fastspeech2_male`, `fastspeech2_mix`, `fastspeech2_canton`.
*   **Vocoder**: `pwgan_csmsc`, `pwgan_vctk`, `hifigan_csmsc`, `mb_melgan_csmsc`, etc.

```bash
paddlespeech tts --input "你好" --use_onnx True
```

Sources: [paddlespeech/cli/tts/infer.py:41-61](), [paddlespeech/cli/tts/infer.py:190-193](), [demos/text_to_speech/README.md:72-74]().

## Python API Usage

The CLI functionality is also accessible via the `TTSExecutor` Python class for programmatic integration.

```python
import paddle
from paddlespeech.cli.tts import TTSExecutor

tts = TTSExecutor()
tts(
    text="你好，欢迎使用百度飞桨深度 learning 框架！",
    am="fastspeech2_mix",
    voc="hifigan_csmsc",
    lang="mix",
    spk_id=174,
    output="output.wav",
    device=paddle.get_device()
)
```

Sources: [paddlespeech/cli/tts/infer.py:40](), [demos/text_to_speech/README.md:171-184]().

---

# Page: Other Speech Commands

# Other Speech Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/custom_streaming_asr/setup_docker.sh](demos/custom_streaming_asr/setup_docker.sh)
- [demos/keyword_spotting/run.sh](demos/keyword_spotting/run.sh)
- [demos/speaker_verification/README.md](demos/speaker_verification/README.md)
- [demos/speaker_verification/README_cn.md](demos/speaker_verification/README_cn.md)
- [demos/speaker_verification/run.sh](demos/speaker_verification/run.sh)
- [demos/speech_server/asr_client.sh](demos/speech_server/asr_client.sh)
- [demos/speech_server/cls_client.sh](demos/speech_server/cls_client.sh)
- [demos/speech_server/server.sh](demos/speech_server/server.sh)
- [demos/speech_server/sid_client.sh](demos/speech_server/sid_client.sh)
- [demos/speech_server/text_client.sh](demos/speech_server/text_client.sh)
- [demos/speech_server/tts_client.sh](demos/speech_server/tts_client.sh)
- [demos/speech_ssl/README.md](demos/speech_ssl/README.md)
- [demos/speech_ssl/README_cn.md](demos/speech_ssl/README_cn.md)
- [demos/streaming_asr_server/local/punc_server.py](demos/streaming_asr_server/local/punc_server.py)
- [demos/whisper/README.md](demos/whisper/README.md)
- [demos/whisper/README_cn.md](demos/whisper/README_cn.md)
- [demos/whisper/run.sh](demos/whisper/run.sh)
- [docs/source/released_model.md](docs/source/released_model.md)
- [examples/librispeech/asr5/README.md](examples/librispeech/asr5/README.md)
- [examples/librispeech/asr5/RESULTS.md](examples/librispeech/asr5/RESULTS.md)
- [examples/librispeech/asr5/local/test.sh](examples/librispeech/asr5/local/test.sh)
- [examples/librispeech/asr5/run.sh](examples/librispeech/asr5/run.sh)
- [examples/voxceleb/sv0/RESULT.md](examples/voxceleb/sv0/RESULT.md)
- [paddlespeech/cli/__init__.py](paddlespeech/cli/__init__.py)
- [paddlespeech/cli/asr/infer.py](paddlespeech/cli/asr/infer.py)
- [paddlespeech/cli/base_commands.py](paddlespeech/cli/base_commands.py)
- [paddlespeech/cli/cls/infer.py](paddlespeech/cli/cls/infer.py)
- [paddlespeech/cli/entry.py](paddlespeech/cli/entry.py)
- [paddlespeech/cli/executor.py](paddlespeech/cli/executor.py)
- [paddlespeech/cli/kws/infer.py](paddlespeech/cli/kws/infer.py)
- [paddlespeech/cli/ssl/infer.py](paddlespeech/cli/ssl/infer.py)
- [paddlespeech/cli/st/infer.py](paddlespeech/cli/st/infer.py)
- [paddlespeech/cli/text/infer.py](paddlespeech/cli/text/infer.py)
- [paddlespeech/cli/tts/infer.py](paddlespeech/cli/tts/infer.py)
- [paddlespeech/cli/utils.py](paddlespeech/cli/utils.py)
- [paddlespeech/cli/vector/infer.py](paddlespeech/cli/vector/infer.py)
- [paddlespeech/cli/whisper/__init__.py](paddlespeech/cli/whisper/__init__.py)
- [paddlespeech/cli/whisper/infer.py](paddlespeech/cli/whisper/infer.py)
- [paddlespeech/resource/model_alias.py](paddlespeech/resource/model_alias.py)
- [paddlespeech/resource/pretrained_models.py](paddlespeech/resource/pretrained_models.py)
- [paddlespeech/s2t/exps/wavlm/bin/test.py](paddlespeech/s2t/exps/wavlm/bin/test.py)
- [paddlespeech/s2t/exps/wavlm/bin/test_wav.py](paddlespeech/s2t/exps/wavlm/bin/test_wav.py)
- [paddlespeech/s2t/exps/wavlm/bin/train.py](paddlespeech/s2t/exps/wavlm/bin/train.py)
- [paddlespeech/s2t/exps/whisper/test_wav.py](paddlespeech/s2t/exps/whisper/test_wav.py)
- [paddlespeech/s2t/models/wav2vec2/modules/normalization.py](paddlespeech/s2t/models/wav2vec2/modules/normalization.py)
- [paddlespeech/s2t/models/wavlm/__init__.py](paddlespeech/s2t/models/wavlm/__init__.py)
- [paddlespeech/s2t/models/whisper/__init__.py](paddlespeech/s2t/models/whisper/__init__.py)
- [paddlespeech/s2t/models/whisper/tokenizer.py](paddlespeech/s2t/models/whisper/tokenizer.py)
- [paddlespeech/s2t/models/whisper/utils.py](paddlespeech/s2t/models/whisper/utils.py)
- [paddlespeech/s2t/models/whisper/whisper.py](paddlespeech/s2t/models/whisper/whisper.py)
- [paddlespeech/vector/models/ecapa_tdnn.py](paddlespeech/vector/models/ecapa_tdnn.py)
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)

</details>



This page documents CLI commands for speech-related tasks in PaddleSpeech outside of the core ASR (Speech-to-Text) and TTS (Text-to-Speech) functionalities. These include commands for audio classification, speech translation, speaker verification, text processing (punctuation restoration), and self-supervised learning features.

## Overview of Other Speech Commands

PaddleSpeech provides several CLI commands beyond ASR and TTS to handle various speech AI tasks. This diagram shows the relationship between these commands and their core functionalities:

```mermaid
graph LR
    subgraph "Command Line Interface"
        CLS["paddlespeech cls"]
        ST["paddlespeech st"]
        VECTOR["paddlespeech vector"]
        TEXT["paddlespeech text"]
        SSL["paddlespeech ssl"]
        WHISPER["paddlespeech whisper"]
    end
    
    subgraph "Core Functionalities"
        AudioTag["Audio Classification/Tagging"]
        SpeechTrans["Speech Translation"]
        SpkVer["Speaker Verification"]
        SpkEmb["Speaker Embedding"]
        TextProc["Text Processing"]
        SelfSuper["Self-Supervised Learning"]
        WhisperMod["Whisper Transcription/Translation"]
    end
    
    CLS --> AudioTag
    ST --> SpeechTrans
    VECTOR -- "task=spk" --> SpkVer
    VECTOR -- "task=score" --> SpkVer
    VECTOR --> SpkEmb
    TEXT -- "task=punc" --> TextProc
    SSL --> SelfSuper
    WHISPER --> WhisperMod
```

Sources: [paddlespeech/cli/cls/infer.py:34-38](), [paddlespeech/cli/st/infer.py:47-53](), [paddlespeech/cli/vector/infer.py:36-40](), [paddlespeech/cli/text/infer.py:34-38](), [tests/unit/cli/test_cli.sh:5-15]()

## Audio Classification Command (`cls`)

The Audio Classification command allows you to identify sounds and music in audio files using pre-trained models from the PANNs (Large-Scale Pretrained Audio Neural Networks) family.

### Usage

```bash
paddlespeech cls --input AUDIO_FILE [options]
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--input` | Audio file to classify (required) | None |
| `--model` | Model type for classification (panns_cnn14, panns_cnn10, panns_cnn6) | panns_cnn14 |
| `--topk` | Number of top classification results to show | 1 |
| `--device` | Device for inference (e.g., cpu, gpu:0) | paddle.get_device() |

### Implementation Details
The `CLSExecutor` loads models based on the `model_type` and uses `LogMelSpectrogram` for feature extraction [paddlespeech/cli/cls/infer.py:154-168](). It maps the output logits to human-readable labels using a `label_file` [paddlespeech/cli/cls/infer.py:120-124]().

### Example

```bash
paddlespeech cls --input ./cat.wav --topk 10
```

Sources: [paddlespeech/cli/cls/infer.py:39-84](), [paddlespeech/cli/cls/infer.py:126-130](), [tests/unit/cli/test_cli.sh:6-7]()

## Speaker Verification Command (`vector`)

The Speaker Verification command extracts speaker embeddings from audio files and can determine if two audio samples belong to the same speaker by calculating a similarity score.

```mermaid
flowchart TD
    subgraph "Vector Command Flow"
        Input["Audio Input"]
        Feature["Feature Extraction"]
        Model["SpeakerIdetification Model"]
        Embedding["Speaker Embedding"]
        Score["Similarity Score (Optional)"]
        
        Input --> Feature
        Feature --> Model
        Model --> Embedding
        Embedding -- "When task=score" --> Score
    end
    
    subgraph "Tasks"
        SPK["task=spk\n(Extract Embedding)"]
        SCORE["task=score\n(Compare Embeddings)"]
    end
    
    SPK --> |"Calls self()"| Embedding
    SCORE --> |"Calls get_embeddings_score()"| Score
```

### Usage

```bash
# Extract speaker embedding
paddlespeech vector --task spk --input 85236145389.wav

# Compare two audio files (calculate similarity score)
paddlespeech vector --task score --input "./85236145389.wav ./123456789.wav"
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--input` | Audio file(s) to process | None |
| `--task` | Task type: `spk` (embedding) or `score` (similarity) | spk |
| `--model` | Model type (e.g., ecapatdnn_voxceleb12) | ecapatdnn_voxceleb12 |
| `--sample_rate` | Audio sample rate (fixed at 16000 for current models) | 16000 |

Sources: [paddlespeech/cli/vector/infer.py:42-101](), [paddlespeech/cli/vector/infer.py:138-183](), [demos/speaker_verification/README.md:25-38]()

## Speech Translation Command (`st`)

The Speech Translation command enables direct end-to-end translation of speech from one language to another (e.g., English speech to Chinese text).

### Usage

```bash
paddlespeech st --input AUDIO_FILE [options]
```

### Implementation Detail
The `STExecutor` utilizes `kaldi_bins` for feature processing [paddlespeech/cli/st/infer.py:107-119](). It defaults to the `fat_st_ted` model which is trained on the TED-En-Zh dataset [paddlespeech/cli/st/infer.py:59-64]().

### Example

```bash
paddlespeech st --input ./en.wav
```

Sources: [paddlespeech/cli/st/infer.py:52-105](), [paddlespeech/cli/st/infer.py:135-142](), [tests/unit/cli/test_cli.sh:80-81]()

## Text Processing Command (`text`)

The Text Processing command currently focuses on punctuation restoration, converting unpunctuated ASR results into readable text.

### Usage

```bash
paddlespeech text --task punc --input "今天的天气真不错啊你下午有空吗我想约你一起去吃饭"
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--task` | Text processing task | punc |
| `--model` | Model type (e.g., ernie_linear_p7_wudao) | ernie_linear_p7_wudao |
| `--lang` | Language of the text | zh |

### Example Result
Input: `今天的天气真不错啊你下午有空吗我想约你一起去吃饭`
Output: `今天的天气真不错啊！你下午有空吗？我想约你一起去吃饭。`

Sources: [paddlespeech/cli/text/infer.py:39-91](), [tests/unit/cli/test_cli.sh:9-10]()

## Self-Supervised Learning Command (`ssl`)

The SSL command leverages pre-trained self-supervised models like Wav2Vec2, HuBERT, and WavLM for downstream tasks.

### Usage

```bash
# Perform ASR using SSL features
paddlespeech ssl --task asr --lang en --input ./en.wav

# Extract features (vector task) using SSL model
paddlespeech ssl --task vector --lang en --input ./en.wav
```

Sources: [paddlespeech/resource/pretrained_models.py:41-168](), [tests/unit/cli/test_cli.sh:12-15]()

## Whisper Command

The Whisper command integrates OpenAI's Whisper model for robust multilingual transcription and translation.

### Usage

```bash
# Transcribe audio to text in the original language
paddlespeech whisper --task transcribe --input ./zh.wav

# Transcribe and translate to English
paddlespeech whisper --task translate --input ./zh.wav

# Specify model size and language
paddlespeech whisper --lang en --size base --task transcribe --input ./en.wav
```

Sources: [paddlespeech/resource/pretrained_models.py:34-37](), [tests/unit/cli/test_cli.sh:108-115]()

## Command Executor Framework

All specialized commands inherit from the `BaseExecutor` class, which standardizes the inference pipeline.

```mermaid
graph TD
    subgraph "CLI Commands"
        CLS["paddlespeech cls"]
        VECTOR["paddlespeech vector"]
        ST["paddlespeech st"]
        TEXT["paddlespeech text"]
        WHISPER["paddlespeech whisper"]
    end
    
    subgraph "Executor Classes"
        CLSExec["CLSExecutor"]
        VECExec["VectorExecutor"]
        STExec["STExecutor"]
        TextExec["TextExecutor"]
        SSLExec["SSLExecutor"]
        WhisperExec["WhisperExecutor"]
    end
    
    subgraph "Base Infrastructure"
        BaseExec["BaseExecutor (ABC)"]
        CTR["CommonTaskResource"]
    end
    
    CLS --> CLSExec
    VECTOR --> VECExec
    ST --> STExec
    TEXT --> TextExec
    
    CLSExec -- "Inherits" --> BaseExec
    VECExec -- "Inherits" --> BaseExec
    STExec -- "Inherits" --> BaseExec
    TextExec -- "Inherits" --> BaseExec
    
    BaseExec -- "Uses" --> CTR
```

### Core Lifecycle Methods
The `BaseExecutor` enforces a structured flow for all speech commands:
*   `_init_from_path()`: Loads the model parameters and configuration [paddlespeech/cli/executor.py:41-46]().
*   `preprocess()`: Converts raw input (audio/text) into model-ready tensors [paddlespeech/cli/executor.py:48-57]().
*   `infer()`: Executes the forward pass without gradients [paddlespeech/cli/executor.py:59-66]().
*   `postprocess()`: Formats model outputs into human-readable strings [paddlespeech/cli/executor.py:68-77]().

Sources: [paddlespeech/cli/executor.py:31-97](), [paddlespeech/cli/cls/infer.py:34-36](), [paddlespeech/cli/vector/infer.py:36-38]()

## Batch Processing and Pipelines

PaddleSpeech CLI supports piping results between commands and processing multiple files via job files.

### Shell Pipeline Example
```bash
# ASR followed by Punctuation Restoration
paddlespeech asr --input ./zh.wav | paddlespeech text --task punc
```

### Batch Job Example
```bash
# Create a job file with ID and Path
echo -e "utt1 85236145389.wav\nutt2 85236145389.wav" > vec.job
paddlespeech vector --task spk --input vec.job
```

Sources: [paddlespeech/cli/executor.py:163-175](), [tests/unit/cli/test_cli.sh:90-91](), [tests/unit/cli/test_cli.sh:98-99]()

---

# Page: Speech-to-Text (ASR)

# Speech-to-Text (ASR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topic/ctc/ctc_loss_compare.ipynb](docs/topic/ctc/ctc_loss_compare.ipynb)
- [examples/aishell/asr0/local/test.sh](examples/aishell/asr0/local/test.sh)
- [examples/aishell/asr1/README.md](examples/aishell/asr1/README.md)
- [examples/aishell/asr1/RESULTS.md](examples/aishell/asr1/RESULTS.md)
- [examples/aishell/asr1/local/test.sh](examples/aishell/asr1/local/test.sh)
- [examples/aishell/asr3/local/test.sh](examples/aishell/asr3/local/test.sh)
- [examples/librispeech/asr0/README.md](examples/librispeech/asr0/README.md)
- [examples/librispeech/asr0/local/test.sh](examples/librispeech/asr0/local/test.sh)
- [examples/librispeech/asr1/README.md](examples/librispeech/asr1/README.md)
- [examples/librispeech/asr1/local/test.sh](examples/librispeech/asr1/local/test.sh)
- [examples/librispeech/asr3/local/test.sh](examples/librispeech/asr3/local/test.sh)
- [examples/librispeech/asr4/local/test.sh](examples/librispeech/asr4/local/test.sh)
- [examples/timit/README.md](examples/timit/README.md)
- [examples/timit/asr1/README.md](examples/timit/asr1/README.md)
- [examples/timit/asr1/run.sh](examples/timit/asr1/run.sh)
- [examples/wenetspeech/README.md](examples/wenetspeech/README.md)
- [examples/wenetspeech/asr0/RESULTS.md](examples/wenetspeech/asr0/RESULTS.md)
- [examples/wenetspeech/asr1/RESULTS.md](examples/wenetspeech/asr1/RESULTS.md)
- [examples/wenetspeech/asr1/local/extract_meta.py](examples/wenetspeech/asr1/local/extract_meta.py)
- [examples/wenetspeech/asr1/local/process_opus.py](examples/wenetspeech/asr1/local/process_opus.py)
- [paddlespeech/s2t/__init__.py](paddlespeech/s2t/__init__.py)
- [paddlespeech/s2t/decoders/beam_search/beam_search.py](paddlespeech/s2t/decoders/beam_search/beam_search.py)
- [paddlespeech/s2t/decoders/scorers/ctc.py](paddlespeech/s2t/decoders/scorers/ctc.py)
- [paddlespeech/s2t/exps/deepspeech2/model.py](paddlespeech/s2t/exps/deepspeech2/model.py)
- [paddlespeech/s2t/exps/u2/bin/test_wav.py](paddlespeech/s2t/exps/u2/bin/test_wav.py)
- [paddlespeech/s2t/exps/u2/model.py](paddlespeech/s2t/exps/u2/model.py)
- [paddlespeech/s2t/models/ds2/deepspeech2.py](paddlespeech/s2t/models/ds2/deepspeech2.py)
- [paddlespeech/s2t/models/u2/u2.py](paddlespeech/s2t/models/u2/u2.py)
- [paddlespeech/s2t/modules/attention.py](paddlespeech/s2t/modules/attention.py)
- [paddlespeech/s2t/modules/conformer_convolution.py](paddlespeech/s2t/modules/conformer_convolution.py)
- [paddlespeech/s2t/modules/decoder.py](paddlespeech/s2t/modules/decoder.py)
- [paddlespeech/s2t/modules/decoder_layer.py](paddlespeech/s2t/modules/decoder_layer.py)
- [paddlespeech/s2t/modules/embedding.py](paddlespeech/s2t/modules/embedding.py)
- [paddlespeech/s2t/modules/encoder.py](paddlespeech/s2t/modules/encoder.py)
- [paddlespeech/s2t/modules/encoder_layer.py](paddlespeech/s2t/modules/encoder_layer.py)
- [paddlespeech/s2t/modules/loss.py](paddlespeech/s2t/modules/loss.py)
- [paddlespeech/s2t/modules/mask.py](paddlespeech/s2t/modules/mask.py)
- [paddlespeech/s2t/modules/positionwise_feed_forward.py](paddlespeech/s2t/modules/positionwise_feed_forward.py)
- [paddlespeech/s2t/modules/subsampling.py](paddlespeech/s2t/modules/subsampling.py)
- [paddlespeech/s2t/utils/dynamic_import.py](paddlespeech/s2t/utils/dynamic_import.py)
- [paddlespeech/server/engine/asr/online/python/asr_engine.py](paddlespeech/server/engine/asr/online/python/asr_engine.py)

</details>



## Purpose and Scope

This document provides an overview of PaddleSpeech's Automatic Speech Recognition (ASR) capabilities, including supported model architectures, model selection guidance, and system architecture. ASR converts audio waveforms into text transcriptions.

For specific topics, see:
- CLI command usage and parameters: [ASR Commands](#2.1)
- Detailed U2 model architecture: [U2 Model Architecture](#3.1)
- Training and evaluation procedures: [ASR Training & Evaluation](#3.2)
- Streaming ASR implementation: [Online Streaming ASR](#3.3)
- Deployment formats and export: [ASR Deployment](#3.4)
- Speech translation (end-to-end): [Speech Translation](#5)
- Self-supervised and Whisper models: [Self-Supervised & Whisper Models](#3.5)

---

## Supported Models

PaddleSpeech ASR supports multiple model architectures optimized for different use cases:

### Production Models

| Model Family | Architecture | Streaming Support | Languages | Key Features |
|--------------|-------------|-------------------|-----------|--------------|
| **Conformer** | Hybrid CTC-Attention | Yes (U2/U2++) | zh, en, zh_en | State-of-the-art accuracy, efficient streaming |
| **Transformer** | Hybrid CTC-Attention | Yes (U2) | zh, en | Baseline architecture |
| **DeepSpeech2** | CTC-based RNN | Online variant | zh, en | Lower latency, simpler architecture |
| **Whisper** | Encoder-Decoder Transformer | No | 99 languages | Multilingual, robust to noise |

### Self-Supervised Models

| Model | Pre-training Method | Use Case |
|-------|-------------------|----------|
| **Wav2vec2** | Contrastive learning | Feature extraction, fine-tuning |
| **HuBERT** | Masked prediction | Feature extraction, fine-tuning |
| **WavLM** | Masked prediction + denoising | Robust feature extraction |

**Sources:** [paddlespeech/s2t/models/u2/u2.py:16-19](), [paddlespeech/s2t/models/ds2/deepspeech2.py:1-30]()

---

## Model Selection Guide

### By Language

```mermaid
graph TB
    Input["Audio Input"]
    LangCheck{"Language?"}
    ZH["Chinese Models"]
    EN["English Models"]
    Mix["Code-Switch Models"]
    
    Input --> LangCheck
    LangCheck -->|"zh"| ZH
    LangCheck -->|"en"| EN
    LangCheck -->|"zh_en"| Mix
    
    ZH --> ZH1["conformer_wenetspeech<br/>conformer_aishell<br/>deepspeech2online_wenetspeech"]
    EN --> EN1["transformer_librispeech<br/>deepspeech2offline_librispeech<br/>whisper"]
    Mix --> Mix1["conformer_talcs<br/>(--codeswitch=True)"]
```

### By Use Case

**High Accuracy (Offline):**
- `conformer_wenetspeech-zh-16k` (CER: 0.047 on test) [examples/wenetspeech/asr1/RESULTS.md:74]()
- `conformer_aishell-zh-16k` (CER: 0.046) [examples/aishell/asr1/RESULTS.md:52]()
- `whisper-large-16k` (multilingual)

**Low Latency (Streaming):**
- `conformer_u2pp_online_wenetspeech-zh-16k` (chunk-based) [examples/wenetspeech/asr1/RESULTS.md:60]()
- `conformer_online_aishell-zh-16k` (chunk-based) [examples/aishell/asr1/RESULTS.md:41]()
- `deepspeech2online_wenetspeech-zh-16k` (frame-by-frame) [paddlespeech/s2t/exps/deepspeech2/model.py:14-16]()

**Resource Constrained:**
- `deepspeech2online_aishell-zh-16k` (smaller model size)
- Static/ONNX exported models for inference optimization

**Sources:** [examples/aishell/asr1/RESULTS.md:36-63](), [examples/wenetspeech/asr1/RESULTS.md:58-75]()

---

## System Architecture

### ASR Pipeline Flow

```mermaid
graph LR
    subgraph "Input Processing"
        Audio["Audio File<br/>(wav, 16kHz)"]
        Validate["Format Validation<br/>test_wav.check()"]
        Resample["Resample if needed"]
    end
    
    subgraph "Feature Extraction"
        Feature["Feature Extraction<br/>Transformation"]
        FBank["FBank/MFCC<br/>paddle.Tensor"]
    end
    
    subgraph "Model Inference"
        Model["ASR Model<br/>(U2Model/DeepSpeech2)"]
        Encoder["Encoder Forward<br/>encoder()"]
        Decoder["Decoder Forward<br/>decoder()"]
    end
    
    subgraph "Decoding"
        DecodeMethod{"Decoding Method"}
        CTCGreedy["ctc_greedy_search()"]
        CTCBeam["ctc_prefix_beam_search()"]
        Attention["attention_rescoring()"]
    end
    
    subgraph "Output"
        Tokens["Token IDs"]
        Text["Text Transcription<br/>TextFeaturizer"]
    end
    
    Audio --> Validate
    Validate --> Feature
    Feature --> FBank
    FBank --> Model
    Model --> Encoder
    Encoder --> Decoder
    Decoder --> DecodeMethod
    DecodeMethod --> CTCGreedy
    DecodeMethod --> CTCBeam
    DecodeMethod --> Attention
    CTCGreedy --> Tokens
    CTCBeam --> Tokens
    Attention --> Tokens
    Tokens --> Text
```

**Sources:** [paddlespeech/s2t/exps/u2/bin/test_wav.py:65-100](), [paddlespeech/s2t/models/u2/u2.py:101-154]()

---

## Core Components

### Model Classes

| Class | Purpose | Line Reference |
|--------|---------|----------------|
| `U2Model` | Unified streaming/non-streaming model | [paddlespeech/s2t/models/u2/u2.py:61-61]() |
| `DeepSpeech2Model` | RNN-based CTC model | [paddlespeech/s2t/models/ds2/deepspeech2.py:29-30]() |
| `TextFeaturizer` | Maps tokens to text and vice versa | [paddlespeech/s2t/frontend/featurizer/text_featurizer.py:28-28]() |
| `Transformation` | Audio feature extraction pipeline | [paddlespeech/audio/transform/transformation.py:23-23]() |

### Model Registry Integration

```mermaid
graph TB
    Executor["ASRExecutor"]
    Registry["CommonTaskResource"]
    Models["pretrained_models dict"]
    Download["Model Download<br/>get_path_from_url()"]
    Load["Load Checkpoint<br/>paddle.load()"]
    
    Executor -->|"task='asr'"| Registry
    Registry --> Models
    Models -->|"model_tag lookup"| Download
    Download --> Load
    Load --> Model["Model Instance<br/>(U2Model, etc.)"]
```

**Sources:** [paddlespeech/server/engine/asr/online/python/asr_engine.py:27-38](), [paddlespeech/s2t/exps/u2/bin/test_wav.py:35-64]()

---

## U2 Model Architecture Overview

The U2 (Unified Streaming and Non-streaming) model is PaddleSpeech's primary ASR architecture, supporting both offline and streaming inference.

### U2Model Class Structure

```mermaid
graph TB
    subgraph "U2Model Components"
        U2["U2Model<br/>(U2BaseModel)"]
        Encoder["encoder<br/>(ConformerEncoder/<br/>TransformerEncoder)"]
        Decoder["decoder<br/>(TransformerDecoder/<br/>BiTransformerDecoder)"]
        CTC["ctc<br/>(CTCDecoderBase)"]
    end
    
    subgraph "Encoder Internals"
        Embed["embed<br/>(Conv2dSubsampling4)"]
        EncLayers["encoders<br/>(ConformerEncoderLayer[])"]
        AfterNorm["after_norm<br/>(LayerNorm)"]
    end
    
    subgraph "Decoder Internals"
        DecEmbed["embed<br/>(Embedding + PositionalEncoding)"]
        DecLayers["decoders<br/>(DecoderLayer[])"]
        DecNorm["after_norm<br/>(LayerNorm)"]
        OutputLayer["output_layer<br/>(Linear)"]
    end
    
    U2 --> Encoder
    U2 --> Decoder
    U2 --> CTC
    
    Encoder --> Embed
    Encoder --> EncLayers
    Encoder --> AfterNorm
    
    Decoder --> DecEmbed
    Decoder --> DecLayers
    Decoder --> DecNorm
    Decoder --> OutputLayer
```

**Key Parameters:**

- `vocab_size`: Output vocabulary size [paddlespeech/s2t/models/u2/u2.py:70-70]()
- `ctc_weight`: Balance between CTC and attention loss (0.0-1.0) [paddlespeech/s2t/models/u2/u2.py:74-74]()
- `reverse_weight`: BiTransformer reverse decoder weight [paddlespeech/s2t/models/u2/u2.py:76-76]()
- `lsm_weight`: Label smoothing weight [paddlespeech/s2t/models/u2/u2.py:77-77]()

**Sources:** [paddlespeech/s2t/models/u2/u2.py:66-100](), [paddlespeech/s2t/modules/encoder.py:60-152](), [paddlespeech/s2t/modules/decoder.py:43-110]()

---

## Decoding Methods

ASR models support multiple decoding strategies with different accuracy/speed tradeoffs:

### Decoding Method Comparison

| Method | Speed | Accuracy | Use Case | Implementation |
|--------|-------|----------|----------|----------------|
| `ctc_greedy_search` | Fastest | Baseline | Real-time, resource-constrained | [paddlespeech/s2t/models/u2/u2.py:347-391]() |
| `ctc_prefix_beam_search` | Fast | Better | Online inference | [paddlespeech/s2t/models/u2/u2.py:480-506]() |
| `attention` | Slow | Good | Offline, encoder-decoder only | [paddlespeech/s2t/models/u2/u2.py:237-345]() |
| `attention_rescoring` | Medium | Best | Production offline | [paddlespeech/s2t/models/u2/u2.py:508-602]() |

### Attention Rescoring Process

```mermaid
graph LR
    Audio["Audio Input"]
    CTCBeam["CTC Prefix<br/>Beam Search<br/>(N-best)"]
    EncoderOut["Encoder Output<br/>(cached)"]
    AttScore["Attention Decoder<br/>Score N-best"]
    Combine["Combined Score<br/>α*CTC + (1-α)*Attention"]
    Best["Best Hypothesis"]
    
    Audio --> CTCBeam
    Audio --> EncoderOut
    CTCBeam --> AttScore
    EncoderOut --> AttScore
    AttScore --> Combine
    CTCBeam --> Combine
    Combine --> Best
```

**Configuration:**
- `beam_size`: Number of hypotheses to keep (default: 10)
- `ctc_weight`: Weight for CTC score in rescoring (default: 0.5)
- `decoding_chunk_size`: Chunk size for streaming (-1=full, >0=fixed chunk)

**Sources:** [paddlespeech/s2t/models/u2/u2.py:508-602](), [paddlespeech/s2t/exps/u2/bin/test_wav.py:83-96]()

---

## Streaming vs Non-Streaming

### Chunk-Based Streaming

The U2 architecture supports streaming inference through chunk-based processing:

```mermaid
graph TB
    subgraph "Streaming Mode"
        Stream["Audio Stream"]
        Chunk1["Chunk 1<br/>(16 frames)"]
        Chunk2["Chunk 2<br/>(16 frames)"]
        
        Cache["Attention Cache<br/>att_cache"]
        CNNCache["CNN Cache<br/>cnn_cache"]
    end
    
    subgraph "Forward Chunk"
        ForwardChunk["encoder.forward()"]
        UpdateCache["Update Caches"]
        PartialResult["Partial Result"]
    end
    
    Stream --> Chunk1
    Chunk1 --> ForwardChunk
    Cache --> ForwardChunk
    CNNCache --> ForwardChunk
    
    ForwardChunk --> UpdateCache
    UpdateCache --> Cache
    UpdateCache --> CNNCache
    ForwardChunk --> PartialResult
```

**Chunk Size Calculation:**

For `decoding_chunk_size=16`:
- Actual latency = `(16 * 4 + 3) * 10ms = 670ms` at 10ms/frame [examples/aishell/asr1/RESULTS.md:12-12]()

**Sources:** [paddlespeech/s2t/modules/encoder.py:197-263](), [paddlespeech/server/engine/asr/online/python/asr_engine.py:132-141]()

---

## Training and Evaluation

### U2Trainer Class

The `U2Trainer` manages the complete training loop:

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `train_batch()` | Single batch forward/backward | [paddlespeech/s2t/exps/u2/model.py:51-122]() |
| `valid()` | Validation loop | [paddlespeech/s2t/exps/u2/model.py:124-163]() |
| `do_train()` | Main training loop | [paddlespeech/s2t/exps/u2/model.py:165-241]() |
| `setup_model()` | Initialize model and optimizer | [paddlespeech/s2t/exps/u2/model.py:261-338]() |

### U2Tester Class

The `U2Tester` extends `U2Trainer` for evaluation:

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `compute_metrics()` | Calculate CER/WER | [paddlespeech/s2t/exps/u2/model.py:359-414]() |
| `test()` | Full test set evaluation | [paddlespeech/s2t/exps/u2/model.py:418-480]() |
| `export()` | Export to static graph | [paddlespeech/s2t/exps/u2/model.py:536-635]() |

**Sources:** [paddlespeech/s2t/exps/u2/model.py:47-338](), [paddlespeech/s2t/exps/u2/model.py:341-635]()

---

## Performance Metrics

### Benchmark Results

**Aishell-1 (Chinese):**

| Model | Params | CER (test) | Decode Method |
|-------|--------|-----------|---------------|
| Conformer Online | 47.06M | 0.0520 | attention_rescoring |
| Conformer Offline | 47.07M | 0.0460 | attention_rescoring |
| Transformer | 31.95M | 0.0523 | attention_rescoring |

**WenetSpeech (Chinese, 10k hours):**

| Model | CER (test_net) | CER (test_meeting) | Decode Method |
|-------|----------------|-------------------|---------------|
| Conformer U2++ Online | 0.047 | 0.059 | attention_rescoring |
| Conformer Online | 0.1102 | 0.1992 | attention |

**Sources:** [examples/aishell/asr1/RESULTS.md:36-63](), [examples/wenetspeech/asr1/RESULTS.md:5-15]()

---

## Usage Examples

### Python API Usage (Offline)

```python
import paddle
from paddlespeech.s2t.models.u2 import U2Model
from paddlespeech.s2t.frontend.featurizer.text_featurizer import TextFeaturizer

# Initialize model
model = U2Model.from_config(config)
model.set_state_dict(paddle.load("model.pdparams"))
model.eval()

# Inference
result = model.decode(
    xs, 
    ilen, 
    text_feature=text_feature,
    decoding_method='attention_rescoring'
)
```

**Sources:** [paddlespeech/s2t/exps/u2/bin/test_wav.py:35-100](), [paddlespeech/s2t/models/u2/u2.py:61-61]()

---

# Page: U2 Model Architecture

# U2 Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topic/ctc/ctc_loss.ipynb](docs/topic/ctc/ctc_loss.ipynb)
- [docs/topic/ctc/ctc_loss_compare.ipynb](docs/topic/ctc/ctc_loss_compare.ipynb)
- [examples/aishell/asr1/RESULTS.md](examples/aishell/asr1/RESULTS.md)
- [examples/aishell/asr1/conf/chunk_conformer.yaml](examples/aishell/asr1/conf/chunk_conformer.yaml)
- [examples/aishell/asr1/conf/conformer.yaml](examples/aishell/asr1/conf/conformer.yaml)
- [examples/aishell/asr1/conf/transformer.yaml](examples/aishell/asr1/conf/transformer.yaml)
- [examples/callcenter/asr1/conf/chunk_conformer.yaml](examples/callcenter/asr1/conf/chunk_conformer.yaml)
- [examples/callcenter/asr1/conf/conformer.yaml](examples/callcenter/asr1/conf/conformer.yaml)
- [examples/callcenter/asr1/run.sh](examples/callcenter/asr1/run.sh)
- [examples/librispeech/asr1/RESULTS.md](examples/librispeech/asr1/RESULTS.md)
- [examples/librispeech/asr1/conf/chunk_conformer.yaml](examples/librispeech/asr1/conf/chunk_conformer.yaml)
- [examples/librispeech/asr1/conf/chunk_transformer.yaml](examples/librispeech/asr1/conf/chunk_transformer.yaml)
- [examples/librispeech/asr1/conf/conformer.yaml](examples/librispeech/asr1/conf/conformer.yaml)
- [examples/librispeech/asr1/conf/transformer.yaml](examples/librispeech/asr1/conf/transformer.yaml)
- [examples/librispeech/asr2/conf/preprocess.yaml](examples/librispeech/asr2/conf/preprocess.yaml)
- [examples/librispeech/asr2/conf/transformer.yaml](examples/librispeech/asr2/conf/transformer.yaml)
- [examples/librispeech/asr2/local/test.sh](examples/librispeech/asr2/local/test.sh)
- [examples/ted_en_zh/st0/conf/transformer.yaml](examples/ted_en_zh/st0/conf/transformer.yaml)
- [examples/ted_en_zh/st1/conf/transformer.yaml](examples/ted_en_zh/st1/conf/transformer.yaml)
- [examples/tiny/asr1/conf/chunk_confermer.yaml](examples/tiny/asr1/conf/chunk_confermer.yaml)
- [examples/tiny/asr1/conf/chunk_transformer.yaml](examples/tiny/asr1/conf/chunk_transformer.yaml)
- [examples/tiny/asr1/conf/conformer.yaml](examples/tiny/asr1/conf/conformer.yaml)
- [examples/tiny/asr1/conf/transformer.yaml](examples/tiny/asr1/conf/transformer.yaml)
- [paddlespeech/s2t/__init__.py](paddlespeech/s2t/__init__.py)
- [paddlespeech/s2t/decoders/beam_search/beam_search.py](paddlespeech/s2t/decoders/beam_search/beam_search.py)
- [paddlespeech/s2t/decoders/scorers/ctc.py](paddlespeech/s2t/decoders/scorers/ctc.py)
- [paddlespeech/s2t/exps/u2/bin/test_wav.py](paddlespeech/s2t/exps/u2/bin/test_wav.py)
- [paddlespeech/s2t/exps/u2/model.py](paddlespeech/s2t/exps/u2/model.py)
- [paddlespeech/s2t/models/u2/u2.py](paddlespeech/s2t/models/u2/u2.py)
- [paddlespeech/s2t/modules/activation.py](paddlespeech/s2t/modules/activation.py)
- [paddlespeech/s2t/modules/align.py](paddlespeech/s2t/modules/align.py)
- [paddlespeech/s2t/modules/attention.py](paddlespeech/s2t/modules/attention.py)
- [paddlespeech/s2t/modules/conformer_convolution.py](paddlespeech/s2t/modules/conformer_convolution.py)
- [paddlespeech/s2t/modules/decoder.py](paddlespeech/s2t/modules/decoder.py)
- [paddlespeech/s2t/modules/decoder_layer.py](paddlespeech/s2t/modules/decoder_layer.py)
- [paddlespeech/s2t/modules/embedding.py](paddlespeech/s2t/modules/embedding.py)
- [paddlespeech/s2t/modules/encoder.py](paddlespeech/s2t/modules/encoder.py)
- [paddlespeech/s2t/modules/encoder_layer.py](paddlespeech/s2t/modules/encoder_layer.py)
- [paddlespeech/s2t/modules/initializer.py](paddlespeech/s2t/modules/initializer.py)
- [paddlespeech/s2t/modules/loss.py](paddlespeech/s2t/modules/loss.py)
- [paddlespeech/s2t/modules/mask.py](paddlespeech/s2t/modules/mask.py)
- [paddlespeech/s2t/modules/positionwise_feed_forward.py](paddlespeech/s2t/modules/positionwise_feed_forward.py)
- [paddlespeech/s2t/modules/subsampling.py](paddlespeech/s2t/modules/subsampling.py)
- [paddlespeech/s2t/utils/dynamic_import.py](paddlespeech/s2t/utils/dynamic_import.py)
- [paddlespeech/server/engine/asr/online/python/asr_engine.py](paddlespeech/server/engine/asr/online/python/asr_engine.py)

</details>



The U2 (Unified Streaming and Non-streaming Two-pass) architecture is the cornerstone of the PaddleSpeech ASR system. It provides a unified framework that supports both high-accuracy non-streaming recognition and low-latency streaming recognition within a single model.

## Overview

PaddleSpeech implements several state-of-the-art ASR model architectures within the U2 framework. This design allows for a hybrid approach combining Connectionist Temporal Classification (CTC) and attention-based decoding mechanisms.

The main model architectures supported are:
- **Transformer-based models**: Standard self-attention architecture.
- **Conformer-based models**: Enhanced with convolution for local context.
- **Squeezeformer-based models**: Optimized with time-reduction layers for efficiency.
- **RoFormer-based models**: Utilizing Rotary Positional Embeddings.

### System Mapping: Logic to Code

The following diagram bridges the high-level architectural concepts to their specific class implementations within the `paddlespeech` codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        U2_Logic["U2 Hybrid Model"]
        Encoder_Logic["Speech Encoder"]
        Decoder_Logic["Text Decoder"]
        CTC_Logic["CTC Branch"]
    end

    subgraph "Code Entity Space"
        U2_Base["U2BaseModel"]
        U2_Full["U2Model"]
        
        subgraph "paddlespeech.s2t.modules.encoder"
            TE["TransformerEncoder"]
            CE["ConformerEncoder"]
            SE["SqueezeformerEncoder"]
        end

        subgraph "paddlespeech.s2t.modules.decoder"
            TD["TransformerDecoder"]
            BTD["BiTransformerDecoder"]
        end

        subgraph "paddlespeech.s2t.modules.ctc"
            CTC_D["CTCDecoderBase"]
        end

        U2_Base --- TE
        U2_Base --- CE
        U2_Base --- SE
        U2_Base --- TD
        U2_Base --- BTD
        U2_Base --- CTC_D
        U2_Full -- "Inherits" --> U2_Base
    end

    U2_Logic -.-> U2_Base
    Encoder_Logic -.-> TE
    Decoder_Logic -.-> TD
    CTC_Logic -.-> CTC_D
```

Sources:
- [paddlespeech/s2t/models/u2/u2.py:61-73]()
- [paddlespeech/s2t/modules/encoder.py:54-57]()
- [paddlespeech/s2t/modules/decoder.py:40-43]()

## U2 Model Architecture Deep Dive

The U2 architecture integrates a shared encoder with two decoding branches: a CTC branch for fast, alignment-free prediction and an Attention branch for sequence-to-sequence refinement.

### Training and Inference Data Flow

```mermaid
graph TD
    subgraph "U2 Data Flow"
        Feat["Audio Features\n(Batch, Time, Dim)"] --> Encoder["Encoder\n(Transformer/Conformer)"]
        
        Encoder --> CTC_Branch["CTC Branch\n(Linear + Softmax)"]
        Encoder --> Att_Branch["Attention Decoder\n(Cross-Attention)"]
        
        subgraph "Training (U2BaseModel.forward)"
            CTC_Branch --> CTCLoss["CTCLoss"]
            Att_Branch --> AttLoss["LabelSmoothingLoss"]
            CTCLoss --> TotalLoss["Weighted Sum\n(ctc_weight * ctc_loss + (1-ctc_weight) * att_loss)"]
            AttLoss --> TotalLoss
        end
        
        subgraph "Inference (U2Model.decode)"
            CTC_Branch --> Greedy["CTC Greedy Search"]
            CTC_Branch --> Beam["CTC Prefix Beam Search"]
            Beam --> Rescore["Attention Rescoring\n(Second Pass)"]
            Att_Branch -.-> Rescore
        end
    end
```

### Key Components

#### 1. U2BaseModel
The `U2BaseModel` class in [paddlespeech/s2t/models/u2/u2.py:66-100]() manages the hybrid architecture. It initializes the `encoder`, `decoder`, and `ctc` modules. It also handles the calculation of the multi-task loss in the `forward` method [paddlespeech/s2t/models/u2/u2.py:101-154]().

#### 2. Loss Functions
- **CTC Loss**: Calculated via the `ctc` module (typically `CTCDecoderBase`).
- **Attention Loss**: Calculated using `LabelSmoothingLoss` in `_calc_att_loss` [paddlespeech/s2t/models/u2/u2.py:156-210]().

Sources:
- [paddlespeech/s2t/models/u2/u2.py:66-154]()
- [paddlespeech/s2t/modules/loss.py:1-40]()

## Encoder Variants

PaddleSpeech provides several encoder implementations that can be swapped into the U2 framework.

### Transformer Encoder
The `TransformerEncoder` uses standard multi-head self-attention and position-wise feed-forward layers. It supports both absolute and relative positional encodings [paddlespeech/s2t/modules/encoder.py:349-421]().

### Conformer Encoder
The `ConformerEncoder` [paddlespeech/s2t/modules/encoder.py:424-518]() enhances the Transformer by adding a convolution module. This allows the model to capture both global dependencies (via attention) and local dependencies (via convolution).
- **Convolution Module**: Defined in `ConvolutionModule` [paddlespeech/s2t/modules/conformer_convolution.py:34-45]().
- **Encoder Layer**: Uses `ConformerEncoderLayer` [paddlespeech/s2t/modules/encoder_layer.py:132-167]().

### Squeezeformer Encoder
`SqueezeformerEncoder` [paddlespeech/s2t/modules/encoder.py:520-550]() introduces time reduction layers (`TimeReductionLayer1D/2D`) to improve computational efficiency by reducing the sequence length in intermediate blocks.

Sources:
- [paddlespeech/s2t/modules/encoder.py:349-550]()
- [paddlespeech/s2t/modules/encoder_layer.py:35-167]()
- [paddlespeech/s2t/modules/conformer_convolution.py:34-45]()

## Decoder Architectures

### Transformer Decoder
The `TransformerDecoder` [paddlespeech/s2t/modules/decoder.py:43-79]() is the standard attention-based decoder. It uses masked self-attention to prevent looking at future tokens and cross-attention to attend to the encoder's output (`memory`).

### BiTransformer Decoder
The `BiTransformerDecoder` [paddlespeech/s2t/modules/u2/u2.py:43]() extends the standard decoder by adding a backward decoder branch. This branch predicts tokens in reverse order (Right-to-Left), which is combined with the forward branch during rescoring to improve accuracy.

Sources:
- [paddlespeech/s2t/modules/decoder.py:43-111]()
- [paddlespeech/s2t/models/u2/u2.py:43-47]()

## Decoding and Streaming

### Decoding Methods
The `U2Model` supports four primary decoding methods [paddlespeech/s2t/models/u2/u2.py:623-661]():
1.  `attention`: Pure autoregressive decoding.
2.  `ctc_greedy_search`: Fast, single-pass greedy decoding.
3.  `ctc_prefix_beam_search`: Beam search on CTC probabilities.
4.  `attention_rescoring`: Two-pass approach where CTC candidates are rescored by the attention decoder.

### Streaming Implementation
Streaming is achieved through **Chunk-based Attention**. The encoder processes audio in fixed-size chunks (`decoding_chunk_size`).
- **Cache Management**: During streaming, `att_cache` and `cnn_cache` are maintained across chunks to preserve context [paddlespeech/server/engine/asr/online/python/asr_engine.py:132-135]().
- **Dynamic Chunk Training**: The model is trained with varying chunk sizes to ensure robustness in both streaming and non-streaming modes [paddlespeech/s2t/modules/encoder.py:105-111]().

### Online ASR System Entities

```mermaid
graph LR
    subgraph "Server Space"
        Handler["PaddleASRConnectionHanddler"]
        Searcher["CTCPrefixBeamSearch"]
        Endpoint["OnlineCTCEndpoint"]
    end

    subgraph "Model Space"
        U2_Infer["U2Model"]
        Encoder_S["Encoder Cache"]
    end

    Handler --> U2_Infer
    Handler --> Searcher
    Handler --> Endpoint
    U2_Infer --> Encoder_S
```

Sources:
- [paddlespeech/s2t/models/u2/u2.py:623-661]()
- [paddlespeech/server/engine/asr/online/python/asr_engine.py:44-142]()
- [paddlespeech/s2t/modules/encoder.py:105-111]()

## Performance Reference (Aishell)

The following table summarizes the performance (Character Error Rate) of various U2 configurations on the Aishell-1 dataset.

| Model Type | Decoding Method | Chunk Size | CER (%) |
| :--- | :--- | :--- | :--- |
| Transformer | attention_rescoring | -1 (Full) | 5.23 |
| Conformer | attention_rescoring | -1 (Full) | 4.60 |
| Conformer | attention_rescoring | 16 | 5.20 |
| RoFormer | attention_rescoring | 16 | 5.44 |

Sources:
- [examples/aishell/asr1/RESULTS.md:10-63]()

---

# Page: ASR Training & Evaluation

# ASR Training & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tts/advanced_usage.md](docs/source/tts/advanced_usage.md)
- [examples/aishell/asr0/README.md](examples/aishell/asr0/README.md)
- [examples/aishell/asr0/local/export.sh](examples/aishell/asr0/local/export.sh)
- [examples/aishell/asr0/local/test_export.sh](examples/aishell/asr0/local/test_export.sh)
- [examples/aishell/asr0/local/test_wav.sh](examples/aishell/asr0/local/test_wav.sh)
- [examples/aishell/asr0/local/train.sh](examples/aishell/asr0/local/train.sh)
- [examples/aishell/asr0/run.sh](examples/aishell/asr0/run.sh)
- [examples/aishell/asr1/README.md](examples/aishell/asr1/README.md)
- [examples/aishell/asr1/local/align.sh](examples/aishell/asr1/local/align.sh)
- [examples/aishell/asr1/local/test_wav.sh](examples/aishell/asr1/local/test_wav.sh)
- [examples/aishell/asr1/local/train.sh](examples/aishell/asr1/local/train.sh)
- [examples/aishell/asr1/run.sh](examples/aishell/asr1/run.sh)
- [examples/aishell/asr3/conf/preprocess.yaml](examples/aishell/asr3/conf/preprocess.yaml)
- [examples/aishell/asr3/conf/tuning/decode.yaml](examples/aishell/asr3/conf/tuning/decode.yaml)
- [examples/aishell/asr3/local/train.sh](examples/aishell/asr3/local/train.sh)
- [examples/callcenter/asr1/local/train.sh](examples/callcenter/asr1/local/train.sh)
- [examples/librispeech/asr0/README.md](examples/librispeech/asr0/README.md)
- [examples/librispeech/asr0/local/export.sh](examples/librispeech/asr0/local/export.sh)
- [examples/librispeech/asr0/local/test_wav.sh](examples/librispeech/asr0/local/test_wav.sh)
- [examples/librispeech/asr0/local/train.sh](examples/librispeech/asr0/local/train.sh)
- [examples/librispeech/asr0/run.sh](examples/librispeech/asr0/run.sh)
- [examples/librispeech/asr1/README.md](examples/librispeech/asr1/README.md)
- [examples/librispeech/asr1/local/test_wav.sh](examples/librispeech/asr1/local/test_wav.sh)
- [examples/librispeech/asr1/local/train.sh](examples/librispeech/asr1/local/train.sh)
- [examples/librispeech/asr1/run.sh](examples/librispeech/asr1/run.sh)
- [examples/librispeech/asr2/local/train.sh](examples/librispeech/asr2/local/train.sh)
- [examples/timit/README.md](examples/timit/README.md)
- [examples/timit/asr1/README.md](examples/timit/asr1/README.md)
- [examples/timit/asr1/local/train.sh](examples/timit/asr1/local/train.sh)
- [examples/timit/asr1/run.sh](examples/timit/asr1/run.sh)
- [examples/tiny/asr0/local/export.sh](examples/tiny/asr0/local/export.sh)
- [examples/tiny/asr0/local/test.sh](examples/tiny/asr0/local/test.sh)
- [examples/tiny/asr0/local/train.sh](examples/tiny/asr0/local/train.sh)
- [examples/tiny/asr0/run.sh](examples/tiny/asr0/run.sh)
- [examples/tiny/asr1/local/train.sh](examples/tiny/asr1/local/train.sh)
- [examples/wenetspeech/README.md](examples/wenetspeech/README.md)
- [examples/wenetspeech/asr0/RESULTS.md](examples/wenetspeech/asr0/RESULTS.md)
- [examples/wenetspeech/asr1/RESULTS.md](examples/wenetspeech/asr1/RESULTS.md)
- [examples/wenetspeech/asr1/local/extract_meta.py](examples/wenetspeech/asr1/local/extract_meta.py)
- [examples/wenetspeech/asr1/local/process_opus.py](examples/wenetspeech/asr1/local/process_opus.py)
- [paddlespeech/s2t/exps/deepspeech2/bin/deploy/runtime.py](paddlespeech/s2t/exps/deepspeech2/bin/deploy/runtime.py)
- [paddlespeech/s2t/exps/deepspeech2/bin/deploy/server.py](paddlespeech/s2t/exps/deepspeech2/bin/deploy/server.py)
- [paddlespeech/s2t/exps/deepspeech2/bin/export.py](paddlespeech/s2t/exps/deepspeech2/bin/export.py)
- [paddlespeech/s2t/exps/deepspeech2/bin/test.py](paddlespeech/s2t/exps/deepspeech2/bin/test.py)
- [paddlespeech/s2t/exps/deepspeech2/bin/test_export.py](paddlespeech/s2t/exps/deepspeech2/bin/test_export.py)
- [paddlespeech/s2t/exps/deepspeech2/bin/test_wav.py](paddlespeech/s2t/exps/deepspeech2/bin/test_wav.py)
- [paddlespeech/s2t/exps/deepspeech2/bin/train.py](paddlespeech/s2t/exps/deepspeech2/bin/train.py)
- [paddlespeech/s2t/exps/u2/bin/train.py](paddlespeech/s2t/exps/u2/bin/train.py)
- [paddlespeech/s2t/exps/u2_kaldi/bin/train.py](paddlespeech/s2t/exps/u2_kaldi/bin/train.py)
- [paddlespeech/s2t/exps/u2_st/bin/export.py](paddlespeech/s2t/exps/u2_st/bin/export.py)
- [paddlespeech/s2t/exps/u2_st/bin/train.py](paddlespeech/s2t/exps/u2_st/bin/train.py)
- [paddlespeech/s2t/training/trainer.py](paddlespeech/s2t/training/trainer.py)

</details>



This document describes the process of training and evaluating Automatic Speech Recognition (ASR) models in PaddleSpeech. It covers the technical implementation of the `Trainer` and `Tester` classes, the training loop, validation, checkpointing, and evaluation procedures for datasets like AISHELL, LibriSpeech, and WenetSpeech.

## Training and Evaluation Workflow

The ASR training and evaluation workflow is orchestrated through shell scripts (typically `run.sh`) that divide the process into stages.

```mermaid
graph TD
    subgraph "ASR Training & Evaluation Workflow"
        Prepare["Data Preparation (Stage 0)"]
        Train["Model Training (Stage 1)"]
        Average["Model Averaging (Stage 2)"]
        Evaluate["Model Evaluation (Stage 3)"]
        Align["CTC Alignment (Stage 4)"]
        Infer["Single File Inference (Stage 5/6)"]
        
        Prepare --> Train
        Train --> Average
        Average --> Evaluate
        Evaluate --> Align
        Evaluate --> Infer
    end
```

1.  **Data Preparation**: Downloads data, calculates CMVN, generates vocabulary, and creates manifest files. [examples/aishell/asr1/README.md:5-7](), [examples/aishell/asr0/README.md:6-8]()
2.  **Model Training**: Executes the training script using specific configurations. [examples/aishell/asr1/README.md:8](), [examples/aishell/asr0/README.md:9]()
3.  **Model Averaging**: Averages the top-K checkpoints to produce a more robust final model. [examples/aishell/asr1/README.md:9](), [examples/aishell/asr0/README.md:10]()
4.  **Model Evaluation**: Computes metrics like CER/WER on test sets. [examples/aishell/asr1/README.md:10](), [examples/aishell/asr0/README.md:11]()
5.  **CTC Alignment**: Generates alignments between audio and text using the final model. [examples/aishell/asr1/README.md:11]()
6.  **Single File Inference**: Performs recognition on a single provided audio file. [examples/aishell/asr1/README.md:12](), [examples/aishell/asr0/README.md:14]()

Sources: [examples/aishell/asr1/README.md:4-12](), [examples/librispeech/asr1/README.md:4-12](), [examples/aishell/asr0/README.md:5-15]()

## The Trainer Framework

The `Trainer` class is the core experiment template in PaddleSpeech. It handles boilerplate logic for output directories, checkpointing, and logging while allowing users to implement model-specific logic.

### Trainer Architecture

```mermaid
classDiagram
    class Trainer {
        +config: CfgNode
        +args: Namespace
        +model: Layer
        +optimizer: Optimizer
        +train_loader: DataLoader
        +valid_loader: DataLoader
        +checkpoint: Checkpoint
        +iteration: int
        +epoch: int
        +setup()
        +run()
        +do_train()
        +train_batch()
        +valid()
        +save()
        +resume_or_scratch()
    }
    class DeepSpeech2Trainer {
        +setup_model()
        +setup_dataloader()
        +train_batch()
    }
    Trainer <|-- DeepSpeech2Trainer
```

The `Trainer` handles:
*   **Initialization**: Sets the device (CPU/GPU/XPU) and random seeds. [paddlespeech/s2t/training/trainer.py:121-138]()
*   **Checkpointing**: Managed by the `Checkpoint` class, tracking `kbest_n` and `latest_n` models. [paddlespeech/s2t/training/trainer.py:131-133]()
*   **Execution**: The `run()` method manages the high-level flow, including resuming from checkpoints and starting the training loop. [paddlespeech/s2t/training/trainer.py:238-254]()

Sources: [paddlespeech/s2t/training/trainer.py:45-138](), [paddlespeech/s2t/exps/deepspeech2/bin/train.py:17]()

## Training Process and Loop

The training loop is implemented in `do_train`. It iterates through epochs and batches, performing forward/backward passes and updating metrics.

### Data Flow in Training

```mermaid
graph LR
    subgraph "Data Flow"
        Loader["DataLoader"] --> Batch["Batch Data"]
        Batch --> Model["Model Forward"]
        Model --> Loss["Loss Calculation"]
        Loss --> Backward["Backward Pass"]
        Backward --> Optimizer["Optimizer Update"]
        Optimizer --> Metrics["Metric Update (Log)"]
    end
```

1.  **Batch Processing**: The `train_batch` method (implemented in subclasses) defines the forward pass and loss computation. [paddlespeech/s2t/training/trainer.py:68-71]()
2.  **Validation**: Triggered by `valid_interval`, the `valid()` method evaluates the model on the validation set to monitor convergence. [paddlespeech/s2t/training/trainer.py:64-67]()
3.  **Checkpoint Saving**: Models and optimizer states are saved periodically. If a `scaler` is present (for mixed precision), its state is also saved. [paddlespeech/s2t/training/trainer.py:194-201]()

Sources: [paddlespeech/s2t/training/trainer.py:276-343](), [examples/aishell/asr0/local/train.sh:33-45]()

## Model Averaging

To improve generalization, PaddleSpeech employs model averaging of the $K$ best checkpoints (usually based on validation loss).

```bash
# Example: Average the 20 best models
avg.sh best exp/${ckpt}/checkpoints 20
```

This script (defined in `path.sh`) iterates through the top checkpoints and averages their parameters to produce a single `avg_K` checkpoint used for final evaluation. [examples/aishell/asr1/run.sh:31-33](), [examples/librispeech/asr1/README.md:110-117]()

Sources: [examples/aishell/asr1/run.sh:31-33](), [examples/aishell/asr0/README.md:119-126]()

## Evaluation and Testing

Evaluation is handled by `Tester` classes (e.g., `DeepSpeech2Tester`, `U2Tester`). These classes load the averaged checkpoints and run inference on test manifests.

### Evaluation Procedures

*   **Decoding Methods**: Support for `ctc_greedy_search`, `ctc_prefix_beam_search`, `attention`, and `attention_rescoring`. [examples/wenetspeech/asr1/RESULTS.md:7-10]()
*   **Metrics**: The primary metric is CER (Character Error Rate) for Chinese datasets (AISHELL, WenetSpeech) and WER (Word Error Rate) for English (LibriSpeech). [examples/wenetspeech/asr1/RESULTS.md:5]()
*   **Static Graph Evaluation**: After exporting a model to a static graph (JIT), a `test_export.py` script is used to verify that the inference results match the dynamic graph model. [paddlespeech/s2t/exps/deepspeech2/bin/test_export.py:22-26]()

### Single Audio Inference
The `test_wav.py` script provides a streamlined path for inferring a single file. It utilizes `Transformation` for preprocessing (e.g., Fbank extraction) and `TextFeaturizer` for decoding tokens back to text. [paddlespeech/s2t/exps/deepspeech2/bin/test_wav.py:42-49](), [paddlespeech/s2t/exps/deepspeech2/bin/test_wav.py:75-84]()

Sources: [paddlespeech/s2t/exps/deepspeech2/bin/test_wav.py:36-85](), [examples/wenetspeech/asr1/RESULTS.md:3-14](), [paddlespeech/s2t/exps/deepspeech2/bin/test_export.py:17-26]()

## Dataset-Specific Training Scripts

Each dataset example (AISHELL, LibriSpeech, WenetSpeech) follows a consistent structure for training and evaluation:

| Dataset | Config Example | Primary Metric | Script |
| :--- | :--- | :--- | :--- |
| **AISHELL** | `conf/conformer.yaml` | CER | `examples/aishell/asr1/run.sh` |
| **LibriSpeech** | `conf/u2_conformer.yaml` | WER | `examples/librispeech/asr1/run.sh` |
| **WenetSpeech** | `conf/chunk_conformer.yaml` | CER | `examples/wenetspeech/asr1/run.sh` |

### Multi-GPU Training
Training is typically launched using `paddle.distributed.launch` to utilize multiple GPUs.
```bash
python3 -m paddle.distributed.launch --gpus=${CUDA_VISIBLE_DEVICES} ${BIN_DIR}/train.py \
--ngpu ${ngpu} \
--config ${config_path} \
--output exp/${ckpt_name}
```
Sources: [examples/aishell/asr0/local/train.sh:40-45](), [examples/aishell/asr1/run.sh:25-28]()

## Model Export
Exporting a model converts the dynamic graph to a static graph for optimized inference. This is handled by `export.py`, which calls `run_export()` on the model instance. [paddlespeech/s2t/exps/deepspeech2/bin/export.py:22-26]()

Sources: [paddlespeech/s2t/exps/deepspeech2/bin/export.py:17-26](), [examples/aishell/asr0/run.sh:41-44]()

---

# Page: Online Streaming ASR

# Online Streaming ASR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/custom_streaming_asr/README.md](demos/custom_streaming_asr/README.md)
- [demos/custom_streaming_asr/README_cn.md](demos/custom_streaming_asr/README_cn.md)
- [demos/custom_streaming_asr/path.sh](demos/custom_streaming_asr/path.sh)
- [demos/custom_streaming_asr/websocket_client.sh](demos/custom_streaming_asr/websocket_client.sh)
- [demos/custom_streaming_asr/websocket_server.sh](demos/custom_streaming_asr/websocket_server.sh)
- [docs/source/asr/PPASR_cn.md](docs/source/asr/PPASR_cn.md)
- [docs/topic/ctc/ctc_loss_compare.ipynb](docs/topic/ctc/ctc_loss_compare.ipynb)
- [examples/aishell/asr1/RESULTS.md](examples/aishell/asr1/RESULTS.md)
- [paddlespeech/s2t/__init__.py](paddlespeech/s2t/__init__.py)
- [paddlespeech/s2t/decoders/beam_search/beam_search.py](paddlespeech/s2t/decoders/beam_search/beam_search.py)
- [paddlespeech/s2t/decoders/scorers/ctc.py](paddlespeech/s2t/decoders/scorers/ctc.py)
- [paddlespeech/s2t/exps/u2/bin/test_wav.py](paddlespeech/s2t/exps/u2/bin/test_wav.py)
- [paddlespeech/s2t/exps/u2/model.py](paddlespeech/s2t/exps/u2/model.py)
- [paddlespeech/s2t/frontend/speech.py](paddlespeech/s2t/frontend/speech.py)
- [paddlespeech/s2t/models/u2/u2.py](paddlespeech/s2t/models/u2/u2.py)
- [paddlespeech/s2t/modules/attention.py](paddlespeech/s2t/modules/attention.py)
- [paddlespeech/s2t/modules/conformer_convolution.py](paddlespeech/s2t/modules/conformer_convolution.py)
- [paddlespeech/s2t/modules/decoder.py](paddlespeech/s2t/modules/decoder.py)
- [paddlespeech/s2t/modules/decoder_layer.py](paddlespeech/s2t/modules/decoder_layer.py)
- [paddlespeech/s2t/modules/embedding.py](paddlespeech/s2t/modules/embedding.py)
- [paddlespeech/s2t/modules/encoder.py](paddlespeech/s2t/modules/encoder.py)
- [paddlespeech/s2t/modules/encoder_layer.py](paddlespeech/s2t/modules/encoder_layer.py)
- [paddlespeech/s2t/modules/loss.py](paddlespeech/s2t/modules/loss.py)
- [paddlespeech/s2t/modules/mask.py](paddlespeech/s2t/modules/mask.py)
- [paddlespeech/s2t/modules/positionwise_feed_forward.py](paddlespeech/s2t/modules/positionwise_feed_forward.py)
- [paddlespeech/s2t/modules/subsampling.py](paddlespeech/s2t/modules/subsampling.py)
- [paddlespeech/s2t/utils/dynamic_import.py](paddlespeech/s2t/utils/dynamic_import.py)
- [paddlespeech/server/engine/acs/__init__.py](paddlespeech/server/engine/acs/__init__.py)
- [paddlespeech/server/engine/acs/python/__init__.py](paddlespeech/server/engine/acs/python/__init__.py)
- [paddlespeech/server/engine/asr/online/__init__.py](paddlespeech/server/engine/asr/online/__init__.py)
- [paddlespeech/server/engine/asr/online/ctc_search.py](paddlespeech/server/engine/asr/online/ctc_search.py)
- [paddlespeech/server/engine/asr/online/python/asr_engine.py](paddlespeech/server/engine/asr/online/python/asr_engine.py)
- [paddlespeech/server/tests/asr/online/README.md](paddlespeech/server/tests/asr/online/README.md)
- [paddlespeech/server/tests/asr/online/README_cn.md](paddlespeech/server/tests/asr/online/README_cn.md)
- [paddlespeech/server/tests/asr/online/microphone_client.py](paddlespeech/server/tests/asr/online/microphone_client.py)
- [paddlespeech/server/utils/buffer.py](paddlespeech/server/utils/buffer.py)
- [paddlespeech/server/utils/vad.py](paddlespeech/server/utils/vad.py)
- [paddlespeech/server/ws/api.py](paddlespeech/server/ws/api.py)

</details>



This page documents PaddleSpeech's online streaming automatic speech recognition implementation. Streaming ASR processes audio in chunks as it arrives, enabling real-time transcription with low latency. The system uses chunk-based processing, cache management, CTC prefix beam search, endpoint detection, and WebSocket-based service deployment.

## Overview

PaddleSpeech implements online ASR using a unified streaming and non-streaming two-pass end-to-end model architecture (`U2Model`). This design allows the same model to be used in both streaming and non-streaming modes, providing flexibility for different application scenarios.

The online ASR system supports:
- Progressive chunk-based processing of audio.
- Multiple encoder architectures (Conformer, Transformer, Squeezeformer).
- Various decoding strategies with different latency-accuracy trade-offs.
- WebSocket-based client-server deployment.

Sources:
- [paddlespeech/s2t/models/u2/u2.py:16-19]()
- [paddlespeech/server/engine/asr/online/python/asr_engine.py:106-120]()

## Architecture

The online ASR system is built around the `U2Model` architecture, which supports both streaming and non-streaming modes through a unified design.

### U2Model Architecture

```mermaid
graph TB
    subgraph "U2Model Components [paddlespeech/s2t/models/u2/u2.py]"
        Input["Audio Input (chunks)"] --> Frontend["Frontend Processing<br>Feature Extraction"]
        Frontend --> Encoder["Encoder [BaseEncoder]<br>(Conformer/Transformer)"]
        Encoder --> CTCModule["CTC Module [CTCDecoderBase]"]
        Encoder --> ATT["Attention Decoder [TransformerDecoder]"]
        
        CTCModule --> CTCD["CTC Decoding"]
        ATT --> ATTD["Attention Decoding"]
        
        CTCD --> Rescoring["Attention Rescoring<br>(optional)"]
        ATTD --> Rescoring
        
        Rescoring --> Output["Text Output"]
        CTCD -.-> |"Without rescoring"| Output
    end
    
    subgraph "Cache Mechanism [paddlespeech/s2t/modules/encoder.py]"
        Encoder --> attCache["Attention Cache<br>(key & value states)"]
        Encoder --> cnnCache["CNN Cache<br>(for Conformer)"]
        attCache --> |"Next chunk"| Encoder
        cnnCache --> |"Next chunk"| Encoder
    end
```

The model processes incoming audio in chunks and maintains context across chunks through cache mechanisms. The encoder extracts features from audio chunks, which are then decoded using CTC decoding, attention decoding, or a combination of both through attention rescoring.

Sources:
- [paddlespeech/s2t/models/u2/u2.py:66-101]()
- [paddlespeech/s2t/modules/encoder.py:197-283]()

### Streaming Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Buffer as "ChunkBuffer [paddlespeech/server/utils/buffer.py]"
    participant Handler as "PaddleASRConnectionHanddler"
    participant Encoder as "Encoder [BaseEncoder]"
    participant Searcher as "CTCPrefixBeamSearch"
    participant Endpoint as "OnlineCTCEndpoint"
    
    Client->>Handler: Send binary audio chunk
    Handler->>Buffer: Push audio data
    Buffer->>Handler: Extract frames (window/shift)
    Handler->>Handler: Feature Extraction (Fbank)
    Handler->>Encoder: forward_chunk(xs, offset, cache)
    Encoder->>Encoder: Update att_cache & cnn_cache
    Encoder->>Handler: Return encoder_out
    Handler->>Searcher: search(ctc_probs)
    Searcher->>Handler: Return hyps (partial result)
    Handler->>Endpoint: Check for endpoint detection
    Endpoint->>Handler: Signal endpoint if detected
    Handler->>Client: Send JSON partial/final result
    
    Note over Handler,Endpoint: If endpoint detected and<br>continuous_decoding=True,<br>reset_continuous_decoding()
```

In streaming mode, audio is processed chunk-by-chunk with state maintained between chunks. The system can detect endpoints (ends of utterances) and optionally continue decoding for the next utterance.

Sources:
- [paddlespeech/server/engine/asr/online/python/asr_engine.py:203-261]()
- [paddlespeech/server/engine/asr/online/python/asr_engine.py:264-345]()
- [paddlespeech/server/utils/buffer.py:25-87]()

## Key Components

### 1. Encoder Architectures

The system supports multiple encoder architectures optimized for streaming, defined in `paddlespeech/s2t/modules/encoder.py`.

#### Conformer Encoder
The `ConformerEncoder` combines convolution and self-attention. It's particularly effective for streaming ASR due to its causal convolution modules and relative positional encoding.

Sources:
- [paddlespeech/s2t/modules/encoder.py:424-517]()
- [paddlespeech/s2t/modules/conformer_convolution.py:34-191]()
- [paddlespeech/s2t/modules/encoder_layer.py:132-374]()

### 2. Chunk Buffer Management

The `ChunkBuffer` class in `paddlespeech/server/utils/buffer.py` manages incoming audio data and produces fixed-size frames for the ASR engine.

#### Frame Generation
The buffer calculates frame sizes based on configuration:
- `window_sec = ((window_n - 1) * shift_ms + window_ms) / 1000.0`
- `shift_sec = shift_n * shift_ms / 1000.0`
- `window_bytes = window_sec * sample_rate * sample_width`
- `shift_bytes = shift_sec * sample_rate * sample_width`

Key methods:
- `frame_generator(audio)`: Yields `Frame` objects containing audio data, timestamp, and duration [paddlespeech/server/utils/buffer.py:70-86]().
- `reset()`: Clears buffer state and resets timestamp to 0.0.

#### Encoder Cache Management
The encoder maintains two types of caches for streaming:
- **Attention Cache**: Stores key and value tensors from previous chunks.
- **CNN Cache**: Stores convolutional context for Conformer models.

Cache parameters in `BaseEncoder.forward_chunk()`:
- `decoding_chunk_size`: Number of frames per chunk.
- `num_decoding_left_chunks`: How many previous chunks to retain. `-1` keeps all previous chunks.

Sources:
- [paddlespeech/server/utils/buffer.py:25-87]()
- [paddlespeech/s2t/modules/encoder.py:285-346]()

### 3. CTC Prefix Beam Search

The `CTCPrefixBeamSearch` class in `paddlespeech/server/engine/asr/online/ctc_search.py` implements incremental decoding. It maintains hypotheses across audio chunks and supports Viterbi path tracking for timestamp generation.

Each hypothesis tracks:
- `pb`: Probability of blank-ending path.
- `pnb`: Probability of non-blank-ending path.
- `v_b_s` / `v_nb_s`: Viterbi blank/non-blank scores.
- `times_b` / `times_nb`: Timestamps for blank/non-blank paths.

Token passing rules implemented in `search()`:
- **Blank token**: Merge blank and non-blank paths [paddlespeech/server/engine/asr/online/ctc_search.py:112-123]().
- **Same token**: Update non-blank path, or extend with blank separator [paddlespeech/server/engine/asr/online/ctc_search.py:124-154]().
- **New token**: Create new prefix, track Viterbi path [paddlespeech/server/engine/asr/online/ctc_search.py:155-165]().

Sources:
- [paddlespeech/server/engine/asr/online/ctc_search.py:25-208]()
- [paddlespeech/s2t/models/u2/u2.py:393-506]()

### 4. Endpoint Detection

The `OnlineCTCEndpoint` class detects boundaries to segment continuous audio. It identifies endpoints based on the duration of consecutive CTC blank probabilities exceeding a threshold.

Configuration parameters:
- `blank_threshold`: Minimum blank probability (default: 0.95).
- `min_blank_dur`: Minimum duration of continuous blank frames in milliseconds.

With `continuous_decoding=True`, the `PaddleASRConnectionHanddler` calls `reset_continuous_decoding()` when an endpoint is detected, clearing the model and searcher state for the next utterance [paddlespeech/server/engine/asr/online/python/asr_engine.py:156-167]().

Sources:
- [paddlespeech/server/engine/asr/online/python/asr_engine.py:264-345]()
- [paddlespeech/server/engine/asr/online/ctc_endpoint.py:24-80]()

## WebSocket Service Implementation

PaddleSpeech implements streaming ASR using a WebSocket-based server-client architecture for bidirectional, real-time communication.

### Service Architecture

The `ASRServerExecutor` manages the `ASREngine` and handles the connection lifecycle. The server is typically configured via a YAML file that specifies the `asr_online` engine and its model parameters.

### Custom Streaming ASR Setup

For specific scenarios (e.g., taxi receipt recognition), PaddleSpeech supports custom streaming ASR by replacing the decoding graph (WFST) with customized slots.

Key workflow for custom ASR:
1. Define a `G_with_slot` FST.
2. Create an `address_slot` FST containing specific entities (e.g., rare place names).
3. Perform a replace operation: `G = fstreplace(G_with_slot, address_slot)`.
4. Launch the `websocket_server_main` with the new `graph_path`.

Sources:
- [demos/custom_streaming_asr/README_cn.md:5-18]()
- [demos/custom_streaming_asr/README_cn.md:43-50]()

## Performance Considerations

Latency vs. Accuracy trade-offs are controlled by chunk parameters:

| Parameter | Impact |
|-----------|--------|
| `decoding_chunk_size=16` | Latency is approx. 670ms ((16-1)*4 + 7)*10ms [examples/aishell/asr1/RESULTS.md:12](). |
| `num_decoding_left_chunks=-1` | Best accuracy, uses all historical context. |
| `num_decoding_left_chunks=0` | Lowest latency, no historical context. |

Benchmark results (AISHELL-1):
- Conformer Streaming (`chunk_size=16`): CER ~5.20% (attention_rescoring) [examples/aishell/asr1/RESULTS.md:41]().
- Conformer Non-streaming (`chunk_size=-1`): CER ~4.60% (attention_rescoring) [examples/aishell/asr1/RESULTS.md:52]().

Sources:
- [examples/aishell/asr1/RESULTS.md:1-63]()
- [paddlespeech/s2t/modules/encoder.py:285-346]()

---

# Page: ASR Deployment

# ASR Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/callcenter/asr1/conf/preprocess.yaml](examples/callcenter/asr1/conf/preprocess.yaml)
- [examples/librispeech/asr1/conf/preprocess.yaml](examples/librispeech/asr1/conf/preprocess.yaml)
- [examples/timit/asr1/conf/preprocess.yaml](examples/timit/asr1/conf/preprocess.yaml)
- [examples/tiny/asr1/conf/preprocess.yaml](examples/tiny/asr1/conf/preprocess.yaml)
- [examples/wenetspeech/asr1/README.md](examples/wenetspeech/asr1/README.md)
- [examples/wenetspeech/asr1/conf/chunk_conformer.yaml](examples/wenetspeech/asr1/conf/chunk_conformer.yaml)
- [examples/wenetspeech/asr1/conf/chunk_conformer_u2pp.yaml](examples/wenetspeech/asr1/conf/chunk_conformer_u2pp.yaml)
- [examples/wenetspeech/asr1/conf/preprocess.yaml](examples/wenetspeech/asr1/conf/preprocess.yaml)
- [examples/wenetspeech/asr1/conf/tuning/chunk_decode.yaml](examples/wenetspeech/asr1/conf/tuning/chunk_decode.yaml)
- [examples/wenetspeech/asr1/local/export.sh](examples/wenetspeech/asr1/local/export.sh)
- [examples/wenetspeech/asr1/local/quant.sh](examples/wenetspeech/asr1/local/quant.sh)
- [examples/wenetspeech/asr1/run.sh](examples/wenetspeech/asr1/run.sh)
- [paddlespeech/dataset/s2t/build_vocab.py](paddlespeech/dataset/s2t/build_vocab.py)
- [paddlespeech/dataset/s2t/format_data.py](paddlespeech/dataset/s2t/format_data.py)
- [paddlespeech/s2t/exps/u2/bin/alignment.py](paddlespeech/s2t/exps/u2/bin/alignment.py)
- [paddlespeech/s2t/exps/u2/bin/export.py](paddlespeech/s2t/exps/u2/bin/export.py)
- [paddlespeech/s2t/exps/u2/bin/quant.py](paddlespeech/s2t/exps/u2/bin/quant.py)
- [paddlespeech/s2t/exps/u2/bin/test.py](paddlespeech/s2t/exps/u2/bin/test.py)
- [paddlespeech/s2t/training/cli.py](paddlespeech/s2t/training/cli.py)
- [paddlespeech/s2t/utils/utility.py](paddlespeech/s2t/utils/utility.py)
- [paddlespeech/utils/argparse.py](paddlespeech/utils/argparse.py)
- [runtime/.gitignore](runtime/.gitignore)
- [runtime/CMakeLists.txt](runtime/CMakeLists.txt)
- [runtime/build.sh](runtime/build.sh)
- [runtime/build_android.sh](runtime/build_android.sh)
- [runtime/cmake/glog.cmake](runtime/cmake/glog.cmake)
- [runtime/cmake/gtest.cmake](runtime/cmake/gtest.cmake)
- [runtime/cmake/openfst.cmake](runtime/cmake/openfst.cmake)
- [runtime/cmake/pybind.cmake](runtime/cmake/pybind.cmake)
- [runtime/engine/asr/nnet/u2_nnet.cc](runtime/engine/asr/nnet/u2_nnet.cc)
- [runtime/engine/common/base/log_impl.h](runtime/engine/common/base/log_impl.h)
- [runtime/engine/common/frontend/CMakeLists.txt](runtime/engine/common/frontend/CMakeLists.txt)
- [runtime/engine/kaldi/fstbin/CMakeLists.txt](runtime/engine/kaldi/fstbin/CMakeLists.txt)
- [runtime/engine/vad/interface/CMakeLists.txt](runtime/engine/vad/interface/CMakeLists.txt)
- [runtime/engine/vad/nnet/CMakeLists.txt](runtime/engine/vad/nnet/CMakeLists.txt)
- [utils/pack_model.sh](utils/pack_model.sh)
- [utils/show_results.sh](utils/show_results.sh)

</details>



This page details the technical implementation and procedures for deploying Automatic Speech Recognition (ASR) models within the PaddleSpeech ecosystem. It covers the transition from dynamic training graphs to high-performance static graphs, model quantization, and the C++ runtime environment.

## Model Export and Static Graphs

To achieve production-level performance, PaddleSpeech models are converted from dynamic graphs (used during training) to static graphs for use with the Paddle Inference engine. This process involves the `paddle.jit.save` mechanism.

### Export Procedure
The export process is typically handled by `export.py` scripts within model experiment directories. For U2/U2++ models, the export script fixes the input shapes and converts the model functions into static subgraphs.

```mermaid
graph TD
    subgraph "Python Training Space"
        PKL["Checkpoint (.pdparams)"]
        U2M["U2Model (Dynamic Graph)"]
    end

    subgraph "Export Logic (export.py)"
        LOD["paddle.load()"]
        STS["paddle.jit.to_static()"]
        JITS["paddle.jit.save()"]
    end

    subgraph "Inference Space"
        PDMOD[".pdmodel (Topology)"]
        PDPAR[".pdiparams (Weights)"]
    end

    PKL --> LOD
    LOD --> U2M
    U2M --> STS
    STS --> JITS
    JITS --> PDMOD
    JITS --> PDPAR
```

Key functions targeted for static conversion in U2 models include:
- `forward_encoder_chunk`: Processes streaming audio segments [paddlespeech/s2t/exps/u2/bin/quant.py:118-135]().
- `ctc_activation`: Generates CTC posterior probabilities [paddlespeech/s2t/exps/u2/bin/quant.py:137-144]().
- `forward_attention_decoder`: Performs rescoring [paddlespeech/s2t/exps/u2/bin/quant.py:146-158]().

Sources: [paddlespeech/s2t/exps/u2/bin/quant.py:118-168](), [examples/wenetspeech/asr1/local/export.sh:19-24]()

## Quantization (PTQ)

PaddleSpeech utilizes Post-Training Quantization (PTQ) via the `paddleslim` library to compress models from FP32 to INT8, significantly reducing memory footprint and increasing inference speed on supported hardware.

### Implementation with U2Infer
The `U2Infer` class in `quant.py` manages the calibration process required for PTQ. It runs a small subset of data (calibration set) through the model to calculate the dynamic range of activations.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `paddleslim.PTQ` | Core quantization engine | [paddlespeech/s2t/exps/u2/bin/quant.py:17]() |
| `self.ptq.quantize` | Wraps the model for calibration | [paddlespeech/s2t/exps/u2/bin/quant.py:54-55]() |
| `self.ptq.ptq._convert` | Final conversion to INT8 static model | [paddlespeech/s2t/exps/u2/bin/quant.py:163]() |

Sources: [paddlespeech/s2t/exps/u2/bin/quant.py:30-61](), [examples/wenetspeech/asr1/local/quant.sh:39-59]()

## C++ Runtime (Paddle Inference)

For low-latency deployment, PaddleSpeech provides a C++ runtime located in the `runtime/` directory. This runtime leverages `libpaddle.so` to execute exported static models.

### System Architecture (C++ Space)

```mermaid
classDiagram
    class U2Nnet {
        -shared_ptr~paddle::jit::Layer~ model_
        -paddle::jit::Function forward_encoder_chunk_
        -paddle::jit::Function ctc_activation_
        -paddle::jit::Function forward_attention_decoder_
        +LoadModel(string path)
        +FeedForward(vector~BaseFloat~ features)
        +Warmup()
    }

    class ModelOptions {
        +string model_path
        +int device_id
    }

    U2Nnet --> ModelOptions : uses
    U2Nnet ..> "paddle::jit::Layer" : wraps
```

### Key Runtime Operations
1.  **Model Loading**: The `U2Nnet::LoadModel` function initializes the Paddle Inference kernel and loads the `.pdmodel` and `.pdiparams` files [runtime/engine/asr/nnet/u2_nnet.cc:31-40]().
2.  **Function Mapping**: C++ handles to specific model functions are created using `model_->Function("...")` [runtime/engine/asr/nnet/u2_nnet.cc:48-50]().
3.  **Warmup**: To prevent first-pass latency spikes, the runtime executes dummy tensors through the encoder and decoder during initialization [runtime/engine/asr/nnet/u2_nnet.cc:65-113]().

Sources: [runtime/engine/asr/nnet/u2_nnet.cc:31-63](), [runtime/CMakeLists.txt:143-186]()

## Build System

The C++ deployment components are built using CMake. The build system automatically detects the local PaddlePaddle installation to link against the correct inference libraries.

### CMake Configuration
The `CMakeLists.txt` in the runtime directory performs several critical tasks:
- Detects Python and `pybind11` for potential Python extensions [runtime/CMakeLists.txt:114-138]().
- Executes Python snippets to retrieve Paddle compilation and linking flags (e.g., `-l:libpaddle.so`) [runtime/CMakeLists.txt:143-171]().
- Configures third-party dependencies like `openfst`, `gflags`, and `glog` [runtime/CMakeLists.txt:83-106]().

### Build Commands
Users typically utilize the `build.sh` script to trigger the CMake process with specific flags:
- `WITH_ASR=ON`: Enables ASR engine compilation.
- `WITH_ONNX=ON`: Enables ONNX Runtime support for U2 models.
- `WITH_GPU=OFF`: Toggles between CPU and GPU inference (default is CPU).

Sources: [runtime/build.sh:1-34](), [runtime/CMakeLists.txt:62-79]()

## Model Packaging

Before deployment, models must be packaged with their associated metadata (vocabularies, normalization statistics, and configurations).

The script `utils/pack_model.sh` automates this by creating a compressed archive containing:
- Training configuration (`train.yaml`) [utils/pack_model.sh:44-51]().
- Decoding configuration (`decode.yaml`) [utils/pack_model.sh:52-59]().
- CMVN statistics (`cmvn.ark` or `mean_std.json`) [utils/pack_model.sh:68-75]().
- The model weights/parameters [utils/pack_model.sh:78-95]().

Sources: [utils/pack_model.sh:1-40](), [examples/wenetspeech/asr1/README.md:1-20]()

---

# Page: Self-Supervised & Whisper Models

# Self-Supervised & Whisper Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio/paddleaudio/utils/tensor_utils.py](audio/paddleaudio/utils/tensor_utils.py)
- [demos/speech_ssl/README.md](demos/speech_ssl/README.md)
- [demos/speech_ssl/README_cn.md](demos/speech_ssl/README_cn.md)
- [demos/whisper/README.md](demos/whisper/README.md)
- [demos/whisper/README_cn.md](demos/whisper/README_cn.md)
- [demos/whisper/run.sh](demos/whisper/run.sh)
- [examples/librispeech/asr5/README.md](examples/librispeech/asr5/README.md)
- [examples/librispeech/asr5/RESULTS.md](examples/librispeech/asr5/RESULTS.md)
- [examples/librispeech/asr5/local/test.sh](examples/librispeech/asr5/local/test.sh)
- [examples/librispeech/asr5/run.sh](examples/librispeech/asr5/run.sh)
- [paddlespeech/cli/ssl/infer.py](paddlespeech/cli/ssl/infer.py)
- [paddlespeech/cli/whisper/__init__.py](paddlespeech/cli/whisper/__init__.py)
- [paddlespeech/cli/whisper/infer.py](paddlespeech/cli/whisper/infer.py)
- [paddlespeech/resource/model_alias.py](paddlespeech/resource/model_alias.py)
- [paddlespeech/s2t/decoders/scorers/ctc_prefix_score.py](paddlespeech/s2t/decoders/scorers/ctc_prefix_score.py)
- [paddlespeech/s2t/decoders/scorers/scorer_interface.py](paddlespeech/s2t/decoders/scorers/scorer_interface.py)
- [paddlespeech/s2t/exps/wav2vec2/bin/test.py](paddlespeech/s2t/exps/wav2vec2/bin/test.py)
- [paddlespeech/s2t/exps/wav2vec2/bin/test_wav.py](paddlespeech/s2t/exps/wav2vec2/bin/test_wav.py)
- [paddlespeech/s2t/exps/wav2vec2/bin/train.py](paddlespeech/s2t/exps/wav2vec2/bin/train.py)
- [paddlespeech/s2t/exps/wav2vec2/model.py](paddlespeech/s2t/exps/wav2vec2/model.py)
- [paddlespeech/s2t/exps/wavlm/bin/test.py](paddlespeech/s2t/exps/wavlm/bin/test.py)
- [paddlespeech/s2t/exps/wavlm/bin/test_wav.py](paddlespeech/s2t/exps/wavlm/bin/test_wav.py)
- [paddlespeech/s2t/exps/wavlm/bin/train.py](paddlespeech/s2t/exps/wavlm/bin/train.py)
- [paddlespeech/s2t/exps/whisper/test_wav.py](paddlespeech/s2t/exps/whisper/test_wav.py)
- [paddlespeech/s2t/models/hubert/hubert_ASR.py](paddlespeech/s2t/models/hubert/hubert_ASR.py)
- [paddlespeech/s2t/models/lm/transformer.py](paddlespeech/s2t/models/lm/transformer.py)
- [paddlespeech/s2t/models/wav2vec2/modules/VanillaNN.py](paddlespeech/s2t/models/wav2vec2/modules/VanillaNN.py)
- [paddlespeech/s2t/models/wav2vec2/modules/activations.py](paddlespeech/s2t/models/wav2vec2/modules/activations.py)
- [paddlespeech/s2t/models/wav2vec2/modules/containers.py](paddlespeech/s2t/models/wav2vec2/modules/containers.py)
- [paddlespeech/s2t/models/wav2vec2/modules/linear.py](paddlespeech/s2t/models/wav2vec2/modules/linear.py)
- [paddlespeech/s2t/models/wav2vec2/modules/modeling_outputs.py](paddlespeech/s2t/models/wav2vec2/modules/modeling_outputs.py)
- [paddlespeech/s2t/models/wav2vec2/modules/modeling_wav2vec2.py](paddlespeech/s2t/models/wav2vec2/modules/modeling_wav2vec2.py)
- [paddlespeech/s2t/models/wav2vec2/modules/normalization.py](paddlespeech/s2t/models/wav2vec2/modules/normalization.py)
- [paddlespeech/s2t/models/wav2vec2/processing/signal_processing.py](paddlespeech/s2t/models/wav2vec2/processing/signal_processing.py)
- [paddlespeech/s2t/models/wav2vec2/processing/speech_augmentation.py](paddlespeech/s2t/models/wav2vec2/processing/speech_augmentation.py)
- [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py](paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py)
- [paddlespeech/s2t/models/wavlm/__init__.py](paddlespeech/s2t/models/wavlm/__init__.py)
- [paddlespeech/s2t/models/wavlm/modules/functional.py](paddlespeech/s2t/models/wavlm/modules/functional.py)
- [paddlespeech/s2t/models/wavlm/modules/modules.py](paddlespeech/s2t/models/wavlm/modules/modules.py)
- [paddlespeech/s2t/models/wavlm/wavlm_asr.py](paddlespeech/s2t/models/wavlm/wavlm_asr.py)
- [paddlespeech/s2t/models/wavlm/wavlm_paddle.py](paddlespeech/s2t/models/wavlm/wavlm_paddle.py)
- [paddlespeech/s2t/models/whisper/__init__.py](paddlespeech/s2t/models/whisper/__init__.py)
- [paddlespeech/s2t/models/whisper/tokenizer.py](paddlespeech/s2t/models/whisper/tokenizer.py)
- [paddlespeech/s2t/models/whisper/utils.py](paddlespeech/s2t/models/whisper/utils.py)
- [paddlespeech/s2t/models/whisper/whisper.py](paddlespeech/s2t/models/whisper/whisper.py)
- [paddlespeech/s2t/utils/tensor_utils.py](paddlespeech/s2t/utils/tensor_utils.py)

</details>



This page documents the integration of Self-Supervised Learning (SSL) models and the Whisper architecture within PaddleSpeech. These models provide robust feature representations and high-performance multilingual capabilities for Automatic Speech Recognition (ASR) and Speech Translation (ST).

## 1. Self-Supervised Learning Models

PaddleSpeech supports several state-of-the-art SSL models, including **Wav2Vec2**, **HuBERT**, and **WavLM**. These models are typically used in two ways: as a frozen feature extractor or as a backbone for fine-tuning on downstream ASR tasks.

### 1.1 Wav2Vec2 Implementation
The Wav2Vec2 implementation consists of a feature extractor (convolutional layers) and a Transformer-based context network. In PaddleSpeech, `Wav2vec2ASR` wraps these components for end-to-end ASR.

*   **Core Class**: `Wav2vec2ASR` [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:36-58]()
*   **Key Components**:
    *   `Wav2Vec2Model`: The main backbone for processing raw waveforms [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:43]().
    *   `VanillaNN`: An encoder layer that maps SSL features to the output dimension [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:54]().
    *   `CTCDecoderBase`: Provides CTC loss calculation and decoding logic [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:55]().

### 1.2 WavLM and HuBERT
WavLM extends SSL by incorporating gated relative position bias and masked speech prediction to better handle non-speech tasks and noisy environments.

*   **WavLM Backbone**: `WavLM` [paddlespeech/s2t/models/wavlm/wavlm_paddle.py:151-166]() handles gated relative position encoding.
*   **WavLM ASR Wrapper**: `WavLMASR` [paddlespeech/resource/model_alias.py:28]() is registered for ASR tasks.
*   **HuBERT**: Similar to Wav2Vec2 but uses a k-means clustering objective for pre-training [paddlespeech/resource/model_alias.py:26-27]().

### 1.3 Data Flow and Augmentation
SSL models in PaddleSpeech often use specific augmentation techniques like `SpecAugment` applied directly to the latent representations [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:70-73]().

**SSL Model Data Flow Diagram**

```mermaid
graph TD
    subgraph "Input Space"
        WAV["Raw Audio (16kHz)"]
    end

    subgraph "Code Entity: Wav2vec2ASR"
        FE["Wav2Vec2Model (Feature Extractor)"]
        CTX["Wav2Vec2Model (Transformer Context)"]
        AUG["SpecAugment [paddlespeech/s2t/models/wav2vec2/processing/speech_augmentation.py]"]
        ENC["VanillaNN [paddlespeech/s2t/models/wav2vec2/modules/VanillaNN.py]"]
        CTC["CTCDecoderBase [paddlespeech/s2t/modules/ctc.py]"]
    end

    WAV --> FE
    FE --> CTX
    CTX --> AUG
    AUG --> ENC
    ENC --> CTC
    CTC --> OUT["ASR Transcription"]
```

**Sources:**
- [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:36-81]()
- [paddlespeech/s2t/models/wavlm/wavlm_paddle.py:151-166]()
- [paddlespeech/s2t/models/wav2vec2/processing/speech_augmentation.py:38-70]()

---

## 2. Whisper Model Architecture

Whisper is a transformer-based encoder-decoder model trained on vast amounts of multilingual data. PaddleSpeech implements the full Whisper pipeline, including the unique multi-task decoding strategy.

### 2.1 Model Components
The architecture is divided into a convolutional audio encoder and a transformer decoder that handles multiple tasks (transcription, translation, timestamping).

*   **AudioEncoder**: Processes Mel-spectrograms through 1D convolutions with a stride of 2 [paddlespeech/s2t/models/whisper/whisper.py:176-192]().
*   **TextDecoder**: A transformer decoder that uses cross-attention to attend to encoder states [paddlespeech/s2t/models/whisper/whisper.py:214-230]().
*   **MultiHeadAttention**: Custom implementation supporting Key-Value (KV) caching for efficient inference [paddlespeech/s2t/models/whisper/whisper.py:79-107]().

### 2.2 Tokenization and Task Control
Whisper uses a specialized `Tokenizer` that manages "Special Tokens" to control the model's behavior, such as language identification and task selection (transcribe vs. translate).

*   **Special Tokens**: `<|startoftranscript|>`, `<|en|>`, `<|zh|>`, `<|transcribe|>`, `<|translate|>` [paddlespeech/s2t/models/whisper/tokenizer.py:156-165]().
*   **SOT Sequence**: The Start-Of-Transcript sequence is constructed based on the desired language and task [paddlespeech/s2t/models/whisper/tokenizer.py:160-167]().

**Whisper System Entity Relationship**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Task["Transcription / Translation"]
        Lang["Multilingual Input"]
    end

    subgraph "Code Entity Space"
        EXE["WhisperExecutor [paddlespeech/cli/whisper/infer.py]"]
        MODEL["Whisper Class [paddlespeech/s2t/models/whisper/whisper.py]"]
        TOK["Tokenizer [paddlespeech/s2t/models/whisper/tokenizer.py]"]
        MEL["log_mel_spectrogram [paddlespeech/s2t/models/whisper/audio.py]"]
    end

    Task --> EXE
    Lang --> EXE
    EXE --> MEL
    MEL --> MODEL
    EXE --> TOK
    TOK --> MODEL
    MODEL --> RES["Text Output"]
```

**Sources:**
- [paddlespeech/s2t/models/whisper/whisper.py:49-230]()
- [paddlespeech/s2t/models/whisper/tokenizer.py:141-168]()
- [paddlespeech/cli/whisper/infer.py:48-149]()

---

## 3. Training and Inference

### 3.1 SSL Fine-tuning (Wav2Vec2)
The `Wav2Vec2ASRTrainer` manages the training loop for SSL models. It supports freezing the backbone to train only the ASR head.

*   **Freezing Backbone**: Controlled via `config.freeze_wav2vec2` [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:49-53]().
*   **Gradient Clipping**: Implements a custom `clip_grad_norm_` to stabilize SSL training [paddlespeech/s2t/exps/wav2vec2/model.py:53-134]().
*   **Dataloader**: Uses `DataLoaderFactory` and can integrate with SpeechBrain-style data pipelines [paddlespeech/s2t/exps/wav2vec2/model.py:179-183]().

### 3.2 CLI Inference
Both SSL and Whisper models are accessible via the PaddleSpeech CLI.

| Command | Executor Class | Supported Models | Tasks |
| :--- | :--- | :--- | :--- |
| `paddlespeech ssl` | `SSLExecutor` | wav2vec2, hubert, wavlm | asr, vector |
| `paddlespeech whisper` | `WhisperExecutor` | whisper (tiny to large) | transcribe, translate |

**Key Inference Functions:**
*   `SSLExecutor._init_from_path`: Loads configuration and checkpoints for SSL models [paddlespeech/cli/ssl/infer.py:124-180]().
*   `WhisperExecutor.infer`: Handles the audio preprocessing and model call for Whisper [paddlespeech/cli/whisper/infer.py:228-260]().

### 3.3 Decoding Methods
SSL models primarily support CTC-based decoding:
1.  **CTC Greedy Search**: Takes the most likely token at each timestamp [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:99-127]().
2.  **CTC Prefix Beam Search**: Explores multiple paths for better accuracy [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:131-157]().

**Sources:**
- [paddlespeech/s2t/exps/wav2vec2/model.py:137-183]()
- [paddlespeech/cli/ssl/infer.py:44-94]()
- [paddlespeech/cli/whisper/infer.py:48-118]()
- [paddlespeech/s2t/models/wav2vec2/wav2vec2_ASR.py:84-162]()

---

# Page: Text-to-Speech (TTS)

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tts/quick_start.md](docs/source/tts/quick_start.md)
- [docs/source/tts/quick_start_cn.md](docs/source/tts/quick_start_cn.md)
- [examples/aishell3/README.md](examples/aishell3/README.md)
- [examples/aishell3/tts3/README.md](examples/aishell3/tts3/README.md)
- [examples/aishell3/vc0/README.md](examples/aishell3/vc0/README.md)
- [examples/aishell3/vc1/README.md](examples/aishell3/vc1/README.md)
- [examples/aishell3/vc2/README.md](examples/aishell3/vc2/README.md)
- [examples/aishell3/vc2/conf/default.yaml](examples/aishell3/vc2/conf/default.yaml)
- [examples/aishell3/vc2/local/preprocess.sh](examples/aishell3/vc2/local/preprocess.sh)
- [examples/aishell3/vc2/local/synthesize.sh](examples/aishell3/vc2/local/synthesize.sh)
- [examples/aishell3/vc2/local/train.sh](examples/aishell3/vc2/local/train.sh)
- [examples/aishell3/vc2/local/voice_cloning.sh](examples/aishell3/vc2/local/voice_cloning.sh)
- [examples/aishell3/vc2/path.sh](examples/aishell3/vc2/path.sh)
- [examples/aishell3/vc2/run.sh](examples/aishell3/vc2/run.sh)
- [examples/aishell3/voc1/README.md](examples/aishell3/voc1/README.md)
- [examples/csmsc/README.md](examples/csmsc/README.md)
- [examples/csmsc/tts2/README.md](examples/csmsc/tts2/README.md)
- [examples/csmsc/tts3/README.md](examples/csmsc/tts3/README.md)
- [examples/csmsc/tts3/README_cn.md](examples/csmsc/tts3/README_cn.md)
- [examples/csmsc/tts3/local/inference.sh](examples/csmsc/tts3/local/inference.sh)
- [examples/csmsc/voc1/README.md](examples/csmsc/voc1/README.md)
- [examples/csmsc/voc3/README.md](examples/csmsc/voc3/README.md)
- [examples/ljspeech/README.md](examples/ljspeech/README.md)
- [examples/ljspeech/tts0/README.md](examples/ljspeech/tts0/README.md)
- [examples/ljspeech/tts1/README.md](examples/ljspeech/tts1/README.md)
- [examples/ljspeech/tts3/README.md](examples/ljspeech/tts3/README.md)
- [examples/ljspeech/voc1/README.md](examples/ljspeech/voc1/README.md)
- [examples/vctk/README.md](examples/vctk/README.md)
- [examples/vctk/tts3/README.md](examples/vctk/tts3/README.md)
- [examples/vctk/voc1/README.md](examples/vctk/voc1/README.md)
- [paddlespeech/t2s/exps/inference.py](paddlespeech/t2s/exps/inference.py)
- [paddlespeech/t2s/exps/inference_streaming.py](paddlespeech/t2s/exps/inference_streaming.py)
- [paddlespeech/t2s/exps/ort_predict.py](paddlespeech/t2s/exps/ort_predict.py)
- [paddlespeech/t2s/exps/ort_predict_e2e.py](paddlespeech/t2s/exps/ort_predict_e2e.py)
- [paddlespeech/t2s/exps/ort_predict_streaming.py](paddlespeech/t2s/exps/ort_predict_streaming.py)
- [paddlespeech/t2s/exps/speedyspeech/train.py](paddlespeech/t2s/exps/speedyspeech/train.py)
- [paddlespeech/t2s/exps/syn_utils.py](paddlespeech/t2s/exps/syn_utils.py)
- [paddlespeech/t2s/exps/synthesize.py](paddlespeech/t2s/exps/synthesize.py)
- [paddlespeech/t2s/exps/synthesize_e2e.py](paddlespeech/t2s/exps/synthesize_e2e.py)
- [paddlespeech/t2s/exps/synthesize_streaming.py](paddlespeech/t2s/exps/synthesize_streaming.py)
- [paddlespeech/t2s/exps/voice_cloning.py](paddlespeech/t2s/exps/voice_cloning.py)

</details>



## Overview

PaddleSpeech provides a Text-to-Speech (TTS) system that converts input text into synthesized speech audio. The system implements a three-stage pipeline architecture and supports multiple languages (Chinese, English, Cantonese, mixed language), multi-speaker synthesis, and voice cloning capabilities.

Users can interact with the TTS system through:
- Command-line synthesis scripts ([paddlespeech/t2s/exps/synthesize_e2e.py]())
- Python API via executor classes
- HTTP/WebSocket server deployment
- Static inference and ONNX runtime ([paddlespeech/t2s/exps/inference.py](), [paddlespeech/t2s/exps/ort_predict_e2e.py]())

## Three-Stage Pipeline Architecture

The TTS pipeline consists of three sequential stages, each handled by specialized components:

**Pipeline: Text → Text Frontend → Acoustic Model → Vocoder → Audio**

```mermaid
graph LR
    InputText["Input Text<br/>(str)"] --> get_frontend["get_frontend()<br/>syn_utils.py:26"]
    get_frontend --> Frontend["Frontend Instance<br/>zh_frontend.Frontend<br/>en_frontend.English<br/>mix_frontend.MixFrontend"]
    Frontend --> PhoneIDs["Phone IDs<br/>(paddle.Tensor)"]
    PhoneIDs --> get_am_inference["get_am_inference()<br/>syn_utils.py:25"]
    get_am_inference --> AM["AM Inference<br/>FastSpeech2Inference<br/>SpeedySpeechInference<br/>Tacotron2Inference"]
    AM --> MelSpec["Mel Spectrogram<br/>(paddle.Tensor)"]
    MelSpec --> get_voc_inference["get_voc_inference()<br/>syn_utils.py:29"]
    get_voc_inference --> Vocoder["Vocoder Inference<br/>PWGInference<br/>HiFiGANInference<br/>MelGANInference"]
    Vocoder --> Waveform["Waveform<br/>(numpy.ndarray)"]
```

**Stage 1: Text Frontend** - Converts raw text to phoneme ID sequences. It handles normalization, G2P, and language-specific prosody rules. For details, see [Text Frontend](#4.2).

**Stage 2: Acoustic Model (AM)** - Generates mel spectrograms from phoneme sequences. Supported models include FastSpeech2, SpeedySpeech, and Tacotron2. For details, see [Acoustic Models & Vocoders](#4.1).

**Stage 3: Vocoder** - Converts mel spectrograms to audio waveforms. Supported vocoders include Parallel WaveGAN, HiFiGAN, and MB-MelGAN. For details, see [Acoustic Models & Vocoders](#4.1).

Sources:
- [paddlespeech/t2s/exps/synthesize_e2e.py:49-78]()
- [paddlespeech/t2s/exps/syn_utils.py:48-92]()
- [paddlespeech/t2s/exps/syn_utils.py:37-41]()

## Text Frontend

The text frontend converts raw text strings into phoneme ID sequences suitable for acoustic model input. Implementation is in `paddlespeech.t2s.frontend` with language-specific modules.

**Frontend Processing Flow (Chinese Example)**

```mermaid
graph TD
    RawText["Input: '你好世界'"] --> TextNormalizer["TextNormalizer<br/>zh_normalization.TextNormalizer"]
    TextNormalizer --> NormText["Normalized: '你好世界'"]
    NormText --> G2P["G2P Conversion<br/>pypinyin/g2pM/G2PWOnnxConverter"]
    G2P --> Pinyin["Pinyin: ni3 hao3 shi4 jie4"]
    Pinyin --> ToneSandhi["ToneSandhi.modified_tone()"]
    ToneSandhi --> Finals["Finals with tone: i3 ao3 i4 ie4"]
    Finals --> PhoneSplit["_get_phone_tone()"]
    PhoneSplit --> Phones["Phones: n i ao sh i j ie"]
    PhoneSplit --> Tones["Tones: 0 3 3 0 4 0 4"]
    Phones --> P2ID["_p2id()"]
    Tones --> T2ID["_t2id()"]
    P2ID --> PhoneIDs["Phone IDs: [249, 153, 100, ...]"]
    T2ID --> ToneIDs["Tone IDs: [0, 3, 3, 0, 4, 0, 4]"]
```

### Language-Specific Frontends

| Frontend Class | Language | G2P Method | Key Features |
|----------------|----------|------------|--------------|
| `Frontend` | Chinese (Mandarin) | pypinyin / g2pM / G2pW | Tone sandhi, erhua, polyphonic disambiguation |
| `English` | English | G2p_en | Phoneme vocabulary from CMU dict |
| `MixFrontend` | Chinese + English | Combines zh + en | Auto language detection via `split_by_lang()` |
| `CantonFrontend` | Cantonese | ToJyutping | Jyutping romanization system |
| `SingFrontend` | Singing (Chinese) | Custom | Note/duration/slur support for singing voice |

For more details on text preprocessing and SSML support, see [Text Frontend](#4.2).

Sources:
- [paddlespeech/t2s/exps/syn_utils.py:37-41]()
- [paddlespeech/t2s/exps/synthesize_e2e.py:50-55]()

## Acoustic Models & Vocoders

Acoustic models convert phoneme ID sequences to mel spectrograms (80-dim features), while Vocoders reconstruct the waveform from these features.

**Model Selection via `model_alias` Dictionary**

The `model_alias` dict ([paddlespeech/t2s/exps/syn_utils.py:48-92]()) maps model names to implementation classes:

| Model Name | Class | Type | Characteristics |
|------------|-------|------|-----------------|
| `fastspeech2` | `FastSpeech2` / `FastSpeech2Inference` | Non-autoregressive | Fast, stable, multi-speaker support |
| `speedyspeech` | `SpeedySpeech` / `SpeedySpeechInference` | Non-autoregressive | Lightweight, CNN-based, uses Tone IDs |
| `tacotron2` | `Tacotron2` / `Tacotron2Inference` | Autoregressive | Attention-based, sequential generation |
| `diffsinger` | `DiffSinger` / `DiffSingerInference` | Diffusion-based | Singing voice synthesis with note/duration control |
| `pwgan` | `PWGGenerator` / `PWGInference` | GAN | Fast waveform generation |
| `hifigan` | `HiFiGANGenerator` / `HiFiGANInference` | GAN | High-fidelity audio quality |

For details on architecture and specific use cases, see [Acoustic Models & Vocoders](#4.1).

Sources:
- [paddlespeech/t2s/exps/syn_utils.py:48-92]()
- [paddlespeech/t2s/exps/synthesize_e2e.py:146-177]()

## Multi-Speaker and Voice Cloning Support

PaddleSpeech TTS supports three speaker control modes:

**Speaker Control Modes**

```mermaid
graph TD
    PhoneIDs["phone_ids"] --> CheckDataset{"Check am_dataset"}
    CheckDataset -->|"single-speaker<br/>(csmsc, ljspeech)"| SingleMode["Single-Speaker Mode<br/>mel = am_inference(phone_ids)"]
    CheckDataset -->|"multi-speaker<br/>(aishell3, vctk, mix)"| MultiMode["Multi-Speaker Mode<br/>mel = am_inference(phone_ids, spk_id)"]
    CheckDataset -->|"voice_cloning=True"| CloneMode["Voice Cloning Mode<br/>mel = am_inference(phone_ids, spk_emb=spk_emb)"]
    
    SpkID["spk_id<br/>int (0 to N-1)"] --> MultiMode
    RefAudio["reference_audio.wav"] --> SpkEncoder["Speaker Encoder"]
    SpkEncoder --> SpkEmb["spk_emb<br/>Tensor"]
    SpkEmb --> CloneMode
```

### Multi-Speaker Mode
Multi-speaker models (e.g., trained on AISHELL-3 or VCTK) accept a `spk_id` to control voice characteristics.
```python
# Multi-speaker FastSpeech2 invocation
mel = am_inference(part_phone_ids, paddle.to_tensor([args.spk_id]))
```

### Voice Cloning
Voice cloning synthesizes speech in voices not seen during training by using speaker embeddings extracted from reference audio. This is typically enabled by setting `voice_cloning=True` in synthesis scripts.

Sources:
- [paddlespeech/t2s/exps/synthesize_e2e.py:147-165]()
- [paddlespeech/t2s/exps/synthesize.py:94-99]()
- [paddlespeech/t2s/exps/syn_utils.py:155-180]()

## TTS Synthesis Modes

PaddleSpeech supports multiple inference and deployment modes:

- **End-to-End Synthesis**: Using `synthesize_e2e.py` for direct text-to-wav generation.
- **Static Inference**: Using `inference.py` with Paddle Inference for optimized performance.
- **ONNX Runtime**: Using `ort_predict_e2e.py` for cross-platform deployment.
- **Streaming TTS**: Chunk-based synthesis for low-latency applications.

For details on synthesis modes and deployment (including Paddle-Lite), see [TTS Synthesis Modes](#4.3).

Sources:
- [paddlespeech/t2s/exps/inference.py:124-214]()
- [paddlespeech/t2s/exps/ort_predict_e2e.py:29-142]()
- [paddlespeech/t2s/exps/synthesize_e2e.py:81-94]()

## TTS Training & Examples

PaddleSpeech provides standardized training workflows across different datasets.

**Training Workflow Overview**
1. **Data Preprocessing**: Prepares normalized features (mel, pitch, energy) and `metadata.jsonl`.
2. **MFA Alignment**: Uses Montreal Forced Aligner to get phoneme durations.
3. **Model Training**: Standard training scripts (e.g., `local/train.sh`) calling `train.py`.
4. **Synthesis & Evaluation**: Generating audio from test sets or custom text.

**Supported Datasets**
- **CSMSC**: Mandarin single speaker.
- **AISHELL-3**: Mandarin multi-speaker (218 speakers).
- **LJSpeech**: English single speaker.
- **VCTK**: English multi-speaker (108 speakers).

For details on training configurations and fine-tuning on custom data, see [TTS Training & Examples](#4.4).

Sources:
- [examples/csmsc/tts3/README.md:13-61]()
- [examples/aishell3/tts3/README.md:15-59]()
- [examples/vctk/tts3/README.md:15-59]()
- [docs/source/tts/quick_start.md:3-7]()

---

# Page: Acoustic Models & Vocoders

# Acoustic Models & Vocoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/aishell3/vc1/local/preprocess.sh](examples/aishell3/vc1/local/preprocess.sh)
- [examples/csmsc/jets/README.md](examples/csmsc/jets/README.md)
- [examples/csmsc/jets/local/preprocess.sh](examples/csmsc/jets/local/preprocess.sh)
- [examples/csmsc/jets/local/synthesize.sh](examples/csmsc/jets/local/synthesize.sh)
- [examples/csmsc/jets/local/train.sh](examples/csmsc/jets/local/train.sh)
- [examples/csmsc/jets/path.sh](examples/csmsc/jets/path.sh)
- [examples/csmsc/jets/run.sh](examples/csmsc/jets/run.sh)
- [examples/csmsc/tts2/local/inference.sh](examples/csmsc/tts2/local/inference.sh)
- [examples/csmsc/tts3/local/inference_streaming.sh](examples/csmsc/tts3/local/inference_streaming.sh)
- [examples/csmsc/tts3/local/ort_predict_streaming.sh](examples/csmsc/tts3/local/ort_predict_streaming.sh)
- [examples/csmsc/tts3/local/synthesize_streaming.sh](examples/csmsc/tts3/local/synthesize_streaming.sh)
- [examples/csmsc/vits/README.md](examples/csmsc/vits/README.md)
- [examples/csmsc/vits/conf/default.yaml](examples/csmsc/vits/conf/default.yaml)
- [examples/csmsc/vits/local/paddle2onnx.sh](examples/csmsc/vits/local/paddle2onnx.sh)
- [examples/csmsc/vits/local/preprocess.sh](examples/csmsc/vits/local/preprocess.sh)
- [examples/csmsc/vits/local/synthesize.sh](examples/csmsc/vits/local/synthesize.sh)
- [examples/csmsc/vits/local/synthesize_e2e.sh](examples/csmsc/vits/local/synthesize_e2e.sh)
- [examples/csmsc/vits/local/train.sh](examples/csmsc/vits/local/train.sh)
- [examples/csmsc/voc5/conf/iSTFT.yaml](examples/csmsc/voc5/conf/iSTFT.yaml)
- [examples/csmsc/voc5/iSTFTNet.md](examples/csmsc/voc5/iSTFTNet.md)
- [paddlespeech/t2s/exps/fastspeech2/normalize.py](paddlespeech/t2s/exps/fastspeech2/normalize.py)
- [paddlespeech/t2s/exps/jets/__init__.py](paddlespeech/t2s/exps/jets/__init__.py)
- [paddlespeech/t2s/exps/speedyspeech/gen_gta_mel.py](paddlespeech/t2s/exps/speedyspeech/gen_gta_mel.py)
- [paddlespeech/t2s/exps/vits/normalize.py](paddlespeech/t2s/exps/vits/normalize.py)
- [paddlespeech/t2s/exps/vits/preprocess.py](paddlespeech/t2s/exps/vits/preprocess.py)
- [paddlespeech/t2s/exps/vits/synthesize.py](paddlespeech/t2s/exps/vits/synthesize.py)
- [paddlespeech/t2s/exps/vits/synthesize_e2e.py](paddlespeech/t2s/exps/vits/synthesize_e2e.py)
- [paddlespeech/t2s/exps/vits/train.py](paddlespeech/t2s/exps/vits/train.py)
- [paddlespeech/t2s/models/__init__.py](paddlespeech/t2s/models/__init__.py)
- [paddlespeech/t2s/models/fastspeech2/fastspeech2.py](paddlespeech/t2s/models/fastspeech2/fastspeech2.py)
- [paddlespeech/t2s/models/fastspeech2/fastspeech2_updater.py](paddlespeech/t2s/models/fastspeech2/fastspeech2_updater.py)
- [paddlespeech/t2s/models/hifigan/hifigan.py](paddlespeech/t2s/models/hifigan/hifigan.py)
- [paddlespeech/t2s/models/jets/length_regulator.py](paddlespeech/t2s/models/jets/length_regulator.py)
- [paddlespeech/t2s/models/speedyspeech/speedyspeech.py](paddlespeech/t2s/models/speedyspeech/speedyspeech.py)
- [paddlespeech/t2s/models/speedyspeech/speedyspeech_updater.py](paddlespeech/t2s/models/speedyspeech/speedyspeech_updater.py)
- [paddlespeech/t2s/models/tacotron2/tacotron2.py](paddlespeech/t2s/models/tacotron2/tacotron2.py)
- [paddlespeech/t2s/models/transformer_tts/transformer_tts.py](paddlespeech/t2s/models/transformer_tts/transformer_tts.py)
- [paddlespeech/t2s/models/transformer_tts/transformer_tts_updater.py](paddlespeech/t2s/models/transformer_tts/transformer_tts_updater.py)
- [paddlespeech/t2s/models/vits/__init__.py](paddlespeech/t2s/models/vits/__init__.py)
- [paddlespeech/t2s/models/vits/duration_predictor.py](paddlespeech/t2s/models/vits/duration_predictor.py)
- [paddlespeech/t2s/models/vits/flow.py](paddlespeech/t2s/models/vits/flow.py)
- [paddlespeech/t2s/models/vits/generator.py](paddlespeech/t2s/models/vits/generator.py)
- [paddlespeech/t2s/models/vits/posterior_encoder.py](paddlespeech/t2s/models/vits/posterior_encoder.py)
- [paddlespeech/t2s/models/vits/residual_coupling.py](paddlespeech/t2s/models/vits/residual_coupling.py)
- [paddlespeech/t2s/models/vits/text_encoder.py](paddlespeech/t2s/models/vits/text_encoder.py)
- [paddlespeech/t2s/models/vits/transform.py](paddlespeech/t2s/models/vits/transform.py)
- [paddlespeech/t2s/models/vits/vits_updater.py](paddlespeech/t2s/models/vits/vits_updater.py)
- [paddlespeech/t2s/models/vits/wavenet/residual_block.py](paddlespeech/t2s/models/vits/wavenet/residual_block.py)
- [paddlespeech/t2s/models/vits/wavenet/wavenet.py](paddlespeech/t2s/models/vits/wavenet/wavenet.py)
- [paddlespeech/t2s/modules/adversarial_loss/speaker_classifier.py](paddlespeech/t2s/modules/adversarial_loss/speaker_classifier.py)
- [paddlespeech/t2s/modules/diffnet.py](paddlespeech/t2s/modules/diffnet.py)
- [paddlespeech/t2s/modules/diffusion.py](paddlespeech/t2s/modules/diffusion.py)
- [paddlespeech/t2s/modules/losses.py](paddlespeech/t2s/modules/losses.py)
- [paddlespeech/t2s/modules/nets_utils.py](paddlespeech/t2s/modules/nets_utils.py)
- [paddlespeech/t2s/modules/predictor/length_regulator.py](paddlespeech/t2s/modules/predictor/length_regulator.py)
- [paddlespeech/t2s/modules/predictor/variance_predictor.py](paddlespeech/t2s/modules/predictor/variance_predictor.py)
- [paddlespeech/t2s/modules/style_encoder.py](paddlespeech/t2s/modules/style_encoder.py)
- [paddlespeech/t2s/modules/tacotron2/attentions.py](paddlespeech/t2s/modules/tacotron2/attentions.py)
- [paddlespeech/t2s/modules/tacotron2/decoder.py](paddlespeech/t2s/modules/tacotron2/decoder.py)
- [paddlespeech/t2s/modules/tacotron2/encoder.py](paddlespeech/t2s/modules/tacotron2/encoder.py)
- [paddlespeech/t2s/modules/transformer/encoder.py](paddlespeech/t2s/modules/transformer/encoder.py)
- [paddlespeech/t2s/modules/wavenet_denoiser.py](paddlespeech/t2s/modules/wavenet_denoiser.py)
- [paddlespeech/utils/initialize.py](paddlespeech/utils/initialize.py)
- [utils/link_wav.py](utils/link_wav.py)

</details>



This document provides a technical overview of the acoustic models and neural vocoders implemented in PaddleSpeech. It describes their architectures, data flow, and key implementation details within the `paddlespeech.t2s` module.

## Acoustic Models

Acoustic models in PaddleSpeech bridge the gap between text-derived features (phonemes) and acoustic representations (typically mel-spectrograms).

### FastSpeech2
`FastSpeech2` is a non-autoregressive model that predicts mel-spectrograms in parallel. It uses a variance adapter to provide explicit control over duration, pitch, and energy.

#### Architecture & Data Flow
The model consists of an encoder, a variance adapter (duration, pitch, and energy predictors), a length regulator, and a decoder.

```mermaid
graph TD
    subgraph "FastSpeech2 Architecture [paddlespeech/t2s/models/fastspeech2/fastspeech2.py]"
        text["text (B, T_text)"] --> embedding["Embedding"]
        embedding --> encoder["Transformer/Conformer Encoder"]
        
        encoder --> dur_pred["DurationPredictor [paddlespeech/t2s/modules/predictor/duration_predictor.py]"]
        encoder --> pitch_pred["VariancePredictor (Pitch)"]
        encoder --> energy_pred["VariancePredictor (Energy)"]
        
        dur_pred --> lr["LengthRegulator [paddlespeech/t2s/modules/predictor/length_regulator.py]"]
        encoder --> lr
        
        lr --> add_var["Add Variance Embeddings"]
        pitch_pred --> pitch_embed["Pitch Embedding"]
        energy_pred --> energy_embed["Energy Embedding"]
        pitch_embed --> add_var
        energy_embed --> add_var
        
        add_var --> decoder["Transformer/Conformer Decoder"]
        decoder --> postnet["Postnet [paddlespeech/t2s/modules/tacotron2/decoder.py]"]
        postnet --> mel["mel (B, T_frame, odim)"]
    end
```

#### Key Components
*   **Encoder/Decoder**: Supports `TransformerEncoder` or `ConformerEncoder` [paddlespeech/t2s/models/fastspeech2/fastspeech2.py:41-42]().
*   **LengthRegulator**: Uses predicted or ground-truth durations to expand phoneme-level hidden states to frame-level [paddlespeech/t2s/modules/predictor/length_regulator.py:21-33]().
*   **Multi-Speaker**: Supports speaker IDs via `spk_num` or external speaker embeddings for voice cloning [paddlespeech/t2s/models/fastspeech2/fastspeech2.py:136-138]().

Sources: [paddlespeech/t2s/models/fastspeech2/fastspeech2.py:45-149](), [paddlespeech/t2s/modules/predictor/length_regulator.py:21-129]().

### VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech)
VITS is an end-to-end architecture that connects text to waveforms using a variational autoencoder (VAE) framework with adversarial training.

#### System Entity Mapping
The following diagram maps high-level VITS components to their specific code implementations.

```mermaid
graph TD
    subgraph "VITS Implementation Mapping"
        Gen["VITSGenerator [paddlespeech/t2s/models/vits/generator.py]"]
        
        Gen --> TEnc["TextEncoder [paddlespeech/t2s/models/vits/text_encoder.py]"]
        Gen --> PEnc["PosteriorEncoder [paddlespeech/t2s/models/vits/posterior_encoder.py]"]
        Gen --> Flow["ResidualAffineCouplingBlock [paddlespeech/t2s/models/vits/residual_coupling.py]"]
        Gen --> Dec["HiFiGANGenerator [paddlespeech/t2s/models/hifigan/hifigan.py]"]
        Gen --> SDP["StochasticDurationPredictor [paddlespeech/t2s/models/vits/duration_predictor.py]"]
        
        Updater["VITSUpdater [paddlespeech/t2s/models/vits/vits_updater.py]"]
        Updater --> Disc["Multi-Scale/Multi-Period Discriminator"]
    end
```

#### Technical Details
*   **Stochastic Duration Predictor**: Models the one-to-many relationship of phoneme durations using a flow-based architecture [paddlespeech/t2s/models/vits/duration_predictor.py:30-33]().
*   **Flow Module**: Uses `piecewise_rational_quadratic_transform` for the coupling layers to improve the expressiveness of the prior distribution [paddlespeech/t2s/models/vits/transform.py:31-42]().
*   **Training**: Optimized using a combination of Mel loss, Feature Match loss, Generator/Discriminator Adversarial losses, and KL Divergence [paddlespeech/t2s/exps/vits/train.py:153-161]().

Sources: [paddlespeech/t2s/models/vits/generator.py:38-97](), [paddlespeech/t2s/exps/vits/train.py:50-180](), [paddlespeech/t2s/models/vits/transform.py:31-60]().

### SpeedySpeech
A lightweight, fully convolutional model designed for high-speed inference. It avoids the quadratic complexity of self-attention by using dilated 1D convolutions.

*   **Encoder**: Composed of `ResidualBlock` units with increasing dilations (e.g., 1, 3, 9, 27) [paddlespeech/t2s/models/speedyspeech/speedyspeech.py:133-138]().
*   **Text Embedding**: Can concatenate or add phoneme and tone embeddings [paddlespeech/t2s/models/speedyspeech/speedyspeech.py:72-80]().

Sources: [paddlespeech/t2s/models/speedyspeech/speedyspeech.py:24-196]().

### Other Acoustic Models
*   **Tacotron2**: An autoregressive model using `AttLoc` (location-sensitive attention) to align text and mel-spectrograms [paddlespeech/t2s/modules/tacotron2/attentions.py:64-91]().
*   **TransformerTTS**: Uses a standard Transformer encoder-decoder architecture for mel-spectrogram prediction [paddlespeech/t2s/models/transformer_tts/transformer_tts.py:1-14]().
*   **DiffSinger/DiffNet**: Diffusion-based models that use `GaussianDiffusion` and a `WaveNetDenoiser` to iteratively refine mel-spectrograms from noise [paddlespeech/t2s/modules/diffusion.py:26-48](), [paddlespeech/t2s/modules/wavenet_denoiser.py]().

## Neural Vocoders

Vocoders convert the mel-spectrograms generated by acoustic models into time-domain audio waveforms.

### HiFiGAN
HiFiGAN is a generative adversarial network optimized for speech synthesis, known for its high efficiency and quality.

*   **Generator**: Uses Multi-Receptive Field Fusion (MRF) to observe patterns at different scales [paddlespeech/t2s/models/hifigan/hifigan.py]().
*   **Discriminator**: Employs a `MultiPeriodDiscriminator` and a `MultiScaleDiscriminator` to ensure high-fidelity waveforms across periodic and temporal domains [examples/csmsc/vits/conf/default.yaml:67-90]().

Sources: [paddlespeech/t2s/models/hifigan/hifigan.py](), [examples/csmsc/vits/conf/default.yaml:67-103]().

### iSTFTNet
An extension of HiFiGAN that integrates Inverse Short-Time Fourier Transform (iSTFT) as the final layer. This reduces the computational load of the neural network by shifting the final upsampling task to a deterministic signal processing operation.

Sources: [examples/csmsc/voc5/iSTFTNet.md](), [examples/csmsc/voc5/conf/iSTFT.yaml]().

### Parallel WaveGAN (PWGAN) & MB-MelGAN
*   **PWGAN**: Uses a non-autoregressive WaveNet as a generator and is trained with multi-resolution STFT loss [paddlespeech/t2s/modules/losses.py:509-515]().
*   **MB-MelGAN**: A multi-band version of MelGAN that predicts multiple frequency bands in parallel and combines them using a Pseudo-QMF synthesis filter bank.

Sources: [paddlespeech/t2s/modules/losses.py:509-591]().

### WaveRNN
An efficient autoregressive vocoder. PaddleSpeech supports training it with `discretized_mix_logistic_loss` for high-bit depth audio generation [paddlespeech/t2s/modules/losses.py:49-53]().

Sources: [paddlespeech/t2s/modules/losses.py:38-127]().

## Utility Functions for Models

The `paddlespeech.t2s.modules.nets_utils` module provides critical low-level functions for model construction:

| Function | Purpose |
| :--- | :--- |
| `make_pad_mask` | Creates boolean masks for padded sequences in a batch [paddlespeech/t2s/modules/nets_utils.py:94-110](). |
| `pad_list` | Performs padding for a list of variable-length tensors [paddlespeech/t2s/modules/nets_utils.py:62-72](). |
| `_reset_parameters` | Standardizes weight initialization (Kaiming Uniform, Normal, etc.) across layers [paddlespeech/t2s/modules/nets_utils.py:33-41](). |

Sources: [paddlespeech/t2s/modules/nets_utils.py:33-110]().

---

# Page: Text Frontend

# Text Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/source/reference.md](docs/source/reference.md)
- [examples/canton/tts3/local/synthesize_e2e.sh](examples/canton/tts3/local/synthesize_e2e.sh)
- [examples/other/rhy/README.md](examples/other/rhy/README.md)
- [examples/other/rhy/conf/default.yaml](examples/other/rhy/conf/default.yaml)
- [examples/other/rhy/data/rhy_token](examples/other/rhy/data/rhy_token)
- [examples/other/rhy/local/data.sh](examples/other/rhy/local/data.sh)
- [examples/other/rhy/local/pre_for_sp_aishell.py](examples/other/rhy/local/pre_for_sp_aishell.py)
- [examples/other/rhy/local/pre_for_sp_csmsc.py](examples/other/rhy/local/pre_for_sp_csmsc.py)
- [examples/other/rhy/local/test.sh](examples/other/rhy/local/test.sh)
- [examples/other/rhy/run.sh](examples/other/rhy/run.sh)
- [examples/other/tn/data/textnorm_test_cases.txt](examples/other/tn/data/textnorm_test_cases.txt)
- [paddlespeech/s2t/training/optimizer/__init__.py](paddlespeech/s2t/training/optimizer/__init__.py)
- [paddlespeech/s2t/training/optimizer/adadelta.py](paddlespeech/s2t/training/optimizer/adadelta.py)
- [paddlespeech/t2s/__init__.py](paddlespeech/t2s/__init__.py)
- [paddlespeech/t2s/assets/__init__.py](paddlespeech/t2s/assets/__init__.py)
- [paddlespeech/t2s/assets/sentences_mix.txt](paddlespeech/t2s/assets/sentences_mix.txt)
- [paddlespeech/t2s/datasets/__init__.py](paddlespeech/t2s/datasets/__init__.py)
- [paddlespeech/t2s/exps/gan_vocoder/parallelwave_gan/synthesize_from_wav.py](paddlespeech/t2s/exps/gan_vocoder/parallelwave_gan/synthesize_from_wav.py)
- [paddlespeech/t2s/exps/vits/__init__.py](paddlespeech/t2s/exps/vits/__init__.py)
- [paddlespeech/t2s/frontend/__init__.py](paddlespeech/t2s/frontend/__init__.py)
- [paddlespeech/t2s/frontend/canton_frontend.py](paddlespeech/t2s/frontend/canton_frontend.py)
- [paddlespeech/t2s/frontend/en_frontend.py](paddlespeech/t2s/frontend/en_frontend.py)
- [paddlespeech/t2s/frontend/g2pw/__init__.py](paddlespeech/t2s/frontend/g2pw/__init__.py)
- [paddlespeech/t2s/frontend/g2pw/dataset.py](paddlespeech/t2s/frontend/g2pw/dataset.py)
- [paddlespeech/t2s/frontend/g2pw/onnx_api.py](paddlespeech/t2s/frontend/g2pw/onnx_api.py)
- [paddlespeech/t2s/frontend/g2pw/utils.py](paddlespeech/t2s/frontend/g2pw/utils.py)
- [paddlespeech/t2s/frontend/mix_frontend.py](paddlespeech/t2s/frontend/mix_frontend.py)
- [paddlespeech/t2s/frontend/phonectic.py](paddlespeech/t2s/frontend/phonectic.py)
- [paddlespeech/t2s/frontend/polyphonic.py](paddlespeech/t2s/frontend/polyphonic.py)
- [paddlespeech/t2s/frontend/polyphonic.yaml](paddlespeech/t2s/frontend/polyphonic.yaml)
- [paddlespeech/t2s/frontend/sing_frontend.py](paddlespeech/t2s/frontend/sing_frontend.py)
- [paddlespeech/t2s/frontend/ssml/__init__.py](paddlespeech/t2s/frontend/ssml/__init__.py)
- [paddlespeech/t2s/frontend/ssml/xml_processor.py](paddlespeech/t2s/frontend/ssml/xml_processor.py)
- [paddlespeech/t2s/frontend/tone_sandhi.py](paddlespeech/t2s/frontend/tone_sandhi.py)
- [paddlespeech/t2s/frontend/vocab.py](paddlespeech/t2s/frontend/vocab.py)
- [paddlespeech/t2s/frontend/zh_frontend.py](paddlespeech/t2s/frontend/zh_frontend.py)
- [paddlespeech/t2s/frontend/zh_normalization/chronology.py](paddlespeech/t2s/frontend/zh_normalization/chronology.py)
- [paddlespeech/t2s/frontend/zh_normalization/constants.py](paddlespeech/t2s/frontend/zh_normalization/constants.py)
- [paddlespeech/t2s/frontend/zh_normalization/num.py](paddlespeech/t2s/frontend/zh_normalization/num.py)
- [paddlespeech/t2s/frontend/zh_normalization/phonecode.py](paddlespeech/t2s/frontend/zh_normalization/phonecode.py)
- [paddlespeech/t2s/frontend/zh_normalization/quantifier.py](paddlespeech/t2s/frontend/zh_normalization/quantifier.py)
- [paddlespeech/t2s/frontend/zh_normalization/text_normlization.py](paddlespeech/t2s/frontend/zh_normalization/text_normlization.py)
- [paddlespeech/t2s/models/waveflow.py](paddlespeech/t2s/models/waveflow.py)
- [paddlespeech/t2s/modules/causal_conv.py](paddlespeech/t2s/modules/causal_conv.py)
- [paddlespeech/t2s/modules/conv.py](paddlespeech/t2s/modules/conv.py)
- [paddlespeech/t2s/modules/layer_norm.py](paddlespeech/t2s/modules/layer_norm.py)
- [paddlespeech/t2s/modules/transformer/lightconv.py](paddlespeech/t2s/modules/transformer/lightconv.py)
- [paddlespeech/text/exps/ernie_linear/test.py](paddlespeech/text/exps/ernie_linear/test.py)
- [paddlespeech/text/exps/ernie_linear/train.py](paddlespeech/text/exps/ernie_linear/train.py)
- [tests/unit/tts/test_mixfrontend.py](tests/unit/tts/test_mixfrontend.py)
- [tests/unit/tts/test_ssml.py](tests/unit/tts/test_ssml.py)

</details>



## Purpose and Scope

The Text Frontend is a critical preprocessing component in PaddleSpeech's Text-to-Speech (TTS) pipeline that converts raw text input into phoneme sequences suitable for acoustic model consumption. This document covers text normalization, grapheme-to-phoneme (G2P) conversion, tone sandhi rules, erhua handling, polyphonic word disambiguation, and SSML support across multiple languages.

For information about the acoustic models that consume frontend output, see [Acoustic Models & Vocoders](#4.1). For TTS synthesis modes and inference engines, see [TTS Synthesis Modes](#4.3).

---

## Overview

The Text Frontend bridges the gap between raw text and phonetic representations required by TTS acoustic models. It performs linguistic processing to ensure natural and accurate speech synthesis. The frontend handles multiple languages including Chinese (Mandarin and Cantonese), English, and mixed-language text.

### Position in TTS Pipeline

```mermaid
graph LR
    RawText["Raw Text Input"] --> Frontend["Text Frontend"]
    Frontend --> Phones["Phoneme IDs + Tone IDs"]
    Phones --> AM["Acoustic Model"]
    AM --> Mel["Mel Spectrograms"]
    Mel --> Vocoder["Vocoder"]
    Vocoder --> Audio["Audio Output"]
    
    subgraph "Frontend Processing"
        TN["Text Normalization"] --> G2P["G2P Conversion"]
        G2P --> TS["Tone Sandhi"]
        TS --> Erhua["Erhua Merging"]
    end
```

**Sources:** [paddlespeech/t2s/frontend/zh_frontend.py:1-751]()

---

## Architecture Overview

The frontend system is organized as a hierarchy of language-specific frontend classes, each implementing the complete text-to-phoneme pipeline for their respective languages.

### Frontend Class Hierarchy

```mermaid
graph TB
    Phonetics["Phonetics<br/>(Abstract Base)"]
    Phonetics --> English["English<br/>paddlespeech.t2s.frontend.phonectic"]
    Phonetics --> Chinese["Chinese<br/>paddlespeech.t2s.frontend.phonectic"]
    Phonetics --> EnglishCharacter["EnglishCharacter"]
    
    Frontend["Frontend<br/>zh_frontend.py"]
    MixFrontend["MixFrontend<br/>mix_frontend.py"]
    CantonFrontend["CantonFrontend<br/>canton_frontend.py"]
    SingFrontend["SingFrontend<br/>sing_frontend.py"]
    
    Frontend -.uses.-> ToneSandhi["ToneSandhi<br/>tone_sandhi.py"]
    Frontend -.uses.-> TextNormalizer["TextNormalizer<br/>zh_normalization"]
    Frontend -.uses.-> G2PWOnnxConverter["G2PWOnnxConverter<br/>g2pw.py"]
    Frontend -.uses.-> Polyphonic["Polyphonic<br/>polyphonic.py"]
    Frontend -.uses.-> MixTextProcessor["MixTextProcessor<br/>ssml/xml_processor.py"]
    
    MixFrontend -.uses.-> Frontend
    MixFrontend -.uses.-> English
```

**Sources:** [paddlespeech/t2s/frontend/zh_frontend.py:72-751](), [paddlespeech/t2s/frontend/mix_frontend.py:26-212](), [paddlespeech/t2s/frontend/phonectic.py:34-321]()

---

## Chinese Frontend (Frontend Class)

The `Frontend` class in [paddlespeech/t2s/frontend/zh_frontend.py]() is the primary implementation for Mandarin Chinese text processing. It orchestrates multiple processing stages to convert text to phonemes with tones.

### Initialization and Configuration

The frontend is initialized with configuration for G2P models, vocabulary paths, and optional prosody prediction:

```mermaid
graph TB
    Init["Frontend.__init__()"] --> LoadVocabs["Load phone_vocab<br/>and tone_vocab"]
    Init --> InitG2P["Initialize G2P Model"]
    Init --> InitTN["TextNormalizer"]
    Init --> InitTS["ToneSandhi"]
    Init --> InitSSML["MixTextProcessor"]
    
    InitG2P --> ChooseModel{g2p_model param}
    ChooseModel -->|"pypinyin"| Pypinyin["pypinyin library<br/>load custom phrases_dict"]
    ChooseModel -->|"g2pM"| G2pM["G2pM model<br/>generate_lexicon()"]
    ChooseModel -->|"g2pW"| G2pW["G2PWOnnxConverter<br/>+ Polyphonic corrector"]
    
    Init --> OptionalRhy{use_rhy?}
    OptionalRhy -->|Yes| RhyPredictor["RhyPredictor<br/>prosody prediction"]
    OptionalRhy -->|No| NoRhy["Skip prosody"]
```

**Sources:** [paddlespeech/t2s/frontend/zh_frontend.py:73-155]()

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `TextNormalizer` | Text normalization (TN) | Converts numbers, dates, symbols to words |
| `ToneSandhi` | Tone modification rules | Handles tone changes in context (不、一、三声变调) |
| `G2P Model` | Grapheme-to-phoneme | `pypinyin`, `g2pM`, or `g2pW` |
| `Polyphonic` | Disambiguate polyphonic words | Uses [polyphonic.yaml]() dictionary |
| `MixTextProcessor` | SSML parsing | Extracts pronunciation overrides |
| `RhyPredictor` | Prosody prediction (optional) | Predicts prosodic boundaries |

**Sources:** [paddlespeech/t2s/frontend/zh_frontend.py:124-155]()

---

## Processing Pipeline

### Main Processing Flow

The core method `get_phonemes()` orchestrates the complete text-to-phoneme pipeline:

```mermaid
graph TB
    Input["Raw Text Input"] --> TN["TextNormalizer.normalize()"]
    TN --> Sentences["Normalized Sentences"]
    
    Sentences --> G2PFlow["_g2p() method"]
    
    subgraph "G2P Processing Flow"
        Segment["jieba.posseg.lcut()<br/>Word segmentation + POS"]
        PreMerge["ToneSandhi.pre_merge_for_modify()<br/>Merge 不/一/连续三声/儿化"]
        
        G2PConv{G2P Model Type}
        G2PConv -->|"g2pW"| G2PWPath["G2PWOnnxConverter(sentence)<br/>Get pinyins for whole sentence"]
        G2PConv -->|"pypinyin/g2pM"| OtherPath["_get_initials_finals(word)<br/>Per-word conversion"]
        
        G2PWPath --> PolyCorrect["Polyphonic.correct_pronunciation()<br/>Disambiguate polyphonic words"]
        
        PolyCorrect --> PinyinToPhone["pinyin2phone dictionary<br/>pinyin → initial + final"]
        OtherPath --> PinyinToPhone
        
        PinyinToPhone --> ToneSandhiMod["ToneSandhi.modified_tone()<br/>Apply tone sandhi rules"]
        ToneSandhiMod --> ErhuaMerge["_merge_erhua()<br/>Handle 儿化音"]
        ErhuaMerge --> Phones["Phone List"]
    end
    
    G2PFlow --> Phones
    Phones --> MergeSent{merge_sentences?}
    MergeSent -->|Yes| SingleSeq["Single phoneme sequence"]
    MergeSent -->|No| MultiSeq["Multiple sequences"]
    
    SingleSeq --> Output["Phoneme List"]
    MultiSeq --> Output
```

**Sources:** [paddlespeech/t2s/frontend/zh_frontend.py:250-403](), [paddlespeech/t2s/frontend/zh_frontend.py:470-506]()

### Text Normalization (TN)

The `TextNormalizer` class in [paddlespeech/t2s/frontend/zh_normalization/text_normlization.py]() converts non-standard text forms into speakable forms. It uses a suite of regex-based rules to handle dates, times, and numbers.

| Input Type | Example Input | Normalized Output | Implementation |
|------------|---------------|-------------------|----------------|
| Numbers | "123" | "一百二十三" | [paddlespeech/t2s/frontend/zh_normalization/num.py:218-239]() |
| Dates | "2023/10/15" | "二零二三年十月十五日" | [paddlespeech/t2s/frontend/zh_normalization/chronology.py:22-23]() |
| Times | "15:30" | "十五点三十分" | [paddlespeech/t2s/frontend/zh_normalization/chronology.py:24-25]() |
| Percentages | "80%" | "百分之八十" | [paddlespeech/t2s/frontend/zh_normalization/num.py:58-70]() |
| Fractions | "1/2" | "二分之一" | [paddlespeech/t2s/frontend/zh_normalization/num.py:37-51]() |

**Sources:** [paddlespeech/t2s/frontend/zh_normalization/text_normlization.py:117-149](), [paddlespeech/t2s/frontend/zh_normalization/num.py:1-239]()

### G2P (Grapheme-to-Phoneme) Conversion

Three G2P models are supported with different trade-offs:

#### pypinyin
- **Usage:** Default, rule-based.
- **Implementation:** [paddlespeech/t2s/frontend/zh_frontend.py:165-190]()
- **Details:** Uses `lazy_pinyin` with `neutral_tone_with_five=True`.

#### g2pM
- **Usage:** Neural network-based.
- **Implementation:** [paddlespeech/t2s/frontend/zh_frontend.py:192-207]()

#### g2pW (Recommended)
- **Usage:** BERT-based with ONNX inference.
- **Implementation:** [paddlespeech/t2s/frontend/g2pw/onnx_api.py:94-180]()
- **Details:** The `G2PWOnnxConverter` class loads a BERT-based model via `onnxruntime` to provide high-accuracy context-aware pinyin prediction [paddlespeech/t2s/frontend/g2pw/onnx_api.py:106-111]().

**Sources:** [paddlespeech/t2s/frontend/zh_frontend.py:138-155](), [paddlespeech/t2s/frontend/g2pw/onnx_api.py:94-180]()

### Tone Sandhi Rules

The `ToneSandhi` class implements Mandarin tone change rules:

| Rule Type | Function | Description |
|-----------|----------|-------------|
| 不 sandhi | `_bu_sandhi` | 不 (bu4) becomes tone2 before tone4 [paddlespeech/t2s/frontend/tone_sandhi.py:137-145]() |
| 一 sandhi | `_yi_sandhi` | 一 (yi1) changes based on following tone [paddlespeech/t2s/frontend/tone_sandhi.py:147-167]() |
| Neutral tone | `_neural_sandhi` | Handles reduplication and particles [paddlespeech/t2s/frontend/tone_sandhi.py:93-135]() |
| Third tone | `_three_sandhi` | tone3 + tone3 becomes tone2 + tone3 [paddlespeech/t2s/frontend/tone_sandhi.py:169-214]() |

**Sources:** [paddlespeech/t2s/frontend/tone_sandhi.py:22-370]()

### Erhua (儿化音) Handling

Erhua is handled by checking specific word lists:
- `must_erhua`: Words that always merge [paddlespeech/t2s/frontend/zh_frontend.py:100-102]().
- `not_erhua`: Words that never merge [paddlespeech/t2s/frontend/zh_frontend.py:103-109]().

The `_merge_erhua` function performs the phonetic merge by adding an 'r' suffix to the previous final [paddlespeech/t2s/frontend/zh_frontend.py:211-247]().

---

## SSML Support

The frontend supports Speech Synthesis Markup Language (SSML) for pronunciation control via the `<say-as>` tag.

### SSML Processing Logic

```mermaid
graph TB
    Input["Input Text with SSML"] --> Parse["MixTextProcessor.get_dom_split()"]
    Parse --> Split["Split into DOM segments"]
    
    Split --> Process{Segment Type?}
    Process -->|SSML Tag| Assign["Extract pinyin attribute"]
    Process -->|Plain Text| Normal["Standard G2P Pipeline"]
    
    Assign --> Merge["Combine Phonemes"]
    Normal --> Merge
```

**Implementation:** The `MixTextProcessor` in [paddlespeech/t2s/frontend/ssml/xml_processor.py]() handles the parsing of `<speak>` and `<say-as>` tags. The `Frontend.get_input_ids_ssml` method integrates this into the synthesis flow [paddlespeech/t2s/frontend/zh_frontend.py:699-750]().

---

## Rhythm Prediction

The `RhyPredictor` class provides prosody boundary prediction [paddlespeech/t2s/frontend/rhy_prediction/rhy_predictor.py](). It uses an ERNIE-based model to predict rhythm levels (e.g., #1, #2, #3, #4) which are mapped to specific `sp` tokens [examples/other/rhy/README.md:27-35]().

**Sources:** [paddlespeech/t2s/frontend/zh_frontend.py:133-135](), [examples/other/rhy/README.md:1-42]()

---

## Mixed Language Frontend (MixFrontend)

The `MixFrontend` class in [paddlespeech/t2s/frontend/mix_frontend.py]() handles text containing both Chinese and English.

### Language Detection and Splitting

It uses Unicode ranges to identify segments:
- **Chinese:** `\u4e00` to `\u9fa5` [paddlespeech/t2s/frontend/mix_frontend.py:38-42]().
- **English (Alphabet):** `\u0041`-`\u005a` and `\u0061`-`\u007a` [paddlespeech/t2s/frontend/mix_frontend.py:44-49]().

The `split_by_lang` method segments the text into language-specific chunks [paddlespeech/t2s/frontend/mix_frontend.py:57-101]().

### Processing Flow

```mermaid
graph TB
    Text["Mixed Text"] --> Split["split_by_lang()"]
    Split --> Segments["Language Segments"]
    
    Segments --> LangCheck{Language?}
    LangCheck -->|zh| ZhFrontend["ZhFrontend.get_input_ids()"]
    LangCheck -->|en| EnFrontend["EnFrontend.get_input_ids()"]
    
    ZhFrontend --> Combine["Concatenate IDs"]
    EnFrontend --> Combine
    Combine --> AddSP["Insert 'sp' between segments"]
```

**Sources:** [paddlespeech/t2s/frontend/mix_frontend.py:103-212]()

---

## Phoneme and Tone Representation

### Phoneme Structure

Chinese phonemes are split into initials and finals. Finals include tone digits (1-5).
- **INITIALS:** `b, p, m, f, d, t, n, l, g, k, h, zh, ch, sh, r, z, c, s, j, q, x, y, w` [paddlespeech/t2s/frontend/zh_frontend.py:40-44]().
- **TONES:** `0, 1, 2, 3, 4, 5` (5 is neutral) [paddlespeech/t2s/frontend/zh_frontend.py:47]().

### ID Conversion

The `_p2id` and `_t2id` methods convert string phonemes and tones into integer indices based on the provided vocabulary files [paddlespeech/t2s/frontend/zh_frontend.py:410-423]().

---

## Usage Examples

### Chinese G2P with g2pW

```python
from paddlespeech.t2s.frontend.zh_frontend import Frontend
frontend = Frontend(g2p_model="g2pW")
phones = frontend.get_phonemes("我们要去云南", merge_sentences=True)
```

### Mixed Language Input

```python
from paddlespeech.t2s.frontend.mix_frontend import MixFrontend
frontend = MixFrontend()
input_ids = frontend.get_input_ids("Hello, 我们要去云南", to_tensor=True)
```

**Sources:** [paddlespeech/t2s/frontend/zh_frontend.py:73-155](), [paddlespeech/t2s/frontend/mix_frontend.py:103-108]()

---

# Page: TTS Synthesis Modes

# TTS Synthesis Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/speech_web/README.md](demos/speech_web/README.md)
- [demos/speech_web/speech_server/src/ernie_sat.py](demos/speech_web/speech_server/src/ernie_sat.py)
- [demos/speech_web/speech_server/src/finetune.py](demos/speech_web/speech_server/src/finetune.py)
- [demos/speech_web/speech_server/src/ge2e_clone.py](demos/speech_web/speech_server/src/ge2e_clone.py)
- [demos/speech_web/speech_server/src/tdnn_clone.py](demos/speech_web/speech_server/src/tdnn_clone.py)
- [demos/speech_web/speech_server/src/util.py](demos/speech_web/speech_server/src/util.py)
- [demos/speech_web/speech_server/vc.py](demos/speech_web/speech_server/vc.py)
- [demos/speech_web/web_client/src/components/Experience.vue](demos/speech_web/web_client/src/components/Experience.vue)
- [demos/speech_web/web_client/src/components/SubMenu/ERNIE_SAT/ERNIE_SAT.vue](demos/speech_web/web_client/src/components/SubMenu/ERNIE_SAT/ERNIE_SAT.vue)
- [demos/speech_web/web_client/src/components/SubMenu/FineTune/FineTune.vue](demos/speech_web/web_client/src/components/SubMenu/FineTune/FineTune.vue)
- [demos/speech_web/web_client/src/components/SubMenu/VoiceClone/VoiceClone.vue](demos/speech_web/web_client/src/components/SubMenu/VoiceClone/VoiceClone.vue)
- [examples/aishell3/ernie_sat/README.md](examples/aishell3/ernie_sat/README.md)
- [examples/aishell3/ernie_sat/run.sh](examples/aishell3/ernie_sat/run.sh)
- [examples/aishell3_vctk/README.md](examples/aishell3_vctk/README.md)
- [examples/aishell3_vctk/ernie_sat/README.md](examples/aishell3_vctk/ernie_sat/README.md)
- [examples/aishell3_vctk/ernie_sat/run.sh](examples/aishell3_vctk/ernie_sat/run.sh)
- [examples/csmsc/tts3/local/inference.sh](examples/csmsc/tts3/local/inference.sh)
- [examples/csmsc/vits/local/export2lite.sh](examples/csmsc/vits/local/export2lite.sh)
- [examples/csmsc/vits/local/inference.sh](examples/csmsc/vits/local/inference.sh)
- [examples/csmsc/vits/local/lite_predict.sh](examples/csmsc/vits/local/lite_predict.sh)
- [examples/csmsc/vits/run.sh](examples/csmsc/vits/run.sh)
- [examples/vctk/ernie_sat/README.md](examples/vctk/ernie_sat/README.md)
- [examples/vctk/ernie_sat/run.sh](examples/vctk/ernie_sat/run.sh)
- [paddlespeech/t2s/datasets/sampler.py](paddlespeech/t2s/datasets/sampler.py)
- [paddlespeech/t2s/exps/ernie_sat/normalize.py](paddlespeech/t2s/exps/ernie_sat/normalize.py)
- [paddlespeech/t2s/exps/inference.py](paddlespeech/t2s/exps/inference.py)
- [paddlespeech/t2s/exps/inference_streaming.py](paddlespeech/t2s/exps/inference_streaming.py)
- [paddlespeech/t2s/exps/lite_predict.py](paddlespeech/t2s/exps/lite_predict.py)
- [paddlespeech/t2s/exps/lite_predict_streaming.py](paddlespeech/t2s/exps/lite_predict_streaming.py)
- [paddlespeech/t2s/exps/lite_syn_utils.py](paddlespeech/t2s/exps/lite_syn_utils.py)
- [paddlespeech/t2s/exps/ort_predict.py](paddlespeech/t2s/exps/ort_predict.py)
- [paddlespeech/t2s/exps/ort_predict_e2e.py](paddlespeech/t2s/exps/ort_predict_e2e.py)
- [paddlespeech/t2s/exps/ort_predict_streaming.py](paddlespeech/t2s/exps/ort_predict_streaming.py)
- [paddlespeech/t2s/exps/speedyspeech/train.py](paddlespeech/t2s/exps/speedyspeech/train.py)
- [paddlespeech/t2s/exps/syn_utils.py](paddlespeech/t2s/exps/syn_utils.py)
- [paddlespeech/t2s/exps/synthesize.py](paddlespeech/t2s/exps/synthesize.py)
- [paddlespeech/t2s/exps/synthesize_e2e.py](paddlespeech/t2s/exps/synthesize_e2e.py)
- [paddlespeech/t2s/exps/synthesize_streaming.py](paddlespeech/t2s/exps/synthesize_streaming.py)
- [paddlespeech/t2s/exps/vits/inference.py](paddlespeech/t2s/exps/vits/inference.py)
- [paddlespeech/t2s/exps/vits/lite_predict.py](paddlespeech/t2s/exps/vits/lite_predict.py)
- [paddlespeech/t2s/exps/voice_cloning.py](paddlespeech/t2s/exps/voice_cloning.py)
- [paddlespeech/t2s/training/updaters/standard_updater.py](paddlespeech/t2s/training/updaters/standard_updater.py)

</details>



This document describes the different synthesis modes available in PaddleSpeech TTS. Each mode offers different trade-offs between flexibility, performance, and deployment requirements. The modes range from dynamic graph execution for development to optimized static inference for production, as well as specialized modes like streaming synthesis, voice cloning, and mobile deployment.

## Overview of Synthesis Modes

PaddleSpeech TTS supports multiple synthesis approaches, each suited for different use cases:

| Mode | Script | Primary Use Case | Key Features |
|------|--------|-----------------|--------------|
| Dynamic Graph (E2E) | `synthesize_e2e.py` | Development, experimentation | Full flexibility, easy debugging |
| Static Inference | `inference.py` | Production deployment | Optimized performance, TensorRT support |
| ONNX Inference | `ort_predict_e2e.py` | Cross-platform deployment | Platform independence, ONNX Runtime |
| Streaming | `synthesize_streaming.py` | Real-time applications | Low latency, chunked processing |
| Voice Cloning | `voice_cloning.py` | Custom voice synthesis | Speaker adaptation with reference audio |
| ERNIE-SAT Editing | `run.sh` (stage 3) | Cross-lingual editing | Speech-text joint pretraining, masking |
| Mobile (Lite) | `lite_predict.py` | Mobile/Edge deployment | Paddle-Lite optimization, ARM support |

```mermaid
flowchart TD
    Input["Text Input"] --> ModeSelect{Synthesis Mode}
    
    ModeSelect -->|Development| DynamicGraph["synthesize_e2e.py<br/>Dynamic Graph"]
    ModeSelect -->|Production| StaticInfer["inference.py<br/>Static Inference"]
    ModeSelect -->|Cross-Platform| ONNX["ort_predict_e2e.py<br/>ONNX Runtime"]
    ModeSelect -->|Real-Time| Streaming["synthesize_streaming.py<br/>Streaming Mode"]
    ModeSelect -->|Custom Voice| VoiceClone["voice_cloning.py<br/>Voice Cloning"]
    ModeSelect -->|Mobile| Lite["lite_predict.py<br/>Paddle-Lite"]
    
    DynamicGraph --> Output["Audio Output"]
    StaticInfer --> Output
    ONNX --> Output
    Streaming --> Output
    VoiceClone --> Output
    Lite --> Output
```

Sources: [paddlespeech/t2s/exps/synthesize_e2e.py:1-32](), [paddlespeech/t2s/exps/inference.py:1-26](), [paddlespeech/t2s/exps/ort_predict_e2e.py:1-26](), [paddlespeech/t2s/exps/synthesize_streaming.py:1-35](), [paddlespeech/t2s/exps/lite_predict.py:1-30]()

## Dynamic Graph Mode (End-to-End Synthesis)

The `synthesize_e2e.py` script provides dynamic graph execution. It uses PaddlePaddle's eager execution to run the TTS pipeline, making it ideal for development.

**Mode Architecture:**

```mermaid
flowchart TD
    TextFile["sentences.txt"] --> evaluate["evaluate()"]
    evaluate --> get_frontend["get_frontend()"]
    evaluate --> get_am_inference["get_am_inference()"]
    evaluate --> get_voc_inference["get_voc_inference()"]
    
    get_frontend --> Frontend["Frontend object"]
    get_am_inference --> AMInference["am_inference<br/>(dynamic graph)"]
    get_voc_inference --> VocInference["voc_inference<br/>(dynamic graph)"]
    
    Frontend --> run_frontend["run_frontend()"]
    run_frontend --> phone_ids["phone_ids"]
    
    phone_ids --> AMInference
    AMInference --> mel["mel spectrogram"]
    mel --> VocInference
    VocInference --> wav["wav audio"]
    
    wav --> sf_write["sf.write()"]
    sf_write --> OutputWav["output/*.wav"]
```

**Key Features:**
- Loads models using `paddle.load()` with `.pdparams` checkpoints [paddlespeech/t2s/exps/syn_utils.py:444-486]().
- Executes models in dynamic graph mode with `paddle.no_grad()` [paddlespeech/t2s/exps/synthesize_e2e.py:140-141]().
- Supports conversion to static graph via `--inference_dir` [paddlespeech/t2s/exps/synthesize_e2e.py:81-94]().

**Usage Example:**
```bash
python3 synthesize_e2e.py --am=fastspeech2_csmsc --voc=pwgan_csmsc --text=sentences.txt --output_dir=output
```

Sources: [paddlespeech/t2s/exps/synthesize_e2e.py:35-189](), [paddlespeech/t2s/exps/syn_utils.py:444-486]()

## Static Inference Mode

The `inference.py` script uses Paddle Inference with static graph models (`.pdmodel`/`.pdiparams`). This mode provides optimized performance for production deployment.

**Mode Architecture:**

```mermaid
flowchart TD
    InferenceDir["inference_dir/<br/>*.pdmodel, *.pdiparams"] --> get_predictor_am["get_predictor()<br/>for AM"]
    InferenceDir --> get_predictor_voc["get_predictor()<br/>for Vocoder"]
    
    get_predictor_am --> am_predictor["am_predictor<br/>(Predictor)"]
    get_predictor_voc --> voc_predictor["voc_predictor<br/>(Predictor)"]
    
    Text["Input Text"] --> get_am_output["get_am_output()"]
    get_am_output --> am_predictor
    am_predictor --> mel["mel array"]
    
    mel --> get_voc_output["get_voc_output()"]
    get_voc_output --> voc_predictor
    voc_predictor --> wav["wav array"]
```

**Key Features:**
- Supports TensorRT acceleration on GPU (`--use_trt`) [paddlespeech/t2s/exps/inference.py:97-100]().
- Supports MKLDNN optimization on CPU (`--use_mkldnn`) [paddlespeech/t2s/exps/inference.py:102-105]().
- Precision modes: fp32, fp16, bf16, int8 [paddlespeech/t2s/exps/inference.py:107-111]().

Sources: [paddlespeech/t2s/exps/inference.py:124-213](), [paddlespeech/t2s/exps/syn_utils.py:573-678]()

## ONNX Inference Mode

ONNX inference mode uses ONNX Runtime for cross-platform deployment. Models must first be exported to ONNX format.

**Key Features:**
- Uses `onnxruntime.InferenceSession` via `get_sess()` [paddlespeech/t2s/exps/syn_utils.py:790-811]().
- Supports `TensorrtExecutionProvider` and `CUDAExecutionProvider` [paddlespeech/t2s/exps/syn_utils.py:797-805]().
- Warmup logic for AM and Vocoder sessions [paddlespeech/t2s/exps/ort_predict_e2e.py:70-92]().

**Usage Example (E2E):**
```bash
python3 ort_predict_e2e.py --am=fastspeech2_csmsc --voc=hifigan_csmsc --inference_dir=inference_onnx --text=sentences.txt
```

Sources: [paddlespeech/t2s/exps/ort_predict_e2e.py:29-143](), [paddlespeech/t2s/exps/syn_utils.py:790-811]()

## Streaming Synthesis Mode

Streaming mode enables low-latency synthesis by processing the acoustic model output in chunks using context padding.

**Streaming Logic:**
1. **Hidden State Generation**: The AM encoder processes the full phone sequence [paddlespeech/t2s/exps/synthesize_streaming.py:153]().
2. **Chunking**: `get_chunks()` splits the hidden states with `block_size` and `pad_size` [paddlespeech/t2s/exps/syn_utils.py:103-121]().
3. **Iterative Decoding**: AM decoder and postnet process chunks individually [paddlespeech/t2s/exps/synthesize_streaming.py:158-162]().
4. **Padding Removal**: Overlapping context is clipped before concatenation [paddlespeech/t2s/exps/synthesize_streaming.py:166-175]().

Sources: [paddlespeech/t2s/exps/synthesize_streaming.py:140-188](), [paddlespeech/t2s/exps/syn_utils.py:103-121]()

## Voice Cloning & Speech Editing

### Voice Cloning (VC)
PaddleSpeech supports speaker adaptation using reference audio.
- **GE2E & ECAPA-TDNN**: One-shot voice cloning mimicking input audio timbre [demos/speech_web/README.md:18-20]().
- **Finetuning**: Small dataset adaptation (e.g., 12 sentences) to refine an AM [demos/speech_web/README.md:22-23]().

### ERNIE-SAT Speech Editing
ERNIE-SAT is a speech-text joint pretraining framework for cross-lingual synthesis and speech editing [examples/aishell3_vctk/ernie_sat/README.md:2]().
- **Speech Editing**: Modifying audio by changing the corresponding text [examples/aishell3/ernie_sat/README.md:141-143]().
- **Cross-lingual Cloning**: Synthesizing English text using a Chinese speaker's voice [examples/aishell3_vctk/ernie_sat/README.md:155-157]().

Sources: [demos/speech_web/README.md:18-28](), [examples/aishell3_vctk/ernie_sat/README.md:1-12]()

## Mobile Deployment (Paddle-Lite)

For mobile and edge devices, PaddleSpeech uses Paddle-Lite.
- **Export**: Models are converted from Paddle static format to `.nb` (Naive Buffer) format [examples/csmsc/vits/local/export2lite.sh]().
- **Inference**: `lite_predict.py` uses the Paddle-Lite Python API for ARM-based inference [paddlespeech/t2s/exps/lite_predict.py:1-120]().
- **Streaming Lite**: Supports chunk-based streaming on mobile devices [paddlespeech/t2s/exps/lite_predict_streaming.py:1-240]().

Sources: [paddlespeech/t2s/exps/lite_predict.py:32-120](), [paddlespeech/t2s/exps/lite_syn_utils.py:1-150]()

---

# Page: TTS Training & Examples

# TTS Training & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/aishell3/tts3/README.md](examples/aishell3/tts3/README.md)
- [examples/aishell3/tts3/run.sh](examples/aishell3/tts3/run.sh)
- [examples/aishell3/vc0/README.md](examples/aishell3/vc0/README.md)
- [examples/aishell3/vc1/README.md](examples/aishell3/vc1/README.md)
- [examples/aishell3/voc1/README.md](examples/aishell3/voc1/README.md)
- [examples/aishell3/voc1/local/synthesize.sh](examples/aishell3/voc1/local/synthesize.sh)
- [examples/canton/tts3/README.md](examples/canton/tts3/README.md)
- [examples/canton/tts3/local/inference.sh](examples/canton/tts3/local/inference.sh)
- [examples/canton/tts3/local/ort_predict.sh](examples/canton/tts3/local/ort_predict.sh)
- [examples/canton/tts3/local/paddle2onnx.sh](examples/canton/tts3/local/paddle2onnx.sh)
- [examples/canton/tts3/run.sh](examples/canton/tts3/run.sh)
- [examples/csmsc/tts2/README.md](examples/csmsc/tts2/README.md)
- [examples/csmsc/tts2/run.sh](examples/csmsc/tts2/run.sh)
- [examples/csmsc/tts3/README.md](examples/csmsc/tts3/README.md)
- [examples/csmsc/tts3/run.sh](examples/csmsc/tts3/run.sh)
- [examples/csmsc/tts3/run_cnndecoder.sh](examples/csmsc/tts3/run_cnndecoder.sh)
- [examples/csmsc/voc1/README.md](examples/csmsc/voc1/README.md)
- [examples/csmsc/voc3/README.md](examples/csmsc/voc3/README.md)
- [examples/csmsc/voc3/conf/default.yaml](examples/csmsc/voc3/conf/default.yaml)
- [examples/csmsc/voc3/conf/finetune.yaml](examples/csmsc/voc3/conf/finetune.yaml)
- [examples/csmsc/voc3/finetune.sh](examples/csmsc/voc3/finetune.sh)
- [examples/csmsc/voc4/local/preprocess.sh](examples/csmsc/voc4/local/preprocess.sh)
- [examples/csmsc/voc4/local/train.sh](examples/csmsc/voc4/local/train.sh)
- [examples/csmsc/voc5/finetune.sh](examples/csmsc/voc5/finetune.sh)
- [examples/csmsc/voc5/local/preprocess.sh](examples/csmsc/voc5/local/preprocess.sh)
- [examples/csmsc/voc5/local/train.sh](examples/csmsc/voc5/local/train.sh)
- [examples/ljspeech/tts0/README.md](examples/ljspeech/tts0/README.md)
- [examples/ljspeech/tts1/README.md](examples/ljspeech/tts1/README.md)
- [examples/ljspeech/tts3/README.md](examples/ljspeech/tts3/README.md)
- [examples/ljspeech/tts3/run.sh](examples/ljspeech/tts3/run.sh)
- [examples/ljspeech/voc1/README.md](examples/ljspeech/voc1/README.md)
- [examples/ljspeech/voc1/local/synthesize.sh](examples/ljspeech/voc1/local/synthesize.sh)
- [examples/other/mfa/README.md](examples/other/mfa/README.md)
- [examples/other/mfa/local/detect_oov.py](examples/other/mfa/local/detect_oov.py)
- [examples/other/mfa/local/generate_canton_lexicon_wavlabs.py](examples/other/mfa/local/generate_canton_lexicon_wavlabs.py)
- [examples/other/mfa/local/generate_lexicon.py](examples/other/mfa/local/generate_lexicon.py)
- [examples/other/mfa/local/reorganize_aishell3.py](examples/other/mfa/local/reorganize_aishell3.py)
- [examples/other/mfa/local/reorganize_baker.py](examples/other/mfa/local/reorganize_baker.py)
- [examples/other/mfa/local/reorganize_ljspeech.py](examples/other/mfa/local/reorganize_ljspeech.py)
- [examples/other/mfa/local/reorganize_vctk.py](examples/other/mfa/local/reorganize_vctk.py)
- [examples/other/mfa/run.sh](examples/other/mfa/run.sh)
- [examples/other/mfa/run_canton.sh](examples/other/mfa/run_canton.sh)
- [examples/other/spm/README.md](examples/other/spm/README.md)
- [examples/other/tts_finetune/tts3/README.md](examples/other/tts_finetune/tts3/README.md)
- [examples/other/tts_finetune/tts3/conf/fastspeech2_layers.txt](examples/other/tts_finetune/tts3/conf/fastspeech2_layers.txt)
- [examples/other/tts_finetune/tts3/conf/finetune.yaml](examples/other/tts_finetune/tts3/conf/finetune.yaml)
- [examples/other/tts_finetune/tts3/local/check_oov.py](examples/other/tts_finetune/tts3/local/check_oov.py)
- [examples/other/tts_finetune/tts3/local/extract_feature.py](examples/other/tts_finetune/tts3/local/extract_feature.py)
- [examples/other/tts_finetune/tts3/local/finetune.py](examples/other/tts_finetune/tts3/local/finetune.py)
- [examples/other/tts_finetune/tts3/local/generate_duration.py](examples/other/tts_finetune/tts3/local/generate_duration.py)
- [examples/other/tts_finetune/tts3/local/get_mfa_result.py](examples/other/tts_finetune/tts3/local/get_mfa_result.py)
- [examples/other/tts_finetune/tts3/local/prepare_env.py](examples/other/tts_finetune/tts3/local/prepare_env.py)
- [examples/other/tts_finetune/tts3/run.sh](examples/other/tts_finetune/tts3/run.sh)
- [examples/other/tts_finetune/tts3/run_en.sh](examples/other/tts_finetune/tts3/run_en.sh)
- [examples/other/tts_finetune/tts3/run_mix.sh](examples/other/tts_finetune/tts3/run_mix.sh)
- [examples/vctk/tts3/README.md](examples/vctk/tts3/README.md)
- [examples/vctk/tts3/run.sh](examples/vctk/tts3/run.sh)
- [examples/vctk/voc1/README.md](examples/vctk/voc1/README.md)
- [examples/vctk/voc1/local/synthesize.sh](examples/vctk/voc1/local/synthesize.sh)
- [paddlespeech/s2t/models/wav2vec2/modules/wav2vec2_model.py](paddlespeech/s2t/models/wav2vec2/modules/wav2vec2_model.py)
- [paddlespeech/t2s/datasets/batch.py](paddlespeech/t2s/datasets/batch.py)
- [paddlespeech/t2s/datasets/get_feats.py](paddlespeech/t2s/datasets/get_feats.py)
- [paddlespeech/t2s/exps/diffsinger/preprocess.py](paddlespeech/t2s/exps/diffsinger/preprocess.py)
- [paddlespeech/t2s/exps/ernie_sat/preprocess.py](paddlespeech/t2s/exps/ernie_sat/preprocess.py)
- [paddlespeech/t2s/exps/fastspeech2/gen_gta_mel.py](paddlespeech/t2s/exps/fastspeech2/gen_gta_mel.py)
- [paddlespeech/t2s/exps/fastspeech2/preprocess.py](paddlespeech/t2s/exps/fastspeech2/preprocess.py)
- [paddlespeech/t2s/exps/gan_vocoder/preprocess.py](paddlespeech/t2s/exps/gan_vocoder/preprocess.py)
- [paddlespeech/t2s/exps/speedyspeech/preprocess.py](paddlespeech/t2s/exps/speedyspeech/preprocess.py)
- [paddlespeech/t2s/exps/tacotron2/preprocess.py](paddlespeech/t2s/exps/tacotron2/preprocess.py)
- [paddlespeech/t2s/utils/internals.py](paddlespeech/t2s/utils/internals.py)

</details>



This page provides technical documentation for the Text-to-Speech (TTS) training workflow in PaddleSpeech. It covers data preparation using Montreal Forced Aligner (MFA), feature extraction, model training for acoustic models and vocoders, and fine-tuning procedures for custom datasets.

## TTS Training Workflow

The PaddleSpeech TTS training pipeline is organized into stages, typically managed by a `run.sh` script in each example directory [examples/csmsc/tts3/run.sh:1-91]().

```mermaid
graph TD
    subgraph "Data Preparation Space"
        A["Raw Audio/Text"] --> MFA["MFA Alignment"]
        MFA --> B["Phone Durations"]
    end

    subgraph "Code Entity Space: Preprocessing"
        B --> Pre["preprocess.py"]
        Pre --> C["dump/raw"]
        C --> Norm["normalize.py"]
        Norm --> D["dump/norm"]
    end

    subgraph "Code Entity Space: Training"
        D --> TrainAM["train.py (Acoustic Model)"]
        D --> TrainVoc["train.py (Vocoder)"]
        TrainAM --> CKPT_AM["AM Checkpoint (.pdz)"]
        TrainVoc --> CKPT_VOC["Vocoder Checkpoint (.pdz)"]
    end

    subgraph "Synthesis & Deployment"
        CKPT_AM & CKPT_VOC --> Syn["synthesize.py / synthesize_e2e.py"]
        CKPT_AM --> Export["paddle2onnx.sh"]
        Export --> ONNX["ONNX Runtime / Paddle-Lite"]
    end
```

**Sources:**
- `examples/csmsc/tts3/run.sh:1-91`
- `examples/csmsc/tts3/README.md:13-30`

## Data Preparation with MFA

PaddleSpeech relies on the Montreal Forced Aligner (MFA) to generate precise alignments between phonemes and audio segments, which are required for training models like FastSpeech2 and SpeedySpeech [examples/csmsc/tts3/README.md:9-11]().

*   **MFA Alignment**: Provides the `durations` for each phoneme [examples/csmsc/tts2/README.md:2]().
*   **Silence Removal**: MFA results are also used to trim silence from the edges of audio clips to improve vocoder stability [examples/csmsc/voc3/README.md:7-9]().
*   **Pre-trained MFA**: PaddleSpeech provides pre-trained MFA results for standard datasets like CSMSC (Baker), AISHELL-3, and VCTK [examples/csmsc/tts3/README.md:11](), [examples/aishell3/tts3/README.md:11-13](), [examples/vctk/tts3/README.md:8-10]().

**Sources:**
- `examples/csmsc/tts3/README.md:9-11`
- `examples/csmsc/tts2/README.md:2`
- `examples/csmsc/voc3/README.md:7-9`
- `examples/aishell3/tts3/README.md:11-13`

## Feature Extraction and Normalization

Preprocessing transforms raw data into a `dump` directory structure containing extracted features [examples/csmsc/tts3/README.md:31-57]().

### Directory Structure
| Path | Description |
| :--- | :--- |
| `dump/*/raw` | Contains `.npy` files for speech (mel), pitch, and energy features [examples/csmsc/tts3/README.md:54](). |
| `dump/*/norm` | Contains features normalized using training set statistics [examples/csmsc/tts3/README.md:54](). |
| `dump/train/*_stats.npy` | Global mean and standard deviation for normalization [examples/csmsc/tts3/README.md:54](). |
| `metadata.jsonl` | A manifest file mapping utterance IDs to feature paths, phones, and durations [examples/csmsc/tts3/README.md:56-57](). |

### Key Preprocessing Scripts
*   **Acoustic Features**: `paddlespeech/t2s/exps/fastspeech2/preprocess.py` extracts mel-spectrograms, pitch, and energy.
*   **Normalization**: `normalize.py` (referenced in `finetune.sh`) applies statistics to the raw features [examples/csmsc/voc3/finetune.sh:39-55]().

**Sources:**
- `examples/csmsc/tts3/README.md:31-57`
- `examples/csmsc/voc3/finetune.sh:39-55`

## Example Training Scripts

PaddleSpeech provides standardized examples for major datasets. The training is invoked via `train.py` with a YAML configuration [examples/csmsc/tts3/README.md:65-88]().

### 1. CSMSC (Mandarin Single Speaker)
*   **FastSpeech2**: `examples/csmsc/tts3/`
*   **SpeedySpeech**: `examples/csmsc/tts2/`
*   **Vocoders**: `examples/csmsc/voc1/` (PWGAN), `examples/csmsc/voc3/` (MB-MelGAN).

### 2. AISHELL-3 (Mandarin Multi-speaker)
*   Uses a `speaker_id_map.txt` to handle multiple voices [examples/aishell3/tts3/README.md:44]().
*   Acoustic model requires `--speaker-dict` flag during training [examples/aishell3/tts3/README.md:95-96]().

### 3. LJSpeech (English Single Speaker)
*   Example located at `examples/ljspeech/tts3/`.
*   Uses English phoneme sets and MFA models [examples/ljspeech/tts3/README.md:8-10]().

### 4. VCTK (English Multi-speaker)
*   Example located at `examples/vctk/tts3/`.
*   Includes a data reorganization step to handle specific mic configurations and missing texts [examples/vctk/tts3/README.md:11-14]().

**Sources:**
- `examples/csmsc/tts3/README.md:1-26`
- `examples/csmsc/tts2/README.md:1-36`
- `examples/aishell3/tts3/README.md:1-31`
- `examples/vctk/tts3/README.md:1-31`
- `examples/ljspeech/tts3/README.md:1-28`

## Vocoder Fine-tuning

Fine-tuning a vocoder on Ground Truth Aligned (GTA) mel-spectrograms (spectrograms predicted by the acoustic model from the training set) significantly reduces the gap between training and inference quality [examples/csmsc/voc3/finetune.sh:1-67]().

```mermaid
sequenceDiagram
    participant D as Dataset
    participant AM as Trained Acoustic Model
    participant G as gen_gta_mel.py
    participant V as Vocoder Trainer
    
    D->>G: Input Audio & Durations
    AM->>G: Load Weights
    G->>G: Predict Mel (GTA)
    G->>V: Save GTA Mels to dump_finetune
    V->>V: train.py --config=finetune.yaml
```

**Steps for Vocoder Fine-tuning:**
1.  **Generate GTA Mel**: Use `gen_gta_mel.py` to produce spectrograms that reflect the acoustic model's specific errors [examples/csmsc/voc3/finetune.sh:12-21]().
2.  **Link Wavs**: Link original audio to the new dump directory using `link_wav.py` [examples/csmsc/voc3/finetune.sh:23-27]().
3.  **Train**: Run `train.py` using a fine-tuning config (usually with a smaller learning rate) [examples/csmsc/voc3/finetune.sh:57-67]().

**Sources:**
- `examples/csmsc/voc3/finetune.sh:1-67`
- `paddlespeech/t2s/exps/fastspeech2/gen_gta_mel.py`

## TTS Fine-tuning on Custom Data

PaddleSpeech supports fine-tuning acoustic models on small custom datasets to adapt to new voices. This is typically implemented in `examples/other/tts_finetune/`.

### Fine-tuning Pipeline
1.  **Environment Preparation**: `prepare_env.py` sets up the necessary phone and speaker dictionaries from a base model.
2.  **Feature Extraction**: `extract_feature.py` processes the small custom dataset.
3.  **Check OOV**: `check_oov.py` ensures all characters/phones in the new data exist in the base model's vocabulary.
4.  **Training**: `finetune.py` loads a pre-trained checkpoint and resumes training on the new data.

**Sources:**
- `examples/other/tts_finetune/tts3/README.md`
- `examples/other/tts_finetune/tts3/run.sh`
- `examples/other/tts_finetune/tts3/local/finetune.py`

## Synthesis and Inference

After training, synthesis can be performed in two ways:

1.  **Metadata Synthesis**: Synthesizes audio for the test set defined in `metadata.jsonl` [examples/csmsc/tts3/README.md:108-111]().
2.  **End-to-End (E2E) Synthesis**: Synthesizes audio directly from a text file using a full pipeline (Frontend -> AM -> Vocoder) [examples/csmsc/tts3/run.sh:35-39]().

### Static Model Export
Models can be exported to static format for faster inference or deployment:
*   **Paddle Static**: Generates `.pdmodel` and `.pdiparams` [examples/csmsc/tts3/run.sh:41-44]().
*   **ONNX**: Converts static models to ONNX using `paddle2onnx.sh` [examples/csmsc/tts3/run.sh:48-57]().
*   **Paddle-Lite**: Optimizes models for mobile deployment [examples/csmsc/tts3/run.sh:65-73]().

**Sources:**
- `examples/csmsc/tts3/README.md:108-125`
- `examples/csmsc/tts3/run.sh:35-73`

---

# Page: Speech Translation

# Speech Translation (ST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ted_en_zh/st0/README.md](examples/ted_en_zh/st0/README.md)
- [examples/ted_en_zh/st0/conf/transformer_mtl_noam.yaml](examples/ted_en_zh/st0/conf/transformer_mtl_noam.yaml)
- [examples/ted_en_zh/st0/conf/tuning/decode.yaml](examples/ted_en_zh/st0/conf/tuning/decode.yaml)
- [examples/ted_en_zh/st0/local/data.sh](examples/ted_en_zh/st0/local/data.sh)
- [examples/ted_en_zh/st0/local/test.sh](examples/ted_en_zh/st0/local/test.sh)
- [examples/ted_en_zh/st0/run.sh](examples/ted_en_zh/st0/run.sh)
- [examples/ted_en_zh/st1/.gitignore](examples/ted_en_zh/st1/.gitignore)
- [examples/ted_en_zh/st1/README.md](examples/ted_en_zh/st1/README.md)
- [examples/ted_en_zh/st1/RESULTS.md](examples/ted_en_zh/st1/RESULTS.md)
- [examples/ted_en_zh/st1/conf/transformer_mtl_noam.yaml](examples/ted_en_zh/st1/conf/transformer_mtl_noam.yaml)
- [examples/ted_en_zh/st1/conf/tuning/decode.yaml](examples/ted_en_zh/st1/conf/tuning/decode.yaml)
- [examples/ted_en_zh/st1/local/convert_torch_to_paddle.py](examples/ted_en_zh/st1/local/convert_torch_to_paddle.py)
- [examples/ted_en_zh/st1/local/data.sh](examples/ted_en_zh/st1/local/data.sh)
- [examples/ted_en_zh/st1/local/download_pretrain.sh](examples/ted_en_zh/st1/local/download_pretrain.sh)
- [examples/ted_en_zh/st1/local/test.sh](examples/ted_en_zh/st1/local/test.sh)
- [examples/ted_en_zh/st1/path.sh](examples/ted_en_zh/st1/path.sh)
- [examples/ted_en_zh/st1/run.sh](examples/ted_en_zh/st1/run.sh)
- [paddlespeech/audio/utils/tensor_utils.py](paddlespeech/audio/utils/tensor_utils.py)
- [paddlespeech/s2t/exps/u2_kaldi/model.py](paddlespeech/s2t/exps/u2_kaldi/model.py)
- [paddlespeech/s2t/exps/u2_st/bin/test.py](paddlespeech/s2t/exps/u2_st/bin/test.py)
- [paddlespeech/s2t/exps/u2_st/model.py](paddlespeech/s2t/exps/u2_st/model.py)
- [paddlespeech/s2t/frontend/featurizer/text_featurizer.py](paddlespeech/s2t/frontend/featurizer/text_featurizer.py)
- [paddlespeech/s2t/io/converter.py](paddlespeech/s2t/io/converter.py)
- [paddlespeech/s2t/io/dataloader.py](paddlespeech/s2t/io/dataloader.py)
- [paddlespeech/s2t/models/u2_st/u2_st.py](paddlespeech/s2t/models/u2_st/u2_st.py)
- [paddlespeech/s2t/utils/ctc_utils.py](paddlespeech/s2t/utils/ctc_utils.py)
- [utils/avg_model.py](utils/avg_model.py)
- [utils/build_vocab.py](utils/build_vocab.py)
- [utils/compute_mean_std.py](utils/compute_mean_std.py)
- [utils/format_data.py](utils/format_data.py)

</details>



Speech Translation (ST) in PaddleSpeech is a technology that translates audio speech from one language directly into text in another language. This page documents the speech translation capabilities in PaddleSpeech, focusing on the U2ST model architecture, joint ASR-ST training, implementation details, and usage patterns.

## Overview

The Speech Translation system enables direct conversion of spoken content in one language to written text in another language. PaddleSpeech currently supports English-to-Chinese speech translation through its command-line interface and Python API, primarily utilizing the **FAT-ST** (Finetuning Asr Transformer for Speech Translation) approach.

```mermaid
graph LR
    A["Audio in Source Language"] --> B["Speech Translation System"]
    B --> C["Text in Target Language"]
    
    subgraph "Speech Translation Process"
    B
    end
    
    style A fill:white
    style B fill:white
    style C fill:white
```

Sources: `demos/speech_translation/README.md:1-4`, `demos/speech_translation/README_cn.md:1-6`

## Architecture

The Speech Translation component in PaddleSpeech uses the **U2ST** (Unified 2-pass Speech Translation) model, which is based on the Unified Streaming and Non-streaming Two-pass End-to-end architecture. This model enables both end-to-end speech translation and joint training with ASR tasks.

### U2ST Model Architecture

The model implements a hybrid CTC-Attention structure adapted for translation. It can process translation and transcription simultaneously if configured.

```mermaid
graph TD
    subgraph "U2ST Model Architecture [paddlespeech/s2t/models/u2_st/u2_st.py]"
        Input["Audio Input"] --> Encoder["Encoder: ConformerEncoder/TransformerEncoder"]
        Encoder --> ST_Decoder["st_decoder: TransformerDecoder"]
        Encoder --> ASR_Decoder["decoder: TransformerDecoder (Optional)"]
        Encoder --> CTC_Module["ctc: CTCDecoderBase (Optional)"]
        ST_Decoder --> Output["Translation Output"]
        ASR_Decoder --> ASR_Output["Transcription Output"]
        CTC_Module --> CTC_Loss["CTC Loss"]
    end
    
    style Input fill:white
    style Encoder fill:white
    style ST_Decoder fill:white
    style ASR_Decoder fill:white
    style CTC_Module fill:white
    style Output fill:white
    style ASR_Output fill:white
    style CTC_Loss fill:white
```

Sources: `paddlespeech/s2t/models/u2_st/u2_st.py:49-84`, `paddlespeech/s2t/models/u2_st/u2_st.py:85-149`

### Joint ASR-ST Training
The `U2STBaseModel` supports Multi-Task Learning (MTL) by incorporating ASR weights. The total loss is a weighted sum of ST loss and ASR loss (which itself can be a mix of Attention and CTC losses):
- **ST Loss**: Calculated via `_calc_st_loss` using `LabelSmoothingLoss` `[paddlespeech/s2t/models/u2_st/u2_st.py:151-182]()`.
- **ASR Loss**: Calculated via `_calc_att_loss` and `self.ctc` `[paddlespeech/s2t/models/u2_st/u2_st.py:125-146]()`.

## Implementation Details

### U2ST Base Model
The core logic resides in `U2STBaseModel` `[paddlespeech/s2t/models/u2_st/u2_st.py:49-445]()`. It manages the data flow between the encoder and multiple decoders.

| Function | Role | File:Line |
| :--- | :--- | :--- |
| `forward` | Main training pass; computes joint ST/ASR losses | `u2_st.py:85` |
| `_calc_st_loss` | Computes translation loss using `st_decoder` | `u2_st.py:151` |
| `translate` | Inference method using beam search | `u2_st.py:256` |
| `decode` | High-level entry for different decoding strategies | `u2_st.py:370` |

### Training Logic
The `U2STTrainer` handles the optimization loop. It specifically checks if the batch contains both translation and transcription text to enable joint training.

```python
# From paddlespeech/s2t/exps/u2_st/model.py:54-60
if isinstance(text, list) and isinstance(text_len, list):
    # joint training with ASR. Two decoding texts [translation, transcription]
    text, text_transcript = text
    text_len, text_transcript_len = text_len
    loss, st_loss, attention_loss, ctc_loss = self.model(
        audio, audio_len, text, text_len, text_transcript,
        text_transcript_len)
```

Sources: `paddlespeech/s2t/exps/u2_st/model.py:45-120`, `paddlespeech/s2t/models/u2_st/u2_st.py:49-149`

## Dataset Usage: TED-En-Zh

PaddleSpeech provides examples for the **TED-En-Zh** dataset (English speech to Chinese translation). The pipeline includes:

1.  **Data Preparation**: Handled by `local/data.sh`, which performs punctuation removal for English and uses BPE/Character tokenization `[examples/ted_en_zh/st1/local/data.sh:52-101]()`.
2.  **Speed Perturbation**: Generates 0.9x, 1.0x, and 1.1x speed variants to increase robustness `[examples/ted_en_zh/st1/local/data.sh:117-125]()`.
3.  **Feature Extraction**: Computes 80-dimensional log-mel filterbanks (fbank) `[examples/ted_en_zh/st1/local/data.sh:110-115]()`.
4.  **Vocabulary**: Uses `sentencepiece` for English (BPE) and characters for Chinese `[examples/ted_en_zh/st1/local/data.sh:169-173]()`.

### Data Flow for ST Training

```mermaid
graph TD
    subgraph "ST Data Pipeline [paddlespeech/s2t/io/dataloader.py]"
        Manifest["Manifest File (JSONL)"] --> Pipeline["DataPipeline"]
        Pipeline --> Tokenize["audio_tokenize (TextFeaturizer)"]
        Pipeline --> Filter["audio_data_filter"]
        Pipeline --> Fbank["audio_compute_fbank"]
        Pipeline --> SpecAug["audio_spec_aug"]
        Pipeline --> Batch["batched (Batch Size)"]
    end
    
    subgraph "Entities"
        TextFeaturizer["TextFeaturizer [paddlespeech/s2t/frontend/featurizer/text_featurizer.py]"]
        DataLoader["StreamDataLoader [paddlespeech/s2t/io/dataloader.py]"]
    end
    
    style Manifest fill:white
    style Pipeline fill:white
    style Tokenize fill:white
    style Filter fill:white
    style Fbank fill:white
    style SpecAug fill:white
    style Batch fill:white
    style TextFeaturizer fill:white
    style DataLoader fill:white
```

Sources: `paddlespeech/s2t/io/dataloader.py:88-180`, `paddlespeech/s2t/frontend/featurizer/text_featurizer.py:34-104`, `examples/ted_en_zh/st1/local/data.sh:103-167`

## Usage Examples

### Command Line Interface
The `st` subcommand utilizes the `STExecutor`.

```bash
# Basic usage
paddlespeech st --input ./en.wav --model fat_st_ted --src_lang en --tgt_lang zh
```

Sources: `demos/speech_translation/README.md:24-41`

### Python API
Programmatic access via the `STExecutor` class.

```python
import paddle
from paddlespeech.cli.st import STExecutor

st_executor = STExecutor()
result = st_executor(
    model='fat_st_ted',
    audio_file='./en.wav',
    device=paddle.get_device()
)
```

Sources: `demos/speech_translation/README.md:47-68`

## Performance & Benchmarks

The **FAT-ST** model (Finetuning ASR Transformer) shows significant improvements when using joint ASR-ST training and word rewards.

| Configuration | Model Type | BLEU (Char) |
| :--- | :--- | :--- |
| FAT + Transformer + ASR MTL | U2ST | 20.26 |
| FAT + Transformer + ASR MTL (Word Reward) | U2ST | 20.80 |

Sources: `examples/ted_en_zh/st1/RESULTS.md:1-16`, `examples/ted_en_zh/st1/conf/transformer_mtl_noam.yaml:1-50`

### Decoding Parameters
Key tuning parameters found in `conf/tuning/decode.yaml`:
- `beam_size`: 10 `[examples/ted_en_zh/st1/conf/tuning/decode.yaml:2]()`
- `word_reward`: 0.7 `[examples/ted_en_zh/st1/conf/tuning/decode.yaml:4]()`
- `maxlenratio`: 0.3 `[examples/ted_en_zh/st1/conf/tuning/decode.yaml:3]()`

Sources: `examples/ted_en_zh/st1/conf/tuning/decode.yaml:1-12`, `paddlespeech/s2t/models/u2_st/u2_st.py:256-267`

---

# Page: Speaker Verification & Audio Tasks

# Speaker Verification & Audio Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [audio/paddleaudio/datasets/hey_snips.py](audio/paddleaudio/datasets/hey_snips.py)
- [dataset/librispeech/librispeech.py](dataset/librispeech/librispeech.py)
- [dataset/voxceleb/README.md](dataset/voxceleb/README.md)
- [dataset/voxceleb/voxceleb1.py](dataset/voxceleb/voxceleb1.py)
- [dataset/voxceleb/voxceleb2.py](dataset/voxceleb/voxceleb2.py)
- [demos/audio_content_search/README.md](demos/audio_content_search/README.md)
- [demos/audio_content_search/README_cn.md](demos/audio_content_search/README_cn.md)
- [demos/audio_content_search/acs_clinet.py](demos/audio_content_search/acs_clinet.py)
- [demos/audio_content_search/conf/acs_application.yaml](demos/audio_content_search/conf/acs_application.yaml)
- [demos/audio_content_search/conf/words.txt](demos/audio_content_search/conf/words.txt)
- [demos/audio_content_search/conf/ws_conformer_application.yaml](demos/audio_content_search/conf/ws_conformer_application.yaml)
- [demos/audio_content_search/conf/ws_conformer_wenetspeech_application.yaml](demos/audio_content_search/conf/ws_conformer_wenetspeech_application.yaml)
- [demos/audio_content_search/run.sh](demos/audio_content_search/run.sh)
- [demos/custom_streaming_asr/setup_docker.sh](demos/custom_streaming_asr/setup_docker.sh)
- [demos/keyword_spotting/run.sh](demos/keyword_spotting/run.sh)
- [demos/speaker_verification/README.md](demos/speaker_verification/README.md)
- [demos/speaker_verification/README_cn.md](demos/speaker_verification/README_cn.md)
- [demos/speaker_verification/run.sh](demos/speaker_verification/run.sh)
- [demos/speech_server/asr_client.sh](demos/speech_server/asr_client.sh)
- [demos/speech_server/cls_client.sh](demos/speech_server/cls_client.sh)
- [demos/speech_server/server.sh](demos/speech_server/server.sh)
- [demos/speech_server/sid_client.sh](demos/speech_server/sid_client.sh)
- [demos/speech_server/text_client.sh](demos/speech_server/text_client.sh)
- [demos/speech_server/tts_client.sh](demos/speech_server/tts_client.sh)
- [demos/streaming_asr_server/local/punc_server.py](demos/streaming_asr_server/local/punc_server.py)
- [docs/source/cls/custom_dataset.md](docs/source/cls/custom_dataset.md)
- [docs/source/cls/quick_start.md](docs/source/cls/quick_start.md)
- [examples/ami/sd0/local/ami_prepare.py](examples/ami/sd0/local/ami_prepare.py)
- [examples/hey_snips/README.md](examples/hey_snips/README.md)
- [examples/hey_snips/kws0/README.md](examples/hey_snips/kws0/README.md)
- [examples/hey_snips/kws0/conf/mdtc.yaml](examples/hey_snips/kws0/conf/mdtc.yaml)
- [examples/hey_snips/kws0/local/plot.sh](examples/hey_snips/kws0/local/plot.sh)
- [examples/hey_snips/kws0/local/score.sh](examples/hey_snips/kws0/local/score.sh)
- [examples/hey_snips/kws0/local/train.sh](examples/hey_snips/kws0/local/train.sh)
- [examples/hey_snips/kws0/run.sh](examples/hey_snips/kws0/run.sh)
- [examples/voxceleb/README.md](examples/voxceleb/README.md)
- [examples/voxceleb/sv0/RESULT.md](examples/voxceleb/sv0/RESULT.md)
- [examples/voxceleb/sv0/conf/ecapa_tdnn.yaml](examples/voxceleb/sv0/conf/ecapa_tdnn.yaml)
- [examples/voxceleb/sv0/local/data.sh](examples/voxceleb/sv0/local/data.sh)
- [examples/voxceleb/sv0/local/data_prepare.py](examples/voxceleb/sv0/local/data_prepare.py)
- [examples/voxceleb/sv0/local/make_rirs_noise_csv_dataset_from_json.py](examples/voxceleb/sv0/local/make_rirs_noise_csv_dataset_from_json.py)
- [examples/voxceleb/sv0/local/make_vox_csv_dataset_from_json.py](examples/voxceleb/sv0/local/make_vox_csv_dataset_from_json.py)
- [examples/voxceleb/sv0/path.sh](examples/voxceleb/sv0/path.sh)
- [examples/voxceleb/sv0/run.sh](examples/voxceleb/sv0/run.sh)
- [paddlespeech/audio/datasets/esc50.py](paddlespeech/audio/datasets/esc50.py)
- [paddlespeech/cli/vector/infer.py](paddlespeech/cli/vector/infer.py)
- [paddlespeech/cls/__init__.py](paddlespeech/cls/__init__.py)
- [paddlespeech/cls/exps/panns/deploy/predict.py](paddlespeech/cls/exps/panns/deploy/predict.py)
- [paddlespeech/cls/exps/panns/export_model.py](paddlespeech/cls/exps/panns/export_model.py)
- [paddlespeech/cls/exps/panns/predict.py](paddlespeech/cls/exps/panns/predict.py)
- [paddlespeech/cls/exps/panns/train.py](paddlespeech/cls/exps/panns/train.py)
- [paddlespeech/cls/models/panns/panns.py](paddlespeech/cls/models/panns/panns.py)
- [paddlespeech/kws/__init__.py](paddlespeech/kws/__init__.py)
- [paddlespeech/kws/exps/mdtc/collate.py](paddlespeech/kws/exps/mdtc/collate.py)
- [paddlespeech/kws/exps/mdtc/compute_det.py](paddlespeech/kws/exps/mdtc/compute_det.py)
- [paddlespeech/kws/exps/mdtc/plot_det_curve.py](paddlespeech/kws/exps/mdtc/plot_det_curve.py)
- [paddlespeech/kws/exps/mdtc/score.py](paddlespeech/kws/exps/mdtc/score.py)
- [paddlespeech/kws/exps/mdtc/train.py](paddlespeech/kws/exps/mdtc/train.py)
- [paddlespeech/kws/models/__init__.py](paddlespeech/kws/models/__init__.py)
- [paddlespeech/kws/models/loss.py](paddlespeech/kws/models/loss.py)
- [paddlespeech/kws/models/mdtc.py](paddlespeech/kws/models/mdtc.py)
- [paddlespeech/s2t/decoders/recog_bin.py](paddlespeech/s2t/decoders/recog_bin.py)
- [paddlespeech/s2t/utils/cli_utils.py](paddlespeech/s2t/utils/cli_utils.py)
- [paddlespeech/server/engine/acs/python/acs_engine.py](paddlespeech/server/engine/acs/python/acs_engine.py)
- [paddlespeech/server/restful/acs_api.py](paddlespeech/server/restful/acs_api.py)
- [paddlespeech/utils/__init__.py](paddlespeech/utils/__init__.py)
- [paddlespeech/vector/__init__.py](paddlespeech/vector/__init__.py)
- [paddlespeech/vector/cluster/diarization.py](paddlespeech/vector/cluster/diarization.py)
- [paddlespeech/vector/cluster/plda.py](paddlespeech/vector/cluster/plda.py)
- [paddlespeech/vector/exps/ecapa_tdnn/extract_emb.py](paddlespeech/vector/exps/ecapa_tdnn/extract_emb.py)
- [paddlespeech/vector/exps/ecapa_tdnn/test.py](paddlespeech/vector/exps/ecapa_tdnn/test.py)
- [paddlespeech/vector/exps/ecapa_tdnn/train.py](paddlespeech/vector/exps/ecapa_tdnn/train.py)
- [paddlespeech/vector/io/augment.py](paddlespeech/vector/io/augment.py)
- [paddlespeech/vector/io/batch.py](paddlespeech/vector/io/batch.py)
- [paddlespeech/vector/io/dataset.py](paddlespeech/vector/io/dataset.py)
- [paddlespeech/vector/io/embedding_norm.py](paddlespeech/vector/io/embedding_norm.py)
- [paddlespeech/vector/models/ecapa_tdnn.py](paddlespeech/vector/models/ecapa_tdnn.py)
- [paddlespeech/vector/modules/loss.py](paddlespeech/vector/modules/loss.py)
- [paddlespeech/vector/modules/sid_model.py](paddlespeech/vector/modules/sid_model.py)
- [paddlespeech/vector/utils/time.py](paddlespeech/vector/utils/time.py)
- [paddlespeech/vector/utils/vector_utils.py](paddlespeech/vector/utils/vector_utils.py)
- [tests/unit/tts/test_pwg.py](tests/unit/tts/test_pwg.py)
- [utils/DER.py](utils/DER.py)
- [utils/addjson.py](utils/addjson.py)
- [utils/apply-cmvn.py](utils/apply-cmvn.py)
- [utils/copy-feats.py](utils/copy-feats.py)
- [utils/md-eval.pl](utils/md-eval.pl)
- [utils/merge_scp2json.py](utils/merge_scp2json.py)
- [utils/scp2json.py](utils/scp2json.py)
- [utils/tokenizer.perl](utils/tokenizer.perl)
- [utils/update_json.sh](utils/update_json.sh)

</details>



This page documents the Speaker Verification system and auxiliary audio tasks in PaddleSpeech, including Audio Classification (PANNS), Keyword Spotting (MDTC), Speaker Diarization, and Audio Content Search.

## 1. Speaker Verification

Speaker verification (or voiceprint recognition) extracts speaker-specific embeddings to verify identities. The core implementation relies on the **ECAPA-TDNN** architecture.

### 1.1. System Architecture & Code Entities
The system bridges high-level CLI commands to low-level model implementations through the `VectorExecutor`.

```mermaid
graph TD
    subgraph "CLI/API Layer"
        CLI["paddlespeech vector"] -- calls --> VectorExecutor["VectorExecutor"]
    end

    subgraph "Code Entity Space: paddlespeech.vector"
        VectorExecutor -- uses --> SID["SpeakerIdetification"]
        SID -- wraps --> ECAPA["EcapaTdnn"]
        VectorExecutor -- calls --> Preprocess["feature_normalize"]
    end

    subgraph "Data Flow"
        Audio["WAV Input"] --> Load["soundfile_load"]
        Load --> Mel["melspectrogram"]
        Mel --> ECAPA
        ECAPA --> Embed["192-dim Embedding"]
    end

    style VectorExecutor fill:none,stroke-dasharray: 5 5
    style SID fill:none,stroke-dasharray: 5 5
```

**Key Components:**
*   **VectorExecutor**: The orchestration class for inference tasks like embedding extraction (`spk`) and similarity scoring (`score`) [paddlespeech/cli/vector/infer.py:36-102]().
*   **SpeakerIdetification**: A wrapper class that handles the backbone model and classification heads during training [paddlespeech/vector/modules/sid_model.py:36]().
*   **EcapaTdnn**: The backbone architecture featuring 1D-convolutions, SE-Res2Blocks, and Attentive Statistical Pooling [paddlespeech/vector/models/ecapa_tdnn.py]().

**Sources:**
*   [paddlespeech/cli/vector/infer.py:36-102]()
*   [paddlespeech/vector/modules/sid_model.py:36-82]()
*   [paddlespeech/vector/models/ecapa_tdnn.py]()

### 1.2. Implementation Details
*   **Feature Extraction**: Audio is converted to 80-bin Mel-spectrograms using `melspectrogram` [paddlespeech/cli/vector/infer.py:31]().
*   **Similarity Scoring**: Uses Cosine Similarity to compare two embeddings, returning a score typically in the range [0, 1] [paddlespeech/cli/vector/infer.py:181-183]().
*   **Training**: Employs `LogSoftmaxWrapper` with `AdditiveAngularMargin` (AAM) loss to enhance speaker discriminability [paddlespeech/vector/exps/ecapa_tdnn/train.py:94-96]().
*   **Augmentation**: Uses a pipeline including `DropFreq`, `DropChunk`, and reverberation to improve robustness [paddlespeech/vector/io/augment.py:37-130]().

**Sources:**
*   [paddlespeech/cli/vector/infer.py:181-183]()
*   [paddlespeech/vector/exps/ecapa_tdnn/train.py:94-96]()
*   [paddlespeech/vector/io/augment.py:37-130]()

---

## 2. Speaker Diarization

Speaker Diarization ("who spoke when") involves segmenting audio and clustering segments by speaker identity.

### 2.1. Diarization Pipeline
The process involves extracting embeddings for short segments and applying clustering algorithms.

```mermaid
graph LR
    Input["Audio Stream"] --> VAD["Voice Activity Detection"]
    VAD --> Segments["Audio Segments"]
    Segments --> Embedding["ECAPA-TDNN Embedding"]
    Embedding --> Cluster["Spectral Clustering / PLDA"]
    Cluster --> Output["Speaker Labels + Timestamps"]
```

**Key Functions:**
*   **spectral_embedding**: Computes spectral embeddings from an adjacency matrix for clustering [paddlespeech/vector/cluster/diarization.py:198-202]().
*   **PLDA**: Probabilistic Linear Discriminant Analysis is used for scoring speaker similarity in a latent space [paddlespeech/vector/cluster/plda.py]().

**Sources:**
*   [paddlespeech/vector/cluster/diarization.py:198-202]()
*   [paddlespeech/vector/cluster/plda.py]()

---

## 3. Audio Classification (PANNS)

PaddleSpeech supports Large-Scale Pretrained Audio Neural Networks (PANNs) for audio tagging and classification.

### 3.1. PANNS Implementation
The `Predictor` class in the deployment scripts handles static model inference.

*   **Model**: The `PANNs` model architecture is defined in `paddlespeech/cls/models/panns/panns.py`().
*   **Inference**: The `Predictor.predict` method extracts features via `LogMelSpectrogram` and runs the Paddle Inference engine [paddlespeech/cls/exps/panns/deploy/predict.py:67-136]().
*   **Classes**: Supports standard datasets like ESC-50 for environmental sound classification [paddlespeech/cls/exps/panns/deploy/predict.py:20]().

**Sources:**
*   [paddlespeech/cls/exps/panns/deploy/predict.py:67-136]()
*   [paddlespeech/cls/models/panns/panns.py]()

---

## 4. Keyword Spotting (KWS)

Keyword spotting detects specific "wake words" in a continuous audio stream.

### 4.1. MDTC Model
PaddleSpeech implements the **MDTC** (Multi-scale Depthwise Temporal Convolution) model for KWS.

*   **Architecture**: Defined in `paddlespeech/kws/models/mdtc.py`().
*   **Training**: The training script `paddlespeech/kws/exps/mdtc/train.py` handles the optimization of keyword detection [paddlespeech/kws/exps/mdtc/train.py]().
*   **Evaluation**: Uses Detection Error Trade-off (DET) curves and False Rejection Rate (FRR) / False Alarm Rate (FAR) metrics [paddlespeech/kws/exps/mdtc/compute_det.py]().

**Sources:**
*   [paddlespeech/kws/models/mdtc.py]()
*   [paddlespeech/kws/exps/mdtc/train.py]()

---

## 5. Audio Content Search

This task enables searching for specific audio content within a large database using semantic or acoustic similarity.

### 5.1. Search Flow
The system typically integrates an ASR engine with a vector database (like Milvus).

```mermaid
graph TD
    Query["Audio Query"] --> ASR["ASR Engine"]
    ASR --> Text["Query Text"]
    Text --> Search["AcsEngine (Search)"]
    Search -- queries --> DB["Vector Database / Milvus"]
    DB -- returns --> Results["Audio Matches"]
```

**Key Component:**
*   **AcsEngine**: The `AcsEngine` (Audio Content Search Engine) manages the logic for indexing and searching audio files [paddlespeech/server/engine/acs/python/acs_engine.py]().
*   **Configuration**: Uses YAML files to define ASR models (e.g., Conformer WenetSpeech) and search parameters [demos/audio_content_search/conf/acs_application.yaml]().

**Sources:**
*   [paddlespeech/server/engine/acs/python/acs_engine.py]()
*   [demos/audio_content_search/conf/acs_application.yaml]()

---

## 6. Usage Summary Table

| Task | CLI Command | Model | Default Sample Rate |
| :--- | :--- | :--- | :--- |
| Speaker Verification | `paddlespeech vector` | `ecapatdnn_voxceleb12` | 16000 Hz |
| Audio Classification | `paddlespeech cls` | `panns` | 16000 Hz / 44100 Hz |
| Keyword Spotting | `paddlespeech kws` | `mdtc` | 16000 Hz |

**Sources:**
*   [paddlespeech/cli/vector/infer.py:45-67]()
*   [demos/speaker_verification/README.md:27-52]()

---

# Page: Server & Client

# Server & Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/speech_server/README.md](demos/speech_server/README.md)
- [demos/speech_server/README_cn.md](demos/speech_server/README_cn.md)
- [demos/speech_server/conf/application.yaml](demos/speech_server/conf/application.yaml)
- [demos/speech_server/conf/conformer_talcs_application.yaml](demos/speech_server/conf/conformer_talcs_application.yaml)
- [demos/streaming_asr_server/README.md](demos/streaming_asr_server/README.md)
- [demos/streaming_asr_server/README_cn.md](demos/streaming_asr_server/README_cn.md)
- [demos/streaming_tts_server/README.md](demos/streaming_tts_server/README.md)
- [demos/streaming_tts_server/README_cn.md](demos/streaming_tts_server/README_cn.md)
- [demos/streaming_tts_server/client.sh](demos/streaming_tts_server/client.sh)
- [demos/streaming_tts_server/conf/tts_online_application.yaml](demos/streaming_tts_server/conf/tts_online_application.yaml)
- [demos/streaming_tts_server/conf/tts_online_ws_application.yaml](demos/streaming_tts_server/conf/tts_online_ws_application.yaml)
- [demos/streaming_tts_server/server.sh](demos/streaming_tts_server/server.sh)
- [examples/other/g2p/get_g2p_data.py](examples/other/g2p/get_g2p_data.py)
- [examples/other/g2p/path.sh](examples/other/g2p/path.sh)
- [examples/other/tn/path.sh](examples/other/tn/path.sh)
- [paddlespeech/server/__init__.py](paddlespeech/server/__init__.py)
- [paddlespeech/server/base_commands.py](paddlespeech/server/base_commands.py)
- [paddlespeech/server/bin/__init__.py](paddlespeech/server/bin/__init__.py)
- [paddlespeech/server/bin/paddlespeech_client.py](paddlespeech/server/bin/paddlespeech_client.py)
- [paddlespeech/server/bin/paddlespeech_server.py](paddlespeech/server/bin/paddlespeech_server.py)
- [paddlespeech/server/engine/asr/__init__.py](paddlespeech/server/engine/asr/__init__.py)
- [paddlespeech/server/engine/asr/python/__init__.py](paddlespeech/server/engine/asr/python/__init__.py)
- [paddlespeech/server/engine/engine_factory.py](paddlespeech/server/engine/engine_factory.py)
- [paddlespeech/server/engine/engine_warmup.py](paddlespeech/server/engine/engine_warmup.py)
- [paddlespeech/server/engine/tts/__init__.py](paddlespeech/server/engine/tts/__init__.py)
- [paddlespeech/server/engine/tts/paddleinference/__init__.py](paddlespeech/server/engine/tts/paddleinference/__init__.py)
- [paddlespeech/server/entry.py](paddlespeech/server/entry.py)
- [paddlespeech/server/restful/api.py](paddlespeech/server/restful/api.py)
- [paddlespeech/server/restful/request.py](paddlespeech/server/restful/request.py)
- [paddlespeech/server/restful/response.py](paddlespeech/server/restful/response.py)
- [paddlespeech/server/util.py](paddlespeech/server/util.py)
- [paddlespeech/server/utils/audio_handler.py](paddlespeech/server/utils/audio_handler.py)
- [utils/gen_duration_from_textgrid.py](utils/gen_duration_from_textgrid.py)

</details>



This page provides a comprehensive overview of the server-client architecture in PaddleSpeech, which enables speech services such as ASR (Automatic Speech Recognition), TTS (Text-to-Speech), CLS (Audio Classification), and more to be deployed as accessible services. For information about specific speech tasks, see the dedicated pages: [Speech-to-Text (ASR)](#3), [Text-to-Speech (TTS)](#4), [Speaker Verification & Audio Tasks](#6), etc.

## Architecture Overview

The PaddleSpeech server-client system follows a modular architecture that allows for flexible deployment and communication options. The system supports both HTTP (RESTful) and WebSocket protocols, with the latter being particularly important for streaming services.

```mermaid
graph TD
    subgraph "Client Components"
        CLI["paddlespeech_client"] --> |Command Line| ClientExecutors["Client Executors"]
        PythonAPI["Python API"] --> ClientExecutors
        
        ClientExecutors --> ASRClientExecutor["ASRClientExecutor"]
        ClientExecutors --> ASROnlineClientExecutor["ASROnlineClientExecutor"]
        ClientExecutors --> TTSClientExecutor["TTSClientExecutor"]
        ClientExecutors --> TTSOnlineClientExecutor["TTSOnlineClientExecutor"]
        ClientExecutors --> CLSClientExecutor["CLSClientExecutor"]
        ClientExecutors --> VectorClientExecutor["VectorClientExecutor"]
        
        ASRClientExecutor --> |HTTP| ASRHTTPHandler["ASRHTTPHandler"]
        ASROnlineClientExecutor --> |WebSocket| ASRWSHandler["ASRWsAudioHandler"]
        TTSClientExecutor --> |HTTP| TTSHTTPRequest["HTTP Request"]
        TTSOnlineClientExecutor --> |HTTP/WebSocket| TTSHandler["TTSHandler"]
        CLSClientExecutor --> |HTTP| CLSHTTPRequest["HTTP Request"]
        VectorClientExecutor --> |HTTP| VectorHTTPHandler["VectorHTTPHandler"]
    end
    
    ASRHTTPHandler --> |HTTP| ServerApp["FastAPI App"]
    ASRWSHandler --> |WebSocket| ServerApp
    TTSHTTPRequest --> |HTTP| ServerApp
    TTSHandler --> |HTTP/WebSocket| ServerApp
    CLSHTTPRequest --> |HTTP| ServerApp
    VectorHTTPHandler --> |HTTP| ServerApp
    
    subgraph "Server Components"
        ConfigFile["YAML Config File"] --> ServerExecutor["ServerExecutor"]
        ServerExecutor --> |Initialize| ServerApp
        
        ServerApp --> HTTPRouter["RESTful API Router"]
        ServerApp --> WSRouter["WebSocket API Router"]
        
        HTTPRouter --> |"/paddlespeech/asr"| ASRHTTPEndpoint["ASR HTTP Endpoint"]
        HTTPRouter --> |"/paddlespeech/tts"| TTSHTTPEndpoint["TTS HTTP Endpoint"]
        HTTPRouter --> |"/paddlespeech/cls"| CLSHTTPEndpoint["CLS HTTP Endpoint"]
        HTTPRouter --> |"/paddlespeech/vector"| VectorHTTPEndpoint["Vector HTTP Endpoint"]
        HTTPRouter --> |"/paddlespeech/text"| TextHTTPEndpoint["Text HTTP Endpoint"]
        
        WSRouter --> |"/paddlespeech/asr/streaming"| ASRWSEndpoint["ASRWsAudioHandler"]
        WSRouter --> |"/paddlespeech/tts/streaming"| TTSWSEndpoint["TTS WebSocket Endpoint"]
        
        ServerExecutor --> |"init_engine_pool"| EnginePool["engine_pool"]
        EnginePool --> ASREngine["ASREngine"]
        EnginePool --> TTSEngine["TTSEngine"]
        EnginePool --> CLSEngine["CLSEngine"]
        EnginePool --> VectorEngine["VectorEngine"]
        EnginePool --> TextEngine["TextEngine"]
    end
```

Sources:
- [paddlespeech/server/bin/paddlespeech_server.py:39-117]()
- [paddlespeech/server/bin/paddlespeech_client.py:40-43]()
- [paddlespeech/server/engine/engine_factory.py:21-69]()
- [paddlespeech/server/engine/engine_pool.py:1-25]()
- [paddlespeech/server/restful/api.py:1-50]()
- [paddlespeech/server/utils/audio_handler.py:74-97]()

## Engine Factory and Engine Types

The `EngineFactory` is a static utility that creates specific engine instances based on the task name and the requested engine type (e.g., `python`, `inference`, `online-onnx`). This configuration-driven design allows users to switch between experimental dynamic graph models and high-performance deployment models without changing application logic.

```mermaid
graph TD
    EF["EngineFactory.get_engine"] --> |"asr, python"| ASRPY["ASREngine (python)"]
    EF --> |"asr, inference"| ASRINF["ASREngine (inference)"]
    EF --> |"asr, online-onnx"| ASRONNX["ASREngine (online-onnx)"]
    
    EF --> |"tts, python"| TTSPY["TTSEngine (python)"]
    EF --> |"tts, inference"| TTSINF["TTSEngine (inference)"]
    EF --> |"tts, online-onnx"| TTSONNX["TTSEngine (online-onnx)"]
    
    EF --> |"cls, python"| CLSPY["CLSEngine (python)"]
    EF --> |"text, python"| TEXTPY["TextEngine (python)"]
    EF --> |"vector, python"| VECPY["VectorEngine (python)"]
    EF --> |"acs, python"| ACSPY["ACSEngine (python)"]
```

Sources:
- [paddlespeech/server/engine/engine_factory.py:21-69]()
- [paddlespeech/server/engine/engine_pool.py:1-25]()

## Server Implementation

The server is built on **FastAPI** and uses **Uvicorn** as the ASGI server. It supports a "warm-up" mechanism during startup to ensure that models are loaded and ready for the first request.

### ServerExecutor
The `ServerExecutor` handles the lifecycle of the service, including loading the YAML configuration, initializing the `engine_pool`, setting up routers for the chosen protocol (HTTP or WebSocket), and performing model warm-ups.

### Configuration
Configurations are managed via YAML files (e.g., `application.yaml`). Key parameters include:
- `engine_list`: Defines which services to start (e.g., `asr_python`, `tts_inference`).
- `protocol`: Sets the global communication protocol (`http` or `websocket`).
- `device`: Specifies the execution device (`cpu` or `gpu:id`) for each engine.

For details, see [Server Setup & Configuration](#7.1).

Sources:
- [paddlespeech/server/bin/paddlespeech_server.py:52-117]()
- [paddlespeech/server/engine/engine_warmup.py:1-30]()
- [demos/speech_server/conf/application.yaml:6-12]()

## Client Implementation

The `paddlespeech_client` provides a unified interface to interact with the server. It encapsulates complex logic such as audio chunking for streaming, Base64 encoding/decoding, and Pydantic-based request/response validation.

### Client Executors
| Executor | Task | Protocol |
| :--- | :--- | :--- |
| `ASRClientExecutor` | Offline Recognition | HTTP |
| `ASROnlineClientExecutor` | Streaming Recognition | WebSocket |
| `TTSClientExecutor` | Offline Synthesis | HTTP |
| `TTSOnlineClientExecutor` | Streaming Synthesis | HTTP / WebSocket |
| `CLSClientExecutor` | Audio Classification | HTTP |
| `VectorClientExecutor` | Speaker Verification | HTTP |

For details, see [Client Commands & APIs](#7.2).

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:46-430]()
- [paddlespeech/server/restful/response.py:32-264]()

## Request-Response Flow

### HTTP Flow
Used for offline tasks where the full audio or text is processed at once.
1. Client sends a JSON request (often containing Base64 encoded audio).
2. FastAPI router directs the request to the specific `ASREngine` or `TTSEngine`.
3. Server returns a structured JSON response (e.g., `ASRResponse` or `TTSResponse`).

### WebSocket Flow (Streaming)
Used for real-time applications like Live Captioning or Streaming Synthesis.
1. **Handshake**: Client sends a start signal with metadata (sample rate, format).
2. **Streaming**: Client sends audio chunks (PCM bytes). The server processes these via `ASRWsAudioHandler` and returns partial transcripts.
3. **End**: Client sends an end signal to receive the final result.

For details, see [Streaming Services](#7.3).

Sources:
- [paddlespeech/server/utils/audio_handler.py:149-198]()
- [paddlespeech/server/restful/response.py:36-95]()

## Usage Examples

### Starting the Server
```bash
paddlespeech_server start --config_file ./conf/application.yaml
```

### Calling from Python API
```python
from paddlespeech.server.bin.paddlespeech_client import ASRClientExecutor
asrclient_executor = ASRClientExecutor()
res = asrclient_executor(input="./zh.wav", server_ip="127.0.0.1", port=8090)
```

Sources:
- [demos/speech_server/README.md:35-37]()
- [demos/speech_server/README.md:131-142]()

---

# Page: Server Setup & Configuration

# Server Setup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/speech_server/README.md](demos/speech_server/README.md)
- [demos/speech_server/README_cn.md](demos/speech_server/README_cn.md)
- [demos/speech_server/conf/application.yaml](demos/speech_server/conf/application.yaml)
- [demos/speech_server/conf/conformer_talcs_application.yaml](demos/speech_server/conf/conformer_talcs_application.yaml)
- [demos/streaming_asr_server/README.md](demos/streaming_asr_server/README.md)
- [demos/streaming_asr_server/README_cn.md](demos/streaming_asr_server/README_cn.md)
- [demos/streaming_asr_server/conf/application.yaml](demos/streaming_asr_server/conf/application.yaml)
- [demos/streaming_asr_server/conf/ws_conformer_application.yaml](demos/streaming_asr_server/conf/ws_conformer_application.yaml)
- [demos/streaming_asr_server/conf/ws_conformer_talcs_application.yaml](demos/streaming_asr_server/conf/ws_conformer_talcs_application.yaml)
- [demos/streaming_asr_server/conf/ws_conformer_wenetspeech_application.yaml](demos/streaming_asr_server/conf/ws_conformer_wenetspeech_application.yaml)
- [demos/streaming_asr_server/conf/ws_conformer_wenetspeech_application_faster.yaml](demos/streaming_asr_server/conf/ws_conformer_wenetspeech_application_faster.yaml)
- [demos/streaming_asr_server/conf/ws_ds2_application.yaml](demos/streaming_asr_server/conf/ws_ds2_application.yaml)
- [demos/streaming_tts_server/README.md](demos/streaming_tts_server/README.md)
- [demos/streaming_tts_server/README_cn.md](demos/streaming_tts_server/README_cn.md)
- [demos/streaming_tts_server/client.sh](demos/streaming_tts_server/client.sh)
- [demos/streaming_tts_server/conf/tts_online_application.yaml](demos/streaming_tts_server/conf/tts_online_application.yaml)
- [demos/streaming_tts_server/conf/tts_online_ws_application.yaml](demos/streaming_tts_server/conf/tts_online_ws_application.yaml)
- [demos/streaming_tts_server/server.sh](demos/streaming_tts_server/server.sh)
- [paddlespeech/resource/resource.py](paddlespeech/resource/resource.py)
- [paddlespeech/server/conf/application.yaml](paddlespeech/server/conf/application.yaml)
- [paddlespeech/server/conf/ws_conformer_application.yaml](paddlespeech/server/conf/ws_conformer_application.yaml)
- [paddlespeech/server/conf/ws_conformer_wenetspeech_application_faster.yaml](paddlespeech/server/conf/ws_conformer_wenetspeech_application_faster.yaml)
- [paddlespeech/server/conf/ws_ds2_application.yaml](paddlespeech/server/conf/ws_ds2_application.yaml)
- [paddlespeech/server/engine/asr/online/onnx/asr_engine.py](paddlespeech/server/engine/asr/online/onnx/asr_engine.py)
- [paddlespeech/server/engine/asr/online/paddleinference/asr_engine.py](paddlespeech/server/engine/asr/online/paddleinference/asr_engine.py)
- [paddlespeech/server/engine/asr/paddleinference/asr_engine.py](paddlespeech/server/engine/asr/paddleinference/asr_engine.py)
- [paddlespeech/server/engine/asr/python/asr_engine.py](paddlespeech/server/engine/asr/python/asr_engine.py)
- [paddlespeech/server/engine/engine_pool.py](paddlespeech/server/engine/engine_pool.py)
- [paddlespeech/server/engine/engine_warmup.py](paddlespeech/server/engine/engine_warmup.py)
- [paddlespeech/server/engine/tts/online/onnx/tts_engine.py](paddlespeech/server/engine/tts/online/onnx/tts_engine.py)
- [paddlespeech/server/engine/tts/online/python/tts_engine.py](paddlespeech/server/engine/tts/online/python/tts_engine.py)
- [paddlespeech/server/engine/tts/paddleinference/tts_engine.py](paddlespeech/server/engine/tts/paddleinference/tts_engine.py)
- [paddlespeech/server/engine/tts/python/tts_engine.py](paddlespeech/server/engine/tts/python/tts_engine.py)
- [paddlespeech/server/restful/asr_api.py](paddlespeech/server/restful/asr_api.py)
- [paddlespeech/server/restful/tts_api.py](paddlespeech/server/restful/tts_api.py)
- [paddlespeech/server/utils/onnx_infer.py](paddlespeech/server/utils/onnx_infer.py)
- [paddlespeech/server/utils/paddle_predictor.py](paddlespeech/server/utils/paddle_predictor.py)
- [paddlespeech/t2s/exps/transformer_tts/preprocess.py](paddlespeech/t2s/exps/transformer_tts/preprocess.py)
- [paddlespeech/t2s/exps/transformer_tts/synthesize_e2e.py](paddlespeech/t2s/exps/transformer_tts/synthesize_e2e.py)

</details>



This document provides a detailed technical guide for setting up and configuring the PaddleSpeech server. The server architecture is designed to be highly modular, supporting multiple speech tasks (ASR, TTS, CLS, etc.) across various execution backends (Python dynamic graph, Paddle Inference static graph, and ONNX Runtime).

## Overview of Server Architecture

The PaddleSpeech server is built on **FastAPI** and **Uvicorn**, providing a high-performance API layer. The core logic resides in the `ServerExecutor` which manages the lifecycle of speech engines through an engine pool and configuration-driven initialization.

### System Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        UserRequest["User Request (Audio/Text)"]
    end

    subgraph "Code Entity Space (Server)"
        ServerExecutor["paddlespeech.server.bin.paddlespeech_server:ServerExecutor"]
        EnginePool["paddlespeech.server.engine.engine_pool:EnginePool"]
        BaseEngine["paddlespeech.server.engine.base_engine:BaseEngine"]
        
        subgraph "Task Specific Engines"
            ASREngine["paddlespeech.server.engine.asr.python.asr_engine:ASREngine"]
            TTSEngine["paddlespeech.server.engine.tts.python.tts_engine:TTSEngine"]
            CLSEngine["paddlespeech.server.engine.cls.python.cls_engine:CLSEngine"]
        end

        subgraph "Protocol Handlers"
            ASRRouter["paddlespeech.server.restful.asr_api:router"]
            TTSRouter["paddlespeech.server.restful.tts_api:router"]
        end
    end

    UserRequest --> ServerExecutor
    ServerExecutor --> EnginePool
    EnginePool --> ASREngine
    EnginePool --> TTSEngine
    EnginePool --> CLSEngine
    ASREngine --|> BaseEngine
    TTSEngine --|> BaseEngine
    CLSEngine --|> BaseEngine
    ServerExecutor --> ASRRouter
    ServerExecutor --> TTSRouter
```

Sources: 
- [paddlespeech/server/bin/paddlespeech_server.py:64-82]()
- [paddlespeech/server/engine/engine_pool.py:1-50]()
- [paddlespeech/server/restful/asr_api.py:1-30]()

## Configuration (application.yaml)

The server behavior is controlled by a YAML configuration file. The most critical parameter is `engine_list`, which defines which tasks and engine types are loaded at startup.

### Engine List Naming Convention
The format is `<speech task>_<engine type>`. Supported types include:
- `python`: Dynamic graph inference (PaddlePaddle).
- `inference`: Static graph inference (Paddle Inference).
- `online`: Streaming inference (Python).
- `online-onnx`: High-performance streaming inference (ONNX Runtime).

### Sample Configuration Structure

```yaml
host: 0.0.0.0
port: 8090
protocol: 'http' # 'http' or 'websocket'
engine_list: ['asr_python', 'tts_python']

asr_python:
    model: 'conformer_wenetspeech'
    lang: 'zh'
    device: 'cpu' # set 'gpu:id' or 'cpu'
    decode_method: 'attention_rescoring'

tts_python:
    am: 'fastspeech2_csmsc'   
    voc: 'pwgan_csmsc'
    device: 'cpu'
```

Sources:
- [paddlespeech/server/conf/application.yaml:6-113]()
- [demos/speech_server/README_cn.md:23-31]()

## Deployment with Different Engine Types

### 1. Python Engine (`*_python`)
Uses the standard PaddleSpeech CLI executors for inference. This is the easiest to set up as it uses the same dynamic graph models used during training.
- **Key Class**: `ASREngine` in `paddlespeech/server/engine/asr/python/asr_engine.py`

### 2. Inference Engine (`*_inference`)
Uses **Paddle Inference** for optimized execution of static graphs. This requires `.pdmodel` and `.pdiparams` files.
- **Configuration**: Requires `am_predictor_conf` and `voc_predictor_conf` to tune IR optimization and thread counts.
- **Implementation**: Uses `init_predictor` and `run_model` utilities.

Sources:
- [paddlespeech/server/engine/tts/paddleinference/tts_engine.py:41-101]()
- [paddlespeech/server/utils/paddle_predictor.py:1-50]()

### 3. ONNX Engine (`*_online-onnx`)
Designed for low-latency streaming. It utilizes `onnxruntime` to execute models exported to ONNX format.
- **Streaming Parameters**:
    - `am_block`: Number of valid frames per chunk.
    - `am_pad`: Padding frames to maintain context and avoid boundary artifacts.
- **FastDeploy Support**: Some engines are optimized for FastDeploy integration for even higher throughput.

Sources:
- [paddlespeech/server/engine/tts/online/onnx/tts_engine.py:37-130]()
- [demos/streaming_tts_server/README_cn.md:26-36]()

## Server Warm-up Mechanism

To eliminate the "first-request delay" caused by lazy loading of CUDA kernels or model weights, PaddleSpeech implements a warm-up mechanism during server startup.

```mermaid
sequenceDiagram
    participant S as ServerExecutor
    participant W as engine_warmup.py
    participant EP as EnginePool
    participant E as TaskEngine

    S->>EP: init_engine_pool(config)
    EP->>E: Initialize (Load Models)
    S->>W: warm_up(engine_pool)
    loop for each engine in engine_list
        W->>E: engine.postprocess(test_input)
        E-->>W: Response Time
        Note over W: Log: "The first response time of warm up: X.X s"
    end
    S->>S: Start Uvicorn
```

Sources:
- [paddlespeech/server/engine/engine_warmup.py:20-80]()
- [demos/streaming_tts_server/README_cn.md:60-63]()

## FastDeploy Streaming TTS Serving

For high-concurrency streaming TTS, the `online-onnx` engine type is recommended. It supports `fastspeech2_cnndecoder` which is specifically designed for chunk-based inference.

| Parameter | Recommended (mb_melgan) | Recommended (hifigan) |
| :--- | :--- | :--- |
| `voc_pad` | 14 (consistent with non-streaming) | 19 (consistent with non-streaming) |
| `voc_block` | 36 | 36 |
| `am_pad` | 12 | 12 |

When `am_pad` is set to 12 for `fastspeech2_cnndecoder`, the streaming output is mathematically identical to non-streaming synthesis.

Sources:
- [demos/streaming_tts_server/README_cn.md:27-36]()
- [paddlespeech/server/engine/tts/online/onnx/tts_engine.py:94-130]()

## Execution Commands

### Starting the Server
The server can be started via the CLI or Python API.

**CLI**:
```bash
paddlespeech_server start --config_file ./conf/application.yaml --log_file ./log/paddlespeech.log
```

**Python API**:
```python
from paddlespeech.server.bin.paddlespeech_server import ServerExecutor
server_executor = ServerExecutor()
server_executor(config_file="./conf/application.yaml")
```

### Checking Model Statistics
To list all models supported by the current server installation:
```bash
paddlespeech_server stats --task asr
```

Sources:
- [paddlespeech/server/bin/paddlespeech_server.py:45-60]()
- [demos/speech_server/README_cn.md:33-46]()

---

# Page: Client Commands & APIs

# Client Commands & APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/streaming_asr_server/server.sh](demos/streaming_asr_server/server.sh)
- [demos/streaming_asr_server/test.sh](demos/streaming_asr_server/test.sh)
- [examples/other/g2p/get_g2p_data.py](examples/other/g2p/get_g2p_data.py)
- [examples/other/g2p/path.sh](examples/other/g2p/path.sh)
- [examples/other/tn/path.sh](examples/other/tn/path.sh)
- [paddlespeech/server/README.md](paddlespeech/server/README.md)
- [paddlespeech/server/README_cn.md](paddlespeech/server/README_cn.md)
- [paddlespeech/server/bin/paddlespeech_client.py](paddlespeech/server/bin/paddlespeech_client.py)
- [paddlespeech/server/conf/tts_online_application.yaml](paddlespeech/server/conf/tts_online_application.yaml)
- [paddlespeech/server/engine/engine_factory.py](paddlespeech/server/engine/engine_factory.py)
- [paddlespeech/server/engine/tts/online/__init__.py](paddlespeech/server/engine/tts/online/__init__.py)
- [paddlespeech/server/engine/vector/__init__.py](paddlespeech/server/engine/vector/__init__.py)
- [paddlespeech/server/engine/vector/python/__init__.py](paddlespeech/server/engine/vector/python/__init__.py)
- [paddlespeech/server/engine/vector/python/vector_engine.py](paddlespeech/server/engine/vector/python/vector_engine.py)
- [paddlespeech/server/restful/api.py](paddlespeech/server/restful/api.py)
- [paddlespeech/server/restful/request.py](paddlespeech/server/restful/request.py)
- [paddlespeech/server/restful/response.py](paddlespeech/server/restful/response.py)
- [paddlespeech/server/tests/tts/offline/http_client.py](paddlespeech/server/tests/tts/offline/http_client.py)
- [paddlespeech/server/tests/tts/online/http_client.py](paddlespeech/server/tests/tts/online/http_client.py)
- [paddlespeech/server/tests/tts/online/ws_client.py](paddlespeech/server/tests/tts/online/ws_client.py)
- [paddlespeech/server/utils/audio_handler.py](paddlespeech/server/utils/audio_handler.py)
- [paddlespeech/server/utils/audio_process.py](paddlespeech/server/utils/audio_process.py)
- [paddlespeech/server/utils/util.py](paddlespeech/server/utils/util.py)
- [paddlespeech/server/ws/asr_api.py](paddlespeech/server/ws/asr_api.py)
- [paddlespeech/server/ws/tts_api.py](paddlespeech/server/ws/tts_api.py)
- [utils/gen_duration_from_textgrid.py](utils/gen_duration_from_textgrid.py)
- [utils/zh_tn.py](utils/zh_tn.py)

</details>



This page documents the `paddlespeech_client` command-line tool and Python APIs for accessing PaddleSpeech server services. The client supports multiple speech tasks including ASR, TTS, audio classification, speaker verification, and text processing through both HTTP and WebSocket protocols.

The client implementation is located in [paddlespeech/server/bin/paddlespeech_client.py:1-817]().

For server setup and configuration, see page 7.1.

## Client Architecture

The architecture bridges the user-facing CLI/Python API with the underlying network protocols and server endpoints. It utilizes specialized executors and protocol handlers to manage data flow.

Title: PaddleSpeech Client Architecture and Communication Flow

```mermaid
graph TB
    subgraph CLI["Command Line Interface"]
        CMD["paddlespeech_client command"]
    end
    
    subgraph Executors["Client Executor Classes"]
        ASRClientExecutor["ASRClientExecutor<br/>[paddlespeech_client.py:283]"]
        ASROnlineClientExecutor["ASROnlineClientExecutor<br/>[paddlespeech_client.py:401]"]
        TTSClientExecutor["TTSClientExecutor<br/>[paddlespeech_client.py:48]"]
        TTSOnlineClientExecutor["TTSOnlineClientExecutor<br/>[paddlespeech_client.py:170]"]
        CLSClientExecutor["CLSClientExecutor<br/>[paddlespeech_client.py:504]"]
        VectorClientExecutor["VectorClientExecutor<br/>[paddlespeech_client.py:630]"]
        TextClientExecutor["TextClientExecutor<br/>[paddlespeech_client.py:562]"]
        ACSClientExecutor["ACSClientExecutor<br/>[paddlespeech_client.py:736]"]
    end
    
    subgraph Handlers["Protocol Handlers"]
        ASRHttpHandler["ASRHttpHandler<br/>[audio_handler.py:208]"]
        ASRWsAudioHandler["ASRWsAudioHandler<br/>[audio_handler.py:74]"]
        TTSHttpHandler["TTSHttpHandler<br/>[audio_handler.py:241]"]
        TTSWsHandler["TTSWsHandler<br/>[audio_handler.py:249]"]
        VectorHttpHandler["VectorHttpHandler<br/>[audio_handler.py:715]"]
        VectorScoreHttpHandler["VectorScoreHttpHandler<br/>[audio_handler.py:722]"]
        TextHttpHandler["TextHttpHandler<br/>[audio_handler.py:30]"]
    end
    
    subgraph Protocol["Network Protocols"]
        HTTP["HTTP/REST"]
        WebSocket["WebSocket"]
    end
    
    subgraph Server["PaddleSpeech Server"]
        RESTEndpoints["REST API Endpoints"]
        WSEndpoints["WebSocket Endpoints"]
    end
    
    CMD --> ASRClientExecutor & ASROnlineClientExecutor & TTSClientExecutor & TTSOnlineClientExecutor & CLSClientExecutor & VectorClientExecutor & TextClientExecutor
    
    ASRClientExecutor --> ASRHttpHandler
    ASROnlineClientExecutor --> ASRWsAudioHandler
    TTSClientExecutor --> HTTP
    TTSOnlineClientExecutor --> TTSHttpHandler & TTSWsHandler
    CLSClientExecutor --> HTTP
    VectorClientExecutor --> VectorHttpHandler & VectorScoreHttpHandler
    TextClientExecutor --> TextHttpHandler
    ACSClientExecutor --> ASRHttpHandler
    
    ASRHttpHandler --> HTTP
    ASRWsAudioHandler --> WebSocket
    TTSHttpHandler --> HTTP
    TTSWsHandler --> WebSocket
    VectorHttpHandler --> HTTP
    VectorScoreHttpHandler --> HTTP
    TextHttpHandler --> HTTP
    
    HTTP --> RESTEndpoints
    WebSocket --> WSEndpoints
```

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:40-43]()
- [paddlespeech/server/bin/paddlespeech_client.py:46-817]()
- [paddlespeech/server/utils/audio_handler.py:30-728]()

## Client Executor Classes

The client provides executor classes registered via the `@cli_client_register` decorator. Each executor inherits from `BaseExecutor` and implements command-line argument parsing and execution logic.

| Client Executor | Task | Protocol | Command | Registration |
|-----------------|------|----------|---------|--------------|
| `TTSClientExecutor` | Text-to-Speech | HTTP | `paddlespeech_client.tts` | [paddlespeech/server/bin/paddlespeech_client.py:46-47]() |
| `TTSOnlineClientExecutor` | Streaming TTS | HTTP/WebSocket | `paddlespeech_client.tts_online` | [paddlespeech/server/bin/paddlespeech_client.py:167-169]() |
| `ASRClientExecutor` | Speech Recognition | HTTP | `paddlespeech_client.asr` | [paddlespeech/server/bin/paddlespeech_client.py:281-282]() |
| `ASROnlineClientExecutor` | Streaming ASR | WebSocket | `paddlespeech_client.asr_online` | [paddlespeech/server/bin/paddlespeech_client.py:398-400]() |
| `CLSClientExecutor` | Audio Classification | HTTP | `paddlespeech_client.cls` | [paddlespeech/server/bin/paddlespeech_client.py:502-503]() |
| `TextClientExecutor` | Text Processing | HTTP | `paddlespeech_client.text` | [paddlespeech/server/bin/paddlespeech_client.py:560-561]() |
| `VectorClientExecutor` | Speaker Verification | HTTP | `paddlespeech_client.vector` | [paddlespeech/server/bin/paddlespeech_client.py:628-629]() |
| `ACSClientExecutor` | Audio Content Search | HTTP | `paddlespeech_client.acs` | [paddlespeech/server/bin/paddlespeech_client.py:734-735]() |

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:40-43]()
- [paddlespeech/server/bin/paddlespeech_client.py:46-817]()

## Usage Methods

Each client executor supports two usage modes:

1. **Command Line**: Via `paddlespeech_client <command> [options]`
2. **Python API**: Via direct instantiation and invocation of executor classes

### Command Line Interface

The command-line interface is implemented through `argparse` in each executor's `__init__` method. The `execute()` method parses arguments and calls the `__call__()` method with appropriate parameters.

General syntax:
```bash
paddlespeech_client <command> --server_ip <ip> --port <port> [task-specific options]
```

Example structure from `ASRClientExecutor`:
```python
def __init__(self):
    self.parser = argparse.ArgumentParser(prog='paddlespeech_client.asr')
    self.parser.add_argument('--server_ip', type=str, default='127.0.0.1')
    self.parser.add_argument('--port', type=int, default=8090)
    # ... additional arguments
    
def execute(self, argv: List[str]) -> bool:
    args = self.parser.parse_args(argv)
    res = self(input=args.input, server_ip=args.server_ip, ...)
    return True/False
```

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:284-323]()
- [paddlespeech/server/bin/paddlespeech_client.py:324-353]()

### Python API

Each executor can be called directly as a Python function after instantiation. The `__call__()` method is decorated with `@stats_wrapper` for metrics collection.

Example pattern:
```python
from paddlespeech.server.bin.paddlespeech_client import ASRClientExecutor

executor = ASRClientExecutor()
result = executor(
    input="path/to/audio.wav",
    server_ip="127.0.0.1",
    port=8090,
    # ... additional parameters
)
```

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:136-164]()
- [paddlespeech/server/bin/paddlespeech_client.py:355-395]()

## ASR Client

### ASRClientExecutor

The `ASRClientExecutor` handles offline speech recognition via HTTP. It uses `ASRHttpHandler` to communicate with the server.

Title: ASR Client Request Flow

```mermaid
sequenceDiagram
    participant User
    participant ASRClientExecutor["ASRClientExecutor"]
    participant ASRHttpHandler["ASRHttpHandler"]
    participant Server["HTTP Server<br/>/paddlespeech/asr"]
    
    User->>ASRClientExecutor: execute() or __call__()
    ASRClientExecutor->>ASRHttpHandler: run(input, audio_format, sample_rate, lang)
    ASRHttpHandler->>ASRHttpHandler: wav2base64()
    ASRHttpHandler->>Server: POST with JSON<br/>{"audio": base64, "audio_format": "wav", ...}
    Server->>ASRHttpHandler: {"result": {"transcription": "..."}}
    ASRHttpHandler->>ASRClientExecutor: result dict
    ASRClientExecutor->>User: transcription text
```

#### Command-line Usage

```bash
paddlespeech_client asr --server_ip 127.0.0.1 --port 8090 --input ./zh.wav \
    --sample_rate 16000 --lang zh_cn --audio_format wav
```

#### Arguments

Defined in [paddlespeech/server/bin/paddlespeech_client.py:288-322]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--server_ip` | str | 127.0.0.1 | Server IP address |
| `--port` | int | 8090 | Server port |
| `--input` | str | required | Audio file path |
| `--protocol` | str | http | Protocol (http/websocket) |
| `--sample_rate` | int | 16000 | Audio sample rate |
| `--lang` | str | zh_cn | Language code |
| `--audio_format` | str | wav | Audio format |

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:281-395]()
- [paddlespeech/server/utils/audio_handler.py:207-239]()

## ASR Online Client (Streaming)

### ASROnlineClientExecutor

The `ASROnlineClientExecutor` handles streaming speech recognition via WebSocket. It uses `ASRWsAudioHandler` to maintain a persistent connection and send audio chunks.

Title: Streaming ASR WebSocket Protocol

```mermaid
sequenceDiagram
    participant Client["ASROnlineClientExecutor"]
    participant Handler["ASRWsAudioHandler"]
    participant Server["WebSocket Server<br/>/paddlespeech/asr/streaming"]
    participant PuncServer["Punctuation Server<br/>(optional)"]
    
    Client->>Handler: run(wavfile_path)
    Handler->>Server: WebSocket connect
    Handler->>Server: {"signal": "start", "name": "test.wav", "nbest": 1}
    Server->>Handler: {"status": "ok", "signal": "server_ready"}
    
    loop For each audio chunk (85ms)
        Handler->>Handler: read_wave() yields chunk
        Handler->>Server: chunk.tobytes()
        Server->>Handler: {"result": "partial transcription"}
    end
    
    Handler->>PuncServer: POST text (if enabled)
    PuncServer->>Handler: punctuated text
    
    Handler->>Server: {"signal": "end", "name": "test.wav"}
    Server->>Handler: {"result": "final", "times": [...]}
    Handler->>Client: result dict with transcription
```

#### ASRWsAudioHandler

The `ASRWsAudioHandler` class at [paddlespeech/server/utils/audio_handler.py:74-204]() implements:

1. **read_wave()**: Yields 85ms audio chunks (1360 samples at 16kHz) from [paddlespeech/server/utils/audio_handler.py:99-130]().
2. **run()**: Async method that:
   - Establishes WebSocket connection to `ws://{url}:{port}/paddlespeech/asr/streaming` [paddlespeech/server/utils/audio_handler.py:149]().
   - Sends start signal as JSON [paddlespeech/server/utils/audio_handler.py:161]().
   - Streams audio chunks as bytes [paddlespeech/server/utils/audio_handler.py:167]().
   - Receives incremental recognition results.
   - Optionally calls punctuation server via `TextHttpHandler` [paddlespeech/server/utils/audio_handler.py:173]().
   - Sends end signal and receives final result with word timings [paddlespeech/server/utils/audio_handler.py:185]().

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:398-499]()
- [paddlespeech/server/utils/audio_handler.py:74-204]()

## TTS Client

### TTSClientExecutor

The `TTSClientExecutor` handles offline text-to-speech synthesis via HTTP POST to `/paddlespeech/tts`.

Title: TTS Client Request-Response Flow

```mermaid
sequenceDiagram
    participant User
    participant TTSClientExecutor["TTSClientExecutor"]
    participant Server["HTTP Server<br/>/paddlespeech/tts"]
    
    User->>TTSClientExecutor: __call__(input="text", ...)
    TTSClientExecutor->>Server: POST JSON<br/>{"text": "...", "spk_id": 0, "speed": 1.0, ...}
    Server->>Server: Text Frontend + AM + Vocoder
    Server->>TTSClientExecutor: {"result": {"audio": "base64...", "duration": 3.6}}
    TTSClientExecutor->>TTSClientExecutor: postprocess() decodes base64
    TTSClientExecutor->>User: saves to .wav or .pcm file
```

#### Arguments

Defined in [paddlespeech/server/bin/paddlespeech_client.py:53-82]():

| Argument | Type | Default | Choices | Description |
|----------|------|---------|---------|-------------|
| `--input` | str | required | - | Text to synthesize |
| `--spk_id` | int | 0 | - | Speaker ID |
| `--speed` | float | 1.0 | - | Audio speed multiplier |
| `--volume` | float | 1.0 | - | Audio volume multiplier |
| `--sample_rate`| int | 0 | [0, 8000, 16000]| Output sample rate |
| `--output` | str | None | - | Output file path |

#### Request/Response Schemas

Requests use `TTSRequest` and responses follow `TTSResponse` Pydantic models.

**TTSRequest Schema** [paddlespeech/server/restful/request.py:48-69]():
- `text`: str
- `spk_id`: int (default 0)
- `speed`: float (default 1.0)
- `volume`: float (default 1.0)
- `sample_rate`: int (default 0)
- `save_path`: Optional[str]

**TTSResponse Schema** [paddlespeech/server/restful/response.py:70-94]():
- `success`: bool
- `code`: int
- `message`: Message object
- `result`: `TTSResult` object (contains `audio` as base64 string, `duration`, etc.)

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:46-164]()
- [paddlespeech/server/restful/request.py:48-69]()
- [paddlespeech/server/restful/response.py:70-94]()

## TTS Online Client (Streaming)

### TTSOnlineClientExecutor

The `TTSOnlineClientExecutor` handles streaming TTS via either HTTP or WebSocket. It uses `TTSHttpHandler` or `TTSWsHandler` based on the protocol parameter.

Title: Streaming TTS Protocol Selection

```mermaid
graph TB
    TTSOnlineClientExecutor["TTSOnlineClientExecutor<br/>__call__()"]
    
    subgraph Protocol["Protocol Selection"]
        HTTP["protocol == 'http'"]
        WS["protocol == 'websocket'"]
    end
    
    subgraph Handlers["Handler Classes"]
        TTSHttpHandler["TTSHttpHandler<br/>[audio_handler.py:241]"]
        TTSWsHandler["TTSWsHandler<br/>[audio_handler.py:249]"]
    end
    
    subgraph Servers["Server Endpoints"]
        HTTPEndpoint["POST /paddlespeech/tts/streaming"]
        WSEndpoint["WebSocket<br/>/paddlespeech/tts/streaming"]
    end
    
    TTSOnlineClientExecutor --> HTTP
    TTSOnlineClientExecutor --> WS
    
    HTTP --> TTSHttpHandler
    WS --> TTSWsHandler
    
    TTSHttpHandler --> HTTPEndpoint
    TTSWsHandler --> WSEndpoint
```

#### Handler Implementation

**TTSHttpHandler** [paddlespeech/server/utils/audio_handler.py:241-327]():
- POSTs to `/paddlespeech/tts/streaming`.
- Receives chunked audio responses.
- Measures first/final response time and RTF (Real-Time Factor).

**TTSWsHandler** [paddlespeech/server/utils/audio_handler.py:330-484]():
- Establishes WebSocket connection.
- Sends start signal with text and spk_id.
- Receives audio chunks asynchronously.
- Sends finish signal.

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:167-279]()
- [paddlespeech/server/utils/audio_handler.py:241-484]()

## CLS Client

### CLSClientExecutor

The `CLSClientExecutor` performs audio classification via HTTP POST to `/paddlespeech/cls`.

#### Request/Response Format

The `__call__()` method at [paddlespeech/server/bin/paddlespeech_client.py:544-557]():

**Request (CLSRequest)** [paddlespeech/server/restful/request.py:74-84]():
```json
{
    "audio": "base64_encoded_audio_data",
    "topk": 1
}
```

**Response (CLSResponse)** [paddlespeech/server/restful/response.py:110-133]():
```json
{
    "success": true,
    "code": 0,
    "message": {"description": "success"},
    "result": {
        "topk": 1,
        "results": [
            {"class_name": "Speech", "prob": 0.9027}
        ]
    }
}
```

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:502-557]()
- [paddlespeech/server/restful/request.py:74-84]()
- [paddlespeech/server/restful/response.py:110-133]()

## Vector Client

### VectorClientExecutor

The `VectorClientExecutor` handles speaker verification tasks via two tasks: `spk` (embedding extraction) and `score` (similarity scoring).

Title: Vector Client Task Flow

```mermaid
graph TB
    VectorClientExecutor["VectorClientExecutor<br/>__call__()"]
    
    subgraph Task["Task Selection"]
        SPK["task == 'spk'"]
        SCORE["task == 'score'"]
    end
    
    subgraph Handlers["Handler Classes"]
        VectorHttpHandler["VectorHttpHandler"]
        VectorScoreHttpHandler["VectorScoreHttpHandler"]
    end
    
    subgraph Endpoints["Server Endpoints"]
        VectorEndpoint["POST /paddlespeech/vector"]
        ScoreEndpoint["POST /paddlespeech/vector/score"]
    end
    
    VectorClientExecutor --> SPK
    VectorClientExecutor --> SCORE
    
    SPK --> VectorHttpHandler
    SCORE --> VectorScoreHttpHandler
    
    VectorHttpHandler --> VectorEndpoint
    VectorScoreHttpHandler --> ScoreEndpoint
```

#### Request Schemas

**VectorRequest** [paddlespeech/server/restful/request.py:96-110]():
- `audio`: str (base64)
- `task`: str ("spk")
- `audio_format`: str
- `sample_rate`: int

**VectorScoreRequest** [paddlespeech/server/restful/request.py:112-127]():
- `enroll_audio`: str (base64)
- `test_audio`: str (base64)
- `task`: str ("score")
- `audio_format`: str
- `sample_rate`: int

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:628-731]()
- [paddlespeech/server/restful/request.py:96-127]()
- [paddlespeech/server/restful/response.py:168-216]()

## Text Client

### TextClientExecutor

The `TextClientExecutor` performs punctuation restoration via HTTP POST to `/paddlespeech/text`. It uses `TextHttpHandler` internally.

#### TextHttpHandler Implementation

The `TextHttpHandler` class at [paddlespeech/server/utils/audio_handler.py:30-71]() implements:
- `run(text)`: POSTs text to `/paddlespeech/text` and returns `punc_text` from the response.

**Response (TextResponse)** [paddlespeech/server/restful/response.py:145-162]():
```json
{
    "success": true,
    "code": 0,
    "message": {"description": "success"},
    "result": {
        "punc_text": "你好，飞桨"
    }
}
```

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:560-625]()
- [paddlespeech/server/utils/audio_handler.py:30-71]()
- [paddlespeech/server/restful/response.py:141-162]()

## Audio Processing Utilities

Client handlers utilize various utility functions for data preparation and post-processing:

- `wav2base64(wav_file)` [paddlespeech/server/utils/util.py:19-26](): Reads a wave file and converts it to a base64 encoded string.
- `wav2pcm(wavfile, pcmfile)` [paddlespeech/server/utils/audio_process.py:22-35](): Converts WAV files to raw PCM data.
- `pcm2wav(pcm_file, wav_file)` [paddlespeech/server/utils/audio_process.py:37-59](): Wraps raw PCM data in a WAV header.
- `save_audio(bytes_data, audio_path)` [paddlespeech/server/utils/audio_process.py:146-175](): Saves raw bytes as PCM or WAV based on the file extension.
- `compute_delay(receive_time_list, chunk_duration_list)` [paddlespeech/server/utils/util.py:82-104](): Calculates network and processing delay for streaming chunks.

Sources:
- [paddlespeech/server/utils/util.py:1-104]()
- [paddlespeech/server/utils/audio_process.py:1-175]()

---

# Page: Streaming Services

# Streaming Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/audio_searching/README.md](demos/audio_searching/README.md)
- [demos/audio_searching/README_cn.md](demos/audio_searching/README_cn.md)
- [demos/audio_searching/img/result.png](demos/audio_searching/img/result.png)
- [demos/audio_searching/src/audio_search.py](demos/audio_searching/src/audio_search.py)
- [demos/audio_searching/src/encode.py](demos/audio_searching/src/encode.py)
- [demos/audio_searching/src/mysql_helpers.py](demos/audio_searching/src/mysql_helpers.py)
- [demos/audio_searching/src/operations/count.py](demos/audio_searching/src/operations/count.py)
- [demos/audio_searching/src/operations/drop.py](demos/audio_searching/src/operations/drop.py)
- [demos/audio_searching/src/operations/load.py](demos/audio_searching/src/operations/load.py)
- [demos/audio_searching/src/operations/search.py](demos/audio_searching/src/operations/search.py)
- [demos/audio_searching/src/test_audio_search.py](demos/audio_searching/src/test_audio_search.py)
- [demos/audio_searching/src/test_vpr_search.py](demos/audio_searching/src/test_vpr_search.py)
- [demos/audio_searching/src/vpr_search.py](demos/audio_searching/src/vpr_search.py)
- [demos/speech_server/README.md](demos/speech_server/README.md)
- [demos/speech_server/README_cn.md](demos/speech_server/README_cn.md)
- [demos/speech_server/conf/application.yaml](demos/speech_server/conf/application.yaml)
- [demos/speech_server/conf/conformer_talcs_application.yaml](demos/speech_server/conf/conformer_talcs_application.yaml)
- [demos/streaming_asr_server/README.md](demos/streaming_asr_server/README.md)
- [demos/streaming_asr_server/README_cn.md](demos/streaming_asr_server/README_cn.md)
- [demos/streaming_tts_server/README.md](demos/streaming_tts_server/README.md)
- [demos/streaming_tts_server/README_cn.md](demos/streaming_tts_server/README_cn.md)
- [demos/streaming_tts_server/client.sh](demos/streaming_tts_server/client.sh)
- [demos/streaming_tts_server/conf/tts_online_application.yaml](demos/streaming_tts_server/conf/tts_online_application.yaml)
- [demos/streaming_tts_server/conf/tts_online_ws_application.yaml](demos/streaming_tts_server/conf/tts_online_ws_application.yaml)
- [demos/streaming_tts_server/server.sh](demos/streaming_tts_server/server.sh)
- [paddlespeech/s2t/frontend/speech.py](paddlespeech/s2t/frontend/speech.py)
- [paddlespeech/server/engine/asr/online/__init__.py](paddlespeech/server/engine/asr/online/__init__.py)
- [paddlespeech/server/engine/asr/online/ctc_search.py](paddlespeech/server/engine/asr/online/ctc_search.py)
- [paddlespeech/server/engine/engine_warmup.py](paddlespeech/server/engine/engine_warmup.py)
- [paddlespeech/server/tests/asr/online/README.md](paddlespeech/server/tests/asr/online/README.md)
- [paddlespeech/server/tests/asr/online/README_cn.md](paddlespeech/server/tests/asr/online/README_cn.md)
- [paddlespeech/server/tests/asr/online/microphone_client.py](paddlespeech/server/tests/asr/online/microphone_client.py)
- [paddlespeech/server/utils/buffer.py](paddlespeech/server/utils/buffer.py)
- [paddlespeech/server/utils/vad.py](paddlespeech/server/utils/vad.py)
- [paddlespeech/server/ws/api.py](paddlespeech/server/ws/api.py)

</details>



This page documents the streaming implementation for Automatic Speech Recognition (ASR) and Text-to-Speech (TTS) services in PaddleSpeech. It details the chunk-based processing logic, WebSocket communication protocols, and advanced integrations like audio searching with Milvus.

## Streaming ASR Service

The streaming ASR service processes audio in real-time using the WebSocket protocol, enabling incremental transcription results as the user speaks.

### Chunk-Based Processing
Streaming ASR relies on the `ChunkBuffer` class to manage incoming audio bytes and slice them into overlapping windows for the model.

```mermaid
graph TD
    subgraph "Audio Buffering Space"
        Input["Raw PCM Bytes"] --> CB["ChunkBuffer [paddlespeech/server/utils/buffer.py]"]
        CB --> FG["frame_generator()"]
        FG --> Window["Window (window_n frames)"]
    end

    subgraph "ASR Engine Space"
        Window --> Model["ASR Model (Conformer/DS2)"]
        Model --> Search["CTCPrefixBeamSearch [paddlespeech/server/engine/asr/online/ctc_search.py]"]
        Search --> Res["Incremental Result"]
    end
    
    Res --> WS["WebSocket API [paddlespeech/server/ws/api.py]"]
```

**Key Parameters in `ChunkBuffer`**:
*   `window_n`: The number of frames in a single decoding window (default: 7) [paddlespeech/server/utils/buffer.py:27]().
*   `shift_n`: The number of frames to shift between windows (default: 4) [paddlespeech/server/utils/buffer.py:28]().
*   `sample_rate`: Typically 16000 for ASR models [paddlespeech/server/utils/buffer.py:31]().

### Decoding Logic
The `CTCPrefixBeamSearch` class maintains the state across chunks to ensure transcription continuity [paddlespeech/server/engine/asr/online/ctc_search.py:25-45](). It uses `cur_hyps` to store the prefix and scores from previous chunks, preventing the need to re-process the entire audio stream [paddlespeech/server/engine/asr/online/ctc_search.py:91-94]().

Sources:
- paddlespeech/server/utils/buffer.py
- paddlespeech/server/engine/asr/online/ctc_search.py
- demos/streaming_asr_server/README.md

## Streaming TTS Service

Streaming TTS allows for audio playback to begin before the entire text synthesis is finished. It supports both HTTP and WebSocket protocols [demos/streaming_tts_server/README.md:24]().

### Chunking and Padding (am_block, voc_block, padding)
To maintain high audio quality during streaming, PaddleSpeech uses overlapping chunks defined by `block` and `pad` parameters. The `pad` frames eliminate boundary artifacts caused by streaming inference [demos/streaming_tts_server/README.md:29-32]().

| Component | Parameter | Role | Optimal Values (Consistency) |
| :--- | :--- | :--- | :--- |
| **Acoustic Model (AM)** | `am_block` | Valid frames per chunk | 72 |
| | `am_pad` | Padding frames (front/back) | 12 (for `fastspeech2_cnndecoder`) |
| **Vocoder (Voc)** | `voc_block` | Valid frames per chunk | 36 |
| | `voc_pad` | Padding frames (front/back) | 14 (for `mb_melgan`), 19 (for `hifigan`) |

**Inference Speed vs. Quality**:
*   `mb_melgan` is faster but has lower quality than `hifigan` [demos/streaming_tts_server/README.md:37]().
*   `online-onnx` engine type is significantly faster than the standard `online` (Python) engine [demos/streaming_tts_server/README.md:27]().

Sources:
- demos/streaming_tts_server/README.md
- demos/streaming_tts_server/conf/tts_online_application.yaml

## Audio Searching with Milvus

PaddleSpeech provides a demo for large-scale audio similarity retrieval using the Milvus vector database and MySQL [demos/audio_searching/README.md:8-12]().

### System Architecture

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAudio["User Query Audio"]
        SimilarAudio["Retrieved Audio Clips"]
    end

    subgraph "Code Entity Space"
        UserAudio --> PS_Model["get_audio_embedding() [demos/audio_searching/src/encode.py]"]
        PS_Model --> Milvus["milvus_cli.search() [demos/audio_searching/src/operations/search.py]"]
        Milvus --> ID["Vector ID"]
        ID --> MySQL["mysql_cli.query_by_id() [demos/audio_searching/src/mysql_helpers.py]"]
        MySQL --> SimilarAudio
    end
```

### Data Flow for Library Construction
1.  **Feature Extraction**: Audios are converted to 192-dimension (default for `ecapatdnn`) vectors using `get_audio_embedding` [demos/audio_searching/src/operations/load.py:48]().
2.  **Vector Storage**: Vectors are inserted into Milvus via `milvus_cli.insert()`, which returns unique IDs [demos/audio_searching/src/operations/load.py:81]().
3.  **Metadata Storage**: The mapping between Milvus IDs and audio file paths/speaker IDs is stored in MySQL [demos/audio_searching/src/operations/load.py:84]().

Sources:
- demos/audio_searching/README.md
- demos/audio_searching/src/operations/load.py
- demos/audio_searching/src/audio_search.py

## Combined ASR + Punctuation Services

For real-time applications, the `ASROnlineClientExecutor` can be configured to call a punctuation service after the final ASR result is obtained [demos/streaming_asr_server/README_cn.md:146-147]().

```mermaid
sequenceDiagram
    participant Client as ASROnlineClientExecutor
    participant ASR as ASR Streaming Server (WS)
    participant Punc as Punctuation Server (HTTP)

    Client->>ASR: Send Audio Chunks
    ASR-->>Client: Partial Results
    ASR->>Client: Final ASR Result (No Punctuation)
    Client->>Punc: HTTP POST (Text)
    Punc-->>Client: Text with Punctuation
```

**Client Configuration**:
The punctuation server is specified via `--punc.server_ip` and `--punc.server_port` parameters during the client call [demos/streaming_asr_server/README_cn.md:146-147]().

Sources:
- demos/streaming_asr_server/README_cn.md
- paddlespeech/server/bin/paddlespeech_client.py (implied by client usage)

---

# Page: Examples & Demos

# Examples & Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio/paddleaudio/backends/common.py](audio/paddleaudio/backends/common.py)
- [audio/tests/features/base.py](audio/tests/features/base.py)
- [audio/tests/features/test_istft.py](audio/tests/features/test_istft.py)
- [audio/tests/features/test_log_melspectrogram.py](audio/tests/features/test_log_melspectrogram.py)
- [audio/tests/features/test_spectrogram.py](audio/tests/features/test_spectrogram.py)
- [audio/tests/features/test_stft.py](audio/tests/features/test_stft.py)
- [demos/audio_tagging/README.md](demos/audio_tagging/README.md)
- [demos/audio_tagging/README_cn.md](demos/audio_tagging/README_cn.md)
- [demos/automatic_video_subtitiles/README.md](demos/automatic_video_subtitiles/README.md)
- [demos/automatic_video_subtitiles/README_cn.md](demos/automatic_video_subtitiles/README_cn.md)
- [demos/metaverse/README.md](demos/metaverse/README.md)
- [demos/metaverse/README_cn.md](demos/metaverse/README_cn.md)
- [demos/metaverse/run.sh](demos/metaverse/run.sh)
- [demos/punctuation_restoration/README.md](demos/punctuation_restoration/README.md)
- [demos/punctuation_restoration/README_cn.md](demos/punctuation_restoration/README_cn.md)
- [demos/speech_recognition/README.md](demos/speech_recognition/README.md)
- [demos/speech_recognition/README_cn.md](demos/speech_recognition/README_cn.md)
- [demos/speech_translation/README.md](demos/speech_translation/README.md)
- [demos/speech_translation/README_cn.md](demos/speech_translation/README_cn.md)
- [demos/speech_web/README.md](demos/speech_web/README.md)
- [demos/speech_web/speech_server/src/ernie_sat.py](demos/speech_web/speech_server/src/ernie_sat.py)
- [demos/speech_web/speech_server/src/finetune.py](demos/speech_web/speech_server/src/finetune.py)
- [demos/speech_web/speech_server/src/ge2e_clone.py](demos/speech_web/speech_server/src/ge2e_clone.py)
- [demos/speech_web/speech_server/src/tdnn_clone.py](demos/speech_web/speech_server/src/tdnn_clone.py)
- [demos/speech_web/speech_server/src/util.py](demos/speech_web/speech_server/src/util.py)
- [demos/speech_web/speech_server/vc.py](demos/speech_web/speech_server/vc.py)
- [demos/speech_web/web_client/src/components/Experience.vue](demos/speech_web/web_client/src/components/Experience.vue)
- [demos/speech_web/web_client/src/components/SubMenu/ERNIE_SAT/ERNIE_SAT.vue](demos/speech_web/web_client/src/components/SubMenu/ERNIE_SAT/ERNIE_SAT.vue)
- [demos/speech_web/web_client/src/components/SubMenu/FineTune/FineTune.vue](demos/speech_web/web_client/src/components/SubMenu/FineTune/FineTune.vue)
- [demos/speech_web/web_client/src/components/SubMenu/VoiceClone/VoiceClone.vue](demos/speech_web/web_client/src/components/SubMenu/VoiceClone/VoiceClone.vue)
- [demos/story_talker/README.md](demos/story_talker/README.md)
- [demos/story_talker/README_cn.md](demos/story_talker/README_cn.md)
- [demos/story_talker/run.sh](demos/story_talker/run.sh)
- [demos/style_fs2/README.md](demos/style_fs2/README.md)
- [demos/style_fs2/README_cn.md](demos/style_fs2/README_cn.md)
- [demos/text_to_speech/README.md](demos/text_to_speech/README.md)
- [demos/text_to_speech/README_cn.md](demos/text_to_speech/README_cn.md)
- [docs/tutorial/asr/tutorial_deepspeech2.ipynb](docs/tutorial/asr/tutorial_deepspeech2.ipynb)
- [docs/tutorial/asr/tutorial_transformer.ipynb](docs/tutorial/asr/tutorial_transformer.ipynb)
- [docs/tutorial/cls/cls_tutorial.ipynb](docs/tutorial/cls/cls_tutorial.ipynb)
- [docs/tutorial/st/st_tutorial.ipynb](docs/tutorial/st/st_tutorial.ipynb)
- [docs/tutorial/tts/tts_tutorial.ipynb](docs/tutorial/tts/tts_tutorial.ipynb)
- [examples/tess/cls0/local/train.py](examples/tess/cls0/local/train.py)
- [paddlespeech/audio/backends/common.py](paddlespeech/audio/backends/common.py)
- [utils/compute-cmvn-stats.py](utils/compute-cmvn-stats.py)
- [utils/feat-to-shape.py](utils/feat-to-shape.py)

</details>



This page provides a high-level overview of the example applications and training configurations available in PaddleSpeech. These resources demonstrate how to use PaddleSpeech's capabilities for various speech AI tasks, ranging from basic CLI tools to advanced cross-modal applications like the Metaverse and Story Talker.

## Overview

PaddleSpeech includes two main categories of practical code:
1.  **Demos**: Ready-to-use applications (CLI, Web, Mobile) showcasing core functionality [demos/speech_recognition/README.md:2-8]().
2.  **Examples**: Training configurations and scripts for specific datasets (e.g., AISHELL, LibriSpeech) [demos/speech_web/README.md:19-27]().

### Bridge: Code Entities to Application Space
The following diagram maps high-level application features to the specific Python classes and server entry points that implement them.

```mermaid
graph TD
    subgraph "Application Layer"
        CLI["CLI Commands"]
        WebUI["Vue3 Web Client"]
        Notebooks["Jupyter Tutorials"]
    end

    subgraph "Logic & Execution Space"
        ASRExec["ASRExecutor"]
        TTSExec["TTSExecutor"]
        STExec["STExecutor"]
        CLSExec["CLSExecutor"]
        VC_Server["vc.py (Server)"]
        Main_Server["main.py (Server)"]
    end

    subgraph "Core Tasks"
        ASR["Speech Recognition"]
        TTS["Speech Synthesis"]
        ST["Speech Translation"]
        CLS["Audio Tagging"]
        VC["Voice Cloning"]
        SAT["ERNIE-SAT (Editing)"]
    end

    CLI --> ASRExec
    CLI --> TTSExec
    CLI --> STExec
    CLI --> CLSExec

    WebUI --> Main_Server
    WebUI --> VC_Server

    Main_Server --> ASRExec
    Main_Server --> TTSExec
    
    VC_Server --> VC
    VC_Server --> SAT

    ASRExec --> ASR
    TTSExec --> TTS
    STExec --> ST
    CLSExec --> CLS
```
Sources: [demos/speech_recognition/README.md:63-75](), [demos/text_to_speech/README_cn.md:128-135](), [demos/speech_web/README.md:10-27](), [demos/audio_tagging/README.md:60-70](), [demos/speech_translation/README.md:51-61]().

## Basic Speech Demos

Basic demos cover the essential building blocks of speech technology. These are accessible via the `paddlespeech` command-line tool or simple Python API calls.

*   **Automatic Speech Recognition (ASR)**: Transcribes audio files (WAV) into text. Supports Chinese, English, and Code-Switching models like `conformer_talcs` [demos/speech_recognition/README.md:24-33]().
*   **Text-to-Speech (TTS)**: Synthesizes speech from text using acoustic models (e.g., `FastSpeech2`) and vocoders (e.g., `HiFiGAN`) [demos/text_to_speech/README.md:18-23]().
*   **Audio Tagging (CLS)**: Labels audio clips with AudioSet tags (e.g., Cat, Music, Speech) using models like `panns_cnn14` [demos/audio_tagging/README.md:25-39]().
*   **Speech Translation (ST)**: Instantly translates spoken phrases into a second language using models like `fat_st_ted` [demos/speech_translation/README.md:3-7]().
*   **Punctuation Restoration**: A text-task demo often piped with ASR to add punctuation to raw transcriptions [demos/speech_recognition/README.md:32-33]().

For step-by-step guides on these core features, see **[Basic Speech Demos](#8.1)**.

## Advanced Demos & Deployment

Advanced demos showcase the integration of PaddleSpeech with other toolkits (like PaddleNLP and PaddleGAN) and deployment on specific hardware.

### Cross-Modal & Interactive Demos
*   **Metaverse**: Combines `TTS` with `PaddleGAN` to make a person in a static image "speak" with synchronized lip movements [demos/metaverse/README.md:4-10]().
*   **Story Talker**: Integrates `PaddleOCR` to read text from books and `PaddleSpeech` to synthesize the audio [docs/tutorial/tts/tts_tutorial.ipynb:9-12]().
*   **Speech Web App**: A full-stack demo using a **Vue3** frontend and a **FastAPI** backend (`main.py` or `vc.py`) supporting real-time ASR, voice cloning, and ERNIE-SAT speech editing [demos/speech_web/README.md:3-15]().

### Specialized Synthesis
*   **Style FastSpeech2**: Demonstrates fine-grained control over speech variables including `phoneme duration`, `energy`, and `pitch` to create "robot-style" or "child-style" timbres [demos/style_fs2/README.md:4-17]().
*   **Voice Cloning (VC)**: Implements one-shot synthesis using `GE2E` or `ECAPA-TDNN` speaker embeddings [demos/speech_web/README.md:18-20]().

### System Component Interaction
The following diagram illustrates how the Advanced Demos orchestrate multiple Paddle toolkits.

```mermaid
flowchart LR
    subgraph "Input Source"
        IMG["Image (Lamarr.png)"]
        TXT["Text (sentences.txt)"]
        BOOK["Book Photo"]
    end

    subgraph "Processing Engines"
        OCR["PaddleOCR"]
        TTS["PaddleSpeech TTS"]
        GAN["PaddleGAN (LipSync)"]
        NLP["PaddleNLP (Dialogue)"]
    end

    subgraph "Demo Output"
        MV["Metaverse Video"]
        ST["Story Audio"]
        WEB["Web Chatbot"]
    end

    IMG --> GAN
    TXT --> TTS
    TTS --> GAN
    GAN --> MV

    BOOK --> OCR
    OCR --> TTS
    TTS --> ST

    NLP --> TTS
    TTS --> WEB
```
Sources: [demos/metaverse/README.md:7-21](), [docs/tutorial/tts/tts_tutorial.ipynb:9-12](), [demos/speech_web/README.md:8-15]().

For details on advanced applications, mobile deployment, and C++ runtimes, see **[Advanced Demos & Mobile Deployment](#8.2)**.

## Pretrained Models List
Demos rely on a robust set of pretrained models hosted by PaddlePaddle.

| Task | Notable Models | Language Support |
| :--- | :--- | :--- |
| **ASR** | `conformer_wenetspeech`, `transformer_librispeech`, `conformer_talcs` | zh, en, zh_en [demos/speech_recognition/README.md:89-100]() |
| **TTS** | `fastspeech2_csmsc`, `speedyspeech_csmsc`, `fastspeech2_mix`, `fastspeech2_canton` | zh, en, mix, canton [demos/text_to_speech/README.md:101-113]() |
| **Vocoder** | `pwgan_csmsc`, `hifigan_csmsc`, `mb_melgan_csmsc` | zh, en [demos/text_to_speech/README.md:109-112]() |
| **CLS** | `panns_cnn6`, `panns_cnn10`, `panns_cnn14` | N/A (AudioSet) [demos/audio_tagging/README.md:92-96]() |

Sources: [demos/speech_recognition/README.md:89-100](), [demos/text_to_speech/README.md:101-113](), [demos/audio_tagging/README.md:92-96]().

---

# Page: Basic Speech Demos

# Basic Speech Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio/paddleaudio/datasets/hey_snips.py](audio/paddleaudio/datasets/hey_snips.py)
- [demos/audio_tagging/README.md](demos/audio_tagging/README.md)
- [demos/audio_tagging/README_cn.md](demos/audio_tagging/README_cn.md)
- [demos/audio_tagging/run.sh](demos/audio_tagging/run.sh)
- [demos/automatic_video_subtitiles/README.md](demos/automatic_video_subtitiles/README.md)
- [demos/automatic_video_subtitiles/README_cn.md](demos/automatic_video_subtitiles/README_cn.md)
- [demos/punctuation_restoration/README.md](demos/punctuation_restoration/README.md)
- [demos/punctuation_restoration/README_cn.md](demos/punctuation_restoration/README_cn.md)
- [demos/speech_recognition/README.md](demos/speech_recognition/README.md)
- [demos/speech_recognition/README_cn.md](demos/speech_recognition/README_cn.md)
- [demos/speech_recognition/run.sh](demos/speech_recognition/run.sh)
- [demos/speech_translation/README.md](demos/speech_translation/README.md)
- [demos/speech_translation/README_cn.md](demos/speech_translation/README_cn.md)
- [demos/speech_translation/run.sh](demos/speech_translation/run.sh)
- [demos/text_to_speech/README.md](demos/text_to_speech/README.md)
- [demos/text_to_speech/README_cn.md](demos/text_to_speech/README_cn.md)
- [demos/text_to_speech/run.sh](demos/text_to_speech/run.sh)
- [examples/aishell/asr1/conf/preprocess.yaml](examples/aishell/asr1/conf/preprocess.yaml)
- [examples/aishell/asr1/conf/tuning/decode.yaml](examples/aishell/asr1/conf/tuning/decode.yaml)
- [examples/hey_snips/README.md](examples/hey_snips/README.md)
- [examples/hey_snips/kws0/README.md](examples/hey_snips/kws0/README.md)
- [examples/hey_snips/kws0/conf/mdtc.yaml](examples/hey_snips/kws0/conf/mdtc.yaml)
- [examples/hey_snips/kws0/local/plot.sh](examples/hey_snips/kws0/local/plot.sh)
- [examples/hey_snips/kws0/local/score.sh](examples/hey_snips/kws0/local/score.sh)
- [examples/hey_snips/kws0/local/train.sh](examples/hey_snips/kws0/local/train.sh)
- [examples/hey_snips/kws0/run.sh](examples/hey_snips/kws0/run.sh)
- [paddlespeech/cls/__init__.py](paddlespeech/cls/__init__.py)
- [paddlespeech/kws/__init__.py](paddlespeech/kws/__init__.py)
- [paddlespeech/kws/exps/mdtc/collate.py](paddlespeech/kws/exps/mdtc/collate.py)
- [paddlespeech/kws/exps/mdtc/compute_det.py](paddlespeech/kws/exps/mdtc/compute_det.py)
- [paddlespeech/kws/exps/mdtc/plot_det_curve.py](paddlespeech/kws/exps/mdtc/plot_det_curve.py)
- [paddlespeech/kws/exps/mdtc/score.py](paddlespeech/kws/exps/mdtc/score.py)
- [paddlespeech/kws/exps/mdtc/train.py](paddlespeech/kws/exps/mdtc/train.py)
- [paddlespeech/kws/models/__init__.py](paddlespeech/kws/models/__init__.py)
- [paddlespeech/kws/models/loss.py](paddlespeech/kws/models/loss.py)
- [paddlespeech/kws/models/mdtc.py](paddlespeech/kws/models/mdtc.py)

</details>



The PaddleSpeech demo suite provides high-level access to core speech and audio processing capabilities. These demos are designed to showcase the toolkit's functionality through two primary interfaces: the Command Line Interface (CLI) and the Python API. This page details the implementation and usage of demos for Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Audio Tagging (Classification), Speech Translation (ST), Punctuation Restoration, and Automatic Video Subtitling.

## 1. Automatic Speech Recognition (ASR) Demo

The ASR demo implements spoken language transcription. It supports various languages including Chinese, English, and Chinese-English code-switching [demos/speech_recognition/README.md:2-31]().

### Implementation Architecture
The ASR demo relies on the `ASRExecutor` class, which abstracts model loading, audio preprocessing (such as sample rate conversion), and inference.

#### ASR Data Flow
Title: ASR Demo Data Flow
```mermaid
graph TD
    subgraph "Input_Space"
        A[".wav Audio File"]
    end

    subgraph "Code_Entity_Space"
        B["ASRExecutor()"]
        C["Pretrained Model Registry"]
        D["Audio Preprocessing"]
        E["Model Inference"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F["Transcription Text"]
```
Sources: [demos/speech_recognition/README.md:62-75](), [paddlespeech/cli/asr.py]()

### Usage Examples
- **CLI (Chinese):** `paddlespeech asr --input ./zh.wav -v` [demos/speech_recognition/README.md:27]()
- **CLI (Code-Switching):** `paddlespeech asr --model conformer_talcs --lang zh_en --codeswitch True --input ./ch_zh_mix.wav` [demos/speech_recognition/README.md:31]()
- **Python API:**
```python
from paddlespeech.cli.asr import ASRExecutor
asr_executor = ASRExecutor()
text = asr_executor(model='conformer_wenetspeech', audio_file='./zh.wav')
```
Sources: [demos/speech_recognition/README.md:62-75]()

## 2. Text-to-Speech (TTS) Demo

The TTS demo converts text into natural-sounding speech. By default, it utilizes `FastSpeech2` as the acoustic model and `HiFiGAN` as the vocoder [demos/text_to_speech/README.md:18-19]().

### Core Components
The `TTSExecutor` handles the multi-stage pipeline:
1.  **Text Frontend:** Normalizes text and converts to phonemes.
2.  **Acoustic Model:** Generates mel-spectrograms from phonemes (e.g., `fastspeech2_csmsc`).
3.  **Vocoder:** Converts mel-spectrograms into waveform audio (e.g., `hifigan_csmsc`).

#### TTS Implementation Mapping
Title: TTS Component Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Processing"
        T["Input Text"]
    end

    subgraph "Code_Entity_Space"
        E["TTSExecutor"]
        AM["Acoustic Model: FastSpeech2"]
        VOC["Vocoder: HiFiGAN / PWGAN"]
        ONNX["ONNXRuntime (Optional)"]
    end

    T --> E
    E --> AM
    AM --> VOC
    VOC --> W[".wav Output"]
    E -.-> ONNX
```
Sources: [demos/text_to_speech/README.md:101-116](), [demos/text_to_speech/README_cn.md:128-135]()

### Key Parameters
- `am`: Acoustic model selection (e.g., `speedyspeech_csmsc`, `fastspeech2_mix`) [demos/text_to_speech/README.md:101]().
- `voc`: Vocoder selection (e.g., `pwgan_aishell3`, `mb_melgan_csmsc`) [demos/text_to_speech/README.md:109]().
- `spk_id`: Speaker identification for multi-speaker models like `aishell3` or `vctk` [demos/text_to_speech/README.md:36]().

## 3. Audio Tagging (Classification) Demo

The Audio Tagging demo classifies audio clips into 527 labels based on the AudioSet ontology [demos/audio_tagging/README.md:5-8]().

### Implementation Detail
It uses the `CLSExecutor` and supports PANNs (Large-Scale Pretrained Audio Neural Networks) architectures [demos/audio_tagging/README.md:60-63]().

- **Command:** `paddlespeech cls --input ./cat.wav --topk 10` [demos/audio_tagging/README.md:27]()
- **Models:** Supports `panns_cnn6`, `panns_cnn10`, and `panns_cnn14` at a 32kHz sample rate [demos/audio_tagging/README.md:92-96]().

Sources: [demos/audio_tagging/README.md:27-41]()

## 4. Speech Translation (ST) Demo

The ST demo provides end-to-end translation from source audio (e.g., English) to target text (e.g., Chinese) [demos/speech_translation/README.md:3-6]().

### Implementation
The `STExecutor` manages the translation task, typically using the `fat_st_ted` model [demos/speech_translation/README.md:50-54]().

- **CLI:** `paddlespeech st --input ./en.wav --src_lang en --tgt_lang zh` [demos/speech_translation/README.md:26-36]()
- **Output:** Returns a list containing the translated string [demos/speech_translation/README.md:44]().

Sources: [demos/speech_translation/README.md:24-45]()

## 5. Punctuation Restoration Demo

Punctuation restoration is a post-processing task for ASR to improve readability by inserting marks like commas, periods, and question marks [demos/punctuation_restoration/README.md:3-4]().

### Technical Details
The `TextExecutor` utilizes ERNIE-based models (e.g., `ernie_linear_p7_wudao`) to predict punctuation positions in raw text [demos/punctuation_restoration/README.md:29-45]().

- **Task Type:** Set to `punc` [demos/punctuation_restoration/README.md:28]().
- **Model Variants:**
    - `ernie_linear_p3_wudao`: Supports 3 punctuation marks (，。？) [demos/punctuation_restoration/README.md:71]().
    - `ernie_linear_p7_wudao`: Supports 7 punctuation marks (，。！？、：；) [demos/punctuation_restoration/README.md:72]().

Sources: [demos/punctuation_restoration/README.md:18-34]()

## 6. Automatic Video Subtitling Demo

This demo integrates ASR and Punctuation Restoration to generate readable subtitles from video files [demos/automatic_video_subtitiles/README.md:4-7]().

### Pipeline Workflow
1.  **Audio Extraction:** Use `ffmpeg` to extract a 16kHz mono WAV file from the video [demos/automatic_video_subtitiles/README.md:21-24]().
2.  **Recognition:** `ASRExecutor` transcribes the audio to raw text [demos/automatic_video_subtitiles/README.md:34-39]().
3.  **Restoration:** `TextExecutor` adds punctuation to the raw text [demos/automatic_video_subtitiles/README.md:40-44]().

### Integration Example
```python
from paddlespeech.cli.asr import ASRExecutor
from paddlespeech.cli.text import TextExecutor

asr_executor = ASRExecutor()
text_executor = TextExecutor()

raw_text = asr_executor(audio_file='input.wav')
punc_text = text_executor(text=raw_text, task='punc', model='ernie_linear_p3_wudao')
```
Sources: [demos/automatic_video_subtitiles/README.md:29-46]()

## 7. Keyword Spotting (KWS) Demo

Keyword spotting (Wake-up word detection) uses the MDTC (Multi-scale Depthwise Temporal Convolution) model to detect specific keywords in a continuous audio stream [paddlespeech/kws/models/mdtc.py:1-20]().

### Training and Evaluation
The KWS demo includes scripts for:
- **Training:** `paddlespeech/kws/exps/mdtc/train.py` [paddlespeech/kws/exps/mdtc/train.py:1-10]().
- **Scoring:** Computing Detection Error Tradeoff (DET) curves via `compute_det.py` and `plot_det_curve.py` [paddlespeech/kws/exps/mdtc/compute_det.py:1-5](), [paddlespeech/kws/exps/mdtc/plot_det_curve.py:1-5]().

Sources: [examples/hey_snips/kws0/run.sh](), [paddlespeech/kws/models/mdtc.py]()

---

# Page: Advanced Demos & Mobile Deployment

# Advanced Demos & Mobile Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/metaverse/README.md](demos/metaverse/README.md)
- [demos/metaverse/README_cn.md](demos/metaverse/README_cn.md)
- [demos/metaverse/run.sh](demos/metaverse/run.sh)
- [demos/speech_web/.gitignore](demos/speech_web/.gitignore)
- [demos/speech_web/README.md](demos/speech_web/README.md)
- [demos/speech_web/speech_server/requirements.txt](demos/speech_web/speech_server/requirements.txt)
- [demos/speech_web/speech_server/src/ernie_sat.py](demos/speech_web/speech_server/src/ernie_sat.py)
- [demos/speech_web/speech_server/src/finetune.py](demos/speech_web/speech_server/src/finetune.py)
- [demos/speech_web/speech_server/src/ge2e_clone.py](demos/speech_web/speech_server/src/ge2e_clone.py)
- [demos/speech_web/speech_server/src/tdnn_clone.py](demos/speech_web/speech_server/src/tdnn_clone.py)
- [demos/speech_web/speech_server/src/util.py](demos/speech_web/speech_server/src/util.py)
- [demos/speech_web/speech_server/vc.py](demos/speech_web/speech_server/vc.py)
- [demos/speech_web/web_client/package-lock.json](demos/speech_web/web_client/package-lock.json)
- [demos/speech_web/web_client/package.json](demos/speech_web/web_client/package.json)
- [demos/speech_web/web_client/src/api/API.js](demos/speech_web/web_client/src/api/API.js)
- [demos/speech_web/web_client/src/components/Content/Header/Header.vue](demos/speech_web/web_client/src/components/Content/Header/Header.vue)
- [demos/speech_web/web_client/src/components/Content/Header/style.less](demos/speech_web/web_client/src/components/Content/Header/style.less)
- [demos/speech_web/web_client/src/components/Experience.vue](demos/speech_web/web_client/src/components/Experience.vue)
- [demos/speech_web/web_client/src/components/SubMenu/ERNIE_SAT/ERNIE_SAT.vue](demos/speech_web/web_client/src/components/SubMenu/ERNIE_SAT/ERNIE_SAT.vue)
- [demos/speech_web/web_client/src/components/SubMenu/FineTune/FineTune.vue](demos/speech_web/web_client/src/components/SubMenu/FineTune/FineTune.vue)
- [demos/speech_web/web_client/src/components/SubMenu/VoiceClone/VoiceClone.vue](demos/speech_web/web_client/src/components/SubMenu/VoiceClone/VoiceClone.vue)
- [demos/speech_web/web_client/src/main.js](demos/speech_web/web_client/src/main.js)
- [demos/speech_web/web_client/yarn.lock](demos/speech_web/web_client/yarn.lock)
- [demos/story_talker/README.md](demos/story_talker/README.md)
- [demos/story_talker/README_cn.md](demos/story_talker/README_cn.md)
- [demos/story_talker/run.sh](demos/story_talker/run.sh)
- [demos/style_fs2/README.md](demos/style_fs2/README.md)
- [demos/style_fs2/README_cn.md](demos/style_fs2/README_cn.md)
- [examples/opencpop/svs1/README.md](examples/opencpop/svs1/README.md)
- [examples/opencpop/svs1/README_cn.md](examples/opencpop/svs1/README_cn.md)
- [examples/opencpop/svs1/local/synthesize_e2e.sh](examples/opencpop/svs1/local/synthesize_e2e.sh)
- [examples/opencpop/svs1/run.sh](examples/opencpop/svs1/run.sh)

</details>



This page covers the advanced application layer of PaddleSpeech, including web-based interactive demos, metaverse integrations, and deployment strategies for resource-constrained environments like Android and ARM Linux. It also details specialized synthesis tasks such as Singing Voice Synthesis (SVS).

## 1. Speech Web Application (Vue3 + FastAPI)

The `speech_web` demo provides a comprehensive web interface for interacting with PaddleSpeech engines. It is divided into a frontend built with **Vue3** and a backend powered by **FastAPI** (running via `main.py` or `vc.py`).

### 1.1 Architecture & Data Flow
The system supports both standard HTTP requests and low-latency WebSocket streams for ASR and TTS.

**Speech Web System Interaction**
```mermaid
graph TD
    subgraph "Frontend (Vue3)"
        [Vue_Components] --> [API_js]
        [Experience_vue] --> [js-audio-recorder]
    end

    subgraph "Backend (FastAPI)"
        [main_py] --> [ASR_Executor]
        [main_py] --> [TTS_Executor]
        [vc_py] --> [VoiceCloneGE2E]
        [vc_py] --> [ERNIE_SAT_Engine]
    end

    [API_js] -- "HTTP/WebSocket" --> [main_py]
    [API_js] -- "HTTP/WebSocket" --> [vc_py]
    [js-audio-recorder] -- "PCM/WAV Stream" --> [main_py]
```

### 1.2 Key Components
*   **Frontend**: Uses `js-audio-recorder` for capturing browser audio [demos/speech_web/web_client/package.json:15-15]() and `axios` for API communication [demos/speech_web/web_client/package.json:13-13]().
*   **Backend Services**:
    *   `main.py`: Handles core tasks like Speech Chat, ASR (Online/Offline), and Voice Commands [demos/speech_web/README.md:10-15]().
    *   `vc.py`: Dedicated to Voice Cloning and Fine-tuning tasks [demos/speech_web/README.md:17-27]().
*   **Voice Cloning Implementation**:
    *   **GE2E**: Uses `VoiceCloneGE2E` to wrap `voice_cloning.py` for zero-shot speaker adaptation [demos/speech_web/speech_server/src/ge2e_clone.py:9-46]().
    *   **ERNIE-SAT**: A cross-modal model for speech editing and personalized synthesis [demos/speech_web/README.md:24-27]().

**Sources:** [demos/speech_web/README.md](), [demos/speech_web/web_client/package.json](), [demos/speech_web/speech_server/src/ge2e_clone.py]()

---

## 2. Metaverse & Creative Demos

PaddleSpeech integrates with other PaddlePaddle toolkits (like PaddleGAN) to create multi-modal "Metaverse" experiences.

### 2.1 Metaverse 2D AR (Talking Head)
This demo makes a person in a static image "speak" by combining TTS with Lip-sync technology.
1.  **TTS Generation**: `synthesize_e2e.py` generates audio from text using `fastspeech2_csmsc` and `pwgan_csmsc` [demos/metaverse/run.sh:40-53]().
2.  **Lip-Sync**: The generated audio and a source image (e.g., `Lamarr.png`) are passed to PaddleGAN's `wav2lip.py` [demos/metaverse/run.sh:61-66]().
3.  **Result**: A video file `tts_lips.mp4` with synchronized lip movements [demos/metaverse/run.sh:65-65]().

### 2.2 Story Talker
The Story Talker demo automates the creation of narrated stories by chaining text generation (or input) with expressive TTS.
*   **Pipeline**: It utilizes the `run.sh` script to manage the flow from text processing to final audio synthesis [demos/story_talker/run.sh]().

**Sources:** [demos/metaverse/README.md](), [demos/metaverse/run.sh](), [demos/story_talker/README.md]()

---

## 3. Advanced Synthesis: Singing Voice Synthesis (SVS)

PaddleSpeech supports **DiffSinger**, a diffusion-based acoustic model for high-quality singing voice synthesis, specifically using the **Opencpop** dataset.

### 3.1 DiffSinger Pipeline
The SVS pipeline is managed by `examples/opencpop/svs1/run.sh` and involves specialized preprocessing for musical data.

**SVS Data Flow**
```mermaid
graph LR
    [Opencpop_Dataset] --> [preprocess_sh]
    [preprocess_sh] --> [dump/train/pitch_stats_npy]
    [preprocess_sh] --> [dump/train/speech_stretchs_npy]
    [pitch_stats_npy] --> [train_py]
    [speech_stretchs_npy] --> [train_py]
    [train_py] --> [DiffSinger_Model]
    [DiffSinger_Model] --> [synthesize_e2e_py]
    [Vocoder_PWGAN/HiFiGAN] --> [synthesize_e2e_py]
    [synthesize_e2e_py] --> [Output_Wav]
```

### 3.2 Feature Processing
*   **Pitch & Energy**: Unlike standard TTS, SVS requires precise pitch (`F0`) and energy extraction [examples/opencpop/svs1/README.md:60-60]().
*   **Linear Stretching**: `speech_stretchs.npy` contains mel-spectrum min/max values used for linear stretching before the diffusion process [examples/opencpop/svs1/README.md:60-60]().
*   **Synthesis**: Supports end-to-end synthesis from text/score files using either Parallel WaveGAN or HiFiGAN vocoders [examples/opencpop/svs1/run.sh:34-37]().

**Sources:** [examples/opencpop/svs1/README.md](), [examples/opencpop/svs1/run.sh]()

---

## 4. Mobile & Edge Deployment

PaddleSpeech provides optimized paths for deploying models on mobile (Android) and embedded (ARM Linux) platforms.

### 4.1 Deployment Modes
| Platform | Component | Technology |
| :--- | :--- | :--- |
| **Android** | `TTSAndroid` | Paddle Lite, JNI, C++ Frontend |
| **ARM Linux** | `TTSArmLinux` | Paddle Lite, C++ Runtime |
| **Desktop/Server** | C++ TTS Frontend | C++ implementation of G2P and Text Norm |

### 4.2 Style Control in FastSpeech2
For edge deployment where interactive control is needed, `Style FastSpeech2` allows modifying speech attributes without retraining:
*   **Duration Control**: Adjusts speed while maintaining pitch [demos/style_fs2/README.md:11-11]().
*   **Pitch Control**: Scaling the pitch to create "robot-style" (fixed pitch) or "child-style" (higher pitch) timbres [demos/style_fs2/README.md:13-15]().
*   **Phoneme-level Control**: Individual phonemes can be emphasized by varying their specific scale ratios [demos/style_fs2/README.md:17-17]().

**Sources:** [demos/style_fs2/README.md](), [demos/style_fs2/run.sh]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report-s2t.md](.github/ISSUE_TEMPLATE/bug-report-s2t.md)
- [.github/ISSUE_TEMPLATE/bug-report-tts.md](.github/ISSUE_TEMPLATE/bug-report-tts.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [audio/README.md](audio/README.md)
- [audio/paddleaudio/__init__.py](audio/paddleaudio/__init__.py)
- [audio/paddleaudio/backends/__init__.py](audio/paddleaudio/backends/__init__.py)
- [audio/paddleaudio/datasets/__init__.py](audio/paddleaudio/datasets/__init__.py)
- [audio/paddleaudio/features/__init__.py](audio/paddleaudio/features/__init__.py)
- [audio/paddleaudio/src/pybind/pybind.cpp](audio/paddleaudio/src/pybind/pybind.cpp)
- [audio/paddleaudio/utils/env.py](audio/paddleaudio/utils/env.py)
- [audio/setup.py](audio/setup.py)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/other/g2p/README.md](examples/other/g2p/README.md)
- [examples/other/tn/README.md](examples/other/tn/README.md)
- [paddlespeech/cli/download.py](paddlespeech/cli/download.py)
- [paddlespeech/cli/log.py](paddlespeech/cli/log.py)
- [paddlespeech/s2t/frontend/augmentor/spec_augment.py](paddlespeech/s2t/frontend/augmentor/spec_augment.py)
- [paddlespeech/s2t/utils/log.py](paddlespeech/s2t/utils/log.py)
- [paddlespeech/t2s/utils/profiler.py](paddlespeech/t2s/utils/profiler.py)
- [setup.py](setup.py)
- [tests/test_tipc/benchmark_train.sh](tests/test_tipc/benchmark_train.sh)
- [tests/test_tipc/common_func.sh](tests/test_tipc/common_func.sh)
- [tests/test_tipc/configs/conformer/train_infer_python.txt](tests/test_tipc/configs/conformer/train_infer_python.txt)
- [tests/test_tipc/configs/mdtc/train_infer_python.txt](tests/test_tipc/configs/mdtc/train_infer_python.txt)
- [tests/test_tipc/configs/pwgan/train_infer_python.txt](tests/test_tipc/configs/pwgan/train_infer_python.txt)
- [tests/test_tipc/docs/benchmark_train.md](tests/test_tipc/docs/benchmark_train.md)
- [tests/test_tipc/prepare.sh](tests/test_tipc/prepare.sh)
- [tests/test_tipc/test_train_inference_python.sh](tests/test_tipc/test_train_inference_python.sh)

</details>



This guide provides comprehensive information for developers who want to contribute to PaddleSpeech. It covers the build system, model management, testing infrastructure, and contribution workflows. For detailed technical specifications, refer to the child pages linked in each section.

## Environment Setup & Build System

PaddleSpeech requires a complex environment due to its mix of Python code, C++ extensions, and external toolkit dependencies. The build system is managed primarily through `setup.py`, which handles Python dependencies and triggers post-installation scripts for specialized components.

### Build Components
*   **Python Package**: Managed by `setup.py`, including `base` and `server` requirement sets [setup.py:82-138]().
*   **C++ Extensions**: Includes `paddleaudio` and `ctc_decoders`. The `paddleaudio` package contains C++ source code and requires `cmake` and `pybind11` for building [audio/setup.py:40-48](), [audio/paddleaudio/src/pybind/pybind.cpp:1-10]().
*   **External Tools**: The `tools/Makefile` manages the installation of critical third-party tools such as KenLM, MFA (Montreal Forced Aligner), SCTK, and Kaldi.

For details on the build process and dependency management, see [Build System & Dependencies](#9.1).

Sources: [setup.py:82-138](), [setup.py:208-221](), [audio/setup.py:40-48](), [audio/README.md:9-15]().

## Project Architecture

PaddleSpeech bridges the gap between high-level task execution and low-level model implementations.

### System Entity Map: CLI to Code

This diagram maps the high-level Command Line Interface to the underlying Python classes and execution logic.

```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        UserCmd["paddlespeech [task]"]
    end

    subgraph "Code Entity Space (paddlespeech/cli)"
        Entry["main() in paddlespeech/cli/entry.py"]
        BaseExecutor["BaseExecutor"]
        
        subgraph "Task Executors"
            ASRExec["ASRExecutor"]
            TTSExec["TTSExecutor"]
            CLSExec["CLSExecutor"]
        end
        
        subgraph "Resource Management"
            Download["get_path_from_url"]
            Registry["model_alias mapping"]
        end
    end

    UserCmd --> Entry
    Entry --> ASRExec & TTSExec & CLSExec
    ASRExec & TTSExec & CLSExec -- inherits --> BaseExecutor
    BaseExecutor --> Download
    Download -.-> Registry
```

Sources: [paddlespeech/cli/download.py:68-73](), [setup.py:104-107]().

## Model Management & Registry

PaddleSpeech uses a centralized registry to manage pretrained models. This system handles the mapping between model aliases (e.g., `conformer_aishell`) and their remote download URLs.

*   **Downloading**: The utility `get_path_from_url` handles downloading and decompressing model weights and datasets [paddlespeech/cli/download.py:68-112]().
*   **Caching**: Models are cached locally (typically in `~/.paddlespeech/models`) to avoid redundant network requests.
*   **Registry**: Models are registered with metadata including sample rate, language, and versioning.

For details on how to add new models or manage the registry, see [Model Management & Registry](#9.2).

Sources: [paddlespeech/cli/download.py:68-112](), [paddlespeech/cli/download.py:175-205]().

## Testing & Benchmarking

Quality assurance in PaddleSpeech is divided into unit tests, integration tests, and performance benchmarks.

### TIPC (Training and Inference Pipeline Check)
The TIPC system ensures that the entire pipeline—from data preparation to training and finally to inference—is functional across different hardware configurations.

```mermaid
graph LR
    subgraph "TIPC Workflow (tests/test_tipc)"
        Prepare["prepare.sh<br>Data & Env Setup"]
        Train["benchmark_train.sh<br>Training Check"]
        Infer["test_train_inference_python.sh<br>Inference Check"]
    end

    subgraph "Models under Test"
        Conf["Conformer (ASR)"]
        PWG["PWGAN (TTS)"]
        MDTC["MDTC (KWS)"]
    end

    Prepare --> Train --> Infer
    Train -.-> Conf & PWG & MDTC
```

### Key Testing Utilities
*   **Unit Tests**: Located in `tests/unit`, executed via `nosetests` or `pytest` [setup.py:235-245]().
*   **Benchmarking**: Scripts like `benchmark_train.sh` measure training speed (samples/sec) and memory usage [tests/test_tipc/benchmark_train.sh:1-25]().
*   **Accuracy Metrics**: Tasks use standard metrics like WER (Word Error Rate) for ASR [examples/other/g2p/README.md:6-18]() and CER (Character Error Rate) for Text Normalization [examples/other/tn/README.md:4-13]().

For detailed procedures on running tests and submitting benchmarks, see [Testing & Benchmarking](#9.3).

Sources: [tests/test_tipc/prepare.sh:1-103](), [tests/test_tipc/benchmark_train.sh:1-25](), [setup.py:235-245](), [examples/other/g2p/README.md:6-18]().

## Contribution Workflow

We welcome contributions via GitHub Pull Requests. Please follow these steps:

1.  **Bug Reporting**: Use the provided templates for [ASR/S2T](.github/ISSUE_TEMPLATE/bug-report-s2t.md) or [TTS](.github/ISSUE_TEMPLATE/bug-report-tts.md) bugs.
2.  **Feature Requests**: Use the [Feature Request](.github/ISSUE_TEMPLATE/feature-request.md) template to propose new functionality.
3.  **Development Mode**: Install the package in editable mode: `pip install -e .[develop]` [setup.py:139-153]().
4.  **Pre-commit**: Use `pre-commit` to ensure code style consistency [audio/setup.py:55]().

Sources: [.github/ISSUE_TEMPLATE/bug-report-s2t.md:1-43](), [.github/ISSUE_TEMPLATE/bug-report-tts.md:1-42](), [setup.py:139-153]().

---

# Page: Build System & Dependencies

# Build System & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [audio/README.md](audio/README.md)
- [audio/paddleaudio/__init__.py](audio/paddleaudio/__init__.py)
- [audio/paddleaudio/backends/__init__.py](audio/paddleaudio/backends/__init__.py)
- [audio/paddleaudio/datasets/__init__.py](audio/paddleaudio/datasets/__init__.py)
- [audio/paddleaudio/features/__init__.py](audio/paddleaudio/features/__init__.py)
- [audio/paddleaudio/src/pybind/pybind.cpp](audio/paddleaudio/src/pybind/pybind.cpp)
- [audio/paddleaudio/utils/env.py](audio/paddleaudio/utils/env.py)
- [audio/setup.py](audio/setup.py)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/other/g2p/README.md](examples/other/g2p/README.md)
- [examples/other/tn/README.md](examples/other/tn/README.md)
- [examples/wenetspeech/asr1/local/test_wav.sh](examples/wenetspeech/asr1/local/test_wav.sh)
- [paddlespeech/audio/compliance/kaldi.py](paddlespeech/audio/compliance/kaldi.py)
- [paddlespeech/cli/download.py](paddlespeech/cli/download.py)
- [paddlespeech/cli/log.py](paddlespeech/cli/log.py)
- [paddlespeech/s2t/frontend/augmentor/spec_augment.py](paddlespeech/s2t/frontend/augmentor/spec_augment.py)
- [paddlespeech/s2t/modules/cmvn.py](paddlespeech/s2t/modules/cmvn.py)
- [paddlespeech/s2t/modules/fbank.py](paddlespeech/s2t/modules/fbank.py)
- [paddlespeech/s2t/utils/log.py](paddlespeech/s2t/utils/log.py)
- [runtime/.gitignore](runtime/.gitignore)
- [runtime/CMakeLists.txt](runtime/CMakeLists.txt)
- [runtime/build.sh](runtime/build.sh)
- [runtime/build_android.sh](runtime/build_android.sh)
- [runtime/cmake/glog.cmake](runtime/cmake/glog.cmake)
- [runtime/cmake/gtest.cmake](runtime/cmake/gtest.cmake)
- [runtime/cmake/openfst.cmake](runtime/cmake/openfst.cmake)
- [runtime/cmake/pybind.cmake](runtime/cmake/pybind.cmake)
- [runtime/engine/asr/nnet/u2_nnet.cc](runtime/engine/asr/nnet/u2_nnet.cc)
- [runtime/engine/common/base/log_impl.h](runtime/engine/common/base/log_impl.h)
- [runtime/engine/common/frontend/CMakeLists.txt](runtime/engine/common/frontend/CMakeLists.txt)
- [runtime/engine/kaldi/fstbin/CMakeLists.txt](runtime/engine/kaldi/fstbin/CMakeLists.txt)
- [runtime/engine/vad/interface/CMakeLists.txt](runtime/engine/vad/interface/CMakeLists.txt)
- [runtime/engine/vad/nnet/CMakeLists.txt](runtime/engine/vad/nnet/CMakeLists.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [third_party/ctc_decoders/ctc_beam_search_decoder.cpp](third_party/ctc_decoders/ctc_beam_search_decoder.cpp)
- [third_party/ctc_decoders/ctc_beam_search_decoder.h](third_party/ctc_decoders/ctc_beam_search_decoder.h)
- [third_party/ctc_decoders/ctc_greedy_decoder.cpp](third_party/ctc_decoders/ctc_greedy_decoder.cpp)
- [third_party/ctc_decoders/ctc_greedy_decoder.h](third_party/ctc_decoders/ctc_greedy_decoder.h)
- [third_party/ctc_decoders/decoder_utils.cpp](third_party/ctc_decoders/decoder_utils.cpp)
- [third_party/ctc_decoders/decoder_utils.h](third_party/ctc_decoders/decoder_utils.h)
- [third_party/ctc_decoders/decoders.i](third_party/ctc_decoders/decoders.i)
- [third_party/ctc_decoders/path_trie.cpp](third_party/ctc_decoders/path_trie.cpp)
- [third_party/ctc_decoders/path_trie.h](third_party/ctc_decoders/path_trie.h)
- [third_party/ctc_decoders/scorer.cpp](third_party/ctc_decoders/scorer.cpp)
- [third_party/ctc_decoders/scorer.h](third_party/ctc_decoders/scorer.h)
- [third_party/ctc_decoders/setup.py](third_party/ctc_decoders/setup.py)
- [tools/Makefile](tools/Makefile)
- [tools/extras/README.md](tools/extras/README.md)
- [tools/extras/install_autolog.sh](tools/extras/install_autolog.sh)
- [tools/extras/install_gcc.sh](tools/extras/install_gcc.sh)
- [tools/extras/install_kaldi.sh](tools/extras/install_kaldi.sh)
- [tools/extras/install_kenlm.sh](tools/extras/install_kenlm.sh)
- [tools/extras/install_mkl.sh](tools/extras/install_mkl.sh)
- [tools/extras/install_ngram.sh](tools/extras/install_ngram.sh)
- [tools/extras/install_openblas.sh](tools/extras/install_openblas.sh)
- [tools/extras/install_soundfile.sh](tools/extras/install_soundfile.sh)
- [utils/README.md](utils/README.md)
- [utils/filter.py](utils/filter.py)
- [utils/score_sclite.sh](utils/score_sclite.sh)

</details>



This document explains the build system architecture, dependency management, and compilation process for PaddleSpeech. It covers the Python package setup, C++ extension compilation, external tool integration, and versioning strategies.

## Overview

PaddleSpeech uses a multi-layered build system:

1.  **Python Package Setup** (`setup.py`) - Manages Python dependencies and package distribution [setup.py:1-390]().
2.  **C++ Extension Build** (`audio/setup.py` with CMake) - Compiles performance-critical audio processing code for `paddleaudio` [audio/setup.py:1-298]().
3.  **External Tools** (`tools/Makefile`) - Builds third-party dependencies such as KenLM, MFA, SCTK, and Kaldi [tools/Makefile:1-105]().
4.  **Runtime C++ System** (`runtime/CMakeLists.txt`) - A standalone CMake-based build system for high-performance inference engines [runtime/CMakeLists.txt:1-200]().

## Build System Architecture

```mermaid
graph TB
    subgraph "Python Package Layer"
        MainSetup["setup.py<br/>(Root Package)"]
        AudioSetup["audio/setup.py<br/>(paddleaudio)"]
    end
    
    subgraph "C++ Compilation Layer"
        CMakeBuild["CMakeLists.txt<br/>(runtime)"]
        SoxBinding["Sox I/O & Effects<br/>pybind11"]
        KaldiBinding["Kaldi FBank<br/>pybind11"]
        Pybind11["pybind.cpp<br/>Module Entry"]
    end
    
    subgraph "External Tools Layer"
        ToolsMakefile["tools/Makefile"]
        KenLM["KenLM<br/>Language Model"]
        MFA["Montreal Forced Aligner"]
        SCTK["SCTK<br/>Scoring Toolkit"]
        Kaldi["Kaldi<br/>Speech Toolkit"]
        CTCDecoder["third_party/ctc_decoders<br/>Beam Search"]
    end
    
    subgraph "Dependency Management"
        BaseReqs["Base Requirements<br/>82+ packages"]
        ServerReqs["Server Requirements<br/>websockets, pattern_singleton"]
        DevReqs["Development Requirements<br/>pre-commit, coverage, etc"]
        VersionLogic["Version Detection Logic<br/>Python/GCC/Platform"]
    end
    
    MainSetup --> BaseReqs
    MainSetup --> ServerReqs
    MainSetup --> DevReqs
    MainSetup --> VersionLogic
    MainSetup --> AudioSetup
    MainSetup --> ToolsMakefile
    MainSetup --> CTCDecoder
    
    AudioSetup --> SoxBinding
    AudioSetup --> KaldiBinding
    SoxBinding --> Pybind11
    KaldiBinding --> Pybind11
    
    ToolsMakefile --> KenLM
    ToolsMakefile --> MFA
    ToolsMakefile --> SCTK
    ToolsMakefile --> Kaldi
    
    CMakeBuild --> Pybind11
```

**Sources:** [setup.py:1-390](), [audio/setup.py:1-298](), [tools/Makefile:1-105](), [runtime/CMakeLists.txt:1-100]()

## Python Package Setup

### Main Package Configuration

The root `setup.py` defines the `paddlespeech` package with comprehensive dependency management and custom installation commands.

**Package Metadata:**
*   **Package Name:** `paddlespeech` [setup.py:24]()
*   **Python Required:** Determined dynamically via `determine_python_version()` [setup.py:35-40]()
*   **License:** Apache 2.0 [setup.py:3-13]()

### Dependency Categories

The system categorizes requirements into `install` (base + server) and `develop` sets [setup.py:136-153]().

| Category | Key Packages |
| :--- | :--- |
| **Base** | `librosa>=0.9`, `paddlenlp>=2.4.8`, `paddleslim>=2.3.4`, `ppdiffusers>=0.9.0`, `onnxruntime>=1.11.0` [setup.py:82-132]() |
| **Server** | `pattern_singleton`, `websockets` [setup.py:134]() |
| **Develop** | `paddlespeech_ctcdecoders`, `pypi-kenlm`, `sox`, `soxbindings`, `coverage` [setup.py:139-152]() |

### Dynamic Dependency Resolution

PaddleSpeech implements intelligent version selection based on the build environment:

*   **Python 3.8:** Requires `scipy>=1.4.0, <=1.12.0` [setup.py:67-68]().
*   **Python 3.8/3.9:** Requires `matplotlib<=3.8.4` [setup.py:77-78]().
*   **GCC < 9:** Forces `opencc==1.1.6` for compatibility [setup.py:56-58]().

**Sources:** [setup.py:35-80](), [setup.py:136-153]()

### Custom Setup Commands

The build system overrides standard setuptools commands to handle post-installation tasks:

*   **`DevelopCommand`**: Extends `develop`. After standard setup, it executes `_post_install` which triggers `tools/Makefile` and builds `ctc_decoders` [setup.py:223-228]().
*   **`TestCommand`**: Uses `nose` to run the test suite in the `tests` directory [setup.py:235-244]().
*   **`_post_install`**: 
    1.  Cleans old build markers (`*.done`) in `tools/` [setup.py:211]().
    2.  Runs `make` in `tools/` to build external C++ utilities [setup.py:213]().
    3.  Runs `setup.sh` in `third_party/ctc_decoders` to build beam search decoders [setup.py:219]().

**Sources:** [setup.py:208-244]()

## C++ Extension Build System (paddleaudio)

The `paddleaudio` package includes performance-critical audio processing code.

### Build Configuration

`paddleaudio` uses a separate `setup.py` that relies on `pybind11` for Python bindings [audio/setup.py:46](). It supports Linux, Mac, and Windows, though C++ extensions (Sox IO, Kaldi native fbank) are currently not supported on Windows [audio/README.md:5, 23-24]().

### Extension Module Logic

The C++ code is exposed via `PYBIND11_MODULE` in `audio/paddleaudio/src/pybind/pybind.cpp`. It provides:
*   **Sox IO/Effects:** (If `INCLUDE_SOX` is defined) `sox_io_get_info`, `sox_io_load_audio_file`, `sox_effects_apply_effects_tensor` [audio/paddleaudio/src/pybind/pybind.cpp:27-80]().
*   **Kaldi Features:** (If `INCLUDE_KALDI` is defined) `ComputeFbank` and related configuration classes [audio/paddleaudio/src/pybind/pybind.cpp:82-147]().

**Sources:** [audio/setup.py:1-57](), [audio/paddleaudio/src/pybind/pybind.cpp:1-149](), [audio/README.md:1-24]()

## External Tools (tools/Makefile)

The `tools/Makefile` is the central point for building external dependencies that are not available as standard Python wheels.

### Makefile Targets & Data Flow

```mermaid
graph LR
    subgraph "External Tool Binaries"
        AptDone["apt.done<br/>(System Libs)"]
        KenLMDone["kenlm.done<br/>(Language Model)"]
        MFADone["mfa.done<br/>(Aligner)"]
        SCTKDone["sctk.done<br/>(Scoring)"]
        KaldiDone["kaldi.done<br/>(ASR Toolkit)"]
    end

    subgraph "Scripts"
        InstallSclite["extras/install_sclite.sh"]
        InstallKaldi["extras/install_kaldi.sh"]
        InstallOpenBlas["extras/install_openblas.sh"]
    end

    All["make all"] --> AptDone
    All --> KenLMDone
    All --> MFADone
    All --> SCTKDone

    SCTKDone --> InstallSclite
    KaldiDone --> InstallKaldi
    KaldiDone --> InstallOpenBlas
```

### Key Tool Implementations

*   **KenLM:** Downloads source from `kheafield.com`, compiles with `cmake`, and installs the Python package [tools/Makefile:33-41]().
*   **MFA (Montreal Forced Aligner):** Downloads a pre-compiled Linux tarball from a CDN [tools/Makefile:44-47]().
*   **SCTK:** Built via `extras/install_sclite.sh` for speech recognition scoring [tools/Makefile:57-59]().
*   **Kaldi:** Requires `apt.done` and `openblas.done`. Built via `extras/install_kaldi.sh` [tools/Makefile:53-55](). The script clones Kaldi, configures with OpenBLAS, and performs a parallel make [tools/extras/install_kaldi.sh:9-42]().

**Sources:** [tools/Makefile:1-105](), [tools/extras/install_kaldi.sh:1-49]()

## Standalone Runtime Build (C++)

For deployment, PaddleSpeech provides a standalone C++ runtime located in the `runtime/` directory.

### CMake Configuration (`runtime/CMakeLists.txt`)

This system is independent of the Python `setup.py` and is designed for building high-performance inference servers or mobile apps.

*   **Compiler Options:** Sets C++14 standard and `-fPIC` for shared library compatibility [runtime/CMakeLists.txt:19-28]().
*   **Third-Party Integration:** Uses `FetchContent` and `ExternalProject` to manage `gflags`, `glog`, `openfst`, and `fastdeploy` [runtime/CMakeLists.txt:50-106]().
*   **PaddlePaddle Linking:** Dynamically determines PaddlePaddle include and library paths by executing Python commands at configuration time [runtime/CMakeLists.txt:140-186]().

### Build Script (`runtime/build.sh`)

The `build.sh` script provides a standardized way to invoke CMake with specific feature flags:
*   `WITH_ONNX`: Enables ONNX Runtime support [runtime/build.sh:12]().
*   `WITH_ASR`, `WITH_CLS`, `WITH_VAD`: Toggles compilation of specific speech tasks [runtime/build.sh:13-15]().

**Sources:** [runtime/CMakeLists.txt:1-200](), [runtime/build.sh:1-34]()

## Dependency Management & Docker

PaddleSpeech recommends using Docker for consistent build environments, particularly for the C++ runtime.

*   **Docker Base:** The build script is verified against official PaddlePaddle Docker images [runtime/build.sh:19-21]().
*   **Clean Builds:** The `audio/setup.py` includes a `clean` command that removes compiled `.so` files and the `build/` directory [audio/setup.py:206-223]().
*   **Git Integration:** Versioning is handled by querying Git for the HEAD SHA and branch name during the build process [audio/setup.py:227-234]().

**Sources:** [runtime/build.sh:19-21](), [audio/setup.py:206-234](), [docs/requirements.txt:1-47]()

---

# Page: Model Management & Registry

# Model Management & Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio/paddleaudio/backends/soundfile_backend.py](audio/paddleaudio/backends/soundfile_backend.py)
- [audio/paddleaudio/compliance/librosa.py](audio/paddleaudio/compliance/librosa.py)
- [audio/paddleaudio/src/pybind/sox/utils.cpp](audio/paddleaudio/src/pybind/sox/utils.cpp)
- [audio/paddleaudio/utils/time.py](audio/paddleaudio/utils/time.py)
- [audio/tests/backends/base.py](audio/tests/backends/base.py)
- [audio/tests/backends/soundfile/base.py](audio/tests/backends/soundfile/base.py)
- [audio/tests/backends/soundfile/save_test.py](audio/tests/backends/soundfile/save_test.py)
- [audio/tests/common_utils/data_utils.py](audio/tests/common_utils/data_utils.py)
- [audio/tests/common_utils/sox_utils.py](audio/tests/common_utils/sox_utils.py)
- [audio/tests/features/test_kaldi.py](audio/tests/features/test_kaldi.py)
- [audio/tests/features/test_librosa.py](audio/tests/features/test_librosa.py)
- [dataset/aishell/aishell.py](dataset/aishell/aishell.py)
- [dataset/chime3_background/chime3_background.py](dataset/chime3_background/chime3_background.py)
- [dataset/magicdata/README.md](dataset/magicdata/README.md)
- [dataset/mini_librispeech/mini_librispeech.py](dataset/mini_librispeech/mini_librispeech.py)
- [dataset/musan/musan.py](dataset/musan/musan.py)
- [dataset/primewords/README.md](dataset/primewords/README.md)
- [dataset/rir_noise/rir_noise.py](dataset/rir_noise/rir_noise.py)
- [dataset/st-cmds/README.md](dataset/st-cmds/README.md)
- [dataset/thchs30/README.md](dataset/thchs30/README.md)
- [dataset/thchs30/thchs30.py](dataset/thchs30/thchs30.py)
- [demos/speech_ssl/README.md](demos/speech_ssl/README.md)
- [demos/speech_ssl/README_cn.md](demos/speech_ssl/README_cn.md)
- [docs/source/released_model.md](docs/source/released_model.md)
- [examples/librispeech/asr5/README.md](examples/librispeech/asr5/README.md)
- [examples/librispeech/asr5/RESULTS.md](examples/librispeech/asr5/RESULTS.md)
- [examples/librispeech/asr5/local/test.sh](examples/librispeech/asr5/local/test.sh)
- [examples/librispeech/asr5/run.sh](examples/librispeech/asr5/run.sh)
- [paddlespeech/cli/__init__.py](paddlespeech/cli/__init__.py)
- [paddlespeech/cli/asr/infer.py](paddlespeech/cli/asr/infer.py)
- [paddlespeech/cli/base_commands.py](paddlespeech/cli/base_commands.py)
- [paddlespeech/cli/cls/infer.py](paddlespeech/cli/cls/infer.py)
- [paddlespeech/cli/entry.py](paddlespeech/cli/entry.py)
- [paddlespeech/cli/executor.py](paddlespeech/cli/executor.py)
- [paddlespeech/cli/kws/infer.py](paddlespeech/cli/kws/infer.py)
- [paddlespeech/cli/ssl/infer.py](paddlespeech/cli/ssl/infer.py)
- [paddlespeech/cli/st/infer.py](paddlespeech/cli/st/infer.py)
- [paddlespeech/cli/text/infer.py](paddlespeech/cli/text/infer.py)
- [paddlespeech/cli/tts/infer.py](paddlespeech/cli/tts/infer.py)
- [paddlespeech/cli/utils.py](paddlespeech/cli/utils.py)
- [paddlespeech/resource/model_alias.py](paddlespeech/resource/model_alias.py)
- [paddlespeech/resource/pretrained_models.py](paddlespeech/resource/pretrained_models.py)
- [paddlespeech/s2t/exps/wavlm/bin/test.py](paddlespeech/s2t/exps/wavlm/bin/test.py)
- [paddlespeech/s2t/exps/wavlm/bin/test_wav.py](paddlespeech/s2t/exps/wavlm/bin/test_wav.py)
- [paddlespeech/s2t/exps/wavlm/bin/train.py](paddlespeech/s2t/exps/wavlm/bin/train.py)
- [paddlespeech/s2t/models/wav2vec2/modules/normalization.py](paddlespeech/s2t/models/wav2vec2/modules/normalization.py)
- [paddlespeech/s2t/models/wavlm/__init__.py](paddlespeech/s2t/models/wavlm/__init__.py)
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)

</details>



## Purpose and Scope

This document describes PaddleSpeech's model management and registry system, which provides centralized management of pretrained models, automatic downloading, caching, and version control. The system enables users to access pretrained models through simple string identifiers (tags) without manually managing URLs, checksums, or file paths.

For information about:
- Model training and evaluation workflows, see [3.2]()
- Model deployment and export formats, see [3.4]()
- Server-side model engine configuration, see [7.1]()

## System Architecture

The model registry system consists of three main layers: registry definitions, resource management, and executor integration.

Title: Model Management Architecture
```mermaid
graph TB
    subgraph "Registry_Layer"
        PM["pretrained_models<br/>dictionaries"]
        MA["model_alias<br/>dictionary"]
    end
    
    subgraph "Resource_Management"
        CTR["CommonTaskResource"]
        DL["download.get_path_from_url()"]
        Cache["~/.paddlespeech/models/"]
    end
    
    subgraph "Executor_Layer"
        ASRExec["ASRExecutor"]
        TTSExec["TTSExecutor"]
        CLSExec["CLSExecutor"]
        TextExec["TextExecutor"]
        VectorExec["VectorExecutor"]
        STExec["STExecutor"]
    end
    
    subgraph "Model_Loading"
        Init["_init_from_path()"]
        ModelClass["model_class.from_config()"]
        LoadState["paddle.load()<br/>set_state_dict()"]
    end
    
    ASRExec --> CTR
    TTSExec --> CTR
    CLSExec --> CTR
    TextExec --> CTR
    VectorExec --> CTR
    STExec --> CTR
    
    CTR --> PM
    CTR --> MA
    CTR --> DL
    DL --> Cache
    
    ASRExec --> Init
    TTSExec --> Init
    CLSExec --> Init
    
    Init --> ModelClass
    Init --> LoadState
    
    ModelClass --> MA
    LoadState --> Cache
```
Sources: [paddlespeech/resource/pretrained_models.py:1-30](), [paddlespeech/resource/model_alias.py:1-20](), [paddlespeech/cli/executor.py:31-40](), [paddlespeech/cli/asr/infer.py:132-176]()

## Pretrained Model Registry

### Registry Structure

The pretrained model registry is defined in [paddlespeech/resource/pretrained_models.py:1-30]() as a set of Python dictionaries, one per task type:

| Dictionary Name | Purpose |
|----------------|---------|
| `ssl_dynamic_pretrained_models` | Self-supervised learning models (wav2vec2, HuBERT, WavLM) |
| `asr_dynamic_pretrained_models` | ASR models for dynamic graph inference |
| `asr_static_pretrained_models` | ASR models for static graph (Paddle Inference) |
| `asr_onnx_pretrained_models` | ASR models in ONNX format |
| `whisper_dynamic_pretrained_models` | Whisper multilingual models |
| `tts_dynamic_pretrained_models` | TTS acoustic models and vocoders |
| `tts_static_pretrained_models` | TTS models for static graph inference |
| `tts_onnx_pretrained_models` | TTS models in ONNX format |
| `cls_dynamic_pretrained_models` | Audio classification models (PANNS) |
| `st_dynamic_pretrained_models` | Speech translation models |
| `text_dynamic_pretrained_models` | Text processing models (punctuation) |
| `vector_dynamic_pretrained_models` | Speaker verification models (ECAPA-TDNN) |

Sources: [paddlespeech/resource/pretrained_models.py:15-30]()

### Model Tag Naming Convention

Model tags follow a hierarchical format:

```
{model_name}[_{dataset}][-{lang}][-{sample_rate}][-{additional_info}]
```

**Examples:**
- `conformer_wenetspeech-zh-16k` - Conformer trained on WenetSpeech, Chinese, 16kHz [paddlespeech/resource/pretrained_models.py:174]()
- `fastspeech2_csmsc-zh` - FastSpeech2 on CSMSC dataset, Chinese
- `panns_cnn14-32k` - PANNS CNN14 model, 32kHz [paddlespeech/cli/cls/infer.py:99]()
- `conformer_talcs-codeswitch_zh_en-16k` - Code-switching model, Chinese-English [paddlespeech/cli/asr/infer.py:154]()

Sources: [paddlespeech/resource/pretrained_models.py:32-37]()

### Registry Entry Format

Each model entry contains version-specific metadata:

```python
"model_tag": {
    'version_string': {
        'url': 'https://paddlespeech.cdn.bcebos.com/path/to/archive.tar.gz',
        'md5': 'md5_checksum_value',
        'cfg_path': 'model.yaml',
        'ckpt_path': 'exp/model/checkpoints/avg_10',
        'model': 'exp/model/checkpoints/avg_10.pdparams',
        'params': 'exp/model/checkpoints/avg_10.pdparams',
    },
}
```

**Key Fields:**
- `url`: Download URL for compressed model archive [paddlespeech/resource/pretrained_models.py:44]()
- `md5`: MD5 checksum for integrity verification [paddlespeech/resource/pretrained_models.py:46]()
- `cfg_path`: Relative path to YAML config within archive [paddlespeech/resource/pretrained_models.py:48]()
- `ckpt_path`: Checkpoint path prefix [paddlespeech/resource/pretrained_models.py:50]()
- `model` / `params`: Full paths to parameter files [paddlespeech/resource/pretrained_models.py:52-54]()

Sources: [paddlespeech/resource/pretrained_models.py:41-57]()

## Model Alias System

### Purpose and Structure

The `model_alias` dictionary in [paddlespeech/resource/model_alias.py:20-111]() maps model type names to Python class import paths, enabling dynamic model instantiation without hardcoded imports.

**Format:**
```python
model_alias = {
    "model_type_name": ["module.path:ClassName"],
    "model_with_tokenizer": ["module.path:ModelClass", "module.path:TokenizerClass"],
}
```

### Dynamic Class Resolution

Title: Code Entity Resolution Flow
```mermaid
graph LR
    ModelType["model_type<br/>'conformer'"] --> TaskResource["CommonTaskResource.get_model_class()"]
    TaskResource --> Lookup["Lookup in model_alias.py"]
    Lookup --> Parse["Parse string:<br/>'paddlespeech.s2t.models.u2:U2Model'"]
    Parse --> Import["__import__('paddlespeech.s2t.models.u2')"]
    Import --> GetClass["getattr(module, 'U2Model')"]
    GetClass --> Return["Return U2Model class"]
    Return --> Instantiate["U2Model.from_config(config)"]
```
Sources: [paddlespeech/resource/model_alias.py:35](), [paddlespeech/cli/asr/infer.py:208-212]()

## CommonTaskResource Class

### Core Responsibilities

The `CommonTaskResource` class (instantiated in executors) manages:

1. **Registry Access**: Provides interface to `pretrained_models` dictionaries [paddlespeech/cli/executor.py:39]()
2. **Model Resolution**: Resolves model tags to specific versions [paddlespeech/cli/asr/infer.py:159]()
3. **Download Coordination**: Triggers and manages model downloads via `download_and_decompress` [paddlespeech/cli/st/infer.py:111]()
4. **Path Management**: Returns paths to cached model resources [paddlespeech/cli/asr/infer.py:162-166]()
5. **Class Retrieval**: Resolves model types to Python classes via `model_alias` [paddlespeech/cli/cls/infer.py:126]()

Sources: [paddlespeech/cli/executor.py:31-40](), [paddlespeech/resource/pretrained_models.py:1-30]()

## Download and Caching System

### Download Flow

Title: Model Download and Extraction Sequence
```mermaid
sequenceDiagram
    participant Exec as "BaseExecutor"
    participant CTR as "CommonTaskResource"
    participant DL as "download_and_decompress()"
    participant FS as "File System (MODEL_HOME)"
    participant CDN as "CDN Server"
    
    Exec->>CTR: set_task_model(tag, version)
    CTR->>CTR: Lookup in pretrained_models.py
    CTR->>DL: download_and_decompress(archive, path)
    DL->>FS: Check if archive exists & MD5 matches
    alt Cache Hit
        DL->>FS: _get_uncompress_path(filepath)
        DL-->>CTR: Return uncompress_path
    else Cache Miss
        DL->>CDN: requests.get(url)
        CDN-->>DL: archive data
        DL->>FS: Save archive & extract
        DL-->>CTR: Return uncompress_path
    end
    CTR-->>Exec: res_dir, res_dict
```
Sources: [paddlespeech/cli/utils.py:124-151](), [paddlespeech/cli/download.py:1-50](), [paddlespeech/cli/executor.py:39]()

### Cache Directory Structure

Models are cached in task-specific subdirectories under the path defined by `MODEL_HOME` [paddlespeech/cli/asr/infer.py:30]().

```
~/.paddlespeech/models/ (MODEL_HOME)
├── asr/
│   └── conformer_wenetspeech-zh-16k_1.0/
│       ├── model.yaml
│       └── exp/
├── tts/
│   └── fastspeech2_csmsc-zh_0.4/
└── st/
    └── kaldi_bins/
```
Sources: [paddlespeech/cli/asr/infer.py:30](), [paddlespeech/cli/st/infer.py:111]()

## Executor Model Initialization

### Initialization Pattern

All executors implement `_init_from_path()` to handle both registry-based and custom-path model loading.

**ASR Executor Implementation Example:**
1. **Tag Construction**: Builds the lookup key from `model_type`, `lang`, and `sample_rate` [paddlespeech/cli/asr/infer.py:152-158]().
2. **Resource Fetching**: Calls `self.task_resource.set_task_model(tag)` to ensure local availability [paddlespeech/cli/asr/infer.py:159]().
3. **Config Loading**: Merges YAML files into a `CfgNode` [paddlespeech/cli/asr/infer.py:178-179]().
4. **Dynamic Import**: Retrieves the class via `self.task_resource.get_model_class(model_name)` [paddlespeech/cli/asr/infer.py:208-212]().
5. **Weight Loading**: Applies `paddle.load()` to the `ckpt_path` [paddlespeech/cli/asr/infer.py:218-220]().

Sources: [paddlespeech/cli/asr/infer.py:132-234]()

## Model Discovery Command

The CLI provides a `stats` command to inspect the registry.

```bash
paddlespeech stats --task asr
```

**Implementation Details**:
- **Class**: `StatsCommand` in [paddlespeech/cli/base_commands.py:96-155]().
- **Logic**: It instantiates a `CommonTaskResource` for the target task, accesses the `pretrained_models` dictionary, and formats the keys into a `PrettyTable` [paddlespeech/cli/base_commands.py:111-133]().

Sources: [paddlespeech/cli/base_commands.py:93-155]()

## Dataset Download Utilities

PaddleSpeech provides dataset-specific scripts for automatic downloading and preparation in the `dataset/` directory.

| Dataset | Script Path |
|---------|-------------|
| AISHELL | [dataset/aishell/aishell.py]() |
| Mini LibriSpeech | [dataset/mini_librispeech/mini_librispeech.py]() |
| MUSAN | [dataset/musan/musan.py]() |
| THCHS30 | [dataset/thchs30/thchs30.py]() |

These utilities typically handle URL retrieval, MD5 verification, and extraction similar to the model registry but focused on raw data preparation for training [dataset/aishell/aishell.py]().

Sources: [dataset/aishell/aishell.py](), [dataset/mini_librispeech/mini_librispeech.py]()

---

# Page: Testing & Benchmarking

# Testing & Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.style.yapf](.style.yapf)
- [.travis.yml](.travis.yml)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tts/README.md](docs/source/tts/README.md)
- [examples/librispeech/asr2/run.sh](examples/librispeech/asr2/run.sh)
- [examples/thchs30/align0/README.md](examples/thchs30/align0/README.md)
- [paddlespeech/s2t/io/sampler.py](paddlespeech/s2t/io/sampler.py)
- [paddlespeech/t2s/modules/transformer/repeat.py](paddlespeech/t2s/modules/transformer/repeat.py)
- [paddlespeech/t2s/utils/profiler.py](paddlespeech/t2s/utils/profiler.py)
- [tests/benchmark/conformer/README.md](tests/benchmark/conformer/README.md)
- [tests/benchmark/conformer/prepare.sh](tests/benchmark/conformer/prepare.sh)
- [tests/benchmark/conformer/run.sh](tests/benchmark/conformer/run.sh)
- [tests/benchmark/conformer/run_benchmark.sh](tests/benchmark/conformer/run_benchmark.sh)
- [tests/benchmark/pwgan/run_all.sh](tests/benchmark/pwgan/run_all.sh)
- [tests/benchmark/pwgan/run_benchmark.sh](tests/benchmark/pwgan/run_benchmark.sh)
- [tests/chains/speedyspeech/test.sh](tests/chains/speedyspeech/test.sh)
- [tests/test_tipc/barrier.sh](tests/test_tipc/barrier.sh)
- [tests/test_tipc/benchmark_train.sh](tests/test_tipc/benchmark_train.sh)
- [tests/test_tipc/common_func.sh](tests/test_tipc/common_func.sh)
- [tests/test_tipc/configs/conformer/train_infer_python.txt](tests/test_tipc/configs/conformer/train_infer_python.txt)
- [tests/test_tipc/configs/mdtc/train_infer_python.txt](tests/test_tipc/configs/mdtc/train_infer_python.txt)
- [tests/test_tipc/configs/pwgan/train_infer_python.txt](tests/test_tipc/configs/pwgan/train_infer_python.txt)
- [tests/test_tipc/docs/benchmark_train.md](tests/test_tipc/docs/benchmark_train.md)
- [tests/test_tipc/prepare.sh](tests/test_tipc/prepare.sh)
- [tests/test_tipc/test_train_inference_python.sh](tests/test_tipc/test_train_inference_python.sh)
- [tests/unit/asr/deepspeech2_model_test.py](tests/unit/asr/deepspeech2_model_test.py)
- [tests/unit/asr/deepspeech2_online_model_test.py](tests/unit/asr/deepspeech2_online_model_test.py)
- [tests/unit/asr/deepspeech2_online_model_test.sh](tests/unit/asr/deepspeech2_online_model_test.sh)
- [tests/unit/server/offline/test_server_client.sh](tests/unit/server/offline/test_server_client.sh)
- [tests/unit/tts/test_data_table.py](tests/unit/tts/test_data_table.py)

</details>



PaddleSpeech utilizes a multi-layered testing infrastructure to ensure model accuracy, system stability, and performance across various hardware configurations. This includes unit tests for core modules, Training and Inference Pipeline Check (TIPC) tests for integration, and dedicated benchmark scripts for performance tracking.

## Test Infrastructure Overview

The testing suite is organized into three primary categories:
1.  **Unit Tests**: Focused on individual model components and data structures [tests/unit/asr/deepspeech2_model_test.py:16-25]().
2.  **TIPC (Training and Inference Pipeline Check)**: A standardized suite to verify the entire lifecycle from training to serving [tests/test_tipc/prepare.sh:6-12]().
3.  **Benchmark Scripts**: Performance-oriented tests designed to measure throughput (IPS) and resource utilization for key models like Conformer and PWGAN [tests/benchmark/conformer/run_benchmark.sh:19-26]().

### CI/CD Integration
PaddleSpeech uses Travis CI to automate quality assurance. The environment is containerized using the `paddlepaddle/paddle:latest` Docker image [ .travis.yml:24-29](). The pipeline executes two main scripts:
*   `.travis/precommit.sh`: Checks code style and formatting.
*   `.travis/unittest.sh`: Executes the Python unit test suite.

**Sources:** [.travis.yml:1-30](), [tests/test_tipc/prepare.sh:1-12]()

---

## Unit Testing

Unit tests verify the functional correctness of models, especially for streaming and non-streaming modes. For example, `TestDeepSpeech2Model` validates the `DeepSpeech2Model` class by simulating audio input tensors and checking loss calculation [tests/unit/asr/deepspeech2_online_model_test.py:26-59]().

### Data Flow in Model Testing
The following diagram illustrates how unit tests validate model logic using synthetic data.

**Model Unit Test Logic**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["TestDeepSpeech2Model::setUp"] --> B["DeepSpeech2Model"]
        C["np.random.randn"] -- "(B, T, D) Tensor" --> B
        B --> D["DeepSpeech2Model::forward"]
        D --> E["paddle.nn.functional.ctc_loss"]
        E --> F["unittest::assertEqual(loss.numel, 1)"]
    end
    
    subgraph "Natural Language Space"
        G["Synthetic Audio Generation"]
        H["Acoustic Model Forward Pass"]
        I["Loss Verification"]
    end

    A -.-> G
    D -.-> H
    F -.-> I
```
**Sources:** [tests/unit/asr/deepspeech2_online_model_test.py:26-59](), [paddlespeech/s2t/models/ds2/model.py]()

---

## TIPC: Pipeline Verification

The TIPC system provides a unified entry point for testing various modes including `benchmark_train`, `whole_infer`, and `serving_infer` [tests/test_tipc/prepare.sh:6-12]().

### Preparation Phase
The `prepare.sh` script handles environment setup and data acquisition for specific models:
*   **Conformer**: Downloads the `aishell_tiny` dataset and executes initial data preparation stages [tests/test_tipc/prepare.sh:42-59]().
*   **PWGAN**: Downloads the CSMSC (BZNSYP) dataset, NLTK data, and runs the full preprocessing pipeline including feature normalization [tests/test_tipc/prepare.sh:72-87]().

### Execution Flow
The `test_train_inference_python.sh` script is the core driver for TIPC, consuming configuration files (e.g., `train_infer_python.txt`) to execute training and inference tests [tests/test_tipc/benchmark_train.sh:183-184]().

**Sources:** [tests/test_tipc/prepare.sh:1-103](), [tests/test_tipc/benchmark_train.sh:1-115]()

---

## Benchmarking

Benchmark scripts are designed to provide stable, reproducible performance metrics. They focus on **IPS (Instances Per Second)** and support both single-GPU (`sp`) and multi-GPU (`mp`) modes [tests/benchmark/conformer/run_benchmark.sh:4-16]().

### ASR Benchmarking (Conformer)
The Conformer benchmark script (`run_benchmark.sh`) wraps the training entry point with specific flags:
*   `--benchmark-batch-size`: Sets the fixed batch size for measurement [tests/benchmark/conformer/run_benchmark.sh:43]().
*   `--benchmark-max-step`: Limits the run to a specific number of steps to calculate average IPS [tests/benchmark/conformer/run_benchmark.sh:44]().
*   `accum_grad`: Forced to `1` during benchmarking to ensure throughput reflects raw hardware capability [tests/benchmark/conformer/run.sh:21]().

### TTS Benchmarking (PWGAN)
The PWGAN benchmark measures `sequences/sec` [tests/benchmark/pwgan/run_benchmark.sh:16](). It utilizes the `parallelwave_gan/train.py` script with the `--run-benchmark=true` flag [tests/benchmark/pwgan/run_benchmark.sh:31-42]().

### Benchmark System Interaction
```mermaid
graph LR
    subgraph "Benchmark System (Code Entities)"
        R["run.sh"] --> RB["run_benchmark.sh"]
        RB --> P["_set_params"]
        RB --> T["_train"]
        T --> PY["train.py --run-benchmark=true"]
        PY --> AN["analysis.py"]
    end

    subgraph "Metric Collection"
        M1["ips_unit: sent./sec"]
        M2["keyword: avg_ips:"]
        M3["skip_steps: 10"]
    end

    AN --> M1
    AN --> M2
    AN --> M3
```
**Sources:** [tests/benchmark/conformer/run_benchmark.sh:4-33](), [tests/benchmark/pwgan/run_benchmark.sh:1-26](), [tests/benchmark/conformer/run.sh:30-47]()

---

## Chain & Integration Tests

Chain tests verify the interaction between complex components, such as the server-client architecture.

### Server-Client Integration
The script `tests/unit/server/offline/test_server_client.sh` automates the testing of the `paddlespeech_server` and `paddlespeech_client` [tests/unit/server/offline/test_server_client.sh:6-23]().
1.  **StartService**: Launches the server in the background and monitors `server.log.wf` for the Uvicorn startup signal [tests/unit/server/offline/test_server_client.sh:8-15]().
2.  **ClientTest**: Executes CLI commands for `asr`, `tts`, and `cls` against the running server [tests/unit/server/offline/test_server_client.sh:25-45]().
3.  **Validation**: Compares the number of `200 OK` responses in the server log against the number of client requests sent [tests/unit/server/offline/test_server_client.sh:47-56]().

### Data Sampling Tests
Tests for `SortagradDistributedBatchSampler` ensure that audio clips are correctly sorted by duration in the first epoch to improve training stability and then shuffled in subsequent epochs [paddlespeech/s2t/io/sampler.py:70-96]().

**Sources:** [tests/unit/server/offline/test_server_client.sh:1-100](), [paddlespeech/s2t/io/sampler.py:31-67]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [demos/speech_server/README.md](demos/speech_server/README.md)
- [demos/speech_server/README_cn.md](demos/speech_server/README_cn.md)
- [demos/speech_server/conf/application.yaml](demos/speech_server/conf/application.yaml)
- [demos/speech_server/conf/conformer_talcs_application.yaml](demos/speech_server/conf/conformer_talcs_application.yaml)
- [demos/streaming_asr_server/README.md](demos/streaming_asr_server/README.md)
- [demos/streaming_asr_server/README_cn.md](demos/streaming_asr_server/README_cn.md)
- [demos/streaming_tts_server/README.md](demos/streaming_tts_server/README.md)
- [demos/streaming_tts_server/README_cn.md](demos/streaming_tts_server/README_cn.md)
- [demos/streaming_tts_server/client.sh](demos/streaming_tts_server/client.sh)
- [demos/streaming_tts_server/conf/tts_online_application.yaml](demos/streaming_tts_server/conf/tts_online_application.yaml)
- [demos/streaming_tts_server/conf/tts_online_ws_application.yaml](demos/streaming_tts_server/conf/tts_online_ws_application.yaml)
- [demos/streaming_tts_server/server.sh](demos/streaming_tts_server/server.sh)
- [docs/source/asr/models_introduction.md](docs/source/asr/models_introduction.md)
- [docs/source/asr/quick_start.md](docs/source/asr/quick_start.md)
- [docs/source/install.md](docs/source/install.md)
- [docs/source/install_cn.md](docs/source/install_cn.md)
- [docs/source/reference.md](docs/source/reference.md)
- [docs/source/released_model.md](docs/source/released_model.md)
- [docs/source/tts/models_introduction.md](docs/source/tts/models_introduction.md)
- [docs/source/tts/zh_text_frontend.md](docs/source/tts/zh_text_frontend.md)
- [docs/topic/ctc/ctc_loss_compare.ipynb](docs/topic/ctc/ctc_loss_compare.ipynb)
- [docs/topic/package_release/python_package_release.md](docs/topic/package_release/python_package_release.md)
- [examples/aishell/asr1/RESULTS.md](examples/aishell/asr1/RESULTS.md)
- [examples/canton/tts3/local/synthesize_e2e.sh](examples/canton/tts3/local/synthesize_e2e.sh)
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
- [paddlespeech/s2t/__init__.py](paddlespeech/s2t/__init__.py)
- [paddlespeech/s2t/decoders/beam_search/beam_search.py](paddlespeech/s2t/decoders/beam_search/beam_search.py)
- [paddlespeech/s2t/decoders/scorers/ctc.py](paddlespeech/s2t/decoders/scorers/ctc.py)
- [paddlespeech/s2t/exps/u2/bin/test_wav.py](paddlespeech/s2t/exps/u2/bin/test_wav.py)
- [paddlespeech/s2t/exps/u2/model.py](paddlespeech/s2t/exps/u2/model.py)
- [paddlespeech/s2t/models/u2/u2.py](paddlespeech/s2t/models/u2/u2.py)
- [paddlespeech/s2t/modules/attention.py](paddlespeech/s2t/modules/attention.py)
- [paddlespeech/s2t/modules/conformer_convolution.py](paddlespeech/s2t/modules/conformer_convolution.py)
- [paddlespeech/s2t/modules/decoder.py](paddlespeech/s2t/modules/decoder.py)
- [paddlespeech/s2t/modules/decoder_layer.py](paddlespeech/s2t/modules/decoder_layer.py)
- [paddlespeech/s2t/modules/embedding.py](paddlespeech/s2t/modules/embedding.py)
- [paddlespeech/s2t/modules/encoder.py](paddlespeech/s2t/modules/encoder.py)
- [paddlespeech/s2t/modules/encoder_layer.py](paddlespeech/s2t/modules/encoder_layer.py)
- [paddlespeech/s2t/modules/loss.py](paddlespeech/s2t/modules/loss.py)
- [paddlespeech/s2t/modules/mask.py](paddlespeech/s2t/modules/mask.py)
- [paddlespeech/s2t/modules/positionwise_feed_forward.py](paddlespeech/s2t/modules/positionwise_feed_forward.py)
- [paddlespeech/s2t/modules/subsampling.py](paddlespeech/s2t/modules/subsampling.py)
- [paddlespeech/s2t/utils/dynamic_import.py](paddlespeech/s2t/utils/dynamic_import.py)
- [paddlespeech/server/engine/asr/online/python/asr_engine.py](paddlespeech/server/engine/asr/online/python/asr_engine.py)
- [paddlespeech/server/engine/engine_warmup.py](paddlespeech/server/engine/engine_warmup.py)
- [paddlespeech/t2s/assets/__init__.py](paddlespeech/t2s/assets/__init__.py)
- [paddlespeech/t2s/exps/vits/__init__.py](paddlespeech/t2s/exps/vits/__init__.py)
- [paddlespeech/t2s/frontend/canton_frontend.py](paddlespeech/t2s/frontend/canton_frontend.py)
- [paddlespeech/t2s/frontend/en_frontend.py](paddlespeech/t2s/frontend/en_frontend.py)
- [paddlespeech/t2s/frontend/g2pw/__init__.py](paddlespeech/t2s/frontend/g2pw/__init__.py)
- [paddlespeech/t2s/frontend/g2pw/dataset.py](paddlespeech/t2s/frontend/g2pw/dataset.py)
- [paddlespeech/t2s/frontend/g2pw/onnx_api.py](paddlespeech/t2s/frontend/g2pw/onnx_api.py)
- [paddlespeech/t2s/frontend/g2pw/utils.py](paddlespeech/t2s/frontend/g2pw/utils.py)
- [paddlespeech/t2s/frontend/polyphonic.py](paddlespeech/t2s/frontend/polyphonic.py)
- [paddlespeech/t2s/frontend/polyphonic.yaml](paddlespeech/t2s/frontend/polyphonic.yaml)
- [paddlespeech/t2s/frontend/sing_frontend.py](paddlespeech/t2s/frontend/sing_frontend.py)
- [paddlespeech/t2s/frontend/ssml/__init__.py](paddlespeech/t2s/frontend/ssml/__init__.py)
- [paddlespeech/t2s/frontend/ssml/xml_processor.py](paddlespeech/t2s/frontend/ssml/xml_processor.py)
- [paddlespeech/t2s/frontend/tone_sandhi.py](paddlespeech/t2s/frontend/tone_sandhi.py)
- [paddlespeech/t2s/frontend/zh_frontend.py](paddlespeech/t2s/frontend/zh_frontend.py)
- [runtime/README.md](runtime/README.md)
- [runtime/tools/venv.sh](runtime/tools/venv.sh)
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)
- [tools/extras/install_miniconda.sh](tools/extras/install_miniconda.sh)
- [tools/setup_anaconda.sh](tools/setup_anaconda.sh)

</details>



This page provides technical definitions, architectural context, and code pointers for terminology used throughout the PaddleSpeech codebase. It covers domain-specific jargon for Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Speaker Verification, and Server infrastructure.

## Core System Concepts

### Executor
The fundamental unit of execution for CLI commands. Every task (ASR, TTS, etc.) implements an `Executor` class that inherits from `BaseExecutor`. It encapsulates model initialization, preprocessing, inference, and post-processing.
*   **Code Pointer:** `BaseExecutor` in [paddlespeech/cli/executor.py:32-32]()
*   **Key Implementations:** `ASRExecutor` [paddlespeech/cli/asr/infer.py:45-45](), `TTSExecutor` [paddlespeech/cli/tts/infer.py:64-64]()

### Task Resource
A management system that maps model tags (e.g., `conformer_wenetspeech-zh-16k`) to their respective download URLs, configuration files, and checkpoint paths.
*   **Code Pointer:** `CommonTaskResource` in [paddlespeech/resource/pretrained_models.py:1-30]()
*   **Configuration:** [paddlespeech/resource/pretrained_models.py:173-173]()

### Model Tag
A unique identifier string for pretrained models following the pattern `{model_name}_{dataset}-{lang}-{sample_rate}`.
*   **Example:** `conformer_online_wenetspeech-zh-16k` [paddlespeech/resource/pretrained_models.py:186-186]()

---

## ASR Terminology (Speech-to-Text)

### U2 (Unified Streaming and Non-streaming)
A hybrid model architecture that supports both streaming (chunk-based) and non-streaming (full utterance) speech recognition within a single model. It typically uses a Conformer/Transformer encoder and a Bi-Transformer decoder.
*   **Implementation:** `U2Model` in [paddlespeech/s2t/models/u2/u2.py:61-61]()
*   **Reference:** [paddlespeech/s2t/models/u2/u2.py:16-19]()

### Attention Rescoring
A decoding strategy used in U2 models where CTC generates N-best candidates, and the Attention-decoder calculates the score for these candidates to pick the best result.
*   **Logic:** `ASRExecutor._init_from_path` handles the `decode_method` parameter [paddlespeech/cli/asr/infer.py:138-138]()

### CTC (Connectionist Temporal Classification)
An algorithm used to train deep neural networks for sequence problems where the timing is variable. In PaddleSpeech, it often acts as a branch in hybrid models.
*   **Implementation:** `CTCDecoderBase` [paddlespeech/s2t/models/u2/u2.py:42-42]()
*   **Loss Calculation:** `self.ctc(encoder_out, ...)` in [paddlespeech/s2t/models/u2/u2.py:144-145]()

### CER/WER
Metrics for evaluating ASR performance.
*   **CER (Character Error Rate):** Used for character-based languages like Chinese.
*   **WER (Word Error Rate):** Used for word-based languages like English.
*   **Usage:** Cited in released model tables [docs/source/released_model.md:8-10]()

### Natural Language to ASR Code Mapping
The following diagram shows how a user's CLI request flows into the internal ASR code entities.

**ASR Execution Flow**
```mermaid
graph TD
    User["User Command: paddlespeech asr"] --> Executor["ASRExecutor (cli/asr/infer.py)"]
    Executor --> Resource["CommonTaskResource (resource/pretrained_models.py)"]
    Resource --> Model["U2Model (s2t/models/u2/u2.py)"]
    Model --> Encoder["ConformerEncoder (s2t/modules/encoder.py)"]
    Model --> Decoder["BiTransformerDecoder (s2t/modules/decoder.py)"]
    Model --> CTC["CTCDecoderBase (s2t/modules/ctc.py)"]
    Executor --> Featurizer["TextFeaturizer (s2t/frontend/featurizer/text_featurizer.py)"]
```
**Sources:** [paddlespeech/cli/asr/infer.py:45-185](), [paddlespeech/s2t/models/u2/u2.py:66-94]()

---

## TTS Terminology (Text-to-Speech)

### Acoustic Model (AM)
The component that transforms input text (phonemes) into acoustic features, typically a mel-spectrogram.
*   **Supported Models:** `FastSpeech2`, `SpeedySpeech`, `Tacotron2`.
*   **Code Pointer:** `get_am_inference` in [paddlespeech/cli/tts/infer.py:33-33]()

### Vocoder
The component that transforms acoustic features (mel-spectrograms) into audible waveforms.
*   **Supported Models:** `HiFiGAN`, `Parallel WaveGAN (PWGAN)`, `MB-MelGAN`.
*   **Code Pointer:** `get_voc_inference` in [paddlespeech/cli/tts/infer.py:36-36]()

### Frontend
The module responsible for text preprocessing, including Text Normalization (TN) and Grapheme-to-Phoneme (G2P) conversion.
*   **Code Pointer:** `get_frontend` in [paddlespeech/cli/tts/infer.py:34-34]()
*   **Chinese Implementation:** `ZhFrontend` [paddlespeech/t2s/frontend/zh_frontend.py:1-1]()

### TTS Pipeline Entity Mapping
This diagram bridges the conceptual TTS pipeline stages to specific classes and functions in the PaddleSpeech codebase.

**TTS Pipeline Code Association**
```mermaid
graph LR
    subgraph "Text Processing"
        Text["Input Text"] --> Frontend["get_frontend() (t2s/exps/syn_utils.py)"]
        Frontend --> G2P["G2PW (t2s/frontend/g2pw/onnx_api.py)"]
    end
    
    subgraph "Acoustic Modeling"
        G2P --> AM["get_am_inference() (t2s/exps/syn_utils.py)"]
        AM --> FS2["FastSpeech2 (t2s/models/fastspeech2)"]
    end
    
    subgraph "Waveform Synthesis"
        FS2 --> VOC["get_voc_inference() (t2s/exps/syn_utils.py)"]
        VOC --> PWG["PWGAN (t2s/models/parallel_wavegan)"]
    end
```
**Sources:** [paddlespeech/cli/tts/infer.py:200-220](), [paddlespeech/t2s/exps/syn_utils.py:33-37]()

---

## Server & Infrastructure

### Engine List
A configuration parameter in `application.yaml` that defines which speech tasks and engine types (python or inference) are enabled on the server.
*   **Format:** `<task>_<engine_type>` (e.g., `asr_python`, `tts_inference`).
*   **Code Pointer:** [demos/speech_server/README_cn.md:25-29]()

### Paddle Inference
The high-performance inference engine for PaddlePaddle models, used in "inference" type engines for lower latency.
*   **Context:** [demos/speech_server/README_cn.md:29-29]()

### RTF (Real-Time Factor)
A performance metric defined as the ratio of processing time to the duration of the audio processed.
*   **CLI Flag:** `--rtf` in [paddlespeech/cli/asr/infer.py:112-115]()

---

## Development & Training

### Accum Grad (Gradient Accumulation)
A technique to simulate a larger batch size by accumulating gradients over multiple steps before performing an optimizer update.
*   **Logic:** `(batch_index + 1) % train_conf.accum_grad == 0` in [paddlespeech/s2t/exps/u2/model.py:90-90]()

### AMP (Automatic Mixed Precision)
Speeds up training and reduces memory usage by using both FP16 and FP32 precision.
*   **Logic:** `paddle.amp.auto_cast` in [paddlespeech/s2t/exps/u2/model.py:57-58]()

### CMVN (Cepstral Mean and Variance Normalization)
A technique used to normalize acoustic features to improve robustness against channel distortion.
*   **Implementation:** `GlobalCMVN` [paddlespeech/s2t/models/u2/u2.py:41-41]()
*   **Loading:** `load_cmvn` [paddlespeech/s2t/models/u2/u2.py:39-39]()

### Sources:
*   [paddlespeech/cli/asr/infer.py:45-140]()
*   [paddlespeech/cli/tts/infer.py:32-61]()
*   [paddlespeech/s2t/models/u2/u2.py:16-154]()
*   [paddlespeech/s2t/exps/u2/model.py:47-113]()
*   [demos/speech_server/README_cn.md:23-32]()
*   [paddlespeech/resource/pretrained_models.py:32-37]()