<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 1 Overview · fetched 2026-11-19 -->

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

