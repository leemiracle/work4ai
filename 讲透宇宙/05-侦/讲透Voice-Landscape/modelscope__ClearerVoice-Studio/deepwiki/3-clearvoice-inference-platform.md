<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ClearerVoice-Studio · page 3 ClearVoice Inference Platform · fetched 2026-12-09 -->

# ClearVoice Inference Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/README.md](clearvoice/README.md)
- [clearvoice/demo.py](clearvoice/demo.py)
- [clearvoice/samples/path_to_input_wavs_sr/LJSpeech-001-0001-22k.wav](clearvoice/samples/path_to_input_wavs_sr/LJSpeech-001-0001-22k.wav)
- [clearvoice/streamlit_app.py](clearvoice/streamlit_app.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the ClearVoice unified inference platform, which provides a streamlined interface for running pre-trained speech processing models. ClearVoice enables speech enhancement, speech separation, speech super-resolution, and audio-visual target speaker extraction through a single, consistent API.

For information about training these models, see [Training Platform](#4). For evaluation and quality assessment, see [SpeechScore Evaluation Platform](#5). For detailed model architectures, see [Model Architectures](#6).

## Overview

ClearVoice serves as the production inference component of ClearerVoice-Studio, automatically managing model downloads from HuggingFace and providing a unified interface across multiple speech processing tasks. The platform supports both programmatic and interactive usage through Python APIs, command-line interfaces, and web applications.

### Supported Tasks and Models

| Task | Sampling Rate | Available Models |
|------|---------------|------------------|
| Speech Enhancement | 16kHz & 48kHz | `MossFormer2_SE_48K`, `FRCRN_SE_16K`, `MossFormerGAN_SE_16K` |
| Speech Separation | 16kHz | `MossFormer2_SS_16K` |
| Speech Super-Resolution | 48kHz | `MossFormer2_SR_48K` |
| Audio-Visual Target Speaker Extraction | 16kHz | `AV_MossFormer2_TSE_16K` |

**Sources:** [clearvoice/README.md:14-19]()

## Core Architecture

### ClearVoice Class Structure

```mermaid
graph TD
    subgraph "ClearVoice Core API"
        CV["ClearVoice(task, model_names)"]
        CALL["__call__(input_path, online_write, output_path)"]
        WRITE["write(output_wav, output_path)"]
    end
    
    subgraph "Input Processing"
        SINGLE["Single File Processing"]
        BATCH["Directory Processing"]
        SCP["SCP File Processing"]
        NUMPY["NumPy Array Processing"]
    end
    
    subgraph "Model Management"
        HF_AUTO["Automatic HuggingFace Download"]
        MODEL_LOAD["Model Loading & Initialization"]
        CHECKPOINT["./clearvoice/checkpoints/"]
    end
    
    subgraph "Output Handling"
        ONLINE["online_write=True"]
        RETURN["online_write=False"]
        FORMATS["Multiple Audio Formats"]
    end
    
    CV --> CALL
    CV --> WRITE
    CV --> MODEL_LOAD
    
    CALL --> SINGLE
    CALL --> BATCH
    CALL --> SCP
    CALL --> NUMPY
    
    MODEL_LOAD --> HF_AUTO
    HF_AUTO --> CHECKPOINT
    
    CALL --> ONLINE
    CALL --> RETURN
    WRITE --> FORMATS
    
    SINGLE --> ONLINE
    SINGLE --> RETURN
    BATCH --> ONLINE
    SCP --> ONLINE
```

**Sources:** [clearvoice/README.md:32-117](), [clearvoice/demo.py:1-117]()

### Processing Pipeline Architecture

```mermaid
graph LR
    subgraph "Input Layer"
        AUDIO_IN["Audio Files\n(.wav, .mp3, .flac, etc.)"]
        VIDEO_IN["Video Files\n(.avi, .mp4, .mov, .webm)"]
        NUMPY_IN["NumPy Arrays\n(programmatic input)"]
    end
    
    subgraph "ClearVoice Processing"
        DECODE["decode_one_audio_batch()"]
        SEGMENT["Segmentation Logic\n(Long Audio Handling)"]
        OVERLAP["Overlap Processing\n(Quality Preservation)"]
    end
    
    subgraph "Model Implementations"
        FRCRN["FRCRN_SE_16K"]
        MOSS_SE["MossFormer2_SE_48K"]
        MOSS_GAN["MossFormerGAN_SE_16K"]
        MOSS_SS["MossFormer2_SS_16K"]
        MOSS_SR["MossFormer2_SR_48K"]
        AV_TSE["AV_MossFormer2_TSE_16K"]
    end
    
    subgraph "Output Layer"
        ENHANCED["Enhanced Audio"]
        SEPARATED["Separated Speakers"]
        SUPER_RES["Super-Resolution Audio"]
        EXTRACTED["Extracted Target Speaker"]
    end
    
    AUDIO_IN --> DECODE
    VIDEO_IN --> DECODE
    NUMPY_IN --> DECODE
    
    DECODE --> SEGMENT
    SEGMENT --> OVERLAP
    
    OVERLAP --> FRCRN
    OVERLAP --> MOSS_SE
    OVERLAP --> MOSS_GAN
    OVERLAP --> MOSS_SS
    OVERLAP --> MOSS_SR
    OVERLAP --> AV_TSE
    
    FRCRN --> ENHANCED
    MOSS_SE --> ENHANCED
    MOSS_GAN --> ENHANCED
    MOSS_SS --> SEPARATED
    MOSS_SR --> SUPER_RES
    AV_TSE --> EXTRACTED
```

**Sources:** [clearvoice/README.md:88-89](), [clearvoice/demo.py:8-116]()

## Key Components

### Model Initialization and Management

The `ClearVoice` class constructor requires two primary parameters:
- `task`: Specifies the processing task (`'speech_enhancement'`, `'speech_separation'`, `'speech_super_resolution'`, `'target_speaker_extraction'`)
- `model_names`: List of model identifiers corresponding to pre-trained models

Models are automatically downloaded from HuggingFace repositories and cached locally in `./clearvoice/checkpoints/`. If automatic download fails, models can be manually downloaded from ModelScope.

**Sources:** [clearvoice/README.md:21-22](), [clearvoice/README.md:98-99]()

### Input Processing Methods

The `__call__` method supports multiple input modes:

1. **Single File Processing**: Direct file path input
2. **Directory Processing**: Processes all compatible files in a directory
3. **SCP File Processing**: Processes files listed in a script file format
4. **NumPy Array Processing**: Direct array input for programmatic usage

**Sources:** [clearvoice/README.md:100-108](), [clearvoice/demo.py:8-15]()

### Output Management

ClearVoice provides two output modes controlled by the `online_write` parameter:

- `online_write=True`: Automatically saves processed audio to specified output paths during processing
- `online_write=False`: Returns processed audio arrays for programmatic handling, requiring manual saving via the `write()` method

**Sources:** [clearvoice/README.md:115-116](), [clearvoice/demo.py:8-9]()

## Interface Options

### Python API

```python
from clearvoice import ClearVoice

# Initialize for speech enhancement
myClearVoice = ClearVoice(task='speech_enhancement', 
                         model_names=['MossFormer2_SE_48K'])

# Process single file
output_wav = myClearVoice(input_path='input.wav', online_write=False)
myClearVoice.write(output_wav, output_path='output.wav')
```

**Sources:** [clearvoice/README.md:95-102]()

### Web Interface

The platform includes a Streamlit-based web application (`streamlit_app.py`) providing:

- Interactive file upload for audio/video processing
- Model selection interface
- Real-time processing with progress indicators
- VAD (Voice Activity Detection) preprocessing options
- Support for all core ClearVoice tasks

**Sources:** [clearvoice/streamlit_app.py:28-220]()

### Demo Applications

Multiple demonstration scripts showcase different usage patterns:

- `demo.py`: Comprehensive examples for all supported tasks and models
- `demo_with_more_comments.py`: Detailed commented examples
- `demo_Numpy2Numpy.py`: NumPy-to-NumPy processing examples

**Sources:** [clearvoice/README.md:67-87](), [clearvoice/demo.py:1-117]()

## Format Support

### Audio Formats
Supported input formats include `.wav`, `.mp3`, `.flac`, `.ogg`, `.aac`, `.aiff`

### Video Formats  
Supported input formats include `.avi`, `.mp4`, `.mov`, `.webm`

Video processing extracts audio tracks for speech processing while preserving video content in target speaker extraction tasks.

**Sources:** [clearvoice/README.md:88-89](), [clearvoice/demo.py:47-58]()

## Integration Architecture

```mermaid
graph TB
    subgraph "External Access Points"
        HF_DEMO["HuggingFace Space Demo"]
        MS_DEMO["ModelScope Space Demo"]
        PYTHON_API["Python API"]
        STREAMLIT["Streamlit Web App"]
    end
    
    subgraph "ClearVoice Core"
        CV_CLASS["ClearVoice Class"]
        CALL_METHOD["__call__ Method"]
        WRITE_METHOD["write Method"]
    end
    
    subgraph "Model Storage"
        HF_MODELS["HuggingFace Models"]
        MS_MODELS["ModelScope Models"]
        LOCAL_CACHE["Local Checkpoint Cache"]
    end
    
    subgraph "Processing Tasks"
        SE_TASK["speech_enhancement"]
        SS_TASK["speech_separation"] 
        SR_TASK["speech_super_resolution"]
        TSE_TASK["target_speaker_extraction"]
    end
    
    HF_DEMO --> CV_CLASS
    MS_DEMO --> CV_CLASS
    PYTHON_API --> CV_CLASS
    STREAMLIT --> CV_CLASS
    
    CV_CLASS --> CALL_METHOD
    CV_CLASS --> WRITE_METHOD
    
    CV_CLASS -.->|downloads| HF_MODELS
    CV_CLASS -.->|downloads| MS_MODELS
    HF_MODELS --> LOCAL_CACHE
    MS_MODELS --> LOCAL_CACHE
    
    CV_CLASS --> SE_TASK
    CV_CLASS --> SS_TASK
    CV_CLASS --> SR_TASK
    CV_CLASS --> TSE_TASK
```

**Sources:** [clearvoice/README.md:3](), [clearvoice/streamlit_app.py:1-10]()

---

