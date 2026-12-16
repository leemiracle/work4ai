# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides a comprehensive introduction to pyannote.audio, an open-source toolkit for speaker diarization and audio processing tasks. It outlines the purpose, components, and capabilities of the system to give readers a high-level understanding before diving into specific details in other wiki pages.

## What is pyannote.audio?

pyannote.audio is an open-source toolkit written in Python for speaker diarization - the process of determining "who spoke when" in an audio recording. Built on the [PyTorch](https://pytorch.org) machine learning framework, it provides state-of-the-art pretrained models and pipelines that can be applied directly or fine-tuned for enhanced performance on specific datasets.

The toolkit operates on a two-tier model:
- **Community models**: Free, open-source models (e.g., `pyannote/speaker-diarization-community-1`) hosted on [Hugging Face Hub](https://hf.co/pyannote) that run locally
- **Premium models**: Commercial models (e.g., `pyannote/speaker-diarization-precision-2`) from [pyannoteAI](https://pyannote.ai) offering higher accuracy, available via cloud API or on-premise deployment

The toolkit is currently at version 4.0.3 as of December 2025. Major recent improvements include:
- VBx clustering for improved speaker counting and assignment
- *Exclusive* speaker diarization output for easier transcription alignment
- 15x faster training through metadata caching and optimized dataloaders
- Audio I/O via `torchcodec` (replacing `torchaudio` for better performance)
- Speech separation capabilities for multi-speaker audio source separation
- Optional telemetry for anonymous usage tracking

Sources: [README.md:10](), [CHANGELOG.md:3-8](), [CHANGELOG.md:27-52]()

## Core Components

pyannote.audio is structured around several core components that work together to provide its functionality:

### System Architecture Overview
```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Tools<br/>optimize, download,<br/>apply, benchmark, strip"]
        PythonAPI["Python API<br/>Pipeline.from_pretrained<br/>Model.from_pretrained"]
    end
    
    subgraph "Core Abstractions"
        Pipeline["Pipeline<br/>pyannote.audio.core.pipeline"]
        Model["Model<br/>pyannote.audio.core.model"]
        Task["Task<br/>pyannote.audio.core.task"]
        Inference["Inference<br/>pyannote.audio.core.inference"]
    end
    
    subgraph "Model Sources"
        HFHub["Hugging Face Hub<br/>Community Models<br/>Free, local execution"]
        PyannoteAI["pyannoteAI Services<br/>Premium Models<br/>Cloud & On-premise"]
    end
    
    subgraph "Processing Components"
        Segmentation["Speaker Segmentation<br/>Powerset multi-class"]
        Embedding["Speaker Embedding<br/>WeSpeaker, SSeRiouSS"]
        Clustering["Clustering<br/>VBx, AHC, K-means"]
        AudioIO["Audio I/O<br/>torchcodec + ffmpeg"]
    end
    
    subgraph "Training Infrastructure"
        PTL["PyTorch Lightning<br/>Training orchestration"]
        Database["pyannote.database<br/>Data protocols"]
    end
    
    CLI --> Pipeline
    CLI --> Model
    PythonAPI --> Pipeline
    PythonAPI --> Model
    
    Pipeline --> HFHub
    Pipeline --> PyannoteAI
    Model --> HFHub
    
    Pipeline --> Segmentation
    Pipeline --> Embedding
    Pipeline --> Clustering
    Pipeline --> Inference
    
    Model --> Task
    Task --> Database
    Task --> PTL
    
    Inference --> Model
    Inference --> AudioIO
    
    Segmentation --> AudioIO
    Embedding --> AudioIO
```

The key components of pyannote.audio are:

| Component | Description | Key Classes/Modules |
|-----------|-------------|---------------------|
| **Pipeline** | End-to-end processing workflows combining multiple models and processing steps | `Pipeline`, `SpeakerDiarization`, `SpeechSeparation` |
| **Model** | Neural network architectures for audio processing tasks | `Model`, `PyanNet`, `SSeRiouSS`, `ToTaToNet`, `WeSpeaker` |
| **Task** | Training infrastructure that defines ML problems and handles data processing | `SpeakerDiarization`, `SpeakerEmbedding` tasks |
| **Inference** | Applies trained models to audio with sliding window and batching strategies | `Inference` class |
| **Audio** | I/O operations for loading, resampling, and channel management | `Audio` class using `torchcodec`/`ffmpeg` |
| **Clustering** | Groups speaker embeddings to assign speaker identities | `VBxClustering`, `AgglomerativeClustering`, `KMeansClustering` |

Sources: [README.md:10-23](), [CHANGELOG.md:112-116]()

## Available Pipelines

pyannote.audio provides several pretrained pipelines for different audio processing applications. All pipelines follow a consistent loading pattern via `Pipeline.from_pretrained()`.

### Pipeline Architecture
```mermaid
graph TB
    subgraph "Base Pipeline"
        Pipeline["Pipeline<br/>pyannote.audio.core.pipeline.Pipeline"]
    end
    
    subgraph "Concrete Pipelines"
        SpeakerDiarization["SpeakerDiarization<br/>pyannote.audio.pipelines.speaker_diarization.SpeakerDiarization"]
        SpeechSeparation["SpeechSeparation<br/>pyannote.audio.pipelines.separation.SpeechSeparation"]
    end
    
    subgraph "Pipeline Components"
        Segmentation["Segmentation Model"]
        Embedding["Embedding Model"]
        Clustering["Clustering Algorithm"]
        Separation["Separation Model"]
    end
    
    Pipeline --> SpeakerDiarization
    Pipeline --> SpeechSeparation
    
    SpeakerDiarization --> Segmentation
    SpeakerDiarization --> Embedding
    SpeakerDiarization --> Clustering
    
    SpeechSeparation --> Segmentation
    SpeechSeparation --> Embedding
    SpeechSeparation --> Clustering
    SpeechSeparation --> Separation
```

| Pipeline | Purpose | Pretrained Models |
|----------|---------|-------------------|
| **SpeakerDiarization** | Determines who spoke when, producing both regular and *exclusive* diarization outputs | `pyannote/speaker-diarization-community-1` (free)<br/>`pyannote/speaker-diarization-precision-2` (premium) |
| **SpeechSeparation** | Separates and diarizes multi-speaker audio into individual speaker channels | `pyannote/speech-separation-ami-1.0` |

The `SpeakerDiarization` pipeline is the core offering and processes audio through four stages:
1. **Segmentation**: Detects speaker activity using powerset multi-class segmentation
2. **Embedding**: Extracts speaker characteristics via WeSpeaker or SSeRiouSS models
3. **Clustering**: Groups embeddings by speaker using VBx (community-1) or other algorithms
4. **Post-processing**: Applies calibration and binarization to produce final outputs

Sources: [README.md:24-56](), [CHANGELOG.md:31-47]()

## Data Flow in Speaker Diarization

The `SpeakerDiarization` pipeline processes audio through a multi-stage workflow:

### Speaker Diarization Data Flow
```mermaid
flowchart LR
    subgraph Input
        Audio["Audio File<br/>WAV, MP3, etc."]
        Config["Pipeline Config<br/>YAML or pretrained ID"]
    end
    
    subgraph "Pipeline Instantiation"
        LoadPipe["Pipeline.from_pretrained"]
        LoadModels["Load Segmentation<br/>& Embedding Models"]
        LoadCluster["Load Clustering<br/>Algorithm"]
    end
    
    subgraph "Processing Stages"
        Stage1["Stage 1: Segmentation<br/>Detect speaker activity<br/>Powerset multi-class"]
        Stage2["Stage 2: Embedding<br/>Extract speaker vectors<br/>WeSpeaker/SSeRiouSS"]
        Stage3["Stage 3: Clustering<br/>Group by speaker<br/>VBx/AHC/K-means"]
        Stage4["Stage 4: Post-processing<br/>Calibration & Binarization"]
    end
    
    subgraph Output
        RegDiar["DiarizeOutput.speaker_diarization<br/>Regular diarization<br/>Full timeline"]
        ExclDiar["DiarizeOutput.exclusive_speaker_diarization<br/>Exclusive diarization<br/>No overlaps"]
        Embeddings["DiarizeOutput.embeddings<br/>Speaker embeddings<br/>Optional"]
    end
    
    Audio --> LoadPipe
    Config --> LoadPipe
    
    LoadPipe --> LoadModels
    LoadPipe --> LoadCluster
    
    LoadModels --> Stage1
    Audio --> Stage1
    
    Stage1 --> Stage2
    Audio --> Stage2
    LoadModels --> Stage2
    
    Stage2 --> Stage3
    LoadCluster --> Stage3
    
    Stage3 --> Stage4
    Stage1 --> Stage4
    
    Stage4 --> RegDiar
    Stage4 --> ExclDiar
    Stage2 --> Embeddings
```

### Processing Stages

1. **Segmentation** (`get_segmentations` method): Neural model processes audio with sliding window to detect when speakers are active. Uses powerset multi-class formulation for overlapping speech detection.

2. **Embedding** (`get_embeddings` method): Extracts speaker embeddings from detected speech regions. Each speech segment is represented as a vector in embedding space.

3. **Clustering** (`reconstruct` method): Groups embeddings by speaker identity. VBx clustering (default in community-1) automatically determines the number of speakers.

4. **Post-processing**: Applies calibration to convert raw scores to probabilities, then binarizes to produce discrete speaker timelines.

### Output Structure

The pipeline returns a `DiarizeOutput` object with three components:
- `speaker_diarization`: Regular diarization with overlapping speech preserved
- `exclusive_speaker_diarization`: Simplified timeline with no overlaps, useful for transcription alignment
- `embeddings`: Optional speaker embedding vectors (when `return_embeddings=True`)

Sources: [README.md:31-56](), [CHANGELOG.md:36-47]()

## Command-Line Interface

pyannote.audio provides CLI tools for common operations accessible via the `pyannote-audio` command:

### CLI Command Structure
```mermaid
graph TB
    Main["pyannote-audio CLI<br/>pyannote/audio/__main__.py"]
    
    subgraph Commands
        Optimize["optimize<br/>Tune pipeline hyperparameters"]
        Download["download<br/>Cache pipeline for offline use"]
        Apply["apply<br/>Process audio files or directories"]
        Benchmark["benchmark<br/>Evaluate performance on protocol"]
        Strip["strip<br/>Remove training artifacts from checkpoint"]
    end
    
    subgraph "Optimize Workflow"
        OptPipe["Load Pipeline"]
        OptProto["Load Protocol"]
        OptTune["Iterative Tuning"]
        OptSave["Save Best Config"]
    end
    
    subgraph "Apply Workflow"
        AppPipe["Load Pipeline"]
        AppProcess["Process Audio"]
        AppSave["Save RTTM/JSON"]
    end
    
    Main --> Optimize
    Main --> Download
    Main --> Apply
    Main --> Benchmark
    Main --> Strip
    
    Optimize --> OptPipe
    OptPipe --> OptProto
    OptProto --> OptTune
    OptTune --> OptSave
    
    Apply --> AppPipe
    AppPipe --> AppProcess
    AppProcess --> AppSave
```

| Command | Purpose | Typical Usage |
|---------|---------|---------------|
| `optimize` | Tune hyperparameters against evaluation metrics | Research and pipeline development |
| `download` | Pre-download and cache all pipeline components | Offline/air-gapped deployment |
| `apply` | Process audio files or directories | Production inference |
| `benchmark` | Evaluate pipeline on annotated protocol | Performance measurement |
| `strip` | Reduce checkpoint size by removing training-only state | Deployment optimization |

Example usage:
```bash
# Download pipeline for offline use
pyannote-audio download pyannote/speaker-diarization-community-1

# Apply to directory of audio files
pyannote-audio apply pyannote/speaker-diarization-community-1 /path/to/audio/

# Benchmark on protocol
pyannote-audio benchmark pyannote/speaker-diarization-community-1 AMI.SpeakerDiarization.only_words
```

Sources: [CHANGELOG.md:123-124](), [CHANGELOG.md:17]()

## Basic Usage Examples

### Community Model (Free, Local Execution)

```python
import torch
from pyannote.audio import Pipeline
from pyannote.audio.pipelines.utils.hook import ProgressHook

# Load community-1 open-source pipeline
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN")

# Send pipeline to GPU (when available)
pipeline.to(torch.device("cuda"))

# Apply with optional progress tracking
with ProgressHook() as hook:
    output = pipeline("audio.wav", hook=hook)

# Access regular diarization
for turn, speaker in output.speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s speaker_{speaker}")

# Access exclusive diarization (no overlaps, for transcription alignment)
for turn, speaker in output.exclusive_speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")
```

### Premium Model (pyannoteAI Cloud/On-Premise)

```python
from pyannote.audio import Pipeline

# Load precision-2 premium pipeline
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2",
    token="PYANNOTEAI_API_KEY")

# Runs on pyannoteAI servers (SDK mode) or on-premise (Local mode)
output = pipeline("audio.wav")

# Print results
for turn, speaker in output.speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")
```

The Python-first API makes it simple to switch between community and premium models by changing only the pipeline identifier and token.

Sources: [README.md:31-79](), [CHANGELOG.md:36-64]()

## Performance Benchmarks

pyannote.audio achieves state-of-the-art performance on speaker diarization benchmarks. The table below compares diarization error rates (DER, lower is better) across different pipeline versions:

| Dataset | legacy (3.1) | community-1 | precision-2 |
|---------|--------------|-------------|-------------|
| AISHELL-4 | 12.2% | 11.7% | 11.4% |
| AliMeeting (ch1) | 24.5% | 20.3% | 15.2% |
| AMI (IHM) | 18.8% | 17.0% | 12.9% |
| AMI (SDM) | 22.7% | 19.9% | 15.6% |
| CALLHOME | 28.5% | 26.7% | 16.6% |
| DIHARD 3 | 21.4% | 20.2% | 14.7% |
| VoxConverse | 11.2% | 11.2% | 8.5% |

The `community-1` pipeline (free, open-source) brings significant improvements over the legacy `3.1` pipeline through:
- VBx clustering for better speaker counting and assignment
- Improved segmentation and embedding models

The `precision-2` pipeline (premium, commercial) further improves accuracy by 20-40% relative to `community-1` while also offering:
- 2.2-2.6x faster processing speed (on-premise deployment on H100 GPU)
- Additional features like confidence scores and voiceprinting

### Processing Speed Comparison

On NVIDIA H100 80GB HBM3 (self-hosted):
- `community-1`: 31-37 seconds per hour of audio
- `precision-2`: 14 seconds per hour of audio (2.2-2.6x faster)

Sources: [README.md:85-110]()

## System Requirements and Dependencies

### Python Version Support
- Python 3.10, 3.11 (Python 3.9 support dropped in version 4.0)

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| PyTorch | >= 2.0 | Machine learning framework |
| torchcodec | specified | Audio decoding (requires ffmpeg) |
| lightning | >= 2.0 | Training orchestration (formerly pytorch-lightning) |
| pyannote.core | >= 5.0 | Annotation data structures (Timeline, Annotation) |
| pyannote.database | >= 6.1 | Protocol-based dataset management |
| pyannote.metrics | >= 3.2 | Evaluation metrics (DER, etc.) |
| pyannote.pipeline | >= 3.0 | Pipeline base classes |
| huggingface_hub | >= 0.13 | Model and pipeline distribution |

### Optional Dependencies

| Extra | Dependencies | Purpose |
|-------|--------------|---------|
| `[dev]` | black, isort, flake8, pre-commit | Code quality tools |
| `[testing]` | pytest, papermill | Test infrastructure |
| `[separation]` | Additional dependencies | Speech separation pipeline |

### Installation

```bash
# Basic installation with uv (recommended)
uv add pyannote.audio

# Or with pip
pip install pyannote.audio

# With speech separation support
pip install pyannote.audio[separation]
```

**Important**: `ffmpeg` must be installed on your system for audio I/O via `torchcodec`.

Sources: [README.md:26-27](), [CHANGELOG.md:95-96](), [setup.py:59-61]()

## Telemetry

pyannote.audio includes an optional telemetry system for tracking anonymous usage metrics to help improve the library.

### What is Tracked

For `Pipeline.from_pretrained()` and `Model.from_pretrained()` calls:
- Pipeline/model origin (anonymized: `pyannote/*`, `pyannoteAI/*`, `huggingface`, or `local`)
- Pipeline Python class (e.g., `pyannote.audio.pipelines.SpeakerDiarization`)

For each file processed:
- File duration in seconds
- Speaker count parameters (`num_speakers`, `min_speakers`, `max_speakers`)

**No personally identifiable information is tracked.**

### Configuration

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Enable for current session
set_telemetry_metrics(True)

# Disable for current session
set_telemetry_metrics(False)

# Set globally (persists across sessions)
set_telemetry_metrics(True, save_choice_as_default=True)
```

Or via environment variable:
```bash
export PYANNOTE_METRICS_ENABLED=1  # enable
export PYANNOTE_METRICS_ENABLED=0  # disable
```

Sources: [README.md:112-182](), [CHANGELOG.md:89-91]()

## Conclusion

pyannote.audio is a powerful toolkit for speaker diarization and other audio processing tasks, offering state-of-the-art performance with a Python-first API. It provides pretrained models and pipelines that can be easily applied to audio files, as well as the infrastructure to train, fine-tune, and adapt these models to specific needs.

The modular architecture, with clearly defined components like Models, Tasks, and Pipelines, allows researchers and developers to use the toolkit at different levels of abstraction, from applying pretrained pipelines to developing custom models and tasks.

For more detailed information about specific components and functionalities, refer to the other pages in this wiki.

Sources: [README.md:4-47](), [CHANGELOG.md:3-36]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and configuring `pyannote.audio`. It covers system requirements, dependency installation, package setup, authentication configuration, and version management.

For information about developing on the codebase itself, see [Development](#10). For training and fine-tuning models, see [Model-Task Framework](#3.1). For applying pretrained pipelines, see [Pipelines](#4).

---

## Prerequisites

### Python Version Requirements

`pyannote.audio` requires Python 3.10 or later as of version 4.0.0. The package officially supports Python 3.9, 3.10, and 3.11, though Python 3.10+ is recommended for the latest features:

| pyannote.audio Version | Supported Python Versions |
|------------------------|---------------------------|
| 4.0.0+ (current)       | 3.9, 3.10, 3.11          |
| 3.3.0 - 3.4.0         | 3.9+                      |
| 3.0.0 - 3.2.0         | 3.8+                      |
| 2.x                   | 3.7+                      |

The supported Python versions are declared in [setup.py:59-61]().

### Operating System Considerations

`pyannote.audio` runs on Linux, macOS, and Windows. The primary platform-specific consideration is the installation of the `ffmpeg` dependency.

**Sources:** [CHANGELOG.md:96](), [setup.py:59-61]()
</thinking>

### FFmpeg Installation

`ffmpeg` is a **required** dependency for audio I/O operations. As of version 4.0.0, `pyannote.audio` uses [`torchcodec`](https://docs.pytorch.org/torchcodec/) as its audio decoding backend via the `pyannote.audio.core.io.Audio` class, which requires `ffmpeg` to be installed on your system.

**Audio I/O Pipeline**

```mermaid
graph LR
    AudioFiles["Audio Files<br/>(WAV, MP3, etc.)"]
    FFmpegLib["ffmpeg library<br/>(system)"]
    TorchCodec["torchcodec package"]
    AudioClass["Audio class<br/>pyannote.audio.core.io"]
    AudioMethods["Audio methods:<br/>crop, __call__"]
    
    AudioFiles --> FFmpegLib
    FFmpegLib --> TorchCodec
    TorchCodec --> AudioClass
    AudioClass --> AudioMethods
```

**Installation by Platform:**

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Linux (Fedora/RHEL):**
```bash
sudo dnf install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use a package manager like [Chocolatey](https://chocolatey.org/):
```bash
choco install ffmpeg
```

**Verify Installation:**
```bash
ffmpeg -version
```

**Historical Context:** Prior to version 4.0.0, `pyannote.audio` supported multiple audio backends (`torchaudio`, `sox`, `soundfile`). These were removed in favor of the more robust `ffmpeg`-based solution via `torchcodec` as noted in [CHANGELOG.md:95]().

**Sources:** [README.md:26](), [CHANGELOG.md:95](), [CHANGELOG.md:112]()

---

## Core Dependencies

### FFmpeg Installation

`ffmpeg` is a **required** dependency for audio I/O operations. As of version 4.0.0, `pyannote.audio` uses [`torchcodec`](https://docs.pytorch.org/torchcodec/) as its audio decoding backend, which requires `ffmpeg` to be installed on your system.

```mermaid
graph LR
    Audio["Audio Files<br/>(WAV, MP3, etc.)"] --> FFmpeg["ffmpeg library"]
    FFmpeg --> TorchCodec["torchcodec<br/>(Python wrapper)"]
    TorchCodec --> AudioClass["pyannote.audio.core.io.Audio"]
    AudioClass --> Processing["Audio Processing<br/>(resampling, cropping)"]
```

**Installation by Platform:**

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Linux (Fedora/RHEL):**
```bash
sudo dnf install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use a package manager like [Chocolatey](https://chocolatey.org/):
```bash
choco install ffmpeg
```

**Verify Installation:**
```bash
ffmpeg -version
```

**Historical Context:** Prior to version 4.0.0, `pyannote.audio` supported multiple audio backends (`torchaudio`, `sox`, `soundfile`). These were removed in favor of the more robust `ffmpeg`-based solution via `torchcodec`.

**Sources:** [README.md:26](), [CHANGELOG.md:88](), [CHANGELOG.md:105](), [CHANGELOG.md:189]()

### PyTorch Installation

`pyannote.audio` depends on PyTorch and related libraries. Version 4.0.2+ includes pinned versions to avoid compatibility issues, specifically to prevent segmentation faults in `torchcodec`.

**PyTorch Dependency Stack**

```mermaid
graph TB
    PyannoteAudio["pyannote.audio package"]
    Torch["torch<br/>(pinned in 4.0.2+)"]
    TorchCodec["torchcodec<br/>(pinned in 4.0.2+)"]
    TorchAudio["torchaudio<br/>(pinned in 4.0.2+)"]
    Lightning["lightning 2.0+"]
    TorchMetrics["torchmetrics 0.11+"]
    CUDA["CUDA support<br/>(optional for GPU)"]
    FFmpeg["ffmpeg system lib"]
    
    PyannoteAudio --> Torch
    PyannoteAudio --> TorchCodec
    PyannoteAudio --> TorchAudio
    PyannoteAudio --> Lightning
    PyannoteAudio --> TorchMetrics
    
    Torch --> CUDA
    TorchCodec --> FFmpeg
```

The pinning of PyTorch-related dependencies was introduced in version 4.0.2 to [avoid segmentation faults](https://github.com/meta-pytorch/torchcodec/issues/995) in `torchcodec` as documented in [CHANGELOG.md:13]().

**For CPU-only:**
```bash
pip install torch torchaudio
```

**For GPU (CUDA):**
```bash
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
```

Replace `cu118` with your CUDA version (e.g., `cu121` for CUDA 12.1).

**Sources:** [CHANGELOG.md:13](), [CHANGELOG.md:132]()

---

## Package Installation

### Standard Installation

**Using pip (recommended for users):**
```bash
pip install pyannote.audio
```

**Using uv (recommended alternative):**
```bash
uv add pyannote.audio
```

The installation process is configured in [setup.py:1-65](), which reads dependencies from `requirements.txt` and sets up the namespace package structure.

**Package Installation Flow**

```mermaid
graph TD
    InstallCmd["pip install pyannote.audio"]
    SetupPy["setup.py"]
    ReqTxt["requirements.txt"]
    VersionTxt["version.txt"]
    CoreDeps["Core Dependencies<br/>requirements list"]
    VersionPy["pyannote/audio/version.py<br/>__version__ variable"]
    FindPkg["find_packages() call"]
    NamespacePkg["Namespace Package<br/>pyannote.audio"]
    
    InstallCmd --> SetupPy
    SetupPy --> ReqTxt
    SetupPy --> VersionTxt
    
    ReqTxt --> CoreDeps
    VersionTxt --> VersionPy
    
    SetupPy --> FindPkg
    FindPkg --> NamespacePkg
```

### Optional Dependencies

**Speech Separation:**
```bash
pip install pyannote.audio[separation]
```

Required for using the [SpeechSeparation pipeline](#4.4).

**Development:**
```bash
pip install -e .[dev,testing]
```

This installs additional tools for development including pre-commit hooks, testing frameworks, and code quality tools. See [Development](#10) for more details.

**Sources:** [README.md:27](), [README.md:236](), [CHANGELOG.md:172](), [setup.py:42-64]()

---

## Authentication Setup

### Hugging Face Hub Authentication

Most pretrained pipelines and models are hosted on the Hugging Face Hub. To access them, you need to:

1. **Accept User Agreements:** Navigate to the pipeline repository (e.g., [`pyannote/speaker-diarization-community-1`](https://hf.co/pyannote/speaker-diarization-community-1)) and accept the user conditions.

2. **Create Access Token:** Generate a token at [`hf.co/settings/tokens`](https://hf.co/settings/tokens) with read permissions.

3. **Use Token in Code:**

```python
from pyannote.audio import Pipeline

pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN"
)
```

**Alternative: Environment Variable:**
```bash
export HF_TOKEN="HUGGINGFACE_ACCESS_TOKEN"
```

When set, the token will be automatically used without passing it explicitly.

**Authentication Flow**

```mermaid
graph TB
    User["User"]
    AcceptAgreement["Accept pipeline<br/>user agreement"]
    CreateToken["Create HF token<br/>hf.co/settings/tokens"]
    EnvVar["Set HF_TOKEN env var<br/>(optional)"]
    PassToken["Pass token param to<br/>Pipeline.from_pretrained"]
    FromPretrained["Pipeline.from_pretrained method"]
    HFDownload["huggingface_hub download"]
    Cache["Cache in HF_HOME dir"]
    
    User --> AcceptAgreement
    AcceptAgreement --> CreateToken
    CreateToken --> EnvVar
    CreateToken --> PassToken
    
    EnvVar --> FromPretrained
    PassToken --> FromPretrained
    FromPretrained --> HFDownload
    HFDownload --> Cache
```

**Authentication Parameter Rename:** In version 4.0.0, the `use_auth_token` parameter was renamed to `token` for consistency with the Hugging Face ecosystem as noted in [CHANGELOG.md:97]().

**Sources:** [README.md:28-29](), [README.md:38-39](), [CHANGELOG.md:97]()

### pyannoteAI API Keys

For accessing [premium pyannoteAI services](#4.2) like `precision-2`:

1. **Create API Key:** Visit [`dashboard.pyannote.ai`](https://dashboard.pyannote.ai) and generate an API key.

2. **Use in Code:**

```python
from pyannote.audio import Pipeline

pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2",
    token="PYANNOTEAI_API_KEY"
)
```

The same `token` parameter is used for both Hugging Face and pyannoteAI authentication. The system automatically determines which service to use based on the pipeline identifier.

**Sources:** [README.md:60-61](), [README.md:68](), [CHANGELOG.md:47-58]()

---

## Version Management

### Version Pinning

The current version is stored in [version.txt]() and programmatically written to [pyannote/audio/version.py]() during build, as shown in [setup.py:24-39]().

**Version Build Process**

```mermaid
graph LR
    VersionTxt["version.txt<br/>(source of truth)"]
    SetupPy["setup.py reads version"]
    BuildEnv["BUILD_VERSION env var<br/>(optional override)"]
    VersionPy["pyannote/audio/version.py<br/>__version__ = 'X.Y.Z'"]
    Package["Built package<br/>with version"]
    
    VersionTxt --> SetupPy
    BuildEnv --> SetupPy
    SetupPy --> VersionPy
    VersionPy --> Package
```

### Dependency Version Constraints

Version 4.0.2 introduced strict version pinning for PyTorch-related dependencies to avoid compatibility issues, as documented in [CHANGELOG.md:13]():

```python
# From requirements.txt (conceptual)
torch==X.Y.Z
torchcodec==X.Y.Z
torchaudio==X.Y.Z
lightning>=2.0.0
torchmetrics>=0.11.0
```

Additional key dependencies updated in version 4.0.3 include:
- `pyannote-database` 6.1+ (for improved protocol support)

### Checking Installed Version

```python
import pyannote.audio
print(pyannote.audio.__version__)
```

### Compatibility Matrix

| pyannote.audio | PyTorch | Lightning | Python | Key Changes |
|----------------|---------|-----------|--------|-------------|
| 4.0.3          | 2.0+    | 2.6+      | 3.9+   | CLI --revision, pyannote.database 6.1+ |
| 4.0.2          | 2.0+    | 2.0+      | 3.9+   | Pinned torch/torchcodec versions |
| 4.0.0-4.0.1    | 2.0+    | 2.0+      | 3.10+  | VBx clustering, torchcodec I/O |
| 3.x            | 2.0+    | 2.0+      | 3.8+   | Legacy architecture |

**Pipeline Version Compatibility:** Pipelines include version checks to ensure compatibility at load time via `check_dependencies()` function. This feature was added in version 3.0.0 and improved in 4.0.0 with [CHANGELOG.md:133]().

**Sources:** [CHANGELOG.md:3-8](), [CHANGELOG.md:13](), [CHANGELOG.md:133](), [setup.py:24-39]()

---

## Offline Usage

`pyannote.audio` supports fully offline (air-gapped) usage by storing pipelines and their internal models in local repositories.

### Downloading for Offline Use

1. **Accept Pipeline Agreement:** Visit the pipeline page (e.g., [`pyannote/speaker-diarization-community-1`](https://hf.co/pyannote/speaker-diarization-community-1)) and accept user conditions.

2. **Clone Repository with Git LFS:**

```bash
git lfs install
git clone https://hf.co/pyannote/speaker-diarization-community-1 \
    /path/to/local/directory
```

If prompted for a password, use a Hugging Face access token with appropriate permissions.

3. **Use Locally:**

```python
from pyannote.audio import Pipeline

# Load from local directory (no internet connection required)
pipeline = Pipeline.from_pretrained(
    '/path/to/local/directory'
)

diarization = pipeline("audio.wav")
```

**Offline Usage Architecture**

```mermaid
graph TB
    subgraph OnlineSetup["Online Setup Phase"]
        HFHub["Hugging Face Hub<br/>pyannote/speaker-diarization-*"]
        GitLFS["git lfs install"]
        GitClone["git clone command"]
        LocalRepo["Local Repository<br/>/path/to/directory<br/>(contains config.yaml,<br/>model checkpoints)"]
        
        GitLFS --> GitClone
        HFHub --> GitClone
        GitClone --> LocalRepo
    end
    
    subgraph OfflineUsage["Offline Usage Phase"]
        FromPretrained["Pipeline.from_pretrained<br/>(local path)"]
        ConfigYAML["Load config.yaml"]
        ModelFiles["Load model .ckpt files"]
        InferenceObj["Inference objects"]
        AudioProc["Process audio locally"]
        
        LocalRepo --> FromPretrained
        FromPretrained --> ConfigYAML
        FromPretrained --> ModelFiles
        ModelFiles --> InferenceObj
        InferenceObj --> AudioProc
    end
```

### Caching Behavior

As of version 4.0.0, `pyannote.audio` uses the `huggingface_hub` caching directory for downloaded models and pipelines. The legacy `PYANNOTE_CACHE` environment variable is no longer used as noted in [CHANGELOG.md:101]().

**Default Cache Location:**
- Linux/macOS: `~/.cache/huggingface/hub/`
- Windows: `C:\Users\<username>\.cache\huggingface\hub\`

**Custom Cache Location:**
```bash
export HF_HOME="/custom/cache/path"
```

**Storage Improvements:** Version 4.0.0 introduced support for pipeline repositories that include their underlying models, streamlining offline deployment as documented in [CHANGELOG.md:115]().

**Sources:** [README.md:66-87](), [CHANGELOG.md:66-87](), [CHANGELOG.md:101](), [CHANGELOG.md:115]()

---

## Verification

### Testing Installation

**Basic Import Test:**
```python
import pyannote.audio
print(f"pyannote.audio version: {pyannote.audio.__version__}")
```

**Audio I/O Test:**
```python
from pyannote.audio.core.io import Audio

audio = Audio()
waveform, sample_rate = audio("/path/to/audio.wav")
print(f"Loaded audio: {waveform.shape}, {sample_rate}Hz")
```

**Pipeline Loading Test:**
```python
from pyannote.audio import Pipeline

# Test loading a pipeline (requires token)
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="YOUR_TOKEN"
)
print("Pipeline loaded successfully")
```

**GPU Availability Test:**
```python
import torch

print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA device: {torch.cuda.get_device_name(0)}")
```

### Running Test Suite

For development installations:

```bash
pytest
```

See [Testing](#10.2) for detailed information about the test infrastructure.

**Sources:** [README.md:242-244]()

---

## Installation Flow Diagram

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckPython["Check Python >= 3.10"]
    CheckPython -->|"OK"| InstallFFmpeg["Install ffmpeg"]
    CheckPython -->|"Fail"| UpgradePython["Upgrade Python"]
    UpgradePython --> CheckPython
    
    InstallFFmpeg --> InstallPyTorch["Install PyTorch<br/>(CPU or GPU)"]
    InstallPyTorch --> InstallPyannote["pip install pyannote.audio"]
    
    InstallPyannote --> CheckUsage{"Usage Type?"}
    
    CheckUsage -->|"Standard"| SetupHF["Setup Hugging Face Token"]
    CheckUsage -->|"Premium"| SetupPyannoteAI["Setup pyannoteAI API Key"]
    CheckUsage -->|"Separation"| InstallSep["pip install pyannote.audio[separation]"]
    CheckUsage -->|"Development"| InstallDev["pip install -e .[dev,testing]"]
    CheckUsage -->|"Offline"| CloneRepo["Clone Pipeline Repository"]
    
    SetupHF --> Verify["Verify Installation"]
    SetupPyannoteAI --> Verify
    InstallSep --> Verify
    InstallDev --> Verify
    CloneRepo --> Verify
    
    Verify --> End["Ready to Use"]
```

**Sources:** [README.md:24-81](), [CHANGELOG.md:1-141](), [setup.py:1-65]()

---

## Troubleshooting

### Common Issues

**Issue: Segmentation Fault with torchcodec**
- **Cause:** Version incompatibility between `torch`, `torchcodec`, and `torchaudio`
- **Solution:** Ensure you're using version 4.0.2+ which includes pinned versions
- **Reference:** [CHANGELOG.md:6]()

**Issue: FFmpeg Not Found**
- **Cause:** `ffmpeg` not installed or not in PATH
- **Solution:** Install `ffmpeg` and verify with `ffmpeg -version`
- **Reference:** [README.md:26]()

**Issue: Authentication Errors**
- **Cause:** Invalid or missing Hugging Face token
- **Solution:** Verify token at [hf.co/settings/tokens](https://hf.co/settings/tokens) and ensure pipeline user agreement is accepted
- **Reference:** [README.md:28-29]()

**Issue: Import Errors with Legacy Code**
- **Cause:** Breaking changes between major versions
- **Solution:** Check [CHANGELOG.md:86-101]() for migration guide
- **Reference:** [CHANGELOG.md:86-101]()

**Sources:** [CHANGELOG.md:6](), [CHANGELOG.md:86-101](), [README.md:26-29]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



This page describes the high-level architecture of the pyannote.audio library, explaining the main components and their interactions. For more details about the model-task framework, see [Model-Task Framework](#2.1). For information about audio processing, see [Audio Processing Core](#2.2). For details on the inference system, see [Inference System](#2.3).

## Overview

pyannote.audio is a neural speaker diarization toolkit built around a modular architecture with several core components that work together to enable various audio processing tasks such as speaker diarization, voice activity detection, and speaker verification.

The core architecture consists of the following main components:

1. **Model**: Neural network architectures designed for audio processing tasks
2. **Task**: Data processing and training procedures specific to different audio analysis tasks
3. **Inference**: System for applying trained models to audio files
4. **Audio**: Audio input/output operations for handling various audio file formats
5. **Pipeline**: End-to-end workflows for specific applications

```mermaid
graph TD
    subgraph "Core Architecture"
        Model["Model<br>(Neural Networks)"]
        Task["Task<br>(Data Processing)"]
        Inference["Inference<br>(Model Application)"]
        Audio["Audio<br>(I/O Operations)"]
        Pipeline["Pipeline<br>(End-to-End Workflows)"]
    end

    Task --> Model
    Model --> Inference
    Audio --> |"Provides audio data"| Model
    Audio --> |"Provides audio data"| Inference
    Model --> Pipeline
    Inference --> Pipeline

    subgraph "Applications"
        SpeakerDiarization["SpeakerDiarization<br>(Who spoke when)"]
        VAD["VoiceActivityDetection<br>(Speech vs. Non-speech)"]
        OSD["OverlappedSpeechDetection<br>(Overlapping speech)"]
        SpeakerEmbedding["SpeakerEmbedding<br>(Speaker verification)"]
    end

    Pipeline --> SpeakerDiarization
    Pipeline --> VAD
    Pipeline --> OSD
    Pipeline --> SpeakerEmbedding
```

Sources: 
- [pyannote/audio/core/model.py:76-704]()
- [pyannote/audio/core/task.py:188-872]()
- [pyannote/audio/core/inference.py:47-645]()
- [pyannote/audio/core/io.py:94-471]()
- [pyannote/audio/core/pipeline.py:50-349]()

## Component Relationships and Interactions

The following diagram shows how the different components in the system interact at a code level:

```mermaid
classDiagram
    class Model {
        +forward()
        +build()
        +from_pretrained()
        +training_step()
        +validation_step()
    }
    
    class Task {
        +prepare_data()
        +setup()
        +train_dataloader()
        +validation_step()
    }
    
    class Inference {
        +__call__()
        +slide()
        +crop()
    }
    
    class Audio {
        +__call__()
        +crop()
        +get_duration()
    }
    
    class Pipeline {
        +apply()
        +from_pretrained()
        +to()
    }
    
    Task --* Model : task property
    Model --> Inference : inference uses
    Model --> Audio : audio property
    Pipeline --> Inference : uses
    Inference --> Audio : uses
    
    class SpeakerDiarizationPipeline {
        +apply()
        +get_segmentations()
        +get_embeddings()
    }
    
    class VoiceActivityDetection {
        +apply()
    }
    
    Pipeline <|-- SpeakerDiarizationPipeline
    Pipeline <|-- VoiceActivityDetection
```

Sources:
- [pyannote/audio/core/model.py:76-110]()
- [pyannote/audio/core/task.py:188-252]()
- [pyannote/audio/core/inference.py:47-196]()
- [pyannote/audio/core/io.py:94-138]()
- [pyannote/audio/core/pipeline.py:50-191]()
- [pyannote/audio/pipelines/speaker_diarization.py:58-646]()
- [pyannote/audio/pipelines/voice_activity_detection.py:81-232]()

## Core Components in Detail

### Model Class

The `Model` class is the foundation of the neural network architecture within pyannote.audio. It extends PyTorch Lightning's `LightningModule` and serves as a base for all models. It has the following key responsibilities:

- Managing model parameters and hyperparameters
- Interfacing with tasks for data processing
- Handling forward passes (inference)
- Managing model checkpoints and serialization

```mermaid
graph TD
    subgraph "Model"
        A["Model Constructor"] --> B["Build"]
        B --> C["Forward Pass"]
        A --> D["from_pretrained()"]
        D --> E["Load Model State"]
        E --> C
        F["Specifications"] --> G["Task-Dependent<br>Configuration"]
        G --> B
    end
```

Sources:
- [pyannote/audio/core/model.py:76-138]()
- [pyannote/audio/core/model.py:528-704]()

### Task Class

The `Task` class manages data processing, preparation, and training procedures. It has the following core responsibilities:

- Preparing training and validation data
- Generating training and validation samples
- Defining loss functions and metrics
- Providing data loaders for training and validation

Tasks are specialized for different audio processing applications, such as segmentation tasks for diarization or embedding tasks for speaker verification.

```mermaid
graph TD
    subgraph "Task"
        A["Task Constructor"] --> B["prepare_data()"]
        B --> C["setup()"]
        C --> D["Define Specifications"]
        C --> E["Train/Val Dataloaders"]
        E --> F["training_step()"]
        E --> G["validation_step()"]
    end
```

Sources:
- [pyannote/audio/core/task.py:188-252]()
- [pyannote/audio/core/task.py:602-640]()
- [pyannote/audio/core/task.py:672-828]()
- [pyannote/audio/tasks/segmentation/mixins.py:45-448]()

### Inference System

The `Inference` class applies trained models to audio files. Key features include:

- Model loading and application
- Support for sliding window inference or whole-file inference
- Processing of audio chunks and aggregation of results
- Handling different output formats from different models

```mermaid
graph TD
    subgraph "Inference"
        A["Inference Constructor"] --> B["Validate Model"]
        B --> C["Process Audio"]
        C --> |"Sliding Window"| D["slide()"]
        C --> |"Whole File"| E["__call__()"]
        D --> F["infer() Batches"]
        E --> F
        F --> G["Aggregate Results"]
    end
```

Sources:
- [pyannote/audio/core/inference.py:47-196]()
- [pyannote/audio/core/inference.py:232-393]()
- [pyannote/audio/core/inference.py:522-644]()

### Audio Processing

The `Audio` class handles all audio input/output operations:

- Loading audio from files or waveforms
- Resampling and channel conversion
- Cropping audio to specific segments
- Providing metadata about audio files

```mermaid
graph TD
    subgraph "Audio"
        A["Audio Constructor"] --> B["validate_file()"]
        B --> C["Load Audio"]
        C --> |"From File"| D["torchaudio.load()"]
        C --> |"From Waveform"| E["Use Existing Data"]
        D --> F["downmix_and_resample()"]
        E --> F
        G["crop()"] --> H["Extract Segment"]
        H --> F
    end
```

Sources:
- [pyannote/audio/core/io.py:94-138]()
- [pyannote/audio/core/io.py:218-252]()
- [pyannote/audio/core/io.py:299-337]()
- [pyannote/audio/core/io.py:338-470]()

### Pipeline Framework

The `Pipeline` class provides end-to-end workflows for specific applications. It combines models, inference, and processing steps into a cohesive workflow. Key responsibilities include:

- Loading pretrained models
- Applying models to audio files
- Post-processing model outputs
- Providing application-specific interfaces

The most notable pipeline in pyannote.audio is the `SpeakerDiarization` pipeline, which segments audio by speaker.

```mermaid
graph TB
    subgraph "Pipeline Framework"
        A["Pipeline Constructor"] --> B["from_pretrained()"]
        B --> C["Load Models"]
        B --> D["Configure Inference"]
        A --> E["apply()"]
        E --> F["Process Audio"]
        F --> G["Post-Process Results"]
    end

    subgraph "Specialized Pipelines"
        SD["SpeakerDiarization"]
        VAD["VoiceActivityDetection"]
        OSD["OverlappedSpeechDetection"]
    end

    A --> SD
    A --> VAD
    A --> OSD
```

Sources:
- [pyannote/audio/core/pipeline.py:50-191]()
- [pyannote/audio/core/pipeline.py:267-349]()
- [pyannote/audio/pipelines/speaker_diarization.py:58-197]()
- [pyannote/audio/pipelines/voice_activity_detection.py:81-161]()
- [pyannote/audio/pipelines/overlapped_speech_detection.py:84-187]()

## Data Flow in Speaker Diarization

The speaker diarization process in pyannote.audio follows a multi-stage pipeline:

```mermaid
flowchart LR
    A["Audio File"] --> B["Audio I/O"]
    B --> C["Segmentation Model"]
    C --> D["Speaker Embeddings"]
    D --> E["Clustering"]
    E --> F["Final Diarization"]
    
    subgraph "Preprocessing"
        B
    end
    
    subgraph "Neural Components"
        C
        D
    end
    
    subgraph "Post-Processing"
        E
        F
    end
```

This process involves:

1. **Audio Loading**: Loading and preprocessing the audio file
2. **Segmentation**: Applying a neural segmentation model to detect speech regions
3. **Embedding Extraction**: Computing speaker embeddings for detected speech regions
4. **Clustering**: Grouping embeddings to identify unique speakers
5. **Output Generation**: Creating the final diarization result as an Annotation object

Sources:
- [pyannote/audio/pipelines/speaker_diarization.py:173-250]()
- [pyannote/audio/pipelines/speaker_diarization.py:251-374]()
- [pyannote/audio/pipelines/speaker_diarization.py:427-646]()

## Training Workflow

The training workflow in pyannote.audio integrates the Model and Task classes with PyTorch Lightning:

```mermaid
sequenceDiagram
    participant User
    participant Task
    participant Model
    participant Trainer
    participant DataLoader
    
    User->>Task: Create task(protocol)
    User->>Model: Create model(task)
    User->>Trainer: trainer.fit(model)
    
    Trainer->>Task: train_dataloader()
    Task-->>Trainer: DataLoader
    
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader-->>Trainer: batch
        Trainer->>Model: training_step(batch)
        Model->>Task: training_step(batch)
        Task-->>Model: loss
        Model-->>Trainer: loss
        
        Trainer->>Task: val_dataloader()
        Task-->>Trainer: val_DataLoader
        Trainer->>Model: validation_step(batch)
        Model->>Task: validation_step(batch)
        Task-->>Model: metrics
        Model-->>Trainer: metrics
    end
    
    Trainer->>Model: Save checkpoint
```

During training:
1. A Task instance is created with a protocol that defines the data
2. A Model is initialized with the Task
3. PyTorch Lightning's Trainer handles the training loop
4. The Task prepares data through train_dataloader and val_dataloader methods
5. The Model delegates training_step and validation_step to the Task
6. The Model is saved as a checkpoint after training

Sources:
- [pyannote/audio/core/model.py:192-207]()
- [pyannote/audio/core/model.py:333-352]()
- [pyannote/audio/core/task.py:672-699]()
- [pyannote/audio/core/task.py:788-828]()
- [pyannote/audio/tasks/segmentation/mixins.py:314-448]()

## Inference Workflow

The inference workflow in pyannote.audio applies trained models to audio files:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant Inference
    participant Model
    participant Audio
    
    User->>Pipeline: pipeline(file)
    Pipeline->>Audio: Validate file
    Audio-->>Pipeline: Validated file
    
    Pipeline->>Inference: Apply model
    Inference->>Audio: Load audio
    Audio-->>Inference: Waveform
    
    alt Sliding Window
        Inference->>Inference: slide(waveform)
        loop For each batch
            Inference->>Model: forward(batch)
            Model-->>Inference: predictions
        end
        Inference->>Inference: aggregate()
    else Whole File
        Inference->>Model: forward(waveform)
        Model-->>Inference: predictions
    end
    
    Inference-->>Pipeline: Feature
    Pipeline->>Pipeline: Post-process
    Pipeline-->>User: Result
```

During inference:
1. A Pipeline instance is used to process an audio file
2. The Audio class validates and loads the audio file
3. The Inference class applies the model to the audio
4. For sliding window inference:
   - The audio is split into overlapping chunks
   - The model processes each chunk
   - Results are aggregated with overlap-add
5. For whole-file inference:
   - The entire file is processed at once
6. The Pipeline post-processes the results
7. The final result is returned to the user

Sources:
- [pyannote/audio/core/inference.py:232-393]()
- [pyannote/audio/core/inference.py:390-520]()
- [pyannote/audio/core/pipeline.py:267-326]()
- [pyannote/audio/pipelines/speaker_diarization.py:427-591]()

## Summary

The core architecture of pyannote.audio is designed around a modular framework where:

1. **Models** define neural network architectures
2. **Tasks** handle data processing and training procedures
3. **Inference** applies models to audio files
4. **Audio** manages audio I/O operations
5. **Pipelines** provide end-to-end workflows

This architecture allows for flexibility and extensibility, enabling the creation of various audio processing applications such as speaker diarization, voice activity detection, and speaker verification.

The system is built on top of PyTorch and PyTorch Lightning, leveraging their capabilities for efficient model training and inference.

Sources:
- [pyannote/audio/core/model.py:76-704]()
- [pyannote/audio/core/task.py:188-872]()
- [pyannote/audio/core/inference.py:47-645]()
- [pyannote/audio/core/io.py:94-471]()
- [pyannote/audio/core/pipeline.py:50-349]()

---

# Page: Pipeline and Model Abstractions

# Pipeline and Model Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



This page documents the `Pipeline` and `Model` base classes in pyannote.audio, their responsibilities, and how they interact. These are the primary abstractions for applying pretrained models and pipelines to audio files.

## Overview

The Pipeline-Model architecture separates concerns between orchestration and computation:

1. **Pipeline** - Orchestrates multi-stage processing workflows (segmentation, embedding, clustering, etc.)
2. **Model** - Neural network that processes audio and produces predictions

```mermaid
graph TD
    subgraph "User Interaction"
        User["User Code"]
        Audio["Audio File"]
    end
    
    subgraph "Pipeline Layer"
        Pipeline["Pipeline
        from_pretrained()
        __call__()
        to(device)"]
        PipelineConfig["config.yaml"]
    end
    
    subgraph "Model Layer"
        Model["Model
        from_pretrained()
        forward()"]
        ModelCheckpoint["pytorch_model.bin"]
    end
    
    subgraph "Supporting Components"
        Inference["Inference
        Sliding window processing"]
        Calibration["Calibration"]
        PLDA["PLDA"]
        Clustering["Clustering"]
    end
    
    User --> Pipeline
    Audio --> Pipeline
    Pipeline --> PipelineConfig
    Pipeline --> Model
    Pipeline --> Inference
    Pipeline --> Calibration
    Pipeline --> PLDA
    Pipeline --> Clustering
    Model --> ModelCheckpoint
    Inference --> Model
```

Sources:
- [src/pyannote/audio/core/pipeline.py:134-512]()
- [src/pyannote/audio/core/model.py:69-656]()

## Model Class

The `Model` class is the base class for all neural networks in pyannote.audio. It inherits from PyTorch Lightning's `LightningModule` and provides functionality for inference and training.

```mermaid
classDiagram
    class LightningModule {
        +forward()
        +training_step()
        +validation_step()
    }
    
    class Model {
        +sample_rate: int
        +num_channels: int
        +task: Task
        +audio: Audio
        +specifications: Specifications
        +forward()
        +from_pretrained()
        +to()
        +eval()
    }
    
    LightningModule <|-- Model
```

**Key Responsibilities:**

| Responsibility | Description |
|---------------|-------------|
| Audio Processing | Handles audio I/O through `self.audio` property |
| Neural Computation | Defines forward pass through `forward()` method |
| Model Loading | Loads pretrained weights via `Model.from_pretrained()` |
| Device Management | Moves model to CPU/GPU via `to()` method |
| Specifications | Exposes task specifications (problem type, duration, etc.) |

Sources:
- [src/pyannote/audio/core/model.py:69-656]()

### Model Loading from Pretrained

The `Model.from_pretrained()` class method loads pretrained models from various sources:

**Loading Sources:**

```mermaid
graph LR
    FromPretrained["Model.from_pretrained(checkpoint)"]
    
    LocalFile["Local File
    pytorch_model.bin"]
    LocalDir["Local Directory
    /path/to/model/"]
    HFHub["Huggingface Hub
    pyannote/segmentation"]
    ByteBuffer["BytesIO Buffer
    Pre-loaded checkpoint"]
    
    FromPretrained --> LocalFile
    FromPretrained --> LocalDir
    FromPretrained --> HFHub
    FromPretrained --> ByteBuffer
    
    HFHub --> Download["download_from_hf_hub()"]
    Download --> Cache["Cache Directory"]
    Cache --> LoadCheckpoint["Load Checkpoint"]
    LocalFile --> LoadCheckpoint
    LocalDir --> LoadCheckpoint
    ByteBuffer --> LoadCheckpoint
    
    LoadCheckpoint --> CheckDeps["check_dependencies()"]
    CheckDeps --> InstantiateModel["Instantiate Model Class"]
    InstantiateModel --> LoadWeights["Load State Dict"]
    LoadWeights --> ReturnModel["Return Model"]
```

**Loading Process:**

| Step | Action |
|------|--------|
| 1. Source Resolution | Determine if checkpoint is local file, directory, HF identifier, or byte buffer |
| 2. Download (if needed) | Download from Huggingface Hub using `download_from_hf_hub()` |
| 3. Load Checkpoint | Use PyTorch Lightning's `pl_load()` to load checkpoint |
| 4. Dependency Check | Verify pyannote.audio version compatibility via `check_dependencies()` |
| 5. Class Resolution | Extract model class from checkpoint metadata |
| 6. Instantiation | Create model instance and load weights |
| 7. Telemetry | Track model origin for usage metrics |

Sources:
- [src/pyannote/audio/core/model.py:497-656]()
- [src/pyannote/audio/utils/hf_hub.py:44-105]()
- [src/pyannote/audio/utils/dependencies.py:59-129]()

### Model Inference

Once loaded, models are typically used through the `Inference` class (see [Inference System](#3.4)) or directly via `forward()`:

```python
model = Model.from_pretrained("pyannote/segmentation")
model.eval()
model.to(torch.device("cuda"))

# Direct forward pass
waveform = torch.randn(1, 1, 16000)  # 1 second of audio
output = model(waveform)
```

Sources:
- [src/pyannote/audio/core/model.py:264-268]()

## Pipeline Class

The `Pipeline` class orchestrates multi-stage audio processing workflows. It inherits from `pyannote.pipeline.Pipeline` and adds audio-specific functionality.

```mermaid
classDiagram
    class BasePipeline {
        +instantiate()
        +freeze()
        +apply()
    }
    
    class Pipeline {
        +_models: Dict[str, Model]
        +_inferences: Dict[str, BaseInference]
        +from_pretrained()
        +__call__()
        +to()
        +cuda()
        +setup_hook()
        +default_parameters()
    }
    
    BasePipeline <|-- Pipeline
```

**Key Responsibilities:**

| Responsibility | Description |
|---------------|-------------|
| Workflow Orchestration | Coordinates multiple processing stages (segmentation → embedding → clustering) |
| Component Management | Manages models, inference objects, calibration, PLDA via `_models` and `_inferences` dicts |
| Pipeline Loading | Loads pipeline configuration via `Pipeline.from_pretrained()` |
| Device Management | Moves all components to specified device via `to()` method |
| File Validation | Validates and preprocesses input files before processing |
| Progress Tracking | Supports hooks for tracking pipeline progress |

Sources:
- [src/pyannote/audio/core/pipeline.py:134-512]()

### Pipeline Loading from Pretrained

The `Pipeline.from_pretrained()` class method loads pipeline configurations:

**Loading Process:**

```mermaid
graph TD
    FromPretrained["Pipeline.from_pretrained(checkpoint)"]
    
    ConfigDict["Dictionary
    Python dict"]
    LocalFile["Local File
    config.yaml"]
    LocalDir["Local Directory
    /path/to/pipeline/"]
    HFHub["Huggingface Hub
    pyannote/speaker-diarization-community-1"]
    
    FromPretrained --> ConfigDict
    FromPretrained --> LocalFile
    FromPretrained --> LocalDir
    FromPretrained --> HFHub
    
    HFHub --> DownloadConfig["download_from_hf_hub()"]
    DownloadConfig --> ParseYAML["Parse YAML Config"]
    ConfigDict --> ExpandSubfolders["expand_subfolders()"]
    LocalFile --> ParseYAML
    LocalDir --> ParseYAML
    ParseYAML --> ExpandSubfolders
    
    ExpandSubfolders --> CheckDeps["check_dependencies()"]
    CheckDeps --> InstantiatePipeline["Instantiate Pipeline Class"]
    InstantiatePipeline --> LoadComponents["Load Models/Calibration/PLDA"]
    LoadComponents --> SetDevice["Set Device (if specified)"]
    SetDevice --> ReturnPipeline["Return Pipeline"]
```

**Configuration Structure:**

A typical pipeline configuration file contains:

```yaml
# Pipeline class and parameters
pipeline:
  name: pyannote.audio.pipelines.SpeakerDiarization
  params:
    segmentation: $model/segmentation
    embedding: $model/embedding

# Hyperparameters
params:
  clustering: VBxClustering
  min_duration_on: 0.0
  
# Version dependencies
dependencies:
  pyannote.audio: 4.0.0
```

The `$model/` prefix in configuration files is expanded by `expand_subfolders()` to load models from the same repository.

Sources:
- [src/pyannote/audio/core/pipeline.py:135-302]()
- [src/pyannote/audio/core/pipeline.py:49-132]()

### Pipeline Execution

When a pipeline is called, it processes audio through multiple stages:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant Audio
    participant Model
    participant Inference
    participant Clustering
    
    User->>Pipeline: __call__(file)
    Pipeline->>Pipeline: Audio.validate_file()
    Pipeline->>Pipeline: setup_hook()
    
    Note over Pipeline: Stage 1: Segmentation
    Pipeline->>Inference: segmentation_inference(file)
    Inference->>Model: forward(waveform)
    Model-->>Inference: predictions
    Inference-->>Pipeline: SlidingWindowFeature
    
    Note over Pipeline: Stage 2: Embedding
    Pipeline->>Inference: embedding_inference(file)
    Inference->>Model: forward(waveform)
    Model-->>Inference: embeddings
    Inference-->>Pipeline: embeddings array
    
    Note over Pipeline: Stage 3: Clustering
    Pipeline->>Clustering: __call__(embeddings)
    Clustering-->>Pipeline: hard_clusters
    
    Note over Pipeline: Stage 4: Output
    Pipeline->>Pipeline: reconstruct_output()
    Pipeline-->>User: DiarizeOutput
```

Sources:
- [src/pyannote/audio/core/pipeline.py:410-479]()

### Component Management

Pipelines manage models and inference objects through special dictionaries:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_models` | `OrderedDict[str, Model]` | Stores model instances |
| `_inferences` | `OrderedDict[str, BaseInference]` | Stores inference wrappers |
| `_parameters` | dict | Stores hyperparameters |
| `_pipelines` | dict | Stores nested pipelines |

These are tracked via custom `__setattr__` and `__getattr__` methods to enable automatic device management.

Sources:
- [src/pyannote/audio/core/pipeline.py:303-377]()

## Device Management

Both `Pipeline` and `Model` support moving to different devices:

**Pipeline Device Management:**

```python
pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1")

# Move to CUDA
pipeline.to(torch.device("cuda"))

# Convenience method
pipeline.cuda()  # or pipeline.cuda(0) for specific GPU
```

The `Pipeline.to()` method recursively moves all components:
- All models in `_models` dictionary
- All inference objects in `_inferences` dictionary  
- All nested pipelines in `_pipelines` dictionary

**Model Device Management:**

```python
model = Model.from_pretrained("pyannote/segmentation")
model.to(torch.device("cuda"))
```

Sources:
- [src/pyannote/audio/core/pipeline.py:480-512]()
- [src/pyannote/audio/__main__.py:85-96]()
- [src/pyannote/audio/__main__.py:181-183]()

## Component Loading Pattern

The codebase uses a unified pattern for loading different component types. Helper functions in `get_model()`, `get_pipeline()`, `get_calibration()`, and `get_plda()` all follow this pattern:

**Unified Loading Pattern:**

```mermaid
graph TD
    Input["Component Specification"]
    
    IsInstance{"Already
    Instantiated?"}
    IsString{"Is String?"}
    IsDict{"Is Dict?"}
    
    Input --> IsInstance
    IsInstance -->|Yes| ReturnAsIs["Return as-is"]
    IsInstance -->|No| IsString
    
    IsString -->|Yes| FromPretrained1["Component.from_pretrained(string)"]
    IsString -->|No| IsDict
    
    IsDict -->|Yes| HasCheckpoint{"Has 'checkpoint'
    key?"}
    IsDict -->|No| Error["TypeError"]
    
    HasCheckpoint -->|Yes| FromPretrained2["Component.from_pretrained(**dict)"]
    HasCheckpoint -->|No| FromPretrained3["Component.from_pretrained(dict)"]
    
    FromPretrained1 --> Return["Return Component"]
    FromPretrained2 --> Return
    FromPretrained3 --> Return
    ReturnAsIs --> Return
```

**Example Usage:**

```python
# All these work with get_model():
model1 = get_model("pyannote/segmentation")  # String
model2 = get_model(model_instance)  # Already instantiated
model3 = get_model({  # Dict with checkpoint key
    "checkpoint": "pyannote/segmentation",
    "map_location": torch.device("cuda")
})

# Same pattern for other components:
pipeline = get_pipeline("pyannote/speaker-diarization-community-1")
calibration = get_calibration("pyannote/segmentation")
plda = get_plda("pyannote/speaker-diarization-community-1")
```

Sources:
- [src/pyannote/audio/pipelines/utils/getter.py:37-68]()
- [src/pyannote/audio/pipelines/utils/getter.py:74-137]()
- [src/pyannote/audio/pipelines/utils/getter.py:145-196]()
- [src/pyannote/audio/pipelines/utils/getter.py:201-248]()

## Dependency Checking

Both `Pipeline` and `Model` check version dependencies when loading:

**Dependency Check Process:**

```mermaid
graph TD
    LoadComponent["Load Component"]
    LoadComponent --> ExtractDeps["Extract dependencies dict"]
    ExtractDeps --> CheckEnv{"PYANNOTE_SKIP_
    DEPENDENCY_CHECK?"}
    
    CheckEnv -->|Set| SkipCheck["Skip checks
    but warn"]
    CheckEnv -->|Not set| CheckLoop["For each dependency"]
    
    CheckLoop --> GetVersion["Get installed version"]
    GetVersion --> VersionExists{"Version
    found?"}
    
    VersionExists -->|No| RaiseMissing["Raise MissingDependency"]
    VersionExists -->|Yes| ParseVersion{"Can parse
    version?"}
    
    ParseVersion -->|No| WarnInvalid["Warn but continue"]
    ParseVersion -->|Yes| CheckMajor{"Major version
    matches?"}
    
    CheckMajor -->|No| RaiseWrong["Raise WrongDependencyVersion"]
    CheckMajor -->|Yes| Continue["Continue loading"]
    
    SkipCheck --> Continue
    WarnInvalid --> Continue
```

**Environment Variable:**

Set `PYANNOTE_SKIP_DEPENDENCY_CHECK=1` to bypass dependency checks (with warnings):

```bash
export PYANNOTE_SKIP_DEPENDENCY_CHECK=1
```

Sources:
- [src/pyannote/audio/utils/dependencies.py:59-129]()
- [src/pyannote/audio/core/pipeline.py:233-235]()
- [src/pyannote/audio/core/model.py:607-609]()

## Pipeline-Model Interaction Example

Here's how a speaker diarization pipeline uses multiple models:

```python
from pyannote.audio import Pipeline

# Load pipeline (automatically loads all models)
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="hf_..."
)

# Move everything to GPU
pipeline.to(torch.device("cuda"))

# Apply pipeline (orchestrates multiple models)
output = pipeline("audio.wav")

# Pipeline internally:
# 1. Uses segmentation model to detect speech
# 2. Uses embedding model to extract speaker features
# 3. Applies clustering to group speakers
# 4. Returns diarization output
```

Sources:
- [README.md:31-56]()
- [src/pyannote/audio/core/pipeline.py:410-479]()

## CLI Integration

The CLI commands demonstrate pipeline and model usage:

| Command | Pipeline/Model Usage |
|---------|---------------------|
| `apply` | Loads pipeline via `Pipeline.from_pretrained()`, moves to device, applies to audio |
| `benchmark` | Loads pipeline, applies to protocol files, computes metrics |
| `optimize` | Loads pipeline, tunes hyperparameters using optimizer |
| `download` | Downloads pipeline and all dependencies for offline use |
| `strip` | Loads model checkpoint, removes training-only components |

Sources:
- [src/pyannote/audio/__main__.py:323-423]()
- [src/pyannote/audio/__main__.py:508-849]()
- [src/pyannote/audio/__main__.py:114-278]()
- [src/pyannote/audio/__main__.py:280-321]()
- [src/pyannote/audio/__main__.py:851-902]()

## Summary

The Model-Task Framework is the foundation of pyannote.audio's machine learning capabilities. It provides a clean separation between model architecture and task-specific data handling, allowing for flexible combinations of models and tasks. The framework handles everything from data preparation and loading to model training, evaluation, and inference.

---

# Page: Task Framework

# Task Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [notebook/example.ipynb](notebook/example.ipynb)
- [notebook/inference.ipynb](notebook/inference.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/__init__.py](src/pyannote/audio/tasks/__init__.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/data/empty.wav](tests/data/empty.wav)
- [tests/inference_test.py](tests/inference_test.py)
- [tests/tasks/test_reproducibility.py](tests/tasks/test_reproducibility.py)
- [tests/test_train.py](tests/test_train.py)

</details>



## Purpose and Scope

The Task framework defines the abstraction layer for formulating machine learning problems and managing training data in pyannote.audio. A Task combines a machine learning problem specification (e.g., speaker diarization, voice activity detection) with a dataset protocol to generate training samples, validation batches, and metrics for model training.

For information about training models using tasks, see [Training and Optimization](#8). For information about available Task implementations, see [Tasks](#5). For information about data protocols, see the pyannote.database documentation.

## Core Concepts

### The Task Abstraction

A `Task` in pyannote.audio is defined as the combination of:
- A **problem type** (classification, regression, or representation learning)
- A **dataset** (provided via pyannote.database protocol)
- **Data generation logic** for training and validation
- **Evaluation metrics** for monitoring training progress

The `Task` class extends PyTorch Lightning's `LightningDataModule`, integrating seamlessly with the Lightning training workflow.

**Task Class Hierarchy**

```mermaid
graph TB
    LightningDataModule["lightning.LightningDataModule<br/>(PyTorch Lightning)"]
    Task["Task<br/>pyannote.audio.core.task.Task"]
    SegmentationTask["SegmentationTask<br/>tasks.segmentation.mixins"]
    EmbeddingTask["SupervisedRepresentationLearningTaskMixin<br/>tasks.embedding.mixins"]
    
    SpeakerDiarization["SpeakerDiarization<br/>tasks.segmentation.speaker_diarization"]
    VAD["VoiceActivityDetection<br/>tasks.segmentation.voice_activity_detection"]
    MultiLabel["MultiLabelSegmentation<br/>tasks.segmentation.multilabel"]
    ArcFace["SupervisedRepresentationLearningWithArcFace<br/>tasks.embedding.arcface"]
    
    LightningDataModule --> Task
    Task --> SegmentationTask
    Task --> EmbeddingTask
    SegmentationTask --> SpeakerDiarization
    SegmentationTask --> VAD
    SegmentationTask --> MultiLabel
    EmbeddingTask --> ArcFace
```

Sources: [src/pyannote/audio/core/task.py:189-248](), [src/pyannote/audio/tasks/segmentation/mixins.py:45-46](), [src/pyannote/audio/tasks/embedding/mixins.py:43-44](), [src/pyannote/audio/tasks/__init__.py:1-40]()

## Problem Specifications

### Problem Types and Resolution

Every task must specify its machine learning problem characteristics through the `Specifications` dataclass:

```mermaid
graph LR
    subgraph "Problem Enumeration"
        P1["BINARY_CLASSIFICATION<br/>2 classes"]
        P2["MONO_LABEL_CLASSIFICATION<br/>Multi-class, single label"]
        P3["MULTI_LABEL_CLASSIFICATION<br/>Multi-class, multiple labels"]
        P4["REPRESENTATION<br/>Embedding learning"]
        P5["REGRESSION<br/>Continuous values"]
    end
    
    subgraph "Resolution Enumeration"
        R1["FRAME<br/>Sequence of predictions"]
        R2["CHUNK<br/>Single prediction per chunk"]
    end
    
    Specs["Specifications<br/>dataclass"] --> Problem["problem: Problem"]
    Specs --> Resolution["resolution: Resolution"]
    Specs --> Duration["duration: float"]
    Specs --> Classes["classes: List[str]"]
    Specs --> Powerset["powerset_max_classes: int"]
    
    Problem -.-> P1
    Problem -.-> P2
    Problem -.-> P3
    Problem -.-> P4
    Problem -.-> P5
    
    Resolution -.-> R1
    Resolution -.-> R2
```

Sources: [src/pyannote/audio/core/task.py:58-138]()

### Specifications Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `problem` | `Problem` | Type of ML problem (classification, regression, etc.) |
| `resolution` | `Resolution` | Whether model outputs frames (`FRAME`) or chunks (`CHUNK`) |
| `duration` | `float` | Chunk duration in seconds |
| `min_duration` | `float` | Minimum chunk duration for variable-length tasks |
| `warm_up` | `Tuple[float, float]` | Left/right warm-up duration excluded from loss computation |
| `classes` | `List[Text]` | List of class labels (for classification tasks) |
| `powerset_max_classes` | `int` | Maximum simultaneous classes for powerset encoding |
| `permutation_invariant` | `bool` | Whether classes are permutation-invariant |

Sources: [src/pyannote/audio/core/task.py:80-138]()

## Task Lifecycle

### Data Preparation and Caching

**Task Data Preparation Flow**

```mermaid
stateDiagram-v2
    [*] --> CheckCache
    
    CheckCache --> LoadCache: cache exists
    CheckCache --> PrepareData: cache missing
    
    state PrepareData {
        [*] --> IterateProtocol
        IterateProtocol --> ExtractMetadata
        ExtractMetadata --> BuildArrays
        BuildArrays --> SaveCache
        SaveCache --> [*]
    }
    
    LoadCache --> Setup
    PrepareData --> Setup
    
    state Setup {
        [*] --> LoadPreparedData
        LoadPreparedData --> TaskSpecificSetup
        TaskSpecificSetup --> CreateSpecifications
        CreateSpecifications --> [*]
    }
    
    Setup --> CreateDataLoaders
    
    state CreateDataLoaders {
        [*] --> TrainDataLoader
        [*] --> ValDataLoader
        TrainDataLoader --> [*]
        ValDataLoader --> [*]
    }
    
    CreateDataLoaders --> [*]
```

Sources: [src/pyannote/audio/core/task.py:309-519]()

The task's `prepare_data()` method generates and caches metadata from the protocol:

**Prepared Data Structure**

| Key | Type | Description |
|-----|------|-------------|
| `protocol` | `str` | Protocol name |
| `audio-path` | `ndarray` | Array of N audio file paths |
| `audio-metadata` | `ndarray` | Audio subset, scope, database info |
| `audio-annotated` | `ndarray` | Annotated duration per file |
| `annotations-regions` | `ndarray` | M annotated regions with file_id, duration, start |
| `audio-regions-ids` | `ndarray` | Start/end indices of regions per file |
| `annotations-segments` | `ndarray` | M' annotated segments with labels |
| `audio-segments-ids` | `ndarray` | Start/end indices of segments per file |
| `metadata` | `dict` | Lists of unique values for each metadata key |

Sources: [src/pyannote/audio/core/task.py:309-519]()

### Training Sample Generation

Tasks implement iterators that yield training samples. The process differs by task type:

**Segmentation Task Sample Generation**

```mermaid
flowchart TD
    Start[["train__iter__()"]] --> CreateRNG["create_rng_for_worker()"]
    CreateRNG --> CheckBalance{"balance<br/>parameter?"}
    
    CheckBalance -->|None| SingleGenerator["Single chunk generator"]
    CheckBalance -->|Set| MultiGenerator["Multiple balanced generators"]
    
    SingleGenerator --> SelectFile["Select file<br/>(proportional to annotated duration)"]
    MultiGenerator --> SelectGenerator["Select generator uniformly"]
    SelectGenerator --> SelectFile
    
    SelectFile --> SelectRegion["Select annotated region<br/>(proportional to duration)"]
    SelectRegion --> SelectChunk["Select random chunk<br/>within region"]
    SelectChunk --> PrepareChunk["prepare_chunk()<br/>Load audio + labels"]
    PrepareChunk --> YieldSample["Yield {X, y, meta}"]
    YieldSample --> SelectFile
```

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:68-181]()

**Embedding Task Sample Generation**

```mermaid
flowchart TD
    Start[["train__iter__()"]] --> CreateRNG["create_rng_for_worker()"]
    CreateRNG --> ShuffleClasses["Shuffle classes"]
    ShuffleClasses --> IterateClasses["For each class"]
    
    IterateClasses --> NumChunks["Generate num_chunks_per_class samples"]
    NumChunks --> SelectFile["Select file<br/>(proportional to class duration)"]
    SelectFile --> SelectTurn["Select speech turn<br/>(proportional to duration)"]
    SelectTurn --> RandomChunk["Extract random chunk from turn"]
    RandomChunk --> YieldSample["Yield {X, y}"]
    YieldSample --> NextChunk{"More chunks<br/>per class?"}
    
    NextChunk -->|Yes| SelectFile
    NextChunk -->|No| NextClass{"More classes?"}
    NextClass -->|Yes| IterateClasses
    NextClass -->|No| ShuffleClasses
```

Sources: [src/pyannote/audio/tasks/embedding/mixins.py:78-180]()

## Task Types

### Segmentation Tasks

Segmentation tasks output frame-level predictions using a sliding window approach. They share common functionality through `SegmentationTask` mixin:

**Key Methods in SegmentationTask**

| Method | Purpose |
|--------|---------|
| `train__iter__()` | Generate training chunks with balanced sampling |
| `train__iter__helper()` | Core iteration logic with optional domain filtering |
| `prepare_validation()` | Pre-compute validation chunks from annotated regions |
| `collate_fn()` | Batch collation with augmentation support |
| `validation_step()` | Compute validation metrics (e.g., AUROC) |

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:45-438]()

**Example: Speaker Diarization Task**

The `SpeakerDiarization` task uses powerset multi-class classification:

```mermaid
graph TD
    Init["SpeakerDiarization.__init__()"] --> Setup["setup()"]
    Setup --> EstimateSpeakers["Estimate max_speakers_per_chunk<br/>from training data"]
    EstimateSpeakers --> CreatePowerset["Create powerset classes"]
    
    CreatePowerset --> Specs["specifications:<br/>problem=MONO_LABEL_CLASSIFICATION<br/>powerset=True<br/>permutation_invariant=True"]
    
    Specs --> PrepareChunk["prepare_chunk()"]
    PrepareChunk --> LoadAudio["Load audio segment"]
    LoadAudio --> BuildTargets["Build frame-level targets<br/>with powerset encoding"]
    BuildTargets --> Output["Output: {X: audio, y: labels}"]
```

Sources: [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:58-267]()

### Embedding Tasks

Embedding tasks output chunk-level representations for metric learning:

**Batch Structure for Embedding Tasks**

- `batch_size = num_classes_per_batch × num_chunks_per_class`
- Each batch contains multiple chunks from multiple speakers
- Used with contrastive losses (e.g., ArcFace, triplet loss)

```mermaid
graph LR
    subgraph "Batch Structure"
        Class1["Speaker A<br/>(2 chunks)"]
        Class2["Speaker B<br/>(2 chunks)"]
        Class3["Speaker C<br/>(2 chunks)"]
        Class4["Speaker D<br/>(2 chunks)"]
    end
    
    Class1 --> Batch["Batch Size = 8<br/>num_classes_per_batch=4<br/>num_chunks_per_class=2"]
    Class2 --> Batch
    Class3 --> Batch
    Class4 --> Batch
    
    Batch --> Loss["ArcFace Loss<br/>Cross-entropy over classes"]
```

Sources: [src/pyannote/audio/tasks/embedding/mixins.py:43-180]()

## DataLoader Creation

Tasks create PyTorch DataLoaders for training and validation:

**DataLoader Configuration**

| Parameter | Source | Description |
|-----------|--------|-------------|
| `dataset` | `TrainDataset(task)` or `ValDataset(task)` | Wraps task iterator |
| `batch_size` | `task.batch_size` | Number of samples per batch |
| `num_workers` | `task.num_workers` | Parallel data loading processes |
| `pin_memory` | `task.pin_memory` | Pin memory for faster GPU transfer |
| `collate_fn` | `task.collate_fn` | Custom batch collation with augmentation |

```mermaid
graph TD
    Task["Task"] --> TrainDL["train_dataloader()"]
    Task --> ValDL["val_dataloader()"]
    
    TrainDL --> TrainDataset["TrainDataset<br/>IterableDataset"]
    ValDL --> ValDataset["ValDataset<br/>Dataset with __getitem__"]
    
    TrainDataset --> TrainIter["train__iter__()<br/>Infinite generator"]
    ValDataset --> ValGetItem["val__getitem__(idx)<br/>Indexed access"]
    
    TrainIter --> Collate["collate_fn()"]
    ValGetItem --> Collate
    
    Collate --> Augment["Apply augmentation<br/>(training only)"]
    Augment --> Batch["Final batch<br/>{X, y, meta}"]
```

Sources: [src/pyannote/audio/core/task.py:140-162](), [src/pyannote/audio/core/task.py:524-585]()

## Validation Metrics

Tasks define default validation metrics through `default_metric()`:

**Default Metrics by Problem Type**

| Problem | Metric |
|---------|--------|
| `BINARY_CLASSIFICATION` | `BinaryAUROC` |
| `MULTI_LABEL_CLASSIFICATION` | `MultilabelAUROC` (macro-average) |
| `MONO_LABEL_CLASSIFICATION` | `MulticlassAUROC` (macro-average) |
| `REPRESENTATION` | `EqualErrorRate`, `BinaryAUROC` |

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:51-66](), [src/pyannote/audio/tasks/embedding/mixins.py:122-128]()

## Usage Examples

### Creating and Using a Task

```python
from pyannote.database import registry, FileFinder
from pyannote.audio.tasks import VoiceActivityDetection
from pyannote.audio.models.segmentation import PyanNet
from lightning import Trainer

# Load protocol
protocol = registry.get_protocol(
    "AMI.SpeakerDiarization.MixHeadset",
    preprocessors={"audio": FileFinder()}
)

# Create task
vad = VoiceActivityDetection(
    protocol,
    duration=2.0,           # 2-second chunks
    batch_size=32,          # 32 samples per batch
    num_workers=4,          # 4 parallel workers
    cache="./cache.db"      # Cache prepared data
)

# Create model
model = PyanNet(task=vad)

# Train
trainer = Trainer(max_epochs=20)
trainer.fit(model)
```

Sources: [tests/test_train.py:72-76](), [tests/inference_test.py:26-36]()

### Task with Balanced Sampling

```python
# Balance training samples across databases and subsets
task = SpeakerDiarization(
    protocol,
    duration=10.0,
    balance=["database", "subset"],  # Uniform sampling
    max_speakers_per_chunk=3,
    max_speakers_per_frame=2,
)
```

Sources: [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:112-166]()

### Task with Custom Metric

```python
from torchmetrics import MetricCollection
from pyannote.audio.torchmetrics import DiarizationErrorRate

task = SpeakerDiarization(
    protocol,
    metric={
        "DER": DiarizationErrorRate(),
        "Confusion": SpeakerConfusionRate(),
    }
)
```

Sources: [src/pyannote/audio/core/task.py:239-241]()

## Chunk Preparation

The `prepare_chunk()` method is the core data loading primitive:

**Chunk Preparation Pipeline**

```mermaid
flowchart LR
    Input["file_id, start_time, duration"] --> GetFile["get_file(file_id)"]
    GetFile --> CropAudio["audio.crop(file, segment)"]
    CropAudio --> LoadLabels["Load annotations for segment"]
    LoadLabels --> ToFrameLabels["Convert to frame-level labels"]
    ToFrameLabels --> Output["{'X': waveform, 'y': labels, 'meta': metadata}"]
```

The method:
1. Retrieves file metadata from `prepared_data`
2. Crops audio using `Audio.crop()` (see [Audio Processing and I/O](#3.3))
3. Loads relevant annotations for the time segment
4. Converts annotations to frame-level targets
5. Returns dictionary with audio, labels, and metadata

Sources: [src/pyannote/audio/core/task.py:587-712]()

## Worker-Specific Randomness

To ensure reproducible yet diverse data across multiple workers:

```python
def create_rng_for_worker(model) -> random.Random:
    """Create worker-specific random number generator"""
    worker_info = torch.utils.data.get_worker_info()
    if worker_info is None:
        seed = 0  # Single-worker mode
    else:
        seed = worker_info.id
    return random.Random(model.current_epoch * 1000 + seed)
```

This ensures:
- Each worker has independent randomness within an epoch
- Randomness changes across epochs (via `current_epoch`)
- Reproducibility when re-running with same seed

Sources: [src/pyannote/audio/utils/random.py]() (referenced in [src/pyannote/audio/tasks/segmentation/mixins.py:156](), [src/pyannote/audio/tasks/embedding/mixins.py:142]())

## Key Implementation Details

### Prepared Data Storage Format

Tasks use numpy structured arrays for efficient storage and access:

```python
# Example: annotations-segments array
dtype = [
    ('file_id', 'i'),           # File index
    ('start', 'f'),             # Segment start time
    ('end', 'f'),               # Segment end time  
    ('file_label_idx', 'i'),    # Label index in file scope
    ('database_label_idx', 'i'), # Label index in database scope
    ('global_label_idx', 'i'),   # Label index in global scope
]
annotations_segments = np.array(segments, dtype=dtype)
```

Sources: [src/pyannote/audio/core/task.py:400-519]()

### Augmentation Integration

Tasks support `torch_audiomentations` for data augmentation:

```python
def collate_fn(self, batch, stage="train"):
    """Collate with augmentation"""
    # Stack audio and labels
    collated_X = self.collate_X(batch)
    collated_y = self.collate_y(batch)
    
    # Apply augmentation (training only)
    self.augmentation.train(mode=(stage == "train"))
    augmented = self.augmentation(
        samples=collated_X,
        sample_rate=self.model.hparams.sample_rate,
        targets=collated_y.unsqueeze(1),
    )
    
    return {
        "X": augmented.samples,
        "y": augmented.targets.squeeze(1),
        "meta": collated_meta,
    }
```

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:202-243]()

---

# Page: Audio Processing and I/O

# Audio Processing and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)

</details>



## Purpose and Scope

This document describes the audio processing and I/O system in pyannote.audio, centered around the `Audio` class defined in [src/pyannote/audio/core/io.py](). This system handles reading audio from various sources, resampling to target sample rates, channel manipulation (mono/stereo conversion), and extracting temporal segments from audio files. The Audio class serves as the primary interface between raw audio data and the neural network models.

For information about how models process audio chunks during training, see [Task Framework](#3.2). For information about how trained models are applied to audio using sliding windows, see [Inference System](#3.4).

## Architecture Overview

The audio I/O system is built on two key external libraries: **torchcodec** for audio decoding and **torchaudio** for resampling. This replaced the previous torchaudio-based decoding in version 4.0 to improve performance and reliability.

```mermaid
graph TB
    subgraph "Input Sources"
        FilePath["File Path<br/>(str or Path)"]
        IOStream["IO Stream<br/>(IOBase)"]
        InMemory["In-Memory Audio<br/>{'waveform': Tensor, 'sample_rate': int}"]
        FileDict["File Dictionary<br/>{'audio': path, 'channel': int}"]
    end
    
    subgraph "Audio Class Interface"
        Validate["Audio.validate_file()<br/>Normalizes input format"]
        Decoder["AudioDecoder<br/>(torchcodec)"]
        Metadata["get_audio_metadata()<br/>Caches file info"]
    end
    
    subgraph "Processing Pipeline"
        Decode["Decode Audio<br/>torchcodec.AudioDecoder"]
        Downmix["Audio.downmix_and_resample()<br/>Channel selection/averaging"]
        Resample["Resampling<br/>torchaudio.functional.resample"]
    end
    
    subgraph "Output"
        Waveform["(channel, time)<br/>torch.Tensor"]
        SampleRate["sample_rate: int"]
    end
    
    FilePath --> Validate
    IOStream --> Validate
    InMemory --> Validate
    FileDict --> Validate
    
    Validate --> Metadata
    Validate --> Decoder
    
    Decoder --> Decode
    InMemory --> Downmix
    Decode --> Downmix
    
    Downmix --> Resample
    Resample --> Waveform
    Resample --> SampleRate
```

**Sources:** [src/pyannote/audio/core/io.py:1-456]()

## AudioFile Type System

The `Audio` class accepts multiple input formats through the `AudioFile` type, providing flexibility for different use cases.

```mermaid
graph LR
    AudioFile["AudioFile<br/>(Union Type)"]
    
    AudioFile --> PathLike["str | Path<br/>'audio.wav'<br/>Path('audio.wav')"]
    AudioFile --> Stream["IOBase<br/>open('audio.wav', 'rb')"]
    AudioFile --> MappingAudio["Mapping with 'audio' key<br/>{'audio': 'file.wav', 'channel': 0}"]
    AudioFile --> MappingWaveform["Mapping with 'waveform' key<br/>{'waveform': Tensor, 'sample_rate': 16000}"]
    
    PathLike --> Validated["Audio.validate_file()<br/>Returns normalized Mapping"]
    Stream --> Validated
    MappingAudio --> Validated
    MappingWaveform --> Validated
    
    Validated --> AudioDict["Standardized Format:<br/>{'audio': path/stream, 'uri': str}<br/>or<br/>{'waveform': Tensor, 'sample_rate': int, 'uri': str}"]
```

**Key Features:**
- **Path-based**: Simple string or `Path` object pointing to an audio file
- **Stream-based**: `IOBase` objects with `read()` and `seek()` support for streaming
- **Pre-loaded**: In-memory waveforms as `(channel, time)` tensors with sample rate
- **Dictionary**: Mapping format allowing optional channel selection via `"channel"` key

**Sources:** [src/pyannote/audio/core/io.py:55-68](), [src/pyannote/audio/core/io.py:139-201]()

## The Audio Class

### Initialization

```python
Audio(sample_rate: int = None, mono: {'random', 'downmix'} = None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `sample_rate` | `int` | Target sampling rate. If `None`, uses native sampling rate. |
| `mono` | `str` | Mono conversion strategy: `'random'` selects one channel randomly, `'downmix'` averages all channels. If `None`, preserves multi-channel audio. |

**Sources:** [src/pyannote/audio/core/io.py:95-207]()

### Core Methods

#### Loading Complete Audio Files

```python
waveform, sample_rate = audio(file: AudioFile) -> Tuple[Tensor, int]
```

Loads entire audio file and applies resampling/downmixing as configured.

**Returns:**
- `waveform`: `(channel, time)` shaped `torch.Tensor`
- `sample_rate`: `int` - Actual sample rate after resampling

**Sources:** [src/pyannote/audio/core/io.py:291-329]()

#### Cropping Temporal Segments

```python
waveform, sample_rate = audio.crop(
    file: AudioFile,
    segment: Segment,
    mode: {'raise', 'pad'} = 'raise'
) -> Tuple[Tensor, int]
```

Efficiently extracts a temporal segment without loading the entire file. This is significantly faster than loading the full audio and then cropping.

| Parameter | Type | Description |
|-----------|------|-------------|
| `file` | `AudioFile` | Audio source |
| `segment` | `Segment` | Temporal segment with `start` and `end` in seconds |
| `mode` | `str` | `'raise'` throws error for out-of-bounds segments; `'pad'` zero-pads |

**Sources:** [src/pyannote/audio/core/io.py:331-455]()

#### Duration and Sample Counting

```python
duration = audio.get_duration(file: AudioFile) -> float
num_samples = audio.get_num_samples(duration: float, sample_rate: int = None) -> int
```

- `get_duration()`: Returns file duration in seconds
- `get_num_samples()`: Deterministically converts duration to sample count

**Sources:** [src/pyannote/audio/core/io.py:252-289]()

## Audio Decoding Pipeline

The decoding pipeline differs based on whether torchcodec needs to decode the audio or if it's already in memory.

```mermaid
graph TB
    Input["AudioFile Input"]
    
    Input --> CheckType{Input Type?}
    
    CheckType -->|"'waveform' in file"| InMemory["In-Memory Path<br/>Extract waveform & sample_rate"]
    CheckType -->|"'audio' in file"| FileBased["File-Based Path<br/>Use torchcodec"]
    
    InMemory --> SelectChannel["Channel Selection<br/>if channel param provided"]
    
    FileBased --> CreateDecoder["AudioDecoder(file['audio'])<br/>torchcodec.decoders.AudioDecoder"]
    
    CreateDecoder --> DecodeType{Operation?}
    
    DecodeType -->|"Full File"| GetAll["decoder.get_all_samples()<br/>Returns AudioSamples"]
    DecodeType -->|"Segment"| GetRange["decoder.get_samples_played_in_range(start, end)<br/>Returns AudioSamples"]
    
    GetAll --> ExtractData["samples.data → Tensor<br/>samples.sample_rate → int"]
    GetRange --> ExtractData
    
    ExtractData --> SelectChannel
    
    SelectChannel --> Downmix{Need Downmix?}
    
    Downmix -->|"mono='random'"| RandomChannel["Select random channel<br/>waveform[channel:channel+1]"]
    Downmix -->|"mono='downmix'"| AverageChannels["Average all channels<br/>waveform.mean(dim=0, keepdim=True)"]
    Downmix -->|"None or single channel"| NoDownmix["Keep as-is"]
    
    RandomChannel --> CheckResample
    AverageChannels --> CheckResample
    NoDownmix --> CheckResample
    
    CheckResample{Resample<br/>Needed?}
    
    CheckResample -->|"target_sr ≠ current_sr"| Resample["torchaudio.functional.resample<br/>(waveform, current_sr, target_sr)"]
    CheckResample -->|"No"| Output
    
    Resample --> Output["(channel, time) Tensor<br/>+ sample_rate: int"]
```

**Sources:** [src/pyannote/audio/core/io.py:208-251](), [src/pyannote/audio/core/io.py:291-329](), [src/pyannote/audio/core/io.py:331-455]()

## Channel Handling

The `Audio` class provides three channel handling modes:

| Mode | Configuration | Behavior |
|------|--------------|----------|
| **Preserve Multi-channel** | `Audio(mono=None)` | Keeps all channels unchanged |
| **Random Selection** | `Audio(mono='random')` | Randomly selects one channel per file |
| **Downmix** | `Audio(mono='downmix')` | Averages all channels to mono |
| **Explicit Selection** | `file={'audio': path, 'channel': 0}` | Uses specified zero-indexed channel |

**Implementation Details:**

The `downmix_and_resample()` method handles both channel manipulation and resampling:

```mermaid
graph LR
    Input["Input Waveform<br/>(num_channels, time)"]
    
    Input --> ExplicitChannel{channel<br/>parameter?}
    
    ExplicitChannel -->|"Yes"| SelectOne["waveform[channel:channel+1]"]
    ExplicitChannel -->|"No"| CheckMono{mono<br/>setting?}
    
    SelectOne --> CheckSampleRate
    
    CheckMono -->|"'random'"| RandomSelect["Select random channel<br/>waveform[random_idx:random_idx+1]"]
    CheckMono -->|"'downmix'"| Average["waveform.mean(dim=0, keepdim=True)"]
    CheckMono -->|"None"| KeepAll["Keep all channels"]
    
    RandomSelect --> CheckSampleRate
    Average --> CheckSampleRate
    KeepAll --> CheckSampleRate
    
    CheckSampleRate{Resample?}
    
    CheckSampleRate -->|"Yes"| Resample["torchaudio.functional.resample"]
    CheckSampleRate -->|"No"| Output
    
    Resample --> Output["Processed Waveform<br/>(channel, time)"]
```

**Sources:** [src/pyannote/audio/core/io.py:208-250]()

## Metadata and Caching

The `get_audio_metadata()` function extracts metadata from audio files using torchcodec's `AudioStreamMetadata`. This is particularly useful for caching file information to speed up repeated access during training.

```mermaid
graph TB
    File["Audio File"]
    
    File --> Decoder["AudioDecoder(file['audio'])"]
    Decoder --> Metadata["decoder.metadata<br/>AudioStreamMetadata"]
    
    Metadata --> Info["Metadata Fields:<br/>• sample_rate<br/>• duration_seconds_from_header<br/>• num_channels<br/>• codec"]
    
    Info --> Rewind{Is IOBase?}
    Rewind -->|"Yes"| Seek["file['audio'].seek(0)<br/>Rewind stream"]
    Rewind -->|"No"| Return
    Seek --> Return["Return Metadata"]
```

**Use Cases:**
- Protocol preprocessors cache metadata during data preparation
- Speeds up duration calculations during training
- Avoids redundant file opening for metadata queries

**Sources:** [src/pyannote/audio/core/io.py:70-92](), [src/pyannote/audio/core/task.py:309-334]()

## Integration with Models and Tasks

The `Audio` class is typically instantiated by models and accessed by tasks for processing training and validation data.

```mermaid
graph TB
    subgraph "Model Layer"
        Model["Model Instance"]
        ModelAudio["model.audio<br/>Audio(sample_rate=model.hparams.sample_rate)"]
        Model --> ModelAudio
    end
    
    subgraph "Task Layer"
        Task["Task Instance<br/>(e.g., SpeakerDiarization)"]
        PrepareChunk["prepare_chunk(file_id, start_time, duration)"]
        Task --> PrepareChunk
    end
    
    subgraph "Audio Operations"
        GetFile["get_file(file_id)<br/>Returns {'audio': path}"]
        Crop["self.model.audio.crop(file, chunk)"]
        
        PrepareChunk --> GetFile
        GetFile --> Crop
    end
    
    ModelAudio --> Crop
    
    Crop --> Waveform["sample['X'] = waveform<br/>(channel, time) Tensor"]
    
    subgraph "Training/Inference"
        Batch["Collated Batch<br/>batch['X']"]
        Forward["model(batch['X'])"]
        
        Waveform --> Batch
        Batch --> Forward
    end
```

**Typical Usage Pattern in Tasks:**

1. **Initialization**: Model creates `Audio` instance with target sample rate
2. **Data Preparation**: Task retrieves file metadata and audio paths
3. **Chunk Generation**: Task calls `model.audio.crop()` to extract segments
4. **Collation**: Multiple chunks batched together
5. **Model Forward**: Batched waveforms processed by neural network

**Sources:** [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:270-354](), [src/pyannote/audio/tasks/segmentation/mixins.py:48-49]()

## Cropping Implementation Details

The `crop()` method uses different strategies based on whether audio is in-memory or file-based, optimizing for performance in each case.

### In-Memory Cropping

```mermaid
graph TD
    InMemory["In-Memory Waveform<br/>{'waveform': Tensor, 'sample_rate': sr}"]
    
    InMemory --> CalcIndices["Calculate sample indices:<br/>start_sample = round(segment.start * sample_rate)<br/>end_sample = round(segment.end * sample_rate)"]
    
    CalcIndices --> CheckBounds{Bounds Check}
    
    CheckBounds -->|"start_sample < 0"| CheckMode1{mode?}
    CheckMode1 -->|"'raise'"| Error1["Raise ValueError"]
    CheckMode1 -->|"'pad'"| PadStart["pad_start = -start_sample<br/>start_sample = 0"]
    
    CheckBounds -->|"end_sample > num_samples"| CheckMode2{mode?}
    CheckMode2 -->|"'raise'"| Error2["Raise ValueError"]
    CheckMode2 -->|"'pad'"| PadEnd["pad_end = end_sample - num_samples<br/>end_sample = num_samples"]
    
    CheckBounds -->|"In bounds"| NoPad["pad_start = 0<br/>pad_end = 0"]
    
    PadStart --> Slice
    PadEnd --> Slice
    NoPad --> Slice
    
    Slice["data = waveform[:, start_sample:end_sample]"]
    Slice --> ApplyPad["F.pad(data, (pad_start, pad_end))"]
    
    ApplyPad --> DownmixResample["downmix_and_resample()"]
```

### File-Based Cropping

```mermaid
graph TD
    FileBased["File-Based Audio<br/>{'audio': path}"]
    
    FileBased --> CreateDecoder["decoder = AudioDecoder(file['audio'])"]
    CreateDecoder --> GetMetadata["metadata = decoder.metadata"]
    
    GetMetadata --> CalcPadding["Calculate padding:<br/>pad_start = max(0, -start * sample_rate)<br/>pad_end = max(0, (end - duration) * sample_rate)"]
    
    CalcPadding --> ClipTimes["Clip times to valid range:<br/>start = max(0.0, segment.start)<br/>end = min(duration, segment.end)"]
    
    ClipTimes --> GetSamples["samples = decoder.get_samples_played_in_range(start, end)"]
    
    GetSamples --> ExtractData["data = samples.data<br/>sample_rate = samples.sample_rate"]
    
    ExtractData --> CheckNumSamples{Sample count<br/>correct?}
    
    CheckNumSamples -->|"±1 sample tolerance"| AdjustPad["Adjust pad_end by ±1"]
    CheckNumSamples -->|"Larger difference"| RaiseError["Raise ValueError"]
    
    AdjustPad --> ApplyPad["F.pad(data, (pad_start, pad_end))"]
    RaiseError --> Stop["Stop"]
    
    ApplyPad --> DownmixResample["downmix_and_resample()"]
```

**Key Implementation Details:**
- **Precision**: Uses `Audio.PRECISION = 0.001` for floating-point comparisons
- **Tolerance**: Allows ±1 sample difference due to rounding
- **Stream Handling**: Rewinds `IOBase` streams after reading via `seek(0)`
- **Padding**: Uses `torch.nn.functional.pad` for zero-padding out-of-bounds regions

**Sources:** [src/pyannote/audio/core/io.py:331-455]()

## Sample Rate Handling

Sample rate conversion is handled deterministically to ensure reproducibility across training and inference.

```mermaid
graph LR
    subgraph "Sample Rate Configuration"
        ModelConfig["Model Configuration<br/>model.hparams.sample_rate"]
        AudioInit["Audio(sample_rate=...)<br/>Target sample rate"]
    end
    
    subgraph "Audio Loading"
        Native["Native Sample Rate<br/>From file or metadata"]
        Check{Target SR<br/>configured?}
    end
    
    subgraph "Resampling Decision"
        Compare{Native ≠ Target?}
        Resample["torchaudio.functional.resample<br/>(waveform, native_sr, target_sr)"]
        NoResample["Use native sample rate"]
    end
    
    ModelConfig --> AudioInit
    AudioInit --> Check
    
    Check -->|"Yes"| Compare
    Check -->|"No"| NoResample
    
    Native --> Compare
    
    Compare -->|"Yes"| Resample
    Compare -->|"No"| NoResample
    
    Resample --> Output["Resampled Waveform<br/>at target_sr"]
    NoResample --> Output
```

**Deterministic Sample Counting:**

The `get_num_samples()` method ensures consistent sample counts across training and inference:

```python
num_samples = round(duration * sample_rate)
```

This is critical for maintaining alignment between:
- Audio chunks and model receptive fields
- Frame-level targets and model outputs
- Temporal segments during aggregation

**Sources:** [src/pyannote/audio/core/io.py:277-289](), [src/pyannote/audio/core/io.py:244-250]()

## Power Normalization Utility

The `Audio` class provides a static method for power normalization, useful for preprocessing:

```python
normalized_waveform = Audio.power_normalize(waveform)
```

This normalizes waveforms by their RMS power:
- Computes RMS: `rms = sqrt(mean(waveform^2))`
- Divides by RMS: `normalized = waveform / (rms + 1e-8)`
- Prevents division by zero with small epsilon

**Sources:** [src/pyannote/audio/core/io.py:122-136]()

## Usage Examples in Training

### Segmentation Task Chunk Preparation

Tasks like `SpeakerDiarization` use the `Audio` interface to prepare training chunks:

```mermaid
graph TB
    TaskIter["task.train__iter__()"]
    
    TaskIter --> SelectFile["Select file_id based on<br/>annotated duration distribution"]
    SelectFile --> SelectRegion["Select annotated region<br/>within file"]
    SelectRegion --> RandomStart["Select random start_time<br/>within region"]
    
    RandomStart --> PrepareChunk["prepare_chunk(file_id, start_time, duration)"]
    
    PrepareChunk --> GetFile["file = get_file(file_id)<br/>Returns {'audio': path}"]
    GetFile --> CreateSegment["chunk = Segment(start_time, start_time + duration)"]
    
    CreateSegment --> CropAudio["sample['X'], _ = self.model.audio.crop(file, chunk)"]
    
    CropAudio --> Targets["Compute frame-level targets<br/>sample['y']"]
    Targets --> Metadata["Add metadata<br/>sample['meta']"]
    
    Metadata --> Yield["yield sample"]
```

**Sources:** [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:270-354](), [src/pyannote/audio/tasks/segmentation/mixins.py:68-181]()

### Embedding Task Chunk Generation

Embedding tasks extract chunks from speaker-specific speech turns:

```mermaid
graph TB
    EmbedTask["Embedding Task<br/>train__iter__()"]
    
    EmbedTask --> SelectClass["Select speaker class<br/>from specifications.classes"]
    SelectClass --> SelectFile["Select file for speaker<br/>(proportional to duration)"]
    
    SelectFile --> SelectTurn["Select speech turn<br/>(proportional to duration)"]
    
    SelectTurn --> CheckDuration{turn.duration<br/>≥ batch_duration?}
    
    CheckDuration -->|"No"| CropAndPad["Crop entire turn<br/>+ F.pad to batch_duration"]
    CheckDuration -->|"Yes"| RandomChunk["Select random chunk<br/>of batch_duration"]
    
    CropAndPad --> AudioCrop1["self.model.audio.crop(file, turn)"]
    RandomChunk --> AudioCrop2["self.model.audio.crop(file, chunk)"]
    
    AudioCrop1 --> YieldX["yield {'X': waveform, 'y': class_idx}"]
    AudioCrop2 --> YieldX
```

**Sources:** [src/pyannote/audio/tasks/embedding/mixins.py:130-205]()

## Error Handling and Edge Cases

The audio I/O system handles several edge cases and potential errors:

| Scenario | Behavior | Configuration |
|----------|----------|---------------|
| **Out-of-bounds crop (start < 0)** | Raise `ValueError` or zero-pad | `mode='raise'` or `mode='pad'` |
| **Out-of-bounds crop (end > duration)** | Raise `ValueError` or zero-pad | `mode='raise'` or `mode='pad'` |
| **File not found** | Raise `ValueError` | During validation |
| **Invalid waveform shape** | Raise `ValueError` | Must be `(channel, time)` |
| **Missing sample_rate for waveform** | Raise `ValueError` | Required with `'waveform'` key |
| **±1 sample count mismatch** | Automatically adjust padding | Tolerance for rounding |
| **Larger sample count mismatch** | Raise `ValueError` | Indicates decoding issue |
| **IOBase stream** | Automatically rewind to start | `file['audio'].seek(0)` |

**Sources:** [src/pyannote/audio/core/io.py:139-201](), [src/pyannote/audio/core/io.py:331-455]()

## Dependency on External Libraries

### torchcodec (Audio Decoding)

Introduced in version 4.0, torchcodec replaced torchaudio for audio decoding. It provides:
- `AudioDecoder`: Main decoder class
- `AudioSamples`: Container for decoded audio data
- `AudioStreamMetadata`: Metadata extraction
- Requires **ffmpeg** to be installed on the system

### torchaudio (Resampling)

Used exclusively for resampling operations:
- `torchaudio.functional.resample(waveform, orig_freq, new_freq)`
- Provides high-quality resampling algorithms
- Handles sample rate conversion reliably

**Breaking Change History:**
- Version 4.0.0: Removed `sox` and `soundfile` backend support
- Version 4.0.0: Switched from `torchaudio` to `torchcodec` for decoding
- Version 3.0.0: Removed multi-channel auto-downmixing (now explicit via `mono` parameter)

**Sources:** [CHANGELOG.md:95-96](), [CHANGELOG.md:311-315](), [README.md:26]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [notebook/example.ipynb](notebook/example.ipynb)
- [notebook/inference.ipynb](notebook/inference.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/__init__.py](src/pyannote/audio/tasks/__init__.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/data/empty.wav](tests/data/empty.wav)
- [tests/inference_test.py](tests/inference_test.py)
- [tests/tasks/test_reproducibility.py](tests/tasks/test_reproducibility.py)
- [tests/test_train.py](tests/test_train.py)

</details>



The Inference System in pyannote.audio provides the core functionality for applying trained models to audio files. It handles the complexities of running neural network models on audio data, including batched processing, sliding window inference, and result aggregation. This system serves as the bridge between trained models and their application in tasks such as speaker diarization, voice activity detection, and speaker verification.

For information about the underlying models, see [Model-Task Framework](#2.1).
For information about audio processing, see [Audio Processing Core](#2.2).

## Core Components

The inference system is built around the `Inference` class, which encapsulates the logic for applying a model to audio data.

```mermaid
classDiagram
    class BaseInference {
        <<Abstract>>
    }
    
    class Inference {
        +model: Model
        +window: str
        +duration: float
        +step: float
        +pre_aggregation_hook: Callable
        +skip_aggregation: bool
        +skip_conversion: bool
        +batch_size: int
        +device: torch.device
        +warm_up: Tuple[float, float]
        +conversion: nn.Module
        +infer(chunks): np.ndarray
        +slide(waveform, sample_rate, hook): SlidingWindowFeature
        +__call__(file, hook): SlidingWindowFeature
        +crop(file, chunk, duration, hook): SlidingWindowFeature
        +aggregate(scores, frames, warm_up): SlidingWindowFeature
        +trim(scores, warm_up): SlidingWindowFeature
        +to(device): Inference
    }
    
    BaseInference <|-- Inference
```

Sources: [pyannote/audio/core/inference.py:43-691]()

## Inference Parameters and Initialization

The `Inference` class takes several parameters that control how models are applied to audio:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `Model` | The pretrained model to use for inference |
| `window` | `str` | "sliding" (default) or "whole" mode |  
| `duration` | `float` | Duration of each chunk in seconds |
| `step` | `float` | Step between consecutive chunks |
| `pre_aggregation_hook` | `Callable` | Function applied to model output before aggregation |
| `skip_aggregation` | `bool` | Whether to skip aggregation in sliding mode |
| `skip_conversion` | `bool` | Whether to skip powerset to multi-label conversion |
| `batch_size` | `int` | Number of chunks processed at once (default: 32) |
| `device` | `torch.device` | Device used for inference |

```mermaid
flowchart TD
    A["Initialize Inference"] --> B["Load Model"]
    B --> C["Set Inference Parameters"]
    C --> D["Setup Conversion Layers"]
    D --> E["Inference Ready for Use"]
    
    subgraph "Initialization Steps"
        B
        C
        D
    end
```

Sources: [pyannote/audio/core/inference.py:83-196]()

## Inference Modes

### Sliding Window Inference

In sliding window mode, the model processes the audio in overlapping chunks, and the results are aggregated:

```mermaid
sequenceDiagram
    participant AF as "Audio File"
    participant I as "Inference"
    participant M as "Model"
    
    AF->>I: __call__(file, hook)
    I->>I: Get waveform from file
    I->>I: slide(waveform, sample_rate, hook)
    loop For each batch of chunks
        I->>M: infer(batch)
        M-->>I: batch_outputs
        I->>I: Store outputs
        alt If hook provided
            I->>Hook: Call hook with progress
        end
    end
    I->>I: Aggregate chunk outputs
    I-->>AF: Return SlidingWindowFeature
```

Sources: [pyannote/audio/core/inference.py:232-388](), [pyannote/audio/core/inference.py:390-430]()

### Whole File Inference

In whole file mode, the entire audio is processed at once:

```mermaid
sequenceDiagram
    participant AF as "Audio File"
    participant I as "Inference"
    participant M as "Model"
    
    AF->>I: __call__(file, hook)
    I->>I: Get waveform from file
    I->>M: infer(waveform[None])
    M-->>I: outputs
    I->>I: Process outputs
    I-->>AF: Return processed outputs
```

Sources: [pyannote/audio/core/inference.py:390-430]()

## Key Technical Details

### Batch Processing

The inference system processes audio chunks in batches to improve efficiency, especially on GPUs:

```python
# From infer method
with torch.inference_mode():
    try:
        outputs = self.model(chunks.to(self.device))
    except RuntimeError as exception:
        if is_oom_error(exception):
            raise MemoryError(
                f"batch_size ({self.batch_size: d}) is probably too large. "
                f"Try with a smaller value until memory error disappears."
            )
        else:
            raise exception
```

Sources: [pyannote/audio/core/inference.py:197-231]()

### Overlap-Add Aggregation

When using sliding window inference, the outputs from overlapping chunks are combined using an overlap-add approach:

```mermaid
flowchart LR
    A["Chunk Outputs\n(num_chunks, num_frames_per_chunk, dimension)"] --> B["Overlap-Add Aggregation"]
    B --> C["Hamming Window\n(optional)"]
    C --> D["Warm-up Handling"]
    D --> E["Aggregated Output\n(num_frames, dimension)"]
```

The `aggregate` method handles this process, taking into account:
- Overlap between consecutive chunks
- Optional hamming windowing for smooth transitions
- Special handling of warm-up regions

Sources: [pyannote/audio/core/inference.py:522-644]()

### Warm-up Handling

The inference system supports the concept of "warm-up" regions at the beginning and end of each chunk. These regions are processed but may not be used in the final output since the model might be less accurate at the chunk boundaries:

```mermaid
flowchart TD
    A["Audio Chunk"] --> B["Left Warm-up\nRegion"]
    A --> C["Central\nRegion"]
    A --> D["Right Warm-up\nRegion"]
    B --> E["Discarded or\nDownweighted"]
    C --> F["Used for Final Output"]
    D --> E
```

The `trim` method can be used to remove these warm-up regions from the outputs.

Sources: [pyannote/audio/core/inference.py:646-691]()

## Integration with Pipelines

Pipelines in pyannote.audio use the inference system to apply models to audio files. The `Pipeline` class maintains a dictionary of inference objects:

```mermaid
classDiagram
    class Pipeline {
        +_models: Dict[str, Model]
        +_inferences: Dict[str, BaseInference]
        +to(device): Pipeline
        +setup_hook(file, hook): Callable
        +apply(file): Any
    }
    
    class SpeakerDiarization {
        +_segmentation: Inference
        +get_segmentations(file, hook): SlidingWindowFeature
        +get_embeddings(file, binary_segmentations, hook): np.ndarray
        +apply(file, num_speakers, hook): Annotation
    }
    
    class VoiceActivityDetection {
        +_segmentation: Inference
        +apply(file, hook): Annotation
    }
    
    Pipeline <|-- SpeakerDiarization
    Pipeline <|-- VoiceActivityDetection
```

Sources: [pyannote/audio/core/pipeline.py:50-349](), [pyannote/audio/pipelines/speaker_diarization.py:58-646](), [pyannote/audio/pipelines/voice_activity_detection.py:81-227]()

### Example: Speaker Diarization Pipeline

The `SpeakerDiarization` pipeline uses the inference system in multiple steps:

1. Apply a segmentation model to identify potential speaker activity
2. Extract speaker embeddings for each segment
3. Cluster embeddings to identify unique speakers

```mermaid
flowchart TD
    A["Audio File"] --> B["Inference\n(Segmentation)"]
    B --> C["Binarize\nSegmentations"]
    C --> D["Count Speakers"]
    C --> E["Inference\n(Embedding)"]
    E --> F["Clustering"]
    F --> G["Reconstruct\nDiarization"]
    G --> H["Final Annotation"]
```

Sources: [pyannote/audio/pipelines/speaker_diarization.py:427-646]()

### Example: Voice Activity Detection Pipeline

The `VoiceActivityDetection` pipeline uses the inference system more directly:

1. Apply a segmentation model to identify speech regions
2. Binarize the output to get speech/non-speech decisions
3. Post-process to remove short segments and fill gaps

Sources: [pyannote/audio/pipelines/voice_activity_detection.py:175-227]()

## Practical Usage

### Direct Usage

The inference system can be used directly to apply a model to an audio file:

```python
from pyannote.audio import Inference, Model

# Load a pretrained model
model = Model.from_pretrained("pyannote/segmentation")

# Create an inference object
inference = Inference(
    model, 
    window="sliding", 
    duration=5.0, 
    step=0.5,
    batch_size=32
)

# Apply the model to an audio file
outputs = inference("audio.wav")
```

### Through Pipelines

More commonly, the inference system is used indirectly through pipelines:

```python
from pyannote.audio.pipelines import SpeakerDiarization

# Create a pipeline
pipeline = SpeakerDiarization.from_pretrained("pyannote/speaker-diarization")

# Apply the pipeline to an audio file
diarization = pipeline("audio.wav")
```

## Advanced Features

### Progress Tracking with Hooks

The inference system supports callback hooks for progress tracking and debugging:

```python
def hook(completed, total):
    print(f"Progress: {completed}/{total} chunks processed")

outputs = inference("audio.wav", hook=hook)
```

The `slide` method will call this hook after each batch is processed, providing information about the progress.

Sources: [pyannote/audio/core/inference.py:232-388]()

### Device Management

The inference system handles movement between devices (CPU/GPU):

```python
# Move inference to GPU
inference = inference.to(torch.device("cuda"))

# Pipeline automatically handles devices for its inference objects
pipeline = pipeline.to(torch.device("cuda"))
```

Sources: [pyannote/audio/core/inference.py:184-196](), [pyannote/audio/core/pipeline.py:329-349]()

## Technical Considerations

- **Memory Usage**: Processing large audio files with small step sizes can require significant memory. The `batch_size` parameter can be adjusted to manage memory usage.
- **Performance**: GPU processing can significantly improve performance, especially for batch processing.
- **Model Compatibility**: The inference system is designed for models trained using pyannote.audio's training framework. Custom models may need to follow specific interface requirements.

Sources: [pyannote/audio/core/inference.py:83-196](), [pyannote/audio/core/inference.py:197-231]()

---

# Page: Speaker Diarization Pipeline

# Speaker Diarization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/pyannote/audio/pipelines/pyannoteai/__init__.py](src/pyannote/audio/pipelines/pyannoteai/__init__.py)
- [src/pyannote/audio/pipelines/pyannoteai/local.py](src/pyannote/audio/pipelines/pyannoteai/local.py)
- [src/pyannote/audio/pipelines/pyannoteai/sdk.py](src/pyannote/audio/pipelines/pyannoteai/sdk.py)
- [src/pyannote/audio/pipelines/speaker_diarization.py](src/pyannote/audio/pipelines/speaker_diarization.py)
- [tests/io_test.py](tests/io_test.py)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the speaker diarization pipeline system in `pyannote.audio`. Speaker diarization is the task of determining "who spoke when" in an audio recording. The pipeline orchestrates multiple models and algorithms to produce a timeline of speaker turns.

For information about:
- Detailed pipeline workflow and internal processing stages, see [Pipeline Overview and Workflow](#4.1)
- Clustering algorithm implementations and configuration, see [Clustering Algorithms](#4.2)
- Segmentation and embedding model architectures, see [Segmentation and Embedding Models](#4.3)
- Integration with premium pyannoteAI services, see [pyannoteAI Integration](#4.4)

## Core Components

The speaker diarization system consists of two primary classes:

### SpeakerDiarization Pipeline

The `SpeakerDiarization` class [src/pyannote/audio/pipelines/speaker_diarization.py:127]() is the main pipeline implementation that inherits from both `SpeakerDiarizationMixin` and `Pipeline`. It orchestrates the complete diarization workflow from audio input to annotated output.

### DiarizeOutput Data Structure

The `DiarizeOutput` dataclass [src/pyannote/audio/pipelines/speaker_diarization.py:63-76]() encapsulates the pipeline output:

| Field | Type | Description |
|-------|------|-------------|
| `speaker_diarization` | `Annotation` | Regular speaker diarization with overlapping speech |
| `exclusive_speaker_diarization` | `Annotation` | Simplified diarization without overlaps (for transcription alignment) |
| `speaker_embeddings` | `np.ndarray \| None` | Speaker embeddings as `(num_speakers, dimension)` array |

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:63-125]()

## Pipeline Architecture

### Processing Flow

```mermaid
flowchart TD
    Input["AudioFile"]
    Init["SpeakerDiarization.__init__<br/>Load models and clustering"]
    
    subgraph "SpeakerDiarization.apply()"
        Stage1["get_segmentations()<br/>Inference.__call__<br/>Returns: SlidingWindowFeature"]
        Binarize["binarize()<br/>Convert to binary segmentation"]
        Count["speaker_count()<br/>Count instantaneous speakers"]
        Stage2["get_embeddings()<br/>PretrainedSpeakerEmbedding.__call__<br/>Returns: (chunks, speakers, dim)"]
        Stage3["clustering()<br/>VBxClustering/AHC/KMeans<br/>Returns: hard_clusters, centroids"]
        Stage4["reconstruct()<br/>Build discrete diarization"]
        ToAnnotation["to_annotation()<br/>Convert to Annotation"]
    end
    
    Output["DiarizeOutput"]
    
    Input --> Init
    Init --> Stage1
    Stage1 --> Binarize
    Binarize --> Count
    Count --> Stage2
    Binarize --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Count --> Stage4
    Stage1 --> Stage4
    Stage4 --> ToAnnotation
    ToAnnotation --> Output
```

**Pipeline Processing Stages**

The pipeline executes in four major stages [src/pyannote/audio/pipelines/speaker_diarization.py:530-784]():

1. **Segmentation** [src/pyannote/audio/pipelines/speaker_diarization.py:305-330](): Apply the segmentation model to detect when speakers are active
2. **Embedding Extraction** [src/pyannote/audio/pipelines/speaker_diarization.py:332-478](): Extract speaker embeddings for each detected speech segment
3. **Clustering** [src/pyannote/audio/pipelines/speaker_diarization.py:640-650](): Group embeddings by speaker identity
4. **Reconstruction** [src/pyannote/audio/pipelines/speaker_diarization.py:480-528](): Build final discrete diarization from clusters

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:305-784](), [CHANGELOG.md:27-48]()

### Component Relationships

```mermaid
graph TB
    SpeakerDiarization["SpeakerDiarization<br/>(Pipeline)"]
    Inference["_segmentation<br/>(Inference)"]
    Model["segmentation model<br/>(Model)"]
    PretrainedEmbed["_embedding<br/>(PretrainedSpeakerEmbedding)"]
    Clustering["clustering<br/>(VBxClustering/AHC/KMeans)"]
    PLDA["_plda<br/>(PLDA)"]
    Audio["_audio<br/>(Audio)"]
    
    SpeakerDiarization --> Inference
    SpeakerDiarization --> PretrainedEmbed
    SpeakerDiarization --> Clustering
    SpeakerDiarization --> PLDA
    SpeakerDiarization --> Audio
    
    Inference --> Model
    Clustering -.->|VBxClustering only| PLDA
    PretrainedEmbed --> Audio
```

**Component Initialization**

The pipeline initializes the following components [src/pyannote/audio/pipelines/speaker_diarization.py:193-278]():

- `_segmentation`: `Inference` object wrapping the segmentation model
- `_embedding`: `PretrainedSpeakerEmbedding` for extracting speaker vectors
- `clustering`: One of `VBxClustering`, `AgglomerativeClustering`, `KMeansClustering`, or `OracleClustering`
- `_plda`: PLDA transformation (only for VBx clustering)
- `_audio`: `Audio` object for loading and preprocessing audio

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:193-278]()

## Usage Patterns

### Basic Usage

```python
from pyannote.audio import Pipeline

# Load pretrained pipeline
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN"
)

# Apply to audio file
output = pipeline("/path/to/audio.wav")

# Access diarization
for turn, speaker in output.speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")

# Access exclusive diarization (no overlaps)
for turn, speaker in output.exclusive_speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")

# Access speaker embeddings
print(output.speaker_embeddings.shape)  # (num_speakers, dimension)
```

**Sources:** [README.md:31-56](), [src/pyannote/audio/pipelines/speaker_diarization.py:167-191]()

### Speaker Constraints

The pipeline supports constraining the number of speakers:

```python
# Force exactly 4 speakers
output = pipeline("audio.wav", num_speakers=4)

# Force between 2 and 10 speakers
output = pipeline("audio.wav", min_speakers=2, max_speakers=10)
```

When using `KMeansClustering` or `OracleClustering`, `num_speakers` must be provided [src/pyannote/audio/pipelines/speaker_diarization.py:584-591]().

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:530-592](), [README.md:186-190]()

### Progress Tracking

Use hooks to track pipeline progress:

```python
from pyannote.audio.pipelines.utils.hook import ProgressHook

with ProgressHook() as hook:
    output = pipeline("audio.wav", hook=hook)
```

The hook receives callbacks for major stages: `"segmentation"`, `"speaker_counting"`, `"embeddings"`, `"discrete_diarization"` [src/pyannote/audio/pipelines/speaker_diarization.py:594-637]().

**Sources:** [README.md:44-46](), [src/pyannote/audio/pipelines/speaker_diarization.py:530-637]()

## Pipeline Initialization Parameters

### Model Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `segmentation` | `PipelineModel` | `{"checkpoint": "pyannote/speaker-diarization-community-1", "subfolder": "segmentation"}` | Segmentation model specification |
| `embedding` | `PipelineModel` | `{"checkpoint": "pyannote/speaker-diarization-community-1", "subfolder": "embedding"}` | Embedding model specification |
| `plda` | `PipelinePLDA` | `{"checkpoint": "pyannote/speaker-diarization-community-1", "subfolder": "plda"}` | PLDA transformation |
| `clustering` | `str` | `"VBxClustering"` | Clustering algorithm name |

### Processing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `segmentation_step` | `float` | `0.1` | Sliding window step as ratio of duration |
| `segmentation_batch_size` | `int` | `1` | Batch size for segmentation inference |
| `embedding_batch_size` | `int` | `1` | Batch size for embedding extraction |
| `embedding_exclude_overlap` | `bool` | `False` | Exclude overlapping speech from embeddings |

### Other Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `legacy` | `bool` | `False` | Return only `Annotation` instead of `DiarizeOutput` |
| `der_variant` | `dict` | `{"collar": 0.0, "skip_overlap": False}` | DER metric configuration |
| `token` | `str \| None` | `None` | Hugging Face token for model download |
| `cache_dir` | `Path \| str \| None` | `None` | Cache directory for downloaded models |

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:193-244]()

## Runtime Application

### apply() Method Signature

```python
def apply(
    self,
    file: AudioFile,
    num_speakers: Optional[int] = None,
    min_speakers: Optional[int] = None,
    max_speakers: Optional[int] = None,
    hook: Optional[Callable] = None,
    **kwargs,
) -> DiarizeOutput | Annotation:
```

**Parameters:**
- `file`: Audio file path, file-like object, or dict with `"waveform"` and `"sample_rate"` keys
- `num_speakers`: Force exact number of speakers
- `min_speakers`: Minimum number of speakers (only when `num_speakers` is not provided)
- `max_speakers`: Maximum number of speakers (only when `num_speakers` is not provided)
- `hook`: Callback for progress tracking

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:530-563]()

### Processing Stages Detail

#### Stage 1: Segmentation

The `get_segmentations()` method [src/pyannote/audio/pipelines/speaker_diarization.py:305-330]() applies the segmentation model to detect speaker activity:

- Uses `Inference` object with sliding window strategy
- Returns `SlidingWindowFeature` with shape `(num_chunks, num_frames, num_speakers)`
- Supports caching during training for faster optimization

#### Stage 2: Binarization and Speaker Counting

For non-powerset models, segmentation is binarized using a threshold [src/pyannote/audio/pipelines/speaker_diarization.py:599-606]().

The `speaker_count()` method [src/pyannote/audio/pipelines/speaker_diarization.py:609-614]() estimates the instantaneous number of active speakers at each frame.

#### Stage 3: Embedding Extraction

The `get_embeddings()` method [src/pyannote/audio/pipelines/speaker_diarization.py:332-478]() extracts speaker embeddings:

- Processes each `(chunk, speaker)` pair
- Optionally excludes overlapping speech regions
- Returns array with shape `(num_chunks, num_speakers, dimension)`
- Implements caching for faster hyperparameter optimization

#### Stage 4: Clustering

The clustering algorithm groups embeddings by speaker identity [src/pyannote/audio/pipelines/speaker_diarization.py:640-650]():

- Returns `hard_clusters` array mapping local speakers to global speaker IDs
- Returns `centroids` array with mean embedding per speaker
- Respects `num_speakers`, `min_speakers`, `max_speakers` constraints

#### Stage 5: Reconstruction

The `reconstruct()` method [src/pyannote/audio/pipelines/speaker_diarization.py:480-528]() builds the final discrete diarization:

- Maps local speaker IDs to global speaker IDs using cluster assignments
- Uses instantaneous speaker count to handle overlapping speech
- Returns discrete diarization as `SlidingWindowFeature`

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:305-528](), [src/pyannote/audio/pipelines/speaker_diarization.py:593-693]()

## Output Structure

### Regular Diarization

The `speaker_diarization` field contains the complete diarization with overlapping speech segments. Multiple speakers can be active simultaneously.

### Exclusive Diarization

The `exclusive_speaker_diarization` field contains a simplified version without overlaps [CHANGELOG.md:35-39](). This is generated by:

1. Limiting instantaneous speaker count to 1 [src/pyannote/audio/pipelines/speaker_diarization.py:702]()
2. Reconstructing diarization with this constraint [src/pyannote/audio/pipelines/speaker_diarization.py:703-707]()

This output is designed for easier alignment with transcription timestamps.

### Speaker Embeddings

The `speaker_embeddings` field contains one embedding vector per speaker:
- Shape: `(num_speakers, dimension)`
- Ordered according to `diarization.labels()`
- Derived from cluster centroids [src/pyannote/audio/pipelines/speaker_diarization.py:758-773]()

### Serialization

The `serialize()` method [src/pyannote/audio/pipelines/speaker_diarization.py:78-124]() converts output to JSON-compatible format:

```python
output.serialize()
# Returns:
# {
#     "diarization": [
#         {"start": 6.665, "end": 7.165, "speaker": "SPEAKER_00"},
#         ...
#     ],
#     "exclusive_diarization": [
#         {"start": 6.665, "end": 7.165, "speaker": "SPEAKER_00"},
#         ...
#     ]
# }
```

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:63-124](), [src/pyannote/audio/pipelines/speaker_diarization.py:694-784]()

## Device Management

The pipeline can be moved to GPU for faster processing:

```python
import torch

pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN"
)

# Move to GPU
pipeline.to(torch.device("cuda"))

# Convenience method
pipeline.cuda()
```

The `to()` method moves all internal models and inference objects to the specified device.

**Sources:** [README.md:42](), [CHANGELOG.md:15]()

## Hyperparameter Optimization

The pipeline exposes hyperparameters through `ParamDict` for optimization:

### Segmentation Parameters

For non-powerset models [src/pyannote/audio/pipelines/speaker_diarization.py:252-255]():
- `segmentation.threshold`: Binarization threshold (range: 0.1 to 0.9)
- `segmentation.min_duration_off`: Minimum duration of silence between speech turns

For powerset models [src/pyannote/audio/pipelines/speaker_diarization.py:247-249]():
- `segmentation.min_duration_off`: Minimum duration of silence between speech turns

### Clustering Parameters

Clustering-specific parameters (e.g., `clustering.threshold`, `clustering.Fa`, `clustering.Fb` for VBx) are defined by the clustering implementation.

**Default values** [src/pyannote/audio/pipelines/speaker_diarization.py:289-293]():
```python
{
    "segmentation": {"min_duration_off": 0.0},
    "clustering": {"threshold": 0.6, "Fa": 0.07, "Fb": 0.8}
}
```

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:247-255](), [src/pyannote/audio/pipelines/speaker_diarization.py:289-293]()

## pyannoteAI Integration

Two wrapper classes provide access to premium pyannoteAI models:

### SDK (Cloud API)

The `SDK` class [src/pyannote/audio/pipelines/pyannoteai/sdk.py:33-133]() uploads audio to pyannoteAI cloud servers:

```python
from pyannote.audio.pipelines.pyannoteai.sdk import SDK

pipeline = SDK(token="PYANNOTEAI_API_KEY")
output = pipeline("audio.wav")
```

### Local (On-Premise)

The `Local` class [src/pyannote/audio/pipelines/pyannoteai/local.py:32-127]() runs premium models locally:

```python
from pyannote.audio.pipelines.pyannoteai.local import Local

pipeline = Local(token="PYANNOTEAI_API_KEY")
output = pipeline("audio.wav")
```

Both wrappers return `DiarizeOutput` with the same structure as the community pipeline.

**Sources:** [src/pyannote/audio/pipelines/pyannoteai/sdk.py:33-133](), [src/pyannote/audio/pipelines/pyannoteai/local.py:32-127](), [README.md:58-81]()

## Benchmarking and Metrics

The pipeline uses `GreedyDiarizationErrorRate` metric [src/pyannote/audio/pipelines/speaker_diarization.py:786-787]() for evaluation. The metric configuration is specified via `der_variant` parameter.

Community and premium pipelines achieve state-of-the-art performance across multiple benchmarks [README.md:84-110]():

| Dataset | community-1 DER | precision-2 DER |
|---------|-----------------|-----------------|
| AISHELL-4 | 11.7% | 11.4% |
| AMI (IHM) | 17.0% | 12.9% |
| DIHARD 3 | 20.2% | 14.7% |
| VoxConverse | 11.2% | 8.5% |

**Sources:** [README.md:84-110](), [src/pyannote/audio/pipelines/speaker_diarization.py:786-787]()

## Training and Optimization

During training mode (`self.training = True`), the pipeline implements caching:

1. **Segmentation caching** [src/pyannote/audio/pipelines/speaker_diarization.py:321-326](): Reuse segmentation across trials
2. **Embedding caching** [src/pyannote/audio/pipelines/speaker_diarization.py:361-376](): Reuse embeddings when segmentation threshold is frozen

This dramatically speeds up hyperparameter optimization [CHANGELOG.md:49-52]().

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:321-376](), [CHANGELOG.md:49-52]()

---

# Page: Pipeline Overview and Workflow

# Pipeline Overview and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/pyannote/audio/pipelines/pyannoteai/__init__.py](src/pyannote/audio/pipelines/pyannoteai/__init__.py)
- [src/pyannote/audio/pipelines/pyannoteai/local.py](src/pyannote/audio/pipelines/pyannoteai/local.py)
- [src/pyannote/audio/pipelines/pyannoteai/sdk.py](src/pyannote/audio/pipelines/pyannoteai/sdk.py)
- [src/pyannote/audio/pipelines/speaker_diarization.py](src/pyannote/audio/pipelines/speaker_diarization.py)
- [tests/io_test.py](tests/io_test.py)

</details>



## Purpose and Scope

This page documents the complete workflow of the speaker diarization pipeline, from audio input through the four processing stages to final output. It covers the `SpeakerDiarization` class implementation, the `DiarizeOutput` structure, and how the pipeline orchestrates segmentation, embedding extraction, clustering, and post-processing.

For information about specific clustering algorithms used in Stage 3, see [Clustering Algorithms](#4.2). For details about the segmentation and embedding models themselves, see [Segmentation and Embedding Models](#4.3). For integration with premium pyannoteAI services, see [pyannoteAI Integration](#4.4).

## DiarizeOutput Structure

The pipeline returns a `DiarizeOutput` dataclass containing three key components:

| Field | Type | Description |
|-------|------|-------------|
| `speaker_diarization` | `Annotation` | Complete speaker diarization timeline including overlapping speech |
| `exclusive_speaker_diarization` | `Annotation` | Simplified diarization without overlaps, optimized for transcription alignment |
| `speaker_embeddings` | `np.ndarray` or `None` | Speaker embeddings as `(num_speakers, dimension)` array, ordered by `speaker_diarization.labels()` |

The `exclusive_speaker_diarization` is a feature backported from commercial models that simplifies reconciliation between fine-grained diarization timestamps and transcription timestamps by removing overlapping speech segments.

```mermaid
graph TB
    subgraph DiarizeOutput["DiarizeOutput dataclass"]
        SD["speaker_diarization<br/>Annotation"]
        ESD["exclusive_speaker_diarization<br/>Annotation"]
        SE["speaker_embeddings<br/>np.ndarray | None"]
    end
    
    Pipeline["SpeakerDiarization.apply()"]
    
    Pipeline --> SD
    Pipeline --> ESD
    Pipeline --> SE
    
    SD --> |"includes overlaps"| UseCaseA["Full diarization<br/>use case"]
    ESD --> |"no overlaps"| UseCaseB["Transcription alignment<br/>use case"]
    SE --> |"optional centroids"| UseCaseC["Speaker verification<br/>use case"]
```

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:63-76](), [CHANGELOG.md:36-47]()

## Pipeline Initialization

The `SpeakerDiarization` pipeline is initialized with several key components that are loaded using a unified loading pattern:

```mermaid
graph LR
    Init["SpeakerDiarization.__init__()"]
    
    subgraph "Component Loading"
        SegModel["get_model(segmentation)"]
        EmbModel["PretrainedSpeakerEmbedding(embedding)"]
        PLDALoad["get_plda(plda)"]
        ClusterLoad["Clustering[clustering]"]
    end
    
    subgraph "Internal Objects"
        SegInf["Inference<br/>self._segmentation"]
        EmbInf["self._embedding"]
        PLDAObj["self._plda"]
        ClusterObj["self.clustering"]
    end
    
    Init --> SegModel
    Init --> EmbModel
    Init --> PLDALoad
    Init --> ClusterLoad
    
    SegModel --> SegInf
    EmbModel --> EmbInf
    PLDALoad --> PLDAObj
    ClusterLoad --> ClusterObj
```

**Initialization Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `segmentation` | Dict pointing to community-1 model | Segmentation model specification |
| `segmentation_step` | `0.1` | Sliding window step (90% overlap) |
| `embedding` | Dict pointing to community-1 model | Embedding model specification |
| `embedding_exclude_overlap` | `False` | Whether to exclude overlaps in embeddings |
| `plda` | Dict pointing to community-1 PLDA | PLDA transformation specification |
| `clustering` | `"VBxClustering"` | Clustering algorithm name |
| `segmentation_batch_size` | `1` | Batch size for segmentation inference |
| `embedding_batch_size` | `1` | Batch size for embedding extraction |

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:193-278](), [src/pyannote/audio/pipelines/utils/__init__.py]()

## Processing Stages

The pipeline processes audio through four sequential stages, implemented in the `apply()` method:

```mermaid
flowchart TB
    Start["apply(file, num_speakers, min_speakers, max_speakers, hook)"]
    
    Stage1["Stage 1: get_segmentations()"]
    Stage2["Stage 2: get_embeddings()"]
    Stage3["Stage 3: clustering()"]
    Stage4["Stage 4: reconstruct() + to_annotation()"]
    
    Output["DiarizeOutput"]
    
    Start --> |"setup_hook()"| Stage1
    Stage1 --> |"SlidingWindowFeature<br/>(num_chunks, num_frames, local_num_speakers)"| Binarize["binarize()"]
    Binarize --> Count["speaker_count()"]
    Count --> |"check if any speakers"| Stage2
    Stage2 --> |"embeddings<br/>(num_chunks, local_num_speakers, dimension)"| Stage3
    Stage3 --> |"hard_clusters<br/>(num_chunks, num_speakers)<br/>centroids<br/>(num_speakers, dimension)"| Stage4
    Stage4 --> |"apply min_duration_off"| Output
    
    Count --> |"no speakers detected"| EmptyOutput["Empty DiarizeOutput"]
```

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:530-784]()

### Stage 1: Segmentation

The segmentation stage detects when speakers are active using a sliding window approach:

```mermaid
graph TB
    Input["AudioFile"]
    Method["get_segmentations(file, hook)"]
    
    subgraph "Segmentation Processing"
        Cache{"training mode<br/>+ cached?"}
        Inference["self._segmentation(file, hook)"]
        PowersetCheck{"model.specifications<br/>.powerset?"}
        Binarization["binarize(onset=threshold)"]
    end
    
    Output["SlidingWindowFeature<br/>(num_chunks, num_frames, local_num_speakers)"]
    
    Input --> Method
    Method --> Cache
    Cache --> |"Yes"| Output
    Cache --> |"No"| Inference
    Inference --> PowersetCheck
    PowersetCheck --> |"Yes (multi-class)"| Output
    PowersetCheck --> |"No (multi-label)"| Binarization
    Binarization --> Output
```

The segmentation model is applied via the `Inference` class with:
- `duration`: Model-specific window duration
- `step`: Computed as `segmentation_step * duration` (default 10% step, 90% overlap)
- `skip_aggregation=True`: Returns per-chunk predictions without aggregation

**Powerset vs Multi-label:**
- **Powerset models** output multi-class predictions (mutually exclusive speaker combinations)
- **Multi-label models** output independent per-speaker probabilities requiring thresholding

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:305-330](), [src/pyannote/audio/pipelines/speaker_diarization.py:599-606]()

### Stage 2: Embedding Extraction

Embeddings are extracted for each (chunk, speaker) pair based on the binarized segmentation:

```mermaid
graph TB
    Input["binary_segmentations<br/>(num_chunks, num_frames, num_speakers)"]
    Method["get_embeddings(file, binary_segmentations, exclude_overlap, hook)"]
    
    subgraph "Embedding Extraction"
        CacheCheck{"training mode<br/>+ cached?"}
        OverlapCheck{"exclude_overlap?"}
        CleanMask["Create clean_mask<br/>(zero out overlaps)"]
        MinFrameCheck{"clean_mask frames<br/>> min_num_frames?"}
        
        Iterator["iter_waveform_and_mask()"]
        Batchify["batchify(batch_size)"]
        ExtractBatch["self._embedding(waveform_batch, masks=mask_batch)"]
    end
    
    Output["embeddings<br/>(num_chunks, local_num_speakers, dimension)"]
    
    Input --> Method
    Method --> CacheCheck
    CacheCheck --> |"Yes"| Output
    CacheCheck --> |"No"| OverlapCheck
    
    OverlapCheck --> |"Yes"| CleanMask
    OverlapCheck --> |"No"| Iterator
    CleanMask --> MinFrameCheck
    MinFrameCheck --> |"sufficient"| Iterator
    MinFrameCheck --> |"insufficient"| Iterator
    
    Iterator --> Batchify
    Batchify --> ExtractBatch
    ExtractBatch --> |"repeat for all batches"| Output
```

**Key Implementation Details:**

1. **Overlap Handling:** When `embedding_exclude_overlap=True`, frames with multiple speakers are zeroed out. If too few non-overlapping frames remain (less than `min_num_samples`), the full mask is used instead.

2. **Batching:** The `batchify()` helper groups embeddings into batches for efficient processing:
   ```python
   batch_count = math.ceil(num_chunks * num_speakers / embedding_batch_size)
   ```

3. **Caching:** During training/optimization, embeddings can be cached if the segmentation threshold hasn't changed, significantly speeding up hyperparameter search.

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:332-478](), [src/pyannote/audio/pipelines/speaker_diarization.py:56-60]()

### Stage 3: Clustering

The clustering stage assigns global speaker identities to local per-chunk speaker embeddings:

```mermaid
graph TB
    Embeddings["embeddings<br/>(num_chunks, local_num_speakers, dimension)"]
    Segmentations["binarized_segmentations"]
    
    Method["self.clustering(embeddings, segmentations, num_clusters, min_clusters, max_clusters, file, frames)"]
    
    subgraph "Clustering Algorithms"
        VBx["VBxClustering<br/>(requires PLDA)"]
        AHC["AgglomerativeClustering<br/>(hierarchical)"]
        KMeans["KMeansClustering<br/>(fixed K)"]
        Oracle["OracleClustering<br/>(ground truth)"]
    end
    
    Output1["hard_clusters<br/>(num_chunks, num_speakers)<br/>cluster assignments"]
    Output2["centroids<br/>(num_speakers, dimension)<br/>speaker embeddings"]
    
    Embeddings --> Method
    Segmentations --> Method
    
    Method --> VBx
    Method --> AHC
    Method --> KMeans
    Method --> Oracle
    
    VBx --> Output1
    VBx --> Output2
    AHC --> Output1
    AHC --> Output2
    KMeans --> Output1
    KMeans --> Output2
    Oracle --> Output1
    Oracle --> |"None"| Output2
```

**Clustering Algorithm Selection:**

- **VBxClustering** (default): Uses Variational Bayes with PLDA transformation. Does not require fixed number of speakers.
- **AgglomerativeClustering**: Hierarchical clustering with configurable linkage. Does not require fixed number of speakers.
- **KMeansClustering**: Requires `num_speakers` to be specified (sets `self._expects_num_speakers=True`).
- **OracleClustering**: Uses ground truth for benchmarking upper bounds.

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:640-650](), [src/pyannote/audio/pipelines/speaker_diarization.py:267-279]()

### Stage 4: Post-processing and Reconstruction

The final stage converts cluster assignments back into continuous diarization:

```mermaid
graph TB
    Clusters["hard_clusters<br/>(num_chunks, num_speakers)"]
    Seg["segmentations<br/>(num_chunks, num_frames, local_num_speakers)"]
    Count["count<br/>(total_num_frames, 1)<br/>instantaneous speaker count"]
    
    InactiveMask["Mark inactive speakers<br/>hard_clusters[inactive] = -2"]
    
    Reconstruct1["reconstruct(segmentations, hard_clusters, count)"]
    ToAnnotation1["to_annotation(min_duration_off)"]
    Diarization["speaker_diarization<br/>Annotation"]
    
    CountCap["Cap count at 1<br/>count.data = min(count.data, 1)"]
    Reconstruct2["reconstruct(segmentations, hard_clusters, count)"]
    ToAnnotation2["to_annotation(min_duration_off)"]
    Exclusive["exclusive_speaker_diarization<br/>Annotation"]
    
    Mapping["Create speaker label mapping"]
    Rename["rename_labels(mapping)"]
    
    ReorderCentroids["Reorder centroids to match labels"]
    
    Output["DiarizeOutput"]
    
    Clusters --> InactiveMask
    Seg --> Reconstruct1
    Count --> Reconstruct1
    InactiveMask --> Reconstruct1
    
    Reconstruct1 --> ToAnnotation1
    ToAnnotation1 --> Diarization
    
    Count --> CountCap
    CountCap --> Reconstruct2
    Seg --> Reconstruct2
    InactiveMask --> Reconstruct2
    
    Reconstruct2 --> ToAnnotation2
    ToAnnotation2 --> Exclusive
    
    Diarization --> Mapping
    Exclusive --> Mapping
    Mapping --> Rename
    
    Rename --> ReorderCentroids
    ReorderCentroids --> Output
```

**Key Post-processing Steps:**

1. **Inactive Speaker Handling:** Speakers with no active frames are assigned to a throw-away cluster (`-2`) so they don't appear in the output [src/pyannote/audio/pipelines/speaker_diarization.py:680-685]().

2. **Regular Diarization:** Uses the actual instantaneous speaker count from segmentation, allowing overlapping speech [src/pyannote/audio/pipelines/speaker_diarization.py:688-699]().

3. **Exclusive Diarization:** Caps the instantaneous speaker count at 1, removing all overlaps. This produces a simplified timeline better suited for transcription alignment [src/pyannote/audio/pipelines/speaker_diarization.py:701-713]().

4. **Speaker Label Mapping:**
   - If reference annotation is available: maps hypothesis to reference speakers using optimal mapping
   - Otherwise: assigns human-readable labels (`SPEAKER_00`, `SPEAKER_01`, etc.)
   [src/pyannote/audio/pipelines/speaker_diarization.py:718-740]()

5. **Centroid Reordering:** Reorders speaker embeddings to match the final label order in the annotation [src/pyannote/audio/pipelines/speaker_diarization.py:768-773]().

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:480-528](), [src/pyannote/audio/pipelines/speaker_diarization.py:680-784]()

## Complete Workflow Diagram

This diagram shows the complete data flow through the `apply()` method with all major decision points:

```mermaid
flowchart TB
    Start["SpeakerDiarization.apply(file, num_speakers, min_speakers, max_speakers, hook)"]
    
    SetupHook["setup_hook(file, hook)"]
    SetNumSpk["set_num_speakers()"]
    
    ExpectsNum{"self._expects_num_speakers<br/>(KMeans)?"}
    HasNum{"num_speakers<br/>provided?"}
    InferNum["Infer from reference:<br/>num_speakers = len(file['annotation'].labels())"]
    Error["ValueError:<br/>num_speakers must be provided"]
    
    GetSeg["get_segmentations(file, hook)"]
    Binarize["binarize() or use powerset directly"]
    Count["speaker_count()"]
    
    CheckEmpty{"max(count.data)<br/>== 0?"}
    EmptyOutput["Return DiarizeOutput<br/>with empty annotations"]
    
    GetEmb["get_embeddings(file, binarized_segmentations,<br/>exclude_overlap, hook)"]
    Cluster["clustering(embeddings, segmentations,<br/>num_clusters, min_clusters, max_clusters)"]
    
    CheckBounds{"detected speakers<br/>in bounds?"}
    WarnBounds["warnings.warn()<br/>detected count outside bounds"]
    
    CapCount["count.data = min(count.data, max_speakers)"]
    
    MarkInactive["hard_clusters[inactive_speakers] = -2"]
    
    Reconstruct1["reconstruct() for regular diarization"]
    ToAnno1["to_annotation(min_duration_off)"]
    
    CapOne["count.data = min(count.data, 1)"]
    Reconstruct2["reconstruct() for exclusive diarization"]
    ToAnno2["to_annotation(min_duration_off)"]
    
    HasRef{"file has<br/>'annotation'?"}
    OptimalMap["optimal_mapping()<br/>map to reference labels"]
    HumanLabels["Generate SPEAKER_00,<br/>SPEAKER_01, ..."]
    
    Rename["rename_labels(mapping)<br/>for both diarizations"]
    
    ReorderCent["Reorder centroids<br/>to match label order"]
    
    FinalOutput["Return DiarizeOutput<br/>(speaker_diarization,<br/>exclusive_speaker_diarization,<br/>speaker_embeddings)"]
    
    Start --> SetupHook
    SetupHook --> SetNumSpk
    SetNumSpk --> ExpectsNum
    
    ExpectsNum --> |"Yes"| HasNum
    ExpectsNum --> |"No"| GetSeg
    HasNum --> |"No"| InferNum
    HasNum --> |"Yes"| GetSeg
    InferNum --> GetSeg
    
    GetSeg --> Binarize
    Binarize --> Count
    Count --> CheckEmpty
    
    CheckEmpty --> |"Yes"| EmptyOutput
    CheckEmpty --> |"No"| GetEmb
    
    GetEmb --> Cluster
    Cluster --> CheckBounds
    CheckBounds --> |"Out of bounds"| WarnBounds
    CheckBounds --> |"In bounds"| CapCount
    WarnBounds --> CapCount
    
    CapCount --> MarkInactive
    MarkInactive --> Reconstruct1
    Reconstruct1 --> ToAnno1
    
    ToAnno1 --> CapOne
    CapOne --> Reconstruct2
    Reconstruct2 --> ToAnno2
    
    ToAnno2 --> HasRef
    HasRef --> |"Yes"| OptimalMap
    HasRef --> |"No"| HumanLabels
    
    OptimalMap --> Rename
    HumanLabels --> Rename
    
    Rename --> ReorderCent
    ReorderCent --> FinalOutput
```

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:530-784]()

## Hook System

The pipeline supports a hook callback mechanism for progress tracking and debugging:

```mermaid
graph TB
    User["User code:<br/>with ProgressHook() as hook:<br/>    output = pipeline(file, hook=hook)"]
    
    SetupHook["setup_hook(file, hook)"]
    
    subgraph "Hook Calls Throughout Pipeline"
        Hook1["hook('segmentation', segmentations)"]
        Hook2["hook('speaker_counting', count)"]
        Hook3["hook('embeddings', embeddings)<br/>called after each batch"]
        Hook4["hook('discrete_diarization', discrete_diarization)"]
    end
    
    HookImpl["Hook implementation<br/>(e.g., ProgressHook, ArtifactHook)"]
    
    User --> SetupHook
    SetupHook --> Hook1
    Hook1 --> Hook2
    Hook2 --> Hook3
    Hook3 --> Hook4
    
    Hook1 --> HookImpl
    Hook2 --> HookImpl
    Hook3 --> HookImpl
    Hook4 --> HookImpl
```

**Hook Signature:**

```python
hook(step_name: str, step_artifact: Any, total: Optional[int] = None, completed: Optional[int] = None, file: Optional[AudioFile] = None)
```

**Available Hooks:**
- `ProgressHook`: Displays progress bars for time-consuming steps
- `ArtifactHook`: Saves intermediate artifacts to disk for debugging
- `TimingHook`: Profiles processing time for each stage

Time-consuming steps (embeddings extraction) call the hook multiple times with `total` and `completed` arguments to enable progress tracking.

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:552-558](), [src/pyannote/audio/pipelines/utils/hook.py]()

## Output Types and Usage

The pipeline can be used in two modes depending on the `legacy` parameter:

| Mode | Return Type | Description |
|------|-------------|-------------|
| `legacy=False` (default) | `DiarizeOutput` | Full output with all three components |
| `legacy=True` | `Annotation` | Only returns `speaker_diarization` for backward compatibility |

**Example Usage:**

```python
# Full output (default)
output = pipeline("audio.wav")
print(output.speaker_diarization)           # Full timeline
print(output.exclusive_speaker_diarization)  # No overlaps
print(output.speaker_embeddings.shape)      # (num_speakers, dimension)

# Serialization
serialized = output.serialize()
# Returns: {"diarization": [...], "exclusive_diarization": [...]}

# Legacy mode
pipeline_legacy = SpeakerDiarization(legacy=True)
diarization = pipeline_legacy("audio.wav")  # Returns Annotation directly
```

The `serialize()` method converts both diarization outputs to a JSON-friendly dictionary format with start/end times and speaker labels.

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:63-124](), [src/pyannote/audio/pipelines/speaker_diarization.py:781-784](), [README.md:40-55]()

## pyannoteAI Alternative Implementations

The `SpeakerDiarization` class can be replaced with pyannoteAI implementations that follow the same interface:

```mermaid
graph TB
    subgraph "Pipeline Interface"
        ApplyMethod["apply(file, num_speakers, min_speakers, max_speakers)"]
        Output["DiarizeOutput"]
    end
    
    subgraph "Implementations"
        OpenSource["SpeakerDiarization<br/>(open-source, local)"]
        CloudAPI["pyannoteai.SDK<br/>(cloud API)"]
        OnPrem["pyannoteai.Local<br/>(on-premise)"]
    end
    
    OpenSource --> ApplyMethod
    CloudAPI --> ApplyMethod
    OnPrem --> ApplyMethod
    
    ApplyMethod --> Output
```

All three implementations return the same `DiarizeOutput` structure, making them interchangeable. The pyannoteAI implementations wrap external services that provide premium models with improved accuracy.

**Sources:** [src/pyannote/audio/pipelines/pyannoteai/sdk.py:33-133](), [src/pyannote/audio/pipelines/pyannoteai/local.py:32-127](), [CHANGELOG.md:54-64]()

---

# Page: Clustering Algorithms

# Clustering Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)
- [tests/test_clustering.py](tests/test_clustering.py)
- [tests/utils/test_permutation.py](tests/utils/test_permutation.py)

</details>



This page documents the clustering algorithms used in pyannote.audio, primarily within the speaker diarization pipeline. Clustering algorithms are essential components that group speaker embeddings into distinct speakers. For information about the complete diarization pipeline, see [Speaker Diarization Pipeline](#3.1).

## Overview

Clustering algorithms in pyannote.audio take speaker embeddings extracted from audio segments and group them into clusters, where each cluster represents a unique speaker. These algorithms are critical in the speaker diarization process, as they determine the final speaker assignments without requiring prior knowledge of the number of speakers.

```mermaid
flowchart LR
    subgraph "Speaker Diarization Pipeline"
        Audio["Audio Input"] --> VAD["Voice Activity Detection"]
        VAD --> SE["Speaker Embedding Extraction"]
        SE --> Clustering["Clustering Algorithms"]
        Clustering --> SD["Speaker Diarization Output"]
    end
    
    style Clustering fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [pyannote/audio/pipelines/clustering.py:23-24](), [pyannote/audio/pipelines/utils/diarization.py:34-36]()

## Clustering Class Hierarchy

The library implements a modular architecture for clustering, with a base class defining the common interface and concrete implementations providing specific clustering methods.

```mermaid
classDiagram
    class Pipeline {
        +from_pretrained()
        +apply()
    }
    
    class BaseClustering {
        +filter_embeddings()
        +assign_embeddings()
        +constrained_argmax()
        +__call__()
    }
    
    class AgglomerativeClustering {
        +cluster()
        -method: str
        -threshold: float
        -min_cluster_size: int
    }
    
    class OracleClustering {
        +__call__()
    }
    
    class Clustering {
        <<enum>>
        AgglomerativeClustering
        OracleClustering
    }
    
    Pipeline <|-- BaseClustering
    BaseClustering <|-- AgglomerativeClustering
    BaseClustering <|-- OracleClustering
    Clustering --> AgglomerativeClustering : references
    Clustering --> OracleClustering : references
```

Sources: [pyannote/audio/pipelines/clustering.py:44-49](), [pyannote/audio/pipelines/clustering.py:283-289](), [pyannote/audio/pipelines/clustering.py:474-477](), [pyannote/audio/pipelines/clustering.py:559-561]()

## Base Clustering

The `BaseClustering` class provides the foundation for all clustering implementations in pyannote.audio, defining common methods and the overall clustering workflow.

### Key Properties

- **metric**: Distance metric used for calculating similarity between embeddings (default: "cosine")
- **max_num_embeddings**: Maximum number of embeddings to use in clustering (to limit computational complexity)
- **constrained_assignment**: Whether to use constrained assignment for cluster allocation

### Main Methods

1. **`filter_embeddings`**: Selects valid embeddings and optionally downsamples them to limit computational complexity
2. **`assign_embeddings`**: Assigns embeddings to the closest centroid 
3. **`constrained_argmax`**: Uses the Hungarian algorithm (linear sum assignment) to ensure constraints in assignments
4. **`__call__`**: Main entry point that handles the clustering workflow

### Clustering Workflow

```mermaid
flowchart TD
    Input["Input: embeddings & segmentations"] --> Filter["Filter & Downsample Embeddings"]
    Filter --> SetNumClusters["Determine min/max/target clusters"]
    SetNumClusters --> SingleCluster{"Max clusters < 2?"}
    SingleCluster -->|Yes| ReturnSingle["Return single cluster"]
    SingleCluster -->|No| PerformClustering["Perform actual clustering\n(implemented by subclasses)"]
    PerformClustering --> AssignEmbeddings["Assign all embeddings\nto nearest centroids"]
    AssignEmbeddings --> Output["Output: hard & soft cluster assignments\nand cluster centroids"]
```

Sources: [pyannote/audio/pipelines/clustering.py:44-281]()

## Agglomerative Clustering

The `AgglomerativeClustering` class is the primary clustering algorithm used in pyannote.audio. It implements hierarchical clustering to group embeddings into clusters.

### Hyperparameters

| Parameter | Type | Description |
|-----------|------|-------------|
| method | str | Linkage method: "average", "centroid", "complete", "median", "single", "ward", or "weighted" |
| threshold | float | Clustering threshold in range [0.0, 2.0] |
| min_cluster_size | int | Minimum number of embeddings required to form a cluster |

### Clustering Process

```mermaid
flowchart TD
    Input["Input Embeddings"] --> Normalize["Normalize Embeddings\n(for certain methods)"]
    Normalize --> Linkage["Build Linkage Matrix\n(scipy.cluster.hierarchy.linkage)"]
    Linkage --> Apply["Apply Threshold\n(scipy.cluster.hierarchy.fcluster)"]
    Apply --> FilterBySize["Separate large vs.\nsmall clusters"]
    FilterBySize --> CheckTarget{"Need specific\nnum_clusters?"}
    CheckTarget -->|Yes| FindBest["Find best threshold\nto get target clusters"]
    CheckTarget -->|No| Continue["Continue with\nthreshold-based clusters"]
    FindBest --> MergeSmall["Merge small clusters\ninto nearest large cluster"]
    Continue --> MergeSmall
    MergeSmall --> Renumber["Renumber clusters\nfrom 0 to N-1"]
    Renumber --> Output["Output: cluster assignments"]
```

The agglomerative clustering algorithm starts by treating each embedding as its own cluster and progressively merges them based on a similarity criterion. It includes special handling for:

1. Target number of clusters enforcement
2. Minimum cluster size requirements
3. Small cluster reassignment
4. Unit-normalization for certain linkage methods with cosine distance

Sources: [pyannote/audio/pipelines/clustering.py:283-471](), [tests/test_clustering.py:1-29]()

## Oracle Clustering

`OracleClustering` is a reference implementation that uses ground truth annotations to create "perfect" clusters. It's primarily used for evaluation, research, and as an upper bound reference.

### Key Features

- Uses ground truth annotations to create optimal clusters
- Computes soft and hard cluster assignments
- Can optionally compute centroids based on provided embeddings

This implementation is particularly useful for:
- Evaluating the upper bound performance of clustering algorithms
- Debugging diarization pipelines
- Isolating errors from specific pipeline components

Sources: [pyannote/audio/pipelines/clustering.py:474-556]()

## Integration with Speaker Diarization

Clustering algorithms are a critical component in the speaker diarization pipeline. The pipeline typically:

1. Extracts speaker embeddings from audio segments
2. Uses clustering to group these embeddings by speaker
3. Applies the resulting speaker labels to produce the final diarization

```mermaid
flowchart LR
    subgraph "SpeakerDiarization Pipeline"
        direction TB
        
        Audio["Audio File"] --> Segmentation["Segmentation"]
        Segmentation --> VAD["Voice Activity Detection"]
        VAD --> Embeddings["Speaker Embeddings"]
        
        Embeddings --> Clustering["BaseClustering Implementation"]
        
        subgraph "Clustering Process"
            direction TB
            Filtering["filter_embeddings()"] --> Cluster["cluster()"]
            Cluster --> Assignment["assign_embeddings()"]
        end
        
        Clustering --> Reconstruction["Reconstruction"]
        Reconstruction --> Annotation["Speaker Diarization\nAnnotation"]
    end
```

Sources: [pyannote/audio/pipelines/clustering.py:44-281](), [pyannote/audio/pipelines/utils/diarization.py:34-246]()

## Usage Considerations

When working with clustering algorithms in pyannote.audio, consider the following:

1. **Distance Metric**: "cosine" is typically used for speaker embeddings, but other metrics like "euclidean" are available.

2. **Number of Clusters**: You can:
   - Let the algorithm determine the number automatically based on the threshold
   - Specify an exact number with `num_clusters`
   - Provide bounds with `min_clusters` and `max_clusters`

3. **Minimum Cluster Size**: Setting an appropriate `min_cluster_size` helps prevent spurious small clusters.

4. **Computational Complexity**: Hierarchical clustering has O(n²) memory requirements and O(n³) time complexity. The `max_num_embeddings` parameter helps manage this by downsampling when necessary.

5. **Linkage Method**: Different linkage methods produce different clustering behaviors:
   - "ward": minimizes variance, tends to create equal-sized clusters
   - "average": uses average distance between all points in clusters
   - "complete": uses maximum distance between points (conservative)
   - "single": uses minimum distance (can create elongated clusters)

The clustering implementation can handle edge cases including:
- Single-embedding scenarios
- Enforcing a specific number of clusters
- Managing small clusters by merging them into larger ones

Sources: [pyannote/audio/pipelines/clustering.py:44-281](), [pyannote/audio/pipelines/clustering.py:283-471]()

---

# Page: Segmentation and Embedding Models

# Segmentation and Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)

</details>



This page documents the segmentation and embedding models that serve as the foundation of the speaker diarization pipeline. Segmentation models detect when and which speakers are active in an audio file, while embedding models extract numerical representations that characterize each speaker's voice. These models are trained separately but work together in the diarization pipeline covered in [4.1](#4.1).

For information about the clustering algorithms that operate on embeddings, see [4.2](#4.2). For details about training custom models, see [5.1](#5.1) and [5.2](#5.2).

## Overview

The speaker diarization pipeline uses two types of neural models in sequence:

1. **Segmentation Model**: Performs frame-level multi-class classification to determine which speakers are active at each time frame using a powerset encoding scheme
2. **Embedding Model**: Extracts fixed-dimensional vector representations (embeddings) that capture speaker identity characteristics

```mermaid
graph TB
    subgraph "Stage 1: Segmentation"
        Audio1["Audio Waveform<br/>(channel, samples)"]
        SegModel["Segmentation Model<br/>PyanNet, SSeRiouSS"]
        SegOutput["Frame-level Predictions<br/>(frames, powerset_classes)"]
        Powerset["Powerset.to_multilabel()<br/>Convert to speaker labels"]
        BinSeg["Binary Segmentation<br/>(frames, speakers)"]
    end
    
    subgraph "Stage 2: Embedding"
        Audio2["Audio Chunks<br/>+ Speaker Masks"]
        EmbModel["Embedding Model<br/>WeSpeaker, ECAPA-TDNN"]
        EmbOutput["Speaker Embeddings<br/>(chunks, speakers, dimension)"]
    end
    
    Audio1 --> SegModel
    SegModel --> SegOutput
    SegOutput --> Powerset
    Powerset --> BinSeg
    BinSeg --> Audio2
    Audio2 --> EmbModel
    EmbModel --> EmbOutput
    
    EmbOutput --> Clustering["Clustering<br/>See page 4.2"]
```

**Sources:**
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:58-262]()
- [src/pyannote/audio/pipelines/speech_separation.py:127-196]()
- High-level system diagrams (Diagram 2)

## Segmentation Models

Segmentation models perform frame-level speaker detection using a powerset multi-class classification approach. Unlike traditional multi-label classification, the powerset approach treats each valid combination of active speakers as a separate class.

### Powerset Multi-Class Encoding

The powerset approach converts the multi-label segmentation problem into a multi-class classification problem by considering all valid subsets of speakers as distinct classes.

```mermaid
graph LR
    subgraph "Traditional Multi-Label"
        ML1["Speaker 1: 0 or 1"]
        ML2["Speaker 2: 0 or 1"]
        ML3["Speaker 3: 0 or 1"]
    end
    
    subgraph "Powerset Encoding"
        PS0["Class 0: {}"]
        PS1["Class 1: {S1}"]
        PS2["Class 2: {S2}"]
        PS3["Class 3: {S3}"]
        PS4["Class 4: {S1,S2}"]
        PS5["Class 5: {S1,S3}"]
        PS6["Class 6: {S2,S3}"]
    end
    
    ML1 -.->|converted to| PS0
    ML2 -.->|converted to| PS0
    ML3 -.->|converted to| PS0
```

With `max_speakers_per_frame=2` and `max_speakers_per_chunk=3`, the model outputs probabilities over all subsets of size 0, 1, or 2 from 3 possible speakers (resulting in 7 classes: empty set, 3 singletons, 3 pairs).

**Key Parameters:**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_speakers_per_chunk` | Maximum number of distinct speakers in a chunk | Estimated from training data |
| `max_speakers_per_frame` | Maximum simultaneous speakers per frame | 2 |
| `powerset_max_classes` | Alias for `max_speakers_per_frame` | 2 |

**Sources:**
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:112-165]()
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:254-262]()
- [CHANGELOG.md:214-220]() (References Plaquet & Bredin 2023 paper)

### SpeakerDiarization Task

The `SpeakerDiarization` task class defines how segmentation models are trained. It handles data preparation, chunk generation, and permutation-invariant loss computation.

```mermaid
graph TB
    Task["SpeakerDiarization Task<br/>src/pyannote/audio/tasks/segmentation/"]
    
    subgraph "Training Data Generation"
        PrepData["prepare_data()<br/>Cache protocol metadata"]
        Setup["setup()<br/>Estimate max_speakers_per_chunk"]
        Chunks["train__iter__()<br/>Generate training chunks"]
    end
    
    subgraph "Training Process"
        PrepChunk["prepare_chunk()<br/>Extract audio + annotations"]
        Collate["collate_y()<br/>Handle variable speakers"]
        TrainStep["training_step()<br/>Permutation-invariant loss"]
    end
    
    subgraph "Model Components"
        Model["Model<br/>PyanNet, etc."]
        Powerset["Powerset encoder<br/>to_multilabel()/to_powerset()"]
        Permutate["permutate()<br/>Find optimal assignment"]
    end
    
    Task --> PrepData
    PrepData --> Setup
    Setup --> Chunks
    Chunks --> PrepChunk
    PrepChunk --> Collate
    Collate --> TrainStep
    
    TrainStep --> Model
    Model --> Powerset
    Powerset --> Permutate
```

**Core Methods:**

- `prepare_chunk()` [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:270-354](): Extracts audio and frame-level annotations for a time chunk
- `collate_y()` [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:356-400](): Handles variable number of speakers by keeping most talkative or padding
- `training_step()` [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:402-485](): Computes permutation-invariant loss with powerset encoding
- `setup_loss_func()` [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:264-268](): Initializes `Powerset` encoder for loss computation

**Sources:**
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:58-637]()
- [src/pyannote/audio/tasks/segmentation/mixins.py:45-437]()

### Segmentation Model Architectures

Common segmentation model architectures include:

| Model | Description | Typical Use |
|-------|-------------|-------------|
| **PyanNet** | Standard segmentation architecture | Community and commercial pipelines |
| **SSeRiouSS** | Joint segmentation and separation | Used in speech separation pipeline (see [4.5](#4.5)) |
| **ToTaToNet** | Alternative joint architecture | Research and specialized use cases |

These models inherit from the `Model` base class and specify `Resolution.FRAME` in their specifications, indicating they produce frame-level outputs.

**Sources:**
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:142-145]() (Protocol type checking)
- [CHANGELOG.md:183-186]() (Model mentions)
- High-level diagrams (references to model names)

### Inference with Segmentation Models

The `Inference` class applies trained segmentation models to audio using a sliding window approach with overlap-add aggregation.

```mermaid
graph TB
    InferenceClass["Inference<br/>src/pyannote/audio/core/inference.py"]
    
    subgraph "Initialization"
        Init["__init__()<br/>Configure window, duration, step"]
        PowersetConv["Setup powerset conversion<br/>skip_conversion parameter"]
    end
    
    subgraph "Sliding Window Processing"
        Slide["slide()<br/>Apply model with sliding window"]
        Chunks["Split audio into overlapping chunks"]
        Infer["infer()<br/>Forward pass in batches"]
        Convert["Powerset.to_multilabel()<br/>Convert to speaker labels"]
    end
    
    subgraph "Aggregation"
        Aggregate["aggregate()<br/>Overlap-add with Hamming window"]
        WarmUp["Handle warm_up regions"]
        Output["SlidingWindowFeature<br/>(frames, speakers)"]
    end
    
    InferenceClass --> Init
    Init --> PowersetConv
    PowersetConv --> Slide
    Slide --> Chunks
    Chunks --> Infer
    Infer --> Convert
    Convert --> Aggregate
    Aggregate --> WarmUp
    WarmUp --> Output
```

**Key Configuration:**

- `window="sliding"` [src/pyannote/audio/core/inference.py:105-115](): Use sliding window with aggregation (recommended for segmentation)
- `duration` [src/pyannote/audio/core/inference.py:117-124](): Chunk duration in seconds (defaults to training duration)
- `step` [src/pyannote/audio/core/inference.py:154-165](): Step between chunks (defaults to warm-up or 10% of duration)
- `skip_conversion=False` [src/pyannote/audio/core/inference.py:128-141](): Automatically convert powerset outputs to multi-label

**Sources:**
- [src/pyannote/audio/core/inference.py:46-416]()
- [src/pyannote/audio/core/inference.py:217-373]() (slide method)

## Embedding Models

Embedding models extract fixed-dimensional vector representations (embeddings) that capture speaker identity. These embeddings are used by clustering algorithms to group speech segments by speaker.

### Supported Embedding Backends

pyannote.audio supports multiple embedding model backends:

| Backend | Class | Description |
|---------|-------|-------------|
| **WeSpeaker (PyTorch)** | `WeSpeaker` | PyTorch-based WeSpeaker models (default, GPU-accelerated) |
| **WeSpeaker (ONNX)** | `ONNXWeSpeakerPretrainedSpeakerEmbedding` | ONNX runtime version (requires `onnxruntime` package) |
| **SpeechBrain** | `PretrainedSpeakerEmbedding` | SpeechBrain ECAPA-TDNN and other models |

```mermaid
graph TB
    subgraph "Embedding Model Wrappers"
        PSE["PretrainedSpeakerEmbedding<br/>Base class for pretrained embeddings"]
        WS["WeSpeaker<br/>PyTorch wrapper"]
        ONNXWS["ONNXWeSpeakerPretrainedSpeakerEmbedding<br/>ONNX runtime wrapper"]
        SB["SpeechBrain models<br/>Via PretrainedSpeakerEmbedding"]
    end
    
    subgraph "Model Loading"
        GetModel["get_model()<br/>Unified loading interface"]
        HF["Huggingface Hub<br/>Model repositories"]
        Local["Local files<br/>Checkpoints"]
    end
    
    GetModel --> HF
    GetModel --> Local
    HF --> PSE
    Local --> PSE
    PSE --> WS
    PSE --> ONNXWS
    PSE --> SB
```

**Default Embedding Model:**

The community speaker diarization pipeline uses:
- `"speechbrain/spkrec-ecapa-voxceleb@5c0be3875fda05e81f3c004ed8c7c06be308de1e"` [src/pyannote/audio/pipelines/speech_separation.py:131]()

**Sources:**
- [src/pyannote/audio/pipelines/speaker_verification.py]() (PretrainedSpeakerEmbedding class)
- [CHANGELOG.md:254]() (WeSpeaker PyTorch support)
- [CHANGELOG.md:273-275]() (ONNX rename)

### Embedding Extraction Process

When extracting embeddings during diarization, the pipeline:

1. Uses binary segmentation output to create speaker masks
2. Crops audio segments for each (chunk, speaker) pair
3. Applies the embedding model with temporal masking
4. Returns embeddings of shape `(num_chunks, num_speakers, dimension)`

```mermaid
graph LR
    subgraph "Input"
        Audio["Audio waveform"]
        Mask["Speaker mask<br/>(num_frames,)"]
    end
    
    subgraph "Embedding Extraction"
        Crop["Audio.crop()<br/>Extract relevant segment"]
        MaskedEmbed["PretrainedSpeakerEmbedding()<br/>Apply with mask"]
        Normalize["L2 normalization"]
    end
    
    subgraph "Output"
        Embedding["Speaker embedding<br/>(dimension,)"]
    end
    
    Audio --> Crop
    Mask --> Crop
    Crop --> MaskedEmbed
    MaskedEmbed --> Normalize
    Normalize --> Embedding
```

**Key Methods:**

- `get_embeddings()` [src/pyannote/audio/pipelines/speech_separation.py:248-397](): Batch extraction of embeddings for all speaker segments
- `iter_waveform_and_mask()` [src/pyannote/audio/pipelines/speech_separation.py:316-346](): Iterator over waveform chunks and corresponding masks
- `exclude_overlap` [src/pyannote/audio/pipelines/speech_separation.py:291-314](): Option to exclude overlapping speech when extracting embeddings

**Sources:**
- [src/pyannote/audio/pipelines/speech_separation.py:248-397]()
- [README.md:131]() (Default embedding model reference)

### Training Embedding Models

Embedding models are trained using supervised representation learning with the `SupervisedRepresentationLearningTaskMixin`.

```mermaid
graph TB
    subgraph "Embedding Task"
        Mixin["SupervisedRepresentationLearningTaskMixin<br/>src/pyannote/audio/tasks/embedding/mixins.py"]
        Setup["setup()<br/>Load per-speaker annotations"]
        TrainIter["train__iter__()<br/>Sample chunks per speaker"]
    end
    
    subgraph "Batch Construction"
        NumClasses["num_classes_per_batch<br/>Number of speakers per batch"]
        NumChunks["num_chunks_per_class<br/>Chunks per speaker"]
        BatchSize["batch_size = classes × chunks"]
    end
    
    subgraph "Training"
        Model["Model forward pass<br/>Extract embeddings"]
        LossFunc["Loss function<br/>Contrastive, triplet, etc."]
        Metric["Validation metrics<br/>EER, AUROC"]
    end
    
    Mixin --> Setup
    Setup --> TrainIter
    TrainIter --> NumClasses
    TrainIter --> NumChunks
    NumClasses --> BatchSize
    NumChunks --> BatchSize
    BatchSize --> Model
    Model --> LossFunc
    LossFunc --> Metric
```

**Training Configuration:**

The task organizes batches by sampling multiple chunks from multiple speakers:
- `batch_size = num_classes_per_batch × num_chunks_per_class` [src/pyannote/audio/tasks/embedding/mixins.py:48-76]()
- Chunk duration sampled randomly between `min_duration` and `duration` [src/pyannote/audio/tasks/embedding/mixins.py:147]()
- Speech turns selected with probability proportional to duration [src/pyannote/audio/tasks/embedding/mixins.py:164-174]()

**Validation:**

For speaker verification protocols:
- Evaluates on development trial pairs [src/pyannote/audio/tasks/embedding/mixins.py:246-274]()
- Computes cosine similarity between embeddings [src/pyannote/audio/tasks/embedding/mixins.py:291]()
- Metrics: Equal Error Rate (EER) and Binary AUROC [src/pyannote/audio/tasks/embedding/mixins.py:122-128]()

**Sources:**
- [src/pyannote/audio/tasks/embedding/mixins.py:43-303]()

## Integration in Pipelines

Segmentation and embedding models work together in the speaker diarization pipeline through carefully orchestrated stages.

```mermaid
graph TB
    subgraph "Pipeline Components"
        Pipeline["SpeakerDiarization Pipeline<br/>or SpeechSeparation Pipeline"]
        SegInf["_segmentation: Inference<br/>Segmentation model wrapper"]
        EmbModel["_embedding: PretrainedSpeakerEmbedding<br/>Embedding model wrapper"]
        Audio["_audio: Audio<br/>Audio I/O handler"]
    end
    
    subgraph "Processing Flow"
        GetSeg["get_segmentations()<br/>Apply segmentation model"]
        Binarize["binarize()<br/>Threshold + post-process"]
        GetEmb["get_embeddings()<br/>Extract embeddings per speaker"]
        Cluster["clustering()<br/>Assign speaker IDs"]
    end
    
    subgraph "Outputs"
        Diar["Diarization: Annotation"]
        Emb["Embeddings: np.ndarray"]
        Sep["Separation: SlidingWindowFeature"]
    end
    
    Pipeline --> SegInf
    Pipeline --> EmbModel
    Pipeline --> Audio
    
    SegInf --> GetSeg
    GetSeg --> Binarize
    Binarize --> GetEmb
    EmbModel --> GetEmb
    Audio --> GetEmb
    GetEmb --> Cluster
    
    Cluster --> Diar
    Cluster --> Emb
    GetSeg -.-> Sep
```

**Pipeline Methods:**

- `get_segmentations()` [src/pyannote/audio/pipelines/speech_separation.py:219-247](): Applies segmentation inference
- `get_embeddings()` [src/pyannote/audio/pipelines/speech_separation.py:248-397](): Batch extracts speaker embeddings
- `apply()` [src/pyannote/audio/pipelines/speech_separation.py:448-730](): Main entry point coordinating all stages

**Device Management:**

Models can be moved to GPU for acceleration:
```python
pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1")
pipeline.to(torch.device("cuda"))
```

Both segmentation and embedding models are automatically moved to the specified device [src/pyannote/audio/core/inference.py:169-180]().

**Sources:**
- [src/pyannote/audio/pipelines/speech_separation.py:61-734]()
- [README.md:41-42]() (GPU usage example)
- [CHANGELOG.md:15]() (Pipeline.cuda() convenience method)

## Model Specifications

All models define their specifications through the `Specifications` dataclass, which informs how the model should be trained and applied.

| Field | Segmentation Models | Embedding Models |
|-------|-------------------|------------------|
| `problem` | `MONO_LABEL_CLASSIFICATION` | `REPRESENTATION` |
| `resolution` | `FRAME` | `CHUNK` |
| `duration` | Training chunk duration (e.g., 10s) | Training chunk duration (e.g., 3s) |
| `classes` | List of speaker placeholders | List of speaker IDs |
| `powerset_max_classes` | Max simultaneous speakers (e.g., 2) | `None` |
| `permutation_invariant` | `True` | `False` |

**Sources:**
- [src/pyannote/audio/core/task.py:80-138]() (Specifications dataclass)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:254-262]() (Segmentation specs)
- [src/pyannote/audio/tasks/embedding/mixins.py:114-120]() (Embedding specs)

## Common Model Files

When loading pretrained models, the following files are typically found in model repositories:

| File | Purpose |
|------|---------|
| `pytorch_model.bin` | Model weights |
| `config.yaml` | Model configuration and hyperparameters |
| `lightning_logs/` | Training logs (when available) |

Models are loaded using the `Model.from_pretrained()` method, which handles downloading from Hugging Face Hub or loading from local paths. See [7.1](#7.1) for details on the unified loading mechanism.

**Sources:**
- [src/pyannote/audio/core/model.py]() (Model.from_pretrained implementation)
- [CHANGELOG.md:115]() (Hub integration improvements)

---

# Page: pyannoteAI Integration

# pyannoteAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/pyannote/audio/pipelines/pyannoteai/__init__.py](src/pyannote/audio/pipelines/pyannoteai/__init__.py)
- [src/pyannote/audio/pipelines/pyannoteai/local.py](src/pyannote/audio/pipelines/pyannoteai/local.py)
- [src/pyannote/audio/pipelines/pyannoteai/sdk.py](src/pyannote/audio/pipelines/pyannoteai/sdk.py)
- [src/pyannote/audio/pipelines/speaker_diarization.py](src/pyannote/audio/pipelines/speaker_diarization.py)
- [tests/io_test.py](tests/io_test.py)

</details>



This document explains the integration between `pyannote.audio` and pyannoteAI premium services. It covers the two deployment options: cloud-based processing via the SDK and on-premise processing using the Local package.

For information about the community open-source pipeline that runs entirely locally, see [Pipeline Overview and Workflow](#4.1). For details about the clustering algorithms, segmentation, and embedding models used in the community pipeline, see [Clustering Algorithms](#4.2) and [Segmentation and Embedding Models](#4.3).

## Purpose and Scope

pyannoteAI provides premium speaker diarization models that offer improved accuracy and processing speed compared to the community models. The integration allows users to switch from community models to premium models with minimal code changes while maintaining the same API interface.

This page documents:
- The `SDK` class for cloud-based processing
- The `Local` class for on-premise processing
- Authentication and configuration requirements
- Output format and compatibility with the standard pipeline
- Differences from the community pipeline

Sources: [README.md:58-82](), [CHANGELOG.md:54-64]()

## Architecture Overview

The following diagram shows how pyannoteAI integrations fit into the overall pipeline ecosystem:

```mermaid
graph TB
    User["User Code"]
    PipelineBase["Pipeline.from_pretrained()"]
    
    CommunityPipeline["SpeakerDiarization<br/>(Community Pipeline)"]
    SDKPipeline["SDK<br/>(Cloud API)"]
    LocalPipeline["Local<br/>(On-Premise)"]
    
    HFModels["Huggingface Hub<br/>Community Models"]
    PyannoteAICloud["pyannoteAI Cloud API<br/>dashboard.pyannote.ai"]
    PyannoteAILocal["pyannoteAI On-Premise<br/>Local Package"]
    
    DiarizeOutput["DiarizeOutput<br/>speaker_diarization<br/>exclusive_speaker_diarization<br/>speaker_embeddings"]
    
    User --> PipelineBase
    
    PipelineBase -->|"'pyannote/speaker-diarization-community-1'"| CommunityPipeline
    PipelineBase -->|"'pyannote/speaker-diarization-precision-2'"| SDKPipeline
    PipelineBase -->|"'pyannoteai/local-*'"| LocalPipeline
    
    CommunityPipeline --> HFModels
    SDKPipeline --> PyannoteAICloud
    LocalPipeline --> PyannoteAILocal
    
    CommunityPipeline --> DiarizeOutput
    SDKPipeline --> DiarizeOutput
    LocalPipeline --> DiarizeOutput
```

**Pipeline Selection Based on Model Identifier**

All three pipeline types are instantiated through the same `Pipeline.from_pretrained()` method, but route to different implementations based on the model identifier provided.

Sources: [src/pyannote/audio/pipelines/speaker_diarization.py:127-191](), [src/pyannote/audio/pipelines/pyannoteai/sdk.py:33-50](), [src/pyannote/audio/pipelines/pyannoteai/local.py:32-54]()

## SDK Integration (Cloud API)

### Class Definition

The `SDK` class wraps the official pyannoteAI cloud API client, enabling remote processing of audio files with premium models.

| Component | Location | Purpose |
|-----------|----------|---------|
| `SDK` | [src/pyannote/audio/pipelines/pyannoteai/sdk.py:33-133]() | Cloud API wrapper |
| `Client` | `pyannoteai.sdk` package | Official API client |
| `DiarizeOutput` | [src/pyannote/audio/pipelines/speaker_diarization.py:63-124]() | Standardized output format |

### Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant SDK
    participant Client["pyannoteai.sdk.Client"]
    participant CloudAPI["pyannoteAI Cloud API"]
    
    User->>SDK: apply(file, num_speakers)
    SDK->>Client: upload(file)
    Client->>CloudAPI: POST /upload
    CloudAPI-->>Client: media_url
    
    SDK->>Client: diarize(media_url, params)
    Client->>CloudAPI: POST /diarize
    CloudAPI-->>Client: job_id
    
    SDK->>Client: retrieve(job_id)
    Client->>CloudAPI: GET /jobs/{job_id}
    
    loop Until Complete
        CloudAPI-->>Client: job status
    end
    
    CloudAPI-->>Client: job_output
    SDK->>SDK: _deserialize(diarization)
    SDK-->>User: DiarizeOutput
```

**Cloud Processing Workflow**

The SDK handles upload, job submission, polling, and result deserialization transparently.

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:69-132]()

### Initialization and Configuration

The `SDK` class accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `"precision-2"` | pyannoteAI model identifier |
| `token` | `str \| None` | `None` | API key (uses `PYANNOTEAI_API_KEY` env var if not provided) |

Example initialization:
```python
# From README.md:64-78
from pyannote.audio import Pipeline

# Explicit token
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2", 
    token="PYANNOTEAI_API_KEY"
)

# Using environment variable
import os
os.environ["PYANNOTEAI_API_KEY"] = "your-api-key"
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2"
)
```

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:52-57](), [README.md:58-78]()

### Processing Parameters

The `SDK.apply()` method signature:

```python
def apply(
    self,
    file: AudioFile,
    num_speakers: int | None = None,
    min_speakers: int | None = None,
    max_speakers: int | None = None,
) -> DiarizeOutput
```

**Parameter Support Status**

| Parameter | Status | Notes |
|-----------|--------|-------|
| `file` | ✓ Supported | Path, file-like object, or dict with waveform |
| `num_speakers` | ✓ Supported | Forces exact speaker count |
| `min_speakers` | ⚠ Not supported | Passed but not yet honored by API |
| `max_speakers` | ⚠ Not supported | Passed but not yet honored by API |

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:69-107]()

### Deserialization

The SDK deserializes API responses into `pyannote.core.Annotation` objects:

```mermaid
graph LR
    APIResponse["API Response<br/>List[Dict]"]
    Deserialize["SDK._deserialize()"]
    Annotation["pyannote.core.Annotation"]
    DiarizeOutput["DiarizeOutput"]
    
    APIResponse -->|"diarization"| Deserialize
    APIResponse -->|"exclusiveDiarization"| Deserialize
    Deserialize -->|"speaker_diarization"| Annotation
    Deserialize -->|"exclusive_speaker_diarization"| Annotation
    Annotation --> DiarizeOutput
```

**Conversion from JSON to Annotation Objects**

Each turn in the JSON response is converted to a `Segment` with speaker label.

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:59-66](), [src/pyannote/audio/pipelines/pyannoteai/sdk.py:126-132]()

## Local Integration (On-Premise)

### Class Definition

The `Local` class wraps the pyannoteAI on-premise package for local processing with premium models.

| Component | Location | Purpose |
|-----------|----------|---------|
| `Local` | [src/pyannote/audio/pipelines/pyannoteai/local.py:32-127]() | On-premise wrapper |
| `pyannoteai.local.Pipeline` | External package | On-premise processing engine |

### Architecture Comparison

```mermaid
graph TB
    subgraph "SDK (Cloud)"
        SDKApply["SDK.apply()"]
        Upload["Client.upload()"]
        CloudProcess["Cloud Processing"]
        Retrieve["Client.retrieve()"]
    end
    
    subgraph "Local (On-Premise)"
        LocalApply["Local.apply()"]
        LocalPipeline["pyannoteai.local.Pipeline"]
        LocalProcess["Local Processing"]
    end
    
    subgraph "Shared Components"
        Deserialize["_deserialize()"]
        DiarizeOutput["DiarizeOutput"]
    end
    
    SDKApply --> Upload
    Upload --> CloudProcess
    CloudProcess --> Retrieve
    Retrieve --> Deserialize
    
    LocalApply --> LocalPipeline
    LocalPipeline --> LocalProcess
    LocalProcess --> Deserialize
    
    Deserialize --> DiarizeOutput
```

**Processing Location Difference**

The key architectural difference is where processing occurs: cloud vs. local machine.

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:69-132](), [src/pyannote/audio/pipelines/pyannoteai/local.py:65-127]()

### Initialization

The `Local` class requires only authentication:

```python
# From local.py docstring
from pyannote.audio.pipelines.pyannoteai.local import Local
pipeline = Local(token="{PYANNOTEAI_API_KEY}")
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `token` | `str \| None` | `None` | API key for license validation (uses `PYANNOTEAI_API_KEY` env var if not provided) |

Sources: [src/pyannote/audio/pipelines/pyannoteai/local.py:48-54]()

### Audio Input Handling

The `Local` class supports multiple audio input formats:

```mermaid
graph TD
    AudioFile["AudioFile<br/>(Dict-like)"]
    
    AudioPath["file['audio']<br/>Path to file"]
    WaveformDict["file['waveform']<br/>+ file['sample_rate']"]
    
    ProcessPath["_pipeline.diarize(path)"]
    ConvertNumpy["Convert torch to numpy<br/>if needed"]
    ProcessWaveform["_pipeline.diarize(waveform_dict)"]
    
    Result["DiarizeOutput"]
    
    AudioFile -->|"Has 'audio' key"| AudioPath
    AudioFile -->|"Has 'waveform' key"| WaveformDict
    
    AudioPath --> ProcessPath
    WaveformDict --> ConvertNumpy
    ConvertNumpy --> ProcessWaveform
    
    ProcessPath --> Result
    ProcessWaveform --> Result
```

**Flexible Audio Input Support**

The Local wrapper handles both file paths and pre-loaded waveforms.

Sources: [src/pyannote/audio/pipelines/pyannoteai/local.py:93-117]()

### Torch/Numpy Conversion

When processing in-memory waveforms, the `Local` class handles tensor format conversion:

```python
# From local.py:104-107
elif "waveform" in file:
    waveform = file["waveform"]
    if hasattr(waveform, "numpy"):
        waveform = waveform.numpy(force=True)
```

This ensures compatibility when the audio has been loaded by `pyannote.audio.Audio` which returns torch tensors, but the on-premise package expects numpy arrays.

Sources: [src/pyannote/audio/pipelines/pyannoteai/local.py:103-115]()

## Output Structure

### DiarizeOutput Dataclass

Both SDK and Local integrations return a `DiarizeOutput` instance, maintaining API compatibility with the community pipeline:

```mermaid
classDiagram
    class DiarizeOutput {
        +Annotation speaker_diarization
        +Annotation exclusive_speaker_diarization
        +ndarray speaker_embeddings
        +serialize() dict
    }
    
    class Annotation {
        +labels() list
        +itertracks() iterator
        +rename_labels() Annotation
    }
    
    DiarizeOutput --> Annotation : contains 2 instances
    DiarizeOutput --> "0..1" ndarray : optional embeddings
```

**Output Components**

| Field | Type | Description |
|-------|------|-------------|
| `speaker_diarization` | `Annotation` | Full diarization including overlapping speech |
| `exclusive_speaker_diarization` | `Annotation` | Simplified diarization without overlaps (for transcription alignment) |
| `speaker_embeddings` | `np.ndarray \| None` | One embedding per speaker (currently `None` for pyannoteAI) |

Sources: [src/pyannote/audio/pipelines/speaker_diarization.py:63-76]()

### Serialization

The `DiarizeOutput.serialize()` method converts the output to a JSON-serializable dictionary:

```python
# Structure from speaker_diarization.py:78-124
{
    'diarization': [
        {'start': 6.665, 'end': 7.165, 'speaker': 'SPEAKER_00'},
        {'start': 7.890, 'end': 9.123, 'speaker': 'SPEAKER_01'},
        ...
    ],
    'exclusive_diarization': [
        {'start': 6.665, 'end': 7.165, 'speaker': 'SPEAKER_00'},
        {'start': 7.890, 'end': 9.123, 'speaker': 'SPEAKER_01'},
        ...
    ]
}
```

Sources: [src/pyannote/audio/pipelines/speaker_diarization.py:78-124]()

### Exclusive vs Regular Diarization

```mermaid
gantt
    title Regular vs Exclusive Diarization
    dateFormat ss.SSS
    axisFormat %S.%Ls
    
    section Regular
    SPEAKER_00 : 00.000, 03.000
    SPEAKER_01 : 01.500, 04.500
    SPEAKER_00 : 04.000, 06.000
    
    section Exclusive
    SPEAKER_00 : 00.000, 01.500
    SPEAKER_01 : 01.500, 04.500
    SPEAKER_00 : 04.500, 06.000
```

**Key Difference**: Exclusive diarization removes overlaps, making it easier to align with transcription timestamps where each word is typically assigned to exactly one speaker.

Sources: [CHANGELOG.md:36-47](), [src/pyannote/audio/pipelines/speaker_diarization.py:68-70]()

## Comparison with Community Pipeline

### Feature Comparison

| Feature | Community Pipeline | SDK / Local |
|---------|-------------------|-------------|
| **Execution** | Local processing | Cloud (SDK) or Local (Local) |
| **Models** | Open-source Huggingface models | Premium pyannoteAI models |
| **Authentication** | Huggingface token | pyannoteAI API key |
| **Accuracy** | Baseline | Improved (see benchmarks) |
| **Speed** | Baseline | 2-3x faster (self-hosted) |
| **Speaker Embeddings** | ✓ Returned | ✗ Not returned currently |
| **Hooks** | ✓ Progress tracking supported | ✗ Not supported |
| **Customization** | Full pipeline control | Limited to API parameters |

Sources: [README.md:84-110](), [CHANGELOG.md:54-64]()

### Code Switching Example

```mermaid
graph LR
    Community["Community Pipeline"]
    Premium["Premium Pipeline"]
    
    Community -->|"Change one line"| Premium
    
    style Community fill:#e1f5ff
    style Premium fill:#ffe1f5
```

Switching from community to premium models requires changing only the model identifier:

```python
# Community
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="huggingface-access-token"
)

# Premium (SDK)
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2",
    token="pyannoteai-api-key"
)
```

Sources: [CHANGELOG.md:58-64](), [README.md:58-78]()

### Performance Benchmarks

The following table shows DER (Diarization Error Rate) improvements from the README:

| Dataset | Community-1 | Precision-2 | Improvement |
|---------|-------------|-------------|-------------|
| AISHELL-4 | 11.7% | 11.4% | -0.3% |
| AliMeeting (ch1) | 20.3% | 15.2% | -5.1% |
| AMI (IHM) | 17.0% | 12.9% | -4.1% |
| AMI (SDM) | 19.9% | 15.6% | -4.3% |
| AVA-AVD | 44.6% | 37.1% | -7.5% |
| CALLHOME | 26.7% | 16.6% | -10.1% |
| DIHARD 3 | 20.2% | 14.7% | -5.5% |
| Ego4D (dev) | 46.8% | 39.0% | -7.8% |
| MSDWild | 22.8% | 17.3% | -5.5% |

Sources: [README.md:84-103]()

### Processing Speed Comparison

For self-hosted deployment:

| Dataset | Community-1 | Precision-2 (Self-hosted) | Speed Improvement |
|---------|-------------|---------------------------|-------------------|
| AMI (IHM, ~1h files) | 31s per hour | 14s per hour | 2.2x faster |
| DIHARD 3 (~5min files) | 37s per hour | 14s per hour | 2.6x faster |

Tested on NVIDIA H100 80GB HBM3.

Sources: [README.md:105-110]()

## Authentication and Setup

### API Key Acquisition

```mermaid
sequenceDiagram
    participant User
    participant Dashboard["dashboard.pyannote.ai"]
    participant Credits["Credit System"]
    participant API["pyannoteAI API"]
    
    User->>Dashboard: Create account
    Dashboard-->>User: Account created
    
    User->>Dashboard: Generate API key
    Dashboard-->>User: PYANNOTEAI_API_KEY
    
    Dashboard->>Credits: Assign free credits
    Credits-->>User: Credits available
    
    User->>API: Use API with key
    API->>Credits: Consume credits
```

**Setup Steps**:
1. Visit `https://dashboard.pyannote.ai`
2. Create an account
3. Generate an API key
4. Receive free credits for initial usage

Sources: [README.md:60-61]()

### Environment Configuration

Both SDK and Local support environment variable configuration:

```python
# Option 1: Explicit token
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2",
    token="your-api-key-here"
)

# Option 2: Environment variable
import os
os.environ["PYANNOTEAI_API_KEY"] = "your-api-key-here"
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2"
)
```

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:56](), [src/pyannote/audio/pipelines/pyannoteai/local.py:53]()

## Usage Examples

### Basic Usage with SDK

```python
# From README.md
from pyannote.audio import Pipeline

pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2",
    token="PYANNOTEAI_API_KEY"
)

output = pipeline("audio.wav")  # runs on pyannoteAI servers

# Access results
for turn, speaker in output.speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")
```

Sources: [README.md:63-78]()

### Basic Usage with Local

```python
# From local.py docstring
from pyannote.audio.pipelines.pyannoteai.local import Local

pipeline = Local(token="{PYANNOTEAI_API_KEY}")
output = pipeline("/path/to/your/audio.wav")

# Same output structure as SDK
print(output.speaker_diarization)
print(output.exclusive_speaker_diarization)
```

Sources: [src/pyannote/audio/pipelines/pyannoteai/local.py:41-45]()

### Specifying Number of Speakers

```python
# Force exact speaker count
output = pipeline("audio.wav", num_speakers=3)

# Specify range (not yet supported for SDK/Local)
output = pipeline("audio.wav", min_speakers=2, max_speakers=5)
```

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:72-74](), [src/pyannote/audio/pipelines/pyannoteai/local.py:68-70]()

## Implementation Details

### Class Hierarchy

```mermaid
classDiagram
    class Pipeline {
        <<abstract>>
        +from_pretrained()
        +apply()
        +to(device)
    }
    
    class SpeakerDiarization {
        +_segmentation: Inference
        +_embedding: PretrainedSpeakerEmbedding
        +clustering: Clustering
        +apply()
    }
    
    class SDK {
        +_client: Client
        +model: str
        +apply()
        +_deserialize()
    }
    
    class Local {
        +_pipeline: pyannoteai.local.Pipeline
        +apply()
        +_deserialize()
    }
    
    Pipeline <|-- SpeakerDiarization
    Pipeline <|-- SDK
    Pipeline <|-- Local
    
    SDK --> Client : uses
    Local --> PyannoteAILocal : uses
```

**Pipeline Inheritance Structure**

All three pipeline implementations inherit from the base `Pipeline` class and implement the `apply()` method.

Sources: [src/pyannote/audio/pipelines/speaker_diarization.py:127](), [src/pyannote/audio/pipelines/pyannoteai/sdk.py:33](), [src/pyannote/audio/pipelines/pyannoteai/local.py:32]()

### Deserialization Logic

Both SDK and Local share identical deserialization logic:

```python
# From sdk.py:59-66 and local.py:56-63
def _deserialize(self, diarization: list[dict]) -> Annotation:
    annotation = Annotation()
    for t, turn in enumerate(diarization):
        segment = Segment(start=turn["start"], end=turn["end"])
        speaker = turn["speaker"]
        annotation[segment, t] = speaker
    return annotation.rename_tracks("string")
```

This converts the JSON list format from the API/package into `pyannote.core.Annotation` objects.

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:59-66](), [src/pyannote/audio/pipelines/pyannoteai/local.py:56-63]()

### Error Handling

The SDK wrapper propagates exceptions from the underlying client:

| Exception | Cause |
|-----------|-------|
| `PyannoteAIFailedJob` | Job processing failed |
| `PyannoteAICanceledJob` | Job was canceled |
| `HTTPError` | Other network/API errors |

Sources: [src/pyannote/audio/pipelines/pyannoteai/sdk.py:99-106]()

## Version History

Major changes related to pyannoteAI integration:

| Version | Date | Changes |
|---------|------|---------|
| 4.0.0 | 2025-09-29 | Initial pyannoteAI SDK wrapper |
| 4.0.2 | 2025-11-19 | Updated to return both regular and exclusive diarization |

Sources: [CHANGELOG.md:3-18](), [CHANGELOG.md:27-64]()

---

# Page: Speech Separation Pipeline

# Speech Separation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)

</details>



## Purpose and Scope

The Speech Separation Pipeline performs speaker-aware source separation, taking multi-speaker audio as input and producing separate audio channels for each detected speaker. This pipeline combines speaker diarization (detecting "who speaks when") with neural source separation to isolate individual speaker waveforms from overlapping speech.

For general speaker diarization without source separation, see [Speaker Diarization Pipeline](#4.1). For the underlying clustering algorithms, see [Clustering Algorithms](#4.3).

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:1-734]()

---

## Architecture Overview

The `SpeechSeparation` pipeline operates by applying a joint segmentation and separation model to audio, extracting speaker embeddings, clustering speakers across chunks, and reconstructing separated audio sources aligned with the diarization output.

### High-Level Pipeline Flow (apply method)

```mermaid
graph TD
    Audio["Input Audio"] --> GetSeg["SpeechSeparation.get_segmentations()"]
    GetSeg --> RawSeg["segmentations<br/>SlidingWindowFeature<br/>(num_chunks, num_frames, local_speakers)"]
    GetSeg --> RawSep["separations<br/>SlidingWindowFeature<br/>(num_chunks, num_samples, local_speakers)"]
    
    RawSeg --> Binarize["binarize()<br/>or identity if powerset"]
    Binarize --> BinSeg["binarized_segmentations<br/>SlidingWindowFeature"]
    
    BinSeg --> SpeakerCount["SpeakerDiarizationMixin.speaker_count()"]
    SpeakerCount --> Count["count<br/>(num_frames, 1)"]
    
    BinSeg --> GetEmb["SpeechSeparation.get_embeddings()"]
    GetEmb --> Emb["embeddings<br/>np.ndarray<br/>(num_chunks, local_speakers, dimension)"]
    
    Emb --> Clust["self.clustering()"]
    BinSeg --> Clust
    Clust --> HardClusters["hard_clusters<br/>(num_chunks, local_speakers)"]
    Clust --> Centroids["centroids<br/>(num_speakers, dimension)"]
    
    RawSeg --> Recon["SpeechSeparation.reconstruct()"]
    HardClusters --> Recon
    Count --> Recon
    Recon --> DiscDiar["discrete_diarization<br/>SlidingWindowFeature"]
    
    RawSep --> ReconSep["SpeechSeparation.reconstruct()"]
    HardClusters --> ReconSep
    Count --> ReconSep
    ReconSep --> ClustSep["clustered_separations"]
    ClustSep --> Agg["Inference.aggregate()"]
    Agg --> Sources["sources<br/>SlidingWindowFeature<br/>(num_frames, num_speakers)"]
    
    DiscDiar --> Leak["Leakage Removal<br/>if separation.leakage_removal"]
    Sources --> Leak
    Leak --> Norm["Peak Normalization"]
    Norm --> FinalSources["Final sources.data"]
    
    DiscDiar --> ToAnn["SpeakerDiarizationMixin.to_annotation()"]
    ToAnn --> Diar["diarization<br/>Annotation"]
    
    Diar --> Map["Label Mapping"]
    FinalSources --> Map
    Centroids --> Map
    Map --> Output["return diarization, sources<br/>(+ centroids if requested)"]
```

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:448-731]()

---

## Core Components

### Class Hierarchy

```mermaid
classDiagram
    class Pipeline {
        +from_pretrained()
        +to()
        +__call__()
    }
    
    class SpeakerDiarizationMixin {
        +speaker_count()
        +to_diarization()
        +to_annotation()
        +optimal_mapping()
    }
    
    class SpeechSeparation {
        -_segmentation: Inference
        -_embedding: PretrainedSpeakerEmbedding
        -_audio: Audio
        -clustering: Clustering
        +get_segmentations()
        +get_embeddings()
        +reconstruct()
        +apply()
    }
    
    class Inference {
        +model: Model
        +slide()
        +aggregate()
    }
    
    class PretrainedSpeakerEmbedding {
        +__call__()
        +metric: str
    }
    
    class Clustering {
        +__call__()
    }
    
    Pipeline <|-- SpeechSeparation
    SpeakerDiarizationMixin <|-- SpeechSeparation
    SpeechSeparation --> Inference
    SpeechSeparation --> PretrainedSpeakerEmbedding
    SpeechSeparation --> Clustering
```

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:61-139](), [src/pyannote/audio/pipelines/utils/__init__.py]()

### Internal Components

| Component | Type | Default | Purpose |
|-----------|------|---------|---------|
| `_segmentation` | `Inference` | `"pyannote/separation-ami-1.0"` | Joint segmentation and separation model |
| `_embedding` | `PretrainedSpeakerEmbedding` | `"speechbrain/spkrec-ecapa-voxceleb"` | Speaker embedding extractor |
| `_audio` | `Audio` | Configured to match embedding sample rate | Audio I/O handler |
| `clustering` | `Clustering` | `"AgglomerativeClustering"` | Speaker clustering algorithm |

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:127-196]()

---

## Processing Pipeline

### Step 1: Segmentation and Separation

The pipeline first applies a joint segmentation and separation model to the audio using sliding windows. The `get_segmentations()` method wraps the `_segmentation` inference object.

```mermaid
graph LR
    File["AudioFile"] --> GetSeg["SpeechSeparation.get_segmentations()"]
    GetSeg --> CheckCache{"self.training<br/>and CACHED_SEGMENTATION<br/>in file?"}
    CheckCache -->|Yes| UseCache["Return cached<br/>(segmentations, separations)"]
    CheckCache -->|No| CallInf["self._segmentation(file, hook)"]
    CallInf --> InferSlide["Inference.slide()<br/>with model"]
    InferSlide --> TupleOut["(segmentations, separations)<br/>tuple of SlidingWindowFeature"]
    TupleOut --> MaybeCache{"self.training?"}
    MaybeCache -->|Yes| StoreCache["file[CACHED_SEGMENTATION]<br/>= outputs"]
    MaybeCache -->|No| Return
    StoreCache --> Return["Return outputs"]
    UseCache --> Return
```

The `_segmentation` object is an `Inference` instance configured with:
- `duration`: Taken from model specifications
- `step`: `segmentation_step * duration` (default 10% overlap)
- `skip_aggregation=True`: Returns per-chunk outputs without aggregation
- `batch_size`: Configurable via `segmentation_batch_size`

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:219-247](), [src/pyannote/audio/pipelines/speech_separation.py:156-163]()

### Step 2: Embedding Extraction

Speaker embeddings are extracted from each (chunk, speaker) pair to enable speaker clustering across chunks. The `get_embeddings()` method processes all (chunk, speaker) combinations in batches.

```mermaid
graph TD
    BinarySeg["binary_segmentations<br/>SlidingWindowFeature"] --> CheckCache{"self.training<br/>and embeddings cached?"}
    CheckCache -->|Yes| RetCache["Return cached embeddings"]
    CheckCache -->|No| ExcludeOvlp{"exclude_overlap?"}
    
    ExcludeOvlp -->|Yes| CleanMask["clean_frames = sum < 2<br/>clean_segmentations = data * clean_frames"]
    ExcludeOvlp -->|No| UseAll["clean_segmentations = binary_segmentations"]
    
    CleanMask --> IterWave["iter_waveform_and_mask()"]
    UseAll --> IterWave
    File["AudioFile"] --> IterWave
    
    IterWave --> ForEach["For each (chunk, masks):"]
    ForEach --> CropAud["self._audio.crop(file, chunk)"]
    CropAud --> ForSpk["For each speaker mask:"]
    ForSpk --> CheckClean{"np.sum(clean_mask)<br/>> min_num_frames?"}
    CheckClean -->|Yes| UseCln["used_mask = clean_mask"]
    CheckClean -->|No| UseFull["used_mask = full mask"]
    UseCln --> YieldPair["yield (waveform, mask)"]
    UseFull --> YieldPair
    
    YieldPair --> Batch["batchify()<br/>batch_size pairs per batch"]
    Batch --> Stack["torch.vstack waveforms and masks"]
    Stack --> CallEmb["self._embedding(waveform_batch, masks=mask_batch)"]
    CallEmb --> EmbBatch["embedding_batch<br/>(batch_size, dimension)"]
    
    EmbBatch --> Collect["Collect all batches"]
    Collect --> Rear["rearrange()<br/>(c s) d -> c s d"]
    Rear --> FinalEmb["embeddings<br/>(num_chunks, local_speakers, dimension)"]
    
    FinalEmb --> MaybeCache{"self.training?"}
    MaybeCache -->|Yes| Cache["file['training_cache/embeddings']<br/>= dict with embeddings"]
    MaybeCache -->|No| Ret["Return embeddings"]
    Cache --> Ret
    RetCache --> Ret
```

Key features:
- `exclude_overlap=True`: Only uses non-overlapping speech for cleaner embeddings
- Falls back to full speech if non-overlapping regions are too short (`< min_num_samples`)
- Caches embeddings during training/optimization with threshold-aware invalidation
- Processes in batches for efficiency (controlled by `embedding_batch_size`)

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:249-397](), [src/pyannote/audio/pipelines/speech_separation.py:316-378]()

### Step 3: Clustering

Clustering assigns a global speaker identity to each local speaker in each chunk.

```mermaid
graph LR
    Embeddings["Embeddings<br/>(chunks, local_speakers, dim)"] --> Clustering["clustering()"]
    BinSeg["Binary Segmentations"] --> Clustering
    Params["num_speakers,<br/>min_speakers,<br/>max_speakers"] --> Clustering
    
    Clustering --> HardClusters["Hard Clusters<br/>(chunks, local_speakers)<br/>values: speaker IDs"]
    Clustering --> Centroids["Centroids<br/>(num_speakers, dimension)"]
```

The clustering step uses one of the available clustering algorithms (see [Clustering Algorithms](#4.3)) to group speaker embeddings across chunks.

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:547-558]()

### Step 4: Reconstruction

The reconstruction step builds the final diarization and separated sources by mapping clustered speakers back to the original segmentations and separations. The `reconstruct()` method is called twice: once for segmentations and once for separations.

**Reconstruction Algorithm:**

```mermaid
graph TD
    Input["segmentations: SlidingWindowFeature<br/>(num_chunks, num_frames, local_num_speakers)"] --> GetShape["num_chunks, num_frames, local_num_speakers = shape"]
    HardClust["hard_clusters<br/>(num_chunks, local_num_speakers)<br/>values: cluster IDs or -2"] --> GetShape
    
    GetShape --> NumClust["num_clusters = np.max(hard_clusters) + 1"]
    NumClust --> InitArray["clustered_segmentations<br/>= np.nan * np.zeros<br/>(num_chunks, num_frames, num_clusters)"]
    
    InitArray --> Loop["For c, (cluster, (chunk, segmentation)):"]
    Loop --> InnerLoop["For k in np.unique(cluster):"]
    InnerLoop --> SkipInactive{"k == -2?"}
    SkipInactive -->|Yes| Continue["continue (skip inactive)"]
    SkipInactive -->|No| MaxPool["clustered_segmentations[c, :, k]<br/>= np.max(segmentation[:, cluster == k], axis=1)"]
    MaxPool --> NextIter["Next iteration"]
    Continue --> NextIter
    
    NextIter --> Done{"All chunks processed?"}
    Done -->|No| InnerLoop
    Done -->|Yes| Return["Return SlidingWindowFeature<br/>(clustered_segmentations, sliding_window)"]
```

The reconstruction process:
1. Creates a NaN-filled array of shape `(num_chunks, num_frames, num_clusters)`
2. For each chunk and each cluster, takes the maximum activation across all local speakers assigned to that cluster
3. Inactive speakers (cluster ID `-2`) are skipped, leaving NaN values
4. Returns a `SlidingWindowFeature` with the same sliding window as the input

**Diarization Post-processing:**

```mermaid
graph TD
    ClustSeg["clustered_segmentations"] --> ToDiar["SpeakerDiarizationMixin.to_diarization(count)"]
    Count["count: instantaneous speaker count"] --> ToDiar
    ToDiar --> DiscDiar["discrete_diarization<br/>SlidingWindowFeature"]
    
    DiscDiar --> RemInact["Remove inactive speakers:<br/>active_speakers = sum > 0<br/>data = data[:, active_speakers]"]
    RemInact --> ToAnn["SpeakerDiarizationMixin.to_annotation(<br/>min_duration_off=segmentation.min_duration_off)"]
    ToAnn --> Annot["diarization: Annotation<br/>with integer labels 0, 1, 2, ..."]
```

**Separation Post-processing:**

```mermaid
graph TD
    ClustSep["clustered_separations<br/>from reconstruct()"] --> FrameDur["frame_duration<br/>= window.duration / num_frames"]
    FrameDur --> Frames["frames = SlidingWindow<br/>(step=frame_duration,<br/>duration=2*frame_duration)"]
    Frames --> Agg["Inference.aggregate(<br/>clustered_separations,<br/>frames=frames,<br/>hamming=True,<br/>missing=0.0,<br/>skip_average=True)"]
    Agg --> Sources["sources: SlidingWindowFeature"]
    
    Sources --> Pad["Pad to match num_speakers<br/>if needed"]
    Pad --> RemInact["Remove inactive speakers<br/>sources.data = data[:, active_speakers]"]
    
    RemInact --> Leak{"separation.leakage_removal?"}
    DiscDiar["discrete_diarization"] --> Leak
    Leak -->|Yes| Dilate["binary_dilation<br/>with asr_collar_frames"]
    Dilate --> Mult["sources.data *= dilated_activations"]
    Leak -->|No| Norm["Peak Normalization"]
    Mult --> Norm
    
    Norm --> NormCalc["sources.data /= <br/>(np.max(np.abs(data), axis=0) + 1e-8)"]
    NormCalc --> Final["Final sources"]
```

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:399-446](), [src/pyannote/audio/pipelines/speech_separation.py:586-668]()

### Leakage Removal

When `separation.leakage_removal` is enabled, the pipeline zeros out separated sources when the corresponding speaker is inactive, with optional collar preservation for ASR applications.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `separation.leakage_removal` | `bool` | Tunable | Enable/disable zeroing inactive speakers |
| `separation.asr_collar` | `float` | Tunable | Seconds to preserve before/after each turn |

**Implementation:**

```mermaid
graph TD
    LeakTrue{"self.separation.leakage_removal?"}
    LeakTrue -->|True| GetCollar["asr_collar_frames = int(<br/>model.num_frames(<br/>asr_collar * sample_rate))"]
    GetCollar --> CheckCollar{"asr_collar_frames > 0?"}
    
    CheckCollar -->|Yes| InitDilated["dilated_speaker_activations<br/>= np.zeros_like(discrete_diarization.data)"]
    InitDilated --> LoopSpk["For each speaker i:"]
    LoopSpk --> GetActiv["speaker_activation = data.T[i]<br/>non_silent = activation != 0"]
    GetActiv --> Dilate["dilated_non_silent = binary_dilation(<br/>non_silent,<br/>structure=[True] * (2 * asr_collar_frames))"]
    Dilate --> Store["dilated_speaker_activations.T[i]<br/>= dilated_non_silent.astype(np.int8)"]
    Store --> NextSpk["Next speaker"]
    NextSpk --> DoneSpk{"All speakers?"}
    DoneSpk -->|No| LoopSpk
    DoneSpk -->|Yes| Wrap["dilated_speaker_activations<br/>= SlidingWindowFeature(data, window)"]
    
    CheckCollar -->|No| UseDirect["Use discrete_diarization directly"]
    UseDirect --> Wrap
    Wrap --> Align["dilated_activations<br/>= dilated_speaker_activations.align(sources)"]
    Align --> Multiply["sources.data = sources.data<br/>* dilated_activations.data"]
    
    LeakTrue -->|False| Skip["Skip leakage removal"]
    Multiply --> Continue["Continue processing"]
    Skip --> Continue
```

The collar is implemented using `scipy.ndimage.binary_dilation` with a structure of `[True] * (2 * asr_collar_frames)`, which extends each speaker turn by `asr_collar_frames` on both sides. This prevents abrupt cutting of speech that might affect ASR performance.

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:630-655](), [src/pyannote/audio/pipelines/speech_separation.py:51]() (binary_dilation import)

---

## Configuration and Hyperparameters

### Instantiation Parameters

```python
SpeechSeparation(
    segmentation="pyannote/separation-ami-1.0",
    segmentation_step=0.1,
    embedding="speechbrain/spkrec-ecapa-voxceleb@5c0be38...",
    embedding_exclude_overlap=False,
    clustering="AgglomerativeClustering",
    embedding_batch_size=1,
    segmentation_batch_size=1,
    der_variant={"collar": 0.0, "skip_overlap": False},
    token=None,
    cache_dir=None,
)
```

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:127-139]()

### Tunable Hyperparameters

The pipeline exposes these hyperparameters for optimization:

| Hyperparameter | Type | Range | Description |
|----------------|------|-------|-------------|
| `segmentation.min_duration_off` | `float` | [0.0, 1.0] | Fill speaker gaps shorter than this (seconds) |
| `segmentation.threshold` | `float` | [0.1, 0.9] | Speaker activity threshold (non-powerset models only) |
| `clustering.method` | `str` | - | Linkage method for agglomerative clustering |
| `clustering.min_cluster_size` | `int` | - | Minimum number of embeddings per cluster |
| `clustering.threshold` | `float` | - | Distance threshold to stop merging clusters |
| `separation.leakage_removal` | `bool` | [True, False] | Enable source zeroing when inactive |
| `separation.asr_collar` | `float` | [0.0, 1.0] | Collar duration for leakage removal (seconds) |

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:165-196]()

---

## Usage

### Basic Usage

```python
from pyannote.audio import Pipeline

# Load the pipeline
pipeline = Pipeline.from_pretrained("pyannote/speech-separation-ami-1.0")

# Apply to audio file
diarization, sources = pipeline("audio.wav")

# diarization: Annotation with speaker labels and timestamps
# sources: SlidingWindowFeature with shape (num_frames, num_speakers)
```

**Sources:** [README.md:169-179]()

### With Speaker Constraints

```python
# Known number of speakers
diarization, sources = pipeline("audio.wav", num_speakers=4)

# Speaker range
diarization, sources = pipeline("audio.wav", min_speakers=2, max_speakers=10)
```

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:96-100]()

### With Embeddings

```python
# Get speaker embeddings (centroids) along with outputs
diarization, sources, embeddings = pipeline(
    "audio.wav", 
    return_embeddings=True
)

# embeddings: (num_speakers, dimension) array
# embeddings[i] corresponds to diarization.labels()[i]
```

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:469-489](), [src/pyannote/audio/pipelines/speech_separation.py:707-729]()

### Accessing Separated Audio

The `sources` output is a `SlidingWindowFeature` containing the separated waveforms:

```python
diarization, sources = pipeline("audio.wav")

# sources.data has shape (num_frames, num_speakers)
# Each column is a separated speaker waveform

# Speaker labels are aligned with diarization
for label in diarization.labels():
    speaker_idx = list(diarization.labels()).index(label)
    speaker_waveform = sources.data[:, speaker_idx]
    # Save or process speaker_waveform
```

The separated sources are peak-normalized to prevent clipping and aligned with the diarization speaker labels.

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:656-705]()

---

## Implementation Details

### Model Requirements

The segmentation model used by `SpeechSeparation` must be a multi-task model that produces two outputs when called by `Inference`:

1. **Segmentations**: Frame-level speaker activity probabilities
   - Shape: `(num_chunks, num_frames, local_num_speakers)`
   - Type: `SlidingWindowFeature`
   - Values: Probability scores (0 to 1) for each speaker at each frame

2. **Separations**: Time-domain separated audio sources
   - Shape: `(num_chunks, num_samples, local_num_speakers)`
   - Type: `SlidingWindowFeature`
   - Values: Waveform amplitudes for separated sources

This dual output is achieved by joint training tasks like `PixIT` (defined in [src/pyannote/audio/tasks/separation/pixit.py]()) paired with models like `ToTaToNet` (defined in [src/pyannote/audio/models/separation/totatonet.py]()). The default pretrained model is `"pyannote/separation-ami-1.0"`.

The `_segmentation` inference object is configured with `skip_aggregation=True` so that it returns per-chunk outputs as a tuple of two `SlidingWindowFeature` objects rather than aggregating them into a single timeline.

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:156-162](), [src/pyannote/audio/pipelines/speech_separation.py:219-247](), [CHANGELOG.md:184-186]()

### Memory and Performance

The pipeline includes several optimizations:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Segmentation caching | Avoid recomputation during optimization | `CACHED_SEGMENTATION` file key |
| Embedding caching | Reuse embeddings across threshold changes | `training_cache/embeddings` file key |
| Batch processing | Process multiple chunks simultaneously | `embedding_batch_size`, `segmentation_batch_size` |
| Overlap-add aggregation | Smooth transitions between chunks | Hamming window in `Inference.aggregate()` |

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:238-243](), [src/pyannote/audio/pipelines/speech_separation.py:278-395]()

### Speaker Label Mapping

The pipeline performs label mapping to ensure outputs have meaningful speaker labels and aligned ordering across diarization, sources, and centroids.

```mermaid
graph TD
    Diar["diarization: Annotation<br/>with integer labels 0, 1, 2, ..."] --> CheckRef{"file['annotation']<br/>exists?"}
    
    CheckRef -->|Yes| OptMap["self.optimal_mapping(<br/>file['annotation'],<br/>diarization,<br/>return_mapping=True)"]
    OptMap --> GetMap["_, mapping = result"]
    GetMap --> AddMissing["Add missing hypothesis speakers:<br/>mapping = {key: mapping.get(key, key)<br/>for key in diarization.labels()}"]
    
    CheckRef -->|No| GenMap["Generate SPEAKER_XX labels:<br/>mapping = {label: expected_label<br/>for label, expected_label<br/>in zip(diarization.labels(), self.classes())}"]
    
    AddMissing --> ApplyRename["diarization = diarization.rename_labels(<br/>mapping=mapping)"]
    GenMap --> ApplyRename
    
    ApplyRename --> InvMap["inverse_mapping = {label: index<br/>for index, label in mapping.items()}"]
    Sources["sources.data<br/>(num_frames, num_speakers)"] --> Reorder["sources.data = sources.data[<br/>:, [inverse_mapping[label]<br/>for label in diarization.labels()]]"]
    InvMap --> Reorder
    
    Centroids["centroids<br/>(num_speakers, dimension)"] --> ReorderCent["centroids = centroids[<br/>[inverse_mapping[label]<br/>for label in diarization.labels()]]"]
    InvMap --> ReorderCent
    
    Reorder --> Output["Aligned outputs:<br/>diarization labels, sources columns,<br/>and centroid rows all match"]
    ReorderCent --> Output
```

The `self.classes()` generator yields `"SPEAKER_00"`, `"SPEAKER_01"`, etc., providing human-readable labels when no reference is available.

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:673-729](), [src/pyannote/audio/pipelines/speech_separation.py:209-213]()

### Corner Cases

The pipeline handles several edge cases robustly:

| Case | Detection | Handling | Code Location |
|------|-----------|----------|---------------|
| **No speakers detected** | `np.nanmax(count.data) == 0.0` | Return empty `Annotation` and `None` sources | [speech_separation.py:529-534]() |
| **More speakers than max** | `num_different_speakers > max_speakers` | Warn user, cap `count.data` to `max_speakers` | [speech_separation.py:563-584]() |
| **Fewer speakers than min** | `num_different_speakers < min_speakers` | Warn user about potential short audio | [speech_separation.py:563-579]() |
| **Inactive speakers** | `np.sum(binarized_segmentations.data, axis=1) == 0` | Mark with cluster ID `-2`, skip in reconstruction | [speech_separation.py:589-592]() |
| **Source count mismatch** | `num_speakers > num_sources` after aggregation | Pad `sources.data` with zeros | [speech_separation.py:619-624]() |
| **Centroid count mismatch** | `len(diarization.labels()) > centroids.shape[0]` | Pad `centroids` with zeros | [speech_separation.py:718-722]() |
| **OracleClustering without embeddings** | `self.klustering == "OracleClustering"` and not `return_embeddings` | Skip embedding extraction, `centroids=None` | [speech_separation.py:536-545]() |

**Edge Case Examples:**

**No speakers detected:**
```python
# Returns:
# diarization = Annotation(uri=file["uri"])  # empty
# sources = None
# embeddings = np.zeros((0, dimension))  # if return_embeddings=True
```

**Inactive speaker handling:**
```python
# In hard_clusters array:
# [-2, 0, 1]  means: speaker 0 inactive, speaker 1 is cluster 0, speaker 2 is cluster 1
# These -2 values are skipped in reconstruct(), leaving NaN in output
```

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:528-534](), [src/pyannote/audio/pipelines/speech_separation.py:563-584](), [src/pyannote/audio/pipelines/speech_separation.py:589-604](), [src/pyannote/audio/pipelines/speech_separation.py:619-624](), [src/pyannote/audio/pipelines/speech_separation.py:716-722]()

---

## Related Components

- **Inference System** ([3.3](#3.3)): The `Inference` class handles sliding window processing and aggregation
- **Speaker Diarization Pipeline** ([4.1](#4.1)): Similar structure but without source separation
- **Clustering Algorithms** ([4.3](#4.3)): Provides various speaker clustering methods
- **Audio Processing and I/O** ([3.2](#3.2)): The `Audio` class handles waveform loading and cropping

---

## References

The speech separation pipeline is based on the PixIT method:

> Joonas Kalda, Clément Pagés, Ricard Marxer, Tanel Alumäe, and Hervé Bredin.
> "PixIT: Joint Training of Speaker Diarization and Speech Separation from Real-world Multi-speaker Recordings"
> Odyssey 2024. https://arxiv.org/abs/2403.02288

**Sources:** [src/pyannote/audio/pipelines/speech_separation.py:120-124](), [CHANGELOG.md:177-179]()

---

# Page: Tasks

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [notebook/example.ipynb](notebook/example.ipynb)
- [notebook/inference.ipynb](notebook/inference.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/__init__.py](src/pyannote/audio/tasks/__init__.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/data/empty.wav](tests/data/empty.wav)
- [tests/inference_test.py](tests/inference_test.py)
- [tests/tasks/test_reproducibility.py](tests/tasks/test_reproducibility.py)
- [tests/test_train.py](tests/test_train.py)

</details>



This page documents the Task system in pyannote.audio, which defines how various audio processing problems are structured and solved. A task is the combination of a machine learning problem and a dataset protocol. Tasks handle data preparation, training sample generation, loss functions, and evaluation metrics.

For information about the Models that use these tasks, see [Models](#4).

## Core Task Components

The task system is built around the base `Task` class which extends PyTorch Lightning's `LightningDataModule`.

```mermaid
classDiagram
    class Task {
        +protocol: Protocol
        +specifications: Specifications
        +prepare_data()
        +setup()
        +train_dataloader()
        +val_dataloader()
        +training_step()
        +validation_step()
        +default_metric()
        +default_loss()
    }
    
    class Specifications {
        +problem: Problem
        +resolution: Resolution
        +duration: float
        +min_duration: float
        +warm_up: Tuple
        +classes: List
        +powerset_max_classes: int
        +permutation_invariant: bool
    }
    
    class Problem {
        <<enumeration>>
        BINARY_CLASSIFICATION
        MONO_LABEL_CLASSIFICATION
        MULTI_LABEL_CLASSIFICATION
        REPRESENTATION
        REGRESSION
    }
    
    class Resolution {
        <<enumeration>>
        FRAME
        CHUNK
    }
    
    Task --> Specifications: "defines"
    Specifications --> Problem: "uses"
    Specifications --> Resolution: "uses"
```

Sources: [pyannote/audio/core/task.py:56-873]()

### Problem Types

Tasks in pyannote.audio address different types of machine learning problems:

- **BINARY_CLASSIFICATION**: Binary decisions (e.g., speech vs. non-speech)
- **MONO_LABEL_CLASSIFICATION**: Single class selection from multiple options
- **MULTI_LABEL_CLASSIFICATION**: Multiple classes can be active simultaneously
- **REPRESENTATION**: Learning embeddings or representations
- **REGRESSION**: Predicting continuous values

### Resolution Types

Tasks can operate at two different temporal resolutions:

- **FRAME**: Model outputs predictions for each frame in a sequence
- **CHUNK**: Model outputs a single prediction for the entire audio chunk

### Specifications

Each task defines its specifications through the `Specifications` dataclass, which includes:

| Property | Description |
|----------|-------------|
| `problem` | Type of machine learning problem |
| `resolution` | Frame or chunk level |
| `duration` | Chunk duration in seconds |
| `min_duration` | Minimum chunk duration (for variable-length chunks) |
| `warm_up` | Duration at start/end of chunk used for model warm-up but ignored for loss computation |
| `classes` | List of class labels |
| `powerset_max_classes` | Maximum simultaneous classes for powerset classification |
| `permutation_invariant` | Whether classes are permutation-invariant (e.g., in diarization) |

Sources: [pyannote/audio/core/task.py:79-136]()

## Task Hierarchy

pyannote.audio implements a hierarchy of task types:

```mermaid
classDiagram
    class Task {
        +protocol: Protocol
        +specifications: Specifications
        +prepare_data()
        +setup()
    }
    
    class SegmentationTask {
        +prepare_chunk()
        +default_metric()
        +train__iter__helper()
    }
    
    class SupervisedRepresentationLearningTaskMixin {
        +num_classes_per_batch
        +num_chunks_per_class
        +train__iter__()
        +training_step()
    }
    
    class VoiceActivityDetection {
        +specifications
        +prepare_chunk()
    }
    
    class OverlappedSpeechDetection {
        +specifications
        +prepare_chunk()
    }
    
    class SpeakerDiarization {
        +specifications
        +prepare_chunk()
        +segmentation_loss()
    }
    
    class MultiLabelSegmentation {
        +specifications
        +prepare_chunk()
    }
    
    Task <|-- SegmentationTask
    Task <|-- SupervisedRepresentationLearningTaskMixin
    SegmentationTask <|-- VoiceActivityDetection
    SegmentationTask <|-- OverlappedSpeechDetection
    SegmentationTask <|-- SpeakerDiarization
    SegmentationTask <|-- MultiLabelSegmentation
```

Sources: 
- [pyannote/audio/tasks/segmentation/mixins.py:45-448]()
- [pyannote/audio/tasks/embedding/mixins.py:43-303]()

## Segmentation Tasks

Segmentation tasks involve classifying each frame of an audio chunk, producing a temporal sequence of predictions.

### Voice Activity Detection (VAD)

Voice activity detection is a binary segmentation task that detects speech regions in an audio recording. A frame is marked as "speech" if at least one speaker is active.

```python
self.specifications = Specifications(
    problem=Problem.BINARY_CLASSIFICATION,
    resolution=Resolution.FRAME,
    duration=self.duration,
    min_duration=self.min_duration,
    warm_up=self.warm_up,
    classes=["speech"],
)
```

Sources: [pyannote/audio/tasks/segmentation/voice_activity_detection.py:35-192]()

### Overlapped Speech Detection (OSD)

Overlapped speech detection is a binary segmentation task that detects regions where multiple speakers are talking simultaneously. It uses the same structure as VAD but with the "overlap" class.

```python
self.specifications = Specifications(
    problem=Problem.BINARY_CLASSIFICATION,
    resolution=Resolution.FRAME,
    duration=self.duration,
    min_duration=self.min_duration,
    warm_up=self.warm_up,
    classes=["overlap"],
)
```

Sources: [pyannote/audio/tasks/segmentation/overlapped_speech_detection.py:36-212]()

### Speaker Diarization

Speaker diarization determines "who spoke when" in an audio recording, handling overlapping speech. It supports both multi-label classification (each speaker is a binary decision) and powerset classification (combinations of speakers are treated as distinct classes).

```python
self.specifications = Specifications(
    problem=Problem.MULTI_LABEL_CLASSIFICATION,  # or MONO_LABEL_CLASSIFICATION with powerset
    resolution=Resolution.FRAME,
    duration=self.duration,
    min_duration=self.min_duration,
    warm_up=self.warm_up,
    classes=[f"speaker#{i+1}" for i in range(self.max_speakers_per_chunk)],
    powerset_max_classes=self.max_speakers_per_frame,
    permutation_invariant=True,
)
```

The diarization task handles the permutation-invariant nature of speaker labels (speaker identities can be swapped without changing the diarization result) and provides specialized loss functions for this problem.

Sources: [pyannote/audio/tasks/segmentation/speaker_diarization.py:61-907]()

### Multi-Label Segmentation

Multi-label segmentation is a generic task for detecting temporal intervals when specific audio classes are active. It supports applications like speaker tracking, gender classification, or audio event detection.

```python
self.specifications = Specifications(
    classes=self.prepared_data["classes-list"],
    problem=Problem.MULTI_LABEL_CLASSIFICATION,
    resolution=Resolution.FRAME,
    duration=self.duration,
    min_duration=self.min_duration,
    warm_up=self.warm_up,
)
```

Sources: [pyannote/audio/tasks/segmentation/multilabel.py:40-407]()

## Embedding Tasks

Embedding tasks involve learning representations for audio chunks. They typically use a `SupervisedRepresentationLearningTaskMixin` which specializes in creating batches with multiple examples per class.

```python
self.specifications = Specifications(
    problem=Problem.REPRESENTATION,
    resolution=Resolution.CHUNK,
    duration=self.duration,
    min_duration=self.min_duration,
    classes=sorted(self._train),
)
```

These tasks are structured differently from segmentation tasks as they typically:
1. Work at the chunk level rather than frame level
2. Use specialized loss functions like contrastive or triplet loss
3. Balance the number of examples per class during training

Sources: [pyannote/audio/tasks/embedding/mixins.py:43-303]()

## Task-Model Relationship

Tasks work closely with Models in pyannote.audio. The relationship flow is:

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Task
    participant Protocol
    
    User->>Model: Create model
    User->>Task: Create task(protocol)
    User->>Model: model.task = task
    Model->>Task: Access specifications
    Model->>Model: Build task-dependent layers
    
    User->>Model: Train model
    Model->>Task: train_dataloader()
    Task->>Protocol: Load audio and annotations
    Task->>Task: prepare_chunk()
    Task-->>Model: Training batches
    
    Model->>Task: training_step(batch)
    Task->>Task: Calculate loss
    Task-->>Model: Loss value
    
    Model->>Task: validation_step(batch)
    Task->>Task: Calculate metrics
    Task-->>Model: Validation metrics
```

Key interactions include:
1. A Task is assigned to a Model using `model.task = task`
2. The Model uses the Task's specifications to build task-dependent layers
3. The Task provides data loaders for training and validation
4. The Task defines loss functions and metrics for training and evaluation

Sources: 
- [pyannote/audio/core/model.py:76-704]()
- [pyannote/audio/core/task.py:188-873]()

## Task Data Processing

Tasks handle the flow of data from raw audio to model input/output:

1. **Protocol Loading**: Load audio files and annotations from a database protocol
2. **Data Preparation**: Process and cache metadata to disk for efficient reuse
3. **Chunk Preparation**: Extract audio chunks and corresponding annotations
4. **Batch Generation**: Create batches of input/output pairs for training
5. **Model Training**: Define loss functions and metrics for model training

The `prepare_data()` method processes the protocol data and caches it to disk, while `setup()` loads this cached data. For training, `train__iter__()` generates training samples, and for validation, `val__getitem__()` provides validation samples.

Sources: [pyannote/audio/core/task.py:308-607](), [pyannote/audio/core/task.py:624-640]()

## Creating Custom Tasks

To implement a custom task, you typically:

1. Subclass the appropriate base task (e.g., `SegmentationTask`)
2. Define the task specifications in the constructor
3. Implement the `prepare_chunk` method to create training/validation samples
4. Optionally override `training_step` and `validation_step` for custom training logic

The most important method to implement is `prepare_chunk`, which extracts an audio chunk and creates the corresponding target annotation:

```python
def prepare_chunk(self, file_id: int, start_time: float, duration: float):
    """
    Parameters
    ----------
    file_id : int
        File index in the prepared data
    start_time : float
        Start time of the chunk
    duration : float
        Duration of the chunk
        
    Returns
    -------
    sample : dict
        Dictionary with X (waveform), y (target), and meta (metadata)
    """
    # Implementation specific to your task
```

This method is called for both training and validation samples and is essential for telling the model what to predict for a given audio input.

---

# Page: Segmentation Tasks

# Segmentation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)

</details>



This page documents the segmentation tasks available in pyannote.audio. Segmentation tasks are responsible for frame-wise classification of audio recordings, providing the foundation for tasks like voice activity detection, speaker diarization, and overlapped speech detection. For information about embedding tasks that extract speaker representations, see [Embedding Tasks](#5.2).

## Overview of Segmentation Tasks

Segmentation tasks in pyannote.audio are frame-wise classification tasks that analyze audio recordings to detect specific patterns or events. These tasks share a common architecture based on the `SegmentationTask` class, which inherits from the core `Task` class.

```mermaid
classDiagram
    class Task {
        +prepare_data()
        +setup()
        +train_dataloader()
        +val_dataloader()
        +training_step()
        +validation_step()
    }
    
    class SegmentationTask {
        +train__iter__()
        +prepare_chunk()
        +collate_fn()
        +default_metric()
        +validation_step()
    }
    
    class VoiceActivityDetection {
        +prepare_chunk()
        +specifications: BINARY_CLASSIFICATION
    }
    
    class OverlappedSpeechDetection {
        +prepare_chunk()
        +specifications: BINARY_CLASSIFICATION
    }
    
    class SpeakerDiarization {
        +prepare_chunk()
        +specifications: MULTI_LABEL or MONO_LABEL
        +segmentation_loss()
        +voice_activity_detection_loss()
    }
    
    class MultiLabelSegmentation {
        +prepare_chunk()
        +specifications: MULTI_LABEL_CLASSIFICATION
    }
    
    Task <|-- SegmentationTask
    SegmentationTask <|-- VoiceActivityDetection
    SegmentationTask <|-- OverlappedSpeechDetection
    SegmentationTask <|-- SpeakerDiarization
    SegmentationTask <|-- MultiLabelSegmentation
```

Sources: [pyannote/audio/tasks/segmentation/mixins.py:44-449](), [pyannote/audio/core/task.py:188-873]()

## Task Specifications

Each segmentation task is defined by its specifications, which describe the type of problem, resolution, and other key properties. These are encapsulated in the `Specifications` class.

```mermaid
classDiagram
    class Specifications {
        +problem: Problem
        +resolution: Resolution
        +duration: float
        +min_duration: float
        +warm_up: (float, float)
        +classes: List[str]
        +powerset_max_classes: int
        +permutation_invariant: bool
    }

    class Problem {
        <<enumeration>>
        BINARY_CLASSIFICATION
        MONO_LABEL_CLASSIFICATION
        MULTI_LABEL_CLASSIFICATION
        REPRESENTATION
        REGRESSION
    }

    class Resolution {
        <<enumeration>>
        FRAME
        CHUNK
    }

    Specifications --> Problem
    Specifications --> Resolution
```

Sources: [pyannote/audio/core/task.py:79-136]()

## Segmentation Task Types

pyannote.audio provides several specialized segmentation tasks:

| Task | Problem Type | Description | Key Parameters |
|------|-------------|-------------|----------------|
| Voice Activity Detection | Binary Classification | Detects speech regions in audio | `duration`, `warm_up`, `balance` |
| Overlapped Speech Detection | Binary Classification | Detects when multiple speakers overlap | `duration`, `warm_up`, `overlap` |
| Speaker Diarization | Multi-label or Mono-label with Powerset | Determines "who spoke when" | `max_speakers_per_chunk`, `max_speakers_per_frame` |
| Multi-Label Segmentation | Multi-label Classification | Generic task for detecting arbitrary audio classes | `classes`, `duration`, `warm_up` |

### Voice Activity Detection

Voice Activity Detection (VAD) is a binary classification task that aims to detect speech regions in an audio recording. Each frame in the output is labeled as either containing speech (1) or not (0).

```python
vad_task = VoiceActivityDetection(
    protocol,
    duration=2.0,
    warm_up=0.5,
    batch_size=32
)
```

Sources: [pyannote/audio/tasks/segmentation/voice_activity_detection.py:35-192]()

### Overlapped Speech Detection

Overlapped Speech Detection (OSD) works similarly to VAD but specifically detects regions where multiple speakers are active simultaneously.

```python
osd_task = OverlappedSpeechDetection(
    protocol,
    duration=2.0,
    warm_up=0.5,
    overlap={"probability": 0.5, "snr_min": 0.0, "snr_max": 10.0},
    batch_size=32
)
```

Sources: [pyannote/audio/tasks/segmentation/overlapped_speech_detection.py:36-213]()

### Speaker Diarization

Speaker Diarization is a task to determine who spoke when in an audio recording. It can be formulated as either a multi-label classification problem (where multiple speakers can be active simultaneously) or as a mono-label classification with powerset approach (where each combination of speakers is treated as a separate class).

```python
sd_task = SpeakerDiarization(
    protocol,
    duration=2.0,
    warm_up=0.5,
    max_speakers_per_chunk=4,
    max_speakers_per_frame=2,  # Enables powerset approach
    batch_size=32
)
```

Sources: [pyannote/audio/tasks/segmentation/speaker_diarization.py:61-908]()

### Multi-Label Segmentation

Multi-Label Segmentation is a generic task for detecting arbitrary audio classes, where multiple classes can be active simultaneously.

```python
ml_task = MultiLabelSegmentation(
    protocol,
    classes=["speech", "music", "noise"],
    duration=2.0,
    warm_up=0.5,
    batch_size=32
)
```

Sources: [pyannote/audio/tasks/segmentation/multilabel.py:40-407]()

## Data Flow in Segmentation Tasks

The following diagram illustrates the data flow in segmentation tasks:

```mermaid
flowchart TD
    A["Audio Protocol"] --> B["prepare_data()"]
    B --> C["setup()"]
    C --> D["train_dataloader()/val_dataloader()"]
    D --> E["train__iter__()/val__getitem__()"]
    E --> F["prepare_chunk()"]
    F --> G["collate_fn()"]
    G --> H["training_step()/validation_step()"]
    H --> I["Model Forward Pass"]
    I --> J["Loss Computation"]
    J --> K["Metric Evaluation"]

    subgraph "Data Preparation"
        B
        C
    end

    subgraph "Data Loading"
        D
        E
        F
        G
    end

    subgraph "Training/Validation"
        H
        I
        J
        K
    end
```

Sources: [pyannote/audio/tasks/segmentation/mixins.py:87-160](), [pyannote/audio/tasks/segmentation/mixins.py:213-264](), [pyannote/audio/tasks/segmentation/mixins.py:302-312]()

## Key Components

### The `prepare_chunk` Method

All segmentation tasks must implement a `prepare_chunk` method, which is responsible for preparing an audio chunk and its corresponding labels. This method:

1. Extracts the audio waveform for the specified chunk
2. Identifies annotations that overlap with the chunk
3. Discretizes annotations at the model's output resolution
4. Creates frame-level targets
5. Returns a dictionary with the waveform, targets, and metadata

Sources: [pyannote/audio/tasks/segmentation/voice_activity_detection.py:126-192](), [pyannote/audio/tasks/segmentation/speaker_diarization.py:310-395](), [pyannote/audio/tasks/segmentation/overlapped_speech_detection.py:145-212](), [pyannote/audio/tasks/segmentation/multilabel.py:247-330]()

### Training and Validation Process

The training process involves:

1. Iterating over training samples using `train__iter__`
2. Collating batches using `collate_fn`
3. Applying data augmentation 
4. Computing the loss in `training_step`

The validation process is similar but uses pre-determined chunks:

1. Getting validation samples using `val__getitem__`
2. Collating batches using `collate_fn`
3. Computing the loss and metrics in `validation_step`

Sources: [pyannote/audio/tasks/segmentation/mixins.py:161-204](), [pyannote/audio/tasks/segmentation/mixins.py:256-264](), [pyannote/audio/tasks/segmentation/mixins.py:313-446]()

## Advanced Concepts

### Warm-up Period

Segmentation tasks support a "warm-up" period at the beginning and end of each chunk. During warm-up, the model processes the audio, but these frames are not used for computing the loss during training or for aggregating scores during inference. This is useful for convolutional models that need context to make accurate predictions.

```python
# Using a 0.5 second warm-up on both sides
task = VoiceActivityDetection(
    protocol,
    warm_up=0.5
)

# Using different warm-up durations
task = VoiceActivityDetection(
    protocol,
    warm_up=(0.2, 0.8)  # 0.2s left, 0.8s right
)
```

Sources: [pyannote/audio/core/task.py:91-96](), [pyannote/audio/tasks/segmentation/mixins.py:334-336](), [pyannote/audio/tasks/segmentation/mixins.py:427-430]()

### Permutation-Invariant Training

For tasks like speaker diarization, the order of speakers is not important. pyannote.audio uses permutation-invariant training, which means the loss is computed by finding the optimal permutation of speakers between the prediction and the target.

```mermaid
graph TD
    A["Prediction\n(batch_size, num_frames, num_speakers)"] --> C
    B["Target\n(batch_size, num_frames, num_speakers)"] --> C
    C["Permutate"] --> D["Permutated Prediction"]
    D --> E["Loss Computation"]
    B --> E
```

Sources: [pyannote/audio/tasks/segmentation/speaker_diarization.py:443-484](), [pyannote/audio/tasks/segmentation/speaker_diarization.py:585-588]()

### Powerset Approach

For speaker diarization with a known maximum number of simultaneous speakers, pyannote.audio can use a "powerset" approach. Instead of treating each speaker independently (multi-label), each possible combination of active speakers is treated as a separate class (mono-label).

For example, with 3 speakers and a maximum of 2 simultaneous speakers, the powerset classes would be:
- {} (no speaker)
- {S1}, {S2}, {S3} (single speakers)
- {S1, S2}, {S1, S3}, {S2, S3} (speaker pairs)

```python
# Using powerset approach with max 2 simultaneous speakers
sd_task = SpeakerDiarization(
    protocol,
    max_speakers_per_chunk=4,
    max_speakers_per_frame=2  # Enables powerset
)
```

Sources: [pyannote/audio/core/task.py:108-130](), [pyannote/audio/tasks/segmentation/speaker_diarization.py:304-308](), [pyannote/audio/tasks/segmentation/speaker_diarization.py:466-478]()

## Integration with Models

Segmentation tasks are designed to work with neural network models that inherit from the `Model` class. The task provides data and defines the training and validation procedures, while the model provides the neural network architecture.

```mermaid
sequenceDiagram
    participant Task as SegmentationTask
    participant Model as Model
    participant Trainer as Trainer
    
    Trainer->>Task: prepare_data()
    Trainer->>Task: setup()
    Trainer->>Model: build()
    
    loop Training
        Trainer->>Task: train_dataloader()
        Task-->>Trainer: DataLoader
        Trainer->>Task: training_step(batch)
        Task->>Model: forward(X)
        Model-->>Task: predictions
        Task->>Task: compute loss
        Task-->>Trainer: loss
    end
    
    loop Validation
        Trainer->>Task: val_dataloader()
        Task-->>Trainer: DataLoader
        Trainer->>Task: validation_step(batch)
        Task->>Model: forward(X)
        Model-->>Task: predictions
        Task->>Task: compute metrics
        Task-->>Trainer: metrics
    end
```

Sources: [pyannote/audio/core/model.py:76-704](), [pyannote/audio/core/task.py:188-268](), [pyannote/audio/tasks/segmentation/mixins.py:313-446]()

## Metrics and Evaluation

Segmentation tasks provide default metrics for evaluation:

| Task | Default Metric |
|------|---------------|
| Voice Activity Detection | Binary AUROC |
| Overlapped Speech Detection | Binary AUROC |
| Speaker Diarization | Diarization Error Rate (DER) |
| Multi-Label Segmentation | Multi-label AUROC |

The `default_metric` method is used to define the appropriate metrics for each task:

```python
def default_metric(self):
    """Returns macro-average of the area under the ROC curve"""
    
    num_classes = len(self.specifications.classes)
    if self.specifications.problem == Problem.BINARY_CLASSIFICATION:
        return BinaryAUROC(compute_on_cpu=True)
    elif self.specifications.problem == Problem.MULTI_LABEL_CLASSIFICATION:
        return MultilabelAUROC(num_classes, average="macro", compute_on_cpu=True)
    elif self.specifications.problem == Problem.MONO_LABEL_CLASSIFICATION:
        return MulticlassAUROC(num_classes, average="macro", compute_on_cpu=True)
    else:
        raise RuntimeError(
            f"The {self.specifications.problem} problem type hasn't been given a default segmentation metric yet."
        )
```

Sources: [pyannote/audio/tasks/segmentation/mixins.py:70-86](), [pyannote/audio/tasks/segmentation/speaker_diarization.py:642-661]()

## Conclusion

Segmentation tasks in pyannote.audio provide a flexible framework for frame-wise classification of audio recordings. By understanding the different task types and their parameters, you can effectively use these tasks for a variety of audio analysis applications.

---

# Page: Embedding Tasks

# Embedding Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [notebook/example.ipynb](notebook/example.ipynb)
- [notebook/inference.ipynb](notebook/inference.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/__init__.py](src/pyannote/audio/tasks/__init__.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/data/empty.wav](tests/data/empty.wav)
- [tests/inference_test.py](tests/inference_test.py)
- [tests/tasks/test_reproducibility.py](tests/tasks/test_reproducibility.py)
- [tests/test_train.py](tests/test_train.py)

</details>



## Purpose and Scope

This page documents embedding tasks in pyannote.audio, which are used to train neural network models that extract fixed-dimensional speaker representations (embeddings) from audio chunks. These tasks implement supervised representation learning approaches where models learn to map audio to an embedding space optimized for speaker discrimination.

For information about segmentation tasks (voice activity detection, speaker diarization), see [Segmentation Tasks](#5.1). For general task framework concepts, see [Task Framework](#3.2).

## Overview

Embedding tasks train models to produce fixed-dimensional vector representations of speakers from audio chunks. Unlike segmentation tasks that operate at the frame level ([Resolution.FRAME]()), embedding tasks operate at the chunk level ([Resolution.CHUNK]()), producing a single embedding vector per audio chunk.

```mermaid
graph TD
    Protocol["SpeakerDiarizationProtocol<br/>or SpeakerVerificationProtocol"]
    Task["SupervisedRepresentationLearningWithArcFace<br/>(alias: SpeakerEmbedding)"]
    Model["Embedding Model<br/>(e.g., SimpleEmbeddingModel)"]
    Trainer["PyTorch Lightning Trainer"]
    Output["Trained Model<br/>outputs embeddings"]
    
    Protocol --> Task
    Task --> Model
    Model --> Trainer
    Trainer --> Output
    
    Task -.->|"specifications.problem"| ProblemRep["Problem.REPRESENTATION"]
    Task -.->|"specifications.resolution"| ResolutionChunk["Resolution.CHUNK"]
```

**Sources:** [src/pyannote/audio/tasks/__init__.py:24-31](), [src/pyannote/audio/tasks/embedding/mixins.py:23-45]()

## SupervisedRepresentationLearningWithArcFace

The main embedding task is `SupervisedRepresentationLearningWithArcFace`, which is aliased as `SpeakerEmbedding` for convenience. This task trains models using supervised learning with speaker identity labels.

### Task Class Structure

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +Protocol protocol
        +setup()
        +train__iter__()
        +default_metric()
    }
    
    class SupervisedRepresentationLearningTaskMixin {
        +num_classes_per_batch
        +num_chunks_per_class
        +batch_size
        +_train: Dict
        +setup()
        +train__iter__()
        +default_metric()
    }
    
    class SupervisedRepresentationLearningWithArcFace {
        +SpeakerDiarizationProtocol protocol
        +duration: float
        +min_duration: float
        +num_classes_per_batch: int
        +num_chunks_per_class: int
    }
    
    Task <|-- SupervisedRepresentationLearningTaskMixin
    SupervisedRepresentationLearningTaskMixin <|-- SupervisedRepresentationLearningWithArcFace
```

**Sources:** [src/pyannote/audio/core/task.py:189-248](), [src/pyannote/audio/tasks/embedding/mixins.py:43-128]()

### Task Initialization

The task is instantiated with a protocol that provides speaker-labeled audio data:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `protocol` | `SpeakerDiarizationProtocol` or `SpeakerVerificationProtocol` | Required | Protocol providing labeled speaker data |
| `duration` | `float` | `2.0` | Maximum chunk duration in seconds |
| `min_duration` | `float` | `None` | Minimum chunk duration (defaults to `duration`) |
| `batch_size` | `int` | `32` | Total samples per batch |
| `num_workers` | `int` | `cpu_count() // 2` | Number of data loading workers |
| `cache` | `str` | `None` | Path to cache prepared data |

The task alias makes it more intuitive to use:

```python
from pyannote.audio.tasks import SpeakerEmbedding
# SpeakerEmbedding is an alias for SupervisedRepresentationLearningWithArcFace
```

**Sources:** [src/pyannote/audio/tasks/__init__.py:28-31](), [src/pyannote/audio/core/task.py:249-308]()

## Batch Structure

Embedding tasks use a specialized batching strategy designed for supervised representation learning. Each batch contains multiple chunks from multiple speaker classes.

### Batch Composition

```mermaid
graph LR
    subgraph "Batch Structure"
        Batch["Batch<br/>batch_size samples"]
        
        subgraph "Class 1"
            C1_1["Chunk 1"]
            C1_2["Chunk 2"]
            C1_N["Chunk N"]
        end
        
        subgraph "Class 2"
            C2_1["Chunk 1"]
            C2_2["Chunk 2"]
            C2_N["Chunk N"]
        end
        
        subgraph "Class K"
            CK_1["Chunk 1"]
            CK_2["Chunk 2"]
            CK_N["Chunk N"]
        end
        
        Batch --> C1_1
        Batch --> C1_2
        Batch --> C1_N
        Batch --> C2_1
        Batch --> C2_2
        Batch --> C2_N
        Batch --> CK_1
        Batch --> CK_2
        Batch --> CK_N
    end
    
    Formula["batch_size = num_classes_per_batch × num_chunks_per_class"]
    
    Batch -.->|"constrained by"| Formula
```

The batch structure is controlled by two interdependent properties:

- `num_classes_per_batch`: Number of different speaker classes per batch
- `num_chunks_per_class`: Number of audio chunks per speaker class
- `batch_size`: Total number of samples (product of the above two)

These properties have custom getters and setters that maintain consistency:

```python
@property
def num_classes_per_batch(self) -> int:
    if hasattr(self, "num_classes_per_batch_"):
        return self.num_classes_per_batch_
    return self.batch_size // self.num_chunks_per_class

@property
def batch_size(self) -> int:
    if hasattr(self, "batch_size_"):
        return self.batch_size_
    return self.num_chunks_per_class * self.num_classes_per_batch
```

**Sources:** [src/pyannote/audio/tasks/embedding/mixins.py:45-76]()

## Training Data Preparation

During the `setup()` phase, the task processes the training set to organize speaker data efficiently.

### Setup Phase Workflow

```mermaid
flowchart TD
    Start["setup() called"]
    Init["Initialize _train dict"]
    Loop["Iterate over protocol.train()"]
    GetLabels["Extract speaker labels<br/>from annotation"]
    FilterTurns["Filter speech turns<br/>duration > min_duration"]
    Skip{"Any turns<br/>remaining?"}
    CalcDuration["Calculate total duration<br/>for class"]
    Store["Store in _train[klass]:<br/>uri, audio, duration,<br/>speech_turns"]
    CreateSpecs["Create Specifications:<br/>Problem.REPRESENTATION<br/>Resolution.CHUNK"]
    End["Setup complete"]
    
    Start --> Init
    Init --> Loop
    Loop --> GetLabels
    GetLabels --> FilterTurns
    FilterTurns --> Skip
    Skip -->|No| Loop
    Skip -->|Yes| CalcDuration
    CalcDuration --> Store
    Store --> Loop
    Loop -->|Done| CreateSpecs
    CreateSpecs --> End
```

The `_train` dictionary structure:

```python
self._train[klass] = [
    {
        "uri": "file_001",
        "audio": "/path/to/audio.wav",
        "duration": 45.3,  # total duration of all speech turns
        "speech_turns": [Segment(0, 2.5), Segment(10, 15.2), ...]
    },
    # ... more files containing this speaker
]
```

**Sources:** [src/pyannote/audio/tasks/embedding/mixins.py:78-120]()

## Training Iteration

The `train__iter__()` method generates training samples by randomly sampling chunks from speaker classes.

### Sampling Strategy

```mermaid
flowchart TD
    Start["train__iter__()"]
    CreateRNG["Create worker-specific RNG"]
    GetClasses["Get list of classes"]
    SelectDuration["Select batch_duration<br/>uniform(min_duration, duration)"]
    ResetCount["num_samples = 0"]
    
    ShuffleClasses["Shuffle classes"]
    LoopClasses["For each class"]
    GetClassIdx["Get class index y"]
    
    LoopChunks["For num_chunks_per_class"]
    SelectFile["Select file<br/>weighted by duration"]
    SelectTurn["Select speech turn<br/>weighted by duration"]
    CheckLength{"turn.duration ><br/>batch_duration?"}
    PadZeros["Pad with zeros"]
    CropAudio["Crop audio chunk<br/>at random position"]
    
    YieldSample["Yield X, y"]
    IncrCount["num_samples++"]
    CheckBatch{"num_samples ==<br/>batch_size?"}
    ResetBatch["Reset num_samples<br/>Select new duration"]
    
    Start --> CreateRNG
    CreateRNG --> GetClasses
    GetClasses --> SelectDuration
    SelectDuration --> ResetCount
    ResetCount --> ShuffleClasses
    
    ShuffleClasses --> LoopClasses
    LoopClasses --> GetClassIdx
    GetClassIdx --> LoopChunks
    
    LoopChunks --> SelectFile
    SelectFile --> SelectTurn
    SelectTurn --> CheckLength
    CheckLength -->|"< duration"| PadZeros
    CheckLength -->|">= duration"| CropAudio
    PadZeros --> CropAudio
    CropAudio --> YieldSample
    YieldSample --> IncrCount
    IncrCount --> CheckBatch
    CheckBatch -->|No| LoopChunks
    CheckBatch -->|Yes| ResetBatch
    ResetBatch --> ShuffleClasses
    LoopChunks --> LoopClasses
    LoopClasses --> ShuffleClasses
```

Key aspects of the sampling strategy:

1. **Worker-specific RNG**: Each dataloader worker has its own random number generator for reproducibility
2. **Class shuffling**: Classes are shuffled between batches to prevent the same groups appearing together
3. **Variable duration**: Chunk duration varies uniformly between `min_duration` and `duration` within each batch
4. **Weighted sampling**: Files and speech turns are sampled with probability proportional to their duration
5. **Random cropping**: Within a selected speech turn, the chunk start position is random

**Sources:** [src/pyannote/audio/tasks/embedding/mixins.py:130-180](), [src/pyannote/audio/utils/random.py]()

## Task Specifications

The embedding task produces specifications that define the model's expected behavior:

```python
Specifications(
    problem=Problem.REPRESENTATION,
    resolution=Resolution.CHUNK,
    duration=2.0,  # maximum chunk duration
    min_duration=2.0,  # minimum chunk duration
    classes=["speaker_001", "speaker_002", ...]  # sorted speaker IDs
)
```

### Specification Fields

| Field | Value | Description |
|-------|-------|-------------|
| `problem` | `Problem.REPRESENTATION` | Indicates representation learning (embeddings) |
| `resolution` | `Resolution.CHUNK` | Model outputs one vector per chunk |
| `duration` | `float` | Maximum training chunk duration |
| `min_duration` | `float` | Minimum training chunk duration |
| `classes` | `List[str]` | Sorted list of speaker identifiers |

Unlike segmentation tasks, embedding tasks do not use:
- `warm_up` (not applicable to chunk-level outputs)
- `powerset_max_classes` (not a classification problem)
- `permutation_invariant` (not applicable)

**Sources:** [src/pyannote/audio/tasks/embedding/mixins.py:114-120](), [src/pyannote/audio/core/task.py:80-138]()

## Validation Metrics

The task provides default validation metrics appropriate for representation learning:

```mermaid
graph TD
    Task["SupervisedRepresentationLearningTaskMixin"]
    Metrics["default_metric()"]
    EER["EqualErrorRate<br/>compute_on_cpu=True<br/>distances=False"]
    AUROC["BinaryAUROC<br/>compute_on_cpu=True"]
    
    Task --> Metrics
    Metrics --> EER
    Metrics --> AUROC
    
    EER -.->|"measures"| Threshold["Speaker verification<br/>equal error rate"]
    AUROC -.->|"measures"| ROC["Area under ROC curve<br/>for speaker pairs"]
```

### Metrics Explanation

- **EqualErrorRate (EER)**: The error rate where false acceptance rate equals false rejection rate in speaker verification
- **BinaryAUROC**: Area under the ROC curve for binary speaker verification decisions (same vs. different speaker)

Both metrics compute on CPU to avoid GPU memory issues during validation and work with similarity scores (`distances=False` for EER).

**Sources:** [src/pyannote/audio/tasks/embedding/mixins.py:122-128](), [src/pyannote/audio/torchmetrics/classification.py]()

## Model Integration

Embedding models must be compatible with the task specifications and implement appropriate architectures.

### Model Requirements

```mermaid
graph TD
    subgraph "Model Architecture"
        Input["Audio Input<br/>(batch, channel, samples)"]
        Encoder["Encoder<br/>(CNN, Transformer, etc.)"]
        Pooling["Temporal Pooling<br/>(mean, attention, etc.)"]
        Projection["Projection Layer<br/>(optional)"]
        Output["Embeddings<br/>(batch, embedding_dim)"]
        
        Input --> Encoder
        Encoder --> Pooling
        Pooling --> Projection
        Projection --> Output
    end
    
    subgraph "Loss Function"
        Embeddings["Model Embeddings"]
        Labels["Speaker Labels"]
        Loss["Loss (e.g., ArcFace)"]
        
        Embeddings --> Loss
        Labels --> Loss
    end
    
    Output -.->|"during training"| Embeddings
```

Example model instantiation:

```python
from pyannote.audio.models.embedding.debug import SimpleEmbeddingModel
from pyannote.audio.tasks import SpeakerEmbedding

task = SpeakerEmbedding(protocol)
model = SimpleEmbeddingModel(task=task)
```

**Sources:** [tests/test_train.py:112-118](), [notebook/inference.ipynb:136-145]()

## Inference

Once trained, embedding models can be used for inference to extract speaker embeddings from audio.

### Inference Modes

```mermaid
graph TD
    subgraph "Sliding Window Inference"
        SW_Audio["Audio File"]
        SW_Window["Sliding Window<br/>duration + step"]
        SW_Chunks["Multiple Chunks"]
        SW_Model["Embedding Model"]
        SW_Output["SlidingWindowFeature<br/>(num_frames, embedding_dim)"]
        
        SW_Audio --> SW_Window
        SW_Window --> SW_Chunks
        SW_Chunks --> SW_Model
        SW_Model --> SW_Output
    end
    
    subgraph "Whole Window Inference"
        WW_Audio["Audio Chunk<br/>or Segment"]
        WW_Model["Embedding Model"]
        WW_Output["Single Embedding<br/>(embedding_dim,)"]
        
        WW_Audio --> WW_Model
        WW_Model --> WW_Output
    end
```

Inference usage patterns:

```python
from pyannote.audio import Inference, Model

model = Model.from_pretrained("path/to/checkpoint")

# Sliding window: produces embeddings over time
inference = Inference(model, duration=1.0, step=0.5)
embeddings = inference(audio_file)  # SlidingWindowFeature

# Whole window: single embedding for entire chunk/segment
inference = Inference(model, window="whole")
embedding = inference.crop(audio_file, Segment(5, 12))  # ndarray
```

**Sources:** [notebook/inference.ipynb:131-223](), [src/pyannote/audio/core/inference.py:46-165]()

## Usage Example

Complete example of training an embedding model:

```python
from pyannote.database import get_protocol, FileFinder
from pyannote.audio.tasks import SpeakerEmbedding
from pyannote.audio.models.embedding import YourEmbeddingModel
from lightning import Trainer

# Load protocol with speaker labels
protocol = get_protocol(
    'VoxCeleb.SpeakerVerification.VoxCeleb1',
    preprocessors={"audio": FileFinder()}
)

# Create embedding task
task = SpeakerEmbedding(
    protocol,
    duration=2.0,
    min_duration=1.0,
    batch_size=128,  # will use default num_chunks_per_class
    num_workers=4
)

# Instantiate model
model = YourEmbeddingModel(task=task)

# Train with PyTorch Lightning
trainer = Trainer(max_epochs=100, accelerator="gpu")
trainer.fit(model)
```

**Sources:** [tests/test_train.py:112-118](), [notebook/example.ipynb:25-32](), [notebook/inference.ipynb:136-145]()

## Relationship to Segmentation Tasks

Embedding tasks differ from segmentation tasks in several fundamental ways:

| Aspect | Embedding Tasks | Segmentation Tasks |
|--------|----------------|-------------------|
| **Resolution** | `CHUNK` - one vector per chunk | `FRAME` - predictions at frame level |
| **Problem Type** | `REPRESENTATION` | `BINARY_CLASSIFICATION`, `MULTI_LABEL_CLASSIFICATION`, etc. |
| **Output Shape** | `(batch, embedding_dim)` | `(batch, num_frames, num_classes)` |
| **Use Case** | Speaker identification, verification, clustering | VAD, diarization, overlap detection |
| **Batching** | Class-based sampling | Random chunk sampling |
| **Validation** | EER, AUROC | Detection Error Rate, AUROC |

Both task types share the common `Task` base class infrastructure but implement different sampling strategies and specifications appropriate to their purposes.

**Sources:** [src/pyannote/audio/core/task.py:58-74](), [src/pyannote/audio/tasks/segmentation/mixins.py:45-67](), [src/pyannote/audio/tasks/embedding/mixins.py:43-128]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



This page documents the command line interface provided by pyannote.audio for working with pretrained pipelines. The CLI provides commands for downloading, applying, optimizing, benchmarking, and managing pipelines without writing Python code.

For information about programmatic usage of pipelines, see [Pipelines](#4). For training custom models, use the Python API as documented in [Tasks](#6) and [Model-Task Framework](#3.1).

## Overview

The pyannote.audio CLI is invoked using Python's module execution:

```bash
python -m pyannote.audio [COMMAND] [OPTIONS]
```

All commands are implemented in [src/pyannote/audio/__main__.py:1-879]() using the `typer` library for command-line argument parsing.

## Available Commands

pyannote.audio provides five main command-line utilities:

```mermaid
graph TD
    CLI["python -m pyannote.audio"] --> Optimize["optimize"]
    CLI --> Download["download"]
    CLI --> Apply["apply"]
    CLI --> Benchmark["benchmark"]
    CLI --> Strip["strip"]
    
    Optimize --> O1["Optimize pipeline hyperparameters"]
    Download --> D1["Download pretrained pipeline from HF Hub"]
    Apply --> A1["Apply pipeline to audio files"]
    Benchmark --> B1["Evaluate pipeline on dataset"]
    Strip --> S1["Strip model checkpoint to minimal size"]
```

- **optimize**: Optimize pipeline hyperparameters on a development set
- **download**: Download pretrained pipeline and models from Hugging Face Hub for offline use
- **apply**: Apply a pretrained pipeline to audio file(s)
- **benchmark**: Benchmark a pretrained pipeline on a dataset protocol
- **strip**: Strip a model checkpoint to keep only inference-related components

Sources: [src/pyannote/audio/__main__.py:111-879]()

## optimize Command

The `optimize` command finds optimal hyperparameter values for a pipeline on a given dataset protocol.

### Purpose

Pipeline optimization uses the `pyannote.pipeline.Optimizer` to search for hyperparameter values that minimize (or maximize) a given metric on a development set. The command saves results to a `.journal` file and outputs the best configuration to a YAML file.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `pipeline` | Path | Yes | - | Path to pipeline YAML configuration file |
| `protocol` | str | Yes | - | Protocol name (e.g., `AMI.SpeakerDiarization.MixHeadset`) |
| `--subset` | Subset | No | `development` | Subset to optimize on (`train`, `development`, or `test`) |
| `--device` | Device | No | `auto` | Device to use (`cpu`, `cuda`, `mps`, or `auto`) |
| `--registry` | Path | No | - | Path to database registry YAML file |
| `--max-iterations` | int | No | - | Maximum optimization iterations (defaults to indefinite) |
| `--num-speakers` | NumSpeakers | No | `auto` | Use `oracle` to pass ground truth speaker count to pipeline |
| `--metric` | Metric | No | `DiarizationErrorRate` | Metric to optimize (`DiarizationErrorRate` or `JaccardErrorRate`) |

### Optimization Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI["optimize command"]
    participant Pipeline["Pipeline.from_pretrained"]
    participant Protocol["pyannote.database"]
    participant Optimizer["pyannote.pipeline.Optimizer"]
    participant Journal[".journal file"]
    participant Output[".yaml file"]
    
    User->>CLI: "python -m pyannote.audio optimize"
    CLI->>Pipeline: "Load pipeline from config.yaml"
    CLI->>Protocol: "Load protocol files"
    CLI->>Optimizer: "Create Optimizer instance"
    
    loop For max_iterations
        Optimizer->>Pipeline: "Apply with trial parameters"
        Pipeline-->>Optimizer: "Predictions"
        Optimizer->>Optimizer: "Compute metric"
        Optimizer->>Journal: "Save trial result"
        
        alt New best parameters found
            CLI->>Output: "Save config with best params"
        end
    end
    
    CLI->>User: "Optimization complete"
```

### Examples

Optimize a speaker diarization pipeline on the development set:
```bash
python -m pyannote.audio optimize \
    /path/to/config.yaml \
    AMI.SpeakerDiarization.MixHeadset \
    --registry /path/to/database.yml \
    --max-iterations 100
```

Optimize with oracle number of speakers:
```bash
python -m pyannote.audio optimize \
    /path/to/config.yaml \
    VoxConverse.SpeakerDiarization.VoxConverse \
    --num-speakers oracle \
    --device cuda
```

### Output Files

The command generates several files:

- `config.journal`: Database storing all optimization trials
- `config.{protocol}.{subset}.yaml`: Best parameters found (updated during optimization)
- `config.{protocol}.{subset}.OracleNumSpeakers.yaml`: Best parameters when using oracle speaker count

Sources: [src/pyannote/audio/__main__.py:114-278](), [CHANGELOG.md:116]()

## download Command

The `download` command downloads a pretrained pipeline from Hugging Face Hub and caches it locally for offline use.

### Purpose

This command pre-downloads all models and configuration files needed by a pipeline, storing them in the Hugging Face Hub cache directory. This enables fully offline usage of pipelines afterward.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `pipeline` | str | Yes | - | Pipeline identifier (e.g., `pyannote/speaker-diarization-community-1`) |
| `token` | str | Yes | - | Hugging Face access token for downloading |
| `--cache` | Path | No | - | Custom cache directory path (defaults to HF Hub cache) |

### Examples

Download the community speaker diarization pipeline:
```bash
python -m pyannote.audio download \
    pyannote/speaker-diarization-community-1 \
    hf_your_token_here
```

Download to a custom cache directory:
```bash
python -m pyannote.audio download \
    pyannote/speaker-diarization-community-1 \
    hf_your_token_here \
    --cache /path/to/custom/cache
```

### Offline Usage

After downloading, the pipeline can be loaded without internet connection:

```python
from pyannote.audio import Pipeline
pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1")
```

See [Hugging Face Hub Integration](#8.2) for more details on offline usage patterns.

Sources: [src/pyannote/audio/__main__.py:280-317](), [CHANGELOG.md:59-81]()

## apply Command

The `apply` command runs a pretrained pipeline on audio file(s) and saves the results.

### Purpose

This command applies a pipeline to one or more audio files and saves results in RTTM format. For pipelines that support it (like speaker diarization), additional JSON output with extended information is also saved.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `pipeline` | str | Yes | - | Pipeline identifier or path to local config |
| `audio` | Path | Yes | - | Path to audio file or directory containing audio files |
| `--into` | Path | No | - | Output file or directory path |
| `--device` | Device | No | `auto` | Device to use (`cpu`, `cuda`, `mps`, or `auto`) |
| `--cache` | Path | No | - | Custom cache directory for HF Hub downloads |

### Behavior with Files vs Directories

The command adapts based on whether `audio` is a file or directory:

| Audio Input | Into Output | Behavior |
|-------------|-------------|----------|
| File | Not specified | Outputs RTTM to stdout |
| File | File | Saves RTTM to specified file, JSON to `.json` file |
| Directory | Directory | Processes all files in directory, saves RTTM files in output directory |
| Directory | Not specified or file | Error: INTO must be a directory when AUDIO is a directory |

### Examples

Apply to a single file and print to stdout:
```bash
python -m pyannote.audio apply \
    pyannote/speaker-diarization-community-1 \
    /path/to/audio.wav
```

Apply to a single file and save output:
```bash
python -m pyannote.audio apply \
    pyannote/speaker-diarization-community-1 \
    /path/to/audio.wav \
    --into /path/to/output.rttm \
    --device cuda
```

Process a directory of audio files:
```bash
python -m pyannote.audio apply \
    pyannote/speaker-diarization-community-1 \
    /path/to/audio/directory/ \
    --into /path/to/output/directory/
```

### Output Format

The command generates:
- **RTTM file**: Speaker diarization results in Rich Transcription Time Marked format
- **JSON file** (when applicable): Extended output including exclusive diarization, embeddings, etc.

Sources: [src/pyannote/audio/__main__.py:319-410](), [CHANGELOG.md:10]()

## benchmark Command

The `benchmark` command evaluates a pretrained pipeline on a complete dataset protocol and computes metrics.

### Purpose

This command runs a pipeline on all files in a protocol subset, saves predictions to RTTM format, and computes evaluation metrics including Diarization Error Rate (DER) and speaker count accuracy.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `pipeline` | str | Yes | - | Pipeline identifier or path |
| `protocol` | str | Yes | - | Protocol name to benchmark on |
| `into` | Path | Yes | - | Output directory for results |
| `--subset` | Subset | No | `test` | Subset to benchmark (`train`, `development`, or `test`) |
| `--device` | Device | No | `auto` | Device to use |
| `--registry` | Path | No | - | Path to database registry file |
| `--num-speakers` | NumSpeakers | No | `auto` | Use `oracle` for ground truth speaker count |
| `--cache` | Path | No | - | Custom HF Hub cache directory |
| `--optimize` | bool | No | `False` | Also optimize `min_duration_off` post-processing |
| `--progress` | bool | No | `False` | Show progress bar |
| `--per-file` | bool | No | `False` | Save one RTTM/JSON file per audio file |

### Benchmark Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI["benchmark command"]
    participant Pipeline["Pipeline.from_pretrained"]
    participant Protocol["pyannote.database"]
    participant Metric["DiarizationErrorRate"]
    participant Files["Output files"]
    
    User->>CLI: "python -m pyannote.audio benchmark"
    CLI->>Pipeline: "Load pipeline"
    CLI->>Protocol: "Load protocol files"
    CLI->>Metric: "Initialize DER metric"
    
    loop For each file
        CLI->>Pipeline: "Apply pipeline"
        Pipeline-->>CLI: "Prediction"
        CLI->>Files: "Write to RTTM"
        CLI->>Metric: "Update metric"
    end
    
    CLI->>Files: "Save metric report (CSV, TXT)"
    CLI->>Files: "Save speaker count matrix"
    CLI->>Files: "Save processing time stats"
    
    alt optimize flag set
        CLI->>CLI: "Run MinDurationOffOptimizer"
        CLI->>Files: "Save optimized results"
    end
    
    CLI->>User: "Benchmark complete"
```

### Output Files

The benchmark command generates multiple output files in the `INTO` directory:

| File Pattern | Description |
|--------------|-------------|
| `{protocol}.{subset}.rttm` | Predictions in RTTM format (all files concatenated) |
| `{protocol}.{subset}.json` | Serialized predictions with extended information |
| `{protocol}.{subset}.csv` | Detailed metric report in CSV format |
| `{protocol}.{subset}.txt` | Human-readable metric summary |
| `{protocol}.{subset}.SpeakerCount.csv` | Speaker count confusion matrix |
| `{protocol}.{subset}.yml` | Processing speed statistics |
| `{protocol}.{subset}.{device}.yml` | Device-specific speed statistics |
| `{protocol}.{subset}.OptimizedMinDurationOff.*` | Results after optimizing post-processing (if `--optimize` used) |

When `--per-file` is used, RTTM and JSON files are saved individually in subdirectories.

### Examples

Basic benchmark on test set:
```bash
python -m pyannote.audio benchmark \
    pyannote/speaker-diarization-community-1 \
    VoxConverse.SpeakerDiarization.VoxConverse \
    /path/to/results/ \
    --device cuda \
    --progress
```

Benchmark with oracle speaker count and optimization:
```bash
python -m pyannote.audio benchmark \
    pyannote/speaker-diarization-community-1 \
    AMI.SpeakerDiarization.MixHeadset \
    /path/to/results/ \
    --num-speakers oracle \
    --optimize \
    --registry /path/to/database.yml
```

Save per-file outputs:
```bash
python -m pyannote.audio benchmark \
    pyannote/speaker-diarization-community-1 \
    DIHARD.SpeakerDiarization.Full \
    /path/to/results/ \
    --per-file
```

### MinDurationOff Optimization

When `--optimize` is enabled, the command runs an additional optimization step to find the best `min_duration_off` parameter value. This parameter controls how short within-speaker gaps should be filled to reduce false missed detection.

The optimization uses `scipy.optimize.minimize_scalar` to find the collar value that minimizes the DER. Results are saved with the `.OptimizedMinDurationOff` suffix.

Sources: [src/pyannote/audio/__main__.py:412-823](), [src/pyannote/audio/__main__.py:412-493]()

## strip Command

The `strip` command reduces a model checkpoint to minimal size by removing training-specific components.

### Purpose

Model checkpoints saved during training contain many components needed only for resuming training (optimizer state, learning rate schedules, etc.). The `strip` command removes these, keeping only what's needed for inference, significantly reducing file size.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `checkpoint` | Path | Yes | - | Path to pyannote.audio model checkpoint |
| `into` | Path | Yes | - | Path where stripped checkpoint will be saved |

### Kept Components

The strip command preserves only these checkpoint keys:

- `pytorch-lightning_version`: PyTorch Lightning version info
- `hparams_name`: Hyperparameter name
- `hyper_parameters`: Model hyperparameters
- `state_dict`: Actual model weights
- `pyannote.audio`: pyannote.audio-specific metadata (dependencies, architecture, specifications)

### Examples

Strip a model checkpoint:
```bash
python -m pyannote.audio strip \
    /path/to/epoch=100-step=50000.ckpt \
    /path/to/stripped_model.ckpt
```

### Validation

After stripping, the command automatically verifies that the stripped checkpoint can be loaded with `Model.from_pretrained()`. If loading fails, the command exits with an error.

Sources: [src/pyannote/audio/__main__.py:825-876](), [CHANGELOG.md:117]()

## Integration with External Systems

The pyannote.audio CLI integrates with several external systems:

```mermaid
graph TD
    CLI["pyannote-audio CLI"] --> HF["Hugging Face Hub"]
    CLI --> DB["pyannote.database"]
    CLI --> PL["PyTorch Lightning"]
    
    HF --> HF1["Model Storage/Retrieval"]
    DB --> DB1["Dataset Access"]
    DB --> DB2["Protocol Management"]
    PL --> PL1["Training Loop"]
    PL --> PL2["Checkpointing"]
    PL --> PL3["Logging"]
```

- **Hugging Face Hub**: For storing and retrieving pre-trained models
- **pyannote.database**: For standardized access to audio datasets and protocols
- **PyTorch Lightning**: For managing the training process and related utilities

Sources: [pyannote/audio/cli/train.py:27-41](), [pyannote/audio/cli/evaluate.py:26-34]()

## Gradual Unfreezing for Fine-tuning

The CLI includes support for gradually unfreezing layers during fine-tuning, though this feature is currently commented out in the code. When enabled, this allows for a more controlled fine-tuning process where task-specific layers are trained first, followed by progressively unfreezing more layers of the model.

Sources: [pyannote/audio/cli/train.py:109-114](), [pyannote/audio/core/callback.py:31-113]()

## Practical Tips

- Use `trainer=fast_dev_run` for quick debugging of your training pipeline
- Checkpoint files are saved automatically during training with naming based on epoch and validation metric
- When fine-tuning, the initial model is validated before training to establish a baseline
- For hyperparameter optimization, the best validation score is returned, which can be used with Hydra sweepers
- Model checkpoints are saved in the current directory by default

---

# Page: Component Management

# Component Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



## Purpose and Scope

Component Management in pyannote.audio refers to the system for loading, storing, and managing the various components that make up the audio processing pipeline. This includes pipelines, models, calibration objects, and PLDA transformations. The system provides a unified interface for loading components from multiple sources (Hugging Face Hub, local filesystem, or Python objects) and handles version compatibility, authentication, and caching.

For information about how pipelines orchestrate these components during inference, see [Pipeline Overview and Workflow](#4.1). For details on device management after components are loaded, see [Device Management](#7.3).

## Component Types

pyannote.audio manages four primary component types, each with its own class and loading mechanism:

| Component | Class | Primary Asset File | Purpose |
|-----------|-------|-------------------|---------|
| Pipeline | `Pipeline` | `config.yaml` | Orchestrates processing stages |
| Model | `Model` | `pytorch_model.bin` | Neural network weights and architecture |
| Calibration | `Calibration` | `calibration.safetensors` | Logit/distance calibration curves |
| PLDA | `PLDA` | `xvec_transform.npz`, `plda.npz` | Probabilistic Linear Discriminant Analysis |

### Pipeline

Pipelines coordinate multiple models and processing steps. A pipeline configuration specifies the models to use, their parameters, and how to combine their outputs. The `Pipeline.from_pretrained()` method loads both the pipeline configuration and its dependent components.

### Model

Models are PyTorch Lightning modules that contain neural network architectures and trained weights. The `Model.from_pretrained()` method loads model checkpoints, validates dependencies, and instantiates the correct model class based on metadata stored in the checkpoint.

### Calibration

Calibration objects transform raw model outputs (logits or distances) into calibrated probabilities using isotonic regression. The `Calibration.from_pretrained()` method loads the fitted calibration curves stored in safetensors format.

### PLDA

PLDA (Probabilistic Linear Discriminant Analysis) objects transform speaker embeddings into a space where probabilistic scoring is more effective. Used primarily in VBx clustering, PLDA requires both transformation and model parameters stored in separate numpy archives.

**Sources:** [src/pyannote/audio/core/pipeline.py:134-301](), [src/pyannote/audio/core/model.py:69-655](), [src/pyannote/audio/core/calibration.py:37-227](), [src/pyannote/audio/core/plda.py:33-135]()

## Unified Loading Pattern

All component types follow a consistent three-step loading pattern implemented in their respective `from_pretrained()` class methods:

```mermaid
flowchart TD
    Input["from_pretrained(checkpoint, ...)"]
    
    CheckType{"Source Type?"}
    
    IsObject["Already instantiated object"]
    IsLocal["Local file/directory path"]
    IsHF["Hugging Face identifier"]
    
    ReturnObject["Return object as-is"]
    LoadLocal["Load from local filesystem"]
    DownloadHF["Download from HF Hub via<br/>download_from_hf_hub()"]
    
    ValidateDeps["check_dependencies()"]
    
    Instantiate["Instantiate component"]
    
    Output["Return component instance"]
    
    Input --> CheckType
    
    CheckType -->|"isinstance()"| IsObject
    CheckType -->|"os.path.isfile()<br/>os.path.isdir()"| IsLocal
    CheckType -->|"else"| IsHF
    
    IsObject --> ReturnObject --> Output
    IsLocal --> LoadLocal
    IsHF --> DownloadHF
    
    LoadLocal --> ValidateDeps
    DownloadHF --> ValidateDeps
    
    ValidateDeps --> Instantiate
    Instantiate --> Output
```

**Pattern Implementation**

The source type is determined by inspecting the `checkpoint` argument:

1. **Object Check**: If `isinstance(checkpoint, ComponentClass)`, return immediately
2. **Local Check**: Use `os.path.isfile()` or `os.path.isdir()` to detect filesystem paths
3. **Remote Check**: Assume Hugging Face Hub identifier if neither of above

**Sources:** [src/pyannote/audio/core/pipeline.py:136-216](), [src/pyannote/audio/core/model.py:498-593](), [src/pyannote/audio/core/calibration.py:158-227](), [src/pyannote/audio/core/plda.py:66-135]()

## Source Resolution and Loading

### Source Type Detection

```mermaid
graph TB
    Start["Checkpoint Argument"]
    
    subgraph "Type Detection"
        CheckDict{"isinstance(dict)?"}
        CheckDir{"os.path.isdir()?"}
        CheckFile{"os.path.isfile()?"}
        CheckByteIO{"isinstance(io.BytesIO)?"}
    end
    
    subgraph "Resolution"
        UseDict["Treat as config dict<br/>(Pipeline only)"]
        UseDir["Look for asset file<br/>in directory"]
        UseFile["Use file directly"]
        UseByteIO["Load from buffer<br/>(Model only)"]
        UseHF["Treat as HF identifier<br/>e.g. 'pyannote/model-name'"]
    end
    
    subgraph "Validation"
        CheckRevision{"revision param<br/>provided?"}
        RaiseError["Raise ValueError:<br/>Revisions cannot be used<br/>with local checkpoints"]
        Continue["Continue loading"]
    end
    
    Start --> CheckDict
    CheckDict -->|Yes| UseDict
    CheckDict -->|No| CheckByteIO
    CheckByteIO -->|Yes| UseByteIO
    CheckByteIO -->|No| CheckDir
    CheckDir -->|Yes| UseDir
    CheckDir -->|No| CheckFile
    CheckFile -->|Yes| UseFile
    CheckFile -->|No| UseHF
    
    UseDict --> Continue
    UseByteIO --> CheckRevision
    UseDir --> CheckRevision
    UseFile --> CheckRevision
    UseHF --> Continue
    
    CheckRevision -->|Yes| RaiseError
    CheckRevision -->|No| Continue
```

### Local Loading

For local sources, the system locates asset files within the specified path:

**Directory Structure:**
- If `checkpoint` is a directory, look for `AssetFileName.value` (e.g., `config.yaml`, `pytorch_model.bin`) inside
- If `subfolder` is specified, look in `checkpoint/subfolder/AssetFileName.value`
- If `checkpoint` is a file, use it directly

**Example:**
```python
# These are equivalent:
model = Model.from_pretrained("/path/to/checkpoint/pytorch_model.bin")
model = Model.from_pretrained("/path/to/checkpoint")
```

### Remote Loading via Hugging Face Hub

For remote sources, the system uses `download_from_hf_hub()` to retrieve files:

```mermaid
sequenceDiagram
    participant Client as Component.from_pretrained()
    participant Download as download_from_hf_hub()
    participant HF as huggingface_hub.hf_hub_download()
    participant Cache as Local Cache
    
    Client->>Download: checkpoint="org/model"<br/>asset_file=AssetFileName
    
    Download->>Download: Check if token starts with "hf_"
    Note over Download: Filter out pyannoteAI API keys
    
    Download->>HF: model_id, filename,<br/>revision, token, cache_dir
    
    alt File in cache
        HF->>Cache: Return cached path
        Cache->>Download: path
    else Not in cache
        HF->>HF: Download from hub
        HF->>Cache: Save to cache
        HF->>Download: path
    end
    
    alt Success
        Download->>Client: path to cached file
    else HTTP Error
        Download->>Download: Print helpful error message
        Download->>Client: Raise exception
    end
```

**Token Handling:**

The system intelligently handles authentication tokens:
- Tokens starting with `"hf_"` are passed to Hugging Face Hub
- Other tokens (e.g., pyannoteAI API keys) are filtered out at [src/pyannote/audio/utils/hf_hub.py:75-77]()

**Error Messages:**

When download fails, the system provides actionable guidance at [src/pyannote/audio/utils/hf_hub.py:92-104]():
```
Could not download {asset} from {model_id}.
It might be because the repository is private or gated:

* visit https://hf.co/{model_id} to accept user conditions
* visit https://hf.co/settings/tokens to create an authentication token
* load the {asset} with the `token` argument:
    >>> {asset}.from_pretrained('{model_id}', token='hf_....')
```

**Sources:** [src/pyannote/audio/utils/hf_hub.py:44-104](), [src/pyannote/audio/core/model.py:547-593](), [src/pyannote/audio/core/pipeline.py:174-216]()

## Asset File Management

### Asset File Types

The `AssetFileName` enum defines standard filenames for each component type:

```python
class AssetFileName(Enum):
    Calibration = "calibration.safetensors"
    Model = "pytorch_model.bin"
    Pipeline = "config.yaml"
```

**Sources:** [src/pyannote/audio/utils/hf_hub.py:35-41]()

### Pipeline Subfolder Expansion

Pipeline configurations support a special `$model/{subfolder}` syntax that allows pipelines to reference models stored in subfolders of the pipeline repository:

```mermaid
graph LR
    Config["Pipeline Config YAML"]
    
    subgraph "Before Expansion"
        Before["segmentation: $model/segmentation<br/>embedding: $model/embedding@v1.0"]
    end
    
    subgraph "After Expansion"
        After["segmentation:<br/>  checkpoint: pyannote/pipeline<br/>  subfolder: segmentation<br/>  revision: main<br/>  token: hf_...<br/>embedding:<br/>  checkpoint: pyannote/pipeline<br/>  subfolder: embedding<br/>  revision: v1.0<br/>  token: hf_..."]
    end
    
    Config --> Before
    Before -->|"expand_subfolders()"| After
```

The `expand_subfolders()` function at [src/pyannote/audio/core/pipeline.py:49-131]() recursively processes the configuration:

1. Finds all strings starting with `"$model/"`
2. Extracts subfolder path (and optional revision after `@`)
3. Replaces with a dictionary containing:
   - `checkpoint`: The pipeline's model_id
   - `subfolder`: The extracted subfolder path
   - `revision`: Either from `@` syntax or parent pipeline's revision
   - `token`: Inherited from parent
   - `cache_dir`: Inherited from parent

This enables **offline pipeline storage** where all models are stored alongside the pipeline configuration in the same repository.

**Sources:** [src/pyannote/audio/core/pipeline.py:49-131](), [src/pyannote/audio/core/pipeline.py:218-225]()

## Getter Functions

The `pyannote.audio.pipelines.utils.getter` module provides high-level helper functions that standardize component loading across the codebase:

### get_model()

```python
def get_model(
    model: PipelineModel,
    token: str | None = None,
    cache_dir: Path | str | None = None,
) -> Model
```

**Behavior:**
- If `model` is already a `Model` instance, returns it as-is
- If `model` is a `str`, calls `Model.from_pretrained(model, token=token, cache_dir=cache_dir, strict=False)`
- If `model` is a `dict`, calls `Model.from_pretrained(**model)` after setting default token and cache_dir
- Sets loaded model to `.eval()` mode
- Raises `TypeError` for unsupported types

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:74-136]()

### get_pipeline()

```python
def get_pipeline(
    pipeline: Pipeline | str | dict,
    token: str | None = None,
    cache_dir: Path | str | None = None,
) -> Pipeline
```

**Behavior:**
- If `pipeline` is already a `Pipeline` instance, returns it as-is
- If `pipeline` is a `str`, calls `Pipeline.from_pretrained(pipeline, token=token, cache_dir=cache_dir)`
- If `pipeline` is a `dict`:
  - If dict contains `"checkpoint"` key, calls `Pipeline.from_pretrained(**pipeline)` with defaults
  - Otherwise, treats entire dict as config and calls `Pipeline.from_pretrained(pipeline, ...)`
- Raises `ValueError` if loading fails

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:37-68]()

### get_calibration()

```python
def get_calibration(
    calibration: PipelineCalibration,
    token: str | None = None,
    cache_dir: Path | str | None = None,
) -> Calibration | None
```

**Behavior:**
- Similar pattern to `get_model()` and `get_pipeline()`
- Returns `Calibration` instance or `None` if loading fails

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:145-195]()

### get_plda()

```python
def get_plda(
    plda: PipelinePLDA,
    token: str | None = None,
    cache_dir: Path | str | None = None,
) -> PLDA | None
```

**Behavior:**
- Similar pattern to other getters
- Returns `PLDA` instance or `None` if loading fails

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:201-247]()

### Type Aliases

The module defines type aliases for flexibility:

```python
PipelineModel = Model | str | Mapping
PipelineCalibration = Calibration | str | Dict
PipelinePLDA = PLDA | str | Dict
PipelineAugmentation = BaseWaveformTransform | Mapping
```

These types allow pipeline components to accept components in multiple formats, providing a convenient API for users.

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:71-72, 142-143, 198-199]()

## Component Instantiation Flow

### Model Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant Model as Model.from_pretrained()
    participant Lightning as lightning.LightningModule
    participant Checkpoint as Checkpoint File
    participant Deps as check_dependencies()
    
    User->>Model: from_pretrained(checkpoint)
    
    Model->>Model: Resolve source type
    
    alt Remote source
        Model->>Checkpoint: download_from_hf_hub()
    else Local source
        Model->>Checkpoint: Direct file access
    end
    
    Model->>Checkpoint: pl_load(checkpoint)
    Checkpoint-->>Model: loaded_checkpoint dict
    
    Model->>Model: Extract architecture info<br/>module_name, class_name
    
    Model->>Deps: check_dependencies(versions)
    
    alt Dependencies OK
        Deps-->>Model: Continue
    else Dependencies fail
        Deps-->>Model: Raise exception
    end
    
    Model->>Lightning: Klass.load_from_checkpoint()
    
    alt Load succeeds
        Lightning-->>Model: model instance
    else RuntimeError with "loss_func"
        Lightning->>Lightning: Retry with strict=False
        Lightning-->>Model: model instance (with warning)
    end
    
    Model->>Model: Set _otel_origin attribute
    Model->>Model: track_model_init() for telemetry
    
    Model-->>User: Model instance
```

**Key Steps:**

1. **Source Resolution:** Determine if checkpoint is local, remote, or BytesIO buffer
2. **Checkpoint Loading:** Use `lightning.fabric.utilities.cloud_io._load()` to load the checkpoint dict
3. **Metadata Extraction:** Read `pyannote.audio` metadata containing:
   - Version information for dependency checking
   - Architecture module and class names
   - Model specifications
4. **Dependency Validation:** Call `check_dependencies()` with required versions
5. **Class Instantiation:** Dynamically import and instantiate the model class
6. **Loss Function Handling:** Retry with `strict=False` if loss function loading fails
7. **Telemetry:** Track origin and initialization for anonymous usage metrics

**Sources:** [src/pyannote/audio/core/model.py:498-655](), [src/pyannote/audio/core/model.py:244-256](), [src/pyannote/audio/core/model.py:258-262]()

### Pipeline Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as Pipeline.from_pretrained()
    participant Config as YAML Config
    participant Expand as expand_subfolders()
    participant Deps as check_dependencies()
    participant Klass as Pipeline Class
    
    User->>Pipeline: from_pretrained(checkpoint)
    
    Pipeline->>Pipeline: Resolve source type
    
    alt Remote source
        Pipeline->>Config: download_from_hf_hub(AssetFileName.Pipeline)
    else Local directory
        Pipeline->>Config: Load from checkpoint/config.yaml
    else Local file
        Pipeline->>Config: Load file directly
    else Dict
        Pipeline->>Config: Use dict as config
    end
    
    Pipeline->>Config: yaml.load(config.yaml)
    Config-->>Pipeline: config dict
    
    Pipeline->>Expand: expand_subfolders(config, model_id, ...)
    
    loop For each $model/ reference
        Expand->>Expand: Replace with expanded dict
    end
    
    Expand-->>Pipeline: Expanded config
    
    alt Config has "version" key
        Pipeline->>Pipeline: Migrate to "dependencies"
    end
    
    Pipeline->>Deps: check_dependencies(config["dependencies"])
    
    alt Dependencies OK
        Deps-->>Pipeline: Continue
    else Dependencies fail
        Deps-->>Pipeline: Raise exception
    end
    
    Pipeline->>Klass: get_class_by_name(pipeline_name)
    Pipeline->>Klass: Klass(**params)
    Klass-->>Pipeline: pipeline instance
    
    Pipeline->>Pipeline: Apply freeze parameters
    Pipeline->>Pipeline: Instantiate with params
    Pipeline->>Pipeline: Load preprocessors
    Pipeline->>Pipeline: Set device if specified
    
    Pipeline->>Pipeline: Set _otel_origin, _otel_name
    Pipeline->>Pipeline: track_pipeline_init()
    
    Pipeline-->>User: Pipeline instance
```

**Key Steps:**

1. **Config Loading:** Load YAML configuration from various sources
2. **Subfolder Expansion:** Recursively expand `$model/` references
3. **Version Migration:** Convert old `"version"` key to `"dependencies"` format
4. **Dependency Validation:** Ensure required package versions are available
5. **Class Resolution:** Dynamically load pipeline class by name
6. **Initialization:** Instantiate with parameters from config
7. **Configuration:** Apply freeze settings, instantiate parameters, load preprocessors
8. **Device Setup:** Move to specified device if `"device"` in config
9. **Telemetry:** Track origin and initialization

**Sources:** [src/pyannote/audio/core/pipeline.py:136-301](), [src/pyannote/audio/core/pipeline.py:228-235]()

## Version Compatibility and Dependencies

### Dependency Checking System

The `check_dependencies()` function validates that required package versions are installed:

```mermaid
flowchart TD
    Start["check_dependencies(dependencies, what)"]
    
    CheckEnv{"PYANNOTE_SKIP_<br/>DEPENDENCY_CHECK<br/>env var?"}
    
    LoopStart["For each dependency"]
    
    TryImport{"Package<br/>installed?"}
    
    ParseVersion{"Version<br/>parseable?"}
    
    CheckMajor{"Major version<br/>matches?"}
    
    CheckSpecial{"dependency is<br/>pyannote.audio<br/>AND version < 4?"}
    
    Success["Continue"]
    WarnMissing["Warn: Missing dependency"]
    WarnVersion["Warn: Invalid version format"]
    WarnMajor["Warn: Version mismatch"]
    RaiseMissing["Raise MissingDependency"]
    RaiseWrong["Raise WrongDependencyVersion"]
    SkipCheck["Skip check, continue"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| Start
    CheckEnv -->|No| LoopStart
    
    LoopStart --> TryImport
    
    TryImport -->|Not found| CheckEnv
    CheckEnv -->|Skip=True| WarnMissing
    CheckEnv -->|Skip=False| RaiseMissing
    WarnMissing --> LoopStart
    RaiseMissing --> End[Abort]
    
    TryImport -->|Found| ParseVersion
    
    ParseVersion -->|Invalid| CheckEnv
    CheckEnv -->|Skip=False| WarnVersion
    WarnVersion --> Success
    
    ParseVersion -->|Valid| CheckMajor
    
    CheckMajor -->|Match| Success
    CheckMajor -->|Mismatch| CheckSpecial
    
    CheckSpecial -->|Yes| SkipCheck
    CheckSpecial -->|No| CheckEnv
    CheckEnv -->|Skip=True| WarnMajor
    CheckEnv -->|Skip=False| RaiseWrong
    
    SkipCheck --> Success
    WarnMajor --> LoopStart
    RaiseWrong --> End
    Success --> LoopStart
```

**Environment Variable:**

Users can bypass dependency checks by setting:
```bash
export PYANNOTE_SKIP_DEPENDENCY_CHECK=1
```

This converts errors into warnings, allowing users to proceed at their own risk.

**Version Comparison:**

The system uses `packaging.version.Version` to parse and compare versions. It enforces **major version compatibility** only:
- `pyannote.audio 4.0.1` is compatible with `pyannote.audio 4.0.3`
- `pyannote.audio 4.0.1` is **not** compatible with `pyannote.audio 5.0.0`

**Special Case:**

For backward compatibility, models trained with `pyannote.audio` version < 4.0 are allowed to load without strict version matching at [src/pyannote/audio/utils/dependencies.py:115-117]().

**Sources:** [src/pyannote/audio/utils/dependencies.py:59-128]()

### Dependency Storage in Checkpoints

**Model Checkpoints:**

Models store dependency information in their `on_save_checkpoint()` hook:

```python
checkpoint["pyannote.audio"] = {
    "versions": {
        "pyannote.audio": __version__,
    },
    "architecture": {
        "module": self.__class__.__module__,
        "class": self.__class__.__name__,
    },
    "specifications": self.specifications,
}
```

**Pipeline Configurations:**

Pipelines store dependencies in their YAML config:

```yaml
dependencies:
  pyannote.audio: "4.0.3"
  pyannote.core: "5.0.0"
  torch: "2.0.0"

pipeline:
  name: pyannote.audio.pipelines.SpeakerDiarization
  params:
    ...
```

Before version 4.0, pipelines used a `"version"` key instead, which is automatically migrated at [src/pyannote/audio/core/pipeline.py:228-231]().

**Sources:** [src/pyannote/audio/core/model.py:244-256](), [src/pyannote/audio/core/pipeline.py:228-235]()

## Component Attributes and Tracking

### Model Attributes

After loading, models are assigned tracking attributes for telemetry:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_otel_origin` | `str` | Source identifier: official model ID, `"huggingface"`, or `"local"` |

### Pipeline Attributes  

Pipelines track both their origin and class name:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_otel_origin` | `str` | Source identifier: official pipeline ID, `"huggingface"`, or `"local"` |
| `_otel_name` | `str` | Full Python class name (e.g., `"pyannote.audio.pipelines.SpeakerDiarization"`) |

### Origin Classification

The origin is determined as follows:

```python
if model_id.lower().startswith(("pyannote/", "pyannoteai/")):
    otel_origin = model_id  # Official model/pipeline
else:
    otel_origin = "huggingface"  # Third-party from HF Hub

# For local paths:
otel_origin = "local"
```

This allows telemetry to track usage of official models/pipelines without revealing specific third-party or local models used.

**Sources:** [src/pyannote/audio/core/model.py:588-592, 652-653](), [src/pyannote/audio/core/pipeline.py:208-212, 248-250]()

## Revision Management

All `from_pretrained()` methods support a `revision` parameter for specifying Git branches, tags, or commit hashes when loading from Hugging Face Hub:

```python
# Load specific revision
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    revision="v4.0.0",
    token="hf_..."
)
```

**Revision Validation:**

- Revisions **cannot** be used with local checkpoints (raises `ValueError`)
- The deprecated `@` syntax (e.g., `"model@v1.0"`) is rejected with an error message directing users to use the `revision` parameter

**Subfolder Revisions:**

In pipeline configs, subfolders can specify their own revisions:
```yaml
segmentation: $model/segmentation@v1.0
embedding: $model/embedding@v2.0
```

If no revision is specified in the subfolder syntax, the parent pipeline's revision is inherited.

**Sources:** [src/pyannote/audio/core/pipeline.py:166-168, 176-177, 183-184, 193-196](), [src/pyannote/audio/core/model.py:548-549, 558-559, 572-575](), [src/pyannote/audio/core/pipeline.py:81-86, 109-114]()

## Cache Management

### Hugging Face Hub Cache

All components loaded from Hugging Face Hub are cached locally using `huggingface_hub`'s caching mechanism:

- Default cache location: `~/.cache/huggingface/hub/`
- Custom location via `cache_dir` parameter or `HF_HOME` environment variable
- Cache is managed by `huggingface_hub.hf_hub_download()`

The cache directory structure follows Hugging Face conventions:
```
~/.cache/huggingface/hub/
├── models--pyannote--speaker-diarization-community-1/
│   ├── snapshots/
│   │   └── main/
│   │       ├── config.yaml
│   │       ├── segmentation/
│   │       │   └── pytorch_model.bin
│   │       └── embedding/
│   │           └── pytorch_model.bin
```

**Sources:** [src/pyannote/audio/utils/hf_hub.py:80-90](), [README.md:95-101]()

### BytesIO Buffer Support

Models support loading from in-memory `io.BytesIO` buffers, useful for streaming scenarios or when checkpoints are stored in non-filesystem storage:

```python
import io

# Load checkpoint into buffer
with open("model.ckpt", "rb") as f:
    buffer = io.BytesIO(f.read())

# Load from buffer
model = Model.from_pretrained(buffer)
```

The system automatically seeks to the beginning of the buffer before each load attempt, allowing retries on failure.

**Sources:** [src/pyannote/audio/core/model.py:547, 617-619, 630-632]()

---

# Page: Loading from Multiple Sources

# Loading from Multiple Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



This page documents the unified loading pattern used throughout pyannote.audio to load components (models, pipelines, calibration, and PLDA) from various sources: Python objects, local file paths, local directories, Hugging Face Hub identifiers, and configuration dictionaries.

For information about caching and Hugging Face Hub integration, see page 7.2. For device management, see page 7.3. For dependency checking, see page 7.4.

## Overview

pyannote.audio implements a consistent loading pattern across all component types that accepts:

- **Python objects**: Already-instantiated components passed directly
- **String paths**: Local file paths or directory paths
- **HF Hub identifiers**: Model identifiers like `"pyannote/segmentation-3.0"`
- **Configuration dictionaries**: Dicts with `checkpoint` key and optional parameters
- **Special cases**: `io.BytesIO` buffers (for models), nested references (for pipelines)

The loading pattern follows this general flow:

```mermaid
graph TB
    Input["Component.from_pretrained(checkpoint)"]
    
    Input --> CheckType{"Source type?"}
    
    CheckType -->|"Already an object"| Return["Return as-is"]
    CheckType -->|"Local path"| ValidateLocal["Validate path exists"]
    CheckType -->|"String identifier"| ResolveHF["Resolve as HF Hub ID"]
    CheckType -->|"Dict with 'checkpoint'"| ExtractParams["Extract parameters"]
    
    ValidateLocal --> LoadLocal["Load from filesystem"]
    ResolveHF --> DownloadHF["Download from HF Hub"]
    ExtractParams --> CheckNested{"'checkpoint' is<br/>object or string?"}
    
    CheckNested -->|"object"| Return
    CheckNested -->|"string"| ResolveHF
    
    LoadLocal --> Instantiate["Instantiate component"]
    DownloadHF --> Cache["Cache locally"]
    Cache --> Instantiate
    
    Instantiate --> Ready["Component ready"]
    Return --> Ready
```

Sources: [src/pyannote/audio/pipelines/utils/getter.py:37-247](), [src/pyannote/audio/core/model.py:497-656](), [src/pyannote/audio/core/pipeline.py:135-301]()

## Component-Specific Loading

### Model Loading

The `Model.from_pretrained()` class method implements the loading pattern for PyTorch Lightning models:

**Model.from_pretrained() Source Resolution**

```mermaid
graph TB
    Input["Model.from_pretrained(checkpoint, ...)"]
    
    CheckType{"checkpoint type?"}
    
    Input --> CheckType
    
    CheckType -->|"io.BytesIO"| ByteBuffer["path_to_model_checkpoint = checkpoint<br/>otel_origin = 'local'"]
    CheckType -->|"os.path.isfile()"| LocalFile["path_to_model_checkpoint = checkpoint<br/>otel_origin = 'local'"]
    CheckType -->|"os.path.isdir()"| LocalDir["path_to_model_checkpoint = <br/>checkpoint / subfolder / 'pytorch_model.bin'<br/>otel_origin = 'local'"]
    CheckType -->|"string (not file/dir)"| HFHub["path_to_model_checkpoint = <br/>download_from_hf_hub(checkpoint, AssetFileName.Model, ...)<br/>otel_origin = checkpoint or 'huggingface'"]
    
    ByteBuffer --> Load["pl_load(path_to_model_checkpoint)"]
    LocalFile --> Load
    LocalDir --> Load
    HFHub --> Load
    
    Load --> CheckDeps["check_dependencies(versions)"]
    CheckDeps --> ExtractClass["module = loaded_checkpoint['pyannote.audio']['architecture']['module']<br/>Klass = getattr(import_module(module), class_name)"]
    ExtractClass --> Instantiate["model = Klass.load_from_checkpoint(path_to_model_checkpoint, ...)"]
    Instantiate --> Telemetry["track_model_init(model)"]
    Telemetry --> Return["return model"]
```

Sources: [src/pyannote/audio/core/model.py:497-656]()

**Supported source types:**

| Source Type | Example | Resolution | Notes |
|------------|---------|------------|-------|
| `io.BytesIO` | `io.BytesIO(checkpoint_bytes)` | Used directly | Model only |
| Local file | `"/path/to/checkpoint.ckpt"` | Used as-is | Must be `pytorch_model.bin` or `.ckpt` file |
| Local directory | `"/path/to/model/"` | Looks for `pytorch_model.bin` | Default model filename |
| Local directory + subfolder | `checkpoint="/path/", subfolder="v1"` | Looks for `v1/pytorch_model.bin` | Subfolder appended to path |
| HF Hub identifier | `"pyannote/segmentation-3.0"` | Downloads via `download_from_hf_hub()` | Cached locally |

Sources: [src/pyannote/audio/core/model.py:547-593]()

### Pipeline Loading

The `Pipeline.from_pretrained()` class method implements the loading pattern for pipelines, with special handling for YAML configuration files:

**Pipeline.from_pretrained() Source Resolution**

```mermaid
graph TB
    Input["Pipeline.from_pretrained(checkpoint, ...)"]
    
    CheckType{"checkpoint type?"}
    
    Input --> CheckType
    
    CheckType -->|"isinstance(checkpoint, dict)"| UseDict["config = checkpoint<br/>model_id = Path.cwd()<br/>otel_origin = 'local'"]
    CheckType -->|"os.path.isdir(checkpoint)"| LocalDir["config_yml = checkpoint / 'config.yaml'<br/>model_id = checkpoint<br/>otel_origin = 'local'"]
    CheckType -->|"os.path.isfile(checkpoint)"| LocalFile["config_yml = checkpoint<br/>model_id = checkpoint.parent<br/>otel_origin = 'local'"]
    CheckType -->|"string (not file/dir)"| HFHub["config_yml = download_from_hf_hub(checkpoint, AssetFileName.Pipeline, ...)<br/>model_id = checkpoint<br/>otel_origin = checkpoint or 'huggingface'"]
    
    UseDict --> Expand["expand_subfolders(config, model_id, ...)"]
    LocalDir --> LoadYAML["config = yaml.load(config_yml)"]
    LocalFile --> LoadYAML
    HFHub --> LoadYAML
    
    LoadYAML --> Expand
    Expand --> CheckDeps["check_dependencies(config['dependencies'])"]
    CheckDeps --> GetClass["Klass = get_class_by_name(config['pipeline']['name'])"]
    GetClass --> Instantiate["pipeline = Klass(**config['pipeline']['params'])"]
    Instantiate --> SetAttrs["pipeline._otel_origin = otel_origin<br/>pipeline._otel_name = pipeline_name"]
    SetAttrs --> InstParams["pipeline.instantiate(config['params'])<br/>if 'params' in config"]
    InstParams --> Telemetry["track_pipeline_init(pipeline)"]
    Telemetry --> Return["return pipeline"]
```

Sources: [src/pyannote/audio/core/pipeline.py:135-301]()

**Supported source types:**

| Source Type | Example | Resolution | Notes |
|------------|---------|------------|-------|
| Python dict | `{"pipeline": {"name": "...", ...}, ...}` | Used as configuration directly | Config already in memory |
| Local directory | `"/path/to/pipeline/"` | Looks for `config.yaml` | Default pipeline filename |
| Local file | `"/path/to/config.yaml"` | Used as-is | Must be YAML file |
| HF Hub identifier | `"pyannote/speaker-diarization-3.1"` | Downloads `config.yaml` | Cached locally |

Sources: [src/pyannote/audio/core/pipeline.py:165-212]()

### Calibration Loading

The `Calibration.from_pretrained()` class method loads isotonic regression models stored in safetensors format:

**Calibration.from_pretrained() Source Resolution**

```mermaid
graph TB
    Input["Calibration.from_pretrained(checkpoint, ...)"]
    
    CheckType{"checkpoint type?"}
    
    Input --> CheckType
    
    CheckType -->|"os.path.isdir()"| LocalDir["path_to_calibration_checkpoint = <br/>checkpoint / subfolder / 'calibration.safetensors'"]
    CheckType -->|"os.path.isfile()"| LocalFile["path_to_calibration_checkpoint = checkpoint"]
    CheckType -->|"string (not file/dir)"| HFHub["path_to_calibration_checkpoint = <br/>download_from_hf_hub(checkpoint, AssetFileName.Calibration, ...)"]
    
    LocalDir --> Load["tensor_dict = safetensors.numpy.load_file(path_to_calibration_checkpoint)"]
    LocalFile --> Load
    HFHub --> Load
    
    Load --> FromDict["Calibration.from_tensor_dict(tensor_dict)"]
    FromDict --> SetAttrs["calibration.X_min_ = tensor_dict['X_min_']<br/>calibration.X_max_ = tensor_dict['X_max_']<br/>calibration.X_thresholds_ = tensor_dict['X_thresholds_']<br/>calibration.y_thresholds_ = tensor_dict['y_thresholds_']<br/>calibration.increasing_ = tensor_dict['increasing_']"]
    SetAttrs --> BuildInterp["calibration.f_ = scipy.interpolate.interp1d(...)"]
    BuildInterp --> Return["return calibration"]
```

Sources: [src/pyannote/audio/core/calibration.py:158-227](), [src/pyannote/audio/core/calibration.py:101-138]()

**Supported source types:**

| Source Type | Example | Resolution | Notes |
|------------|---------|------------|-------|
| Local directory | `"/path/to/pipeline/"` | Looks for `calibration.safetensors` | Can use subfolder |
| Local file | `"/path/to/calibration.safetensors"` | Used as-is | Must be safetensors file |
| HF Hub identifier | `"pyannote/speaker-diarization-3.1"` | Downloads `calibration.safetensors` | Cached locally |

Sources: [src/pyannote/audio/core/calibration.py:186-227]()

### PLDA Loading

The `PLDA.from_pretrained()` class method loads PLDA transformation matrices for VBx clustering:

**PLDA.from_pretrained() Source Resolution**

```mermaid
graph TB
    Input["PLDA.from_pretrained(checkpoint, ...)"]
    
    CheckType{"checkpoint type?"}
    
    Input --> CheckType
    
    CheckType -->|"os.path.isdir()"| LocalDir["path_to_transform = checkpoint / subfolder / 'xvec_transform.npz'<br/>path_to_plda = checkpoint / subfolder / 'plda.npz'"]
    CheckType -->|"string (not dir)"| HFHub["path_to_transform = download_from_hf_hub(checkpoint, 'xvec_transform.npz', ...)<br/>path_to_plda = download_from_hf_hub(checkpoint, 'plda.npz', ...)"]
    
    LocalDir --> Init["PLDA(path_to_transform, path_to_plda)"]
    HFHub --> Init
    
    Init --> Setup["_xvec_tf, _plda_tf, _plda_psi = vbx_setup(transform_npz, plda_npz)"]
    Setup --> Return["return plda"]
```

Sources: [src/pyannote/audio/core/plda.py:66-135](), [src/pyannote/audio/utils/vbx.py:181-218]()

**Supported source types:**

| Source Type | Example | Resolution | Notes |
|------------|---------|------------|-------|
| Local directory | `"/path/to/pipeline/"` | Looks for `xvec_transform.npz` and `plda.npz` | Can use subfolder |
| HF Hub identifier | `"pyannote/speaker-diarization-3.1"` | Downloads both `.npz` files | Cached locally |

Note: PLDA requires **two files** (`xvec_transform.npz` and `plda.npz`), unlike other components that have a single file.

Sources: [src/pyannote/audio/core/plda.py:95-135]()

## Helper Functions

The `pyannote.audio.pipelines.utils.getter` module provides simplified loading functions that implement the unified pattern with automatic type detection:

### get_model()

The `get_model()` function accepts `Model` instances, strings, or dictionaries and returns a model in `eval` mode:

**get_model() Type Resolution**

```mermaid
graph TB
    Input["get_model(model, token=None, cache_dir=None)"]
    
    CheckType{"model type?"}
    
    Input --> CheckType
    
    CheckType -->|"isinstance(model, Model)"| ReturnModel["return model"]
    CheckType -->|"isinstance(model, str)"| LoadStr["_model = Model.from_pretrained(model, token=token, cache_dir=cache_dir, strict=False)"]
    CheckType -->|"isinstance(model, Mapping)"| LoadDict["model.setdefault('token', token)<br/>model.setdefault('cache_dir', cache_dir)<br/>_model = Model.from_pretrained(**model)"]
    CheckType -->|"other type"| Error["raise TypeError(...)"]
    
    LoadStr --> EvalMode["_model.eval()"]
    LoadDict --> EvalMode
    
    EvalMode --> ReturnModel
```

Sources: [src/pyannote/audio/pipelines/utils/getter.py:74-136]()

**Usage examples:**

```python
from pyannote.audio.pipelines.utils import get_model

# Pass Model instance directly
model = get_model(my_model)

# Pass string identifier
model = get_model("pyannote/segmentation-3.0")

# Pass dictionary with parameters
model = get_model({
    "checkpoint": "pyannote/segmentation-3.0",
    "map_location": torch.device("cuda")
})
```

Sources: [src/pyannote/audio/pipelines/utils/getter.py:98-103]()

### get_pipeline()

The `get_pipeline()` function accepts `Pipeline` instances, strings, or dictionaries:

**get_pipeline() Type Resolution**

```mermaid
graph TB
    Input["get_pipeline(pipeline, token=None, cache_dir=None)"]
    
    CheckType{"pipeline type?"}
    
    Input --> CheckType
    
    CheckType -->|"isinstance(pipeline, Pipeline)"| ReturnPipe["return pipeline"]
    CheckType -->|"isinstance(pipeline, str)"| LoadStr["_pipeline = Pipeline.from_pretrained(pipeline, token=token, cache_dir=cache_dir)"]
    CheckType -->|"isinstance(pipeline, dict)"| CheckDict{"'checkpoint' in pipeline?"}
    CheckType -->|"other type"| Error["raise TypeError(...)"]
    
    CheckDict -->|"yes"| LoadDictCheckpoint["pipeline.setdefault('token', token)<br/>pipeline.setdefault('cache_dir', cache_dir)<br/>_pipeline = Pipeline.from_pretrained(**pipeline)"]
    CheckDict -->|"no"| LoadDictAsConfig["_pipeline = Pipeline.from_pretrained(pipeline, token=token, cache_dir=cache_dir)"]
    
    LoadStr --> CheckNone{"_pipeline is None?"}
    LoadDictCheckpoint --> CheckNone
    LoadDictAsConfig --> CheckNone
    
    CheckNone -->|"yes"| ErrorLoad["raise ValueError('Could not load pipeline')"]
    CheckNone -->|"no"| ReturnPipe
```

Sources: [src/pyannote/audio/pipelines/utils/getter.py:37-68]()

**Usage examples:**

```python
from pyannote.audio.pipelines.utils import get_pipeline

# Pass Pipeline instance directly
pipeline = get_pipeline(my_pipeline)

# Pass string identifier
pipeline = get_pipeline("pyannote/speaker-diarization-3.1")

# Pass dictionary with checkpoint key
pipeline = get_pipeline({
    "checkpoint": "pyannote/speaker-diarization-3.1",
    "revision": "main"
})

# Pass dictionary as config (without checkpoint key)
pipeline = get_pipeline({
    "pipeline": {"name": "pyannote.audio.pipelines.SpeakerDiarization", ...},
    "params": {...}
})
```

Sources: [src/pyannote/audio/pipelines/utils/getter.py:48-57]()

### get_calibration() and get_plda()

The `get_calibration()` and `get_plda()` functions follow the same pattern as `get_model()` and `get_pipeline()`:

**get_calibration() and get_plda() Pattern**

```mermaid
graph TB
    Input["get_calibration(calibration, ...) or get_plda(plda, ...)"]
    
    CheckType{"input type?"}
    
    Input --> CheckType
    
    CheckType -->|"isinstance(input, Asset)"| Return["return input"]
    CheckType -->|"isinstance(input, str)"| LoadStr["Asset.from_pretrained(input, token=token, cache_dir=cache_dir)"]
    CheckType -->|"isinstance(input, Dict)"| LoadDict["input.setdefault('token', token)<br/>input.setdefault('cache_dir', cache_dir)<br/>Asset.from_pretrained(**input)"]
    CheckType -->|"other type"| Error["raise TypeError(...)"]
    
    LoadStr --> Return
    LoadDict --> Return
```

Sources: [src/pyannote/audio/pipelines/utils/getter.py:145-247]()

**Usage examples:**

```python
from pyannote.audio.pipelines.utils import get_calibration, get_plda

# Calibration
calibration = get_calibration("pyannote/speaker-diarization-3.1")
calibration = get_calibration({
    "checkpoint": "pyannote/speaker-diarization-3.1",
    "subfolder": "calibration"
})

# PLDA
plda = get_plda("pyannote/speaker-diarization-3.1")
plda = get_plda({
    "checkpoint": "pyannote/speaker-diarization-3.1",
    "subfolder": "plda"
})
```

Sources: [src/pyannote/audio/pipelines/utils/getter.py:145-247]()

### Type Aliases

The `getter` module defines type aliases for documentation purposes:

```python
PipelineModel = Model | str | Mapping
PipelineCalibration = Calibration | str | Dict
PipelinePLDA = PLDA | str | Dict
PipelineAugmentation = BaseWaveformTransform | Mapping
```

These aliases document the accepted input types for each helper function.

Sources: [src/pyannote/audio/pipelines/utils/getter.py:71-198]()

## Special Cases

### Subfolder Expansion for Pipelines

The `expand_subfolders()` function in pipeline loading resolves `$model/{subfolder}` string references to nested component dictionaries:

**expand_subfolders() Logic**

```mermaid
graph TB
    Input["expand_subfolders(config, model_id, parent_revision, token, cache_dir)"]
    
    Input --> TraverseConfig["Recursively traverse config dict/list"]
    
    TraverseConfig --> CheckValue{"value.startswith('$model/')?"}
    
    CheckValue -->|"no"| Continue["Continue traversing"]
    CheckValue -->|"yes"| ParsePath["subfolder = '/'.join(value.split('/')[1:])"]
    
    ParsePath --> CheckRevision{"'@' in subfolder?"}
    
    CheckRevision -->|"yes"| SplitRevision["subfolder, revision = subfolder.split('@')"]
    CheckRevision -->|"no"| UseParent["revision = parent_revision"]
    
    SplitRevision --> Replace["Replace value with dict"]
    UseParent --> Replace
    
    Replace --> Dict["{'checkpoint': model_id,<br/>'revision': revision,<br/>'subfolder': subfolder,<br/>'token': token,<br/>'cache_dir': cache_dir}"]
    
    Dict --> Continue
    Continue --> Done["Return expanded config"]
```

Sources: [src/pyannote/audio/core/pipeline.py:49-131]()

**Example expansion:**

Configuration before expansion:
```yaml
segmentation: "$model/segmentation"
embedding: "$model/embedding@v1.0"
clustering: "VBxClustering"
```

Configuration after `expand_subfolders()`:
```yaml
segmentation:
  checkpoint: "pyannote/speaker-diarization-3.1"
  subfolder: "segmentation"
  revision: null
  token: "hf_..."
  cache_dir: "/cache"

embedding:
  checkpoint: "pyannote/speaker-diarization-3.1"
  subfolder: "embedding"
  revision: "v1.0"
  token: "hf_..."
  cache_dir: "/cache"

clustering: "VBxClustering"
```

This mechanism allows pipelines to reference components stored in subfolders of the same repository using a compact string syntax.

Sources: [src/pyannote/audio/core/pipeline.py:76-131]()

### BytesIO Support for Models

The `Model.from_pretrained()` method uniquely supports loading from `io.BytesIO` buffers, allowing models to be loaded from in-memory bytes without writing to disk:

```python
import io
from pyannote.audio import Model

# Load checkpoint bytes into memory
with open("checkpoint.ckpt", "rb") as f:
    checkpoint_bytes = f.read()

# Load model from BytesIO buffer
buffer = io.BytesIO(checkpoint_bytes)
model = Model.from_pretrained(buffer)
```

This is useful for scenarios where checkpoints are transferred over networks or stored in non-filesystem storage systems.

Sources: [src/pyannote/audio/core/model.py:547-552](), [src/pyannote/audio/core/model.py:617-619](), [src/pyannote/audio/core/model.py:631-633]()

## Code Reference Summary

**Key Classes and Functions:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `Model.from_pretrained()` | [src/pyannote/audio/core/model.py:497-651]() | Load model checkpoints |
| `Pipeline.from_pretrained()` | [src/pyannote/audio/core/pipeline.py:135-301]() | Load pipeline configurations |
| `expand_subfolders()` | [src/pyannote/audio/core/pipeline.py:49-131]() | Resolve `$model/*` references |
| `download_from_hf_hub()` | [src/pyannote/audio/utils/hf_hub.py:44-104]() | Download assets from HF Hub |
| `check_dependencies()` | [src/pyannote/audio/utils/dependencies.py:59-129]() | Validate version compatibility |
| `get_model()` | [src/pyannote/audio/pipelines/utils/getter.py:74-136]() | Helper for loading models |
| `get_pipeline()` | [src/pyannote/audio/pipelines/utils/getter.py:37-68]() | Helper for loading pipelines |
| `Calibration.from_pretrained()` | [src/pyannote/audio/core/calibration.py:129-199]() | Load calibration assets |
| `PLDA.from_pretrained()` | [src/pyannote/audio/core/plda.py:65-135]() | Load PLDA transformations |
| `strip` command | [src/pyannote/audio/__main__.py:825-876]() | Remove training data from checkpoints |

Sources: [src/pyannote/audio/core/model.py](), [src/pyannote/audio/core/pipeline.py](), [src/pyannote/audio/utils/hf_hub.py](), [src/pyannote/audio/pipelines/utils/getter.py]()

---

# Page: Hugging Face Hub Integration

# Hugging Face Hub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



This document describes how pyannote.audio integrates with the Hugging Face Hub for model and pipeline distribution, downloading, caching, and authentication. It covers loading pretrained resources, authentication mechanisms, offline usage, and caching strategies.

For information about model training and checkpoints, see [8.1 Loading and Storage](#8.1). For information about usage telemetry, see [8.3 Telemetry System](#8.3).

## Overview

pyannote.audio uses the Hugging Face Hub as its primary distribution mechanism for pretrained models, pipelines, and related assets. The integration provides:

- **Centralized Model Repository**: Models and pipelines are hosted on `hf.co/pyannote`
- **Version Control**: Support for specific revisions and branches
- **Authentication**: Token-based access for private and gated resources
- **Offline Support**: Ability to clone and use models without internet connectivity
- **Dependency Checking**: Automatic validation of version compatibility

Sources: [src/pyannote/audio/utils/hf_hub.py:1-105](), [CHANGELOG.md:20-95](), [README.md:10-30]()

## Asset Types and File Structure

### Standard Asset Filenames

The `AssetFileName` enum defines standard filenames for different asset types stored on the Hub:

| Asset Type | Filename | Description |
|------------|----------|-------------|
| Model | `pytorch_model.bin` | PyTorch model checkpoint |
| Pipeline | `config.yaml` | Pipeline configuration |
| Calibration | `calibration.safetensors` | Calibration parameters in SafeTensors format |

Additional files used by specific components:
- **PLDA**: `xvec_transform.npz` and `plda.npz` for VBx clustering

Sources: [src/pyannote/audio/utils/hf_hub.py:35-42]()

### Repository Structure

```mermaid
graph TB
    subgraph "HF Model Repository"
        Root["Repository Root<br/>(e.g., pyannote/segmentation-3.0)"]
        
        ModelFile["pytorch_model.bin"]
        CalibFile["calibration.safetensors"]
        MetadataFiles["README.md<br/>config.json<br/>etc."]
        
        Subfolder1["subfolder1/"]
        SubModel1["pytorch_model.bin"]
        
        Root --> ModelFile
        Root --> CalibFile
        Root --> MetadataFiles
        Root --> Subfolder1
        Subfolder1 --> SubModel1
    end
    
    subgraph "HF Pipeline Repository"
        PRoot["Repository Root<br/>(e.g., pyannote/speaker-diarization-community-1)"]
        
        ConfigYaml["config.yaml"]
        PMetadata["README.md<br/>requirements.txt"]
        
        EmbedFolder["embedding/"]
        EmbedModel["pytorch_model.bin"]
        
        SegFolder["segmentation/"]
        SegModel["pytorch_model.bin"]
        
        PRoot --> ConfigYaml
        PRoot --> PMetadata
        PRoot --> EmbedFolder
        PRoot --> SegFolder
        EmbedFolder --> EmbedModel
        SegFolder --> SegModel
    end
```

**Diagram: Repository Structure on Hugging Face Hub**

Since version 4.0.0, pipeline repositories can include underlying models in subfolders, enabling fully offline usage by cloning the entire repository.

Sources: [CHANGELOG.md:59-80](), [src/pyannote/audio/core/pipeline.py:49-132]()

## Loading Models from Hub

### Model.from_pretrained()

The `Model.from_pretrained()` class method loads models from the Hub or local filesystem:

```python
model = Model.from_pretrained(
    checkpoint="pyannote/segmentation-3.0",
    revision="main",
    token="hf_...",
    cache_dir="/path/to/cache",
    strict=False
)
```

**Parameters:**
- `checkpoint`: Model identifier, local path, or directory
- `revision`: Git revision/branch/tag (optional)
- `token`: Hugging Face authentication token (optional)
- `cache_dir`: Custom cache directory (optional)
- `subfolder`: Folder inside repository (optional)
- `strict`: Whether to strictly enforce state dict key matching
- `map_location`: Device mapping for loading

Sources: [src/pyannote/audio/core/model.py:497-651]()

### Loading Flow

```mermaid
flowchart TD
    Start["Model.from_pretrained(checkpoint)"]
    
    CheckType{"checkpoint type?"}
    
    BytesIO["Load from BytesIO buffer"]
    File["Load from local file"]
    Dir["Load from local directory<br/>(subfolder if specified)"]
    Hub["Download from Hugging Face Hub"]
    
    Download["download_from_hf_hub()<br/>model_id, AssetFileName.Model"]
    
    Cache["huggingface_hub cache"]
    
    LoadCheckpoint["pl_load()<br/>(PyTorch Lightning load)"]
    
    CheckDeps["check_dependencies()<br/>Validate pyannote.audio version"]
    
    GetClass["Import model class<br/>from checkpoint metadata"]
    
    Instantiate["Klass.load_from_checkpoint()"]
    
    Telemetry["track_model_init()<br/>(Set _otel_origin)"]
    
    Return["Return Model instance"]
    
    Start --> CheckType
    
    CheckType -->|"io.BytesIO"| BytesIO
    CheckType -->|"isfile()"| File
    CheckType -->|"isdir()"| Dir
    CheckType -->|"str (HF repo)"| Hub
    
    BytesIO --> LoadCheckpoint
    File --> LoadCheckpoint
    Dir --> LoadCheckpoint
    
    Hub --> Download
    Download --> Cache
    Cache --> LoadCheckpoint
    
    LoadCheckpoint --> CheckDeps
    CheckDeps --> GetClass
    GetClass --> Instantiate
    Instantiate --> Telemetry
    Telemetry --> Return
```

**Diagram: Model Loading Flow**

Sources: [src/pyannote/audio/core/model.py:497-651](), [src/pyannote/audio/utils/hf_hub.py:44-105]()

### Origin Tracking

Models track their origin for telemetry purposes via the `_otel_origin` attribute:

| Origin Pattern | Value | Description |
|----------------|-------|-------------|
| `pyannote/*` | Full repo ID | Official pyannote model |
| `pyannoteai/*` | Full repo ID | Official pyannoteAI model |
| Other HF repos | `"huggingface"` | Third-party Hub model |
| Local files | `"local"` | Local checkpoint |

Sources: [src/pyannote/audio/core/model.py:547-592](), [src/pyannote/audio/telemetry/metrics.py]() (referenced)

## Loading Pipelines from Hub

### Pipeline.from_pretrained()

The `Pipeline.from_pretrained()` class method loads pipelines with their complete configuration:

```python
pipeline = Pipeline.from_pretrained(
    checkpoint="pyannote/speaker-diarization-community-1",
    revision="main",
    token="hf_...",
    cache_dir="/path/to/cache"
)
```

**Parameters:**
- `checkpoint`: Pipeline identifier, local path, directory, or dict
- `revision`: Git revision/branch/tag (optional)
- `token`: Hugging Face authentication token (optional)
- `cache_dir`: Custom cache directory (optional)
- `hparams_file`: Override hyperparameters file (optional)

Sources: [src/pyannote/audio/core/pipeline.py:135-301]()

### Pipeline Configuration Expansion

Pipeline configurations can reference models using `$model/{subfolder}` syntax, which gets automatically expanded:

```yaml
# Original config.yaml
pipeline:
  name: pyannote.audio.pipelines.SpeakerDiarization
  params:
    segmentation: $model/segmentation
    embedding: $model/embedding@v1.0

# Expanded internally to:
pipeline:
  name: pyannote.audio.pipelines.SpeakerDiarization
  params:
    segmentation:
      checkpoint: pyannote/speaker-diarization-community-1
      subfolder: segmentation
      revision: main
      token: hf_...
      cache_dir: /path/to/cache
    embedding:
      checkpoint: pyannote/speaker-diarization-community-1
      subfolder: embedding
      revision: v1.0
      token: hf_...
      cache_dir: /path/to/cache
```

This enables pipelines to bundle all their dependencies in a single repository.

Sources: [src/pyannote/audio/core/pipeline.py:49-132]()

### Pipeline Loading Flow

```mermaid
flowchart TD
    Start["Pipeline.from_pretrained(checkpoint)"]
    
    CheckType{"checkpoint type?"}
    
    Dict["Use checkpoint dict directly"]
    Dir["Look for config.yaml in directory"]
    File["Load from config.yaml file"]
    Hub["Download config.yaml from Hub"]
    
    Download["download_from_hf_hub()<br/>model_id, AssetFileName.Pipeline"]
    
    LoadYAML["yaml.load(config_yml)"]
    
    Expand["expand_subfolders()<br/>Process $model/* references"]
    
    CheckDeps["check_dependencies()<br/>Validate versions"]
    
    GetClass["get_class_by_name()<br/>pipeline['name']"]
    
    Instantiate["Klass(**params)"]
    
    Configure["Apply freeze, params,<br/>preprocessors from config"]
    
    Telemetry["track_pipeline_init()<br/>(Set _otel_origin, _otel_name)"]
    
    Return["Return Pipeline instance"]
    
    Start --> CheckType
    
    CheckType -->|"isinstance(dict)"| Dict
    CheckType -->|"isdir()"| Dir
    CheckType -->|"isfile()"| File
    CheckType -->|"str (HF repo)"| Hub
    
    Dict --> Expand
    Dir --> LoadYAML
    File --> LoadYAML
    
    Hub --> Download
    Download --> LoadYAML
    
    LoadYAML --> Expand
    Expand --> CheckDeps
    CheckDeps --> GetClass
    GetClass --> Instantiate
    Instantiate --> Configure
    Configure --> Telemetry
    Telemetry --> Return
```

**Diagram: Pipeline Loading Flow**

Sources: [src/pyannote/audio/core/pipeline.py:135-301]()

## Authentication

### Token Types

pyannote.audio distinguishes between different token types:

1. **Hugging Face Tokens** (start with `hf_`): Used for Hub authentication
2. **pyannoteAI API Keys** (other format): Used for pyannoteAI services, not passed to Hub

The `download_from_hf_hub()` function filters out non-HF tokens:

```python
# Token filtering logic
if isinstance(token, str) and not token.startswith("hf_"):
    token = None  # Don't pass pyannoteAI keys to HF Hub
```

Sources: [src/pyannote/audio/utils/hf_hub.py:74-77]()

### Authentication Flow

```mermaid
flowchart TD
    LoadRequest["from_pretrained(checkpoint, token)"]
    
    CheckToken{"Token provided?"}
    
    CheckPrefix{"Starts with 'hf_'?"}
    
    UseToken["Pass token to hf_hub_download()"]
    UseNone["Pass token=None to hf_hub_download()"]
    
    HFDownload["hf_hub_download()"]
    
    CheckAccess{"Access granted?"}
    
    Success["Download successful"]
    
    Error403["HfHubHTTPError (403)"]
    
    ShowHelp["Display helpful error message:<br/>- Visit repo to accept conditions<br/>- Create token at hf.co/settings/tokens<br/>- Use token parameter"]
    
    LoadRequest --> CheckToken
    
    CheckToken -->|"Yes"| CheckPrefix
    CheckToken -->|"No"| UseNone
    
    CheckPrefix -->|"Yes"| UseToken
    CheckPrefix -->|"No (pyannoteAI key)"| UseNone
    
    UseToken --> HFDownload
    UseNone --> HFDownload
    
    HFDownload --> CheckAccess
    
    CheckAccess -->|"Public/Authenticated"| Success
    CheckAccess -->|"Private/Gated"| Error403
    
    Error403 --> ShowHelp
```

**Diagram: Authentication Flow**

Sources: [src/pyannote/audio/utils/hf_hub.py:44-105]()

### Gated and Private Models

Many pyannote models require accepting user conditions before downloading:

1. Visit the model page (e.g., `https://hf.co/pyannote/speaker-diarization-community-1`)
2. Accept the user conditions
3. Create an authentication token at `https://hf.co/settings/tokens`
4. Use the token when loading:

```python
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="hf_..."
)
```

Sources: [src/pyannote/audio/utils/hf_hub.py:91-104](), [README.md:28-29]()

## Offline Usage

### Cloning Repositories

Since version 4.0.0, pipelines can be used fully offline by cloning their repositories:

```bash
# Install git-lfs
git lfs install

# Clone pipeline repository (use HF token as password if prompted)
git clone https://hf.co/pyannote/speaker-diarization-community-1 \
    /path/to/local/pyannote-speaker-diarization-community-1
```

Then load from the local directory:

```python
from pyannote.audio import Pipeline

# Load from local directory (no internet required)
pipeline = Pipeline.from_pretrained(
    '/path/to/local/pyannote-speaker-diarization-community-1'
)

diarization = pipeline("audio.wav")
```

Sources: [CHANGELOG.md:59-80](), [README.md:63-79]()

### Offline Model Loading

```mermaid
flowchart LR
    subgraph "Online (First Time)"
        HF1["Hugging Face Hub<br/>pyannote/speaker-diarization-community-1"]
        GitClone["git clone"]
        Local1["Local Directory<br/>/path/to/pyannote-speaker-diarization-community-1"]
        
        HF1 -->|"Download all files"| GitClone
        GitClone --> Local1
    end
    
    subgraph "Offline (Subsequent Use)"
        Local2["Local Directory<br/>/path/to/pyannote-speaker-diarization-community-1"]
        
        Config["config.yaml"]
        Seg["segmentation/<br/>pytorch_model.bin"]
        Embed["embedding/<br/>pytorch_model.bin"]
        
        LoadPipeline["Pipeline.from_pretrained()"]
        LoadModels["Load embedded models<br/>from subfolders"]
        
        Local2 --> Config
        Local2 --> Seg
        Local2 --> Embed
        
        Config --> LoadPipeline
        Seg --> LoadModels
        Embed --> LoadModels
        
        LoadPipeline --> LoadModels
    end
```

**Diagram: Offline Usage Flow**

Since pipelines can now include their underlying models in subfolders, a single `git clone` downloads everything needed for offline use.

Sources: [CHANGELOG.md:59-80](), [src/pyannote/audio/core/pipeline.py:49-132]()

## Caching

### Cache Directory

pyannote.audio uses the standard `huggingface_hub` cache directory:

- **Default Location**: `~/.cache/huggingface/hub/`
- **Custom Location**: Set via `cache_dir` parameter or `HF_HOME` environment variable
- **Breaking Change**: Version 4.0.0 removed `PYANNOTE_CACHE` in favor of HF standard

```python
# Use custom cache directory
model = Model.from_pretrained(
    "pyannote/segmentation-3.0",
    cache_dir="/custom/cache/path"
)
```

Sources: [CHANGELOG.md:94](), [src/pyannote/audio/core/model.py:506](), [src/pyannote/audio/core/pipeline.py:142]()

### Cache Structure

The `huggingface_hub` library manages a content-addressed cache with symbolic links:

```
~/.cache/huggingface/hub/
├── models--pyannote--segmentation-3.0/
│   ├── refs/
│   │   └── main
│   ├── snapshots/
│   │   └── abc123.../
│   │       ├── pytorch_model.bin
│   │       └── config.json
│   └── blobs/
│       └── [content-addressed files]
└── models--pyannote--speaker-diarization-community-1/
    ├── refs/
    ├── snapshots/
    └── blobs/
```

Multiple revisions can coexist without duplicating shared files due to content-addressable storage.

Sources: [src/pyannote/audio/utils/hf_hub.py:44-105]() (uses `hf_hub_download` which manages this structure)

## Loading Other Assets

### Calibration

Calibration objects for converting logits to probabilities can be loaded from Hub:

```python
from pyannote.audio.core.calibration import Calibration

calibration = Calibration.from_pretrained(
    "pyannote/segmentation-3.0",
    subfolder="calibration",
    token="hf_..."
)

# Apply calibration
probabilities = calibration.predict(logits)
```

Sources: [src/pyannote/audio/core/calibration.py:129-199]()

### PLDA

PLDA transformations for VBx clustering:

```python
from pyannote.audio.core.plda import PLDA

plda = PLDA.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    subfolder="plda",
    token="hf_..."
)

# Transform embeddings to PLDA space
plda_embeddings = plda(embeddings)
```

Sources: [src/pyannote/audio/core/plda.py:65-135]()

## Error Handling and Troubleshooting

### Common Errors

**HfHubHTTPError (404)**
- Model/pipeline not found
- Check repository ID spelling
- Verify repository exists on Hub

**HfHubHTTPError (403)**  
- Authentication required
- Accept user conditions on model page
- Provide valid HF token

**MissingDependency / WrongDependencyVersion**
- Incompatible pyannote.audio version
- Update pyannote.audio or use `PYANNOTE_SKIP_DEPENDENCY_CHECK=1`

Sources: [src/pyannote/audio/utils/hf_hub.py:91-104](), [src/pyannote/audio/utils/dependencies.py:32-129]()

### Error Message Example

When loading fails due to access restrictions:

```
Could not download Model from pyannote/segmentation-3.0.
It might be because the repository is private or gated:

* visit https://hf.co/pyannote/segmentation-3.0 to accept user conditions
* visit https://hf.co/settings/tokens to create an authentication token
* load the Model with the `token` argument:
    >>> Model.from_pretrained('pyannote/segmentation-3.0', token='hf_....')
```

Sources: [src/pyannote/audio/utils/hf_hub.py:93-103]()

## Dependency Checking

### Version Validation

When loading models or pipelines, pyannote.audio checks that dependencies match the versions used during training:

```python
# Stored in checkpoint
checkpoint["pyannote.audio"]["versions"] = {
    "pyannote.audio": "4.0.0"
}

# Validated on load
check_dependencies(
    {"pyannote.audio": "4.0.0"},
    "Model"  # or "Pipeline"
)
```

**Compatibility Rules:**
- Major version must match for pyannote.audio >= 4.x
- Pre-4.0 models may work with newer versions (best effort)
- Set `PYANNOTE_SKIP_DEPENDENCY_CHECK=1` to bypass (not recommended)

Sources: [src/pyannote/audio/core/model.py:605-606](), [src/pyannote/audio/utils/dependencies.py:59-129]()

### Skipping Checks

To bypass dependency checking (use with caution):

```bash
export PYANNOTE_SKIP_DEPENDENCY_CHECK=1
```

This issues warnings instead of raising exceptions when version mismatches are detected.

Sources: [src/pyannote/audio/utils/dependencies.py:70-95]()

## CLI Integration

The command-line interface uses Hub integration for downloading and applying pipelines:

```bash
# Download pipeline and cache locally
pyannote-audio download \
    pyannote/speaker-diarization-community-1 \
    hf_token \
    --cache /path/to/cache

# Apply pipeline from Hub
pyannote-audio apply \
    pyannote/speaker-diarization-community-1 \
    audio.wav \
    --into output.rttm \
    --cache /path/to/cache
```

Sources: [src/pyannote/audio/__main__.py:280-410]()

## Summary

The Hugging Face Hub integration provides pyannote.audio with:

1. **Centralized Distribution**: Models and pipelines hosted on `hf.co/pyannote`
2. **Authentication**: Token-based access for gated resources
3. **Offline Support**: Clone repositories for air-gapped deployments  
4. **Caching**: Efficient storage using `huggingface_hub` cache
5. **Version Control**: Support for revisions and dependency checking
6. **Unified API**: Consistent `from_pretrained()` across Model, Pipeline, Calibration, and PLDA

The integration seamlessly handles both online and offline workflows, with automatic fallback to cached versions when available.

Sources: [src/pyannote/audio/utils/hf_hub.py:1-105](), [src/pyannote/audio/core/model.py:497-651](), [src/pyannote/audio/core/pipeline.py:135-301]()

---

# Page: Device Management

# Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



## Purpose and Scope

Device management in `pyannote.audio` controls where computational operations execute—on CPU, CUDA (NVIDIA GPUs), or MPS (Apple Silicon). The system provides unified device handling across pipelines, models, and inference objects to enable hardware acceleration while maintaining fallback to CPU when specialized hardware is unavailable.

For information about loading models and pipelines from different sources, see [Loading from Multiple Sources](#7.1).

Sources: [src/pyannote/audio/core/pipeline.py:480-511](), [src/pyannote/audio/__main__.py:59-96]()

---

## Supported Device Types

The system supports three device types, represented by the `Device` enum in CLI contexts:

| Device Type | Description | Availability Check |
|------------|-------------|-------------------|
| `CPU` | Standard CPU execution | Always available |
| `CUDA` | NVIDIA GPU acceleration | `torch.cuda.is_available()` |
| `MPS` | Apple Silicon GPU acceleration | `torch.backends.mps.is_available()` |
| `AUTO` | Automatic selection (CUDA → MPS → CPU) | Checks CUDA, then MPS, then defaults to CPU |

The automatic device selection prioritizes CUDA over MPS when both are available, reflecting typical deployment scenarios where CUDA devices provide better performance.

Sources: [src/pyannote/audio/__main__.py:59-63]()

---

## Device Selection and Parsing

### Automatic Device Selection

```mermaid
flowchart TD
    Start["parse_device(Device.AUTO)"] --> CheckCUDA{"torch.cuda.is_available()?"}
    CheckCUDA -->|Yes| ReturnCUDA["return torch.device('cuda')"]
    CheckCUDA -->|No| CheckMPS{"torch.backends.mps.is_available()?"}
    CheckMPS -->|Yes| ReturnMPS["return torch.device('mps')"]
    CheckMPS -->|No| ReturnCPU["return torch.device('cpu')"]
```

**Diagram: Automatic Device Selection Flow**

The `parse_device()` function in the CLI converts the `Device` enum to a `torch.device` instance. When `Device.AUTO` is specified, the function performs availability checks in order of preference.

Sources: [src/pyannote/audio/__main__.py:85-96]()

---

## Pipeline Device Management

### Pipeline.to() Method

The `Pipeline.to()` method serves as the primary interface for device management, moving all pipeline components to the specified device:

```mermaid
graph TB
    subgraph "Pipeline Components"
        Pipeline["Pipeline instance"]
        Pipelines["_pipelines dict<br/>(nested pipelines)"]
        Models["_models dict<br/>(Model instances)"]
        Inferences["_inferences dict<br/>(BaseInference instances)"]
    end
    
    subgraph "to() Method Execution"
        Call["pipeline.to(device)"]
        IterPipelines["Iterate _pipelines"]
        IterModels["Iterate _models"]
        IterInferences["Iterate _inferences"]
        SetDevice["self.device = device"]
    end
    
    Pipeline --> Call
    Call --> IterPipelines
    IterPipelines --> Pipelines
    Call --> IterModels
    IterModels --> Models
    Call --> IterInferences
    IterInferences --> Inferences
    Call --> SetDevice
```

**Diagram: Pipeline Component Device Movement**

The method implementation iterates through three internal dictionaries:

1. **`_pipelines`**: Nested `Pipeline` instances (recursively applies device movement)
2. **`_models`**: `Model` instances (moved via PyTorch's standard `.to()`)
3. **`_inferences`**: `BaseInference` instances (custom device movement logic)

After moving all components, the pipeline stores the device in `self.device` for reference.

Sources: [src/pyannote/audio/core/pipeline.py:480-500]()

### Pipeline.cuda() Convenience Method

The `Pipeline.cuda()` method provides a convenience wrapper around `Pipeline.to()` for CUDA devices:

```python
# Without device index - uses default CUDA device
pipeline.cuda()  # Equivalent to pipeline.to(torch.device("cuda"))

# With device index - uses specific CUDA device
pipeline.cuda(0)  # Equivalent to pipeline.to(torch.device("cuda", 0))

# With torch.device object
pipeline.cuda(torch.device("cuda", 1))
```

The method validates that the provided device is a CUDA device and raises a `ValueError` if a non-CUDA device is passed.

Sources: [src/pyannote/audio/core/pipeline.py:502-511]()

---

## Model Device Management

Models in `pyannote.audio` inherit from `lightning.LightningModule`, which itself inherits from `torch.nn.Module`. This inheritance chain provides standard PyTorch device management capabilities.

### Device Movement in Model Setup

During model setup, newly added task-dependent layers must be moved to the same device as the existing model:

```mermaid
sequenceDiagram
    participant Setup as "Model.setup()"
    participant Before as "Module List (before)"
    participant Build as "Model.build()"
    participant After as "Module List (after)"
    participant Device as "model.device"
    
    Setup->>Before: Record existing modules
    Setup->>Build: Add task-dependent layers
    Build->>After: New modules added
    Setup->>After: Find modules not in Before
    loop For each new module
        Setup->>Device: module.to(self.device)
    end
```

**Diagram: Task-Dependent Layer Device Movement**

This ensures that when a model is assigned a task and new layers are added (e.g., classification heads), these layers reside on the same device as the pre-existing layers.

Sources: [src/pyannote/audio/core/model.py:224-227]()

---

## Attribute-Based Device Tracking

The `Pipeline` class extends attribute management to track `Model` and `BaseInference` instances separately from other attributes. This enables the `Pipeline.to()` method to enumerate and move only the relevant components.

### Custom Attribute Setters and Getters

```mermaid
classDiagram
    class Pipeline {
        -Dict~str,Model~ _models
        -Dict~str,BaseInference~ _inferences
        -Dict~str,Any~ _parameters
        -Dict~str,Pipeline~ _pipelines
        +__setattr__(name, value)
        +__getattr__(name)
        +to(device)
    }
    
    class Model {
        <<torch.nn.Module>>
        +to(device)
    }
    
    class BaseInference {
        +to(device)
    }
    
    Pipeline --o Model : _models contains
    Pipeline --o BaseInference : _inferences contains
```

**Diagram: Pipeline Attribute Management for Device Tracking**

When assigning an attribute to a `Pipeline`:
- `nn.Module` instances (including `Model`) → stored in `_models`
- `BaseInference` instances → stored in `_inferences`
- Other values → stored in `_parameters` or other internal dicts

This separation allows `Pipeline.to()` to iterate only over components that need device movement.

Sources: [src/pyannote/audio/core/pipeline.py:308-377]()

---

## Device Detection and Enumeration

The `get_devices()` utility function provides a list of available devices for pipeline use:

```python
# Get all available devices
devices = get_devices()
# Returns: [torch.device("cuda:0"), torch.device("cuda:1"), ...] or [torch.device("cpu")]

# Request specific number of devices (will cycle through available devices if needed)
devices = get_devices(needs=4)
# Returns: 4 devices, cycling through available GPUs or repeating CPU
```

### Implementation Logic

| Scenario | Returns |
|----------|---------|
| No GPUs available | `[torch.device("cpu")]` (repeated `needs` times if specified) |
| N GPUs available | `[torch.device("cuda:0"), ..., torch.device("cuda:N-1")]` |
| `needs > N` GPUs | Cycles through available GPUs using `itertools.cycle()` |

Sources: [src/pyannote/audio/pipelines/utils/getter.py:280-306]()

---

## CLI Integration

All CLI commands that execute pipelines support device specification via the `--device` option:

### Command-Line Device Specification

```bash
# Automatic device selection (default)
pyannote-audio apply pipeline.yaml audio.wav --device auto

# Explicit CPU
pyannote-audio benchmark pipeline.yaml protocol --device cpu

# Explicit CUDA
pyannote-audio optimize config.yaml protocol --device cuda

# Explicit MPS (Apple Silicon)
pyannote-audio apply pipeline.yaml audio.wav --device mps
```

### CLI Device Handling Pattern

```mermaid
flowchart LR
    subgraph "CLI Command"
        ArgParse["Parse --device argument"]
        ParseDev["parse_device(device)"]
        TorchDev["torch.device instance"]
    end
    
    subgraph "Pipeline Execution"
        LoadPipe["Load Pipeline"]
        MoveDev["pipeline.to(torch_device)"]
        Execute["Execute pipeline"]
    end
    
    ArgParse --> ParseDev
    ParseDev --> TorchDev
    TorchDev --> LoadPipe
    LoadPipe --> MoveDev
    MoveDev --> Execute
```

**Diagram: CLI Device Handling Flow**

Each CLI command that executes a pipeline follows this pattern:
1. Accept `--device` option (defaults to `Device.AUTO`)
2. Parse device string to `torch.device` via `parse_device()`
3. Load pipeline from configuration or hub
4. Move pipeline to device using `pipeline.to(torch_device)`
5. Execute pipeline operations

Sources: [src/pyannote/audio/__main__.py:138-140](), [src/pyannote/audio/__main__.py:182-183](), [src/pyannote/audio/__main__.py:373-375](), [src/pyannote/audio/__main__.py:390-391](), [src/pyannote/audio/__main__.py:559-561](), [src/pyannote/audio/__main__.py:609-610]()

---

## Configuration-Based Device Assignment

Pipelines loaded via `Pipeline.from_pretrained()` can specify a default device in their configuration file:

```yaml
pipeline:
  name: pyannote.audio.pipelines.SpeakerDiarization
  params:
    segmentation: model/segmentation
    embedding: model/embedding

# Optional device specification
device: cuda
```

When the configuration includes a `device` key, the pipeline attempts to move itself to that device during instantiation. If the device is unavailable (e.g., CUDA not available), a `RuntimeError` is caught and printed.

Sources: [src/pyannote/audio/core/pipeline.py:293-299]()

---

## Practical Usage Patterns

### Pattern 1: Explicit Device Assignment

```python
import torch
from pyannote.audio import Pipeline

pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1")

# Explicit CUDA
pipeline.to(torch.device("cuda"))

# Specific GPU
pipeline.to(torch.device("cuda", 1))

# CPU
pipeline.to(torch.device("cpu"))
```

### Pattern 2: Conditional Device Assignment

```python
import torch
from pyannote.audio import Pipeline

pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1")

# Move to CUDA if available, otherwise CPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
pipeline.to(device)
```

### Pattern 3: Convenience Method

```python
from pyannote.audio import Pipeline

pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1")

# Convenience method for CUDA
pipeline.cuda()
```

Sources: [src/pyannote/audio/core/pipeline.py:480-511](), [README.md:42]()

---

## Device Tracking and Reproducibility

The pipeline stores its current device in the `self.device` attribute, which is used by the `__call__` method to ensure reproducibility by fixing the random seed for the appropriate device:

```python
def __call__(self, file: AudioFile, preload: bool = False, **kwargs):
    fix_reproducibility(getattr(self, "device", torch.device("cpu")))
    # ... rest of processing
```

If no device has been explicitly set, it defaults to CPU for reproducibility purposes.

Sources: [src/pyannote/audio/core/pipeline.py:427]()

---

## Summary

Device management in `pyannote.audio` provides:

| Component | Device Management Method | Notes |
|-----------|--------------------------|-------|
| `Pipeline` | `.to(device)`, `.cuda()` | Moves all sub-components (models, inferences, nested pipelines) |
| `Model` | `.to(device)` (inherited from PyTorch) | Standard PyTorch device movement |
| `BaseInference` | `.to(device)` | Custom implementation for inference objects |
| CLI commands | `--device` option | Supports `cpu`, `cuda`, `mps`, `auto` |
| Configuration | `device:` key in YAML | Optional default device in pipeline config |

The system prioritizes CUDA when available, falls back to MPS on Apple Silicon, and ultimately to CPU if no accelerators are available.

Sources: [src/pyannote/audio/core/pipeline.py:480-511](), [src/pyannote/audio/__main__.py:59-96]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



## Purpose and Scope

This document describes pyannote.audio's dependency checking system, which validates that loaded components (models, pipelines) are compatible with the current environment. The system ensures that components trained with specific versions of dependencies can be loaded safely, or warns/fails when version mismatches are detected.

For information about loading components from various sources, see [Loading from Multiple Sources](#7.1). For device management after loading, see [Device Management](#7.3).

---

## System Overview

The dependency management system tracks which versions of dependencies were used to train or create each component (models, pipelines, etc.) and validates them against the installed versions when loading. This prevents runtime errors caused by API changes or incompatibilities between versions.

```mermaid
flowchart TD
    subgraph "Component Creation"
        Train["Model/Pipeline Training"]
        Save["Save Checkpoint/Config"]
        EmbedVer["Embed Version Info"]
    end
    
    subgraph "Component Loading"
        Load["Load Checkpoint/Config"]
        Extract["Extract Dependencies"]
        Check["check_dependencies()"]
    end
    
    subgraph "Validation"
        EnvVar{"PYANNOTE_SKIP_<br/>DEPENDENCY_CHECK?"}
        VersionCheck["Version Comparison"]
        Compatible{"Compatible?"}
    end
    
    subgraph "Outcome"
        Success["Component Loaded"]
        Warn["Warning + Continue"]
        Fail["Exception Raised"]
    end
    
    Train --> Save
    Save --> EmbedVer
    
    EmbedVer -.-> Load
    Load --> Extract
    Extract --> Check
    
    Check --> EnvVar
    EnvVar -->|"No/False"| VersionCheck
    EnvVar -->|"Yes/True"| Warn
    
    VersionCheck --> Compatible
    Compatible -->|"Yes"| Success
    Compatible -->|"No"| Fail
```

Sources: [src/pyannote/audio/utils/dependencies.py:59-129](), [src/pyannote/audio/core/model.py:606-609](), [src/pyannote/audio/core/pipeline.py:233-235]()

---

## Dependency Storage in Components

### Model Checkpoints

Model checkpoints store dependency information in a dedicated `"pyannote.audio"` section that is preserved during checkpoint creation and stripping operations.

| Key | Description | Example |
|-----|-------------|---------|
| `pyannote.audio.versions` | Dictionary of dependency versions | `{"pyannote.audio": "4.0.0"}` |
| `pyannote.audio.architecture` | Model class information | `{"module": "...", "class": "..."}` |
| `pyannote.audio.specifications` | Task specifications | Various task-specific structures |

**Checkpoint Structure:**
```
checkpoint.pt
├── pytorch-lightning_version
├── hparams_name
├── hyper_parameters
├── state_dict
└── pyannote.audio
    ├── versions
    │   └── pyannote.audio: "4.0.0"
    ├── architecture
    └── specifications
```

Sources: [src/pyannote/audio/core/model.py:244-257](), [src/pyannote/audio/__main__.py:879-893]()

### Pipeline Configurations

Pipeline configurations store dependencies in a top-level `"dependencies"` dictionary. Before version 4.x, this was stored in a `"version"` key which is automatically converted during loading.

**YAML Structure:**
```yaml
pipeline:
  name: "pyannote.audio.pipelines.SpeakerDiarization"
  params: {...}
dependencies:
  pyannote.audio: "4.0.0"
params: {...}
```

Sources: [src/pyannote/audio/core/pipeline.py:227-235]()

---

## Core Checking Function

The `check_dependencies()` function is the central validation mechanism, used by all component loaders to verify compatibility.

```mermaid
flowchart LR
    subgraph Input
        Dependencies["dependencies: dict<br/>{package: version}"]
        What["what: str<br/>(e.g., 'Model', 'Pipeline')"]
    end
    
    subgraph "Validation Loop"
        ParseVer["Parse Required Version"]
        QueryInstalled["Query Installed Version<br/>importlib.metadata"]
        CheckMajor{"Major Version<br/>Match?"}
    end
    
    subgraph "Exception Handling"
        NotFound{"Package<br/>Found?"}
        SkipCheck{"Skip Check?"}
    end
    
    subgraph Output
        Success["Validation Passed"]
        Warning["Warning Issued"]
        Exception["Exception Raised"]
    end
    
    Dependencies --> ParseVer
    What --> ParseVer
    ParseVer --> QueryInstalled
    
    QueryInstalled --> NotFound
    NotFound -->|"No"| SkipCheck
    NotFound -->|"Yes"| CheckMajor
    
    SkipCheck -->|"Yes"| Warning
    SkipCheck -->|"No"| Exception
    
    CheckMajor -->|"Yes"| Success
    CheckMajor -->|"No"| SkipCheck
```

**Function Signature:**
```python
def check_dependencies(dependencies: dict[str, str], what: str) -> None
```

**Parameters:**
- `dependencies`: Dictionary mapping package names to required version strings
- `what`: Context string for error messages (e.g., "Model", "Pipeline")

**Exceptions:**
- `MissingDependency`: Raised when a required package is not installed
- `WrongDependencyVersion`: Raised when major version mismatch is detected

Sources: [src/pyannote/audio/utils/dependencies.py:59-129]()

---

## Version Compatibility Rules

The system enforces different compatibility rules depending on the dependency and version:

| Scenario | Behavior | Reason |
|----------|----------|--------|
| Major version mismatch | Raise exception or warn | API breaking changes expected |
| pyannote.audio < 4.x | Allow with warning | Legacy compatibility |
| Invalid version format | Proceed with warning | Cannot parse, assume compatible |
| Package not found | Raise exception or warn | Missing dependency |

```mermaid
flowchart TD
    Start["Version Check<br/>Required vs Installed"]
    
    ParseReq["Parse Required Version"]
    ParseInst["Parse Installed Version"]
    
    ParseFail{"Parse<br/>Successful?"}
    MajorCheck{"Major Version<br/>required == installed?"}
    LegacyCheck{"pyannote.audio<br/>AND required < 4.x?"}
    
    Success["Validation Passed"]
    Warn["Warning + Continue"]
    Error["Raise Exception"]
    
    Start --> ParseReq
    ParseReq --> ParseInst
    ParseInst --> ParseFail
    
    ParseFail -->|"No"| Warn
    ParseFail -->|"Yes"| MajorCheck
    
    MajorCheck -->|"Yes"| Success
    MajorCheck -->|"No"| LegacyCheck
    
    LegacyCheck -->|"Yes"| Success
    LegacyCheck -->|"No"| Error
```

**Special Case: pyannote.audio < 4.x**

Before version 4.x, pyannote.audio did not enforce strict version checking. To maintain backward compatibility, models and pipelines trained with pyannote.audio < 4.x are allowed to load even with major version mismatches.

Sources: [src/pyannote/audio/utils/dependencies.py:113-128]()

---

## Component-Specific Usage

### Model Loading

When loading a model checkpoint, dependencies are checked immediately after loading the checkpoint but before instantiating the model class.

```mermaid
sequenceDiagram
    participant User
    participant from_pretrained as Model.from_pretrained
    participant pl_load
    participant check_deps as check_dependencies
    participant instantiate as Model Instantiation
    
    User->>from_pretrained: Load model checkpoint
    from_pretrained->>pl_load: Load checkpoint file
    pl_load-->>from_pretrained: loaded_checkpoint
    
    from_pretrained->>from_pretrained: Extract versions
    from_pretrained->>check_deps: {"pyannote.audio": version}
    
    alt Compatible
        check_deps-->>from_pretrained: OK
        from_pretrained->>instantiate: Create model instance
        instantiate-->>User: Model
    else Incompatible
        check_deps-->>from_pretrained: Raise Exception
        from_pretrained-->>User: Error
    end
```

**Code Location:**
```python
# Extract versions from checkpoint
versions = loaded_checkpoint["pyannote.audio"]["versions"]

# Validate dependencies
check_dependencies({"pyannote.audio": versions["pyannote.audio"]}, "Model")
```

Sources: [src/pyannote/audio/core/model.py:606-609]()

### Pipeline Loading

Pipeline dependency checking occurs during the `from_pretrained()` method, after loading the configuration but before instantiating the pipeline class.

**Dependency Conversion (Legacy Support):**

Pipelines created before version 4.x stored version information in a `"version"` key. This is automatically converted to the newer `"dependencies"` format:

```python
# before 4.x, pyannote.audio pipeline was using "version" key
if "version" in config:
    config["dependencies"] = {"pyannote.audio": config["version"]}
    del config["version"]
```

Sources: [src/pyannote/audio/core/pipeline.py:227-235]()

### Helper Functions Usage

The getter utility functions in `src/pyannote/audio/pipelines/utils/getter.py` delegate dependency checking to the respective `from_pretrained()` methods:

| Function | Checks Dependencies For |
|----------|------------------------|
| `get_model()` | Model checkpoints |
| `get_pipeline()` | Pipeline configurations |
| `get_calibration()` | Calibration files |
| `get_plda()` | PLDA files |

Note: `Calibration` and `PLDA` classes do not currently implement dependency checking, as they use simple serialization formats (safetensors, npz) without embedded version information.

Sources: [src/pyannote/audio/pipelines/utils/getter.py:74-136](), [src/pyannote/audio/core/calibration.py:157-227](), [src/pyannote/audio/core/plda.py:65-135]()

---

## Environment Variables

### PYANNOTE_SKIP_DEPENDENCY_CHECK

This environment variable provides an escape hatch to bypass dependency validation when you understand the risks and want to proceed anyway.

**Accepted Values:**
- `1`, `true`, `True`, `yes`, `Yes`: Skip dependency checking
- Any other value or unset: Perform dependency checking

**Behavior When Set:**
- Missing dependencies trigger warnings instead of exceptions
- Version mismatches trigger warnings instead of exceptions
- Component loading proceeds regardless of compatibility issues

**Example Usage:**
```bash
# Bypass dependency checks
export PYANNOTE_SKIP_DEPENDENCY_CHECK=1
python my_script.py

# Or inline
PYANNOTE_SKIP_DEPENDENCY_CHECK=1 python my_script.py
```

**Warning Messages:**

When the check is skipped, warning messages indicate what would have failed:
```
UserWarning: Model requires pyannote.audio ~ 3.2.0 but 4.0.0 is installed. Proceeding anyway.
```

Sources: [src/pyannote/audio/utils/dependencies.py:70-79](), [src/pyannote/audio/utils/dependencies.py:88-94](), [src/pyannote/audio/utils/dependencies.py:121-127]()

---

## Exception Types

### MissingDependency

Raised when a required package is not found in the environment.

**Exception Details:**
```python
class MissingDependency(Exception):
    def __init__(self, what: str, dependency: str, required: Version):
        super().__init__(
            f"{what} requires {dependency} ~ {required} but it is not installed. "
            "Use PYANNOTE_SKIP_DEPENDENCY_CHECK=1 to proceed anyway."
        )
```

**Attributes:**
- `dependency`: Name of the missing package
- `required`: Required version as `packaging.version.Version`

**Example Message:**
```
MissingDependency: Model requires pyannote.audio ~ 4.0.0 but it is not installed.
Use PYANNOTE_SKIP_DEPENDENCY_CHECK=1 to proceed anyway.
```

Sources: [src/pyannote/audio/utils/dependencies.py:32-42]()

### WrongDependencyVersion

Raised when a package is installed but the major version does not match the requirement.

**Exception Details:**
```python
class WrongDependencyVersion(Exception):
    def __init__(
        self, what: str, dependency: str, required: Version, available: Version
    ):
        super().__init__(
            f"{what} requires {dependency} ~ {required} but {available} is installed. "
            "Use PYANNOTE_SKIP_DEPENDENCY_CHECK=1 to proceed anyway."
        )
```

**Attributes:**
- `dependency`: Name of the package
- `required`: Required version as `packaging.version.Version`
- `available`: Installed version as `packaging.version.Version`

**Example Message:**
```
WrongDependencyVersion: Pipeline requires pyannote.audio ~ 3.0.0 but 4.0.0 is installed.
Use PYANNOTE_SKIP_DEPENDENCY_CHECK=1 to proceed anyway.
```

Sources: [src/pyannote/audio/utils/dependencies.py:44-57]()

---

## Implementation Details

### Version Parsing

The system uses `packaging.version.Version` to parse and compare semantic versions. This handles edge cases like development versions, pre-releases, and post-releases.

```mermaid
graph TD
    subgraph "Version String Parsing"
        VerStr["Version String<br/>'4.0.0', '3.2.1.dev'"]
        TryParse["packaging.version.Version()"]
        ParseOK{"Valid?"}
        InvalidVer["InvalidVersion Exception"]
        ValidVer["Version Object"]
    end
    
    subgraph "Version Comparison"
        CompMajor["Compare Major Versions"]
        Match{"Match?"}
        Compat["Compatible"]
        Incompat["Incompatible"]
    end
    
    VerStr --> TryParse
    TryParse --> ParseOK
    ParseOK -->|"Yes"| ValidVer
    ParseOK -->|"No"| InvalidVer
    
    ValidVer --> CompMajor
    InvalidVer -.->|"Warn + Assume Compatible"| Compat
    
    CompMajor --> Match
    Match -->|"Yes"| Compat
    Match -->|"No"| Incompat
```

Sources: [src/pyannote/audio/utils/dependencies.py:99-111]()

### Package Metadata Query

The system uses `importlib.metadata.version()` to query installed package versions, which works with both standard installations and editable installs.

**Query Process:**
1. Call `importlib.metadata.version(package_name)`
2. If `PackageNotFoundError` raised → package not installed
3. Parse returned version string with `packaging.version.Version`
4. If `InvalidVersion` raised → warn but continue

Sources: [src/pyannote/audio/utils/dependencies.py:84-111]()

---

## Integration Points

The dependency checking system is integrated at multiple points in the component loading pipeline:

```mermaid
graph TB
    subgraph "Entry Points"
        ModelLoad["Model.from_pretrained()"]
        PipelineLoad["Pipeline.from_pretrained()"]
        CLI["CLI Commands"]
    end
    
    subgraph "Loading Utilities"
        get_model["get_model()"]
        get_pipeline["get_pipeline()"]
    end
    
    subgraph "Core Validation"
        check_dependencies["check_dependencies()"]
    end
    
    subgraph "Checkpoint/Config"
        ModelCkpt["Model Checkpoint<br/>pyannote.audio.versions"]
        PipelineConf["Pipeline Config<br/>dependencies key"]
    end
    
    CLI --> ModelLoad
    CLI --> PipelineLoad
    
    get_model --> ModelLoad
    get_pipeline --> PipelineLoad
    
    ModelLoad --> ModelCkpt
    PipelineLoad --> PipelineConf
    
    ModelCkpt --> check_dependencies
    PipelineConf --> check_dependencies
```

**Call Sites:**

| Component | File | Line(s) |
|-----------|------|---------|
| Model | `src/pyannote/audio/core/model.py` | [606-609]() |
| Pipeline | `src/pyannote/audio/core/pipeline.py` | [233-235]() |
| Checkpoint Strip | `src/pyannote/audio/__main__.py` | [884]() |

Sources: [src/pyannote/audio/core/model.py:606-609](), [src/pyannote/audio/core/pipeline.py:233-235](), [src/pyannote/audio/__main__.py:879-893]()

---

# Page: Training and Optimization

# Training and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/example.ipynb](notebook/example.ipynb)
- [notebook/inference.ipynb](notebook/inference.ipynb)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/__init__.py](src/pyannote/audio/tasks/__init__.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/data/empty.wav](tests/data/empty.wav)
- [tests/inference_test.py](tests/inference_test.py)
- [tests/tasks/test_reproducibility.py](tests/tasks/test_reproducibility.py)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)
- [tests/test_train.py](tests/test_train.py)

</details>



This page provides an overview of training models and optimizing pipelines in pyannote.audio. It covers the Task-based training workflow, PyTorch Lightning integration, reproducibility considerations, and introduces pipeline optimization and benchmarking capabilities.

For detailed information about the training workflow including data preparation and model setup, see [Training Workflow](#8.1). For pipeline hyperparameter optimization, see [Pipeline Optimization](#8.2). For evaluation and benchmarking, see [Benchmarking and Evaluation](#8.3).

## Overview

pyannote.audio uses a Task-based architecture built on top of PyTorch Lightning for model training. Each `Task` defines a specific machine learning problem (e.g., voice activity detection, speaker diarization, speaker embedding) and handles data preparation, sample generation, loss computation, and validation.

**Training Flow Diagram**

```mermaid
graph TD
    Protocol["Protocol<br/>(pyannote.database)"]
    Task["Task Instance<br/>(e.g., VoiceActivityDetection)"]
    Model["Model Instance<br/>(e.g., SimpleSegmentationModel)"]
    Trainer["PyTorch Lightning Trainer"]
    Checkpoint["Checkpoint<br/>(.ckpt file)"]
    
    Protocol --> Task
    Task --> Model
    Model --> Trainer
    Trainer -->|"trainer.fit(model)"| Training["Training Loop"]
    Training --> Validation["Validation Loop"]
    Validation --> Checkpoint
    
    Task -.->|"provides"| DataLoader["train_dataloader()<br/>val_dataloader()"]
    Task -.->|"defines"| Specs["Specifications<br/>(problem, resolution, classes)"]
    Model -.->|"uses"| Specs
    
    Training -.->|"calls"| ModelStep["model.training_step()"]
    Validation -.->|"calls"| ValStep["model.validation_step()"]
```

Sources: [src/pyannote/audio/core/task.py:189-308](), [tests/test_train.py:72-76]()

## Task Framework

### Task Base Class

All training tasks inherit from the `Task` base class which itself extends `lightning.LightningDataModule`. The `Task` class provides a unified interface for defining machine learning problems.

**Key Task Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `protocol` | `Protocol` | pyannote.database protocol providing train/dev/test data |
| `duration` | `float` | Chunk duration in seconds (default: 2.0) |
| `min_duration` | `float` | Minimum chunk duration for variable-length training |
| `batch_size` | `int` | Number of samples per batch (default: 32) |
| `num_workers` | `int` | Number of data loading workers |
| `cache` | `str` | Path to cache prepared metadata |
| `warm_up` | `tuple[float, float]` | Warm-up duration for left/right edges |
| `augmentation` | `BaseWaveformTransform` | Audio augmentation transform |
| `metric` | `Metric` | Validation metric(s) |

Sources: [src/pyannote/audio/core/task.py:249-261]()

### Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Instantiation
    Instantiation --> prepare_data
    
    state prepare_data {
        [*] --> CheckCache
        CheckCache --> LoadFromCache: Cache exists
        CheckCache --> PrepareFromProtocol: No cache
        PrepareFromProtocol --> SaveToCache
        SaveToCache --> [*]
        LoadFromCache --> [*]
    }
    
    prepare_data --> setup
    
    state setup {
        [*] --> LoadPreparedData
        LoadPreparedData --> DefineSpecifications
        DefineSpecifications --> PrepareValidation
        PrepareValidation --> [*]
    }
    
    setup --> Training
    
    state Training {
        [*] --> train_dataloader
        train_dataloader --> IterateChunks
        IterateChunks --> CollateAndAugment
        CollateAndAugment --> [*]
    }
    
    Training --> Validation
    
    state Validation {
        [*] --> val_dataloader
        val_dataloader --> GetValidationChunks
        GetValidationChunks --> ComputeMetrics
        ComputeMetrics --> [*]
    }
    
    Validation --> [*]
```

Sources: [src/pyannote/audio/core/task.py:309-444](), [src/pyannote/audio/tasks/segmentation/mixins.py:254-300]()

### Available Tasks

**Segmentation Tasks**

| Task | Class | Purpose |
|------|-------|---------|
| Voice Activity Detection | `VoiceActivityDetection` | Binary speech/non-speech detection |
| Speaker Diarization | `SpeakerDiarization` | Multi-speaker segmentation with powerset encoding |
| Multi-Label Segmentation | `MultiLabelSegmentation` | Custom multi-label frame-level classification |

**Embedding Tasks**

| Task | Class | Purpose |
|------|-------|---------|
| Speaker Embedding | `SupervisedRepresentationLearningWithArcFace` | Speaker representation learning with ArcFace loss |

**Separation Tasks**

| Task | Class | Purpose |
|------|-------|---------|
| Speech Separation | `PixIT` | Permutation-invariant source separation |

Sources: [src/pyannote/audio/tasks/__init__.py:24-39](), [tests/test_train.py:31-36]()

## Training Workflow

### Basic Training Example

```python
from pyannote.database import registry, FileFinder
from pyannote.audio.tasks import VoiceActivityDetection
from pyannote.audio.models.segmentation.debug import SimpleSegmentationModel
from lightning import Trainer

# Load protocol
protocol = registry.get_protocol(
    "Debug.SpeakerDiarization.Debug",
    preprocessors={"audio": FileFinder()}
)

# Create task
vad = VoiceActivityDetection(
    protocol,
    duration=2.0,
    batch_size=16,
    num_workers=4
)

# Create model with task
model = SimpleSegmentationModel(task=vad)

# Train
trainer = Trainer(max_epochs=10, accelerator="cpu")
trainer.fit(model)
```

Sources: [notebook/example.ipynb:30-48](), [tests/test_train.py:72-76]()

### Data Preparation and Caching

The `prepare_data()` method processes the protocol and creates structured metadata. This can be time-consuming for large datasets, so results can be cached:

```python
from tempfile import mkstemp

# Create cache file
cache_path = mkstemp()[1]

# First run: prepares and caches data
task1 = VoiceActivityDetection(protocol, cache=cache_path)
model1 = SimpleSegmentationModel(task=task1)
trainer1 = Trainer(fast_dev_run=True)
trainer1.fit(model1)

# Second run: loads from cache (much faster)
task2 = VoiceActivityDetection(protocol, cache=cache_path)
model2 = SimpleSegmentationModel(task=task2)
trainer2 = Trainer(fast_dev_run=True)
trainer2.fit(model2)
```

**Prepared Data Structure**

The cached data contains:

- `audio-path`: Array of N paths to audio files
- `audio-metadata`: Array of N metadata (subset, scope, database)
- `audio-annotated`: Array of N annotated durations
- `annotations-regions`: Array of M annotated regions
- `audio-regions-ids`: Array of N start/end indices
- `annotations-segments`: Array of M' segments with labels
- `metadata-labels`: Label indices by scope

Sources: [src/pyannote/audio/core/task.py:309-357](), [tests/test_train.py:79-88]()

### Training Data Generation

```mermaid
graph LR
    subgraph "train__iter__()"
        RNG["Worker-specific RNG"]
        SelectFile["Select File<br/>(proportional to<br/>annotated duration)"]
        SelectRegion["Select Region<br/>(proportional to<br/>region duration)"]
        SampleChunk["Sample Chunk<br/>(random position<br/>in region)"]
        PrepareChunk["prepare_chunk()<br/>(load audio,<br/>extract labels)"]
    end
    
    RNG --> SelectFile
    SelectFile --> SelectRegion
    SelectRegion --> SampleChunk
    SampleChunk --> PrepareChunk
    PrepareChunk --> Batch["Batch<br/>(X, y, meta)"]
    
    Batch --> Collate["collate_fn()"]
    Collate --> Augment["Augmentation"]
    Augment --> Model["Model Forward"]
```

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:68-181]()

## PyTorch Lightning Integration

### Trainer Configuration

PyTorch Lightning's `Trainer` handles the training loop, validation, checkpointing, and logging:

```python
from lightning import Trainer
from lightning.pytorch.callbacks import ModelCheckpoint, EarlyStopping

# Basic trainer
trainer = Trainer(
    max_epochs=10,
    accelerator="cpu",  # or "cuda", "mps"
    devices=1
)

# With callbacks
checkpoint_callback = ModelCheckpoint(
    monitor="validation_loss",
    save_top_k=3,
    mode="min"
)

early_stop_callback = EarlyStopping(
    monitor="validation_loss",
    patience=5,
    mode="min"
)

trainer = Trainer(
    max_epochs=100,
    callbacks=[checkpoint_callback, early_stop_callback]
)
```

Sources: [tests/test_train.py:75-76](), [notebook/inference.ipynb:47]()

### Training and Validation Steps

The model's `training_step()` and `validation_step()` methods are called automatically:

**Training Step Flow**

```mermaid
graph TD
    Batch["Batch<br/>{X, y, meta}"]
    Forward["model(X)<br/>→ y_pred"]
    ComputeLoss["task.compute_loss()<br/>(y_pred, y)"]
    Log["log('train_loss')"]
    Backward["Backward Pass<br/>(automatic)"]
    
    Batch --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Log
    Log --> Backward
```

**Validation Step Flow**

```mermaid
graph TD
    ValBatch["Validation Batch"]
    ValForward["model(X)<br/>→ y_pred"]
    UpdateMetric["metric.update()<br/>(y_pred, y)"]
    LogMetric["log_dict(metric)"]
    Visualize["Visualize Samples<br/>(every 2^n epochs)"]
    
    ValBatch --> ValForward
    ValForward --> UpdateMetric
    UpdateMetric --> LogMetric
    ValForward --> Visualize
```

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:302-437]()

## Reproducibility

### Seeding for Deterministic Training

Use `lightning.seed_everything()` to ensure reproducible results:

```python
from lightning import seed_everything

seed_everything(1)

protocol = registry.get_protocol(...)
vad = VoiceActivityDetection(protocol, ...)
model = SimpleSegmentationModel(task=vad)
trainer = Trainer(...)
trainer.fit(model)
```

This ensures:
- Same random initialization
- Same data loading order
- Same augmentation
- Reproducible results across runs

**Worker-Specific RNG**

Each data loading worker gets its own RNG based on worker ID and epoch:

```python
def create_rng_for_worker(model):
    """Create worker-specific random number generator"""
    worker_info = torch.utils.data.get_worker_info()
    if worker_info is None:
        seed = model.current_epoch
    else:
        seed = model.current_epoch + worker_info.id
    return random.Random(seed)
```

Sources: [tests/tasks/test_reproducibility.py:32-46](), [src/pyannote/audio/utils/random.py]()

## Validation Metrics

### Default Metrics

Each task provides default validation metrics:

**Segmentation Tasks**

- Binary classification: `BinaryAUROC`
- Multi-label classification: `MultilabelAUROC` (macro-averaged)
- Multi-class classification: `MulticlassAUROC` (macro-averaged)

**Speaker Diarization Task**

- `DiarizationErrorRate`: Overall DER
- `DiarizationPrecision`: Precision component
- `DiarizationRecall`: Recall component
- `SpeakerConfusionRate`: Confusion component
- `FalseAlarmRate`: False alarm component
- `MissedDetectionRate`: Missed detection component

**Embedding Tasks**

- `EqualErrorRate`: EER on validation pairs
- `BinaryAUROC`: ROC-AUC on validation pairs

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:51-66](), [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:397-412](), [src/pyannote/audio/tasks/embedding/mixins.py:122-128]()

### Custom Metrics

You can provide custom metrics when creating a task:

```python
from torchmetrics import MetricCollection
from pyannote.audio.torchmetrics import DetectionErrorRate

# Single metric
vad = VoiceActivityDetection(
    protocol,
    metric=DetectionErrorRate()
)

# Multiple metrics
from torchmetrics import F1Score, Precision, Recall

vad = VoiceActivityDetection(
    protocol,
    metric=MetricCollection([
        F1Score(task="binary"),
        Precision(task="binary"),
        Recall(task="binary")
    ])
)
```

Sources: [src/pyannote/audio/core/task.py:260]()

## Fine-tuning and Transfer Learning

### Fine-tuning a Model

Fine-tuning on the same task type:

```python
# Initial training
vad = VoiceActivityDetection(protocol)
model = SimpleSegmentationModel(task=vad)
trainer = Trainer(max_epochs=10)
trainer.fit(model)

# Fine-tuning
new_vad = VoiceActivityDetection(new_protocol)
model.task = new_vad  # Replace task
trainer = Trainer(max_epochs=5)
trainer.fit(model)
```

### Transfer Learning

Transfer from one task to another:

```python
# Train on speaker diarization
diarization = SpeakerDiarization(protocol)
model = SimpleSegmentationModel(task=diarization)
trainer = Trainer(max_epochs=10)
trainer.fit(model)

# Transfer to voice activity detection
vad = VoiceActivityDetection(protocol)
model.task = vad  # Specifications will be updated
trainer = Trainer(max_epochs=5)
trainer.fit(model)
```

### Freezing Layers

Freeze specific layers during fine-tuning:

```python
# Fine-tune with frozen feature extractor
model.freeze_by_name("mfcc")
trainer.fit(model)
```

Sources: [tests/test_train.py:140-197]()

## Advanced Training Scenarios

### Balanced Sampling

For speaker diarization, balance training samples across metadata keys:

```python
diarization = SpeakerDiarization(
    protocol,
    duration=10.0,
    balance=["database", "subset"]  # Uniform sampling per database/subset
)
```

This ensures each combination of database and subset is equally represented in training batches.

Sources: [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:119](), [src/pyannote/audio/tasks/segmentation/mixins.py:158-178]()

### Variable-Length Training

Train with variable chunk durations:

```python
task = SpeakerDiarization(
    protocol,
    duration=10.0,      # Maximum duration
    min_duration=5.0    # Minimum duration
)
```

Chunks are sampled uniformly between `min_duration` and `duration`.

Sources: [src/pyannote/audio/core/task.py:218]()

### Multiple GPUs

Train on multiple GPUs with PyTorch Lightning:

```python
trainer = Trainer(
    max_epochs=10,
    accelerator="gpu",
    devices=2,
    strategy="ddp"  # Distributed Data Parallel
)
```

Note: Multi-worker data loading may have platform-specific constraints.

Sources: [src/pyannote/audio/core/task.py:289-302]()

## Pipeline Optimization Overview

After training models, pipelines may require hyperparameter optimization for optimal performance. The `optimize` CLI command provides automated tuning:

```bash
pyannote-audio optimize \
    --pipeline pyannote/speaker-diarization-3.1 \
    --protocol Debug.SpeakerDiarization.Debug \
    --metric DiarizationErrorRate \
    --iterations 100
```

For complete details on pipeline optimization including parameter spaces, optimization strategies, and best practices, see [Pipeline Optimization](#8.2).

Sources: Based on architecture diagrams and common CLI patterns

## Benchmarking Overview

The `benchmark` CLI command evaluates pipeline performance on test sets:

```bash
pyannote-audio benchmark \
    --pipeline pyannote/speaker-diarization-3.1 \
    --protocol Debug.SpeakerDiarization.Debug \
    --subset test
```

For detailed information on benchmarking metrics, evaluation protocols, and performance analysis, see [Benchmarking and Evaluation](#8.3).

Sources: Based on architecture diagrams and common CLI patterns

## Testing Infrastructure

### Automated Testing

The codebase uses pytest for testing:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_train.py

# Run with coverage
pytest --cov=pyannote.audio
```

**CI/CD Pipeline**

GitHub Actions runs tests on multiple Python versions:

```yaml
strategy:
  matrix:
    python-version:
      - "3.10"
      - "3.11"
      - "3.12"
```

Sources: [.github/workflows/test.yml:18-36](), [tests/test_train.py:1-281]()

### Notebook Testing

Jupyter notebooks are tested using papermill:

```python
import papermill as pm

notebooks = glob("**/notebook/**/*.ipynb")
for nb in notebooks:
    pm.execute_notebook(
        nb,
        "/dev/null",
        progress_bar=False,
        kernel_name="python"
    )
```

Sources: [tests/test_run_notebooks.py:6-16]()

## Best Practices Summary

**Data Management**
- Use `cache` parameter for large datasets
- Verify protocol has required scope information
- Use `FileFinder` preprocessor for audio paths

**Training Configuration**
- Start with default `duration=2.0` for segmentation tasks
- Adjust `batch_size` based on GPU memory
- Use `num_workers > 0` for faster data loading (except macOS with Python 3.8+)

**Reproducibility**
- Always call `seed_everything()` for reproducible experiments
- Document random seeds in experiment logs
- Use deterministic algorithms when possible

**Validation**
- Monitor default metrics during training
- Add custom metrics relevant to your use case
- Visualize validation samples to debug issues

**Model Development**
- Start with pretrained models when available
- Use transfer learning for related tasks
- Fine-tune carefully with frozen layers

Sources: [src/pyannote/audio/core/task.py:289-302](), [tests/tasks/test_reproducibility.py:32-63]()

---

# Page: Training Workflow

# Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/example.ipynb](notebook/example.ipynb)
- [notebook/inference.ipynb](notebook/inference.ipynb)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/__init__.py](src/pyannote/audio/tasks/__init__.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/data/empty.wav](tests/data/empty.wav)
- [tests/inference_test.py](tests/inference_test.py)
- [tests/tasks/test_reproducibility.py](tests/tasks/test_reproducibility.py)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)
- [tests/test_train.py](tests/test_train.py)

</details>



## Purpose and Scope

This page documents the complete workflow for training neural network models in pyannote.audio using PyTorch Lightning. It covers data preparation, task definition, model instantiation, trainer configuration, and the training execution process.

For information about optimizing pipeline hyperparameters after training, see [Pipeline Optimization](#8.2). For benchmarking trained models, see [Benchmarking and Evaluation](#8.3). For details on specific task types, see [Tasks](#5).

---

## Overview of Training Process

The training workflow in pyannote.audio follows a structured pipeline that separates data handling, task definition, model architecture, and training orchestration.

### High-Level Training Flow

```mermaid
flowchart TD
    Start["Start Training"] --> LoadProtocol["Load Protocol<br/>(pyannote.database)"]
    LoadProtocol --> CreateTask["Create Task Instance<br/>(VoiceActivityDetection,<br/>SpeakerDiarization, etc.)"]
    CreateTask --> PrepareData["task.prepare_data()<br/>Process metadata & cache"]
    PrepareData --> CreateModel["Instantiate Model<br/>(pass task to constructor)"]
    CreateModel --> Setup["task.setup()<br/>Generate specifications"]
    Setup --> CreateTrainer["Create PyTorch Lightning<br/>Trainer"]
    CreateTrainer --> Fit["trainer.fit(model)"]
    Fit --> SaveCheckpoint["Save Checkpoint<br/>(lightning_logs/)"]
    SaveCheckpoint --> End["End Training"]
```

**Sources:** [src/pyannote/audio/core/task.py:189-335](), [tests/test_train.py:72-76](), [notebook/example.ipynb:44-48]()

---

## Data Preparation

### Protocol Definition

Training begins with defining a protocol from `pyannote.database`. A protocol specifies how to access training, development, and test data.

```python
from pyannote.database import registry, FileFinder

# Register database from YAML file
registry.load_database('path/to/database.yml')

# Get protocol with audio file finder preprocessor
protocol = registry.get_protocol(
    'Debug.SpeakerDiarization.Debug',
    preprocessors={"audio": FileFinder()}
)
```

### Task Data Preparation

Each `Task` inherits from `lightning.LightningDataModule` and implements `prepare_data()` to process protocol metadata. This method:

1. Iterates through protocol subsets (train, development, test)
2. Extracts audio metadata, annotations, and labels
3. Creates structured numpy arrays for efficient access
4. Optionally caches results to disk

```mermaid
flowchart LR
    subgraph "Task.prepare_data()"
        Check{Cache<br/>exists?}
        Load["Load from cache<br/>(numpy arrays)"]
        Process["Process protocol:<br/>- Extract file paths<br/>- Build annotations<br/>- Compute durations<br/>- Index labels"]
        Save["Save to cache"]
        Check -->|Yes| Load
        Check -->|No| Process
        Process --> Save
        Load --> Ready["prepared_data dict"]
        Save --> Ready
    end
    
    Protocol["pyannote.database<br/>Protocol"] --> Check
    Ready --> Attr["self.prepared_data<br/>attribute available"]
```

**Prepared Data Structure:**

The `prepared_data` dictionary contains:

| Key | Description |
|-----|-------------|
| `audio-path` | Array of N paths to audio files |
| `audio-metadata` | Array of N audio info (subset, scope, database) |
| `audio-annotated` | Array of N annotated durations |
| `annotations-regions` | Array of M annotated regions |
| `audio-regions-ids` | Array of N start/end indices for regions |
| `annotations-segments` | Array of M' annotated segments |
| `audio-segments-ids` | Array of N start/end indices for segments |
| `metadata` | Dict of lists for subset, scope, database values |

**Sources:** [src/pyannote/audio/core/task.py:309-457](), [src/pyannote/audio/core/task.py:636-752]()

### Caching Mechanism

To avoid reprocessing large datasets, use the `cache` parameter:

```python
from pyannote.audio.tasks import VoiceActivityDetection

# First run: processes and caches data
task = VoiceActivityDetection(
    protocol,
    duration=2.0,
    batch_size=32,
    cache="path/to/cache.npz"
)

# Subsequent runs: loads from cache instantly
task = VoiceActivityDetection(
    protocol,
    duration=2.0,
    batch_size=32,
    cache="path/to/cache.npz"  # Same path
)
```

**Sources:** [src/pyannote/audio/core/task.py:249-262](), [src/pyannote/audio/core/task.py:335-358]()

---

## Task Definition

### Task Class Hierarchy

```mermaid
classDiagram
    class Task {
        <<LightningDataModule>>
        +Protocol protocol
        +float duration
        +int batch_size
        +Specifications specifications
        +prepare_data()
        +setup()
        +train_dataloader()
        +val_dataloader()
    }
    
    class SegmentationTask {
        <<mixin>>
        +train__iter__()
        +train__len__()
        +collate_fn()
        +validation_step()
    }
    
    class EmbeddingTask {
        <<mixin>>
        +train__iter__()
        +default_metric()
    }
    
    class VoiceActivityDetection {
        +Problem.BINARY_CLASSIFICATION
        +Resolution.FRAME
    }
    
    class SpeakerDiarization {
        +int max_speakers_per_chunk
        +int max_speakers_per_frame
        +Problem.MONO_LABEL_CLASSIFICATION
        +Resolution.FRAME
        +powerset encoding
    }
    
    class MultiLabelSegmentation {
        +Problem.MULTI_LABEL_CLASSIFICATION
        +Resolution.FRAME
    }
    
    class SupervisedRepresentationLearningWithArcFace {
        +Problem.REPRESENTATION
        +Resolution.CHUNK
        +int num_classes_per_batch
        +int num_chunks_per_class
    }
    
    Task <|-- SegmentationTask
    Task <|-- EmbeddingTask
    SegmentationTask <|-- VoiceActivityDetection
    SegmentationTask <|-- SpeakerDiarization
    SegmentationTask <|-- MultiLabelSegmentation
    EmbeddingTask <|-- SupervisedRepresentationLearningWithArcFace
```

**Sources:** [src/pyannote/audio/core/task.py:189-308](), [src/pyannote/audio/tasks/segmentation/mixins.py:45-437](), [src/pyannote/audio/tasks/embedding/mixins.py:43-235](), [src/pyannote/audio/tasks/__init__.py:24-39]()

### Available Tasks

| Task | Purpose | Problem Type | Resolution |
|------|---------|--------------|------------|
| `VoiceActivityDetection` | Detect speech vs non-speech | Binary Classification | Frame |
| `SpeakerDiarization` | Identify who speaks when | Mono-Label (powerset) | Frame |
| `MultiLabelSegmentation` | Multiple simultaneous labels | Multi-Label | Frame |
| `SupervisedRepresentationLearningWithArcFace` | Learn speaker embeddings | Representation | Chunk |

**Sources:** [src/pyannote/audio/tasks/__init__.py:24-39]()

### Task Configuration Parameters

Common parameters across all tasks:

```python
task = TaskClass(
    protocol,                  # pyannote.database Protocol
    cache=None,               # Path to cache file (optional)
    duration=2.0,             # Chunk duration in seconds
    min_duration=None,        # Minimum chunk duration (optional)
    warm_up=0.0,              # Warm-up duration (tuple or float)
    batch_size=32,            # Number of samples per batch
    num_workers=None,         # DataLoader workers (default: cpu_count//2)
    pin_memory=False,         # CUDA pinned memory
    augmentation=None,        # torch_audiomentations transform
    metric=None,              # Validation metric (optional)
)
```

**Task-Specific Parameters:**

For `SpeakerDiarization`:
```python
task = SpeakerDiarization(
    protocol,
    max_speakers_per_chunk=None,  # Auto-estimated if None
    max_speakers_per_frame=2,      # Max overlapping speakers
    balance=["database", "subset"], # Balance sampling (optional)
    weight="annotation",            # Frame-wise loss weights (optional)
)
```

For `SupervisedRepresentationLearningWithArcFace`:
```python
task = SupervisedRepresentationLearningWithArcFace(
    protocol,
    num_classes_per_batch=32,     # Classes per batch
    num_chunks_per_class=3,       # Chunks per class
)
```

**Sources:** [src/pyannote/audio/core/task.py:249-308](), [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:112-165](), [src/pyannote/audio/tasks/embedding/mixins.py:48-76]()

---

## Model Creation and Setup

### Model Instantiation

Models in pyannote.audio are PyTorch Lightning modules that receive a `Task` in their constructor:

```python
from pyannote.audio.models.segmentation.PyanNet import PyanNet
from pyannote.audio.tasks import VoiceActivityDetection

# Create task
task = VoiceActivityDetection(protocol, duration=2.0, batch_size=32)

# Instantiate model with task
model = PyanNet(task=task)
```

### Task-Model Binding

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Task
    
    User->>Task: Create task instance
    User->>Model: model = Model(task=task)
    Model->>Model: Store task reference
    Model->>Task: task.setup()
    Task->>Task: Generate specifications
    Task-->>Model: specifications available
    Model->>Model: Initialize layers based on<br/>specifications
    Model-->>User: Model ready for training
```

The `Task.setup()` method:
1. Analyzes the prepared data
2. Generates `Specifications` (problem type, resolution, classes, etc.)
3. Makes specifications available to the model via `self.specifications`

**Sources:** [src/pyannote/audio/core/task.py:759-900](), [tests/test_train.py:72-76]()

### Specifications

The `Specifications` dataclass defines what the model should predict:

```python
@dataclass
class Specifications:
    problem: Problem                    # Classification, Representation, etc.
    resolution: Resolution             # FRAME or CHUNK
    duration: float                    # Chunk duration
    min_duration: Optional[float]      # Minimum duration (variable-length)
    warm_up: Tuple[float, float]       # Warm-up on left/right
    classes: Optional[List[str]]       # Class labels
    powerset_max_classes: Optional[int] # For powerset encoding
    permutation_invariant: bool        # For diarization
```

**Sources:** [src/pyannote/audio/core/task.py:80-137]()

---

## Training Configuration

### PyTorch Lightning Trainer

Training is orchestrated by the PyTorch Lightning `Trainer`:

```python
from lightning import Trainer

trainer = Trainer(
    # Training duration
    max_epochs=10,                    # or fast_dev_run=True for testing
    
    # Hardware
    accelerator="gpu",                # "cpu", "gpu", "mps", "tpu"
    devices=1,                        # Number of devices
    
    # Output directory
    default_root_dir="experiments/",  # Logs and checkpoints location
    
    # Callbacks (optional)
    callbacks=[...],
    
    # Logging (optional)
    logger=[...],
)
```

**Common Training Scenarios:**

| Scenario | Configuration |
|----------|---------------|
| Quick test | `fast_dev_run=True` |
| Single GPU | `accelerator="gpu", devices=1` |
| Multi-GPU | `accelerator="gpu", devices=4, strategy="ddp"` |
| CPU only | `accelerator="cpu"` |
| Apple Silicon | `accelerator="mps"` |

**Sources:** [tests/test_train.py:72-281](), [notebook/example.ipynb:47]()

### Directory Structure

After training, the output directory contains:

```
default_root_dir/
└── lightning_logs/
    └── version_0/
        ├── checkpoints/
        │   ├── epoch=0-step=100.ckpt
        │   └── epoch=1-step=200.ckpt
        ├── hparams.yaml
        └── events.out.tfevents.*
```

**Sources:** Tests show this structure implicitly in [tests/test_train.py:72-76](), [notebook/sharing.ipynb:51]()

---

## Training Execution

### Basic Training Loop

```python
from lightning import Trainer
from pyannote.audio.tasks import VoiceActivityDetection
from pyannote.audio.models.segmentation.PyanNet import PyanNet

# 1. Create task
task = VoiceActivityDetection(protocol, duration=2.0, batch_size=32)

# 2. Create model
model = PyanNet(task=task)

# 3. Create trainer
trainer = Trainer(max_epochs=10, accelerator="gpu")

# 4. Train
trainer.fit(model)
```

### Training Process Flow

```mermaid
flowchart TD
    Start["trainer.fit(model)"] --> PrepareData["model.prepare_data()<br/>(calls task.prepare_data)"]
    PrepareData --> Setup["model.setup('fit')<br/>(calls task.setup)"]
    Setup --> CreateLoaders["Create DataLoaders:<br/>train_dataloader()<br/>val_dataloader()"]
    
    CreateLoaders --> TrainLoop["Training Loop"]
    
    subgraph TrainLoop["Training Loop (per epoch)"]
        TrainStart["Start Epoch"] --> GetBatch["Get batch from<br/>train_dataloader()"]
        GetBatch --> Forward["model(batch['X'])"]
        Forward --> Loss["Compute loss:<br/>model.training_step()"]
        Loss --> Backward["Backward pass"]
        Backward --> Update["Update weights"]
        Update --> MoreBatches{More<br/>batches?}
        MoreBatches -->|Yes| GetBatch
        MoreBatches -->|No| ValLoop["Validation Loop"]
    end
    
    subgraph ValLoop["Validation (per epoch)"]
        ValStart["Start Validation"] --> GetValBatch["Get batch from<br/>val_dataloader()"]
        GetValBatch --> ValForward["model(batch['X'])"]
        ValForward --> ValMetric["Update metrics:<br/>model.validation_step()"]
        ValMetric --> MoreValBatches{More<br/>batches?}
        MoreValBatches -->|Yes| GetValBatch
        MoreValBatches -->|No| LogMetrics["Log metrics"]
    end
    
    ValLoop --> SaveCkpt["Save checkpoint"]
    SaveCkpt --> MoreEpochs{More<br/>epochs?}
    MoreEpochs -->|Yes| TrainLoop
    MoreEpochs -->|No| End["End Training"]
```

**Sources:** [src/pyannote/audio/core/task.py:902-968](), [src/pyannote/audio/tasks/segmentation/mixins.py:302-437]()

### Data Loading

The `Task` class generates training samples through an iterable dataset:

```mermaid
flowchart LR
    subgraph "train_dataloader()"
        TrainDataset["TrainDataset<br/>(IterableDataset)"]
        Iterator["Iterator over<br/>train__iter__()"]
        Collate["collate_fn():<br/>- Stack waveforms<br/>- Apply augmentation<br/>- Format targets"]
    end
    
    TrainDataset --> Iterator
    Iterator --> RandomChunks["Random chunks from<br/>training files"]
    RandomChunks --> Collate
    Collate --> Batch["Batch dict:<br/>{'X': tensor,<br/>'y': tensor,<br/>'meta': dict}"]
```

For segmentation tasks, `train__iter__()`:
1. Selects files proportional to their annotated duration
2. Samples chunks from annotated regions
3. Optionally balances across metadata keys (database, subset)

**Sources:** [src/pyannote/audio/core/task.py:140-161](), [src/pyannote/audio/tasks/segmentation/mixins.py:68-181](), [src/pyannote/audio/tasks/segmentation/mixins.py:183-243]()

### Validation

Validation runs after each epoch on fixed chunks from the development set:

```python
def validation_step(self, batch, batch_idx: int):
    X, y = batch["X"], batch["y"]
    y_pred = self.model(X)
    
    # Update validation metrics
    self.model.validation_metric(y_pred, y)
    
    # Log metrics
    self.model.log_dict(
        self.model.validation_metric,
        on_epoch=True,
        prog_bar=True
    )
```

**Sources:** [src/pyannote/audio/tasks/segmentation/mixins.py:302-370]()

---

## Checkpointing and Model Saving

### Checkpoint Structure

PyTorch Lightning automatically saves checkpoints containing:

- Model state dict (`state_dict`)
- Optimizer state (`optimizer_states`)
- Learning rate scheduler state (`lr_schedulers`)
- Hyperparameters (`hyper_parameters`)
- Task configuration
- Epoch and step counters

### Loading Checkpoints

Load a trained model using `Model.from_pretrained()`:

```python
from pyannote.audio import Model

# Load from local checkpoint
model = Model.from_pretrained(
    "lightning_logs/version_0/checkpoints/epoch=9-step=1000.ckpt"
)

# Load from Hugging Face Hub
model = Model.from_pretrained("pyannote/segmentation-3.0")
```

**Sources:** [notebook/sharing.ipynb:50-54](), [tests/inference_test.py:15-23]()

### Stripping Checkpoints

For deployment, remove training-specific data using the `strip` CLI command (see [Benchmarking and Evaluation](#8.3) for details).

---

## Advanced Topics

### Fine-tuning

Continue training from a pretrained checkpoint:

```python
from pyannote.audio import Model
from pyannote.audio.tasks import VoiceActivityDetection

# Load pretrained model
model = Model.from_pretrained("pyannote/segmentation-3.0")

# Attach new task
new_task = VoiceActivityDetection(new_protocol, duration=2.0)
model.task = new_task

# Continue training
trainer = Trainer(max_epochs=5)
trainer.fit(model)
```

**Fine-tuning Scenarios Tested:**

| Scenario | Description | Test Reference |
|----------|-------------|----------------|
| Same task type | Fine-tune VAD on new data | [tests/test_train.py:140-149]() |
| Task with specs setup | Fine-tune diarization | [tests/test_train.py:152-161]() |
| With frozen layers | Freeze specific modules | [tests/test_train.py:200-225]() |
| With cached data | Use cached training data | [tests/test_train.py:164-173]() |

**Sources:** [tests/test_train.py:140-225]()

### Transfer Learning

Transfer from one task to another:

```python
# Train on speaker diarization
diarization_task = SpeakerDiarization(protocol)
model = PyanNet(task=diarization_task)
trainer.fit(model)

# Transfer to voice activity detection
vad_task = VoiceActivityDetection(protocol)
model.task = vad_task
trainer.fit(model)
```

**Sources:** [tests/test_train.py:176-197](), [tests/test_train.py:257-280]()

### Reproducibility

Ensure reproducible training using `seed_everything`:

```python
from lightning import seed_everything

seed_everything(42, workers=True)

# Now training will be reproducible
task = VoiceActivityDetection(protocol, duration=2.0)
model = PyanNet(task=task)
trainer = Trainer(max_epochs=10, deterministic=True)
trainer.fit(model)
```

**What Gets Seeded:**
- Python random number generator
- NumPy random state  
- PyTorch random state (CPU and CUDA)
- DataLoader worker seeds

**Sources:** [tests/tasks/test_reproducibility.py:32-46]()

### Multi-Worker Data Loading

Configure parallel data loading:

```python
task = VoiceActivityDetection(
    protocol,
    num_workers=4,      # 4 parallel workers
    pin_memory=True,    # Faster GPU transfer
)
```

**Important:** On macOS with Python 3.8+, `num_workers > 0` is automatically set to 0 due to multiprocessing limitations.

**Sources:** [src/pyannote/audio/core/task.py:289-302]()

### Cached Data with Multiple Devices

When using cached data with multiple GPUs or training runs:

```python
# First training run
first_task = SpeakerDiarization(protocol, cache="data.npz")
trainer.fit(first_model)

# Second training run (reuses cache)
second_task = SpeakerDiarization(protocol, cache="data.npz")
trainer.fit(second_model)
```

**Sources:** [tests/test_train.py:79-88](), [tests/test_train.py:128-137]()

---

## Complete Training Examples

### Voice Activity Detection

```python
from lightning import Trainer
from pyannote.database import registry, FileFinder
from pyannote.audio.tasks import VoiceActivityDetection
from pyannote.audio.models.segmentation.PyanNet import PyanNet

# 1. Setup protocol
protocol = registry.get_protocol(
    'AMI.SpeakerDiarization.only_words',
    preprocessors={"audio": FileFinder()}
)

# 2. Create task
vad = VoiceActivityDetection(
    protocol,
    duration=2.0,
    batch_size=32,
    num_workers=4,
    cache="ami_vad_cache.npz"
)

# 3. Create model
model = PyanNet(task=vad)

# 4. Train
trainer = Trainer(
    max_epochs=20,
    accelerator="gpu",
    devices=1,
    default_root_dir="experiments/vad"
)
trainer.fit(model)
```

**Sources:** [notebook/example.ipynb:18-48](), [tests/test_train.py:121-126]()

### Speaker Diarization

```python
from pyannote.audio.tasks import SpeakerDiarization
from pyannote.audio.models.segmentation.PyanNet import PyanNet

# Task with balanced sampling
task = SpeakerDiarization(
    protocol,
    duration=5.0,
    max_speakers_per_frame=3,
    balance=["database", "subset"],
    batch_size=64,
    cache="diarization_cache.npz"
)

# Model and training
model = PyanNet(task=task)
trainer = Trainer(max_epochs=50, accelerator="gpu")
trainer.fit(model)
```

**Sources:** [tests/test_train.py:72-76](), [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:112-165]()

### Speaker Embedding

```python
from pyannote.audio.tasks import SupervisedRepresentationLearningWithArcFace
from pyannote.audio.models.embedding.WeSpeaker import WeSpeaker

# Task configuration
task = SupervisedRepresentationLearningWithArcFace(
    protocol,
    duration=2.0,
    num_classes_per_batch=32,
    num_chunks_per_class=3,
)

# Model and training
model = WeSpeaker(task=task)
trainer = Trainer(max_epochs=100, accelerator="gpu", devices=2)
trainer.fit(model)
```

**Sources:** [tests/test_train.py:112-118](), [src/pyannote/audio/tasks/embedding/mixins.py:43-235]()

---

# Page: Pipeline Optimization

# Pipeline Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



Pipeline optimization is the process of tuning pipeline hyperparameters to minimize a specific metric (typically Diarization Error Rate) on a development dataset. The optimization system uses the `optimize` CLI command to iteratively search for optimal parameter values and save the best configuration.

For training models from scratch, see [Training Workflow](#8.1). For evaluating pipelines, see [Benchmarking and Evaluation](#8.3).

## Purpose and Scope

Pipeline optimization addresses the challenge of finding optimal hyperparameter values for speaker diarization pipelines. Different datasets and acoustic conditions require different parameter settings (clustering thresholds, segmentation thresholds, minimum speaker duration, etc.). The optimization system automates the search for these parameters using Bayesian optimization.

The system works with any pipeline that:
- Defines tunable parameters via `Uniform`, `Integer`, or `Categorical` parameter types
- Implements a `get_metric()` method to define the optimization objective
- Can be applied to protocol files from `pyannote.database`

Sources: [src/pyannote/audio/__main__.py:114-278]()

## Optimization Workflow

```mermaid
flowchart TB
    subgraph Input
        ConfigFile["Pipeline Config<br/>(config.yaml)"]
        Protocol["Protocol<br/>(e.g., AMI.SpeakerDiarization.only_words)"]
        Subset["Subset<br/>(train/development/test)"]
    end
    
    subgraph Initialization
        LoadPipeline["Load Pipeline<br/>Pipeline.from_pretrained()"]
        LoadProtocol["Load Protocol Files<br/>pyannote.database.registry.get_protocol()"]
        CreateOptimizer["Create Optimizer<br/>pyannote.pipeline.optimizer.Optimizer"]
        WarmStart["Warm Start<br/>pipeline.default_parameters()"]
    end
    
    subgraph IterativeSearch["Iterative Search (Bayesian Optimization)"]
        SampleParams["Sample Parameters<br/>(Optuna backend)"]
        ApplyPipeline["Apply Pipeline<br/>to All Files"]
        ComputeMetric["Compute Metric<br/>(DER or JER)"]
        UpdateOptimizer["Update Optimizer<br/>Store Trial in Journal"]
        CheckBest{"New Best<br/>Loss?"}
    end
    
    subgraph Output
        SaveConfig["Save Optimized Config<br/>(config.{protocol}.{subset}.yaml)"]
        JournalDB["Journal Database<br/>(config.journal)"]
    end
    
    ConfigFile --> LoadPipeline
    Protocol --> LoadProtocol
    Subset --> LoadProtocol
    
    LoadPipeline --> CreateOptimizer
    LoadProtocol --> CreateOptimizer
    LoadPipeline --> WarmStart
    
    WarmStart --> SampleParams
    CreateOptimizer --> SampleParams
    
    SampleParams --> ApplyPipeline
    LoadProtocol --> ApplyPipeline
    ApplyPipeline --> ComputeMetric
    ComputeMetric --> UpdateOptimizer
    UpdateOptimizer --> CheckBest
    
    CheckBest -->|Yes| SaveConfig
    CheckBest --> SampleParams
    
    UpdateOptimizer --> JournalDB
    
    style CheckBest fill:#fff
    style SampleParams fill:#f9f9f9
    style SaveConfig fill:#f9f9f9
```

**Optimization Workflow Overview**

The optimization process begins by loading a pipeline configuration and protocol files, then iteratively samples parameter combinations, evaluates them against the development set, and updates the optimizer with each trial's results.

Sources: [src/pyannote/audio/__main__.py:114-278]()

## CLI Command Interface

```mermaid
flowchart LR
    subgraph Command["pyannote-audio optimize"]
        Pipeline["PIPELINE<br/>(required)<br/>Path to config.yaml"]
        Protocol["PROTOCOL<br/>(required)<br/>Protocol name"]
    end
    
    subgraph RequiredOptions["Required Options"]
        Subset["--subset<br/>(train/development/test)<br/>Default: development"]
        Device["--device<br/>(cpu/cuda/mps/auto)<br/>Default: auto"]
    end
    
    subgraph OptionalOptions["Optional Options"]
        Registry["--registry<br/>Path to database.yml"]
        MaxIter["--max-iterations<br/>Stop after N iterations"]
        NumSpeakers["--num-speakers<br/>(oracle/auto)<br/>Default: auto"]
        Metric["--metric<br/>(DiarizationErrorRate/<br/>JaccardErrorRate)<br/>Default: DER"]
    end
    
    subgraph OutputFiles["Output Files"]
        OptConfig["config.{protocol}.{subset}.yaml<br/>(optimized parameters)"]
        Journal["config.journal<br/>(Optuna database)"]
    end
    
    Command --> RequiredOptions
    RequiredOptions --> OptionalOptions
    OptionalOptions --> OutputFiles
    
    style Command fill:#f9f9f9
    style OutputFiles fill:#f9f9f9
```

**CLI Command Structure**

The `optimize` command requires a pipeline configuration file and protocol name, with additional options to control the optimization process.

Sources: [src/pyannote/audio/__main__.py:114-165]()

### Command Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `pipeline` | Path | Path to pipeline YAML configuration file |
| `protocol` | str | Protocol identifier (e.g., `AMI.SpeakerDiarization.only_words`) |

### Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--subset` | Subset enum | `development` | Protocol subset to use for optimization |
| `--device` | Device enum | `auto` | Computation device (cpu, cuda, mps, auto) |
| `--registry` | Path | None | Path to database registry file |
| `--max-iterations` | int | None | Maximum number of optimization iterations (None = indefinite) |
| `--num-speakers` | NumSpeakers enum | `auto` | Whether to use oracle speaker count |
| `--metric` | Metric enum | `DiarizationErrorRate` | Metric to optimize |

Sources: [src/pyannote/audio/__main__.py:114-165]()

## Parameter Types and Search Space

Pipeline parameters are defined using parameter types from `pyannote.pipeline.parameter`:

```mermaid
graph TB
    subgraph ParameterTypes["Parameter Types"]
        Uniform["Uniform<br/>(continuous float)"]
        Integer["Integer<br/>(discrete int)"]
        Categorical["Categorical<br/>(discrete choices)"]
    end
    
    subgraph Examples["Example Parameters"]
        ClusterThreshold["clustering.threshold<br/>Uniform(0.0, 2.0)"]
        MinClusterSize["clustering.min_cluster_size<br/>Integer(1, 20)"]
        ClusterMethod["clustering.method<br/>Categorical([average, centroid, ...])"]
        SegThreshold["segmentation.threshold<br/>Uniform(0.0, 1.0)"]
        MinDuration["segmentation.min_duration_on<br/>Uniform(0.0, 1.0)"]
    end
    
    Uniform --> ClusterThreshold
    Uniform --> SegThreshold
    Uniform --> MinDuration
    Integer --> MinClusterSize
    Categorical --> ClusterMethod
    
    style ParameterTypes fill:#f9f9f9
```

**Pipeline Parameter Types**

Different parameter types define different search spaces. Bayesian optimization efficiently explores these spaces to find optimal values.

Sources: [src/pyannote/audio/pipelines/clustering.py:322-328]()

### Common Tunable Parameters

**Segmentation Parameters:**
- `segmentation.threshold`: Activation threshold for speaker detection (Uniform, 0.0-1.0)
- `segmentation.min_duration_on`: Minimum duration of a speech segment (Uniform, seconds)
- `segmentation.min_duration_off`: Minimum duration of silence between segments (Uniform, seconds)

**Clustering Parameters (Agglomerative):**
- `clustering.threshold`: Distance threshold for merging clusters (Uniform, 0.0-2.0)
- `clustering.method`: Linkage method (Categorical: average, centroid, complete, etc.)
- `clustering.min_cluster_size`: Minimum number of embeddings per cluster (Integer, 1-20)

**Clustering Parameters (VBx):**
- `clustering.Fa`: Scale for sufficient statistics (Uniform)
- `clustering.Fb`: Speaker regularization coefficient (Uniform)

Sources: [src/pyannote/audio/pipelines/clustering.py:292-328]()

## Optimization Process Details

### Initialization Phase

```mermaid
sequenceDiagram
    participant CLI as optimize Command
    participant Pipeline as Pipeline.from_pretrained()
    participant Protocol as pyannote.database
    participant Optimizer as pyannote.pipeline.Optimizer
    
    CLI->>Pipeline: Load pipeline from config.yaml
    Pipeline-->>CLI: Loaded pipeline instance
    
    CLI->>Pipeline: pipeline.to(device)
    
    CLI->>Protocol: registry.get_protocol(protocol_name)
    Protocol-->>CLI: Protocol files iterator
    
    CLI->>Protocol: getattr(protocol, subset)()
    Protocol-->>CLI: List of protocol files
    
    CLI->>Pipeline: pipeline.default_parameters()
    Pipeline-->>CLI: Default parameter values (warm start)
    
    CLI->>Optimizer: Optimizer(pipeline, db=journal, study_name)
    Optimizer-->>CLI: Optimizer instance
```

**Initialization Sequence**

The optimization system initializes by loading the pipeline, protocol, and optimizer, using default parameters as a warm start.

Sources: [src/pyannote/audio/__main__.py:166-245]()

### Iteration Loop

The optimization loop follows this pattern:

1. **Sample Parameters**: Optimizer proposes new parameter values using Bayesian optimization (Optuna backend)
2. **Instantiate Pipeline**: Pipeline is instantiated with proposed parameters
3. **Apply to Files**: Pipeline processes all files in the protocol subset
4. **Compute Metric**: Metric (DER or JER) is computed by comparing predictions to ground truth
5. **Update Optimizer**: Trial result is stored in the journal database
6. **Check for Improvement**: If new best loss is found, save configuration to disk

Sources: [src/pyannote/audio/__main__.py:249-277]()

### Journal Database Storage

Optimization trials are stored in a SQLite database (journal file) with the following structure:

- **Study Name**: `{protocol}.{subset}[.OracleNumSpeakers]`
- **Storage**: Optuna database backend
- **Trial Data**: Parameter values, objective value (loss), trial status

The journal file allows:
- Resuming optimization from previous runs
- Running multiple optimizations in parallel
- Analyzing optimization history

Sources: [src/pyannote/audio/__main__.py:218-231]()

## Output and Configuration Management

### Optimized Configuration File

The optimized configuration is saved with a structured naming convention:

```
{original_config_name}.{protocol}.{subset}[.OracleNumSpeakers].yaml
```

**Example**: `config.AMI.SpeakerDiarization.only_words.development.yaml`

The output file structure:

```yaml
pipeline:
  name: pyannote.audio.pipelines.SpeakerDiarization
  params:
    # ... pipeline initialization params

params:
  segmentation:
    threshold: 0.4442
    min_duration_on: 0.0
    min_duration_off: 0.0
  clustering:
    method: centroid
    threshold: 0.7153
    min_cluster_size: 15

optimization:
  protocol: AMI.SpeakerDiarization.only_words
  subset: development
  status:
    best_loss: 18.45
    last_updated: "2025-01-15T14:23:45.123456"
```

Sources: [src/pyannote/audio/__main__.py:262-272]()

### Configuration Update Logic

```mermaid
flowchart TD
    TrialComplete["Trial Complete<br/>(loss computed)"]
    
    UpdateLocalBest{"loss < local_best_loss?"}
    CheckGlobalBest["Read best_loss from Journal DB"]
    IsGlobalBest{"local_best_loss == global_best_loss?"}
    
    UpdateConfig["Update original_config['params']<br/>with trial parameters"]
    AddOptimization["Add optimization metadata<br/>(protocol, subset, status)"]
    SaveYAML["Save to config.{protocol}.{subset}.yaml"]
    
    UpdateLocalBest2["local_best_loss = global_best_loss"]
    
    TrialComplete --> UpdateLocalBest
    UpdateLocalBest -->|Yes| CheckGlobalBest
    UpdateLocalBest -->|No| UpdateLocalBest2
    
    CheckGlobalBest --> IsGlobalBest
    IsGlobalBest -->|Yes| UpdateConfig
    IsGlobalBest -->|No| UpdateLocalBest2
    
    UpdateConfig --> AddOptimization
    AddOptimization --> SaveYAML
    SaveYAML --> UpdateLocalBest2
    
    style TrialComplete fill:#f9f9f9
    style SaveYAML fill:#f9f9f9
```

**Configuration Update Logic**

The system maintains both local and global best loss values to handle concurrent optimization processes, only saving when the global best is improved.

Sources: [src/pyannote/audio/__main__.py:249-277]()

## Usage Examples

### Basic Optimization

```bash
pyannote-audio optimize \
    pipeline.yaml \
    AMI.SpeakerDiarization.only_words \
    --subset development \
    --device cuda
```

This command:
- Loads `pipeline.yaml`
- Optimizes on AMI protocol development set
- Uses CUDA for acceleration
- Runs indefinitely until manually stopped (Ctrl+C)
- Saves results to `pipeline.AMI.SpeakerDiarization.only_words.development.yaml`

### Limited Iterations

```bash
pyannote-audio optimize \
    pipeline.yaml \
    VoxConverse.SpeakerDiarization \
    --subset development \
    --max-iterations 100
```

Stops after 100 optimization trials.

### Oracle Speaker Count

```bash
pyannote-audio optimize \
    pipeline.yaml \
    AMI.SpeakerDiarization.only_words \
    --num-speakers oracle
```

Uses ground truth number of speakers for each file, helping to isolate clustering threshold optimization from speaker counting errors.

### Custom Metric

```bash
pyannote-audio optimize \
    pipeline.yaml \
    AMI.SpeakerDiarization.only_words \
    --metric JaccardErrorRate
```

Optimizes for Jaccard Error Rate instead of the default Diarization Error Rate.

### With Custom Database

```bash
pyannote-audio optimize \
    pipeline.yaml \
    MyDatabase.SpeakerDiarization.subset1 \
    --registry /path/to/database.yml
```

Uses a custom database registry for protocols not built into `pyannote.database`.

Sources: [src/pyannote/audio/__main__.py:114-278]()

## Integration with Pipeline Loading

```mermaid
flowchart LR
    subgraph OptimizationOutput["Optimization Output"]
        OptYAML["config.{protocol}.{subset}.yaml"]
    end
    
    subgraph PipelineLoading["Pipeline Loading"]
        FromPretrained["Pipeline.from_pretrained()"]
        LoadYAML["Load YAML config"]
        InstantiatePipeline["Instantiate pipeline class"]
        InstantiateParams["pipeline.instantiate(params)"]
    end
    
    subgraph Application["Pipeline Application"]
        ApplyToFile["pipeline(audio_file)"]
        Results["Diarization results"]
    end
    
    OptYAML --> FromPretrained
    FromPretrained --> LoadYAML
    LoadYAML --> InstantiatePipeline
    LoadYAML --> InstantiateParams
    
    InstantiatePipeline --> ApplyToFile
    InstantiateParams --> ApplyToFile
    ApplyToFile --> Results
    
    style OptYAML fill:#f9f9f9
    style Results fill:#f9f9f9
```

**Pipeline Loading with Optimized Parameters**

Optimized configurations can be loaded directly using `Pipeline.from_pretrained()`, making it seamless to use optimized parameters in production.

Sources: [src/pyannote/audio/core/pipeline.py:136-301]()

## Relationship to Other Components

### Pipeline Configuration System

The optimization system works with pipeline configurations that define:
- **Pipeline Class**: The specific pipeline implementation
- **Initialization Parameters**: Constructor arguments (models, embedding, etc.)
- **Tunable Parameters**: Parameters that can be optimized

Sources: [src/pyannote/audio/core/pipeline.py:136-301]()

### Metric Computation

Pipelines must implement a `get_metric()` method that returns the metric instance to optimize:

```python
def get_metric(self):
    return DiarizationErrorRate()
```

The optimizer calls this method to determine the optimization objective.

Sources: [src/pyannote/audio/__main__.py:206-209]()

### Direction

Pipelines must implement a `get_direction()` method that returns either `"minimize"` or `"maximize"`:

```python
def get_direction(self):
    return "minimize"  # for error rates
```

This tells the optimizer whether lower or higher metric values are better.

Sources: [src/pyannote/audio/__main__.py:233]()

## Advanced Topics

### Warm Start Strategy

The optimization uses `pipeline.default_parameters()` as a warm start if available. This method should return reasonable default values based on the pipeline designer's experience:

```python
def default_parameters(self):
    return {
        "segmentation": {
            "threshold": 0.5,
            "min_duration_on": 0.0,
            "min_duration_off": 0.0,
        },
        "clustering": {
            "method": "centroid",
            "threshold": 0.7,
            "min_cluster_size": 15,
        },
    }
```

Sources: [src/pyannote/audio/__main__.py:240-244](), [src/pyannote/audio/core/pipeline.py:386-387]()

### Concurrent Optimization

Multiple optimization processes can run simultaneously, as they share the same journal database. The system uses global best loss checking to ensure only genuine improvements are saved:

```python
if local_best_loss == (global_best_loss := optimizer.best_loss):
    # Save configuration - this is a global best
    ...
```

Sources: [src/pyannote/audio/__main__.py:260]()

### Study Naming Convention

Study names encode the optimization context:

- Base: `{protocol}.{subset}`
- With oracle speakers: `{protocol}.{subset}.OracleNumSpeakers`

This allows storing multiple optimizations for the same pipeline in one journal file.

Sources: [src/pyannote/audio/__main__.py:211-216]()

### Preprocessing Pipeline Files

The optimization system supports preprocessing protocol files before applying the pipeline:

```python
preprocessors = {"audio": pyannote.database.FileFinder()}

if num_speakers == NumSpeakers.ORACLE:
    preprocessors["pipeline_kwargs"] = lambda protocol_file: {
        "num_speakers": len(protocol_file["annotation"].labels())
    }
```

This enables oracle speaker count mode and ensures audio files are properly located.

Sources: [src/pyannote/audio/__main__.py:189-199]()

## Common Patterns and Best Practices

### Optimization Workflow Pattern

1. **Start with default parameters**: Use the original pipeline configuration
2. **Optimize on development set**: Use `--subset development`
3. **Monitor convergence**: Check saved YAML file for improving `best_loss`
4. **Test on held-out set**: Benchmark final configuration on test set (see [Benchmarking and Evaluation](#8.3))
5. **Fine-tune if needed**: Re-optimize specific parameters if test performance is unsatisfactory

### Computational Considerations

- **Device Selection**: Use `--device cuda` or `--device mps` for faster iterations
- **Subset Size**: Development sets should be large enough to be representative but small enough for quick iteration
- **Iteration Count**: Start with `--max-iterations 50`, then run longer if needed

### Parameter Space Design

When defining tunable parameters in pipeline implementations:
- Use reasonable bounds based on domain knowledge
- Consider parameter interactions (some combinations may be invalid)
- Provide sensible defaults via `default_parameters()`

Sources: [src/pyannote/audio/__main__.py:114-278]()

---

# Page: Benchmarking and Evaluation

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



This page documents the benchmarking and evaluation capabilities of `pyannote.audio`, focusing on the `benchmark` CLI command and the metrics used to evaluate speaker diarization pipelines. For information about optimizing pipeline hyperparameters, see [Pipeline Optimization](#8.2). For general information about the CLI, see [Command Line Interface](#6).

## Purpose and Scope

The benchmarking system evaluates pretrained speaker diarization pipelines on standardized protocols, computing comprehensive metrics and optionally optimizing post-processing parameters. The system produces detailed reports including:

- Diarization Error Rate (DER) and other metrics
- Per-file predictions in RTTM format
- Speaker count accuracy statistics
- Processing time and throughput measurements
- Optional post-processed predictions with optimized `min_duration_off` parameter

Sources: [src/pyannote/audio/__main__.py:508-849]()

## Benchmark Workflow

The benchmarking process consists of several sequential stages: loading the pipeline and protocol, applying the pipeline to all files, computing metrics, and optionally optimizing post-processing parameters.

```mermaid
flowchart TD
    Start["benchmark CLI<br/>invocation"]
    LoadPipeline["Load Pipeline<br/>Pipeline.from_pretrained"]
    LoadProtocol["Load Protocol<br/>pyannote.database"]
    SendDevice["Send to Device<br/>pipeline.to(device)"]
    
    CheckAnnotations{"Manual<br/>annotations<br/>available?"}
    
    InitMetric["Initialize Metric<br/>DiarizationErrorRate()"]
    
    LoopFiles["For each file in protocol"]
    ApplyPipeline["Apply pipeline<br/>pipeline(file)"]
    TrackTime["Track processing time"]
    GetDiarization["Extract diarization<br/>get_diarization()"]
    SaveRTTM["Save to RTTM"]
    ComputeMetric["Update metric<br/>metric(reference, hypothesis)"]
    UpdateSpeakerCount["Update speaker<br/>count matrix"]
    
    CheckOptimize{"--optimize<br/>flag set?"}
    OptimizeMinDuration["MinDurationOffOptimizer<br/>Optimize min_duration_off"]
    
    SaveReport["Save reports<br/>CSV, TXT, YML, JSON"]
    SaveOptimizedRTTM["Save optimized RTTM"]
    SaveSpeedMetrics["Save speed metrics"]
    
    Start --> LoadPipeline
    LoadPipeline --> LoadProtocol
    LoadProtocol --> SendDevice
    SendDevice --> CheckAnnotations
    
    CheckAnnotations -->|Yes| InitMetric
    CheckAnnotations -->|No| LoopFiles
    
    InitMetric --> LoopFiles
    LoopFiles --> ApplyPipeline
    ApplyPipeline --> TrackTime
    TrackTime --> GetDiarization
    GetDiarization --> SaveRTTM
    SaveRTTM --> ComputeMetric
    ComputeMetric --> UpdateSpeakerCount
    UpdateSpeakerCount --> CheckOptimize
    
    CheckOptimize -->|Yes| OptimizeMinDuration
    CheckOptimize -->|No| SaveReport
    
    OptimizeMinDuration --> SaveOptimizedRTTM
    SaveOptimizedRTTM --> SaveReport
    SaveReport --> SaveSpeedMetrics
```

**Figure 1: Benchmark Command Workflow**

The workflow handles both scenarios with and without manual annotations. When annotations are unavailable, the system still processes files and saves predictions but skips metric computation.

Sources: [src/pyannote/audio/__main__.py:508-849]()

## Command Line Interface

The `benchmark` command provides a comprehensive interface for evaluating pipelines with various configuration options.

### Basic Usage

```bash
pyannote-audio benchmark \
    "pyannote/speaker-diarization-community-1" \
    "Protocol.Name" \
    /path/to/output/directory
```

### Command Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pipeline` | str | Required | Pretrained pipeline identifier or path |
| `protocol` | str | Required | Protocol name for evaluation |
| `into` | Path | Required | Output directory for results |
| `--subset` | Subset | `test` | Protocol subset to evaluate (train/development/test) |
| `--revision` | str | None | Pipeline revision from Huggingface Hub |
| `--token` | str | None | Huggingface authentication token |
| `--cache` | Path | None | Cache directory for downloaded files |
| `--device` | Device | `auto` | Compute device (cpu/cuda/mps/auto) |
| `--registry` | Path | None | Database registry file path |
| `--num-speakers` | NumSpeakers | `auto` | Speaker count mode (oracle/auto) |
| `--optimize` | bool | False | Enable min_duration_off optimization |
| `--progress` | bool | False | Show progress bar |
| `--per-file` | bool | False | Save one file per audio (instead of combined RTTM) |

Sources: [src/pyannote/audio/__main__.py:508-590]()

### Example Usage with Oracle Speaker Count

```bash
pyannote-audio benchmark \
    "pyannote/speaker-diarization-community-1" \
    "AMI.SpeakerDiarization.only_words" \
    /path/to/results \
    --subset test \
    --device cuda \
    --num-speakers oracle \
    --optimize \
    --progress
```

When `--num-speakers oracle` is set, the benchmark passes the ground-truth number of speakers to the pipeline for each file via a preprocessor.

Sources: [src/pyannote/audio/__main__.py:619-623]()

## Metrics Computation

The benchmarking system computes standard speaker diarization metrics using the `pyannote.metrics` library.

### Diarization Error Rate (DER)

The primary metric is the Diarization Error Rate, which combines three error types:

```
DER = (False Alarm + Missed Detection + Speaker Confusion) / Total Speech Time
```

The metric is computed incrementally across all files using the `DiarizationErrorRate` class from `pyannote.metrics`.

```mermaid
flowchart LR
    Reference["Reference<br/>Annotation"]
    Hypothesis["Hypothesis<br/>Annotation"]
    UEM["UEM<br/>(optional)"]
    
    Metric["DiarizationErrorRate<br/>metric(reference, hypothesis, uem)"]
    
    Components["Error Components<br/>- False Alarm<br/>- Missed Detection<br/>- Confusion"]
    
    Report["Report<br/>Per-file and aggregate"]
    
    Reference --> Metric
    Hypothesis --> Metric
    UEM --> Metric
    
    Metric --> Components
    Components --> Report
```

**Figure 2: Metric Computation Pipeline**

Sources: [src/pyannote/audio/__main__.py:654](), [src/pyannote/audio/__main__.py:711-716]()

### Supported Metrics

| Metric | Class | Purpose |
|--------|-------|---------|
| Diarization Error Rate | `DiarizationErrorRate` | Primary evaluation metric for diarization |
| Jaccard Error Rate | `JaccardErrorRate` | Alternative metric based on Jaccard index |

The metric selection is configurable in the `optimize` command but fixed to `DiarizationErrorRate` in the `benchmark` command.

Sources: [src/pyannote/audio/__main__.py:71-83]()

## Output Files

The benchmark command generates multiple output files with different formats and purposes.

### Output File Types

```mermaid
graph TB
    BenchmarkDir["Benchmark Output Directory"]
    
    RTTM["RTTM File<br/>{protocol}.{subset}.rttm<br/>Standard diarization format"]
    CSV["CSV Report<br/>{protocol}.{subset}.csv<br/>Per-file metrics"]
    TXT["Text Report<br/>{protocol}.{subset}.txt<br/>Human-readable summary"]
    JSON["JSON Predictions<br/>{protocol}.{subset}.json<br/>Serialized outputs"]
    YML["Speed Metrics<br/>{protocol}.{subset}.yml<br/>Processing time stats"]
    SpeakerCountCSV["Speaker Count Matrix<br/>{protocol}.{subset}.SpeakerCount.csv"]
    
    OptRTTM["Optimized RTTM<br/>...OptimizedMinDurationOff.rttm"]
    OptCSV["Optimized Report<br/>...OptimizedMinDurationOff.csv"]
    OptTXT["Optimized Text<br/>...OptimizedMinDurationOff.txt"]
    OptYML["Optimization Params<br/>...OptimizedMinDurationOff.yml"]
    
    BenchmarkDir --> RTTM
    BenchmarkDir --> CSV
    BenchmarkDir --> TXT
    BenchmarkDir --> JSON
    BenchmarkDir --> YML
    BenchmarkDir --> SpeakerCountCSV
    
    BenchmarkDir --> OptRTTM
    BenchmarkDir --> OptCSV
    BenchmarkDir --> OptTXT
    BenchmarkDir --> OptYML
```

**Figure 3: Output File Structure**

Sources: [src/pyannote/audio/__main__.py:640-849]()

### RTTM Format

Predictions are saved in Rich Transcription Time Marked (RTTM) format, which is the standard for diarization evaluation:

```
SPEAKER <file_id> 1 <start_time> <duration> <NA> <NA> <speaker_id> <NA> <NA>
```

Sources: [src/pyannote/audio/__main__.py:704-708]()

### Metrics Report Files

The CSV and TXT files contain detailed metric breakdowns:

- **CSV**: Machine-readable per-file metrics with columns for each error component
- **TXT**: Human-readable summary with aggregate statistics

Sources: [src/pyannote/audio/__main__.py:771-775]()

### Speed Metrics YAML

Processing performance is tracked and saved in YAML format:

```yaml
seconds_per_hour: 37.5
times_faster_than_realtime: 96.0
total_processing_time: 1234.5
device:
  name: "NVIDIA H100 80GB HBM3"
  total_memory: 85899345920
  # ... other device properties
```

Sources: [src/pyannote/audio/__main__.py:736-764]()

### Per-File Output Mode

When `--per-file` is enabled, the benchmark creates a directory structure instead of combined files:

```
{protocol}.{subset}/
├── rttm/
│   ├── file1.rttm
│   ├── file2.rttm
│   └── ...
└── json/
    ├── file1.json
    ├── file2.json
    └── ...
```

Sources: [src/pyannote/audio/__main__.py:661-668]()

## MinDurationOffOptimizer

The `MinDurationOffOptimizer` class optimizes the `min_duration_off` parameter, which controls how short gaps within speaker turns are filled. This post-processing step can significantly improve metric scores by reducing false segmentation boundaries.

### Optimization Objective

The optimizer finds the `min_duration_off` value that minimizes the evaluation metric (typically DER) by filling gaps shorter than this threshold duration.

```mermaid
flowchart TD
    Start["MinDurationOffOptimizer<br/>__call__()"]
    
    Init["Initialize<br/>best_metric = inf<br/>reports = {}"]
    
    ForceTest["Test collar=0.0<br/>support(collar=0.0)"]
    ComputeNoCollar["Compute metric<br/>Store report"]
    
    Optimize["Bounded optimization<br/>minimize_scalar()<br/>bounds=(0.0, 1.0)"]
    
    TestCollar["For each collar value"]
    ApplySupport["Apply support()<br/>Fill gaps ≤ collar"]
    ComputeMetric["Compute metric"]
    CheckBest{"Better than<br/>best_metric?"}
    UpdateBest["Update best_metric<br/>Store as best_speaker_diarization"]
    
    Return["Return<br/>best_min_duration_off, best_report"]
    
    Start --> Init
    Init --> ForceTest
    ForceTest --> ComputeNoCollar
    ComputeNoCollar --> Optimize
    
    Optimize --> TestCollar
    TestCollar --> ApplySupport
    ApplySupport --> ComputeMetric
    ComputeMetric --> CheckBest
    
    CheckBest -->|Yes| UpdateBest
    CheckBest -->|No| TestCollar
    UpdateBest --> TestCollar
    
    TestCollar --> Return
```

**Figure 4: MinDurationOffOptimizer Workflow**

The optimization uses `scipy.optimize.minimize_scalar` with the bounded method to search the range `[0.0, 1.0]` seconds.

Sources: [src/pyannote/audio/__main__.py:425-505]()

### Implementation Details

```python
class MinDurationOffOptimizer:
    def _compute_metric(self, files, metric, collar: float) -> float:
        """Compute metric for given collar value"""
        metric.reset()
        for file in files:
            # Apply support transformation to fill gaps
            file["temporary_speaker_diarization"] = file["speaker_diarization"].support(
                collar=collar
            )
            _ = metric(
                file["annotation"],
                file["temporary_speaker_diarization"],
                uem=file["annotated"],
            )
        self._reports[collar] = metric.report()
        
        current_metric = abs(metric)
        
        # Store best prediction
        if current_metric < self._best_metric:
            self._best_metric = current_metric
            for file in files:
                file["best_speaker_diarization"] = file.pop(
                    "temporary_speaker_diarization"
                )
        
        return current_metric
```

The `support()` method from `pyannote.core.Annotation` fills gaps shorter than the specified `collar` duration, effectively merging nearby speech segments from the same speaker.

Sources: [src/pyannote/audio/__main__.py:435-458]()

### Optimization Output

When `--optimize` is enabled, additional files are generated:

| File | Description |
|------|-------------|
| `{benchmark_name}.OptimizedMinDurationOff.rttm` | Post-processed predictions with optimized gaps filled |
| `{benchmark_name}.OptimizedMinDurationOff.csv` | Metrics report for optimized predictions |
| `{benchmark_name}.OptimizedMinDurationOff.txt` | Human-readable summary of optimized metrics |
| `{benchmark_name}.OptimizedMinDurationOff.yml` | Contains the optimal `min_duration_off` value |

Sources: [src/pyannote/audio/__main__.py:814-848]()

## Speaker Count Evaluation

The benchmark system tracks speaker count accuracy through a confusion matrix that compares predicted versus ground-truth speaker counts.

### Speaker Count Confusion Matrix

The confusion matrix is computed as a 2D array where `matrix[i][j]` represents the number of files with `i` speakers in the reference and `j` speakers in the prediction.

```mermaid
graph TD
    Files["Process each file"]
    ExtractTrue["Extract true<br/>speaker count<br/>len(annotation.labels())"]
    ExtractPred["Extract predicted<br/>speaker count<br/>len(diarization.labels())"]
    
    Matrix["Speaker Count Matrix<br/>(max_true+1) × (max_pred+1)"]
    Increment["Increment<br/>matrix[true_count][pred_count]"]
    
    Accuracy["Accuracy =<br/>trace(matrix) / sum(matrix)"]
    AvgError["Average Error =<br/>Σ|i-j|×matrix[i,j] / Σmatrix[i,j]"]
    
    Files --> ExtractTrue
    Files --> ExtractPred
    ExtractTrue --> Increment
    ExtractPred --> Increment
    
    Increment --> Matrix
    Matrix --> Accuracy
    Matrix --> AvgError
```

**Figure 5: Speaker Count Evaluation Process**

Sources: [src/pyannote/audio/__main__.py:656-660](), [src/pyannote/audio/__main__.py:718-724]()

### Speaker Count Metrics

Two summary metrics are computed from the confusion matrix:

1. **Accuracy**: Percentage of files where the predicted speaker count exactly matches the reference
   ```python
   accuracy = np.sum(np.diag(matrix)) / np.sum(matrix)
   ```

2. **Average Error**: Mean absolute difference between predicted and reference speaker counts
   ```python
   avg_error = np.sum([
       abs(true - pred) * count
       for true, pred_counts in speaker_count.items()
       for pred, count in pred_counts.items()
   ]) / np.sum(matrix)
   ```

Sources: [src/pyannote/audio/__main__.py:791-803]()

### Output Format

The speaker count confusion matrix is saved as a CSV file with a footer containing summary statistics:

```
     0    1    2    3    4    5
  0  12    3    1    0    0    0
  1   5  120   15    2    0    0
  2   2   18  145   25    3    0
  3   0    1   22  108   12    1
  4   0    0    2   15   89    8
  5   0    0    0    1   10   42
# Accuracy = 78.5% / Average error = 0.45 speakers off
```

Each row represents files with a given true speaker count, and each column represents a predicted speaker count.

Sources: [src/pyannote/audio/__main__.py:805-811]()

## Processing Time Tracking

The benchmark system tracks processing time for each file and computes aggregate throughput metrics.

### Tracked Metrics

```python
# Per-file tracking
processing_time[uri] = tac - tic  # Wall-clock time for pipeline execution
playing_time[uri] = Audio().get_duration(file)  # Audio duration

# Aggregate metrics
total_processing_time = sum(processing_time.values())
total_playing_time = sum(playing_time.values())
seconds_per_hour = total_processing_time / (total_playing_time / 3600)
times_faster_than_realtime = total_playing_time / total_processing_time
```

Sources: [src/pyannote/audio/__main__.py:646-647](), [src/pyannote/audio/__main__.py:681-687](), [src/pyannote/audio/__main__.py:736-743]()

### Device Information

When running on CUDA devices, the benchmark captures device properties:

```python
if torch_device.type == "cuda":
    props = torch.cuda.get_device_properties(torch_device)
    # Extract picklable properties
    props_dict = {
        attr: getattr(props, attr)
        for attr in dir(props)
        if not attr.startswith("_") and isinstance(
            getattr(props, attr), (int, float, str, bool, tuple, list)
        )
    }
```

This information is saved in the speed metrics YAML file with the device name included in the filename.

Sources: [src/pyannote/audio/__main__.py:746-758]()

## Integration with Pipeline Optimization

While this page focuses on evaluation, the benchmark system shares infrastructure with the pipeline optimization system (see [Pipeline Optimization](#8.2)):

- Both use the same protocol loading mechanism
- Both support oracle speaker count mode
- The benchmark's `MinDurationOffOptimizer` is a specialized post-processing optimizer
- Metrics computed during benchmarking inform optimization decisions

The key difference is that benchmarking evaluates a fixed pipeline configuration, while optimization searches for better hyperparameters.

Sources: [src/pyannote/audio/__main__.py:508-849]()

---

# Page: Telemetry System

# Telemetry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

The Telemetry System provides privacy-preserving usage analytics for `pyannote.audio`, allowing the development team to understand how the library is used while protecting user privacy. This document covers the telemetry architecture, what data is collected, privacy preservation mechanisms, and configuration options.

For information about model loading, see [Loading from Multiple Sources](#7.1). For Hugging Face Hub integration details, see [Hugging Face Hub Integration](#7.2).

---

## Overview

The telemetry system was introduced in version 4.0.0 as an optional feature that collects anonymous usage metrics. It operates on an opt-in/opt-out basis and is designed to be non-intrusive, collecting only aggregated, anonymized data about pipeline and model usage patterns.

**Key Characteristics:**
- **Privacy-preserving**: No user-identifying information is collected
- **Optional**: Can be disabled at any time
- **Anonymous**: All tracked data is aggregated and anonymized
- **Transparent**: Clear documentation of what is tracked
- **Configurable**: Multiple configuration methods available

**Sources:** [CHANGELOG.md:82-85](), [README.md:112-182]()

---

## Data Collection

### Tracked Information

The telemetry system collects two categories of information: pipeline/model loading events and pipeline execution metrics.

#### Model and Pipeline Loading

When `Pipeline.from_pretrained({origin})` or `Model.from_pretrained({origin})` is called, the system tracks:

| Data Point | Description | Privacy Approach |
|------------|-------------|------------------|
| **Origin** | Source of the pipeline/model | Privacy-preserving categorization (see below) |
| **Pipeline Class** | Python class name | Example: `pyannote.audio.pipelines.SpeakerDiarization` |

**Origin Privacy Preservation:**
- **Official pyannote/pyannoteAI models**: Tracked as exact origin (e.g., `pyannote/speaker-diarization-community-1`)
- **Third-party Hugging Face models**: Tracked as `huggingface` (anonymous)
- **Local files/directories**: Tracked as `local` (anonymous)

#### Pipeline Execution

For each file processed through a pipeline, the system tracks:

| Metric | Description | Applicability |
|--------|-------------|---------------|
| **File duration** | Duration in seconds | All pipelines |
| **num_speakers** | Specified number of speakers | Speaker diarization pipelines |
| **min_speakers** | Minimum speaker count | Speaker diarization pipelines |
| **max_speakers** | Maximum speaker count | Speaker diarization pipelines |

**Sources:** [README.md:116-131]()

---

## Architecture

```mermaid
graph TB
    subgraph UserCode["User Code"]
        UserApp["User Application"]
    end
    
    subgraph PyannoteCore["pyannote.audio Core"]
        PipelineFromPretrained["Pipeline.from_pretrained()"]
        ModelFromPretrained["Model.from_pretrained()"]
        PipelineCall["Pipeline.__call__()"]
    end
    
    subgraph TelemetryModule["pyannote.audio.telemetry"]
        SetTelemetryMetrics["set_telemetry_metrics()"]
        ConfigManager["Configuration Manager"]
        MetricsCollector["Metrics Collector<br/>(src/pyannote/audio/telemetry/metrics.py)"]
        PrivacyFilter["Privacy Filter"]
    end
    
    subgraph ConfigSources["Configuration Sources"]
        EnvVar["PYANNOTE_METRICS_ENABLED<br/>environment variable"]
        ConfigFile["Telemetry Config File<br/>(persistent storage)"]
        SessionState["Session State<br/>(runtime)"]
    end
    
    subgraph ExternalServices["External Services"]
        OpenTelemetry["OpenTelemetry<br/>OTLP Exporter"]
    end
    
    UserApp --> PipelineFromPretrained
    UserApp --> ModelFromPretrained
    UserApp --> PipelineCall
    
    PipelineFromPretrained --> MetricsCollector
    ModelFromPretrained --> MetricsCollector
    PipelineCall --> MetricsCollector
    
    MetricsCollector --> PrivacyFilter
    PrivacyFilter --> OpenTelemetry
    
    ConfigManager --> EnvVar
    ConfigManager --> ConfigFile
    ConfigManager --> SessionState
    
    SetTelemetryMetrics --> ConfigManager
    MetricsCollector --> ConfigManager
    
    UserApp -.->|"configure"| SetTelemetryMetrics
```

**Telemetry System Architecture**

The telemetry system integrates at key entry points where pipelines and models are loaded or executed via `Pipeline.from_pretrained()`, `Model.from_pretrained()`, and `Pipeline.__call__()`. The Configuration Manager determines whether telemetry is enabled by checking the hierarchy of configuration sources. The Privacy Filter (implemented in `src/pyannote/audio/telemetry/metrics.py`) ensures all collected data meets privacy-preserving requirements before transmission via OpenTelemetry.

**Sources:** [README.md:112-182](), [CHANGELOG.md:82-85](), [README.md:130]()

---

## Configuration System

### Configuration Hierarchy

Telemetry configuration follows a three-tier hierarchy:

```mermaid
graph LR
    Check1{"Environment Variable<br/>PYANNOTE_METRICS_ENABLED<br/>set?"}
    Check2{"Session State<br/>set via<br/>set_telemetry_metrics()?"}
    Check3{"Global Config File<br/>exists?"}
    Default["Default Value<br/>(from code)"]
    
    Check1 -->|Yes| UseEnv["Use Environment Variable"]
    Check1 -->|No| Check2
    Check2 -->|Yes| UseSession["Use Session State"]
    Check2 -->|No| Check3
    Check3 -->|Yes| UseConfig["Use Config File"]
    Check3 -->|No| Default
```

**Configuration Resolution Order**

### Configuration Methods

#### 1. Environment Variable (Highest Priority)

The `PYANNOTE_METRICS_ENABLED` environment variable provides immediate, session-level control:

```bash
# Enable telemetry
export PYANNOTE_METRICS_ENABLED=1

# Disable telemetry
export PYANNOTE_METRICS_ENABLED=0
```

This method is ideal for:
- CI/CD pipelines
- Docker containers
- Temporary testing scenarios
- System-wide defaults

#### 2. Session Configuration

The `set_telemetry_metrics()` function controls telemetry for the current Python process:

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Enable for current session only
set_telemetry_metrics(True)

# Disable for current session only
set_telemetry_metrics(False)
```

**Behavior:**
- Modifies the environment variable for consistency
- Persists only for the duration of the Python process
- Useful for notebooks and interactive development

#### 3. Global Configuration (Persistent)

The `save_choice_as_default` parameter creates a persistent configuration:

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Enable globally across all sessions
set_telemetry_metrics(True, save_choice_as_default=True)

# Disable globally across all sessions
set_telemetry_metrics(False, save_choice_as_default=True)
```

**Behavior:**
- Writes configuration to disk
- Persists across Python sessions
- Can be overridden by environment variable or session configuration

**Sources:** [README.md:133-182]()

---

## Privacy Preservation

### Privacy-Preserving Origin Tracking

The telemetry system implements a multi-level privacy filter for pipeline and model origins:

```mermaid
graph TD
    Origin["Pipeline/Model Origin"]
    
    CheckOfficial{"Is origin from<br/>pyannote/* or<br/>pyannoteAI/*?"}
    CheckHF{"Is origin from<br/>Hugging Face Hub?"}
    CheckLocal{"Is origin a<br/>local path?"}
    
    TrackExact["Track Exact Origin<br/>(e.g., pyannote/speaker-diarization-community-1)"]
    TrackHF["Track as 'huggingface'<br/>(anonymous)"]
    TrackLocal["Track as 'local'<br/>(anonymous)"]
    
    Origin --> CheckOfficial
    CheckOfficial -->|Yes| TrackExact
    CheckOfficial -->|No| CheckHF
    CheckHF -->|Yes| TrackHF
    CheckHF -->|No| CheckLocal
    CheckLocal -->|Yes| TrackLocal
```

**Origin Privacy Filter Logic**

### Data Anonymization Principles

The telemetry system adheres to strict anonymization principles:

| Principle | Implementation |
|-----------|----------------|
| **No User Identification** | No IP addresses, usernames, hostnames, or system identifiers |
| **No File Identification** | File paths are never transmitted; only duration is tracked |
| **No Audio Content** | Audio data itself is never transmitted |
| **Aggregation Only** | All metrics are designed for aggregate analysis |
| **Categorization** | Origins are categorized rather than tracked individually |

### Verifiable Privacy

The implementation can be inspected at `pyannote/audio/telemetry/metrics.py` to verify that no identifying information is collected.

**Sources:** [README.md:116-131]()

---

## Implementation Details

### Integration Points

The telemetry system hooks into three primary entry points within the core `pyannote.audio` classes:

```mermaid
graph LR
    subgraph CoreClasses["Core Classes"]
        Pipeline["Pipeline<br/>(pyannote.audio.core.pipeline)"]
        Model["Model<br/>(pyannote.audio.core.model)"]
    end
    
    subgraph TelemetryHooks["Telemetry Hooks"]
        LoadPipelineHook["from_pretrained() hook<br/>tracks origin + class"]
        LoadModelHook["from_pretrained() hook<br/>tracks origin + class"]
        ExecutionHook["__call__() hook<br/>tracks duration + params"]
    end
    
    subgraph MetricsModule["Metrics Module"]
        MetricsImpl["src/pyannote/audio/telemetry/metrics.py"]
    end
    
    Pipeline --> LoadPipelineHook
    Model --> LoadModelHook
    Pipeline --> ExecutionHook
    
    LoadPipelineHook --> MetricsImpl
    LoadModelHook --> MetricsImpl
    ExecutionHook --> MetricsImpl
```

**Telemetry Integration Points in Code**

#### 1. Pipeline Loading Hook

**Location:** `Pipeline.from_pretrained()` class method

**Tracked Data:**
- Origin (privacy-filtered): See [Privacy Preservation](#privacy-preservation)
- Pipeline class name: Full Python class path (e.g., `pyannote.audio.pipelines.SpeakerDiarization`)

**Example Tracked Event:**
```python
{
    "event": "pipeline_load",
    "origin": "pyannote/speaker-diarization-community-1",  # for official pipelines
    "class": "pyannote.audio.pipelines.SpeakerDiarization"
}
```

#### 2. Model Loading Hook

**Location:** `Model.from_pretrained()` class method

**Tracked Data:**
- Origin (privacy-filtered): Categorized as `official`, `huggingface`, or `local`
- Model class name: Full Python class path

**Example Tracked Event:**
```python
{
    "event": "model_load",
    "origin": "huggingface",  # anonymized for third-party models
    "class": "pyannote.audio.models.segmentation.PyanNet"
}
```

#### 3. Pipeline Execution Hook

**Location:** `Pipeline.__call__()` method

**Tracked Data:**
- File duration in seconds
- Speaker constraints for `SpeakerDiarization` pipeline: `num_speakers`, `min_speakers`, `max_speakers`

**Example Tracked Event:**
```python
{
    "event": "pipeline_execution",
    "duration_seconds": 182.5,
    "num_speakers": None,
    "min_speakers": 2,
    "max_speakers": None
}
```

**Sources:** [README.md:116-131](), [README.md:124]()

### OpenTelemetry Integration

The telemetry system leverages the OpenTelemetry framework for metrics collection and transmission. As of version 4.0.1, OpenTelemetry dependencies have relaxed version constraints to improve compatibility.

```mermaid
graph LR
    subgraph PyannoteAudio["pyannote.audio"]
        MetricsCollector["src/pyannote/audio/<br/>telemetry/metrics.py"]
    end
    
    subgraph OpenTelemetrySDK["OpenTelemetry SDK"]
        MeterProvider["MeterProvider"]
        Instruments["Instruments<br/>(Counter, Histogram)"]
        Processors["Metric Processors"]
    end
    
    subgraph ExportLayer["Export Layer"]
        OTLPExporter["OTLP Exporter"]
    end
    
    subgraph Backend["Backend"]
        Collector["OpenTelemetry Collector"]
        Storage["Metrics Storage"]
    end
    
    MetricsCollector --> MeterProvider
    MeterProvider --> Instruments
    Instruments --> Processors
    Processors --> OTLPExporter
    OTLPExporter --> Collector
    Collector --> Storage
```

**OpenTelemetry Integration Flow**

The integration uses standard OpenTelemetry patterns:
- **MeterProvider**: Creates and manages metric instruments
- **Instruments**: Counter for events (e.g., pipeline loads), Histogram for values (e.g., durations)
- **OTLP Exporter**: Transmits metrics using OpenTelemetry Protocol
- **Asynchronous Transmission**: Metrics are sent without blocking pipeline execution

**Dependencies:**
- `opentelemetry-api`
- `opentelemetry-sdk`
- `opentelemetry-exporter-otlp` (for OTLP protocol)

**Version History:**
- v4.0.0: Initial OpenTelemetry integration
- v4.0.1: Relaxed version constraints on OpenTelemetry dependencies

**Sources:** [CHANGELOG.md:24](), [CHANGELOG.md:89]()

---

## Data Flow

### End-to-End Telemetry Flow

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant TelemetryModule as "Telemetry Module"
    participant ConfigManager as "Config Manager"
    participant PrivacyFilter as "Privacy Filter"
    participant OpenTelemetry as "OpenTelemetry"
    
    User->>Pipeline: Pipeline.from_pretrained("origin")
    Pipeline->>TelemetryModule: Trigger load event
    TelemetryModule->>ConfigManager: Is telemetry enabled?
    
    alt Telemetry Enabled
        ConfigManager-->>TelemetryModule: Yes
        TelemetryModule->>PrivacyFilter: Filter origin
        PrivacyFilter-->>TelemetryModule: Filtered origin
        TelemetryModule->>OpenTelemetry: Record load event
    else Telemetry Disabled
        ConfigManager-->>TelemetryModule: No
        TelemetryModule-->>Pipeline: Skip tracking
    end
    
    Pipeline-->>User: Return pipeline
    
    User->>Pipeline: pipeline("audio.wav")
    Pipeline->>TelemetryModule: Trigger execution event
    TelemetryModule->>ConfigManager: Is telemetry enabled?
    
    alt Telemetry Enabled
        ConfigManager-->>TelemetryModule: Yes
        TelemetryModule->>OpenTelemetry: Record execution metrics
    else Telemetry Disabled
        ConfigManager-->>TelemetryModule: No
        TelemetryModule-->>Pipeline: Skip tracking
    end
    
    Pipeline-->>User: Return diarization results
```

**Telemetry Data Flow Sequence**

**Sources:** [README.md:116-131]()

---

## Configuration API Reference

### `set_telemetry_metrics()`

The primary API for configuring telemetry settings, available in `pyannote.audio.telemetry` module.

**Function Signature:**
```python
from pyannote.audio.telemetry import set_telemetry_metrics

def set_telemetry_metrics(
    enabled: bool,
    save_choice_as_default: bool = False
) -> None
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enabled` | `bool` | Required | `True` to enable telemetry, `False` to disable |
| `save_choice_as_default` | `bool` | `False` | If `True`, persist the choice across sessions in config file |

**Behavior:**
- **Always**: Sets `PYANNOTE_METRICS_ENABLED` environment variable for current process
- **If `save_choice_as_default=True`**: Writes configuration to persistent storage
- **Thread-safe**: Can be called from any thread

**Usage Examples:**

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Temporary session-only disable
set_telemetry_metrics(False)

# Permanent global disable (persists across sessions)
set_telemetry_metrics(False, save_choice_as_default=True)

# Re-enable after testing
set_telemetry_metrics(True)

# Enable globally for development
set_telemetry_metrics(True, save_choice_as_default=True)
```

**Sources:** [README.md:157-181]()

---

## Version History

### Telemetry Introduction (v4.0.0)

Telemetry was introduced in version 4.0.0 (released 2025-09-29) as part of a major release. According to the changelog, this introduced:

> "With the optional telemetry feature in `pyannote.audio`, you can choose to send anonymous usage metrics to help the `pyannote` team improve the library."

The initial implementation focused on:
- **Privacy-preserving origin tracking**: Categorizes sources as official, third-party, or local
- **Pipeline execution metrics**: Duration and speaker constraints
- **OpenTelemetry integration**: Standard observability framework
- **Multiple configuration methods**: Environment variable, session, and persistent config

### Configuration Improvements (v4.0.1)

Version 4.0.1 (released 2025-10-10) made the following improvement:

> "fix: relax version constraint on `OpenTelemetry` dependencies"

This change improved compatibility with different environments and dependency versions, making it easier to integrate `pyannote.audio` into existing projects with their own OpenTelemetry configurations.

**Sources:** [CHANGELOG.md:24](), [CHANGELOG.md:89-91]()

---

## Common Use Cases

### Disabling Telemetry in Production

For production deployments where telemetry should be disabled:

```bash
# Set environment variable in deployment config
export PYANNOTE_METRICS_ENABLED=0
```

### Enabling Telemetry for Development

To contribute usage data during development:

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Enable globally on development machine
set_telemetry_metrics(True, save_choice_as_default=True)
```

### Temporary Disable for Testing

To temporarily disable telemetry for a specific test run:

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Disable for this session only
set_telemetry_metrics(False)

# Run tests...

# Re-enable after tests
set_telemetry_metrics(True)
```

### CI/CD Pipeline Configuration

In continuous integration environments:

```yaml
# GitHub Actions example
env:
  PYANNOTE_METRICS_ENABLED: 0  # Disable telemetry in CI
```

**Sources:** [README.md:133-182]()

---

## Technical Considerations

### Performance Impact

The telemetry system is designed to have minimal performance impact:
- **Asynchronous Collection**: Metrics are collected asynchronously to avoid blocking pipeline execution
- **Lightweight Events**: Only minimal metadata is collected
- **Conditional Execution**: When disabled, telemetry code paths are skipped entirely

### Network Requirements

- **Optional Connectivity**: Telemetry failures do not affect pipeline operation
- **Graceful Degradation**: Network errors are handled silently
- **No Blocking**: Telemetry never blocks the main execution thread

### Data Retention

Telemetry data is:
- Aggregated for statistical analysis
- Not linked to individual users
- Used solely for improving `pyannote.audio`

**Sources:** [README.md:112-131]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)
- [tutorials/adapting_pretrained_pipeline.ipynb](tutorials/adapting_pretrained_pipeline.ipynb)
- [tutorials/add_your_own_model.ipynb](tutorials/add_your_own_model.ipynb)
- [tutorials/add_your_own_task.ipynb](tutorials/add_your_own_task.ipynb)
- [tutorials/applying_a_model.ipynb](tutorials/applying_a_model.ipynb)
- [tutorials/applying_a_pipeline.ipynb](tutorials/applying_a_pipeline.ipynb)
- [tutorials/assets/download-model.png](tutorials/assets/download-model.png)
- [tutorials/intro.ipynb](tutorials/intro.ipynb)
- [tutorials/overlapped_speech_detection.ipynb](tutorials/overlapped_speech_detection.ipynb)
- [tutorials/training_a_model.ipynb](tutorials/training_a_model.ipynb)
- [tutorials/voice_activity_detection.ipynb](tutorials/voice_activity_detection.ipynb)

</details>



This page provides an overview of the tutorials and examples available in the pyannote.audio library. These resources are designed to help you get started with the library and learn how to use its various components for speech processing tasks like voice activity detection, speaker diarization, and overlapped speech detection.

For information about core architecture and components, see [Core Architecture](#2). For information about pipelines specifically, see [Pipelines](#3).

## Overview of Available Tutorials

pyannote.audio provides a set of Jupyter notebooks and examples that cover different aspects of the library:

| Tutorial | Description |
|----------|-------------|
| Introduction | Basic usage with pretrained pipelines |
| Applying a model | How to use pretrained models on audio files |
| Applying a pipeline | Using complete pipelines for end-to-end tasks |
| Training a model | Training models from scratch |
| Voice activity detection | Building a voice activity detection pipeline |
| Overlapped speech detection | Fine-tuning for overlapped speech detection |
| Adapting pretrained pipeline | Adapting pipelines to specific data |
| Custom models | Creating your own neural network architectures |
| Custom tasks | Defining custom training tasks |
| Command-line usage | Using pyannote.audio-train for training |

Sources: [tutorials/intro.ipynb](), [tutorials/applying_a_model.ipynb](), [tutorials/applying_a_pipeline.ipynb](), [tutorials/training_a_model.ipynb](), [tutorials/voice_activity_detection.ipynb](), [tutorials/overlapped_speech_detection.ipynb](), [tutorials/adapting_pretrained_pipeline.ipynb](), [tutorials/add_your_own_model.ipynb](), [tutorials/add_your_own_task.ipynb](), [tutorials/training_with_cli.md]()

## Tutorial Progression Flow

Below is a recommended order for going through the tutorials, from basic to advanced usage:

```mermaid
flowchart TB
    subgraph "Getting Started"
        A["intro.ipynb\nBasic usage with pretrained pipelines"]
    end
    
    subgraph "Using Pretrained Components"
        B["applying_a_model.ipynb\nApplying pretrained models"]
        C["applying_a_pipeline.ipynb\nUsing complete pipelines"]
    end
    
    subgraph "Training Models"
        D["training_a_model.ipynb\nTraining from scratch"]
        E["voice_activity_detection.ipynb\nBuilding VAD pipeline"]
        F["overlapped_speech_detection.ipynb\nFine-tuning for OSD"]
        G["adapting_pretrained_pipeline.ipynb\nAdapting to your data"]
    end
    
    subgraph "Advanced Customization"
        H["add_your_own_model.ipynb\nCustom neural architectures"]
        I["add_your_own_task.ipynb\nCustom training tasks"]
        J["training_with_cli.md\nCommand-line training"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    E --> H
    F --> H
    G --> H
    E --> I
    F --> I
    G --> I
    H --> J
    I --> J
```

Sources: [tutorials/intro.ipynb](), [tutorials/applying_a_model.ipynb](), [tutorials/applying_a_pipeline.ipynb](), [tutorials/training_a_model.ipynb](), [tutorials/voice_activity_detection.ipynb](), [tutorials/overlapped_speech_detection.ipynb](), [tutorials/adapting_pretrained_pipeline.ipynb](), [tutorials/add_your_own_model.ipynb](), [tutorials/add_your_own_task.ipynb](), [tutorials/training_with_cli.md]()

## Getting Started with Pretrained Pipelines

The introductory tutorial (`intro.ipynb`) shows how to use pyannote.audio pretrained pipelines for speaker diarization. This is the easiest way to get started with the library.

Key steps:
1. Install pyannote.audio
2. Download a pretrained pipeline from Hugging Face
3. Apply the pipeline to an audio file
4. Visualize the results

```python
from pyannote.audio import Pipeline
pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization", use_auth_token=True)
diarization = pipeline("audio.wav")
```

Sources: [tutorials/intro.ipynb:46-48]()

## Using Pretrained Models and Pipelines

### Model vs. Pipeline

```mermaid
flowchart LR
    Audio["Audio File"] --> Model["Model\n(Neural Network)"]
    Model --> RawOutputs["Raw Outputs\n(frame-level scores)"]
    RawOutputs --> Pipeline["Pipeline\n(Post-processing)"]
    Pipeline --> FinalOutput["Final Output\n(segments with labels)"]
    
    subgraph "applying_a_model.ipynb"
        Model
        RawOutputs
    end
    
    subgraph "applying_a_pipeline.ipynb"
        Pipeline
        FinalOutput
    end
```

- **Model**: Applies a neural network to extract features or make predictions
- **Pipeline**: Includes a model plus post-processing to produce final results

Sources: [tutorials/applying_a_model.ipynb](), [tutorials/applying_a_pipeline.ipynb]()

### Key API Components for Inference

```mermaid
classDiagram
    class Model {
        +from_pretrained()
        +forward()
    }
    
    class Inference {
        +__init__(model)
        +__call__(file)
    }
    
    class Pipeline {
        +from_pretrained()
        +__call__(file)
    }
    
    Model <-- Inference : uses
    Pipeline --> Model : includes
```

Sources: [tests/inference_test.py:6-10](), [tests/inference_test.py:14-22]()

## Training and Fine-tuning Models

The training workflow in pyannote.audio consists of three main components:

1. **Task**: Defines the learning objective, data preprocessing, and evaluation metrics
2. **Model**: Neural network architecture to be trained
3. **Trainer**: PyTorch Lightning trainer to handle the training process

```mermaid
flowchart TD
    subgraph "Training Workflow"
        Protocol["Protocol\n(Dataset definition)"] --> Task["Task\n(Learning objective)"]
        Task --> Model["Model\n(Neural architecture)"]
        Model --> Trainer["Trainer\n(PyTorch Lightning)"]
        Trainer --> TrainedModel["Trained Model"]
    end
    
    subgraph "Task Examples"
        VoiceActivityDetection["VoiceActivityDetection"]
        SpeakerDiarization["SpeakerDiarization"]
        OverlappedSpeechDetection["OverlappedSpeechDetection"]
        SpeakerEmbedding["SpeakerEmbedding"]
    end
    
    subgraph "Model Examples"
        PyanNet["PyanNet"]
        CustomModel["MyCustomModel"]
    end
    
    Task --- VoiceActivityDetection
    Task --- SpeakerDiarization
    Task --- OverlappedSpeechDetection
    Task --- SpeakerEmbedding
    
    Model --- PyanNet
    Model --- CustomModel
```

Sources: [tutorials/training_a_model.ipynb:42-68](), [tutorials/voice_activity_detection.ipynb:64-106](), [tutorials/add_your_own_model.ipynb:28-91]()

### Example Training Code

```python
# 1. Define protocol (dataset)
from pyannote.database import registry, FileFinder
registry.load_database("AMI-diarization-setup/pyannote/database.yml")
ami = registry.get_protocol('AMI.SpeakerDiarization.mini', 
                   preprocessors={"audio": FileFinder()})

# 2. Define task
from pyannote.audio.tasks import VoiceActivityDetection
vad_task = VoiceActivityDetection(ami, duration=2.0, batch_size=128)

# 3. Define model
from pyannote.audio.models.segmentation import PyanNet
vad_model = PyanNet(task=vad_task, sincnet={'stride': 10})

# 4. Train model
import pytorch_lightning as pl
trainer = pl.Trainer(devices=1, max_epochs=1)
trainer.fit(vad_model)
```

Sources: [tutorials/training_a_model.ipynb:42-68]()

## Creating Custom Components

pyannote.audio is designed to be extensible, allowing you to create your own models and tasks.

### Custom Models

To create a custom model, subclass the `Model` class from pyannote.audio:

```python
from pyannote.audio import Model

class MyCustomModel(Model):
    """My custom model"""

    def __init__(
        self,
        sample_rate: int = 16000,
        num_channels: int = 1,
        task = None,
        param1: int = 32,
        param2: int = 16,
    ):
        super().__init__(sample_rate=sample_rate,
                         num_channels=num_channels,
                         task=task)
        
        # Mark param1 and param2 as hyper-parameters
        self.save_hyperparameters("param1", "param2")
        
        # Define layers
        self.feature_extractor = nn.Sequential(...)
        self.classifier = nn.Linear(...)
        
    def forward(self, waveforms):
        # Model forward pass
        features = self.feature_extractor(waveforms)
        return self.classifier(features)
```

Sources: [tutorials/add_your_own_model.ipynb:28-91]()

### Custom Tasks

For custom training tasks, subclass the `Task` class:

```python
from pyannote.audio.core.task import Task, Resolution

class SoundEventDetection(Task):
    """Sound event detection"""

    def __init__(
        self,
        protocol,
        duration: float = 5.0,
        batch_size: int = 32,
        # other parameters
    ):
        super().__init__(
            protocol,
            duration=duration,
            batch_size=batch_size,
            # other parameters
        )
        
    def setup(self, stage=None):
        super().setup(stage)
        self.specifications = Specifications(
            problem=Problem.MULTI_LABEL_CLASSIFICATION,
            resolution=Resolution.CHUNK,
            duration=self.duration,
            classes=self.prepared_data["classes"]
        )
    
    # Define training data loader
    def train__iter__(self):
        # Generate training samples
        pass
    
    # Define validation data loader
    def val__getitem__(self, sample_idx):
        # Return validation sample
        pass
```

Sources: [tutorials/add_your_own_task.ipynb:67-159]()

## Command-line Interface

pyannote.audio provides command-line tools for training and evaluation:

### Training with CLI

```bash
pyannote-audio-train \
    model=PyanNet \
    task=VoiceActivityDetection \
    +registry="AMI-diarization-setup/pyannote/database.yml" \
    protocol=AMI.SpeakerDiarization.only_words
```

### Evaluation with CLI

```bash
pyannote-audio-eval \
    model=path_to_model_checkpoint.ckpt \
    +registry="AMI-diarization-setup/pyannote/database.yml" \
    protocol="Debug.SpeakerDiarization.Debug" \
    subset=test
```

Sources: [tutorials/training_with_cli.md:19-25](), [tutorials/training_with_cli.md:45-51]()

## Data Flow in Training Process

The following diagram illustrates the data flow during model training:

```mermaid
flowchart TD
    Audio["Audio File"] --> Chunks["Audio Chunks\n(fixed duration)"]
    Annotation["Reference Annotation"] --> Labels["Target Labels"]
    
    Chunks --> Model["Neural Network Model"]
    Model --> Prediction["Model Prediction"]
    
    Labels --> LossFunction["Loss Function"]
    Prediction --> LossFunction
    
    LossFunction --> Backprop["Backpropagation"]
    Backprop --> UpdateWeights["Update Model Weights"]
    
    subgraph "Task"
        Chunks
        Labels
        LossFunction
    end
    
    subgraph "Model"
        Model
        Prediction
    end
    
    subgraph "Trainer"
        Backprop
        UpdateWeights
    end
```

Sources: [tutorials/add_your_own_task.ipynb:67-159](), [tests/test_train.py:73-79]()

## Reproducibility in Training

The tutorials demonstrate best practices for ensuring reproducible training results:

- Set random seeds for deterministic behavior
- Configure data loaders with fixed worker initialization
- Use consistent configurations for fair comparisons

```python
from lightning.pytorch import seed_everything

# Set seed for reproducibility
seed_everything(1)

# Train model
protocol, vad = setup_tasks(VoiceActivityDetection)
dl = create_dl(SimpleSegmentationModel, vad)
```

Sources: [tests/tasks/test_reproducibility.py:32-43]()

## Conclusion

The tutorials and examples in pyannote.audio provide a comprehensive guide to using the library for various speech processing tasks. From simple applications of pretrained components to advanced customization, these resources cover the entire workflow of developing speech analysis systems.

- Start with basic usage of pretrained pipelines
- Move to training your own models for specific tasks
- Explore customization options for models and tasks
- Use the command-line interface for larger experiments

Sources: [tutorials/intro.ipynb](), [tutorials/training_a_model.ipynb](), [tutorials/add_your_own_model.ipynb](), [tutorials/add_your_own_task.ipynb](), [tutorials/training_with_cli.md]()

---

# Page: Applying Pretrained Pipelines

# Applying Pretrained Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [tutorials/adapting_pretrained_pipeline.ipynb](tutorials/adapting_pretrained_pipeline.ipynb)
- [tutorials/add_your_own_model.ipynb](tutorials/add_your_own_model.ipynb)
- [tutorials/add_your_own_task.ipynb](tutorials/add_your_own_task.ipynb)
- [tutorials/applying_a_model.ipynb](tutorials/applying_a_model.ipynb)
- [tutorials/applying_a_pipeline.ipynb](tutorials/applying_a_pipeline.ipynb)
- [tutorials/assets/download-model.png](tutorials/assets/download-model.png)
- [tutorials/intro.ipynb](tutorials/intro.ipynb)
- [tutorials/overlapped_speech_detection.ipynb](tutorials/overlapped_speech_detection.ipynb)
- [tutorials/training_a_model.ipynb](tutorials/training_a_model.ipynb)
- [tutorials/voice_activity_detection.ipynb](tutorials/voice_activity_detection.ipynb)

</details>



## Purpose and Scope

This page explains how to load and apply pretrained pipelines to process audio files. A pipeline in `pyannote.audio` takes an audio file as input and returns a structured temporal segmentation result, typically as a `pyannote.core.Annotation` instance.

For information about training custom models, see [Training Custom Models](#10.2). For details on pipeline optimization and hyperparameter tuning, see [Pipeline Optimization](#8.2).

## Overview

Pipelines combine pretrained models with post-processing logic to solve complete audio analysis tasks. The system supports loading pipelines from multiple sources and provides both synchronous and batch processing modes.

```mermaid
graph TB
    subgraph "User Code"
        LoadPipeline["Pipeline.from_pretrained()"]
        ApplyPipeline["pipeline(audio_file)"]
    end
    
    subgraph "Pipeline Sources"
        HFHub["Huggingface Hub<br/>pyannote/speaker-diarization-community-1"]
        PyannoteAI["pyannoteAI Services<br/>pyannote/speaker-diarization-precision-2"]
        LocalPath["Local Directory<br/>/path/to/pipeline"]
    end
    
    subgraph "Pipeline Components"
        SegModel["Segmentation Model"]
        EmbModel["Embedding Model"]
        ClusterAlg["Clustering Algorithm"]
        PostProc["Post-processing"]
    end
    
    subgraph "Output"
        DiarOutput["DiarizeOutput"]
        RegDiar["speaker_diarization"]
        ExclDiar["exclusive_speaker_diarization"]
    end
    
    LoadPipeline --> HFHub
    LoadPipeline --> PyannoteAI
    LoadPipeline --> LocalPath
    
    HFHub --> SegModel
    HFHub --> EmbModel
    HFHub --> ClusterAlg
    
    ApplyPipeline --> SegModel
    SegModel --> EmbModel
    EmbModel --> ClusterAlg
    ClusterAlg --> PostProc
    
    PostProc --> DiarOutput
    DiarOutput --> RegDiar
    DiarOutput --> ExclDiar
    
    style HFHub fill:#90EE90
    style PyannoteAI fill:#FFB6C1
```

**Pipeline Loading and Application Flow**

Sources: [README.md:1-245](), Diagram 1, Diagram 2

## Loading Pipelines

### From Huggingface Hub

Community pipelines are available on the Huggingface model hub with the `pyannote-audio-pipeline` tag. These are open-source but gated, requiring user agreement acceptance.

```python
from pyannote.audio import Pipeline

# Load community pipeline
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN"
)
```

The `token` parameter accepts:
- A string token from `hf.co/settings/tokens`
- `True` to use the token from `huggingface-cli login`
- The parameter name changed from `use_auth_token` to `token` in version 4.0.0

Sources: [README.md:24-56](), [CHANGELOG.md:97-98]()

### From pyannoteAI Services

Premium pipelines require a pyannoteAI API key and provide cloud-based processing:

```python
# Load premium pipeline
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2",
    token="PYANNOTEAI_API_KEY"
)

# Processing runs on pyannoteAI servers
output = pipeline("audio.wav")
```

Sources: [README.md:58-82](), [CHANGELOG.md:54-64]()

### From Local Directory

For offline (air-gapped) usage, pipelines can be loaded from local directories. As of version 4.0.0, pipelines can be stored alongside their internal models in the same repository:

```python
# Load from local directory
pipeline = Pipeline.from_pretrained(
    '/path/to/directory/pyannote-speaker-diarization-community-1'
)
```

To prepare for offline use:
1. Accept the pipeline user agreement on Huggingface
2. Clone the repository: `git clone https://hf.co/pyannote/speaker-diarization-community-1`
3. Load from the local path

Sources: [CHANGELOG.md:67-88](), [README.md:68-87]()

### Component Loading System

```mermaid
graph TD
    LoadRequest["Pipeline.from_pretrained(source)"]
    
    CheckType{"Source Type?"}
    
    IsObject["Python Object<br/>Already instantiated"]
    IsLocal["Local Path<br/>File system"]
    IsHF["Huggingface ID<br/>Remote repository"]
    
    LoadLocal["Read from filesystem<br/>Check dependency versions"]
    
    CheckAuth{"Authentication<br/>Required?"}
    CommunityAuth["Use HF Token<br/>HUGGINGFACE_ACCESS_TOKEN"]
    PremiumAuth["Use AI Token<br/>PYANNOTEAI_API_KEY"]
    
    Download["Download from Hub<br/>Cache locally"]
    
    CheckDeps["check_dependencies()<br/>Validate versions"]
    SkipCheck{"PYANNOTE_SKIP_<br/>DEPENDENCY_CHECK?"}
    
    ParseConfig["Parse config.yaml"]
    Instantiate["Instantiate pipeline"]
    LoadWeights["Load model weights"]
    
    SetDevice["Set device<br/>CPU/CUDA/MPS"]
    MoveComponents["Move models to device<br/>Move inference objects"]
    
    Ready["Pipeline Ready"]
    
    LoadRequest --> CheckType
    
    CheckType -->|Object| IsObject
    CheckType -->|Path| IsLocal
    CheckType -->|ID| IsHF
    
    IsObject --> Instantiate
    IsLocal --> LoadLocal
    IsHF --> CheckAuth
    
    LoadLocal --> CheckDeps
    
    CheckAuth -->|Community| CommunityAuth
    CheckAuth -->|Premium| PremiumAuth
    
    CommunityAuth --> Download
    PremiumAuth --> Download
    
    Download --> CheckDeps
    
    CheckDeps --> SkipCheck
    SkipCheck -->|No| ParseConfig
    SkipCheck -->|Yes| ParseConfig
    
    ParseConfig --> Instantiate
    Instantiate --> LoadWeights
    LoadWeights --> SetDevice
    SetDevice --> MoveComponents
    MoveComponents --> Ready
```

**Pipeline Component Loading Process**

Sources: Diagram 4, [CHANGELOG.md:5-8](), [src/pyannote/audio/core/pipeline.py]()

## Applying Pipelines to Audio

### Basic Application

Pipelines accept various audio input formats:

```python
# From file path
output = pipeline("path/to/audio.wav")

# From file-like object
with open("audio.wav", "rb") as f:
    output = pipeline(f)

# With a file dictionary (includes metadata)
file_dict = {
    "audio": "path/to/audio.wav",
    "uri": "unique_file_identifier"
}
output = pipeline(file_dict)
```

Sources: [tutorials/intro.ipynb:40-56](), [tutorials/applying_a_pipeline.ipynb]()

### Progress Tracking

Use `ProgressHook` to monitor processing:

```python
from pyannote.audio.pipelines.utils.hook import ProgressHook

with ProgressHook() as hook:
    output = pipeline("audio.wav", hook=hook)
```

Sources: [README.md:36-46](), [CHANGELOG.md:119]()

### Device Management

Move pipeline to GPU for faster processing:

```python
import torch

# Move to GPU
pipeline.to(torch.device("cuda"))

# Move to specific GPU
pipeline.to(torch.device("cuda:1"))

# Convenience method (added in v4.0.2)
pipeline.cuda()

# Move to Apple Silicon
pipeline.to(torch.device("mps"))
```

Sources: [README.md:40-42](), [CHANGELOG.md:15]()

### Batch Processing

Apply pipeline to multiple files or directories:

```python
# Process single file
output = pipeline("audio.wav")

# Process directory (added in v4.0.2)
# Automatically processes all audio files in directory
outputs = pipeline("/path/to/directory")
```

Sources: [CHANGELOG.md:17]()

### Preloading Audio

Force preloading audio into memory (useful for network filesystems):

```python
output = pipeline("audio.wav", preload=True)
```

Sources: [CHANGELOG.md:16]()

## Understanding Pipeline Output

### Speaker Diarization Output

The `SpeakerDiarization` pipeline returns a `DiarizeOutput` object with two annotation types:

```python
output = pipeline("audio.wav")

# Regular speaker diarization (fine-grained timestamps)
for turn, speaker in output.speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s speaker_{speaker}")

# Exclusive speaker diarization (simplified, no overlaps)
for turn, speaker in output.exclusive_speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")
```

**Regular vs Exclusive Diarization:**
- `speaker_diarization`: Fine-grained timestamps including overlapping speech regions
- `exclusive_speaker_diarization`: Simplified output with no overlaps, designed for easier reconciliation with transcription timestamps (backported from commercial models in v4.0.0)

Sources: [CHANGELOG.md:36-47](), [README.md:44-54](), [README.md:70-78]()

### Setting Speaker Count

Provide speaker count hints to improve accuracy:

```python
# Exact number of speakers
output = pipeline("audio.wav", num_speakers=4)

# Range of speakers
output = pipeline("audio.wav", min_speakers=2, max_speakers=5)
```

Sources: [README.md:126-129](), [CHANGELOG.md:244]()

### Accessing Speaker Embeddings

Retrieve speaker embeddings when needed:

```python
output = pipeline("audio.wav", return_embeddings=True)
embeddings = output.embeddings  # numpy array of speaker vectors
```

Sources: [CHANGELOG.md:289]()

## Pipeline Configuration

### Revision Selection

Load specific pipeline versions using the `revision` parameter:

```python
# Load specific revision
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token=token,
    revision="3.1"
)
```

The `{pipeline_name}@{revision}` syntax was deprecated in v4.0.0 in favor of the explicit `revision` parameter.

Sources: [CHANGELOG.md:5](), [CHANGELOG.md:98]()

### Batch Size Configuration

Adjust batch sizes for performance tuning:

```python
# Segmentation and embedding batch sizes are mutable (v3.0.0+)
pipeline.segmentation_batch_size = 32
pipeline.embedding_batch_size = 64
```

Sources: [CHANGELOG.md:290]()

### Pipeline Hooks

Monitor internal pipeline steps using hooks:

```python
from pyannote.audio.pipelines.utils.hook import ArtifactHook

# Save intermediate results
with ArtifactHook(output_dir="artifacts") as hook:
    output = pipeline("audio.wav", hook=hook)
```

Available hook types:
- `ProgressHook`: Display progress bars
- `ArtifactHook`: Save intermediate outputs
- `TimingHook`: Profile processing time
- `Hooks`: Combine multiple hooks

Sources: [CHANGELOG.md:256-258](), [CHANGELOG.md:262-265]()

## Practical Examples

### Basic Speaker Diarization

```python
import torch
from pyannote.audio import Pipeline
from pyannote.audio.pipelines.utils.hook import ProgressHook

# Load and configure pipeline
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN"
)
pipeline.to(torch.device("cuda"))

# Process audio
with ProgressHook() as hook:
    output = pipeline("audio.wav", hook=hook)

# Display results
for turn, speaker in output.speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s speaker_{speaker}")
```

Sources: [README.md:31-56]()

### Offline Processing

```python
# Setup (once)
# 1. Accept user agreement at hf.co/pyannote/speaker-diarization-community-1
# 2. Clone: git clone https://hf.co/pyannote/speaker-diarization-community-1

# Load from local directory (no internet required)
from pyannote.audio import Pipeline
pipeline = Pipeline.from_pretrained(
    '/path/to/pyannote-speaker-diarization-community-1'
)

# Run locally
diarization = pipeline("audio.wav")
```

Sources: [CHANGELOG.md:67-88]()

### Premium Processing

```python
from pyannote.audio import Pipeline

# Premium model with higher accuracy and faster processing
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2",
    token="PYANNOTEAI_API_KEY"
)

# Processing happens on pyannoteAI servers
output = pipeline("audio.wav")

for turn, speaker in output.speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")
```

Sources: [README.md:58-79]()

## Pipeline Types

The following pretrained pipelines are available with the `pyannote-audio-pipeline` tag:

| Pipeline | Purpose | Output Resolution |
|----------|---------|------------------|
| `pyannote/speaker-diarization-community-1` | Speaker diarization (open-source) | Frame-level |
| `pyannote/speaker-diarization-precision-2` | Speaker diarization (premium) | Frame-level |
| `pyannote/voice-activity-detection` | Voice activity detection | Frame-level |
| `pyannote/overlapped-speech-detection` | Overlapping speech detection | Frame-level |
| `pyannote/speaker-segmentation` | Speaker change detection | Frame-level |

Sources: [tutorials/applying_a_pipeline.ipynb:140-191]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "pyannote.audio.Pipeline"
        BaseClass["Pipeline<br/>core/pipeline.py"]
        FromPretrained["from_pretrained(checkpoint_path, token)"]
        CallMethod["__call__(file, hook)"]
        ToDevice["to(device)"]
    end
    
    subgraph "SpeakerDiarization Pipeline"
        DiarPipeline["SpeakerDiarization<br/>pipelines/speaker_diarization.py"]
        ApplyMethod["apply(file, hook)"]
        GetSegmentation["get_segmentation()"]
        GetEmbeddings["get_embeddings()"]
        PerformClustering["perform_clustering()"]
        BuildOutput["build_output()"]
    end
    
    subgraph "Internal Components"
        SegModel["Segmentation Model<br/>PyanNet/SSeRiouSS"]
        EmbModel["Embedding Model<br/>WeSpeaker"]
        Clustering["Clustering<br/>VBxClustering/AHC"]
        Inference["Inference<br/>core/inference.py"]
    end
    
    subgraph "Component Loading"
        ComponentMgr["get_model(checkpoint)<br/>get_pipeline(checkpoint)"]
        HFDownload["huggingface_hub.hf_hub_download()"]
        LocalLoader["load_from_disk()"]
        DependencyCheck["check_dependencies()"]
    end
    
    FromPretrained --> ComponentMgr
    ComponentMgr --> HFDownload
    ComponentMgr --> LocalLoader
    ComponentMgr --> DependencyCheck
    
    CallMethod --> ApplyMethod
    ApplyMethod --> GetSegmentation
    ApplyMethod --> GetEmbeddings
    ApplyMethod --> PerformClustering
    ApplyMethod --> BuildOutput
    
    GetSegmentation --> SegModel
    GetSegmentation --> Inference
    GetEmbeddings --> EmbModel
    GetEmbeddings --> Inference
    PerformClustering --> Clustering
    
    ToDevice --> SegModel
    ToDevice --> EmbModel
```

**Core Pipeline Classes and Methods**

Sources: [src/pyannote/audio/core/pipeline.py](), [src/pyannote/audio/pipelines/speaker_diarization.py](), Diagram 1, Diagram 2

## Performance Benchmarks

Community vs Premium pipeline performance (as of 2025-09):

| Dataset | community-1 | precision-2 |
|---------|-------------|-------------|
| AISHELL-4 | 11.7% DER | 11.4% DER |
| AliMeeting | 20.3% DER | 15.2% DER |
| AMI (IHM) | 17.0% DER | 12.9% DER |
| DIHARD 3 | 20.2% DER | 14.7% DER |
| VoxConverse | 11.2% DER | 8.5% DER |

Processing speed (self-hosted on NVIDIA H100):
- `community-1`: 31-37s per hour of audio
- `precision-2`: 14s per hour of audio (2.2-2.6x faster)

Sources: [README.md:84-110]()

## Error Handling

### Version Compatibility

Pipeline loading checks for version compatibility and will raise errors if dependencies are incompatible. Skip this check (not recommended) using:

```bash
export PYANNOTE_SKIP_DEPENDENCY_CHECK=1
```

Sources: [CHANGELOG.md:134-135]()

### Missing Dependencies

Pipelines automatically check for required dependencies. If dependencies are missing, install the appropriate extras:

```bash
pip install pyannote.audio[separation]  # For speech separation
pip install pyannote.audio[dev]         # For development
```

Sources: [CHANGELOG.md:133]()

## Related Topics

- For downloading pipelines for offline use, see the CLI documentation: [Command Line Interface](#6)
- For optimizing pipeline hyperparameters, see: [Pipeline Optimization](#8.2)
- For evaluating pipeline performance, see: [Benchmarking and Evaluation](#8.3)
- For information about telemetry and usage metrics, see: [Telemetry System](#9)

---

# Page: Training Custom Models

# Training Custom Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)
- [tutorials/adapting_pretrained_pipeline.ipynb](tutorials/adapting_pretrained_pipeline.ipynb)
- [tutorials/add_your_own_model.ipynb](tutorials/add_your_own_model.ipynb)
- [tutorials/add_your_own_task.ipynb](tutorials/add_your_own_task.ipynb)
- [tutorials/applying_a_model.ipynb](tutorials/applying_a_model.ipynb)
- [tutorials/applying_a_pipeline.ipynb](tutorials/applying_a_pipeline.ipynb)
- [tutorials/assets/download-model.png](tutorials/assets/download-model.png)
- [tutorials/intro.ipynb](tutorials/intro.ipynb)
- [tutorials/overlapped_speech_detection.ipynb](tutorials/overlapped_speech_detection.ipynb)
- [tutorials/training_a_model.ipynb](tutorials/training_a_model.ipynb)
- [tutorials/voice_activity_detection.ipynb](tutorials/voice_activity_detection.ipynb)

</details>



## Purpose and Scope

This page explains how to train models in `pyannote.audio`, including training models from scratch, fine-tuning pretrained models, and implementing custom architectures. For information about applying pretrained models and pipelines to audio files, see [Applying Pretrained Pipelines](#10.1). For information about creating custom tasks, see [Creating Custom Tasks and Models](#10.3).

The training workflow in `pyannote.audio` follows a structured pattern:
1. Prepare data using `pyannote.database` protocols
2. Define a task (e.g., voice activity detection, speaker diarization)
3. Configure a model architecture
4. Train using PyTorch Lightning

## Training Workflow Overview

The following diagram illustrates the core components involved in training a model:

```mermaid
graph TB
    subgraph "Data Layer"
        Protocol["pyannote.database.Protocol<br/>train()/development()/test()"]
        Files["Audio files + annotations"]
    end
    
    subgraph "Task Layer"
        Task["pyannote.audio.core.task.Task<br/>(VoiceActivityDetection,<br/>SpeakerDiarization, etc.)"]
        Specs["Specifications<br/>(problem, resolution,<br/>classes, duration)"]
    end
    
    subgraph "Model Layer"
        Model["pyannote.audio.Model<br/>(PyanNet, SSeRiouSS, etc.)"]
        Architecture["Neural network layers"]
    end
    
    subgraph "Training Layer"
        Trainer["pytorch_lightning.Trainer"]
        Checkpoints["Model checkpoints<br/>(.ckpt files)"]
    end
    
    Protocol --> Task
    Files --> Protocol
    Task --> Specs
    Task --> Model
    Specs --> Model
    Model --> Architecture
    Model --> Trainer
    Trainer --> Checkpoints
```

**Training workflow components and their relationships**

Sources: [tutorials/training_a_model.ipynb](), [tutorials/voice_activity_detection.ipynb](), [tutorials/add_your_own_task.ipynb]()

## Prerequisites

Before training a model, you need:

1. **Data prepared with `pyannote.database`**: Your dataset must be configured as a protocol with `train()`, `development()`, and optionally `test()` splits. See the [AMI-diarization-setup repository](https://github.com/pyannote/AMI-diarization-setup) for an example.

2. **FileFinder preprocessor**: The protocol must be initialized with a `FileFinder` to locate audio files:

```python
from pyannote.database import registry, FileFinder

registry.load_database("path/to/database.yml")
protocol = registry.get_protocol(
    'DatabaseName.TaskType.Subset',
    preprocessors={"audio": FileFinder()}
)
```

Sources: [tutorials/training_a_model.ipynb:140-159](), [tutorials/voice_activity_detection.ipynb:83-102]()

## Task Definition

A `Task` defines what machine learning problem to solve and how to prepare training data. Built-in tasks are available in `pyannote.audio.tasks`:

| Task Class | Problem Type | Use Case |
|------------|--------------|----------|
| `VoiceActivityDetection` | Binary segmentation | Detect speech vs. non-speech |
| `SpeakerDiarization` | Multi-label segmentation | Detect who speaks when |
| `OverlappedSpeechDetection` | Binary segmentation | Detect overlapping speech |
| `SpeakerEmbedding` | Representation learning | Extract speaker embeddings |

### Task Initialization

Tasks are initialized with a protocol and configuration parameters:

```python
from pyannote.audio.tasks import VoiceActivityDetection

task = VoiceActivityDetection(
    protocol,           # pyannote.database protocol
    duration=2.0,       # chunk duration in seconds
    batch_size=128,     # training batch size
    num_workers=4       # number of data loading workers
)
```

Key parameters:
- **`duration`**: Length of audio chunks fed to the model during training (in seconds)
- **`batch_size`**: Number of chunks per training batch
- **`warm_up`**: Tuple `(start, end)` defining regions at chunk boundaries where predictions are ignored
- **`balance`**: Strategy for balancing positive/negative samples

Sources: [tutorials/training_a_model.ipynb:163-190](), [tutorials/voice_activity_detection.ipynb:83-190]()

### Task Specifications

Each task defines `Specifications` that describe the problem:

```mermaid
graph LR
    Task["Task instance"] --> Specs["Specifications"]
    Specs --> Problem["problem: Problem<br/>(BINARY_CLASSIFICATION,<br/>MULTI_LABEL_CLASSIFICATION,<br/>etc.)"]
    Specs --> Resolution["resolution: Resolution<br/>(FRAME or CHUNK)"]
    Specs --> Duration["duration: float<br/>(chunk duration)"]
    Specs --> Classes["classes: List[str]<br/>(class labels)"]
```

**Task specifications define the machine learning problem structure**

The `Specifications` object is automatically created by the task and passed to the model via the `model.specifications` attribute after calling `model.setup()`.

Sources: [tutorials/add_your_own_task.ipynb:140-180](), [tutorials/add_your_own_model.ipynb:87-108]()

## Model Selection and Configuration

### Built-in Model Architectures

The following table lists commonly used model architectures:

| Model Class | Architecture | Use Case |
|-------------|--------------|----------|
| `PyanNet` | CNN + LSTM | Segmentation tasks (VAD, diarization) |
| `SSeRiouSS` | Transformer-based | Speaker segmentation and embedding |
| `WeSpeaker` | ResNet-based | Speaker embedding |
| `SimpleSegmentationModel` | Basic CNN | Debugging and simple tasks |

### Model Initialization

Models are initialized with the task they will address:

```python
from pyannote.audio.models.segmentation import PyanNet

model = PyanNet(
    task=vad_task,                  # Task instance
    sincnet={'stride': 10}          # Architecture-specific parameters
)
```

The model receives the task's specifications through the `task` parameter. This allows the model to configure its output layer (e.g., number of classes) appropriately.

Sources: [tutorials/training_a_model.ipynb:192-224](), [tutorials/voice_activity_detection.ipynb:163-190]()

### Model-Task Compatibility

```mermaid
graph TB
    subgraph "Segmentation Tasks"
        VAD["VoiceActivityDetection"]
        SD["SpeakerDiarization"]
        OSD["OverlappedSpeechDetection"]
    end
    
    subgraph "Embedding Tasks"
        SE["SpeakerEmbedding"]
    end
    
    subgraph "Segmentation Models"
        PyanNet["PyanNet"]
        SimpleSeq["SimpleSegmentationModel"]
    end
    
    subgraph "Embedding Models"
        WeSpeaker["WeSpeaker"]
        SSeRiouSS["SSeRiouSS"]
    end
    
    VAD --> PyanNet
    VAD --> SimpleSeq
    SD --> PyanNet
    SD --> SimpleSeq
    OSD --> PyanNet
    OSD --> SimpleSeq
    
    SE --> WeSpeaker
    SE --> SSeRiouSS
```

**Task-model compatibility matrix**

Sources: [tutorials/training_a_model.ipynb](), [tutorials/add_your_own_model.ipynb]()

## Training Process

Training uses PyTorch Lightning's `Trainer` class:

```python
import pytorch_lightning as pl

trainer = pl.Trainer(
    devices=1,              # number of GPUs/CPUs
    max_epochs=10,          # number of training epochs
    default_root_dir='.'    # directory for checkpoints and logs
)

trainer.fit(model)
```

### Training Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Trainer as pl.Trainer
    participant Model as Model (LightningModule)
    participant Task as Task
    
    User->>Task: VoiceActivityDetection(protocol, ...)
    User->>Model: PyanNet(task=task)
    User->>Trainer: pl.Trainer(max_epochs=10)
    User->>Trainer: trainer.fit(model)
    
    Trainer->>Model: setup(stage='fit')
    Model->>Task: setup()
    Task-->>Model: specifications
    Model->>Model: build()
    
    loop Each Epoch
        loop Each Batch
            Trainer->>Task: train__iter__()
            Task-->>Trainer: batch (X, y)
            Trainer->>Model: training_step(batch)
            Model-->>Trainer: loss
        end
        
        Trainer->>Task: val__getitem__(idx)
        Task-->>Trainer: validation batch
        Trainer->>Model: validation_step(batch)
        Model-->>Trainer: metrics
    end
    
    Trainer->>User: Save checkpoint
```

**Sequence of method calls during training**

Sources: [tutorials/training_a_model.ipynb:226-321](), [tutorials/voice_activity_detection.ipynb]()

### Checkpoints and Logging

During training, PyTorch Lightning automatically:
- Saves model checkpoints to `default_root_dir/lightning_logs/version_N/checkpoints/`
- Logs metrics to TensorBoard
- Tracks best model based on validation metrics

Checkpoint files (`.ckpt`) contain:
- Model architecture and weights
- Hyperparameters
- Optimizer state
- Training epoch information

Sources: [tutorials/training_a_model.ipynb](), [notebook/sharing.ipynb:1-80]()

## Fine-tuning Pretrained Models

Fine-tuning adapts a pretrained model to a specific domain or task variant. The process is nearly identical to training from scratch, but you start with pretrained weights.

### Loading a Pretrained Model

```python
from pyannote.audio import Model

# Load pretrained model
pretrained_model = Model.from_pretrained(
    "pyannote/segmentation",  # Hugging Face model ID
    use_auth_token=True       # if model is gated
)

# Replace the task
from pyannote.audio.tasks import VoiceActivityDetection
task = VoiceActivityDetection(protocol, duration=2.0)
pretrained_model.task = task

# Rebuild the output layer for new task specifications
pretrained_model.setup()

# Fine-tune
trainer = pl.Trainer(max_epochs=5)
trainer.fit(pretrained_model)
```

### When to Fine-tune

Fine-tuning is appropriate when:
- You have a small amount of domain-specific data
- The pretrained model addresses a similar task
- You want to adapt to specific acoustic conditions (different languages, recording environments, etc.)

Sources: [tutorials/training_a_model.ipynb:323-470](), [tutorials/adapting_pretrained_pipeline.ipynb]()

## Transfer Learning

Transfer learning involves taking a model trained on one task and adapting it to a different (but related) task.

### Transfer Learning Example

The following example shows transfer from speaker segmentation to overlapped speech detection:

```mermaid
graph LR
    subgraph "Source Task"
        SD["SpeakerDiarization task"]
        SDModel["Model trained on<br/>speaker segmentation"]
    end
    
    subgraph "Target Task"
        OSD["OverlappedSpeechDetection task"]
        OSDModel["Model fine-tuned for<br/>overlap detection"]
    end
    
    SD --> SDModel
    SDModel -->|"Freeze early layers"| OSDModel
    OSD --> OSDModel
    
    style SDModel fill:#f9f9f9
    style OSDModel fill:#f9f9f9
```

**Transfer learning reuses learned features from a source task**

### Implementation

```python
# Load model pretrained on speaker segmentation
model = Model.from_pretrained("pyannote/segmentation")

# Define target task (overlapped speech detection)
from pyannote.audio.tasks import OverlappedSpeechDetection
osd_task = OverlappedSpeechDetection(protocol, duration=2.0)

# Replace task and rebuild output layer
model.task = osd_task
model.setup()

# Optionally freeze early layers
for param in model.sincnet.parameters():
    param.requires_grad = False

# Train on target task
trainer = pl.Trainer(max_epochs=10)
trainer.fit(model)
```

The key insight is that early layers (like the `sincnet` feature extractor) learn general audio representations that transfer well across tasks.

Sources: [tutorials/training_a_model.ipynb:472-735](), [tutorials/overlapped_speech_detection.ipynb]()

## Custom Models

To implement a custom model architecture, subclass `pyannote.audio.Model`:

### Model Class Structure

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +sample_rate: int
        +num_channels: int
        +task: Task
        +specifications: Specifications
        +__init__(sample_rate, num_channels, task)
        +build()
        +forward(waveforms)
        +num_frames(num_samples)
        +receptive_field_size(num_frames)
        +receptive_field()
    }
    
    class LightningModule {
        <<pytorch_lightning>>
        +training_step(batch, batch_idx)
        +validation_step(batch, batch_idx)
        +configure_optimizers()
    }
    
    class MyCustomModel {
        +__init__(sample_rate, num_channels, task, ...)
        +build()
        +forward(waveforms)
        +num_frames(num_samples)
        +receptive_field_size(num_frames)
        +receptive_field()
    }
    
    LightningModule <|-- Model
    Model <|-- MyCustomModel
```

**Custom model class hierarchy**

### Required Methods

Your custom model must implement:

1. **`__init__(sample_rate, num_channels, task, ...)`**: Initialize layers that don't depend on task specifications. Save hyperparameters with `self.save_hyperparameters()`.

2. **`build()`**: Initialize layers that depend on task specifications (e.g., output layer size based on number of classes). Called automatically after `model.setup()`.

3. **`forward(waveforms)`**: Define the forward pass. Input is a tensor of shape `(batch_size, num_channels, num_samples)`. Output shape depends on task resolution:
   - `Resolution.FRAME`: `(batch_size, num_frames, num_classes)`
   - `Resolution.CHUNK`: `(batch_size, num_classes)`

4. **`num_frames(num_samples)`**: Compute number of output frames for a given number of input samples.

5. **`receptive_field_size(num_frames)`**: Compute receptive field size in samples for a given number of frames.

6. **`receptive_field()`**: Return a `SlidingWindow` describing the receptive field.

### Example Implementation

```python
from pyannote.audio import Model
import torch.nn as nn

class MyCustomModel(Model):
    def __init__(
        self,
        sample_rate: int = 16000,
        num_channels: int = 1,
        task: Optional[Task] = None,
        hidden_size: int = 128
    ):
        super().__init__(sample_rate=sample_rate,
                        num_channels=num_channels,
                        task=task)
        self.save_hyperparameters("hidden_size")
        
        # Task-independent layers
        self.feature_extractor = nn.Conv1d(num_channels, 64, 251, stride=10)
        self.encoder = nn.LSTM(64, hidden_size, num_layers=2, 
                               bidirectional=True, batch_first=True)
    
    def build(self):
        # Task-dependent layers
        lstm_output_size = self.hparams.hidden_size * 2  # bidirectional
        num_classes = len(self.specifications.classes)
        self.classifier = nn.Linear(lstm_output_size, num_classes)
        self.activation = nn.Sigmoid()
    
    def forward(self, waveforms):
        # waveforms: (batch, channels, samples)
        features = self.feature_extractor(waveforms)
        # features: (batch, 64, frames)
        
        features = features.transpose(1, 2)  # (batch, frames, 64)
        encoded, _ = self.encoder(features)  # (batch, frames, hidden*2)
        logits = self.classifier(encoded)     # (batch, frames, classes)
        return self.activation(logits)
    
    def num_frames(self, num_samples: int) -> int:
        # Based on Conv1d: kernel=251, stride=10
        return (num_samples - 251) // 10 + 1
    
    def receptive_field_size(self, num_frames: int = 1) -> int:
        return 251 + (num_frames - 1) * 10
    
    def receptive_field(self):
        from pyannote.core import SlidingWindow
        return SlidingWindow(
            start=0.0,
            duration=251 / self.sample_rate,
            step=10 / self.sample_rate
        )
```

Sources: [tutorials/add_your_own_model.ipynb:18-308]()

### Hyperparameter Management

Use `self.save_hyperparameters()` to automatically save model configuration:

```python
def __init__(self, sample_rate, num_channels, task, 
             param1=32, param2=64):
    super().__init__(sample_rate=sample_rate, 
                    num_channels=num_channels, task=task)
    
    # Save custom hyperparameters
    self.save_hyperparameters("param1", "param2")
    
    # Access via self.hparams.param1, self.hparams.param2
```

Saved hyperparameters are automatically stored in checkpoints and can be accessed when loading the model.

Sources: [tutorials/add_your_own_model.ipynb:18-85]()

## Custom Tasks

To implement a custom task, subclass `pyannote.audio.core.task.Task`:

### Task Class Structure

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +protocol: Protocol
        +prepared_data: Dict
        +specifications: Specifications
        +__init__(protocol, duration, batch_size, ...)
        +prepare_data()
        +setup(stage)
        +train__iter__()
        +train__len__()
        +val__getitem__(idx)
        +val__len__()
        +default_metric()
    }
    
    class LightningDataModule {
        <<pytorch_lightning>>
        +prepare_data()
        +setup(stage)
        +train_dataloader()
        +val_dataloader()
    }
    
    class MyCustomTask {
        +prepare_data()
        +post_prepare_data(prepared_data)
        +prepare_validation(prepared_data)
        +setup(stage)
        +train__iter__()
        +train__len__()
        +val__getitem__(idx)
        +val__len__()
        +default_metric()
    }
    
    LightningDataModule <|-- Task
    Task <|-- MyCustomTask
```

**Custom task class hierarchy**

### Required Methods

Your custom task must implement:

1. **`prepare_data()`**: Load and prepare metadata from the protocol. Store results in `self.prepared_data`. Call `super().prepare_data()` first, then implement `post_prepare_data()` for task-specific preparation.

2. **`setup(stage)`**: Define task specifications. Call `super().setup(stage)` and set `self.specifications`.

3. **`train__iter__()`**: Generator that yields training samples infinitely. Each yielded dict must have keys `'X'` (audio tensor) and `'y'` (target).

4. **`train__len__()`**: Return number of training samples per epoch.

5. **`val__getitem__(idx)`**: Return validation sample at index `idx` as a dict with keys `'X'` and `'y'`.

6. **`val__len__()`**: Return total number of validation samples.

7. **`default_metric()`**: Return the default metric for evaluation (e.g., `BinaryAUROC`, `MultilabelAUROC`).

### Example Implementation

```python
from pyannote.audio.core.task import Task, Problem, Resolution, Specifications
from pyannote.audio.utils.random import create_rng_for_worker
from pyannote.core import Segment
import numpy as np

class SoundEventDetection(Task):
    def post_prepare_data(self, prepared_data):
        # Load training metadata
        prepared_data["train_metadata"] = []
        for training_file in self.protocol.train():
            prepared_data["train_metadata"].append({
                "audio": training_file["audio"],
                "duration": training_file["torchaudio.info"].num_frames 
                          / training_file["torchaudio.info"].sample_rate,
                "annotation": training_file["annotation"],
            })
        
        # Gather list of classes
        classes = set()
        for f in prepared_data["train_metadata"]:
            classes.update(f["annotation"].labels())
        prepared_data["classes"] = sorted(classes)
    
    def setup(self, stage=None):
        super().setup(stage)
        self.specifications = Specifications(
            problem=Problem.MULTI_LABEL_CLASSIFICATION,
            resolution=Resolution.CHUNK,
            duration=self.duration,
            classes=self.prepared_data["classes"]
        )
    
    def train__iter__(self):
        rng = create_rng_for_worker(self.model)
        classes = self.specifications.classes
        num_classes = len(classes)
        
        while True:
            # Select random training file
            file, *_ = rng.choices(self.prepared_data["train_metadata"], k=1)
            
            # Select random chunk
            start = rng.uniform(0, file["duration"] - self.duration)
            chunk = Segment(start, start + self.duration)
            
            # Load audio
            X = self.model.audio.crop(file["audio"], chunk, 
                                     fixed=self.duration)
            
            # Prepare target
            y = np.zeros((num_classes,))
            active = file["annotation"].crop(chunk).labels()
            for label in active:
                y[classes.index(label)] = 1
            
            yield {'X': X, 'y': y}
    
    def train__len__(self):
        duration = sum(f["duration"] 
                      for f in self.prepared_data["train_metadata"])
        return max(self.batch_size, int(duration / self.duration))
```

Sources: [tutorials/add_your_own_task.ipynb:51-308]()

### Data Loading Pattern

```mermaid
sequenceDiagram
    participant Trainer as pl.Trainer
    participant Task as CustomTask
    participant RNG as Worker RNG
    participant Audio as Audio I/O
    
    Trainer->>Task: train__len__()
    Task-->>Trainer: num_samples_per_epoch
    
    loop Each Training Step
        Trainer->>Task: train__iter__()
        Task->>RNG: Select random file/chunk
        RNG-->>Task: (file, chunk)
        Task->>Audio: crop(file, chunk)
        Audio-->>Task: waveform tensor
        Task->>Task: Prepare target
        Task-->>Trainer: {'X': waveform, 'y': target}
    end
```

**Data loading sequence for custom tasks**

Each worker in the data loader runs `train__iter__()` independently, using a worker-specific RNG created by `create_rng_for_worker()` to ensure different workers don't generate identical samples.

Sources: [tutorials/add_your_own_task.ipynb:173-250]()

## Training Best Practices

### Chunk Duration Selection

The `duration` parameter controls the length of audio chunks during training:
- **Shorter chunks** (1-2s): Faster training, more samples per epoch, but less temporal context
- **Longer chunks** (5-10s): More context for the model, but slower training and fewer samples

Typical values:
- Voice activity detection: 2-5 seconds
- Speaker diarization: 5-10 seconds
- Speaker embedding: 2-3 seconds

### Batch Size and Memory

GPU memory usage is proportional to `batch_size * duration * sample_rate`. If you encounter out-of-memory errors:
- Reduce `batch_size`
- Reduce `duration`
- Use gradient accumulation: `trainer = pl.Trainer(accumulate_grad_batches=4)`

### Number of Epochs

Training typically requires:
- **From scratch**: 50-100 epochs for small datasets, 10-50 for large datasets
- **Fine-tuning**: 5-20 epochs
- **Transfer learning**: 10-30 epochs

Use early stopping to prevent overfitting:

```python
from pytorch_lightning.callbacks import EarlyStopping

early_stop = EarlyStopping(
    monitor='val_loss',
    patience=5,
    mode='min'
)

trainer = pl.Trainer(callbacks=[early_stop])
```

Sources: [tutorials/training_a_model.ipynb](), [tutorials/voice_activity_detection.ipynb]()

### Validation Monitoring

PyTorch Lightning automatically logs validation metrics. Monitor:
- **Loss**: Should decrease over time
- **Task-specific metrics**: AUROC for segmentation, DER for diarization, EER for embedding

Access metrics in TensorBoard:
```bash
tensorboard --logdir=lightning_logs/
```

Sources: [tutorials/training_a_model.ipynb](), [tutorials/voice_activity_detection.ipynb]()

## Troubleshooting

### Common Issues

**Issue**: Model trains but validation metrics don't improve
- **Solution**: Check that `val__getitem__()` and `val__len__()` are correctly implemented
- **Solution**: Verify validation set is representative of the task

**Issue**: Training is very slow
- **Solution**: Increase `num_workers` (number of parallel data loading workers)
- **Solution**: Reduce `duration` or `batch_size`
- **Solution**: Enable mixed precision training: `trainer = pl.Trainer(precision=16)`

**Issue**: Out of memory errors
- **Solution**: Reduce `batch_size` or `duration`
- **Solution**: Use gradient accumulation
- **Solution**: Use a smaller model architecture

**Issue**: Model outputs NaN or Inf
- **Solution**: Reduce learning rate
- **Solution**: Add gradient clipping: `trainer = pl.Trainer(gradient_clip_val=5.0)`
- **Solution**: Check for invalid values in input data

Sources: [tutorials/training_a_model.ipynb](), [tutorials/voice_activity_detection.ipynb]()

---

**Key Files Referenced:**
- [tutorials/training_a_model.ipynb]() - Main training tutorial
- [tutorials/voice_activity_detection.ipynb]() - VAD training example
- [tutorials/add_your_own_task.ipynb]() - Custom task implementation
- [tutorials/add_your_own_model.ipynb]() - Custom model implementation
- [tutorials/overlapped_speech_detection.ipynb]() - Transfer learning example
- [notebook/sharing.ipynb]() - Model checkpointing example

---

# Page: Creating Custom Tasks and Models

# Creating Custom Tasks and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/adapting_pretrained_pipeline.ipynb](tutorials/adapting_pretrained_pipeline.ipynb)
- [tutorials/add_your_own_model.ipynb](tutorials/add_your_own_model.ipynb)
- [tutorials/add_your_own_task.ipynb](tutorials/add_your_own_task.ipynb)
- [tutorials/applying_a_model.ipynb](tutorials/applying_a_model.ipynb)
- [tutorials/applying_a_pipeline.ipynb](tutorials/applying_a_pipeline.ipynb)
- [tutorials/assets/download-model.png](tutorials/assets/download-model.png)
- [tutorials/intro.ipynb](tutorials/intro.ipynb)
- [tutorials/overlapped_speech_detection.ipynb](tutorials/overlapped_speech_detection.ipynb)
- [tutorials/training_a_model.ipynb](tutorials/training_a_model.ipynb)
- [tutorials/voice_activity_detection.ipynb](tutorials/voice_activity_detection.ipynb)

</details>



## Overview

This page explains how to extend `pyannote.audio` by implementing custom tasks and models. A **Task** defines a machine learning problem (what to predict) and how to prepare training data, while a **Model** defines the neural network architecture (how to predict). Together, they enable training on new audio analysis problems.

For information about training models with existing tasks, see page [10.2](#10.2). For applying pretrained models, see page [10.1](#10.1).

## Understanding Tasks and Models

### The Task-Model Relationship

```mermaid
graph TB
    subgraph "Task Definition"
        Problem["Problem Specification<br/>(Problem, Resolution, Classes)"]
        Data["Data Preparation<br/>(Protocol, Metadata)"]
        Samples["Training Sample Generation<br/>(train__iter__, train__len__)"]
    end
    
    subgraph "Model Definition"
        Architecture["Neural Architecture<br/>(Layers, Forward Pass)"]
        Receptive["Receptive Field<br/>(Input-Output Mapping)"]
        Build["Task-Specific Layers<br/>(build method)"]
    end
    
    subgraph "Integration"
        Specs["Specifications"]
        Training["PyTorch Lightning Trainer"]
    end
    
    Problem --> Specs
    Data --> Samples
    Samples --> Training
    Architecture --> Build
    Receptive --> Build
    Specs --> Build
    Build --> Training
```

Sources: [tutorials/add_your_own_task.ipynb:1-330](), [tutorials/add_your_own_model.ipynb:1-180]()

### Core Concepts

| Component | Purpose | Defined By |
|-----------|---------|------------|
| `Task` | Specifies ML problem and generates training data | Problem type, resolution, data protocol |
| `Model` | Neural network architecture | Layers, forward pass, receptive field |
| `Specifications` | Contract between Task and Model | Problem, resolution, duration, classes |
| `Protocol` | Data access interface | pyannote.database protocol |

Sources: [pyannote/audio/core/task.py:1-100](), [pyannote/audio/core/model.py:1-100]()

## Creating a Custom Task

### Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> __init__
    __init__ --> prepare_data
    prepare_data --> post_prepare_data
    post_prepare_data --> setup
    setup --> train__iter__
    setup --> train__len__
    setup --> val__getitem__
    setup --> val__len__
    
    note right of prepare_data
        Load protocol metadata
        Prepare dataset information
    end note
    
    note right of setup
        Create Specifications
        Assign prepared data
    end note
    
    note right of train__iter__
        Generate training samples
        Runs indefinitely
    end note
```

Sources: [tutorials/add_your_own_task.ipynb:50-200](), [pyannote/audio/core/task.py:200-400]()

### Required Task Methods

A custom task must subclass `pyannote.audio.core.task.Task` and implement:

#### 1. Initialization and Setup

```python
from pyannote.audio.core.task import Task, Problem, Resolution, Specifications

class CustomTask(Task):
    def __init__(self, protocol: Protocol, duration: float = 5.0, ...):
        super().__init__(protocol, duration=duration, ...)
```

**Key Parameters:**
- `protocol`: pyannote.database protocol for data access
- `duration`: chunk duration in seconds
- `batch_size`: training batch size
- `num_workers`: data loader workers

Sources: [tutorials/add_your_own_task.ipynb:85-110]()

#### 2. Data Preparation

```python
def prepare_data(self):
    # Load and cache dataset metadata
    super().prepare_data()

def post_prepare_data(self, prepared_data: Dict):
    # Task-specific data preparation
    # Gather classes, compute statistics, etc.
    prepared_data["classes"] = sorted(classes)
    prepared_data["train_metadata"] = [...]
```

**Purpose:** Load file metadata, extract labels, compute dataset statistics before training begins.

Sources: [tutorials/add_your_own_task.ipynb:115-145]()

#### 3. Specifications

```python
def setup(self, stage: Optional[str] = None):
    super().setup(stage)
    
    self.specifications = Specifications(
        problem=Problem.MULTI_LABEL_CLASSIFICATION,
        resolution=Resolution.CHUNK,
        duration=self.duration,
        classes=self.prepared_data["classes"]
    )
```

**Problem Types:**
- `Problem.BINARY_CLASSIFICATION`: Binary classification
- `Problem.MONO_LABEL_CLASSIFICATION`: Multi-class (one label)
- `Problem.MULTI_LABEL_CLASSIFICATION`: Multi-label (multiple labels)
- `Problem.REGRESSION`: Regression
- `Problem.REPRESENTATION`: Embedding learning

**Resolution Types:**
- `Resolution.CHUNK`: One prediction per chunk
- `Resolution.FRAME`: Frame-by-frame predictions

Sources: [tutorials/add_your_own_task.ipynb:150-170](), [pyannote/audio/core/task.py:100-150]()

#### 4. Training Data Generation

```python
def train__iter__(self):
    rng = create_rng_for_worker(self.model)
    
    while True:
        # Select random file
        file = rng.choice(self.prepared_data["train_metadata"])
        
        # Select random chunk
        start_time = rng.uniform(0, file["duration"] - self.duration)
        chunk = Segment(start_time, start_time + self.duration)
        
        # Load audio
        X = self.model.audio.crop(file["audio"], chunk, fixed=self.duration)
        
        # Extract labels
        y = # ... extract labels for this chunk
        
        yield {"X": X, "y": y}

def train__len__(self):
    # Define epoch length
    train_duration = sum(f["duration"] for f in self.prepared_data["train_metadata"])
    return max(self.batch_size, ceil(train_duration / self.duration))
```

**Key Points:**
- `train__iter__()` generates samples indefinitely
- `train__len__()` defines epoch size
- Use `create_rng_for_worker()` for reproducible randomness per worker
- Yield dict with keys `"X"` (input) and `"y"` (target)

Sources: [tutorials/add_your_own_task.ipynb:175-230]()

#### 5. Validation Data Access

```python
def val__getitem__(self, sample_idx: int):
    # Deterministic validation sample access
    # Find file and chunk corresponding to sample_idx
    X = # ... load audio
    y = # ... load labels
    return {"X": X, "y": y}

def val__len__(self):
    # Total number of validation samples
    return total_validation_samples
```

Sources: [tutorials/add_your_own_task.ipynb:235-260]()

### Complete Task Example

The tutorial demonstrates a `SoundEventDetection` task for multi-label classification:

**Task Structure:**
1. Multi-label classification problem (multiple sound events per chunk)
2. Chunk-level resolution (one prediction per audio chunk)
3. 5-second chunks with 128 batch size
4. 10 sound event classes

**Key Implementation Details:**
- Loads annotation metadata in `post_prepare_data()`
- Randomly samples chunks in `train__iter__()`
- Converts annotations to binary label vectors
- Uses worker-specific RNG for reproducibility

Sources: [tutorials/add_your_own_task.ipynb:85-270]()

## Creating a Custom Model

### Model Architecture Requirements

```mermaid
graph LR
    subgraph "Model Components"
        Input["Audio Input<br/>(num_samples)"]
        Features["Feature Extraction<br/>(MFCC, SincNet, etc)"]
        Encoder["Encoder Layers<br/>(LSTM, Transformer, etc)"]
        TaskLayers["Task-Specific Layers<br/>(Created in build)"]
        Output["Output<br/>(num_frames x classes)"]
    end
    
    Input --> Features
    Features --> Encoder
    Encoder --> TaskLayers
    TaskLayers --> Output
    
    note["Receptive Field Computation:<br/>num_frames = f(num_samples)<br/>receptive_field_size = g(num_frames)"]
```

Sources: [tutorials/add_your_own_model.ipynb:18-100]()

### Required Model Methods

A custom model must subclass `pyannote.audio.Model` and implement:

#### 1. Initialization

```python
from pyannote.audio import Model
from pyannote.audio.core.task import Task

class CustomModel(Model):
    def __init__(
        self,
        sample_rate: int = 16000,
        num_channels: int = 1,
        task: Optional[Task] = None,
        custom_param: int = 32,
    ):
        super().__init__(
            sample_rate=sample_rate,
            num_channels=num_channels,
            task=task
        )
        
        # Save hyperparameters
        self.save_hyperparameters("custom_param")
        
        # Define task-independent layers
        self.feature_extraction = ...
        self.encoder = ...
```

**Required Parameters:**
- `sample_rate`: Audio sample rate (default: 16000)
- `num_channels`: Number of audio channels (default: 1)
- `task`: Task providing specifications (can be None initially)

Sources: [tutorials/add_your_own_model.ipynb:18-50]()

#### 2. Receptive Field Computation

```python
def num_frames(self, num_samples: int) -> int:
    # Compute number of output frames for given input samples
    hop_length = self.feature_extraction.hop_length
    n_fft = self.feature_extraction.n_fft
    center = self.feature_extraction.center
    
    if center:
        return 1 + num_samples // hop_length
    else:
        return 1 + (num_samples - n_fft) // hop_length

def receptive_field_size(self, num_frames: int = 1) -> int:
    # Compute input samples needed for num_frames outputs
    hop_length = self.feature_extraction.hop_length
    n_fft = self.feature_extraction.n_fft
    center = self.feature_extraction.center
    
    if center:
        return (num_frames - 1) * hop_length
    else:
        return (num_frames - 1) * hop_length + n_fft

def receptive_field(self) -> SlidingWindow:
    # Sliding window describing receptive field
    duration = self.feature_extraction.win_length / self.hparams.sample_rate
    step = self.feature_extraction.hop_length / self.hparams.sample_rate
    return SlidingWindow(start=0.0, duration=duration, step=step)
```

**Purpose:** Define the relationship between input audio samples and output frames. Critical for inference and chunk processing.

Sources: [tutorials/add_your_own_model.ipynb:52-75]()

#### 3. Task-Specific Build

```python
def build(self):
    # Called after task specifications are available
    # Add layers that depend on task specifications
    
    if self.specifications.resolution == Resolution.FRAME:
        # Frame-level output
        out_features = self.encoder.output_size
    else:
        # Chunk-level output (add pooling)
        self.pooling = StatsPooling()
        out_features = self.pooling.output_size
    
    # Final classifier based on task
    self.classifier = nn.Linear(
        out_features,
        len(self.specifications.classes)
    )
```

**Purpose:** Create layers that depend on task specifications (number of classes, resolution type, etc.). Called automatically after task is assigned.

Sources: [tutorials/add_your_own_model.ipynb:77-90]()

#### 4. Forward Pass

```python
def forward(self, waveforms: torch.Tensor) -> torch.Tensor:
    # waveforms: (batch, channel, samples)
    
    # Feature extraction
    features = self.feature_extraction(waveforms)
    # (batch, frames, features)
    
    # Encoding
    encoded = self.encoder(features)
    # (batch, frames, encoded_dim)
    
    # Task-specific processing
    if hasattr(self, "pooling"):
        encoded = self.pooling(encoded)
    
    # Classification
    output = self.classifier(encoded)
    # (batch, frames, classes) or (batch, classes)
    
    return output
```

Sources: [tutorials/add_your_own_model.ipynb:92-110]()

### Model Example Architecture

The tutorial provides a simple model with:
1. MFCC feature extraction
2. Two linear layers for encoding
3. Task-specific classifier (built in `build()`)

**Architecture Flow:**
```
Audio Input → MFCC → Linear(n_mfcc → 32) → Linear(32 → 16) → Classifier(16 → classes)
```

Sources: [tutorials/add_your_own_model.ipynb:18-110]()

## Integration and Training

### Connecting Task and Model

```mermaid
sequenceDiagram
    participant User
    participant Task
    participant Model
    participant Trainer
    
    User->>Task: task = CustomTask(protocol, duration=5.0)
    User->>Model: model = CustomModel(task=task)
    Model->>Task: Access task.specifications
    Task->>Model: Return specifications
    Model->>Model: Call build() with specifications
    User->>Trainer: trainer = pl.Trainer()
    User->>Trainer: trainer.fit(model)
    Trainer->>Task: Request training batches
    Task->>Trainer: Yield {"X": audio, "y": labels}
    Trainer->>Model: Forward pass
    Model->>Trainer: Predictions
    Trainer->>Model: Compute loss
```

Sources: [tutorials/training_a_model.ipynb:100-250]()

### Training Workflow

**Step 1: Create Task**
```python
from pyannote.audio.tasks import VoiceActivityDetection
from pyannote.database import registry

protocol = registry.get_protocol("AMI.SpeakerDiarization.mini")
task = VoiceActivityDetection(protocol, duration=2.0, batch_size=128)
```

**Step 2: Create Model**
```python
from pyannote.audio.models.segmentation import PyanNet

model = PyanNet(task=task, sincnet={"stride": 10})
```

**Step 3: Train with PyTorch Lightning**
```python
import pytorch_lightning as pl

trainer = pl.Trainer(devices=1, max_epochs=20)
trainer.fit(model)
```

Sources: [tutorials/training_a_model.ipynb:150-250]()

### Task-Provided Training Methods

The base `Task` class provides default implementations:

| Method | Purpose | Can Override |
|--------|---------|--------------|
| `training_step()` | Compute loss for batch | Yes |
| `validation_step()` | Compute validation metrics | Yes |
| `default_metric()` | Default validation metric | Yes (should) |

**Default Loss Selection:**
- Binary classification: `nn.BCEWithLogitsLoss`
- Multi-class: `nn.CrossEntropyLoss`
- Multi-label: `nn.BCEWithLogitsLoss`
- Regression: `nn.MSELoss`

Sources: [pyannote/audio/core/task.py:500-700]()

## Advanced Topics

### Segmentation Task Mixin

For frame-level tasks (Resolution.FRAME), use the `SegmentationTaskMixin`:

```python
from pyannote.audio.tasks.segmentation.mixin import SegmentationTaskMixin

class MySegmentationTask(SegmentationTaskMixin, Task):
    # Provides useful methods for frame-level tasks
    # - Handling warm-up regions
    # - Computing frame-level metrics
    # - Inference utilities
```

The mixin provides:
- Warm-up region handling for edge effects
- Frame-level metric computation
- Inference-time utilities for sliding windows

Sources: [pyannote/audio/tasks/segmentation/mixins.py:1-200]()

### Custom Metrics

Define task-specific validation metrics:

```python
from torchmetrics import Metric

def default_metric(self):
    return CustomMetric(num_classes=len(self.specifications.classes))
```

Sources: [tutorials/add_your_own_task.ipynb:172-175]()

### Augmentation

Tasks support data augmentation:

```python
from pyannote.audio.augmentation import Augmentation

task = CustomTask(
    protocol,
    augmentation=Augmentation(
        reverb=0.3,
        noise=0.2,
    )
)
```

Sources: [pyannote/audio/core/task.py:150-200]()

## Best Practices

### Task Design

1. **Use `create_rng_for_worker()`** for randomness to avoid PyTorch data loader bug
2. **Cache metadata** in `prepare_data()` to avoid repeated file I/O
3. **Define clear specifications** in `setup()` method
4. **Validate data** in `post_prepare_data()` to catch errors early

### Model Design

1. **Separate task-independent and task-specific layers** (`__init__` vs `build`)
2. **Compute receptive field correctly** for proper inference
3. **Use `save_hyperparameters()`** for automatic checkpoint serialization
4. **Test with different resolutions** (FRAME vs CHUNK)

### Training

1. **Start with small datasets** to debug quickly
2. **Use validation metrics** to monitor training
3. **Log hyperparameters** for reproducibility
4. **Profile memory usage** for large batch sizes

Sources: [tutorials/add_your_own_task.ipynb:1-330](), [tutorials/add_your_own_model.ipynb:1-180]()

## Summary

Creating custom tasks and models in `pyannote.audio` involves:

1. **Task**: Subclass `Task`, implement data preparation and sample generation
2. **Model**: Subclass `Model`, implement architecture and receptive field computation  
3. **Integration**: Connect via `Specifications`, train with PyTorch Lightning

The framework provides:
- Automatic loss selection based on problem type
- Default training/validation loops
- Metric computation and logging
- Checkpoint management
- Distributed training support

For complete examples, see the provided tutorial notebooks.

Sources: [tutorials/add_your_own_task.ipynb:1-330](), [tutorials/add_your_own_model.ipynb:1-180](), [tutorials/training_a_model.ipynb:1-400]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [setup.py](setup.py)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)

</details>



## Purpose and Scope

This page provides an overview of the development infrastructure for pyannote-audio contributors. It covers the package build system, testing framework, code quality tools, and general development workflow. For detailed information on specific topics, see:
- [Environment Setup](#11.1) for dependency installation and development environment configuration
- [Testing](#11.2) for test execution and continuous integration details
- [Code Quality and Pre-commit Hooks](#11.3) for code formatting and linting configuration

This page is intended for developers who want to contribute to pyannote-audio or understand how the codebase is maintained.

---

## Development Workflow Overview

The pyannote-audio development process follows a structured workflow that ensures code quality, consistency, and reproducibility. The workflow integrates several automated tools that run at different stages of development.

```mermaid
flowchart TD
    Developer["Developer<br/>Code Changes"]
    
    subgraph "Pre-Commit Stage"
        PreCommitHooks["pre-commit hooks<br/>.pre-commit-config.yaml"]
        Black["black<br/>Code formatting"]
        Isort["isort<br/>Import sorting"]
        Flake8["flake8<br/>Linting"]
        OtherHooks["Other checks<br/>trailing-whitespace<br/>check-yaml<br/>etc."]
    end
    
    subgraph "Commit & Push"
        GitCommit["git commit"]
        GitPush["git push"]
    end
    
    subgraph "CI/CD Pipeline"
        TestRunner["pytest<br/>Unit & Integration Tests"]
        NotebookTest["papermill<br/>Notebook Execution"]
        BuildCheck["setup.py<br/>Package Build Validation"]
    end
    
    subgraph "Package Distribution"
        VersionGen["Version Generation<br/>version.txt → version.py"]
        SetupPy["setup.py<br/>Package Build"]
        Distribution["PyPI Distribution<br/>pip install pyannote.audio"]
    end
    
    Developer --> PreCommitHooks
    PreCommitHooks --> Black
    PreCommitHooks --> Isort
    PreCommitHooks --> Flake8
    PreCommitHooks --> OtherHooks
    
    Black --> GitCommit
    Isort --> GitCommit
    Flake8 --> GitCommit
    OtherHooks --> GitCommit
    
    GitCommit --> GitPush
    GitPush --> TestRunner
    GitPush --> NotebookTest
    GitPush --> BuildCheck
    
    TestRunner --> VersionGen
    NotebookTest --> VersionGen
    BuildCheck --> VersionGen
    
    VersionGen --> SetupPy
    SetupPy --> Distribution
```

**Development Workflow**

Sources: [.pre-commit-config.yaml:1-41](), [tests/test_run_notebooks.py:1-17](), [setup.py:1-65]()

---

## Package Build System

The pyannote-audio package uses a standard Python setuptools-based build system with custom versioning logic. The build process is defined in [setup.py:1-65]() and handles dependency management, version generation, and package metadata.

### Build Process Components

| Component | File | Purpose |
|-----------|------|---------|
| Package Configuration | `setup.py` | Defines package metadata, dependencies, and build process |
| Version Source | `version.txt` | Contains base version number |
| Generated Version | `pyannote/audio/version.py` | Auto-generated file with final version string |
| Dependencies | `requirements.txt` | Lists all package dependencies |
| Namespace | `pyannote` | Package uses namespace packages |

### Version Generation Mechanism

The build system generates version information dynamically based on the environment and build context:

```mermaid
flowchart LR
    VersionTxt["version.txt<br/>Base version"]
    BuildVersion["BUILD_VERSION<br/>Environment variable"]
    SHA["Git SHA<br/>Commit hash"]
    
    VersionLogic{{"Version Logic<br/>setup.py:30-33"}}
    
    GeneratedVersion["pyannote/audio/version.py<br/>__version__ string"]
    
    VersionTxt --> VersionLogic
    BuildVersion --> VersionLogic
    SHA --> VersionLogic
    
    VersionLogic -->|"If BUILD_VERSION set"| GeneratedVersion
    VersionLogic -->|"Else: base + SHA"| GeneratedVersion
    
    GeneratedVersion --> SetupTools["setuptools.setup<br/>Package building"]
```

**Version Generation Flow**

The version generation logic works as follows:

1. Read base version from [version.txt:1]()
2. Check for `BUILD_VERSION` environment variable [setup.py:30-31]()
3. If set, use `BUILD_VERSION` as the final version
4. Otherwise, append Git SHA (if available) to base version [setup.py:32-33]()
5. Write final version to [pyannote/audio/version.py:1]() [setup.py:38-39]()

This mechanism allows for reproducible builds in CI/CD while supporting local development builds with commit information.

Sources: [setup.py:21-39]()

### Package Metadata and Dependencies

The package configuration defines essential metadata and dependency requirements:

**Package Metadata** [setup.py:42-64]():
- **Name**: `pyannote.audio`
- **Namespace**: Uses `pyannote` namespace package [setup.py:44]()
- **License**: MIT License (see [LICENSE:1-22]())
- **Python Support**: Python 3.9, 3.10, 3.11 [setup.py:59-61]()
- **Classification**: Beta status, Science/Research audience [setup.py:55-62]()

**Dependency Management**:
- Runtime dependencies are read from [requirements.txt:1]() [setup.py:11-12]()
- Requires setuptools >= 38.3 for proper namespace package support [setup.py:14-18]()
- All dependencies installed via `install_requires` parameter [setup.py:47]()

Sources: [setup.py:42-64](), [LICENSE:1-22]()

---

## Testing Infrastructure

The testing infrastructure ensures code correctness and prevents regressions. Tests are executed using pytest with additional notebook validation using papermill.

### Test Types and Organization

```mermaid
flowchart TB
    TestSuite["Test Suite"]
    
    subgraph "Unit Tests"
        PytestTests["pytest tests<br/>tests/ directory"]
    end
    
    subgraph "Integration Tests"
        NotebookTests["Notebook Tests<br/>test_run_notebooks.py"]
        Papermill["papermill<br/>Notebook Execution Engine"]
    end
    
    subgraph "Test Discovery"
        GlobPattern["glob pattern<br/>**/notebook/**/*.ipynb"]
        NotebookFiles["Jupyter Notebooks<br/>.ipynb files"]
    end
    
    TestSuite --> PytestTests
    TestSuite --> NotebookTests
    
    NotebookTests --> GlobPattern
    GlobPattern --> NotebookFiles
    NotebookFiles --> Papermill
    
    Papermill --> ExecutionResult{{"Execution<br/>Success?"}}
    ExecutionResult -->|"Pass"| Success["Test Pass"]
    ExecutionResult -->|"Fail"| Failure["Exception with<br/>notebook name"]
```

**Testing Architecture**

### Notebook Testing

Notebooks are tested using papermill to ensure tutorial code remains functional. The test implementation in [tests/test_run_notebooks.py:1-17]() provides validation that all notebooks execute without errors:

**Test Function**: `test_can_run_notebooks` [tests/test_run_notebooks.py:6-16]()
- Searches for all notebooks matching pattern `**/notebook/**/*.ipynb` [tests/test_run_notebooks.py:8]()
- Executes each notebook using papermill [tests/test_run_notebooks.py:11-13]()
- Uses `/dev/null` as output to avoid creating test artifacts [tests/test_run_notebooks.py:12]()
- Wraps exceptions to identify which notebook failed [tests/test_run_notebooks.py:14-16]()

**Example Tested Notebook**: The [notebook/sharing.ipynb:1-80]() demonstrates training, saving, and loading models, which is validated by the test suite.

Sources: [tests/test_run_notebooks.py:1-17](), [notebook/sharing.ipynb:1-80]()

---

## Code Quality Standards

Code quality is enforced through automated tools configured in the pre-commit hook system. These tools run before each commit to ensure consistency.

### Pre-commit Hook Configuration

The pre-commit configuration defines a series of checks that run automatically:

**Code Formatting Tools** [.pre-commit-config.yaml:9-20]():
- **black** (v22.3.0): Automatic code formatting [.pre-commit-config.yaml:10-13]()
- **isort** (v5.12.0): Import statement sorting with black profile [.pre-commit-config.yaml:16-20]()

**Linting and Validation** [.pre-commit-config.yaml:23-40]():
- **flake8**: Python linting with specific ignores [.pre-commit-config.yaml:39-40]()
  - Ignored codes: `E203,E501,F811,E712,W503`
- **trailing-whitespace**: Removes trailing whitespace [.pre-commit-config.yaml:26]()
- **check-ast**: Validates Python syntax [.pre-commit-config.yaml:29]()
- **check-json**: Validates JSON files [.pre-commit-config.yaml:30]()
- **check-yaml**: Validates YAML files [.pre-commit-config.yaml:33]()
- **check-merge-conflict**: Detects merge conflict markers [.pre-commit-config.yaml:31]()
- **debug-statements**: Finds debug statements [.pre-commit-config.yaml:34]()
- **end-of-file-fixer**: Ensures files end with newline [.pre-commit-config.yaml:35]()

### Ignored Patterns

Development artifacts and generated files are excluded from version control via [.gitignore:1-92]():

**Generated Files**:
- `pyannote/audio/version.py`: Auto-generated version file [.gitignore:88]()
- `__pycache__/`, `*.pyc`: Python bytecode [.gitignore:2-4]()
- `*.egg-info/`, `dist/`, `build/`: Distribution artifacts [.gitignore:24-26]()

**Development Artifacts**:
- `.ipynb_checkpoints`: Jupyter notebook checkpoints [.gitignore:63]()
- `lightning_logs/`: PyTorch Lightning training logs [.gitignore:85]()
- `notebooks`, `experiments`: Local development directories [.gitignore:65-67]()

**IDE and Tool Files**:
- `.idea/`: PyCharm configuration [.gitignore:76]()
- `.vscode/`: Visual Studio Code configuration [.gitignore:83]()
- `.mypy_cache/`: Type checking cache [.gitignore:82]()

Sources: [.pre-commit-config.yaml:1-41](), [.gitignore:1-92]()

---

## Build and Distribution Process

The complete build and distribution process transforms source code into an installable package:

```mermaid
flowchart TD
    SourceCode["Source Code<br/>pyannote/audio/"]
    RequirementsTxt["requirements.txt<br/>Dependencies"]
    VersionTxt["version.txt<br/>Version number"]
    ReadmeMd["README.md<br/>Documentation"]
    
    SetupScript["setup.py"]
    
    VersionGen["Generate version.py<br/>setup.py:36-39"]
    ReadDeps["Read dependencies<br/>setup.py:11-12"]
    ReadReadme["Read README<br/>setup.py:8-9"]
    
    SetupConfig["Setup Configuration<br/>name, packages,<br/>install_requires, etc."]
    
    FindPackages["find_packages()<br/>setup.py:46"]
    
    BuildProcess["setuptools.setup<br/>setup.py:42-64"]
    
    DistFiles["Distribution Files<br/>sdist, wheel"]
    
    PyPI["PyPI<br/>Package Index"]
    
    SourceCode --> SetupScript
    RequirementsTxt --> ReadDeps
    VersionTxt --> VersionGen
    ReadmeMd --> ReadReadme
    
    ReadDeps --> SetupConfig
    VersionGen --> SetupConfig
    ReadReadme --> SetupConfig
    FindPackages --> SetupConfig
    
    SetupScript --> SetupConfig
    SetupConfig --> BuildProcess
    
    BuildProcess --> DistFiles
    DistFiles --> PyPI
```

**Build and Distribution Pipeline**

### Package Finding Strategy

The package uses `find_packages()` [setup.py:46]() to automatically discover all packages within the `pyannote` namespace. This ensures that all submodules are included in the distribution without manual enumeration.

### Namespace Package Support

pyannote-audio uses namespace packages [setup.py:44]() to allow multiple `pyannote.*` packages to coexist:
- `pyannote.audio` (this package)
- `pyannote.database` (data protocols - separate package)
- `pyannote.core` (data structures - separate package)
- `pyannote.metrics` (evaluation metrics - separate package)

This design allows modular installation where users can install only the components they need.

Sources: [setup.py:1-65]()

---

## Development Dependencies vs Runtime Dependencies

The development environment requires additional tools beyond the runtime dependencies:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Runtime** | Listed in `requirements.txt` | Required for package functionality |
| **Development** | pre-commit, black, isort, flake8 | Code quality and formatting |
| **Testing** | pytest, papermill | Test execution and validation |
| **Documentation** | Not specified in provided files | API documentation generation |
| **Build** | setuptools >= 38.3 | Package building and distribution |

The distinction between runtime and development dependencies allows users to install a minimal package while developers get the full toolkit needed for contributions.

Sources: [setup.py:11-18](), [.pre-commit-config.yaml:1-41](), [tests/test_run_notebooks.py:1-17]()

---

## Next Steps

For detailed information on specific development topics:

- **[Environment Setup](#11.1)**: Instructions for installing development dependencies and configuring your local environment
- **[Testing](#11.2)**: Comprehensive guide to running tests, including pytest and notebook validation
- **[Code Quality and Pre-commit Hooks](#11.3)**: Detailed configuration and usage of code quality tools

Contributors should also review:
- **[Training Workflow](#8.1)**: Understanding the model training process for testing changes to training infrastructure
- **[Pipeline Overview](#4.1)**: Core system architecture for understanding integration points
- **[Task Framework](#3.2)**: Task abstractions for testing new task implementations

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [setup.py](setup.py)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide for setting up a development environment to contribute to the pyannote-audio codebase. It covers prerequisite installations, dependency management, development tools configuration, and verification steps. For information about installing pyannote-audio as an end user (not for development), see [Installation and Setup](#2). For information about running tests after setup, see [Testing](#11.2). For information about code quality standards and pre-commit hooks, see [Code Quality and Pre-commit Hooks](#11.3).

---

## Prerequisites

### Python Version Requirements

The pyannote-audio package supports the following Python versions as defined in [setup.py:59-61]():

| Python Version | Support Status |
|----------------|----------------|
| 3.9 | Supported |
| 3.10 | Supported |
| 3.11 | Supported |

### System Dependencies

Before setting up the development environment, ensure you have:

- **Git**: For cloning the repository and version control
- **pip**: Python package installer (version ≥ 38.3 for setuptools)
- **setuptools**: Package development tool (version ≥ 38.3, verified in [setup.py:14-18]())

---

## Repository Setup

### Cloning the Repository

```bash
git clone https://github.com/pyannote/pyannote-audio
cd pyannote-audio
```

### Installing Dependencies

The package dependencies are managed through two key files:

1. **requirements.txt**: Contains runtime dependencies, read by [setup.py:11-12]()
2. **version.txt**: Contains the version string, read by [setup.py:24-25]()

Install the package in development mode (editable installation):

```bash
pip install -e .
```

This command:
- Installs all dependencies from `requirements.txt`
- Creates an editable installation allowing code changes to take effect immediately
- Generates the version file at `pyannote/audio/version.py` (as configured in [setup.py:36-39]())

**Sources:** [setup.py:1-64]()

---

## Development Tools Configuration

### Pre-commit Hook System

The repository uses pre-commit hooks to ensure code quality before commits. The configuration is defined in [.pre-commit-config.yaml:1-41]().

#### Development Workflow with Pre-commit Hooks

```mermaid
graph TB
    Developer["Developer Makes<br/>Code Changes"]
    GitAdd["git add<br/>(Stage Changes)"]
    GitCommit["git commit<br/>(Trigger Hooks)"]
    
    subgraph "Pre-commit Hook Pipeline"
        Black["black<br/>(Code Formatter)"]
        Isort["isort<br/>(Import Sorter)"]
        TrailingWS["trailing-whitespace<br/>(Whitespace Check)"]
        CheckAST["check-ast<br/>(Syntax Validation)"]
        CheckJSON["check-json<br/>(JSON Validation)"]
        CheckYAML["check-yaml<br/>(YAML Validation)"]
        Flake8["flake8<br/>(Linter)"]
        OtherChecks["Other Checks<br/>(merge conflicts, large files, etc.)"]
    end
    
    HookPass{All Hooks<br/>Pass?}
    CommitSuccess["Commit<br/>Successful"]
    FixIssues["Fix Issues<br/>& Re-stage"]
    
    Developer --> GitAdd
    GitAdd --> GitCommit
    GitCommit --> Black
    Black --> Isort
    Isort --> TrailingWS
    TrailingWS --> CheckAST
    CheckAST --> CheckJSON
    CheckJSON --> CheckYAML
    CheckYAML --> Flake8
    Flake8 --> OtherChecks
    OtherChecks --> HookPass
    
    HookPass -->|Yes| CommitSuccess
    HookPass -->|No| FixIssues
    FixIssues --> GitAdd
```

#### Installing Pre-commit Hooks

```bash
pip install pre-commit
pre-commit install
```

#### Pre-commit Hook Components

The following tools are configured in [.pre-commit-config.yaml:3-41]():

| Tool | Version | Purpose | Configuration |
|------|---------|---------|---------------|
| **black** | 22.3.0 | Code formatting | [.pre-commit-config.yaml:10-13]() |
| **isort** | 5.12.0 | Import sorting | [.pre-commit-config.yaml:16-20](), uses `--profile black` |
| **flake8** | N/A | Linting | [.pre-commit-config.yaml:39-40](), ignores: E203, E501, F811, E712, W503 |
| **pre-commit-hooks** | v2.2.3 | Multiple checks | [.pre-commit-config.yaml:23-38]() |

**Pre-commit-hooks** includes:
- `trailing-whitespace`: Removes trailing whitespace
- `check-added-large-files`: Prevents files > 1MB from being committed
- `check-ast`: Validates Python syntax
- `check-json`: Validates JSON files
- `check-merge-conflict`: Detects merge conflict markers
- `check-xml`: Validates XML files
- `check-yaml`: Validates YAML files
- `debug-statements`: Detects debug statements
- `end-of-file-fixer`: Ensures files end with newline
- `requirements-txt-fixer`: Sorts requirements.txt
- `mixed-line-ending`: Checks for consistent line endings

**Sources:** [.pre-commit-config.yaml:1-41]()

---

## Project Structure and Generated Files

### Directory Layout

```mermaid
graph TB
    Root["pyannote-audio/<br/>(Repository Root)"]
    
    subgraph "Source Code"
        PyannoteDir["pyannote/<br/>(Namespace Package)"]
        AudioDir["pyannote/audio/<br/>(Main Package)"]
        VersionPy["pyannote/audio/version.py<br/>(Generated)"]
    end
    
    subgraph "Configuration Files"
        SetupPy["setup.py<br/>(Package Definition)"]
        VersionTxt["version.txt<br/>(Version Source)"]
        ReqTxt["requirements.txt<br/>(Dependencies)"]
        PreCommitYaml[".pre-commit-config.yaml<br/>(Hook Config)"]
        GitIgnore[".gitignore<br/>(Ignore Patterns)"]
    end
    
    subgraph "Testing"
        TestsDir["tests/<br/>(Test Suite)"]
        TestNotebooks["tests/test_run_notebooks.py<br/>(Notebook Tests)"]
    end
    
    subgraph "Documentation"
        NotebookDir["notebook/<br/>(Tutorial Notebooks)"]
        ReadmeMd["README.md<br/>(Package Description)"]
    end
    
    subgraph "Build Artifacts (Ignored)"
        BuildDir["build/<br/>(.gitignore)"]
        DistDir["dist/<br/>(.gitignore)"]
        EggInfo["*.egg-info/<br/>(.gitignore)"]
        LightningLogs["**/lightning_logs/**<br/>(.gitignore)"]
        Pycache["__pycache__/<br/>(.gitignore)"]
    end
    
    Root --> PyannoteDir
    Root --> SetupPy
    Root --> VersionTxt
    Root --> ReqTxt
    Root --> PreCommitYaml
    Root --> GitIgnore
    Root --> TestsDir
    Root --> NotebookDir
    Root --> ReadmeMd
    
    PyannoteDir --> AudioDir
    AudioDir --> VersionPy
    
    TestsDir --> TestNotebooks
    
    Root -.->|generates| BuildDir
    Root -.->|generates| DistDir
    Root -.->|generates| EggInfo
    Root -.->|generates| LightningLogs
    Root -.->|generates| Pycache
    
    SetupPy -.->|reads| VersionTxt
    SetupPy -.->|reads| ReqTxt
    SetupPy -.->|reads| ReadmeMd
    SetupPy -.->|writes| VersionPy
```

### Generated Files

The following files are automatically generated and should not be edited manually:

| File | Generator | Purpose | Git Status |
|------|-----------|---------|------------|
| `pyannote/audio/version.py` | [setup.py:36-39]() | Contains `__version__` string | Ignored ([.gitignore:88]()) |
| `build/` | setuptools | Build artifacts | Ignored ([.gitignore:13]()) |
| `dist/` | setuptools | Distribution packages | Ignored ([.gitignore:15]()) |
| `*.egg-info/` | setuptools | Package metadata | Ignored ([.gitignore:24]()) |
| `**/lightning_logs/**` | PyTorch Lightning | Training logs | Ignored ([.gitignore:85]()) |
| `__pycache__/` | Python | Bytecode cache | Ignored ([.gitignore:2]()) |

### Version File Generation

The version generation process in [setup.py:21-39]() works as follows:

1. Read base version from `version.txt`
2. Check for `BUILD_VERSION` environment variable (used in CI/CD)
3. Optionally append git SHA for development builds
4. Write to `pyannote/audio/version.py`

```python
# Generated file format (example)
__version__ = '3.1.1'
```

**Sources:** [setup.py:21-39](), [.gitignore:1-92]()

---

## Build and Package Management

### Setup.py Configuration

The package is configured as a namespace package with the following key settings:

```mermaid
graph LR
    SetupPy["setup.py"]
    
    subgraph "Input Files"
        VersionTxt["version.txt"]
        ReqTxt["requirements.txt"]
        ReadmeMd["README.md"]
    end
    
    subgraph "Setup Configuration"
        Name["name:<br/>pyannote.audio"]
        Namespace["namespace_packages:<br/>['pyannote']"]
        Version["version:<br/>(from version.txt)"]
        Packages["packages:<br/>(find_packages)"]
        InstallReqs["install_requires:<br/>(from requirements.txt)"]
        Description["description & long_description:<br/>(from README.md)"]
    end
    
    subgraph "Output"
        Package["Installable Package"]
        VersionPy["pyannote/audio/version.py"]
    end
    
    VersionTxt --> SetupPy
    ReqTxt --> SetupPy
    ReadmeMd --> SetupPy
    
    SetupPy --> Name
    SetupPy --> Namespace
    SetupPy --> Version
    SetupPy --> Packages
    SetupPy --> InstallReqs
    SetupPy --> Description
    
    Name --> Package
    Namespace --> Package
    Version --> Package
    Packages --> Package
    InstallReqs --> Package
    Description --> Package
    
    SetupPy --> VersionPy
```

### Namespace Package Structure

pyannote-audio uses namespace packages ([setup.py:44]()), allowing it to coexist with other pyannote packages (e.g., `pyannote.database`, `pyannote.core`). The package structure is:

```
pyannote/          # Namespace (no __init__.py required)
└── audio/         # Main package
    ├── __init__.py
    ├── version.py  # Generated
    └── ...
```

**Sources:** [setup.py:1-64]()

---

## Testing Infrastructure

### Notebook Testing

The repository includes automated testing for Jupyter notebooks using `papermill`. The test is defined in [tests/test_run_notebooks.py:1-16]().

#### Notebook Test Workflow

```mermaid
graph TB
    TestFunc["test_can_run_notebooks()"]
    Glob["glob()<br/>Search Pattern:<br/>**/notebook/**/*.ipynb"]
    Loop["For Each Notebook"]
    
    subgraph "Papermill Execution"
        Execute["pm.execute_notebook()<br/>(input_path, output=/dev/null)"]
        Params["Parameters:<br/>- progress_bar=False<br/>- kernel_name='python'"]
    end
    
    Success["Notebook Executes<br/>Successfully"]
    Error["Exception Raised<br/>(with notebook path)"]
    
    TestFunc --> Glob
    Glob --> Loop
    Loop --> Execute
    Execute --> Params
    Params --> Success
    Params --> Error
```

#### Running Notebook Tests

```bash
# Install test dependencies
pip install pytest papermill

# Run notebook tests
pytest tests/test_run_notebooks.py
```

The test:
1. Searches for all notebooks matching `**/notebook/**/*.ipynb` ([tests/test_run_notebooks.py:8]())
2. Executes each notebook using `papermill` ([tests/test_run_notebooks.py:11-13]())
3. Uses `/dev/null` as output to avoid creating test artifacts
4. Raises an exception with the notebook path if execution fails ([tests/test_run_notebooks.py:14-16]())

**Sources:** [tests/test_run_notebooks.py:1-16]()

---

## Verification Steps

After completing the environment setup, verify the installation:

### 1. Check Package Installation

```bash
python -c "from pyannote.audio import Model; print('Import successful')"
```

### 2. Verify Version File Generation

```bash
python -c "from pyannote.audio.version import __version__; print(f'Version: {__version__}')"
```

### 3. Run Pre-commit Hooks

```bash
# Run all hooks on all files
pre-commit run --all-files
```

### 4. Run Tests

```bash
# Run all tests (including notebook tests)
pytest tests/

# Run only notebook tests
pytest tests/test_run_notebooks.py
```

### 5. Verify Development Mode

Modify a file in `pyannote/audio/` and verify changes are immediately available without reinstallation.

**Sources:** [setup.py:36-39](), [tests/test_run_notebooks.py:6-16]()

---

## Common Issues and Solutions

### setuptools Version Too Old

**Error:** `Error: version of setuptools is too old (<38.3)!`

**Solution:** Upgrade setuptools before installation:
```bash
pip install --upgrade setuptools
```

The version check is performed in [setup.py:14-18]().

### Version File Not Found

**Error:** `ModuleNotFoundError: No module named 'pyannote.audio.version'`

**Solution:** The version file is generated during setup. Reinstall the package:
```bash
pip install -e .
```

### Pre-commit Hook Failures

**Issue:** Hooks fail on first commit

**Solution:** Some hooks (like `black` and `isort`) auto-fix files. Review the changes and re-stage:
```bash
git add -u
git commit
```

### Large File Errors

**Error:** `check-added-large-files` hook prevents commit

**Solution:** The limit is 1000 KB ([.pre-commit-config.yaml:28]()). Consider:
- Adding the file to `.gitignore`
- Using Git LFS for large binary files
- Reducing file size if possible

**Sources:** [setup.py:14-18](), [.pre-commit-config.yaml:27-28]()

---

## Environment Variables

The following environment variables affect the development environment:

| Variable | Purpose | Usage | Reference |
|----------|---------|-------|-----------|
| `BUILD_VERSION` | Override version during build | Set in CI/CD pipelines | [setup.py:30-31]() |
| `PYANNOTE_SKIP_DEPENDENCY_CHECK` | Skip version compatibility checks | Set to bypass dependency validation | Referenced in dependency management (see [Dependency Management](#7.4)) |

**Sources:** [setup.py:30-31]()

---

## Next Steps

After completing environment setup:

1. **Configure Testing**: See [Testing](#11.2) for comprehensive test execution
2. **Code Quality Standards**: See [Code Quality and Pre-commit Hooks](#11.3) for detailed coding standards
3. **Training Models**: See [Training Workflow](#8.1) to start training custom models
4. **Contributing**: Review the repository's contribution guidelines

**Sources:** [setup.py:1-64](), [.pre-commit-config.yaml:1-41](), [.gitignore:1-92](), [tests/test_run_notebooks.py:1-16]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)

</details>



This page documents the testing infrastructure for pyannote.audio, including continuous integration, running tests locally, and test organization. For information about code quality checks and pre-commit hooks, see [Code Quality and Pre-commit Hooks](#10.3).

## Overview

pyannote.audio employs multiple levels of testing to ensure code quality and correctness:

- **Unit and Integration Tests**: pytest-based tests executed on every pull request
- **Notebook Tests**: Automated execution of Jupyter notebooks to verify examples
- **Continuous Integration**: GitHub Actions workflows that run tests across multiple Python versions
- **Validation Metrics**: Built-in validation during model training using torchmetrics

## Test Infrastructure

```mermaid
graph TB
    subgraph "Continuous Integration"
        GHA["GitHub Actions<br/>.github/workflows/test.yml"]
        Matrix["Python Version Matrix<br/>3.10, 3.11, 3.12"]
    end
    
    subgraph "Test Execution"
        UV["uv Package Manager"]
        Pytest["pytest Test Runner"]
        Papermill["papermill Notebook Runner"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>tests/**/*.py"]
        NotebookTests["Notebook Tests<br/>test_run_notebooks.py"]
        ValidationTests["Training Validation<br/>validation_step methods"]
    end
    
    subgraph "Requirements"
        FFmpeg["FFmpeg<br/>Audio Processing"]
        TestDeps["Test Dependencies<br/>[test] extras"]
    end
    
    GHA --> Matrix
    Matrix --> UV
    UV --> Pytest
    UV --> Papermill
    
    Pytest --> UnitTests
    Papermill --> NotebookTests
    
    UnitTests -.requires.-> FFmpeg
    UnitTests -.requires.-> TestDeps
    NotebookTests -.requires.-> FFmpeg
    NotebookTests -.requires.-> TestDeps
```

**Sources:** [.github/workflows/test.yml:1-37](), [tests/test_run_notebooks.py:1-17]()

## Continuous Integration

### GitHub Actions Workflow

The project uses GitHub Actions for continuous integration, defined in `.github/workflows/test.yml`.

**Trigger Conditions:**
- Pull requests to `develop` branch
- Pushes to `develop`, `master`, or `release/*` branches

**Test Matrix:**

| Python Version | Status |
|----------------|--------|
| 3.10 | ✓ Tested |
| 3.11 | ✓ Tested |
| 3.12 | ✓ Tested |

**Workflow Steps:**

```mermaid
graph LR
    Checkout["Checkout Code<br/>actions/checkout@v4"]
    InstallFFmpeg["Install FFmpeg<br/>apt-get install"]
    InstallUV["Install uv<br/>astral-sh/setup-uv@v5"]
    RunTests["Run Tests<br/>uv run --extra test pytest"]
    
    Checkout --> InstallFFmpeg
    InstallFFmpeg --> InstallUV
    InstallUV --> RunTests
```

**Sources:** [.github/workflows/test.yml:14-36]()

## Running Tests Locally

### Prerequisites

Install FFmpeg (required for audio processing):

```bash
# Ubuntu/Debian
sudo apt-get update && sudo apt-get install -y ffmpeg

# macOS
brew install ffmpeg
```

### Using uv (Recommended)

The project uses `uv` for fast, reproducible dependency management:

```bash
# Install test dependencies and run pytest
uv run --extra test pytest

# Run specific test file
uv run --extra test pytest tests/test_run_notebooks.py

# Run with verbose output
uv run --extra test pytest -v

# Run with coverage
uv run --extra test pytest --cov=pyannote.audio
```

**Sources:** [.github/workflows/test.yml:35-36]()

### Using Traditional pip

```bash
# Install package with test dependencies
pip install -e ".[test]"

# Run tests
pytest

# Run with options
pytest -v -x  # verbose, stop on first failure
pytest --pdb  # drop into debugger on failure
```

## Test Organization

### Directory Structure

```mermaid
graph TB
    Root["tests/"]
    
    TestNotebooks["test_run_notebooks.py<br/>Notebook execution tests"]
    
    OtherTests["Additional test files<br/>(not shown in provided files)"]
    
    Root --> TestNotebooks
    Root --> OtherTests
    
    Notebooks["**/notebook/**/*.ipynb<br/>Jupyter notebooks"]
    
    TestNotebooks -.executes.-> Notebooks
```

**Sources:** [tests/test_run_notebooks.py:1-17]()

### Test File Naming

pytest discovers test files following these conventions:
- Test files: `test_*.py` or `*_test.py`
- Test classes: `Test*`
- Test functions: `test_*`

## Notebook Testing

The `test_run_notebooks.py` module ensures that all Jupyter notebooks in the repository execute without errors.

### Notebook Test Implementation

```mermaid
graph TB
    Start["test_can_run_notebooks()"]
    Glob["glob('**/notebook/**/*.ipynb')<br/>Find all notebooks"]
    Loop["For each notebook"]
    Execute["papermill.execute_notebook()<br/>kernel='python'<br/>progress_bar=False"]
    CheckError["Catch Exception"]
    RaiseError["Raise with notebook path"]
    
    Start --> Glob
    Glob --> Loop
    Loop --> Execute
    Execute --> CheckError
    CheckError --> RaiseError
    Loop --> Loop
```

**Key Components:**
- **Test Function**: `test_can_run_notebooks()`
- **Notebook Discovery**: Uses `glob()` to find notebooks matching `**/notebook/**/*.ipynb`
- **Execution Engine**: `papermill.execute_notebook()`
- **Output**: Discarded to `/dev/null` (execution success is all that matters)
- **Error Handling**: Raises exception with notebook path if execution fails

**Sources:** [tests/test_run_notebooks.py:6-16]()

## Validation During Training

While not traditional unit tests, pyannote.audio includes extensive validation logic within training tasks. This ensures model quality during development.

### Validation Step Pattern

```mermaid
graph TB
    subgraph "Training Loop"
        TrainingStep["training_step()<br/>Compute loss on batch"]
        ValidationStep["validation_step()<br/>Compute metrics"]
    end
    
    subgraph "Validation Components"
        Metrics["Validation Metrics<br/>default_metric()"]
        AUROC["BinaryAUROC<br/>MulticlassAUROC<br/>MultilabelAUROC"]
        DER["DiarizationErrorRate<br/>DetectionErrorRate"]
        EER["EqualErrorRate"]
        Logging["Log to TensorBoard/MLFlow"]
    end
    
    ValidationStep --> Metrics
    Metrics --> AUROC
    Metrics --> DER
    Metrics --> EER
    ValidationStep --> Logging
```

**Sources:** [src/pyannote/audio/tasks/segmentation/mixins.py:302-370](), [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:487-637](), [src/pyannote/audio/tasks/embedding/mixins.py:122-303]()

### Task-Specific Validation

Different tasks implement different validation strategies:

| Task Type | Validation Metric | Implementation |
|-----------|------------------|----------------|
| Segmentation | `BinaryAUROC`, `MultilabelAUROC` | [mixins.py:51-66]() |
| Speaker Diarization | `DiarizationErrorRate` + components | [speaker_diarization.py:487-500]() |
| Speaker Embedding | `EqualErrorRate`, `BinaryAUROC` | [mixins.py:122-128]() |

**Validation Methods:**

```mermaid
graph LR
    Task["Task Class"]
    DefaultMetric["default_metric()<br/>Define metrics"]
    ValidationStep["validation_step()<br/>Compute on batch"]
    ValGetItem["val__getitem__()<br/>Get validation sample"]
    ValLen["val__len__()<br/>Number of samples"]
    
    Task --> DefaultMetric
    Task --> ValidationStep
    Task --> ValGetItem
    Task --> ValLen
```

**Sources:** [src/pyannote/audio/core/task.py:842-846](), [src/pyannote/audio/tasks/segmentation/mixins.py:51-66]()

### Validation Data Preparation

The `prepare_validation()` method in tasks prepares validation chunks:

```mermaid
graph TB
    PrepareVal["prepare_validation()"]
    GetFiles["Get validation file IDs<br/>subset == 'development'"]
    GetRegions["Get annotated regions<br/>per file"]
    CreateChunks["Create validation chunks<br/>num_chunks = duration // chunk_duration"]
    Store["Store as numpy array<br/>prepared_data['validation']"]
    
    PrepareVal --> GetFiles
    GetFiles --> GetRegions
    GetRegions --> CreateChunks
    CreateChunks --> Store
```

**Sources:** [src/pyannote/audio/tasks/segmentation/mixins.py:254-289]()

## Test Dependencies

Tests require additional dependencies beyond the core package:

### System Requirements
- **FFmpeg**: Required for audio decoding via torchcodec/torchaudio
  - Installed via package manager: `apt-get install ffmpeg` (Ubuntu)
  - Checked in CI: [.github/workflows/test.yml:29-30]()

### Python Packages
- **pytest**: Test runner
- **papermill**: Notebook execution
- **torchmetrics**: Validation metrics (also used in training)
- Installed via `pip install pyannote.audio[test]` or `uv run --extra test`

**Sources:** [.github/workflows/test.yml:29-30](), [tests/test_run_notebooks.py:3]()

## Validation Visualization

Tasks include visualization capabilities for debugging validation:

```mermaid
graph TB
    ValidationStep["validation_step()"]
    CheckEpoch["Log every 2^n epochs<br/>and only first batch"]
    CreateGrid["Create 3x3 grid<br/>matplotlib.pyplot"]
    PlotTarget["Plot ground truth<br/>sample['y']"]
    PlotPred["Plot predictions<br/>model(X)"]
    LogViz["Log to TensorBoard/MLFlow<br/>add_figure() / log_figure()"]
    
    ValidationStep --> CheckEpoch
    CheckEpoch --> CreateGrid
    CreateGrid --> PlotTarget
    CreateGrid --> PlotPred
    PlotTarget --> LogViz
    PlotPred --> LogViz
```

This allows visual inspection of model predictions during training at exponentially increasing epoch intervals (epochs 0, 1, 2, 4, 8, 16, ...).

**Sources:** [src/pyannote/audio/tasks/segmentation/mixins.py:371-437](), [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:573-636]()

## Multi-Processing Considerations

When running tests with `num_workers > 0` on macOS with Python 3.8+, the framework automatically sets `num_workers = 0` to avoid compatibility issues:

```mermaid
graph LR
    CheckPlatform["Check Platform"]
    IsDarwin{"sys.platform == 'darwin'"}
    CheckPython{"Python >= 3.8"}
    SetWorkers["num_workers = 0"]
    KeepWorkers["Keep configured value"]
    
    CheckPlatform --> IsDarwin
    IsDarwin -->|Yes| CheckPython
    IsDarwin -->|No| KeepWorkers
    CheckPython -->|Yes| SetWorkers
    CheckPython -->|No| KeepWorkers
```

**Sources:** [src/pyannote/audio/core/task.py:292-302]()

## Best Practices

### Writing Tests
1. **Test Isolation**: Each test should be independent
2. **Use Fixtures**: For common setup/teardown
3. **Mock External Dependencies**: Avoid network calls, use test data
4. **Test Edge Cases**: Empty inputs, invalid parameters, boundary conditions

### Running Tests During Development
```bash
# Run tests after changes
uv run --extra test pytest

# Run specific test class
uv run --extra test pytest tests/test_module.py::TestClass

# Run with coverage report
uv run --extra test pytest --cov=pyannote.audio --cov-report=html
```

### Debugging Test Failures
```bash
# Stop on first failure
uv run --extra test pytest -x

# Show local variables on failure
uv run --extra test pytest -l

# Drop into debugger on failure
uv run --extra test pytest --pdb

# Show print statements
uv run --extra test pytest -s
```

---

# Page: Code Quality and Pre-commit Hooks

# Code Quality and Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)

</details>



## Purpose and Scope

This document describes the code quality tools and pre-commit hook configuration used in the pyannote-audio project. It covers the automated formatting, linting, and validation checks that run before each commit to ensure consistent code style and catch common errors. For information about running tests, see [Testing](#11.2). For setting up the development environment, see [Environment Setup](#11.1).

## Overview

The pyannote-audio project uses `pre-commit` hooks to automatically enforce code quality standards. These hooks run before each commit, preventing code that violates quality standards from being committed to the repository. The configuration is defined in [.pre-commit-config.yaml:1-41]().

### Pre-commit Hook Architecture

```mermaid
flowchart TB
    subgraph "Developer Workflow"
        DevEdit["Developer<br/>edits code"]
        GitCommit["git commit"]
        CommitSuccess["Commit<br/>successful"]
        CommitFailed["Commit<br/>blocked"]
    end
    
    subgraph "Pre-commit Hook System"
        PreCommit[".pre-commit-config.yaml"]
        BlackHook["black hook"]
        IsortHook["isort hook"]
        FlakeHook["flake8 hook"]
        GenericHooks["generic hooks"]
    end
    
    subgraph "Code Quality Tools"
        Black["black<br/>Code formatter"]
        Isort["isort<br/>Import sorter"]
        Flake8["flake8<br/>Linter"]
        TrailingWS["trailing-whitespace"]
        CheckAST["check-ast"]
        CheckJSON["check-json"]
        CheckYAML["check-yaml"]
        LargeFiles["check-added-large-files"]
        MergeConflict["check-merge-conflict"]
        DebugStmt["debug-statements"]
        EOF["end-of-file-fixer"]
        MixedLineEnd["mixed-line-ending"]
    end
    
    subgraph "Results"
        AutoFix["Auto-fixed<br/>formatting issues"]
        Errors["Errors reported<br/>must fix manually"]
    end
    
    DevEdit --> GitCommit
    GitCommit --> PreCommit
    
    PreCommit --> BlackHook
    PreCommit --> IsortHook
    PreCommit --> FlakeHook
    PreCommit --> GenericHooks
    
    BlackHook --> Black
    IsortHook --> Isort
    FlakeHook --> Flake8
    GenericHooks --> TrailingWS
    GenericHooks --> CheckAST
    GenericHooks --> CheckJSON
    GenericHooks --> CheckYAML
    GenericHooks --> LargeFiles
    GenericHooks --> MergeConflict
    GenericHooks --> DebugStmt
    GenericHooks --> EOF
    GenericHooks --> MixedLineEnd
    
    Black --> AutoFix
    Isort --> AutoFix
    TrailingWS --> AutoFix
    EOF --> AutoFix
    
    Flake8 --> Errors
    CheckAST --> Errors
    CheckJSON --> Errors
    CheckYAML --> Errors
    LargeFiles --> Errors
    MergeConflict --> Errors
    DebugStmt --> Errors
    MixedLineEnd --> Errors
    
    AutoFix --> CommitSuccess
    Errors --> CommitFailed
    CommitFailed --> DevEdit
```

**Sources:** [.pre-commit-config.yaml:1-41]()

## Code Formatting Tools

### black: Code Formatter

The `black` code formatter is used to ensure consistent Python code formatting across the entire codebase. It automatically reformats code to comply with a standardized style, eliminating debates about code formatting.

**Configuration:**
- Repository: `https://github.com/ambv/black`
- Version: `22.3.0`
- Hook ID: `black`

The black formatter is configured in [.pre-commit-config.yaml:10-13]():

```
- repo: https://github.com/ambv/black
  rev: 22.3.0
  hooks:
    - id: black
```

Black reformats code according to its opinionated style guide, which is designed to minimize diff size and maximize readability. It handles:
- Line length management
- Indentation consistency
- Spacing around operators
- Quote style normalization

**Sources:** [.pre-commit-config.yaml:10-13]()

### isort: Import Sorter

The `isort` tool automatically sorts and organizes Python imports according to a consistent pattern. This ensures that import statements are always organized in the same way across the codebase.

**Configuration:**
- Repository: `https://github.com/PyCQA/isort`
- Version: `5.12.0`
- Hook ID: `isort`
- Arguments: `["--profile", "black"]`

The isort configuration in [.pre-commit-config.yaml:16-20]() uses the `black` profile to ensure compatibility with black's formatting:

```
- repo: https://github.com/PyCQA/isort
  rev: 5.12.0
  hooks:
  - id: isort
    args: ["--profile", "black"]
```

The `--profile black` argument ensures that isort's import organization doesn't conflict with black's formatting decisions, particularly around line length and multi-line imports.

**Sources:** [.pre-commit-config.yaml:16-20]()

## Linting and Validation

### flake8: Python Linter

The `flake8` linter checks Python code for style guide violations, programming errors, and code complexity issues. It combines multiple tools (PyFlakes, pycodestyle, and McCabe complexity checker) into a single interface.

**Configuration:**
- Hook ID: `flake8`
- Ignored errors: `E203,E501,F811,E712,W503`

The flake8 configuration appears in [.pre-commit-config.yaml:39-40]():

```
- id: flake8
  args: ['--ignore=E203,E501,F811,E712,W503']
```

#### Ignored Error Codes

| Code | Description | Reason for Ignoring |
|------|-------------|---------------------|
| E203 | Whitespace before ':' | Conflicts with black's formatting |
| E501 | Line too long | black handles line length |
| F811 | Redefinition of unused name | Common in imports |
| E712 | Comparison to True/False | Sometimes intentional for clarity |
| W503 | Line break before binary operator | Conflicts with PEP 8 update |

**Sources:** [.pre-commit-config.yaml:39-40]()

### Generic Pre-commit Hooks

The project uses several generic pre-commit hooks from the official `pre-commit-hooks` repository to catch common issues.

**Configuration:**
- Repository: `https://github.com/pre-commit/pre-commit-hooks`
- Version: `v2.2.3`

These hooks are configured in [.pre-commit-config.yaml:23-38]():

#### Hook Details

```mermaid
flowchart LR
    subgraph "Whitespace & Formatting"
        TrailWS["trailing-whitespace<br/>Removes trailing whitespace"]
        EOFFix["end-of-file-fixer<br/>Ensures files end with newline"]
        MixedLE["mixed-line-ending<br/>Checks for consistent line endings"]
    end
    
    subgraph "File Content Validation"
        CheckAST["check-ast<br/>Validates Python syntax"]
        CheckJSON["check-json<br/>Validates JSON files"]
        CheckYAML["check-yaml<br/>Validates YAML files"]
        CheckXML["check-xml<br/>Validates XML files"]
    end
    
    subgraph "Safety Checks"
        LargeFiles["check-added-large-files<br/>Prevents files > 1000KB"]
        MergeConf["check-merge-conflict<br/>Detects merge markers"]
        DebugStmt["debug-statements<br/>Detects leftover debugger calls"]
    end
    
    subgraph "Requirements Files"
        ReqFixer["requirements-txt-fixer<br/>Sorts requirements.txt"]
    end
    
    CommitAttempt["git commit"] --> TrailWS
    CommitAttempt --> EOFFix
    CommitAttempt --> MixedLE
    CommitAttempt --> CheckAST
    CommitAttempt --> CheckJSON
    CommitAttempt --> CheckYAML
    CommitAttempt --> CheckXML
    CommitAttempt --> LargeFiles
    CommitAttempt --> MergeConf
    CommitAttempt --> DebugStmt
    CommitAttempt --> ReqFixer
```

**Sources:** [.pre-commit-config.yaml:23-38]()

#### Detailed Hook Configuration

| Hook ID | Purpose | Configuration | Auto-fix |
|---------|---------|---------------|----------|
| `trailing-whitespace` | Removes trailing whitespace from lines | Default | Yes |
| `check-added-large-files` | Prevents committing large files | `--maxkb=1000` (1MB limit) | No |
| `check-ast` | Validates Python files parse correctly | Default | No |
| `check-json` | Validates JSON syntax | Default | No |
| `check-merge-conflict` | Detects unresolved merge markers | Default | No |
| `check-xml` | Validates XML syntax | Default | No |
| `check-yaml` | Validates YAML syntax | Default | No |
| `debug-statements` | Detects `pdb`, `ipdb`, `breakpoint()` | Default | No |
| `end-of-file-fixer` | Ensures files end with newline | Default | Yes |
| `requirements-txt-fixer` | Sorts requirements.txt alphabetically | Default | Yes |
| `mixed-line-ending` | Checks for consistent line endings | `--fix=no` (warn only) | No |

**Sources:** [.pre-commit-config.yaml:26-38]()

## File Exclusions

The pre-commit configuration excludes certain files from being checked. This is specified in [.pre-commit-config.yaml:1]():

```
exclude: '^docs/conf.py'
```

The `docs/conf.py` file is excluded because it is typically auto-generated by Sphinx and contains formatting that may not conform to the project's style guidelines.

**Sources:** [.pre-commit-config.yaml:1]()

## Integration with Development Workflow

### Installation

To use the pre-commit hooks, developers must install the `pre-commit` package and set up the hooks:

```bash
pip install pre-commit
pre-commit install
```

This installs the Git hook scripts that will automatically run the configured checks before each commit.

### Manual Execution

Developers can manually run all pre-commit hooks on all files:

```bash
pre-commit run --all-files
```

Or run them only on staged files (what would normally happen on commit):

```bash
pre-commit run
```

### Hook Execution Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant PreCommit as ".pre-commit-config.yaml"
    participant Black as "black"
    participant Isort as "isort"
    participant Flake8 as "flake8"
    participant Hooks as "Generic Hooks"
    
    Dev->>Git: git commit
    Git->>PreCommit: Read configuration
    
    PreCommit->>Black: Run black formatter
    Black-->>PreCommit: Modified files or OK
    
    PreCommit->>Isort: Run isort
    Isort-->>PreCommit: Modified files or OK
    
    PreCommit->>Flake8: Run flake8 linter
    Flake8-->>PreCommit: Errors or OK
    
    PreCommit->>Hooks: Run generic hooks
    Hooks-->>PreCommit: Errors/Fixes or OK
    
    alt All checks passed
        PreCommit->>Git: Allow commit
        Git->>Dev: Commit successful
    else Some checks failed
        PreCommit->>Git: Block commit
        Git->>Dev: Commit failed, review changes
        Note over Dev: Fix issues or stage auto-fixed files
        Dev->>Git: git add . && git commit
    end
```

**Sources:** [.pre-commit-config.yaml:1-41]()

## Version Control Exclusions

The [.gitignore:1-92]() file defines patterns for files that should not be tracked by version control. These exclusions are important for maintaining a clean repository:

### Key Exclusion Categories

| Category | Pattern Examples | Purpose |
|----------|------------------|---------|
| Python artifacts | `__pycache__/`, `*.pyc`, `*.pyo` | Generated bytecode files |
| Distribution | `dist/`, `build/`, `*.egg-info/` | Build and packaging artifacts |
| Testing | `.coverage`, `htmlcov/`, `.hypothesis/` | Test coverage and hypothesis data |
| IDEs | `.idea/`, `.vscode/`, `.mypy_cache/` | IDE-specific configuration |
| Notebooks | `.ipynb_checkpoints`, `notebooks` | Jupyter checkpoint files |
| Experiments | `experiments`, `**/lightning_logs/**` | Training experiments and logs |
| Model artifacts | `*.npy`, `*.pt`, `*.csv` | Model weights and data files |
| Generated | `pyannote/audio/version.py` | Auto-generated version file |

Notable exclusions include:
- [.gitignore:85](): `**/lightning_logs/**` - Prevents PyTorch Lightning training logs from being committed
- [.gitignore:65](): `notebooks` - Excludes notebook directories
- [.gitignore:67](): `experiments` - Excludes experiment directories

**Sources:** [.gitignore:1-92]()

## Notebook Quality Assurance

While not part of the pre-commit hooks, the project includes automated notebook testing to ensure that Jupyter notebooks remain functional.

### Notebook Testing with papermill

The [tests/test_run_notebooks.py:1-17]() file defines a test that executes all notebooks in the codebase using `papermill`:

```python
def test_can_run_notebooks():
    # Search for all notebooks in directory
    notebooks = glob("**/notebook/**/*.ipynb")
    for nb in notebooks:
        try:
            pm.execute_notebook(
                nb, "/dev/null", progress_bar=False, kernel_name="python"
            )
        except Exception as e:
            # Which notebook caused the error
            raise Exception(nb, e)
```

This test:
1. Finds all `.ipynb` files in `notebook/` directories
2. Executes each notebook using the `papermill.execute_notebook()` function
3. Discards output to `/dev/null`
4. Reports which notebook failed if an error occurs

**Sources:** [tests/test_run_notebooks.py:1-17]()

### Notebook Testing Flow

```mermaid
flowchart TD
    PytestRun["pytest execution"]
    FindNB["glob('**/notebook/**/*.ipynb')"]
    NBLoop["For each notebook"]
    Execute["pm.execute_notebook(nb, '/dev/null')"]
    Success["Continue to next notebook"]
    Fail["Raise Exception with notebook path"]
    AllDone["All notebooks passed"]
    
    PytestRun --> FindNB
    FindNB --> NBLoop
    NBLoop --> Execute
    Execute -->|Success| Success
    Execute -->|Exception| Fail
    Success --> NBLoop
    NBLoop -->|No more notebooks| AllDone
```

**Sources:** [tests/test_run_notebooks.py:6-16]()

## Best Practices

### For Contributors

1. **Install pre-commit hooks immediately** after cloning the repository to catch issues early
2. **Run `pre-commit run --all-files`** before submitting pull requests to ensure all files pass checks
3. **Do not disable hooks** unless absolutely necessary and with good reason
4. **Review auto-fixed changes** before committing to ensure they are correct

### For Maintainers

1. **Keep hook versions updated** in `.pre-commit-config.yaml` to benefit from bug fixes and improvements
2. **Consider the balance** between strictness and developer productivity when adding new hooks
3. **Document exceptions** when ignoring specific flake8 error codes
4. **Test hook changes** on the full codebase before merging updates to hook configuration

## Troubleshooting

### Common Issues

**Issue: Pre-commit hooks not running**
- Solution: Run `pre-commit install` to install Git hooks

**Issue: Black and isort conflict**
- Solution: Already handled by `--profile black` argument in isort configuration

**Issue: Flake8 complains about line length**
- Solution: E501 is already ignored; black handles line length

**Issue: Large files being rejected**
- Solution: Files over 1MB trigger `check-added-large-files`; use Git LFS for large files or add specific exceptions

**Issue: Merge conflict markers detected**
- Solution: Resolve merge conflicts completely before committing

**Sources:** [.pre-commit-config.yaml:1-41]()