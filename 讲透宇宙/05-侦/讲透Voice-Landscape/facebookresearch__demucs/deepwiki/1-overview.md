<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Demucs codebase, a state-of-the-art music source separation system that allows for separating music tracks into their constituent stems (vocals, drums, bass, and other instruments). It describes the overall architecture, main components, and processing flow of the system.

For installation instructions, see [Installation](#2). For usage information, see [Command-Line Interface](#3) or [Python API](#4). For details on the model architecture, see [Model Architecture](#5).

## What is Demucs?

Demucs (Deep Extractor for Music Sources) is an audio source separation model designed to separate music tracks into multiple stems. The latest version (v4) is called Hybrid Transformer Demucs, which combines time-domain and frequency-domain processing with transformer architecture to achieve state-of-the-art separation quality.

Features:
- Separation of music into 4 stems (vocals, drums, bass, other) or 6 stems (adding piano and guitar)
- Multiple model variants with different quality/speed tradeoffs
- Command-line and Python API interfaces
- GPU acceleration for faster processing
- Support for various audio formats and sampling rates

Sources: [README.md:1-41]()

## System Architecture Overview

The Demucs system consists of several interacting components that handle different parts of the audio separation process.

### High-Level Component Overview

```mermaid
graph TD
    User(["User"]) --> CLI["Command-line Interface"]
    User --> API["Python API"]
    
    CLI --> SeparationEngine["Separation Engine"]
    API --> SeparationEngine
    
    SeparationEngine --> ModelLoading["Model Loading"]
    SeparationEngine --> AudioProcessing["Audio Processing"]
    SeparationEngine --> ModelApplication["Model Application"]
    
    ModelLoading --> PretrainedModels[("Pre-trained Models")]
    
    AudioProcessing --> AudioFiles[("Audio Files")]
    
    ModelApplication --> OutputFiles[("Separated Stems")]
    
    TrainingSystem["Training System"] --> PretrainedModels
```

Sources: [README.md:183-204](), [README.md:256-270]()

### Code Component Relationships

```mermaid
graph TD
    subgraph "User Interface"
        CLI["demucs/__main__.py"]
        API["demucs/api.py"]
    end
    
    subgraph "Core Processing"
        Separation["demucs/separate.py"]
        Apply["demucs/apply.py"]
        Audio["demucs/audio.py"]
    end
    
    subgraph "Model Architecture"
        Demucs["demucs/demucs.py"]
        HDemucs["demucs/hdemucs.py"]
        HTDemucs["demucs/htdemucs.py"]
    end
    
    subgraph "Model Management"
        Pretrained["demucs/pretrained.py"]
        Repo["demucs/repo.py"]
    end
    
    CLI --> Separation
    API --> Apply
    API --> Pretrained
    
    Separation --> Apply
    Separation --> Pretrained
    
    Apply --> Audio
    Apply --> ModelArchitecture["Model Architecture"]
    
    Pretrained --> Repo
    
    subgraph "Training"
        Train["demucs/train.py"]
        Evaluate["demucs/evaluate.py"]
        Augment["demucs/augment.py"]
    end
```

Sources: [README.md:274-275]()

## Separation Process Flow

The separation process involves several steps from loading an audio file to outputting separated stems.

```mermaid
flowchart TD
    A["Input Audio File"] --> B["Load Audio"]
    B --> C{"Split Audio?"}
    C -->|"Yes"| D["Break into Chunks"]
    C -->|"No"| E["Process Complete File"]
    D --> F{"Apply Time Shifts?"}
    E --> F
    F -->|"Yes"| G["Apply Multiple Shifts"]
    F -->|"No"| H["Direct Processing"]
    G --> I["Average Results"]
    H --> J["Model Forward Pass"]
    I --> J
    J --> K["Combine Chunks"]
    K --> L["Post-process Output"]
    L --> M{"Two-stem Mode?"}
    M -->|"Yes"| N["Selected Source Only"]
    M -->|"No"| O["All Sources"]
    N --> P["Output Files"]
    O --> P
```

Sources: [README.md:196-213](), [README.md:235-238](), [README.md:239-241]()

### Detailed Processing Steps

1. **Input Processing**: Audio files are loaded and preprocessed (resampling, channel conversion)
2. **Chunking**: For memory efficiency, long tracks are split into overlapping segments
3. **Time Shifting**: Optional technique to improve quality by averaging multiple predictions with slight time shifts
4. **Model Application**: The core separation happens here, applying the neural network to extract sources
5. **Recombination**: Chunks are recombined, and any post-processing (like clipping prevention) is applied
6. **Output**: Separated stems are saved as audio files (WAV, MP3, or FLAC)

Sources: [README.md:208-217]()

## Model Architectures

Demucs has evolved through several model architectures, with each version improving separation quality.

### Model Evolution

```mermaid
graph TD
    BaseModel["Base Demucs"] --> HDemucs["Hybrid Demucs v3"]
    HDemucs --> HTDemucs["Hybrid Transformer Demucs v4"]
    BaseModel --> BagOfModels["Bag of Models"]

    subgraph "Domain Processing"
        HTDemucs --> TimeDomain["Time Domain Branch"]
        HTDemucs --> FreqDomain["Frequency Domain Branch"]
        HTDemucs --> CrossDomainTransformer["Cross-Domain Transformer"]
    end

    subgraph "Stem Options"
        HTDemucs --> FourStem["4-source: drums/bass/vocals/other"]
        HTDemucs --> SixStem["6-source: +piano/guitar"]
    end
    
    BagOfModels --> ModelEnsemble["Model Ensemble"]
```

Sources: [README.md:12-32](), [README.md:220-233]()

### Hybrid Transformer Architecture (v4)

```mermaid
graph TD
    subgraph "HT Demucs Architecture"
        Input["Audio Input"] --> Encode["Encode"]
        Encode --> TimeFeatures["Time Domain Features"]
        Encode --> FreqFeatures["Frequency Domain Features"]
        
        TimeFeatures --> Transformer["Cross-Domain Transformer"]
        FreqFeatures --> Transformer
        
        Transformer --> TimeDecoding["Time Domain Decoding"]
        Transformer --> FreqDecoding["Frequency Domain Decoding"]
        
        TimeDecoding --> Output["Separated Stems"]
        FreqDecoding --> Output
    end
```

Sources: [README.md:19-26](), [README.md:43-47]()

### Available Pre-trained Models

Demucs provides several pre-trained models with different characteristics:

| Model | Description | Training Data | Sources |
|-------|-------------|--------------|---------|
| `htdemucs` | Hybrid Transformer Demucs (default) | MusDB + 800 songs | 4 stems |
| `htdemucs_ft` | Fine-tuned version (higher quality but slower) | Same as `htdemucs` | 4 stems |
| `htdemucs_6s` | Six-source version | Same as `htdemucs` | 6 stems (adds piano, guitar) |
| `hdemucs_mmi` | Hybrid Demucs v3 | MusDB + 800 songs | 4 stems |
| `mdx` | MDX challenge winner | MusDB HQ only | 4 stems |
| `mdx_extra` | MDX challenge runner-up | Extended dataset | 4 stems |
| `mdx_q`, `mdx_extra_q` | Quantized versions (smaller file size) | Same as unquantized | 4 stems |

Sources: [README.md:220-232]()

## Key System Components

### Command-Line Interface

The primary entry point for most users is the command-line interface implemented in `demucs/__main__.py`. It provides a simple way to separate audio tracks with various options:

```
demucs PATH_TO_AUDIO_FILE [options]
```

Common options include:
- `-n MODEL`: Select the model to use
- `--two-stems=SOURCE`: Extract only one source (e.g., vocals)
- `--segment SECONDS`: Process in chunks to reduce memory usage
- `--shifts SHIFTS`: Apply the shift trick for better quality
- `--mp3`: Save output as MP3 instead of WAV

Sources: [README.md:183-204](), [README.md:235-254]()

### Python API

For programmatic use, Demucs provides a Python API in `demucs/api.py` that allows integration into other applications:

```python
import demucs.separate
demucs.separate.main(["--mp3", "--two-stems", "vocals", "-n", "mdx_extra", "track.mp3"])
```

Sources: [README.md:256-270]()

### Audio Processing

The audio processing pipeline (`demucs/audio.py`) handles:
- Loading audio files in various formats
- Resampling to the model's required rate
- Channel conversion
- Chunking and overlap-adding for long tracks
- Output format conversion and saving

Sources: [README.md:208-217]()

### Separation Engine

The separation engine (`demucs/separate.py`) coordinates the separation process:
- Loads the requested model
- Preprocesses the audio
- Applies the model (with optional time shifts)
- Handles post-processing and output

Sources: [README.md:196-204]()

### Model Implementation

The actual model implementations are in:
- `demucs/demucs.py`: Original Demucs model
- `demucs/hdemucs.py`: Hybrid Demucs (v3)
- `demucs/htdemucs.py`: Hybrid Transformer Demucs (v4)

These files contain the neural network architectures that power the separation capabilities.

Sources: [README.md:19-26]()

## Maintenance Status

It's important to note that the repository at `facebookresearch/demucs` is no longer actively maintained. Development has moved to a personal fork by the original author at `adefossez/demucs`. Only critical bug fixes are being processed on the new repository.

Sources: [README.md:7-10]()

## Summary

Demucs is a powerful music source separation system with state-of-the-art performance. It offers multiple model architectures, with the latest Hybrid Transformer Demucs (v4) achieving the highest quality. The system provides both command-line and API interfaces for separating audio tracks into their constituent stems.

For more details on specific aspects of the system, refer to the other wiki pages:
- For installation instructions, see [Installation](#2)
- For command-line usage, see [Command-Line Interface](#3)
- For API usage, see [Python API](#4)
- For model architecture details, see [Model Architecture](#5)
- For training your own models, see [Training System](#7)

---

