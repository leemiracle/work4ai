# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)
- [src/voxcpm/__init__.py](src/voxcpm/__init__.py)

</details>



VoxCPM is a **tokenizer-free** Text-to-Speech (TTS) system that directly generates continuous speech representations via an end-to-end **diffusion autoregressive architecture**. By bypassing discrete tokenization, it achieves highly natural, expressive synthesis and studio-quality output. [README.md:37-39]()

The latest iteration, **VoxCPM2**, scales the architecture to **2 billion parameters**, trained on over 2 million hours of multilingual data. It introduces advanced features like natural language **Voice Design**, **Controllable Voice Cloning**, and native **48kHz** audio output. [README.md:39-40]()

## Key Features

*   🌍 **30-Language Support**: Direct synthesis for 30 global languages and 9 Chinese dialects without requiring explicit language tags. [README.md:43-43](), [README.md:52-56]()
*   🎨 **Voice Design**: Create novel voices using natural language descriptions (e.g., gender, age, tone) directly in the text prompt. [README.md:44-44](), [README.md:143-155]()
*   🎛️ **Controllable Cloning**: Clone a voice from a short reference clip while adjusting emotion, pace, or style via text instructions. [README.md:45-45](), [README.md:157-176]()
*   🎙️ **Ultimate Cloning**: Seamlessly continue a reference audio clip, preserving every vocal nuance, timbre, and rhythm. [README.md:46-46](), [README.md:178-190]()
*   🔊 **48kHz High-Fidelity**: Native studio-quality output via an asymmetric `AudioVAEV2` design that includes built-in super-resolution. [README.md:47-47]()
*   ⚡ **High Performance**: Real-time streaming with an RTF as low as ~0.3 on consumer GPUs (RTX 4090), and ~0.13 when using optimized serving backends. [README.md:49-49]()

**Sources**: [README.md:37-56]()

## System Architecture

VoxCPM2 utilizes a sophisticated four-stage pipeline that bridges the gap between natural language processing and high-fidelity audio synthesis.

### High-Level Component Interaction

This diagram illustrates how user-facing classes interact with the underlying neural network entities defined in the codebase.

```mermaid
graph TB
    subgraph "Interface Layer"
        VoxCPM["VoxCPM Class<br/>src/voxcpm/core.py"]
    end

    subgraph "Orchestration Layer"
        VoxCPM2Model["VoxCPM2Model<br/>src/voxcpm/model/voxcpm2.py"]
        VoxCPMModel["VoxCPMModel (v1/1.5)<br/>src/voxcpm/model/voxcpm.py"]
    end

    subgraph "Neural Backbone (Code Entities)"
        MiniCPM["MiniCPMModel<br/>src/voxcpm/modules/minicpm.py"]
        AudioVAE["AudioVAEV2<br/>src/voxcpm/model/audio_vae.py"]
        LocDiT["VoxCPMLocDiTV2<br/>src/voxcpm/modules/locdit.py"]
        LocEnc["VoxCPMLocEnc<br/>src/voxcpm/modules/locenc.py"]
    end

    subgraph "Support Utilities"
        Normalizer["TextNormalizer<br/>src/voxcpm/utils/text_normalize.py"]
        Denoiser["ZipEnhancer<br/>src/voxcpm/zipenhancer.py"]
    end

    VoxCPM -->|Init/Load| VoxCPM2Model
    VoxCPM -->|normalize| Normalizer
    VoxCPM -->|denoise| Denoiser
    
    VoxCPM2Model -->|base_lm| MiniCPM
    VoxCPM2Model -->|diffusion_model| LocDiT
    VoxCPM2Model -->|local_encoder| LocEnc
    VoxCPM2Model -->|vae| AudioVAE
```

**Sources**: [src/voxcpm/core.py:100-130](), [src/voxcpm/__init__.py:1-5](), [README.md:99-116]()

### Data Flow Pipeline (Text to 48kHz Audio)

The flow of data through the system involves transforming text and optional reference audio into high-resolution waveforms.

```mermaid
flowchart LR
    subgraph "Input"
        T["Input Text<br/>(with style tags)"]
        R["Ref Audio<br/>(16kHz)"]
    end

    subgraph "Encoding"
        TN["TextNormalizer.normalize"]
        VAE_E["AudioVAEV2.encode"]
        LE["VoxCPMLocEnc"]
    end

    subgraph "Inference Engine"
        LM["MiniCPMModel<br/>(base_lm)"]
        DIT["VoxCPMLocDiTV2<br/>(diffusion_model)"]
    end

    subgraph "Synthesis"
        VAE_D["AudioVAEV2.decode<br/>(Super-resolution)"]
        OUT["48kHz Audio"]
    end

    T --> TN --> LM
    R --> VAE_E --> LE --> LM
    LM --> DIT
    DIT --> VAE_D --> OUT
```

**Sources**: [README.md:37-49](), [README.md:180-190](), [src/voxcpm/core.py:199-205]()

## Core Components

### 1. Language Model Backbone
VoxCPM uses a **MiniCPM-4** architecture as its foundation. In `VoxCPM2Model`, this acts as the `base_lm` that processes text and prompt audio features to generate a latent semantic representation. It utilizes Grouped-Query Attention (GQA) and LongRoPE for extended context handling. [README.md:39-39]()

### 2. Audio VAE (V2)
The `AudioVAEV2` class implements an asymmetric encoder-decoder. While the encoder processes 16kHz audio (typically for reference prompts), the decoder is designed to output 48kHz audio directly. This eliminates the need for a separate vocoder or upsampler. [README.md:47-47]()

### 3. Local Diffusion Transformer (LocDiT)
The `VoxCPMLocDiTV2` module performs Conditional Flow Matching (CFM) to generate continuous audio latents. It is "local" because it operates on patches of the audio representation, allowing for efficient, high-quality generation controlled by the LM's hidden states. [README.md:37-37]()

### 4. Text Processing & Enhancement
*   **`TextNormalizer`**: Handles multilingual text cleaning and Chinese dialect normalization. [README.md:43-43]()
*   **`ZipEnhancer`**: An optional denoiser integrated via the `VoxCPM` class (when `load_denoiser=True`) to clean noisy reference audio before cloning. [README.md:105-105]()

## Comparison of Model Versions

| Feature | VoxCPM-0.5B | VoxCPM1.5 | VoxCPM2 (Latest) |
| :--- | :--- | :--- | :--- |
| **Parameters** | 0.5B | 0.5B | 2.0B |
| **Sample Rate** | 16kHz | 16kHz | 48kHz |
| **Languages** | 2 (ZH, EN) | 2 (ZH, EN) | 30 |
| **Voice Design** | No | No | Yes |
| **Cloning** | Ultimate | Ultimate | Controllable + Ultimate |
| **Architecture** | v1 | v1.5 (SFT/LoRA) | v2 (Tokenizer-free) |

**Sources**: [README.md:39-40](), [README.md:59-62]()

## Getting Started
To begin using VoxCPM, refer to the following pages:
*   [Installation](Installation) — Environment setup and dependencies.
*   [Quick Start Guide](Quick-Start-Guide) — Basic synthesis and cloning examples.
*   [Python API](Python-API) — Detailed documentation of the `VoxCPM` class and its methods.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of how to begin using VoxCPM, including installation prerequisites, usage modes, and the basic workflow for speech synthesis. For detailed installation instructions, see [Installation](#2.1). For hands-on examples, see [Quick Start Guide](#2.2). For information on choosing between model versions, see [Model Versions](#2.3).

For architectural details and component explanations, see [Architecture](#5).

---

## What is VoxCPM

VoxCPM is a **tokenizer-free** text-to-speech (TTS) system that generates speech in continuous space via an end-to-end **diffusion autoregressive architecture**. By bypassing discrete tokenization, it achieves highly natural and expressive synthesis [README.md:37]().

The system provides four flagship capabilities in its latest version (**VoxCPM2**):

1.  **30-Language Multilingual Support** — Direct synthesis across 30 languages and various Chinese dialects [README.md:43, 52-55]().
2.  **Voice Design** — Create new voices from natural-language descriptions (e.g., gender, age, tone) without reference audio [README.md:44]().
3.  **Controllable Voice Cloning** — Clone a voice from a reference clip while using style guidance to steer emotion or pace [README.md:45]().
4.  **Ultimate Cloning** — Faithfully reproduce every vocal nuance, including rhythm and style, by providing both audio and its transcript [README.md:46]().

**Sources:** [README.md:37-55]()

---

## Usage Modes

VoxCPM provides four distinct interfaces for speech synthesis:

| Interface | Entry Point | Use Case | Documentation |
|-----------|-------------|----------|---------------|
| **Python API** | `VoxCPM.from_pretrained()` | Programmatic integration, application development | [Python API](#3.1) |
| **Command Line** | `voxcpm` command | Batch processing, scripting, CLI-based design/cloning | [Command Line Interface](#3.2) |
| **Web Interface** | `app.py` Gradio demo | Interactive experimentation, Voice Design UI | [Web Demo](#3.3) |
| **Production** | `Nano-vLLM-VoxCPM` | High-throughput serving, concurrent requests | [Production Deployment](#3.4) |

### Python API
The primary programmatic interface is the `VoxCPM` class. It features `generate()` for standard synthesis and `generate_streaming()` for low-latency applications [README.md:108, 145]().

### Command Line Interface
The CLI tool `voxcpm` (mapped to `voxcpm.cli:main`) allows for rapid execution of voice design and cloning tasks without writing Python code [pyproject.toml:67]().

### Web Demo
A Gradio-based interface provides three generation modes: **Voice Design**, **Controllable Cloning**, and **Ultimate Cloning**. It integrates ASR for automatic prompt transcription [README.md:49, 72]().

**Sources:** [README.md:68-74](), [pyproject.toml:67]()

---

## System Entry Points and Code Mapping

The following diagram maps user-facing interfaces to their corresponding code entities:

```mermaid
graph TB
    subgraph "User Actions"
        UserPython["Python Script:<br/>import voxcpm"]
        UserCLI["Command Line:<br/>voxcpm design --text ..."]
        UserWeb["Browser:<br/>http://localhost:7860"]
    end
    
    subgraph "Entry Points"
        CoreAPI["VoxCPM class<br/>voxcpm.core"]
        CLIEntry["CLI main()<br/>voxcpm.cli:main"]
        WebApp["Gradio Interface<br/>app.py"]
    end
    
    subgraph "Core Methods"
        FromPretrained["VoxCPM.from_pretrained()<br/>Loads Model Weights"]
        Generate["VoxCPM.generate()<br/>Supports reference_wav_path"]
        GenerateStream["VoxCPM.generate_streaming()<br/>Chunk-based output"]
    end
    
    subgraph "Model Components"
        VoxCPM2Model["VoxCPM2Model<br/>src/voxcpm/model/voxcpm2_model.py"]
        TextNorm["TextNormalizer<br/>src/voxcpm/utils/text_normalize.py"]
        ZipEnhancer["ZipEnhancer<br/>src/voxcpm/utils/zipenhancer.py"]
    end
    
    UserPython --> CoreAPI
    UserCLI --> CLIEntry
    UserWeb --> WebApp
    
    CLIEntry --> CoreAPI
    WebApp --> CoreAPI
    
    CoreAPI --> FromPretrained
    CoreAPI --> Generate
    CoreAPI --> GenerateStream
    
    FromPretrained --> VoxCPM2Model
    Generate --> VoxCPM2Model
    Generate --> TextNorm
    Generate --> ZipEnhancer
```

**Sources:** [README.md:100-145](), [pyproject.toml:67](), [pyproject.toml:75-80]()

---

## Basic Workflow

The typical workflow for using VoxCPM follows these stages:

```mermaid
graph LR
    Install["1. Install Package<br/>pip install voxcpm"]
    Download["2. Download Models<br/>VoxCPM2 (2B)"]
    Import["3. Load Model<br/>VoxCPM.from_pretrained()"]
    Prepare["4. Input Text/Prompt<br/>(Voice Design) or wav"]
    Generate["5. Synthesis<br/>48kHz Audio Output"]
    Save["6. Save Output<br/>soundfile.write()"]
    
    Install --> Download
    Download --> Import
    Import --> Prepare
    Prepare --> Generate
    Generate --> Save
```

### Stage 1: Installation
Install the VoxCPM package via pip. Requirements include Python ≥ 3.10, PyTorch ≥ 2.5.0, and CUDA ≥ 12.0 [README.md:89-93]().

### Stage 2: Model Selection
VoxCPM2 (2B parameters) is the recommended version for multilingual tasks and Voice Design. Older versions (1.5 and 0.5B) are available for lower resource requirements [README.md:59-62]().

### Stage 3: Model Loading
```python
from voxcpm import VoxCPM
model = VoxCPM.from_pretrained("openbmb/VoxCPM2")
```
This initializes the model using the **MiniCPM-4** backbone [README.md:39, 103]().

### Stage 4: Input Preparation
- **Voice Design**: Use natural language descriptions within the text or via the design API [README.md:44]().
- **Voice Cloning**: Provide a `reference_wav_path` for controllable or ultimate cloning [README.md:45-46]().

### Stage 5: Speech Generation
VoxCPM2 generates **48kHz** studio-quality audio. It uses an asymmetric AudioVAE V2 that performs internal super-resolution from 16kHz reference audio [README.md:47]().

**Sources:** [README.md:39-47, 89-145](), [pyproject.toml:26-31]()

---

## Inference Pipeline: Input to Output

The following diagram traces the data flow through the components of **VoxCPM2**:

```mermaid
graph TB
    subgraph "User Inputs"
        TargetText["text: str<br/>(Includes Design tags)"]
        RefWav["reference_wav_path: str<br/>(For Cloning)"]
        CFGValue["cfg_value: float"]
    end
    
    subgraph "VoxCPM Orchestration"
        TextNorm["TextNormalizer<br/>Multilingual normalization"]
        ZipEnhancer["ZipEnhancer<br/>Denoising & Normalization"]
        InvokeTTS["VoxCPM2Model.inference()"]
    end
    
    subgraph "VoxCPM2Model Architecture"
        LocEnc["VoxCPMLocEnc<br/>Audio feature encoding"]
        MiniCPM["MiniCPM-4 Backbone<br/>2B Language Model"]
        LocDiT["LocDiTV2<br/>Flow Matching Decoder"]
        AudioVAE["AudioVAE V2<br/>48kHz Super-Res Decoder"]
    end
    
    subgraph "Output"
        Waveform["48kHz Audio"]
    end
    
    TargetText --> TextNorm
    TextNorm --> InvokeTTS
    RefWav --> ZipEnhancer
    ZipEnhancer --> InvokeTTS
    CFGValue --> InvokeTTS
    
    InvokeTTS --> LocEnc
    InvokeTTS --> MiniCPM
    MiniCPM --> LocDiT
    LocEnc --> LocDiT
    LocDiT --> AudioVAE
    AudioVAE --> Waveform
```

**Sources:** [README.md:39-47](), [pyproject.toml:36]()

---

## Prerequisites and Dependencies

### Core Requirements
- **Python**: ≥ 3.10 [pyproject.toml:26]()
- **PyTorch/TorchAudio**: ≥ 2.5.0 [pyproject.toml:28-29]()
- **CUDA**: ≥ 12.0 [README.md:93]()

### Key Libraries
- **Transformers**: Architecture backbone [pyproject.toml:31]()
- **WeText**: Text normalization for multilingual support [pyproject.toml:36]()
- **SoundFile/Librosa**: Audio processing and I/O [pyproject.toml:44-45]()

**Sources:** [pyproject.toml:26-52](), [README.md:93]()

---

## Hardware Requirements

### Performance Reference (NVIDIA RTX 4090)
- **Real-Time Factor (RTF)**: ~0.3 for standard inference [README.md:49]().
- **Accelerated RTF**: ~0.13 when using **Nano-vLLM** or **vLLM-Omni** [README.md:49]().

### Memory
- **VoxCPM2 (2B)**: Requires 12GB+ VRAM for comfortable inference.
- **VoxCPM-0.5B**: Suitable for lower resource devices [README.md:62]().

**Sources:** [README.md:49, 62]()

---

## Next Steps

1.  **[Installation](#2.1)** — Detailed setup for different environments.
2.  **[Quick Start Guide](#2.2)** — Code snippets for all cloning and design modes.
3.  **[Model Versions](#2.3)** — Choosing between 2B, 1.5, and 0.5B models.
4.  **[Text Input Modes](#4.2)** — Understanding how to use control instructions and multilingual text.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides detailed instructions for installing VoxCPM and its dependencies. It covers system requirements, installation methods, and dependency architecture. VoxCPM 2 introduces higher requirements for performance, specifically targeting **Python ≥ 3.10**, **PyTorch ≥ 2.5.0**, and **CUDA ≥ 12.0**.

## System Requirements

VoxCPM requires a modern Python environment and specific hardware acceleration to handle its 2B+ parameter models and 48kHz audio synthesis.

### Python Version Support
- **Minimum**: Python 3.10 [pyproject.toml:26-26]()
- **Supported**: Python 3.10, 3.11 [pyproject.toml:23-25]()
- **Platform**: OS Independent (Linux, Windows, macOS) [pyproject.toml:21-21]()

### Hardware and Driver Requirements
- **GPU**: NVIDIA GPU with **CUDA 12.0+** is required for PyTorch 2.5.0 compatibility.
- **Memory**: 16GB+ VRAM recommended for VoxCPM2 (2B parameters).
- **Storage**: ~10GB for model weights and supporting models (ZipEnhancer, ASR).

Sources: [pyproject.toml:21-31]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

The standard installation method fetches the package and its extensive dependency tree from PyPI.

```bash
pip install voxcpm
```

This command installs the core `voxcpm` package and registers the `voxcpm` CLI entry point via `voxcpm.cli:main` [pyproject.toml:67-67]().

**Installation Flow and Dependency Mapping**

```mermaid
flowchart TD
    subgraph "Entry_Points"
        PI["pip_install_voxcpm"]
        CLI["voxcpm.cli:main"]
    end

    subgraph "Core_Dependencies_pyproject.toml"
        PT["torch>=2.5.0"]
        TA["torchaudio>=2.5.0"]
        TC["torchcodec"]
        TR["transformers>=4.36.2"]
        WT["wetext_Text_Normalization"]
        MS["modelscope>=1.22.0"]
        GR["gradio>=6,<7"]
    end

    subgraph "Internal_Logic_Space"
        TN["TextNormalizer"]
        ZE["ZipEnhancer"]
        VM["VoxCPM2Model"]
    end

    PI --> PT
    PI --> TA
    PI --> TR
    PI --> WT
    PI --> MS
    PI --> GR

    WT --> TN
    MS --> ZE
    PT --> VM
    TR --> VM
    
    PI -.-> CLI
```
Sources: [pyproject.toml:27-52](), [pyproject.toml:67-67]()

### Method 2: Installation from Source

For developers or those needing the latest features, install directly from the repository:

```bash
git clone https://github.com/OpenBMB/VoxCPM.git
cd VoxCPM
pip install -e .
```

The build system utilizes `setuptools_scm` for dynamic versioning and expects the source code in the `src` directory [pyproject.toml:1-3](), [pyproject.toml:75-80](), [pyproject.toml:82-83]().

### Method 3: Development Environment

To include tools for testing and linting, use the `dev` optional dependency:

```bash
pip install -e ".[dev]"
```

**Development Toolset**
| Tool | Package | Version |
| :--- | :--- | :--- |
| Testing | `pytest` | `>=6.0` |
| Coverage | `pytest-cov` | `>=2.0` |
| Formatting | `black` | `>=21.0` |
| Linting | `flake8` | `>=3.8` |
| Hooks | `pre-commit` | `>=2.0` |

Sources: [pyproject.toml:54-61]()

## Dependency Architecture

VoxCPM bridges natural language processing with high-fidelity audio synthesis. This requires a multi-layered dependency stack.

### Data Flow and Code Entity Association

The following diagram maps high-level system requirements to specific code entities and their underlying library dependencies defined in `pyproject.toml`.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Input["Text_Input"]
        Norm["Text_Normalization"]
    end

    subgraph "Code_Entity_Space"
        TNorm["voxcpm.utils.text_normalize.TextNormalizer"]
        VModel["voxcpm.model.VoxCPM2Model"]
        VCore["voxcpm.core.VoxCPM"]
    end

    subgraph "Library_Dependencies"
        WText["wetext"]
        Inflect["inflect"]
        Pytorch["torch/torchaudio"]
        Trans["transformers"]
    end

    Input --> TNorm
    TNorm --> WText
    TNorm --> Inflect
    
    VCore --> VModel
    VModel --> Pytorch
    VModel --> Trans
    
    Norm -- "Handled_by" --> TNorm
```
Sources: [pyproject.toml:27-36](), [pyproject.toml:67-67]()

### Key Dependency Roles

1.  **Text Processing**: `wetext` and `inflect` are critical for the text normalization pipeline [pyproject.toml:34-36]().
2.  **Model Backbone**: `transformers` (≥ 4.36.2) provides the foundation for the Language Model components [pyproject.toml:31-31]().
3.  **Audio I/O**: `torchaudio`, `soundfile`, and `librosa` manage high-fidelity waveform loading and saving [pyproject.toml:29-29](), [pyproject.toml:44-45]().
4.  **UI/Demo**: `gradio` (v6+) powers the web interface for Voice Design and Cloning [pyproject.toml:33-33]().
5.  **Data Handling**: `datasets` (v3+) and `huggingface-hub` manage model weights and training data manifests [pyproject.toml:38-39]().

## Verification

After installation, verify the environment and core components:

### Environment Check
```python
import torch
import voxcpm

print(f"PyTorch Version: {torch.__version__}") # Should be >= 2.5.0
print(f"CUDA Available: {torch.cuda.is_available()}") # Should be True
```
Sources: [pyproject.toml:28-28]()

### CLI Verification
Verify that the `voxcpm` command is correctly registered in the path:
```bash
voxcpm --help
```
Sources: [pyproject.toml:67-67]()

## Troubleshooting

- **CUDA Version Mismatch**: If `torch.cuda.is_available()` returns `False`, ensure your NVIDIA drivers support CUDA 12.0+ as required by PyTorch 2.5.0 [pyproject.toml:28-28]().
- **Dependency Conflicts**: If using `uv`, refer to `uv.lock` for the locked dependency resolution [uv.lock:1-10]().
- **Build Errors**: Ensure `setuptools >= 64` and `setuptools_scm >= 8` are present in your environment before installing from source [pyproject.toml:1-3]().

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/example.wav](examples/example.wav)
- [examples/reference_speaker.wav](examples/reference_speaker.wav)
- [src/voxcpm/core.py](src/voxcpm/core.py)

</details>



This page demonstrates the basic usage of VoxCPM2 for speech synthesis, voice design, voice cloning (controllable and ultimate), and streaming generation through the Python API and CLI.

VoxCPM2 introduces a **2B** parameter architecture supporting **30 languages**, **48kHz** output, and a new **Voice Design** capability that allows creating voices from natural language descriptions [README.md:37-53]().

---

## Python API Quick Start

The Python API provides programmatic access via the `VoxCPM` class defined in `src/voxcpm/core.py`.

### 🗣️ Basic Text-to-Speech & Voice Design

In VoxCPM2, you can design a voice by providing a description in parentheses at the start of the text string. This description steers the model's internal representation of voice characteristics like gender, age, and tone [README.md:44-45]().

```python
from voxcpm import VoxCPM
import soundfile as sf

# Load VoxCPM2 (auto-downloads from Hugging Face)
model = VoxCPM.from_pretrained(
    "openbmb/VoxCPM2", 
    load_denoiser=False
)

# Voice Design: Describe the voice in parentheses
text = "(A young woman, gentle and sweet voice) Hello, welcome to VoxCPM2!"

wav = model.generate(
    text=text,
    cfg_value=2.0,
    inference_timesteps=10,
)

# Save 48kHz output
sf.write("voice_design.wav", wav, model.tts_model.sample_rate)
```

**Sources:** [README.md:97-116](), [src/voxcpm/core.py:14-118]()

### 🎛️ Controllable Voice Cloning

This mode uses a `reference_wav_path` for timbre but allows style control via text instructions in parentheses. The model extracts speaker characteristics from the reference while following the prosody described in the text [README.md:45-45]().

```python
wav = model.generate(
    text="(slightly faster, cheerful tone) This is a cloned voice with style control.",
    reference_wav_path="path/to/voice.wav", # Clones this timbre
    cfg_value=2.0,
    inference_timesteps=10,
)
sf.write("controllable_clone.wav", wav, model.tts_model.sample_rate)
```

**Sources:** [README.md:141-146](), [src/voxcpm/core.py:165-168]()

### 🎙️ Ultimate Cloning

To reproduce every nuance (timbre, rhythm, emotion) exactly as a continuation of a reference, provide both the audio (`prompt_wav_path`) and its transcript (`prompt_text`). This mode effectively "completes" the speech from the provided prompt [README.md:46-46]().

```python
wav = model.generate(
    text="The model will continue speaking in the exact style of the prompt.",
    prompt_wav_path="path/to/reference.wav",
    prompt_text="This is the transcript of the reference audio.",
)
sf.write("ultimate_clone.wav", wav, model.tts_model.sample_rate)
```

**Sources:** [README.md:148-161](), [src/voxcpm/core.py:163-164]()

### ⚡ Streaming Generation

The `generate_streaming` method returns a generator that yields audio chunks as they are produced by the diffusion process, significantly reducing time-to-first-audio [src/voxcpm/core.py:183-184]().

```python
import numpy as np

chunks = []
for chunk in model.generate_streaming(
    text="Streaming allows for real-time synthesis.",
    inference_timesteps=10
):
    # 'chunk' is a numpy array of audio samples
    chunks.append(chunk)

full_wav = np.concatenate(chunks)
```

**Sources:** [README.md:163-174](), [src/voxcpm/core.py:183-206]()

---

## Code Entity Space: API Workflow

The following diagram bridges the natural language concepts to the specific classes and methods in the codebase, showing how `VoxCPM` orchestrates the underlying model.

```mermaid
flowchart TD
    subgraph "Entry Point"
        API["VoxCPM (core.py)"]
    end

    subgraph "Initialization Logic"
        API -- "from_pretrained()" --> Factory["snapshot_download()"]
        Factory --> Constructor["VoxCPM.__init__()"]
        Constructor -- "arch=='voxcpm2'" --> V2["VoxCPM2Model.from_local()"]
        Constructor -- "arch=='voxcpm'" --> V1["VoxCPMModel.from_local()"]
    end

    subgraph "Generation Methods"
        API -- "generate()" --> GenInternal["_generate(streaming=False)"]
        API -- "generate_streaming()" --> GenInternal
        
        GenInternal -- "reference_wav_path" --> Mode1["Controllable Cloning"]
        GenInternal -- "prompt_wav_path + prompt_text" --> Mode2["Ultimate Cloning"]
        GenInternal -- "text only / (desc) text" --> Mode3["TTS / Voice Design"]
    end

    subgraph "Model Execution"
        GenInternal --> Infer["VoxCPM2Model._inference()"]
        Infer --> LM["MiniCPMModel (base_lm)"]
        Infer --> DiT["VoxCPMLocDiTV2"]
        Infer --> VAE["AudioVAEV2.decode()"]
    end
```

**Sources:** [src/voxcpm/core.py:14-118](), [src/voxcpm/core.py:160-244](), [src/voxcpm/model/voxcpm2.py:10-40]()

---

## Command Line Interface (CLI)

VoxCPM provides a unified CLI for batch processing and various cloning modes. The CLI handles text normalization and model loading automatically.

| Feature | Command Example |
| :--- | :--- |
| **Basic TTS** | `voxcpm --text "Hello world" --output out.wav` |
| **Voice Design** | `voxcpm --text "(Old man voice) Hello" --output design.wav` |
| **Controllable** | `voxcpm --text "Style test" --reference-audio ref.wav --output clone.wav` |
| **Ultimate** | `voxcpm --text "Target" --prompt-audio ref.wav --prompt-text "Source" --output ult.wav` |
| **Batch** | `voxcpm --input texts.txt --output-dir ./results` |

**Sources:** [README.md:178-220]()

---

## Data Flow: Text to 48kHz Audio

This diagram tracks the transformation of data from input strings to the final high-fidelity waveform, highlighting the 16kHz to 48kHz super-resolution inherent in `AudioVAEV2` [README.md:47-47]().

```mermaid
flowchart LR
    Input["Input Text / (Description)"] --> Normalizer["TextNormalizer (text_normalize.py)"]
    Normalizer --> Tokenizer["LlamaTokenizer"]
    
    subgraph "Prompt Processing"
        RefAudio["Reference Audio (16kHz)"] --> Zip["ZipEnhancer (Denoise)"]
        Zip --> Enc["VoxCPMLocEnc (Local Encoder)"]
    end

    Tokenizer --> LM["base_lm (MiniCPM-4)"]
    Enc --> LM
    
    LM --> DiT["VoxCPMLocDiTV2 (Diffusion)"]
    DiT --> Latents["Latent Space"]
    
    Latents --> VAE["AudioVAEV2 Decoder"]
    VAE --> Output["48kHz Waveform"]
```

**Sources:** [src/voxcpm/core.py:160-250](), [README.md:37-47]()

---

## Key Parameters Reference

The `generate` and `generate_streaming` methods accept several parameters to control the trade-off between speed and quality.

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `cfg_value` | 2.0 | Classifier-Free Guidance. Higher values (e.g., 3.0) improve adherence to voice design descriptions but may reduce prosody naturalness [src/voxcpm/core.py:173-173](). |
| `inference_timesteps` | 10 | Diffusion steps. 5-10 is recommended for real-time speed, while 20+ offers maximum quality [README.md:111-111](). |
| `reference_wav_path` | None | (VoxCPM2 Only) Path to audio for controllable cloning. Timbre is extracted from this file [src/voxcpm/core.py:165-165](). |
| `prompt_wav_path` | None | Path to audio for ultimate cloning (continuation) [src/voxcpm/core.py:163-163](). |
| `prompt_text` | None | Transcript for `prompt_wav_path`. Required for ultimate cloning mode [src/voxcpm/core.py:164-164](). |
| `seed` | None | Random seed for reproducibility of the diffusion process [src/voxcpm/core.py:175-175](). |

**Sources:** [src/voxcpm/core.py:162-180](), [README.md:108-112]()

---

# Page: Model Versions

# Model Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)

</details>



This document compares the available VoxCPM model versions: **VoxCPM2** (latest), **VoxCPM1.5**, and **VoxCPM-0.5B**. It explains the technical differences in audio quality, token rates, model parameters, and capabilities.

---

## Version Overview

VoxCPM has evolved from a 16kHz bilingual system to a 48kHz multilingual powerhouse with creative voice design capabilities. The transition from v1.5 to v2 represents a significant jump in parameter count and language coverage.

| Feature | VoxCPM-0.5B | VoxCPM1.5 | VoxCPM2 (Latest) |
|---------|-------------|-----------|------------------|
| **Release Date** | Sept 2025 | Dec 2025 | April 2026 |
| **Parameters** | 640M | 800M | 2B |
| **Languages** | 2 (ZH, EN) | 2 (ZH, EN) | 30 + 9 Dialects |
| **Output Rate** | 16kHz | 44.1kHz | 48kHz |
| **LM Token Rate** | 12.5Hz | 6.25Hz | 6.25Hz |
| **Patch Size** | 2 | 4 | 4 |
| **Voice Design** | ❌ | ❌ | ✅ (Natural Language) |
| **Cloning Modes** | Ultimate | Ultimate | Controllable & Ultimate |
| **Backbone** | MiniCPM-4 | MiniCPM-4 | MiniCPM-4 |

**Sources:** [README.md:39-56](), [README.md:59-62](), [README_zh.md:39-56]()

---

## VoxCPM2 (Latest)

### Technical Specifications
VoxCPM2 is a **2B** parameter model trained on over 2 million hours of multilingual speech data. It introduces a major architectural shift to support 30 languages and high-fidelity 48kHz output. [README.md:39-40]()

**Core Architecture:**
- **Model Parameters:** 2B total.
- **AudioVAE V2:** Asymmetric design that accepts 16kHz reference audio and directly outputs 48kHz studio-quality audio via built-in super-resolution. [README.md:47]()
- **LM Token Rate:** 6.25Hz (tokens per second). [README.md:49]()
- **Patch Size:** 4 (for `LocEnc` and `LocDiT` modules).
- **Real-Time Factor:** ~0.3 on RTX 4090 (standard), ~0.13 with Nano-vLLM or vLLM-Omni acceleration. [README.md:49]()

### Key Capabilities
1. **Voice Design:** Create voices from text descriptions like `"(Young woman, gentle and sweet voice)"`. [README.md:44](), [README_zh.md:143-155]()
2. **Controllable Cloning:** Clone a timbre from `reference_wav_path` while steering style (emotion, pace) via text instructions. [README.md:45](), [README_zh.md:157-176]()
3. **Ultimate Cloning:** High-fidelity continuation of a reference prompt (`prompt_wav_path` and `prompt_text`). [README.md:46](), [README_zh.md:178-190]()
4. **Multilingualism:** Native support for 30 languages and 9 Chinese dialects (Sichuan, Cantonese, Wu, etc.). [README.md:52-55](), [README_zh.md:52-56]()

**Sources:** [README.md:39-50](), [README_zh.md:39-50]()

---

## VoxCPM1.5

### Technical Specifications
VoxCPM1.5 was the first version to optimize the token rate for efficiency while upgrading to high-fidelity audio (44.1kHz).

- **Parameters:** 800M.
- **AudioVAE:** 44.1kHz sampling rate.
- **LM Token Rate:** 6.25Hz (Patch Size 4).
- **Primary Use:** High-quality bilingual (ZH/EN) "Ultimate Cloning" where exact rhythm and emotion preservation are required with a lower parameter count than v2.

**Sources:** [README.md:60](), [README_zh.md:62]()

---

## VoxCPM-0.5B

### Technical Specifications
The original release, optimized for speed and standard 16kHz workflows.

- **Parameters:** 640M.
- **AudioVAE:** 16kHz sampling rate.
- **LM Token Rate:** 12.5Hz (Patch Size 2).
- **Primary Use:** Lightweight applications or legacy 16kHz pipelines.

**Sources:** [README.md:62](), [README_zh.md:64]()

---

## Architecture Evolution Diagram

This diagram shows how the relationship between the Language Model (LM) and the local modules changed to accommodate different token rates and audio qualities across versions.

**VoxCPM Architecture Versions**
```mermaid
graph TD
    subgraph V2["VoxCPM2 (2B - 48kHz)"]
        V2_VAE["AudioVAEV2<br/>48kHz Output"]
        V2_LocEnc["VoxCPMLocEnc<br/>patch_size=4"]
        V2_LM["MiniCPMModel<br/>2B Backbone"]
        V2_DiT["VoxCPMLocDiTV2<br/>6.25Hz Token Rate"]
        
        V2_VAE -- "16kHz Latents" --> V2_LocEnc
        V2_LocEnc -- "Semantic Context" --> V2_LM
        V2_LM -- "Hidden States" --> V2_DiT
        V2_DiT -- "Flow Matching" --> V2_VAE
    end

    subgraph V15["VoxCPM1.5 (800M - 44.1kHz)"]
        V15_VAE["AudioVAE<br/>44.1kHz Output"]
        V15_LocEnc["LocEnc<br/>patch_size=4"]
        V15_LM["MiniCPMModel<br/>800M Backbone"]
        V15_DiT["LocDiT<br/>6.25Hz Token Rate"]
        
        V15_VAE --> V15_LocEnc --> V15_LM --> V15_DiT --> V15_VAE
    end

    subgraph V05["VoxCPM-0.5B (640M - 16kHz)"]
        V05_VAE["AudioVAE<br/>16kHz Output"]
        V05_LocEnc["LocEnc<br/>patch_size=2"]
        V05_LM["MiniCPMModel<br/>640M Backbone"]
        V05_DiT["LocDiT<br/>12.5Hz Token Rate"]
        
        V05_VAE --> V05_LocEnc --> V05_LM --> V05_DiT --> V05_VAE
    end
```
**Sources:** [README.md:39-49](), [README_zh.md:39-49]()

---

## Model Loading and Entity Mapping

The `VoxCPM` class acts as a factory, mapping model versions to specific implementation classes and handling the initialization of the underlying components.

**Code Entity Mapping**
```mermaid
graph LR
    API["VoxCPM.from_pretrained()"]
    
    API -->|"openbmb/VoxCPM2"| V2_Class["VoxCPM2Model<br/>(src/voxcpm/model/voxcpm2.py)"]
    API -->|"openbmb/VoxCPM1.5"| V1_Class["VoxCPMModel<br/>(src/voxcpm/model/voxcpm.py)"]
    
    V2_Class --> V2_Comp["Components:<br/>- base_lm<br/>- residual_lm<br/>- feat_encoder<br/>- feat_dit"]
    V1_Class --> V1_Comp["Components:<br/>- base_lm<br/>- residual_lm<br/>- feat_encoder<br/>- feat_dit"]

    subgraph Internal["Model Backbone"]
        V2_Comp --> LM["MiniCPMModel"]
        V1_Comp --> LM
    end
```
**Sources:** [README.md:103-106](), [README.md:128-130](), [README_zh.md:105-108]()

---

## Which Version to Use?

### Choose VoxCPM2 When:
- You need **30-language support** or Chinese dialects. [README.md:52-55]()
- You want to use **Voice Design** (generating voices from descriptions). [README.md:44]()
- You need **48kHz studio quality** output. [README.md:47]()
- You require **Controllable Cloning** (adjusting speed/emotion of a cloned voice). [README.md:45]()

### Choose VoxCPM1.5 When:
- You are doing **Ultimate Cloning** in English or Chinese and want a smaller memory footprint than the 2B model. [README.md:60]()
- You have custom **LoRA adapters** trained specifically for the 1.5 architecture. [README.md:60]()

### Choose VoxCPM-0.5B When:
- You are running on **resource-constrained hardware** (low VRAM).
- You strictly require **16kHz output** for legacy telecommunication systems. [README.md:62]()

**Sources:** [README.md:39-50](), [README.md:59-62](), [README_zh.md:39-50]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [src/voxcpm/cli.py](src/voxcpm/cli.py)
- [src/voxcpm/core.py](src/voxcpm/core.py)

</details>



## Purpose and Scope

This page provides an overview of the primary ways to interact with VoxCPM for text-to-speech synthesis, voice design, and voice cloning. VoxCPM offers a high-level Python API for programmatic control, a command-line interface (CLI) for shell-based workflows, a Gradio-based Web Demo for interactive exploration, and high-throughput production serving via Nano-vLLM.

For detailed documentation of each interface:
- **[Python API](#3.1)** — Document `VoxCPM` class, `from_pretrained`, `generate`, `generate_streaming` methods, LoRA API, and parameters.
- **[Command Line Interface](#3.2)** — Document `voxcpm` CLI tool including `design`, `clone`, and `batch` sub-commands.
- **[Web Demo](#3.3)** — Document the Gradio web interface (`app.py`), its generation modes, and ASR integration.
- **[Production Deployment](#3.4)** — Document high-throughput serving via Nano-vLLM-VoxCPM and FastAPI setup.

---

## Interface Architecture

All interfaces act as consumers of the `VoxCPM` orchestration class [src/voxcpm/core.py:14-150](), which manages the lifecycle of the underlying `VoxCPMModel` [src/voxcpm/core.py:74-81]() or `VoxCPM2Model` [src/voxcpm/core.py:66-73]().

### From Natural Language to Code Entities
The following diagram maps high-level user actions to the specific code entities that handle them across the different interfaces.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["voxcpm CLI<br/>(src/voxcpm/cli.py)"]
        WebUI["Gradio App<br/>(app.py)"]
        API["Python Script<br/>(User Code)"]
    end

    subgraph "Orchestration Layer (src/voxcpm/core.py)"
        VoxCPMClass["class VoxCPM"]
        FromPretrained["VoxCPM.from_pretrained()"]
        Generate["VoxCPM.generate()"]
        Stream["VoxCPM.generate_streaming()"]
    end

    subgraph "Model Space (src/voxcpm/model/)"
        V2Model["class VoxCPM2Model"]
        V1Model["class VoxCPMModel"]
        LoRA["class LoRAConfig"]
    end

    CLI --> FromPretrained
    WebUI --> FromPretrained
    API --> FromPretrained

    FromPretrained --> V2Model
    FromPretrained --> V1Model

    CLI -- "sub-commands" --> Generate
    WebUI -- "Generate button" --> Generate
    API -- "method call" --> Generate
    API -- "iterator" --> Stream
    
    API -- "LoRA injection" --> LoRA
```
**Sources:** [src/voxcpm/core.py:14-150](), [src/voxcpm/cli.py:161-202](), [app.py:206-224]()

---

## Interface Comparison

The interfaces provide equivalent core functionality but target different environments and performance requirements.

| Feature | Python API | CLI | Web Demo | Production (Nano-vLLM) |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Entry** | `VoxCPM` class | `voxcpm` command | `python app.py` | `python -m nanovllm` |
| **Best For** | Integration | Automation | Exploration | High Throughput |
| **Voice Design** | Parenthetical prefix | `design` sub-cmd | UI Textbox | API Request |
| **Streaming** | `generate_streaming` | Not supported | Not supported | HTTP Streaming |
| **LoRA Support** | `load_lora_weights` | `--lora-path` | LoRA WebUI | Dynamic Loading |
| **Audio Quality** | Up to 48kHz | Up to 48kHz | Up to 48kHz | Up to 48kHz |

**Sources:** [src/voxcpm/core.py:107-150](), [src/voxcpm/cli.py:170-188](), [app.py:105-125]()

---

## Key Entry Points

### Python API
The `VoxCPM` class in `src/voxcpm/core.py` is the recommended entry point for most developers. It handles model initialization via `from_pretrained` [src/voxcpm/core.py:107-119]() and manages auxiliary tools like the `ZipEnhancer` denoiser [src/voxcpm/core.py:93-96]().

```python
from voxcpm import VoxCPM
# Initialize from Hugging Face or local path
model = VoxCPM.from_pretrained("openbmb/VoxCPM2")
# Generate audio
wav = model.generate(target_text="(gentle voice) Hello world")
```
**Sources:** [src/voxcpm/core.py:14-105](), [src/voxcpm/core.py:107-150]()

### Command Line Interface (CLI)
The CLI in `src/voxcpm/cli.py` provides a "no-code" way to access VoxCPM2 features like **Voice Design** and **Controllable Cloning** directly from the terminal. It uses sub-commands to enforce valid argument combinations [src/voxcpm/cli.py:132-153]().

```bash
# Voice Design Example
voxcpm design --control "A young woman, gentle voice" --text "Hello!" --output out.wav

# Voice Cloning Example (Controllable)
voxcpm clone --reference-audio voice.wav --control "Happy tone" --text "Cloned speech" --output clone.wav
```
**Sources:** [src/voxcpm/cli.py:5-13](), [src/voxcpm/cli.py:68-70](), [src/voxcpm/cli.py:132-153]()

### Web Demo
The `app.py` script launches a Gradio interface [app.py:7-11](). It is particularly useful for **Ultimate Cloning**, where users can upload a reference audio and have the system automatically transcribe it using ASR (via `funasr.AutoModel`) before synthesis [app.py:9-10](), [app.py:128-131]().
**Sources:** [app.py:1-22](), [app.py:126-148]()

### Production Serving
For high-concurrency environments, VoxCPM integrates with **Nano-vLLM**. This interface uses a FastAPI-based HTTP server to provide low-latency, streaming synthesis with significantly improved throughput and concurrent request support.
**Sources:** [src/voxcpm/core.py:99-104]()

---

## Data Flow: Input to Audio

The following diagram bridges the "Natural Language Space" (user inputs) to the "Code Entity Space" (internal processing modules).

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserText["'Hello' (Target Text)"]
        UserDesc["'(Deep voice)' (Instruction)"]
        UserWav["reference.wav (Timbre)"]
    end

    subgraph "Code Entity Space"
        Normalizer["TextNormalizer<br/>(text_normalize.py)"]
        Enhancer["ZipEnhancer<br/>(zipenhancer.py)"]
        LM["VoxCPM2Model<br/>(voxcpm2.py)"]
        DiT["VoxCPMLocDiT<br/>(diffusion.py)"]
        VAE["AudioVAE<br/>(vae.py)"]
    end

    UserText --> Normalizer
    UserDesc --> LM
    UserWav --> Enhancer
    
    Normalizer --> LM
    Enhancer --> DiT
    LM --> DiT
    DiT --> VAE
    VAE --> Output["48kHz Audio"]
```
**Sources:** [src/voxcpm/core.py:61-83](), [src/voxcpm/core.py:93-98](), [app.py:138-141]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



The Python API provides the primary programmatic interface to VoxCPM's text-to-speech capabilities. It exposes the `VoxCPM` class which handles model loading, configuration, LoRA adapter management, and generation orchestration. This interface is designed for integration into Python applications and supports both single-shot and streaming audio generation for VoxCPM1, VoxCPM1.5, and VoxCPM2.

## VoxCPM Class Overview

The `VoxCPM` class serves as the main entry point and orchestrates the entire TTS pipeline. It manages model loading (detecting architecture from `config.json`), optional audio enhancement via `ZipEnhancer`, text normalization, and generation coordination.

### VoxCPM Class Structure

```mermaid
classDiagram
    class VoxCPM["VoxCPM (core.py)"] {
        +VoxCPMModel|VoxCPM2Model tts_model
        +ZipEnhancer denoiser
        +TextNormalizer text_normalizer
        +__init__(voxcpm_model_path, zipenhancer_model_path, enable_denoiser, optimize, lora_config, lora_weights_path)
        +from_pretrained(hf_model_id, load_denoiser, optimize, lora_config, lora_weights_path) VoxCPM
        +generate(text, prompt_wav_path, prompt_text, reference_wav_path, ...) ndarray
        +generate_streaming(text, ...) Generator
        -_generate(text, streaming, ...) Generator
    }
    
    class VoxCPMModel["VoxCPMModel (voxcpm.py)"] {
        +from_local(model_path, optimize, lora_config) VoxCPMModel
        +load_lora_weights(path)
        +build_prompt_cache(prompt_wav_path, prompt_text)
    }

    class VoxCPM2Model["VoxCPM2Model (voxcpm2.py)"] {
        +from_local(model_path, optimize, lora_config) VoxCPM2Model
        +build_prompt_cache(prompt_wav_path, prompt_text, reference_wav_path)
    }
    
    class ZipEnhancer["ZipEnhancer (zipenhancer.py)"] {
        +enhance(input_path, output_path)
    }
    
    class LoRAConfig["LoRAConfig (voxcpm.py/voxcpm2.py)"] {
        +bool enable_lm
        +bool enable_dit
        +bool enable_proj
        +int r
        +int alpha
    }
    
    VoxCPM --> VoxCPMModel : "architecture='voxcpm'"
    VoxCPM --> VoxCPM2Model : "architecture='voxcpm2'"
    VoxCPM --> ZipEnhancer : "optional denoiser"
    VoxCPM --> LoRAConfig : "parameter-efficient fine-tuning"
```

Sources: [src/voxcpm/core.py:14-118](), [src/voxcpm/model/voxcpm.py:113-113](), [src/voxcpm/model/voxcpm2.py:157-157]()

## Class Instantiation

The `VoxCPM` class provides two instantiation patterns: direct initialization with local model paths and a factory method from Hugging Face Hub.

### Direct Initialization

The constructor automatically determines whether to load `VoxCPMModel` or `VoxCPM2Model` by reading the `architecture` field in the model's `config.json` [src/voxcpm/core.py:61-64]().

```python
from voxcpm import VoxCPM
from voxcpm.model.voxcpm import LoRAConfig

voxcpm = VoxCPM(
    voxcpm_model_path="/path/to/local/model",
    zipenhancer_model_path="iic/speech_zipenhancer_ans_multiloss_16k_base",
    enable_denoiser=True,
    optimize=True,
    lora_weights_path="path/to/lora_weights.ckpt" # Optional LoRA loading
)
```

If `lora_weights_path` is provided without an explicit `lora_config`, the system attempts to load `lora_config.json` from the weights directory or falls back to a default config with `enable_lm=True` and `enable_dit=True` [src/voxcpm/core.py:50-58]().

Sources: [src/voxcpm/core.py:15-105]()

### Factory Method from Pretrained

The `from_pretrained()` method handles Hugging Face Hub downloads via `snapshot_download` and caching [src/voxcpm/core.py:107-160]().

```python
voxcpm = VoxCPM.from_pretrained(
    hf_model_id="openbmb/VoxCPM2",
    load_denoiser=True,
    optimize=True,
    lora_weights_path=None
)
```

Sources: [src/voxcpm/core.py:107-160]()

## Generation Methods

The API provides two generation interfaces: single-shot and streaming. Both wrap the internal `_generate` method.

### Generation Method Flow

```mermaid
flowchart TD
    UserCall["User calls generate() or generate_streaming()"]
    
    UserCall -->|"generate()"| SingleGen["_generate(streaming=False)"]
    UserCall -->|"generate_streaming()"| StreamGen["_generate(streaming=True)"]
    
    subgraph Orchestration["_generate() Orchestration (core.py)"]
        Validation["Validate prompt_wav_path and prompt_text"]
        Denoise{"'denoise' & 'denoiser' active?"}
        Enhance["ZipEnhancer.enhance()"]
        Norm{"'normalize' active?"}
        TextNorm["TextNormalizer.normalize()"]
        
        V2Check{"Is VoxCPM2?"}
        BuildCache2["tts_model.build_prompt_cache(..., reference_wav_path)"]
        BuildCache1["tts_model.build_prompt_cache(...)"]
        
        RunGen["tts_model._generate_with_prompt_cache()"]
    end
    
    Validation --> Denoise
    Denoise -->|Yes| Enhance --> Norm
    Denoise -->|No| Norm
    Norm -->|Yes| TextNorm --> V2Check
    Norm -->|No| V2Check
    
    V2Check -->|Yes| BuildCache2 --> RunGen
    V2Check -->|No| BuildCache1 --> RunGen
    
    RunGen --> Output["yield ndarray (1D float32)"]
```

Sources: [src/voxcpm/core.py:162-282]()

### Single-Shot vs Streaming

*   **`generate(*args, **kwargs) -> np.ndarray`**: Returns a single numpy array containing the full audio. It internally consumes the generator from `_generate` and concatenates results [src/voxcpm/core.py:162-163]().
*   **`generate_streaming(*args, **kwargs) -> Generator[np.ndarray, None, None]`**: Yields audio chunks as they are generated by the model [src/voxcpm/core.py:165-166]().

## Configuration Parameters

The `_generate()` method (and thus `generate` and `generate_streaming`) accepts the following parameters:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `text` | `str` | Required | The target text to synthesize. |
| `prompt_wav_path` | `str` | `None` | Path to the 3-10s prompt audio for zero-shot cloning. |
| `prompt_text` | `str` | `None` | Transcript of the `prompt_wav_path`. Required if prompt audio is used. |
| `reference_wav_path` | `str` | `None` | **VoxCPM2 only**. Path to reference audio for "Ultimate Cloning". |
| `cfg_value` | `float` | `2.0` | Classifier-Free Guidance scale. |
| `inference_timesteps` | `int` | `10` | Number of diffusion steps. |
| `max_len` | `int` | `None` | Maximum token length for the LM backbone. |
| `normalize` | `bool` | `True` | Whether to apply `TextNormalizer` to input text. |
| `denoise` | `bool` | `True` | Whether to use `ZipEnhancer` on the prompt audio. |
| `retry_badcase` | `bool` | `True` | Automatically retry if generation fails (e.g., too short). |
| `retry_badcase_max_times`| `int` | `3` | Max attempts for badcase recovery. |

Sources: [src/voxcpm/core.py:168-196]()

## Advanced Features

### VoxCPM2-Specific Parameters
In VoxCPM2, the `reference_wav_path` parameter is introduced. If provided, it is passed to `VoxCPM2Model.build_prompt_cache` to extract additional speaker characteristics beyond what is captured in the `prompt_wav_path` [src/voxcpm/core.py:245-249](). This allows for "Ultimate Cloning" where one audio provides the style/prosody and another provides the speaker identity.

### LoRA API
The API supports loading LoRA adapters at initialization. The `VoxCPM` class calls `tts_model.load_lora_weights(lora_weights_path)`, which returns the list of `loaded_keys` and `skipped_keys` [src/voxcpm/core.py:86-89]().
*   **LoRAConfig**: Allows targeting specific modules: `enable_lm` (base and residual), `enable_dit` (LocDiT), and `enable_proj` (linear projections) [src/voxcpm/model/voxcpm.py:94-108]().
*   **Target Modules**: For VoxCPM2, `target_proj_modules` includes `fusion_concat_proj` [src/voxcpm/model/voxcpm2.py:151]().

### Badcase Detection and Retry
The pipeline includes a heuristic to detect "badcases" (e.g., generation cut short) by comparing the generated audio length to the input text length. If `retry_badcase` is True, it will re-run the generation with a new random seed until a valid result is produced or `retry_badcase_max_times` is reached [src/voxcpm/core.py:271-282]().

### Automatic Component Loading
To optimize memory, heavy components like the `TextNormalizer` and `ZipEnhancer` are handled carefully. `TextNormalizer` is only instantiated the first time `normalize=True` is requested [src/voxcpm/core.py:224-228](). `ZipEnhancer` is initialized in the constructor only if `enable_denoiser` is True [src/voxcpm/core.py:93-98]().

Sources: [src/voxcpm/core.py:15-282](), [src/voxcpm/model/voxcpm.py:94-108](), [src/voxcpm/model/voxcpm2.py:138-153]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/cli.py](src/voxcpm/cli.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



The `voxcpm` command line interface is a unified tool for interacting with VoxCPM2 and legacy models. It supports high-fidelity text-to-speech, natural language voice design, zero-shot voice cloning (both controllable and ultimate), and high-throughput batch processing.

## CLI Entry Point and Architecture

The CLI is implemented in `src/voxcpm/cli.py` and is registered as a console script. It follows a subcommand-based design (`design`, `clone`, `batch`) while maintaining a legacy root-level interface for backward compatibility [src/voxcpm/cli.py:5-16]().

### Command Hierarchy and Data Flow

The CLI uses `argparse` to route user inputs to specific handler functions. The following diagram illustrates how the "Natural Language Space" (user commands) maps to the "Code Entity Space" (internal functions and classes).

```mermaid
graph TD
    User["User Command"] --> Main["main() [src/voxcpm/cli.py]"]
    Main --> Parser["_build_parser() [src/voxcpm/cli.py]"]
    
    subgraph "Subcommand Routing"
        Parser --> DesignCmd["cmd_design() [src/voxcpm/cli.py]"]
        Parser --> CloneCmd["cmd_clone() [src/voxcpm/cli.py]"]
        Parser --> BatchCmd["cmd_batch() [src/voxcpm/cli.py]"]
    end

    DesignCmd --> Load["load_model() [src/voxcpm/cli.py]"]
    CloneCmd --> Load
    BatchCmd --> Load

    Load --> Core["VoxCPM Class [src/voxcpm/core.py]"]
    
    subgraph "Execution Logic"
        DesignCmd --> GenDesign["VoxCPM.generate(text, control)"]
        CloneCmd --> GenClone["VoxCPM.generate(text, prompt_wav_path, reference_wav_path)"]
        BatchCmd --> GenBatch["VoxCPM.generate() in loop"]
    end

    GenDesign --> Model["VoxCPM2Model [src/voxcpm/model/voxcpm.py]"]
    GenClone --> Model
    GenBatch --> Model
```
**Sources:** [src/voxcpm/cli.py:262-296](), [src/voxcpm/cli.py:161-220](), [src/voxcpm/core.py:112-140]()

## Sub-commands and Usage

### 1. Voice Design (`design`)
Used for generating speech from natural language descriptions (e.g., "A middle-aged man with a deep, raspy voice"). This mode is specific to VoxCPM2 models and uses the `control` parameter to prefix the input text with parenthetical instructions [src/voxcpm/cli.py:68-70](), [src/voxcpm/cli.py:132-137]().

```bash
voxcpm design --text "Hello world" --control "A cheerful young woman" --output design.wav
```

### 2. Voice Cloning (`clone`)
Supports two cloning modes based on the provided arguments [src/voxcpm/cli.py:138-147]():
*   **Controllable Cloning**: Requires `--prompt-audio` and either `--prompt-text` or `--prompt-file` [src/voxcpm/cli.py:113-118]().
*   **Ultimate Cloning**: Requires `--reference-audio` (supported only by VoxCPM2) [src/voxcpm/cli.py:123-130]().

```bash
# Ultimate Cloning (VoxCPM2)
voxcpm clone --text "Synthesis text" --reference-audio speaker.wav --output clone.wav

# Controllable Cloning
voxcpm clone --text "Synthesis text" --prompt-audio ref.wav --prompt-text "Transcript of ref" --output clone.wav
```

### 3. Batch Processing (`batch`)
Processes an input file (JSONL or TXT) to generate multiple audio files. For JSONL files, each line should be a dictionary containing keys like `text`, `prompt_text`, etc. [src/voxcpm/cli.py:149-154]().

```bash
voxcpm batch --input tasks.jsonl --output-dir ./results/
```

## Argument Reference

### Model Loading & Optimization
| Flag | Description | Default |
| :--- | :--- | :--- |
| `--hf-model-id` | Hugging Face model ID [src/voxcpm/cli.py:16]() | `openbmb/VoxCPM2` |
| `--model-path` | Path to a local model directory [src/voxcpm/cli.py:190]() | None |
| `--no-denoiser` | Disable the `ZipEnhancer` denoiser [src/voxcpm/cli.py:195]() | False |
| `--no-optimize` | Disable torch compilation/optimization [src/voxcpm/cli.py:196]() | False |
| `--device` | Device to run inference on (`cuda`, `cpu`, `mps`, `auto`) [src/voxcpm/cli.py:197]() | `auto` |

### Generation Parameters
The CLI enforces strict range validation for inference stability [src/voxcpm/cli.py:43-60]().

| Flag | Description | Range / Constraint |
| :--- | :--- | :--- |
| `--cfg-value` | Classifier-Free Guidance scale [src/voxcpm/cli.py:45]() | 0.1 – 10.0 (Rec: 1.0–3.0) |
| `--inference-timesteps` | Number of diffusion steps [src/voxcpm/cli.py:48]() | 1 – 100 (Rec: 4–30) |
| `--seed` | Random seed for reproducibility | Integer |

### LoRA Configuration
The CLI allows loading LoRA adapters for fine-tuned voice characteristics by initializing a `LoRAConfig` object [src/voxcpm/cli.py:169-181]().

*   `--lora-path`: Path to LoRA weights.
*   `--lora-r`: LoRA rank (Default: 32) [src/voxcpm/cli.py:51]().
*   `--lora-alpha`: LoRA alpha (Default: 64) [src/voxcpm/cli.py:54]().
*   `--lora-disable-lm`: Disable LoRA on the Language Model backbone [src/voxcpm/cli.py:175]().
*   `--lora-disable-dit`: Disable LoRA on the Diffusion Transformer [src/voxcpm/cli.py:176]().
*   `--lora-enable-proj`: Enable LoRA on projection layers [src/voxcpm/cli.py:177]().

**Sources:** [src/voxcpm/cli.py:43-60](), [src/voxcpm/cli.py:169-202]()

## Implementation Details

### Model Architecture Detection
The CLI function `detect_model_architecture` automatically determines whether the target model is `voxcpm` (v1/v1.5) or `voxcpm2` by inspecting the `config.json` or the model path string [src/voxcpm/cli.py:90-109](). This ensures that features like `--reference-audio` (Ultimate Cloning) are only permitted on compatible VoxCPM2 models [src/voxcpm/cli.py:123-130]().

### Validation Logic
The CLI performs pre-flight checks before loading heavy model weights:
1.  **File Existence**: `require_file_exists` ensures audio prompts and text files exist [src/voxcpm/cli.py:30-35]().
2.  **Mutual Exclusivity**: `validate_prompt_related_args` prevents using `--control` (Voice Design) with `--prompt-audio` (Cloning) [src/voxcpm/cli.py:119-121]().
3.  **Parameter Ranges**: `validate_ranges` ensures numeric values for CFG and timesteps are within safe bounds [src/voxcpm/cli.py:43-60]().

```mermaid
flowchart TD
    Start["Parse Arguments"] --> DetectArch["detect_model_architecture() [src/voxcpm/cli.py]"]
    DetectArch --> ValidateArgs["validate_clone_args() / validate_design_args() [src/voxcpm/cli.py]"]
    
    subgraph "Validation Rules [src/voxcpm/cli.py]"
        CheckRef["validate_reference_support()"]
        CheckPrompt["validate_prompt_related_args()"]
        CheckRanges["validate_ranges()"]
    end
    
    ValidateArgs --> CheckRef
    ValidateArgs --> CheckPrompt
    ValidateArgs --> CheckRanges
    
    CheckRanges --> LoadModel["load_model() [src/voxcpm/cli.py]"]
    LoadModel --> InitVox["VoxCPM.from_pretrained() [src/voxcpm/core.py]"]
```
**Sources:** [src/voxcpm/cli.py:43-154](), [src/voxcpm/cli.py:161-216](), [src/voxcpm/core.py:51-110]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [app_old.py](app_old.py)
- [scripts/test_pick_runtime_dtype.py](scripts/test_pick_runtime_dtype.py)

</details>



The Web Demo provides a browser-based Gradio interface for interacting with VoxCPM. It enables users to perform text-to-speech synthesis, zero-shot voice cloning, and voice design through an intuitive graphical interface. The demo features integrated automatic speech recognition (ASR) for prompt audio transcription, audio enhancement via ZipEnhancer, and support for the three distinct generation modes introduced in VoxCPM2.

For programmatic access, see [Python API](). For command-line batch processing, see [Command Line Interface]().

---

## Starting the Web Demo

The web demo is launched by executing the `app.py` script at the repository root:

```bash
python app.py
```

By default, the demo runs on `localhost:7860`. The entry point is defined in [app.py:344-345]():

```python
def run_demo(server_name: str = "0.0.0.0", server_port: int = 7860, show_error: bool = True):
    demo = VoxCPMDemo()
    interface = create_demo_interface(demo)
    interface.queue(max_size=10).launch(server_name=server_name, server_port=server_port, show_error=show_error)
```

The demo can be configured via environment variables:
- `HF_REPO_ID`: Specifies the Hugging Face model repository (default: `openbmb/VoxCPM2` [app.py:12-13]()).
- `TOKENIZERS_PARALLELISM`: Disabled by default to prevent warnings [app.py:11]().

**Sources:** [app.py:11-13](), [app.py:344-345]()

---

## System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "User Interface Layer (Gradio)"
        GradioUI["create_demo_interface()"]
        ModeSelector["Mode Selection Logic<br/>Voice Design / Cloning"]
        I18N["_I18N_TRANSLATIONS<br/>en / zh-CN"]
    end
    
    subgraph "Backend Layer - VoxCPMDemo Class"
        DemoInstance["VoxCPMDemo<br/>Coordinator"]
        ModelResolver["_resolve_model_dir()<br/>Path Resolution"]
        ASRRec["prompt_wav_recognition()<br/>SenseVoiceSmall"]
        TTSGen["generate_tts_audio()<br/>Speech Synthesis"]
    end
    
    subgraph "Core Logic & Models"
        VoxCPM2["voxcpm.VoxCPM<br/>Core API Wrapper"]
        LM["MiniCPMModel<br/>Language Model"]
        DiT["VoxCPMLocDiTV2<br/>Diffusion Transformer"]
        VAE["AudioVAEV2<br/>48kHz VAE"]
        Zip["ZipEnhancer<br/>Denoising"]
    end
    
    GradioUI --> ModeSelector
    ModeSelector --> DemoInstance
    DemoInstance --> ASRRec
    DemoInstance --> TTSGen
    TTSGen --> VoxCPM2
    VoxCPM2 --> LM
    VoxCPM2 --> DiT
    VoxCPM2 --> VAE
    VoxCPM2 --> Zip
```

**Sources:** [app.py:16-112](), [app.py:277-342](), [app.py:98-151]()

---

## VoxCPMDemo Class

The `VoxCPMDemo` class encapsulates the backend logic, managing model lifecycle and processing.

### Initialization and Lazy Loading

The constructor initializes the ASR model (`iic/SenseVoiceSmall`) immediately but defers loading the heavy TTS model until the first generation request [app.py:23-31]().

| Property | Type | Purpose |
|----------|------|---------|
| `self.asr_model` | `AutoModel` | SenseVoiceSmall for prompt transcription [app.py:23-28](). |
| `self.voxcpm_model` | `Optional[VoxCPM]` | The main TTS model instance (lazy init) [app.py:31](). |
| `self.default_local_model_dir` | `str` | Default path: `./models/VoxCPM2` [app.py:32](). |

### Model Resolution Logic

The `_resolve_model_dir()` method determines the model path based on local availability or Hugging Face Hub settings [app.py:35-58]():

1. **Local Check**: Checks `self.default_local_model_dir` [app.py:42]().
2. **HF Download**: If `HF_REPO_ID` is set, downloads via `snapshot_download` to `models/{repo_id}` [app.py:45-53]().
3. **Fallback**: Returns the generic `"models"` directory [app.py:58]().

**Sources:** [app.py:17-68]()

---

## Generation Modes

VoxCPM2 introduces three modes of operation supported in the web interface:

### 1. Voice Design (Zero-Shot)
- **Mechanism**: Users provide a **Control Instruction** (natural language description) without any reference audio.
- **Data Flow**: The instruction is prepended to the target text in parentheses, e.g., `(A young girl with a soft voice)Hello world`.
- **Implementation**: Handled by the `VoxCPM.generate` method when `prompt_wav_path` is `None` [app.py:102-110]().

### 2. Controllable Cloning
- **Mechanism**: Combines a reference audio clip with a **Control Instruction**.
- **Usage**: Preserve the speaker's timbre while steering emotion or pace via text [app.py:32-34]().
- **Implementation**: The reference audio is passed as `reference_wav_path` to the model [app.py:105]().

### 3. Ultimate Cloning
- **Mechanism**: Uses the reference audio as a prompt prefix for "audio continuation."
- **Usage**: Faithfully reproduces every nuance. Requires the reference transcript (auto-filled via ASR) [app.py:35-37]().
- **Implementation**: Activated in UI when "Ultimate Cloning Mode" is toggled. It passes the audio to `prompt_wav_path` and the transcript to `prompt_text` [app.py:102-104]().

**Sources:** [app.py:26-39](), [app.py:102-110]()

---

## UI Components and Data Flow

### Interface Layout

The interface uses a two-column layout with advanced settings hidden in an accordion [app.py:277-342]().

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio Interface
    participant ASR as SenseVoiceSmall
    participant Backend as VoxCPMDemo
    participant Model as VoxCPM (TTS)

    User->>UI: Upload Reference Audio
    UI->>ASR: prompt_wav_recognition()
    ASR-->>UI: Auto-filled Transcript
    
    User->>UI: Enter Target Text & Click Generate
    UI->>Backend: generate_tts_audio()
    
    Note over Backend: Logic determines mode<br/>(Design/Controllable/Ultimate)
    
    Backend->>Model: generate(text, prompt_wav_path, reference_wav_path, ...)
    Model-->>Backend: 48kHz Waveform
    Backend-->>UI: Audio Output
```

### Advanced Configuration

The UI exposes several critical parameters for fine-tuning the generation [app.py:237-270]():

| Parameter | UI Label | Default | Description |
|-----------|----------|---------|-------------|
| `cfg_value` | CFG (guidance scale) | 2.0 | Higher values increase adherence to the prompt/instruction [app.py:257](). |
| `inference_timesteps` | LocDiT steps | 10 | Number of diffusion iterations. More steps = higher quality, slower speed [app.py:263](). |
| `denoise` | Reference audio enhancement | True | Uses `ZipEnhancer` to clean reference audio [app.py:243](). |
| `normalize` | Text normalization | True | Uses `wetext` for normalizing numbers/dates [app.py:250](). |
| `seed` | Seed | -1 | Seed for reproducibility. -1 indicates random [app.py:268](). |

**Sources:** [app.py:237-270](), [app.py:78-111]()

---

## Internationalization (I18N)

The demo supports English (`en`) and Chinese (`zh-CN`) through an inline translation dictionary `_I18N_TRANSLATIONS` [app.py:98-151]().

- **Mechanism**: Uses `gr.I18n` to wrap UI labels [app.py:156]().
- **Scope**: Covers all labels, info text, placeholders, and usage instructions [app.py:99-144]().

**Sources:** [app.py:98-156]()

---

## ASR and Audio Enhancement

### ASR Integration
The demo uses `iic/SenseVoiceSmall` for transcribing reference audio.
- **Function**: `prompt_wav_recognition(prompt_wav)` [app.py:71-76]().
- **Process**: Takes a file path, runs inference, and extracts the text after the special token `|>` [app.py:75]().

### ZipEnhancer
When `denoise` is enabled, the backend uses `ZipEnhancer` (integrated within the `VoxCPM` class) to preprocess reference audio.
- **Impact**: Removes background noise and normalizes loudness.
- **Implementation**: The `denoise` flag is passed directly to `current_model.generate` [app.py:109]().

**Sources:** [app.py:71-76](), [app.py:109]()

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)

</details>



VoxCPM is designed for high-throughput, low-latency applications. While the standard PyTorch implementation is suitable for research and small-scale applications, production environments benefit from the optimized **Nano-vLLM-VoxCPM** engine and a robust FastAPI-based HTTP serving layer. This page documents the specialized components and benchmarks required for deploying VoxCPM at scale.

## High-Throughput Serving with Nano-vLLM

For production scenarios requiring maximum efficiency, VoxCPM supports integration with **Nano-vLLM** or **vLLM-Omni**. These engines provide official omni-modal serving for VoxCPM2, featuring PagedAttention and an OpenAI-compatible API `[README.md:49-49]()`.

### Key Optimizations
*   **Continuous Batching**: Nano-vLLM and vLLM-Omni implement continuous batching to handle multiple concurrent requests without waiting for the entire batch to finish, maximizing GPU utilization `[README.md:49-49]()`.
*   **KV Cache Management**: Optimized PagedAttention-like mechanisms for the `StaticKVCache` used in the `MiniCPMModel` backbone `[src/voxcpm/modules/layers.py:126-153]()`.
*   **Kernel Fusion**: Specialized CUDA kernels for the `VoxCPMLocDiT` diffusion steps minimize overhead between the Language Model and the Diffusion Transformer `[src/voxcpm/modules/voxcpm_locdit.py:11-38]()`.

### Performance Benchmarks
The following benchmarks represent Real-Time Factor (RTF) on an NVIDIA RTX 4090 GPU. RTF is defined as (Processing Time / Audio Duration); a lower value indicates faster performance.

| Model Version | Standard PyTorch RTF | Accelerated RTF (Nano-vLLM/vLLM-Omni) |
| :--- | :--- | :--- |
| **VoxCPM2 (2B)** | ~0.30 | **~0.13** |
| **VoxCPM-0.5B** | ~0.15 | **~0.06** |

*Sources: `[README.md:49-49]()`, `[README_zh.md:49-49]()`*

## System Architecture: Request Flow

The production deployment bridges the "Natural Language Space" (user requests) to the "Code Entity Space" (model components) through a FastAPI server that orchestrates the `VoxCPM` core class.

### Production Request Pipeline
The diagram below illustrates how a high-level HTTP request maps to internal code entities during a production inference cycle.

"Production Request Pipeline"
```mermaid
graph TD
    User["User/Client"] -- "POST /generate" --> FastAPI["FastAPI Server"]
    subgraph "Code Entity Space"
        FastAPI -- "calls" --> VoxCPM_Core["VoxCPM.generate()"]
        VoxCPM_Core -- "pre-processes" --> Normalizer["TextNormalizer.normalize()"]
        VoxCPM_Core -- "denoises" --> ZipEnhancer["ZipEnhancer.enhance()"]
        
        subgraph "Inference Engine"
            VoxCPM_Core -- "orchestrates" --> Model["VoxCPM2Model"]
            Model -- "1. Context Encoding" --> LocEnc["VoxCPMLocEnc"]
            Model -- "2. Autoregressive" --> LM["MiniCPMModel"]
            Model -- "3. Diffusion" --> DiT["VoxCPMLocDiTV2"]
            Model -- "4. Decoding" --> VAE["AudioVAEV2.decode()"]
        end
    end
    VAE -- "48kHz PCM" --> FastAPI
    FastAPI -- "WAV/Stream" --> User
```
*Sources: `[src/voxcpm/core.py:18-35]()`, `[src/voxcpm/model/voxcpm_v2.py:13-40]()`, `[src/voxcpm/utils/text_normalize.py:11-25]()`*

## FastAPI HTTP Server Setup

To deploy VoxCPM as a microservice, a FastAPI wrapper is typically used to expose the `generate` and `generate_streaming` methods. This setup supports concurrent request handling and provides a RESTful interface for integration with web and mobile backends.

### Implementation Details
The server initializes the `VoxCPM` model using `VoxCPM.from_pretrained` `[src/voxcpm/core.py:37-65]()`. For VoxCPM2, the model natively supports 48kHz output through its `AudioVAEV2` asymmetric design, eliminating the need for external upsamplers in the production pipeline `[README.md:47-47]()`.

### Code Entity Mapping: Server to Core
This diagram shows the relationship between the HTTP endpoints and the underlying class methods.

"HTTP to API Mapping"
```mermaid
classDiagram
    class FastAPI_Server {
        +app: FastAPI
        +generate_endpoint(req: Request)
        +stream_endpoint(req: Request)
    }
    class VoxCPM_Core {
        +from_pretrained(path: str)
        +generate(text: str, **kwargs)
        +generate_streaming(text: str, **kwargs)
    }
    class VoxCPM2Model {
        +build_prompt_cache(wav: Tensor)
        +_inference(inst: Tensor, **kwargs)
    }

    FastAPI_Server --> VoxCPM_Core : "uses [src/voxcpm/core.py]"
    VoxCPM_Core --> VoxCPM2Model : "wraps [src/voxcpm/model/voxcpm_v2.py]"
```
*Sources: `[src/voxcpm/core.py:101-135]()`, `[src/voxcpm/model/voxcpm_v2.py:230-260]()`*

## Concurrent Request Support

VoxCPM handles concurrency through two primary mechanisms:

1.  **Prompt Caching**: For scenarios where the same voice (reference audio) is used across multiple requests, `build_prompt_cache` is called once. Subsequent requests use `generate_with_prompt_cache` to skip the initial encoding of the reference audio, reducing latency and VRAM usage for concurrent users sharing a voice profile `[src/voxcpm/model/voxcpm_v2.py:195-228]()`.
2.  **Streaming Chunks**: The `generate_streaming` method yields audio chunks as they are generated by the `VoxCPMLocDiT` module. This allows the server to start sending data to the client before the full sentence is synthesized, improving the "Time to First Byte" (TTFB) in production `[src/voxcpm/core.py:137-160]()`.

### Resource Management
In a production environment, the following VRAM requirements should be considered for concurrent sessions:
*   **VoxCPM2 (2B)**: Approximately 6GB VRAM for base weights. Trained on over 2 million hours of data, it handles 30 languages within a single model instance `[README.md:39-43]()`.
*   **VoxCPM-0.5B**: Approximately 2GB VRAM for base weights.

*Sources: `[README.md:39-43]()`, `[src/voxcpm/core.py:101-115]()`, `[src/voxcpm/model/voxcpm_v2.py:195-228]()`*

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/voxcpm/core.py](src/voxcpm/core.py)

</details>



This document explains the fundamental concepts and usage patterns in VoxCPM. It covers the key mechanisms that enable zero-shot voice cloning, voice design, text-to-speech generation, and parameter-based control. For detailed architecture information, see [Architecture](#5). For API-level documentation, see [Python API](#3.1).

## Overview

VoxCPM is a **tokenizer-free** text-to-speech system that generates speech by modeling continuous representations via an end-to-end **diffusion autoregressive architecture**. This design bypasses discrete tokenization to achieve highly natural synthesis.

**VoxCPM2** (the current major release) introduces several core advancements:
1. **Voice Design** — Creating new voices from natural language descriptions alone.
2. **Controllable Voice Cloning** — Adjusting the style (speed, emotion) of a cloned voice using text instructions.
3. **48kHz High-Fidelity Audio** — Native studio-quality output via an asymmetric `AudioVAEV2` [src/voxcpm/model/voxcpm2.py:28-30]().
4. **Multilingual Support** — Native support for 30 languages and various Chinese dialects.

Sources: [README.md:37-50](), [src/voxcpm/core.py:66-73]()

---

## Voice Cloning and Voice Design

VoxCPM2 offers three distinct modes for defining the vocal identity of the generated speech. These range from zero-shot replication of an existing speaker to the creative synthesis of a non-existent person.

### Generation Modes

| Mode | Input Requirements | Key Feature |
| :--- | :--- | :--- |
| **Voice Design** | Natural language description in `text` | Create a brand-new voice (e.g., "A middle-aged man with a deep, raspy voice"). |
| **Controllable Cloning** | `reference_wav_path` + optional style text | Clone a timbre from audio while steering emotion or pace via text. |
| **Ultimate Cloning** | `prompt_wav_path` + `prompt_text` | Seamlessly continue from reference audio, preserving every nuance (timbre, rhythm, style). |

### Data Flow for Voice Identity

```mermaid
graph TD
    subgraph "Input Space"
        RefWav["reference_wav_path<br/>(16kHz/48kHz Audio)"]
        Desc["Voice Description<br/>(Natural Language)"]
        PromptWav["prompt_wav_path<br/>(Reference Audio)"]
        PromptTxt["prompt_text<br/>(Transcript)"]
    end

    subgraph "Code Entity Space"
        VoxCPM["VoxCPM Class<br/>src/voxcpm/core.py"]
        V2Model["VoxCPM2Model<br/>src/voxcpm/model/voxcpm2.py"]
        LocEnc["VoxCPMLocEnc<br/>src/voxcpm/model/voxcpm2.py"]
        ZipEnh["ZipEnhancer<br/>src/voxcpm/zipenhancer.py"]
    end

    RefWav --> ZipEnh
    ZipEnh -->|"Cleaned 16k"| LocEnc
    Desc --> V2Model
    PromptWav --> LocEnc
    PromptTxt --> V2Model
    
    LocEnc -->|"Acoustic Context"| V2Model
    V2Model -->|"Diffusion Process"| AudioOut["48kHz Audio Output"]
```
**Diagram: Mapping Input Sources to Code Entities for Voice Identity**

For details on requirements for prompt audio and how the model captures vocal characteristics, see [Voice Cloning and Voice Design](#4.1).

Sources: [README.md:44-47](), [src/voxcpm/core.py:160-185](), [src/voxcpm/model/voxcpm2.py:12-25]()

---

## Text Input Modes

VoxCPM supports a wide range of text inputs, from standard multilingual prose to specialized phonetic controls.

### Input Formatting
- **Control Instructions**: In VoxCPM2, style or voice descriptions are passed as a parenthetical prefix in the `text` argument (e.g., `"(A cheerful young woman) Hello there!"`) [src/voxcpm/core.py:160-165]().
- **Phoneme Support**: Users can provide precise pronunciation using `{}` brackets for pinyin or phonetic markers.
- **Normalization**: The system utilizes a pipeline to handle numbers, abbreviations, and markdown cleaning before passing data to the language model backbone.

### Multilingual and Dialect Support
The system automatically detects and synthesizes 30 languages and various Chinese dialects (e.g., Cantonese, Sichuanese, Wu) without requiring explicit language tags [README.md:52-56]().

```mermaid
graph LR
    subgraph "Text Processing Pipeline"
        Raw["Raw Input Text"]
        Clean["clean_markdown()<br/>split_paragraph()"]
        Norm["TextNormalizer<br/>src/voxcpm/text_normalize.py"]
        
        Raw --> Clean
        Clean --> Norm
        Norm -->|"Normalized String"| LM["MiniCPMModel<br/>src/voxcpm/model/voxcpm.py"]
    end
```
**Diagram: Text Processing Flow in VoxCPM**

For details on formula support, control instruction syntax, and dialect handling, see [Text Input Modes](#4.2).

Sources: [README.md:43-56](), [src/voxcpm/core.py:160-162](), [src/voxcpm/model/voxcpm.py:20-25]()

---

## Generation Parameters

The synthesis process is governed by several parameters that trade off quality, speed, and adherence to the prompt.

### Key Parameters
- **`cfg_value`**: Controls Classifier-Free Guidance. Higher values (e.g., 2.0-3.0) force the model to follow the prompt/description more strictly, while lower values allow for more natural variation [src/voxcpm/core.py:173-175]().
- **`inference_timesteps`**: The number of steps for the diffusion process (e.g., 10 steps for speed, 20+ for quality) [src/voxcpm/core.py:176-178]().
- **`retry_badcase`**: A logic gate that detects "unstoppable speech" or synthesis failures and automatically retries the generation [src/voxcpm/core.py:192-194]().

### Parameter Summary Table

| Parameter | Recommended Range | Impact |
| :--- | :--- | :--- |
| `cfg_value` | 1.5 — 2.5 | Adherence to voice design/cloning vs. naturalness. |
| `inference_timesteps` | 5 — 25 | Generation speed vs. audio detail/clarity. |
| `max_len` | 10 — 4096 | Maximum length of generated acoustic features. |

For detailed trade-offs and recommended settings for specific use cases, see [Generation Parameters](#4.3).

Sources: [README.md:108-113](), [src/voxcpm/core.py:166-185](), [src/voxcpm/model/voxcpm.py:83-90]()

---

## Core Usage Patterns

The following table summarizes how the high-level `VoxCPM` class methods relate to the core concepts.

| Method | Concept | Description |
| :--- | :--- | :--- |
| `from_pretrained` | Model Loading | Factory method to load weights (VoxCPM1.5 or VoxCPM2) and denoisers [src/voxcpm/core.py:107-120](). |
| `generate` | Batch Synthesis | Synthesizes the full text and returns a single NumPy array [src/voxcpm/core.py:154-158](). |
| `generate_streaming` | Real-time Synthesis | Yields audio chunks as they are generated for low-latency playback [src/voxcpm/core.py:228-232](). |
| `build_prompt_cache` | Performance | Pre-calculates acoustic features for a voice to speed up subsequent generations [src/voxcpm/model/voxcpm.py:130-135](). |

Sources: [src/voxcpm/core.py:107-235](), [src/voxcpm/model/voxcpm.py:130-140]()

---

# Page: Voice Cloning and Voice Design

# Voice Cloning and Voice Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [app.py](app.py)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)
- [src/voxcpm/core.py](src/voxcpm/core.py)

</details>



This page documents the voice cloning and voice design capabilities of VoxCPM2. It explains the different operational modes, the requirements for prompt audio and text, and how the system captures and generates specific voice characteristics through its tokenizer-free architecture.

## Overview

VoxCPM2 introduces a multi-modal approach to voice generation, moving beyond simple text-to-speech to include zero-shot cloning and natural language-driven voice creation. The system supports three primary modes of operation:

1.  **Voice Design**: Creating a brand-new voice from a natural language description (e.g., age, gender, tone).
2.  **Controllable Cloning**: Cloning a voice from a reference clip while using text instructions to steer the emotion or pace.
3.  **Ultimate Cloning**: High-fidelity reproduction of a voice by providing both audio and its exact transcript for seamless continuation.

**Sources:** [README.md:37-43](), [app.py:27-38]()

---

## Voice Generation Modes

VoxCPM2 distinguishes between different cloning and design workflows based on the inputs provided to the `generate` or `_generate` methods in `VoxCPM` and `VoxCPM2Model`.

### 1. Voice Design (Zero-Shot Synthesis)
Voice Design allows users to generate speech in a specific style without any reference audio. This is achieved by providing a "Control Instruction" which the model uses to condition the initial state of the diffusion process.

*   **Mechanism**: The `text` input can include a parenthetical prefix (e.g., `"(Young female, sweet voice) ..."`) which is parsed by the pipeline. The underlying language model interprets this description as a global style conditioning signal.
*   **Usage**: In the Python API, this is passed directly in the `text` argument [README_zh.md:148-155](). In the CLI, the `--control` flag is used [README_zh.md:216-221]().
*   **Capabilities**: Users can specify gender, age, tone, emotion, and pace [README.md:44-45]().

**Sources:** [README.md:44-45](), [README_zh.md:143-155](), [app.py:28-31]()

### 2. Controllable Cloning
This mode combines a reference audio clip with optional text-based control instructions. The model extracts the speaker's timbre from the reference but follows the text instructions for the delivery style.

*   **Input**: `reference_wav_path` + `text` (with optional parenthetical instructions).
*   **Implementation**: The `reference_wav_path` is processed to extract speaker embeddings, while the parenthetical text steers the LM's hidden states to modify emotion or speed while keeping the identity constant.

**Sources:** [README_zh.md:157-176](), [src/voxcpm/core.py:165-168](), [app.py:32-34]()

### 3. Ultimate Cloning (Audio Continuation)
This is the most faithful cloning mode. By providing the transcript of the reference audio, the model treats the reference as a "prefix" and continues the generation as if it were a single coherent utterance.

*   **Input**: `prompt_wav_path` + `prompt_text` + `text`.
*   **Behavior**: This mode disables separate "Control Instructions" to focus entirely on reproducing the nuances (rhythm, emotion, style) found in the prompt audio.
*   **Requirement**: Requires an accurate `prompt_text` for the reference audio to align the audio features with the language model tokens. For maximum similarity, users often pass the same audio to both `reference_wav_path` and `prompt_wav_path` [README_zh.md:180-190]().

**Sources:** [README_zh.md:178-190](), [app.py:35-38]()

---

## Technical Implementation: Audio Inputs

A key distinction in the VoxCPM2 API is the difference between `reference_wav_path` and `prompt_wav_path`.

### `reference_wav_path` vs. `prompt_wav_path`

| Parameter | Primary Mode | Function |
| :--- | :--- | :--- |
| `reference_wav_path` | Controllable Cloning | Used for **Timbre Extraction**. The model extracts a global speaker representation. In `VoxCPM2Model`, this is processed via `feat_encoder` [src/voxcpm/model/voxcpm2.py:155-160](). |
| `prompt_wav_path` | Ultimate Cloning | Used for **Audio Continuation**. The model treats this as the start of the speech sequence and "continues" generating the target text from this prefix. |

In the `VoxCPM._generate` method, these paths are resolved. If `enable_denoiser` is active, the audio is passed through `ZipEnhancer` before being fed into the `tts_model`.

**Sources:** [src/voxcpm/core.py:163-172](), [src/voxcpm/core.py:186-215](), [src/voxcpm/model/voxcpm2.py:155-160]()

### Audio Preprocessing and Denoising
VoxCPM2 utilizes `ZipEnhancer` (based on ModelScope's `speech_zipenhancer`) to clean reference audio.

*   **Denoising**: Removes background noise and hiss that might interfere with timbre extraction.
*   **Loudness**: Normalizes the audio to a standard level.
*   **Resampling**: Ensures the reference matches the internal 16kHz processing rate of the encoder.

**Sources:** [src/voxcpm/zipenhancer.py:26-41](), [src/voxcpm/zipenhancer.py:43-76]()

---

## Data Flow and Code Entity Mapping

The following diagrams illustrate how natural language instructions and audio files are transformed into conditioning signals within the codebase.

### From Description to Style (Voice Design)

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserText["'(A warm male voice) Hello world'"]
    end

    subgraph "Code Entity Space: Text Processing"
        VoxCPM_Gen["VoxCPM.generate<br/>(src/voxcpm/core.py)"]
        RegexSplit["re.match(r'\((.*?)\)(.*)')<br/>(src/voxcpm/core.py)"]
    end

    subgraph "Code Entity Space: Model"
        V2Model["VoxCPM2Model._inference<br/>(src/voxcpm/model/voxcpm2.py)"]
        BaseLM["MiniCPMModel (base_lm)<br/>(src/voxcpm/model/voxcpm2.py)"]
        LocDiT["VoxCPMLocDiTV2<br/>(src/voxcpm/model/voxcpm2.py)"]
    end

    UserText --> VoxCPM_Gen
    VoxCPM_Gen --> RegexSplit
    RegexSplit -->|"Instruction: 'A warm male voice'"| V2Model
    RegexSplit -->|"Content: 'Hello world'"| V2Model
    V2Model --> BaseLM
    BaseLM -->|"Style-Conditioned Hidden States"| LocDiT
```
**Sources:** [src/voxcpm/core.py:160-184](), [src/voxcpm/model/voxcpm2.py:112-140]()

### From Audio to Timbre (Voice Cloning)

```mermaid
graph TD
    subgraph "Input Audio"
        RefWav["reference_wav_path<br/>(user_clip.wav)"]
    end

    subgraph "Audio Enhancement"
        Zip["ZipEnhancer.enhance()<br/>(src/voxcpm/zipenhancer.py)"]
    end

    subgraph "Feature Extraction"
        VAE["AudioVAEV2.encode<br/>(src/voxcpm/model/voxcpm2.py)"]
        LocEnc["VoxCPMLocEnc (feat_encoder)<br/>(src/voxcpm/model/voxcpm2.py)"]
    end

    subgraph "Core Model"
        V2Model_Inf["VoxCPM2Model._inference<br/>(src/voxcpm/model/voxcpm2.py)"]
    end

    RefWav --> Zip
    Zip --> VAE
    VAE -->|"Latent Features"| LocEnc
    LocEnc -->|"Acoustic Embeddings"| V2Model_Inf
```
**Sources:** [src/voxcpm/core.py:186-215](), [src/voxcpm/model/voxcpm2.py:142-160](), [src/voxcpm/zipenhancer.py:43-76]()

---

## Voice Characteristics Capture

VoxCPM2's architecture, specifically the `feat_encoder` (LocEnc) and the `AudioVAEV2`, allows it to capture a wide range of vocal characteristics:

| Characteristic | Captured By | Influence on Generation |
| :--- | :--- | :--- |
| **Timbre** | `AudioVAEV2` Latents + `feat_encoder` | Determines the fundamental "identity" of the voice. |
| **Prosody/Pace** | `base_lm` (MiniCPM) | Interprets text instructions or `prompt_text` flow to set speed and rhythm. |
| **Emotion** | LM Hidden States | Influenced by parenthetical descriptions in `text` or nuances in `prompt_wav`. |
| **Audio Quality** | `AudioVAEV2` Decoder | Outputs at **48kHz** using asymmetric super-resolution to ensure studio quality. |

**Sources:** [README.md:43-47](), [src/voxcpm/model/voxcpm2.py:15-30]()

## Requirements for Optimal Cloning

To achieve the best results in either Controllable or Ultimate Cloning:

1.  **Audio Quality**: Clear, dry (no reverb) speech is preferred. Use `load_denoiser=True` in `VoxCPM.from_pretrained` if the source is noisy [src/voxcpm/core.py:109-110]().
2.  **Duration**: 3 to 10 seconds of reference audio is typically sufficient.
3.  **Transcript Accuracy**: In **Ultimate Cloning**, the `prompt_text` must match the `prompt_wav_path` exactly. The web demo uses `funasr` to automate this [app.py:9-10]().
4.  **Language Consistency**: While the model is multilingual (30 languages), cloning quality is highest when the reference audio language matches the target text language.

**Sources:** [README.md:101-104](), [app.py:100-104](), [src/voxcpm/core.py:93-98]()

---

# Page: Text Input Modes

# Text Input Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/voxcpm/cli.py](src/voxcpm/cli.py)
- [src/voxcpm/utils/text_normalize.py](src/voxcpm/utils/text_normalize.py)

</details>



This document explains how VoxCPM processes text input for speech synthesis. VoxCPM supports two distinct input modes: **Regular Text Mode** (with automatic normalization) and **Phoneme Input Mode** (for precise pronunciation control), while also providing specialized syntax for control instructions and support for 30+ languages and Chinese dialects.

---

## Overview

VoxCPM provides two text input modes that serve different use cases:

| Mode | Normalization | Use Case | Example |
|------|--------------|----------|---------|
| **Regular Text** | Enabled | Natural text input with numbers, abbreviations, punctuation | `"Hello, world! 123"` |
| **Phoneme Input** | Disabled | Precise pronunciation control, complex non-normalized text | `{HH AH0 L OW1}` (EN) or `{ni3}{hao3}` (ZH) |

The mode selection is typically controlled by parameters passed to the `generate` or `generate_streaming` methods in the `VoxCPM` class [src/voxcpm/core.py:154-158]().

---

## Input Mode Processing Flow

The following diagram illustrates how the `TextNormalizer` class handles input depending on the detected language and normalization settings.

```mermaid
flowchart TD
    Start["Text Input"] --> Decision{"Normalization<br/>Enabled?"}
    
    Decision -->|"Yes<br/>(Regular Text Mode)"| CleanText["clean_text()<br/>Remove markdown, emoji"]
    Decision -->|"No<br/>(Phoneme Mode)"| DirectUse["Direct use:<br/>Phonemes or raw text"]
    
    CleanText --> LangDetect["Language Detection<br/>contains_chinese()"]
    
    LangDetect -->|"Chinese"| ZhPipeline["Chinese Pipeline:<br/>- zh_tn_model.normalize()<br/>- replace_blank()<br/>- replace_corner_mark()<br/>- remove_bracket()"]
    
    LangDetect -->|"English"| EnPipeline["English Pipeline:<br/>- en_tn_model.normalize()<br/>- spell_out_number()"]
    
    ZhPipeline --> Output["Normalized Text<br/>Ready for Tokenization"]
    EnPipeline --> Output
    DirectUse --> Output
    
    style Decision fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: Text Input Mode Processing Flow**

**Sources:** [src/voxcpm/utils/text_normalize.py:162-185](), [src/voxcpm/core.py:160-180]()

---

## Regular Text Mode

Regular Text Mode is the default for natural language. When normalization is active, VoxCPM automatically processes text through the `TextNormalizer` class [src/voxcpm/utils/text_normalize.py:163]().

### Automatic Processing Features

The normalization pipeline handles:
- **Markdown**: Stripped via `clean_markdown` [src/voxcpm/utils/text_normalize.py:122-148]().
- **Emojis**: Removed via regex matching [src/voxcpm/utils/text_normalize.py:154-155]().
- **Numbers**: Arabic numerals converted to words via `inflect` (English) or `wetext` (Chinese) [src/voxcpm/utils/text_normalize.py:35-51]().
- **Punctuation**: Cleaned and standardized for natural pausing [src/voxcpm/utils/text_normalize.py:157-160]().

### Language-Specific Processing

#### Chinese Text Processing
The Chinese pipeline uses `wetext.Normalizer` and specialized helper functions:
1. **Symbol Replacement**: `replace_corner_mark` converts `²` to "平方", `√` to "根号", etc. [src/voxcpm/utils/text_normalize.py:16-22]().
2. **Whitespace Management**: `replace_blank` removes spaces between Chinese characters while preserving them between ASCII words [src/voxcpm/utils/text_normalize.py:111-119]().
3. **Formula Support**: The `=` symbol is explicitly replaced with "等于" to ensure correct verbalization in mathematical contexts [src/voxcpm/utils/text_normalize.py:175-177]().

#### English Text Processing
1. **WeText Normalization**: Uses `en_tn_model` for standard English text normalization [src/voxcpm/utils/text_normalize.py:185]().
2. **Number Expansion**: `spell_out_number` uses `inflect.engine()` to turn digits into spoken words [src/voxcpm/utils/text_normalize.py:186]().

**Sources:** [src/voxcpm/utils/text_normalize.py:162-186]()

---

## Control Instruction Format

VoxCPM2 supports steering the voice characteristics (emotion, pace, etc.) through a parenthetical prefix in the input text. This is primarily used in **Voice Design** and **Controllable Cloning** modes.

### Parenthetical Prefix
Control instructions are wrapped in parentheses at the start of the text string. In the CLI, the `build_final_text` function handles this concatenation [src/voxcpm/cli.py:68-70]().

- **Format**: `(Instruction)Target Text`
- **Example**: `(A young woman with a happy and energetic tone)Welcome to the demonstration of VoxCPM2!`

### Implementation in CLI
When using the `voxcpm design` or `voxcpm clone` commands, the `--control` flag allows users to specify these instructions separately, which the system then prepends to the main text [src/voxcpm/cli.py:68-70]().

**Sources:** [src/voxcpm/cli.py:68-70](), [README.md:44-45]()

---

## Multilingual and Dialect Support

VoxCPM2 is a zero-shot multilingual model supporting 30 languages and several Chinese dialects. No explicit language tags are required as the model automatically infers the appropriate prosody from the text content [README.md:43-55]().

### Supported Languages
The system supports:
Arabic, Burmese, Chinese, Danish, Dutch, English, Finnish, French, German, Greek, Hebrew, Hindi, Indonesian, Italian, Japanese, Khmer, Korean, Lao, Malay, Norwegian, Polish, Portuguese, Russian, Spanish, Swahili, Swedish, Tagalog, Thai, Turkish, Vietnamese [README.md:52-53]().

### Chinese Dialects
Specific support is provided for regional Chinese dialects:
四川话 (Sichuanese), 粤语 (Cantonese), 吴语 (Wu), 东北话 (Northeastern), 河南话 (Henan), 陕西话 (Shaanxi), 山东话 (Shandong), 天津话 (Tianjin), 闽南话 (Hokkien) [README.md:55]().

**Sources:** [README.md:43-55]()

---

## Phoneme Input Mode

Phoneme Input Mode bypasses the `TextNormalizer` pipeline. This is essential for:
- **Ambiguous Pronunciation**: Controlling names or technical jargon.
- **Multilingual Mixing**: Precise control over code-switching.
- **Dialect Support**: Manually specifying phonetic variations.

### Format Specifications
- **Chinese (Pinyin)**: Uses curly braces with tone numbers, e.g., `{ni3}{hao3}`.
- **English (CMUDict)**: Uses CMU Pronouncing Dictionary notation, e.g., `{HH AH0 L OW1}`.

**Sources:** [src/voxcpm/utils/text_normalize.py:187-188]() (implied by bypass logic).

---

## TextNormalizer Implementation

The `TextNormalizer` class orchestrates the transition from raw, formatted text to clean strings suitable for the language model backbone.

```mermaid
classDiagram
    class TextNormalizer {
        +tokenizer
        +zh_tn_model: Normalizer
        +en_tn_model: Normalizer
        +inflect_parser: Engine
        +__init__(tokenizer)
        +normalize(text, split) str
    }
    
    class Normalizer {
        <<wetext>>
        +normalize(text) str
    }
    
    class HelperFunctions {
        +contains_chinese(text) bool
        +clean_text(text) str
        +clean_markdown(md_text) str
        +replace_corner_mark(text) str
        +replace_blank(text) str
        +remove_bracket(text) str
        +spell_out_number(text, inflect_parser) str
        +split_paragraph(text, ...) list
    }
    
    TextNormalizer --> Normalizer : uses (zh/en)
    TextNormalizer --> HelperFunctions : calls
    
    note for TextNormalizer "Located at:\nsrc/voxcpm/utils/text_normalize.py:163"
```

**Diagram: TextNormalizer Class Structure**

**Sources:** [src/voxcpm/utils/text_normalize.py:163-185]()

### Core Methods

#### `normalize(text, split=False)`
The primary entry point for text processing. It first calls `clean_text(text)` [src/voxcpm/utils/text_normalize.py:173]() to remove formatting, then branches based on `contains_chinese(text)` [src/voxcpm/utils/text_normalize.py:174]().

#### `split_paragraph(...)`
This function breaks long text into smaller segments for the inference engine. It uses a logic of `token_max_n` (default 80) and `token_min_n` (default 60) to ensure utterances are neither too long for the model's context window nor too short for natural prosody [src/voxcpm/utils/text_normalize.py:58-107]().

---

## Text Cleaning Pipeline

Before normalization, all input text passes through a cleaning stage that removes markdown syntax and formatting.

```mermaid
flowchart LR
    Input["Raw Input Text"] --> CleanMD["clean_markdown()<br/>Remove code blocks,<br/>images, links"]
    CleanMD --> RemoveEmoji["Remove Emojis<br/>regex pattern matching"]
    RemoveEmoji --> RemoveWhitespace["Remove newlines<br/>and tabs"]
    RemoveWhitespace --> CleanOutput["Cleaned Text"]
    
    style Input fill:#f9f9f9
    style CleanOutput fill:#f9f9f9
```

**Diagram: Text Cleaning Preprocessing**

**Sources:** [src/voxcpm/utils/text_normalize.py:122-160]()

### Markdown Removal
The `clean_markdown` function specifically targets:
- **Code blocks**: ` ```...``` ` are entirely removed [src/voxcpm/utils/text_normalize.py:124]().
- **Inline code**: `` `code` `` is removed [src/voxcpm/utils/text_normalize.py:127]().
- **Links**: `[text](url)` is simplified to just `text` [src/voxcpm/utils/text_normalize.py:133]().
- **HTML**: All `<...>` tags are stripped [src/voxcpm/utils/text_normalize.py:139]().

---

## API Integration

The `VoxCPM` class in `core.py` provides the high-level interface for these modes.

### Python API Usage
```python
from voxcpm import VoxCPM

# Initialization handles model loading and optional optimization
model = VoxCPM.from_pretrained("openbmb/VoxCPM2")

# Normalization is typically enabled by default in the generation methods
# unless explicitly disabled for phoneme input.
audio = model.generate(
    text="Hello! 1+1=2.",
    # Internal logic uses TextNormalizer
)
```

**Sources:** [src/voxcpm/core.py:100-106](), [src/voxcpm/core.py:160-180]()

---

# Page: Generation Parameters

# Generation Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



## Purpose and Scope

This document explains the generation parameters that control VoxCPM's speech synthesis behavior. These parameters affect audio quality, generation speed, text processing, and output stability. For information about the underlying model architecture, see [Architecture](#5). For voice cloning configuration, see [Voice Cloning and Voice Design](#4.1). For text input formatting, see [Text Input Modes](#4.2).

---

## Parameter Categories

VoxCPM's generation parameters fall into three main categories:

| Category | Parameters | Purpose |
|----------|------------|---------|
| **Diffusion Control** | `cfg_value`, `inference_timesteps` | Control diffusion sampling quality and speed |
| **Audio Processing** | `normalize`, `denoise` | Enable external text/audio preprocessing |
| **Quality Control** | `retry_badcase`, `retry_badcase_max_times`, `retry_badcase_ratio_threshold` | Handle generation failures |

**Sources:** [src/voxcpm/core.py:160-173]()

---

## Core Diffusion Parameters

### CFG Value (Classifier-Free Guidance)

The `cfg_value` parameter controls how strongly the model adheres to conditioning inputs (target text and reference audio). It operates during the LocDiT diffusion process by modulating the guidance scale.

#### How CFG Works

```mermaid
graph LR
    TargetText["Target Text"] --> BaseLM["base_lm (MiniCPMModel)"]
    RefAudio["Reference Audio"] --> FeatEnc["feat_encoder (VoxCPMLocEnc)"]
    FeatEnc --> BaseLM
    BaseLM --> Conditioning["Conditioning Signal"]
    
    Conditioning --> CFGMod["CFG Modulation<br/>(cfg_value)"]
    CFGMod --> LocDiT["UnifiedCFM / VoxCPMLocDiT / VoxCPMLocDiTV2"]
    
    LocDiT --> Output["Generated Audio Features"]
    
    Note1["Higher CFG:<br/>Stronger adherence<br/>More constrained"] -.-> CFGMod
    Note2["Lower CFG:<br/>More freedom<br/>More natural"] -.-> CFGMod
```

#### CFG Value Guidelines

| Scenario | Recommended CFG | Rationale |
|----------|----------------|-----------|
| **Short sentences** | 2.5 - 3.0 | Higher guidance ensures clarity and prompt adherence |
| **Long passages** | 1.5 - 2.0 | Lower guidance prevents artifacts and maintains naturalness |
| **Expressive prompts** | 1.5 - 2.0 | Allows model to capture nuanced prosody |
| **Clean/neutral speech** | 2.0 - 2.5 | Standard guidance for typical use cases |
| **Voice sounds strained** | Lower (1.0 - 1.5) | Reduces over-conditioning effects |

**Default Value:** `cfg_value=2.0`

**Sources:** [src/voxcpm/core.py:166](), [src/voxcpm/model/voxcpm.py:172-177](), [src/voxcpm/model/voxcpm2.py:221-226]()

---

### Inference Timesteps

The `inference_timesteps` parameter defines the number of denoising steps in the LocDiT diffusion process. More timesteps produce higher quality audio at the cost of slower generation.

#### Timestep Flow Diagram

```mermaid
graph TB
    Start["Initial Noise"] --> Step1["Timestep 1"]
    Step1 --> Step2["Timestep 2"]
    Step2 --> Step3["Timestep 3"]
    Step3 --> DotDot["..."]
    DotDot --> StepN["Timestep N<br/>(inference_timesteps)"]
    
    StepN --> AudioFeatures["Audio Features"]
    AudioFeatures --> AudioVAE["AudioVAE / AudioVAEV2 Decode"]
    AudioVAE --> Waveform["48kHz Waveform (VoxCPM2)"]
    
    Quality["Quality"] -.->|"Higher timesteps"| StepN
    Speed["Speed"] -.->|"Lower timesteps"| Step1
    
    Note["Each timestep:<br/>- Neural network forward pass<br/>- Denoising update<br/>- Conditioning injection"]
```

#### Timestep Recommendations

| Use Case | Timesteps | Quality | RTF (Approx) | When to Use |
|----------|-----------|---------|--------------|-------------|
| **Fast draft** | 5-8 | Good | ~0.10 | Quick iterations, testing |
| **Standard quality** | 10-15 | Very Good | ~0.15 | Default production use |
| **High quality** | 20-30 | Excellent | ~0.25 | Final outputs, critical applications |
| **Maximum quality** | 40+ | Best | ~0.40+ | Reference quality, benchmarking |

**Default Value:** `inference_timesteps=10`

**Trade-off:** Linear scaling between timesteps and generation time. Doubling timesteps roughly doubles RTF while providing diminishing quality returns beyond ~30 steps.

**Sources:** [src/voxcpm/core.py:167](), [src/voxcpm/model/voxcpm.py:172-177](), [src/voxcpm/model/voxcpm2.py:221-226]()

---

## Audio Processing Parameters

### Text Normalization (`normalize`)

The `normalize` parameter controls whether to use the `TextNormalizer` for text preprocessing.

#### Text Normalization Pipeline

```mermaid
graph LR
    Input["Input Text<br/>'Hello 123'"]
    
    NormalizeCheck{normalize=True?}
    Input --> NormalizeCheck
    
    NormalizeCheck -->|Yes| TextNormalizer["TextNormalizer<br/>(WeTextProcessing)"]
    NormalizeCheck -->|No| Direct["Direct to Tokenizer<br/>(Native Mode)"]
    
    TextNormalizer --> Normalized["Normalized Text<br/>'Hello one hundred<br/>twenty three'"]
    Direct --> Raw["Raw Text<br/>'Hello 123'"]
    
    Normalized --> Tokenizer["LlamaTokenizerFast"]
    Raw --> Tokenizer
    
    Tokenizer --> BaseLM["base_lm"]
```

#### When to Use Text Normalization

| normalize=True | normalize=False |
|----------------|-----------------|
| ✅ Regular text with numbers | ✅ Phoneme input mode |
| ✅ Abbreviations (e.g., "Dr.") | ✅ Mathematical formulas |
| ✅ Dates, times, currencies | ✅ Custom pronunciation |
| ✅ Standard punctuation | ✅ Raw text support |
| ❌ Disables phoneme input | ❌ Numbers not normalized |

**Default Value:** `normalize=False` (preserves native raw text support)

**Important:** When `normalize=True`, phoneme input and formula symbols may not work correctly as the normalizer will transform them.

**Sources:** [src/voxcpm/core.py:172](), [src/voxcpm/core.py:91-98]()

---

### Prompt Audio Denoising (`denoise`)

The `denoise` parameter controls whether to use `ZipEnhancer` for prompt audio preprocessing.

#### Denoising Pipeline

```mermaid
graph TB
    PromptAudio["Prompt Audio<br/>(reference.wav)"]
    
    DenoiseCheck{denoise=True?}
    PromptAudio --> DenoiseCheck
    
    DenoiseCheck -->|Yes| ZipEnhancer["ZipEnhancer<br/>(iic/speech_zipenhancer)"]
    DenoiseCheck -->|No| Direct["Direct Processing"]
    
    ZipEnhancer --> Denoise["Acoustic Noise<br/>Suppression"]
    Denoise --> Resample["Resample to 16kHz"]
    
    Direct --> OriginalSR["Preserve Original SR<br/>(up to 48kHz)"]
    
    Resample --> FeatEnc["feat_encoder"]
    OriginalSR --> FeatEnc
    
    FeatEnc --> Generation["Speech Generation"]
```

#### Denoising Trade-offs

| Aspect | denoise=True | denoise=False |
|--------|--------------|---------------|
| **Noise removal** | ✅ Removes background noise | ❌ Preserves all audio as-is |
| **Audio quality** | May introduce artifacts | Preserves original fidelity |
| **Sampling rate** | ⚠️ Limited to 16kHz for prompt | ✅ 48kHz supported for output |
| **Use case** | Noisy recordings | Clean studio audio |
| **Voice cloning** | Cleaner timbre extraction | Higher quality ceiling |

**Default Value:** `denoise=True` (initialized in core API)

**Sources:** [src/voxcpm/core.py:17-19](), [src/voxcpm/core.py:93-98]()

---

## Quality Control Parameters

### Retry Mechanism

VoxCPM includes an automatic retry system to handle unstable generation cases, particularly for very long outputs or cases where the model fails to stop (e.g., repeating tokens).

#### Retry Logic Flow

```mermaid
graph TB
    Start["Start Generation"] --> Generate["_generate call"]
    Generate --> Check{retry_badcase=True?}
    
    Check -->|No| Return["Return Audio"]
    Check -->|Yes| Validate["Validate Length Ratio"]
    
    Validate --> RatioCheck{"Length Ratio <<br/>threshold?"}
    
    RatioCheck -->|No| Return
    RatioCheck -->|Yes| BadCase["Bad Case Detected<br/>(unstoppable/too long)"]
    
    BadCase --> CountCheck{"Retry Count <<br/>max_times?"}
    
    CountCheck -->|Yes| IncrementRetry["Increment Retry Counter"]
    IncrementRetry --> Generate
    
    CountCheck -->|No| GiveUp["Return Best Attempt"]
    GiveUp --> Return
```

#### Retry Parameters

**`retry_badcase`** (boolean)
- **Default:** `True`
- **Purpose:** Enable automatic retry for unstable generation.

**`retry_badcase_max_times`** (integer)
- **Default:** `3`
- **Purpose:** Maximum number of retry attempts before returning the last attempt.

**`retry_badcase_ratio_threshold`** (float)
- **Default:** `6.0`
- **Purpose:** Audio-to-text length ratio threshold for detecting "bad cases".
- **Calculation:** `audio_duration_seconds / text_length_characters`. A high ratio typically indicates the model is generating silence or repeating sounds without hitting the stop token.

**Sources:** [src/voxcpm/core.py:169-171]()

---

## Usage Examples

### Example 1: Fast Draft Generation

```python
wav = model.generate(
    target_text="Quick test of speech synthesis.",
    cfg_value=1.5,              # Lower guidance for speed
    inference_timesteps=5,      # Minimal timesteps
    normalize=False,
    retry_badcase=False         # Skip retry logic
)
```

---

### Example 2: High-Quality Voice Cloning (VoxCPM2)

```python
wav = model.generate(
    target_text="This is a high-quality voice clone demonstration.",
    reference_wav_path="clean_reference.wav", # VoxCPM2 specific
    cfg_value=2.0,              
    inference_timesteps=20,     # High quality
    normalize=False,
    retry_badcase=True,
    retry_badcase_max_times=5
)
```

**Sources:** [src/voxcpm/core.py:154-173]()

---

## Parameter Reference Table

| Parameter | Type | Default | Affects |
|-----------|------|---------|---------|
| `cfg_value` | float | 2.0 | Diffusion guidance strength |
| `inference_timesteps` | int | 10 | Diffusion quality/speed |
| `normalize` | bool | False | Text preprocessing (WeTextProcessing) |
| `denoise` | bool | True | Prompt audio noise suppression |
| `retry_badcase` | bool | True | Quality control (length ratio check) |
| `retry_badcase_max_times` | int | 3 | Retry attempts |
| `retry_badcase_ratio_threshold` | float | 6.0 | Bad case detection sensitivity |
| `min_length` | int | 0 | Minimum generated sequence length |
| `max_len` | int | 2048 | Maximum generated sequence length |
| `seed` | int | None | Deterministic generation seed |

**Sources:** [src/voxcpm/core.py:160-173](), [src/voxcpm/model/voxcpm2.py:221-236]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)
- [assets/voxcpm_model.png](assets/voxcpm_model.png)

</details>



## Purpose and Scope

This page provides a deep dive into VoxCPM's internal architecture, explaining how the system components are organized and interact to deliver tokenizer-free text-to-speech synthesis. The architecture consists of three main layers: an orchestration layer that handles user requests, a core TTS engine containing the neural network components, and supporting systems for preprocessing and enhancement.

For specific implementation details of individual components, see the following subsections:
- System Overview: [System Overview](#5.1) — High-level pipeline and data flow.
- VoxCPMModel and VoxCPM2Model: [VoxCPMModel and VoxCPM2Model](#5.2) — Core model classes and inference logic.
- Language Model Backbone: [Language Model Backbone](#5.3) — MiniCPM-4 backbone and KV caching.
- Audio VAE: [Audio VAE](#5.4) — Asymmetric encoder/decoder for 48kHz output.
- Diffusion Module: [Diffusion Module](#5.5) — LocDiT and UnifiedCFM implementation.
- Text Processing Pipeline: [Text Processing Pipeline](#5.6) — Text normalization and paragraph splitting.
- Audio Enhancement: [Audio Enhancement](#5.7) — ZipEnhancer for denoising reference audio.
- Local Encoder: [Local Encoder](#5.8) — Bridging audio features to the LM space.

---

## High-Level Architecture

VoxCPM follows a three-tier architecture pattern that separates concerns between orchestration, core TTS generation, and auxiliary processing.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Orchestration Layer"
        VoxCPM["VoxCPM<br/>src/voxcpm/core.py"]
    end
    
    subgraph "Core TTS Engine"
        VoxCPMModel["VoxCPMModel / VoxCPM2Model<br/>src/voxcpm/model/voxcpm.py"]
        
        subgraph "Neural Components"
            BaseLM["base_lm<br/>MiniCPMModel"]
            ResLM["residual_lm<br/>MiniCPMModel"]
            FeatEnc["feat_encoder<br/>VoxCPMLocEnc"]
            FeatDec["feat_decoder<br/>UnifiedCFM (LocDiT)"]
            AudioVAE["audio_vae<br/>AudioVAE / AudioVAEV2"]
        end
    end
    
    subgraph "Supporting Systems"
        TextNorm["TextNormalizer<br/>src/voxcpm/utils/text_normalize.py"]
        ZipEnh["ZipEnhancer<br/>src/voxcpm/zipenhancer.py"]
    end
    
    subgraph "Configuration"
        LoRAConf["LoRAConfig<br/>src/voxcpm/model/voxcpm.py"]
        VoxCPMConfig["VoxCPMConfig<br/>src/voxcpm/model/voxcpm.py"]
    end
    
    VoxCPM --> VoxCPMModel
    VoxCPM --> TextNorm
    VoxCPM --> ZipEnh
    VoxCPM --> LoRAConf
    
    VoxCPMModel --> BaseLM
    VoxCPMModel --> ResLM
    VoxCPMModel --> FeatEnc
    VoxCPMModel --> FeatDec
    VoxCPMModel --> AudioVAE
    
    LoRAConf -.-> BaseLM
    LoRAConf -.-> ResLM
    LoRAConf -.-> FeatDec
```

**Orchestration Layer (`VoxCPM`)**: The `VoxCPM` class [src/voxcpm/core.py:9-280]() serves as the primary API endpoint, managing model lifecycle, coordinating preprocessing, and exposing high-level generation methods (`generate`, `generate_streaming`).

**Core TTS Engine (`VoxCPMModel`)**: The `VoxCPMModel` class [src/voxcpm/model/voxcpm.py:105-187]() implements the tokenizer-free TTS architecture with five neural components: `base_lm` and `residual_lm` (dual language models), `feat_encoder` (VoxCPMLocEnc), `feat_decoder` (UnifiedCFM with LocDiT), and `audio_vae`.

**Supporting Systems**: `TextNormalizer` handles text preprocessing including formula expansion and pronunciation normalization. `ZipEnhancer` [src/voxcpm/zipenhancer.py:17-76]() provides acoustic noise suppression for reference audio.

**Configuration**: `LoRAConfig` [src/voxcpm/model/voxcpm.py:86-100]() enables parameter-efficient fine-tuning by selectively applying LoRA adapters to language models, diffusion transformer, and projection layers.

**Sources:** [src/voxcpm/core.py:9-280](), [src/voxcpm/model/voxcpm.py:105-187](), [README.md:37-50]()

---

## Core Components Overview

The following table summarizes the key neural network components and their responsibilities:

| Component | Class/Module | Role | Key Logic |
|-----------|--------------|------|-----------|
| **Language Model (Base)** | `base_lm` (MiniCPMModel) | Primary autoregressive generation | [src/voxcpm/model/voxcpm.py:127-128]() |
| **Language Model (Residual)** | `residual_lm` (MiniCPMModel) | Acoustic detail refinement | [src/voxcpm/model/voxcpm.py:138-139]() |
| **FSQ Quantization** | `fsq_layer` (ScalarQuantizationLayer) | Semantic-acoustic decoupling | [src/voxcpm/model/voxcpm.py:167-172]() |
| **Local Encoder** | `feat_encoder` (VoxCPMLocEnc) | Reference audio encoding | [src/voxcpm/model/voxcpm.py:149]() |
| **Local DiT** | `feat_decoder` (UnifiedCFM) | Diffusion-based generation | [src/voxcpm/model/voxcpm.py:159-164]() |
| **Audio VAE** | `audio_vae` (AudioVAE/V2) | Audio codec & Super-resolution | [src/voxcpm/model/voxcpm.py:184-186]() |

The architecture achieves implicit semantic-acoustic decoupling through hierarchical language modeling: `base_lm` focuses on semantic content while `residual_lm` adds acoustic detail. FSQ quantization between them enforces this separation.

**Sources:** [src/voxcpm/model/voxcpm.py:105-187](), [README.md:37-50]()

---

## Data Flow Through Inference Pipeline

### Method-Level Data Flow

```mermaid
flowchart TD
    subgraph "VoxCPM.generate()"
        Input["text<br/>reference_wav_path<br/>prompt_wav_path"]
        ValidateInput["Input validation<br/>[core.py:177-185]"]
        Denoise["ZipEnhancer.enhance()<br/>[core.py:196-197]"]
        BuildCache["VoxCPMModel.build_prompt_cache()<br/>[core.py:198-201]"]
        Normalize["TextNormalizer.normalize()<br/>[core.py:206-209]"]
        GenWithCache["VoxCPMModel._generate_with_prompt_cache()<br/>[core.py:211-222]"]
        Output["numpy.ndarray<br/>waveform"]
    end
    
    subgraph "VoxCPMModel._generate_with_prompt_cache()"
        TokenizeText["LlamaTokenizer<br/>text → token_ids"]
        EncodeRef["feat_encoder.forward()<br/>audio → ref_features"]
        
        subgraph "Autoregressive Loop"
            BaseLMFwd["base_lm.forward()<br/>token_ids + ref_features"]
            FSQQuant["fsq_layer.forward()<br/>semantic codes"]
            ResLMFwd["residual_lm.forward()<br/>base_output → acoustic codes"]
            StopCheck["Stop token detection"]
        end
        
        DiffusionGen["feat_decoder.forward()<br/>UnifiedCFM (LocDiT)<br/>inference_timesteps steps"]
        VAEDecode["audio_vae.decode()<br/>features → waveform"]
    end
    
    Input --> ValidateInput
    ValidateInput --> Denoise
    Denoise --> BuildCache
    ValidateInput --> BuildCache
    BuildCache --> Normalize
    Normalize --> GenWithCache
    
    GenWithCache --> TokenizeText
    GenWithCache --> EncodeRef
    TokenizeText --> BaseLMFwd
    EncodeRef --> BaseLMFwd
    BaseLMFwd --> FSQQuant
    FSQQuant --> ResLMFwd
    ResLMFwd --> StopCheck
    StopCheck -->|not stopped| BaseLMFwd
    StopCheck -->|stopped| DiffusionGen
    DiffusionGen --> VAEDecode
    VAEDecode --> Output
```

The inference pipeline begins in `VoxCPM.generate()` [src/voxcpm/core.py:129-232](), which validates inputs, optionally denoises reference audio with `ZipEnhancer.enhance()` [src/voxcpm/zipenhancer.py:43-76](), builds a prompt cache if reference audio is provided, and normalizes text if requested. The core generation happens in `VoxCPMModel._generate_with_prompt_cache()`, which tokenizes text, encodes reference audio features using `feat_encoder`, runs the dual language model autoregressive loop until a stop token is detected, applies conditional flow matching diffusion through `feat_decoder` (LocDiT), and decodes the final waveform through `audio_vae`.

**Sources:** [src/voxcpm/core.py:129-232](), [src/voxcpm/model/voxcpm.py:105-187](), [src/voxcpm/zipenhancer.py:43-76]()

---

## Initialization and Configuration

### Model Loading Sequence

```mermaid
flowchart LR
    subgraph "from_pretrained()"
        RepoID["hf_model_id<br/>e.g., 'openbmb/VoxCPM2'"]
        Snapshot["snapshot_download()<br/>Hugging Face Hub<br/>[core.py:113-117]"]
        LocalPath["local_path<br/>cached model directory"]
    end
    
    subgraph "VoxCPM.__init__()"
        InitModel["VoxCPMModel.from_local()<br/>[core.py:44]"]
        InitLoRA["LoRAConfig setup<br/>[core.py:36-42]"]
        LoadLoRA["load_lora_weights()<br/>[core.py:47-50]"]
        InitDenoiser["ZipEnhancer.__init__()<br/>[core.py:53-57]"]
        Warmup["Warmup generation<br/>[core.py:59-62]"]
    end
    
    subgraph "VoxCPMModel.from_local()"
        LoadConfig["config.json<br/>VoxCPMConfig"]
        LoadWeights["model.safetensors<br/>base_lm, residual_lm"]
        LoadVAE["audiovae.pth<br/>AudioVAE weights"]
        ApplyLoRA["_apply_lora()<br/>[voxcpm.py:191-194]"]
    end
    
    RepoID --> Snapshot
    Snapshot --> LocalPath
    LocalPath --> InitModel
    
    InitModel --> LoadConfig
    LoadConfig --> LoadWeights
    LoadWeights --> LoadVAE
    LoadVAE --> ApplyLoRA
    
    InitModel --> InitLoRA
    InitLoRA --> LoadLoRA
    InitModel --> InitDenoiser
    InitDenoiser --> Warmup
```

The model loading process starts with `VoxCPM.from_pretrained()` [src/voxcpm/core.py:64-127](), which downloads the model from Hugging Face Hub. The constructor initializes `VoxCPMModel` (or `VoxCPM2Model`) from the local path [src/voxcpm/core.py:44](), optionally applies LoRA layers [src/voxcpm/model/voxcpm.py:191-194](), initializes the `ZipEnhancer` denoiser [src/voxcpm/core.py:53-57](), and runs a warmup generation [src/voxcpm/core.py:59-62]().

**Sources:** [src/voxcpm/core.py:9-127](), [src/voxcpm/model/voxcpm.py:105-194]()

---

## LoRA Integration Architecture

VoxCPM supports parameter-efficient fine-tuning through LoRA (Low-Rank Adaptation), which can be selectively applied to different model components via `LoRAConfig` [src/voxcpm/model/voxcpm.py:86-100]().

### LoRA Configuration and State Management

```mermaid
graph TB
    subgraph "LoRAConfig"
        EnableLM["enable_lm: bool<br/>base_lm + residual_lm"]
        EnableDiT["enable_dit: bool<br/>feat_decoder"]
        EnableProj["enable_proj: bool<br/>projection layers"]
        Rank["r: int<br/>Rank of LoRA matrices"]
        Alpha["alpha: int<br/>Scaling factor"]
    end
    
    subgraph "VoxCPM API"
        LoadLora["load_lora(path)<br/>[core.py:237-255]"]
        UnloadLora["unload_lora()<br/>[core.py:257-259]"]
        SetEnabled["set_lora_enabled(bool)<br/>[core.py:261-267]"]
    end
    
    subgraph "VoxCPMModel Delegation"
        ApplyLoRA["_apply_lora()<br/>apply_lora_to_named_linear_modules"]
        ResetWeights["reset_lora_weights()"]
    end
    
    EnableLM --> ApplyLoRA
    EnableDiT --> ApplyLoRA
    EnableProj --> ApplyLoRA
    
    LoadLora --> ApplyLoRA
    UnloadLora --> ResetWeights
```

The `VoxCPM` class provides a high-level API [src/voxcpm/core.py:237-280]() that delegates to `VoxCPMModel` methods. `_apply_lora()` [src/voxcpm/model/voxcpm.py:191-194]() uses `apply_lora_to_named_linear_modules` [src/voxcpm/model/voxcpm.py:43]() to inject LoRA layers into the specified target modules.

**Sources:** [src/voxcpm/core.py:237-280](), [src/voxcpm/model/voxcpm.py:86-100](), [src/voxcpm/model/voxcpm.py:191-194]()

---

## Model Version Differences

VoxCPM2 introduces significant architectural upgrades over VoxCPM1.5:

| Feature | VoxCPM1.5 | VoxCPM2 |
|---------|-----------|---------|
| **Parameters** | 800M | 2B |
| **Backbone** | MiniCPM-4 | MiniCPM-4 |
| **Audio Output** | 44.1kHz | 48kHz (Studio Quality) |
| **Audio VAE** | AudioVAE | AudioVAEV2 (Asymmetric) |
| **New Capabilities** | Cloning | Voice Design, Controllable Cloning |
| **Language Support** | Multilingual | 30 Languages |

VoxCPM2 uses `AudioVAEV2` with an asymmetric design that accepts 16kHz reference audio and outputs 48kHz audio directly [README.md:47]().

**Sources:** [README.md:39-47](), [README.md:59-64]()

---

## Streaming Generation Architecture

VoxCPM supports both non-streaming and streaming generation modes through a unified internal generator pattern:

```mermaid
flowchart TD
    subgraph "API Layer"
        GenerateSync["VoxCPM.generate()<br/>Returns single array"]
        GenerateStream["VoxCPM.generate_streaming()<br/>Returns generator"]
    end
    
    subgraph "Internal Generator"
        GenInternal["VoxCPM._generate()<br/>[core.py:135-232]"]
        GenWithCache["VoxCPMModel._generate_with_prompt_cache()"]
    end
    
    GenerateSync --> GenInternal
    GenerateStream --> GenInternal
    GenInternal --> GenWithCache
    GenWithCache -->|yields chunks| GenerateStream
    GenWithCache -->|concatenates| GenerateSync
```

The architecture uses a single internal generator `_generate()` [src/voxcpm/core.py:135-232]() that yields audio chunks. `generate()` calls `next()` on the generator to return the first chunk or final result [src/voxcpm/core.py:130](), while `generate_streaming()` returns the generator directly [src/voxcpm/core.py:132-133]().

**Sources:** [src/voxcpm/core.py:129-133](), [src/voxcpm/core.py:135-232]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)
- [assets/voxcpm_model.png](assets/voxcpm_model.png)

</details>



This page provides a high-level overview of the VoxCPM system architecture, showing how the major components interact to provide tokenizer-free text-to-speech generation with zero-shot voice cloning and natural language voice design.

VoxCPM2 introduces a four-stage pipeline (**LocEnc, TSLM, RALM, LocDiT**) and supports 48kHz audio output via an asymmetric AudioVAE. The system is divided into the **User Interface Layer**, the **Core TTS Engine** (orchestration and model components), and **Supporting Systems** (text processing and audio enhancement).

For detailed information on specific components, see:
- Neural network architecture: [Language Model Backbone (5.3)](5.3), [Audio VAE (5.4)](5.4), [Diffusion Module (5.5)](5.5)
- Processing pipelines: [Text Processing Pipeline (5.6)](5.6), [Audio Enhancement (5.7)](5.7)
- Core model implementation: [VoxCPMModel and VoxCPM2Model (5.2)](5.2)

## Three-Tier System Architecture

VoxCPM implements a three-tier architecture separating user interfaces, core TTS engine, and supporting systems.

### Overall System Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Tool<br/>'voxcpm' command<br/>src/voxcpm/cli.py"]
        WebDemo["Web Demo<br/>Gradio Interface<br/>app.py"]
        PythonAPI["Python API<br/>'VoxCPM' class<br/>src/voxcpm/core.py"]
    end
    
    subgraph "Core TTS Engine"
        VoxCPMCore["'VoxCPM' Orchestrator<br/>src/voxcpm/core.py"]
        VoxCPM2Model["'VoxCPM2Model'<br/>2B 48kHz Pipeline<br/>src/voxcpm/model/voxcpm2.py"]
        VoxCPMModel["'VoxCPMModel'<br/>Legacy 1.5 Pipeline<br/>src/voxcpm/model/voxcpm.py"]
        
        subgraph "Model Components (VoxCPM2)"
            MiniCPM["'base_lm' & 'residual_lm'<br/>MiniCPM-4 Backbone<br/>2B params"]
            AudioVAE["'audiovae'<br/>48kHz Asymmetric VAE<br/>src/voxcpm/model/audiovae/"]
            LocDiT["'feat_decoder'<br/>LocDiT V2 Diffusion<br/>src/voxcpm/model/locdecoder/"]
            LocEnc["'feat_encoder'<br/>VoxCPMLocEnc<br/>src/voxcpm/model/locencoder/"]
        end
    end
    
    subgraph "Supporting Systems"
        ZipEnhancer["'ZipEnhancer'<br/>Audio Denoising<br/>src/voxcpm/zipenhancer.py"]
        TextNorm["'TextNormalizer'<br/>Text Processing<br/>src/voxcpm/utils/text_normalize.py"]
    end
    
    subgraph "External Resources"
        HFHub["Hugging Face Hub<br/>openbmb/VoxCPM2"]
        ModelScope["ModelScope<br/>speech_zipenhancer"]
    end
    
    CLI --> VoxCPMCore
    WebDemo --> VoxCPMCore
    PythonAPI --> VoxCPMCore
    
    VoxCPMCore --> VoxCPM2Model
    VoxCPMCore --> VoxCPMModel
    VoxCPMCore --> ZipEnhancer
    VoxCPMCore --> TextNorm
    
    VoxCPM2Model --> MiniCPM
    VoxCPM2Model --> AudioVAE
    VoxCPM2Model --> LocDiT
    VoxCPM2Model --> LocEnc
    
    HFHub -.->|"snapshot_download()"| VoxCPMCore
    ModelScope -.->|"ZipEnhancer()"| ZipEnhancer
```

**Sources:** [src/voxcpm/core.py:13-80](), [src/voxcpm/model/voxcpm2.py:1-50](), [src/voxcpm/zipenhancer.py:1-76](), [README.md:33-47]()

### Architecture Layers

| Layer | Components | Purpose |
|-------|-----------|---------|
| **User Interfaces** | CLI (`voxcpm` command), Web Demo (`app.py`), Python API (`VoxCPM.from_pretrained()`) | Provide multiple access points for users to interact with the TTS system |
| **Core TTS Engine** | `VoxCPM` orchestrator, `VoxCPM2Model`, `base_lm`, `residual_lm`, `audiovae`, `feat_encoder`, `feat_decoder` | Implement the tokenizer-free speech generation pipeline with dual language model architecture |
| **Supporting Systems** | `ZipEnhancer`, `TextNormalizer` | Handle preprocessing (text normalization and audio denoising) |
| **External Resources** | Hugging Face Hub, ModelScope | Provide model distribution and download capabilities |

**Sources:** [src/voxcpm/core.py:13-152](), [README.md:33-58]()

## Core Components

### VoxCPM Orchestrator

The `VoxCPM` class ([src/voxcpm/core.py:13-160]()) serves as the main orchestration layer, coordinating all system components and providing a unified interface for speech generation.

**Key Responsibilities:**

| Responsibility | Method/Attribute | Description |
|---------------|------------------|-------------|
| Model Selection | `arch` check | Detects `voxcpm` vs `voxcpm2` architecture from `config.json` |
| Audio Enhancement | `denoiser: ZipEnhancer` | Optional audio denoising pipeline for reference audio |
| Text Normalization | `text_normalizer: TextNormalizer` | Lazy-loaded text preprocessing via WeTextProcessing |
| Generation Pipeline | `generate()`, `generate_streaming()` | Public API for speech synthesis and streaming |
| LoRA Management | `load_lora_weights()` | Dynamic LoRA weight management for fine-tuned voices |

**Constructor:**
```python
VoxCPM(
    voxcpm_model_path: str,           # Local path to model assets
    zipenhancer_model_path: str,      # ModelScope denoiser model ID
    enable_denoiser: bool = True,     # Enable audio denoising
    optimize: bool = True,            # Enable torch.compile
    lora_config: Optional[LoRAConfig], # LoRA configuration
    lora_weights_path: Optional[str]  # Path to LoRA weights
)
```

**Sources:** [src/voxcpm/core.py:13-80](), [src/voxcpm/core.py:53-65]()

### VoxCPM2Model - Core TTS Engine

The `VoxCPM2Model` class ([src/voxcpm/model/voxcpm2.py]()) implements the updated tokenizer-free speech generation pipeline with four main neural network components:

| Component | Code Entity | Purpose |
|-----------|-----------|---------|
| **TSLM** | `base_lm` | MiniCPM-4 backbone for text-to-semantic understanding |
| **RALM** | `residual_lm` | Refinement LM for semantic-to-acoustic mapping |
| **LocEnc** | `feat_encoder` | Encodes 16kHz reference audio into LM hidden space |
| **LocDiT** | `feat_decoder` | Diffusion transformer generating continuous latent features |
| **Audio VAE** | `audiovae` | Asymmetric codec (16kHz in / 48kHz out) for super-resolution |

**Sources:** [src/voxcpm/model/voxcpm2.py:1-50](), [README.md:33-47]()

## Model Loading and Initialization

The system supports flexible model loading from Hugging Face Hub or local directories, with automatic architecture detection.

### Model Loading Flow

```mermaid
flowchart TD
    User["User Code"]
    FromPretrained["VoxCPM.from_pretrained()"]
    CheckPath["os.path.isdir(repo_id)"]
    LocalPath["Local Directory Path"]
    HubDownload["snapshot_download()<br/>from huggingface_hub"]
    
    CheckArch["Read config.json<br/>'architecture' field"]
    LoadV2["VoxCPM2Model.from_local()"]
    LoadV1["VoxCPMModel.from_local()"]
    
    LoadLoRA["load_lora_weights()<br/>if lora_weights_path"]
    LoadZipEnhancer["ZipEnhancer()<br/>if enable_denoiser"]
    WarmUp["Warm up with test sentence"]
    ReturnInstance["Return VoxCPM instance"]
    
    User --> FromPretrained
    FromPretrained --> CheckPath
    CheckPath -->|"True"| LocalPath
    CheckPath -->|"False"| HubDownload
    LocalPath --> CheckArch
    HubDownload --> CheckArch
    CheckArch -->|"voxcpm2"| LoadV2
    CheckArch -->|"voxcpm"| LoadV1
    LoadV2 --> LoadLoRA
    LoadV1 --> LoadLoRA
    LoadLoRA --> LoadZipEnhancer
    LoadZipEnhancer --> WarmUp
    WarmUp --> ReturnInstance
```

**Sources:** [src/voxcpm/core.py:53-71](), [src/voxcpm/core.py:89-152]()

## Inference Data Flow

The complete data flow from text input to 48kHz audio output involves multiple processing stages coordinated by the `VoxCPM` orchestrator.

### End-to-End Inference Pipeline (VoxCPM2)

```mermaid
flowchart LR
    subgraph Input
        Text["Target Text<br/>(Instruction) + Content"]
        RefAudio["Reference Audio<br/>(16kHz)"]
        RefWav["reference_wav_path<br/>(Voice Cloning)"]
    end
    
    subgraph Preprocessing
        TN["'TextNormalizer.normalize()'"]
        ZE["'ZipEnhancer.enhance()'"]
    end
    
    subgraph "Core Generation (VoxCPM2Model)"
        subgraph "Stage 1: LocEnc"
            LE["'feat_encoder'"]
        end
        subgraph "Stage 2: TSLM"
            BLM["'base_lm'<br/>Text-to-Semantic"]
        end
        subgraph "Stage 3: RALM"
            RLM["'residual_lm'<br/>Acoustic Refinement"]
        end
        subgraph "Stage 4: LocDiT"
            FD["'feat_decoder'<br/>Diffusion Latents"]
        end
        AVAEDec["'audiovae.decode()'<br/>48kHz Output"]
    end
    
    subgraph Output
        Audio["48kHz Waveform<br/>numpy.ndarray"]
    end
    
    Text --> TN
    TN --> BLM
    
    RefAudio --> ZE
    RefWav --> ZE
    ZE --> LE
    LE --> BLM
    
    BLM --> RLM
    RLM --> FD
    FD --> AVAEDec
    AVAEDec --> Audio
```

**Sources:** [src/voxcpm/core.py:160-230](), [src/voxcpm/model/voxcpm2.py:1-50](), [README.md:33-47]()

### Generation API Methods

The `VoxCPM` class provides two public methods for speech generation:

**Non-streaming Generation:**
```python
wav = model.generate(
    text="Target text",
    reference_wav_path="path/to/voice.wav", # VoxCPM2 Cloning
    prompt_wav_path=None,                  # Legacy Cloning
    cfg_value=2.0,                         # CFG scale
    inference_timesteps=10,                # Diffusion steps
    normalize=True                         # Enable text normalization
)
# Returns: numpy.ndarray (48kHz audio for VoxCPM2)
```

**Streaming Generation:**
```python
for chunk in model.generate_streaming(text="...", ...):
    # chunk: numpy.ndarray (audio segment)
    process_audio_chunk(chunk)
```

**Implementation Details:**
- `generate()` calls `_generate(streaming=False)` and returns a single array [src/voxcpm/core.py:154-155]().
- `generate_streaming()` calls `_generate(streaming=True)` and yields chunks [src/voxcpm/core.py:157-158]().
- Both delegate to the underlying `tts_model` inference logic [src/voxcpm/core.py:228]().

**Sources:** [src/voxcpm/core.py:154-230](), [README.md:97-146]()

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | Required | Input text. Supports control instructions in parentheses, e.g., `"(cheerful)Hello"` |
| `reference_wav_path` | str | None | **VoxCPM2 only**: Path to reference audio for controllable voice cloning |
| `prompt_wav_path` | str | None | Legacy reference audio path for Ultimate Cloning |
| `cfg_value` | float | 2.0 | Classifier-Free Guidance scale for style adherence |
| `inference_timesteps` | int | 10 | Diffusion steps (LocDiT) |
| `normalize` | bool | False | Enable WeTextProcessing normalization |
| `denoise` | bool | False | Enable ZipEnhancer denoising for reference audio |
| `retry_badcase` | bool | True | Auto-retry on generation failures |

**Sources:** [src/voxcpm/core.py:160-180](), [README.md:115-146]()

---

# Page: VoxCPMModel and VoxCPM2Model

# VoxCPMModel and VoxCPM2Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/model/__init__.py](src/voxcpm/model/__init__.py)
- [src/voxcpm/model/utils.py](src/voxcpm/model/utils.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [src/voxcpm/modules/layers/__init__.py](src/voxcpm/modules/layers/__init__.py)
- [src/voxcpm/modules/layers/scalar_quantization_layer.py](src/voxcpm/modules/layers/scalar_quantization_layer.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



`VoxCPMModel` and `VoxCPM2Model` are the core neural network classes that implement VoxCPM's tokenizer-free text-to-speech generation. These classes orchestrate the dual language model architecture with diffusion-based feature generation, supporting zero-shot voice cloning and voice design.

## Class Overview

The codebase provides two primary model versions:
*   **VoxCPMModel (v1/v1.5)**: The initial architecture with a 6-layer residual LM and 4-layer DiT. [src/voxcpm/model/voxcpm.py:113]()
*   **VoxCPM2Model (v2)**: An upgraded architecture featuring an 8-layer residual LM, improved AudioVAE (48kHz), and a reference audio stream for enhanced voice cloning. [src/voxcpm/model/voxcpm2.py:157]()

### Core Architecture Components

Both models follow a four-stage pipeline, mapping natural language instructions to high-fidelity audio features.

**Key Components Diagram (VoxCPM2)**

```mermaid
graph TB
    subgraph VoxCPM2Model["VoxCPM2Model (nn.Module)"]
        direction TB
        
        subgraph LanguageModels["Language Models"]
            BaseLM["base_lm [MiniCPMModel]<br/>Text-Semantic LM"]
            ResidualLM["residual_lm [MiniCPMModel]<br/>Residual Acoustic LM"]
        end
        
        subgraph FeatureProcessing["Feature Processing"]
            FeatEncoder["feat_encoder [VoxCPMLocEnc]"]
            FeatDecoder["feat_decoder [UnifiedCFM + VoxCPMLocDiTV2]"]
        end
        
        subgraph ProjectionLayers["Projection Layers"]
            FSQLayer["fsq_layer [ScalarQuantizationLayer]"]
            EncToLMProj["enc_to_lm_proj [Linear]"]
            LMToDiTProj["lm_to_dit_proj [Linear]"]
            ResToDiTProj["res_to_dit_proj [Linear]"]
            FusionProj["fusion_concat_proj [Linear]"]
        end
        
        subgraph StopControl["Stop Control"]
            StopProj["stop_proj [Linear]"]
            StopActn["stop_actn [SiLU]"]
            StopHead["stop_head [Linear]"]
        end
        
        AudioVAE["audio_vae [AudioVAEV2]<br/>48kHz codec"]
    end
    
    FeatEncoder --> EncToLMProj --> BaseLM
    BaseLM --> FSQLayer --> ResidualLM
    BaseLM --> LMToDiTProj --> FeatDecoder
    ResidualLM --> ResToDiTProj --> FeatDecoder
    BaseLM --> StopProj --> StopActn --> StopHead
```

**Sources:** [src/voxcpm/model/voxcpm.py:113-196](), [src/voxcpm/model/voxcpm2.py:157-253]()

## Architectural Differences (v1 vs v2)

| Feature | VoxCPMModel (v1.5) | VoxCPM2Model (v2) |
| :--- | :--- | :--- |
| **Residual LM Layers** | 6 layers [src/voxcpm/model/voxcpm.py:149]() | 8 layers [src/voxcpm/model/voxcpm2.py:195]() |
| **Patch Size** | 2 [src/voxcpm/model/voxcpm.py:78]() | 4 [src/voxcpm/model/voxcpm2.py:122]() |
| **Audio VAE** | 16kHz or 44.1kHz [src/voxcpm/model/voxcpm.py:118]() | 48kHz (AudioVAEV2) [src/voxcpm/model/voxcpm2.py:162]() |
| **Reference Stream** | Shared with prompt [src/voxcpm/model/voxcpm.py:657]() | Dedicated `reference_wav_path` [src/voxcpm/model/voxcpm2.py:341]() |
| **Max Length** | 4096 tokens [src/voxcpm/model/voxcpm.py:88]() | 8192 tokens [src/voxcpm/model/voxcpm2.py:133]() |
| **DiT Architecture** | VoxCPMLocDiT [src/voxcpm/model/voxcpm.py:175]() | VoxCPMLocDiTV2 [src/voxcpm/model/voxcpm2.py:223]() |
| **SQ Latent Dim** | 256 [src/voxcpm/model/voxcpm.py:81]() | 512 [src/voxcpm/model/voxcpm2.py:126]() |

**Sources:** [src/voxcpm/model/voxcpm.py:58-108](), [src/voxcpm/model/voxcpm2.py:101-153]()

## Model Initialization and Factory

The models are typically instantiated via the `from_local` static method, which handles configuration loading, tokenizer initialization, and weight loading from Safetensors.

**Initialization Process**

```mermaid
graph TB
    Path["Model Path (Local Directory)"]
    
    subgraph Factory["VoxCPMModel.from_local()"]
        LoadConfig["Load config.json [VoxCPMConfig]"]
        InitTokenizer["LlamaTokenizerFast.from_pretrained()"]
        InitVAE["AudioVAE.from_pretrained()"]
        
        subgraph ClassSelection["Model Selection"]
            CheckV2{"is_v2?"}
            V1Class["VoxCPMModel"]
            V2Class["VoxCPM2Model"]
        end
        
        LoadWeights["load_file(model.safetensors)"]
        SetEval["model.eval()"]
    end
    
    Path --> LoadConfig
    LoadConfig --> InitTokenizer
    LoadConfig --> InitVAE
    InitTokenizer --> CheckV2
    CheckV2 -- No --> V1Class
    CheckV2 -- Yes --> V2Class
    V1Class --> LoadWeights
    V2Class --> LoadWeights
    LoadWeights --> SetEval
```

**Sources:** [src/voxcpm/model/voxcpm.py:749-816](), [src/voxcpm/model/voxcpm2.py:791-863]()

## Inference and Generation

VoxCPM uses an autoregressive loop where the Language Models predict the "context" for a Local Diffusion Transformer (LocDiT), which then generates continuous audio features.

### Core Inference Loop (`_inference`)

The `_inference` method implements the generation logic:
1.  **Prefill Phase**: Processes prompt text and audio. The `feat_encoder` converts audio patches into embeddings for the `base_lm`. [src/voxcpm/model/voxcpm2.py:663-679]()
2.  **Autoregressive Loop**: 
    *   `base_lm` and `residual_lm` generate hidden states. [src/voxcpm/model/voxcpm2.py:714-723]()
    *   `feat_decoder` (UnifiedCFM) performs diffusion sampling to produce the next audio patch. [src/voxcpm/model/voxcpm2.py:701-706]()
    *   `stop_head` predicts the end of the sequence. [src/voxcpm/model/voxcpm2.py:734-736]()

**Data Flow: Natural Language to Audio Code**

```mermaid
sequenceDiagram
    participant Text as "Target Text Tokens"
    participant BaseLM as "base_lm [MiniCPMModel]"
    participant ResLM as "residual_lm [MiniCPMModel]"
    participant DiT as "feat_decoder [UnifiedCFM]"
    participant VAE as "audio_vae [AudioVAEV2]"
    
    Text->>BaseLM: "Input IDs"
    BaseLM->>ResLM: "Semantic Latents [ScalarQuantizationLayer]"
    BaseLM->>DiT: "Conditioning (lm_hidden)"
    ResLM->>DiT: "Conditioning (residual_hidden)"
    DiT->>VAE: "Sampled Latent Features [T, P, D]"
    VAE->>VAE: "48kHz Waveform Generation"
```

**Sources:** [src/voxcpm/model/voxcpm2.py:634-786]()

### Streaming Generation

Streaming is supported via `generate_streaming`. It yields audio chunks as they are generated. To ensure audio continuity, the model uses a sliding window for the VAE decoder to avoid boundary artifacts. [src/voxcpm/model/voxcpm2.py:341-389]()

## Prompt Caching System

To speed up multi-turn interactions or use the same voice for different texts, VoxCPM provides a prompt caching mechanism.

*   **build_prompt_cache**: Pre-encodes reference audio and text into a dictionary containing KV caches and latent features. [src/voxcpm/model/voxcpm2.py:401-463]()
*   **generate_with_prompt_cache**: Uses the cached KV states and audio features to skip the prefill phase for the prompt. [src/voxcpm/model/voxcpm2.py:503-544]()
*   **merge_prompt_cache**: Concatenates newly generated audio and text to the existing cache for conversation history. [src/voxcpm/model/voxcpm2.py:466-500]()

**Sources:** [src/voxcpm/model/voxcpm2.py:401-626]()

## Training Forward Pass

The `forward` method calculates two primary losses:
1.  **Diffusion Loss (`loss/diff`)**: Conditional Flow Matching loss from the `feat_decoder`. [src/voxcpm/model/voxcpm2.py:242]()
2.  **Stop Loss (`loss/stop`)**: Cross-entropy loss for the end-of-speech predictor. [src/voxcpm/model/voxcpm2.py:243]()

**Sources:** [src/voxcpm/model/voxcpm2.py:227-321]()

---

# Page: Language Model Backbone

# Language Model Backbone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/modules/minicpm4/__init__.py](src/voxcpm/modules/minicpm4/__init__.py)
- [src/voxcpm/modules/minicpm4/cache.py](src/voxcpm/modules/minicpm4/cache.py)
- [src/voxcpm/modules/minicpm4/config.py](src/voxcpm/modules/minicpm4/config.py)
- [src/voxcpm/modules/minicpm4/model.py](src/voxcpm/modules/minicpm4/model.py)

</details>



This page documents the language model (LM) backbone that powers VoxCPM's text-to-speech generation. The architecture consists of a dual-pathway language model based on MiniCPM-4, where a large `base_lm` handles text-semantic processing and a smaller `residual_lm` refines acoustic details. An FSQ (Finite Scalar Quantization) layer bridges these two pathways to decouple semantic and acoustic information.

## Purpose and Role

The language model backbone serves three primary functions in VoxCPM:

1.  **Semantic Processing**: The `base_lm` processes combined text and audio embeddings to learn semantic-level speech representations.
2.  **Acoustic Refinement**: The `residual_lm` refines acoustic details using quantized semantic features from `base_lm`.
3.  **Feature Conditioning**: Both LM outputs condition the LocDiT diffusion model for final audio feature generation.

This dual-pathway design enables semantic-acoustic decoupling, which improves the model's ability to generate contextually appropriate prosody while maintaining voice characteristics.

Sources: [src/voxcpm/modules/minicpm4/model.py:330-360]()

## Dual Language Model Architecture

The architecture separates semantic understanding from acoustic detail through two distinct `MiniCPMModel` instances.

### Code Entity Space Mapping

```mermaid
graph TB
    subgraph Input["Input Processing"]
        TextEmbed["base_lm.embed_tokens<br/>(nn.Embedding)"]
        AudioEmbed["enc_to_lm_proj<br/>(nn.Linear)"]
        CombinedEmbed["inputs_embeds<br/>(torch.Tensor)"]
    end
    
    subgraph BaseLM["base_lm (MiniCPMModel)"]
        BaseLMForward["base_lm.forward()<br/>32 layers"]
        BaseLMOutput["enc_outputs<br/>(Semantic Features)"]
    end
    
    subgraph FSQLayer["FSQ Quantization"]
        FSQProcess["fsq_layer (ScalarQuantizationLayer)<br/>latent_dim=256, scale=9"]
        FSQOutput["Quantized Features"]
    end
    
    subgraph ResidualLM["residual_lm (MiniCPMModel)"]
        ResidualInput["enc_outputs + feat_embed"]
        ResidualForward["residual_lm.forward()<br/>6 layers"]
        ResidualOutput["residual_outputs<br/>(Acoustic Features)"]
    end
    
    subgraph Projection["Projection to DiT"]
        LMProj["lm_to_dit_proj<br/>(nn.Linear)"]
        ResProj["res_to_dit_proj<br/>(nn.Linear)"]
        DiTHidden["dit_hidden = lm_proj + res_proj"]
    end
    
    TextEmbed --> CombinedEmbed
    AudioEmbed --> CombinedEmbed
    CombinedEmbed --> BaseLMForward
    BaseLMForward --> BaseLMOutput
    BaseLMOutput --> FSQProcess
    FSQProcess --> FSQOutput
    
    FSQOutput --> ResidualInput
    AudioEmbed --> ResidualInput
    ResidualInput --> ResidualForward
    ResidualForward --> ResidualOutput
    
    BaseLMOutput --> LMProj
    ResidualOutput --> ResProj
    LMProj --> DiTHidden
    ResProj --> DiTHidden
```

Sources: [src/voxcpm/modules/minicpm4/model.py:330-383]()

## MiniCPM-4 Architecture

Both `base_lm` and `residual_lm` utilize the `MiniCPMModel` class, which implements a decoder-only transformer with several specific optimizations.

### Configuration Parameters

The `MiniCPM4Config` class defines the structural parameters for the backbone:

| Parameter | Implementation | Description |
|-----------|----------------|-------------|
| `hidden_size` | [src/voxcpm/modules/minicpm4/config.py:15]() | Dimension of the hidden states. |
| `num_attention_heads` | [src/voxcpm/modules/minicpm4/config.py:18]() | Number of attention heads for GQA. |
| `num_key_value_heads` | [src/voxcpm/modules/minicpm4/config.py:20]() | Number of KV heads (GQA implementation). |
| `use_mup` | [src/voxcpm/modules/minicpm4/config.py:24]() | Enables Maximal Update Parameterization scaling. |
| `rope_scaling` | [src/voxcpm/modules/minicpm4/config.py:22]() | Configuration for LongRoPE dynamic scaling. |

### Attention Mechanism (GQA)

The `MiniCPMAttention` module implements Grouped Query Attention (GQA) for improved inference efficiency. It uses PyTorch's `scaled_dot_product_attention` with the `enable_gqa=True` flag.

- **Projections**: `q_proj`, `k_proj`, and `v_proj` handle input transformations [src/voxcpm/modules/minicpm4/model.py:127-129]().
- **Output**: `o_proj` projects the concatenated attention heads back to `hidden_size` [src/voxcpm/modules/minicpm4/model.py:130]().

### Position Encoding (LongRoPE)

`MiniCPMLongRoPE` extends standard Rotary Positional Embeddings (RoPE) with dynamic NTK scaling to handle varying sequence lengths efficiently.

```mermaid
graph TB
    subgraph LongRoPE["MiniCPMLongRoPE"]
        InvFreq["inv_freq buffer"]
        ShortFactor["rope_scaling.short_factor"]
        LongFactor["rope_scaling.long_factor"]
        ScalingFactor["scaling_factor (sqrt scaling)"]
        Cache["cos_cached / sin_cached"]
    end
    
    PosIDs["position_ids"] --> Cache
    Cache --> Apply["apply_rotary_pos_emb()"]
    
    InvFreq --> Cache
    ShortFactor --> Cache
    LongFactor --> Cache
    ScalingFactor --> Cache
```

- **Short vs Long**: The module selects between `short_factor` and `long_factor` based on whether the sequence length exceeds `original_max_position_embeddings` [src/voxcpm/modules/minicpm4/model.py:84-87]().
- **Scaling**: A `scaling_factor` is applied to the cached cos/sin values to maintain variance across extended contexts [src/voxcpm/modules/minicpm4/model.py:96-97]().

Sources: [src/voxcpm/modules/minicpm4/model.py:53-110](), [src/voxcpm/modules/minicpm4/config.py:5-9]()

## Base LM vs Residual LM

The two models share the same architecture but differ in depth and purpose.

| Feature | `base_lm` | `residual_lm` |
|---------|-----------|---------------|
| **Depth** | 32 layers (typically) | 6 layers (typically) |
| **Vocab Size** | Full vocabulary (e.g., 128512) | 0 (Identity embedding) |
| **Input** | Text tokens + Audio features | Quantized Semantic + Audio features |

When `vocab_size` is set to 0 in `MiniCPM4Config` [src/voxcpm/modules/minicpm4/config.py:23](), the model initializes `self.embed_tokens` as `nn.Identity()`, allowing it to process continuous feature vectors directly [src/voxcpm/modules/minicpm4/model.py:341-344]().

## Static KV Cache

For efficient inference, VoxCPM uses `StaticKVCache` to store attention keys and values.

- **Allocation**: The cache is pre-allocated as a single large tensor of shape `(2, num_layers, batch_size, num_kv_heads, max_length, dim_kv_head)` [src/voxcpm/modules/minicpm4/cache.py:19-28]().
- **Methods**:
    - `fill_caches()`: Populates the static cache from the initial prompt processing [src/voxcpm/modules/minicpm4/cache.py:42-47]().
    - `step()`: Increments the internal pointer and returns the current sequence index [src/voxcpm/modules/minicpm4/cache.py:34-40]().

Sources: [src/voxcpm/modules/minicpm4/cache.py:5-48]()

## muP Scaling

If `use_mup` is enabled in `MiniCPM4Config` [src/voxcpm/modules/minicpm4/config.py:24](), the model applies specific scaling factors to maintain activation and gradient variance:

1.  **Embedding Scaling**: `inputs_embeds` are multiplied by `scale_emb` [src/voxcpm/modules/minicpm4/model.py:365]().
2.  **Depth Scaling**: Residual connections within `MiniCPMDecoderLayer` are scaled by `scale_depth` [src/voxcpm/modules/minicpm4/model.py:285-289]().

Sources: [src/voxcpm/modules/minicpm4/model.py:276-289](), [src/voxcpm/modules/minicpm4/config.py:25-27]()

---

# Page: Audio VAE

# Audio VAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/modules/audiovae/__init__.py](src/voxcpm/modules/audiovae/__init__.py)
- [src/voxcpm/modules/audiovae/audio_vae.py](src/voxcpm/modules/audiovae/audio_vae.py)
- [src/voxcpm/modules/audiovae/audio_vae_v2.py](src/voxcpm/modules/audiovae/audio_vae_v2.py)

</details>



This page documents the AudioVAE and AudioVAEV2 architectures used in VoxCPM. These components handle the critical transformation between raw audio waveforms and latent feature representations, supporting asymmetric encoder/decoder designs, 16kHz to 48kHz super-resolution (in V2), and causal processing for streaming.

## Overview

The `voxcpm.modules.audiovae` package provides two primary versions of the audio variational autoencoder. While both share a common foundation of causal convolutions and Snake activations, they serve different roles in the VoxCPM pipeline.

- **AudioVAE (v1/v1.5)**: Primarily handles 16kHz audio encoding and decoding with a fixed sample rate. [src/voxcpm/modules/audiovae/audio_vae.py:269-314]()
- **AudioVAEV2 (v2)**: Introduced for VoxCPM2, this version supports asymmetric sample rates (16kHz input encoding to 48kHz output decoding) and includes conditional sample rate layers. [src/voxcpm/modules/audiovae/audio_vae_v2.py:465-515]()

Sources: [src/voxcpm/modules/audiovae/__init__.py:1-2]()

## Core Architecture Components

Both versions of the AudioVAE rely on a set of specialized neural modules designed for high-fidelity audio reconstruction and temporal causality.

### Causal Convolutions
To ensure compatibility with real-time streaming, all convolutional layers are causal, meaning the output at time $t$ only depends on inputs from time $\le t$.

- `CausalConv1d`: Implements causal padding by prepending $2 \times \text{padding}$ zeros to the input. [src/voxcpm/modules/audiovae/audio_vae.py:20-27]()
- `CausalTransposeConv1d`: Handles upsampling while maintaining causality by slicing the output to remove future-dependent samples. [src/voxcpm/modules/audiovae/audio_vae.py:30-38]()

### Snake1d Activation
VoxCPM uses the Snake activation function, which is a periodic function that helps the model learn periodic signals like speech pitch and harmonics more effectively than ReLU.

- **Formula**: $x + \frac{1}{\alpha + 1e-9} \sin^2(\alpha x)$ [src/voxcpm/modules/audiovae/audio_vae.py:49-55]()
- **Implementation**: The `Snake1d` class uses a learnable `alpha` parameter per channel. [src/voxcpm/modules/audiovae/audio_vae.py:58-65]()

### Causal Residual Unit
The fundamental building block of the encoder and decoder. It uses a dilated convolution pattern (typically dilations of 1, 3, and 9) to expand the receptive field without losing causality. [src/voxcpm/modules/audiovae/audio_vae.py:74-98]()

Sources: [src/voxcpm/modules/audiovae/audio_vae.py:11-98](), [src/voxcpm/modules/audiovae/audio_vae_v2.py:20-100]()

---

## AudioVAE (v1) Architecture

The standard `AudioVAE` uses a symmetric hierarchical structure. It is optimized for 16kHz audio with a default hop length of 640.

**AudioVAE System Map**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        InputWav["Input Audio (16kHz)"]
        OutputWav["Reconstructed Audio (16kHz)"]
    end

    subgraph "Code Entity Space: AudioVAE [audio_vae.py]"
        direction TB
        Encoder["CausalEncoder"]
        Latent["Latent Space (mu, logvar)"]
        Decoder["CausalDecoder"]
        
        subgraph "Encoder Internals"
            EncBlocks["CausalEncoderBlock x 4<br/>strides=[2, 4, 8, 8]"]
            MuVar["fc_mu & fc_logvar"]
        end

        subgraph "Decoder Internals"
            DecBlocks["CausalDecoderBlock x 4<br/>rates=[8, 8, 4, 2]"]
            Noise["NoiseBlock (Optional)"]
        end
    end

    InputWav --> Encoder
    Encoder --> EncBlocks
    EncBlocks --> MuVar
    MuVar --> Latent
    Latent --> Decoder
    Decoder --> DecBlocks
    DecBlocks --> Noise
    Noise --> OutputWav
```

### Encoder and Decoder Blocks
- **CausalEncoderBlock**: Combines three `CausalResidualUnit` modules with different dilations followed by a strided `WNCausalConv1d` for downsampling. [src/voxcpm/modules/audiovae/audio_vae.py:101-120]()
- **CausalDecoderBlock**: Uses `WNCausalTransposeConv1d` for upsampling, followed by three residual units. [src/voxcpm/modules/audiovae/audio_vae.py:174-207]()

Sources: [src/voxcpm/modules/audiovae/audio_vae.py:101-207]()

---

## AudioVAEV2: Super-Resolution & Asymmetry

`AudioVAEV2` (implemented as `AudioVAE` in `audio_vae_v2.py`) is designed for VoxCPM2's high-fidelity requirements. It introduces the ability to encode at one sample rate (16kHz) and decode at another (48kHz), effectively performing super-resolution within the VAE.

### Key Enhancements in V2
1.  **Asymmetric Strides**: The encoder and decoder can have different stride configurations to handle the sample rate jump. [src/voxcpm/modules/audiovae/audio_vae_v2.py:465-480]()
2.  **Sample Rate Conditioning**: The `SampleRateConditionLayer` allows the model to adapt its behavior based on target sample rate buckets using scale and bias embeddings. [src/voxcpm/modules/audiovae/audio_vae_v2.py:218-250]()
3.  **Snake1d in V2**: The Snake activation remains central but is applied within a more complex block structure. [src/voxcpm/modules/audiovae/audio_vae_v2.py:50-65]()

**AudioVAEV2 Data Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        Wav16["16kHz Waveform"]
        Enc["CausalEncoder (V2)"]
    end

    subgraph "Latent Representation"
        Latent["Latent Tensor<br/>[B, latent_dim, T']"]
    end

    subgraph "Super-Resolution Decoding"
        Dec["CausalDecoder (V2)"]
        SRCond["SampleRateConditionLayer"]
        Wav48["48kHz Waveform"]
    end

    Wav16 -- "encode()" --> Enc
    Enc -- "fc_mu" --> Latent
    Latent -- "decode()" --> Dec
    SRCond -- "Inject SR Bias" --> Dec
    Dec --> Wav48
```

### Sample Rate Conditioning
The `SampleRateConditionLayer` provides a mechanism to inform the decoder of the desired output fidelity. It supports different conditioning types, primarily `scale_bias`, which applies an embedding-based affine transformation to the hidden states. [src/voxcpm/modules/audiovae/audio_vae_v2.py:218-270]()

Sources: [src/voxcpm/modules/audiovae/audio_vae_v2.py:218-270](), [src/voxcpm/modules/audiovae/audio_vae_v2.py:465-550]()

---

## Technical Specifications

### Latent Space
The AudioVAE compresses audio into a continuous latent space. 
- **Latent Dimension**: Typically 32 or 64. [src/voxcpm/modules/audiovae/audio_vae.py:127]()
- **Downsampling (Hop Length)**: Calculated as the product of encoder strides. For the default `[2, 4, 8, 8]`, the hop length is 512. [src/voxcpm/modules/audiovae/audio_vae.py:323]()

### AudioVAE Config Parameters
The configuration is managed via `AudioVAEConfig` (v1) and `AudioVAEConfigV2`.

| Parameter | Description | File Reference |
| :--- | :--- | :--- |
| `encoder_rates` | Strides for downsampling blocks | [src/voxcpm/modules/audiovae/audio_vae.py:277]() |
| `decoder_rates` | Strides for upsampling blocks | [src/voxcpm/modules/audiovae/audio_vae.py:279]() |
| `depthwise` | Whether to use depthwise separable convolutions | [src/voxcpm/modules/audiovae/audio_vae.py:280]() |
| `use_noise_block` | Enables noise injection in the decoder | [src/voxcpm/modules/audiovae/audio_vae.py:282]() |

### Key Functions

| Function | Role |
| :--- | :--- |
| `encode(x)` | Maps waveform to latent `mu`. Includes padding to `hop_length`. | [src/voxcpm/modules/audiovae/audio_vae.py:328-345]() |
| `decode(z)` | Maps latent features back to waveform. | [src/voxcpm/modules/audiovae/audio_vae.py:347-349]() |
| `preprocess(x)` | Handles right-padding for consistent chunk sizes. | [src/voxcpm/modules/audiovae/audio_vae.py:351-360]() |

Sources: [src/voxcpm/modules/audiovae/audio_vae.py:269-360](), [src/voxcpm/modules/audiovae/audio_vae_v2.py:465-515]()

---

# Page: Diffusion Module

# Diffusion Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/voxcpm_v2/voxcpm_finetune_all.yaml](conf/voxcpm_v2/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_lora.yaml](conf/voxcpm_v2/voxcpm_finetune_lora.yaml)
- [src/voxcpm/modules/locdit/__init__.py](src/voxcpm/modules/locdit/__init__.py)
- [src/voxcpm/modules/locdit/local_dit.py](src/voxcpm/modules/locdit/local_dit.py)
- [src/voxcpm/modules/locdit/local_dit_v2.py](src/voxcpm/modules/locdit/local_dit_v2.py)
- [src/voxcpm/modules/locdit/unified_cfm.py](src/voxcpm/modules/locdit/unified_cfm.py)

</details>



## Purpose and Scope

The Diffusion Module is VoxCPM's core audio feature generation component, responsible for converting language model hidden states into acoustic features. It implements **Conditional Flow Matching (CFM)** with **Classifier-Free Guidance (CFG)** to generate high-quality speech features that are subsequently decoded by AudioVAE into waveforms. This module operates at the latent feature level (typically dimension 64), producing sequences of latent representations rather than raw audio.

VoxCPM utilizes a patch-based generation approach where the diffusion transformer (LocDiT) predicts the velocity field for a specific audio patch conditioned on semantic embeddings and previous audio context.

---

## Architecture Overview

The Diffusion Module consists of two primary components: `UnifiedCFM` (the flow matching solver and training objective) and `VoxCPMLocDiT` (the diffusion transformer estimator).

### Component Hierarchy

```mermaid
graph TB
    subgraph "Conditioning Space"
        LMHidden["LM Hidden States<br/>(Semantic Conditioning)"]
        Mu["mu<br/>(B, C)"]
        Cond["cond<br/>(B, C, T_prefix)<br/>Prefix Audio Features"]
    end
    
    subgraph "UnifiedCFM Module [unified_cfm.py]"
        UnifiedCFM["UnifiedCFM Class"]
        CfmConfig["CfmConfig<br/>sigma_min, solver, t_scheduler"]
        
        subgraph "Estimator [local_dit_v2.py]"
            LocDiT["VoxCPMLocDiTV2 Class"]
            MiniCPM["MiniCPMModel<br/>Transformer Backbone"]
        end
    end
    
    subgraph "Output Space"
        FeatPred["pred_feat<br/>(B, C, T_patch)"]
        Loss["diff_loss<br/>(Training)"]
    end
    
    LMHidden --> Mu
    Mu --> UnifiedCFM
    Cond --> UnifiedCFM
    CfmConfig --> UnifiedCFM
    
    UnifiedCFM --> LocDiT
    LocDiT --> MiniCPM
    
    UnifiedCFM -->|solve_euler| FeatPred
    UnifiedCFM -->|compute_loss| Loss
```

**Implementation Details**

The codebase includes two versions of the Local Diffusion Transformer: `VoxCPMLocDiT` (v1) and `VoxCPMLocDiTV2`. Both utilize a non-causal Transformer backbone to predict the velocity field.

| Class | File | Purpose |
|-------|------|---------|
| `UnifiedCFM` | [src/voxcpm/modules/locdit/unified_cfm.py:23-46]() | Implements the CFM solver (Euler), loss functions, and CFG logic. |
| `VoxCPMLocDiT` | [src/voxcpm/modules/locdit/local_dit.py:50-115]() | V1 Transformer estimator. Concatenates `mu` and `t` into a single token. |
| `VoxCPMLocDiTV2` | [src/voxcpm/modules/locdit/local_dit_v2.py:50-117]() | V2 Transformer estimator. Separates `mu` and `t` tokens for higher capacity. |
| `CfmConfig` | [src/voxcpm/modules/locdit/unified_cfm.py:11-20]() | Pydantic model for diffusion hyperparameters. |

Sources: [src/voxcpm/modules/locdit/unified_cfm.py:11-46](), [src/voxcpm/modules/locdit/local_dit_v2.py:50-80](), [src/voxcpm/modules/locdit/__init__.py:1-4]()

---

## Conditional Flow Matching (CFM)

Conditional Flow Matching (CFM) defines a continuous-time flow from a simple distribution (Gaussian noise) to the data distribution. The model learns to predict the velocity field $v_t$ that transforms noise at $t=1$ to data at $t=0$.

### Training vs. Inference Flow

```mermaid
graph LR
    subgraph "Training Loop [compute_loss]"
        X1["x₁ (Target)"]
        Z["z (Noise)"]
        SampleT["sample_r_t()"]
        Interpolate["x_t = (1-t)x₁ + tz"]
        VTarget["v = z - x₁"]
        Estimator["VoxCPMLocDiT"]
        Loss["MSE/L1 Loss"]
    end
    
    subgraph "Inference Loop [solve_euler]"
        ZInf["z (Initial Noise)"]
        TSpan["t_span [1.0 → 0.0]"]
        Euler["Euler Integration<br/>x = x - dt * v_pred"]
        XOut["x₀ (Generated)"]
    end
    
    X1 --> Interpolate
    Z --> Interpolate
    SampleT --> Interpolate
    Interpolate --> Estimator
    Estimator --> Loss
    VTarget --> Loss
    
    ZInf --> Euler
    TSpan --> Euler
    Euler --> XOut
```

**Time Scheduling**

The `sample_r_t` function [src/voxcpm/modules/locdit/unified_cfm.py:149-170]() supports two strategies:
- **log-norm**: Samples $t$ from a sigmoid-transformed normal distribution, concentrating training on the middle of the trajectory.
- **uniform**: Samples $t$ uniformly from $[0, 1]$.

**Mean Mode**

When `mean_mode` is enabled [src/voxcpm/modules/locdit/unified_cfm.py:43](), the training objective can incorporate higher-order derivatives to improve the smoothness of the learned flow [src/voxcpm/modules/locdit/unified_cfm.py:212-220]().

---

## Classifier-Free Guidance (CFG)

CFG allows the model to trade off diversity for sample quality by interpolating between conditional and unconditional predictions.

### CFG Inference Logic

In `solve_euler` [src/voxcpm/modules/locdit/unified_cfm.py:84-136](), CFG is implemented via batch doubling:
1. **Batch Expansion**: The input batch is doubled. The first half receives the conditioning `mu`, while the second half is used for the unconditional branch (often by zeroing out `mu` [src/voxcpm/modules/locdit/unified_cfm.py:102-116]()).
2. **Optimized Scaling**: The `optimized_scale` function [src/voxcpm/modules/locdit/unified_cfm.py:78-82]() calculates `st_star` to align the scale of the unconditional prediction with the conditional one.
3. **Interpolation**: The final velocity is computed as:
   `dphi_dt = cfg_dphi_dt * st_star + cfg_value * (dphi_dt - cfg_dphi_dt * st_star)` [src/voxcpm/modules/locdit/unified_cfm.py:128]()

**Zero-Star Initialization**

The `use_cfg_zero_star` mechanism [src/voxcpm/modules/locdit/unified_cfm.py:98-99]() zeros out the velocity field for the first few steps (typically 4% of the trajectory). This prevents erratic movements at the start of the ODE integration.

---

## Local Diffusion Transformer (LocDiT)

The `VoxCPMLocDiT` (and V2) classes implement the transformer backbone that serves as the CFM estimator.

### Sequence Construction (V2)

In `VoxCPMLocDiTV2.forward` [src/voxcpm/modules/locdit/local_dit_v2.py:82-116](), the input sequence to the transformer is constructed by concatenating:
1. `mu`: The semantic conditioning from the LM [src/voxcpm/modules/locdit/local_dit_v2.py:109]().
2. `t + dt`: The embedded timestep and delta-time information [src/voxcpm/modules/locdit/local_dit_v2.py:110]().
3. `cond`: The prefix audio features (local acoustic context) [src/voxcpm/modules/locdit/local_dit_v2.py:110]().
4. `x`: The noisy features being refined [src/voxcpm/modules/locdit/local_dit_v2.py:110]().

The transformer performs non-causal attention over this combined sequence [src/voxcpm/modules/locdit/local_dit_v2.py:112]().

### Differences between V1 and V2

| Feature | VoxCPMLocDiT (V1) | VoxCPMLocDiTV2 |
|-------|------|---------|
| **Timestep Injection** | Added to `mu` embedding: `(mu + t)` [src/voxcpm/modules/locdit/local_dit.py:109]() | Separate token in sequence: `torch.cat([mu, t, cond, x])` [src/voxcpm/modules/locdit/local_dit_v2.py:110]() |
| **Backbone** | `MiniCPMModel` [src/voxcpm/modules/locdit/local_dit.py:80]() | `MiniCPMModel` [src/voxcpm/modules/locdit/local_dit_v2.py:80]() |
| **Attention** | Non-causal [src/voxcpm/modules/locdit/local_dit.py:110]() | Non-causal [src/voxcpm/modules/locdit/local_dit_v2.py:112]() |

---

## Training and Loss

The diffusion module is trained using a weighted MSE or L1 loss between the predicted velocity and the target vector $z - x_1$.

### Adaptive Loss Weighting

The `adaptive_loss_weighting` function [src/voxcpm/modules/locdit/unified_cfm.py:141-147]() scales the loss based on sample difficulty:
$$weight = \frac{1}{(loss + \epsilon)^p}$$
This ensures the model focuses on learning high-frequency details where prediction error is typically higher.

### Configuration Parameters

Training and inference behavior is controlled via the `CfmConfig` and YAML configuration files.

| Parameter | YAML Key | Purpose |
|-----------|----------|---------|
| `training_cfg_rate` | `training_cfg_rate` | Probability of dropping conditioning during training [src/voxcpm/modules/locdit/unified_cfm.py:15](). |
| `loss/diff` | `lambdas: loss/diff` | Weight of the diffusion loss in the total loss [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:22](). |
| `reg_loss_type` | `reg_loss_type` | Loss function type (e.g., "l1") [src/voxcpm/modules/locdit/unified_cfm.py:17](). |

Sources: [src/voxcpm/modules/locdit/unified_cfm.py:11-20](), [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:21-23]()

---

# Page: Text Processing Pipeline

# Text Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [src/voxcpm/utils/text_normalize.py](src/voxcpm/utils/text_normalize.py)

</details>



This document covers VoxCPM's text processing pipeline, which handles normalization, cleaning, and segmentation of input text before it reaches the neural network components. The pipeline supports both Chinese and English text processing with language-specific optimizations, integrating tools like WeText and inflect.

For information about the neural network architecture that consumes processed text, see page 5.3 (Language Model Backbone). For details about the core system orchestration, see page 5.2 (VoxCPMModel).

## Overview

The text processing pipeline transforms raw text input into normalized representations suitable for the VoxCPM model. The pipeline is implemented primarily in the `TextNormalizer` class and integrates with the VoxCPM core orchestration layer.

**Key Components:**
- **TextNormalizer**: Language-aware text cleaning and normalization [src/voxcpm/utils/text_normalize.py:163-189]().
- **WeText Integration**: Chinese and English text normalization using the `wetext` library [src/voxcpm/utils/text_normalize.py:5-5]().
- **Markdown Cleaning**: Stripping formatting and non-speech elements [src/voxcpm/utils/text_normalize.py:122-148]().
- **Paragraph Splitting**: Segmenting long text based on punctuation and token counts [src/voxcpm/utils/text_normalize.py:58-107]().

The pipeline is lazily initialized within the `VoxCPM` class and only loads when the `normalize=True` parameter is passed to the `generate()` method [src/voxcpm/core.py:205-209]().

## Text Normalization Architecture

The text normalization system centers around the `TextNormalizer` class, which provides language-aware text cleaning and normalization capabilities.

### Text Processing Data Flow

```mermaid
flowchart TD
    RawText["Raw Text Input"] --> DetectLang["contains_chinese()"]
    DetectLang --> ChineseFlow["Chinese Processing Path"]
    DetectLang --> EnglishFlow["English Processing Path"]
    
    ChineseFlow --> CleanText["clean_text()"]
    EnglishFlow --> CleanText2["clean_text()"]
    
    CleanText --> ZhNorm["zh_tn_model.normalize()"]
    CleanText2 --> EnNorm["en_tn_model.normalize()"]
    
    ZhNorm --> ZhPost["Chinese Post-processing"]
    EnNorm --> EnPost["English Post-processing"]
    
    ZhPost --> ReplaceBlank["replace_blank()"]
    ZhPost --> ReplaceCorner["replace_corner_mark()"]
    ZhPost --> RemoveBracket["remove_bracket()"]
    
    EnPost --> SpellOut["spell_out_number()"]
    
    ReplaceBlank --> NormalizedText["Normalized Text"]
    ReplaceCorner --> NormalizedText
    RemoveBracket --> NormalizedText
    SpellOut --> NormalizedText
```

**Sources:** [src/voxcpm/utils/text_normalize.py:11-12](), [src/voxcpm/utils/text_normalize.py:151-160](), [src/voxcpm/utils/text_normalize.py:170-186]()

## Text Cleaning and Markdown Handling

The pipeline includes specialized cleaning functions to remove non-phonetic content from input strings.

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `clean_markdown` | Removes syntax like code blocks, images, and HTML tags. | Uses `re.sub` for blocks and inline code [src/voxcpm/utils/text_normalize.py:122-148](). |
| `clean_text` | Removes emojis and standardizes whitespace/quotes. | Uses `regex` for emoji patterns and `replace` for tabs/newlines [src/voxcpm/utils/text_normalize.py:151-160](). |
| `replace_corner_mark` | Converts mathematical symbols to spoken Chinese. | `²` -> `平方`, `√` -> `根号`, etc. [src/voxcpm/utils/text_normalize.py:16-22](). |
| `remove_bracket` | Strips bracket characters and dashes. | Replaces `（`, `）`, `【`, `】` with spaces [src/voxcpm/utils/text_normalize.py:26-31](). |

**Sources:** [src/voxcpm/utils/text_normalize.py:122-160](), [src/voxcpm/utils/text_normalize.py:16-31]()

## Language-Specific Normalization

The `TextNormalizer` class selects a processing strategy based on whether the text contains Chinese characters [src/voxcpm/utils/text_normalize.py:172-172]().

### Chinese Normalization Logic
For Chinese text, the pipeline performs the following steps:
1. Fixes specific mathematical operators like `=` to `等于` [src/voxcpm/utils/text_normalize.py:175-177]().
2. Handles English hyphens between numbers (e.g., `x-2` to `x - 2`) to avoid incorrect "negative" readings [src/voxcpm/utils/text_normalize.py:178-179]().
3. Invokes `wetext.Normalizer` with `remove_erhua=True` [src/voxcpm/utils/text_normalize.py:166-166]().
4. Removes spaces between Chinese characters via `replace_blank` [src/voxcpm/utils/text_normalize.py:111-119]().

### English Normalization Logic
For English text, the pipeline:
1. Invokes `wetext.Normalizer` for standard English TN [src/voxcpm/utils/text_normalize.py:185-185]().
2. Uses `inflect` to spell out Arabic numerals into words via `spell_out_number` [src/voxcpm/utils/text_normalize.py:35-51]().

**Sources:** [src/voxcpm/utils/text_normalize.py:163-186](), [src/voxcpm/utils/text_normalize.py:35-51](), [src/voxcpm/utils/text_normalize.py:111-119]()

## Text Segmentation (Paragraph Splitting)

To handle long-form synthesis, the `split_paragraph` function breaks text into manageable segments while maintaining linguistic coherence.

### Segmentation Logic Flow

```mermaid
flowchart TD
    Input["Text Input"] --> DetectPunc["Identify Punctuation Indices"]
    DetectPunc --> ChPunc["Zh: 。？！；：、.?!;"]
    DetectPunc --> EnPunc["En: .?!;:"]
    
    Identify["Group into Utterances (utts)"] --> IterSeg["Iterate through utts"]
    
    IterSeg --> CheckMax{"Len(current + next) > token_max_n AND Len(current) > token_min_n?"}
    CheckMax -->|Yes| AppendFinal["Append current to final_utts; Reset current"]
    CheckMax -->|No| Accumulate["current = current + next"]
    
    Accumulate --> LastCheck{"Is last segment < merge_len?"}
    LastCheck -->|Yes| MergeLast["Merge with previous segment"]
    LastCheck -->|No| AddLast["Add as new segment"]
```

**Key Parameters:**
- `token_max_n`: Hard limit for segment length (default 80) [src/voxcpm/utils/text_normalize.py:58-58]().
- `token_min_n`: Minimum length before a split is triggered (default 60) [src/voxcpm/utils/text_normalize.py:58-58]().
- `merge_len`: Threshold for merging trailing short sentences (default 20) [src/voxcpm/utils/text_normalize.py:58-58]().

**Sources:** [src/voxcpm/utils/text_normalize.py:58-107]()

## Integration with VoxCPM Core

The text processing pipeline is integrated into the high-level `VoxCPM` API. It is designed to be optional, allowing users to pass pre-normalized text or phonemes directly.

### System Integration Diagram

```mermaid
flowchart LR
    User["User Call: VoxCPM.generate(text, normalize=True)"] --> Core["src/voxcpm/core.py"]
    Core --> LazyLoad["Lazy Load TextNormalizer"]
    LazyLoad --> TN["src/voxcpm/utils/text_normalize.py"]
    
    subgraph "Text Processing Pipeline"
        TN --> Clean["clean_text()"]
        Clean --> WeText["wetext.Normalizer"]
        WeText --> FinalNorm["Normalized Text"]
    end
    
    FinalNorm --> Model["VoxCPMModel._generate_with_prompt_cache()"]
    Model --> Tokenizer["Tokenizer (MiniCPM)"]
```

**Implementation Details:**
- The `VoxCPM` class holds a `self.text_normalizer` attribute, initialized to `None` [src/voxcpm/core.py:52-52]().
- Inside `generate()`, if `normalize` is `True`, the class checks if the normalizer is instantiated and creates it if necessary [src/voxcpm/core.py:205-209]().
- The Gradio Web Demo (`app.py`) exposes these settings to the user via the `normalize_label` checkbox, which toggles whether `normalize=True` is passed to the generation call [app.py:113-114](), [app.py:140-141]().

**Sources:** [src/voxcpm/core.py:52-52](), [src/voxcpm/core.py:205-209](), [src/voxcpm/utils/text_normalize.py:163-170](), [app.py:113-114](), [app.py:140-141]()

---

# Page: Audio Enhancement

# Audio Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/zipenhancer.py](src/voxcpm/zipenhancer.py)

</details>



This document covers the `ZipEnhancer` module, which provides optional audio denoising and loudness normalization for reference audio used in voice cloning. The enhancement pipeline improves the quality of prompt audio before it is encoded and used to condition speech generation. For the audio encoding/decoding system, see [Audio VAE (5.4)](). For the complete speech generation pipeline, see [System Overview (5.1)]().

## Overview

The `ZipEnhancer` class provides audio denoising and loudness normalization for reference audio used in zero-shot voice cloning. It wraps the ModelScope acoustic noise suppression pipeline to clean up noisy prompt audio before feature extraction, improving voice cloning quality and consistency.

### Purpose and Use Cases

Audio enhancement is applied to reference audio when:
- The reference audio contains background noise, reverberation, or acoustic artifacts.
- Consistent loudness levels are needed across different reference recordings.
- Higher quality voice cloning is desired from imperfect source material.

The enhancement is optional and controlled via the `enable_denoiser` flag during `VoxCPM` initialization [src/voxcpm/core.py:19]().

## ZipEnhancer Architecture

The `ZipEnhancer` class is implemented in [src/voxcpm/zipenhancer.py:16-73]() and provides two main functions: acoustic noise suppression and loudness normalization.

### Component Structure

**ZipEnhancer Class Structure**

```mermaid
graph TB
    subgraph "ZipEnhancer_Entity [src/voxcpm/zipenhancer.py]"
        Init["__init__(model_path)"]
        Enhance["enhance(input_path, output_path, normalize_loudness)"]
        Normalize["_normalize_loudness(wav_path)"]
        PipelineAttr["self._pipeline"]
    end
    
    subgraph "ModelScope_Library"
        MS_Pipeline["modelscope.pipelines.pipeline"]
        ANS_Task["Tasks.acoustic_noise_suppression"]
    end
    
    subgraph "TorchAudio_Library"
        TA_Load["torchaudio.load"]
        TA_Save["torchaudio.save"]
        TA_Loudness["torchaudio.functional.loudness"]
        TA_Gain["torchaudio.functional.gain"]
    end
    
    Init --> MS_Pipeline
    MS_Pipeline --> ANS_Task
    Enhance --> PipelineAttr
    Enhance --> Normalize
    Normalize --> TA_Load
    Normalize --> TA_Loudness
    Normalize --> TA_Gain
    Normalize --> TA_Save
```

**Sources:** [src/voxcpm/zipenhancer.py:16-73]()

### Enhancement Processing Pipeline

The `enhance()` method processes audio files through denoising and optional loudness normalization:

**Enhancement Workflow**

```mermaid
flowchart TD
    InputAudio["input_path<br/>Input audio file"] --> FileCheck{"os.path.exists()?"}
    FileCheck -->|No| FileError["FileNotFoundError"]
    FileCheck -->|Yes| OutputPath{"output_path<br/>specified?"}
    
    OutputPath -->|No| TempFile["tempfile.NamedTemporaryFile()<br/>Create temporary file"]
    OutputPath -->|Yes| UseProvided["Use provided output path"]
    
    TempFile --> Pipeline["self._pipeline(input, output)<br/>ModelScope ANS pipeline"]
    UseProvided --> Pipeline
    
    Pipeline --> NormalizeCheck{"normalize_loudness<br/>== True?"}
    
    NormalizeCheck -->|Yes| LoadAudio["torchaudio.load(wav_path)<br/>Load processed audio"]
    NormalizeCheck -->|No| ReturnPath["Return output_path"]
    
    LoadAudio --> CalcLoudness["torchaudio.functional.loudness(audio, sr)<br/>Calculate current loudness"]
    CalcLoudness --> ApplyGain["torchaudio.functional.gain(audio, -20-loudness)<br/>Normalize to -20dB target"]
    ApplyGain --> SaveAudio["torchaudio.save(wav_path, normalized_audio, sr)<br/>Overwrite with normalized version"]
    SaveAudio --> ReturnPath
    
    Pipeline -->|Exception| Cleanup["os.unlink(output_path)<br/>Clean up temp files"]
    Cleanup --> RuntimeError["RuntimeError<br/>Audio denoising processing failed"]
```

**Sources:** [src/voxcpm/zipenhancer.py:40-72]()

## Configuration Parameters

### Initialization Parameters

The `ZipEnhancer.__init__()` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_path` | str | `"iic/speech_zipenhancer_ans_multiloss_16k_base"` | ModelScope model identifier or local path |

The default model is the 16kHz base ZipEnhancer model from ModelScope, which is initialized via the `pipeline` utility [src/voxcpm/zipenhancer.py:19-26]().

### Enhancement Method Parameters

The `enhance()` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_path` | str | Required | Path to input audio file to enhance |
| `output_path` | str | None | Path for output file (creates temp file if None) |
| `normalize_loudness` | bool | True | Whether to normalize loudness to -20dB |

**Sources:** [src/voxcpm/zipenhancer.py:40-41]()

### Loudness Normalization

The `_normalize_loudness()` method normalizes audio to a target loudness of -20dB using the ITU-R BS.1770-4 standard:

1. Load audio with `torchaudio.load()` [src/voxcpm/zipenhancer.py:35]().
2. Calculate current loudness with `torchaudio.functional.loudness(audio, sr)` [src/voxcpm/zipenhancer.py:36]().
3. Compute gain adjustment: `gain = -20 - current_loudness` [src/voxcpm/zipenhancer.py:37]().
4. Apply gain with `torchaudio.functional.gain(audio, gain)` [src/voxcpm/zipenhancer.py:37]().
5. Save normalized audio with `torchaudio.save()` [src/voxcpm/zipenhancer.py:38]().

## Integration with VoxCPM

The `ZipEnhancer` is optionally integrated into the `VoxCPM` orchestration class to enhance reference audio.

### Initialization in VoxCPM

The enhancer is conditionally initialized in the `VoxCPM.__init__()` constructor based on the `enable_denoiser` flag and the presence of a `zipenhancer_model_path` [src/voxcpm/core.py:93-98]().

**Denoiser Initialization Logic**

```mermaid
graph TB
    InitParams["VoxCPM.__init__(..., enable_denoiser, zipenhancer_model_path)"] --> CheckEnabled{"enable_denoiser == True<br/>AND<br/>zipenhancer_model_path != None?"}
    
    CheckEnabled -->|Yes| ImportModule["from .zipenhancer import ZipEnhancer"]
    CheckEnabled -->|No| SetNone["self.denoiser = None"]
    
    ImportModule --> CreateInstance["self.denoiser = ZipEnhancer(zipenhancer_model_path)"]
    CreateInstance --> DenoiserReady["self.denoiser instance ready"]
    SetNone --> NoDenoiser["self.denoiser is None"]
```

**Sources:** [src/voxcpm/core.py:93-98]()

### Pipeline Flow

The `VoxCPM` class serves as the entry point for model loading and pipeline orchestration. It manages the lifecycle of the `ZipEnhancer` and determines which model architecture (`VoxCPMModel` or `VoxCPM2Model`) to use based on the configuration [src/voxcpm/core.py:61-83]().

**Core System Integration**

```mermaid
graph LR
    subgraph "VoxCPM_Core [src/voxcpm/core.py]"
        VoxCPM_Class["VoxCPM Class"]
        FromPretrained["from_pretrained()"]
    end
    
    subgraph "Audio_Enhancement [src/voxcpm/zipenhancer.py]"
        ZipEnhancer_Class["ZipEnhancer Class"]
        Enhance_Method["enhance()"]
    end
    
    subgraph "External_Dependencies"
        ModelScope["ModelScope Pipeline"]
        TorchAudio["torchaudio"]
    end
    
    VoxCPM_Class -- "instantiates" --> ZipEnhancer_Class
    FromPretrained -- "configures" --> VoxCPM_Class
    ZipEnhancer_Class -- "uses" --> ModelScope
    ZipEnhancer_Class -- "uses" --> TorchAudio
```

**Sources:** [src/voxcpm/core.py:107-150](), [src/voxcpm/zipenhancer.py:26-38]()

---

# Page: Local Encoder

# Local Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/modules/locenc/__init__.py](src/voxcpm/modules/locenc/__init__.py)
- [src/voxcpm/modules/locenc/local_encoder.py](src/voxcpm/modules/locenc/local_encoder.py)

</details>



The **Local Encoder** is a critical component in the VoxCPM architecture that bridges the gap between the high-frequency audio latent space and the Language Model (LM) hidden dimension. Its primary role is to compress and encode audio features extracted from the **AudioVAE** into a format that the LM backbone can process as discrete-like semantic tokens.

The implementation is encapsulated in the `VoxCPMLocEnc` class [src/voxcpm/modules/locenc/local_encoder.py:7-31]().

## Overview

In the VoxCPM pipeline, audio is processed in patches. The Local Encoder takes these patches—represented as high-dimensional vectors—and transforms them into a single embedding per time step. This allows the model to treat continuous audio features with the same architectural logic used for text tokens in the main Language Model backbone.

### Key Responsibilities
*   **Dimensionality Alignment**: Projects the AudioVAE latent dimension (typically 64) to the LM's `hidden_size` [src/voxcpm/modules/locenc/local_encoder.py:12-12]().
*   **Feature Integration**: Uses a dedicated `MiniCPMModel` instance to perform self-attention across the elements of an audio patch [src/voxcpm/modules/locenc/local_encoder.py:15-15]().
*   **Temporal Compression**: Summarizes a patch of audio information into a single "CLS-like" vector using a learned special token [src/voxcpm/modules/locenc/local_encoder.py:25-28]().

**Sources:** [src/voxcpm/modules/locenc/local_encoder.py:7-31](), [src/voxcpm/modules/locenc/__init__.py:1-1]()

---

## Architecture and Data Flow

The `VoxCPMLocEnc` module functions as a mini-transformer encoder. Unlike the main LM, which is causal, the Local Encoder's internal transformer can look across the entire patch (non-causal) to extract the most relevant features.

### System Entity Map: Audio to LM Space
This diagram illustrates how the `VoxCPMLocEnc` bridges the `AudioVAE` output to the `MiniCPMModel` (Language Model) input.

```mermaid
graph TD
    subgraph "Audio_Latent_Space"
        VAE_Out["AudioVAE Latents [B, T, P, D]"]
    end

    subgraph "VoxCPMLocEnc_Entity"
        InProj["in_proj (nn.Linear)"]
        SpecToken["special_token (nn.Parameter)"]
        LocalTrans["encoder (MiniCPMModel)"]
    end

    subgraph "Language_Model_Space"
        LM_Input["LM Hidden States [B, T, C]"]
    end

    VAE_Out --> InProj
    InProj -->|"Projected Features"| LocalTrans
    SpecToken -->|"Prepended to Patch"| LocalTrans
    LocalTrans -->|"Extract Index 0"| LM_Input
```
**Sources:** [src/voxcpm/modules/locenc/local_encoder.py:7-31](), [src/voxcpm/modules/locenc/local_encoder.py:11-15]()

### Detailed Data Transformation
The forward pass processes input tensor `x` with shape `[Batch, Time, Patch, Dimension]` [src/voxcpm/modules/locenc/local_encoder.py:17-21]().

| Step | Operation | Output Shape | Description |
| :--- | :--- | :--- | :--- |
| 1 | `self.in_proj(x)` | `[B, T, P, C]` | Linear projection to LM hidden dimension `C` [src/voxcpm/modules/locenc/local_encoder.py:23-23](). |
| 2 | `torch.cat([special_tokens, x])` | `[B, T, P+1, C]` | A learned `special_token` is prepended to every patch [src/voxcpm/modules/locenc/local_encoder.py:24-25](). |
| 3 | `rearrange(x, "b t p c -> (b t) p c")` | `[(B*T), P+1, C]` | Flattening batch and time for parallel transformer processing [src/voxcpm/modules/locenc/local_encoder.py:26-26](). |
| 4 | `self.encoder(x, is_causal=False)` | `[(B*T), P+1, C]` | Non-causal self-attention via internal `MiniCPMModel` [src/voxcpm/modules/locenc/local_encoder.py:27-27](). |
| 5 | `outputs[:, 0, :]` | `[(B*T), C]` | Selecting the output corresponding to the `special_token` [src/voxcpm/modules/locenc/local_encoder.py:28-28](). |
| 6 | `rearrange(..., " (b t) c -> b t c")` | `[B, T, C]` | Reshaping back to the original temporal sequence [src/voxcpm/modules/locenc/local_encoder.py:30-30](). |

**Sources:** [src/voxcpm/modules/locenc/local_encoder.py:17-30]()

---

## Implementation Details

### Internal Transformer Configuration
The `VoxCPMLocEnc` initializes its own internal `MiniCPMModel` [src/voxcpm/modules/locenc/local_encoder.py:15-15](). Crucially, this instance is configured with a `vocab_size` of 0, as it does not perform token embedding lookups but operates directly on the projected continuous vectors [src/voxcpm/modules/locenc/local_encoder.py:14-14]().

### The Special Token
The `special_token` [src/voxcpm/modules/locenc/local_encoder.py:11-11]() acts similarly to a `[CLS]` token in BERT. By prepending it to the audio patch and then extracting its corresponding output after the transformer layers [src/voxcpm/modules/locenc/local_encoder.py:28-28](), the model learns to aggregate the most important acoustic information from the entire patch into a single vector.

### Code-to-Logic Mapping
The following diagram maps the code identifiers to their logical roles within the bridging architecture.

```mermaid
graph LR
    subgraph "src/voxcpm/modules/locenc/local_encoder.py"
        Input["x: [B, T, P, D]"]
        
        subgraph "VoxCPMLocEnc_forward"
            Linear["self.in_proj"]
            Concat["torch.cat"]
            Transformer["self.encoder (MiniCPMModel)"]
            Extract["outputs[:, 0, :]"]
        end
        
        Output["return: [B, T, C]"]
    end

    Input --> Linear
    Linear --> Concat
    Concat --> Transformer
    Transformer --> Extract
    Extract --> Output
```
**Sources:** [src/voxcpm/modules/locenc/local_encoder.py:17-31]()

## Key Parameters

*   **`config`**: A `MiniCPM4Config` object defining the transformer architecture (layers, heads, hidden size) [src/voxcpm/modules/locenc/local_encoder.py:8-10]().
*   **`input_dim`**: The dimensionality of the incoming audio features (default: 64), matching the latent dimension of the `AudioVAE` [src/voxcpm/modules/locenc/local_encoder.py:8-8]().
*   **`is_causal=False`**: Passed to the internal encoder to allow bidirectional attention within each audio patch, ensuring the summary token captures context from the entire patch duration [src/voxcpm/modules/locenc/local_encoder.py:27-27]().

**Sources:** [src/voxcpm/modules/locenc/local_encoder.py:7-31]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/voxcpm_v2/voxcpm_finetune_all.yaml](conf/voxcpm_v2/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_lora.yaml](conf/voxcpm_v2/voxcpm_finetune_lora.yaml)
- [scripts/train_voxcpm_finetune.py](scripts/train_voxcpm_finetune.py)
- [src/voxcpm/modules/locdit/unified_cfm.py](src/voxcpm/modules/locdit/unified_cfm.py)

</details>



This page provides technical documentation for adapting VoxCPM models through fine-tuning. Fine-tuning allows customization of VoxCPM's voice characteristics and prosody patterns for specific datasets, speakers, or domains.

**Scope**: This page covers data preparation, training configuration, and the complete fine-tuning workflow. For information about using already-trained LoRA adapters at inference time, see [LoRA Management](#7.1). For model architecture details, see [VoxCPMModel and VoxCPM2Model](#5.2) and [Language Model Backbone](#5.3).

---

## Overview

VoxCPM supports two fine-tuning approaches, each with distinct use cases and resource requirements. The system automatically detects the model architecture (e.g., `voxcpm2` or `voxcpm`) from the `config.json` in the `pretrained_path` [scripts/train_voxcpm_finetune.py:93-96]().

**Full Fine-tuning (SFT)**: Updates all model parameters. Suitable for large datasets requiring significant behavior modification. Produces complete model checkpoints that can be loaded independently.

**LoRA Fine-tuning**: Updates only low-rank adapter matrices. Parameter-efficient approach suitable for smaller datasets, limited compute resources, or scenarios requiring multiple voice styles with hot-swapping capability.

### Fine-tuning Comparison

| Aspect | Full Fine-tuning | LoRA Fine-tuning |
|--------|------------------|------------------|
| **Parameters Trained** | All parameters (~2B for VoxCPM2) | ~1-5M adapter parameters |
| **Memory Usage** | High (~40GB+ VRAM) | Moderate (~24GB VRAM) |
| **Training Speed** | Slower | Faster |
| **Learning Rate** | Lower (1e-5) | Higher (1e-4) |
| **Checkpoint Size** | ~8GB (VoxCPM2 full) | ~10-50MB (adapters only) |
| **Hot-swapping** | Not supported | Supported via `load_lora` |
| **Configuration File** | `voxcpm_finetune_all.yaml` | `voxcpm_finetune_lora.yaml` |

**Sources**: [scripts/train_voxcpm_finetune.py:44-72](), [scripts/train_voxcpm_finetune.py:93-102](), [conf/voxcpm_v2/voxcpm_finetune_all.yaml:1-24](), [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:1-33]()

---

## Training Pipeline Architecture

The following diagram illustrates the fine-tuning training pipeline, mapping high-level concepts to specific code entities:

### Training Data Flow
```mermaid
flowchart TB
    subgraph DataPrep["Data Preparation"]
        AudioFiles["Audio Files<br/>(WAV format)"]
        Transcripts["Text Transcripts"]
        JSONL["JSONL Manifest<br/>train_manifest"]
    end
    
    subgraph ConfigFiles["Configuration Files"]
        SFTConfig["voxcpm_finetune_all.yaml<br/>learning_rate: 1e-5"]
        LoRAConfigYAML["voxcpm_finetune_lora.yaml<br/>lora: {r: 32, alpha: 32}"]
    end
    
    subgraph TrainScript["scripts/train_voxcpm_finetune.py"]
        MainScript["train() function"]
        Accel["Accelerator(amp=True)"]
        ModelInit["VoxCPM2Model.from_local()"]
        LoRASetup["LoRAConfig(**lora)"]
    end
    
    subgraph TrainingLoop["Training Loop"]
        DataLoader["build_dataloader()"]
        BatchProc["BatchProcessor"]
        ForwardPass["model.forward_train()"]
        LossCalc["loss/diff + loss/stop"]
        BackwardPass["optimizer.step()"]
    end
    
    subgraph Checkpoints["Checkpoint Saving"]
        SFTCheckpoint["Full Checkpoint<br/>model.safetensors"]
        LoRACheckpoint["LoRA Weights<br/>lora_weights.safetensors"]
    end
    
    AudioFiles --> JSONL
    Transcripts --> JSONL
    
    JSONL --> MainScript
    SFTConfig --> MainScript
    LoRAConfigYAML --> MainScript
    
    MainScript --> Accel
    MainScript --> ModelInit
    MainScript --> LoRASetup
    
    ModelInit --> DataLoader
    DataLoader --> BatchProc
    BatchProc --> ForwardPass
    ForwardPass --> LossCalc
    LossCalc --> BackwardPass
    
    BackwardPass -->|save_interval| SFTCheckpoint
    BackwardPass -->|save_interval| LoRACheckpoint
```

**Sources**: [scripts/train_voxcpm_finetune.py:44-182](), [scripts/train_voxcpm_finetune.py:228-260]() (implied from loop structure and logic)

---

## Data Format and Requirements

Training data must be provided as a JSONL (JSON Lines) manifest file. The `load_audio_text_datasets` function handles the loading of these manifests [scripts/train_voxcpm_finetune.py:111-115]().

### JSONL Manifest Structure

Each line is a JSON object. While `audio` and `text` are primary, the system can also utilize `dataset_id` for multi-dataset training [scripts/train_voxcpm_finetune.py:129-129]().

```jsonl
{"audio": "path/to/audio1.wav", "text": "Transcript text."}
{"audio": "path/to/audio2.wav", "text": "Another transcript.", "dataset_id": 1}
```

### Filtering and Tokenization
The pipeline includes a filtering step using `compute_sample_lengths` to drop samples exceeding `max_batch_tokens` to prevent OOM [scripts/train_voxcpm_finetune.py:138-156](). Text is tokenized using the model's internal `text_tokenizer` [scripts/train_voxcpm_finetune.py:117-122]().

For details, see [Data Preparation](#6.1).

---

## Full Fine-tuning (SFT)

Full fine-tuning updates all parameters of the `VoxCPMModel` or `VoxCPM2Model`. It is triggered when the `lora` dictionary in the configuration is `None` [scripts/train_voxcpm_finetune.py:100-102]().

### Configuration: `voxcpm_finetune_all.yaml`
Key parameters in the training loop:
*   **Optimizer**: `AdamW` with weight decay [scripts/train_voxcpm_finetune.py:15]().
*   **Scheduler**: `get_cosine_schedule_with_warmup` [scripts/train_voxcpm_finetune.py:16]().
*   **Losses**: Combined `loss/diff` (Diffusion) and `loss/stop` (Stop token) via the `lambdas` dictionary [scripts/train_voxcpm_finetune.py:65-65]().

For details, see [Full Fine-tuning (SFT)](#6.2).

---

## LoRA Fine-tuning

LoRA adaptation is enabled by providing a `lora` configuration block. This initializes a `LoRAConfig` object which is passed to the model factory [scripts/train_voxcpm_finetune.py:97-102]().

### Code Entity Mapping: LoRA Adaptation
```mermaid
flowchart LR
    subgraph Model["VoxCPM2Model"]
        BaseLM["base_lm (MiniCPM)"]
        ResLM["residual_lm (MiniCPM)"]
        LocDiT["feat_decoder (LocDiT)"]
    end

    subgraph LoRA["LoRAConfig"]
        ELM["enable_lm: true"]
        EDIT["enable_dit: true"]
        EPROJ["enable_proj: false"]
        Rank["r: 32"]
    end

    ELM -->|Applies to| BaseLM
    ELM -->|Applies to| ResLM
    EDIT -->|Applies to| LocDiT
    Rank -->|Sets rank for| LoRA_Matrices
```

### Checkpoint Management
LoRA weights are saved separately using `save_file` (safetensors) if available [scripts/train_voxcpm_finetune.py:22-28](). If `distribute=True` is set, the `hf_model_id` is required to link the adapter to its base model [scripts/train_voxcpm_finetune.py:76-77]().

For details, see [LoRA Fine-tuning](#6.3).

---

## Inference with Fine-tuned Models

After training, models can be loaded for inference. The `VoxCPM` class provides the high-level interface for both full and LoRA checkpoints.

### Loading Mechanisms
*   **Full FT**: Loaded via `VoxCPM.from_pretrained(save_path)`.
*   **LoRA**: Loaded by providing the `lora_weights_path` or using internal model logic to handle `lora_config.json`.

The inference process utilizes `UnifiedCFM` for the diffusion stage, which employs an Euler solver to integrate the ODE from noise to latent speech [src/voxcpm/modules/locdit/unified_cfm.py:69-76]().

For details, see [Inference with Fine-tuned Models](#6.4).

**Sources**: [scripts/train_voxcpm_finetune.py:93-102](), [src/voxcpm/modules/locdit/unified_cfm.py:51-76](), [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:34-38]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/voxcpm_v1.5/voxcpm_finetune_all.yaml](conf/voxcpm_v1.5/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v1/voxcpm_finetune_all.yaml](conf/voxcpm_v1/voxcpm_finetune_all.yaml)
- [examples/train_data_example.jsonl](examples/train_data_example.jsonl)
- [src/voxcpm/training/data.py](src/voxcpm/training/data.py)
- [src/voxcpm/training/packers.py](src/voxcpm/training/packers.py)
- [src/voxcpm/training/validate.py](src/voxcpm/training/validate.py)
- [tests/test_model_utils.py](tests/test_model_utils.py)
- [tests/test_validate.py](tests/test_validate.py)

</details>



## Purpose and Scope

This page documents the technical implementation of data preparation for fine-tuning VoxCPM models. It covers the JSONL manifest format, pre-flight validation, the `load_audio_text_datasets` pipeline, sequence length estimation via `compute_sample_lengths`, and the training data flow involving `HFVoxCPMDataset` and `AudioFeatureProcessingPacker`.

---

## Data Flow Architecture

The data pipeline transitions from raw disk files to tokenized, padded tensors suitable for the `VoxCPMModel`.

```mermaid
flowchart TD
    subgraph "Storage Layer"
        JSONL["JSONL Manifest<br/>(audio, text, ref_audio)"]
        WAV["WAV Audio Files<br/>(16kHz / 48kHz)"]
    end

    subgraph "Validation & Loading"
        VAL["validate_manifest()"]
        LAD["load_audio_text_datasets()"]
        HFD["HuggingFace Dataset"]
    end

    subgraph "Filtering & Preparation"
        CSL["compute_sample_lengths()"]
        FILT["Length Filtering<br/>(max_batch_tokens)"]
        HFW["HFVoxCPMDataset<br/>(Torch Wrapper)"]
    end

    subgraph "Multimodal Packing"
        COLL["collate_fn()"]
        PACK["AudioFeatureProcessingPacker"]
        VAE["AudioVAE.encode()"]
        OUT["Packed Tensors<br/>(loss_mask, labels, audio_feat)"]
    end

    JSONL --> VAL
    VAL --> LAD
    WAV -.-> LAD
    LAD --> HFD
    HFD --> CSL
    CSL --> FILT
    FILT --> HFW
    HFW --> COLL
    COLL --> PACK
    PACK --> VAE
    VAE --> OUT
```

**Diagram: Data Preparation to Training Pipeline Flow**

This diagram illustrates the transformation of data from the JSONL manifest through the HuggingFace `Dataset` structure, into the custom `HFVoxCPMDataset` wrapper, and finally through the `AudioFeatureProcessingPacker` which handles VAE encoding and multimodal sequence packing.

**Sources:** [src/voxcpm/training/data.py:19-61](), [src/voxcpm/training/packers.py:73-103](), [src/voxcpm/training/validate.py:67-92]()

---

## Pre-flight Validation

Before starting expensive training jobs, VoxCPM provides a validation utility in `voxcpm.training.validate` to catch format and quality issues early.

### Validation Checks
The `validate_manifest` function performs several critical checks:
1.  **JSON Integrity**: Ensures each line is valid JSON [src/voxcpm/training/validate.py:132-136]().
2.  **Schema Requirements**: Verifies the presence of `text` and `audio` columns [src/voxcpm/training/validate.py:145-154]().
3.  **Audio Consistency**: Checks file existence and verifies that the `samplerate` matches the training configuration [src/voxcpm/training/validate.py:33-48]().
4.  **Data Quality**: Flags empty text, very short audio (<0.3s), or very long audio (>30s) which may cause OOM [src/voxcpm/training/validate.py:157-189]().

**Sources:** [src/voxcpm/training/validate.py:67-210](), [tests/test_validate.py:65-86]()

---

## JSONL Manifest Format

VoxCPM uses a JSON Lines format where each line is a standalone JSON object representing one training sample.

### Field Specifications

| Field | Type | Description | Requirement |
|-------|------|-------------|-------------|
| `audio` | `string` | Path to audio file (absolute or relative to manifest) | **Required** [src/voxcpm/training/data.py:37-39]() |
| `text` | `string` | Transcript of the audio | **Required** [src/voxcpm/training/data.py:13]() |
| `ref_audio` | `string` | Reference audio path for voice cloning tasks | Optional [src/voxcpm/training/data.py:46-50]() |
| `duration` | `float` | Audio duration in seconds | Optional (Optimizes filtering) [src/voxcpm/training/data.py:85-92]() |
| `dataset_id` | `int` | ID for multi-source training | Optional (Defaults to 0) [src/voxcpm/training/data.py:52-56]() |

### Implementation Details

The `load_audio_text_datasets` function uses the HuggingFace `datasets` library. It handles relative path resolution by resolving `audio` and `ref_audio` against the manifest's parent directory [src/voxcpm/training/validate.py:173-174]().

**Sources:** [src/voxcpm/training/data.py:19-61](), [examples/train_data_example.jsonl:1-7]()

---

## Sequence Length Estimation

To support efficient batching and prevent Out-Of-Memory (OOM) errors, the system estimates the final sequence length via `compute_sample_lengths`.

### Length Calculation Logic
The total sequence length is calculated as:
`Total = Text_Tokens + Audio_Patches + Ref_Audio_Patches + Overhead`

1.  **Text Length**: `len(text_ids)` [src/voxcpm/training/data.py:83]().
2.  **Audio Patches**: `ceil(duration * fps / patch_size)` [src/voxcpm/training/data.py:100-101]().
3.  **Ref Audio**: Estimated if `ref_audio` column exists [src/voxcpm/training/data.py:104-113]().
4.  **Overhead**: +2 for standard TTS (tokens 101/102); +4 if `ref_audio` is present (tokens 103/104) [src/voxcpm/training/data.py:116-117]().

**Sources:** [src/voxcpm/training/data.py:64-120]()

---

## Data Pipeline Components

### HFVoxCPMDataset
A `TorchDataset` wrapper that extracts raw audio arrays and text IDs. If a sample lacks a reference audio, it uses a `_SENTINEL` value of `[-100.0]` to notify the packer [src/voxcpm/training/data.py:129-151]().

### AudioFeatureProcessingPacker
The core logic for constructing the multimodal input sequence. It performs the following:
*   **Audio Encoding**: Calls `audio_vae.encode` to convert waveforms into latent features [src/voxcpm/training/packers.py:51-68]().
*   **Task Handling**: Differentiates between standard TTS and TTS with reference audio (`process_tts_data_with_ref`) [src/voxcpm/training/packers.py:123-144]().
*   **Token Insertion**: Prepends/Appends special tokens:
    *   `101`/`102`: Target audio start/end [src/voxcpm/training/packers.py:15-16]().
    *   `103`/`104`: Reference audio start/end [src/voxcpm/training/packers.py:17-18]().

```mermaid
graph LR
    subgraph "AudioFeatureProcessingPacker.__call__"
        Input["Raw Audio/Text"]
        RefCheck{"Has Ref?"}
        Std["process_tts_data"]
        RefP["process_tts_data_with_ref"]
        Encode["audio_vae.encode"]
        Final["Padded Tensors"]
    end

    Input --> RefCheck
    RefCheck -- No --> Std
    RefCheck -- Yes --> RefP
    Std --> Encode
    RefP --> Encode
    Encode --> Final
```

**Sources:** [src/voxcpm/training/packers.py:8-103](), [src/voxcpm/training/data.py:123-184]()

---

## Configuration and Filtering

Training configurations define the limits for data ingestion.

| Parameter | Location | Description |
|-----------|----------|-------------|
| `sample_rate` | `conf/*.yaml` | Target SR (16kHz for v1, 44.1kHz for v1.5, 48kHz for v2) [conf/voxcpm_v1.5/voxcpm_finetune_all.yaml:4]() |
| `max_batch_tokens` | `conf/*.yaml` | Maximum combined sequence length allowed in a single batch [conf/voxcpm_v1.5/voxcpm_finetune_all.yaml:16]() |
| `batch_size` | `conf/*.yaml` | Number of samples per forward pass [conf/voxcpm_v1.5/voxcpm_finetune_all.yaml:5]() |

**Sources:** [conf/voxcpm_v1.5/voxcpm_finetune_all.yaml:1-22](), [conf/voxcpm_v1/voxcpm_finetune_all.yaml:1-22]()

---

# Page: Full Fine-tuning (SFT)

# Full Fine-tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/voxcpm_v1.5/voxcpm_finetune_all.yaml](conf/voxcpm_v1.5/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v1/voxcpm_finetune_all.yaml](conf/voxcpm_v1/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_all.yaml](conf/voxcpm_v2/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_lora.yaml](conf/voxcpm_v2/voxcpm_finetune_lora.yaml)
- [examples/train_data_example.jsonl](examples/train_data_example.jsonl)
- [scripts/train_voxcpm_finetune.py](scripts/train_voxcpm_finetune.py)
- [src/voxcpm/modules/locdit/unified_cfm.py](src/voxcpm/modules/locdit/unified_cfm.py)

</details>



## Purpose and Scope

Full Fine-tuning (SFT, Supervised Fine-Tuning) is a training approach that updates all parameters in the VoxCPM model. Unlike Parameter-Efficient Fine-Tuning (PEFT) methods like LoRA, this method trains the complete model architecture, including the language model backbone, diffusion transformer, and audio VAE components.

This page documents the full parameter fine-tuning process, the YAML configuration structure (`voxcpm_finetune_all.yaml`), the training loop implementation in `scripts/train_voxcpm_finetune.py`, gradient accumulation strategies, loss weighting, and checkpoint management.

**Sources:** [scripts/train_voxcpm_finetune.py:45-72](), [conf/voxcpm_v2/voxcpm_finetune_all.yaml:1-24]()

---

## When to Use Full Fine-tuning

Full fine-tuning is appropriate when:

- **Large specialized datasets** are available (typically >10 hours of high-quality audio).
- **Significant behavior changes** are required, such as adapting to a completely new language or distinct speaking styles not present in the base model.
- **Maximum model capacity** is needed to capture complex nuances in the target domain.
- **Storage and compute resources** are sufficient, as this process produces large checkpoints (~3.4 GB for 1.5B/2B models) and requires significant VRAM.

**Sources:** [conf/voxcpm_v2/voxcpm_finetune_all.yaml:1-24](), [scripts/train_voxcpm_finetune.py:186-189]()

---

## Configuration File Structure

Full fine-tuning configurations are defined in YAML. The project provides version-specific templates (e.g., `conf/voxcpm_v2/voxcpm_finetune_all.yaml`).

### Dataset and Model Paths
| Parameter | Type | Description |
|-----------|------|-------------|
| `pretrained_path` | string | Path to the local directory containing the base model (e.g., VoxCPM2). |
| `train_manifest` | string | Path to the training JSONL manifest. |
| `val_manifest` | string | Path to the validation JSONL manifest (optional). |
| `sample_rate` | int | AudioVAE encoder input rate; must match `audio_vae_config.sample_rate`. |
| `out_sample_rate`| int | AudioVAE decoder output rate (e.g., 48000 for V2); used for TensorBoard audio logging. |

**Sources:** [conf/voxcpm_v2/voxcpm_finetune_all.yaml:1-5](), [conf/voxcpm_v1.5/voxcpm_finetune_all.yaml:1-4]()

### Training Hyperparameters
| Parameter | Type | Description |
|-----------|------|-------------|
| `batch_size` | int | Samples per GPU per step. |
| `grad_accum_steps`| int | Steps to accumulate gradients before an optimizer update. |
| `learning_rate` | float | Peak learning rate (typically 1e-5 for full SFT). |
| `max_batch_tokens`| int | Maximum tokens per batch to prevent OOM by filtering long samples. |
| `warmup_steps` | int | Number of steps for linear learning rate warmup. |
| `max_grad_norm` | float | Gradient clipping max norm; 0 = disabled. |

**Sources:** [conf/voxcpm_v2/voxcpm_finetune_all.yaml:6-18](), [scripts/train_voxcpm_finetune.py:138-156]()

### Loss Weighting (Lambdas)
The objective function is a weighted sum of different loss components defined in the `lambdas` dictionary:
- `loss/diff`: Weight for the Diffusion Transformer (`UnifiedCFM`) flow matching loss.
- `loss/stop`: Weight for the stop token prediction loss (sequence termination).

**Sources:** [conf/voxcpm_v2/voxcpm_finetune_all.yaml:21-24](), [scripts/train_voxcpm_finetune.py:65]()

---

## Training Implementation

The fine-tuning logic is encapsulated in `scripts/train_voxcpm_finetune.py`. It utilizes an `Accelerator` for distributed training and mixed-precision (AMP) support.

### System to Code Mapping: Training Orchestration

```mermaid
graph TD
    subgraph "Entry Point"
        Main["scripts/train_voxcpm_finetune.py"]
    end

    subgraph "Core Classes & Functions"
        Acc["voxcpm.training.Accelerator"]
        BP["voxcpm.training.BatchProcessor"]
        TT["voxcpm.training.TrainingTracker"]
        VModel["voxcpm.model.VoxCPM2Model / VoxCPMModel"]
    end

    subgraph "Data Pipeline"
        LD["voxcpm.training.load_audio_text_datasets"]
        BD["voxcpm.training.build_dataloader"]
    end

    Main -->|"Initializes"| Acc
    Main -->|"Loads Model"| VModel
    Main -->|"Loads Data"| LD
    Main -->|"Wraps Data"| BD
    Main -->|"Processes Batches"| BP
    Main -->|"Logs Metrics"| TT

    VModel -->|"Provides"| AudioVAE["audio_vae (AudioVAE)"]
    VModel -->|"Provides"| LM["base_lm / residual_lm"]
    BP -->|"Uses"| AudioVAE
```
**Sources:** [scripts/train_voxcpm_finetune.py:32-41](), [scripts/train_voxcpm_finetune.py:79-102](), [scripts/train_voxcpm_finetune.py:177-182]()

### The Training Loop

The training loop manages gradient accumulation and periodic tasks like validation and checkpointing.

1. **Initialization**: The script auto-detects architecture (v1 vs v2) from `config.json` and initializes the model via `from_local` with `training=True`. [scripts/train_voxcpm_finetune.py:93-102]()
2. **Data Filtering**: If `max_batch_tokens` is set, `compute_sample_lengths` estimates the token count (based on audio duration and patch size) to drop samples that would exceed memory limits. [scripts/train_voxcpm_finetune.py:138-156]()
3. **Forward Pass**: The `BatchProcessor` prepares inputs, and the model calculates the weighted loss via the `UnifiedCFM` module. [scripts/train_voxcpm_finetune.py:177-182](), [src/voxcpm/modules/locdit/unified_cfm.py:171-189]()
4. **Gradient Accumulation**: Gradients are accumulated over `grad_accum_steps`. The optimizer step occurs only after the accumulation cycle. [conf/voxcpm_v2/voxcpm_finetune_all.yaml:7](), [scripts/train_voxcpm_finetune.py:52]()
5. **Checkpointing**: Every `save_interval` steps, the model state is saved. [conf/voxcpm_v2/voxcpm_finetune_all.yaml:12]()

### Model Component Interaction

```mermaid
graph LR
    subgraph "Input Space"
        Text["Text Input"]
        Audio["Audio Samples"]
    end

    subgraph "Code Entity Space"
        Tokenizer["text_tokenizer"]
        AVAE["audio_vae (AudioVAE)"]
        LocEnc["feat_encoder (VoxCPMLocEnc)"]
        LM["MiniCPMModel (base_lm)"]
        DiT["feat_decoder (UnifiedCFM)"]
    end

    Text --> Tokenizer
    Audio --> AVAE
    AVAE -->|"Latents"| LocEnc
    Tokenizer -->|"IDs"| LM
    LocEnc -->|"Hidden States"| LM
    LM -->|"Conditioning"| DiT
    DiT -->|"Flow Matching Loss"| Loss["Training Loss"]
```
**Sources:** [scripts/train_voxcpm_finetune.py:100-103](), [scripts/train_voxcpm_finetune.py:141-146](), [src/voxcpm/modules/locdit/unified_cfm.py:171-178]()

---

## Checkpoint Management

Checkpoints are saved in the directory specified by `save_path`. Each checkpoint is a subdirectory containing the model weights and configuration.

### Checkpoint Contents
A full fine-tuning checkpoint contains:
- `model.safetensors` (or `pytorch_model.bin`): The complete weights for the LM backbone and Diffusion Transformer. [scripts/train_voxcpm_finetune.py:22-28]()
- `config.json`: Model configuration parameters. [scripts/train_voxcpm_finetune.py:94]()
- Optimizer and scheduler states required to resume training.

### Signal Handling
The training script includes a signal handler (`signal.SIGUSR1` and `signal.SIGTERM`) to ensure that if a training job is interrupted (e.g., by a cluster scheduler), a final checkpoint is saved before exiting.

**Sources:** [scripts/train_voxcpm_finetune.py:17](), [conf/voxcpm_v2/voxcpm_finetune_all.yaml:19]()

---

## Execution Examples

### Single GPU Fine-tuning
```bash
python scripts/train_voxcpm_finetune.py \
    --config_path conf/voxcpm_v2/voxcpm_finetune_all.yaml
```

### Multi-GPU (Distributed) Fine-tuning
Using `torchrun` to scale training across multiple GPUs:
```bash
torchrun --nproc_per_node=8 scripts/train_voxcpm_finetune.py \
    --config_path conf/voxcpm_v2/voxcpm_finetune_all.yaml \
    --batch_size 2 \
    --grad_accum_steps 8
```
*Note: In this example, the effective batch size is 8 (GPUs) × 2 (batch_size) × 8 (grad_accum) = 128.*

**Sources:** [conf/voxcpm_v2/voxcpm_finetune_all.yaml:6-7](), [scripts/train_voxcpm_finetune.py:45-72]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/voxcpm_v1.5/voxcpm_finetune_lora.yaml](conf/voxcpm_v1.5/voxcpm_finetune_lora.yaml)
- [conf/voxcpm_v1/voxcpm_finetune_lora.yaml](conf/voxcpm_v1/voxcpm_finetune_lora.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_all.yaml](conf/voxcpm_v2/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_lora.yaml](conf/voxcpm_v2/voxcpm_finetune_lora.yaml)
- [scripts/train_voxcpm_finetune.py](scripts/train_voxcpm_finetune.py)
- [src/voxcpm/modules/layers/lora.py](src/voxcpm/modules/layers/lora.py)
- [src/voxcpm/modules/locdit/unified_cfm.py](src/voxcpm/modules/locdit/unified_cfm.py)

</details>



This document covers parameter-efficient fine-tuning of VoxCPM models using LoRA (Low-Rank Adaptation). LoRA enables model customization by training only a small subset of additional parameters while keeping the base model frozen, significantly reducing memory requirements and training time compared to full fine-tuning.

For data preparation requirements, see **6.1 Data Preparation**. For full fine-tuning approach, see **6.2 Full Fine-tuning (SFT)**. For inference with trained LoRA checkpoints, see **6.4 Inference with Fine-tuned Models**. For runtime LoRA management including hot-swapping, see **7.1 LoRA Management**.

---

## Overview

LoRA (Low-Rank Adaptation) is a parameter-efficient fine-tuning technique that decomposes weight updates into low-rank matrices. Instead of updating all model parameters, LoRA adds trainable adapter layers that inject adjustments into specific `nn.Linear` layers through a factorized form:

```
W_new = W_base + (dropout(x @ A) @ B) * (alpha / r)
```

In the `LoRALinear` implementation [src/voxcpm/modules/layers/lora.py:9-81](), the forward pass is calculated as `result + self.dropout(lora_out) * self.scaling` [src/voxcpm/modules/layers/lora.py:65](), where:
- `W_base`: Frozen pretrained weights (held in `self.weight` and `self.bias`) [src/voxcpm/modules/layers/lora.py:43-44]().
- `lora_A`, `lora_B`: Trainable low-rank matrices of rank `r` [src/voxcpm/modules/layers/lora.py:48-49]().
- `scaling`: A buffer calculated as `alpha / r` [src/voxcpm/modules/layers/lora.py:36-40]().

**Key Advantages:**

| Feature | LoRA | Full Fine-tuning |
|---------|------|------------------|
| Parameters trained | ~1-5% of total | 100% |
| Memory usage | Low (gradients for adapters only) | High (all parameters) |
| Training speed | Fast | Slower |
| Checkpoint size | Small (~10-50 MB) | Large (GBs) |
| Multiple styles | Hot-swappable via `set_enabled` | Requires full model reload |

**Sources:** [src/voxcpm/modules/layers/lora.py:9-81](), [scripts/train_voxcpm_finetune.py:22-34]()

---

## LoRA Architecture in VoxCPM

### Component-wise LoRA Application

VoxCPM supports selective LoRA application to three major component groups, controlled by boolean flags in `LoRAConfig`.

```mermaid
graph TB
    "LoRAConfig"["LoRAConfig"]
    
    subgraph "Configurable_Flags"
        "enable_lm"["enable_lm: bool"]
        "enable_dit"["enable_dit: bool"]
        "enable_proj"["enable_proj: bool"]
    end
    
    subgraph "Language_Models"
        "BaseLM"["base_lm (MiniCPMModel)"]
        "ResLM"["residual_lm (MiniCPMModel)"]
        
        "BaseLMAttn"["Target: q_proj, k_proj, v_proj, o_proj"]
        "ResLMAttn"["Target: q_proj, k_proj, v_proj, o_proj"]
        
        "BaseLM" --> "BaseLMAttn"
        "ResLM" --> "ResLMAttn"
    end
    
    subgraph "Diffusion_Transformer"
        "FeatDecoder"["feat_decoder.estimator (VoxCPMLocDiT)"]
        "DiTAttn"["Target: q_proj, k_proj, v_proj, o_proj"]
        
        "FeatDecoder" --> "DiTAttn"
    end
    
    subgraph "Projection_Layers"
        "EncProj"["enc_to_lm_proj (Linear)"]
        "LMProj"["lm_to_dit_proj (Linear)"]
        "ResProj"["res_to_dit_proj (Linear)"]
    end
    
    "LoRAConfig" --> "enable_lm"
    "LoRAConfig" --> "enable_dit"
    "LoRAConfig" --> "enable_proj"
    
    "enable_lm" --> "ApplyLMLora"["apply_lora_to_named_linear_modules"]
    "ApplyLMLora" --> "BaseLMAttn"
    "ApplyLMLora" --> "ResLMAttn"
    
    "enable_dit" --> "ApplyDiTLora"["apply_lora_to_named_linear_modules"]
    "ApplyDiTLora" --> "DiTAttn"
    
    "enable_proj" --> "WrapProj"["Direct LoRALinear Wrapper"]
    "WrapProj" --> "EncProj"
    "WrapProj" --> "LMProj"
    "WrapProj" --> "ResProj"
```
**Diagram: LoRA Application to VoxCPM Components**

| Component | Flag | Target Modules | Purpose |
|-----------|------|----------------|---------|
| Language Models | `enable_lm` | `base_lm`, `residual_lm` | Text-to-semantic and acoustic modeling |
| Diffusion Transformer | `enable_dit` | `feat_decoder.estimator` | Voice timbre and prosody adaptation |
| Projection Layers | `enable_proj` | `enc_to_lm_proj`, `lm_to_dit_proj`, `res_to_dit_proj` | Cross-component feature mapping |

**Sources:** [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:26-32](), [src/voxcpm/modules/layers/lora.py:98-131]()

---

### LoRA Injection Implementation

The injection process utilizes the `apply_lora_to_named_linear_modules` function [src/voxcpm/modules/layers/lora.py:98-131](), which performs the following:

1.  **Iterate Modules**: Recursively searches the `root` module for `nn.Linear` instances [src/voxcpm/modules/layers/lora.py:112-114]().
2.  **Name Matching**: Checks if the layer's short name matches the `target_submodule_names` (e.g., `q_proj`) [src/voxcpm/modules/layers/lora.py:115-117]().
3.  **Parent Retrieval**: Uses `_get_parent_module` to find the container of the target layer [src/voxcpm/modules/layers/lora.py:119]().
4.  **Replacement**: Replaces the original `nn.Linear` with a `LoRALinear` instance that inherits the base weights and bias [src/voxcpm/modules/layers/lora.py:124-130]().

```mermaid
graph LR
    "Start"["Start Injection"] --> "Iterate"["list(root.named_modules())"]
    "Iterate" --> "IsLinear"{"Is nn.Linear?"}
    "IsLinear" -- "No" --> "Iterate"
    "IsLinear" -- "Yes" --> "MatchName"{"In target_names?"}
    "MatchName" -- "No" --> "Iterate"
    "MatchName" -- "Yes" --> "GetParent"["_get_parent_module()"]
    "GetParent" --> "CreateLoRA"["LoRALinear(base=module, ...)"]
    "CreateLoRA" --> "Replace"["setattr(parent, name, lora_layer)"]
```
**Diagram: LoRA Injection Flow**

**Sources:** [src/voxcpm/modules/layers/lora.py:83-131]()

---

## Configuration and Parameters

### LoRAConfig Parameters

The LoRA configuration is defined in YAML and passed to the model factory. Key parameters include:

| Parameter | Type | Description |
|-----------|------|-------------|
| `r` | `int` | Rank of the low-rank matrices. Typical values: 8, 16, 32. |
| `alpha` | `float` | Scaling factor. Effective scale is `alpha / r`. |
| `dropout` | `float` | Dropout probability applied to the LoRA branch. |
| `enable_lm` | `bool` | Whether to apply LoRA to the Language Model backbone. |
| `enable_dit` | `bool` | Whether to apply LoRA to the Diffusion Transformer (LocDiT). |
| `enable_proj` | `bool` | Whether to apply LoRA to the internal projection layers. |

**Sources:** [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:26-32](), [scripts/train_voxcpm_finetune.py:33-34]()

### YAML Configuration Examples

Configurations vary by model version to account for different sample rates and model scales.

**VoxCPM2 (48kHz) LoRA Config:**
[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:1-32]()
- `learning_rate`: `0.0001`
- `r`: `32`, `alpha`: `32`
- `enable_lm`: `true`, `enable_dit`: `true`

**VoxCPM1.5 (44.1kHz) LoRA Config:**
[conf/voxcpm_v1.5/voxcpm_finetune_lora.yaml:1-30]()
- `r`: `8`, `alpha`: `16`
- `batch_size`: `16`

---

## Training Workflow

The `train` function in `scripts/train_voxcpm_finetune.py` orchestrates the LoRA adaptation:

1.  **Model Loading**: Detects architecture (VoxCPM vs VoxCPM2) and loads the base model with `lora_config` [scripts/train_voxcpm_finetune.py:93-102]().
2.  **Data Filtering**: Uses `max_batch_tokens` to filter samples that might cause OOM based on estimated token counts [scripts/train_voxcpm_finetune.py:138-156]().
3.  **Parameter Selection**: The optimizer only targets parameters where `requires_grad=True` [scripts/train_voxcpm_finetune.py:200-204](). When LoRA is enabled, the base model weights are frozen.
4.  **Checkpointing**: Saves the trained adapter weights. If `distribute=True`, it records the `hf_model_id` as the base model in the configuration [scripts/train_voxcpm_finetune.py:70-77]().

### Loss Functions
Training optimizes a weighted sum of primary losses defined in `lambdas` [scripts/train_voxcpm_finetune.py:65]():
- `loss/diff`: Diffusion/Flow-matching loss for audio generation [src/voxcpm/modules/locdit/unified_cfm.py:171-189]().
- `loss/stop`: Stop token prediction loss for sequence termination.

**Sources:** [scripts/train_voxcpm_finetune.py:45-204](), [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:21-23]()

---

## Best Practices

1.  **Learning Rate**: LoRA typically requires a higher learning rate (`1e-4`) compared to full fine-tuning (`1e-5`) [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:13]() vs [conf/voxcpm_v2/voxcpm_finetune_all.yaml:13]().
2.  **Target Modules**: For voice style transfer, `enable_dit` is crucial as it adapts the diffusion transformer responsible for acoustic details [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:28]().
3.  **Memory Management**: Use `grad_accum_steps` to achieve larger effective batch sizes without exceeding VRAM [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:7]().
4.  **Scaling**: Setting `alpha` equal to `r` is a common starting point to maintain the expected magnitude of weight updates [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:30-31]().
5.  **Inference Toggle**: Use `set_enabled(bool)` on `LoRALinear` layers to dynamically enable/disable the adapter without modifying the `state_dict` [src/voxcpm/modules/layers/lora.py:73-76]().

**Sources:** [src/voxcpm/modules/layers/lora.py:73-80](), [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:1-32]()

---

# Page: Inference with Fine-tuned Models

# Inference with Fine-tuned Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lora_ft_webui.py](lora_ft_webui.py)
- [scripts/test_voxcpm_ft_infer.py](scripts/test_voxcpm_ft_infer.py)
- [scripts/test_voxcpm_lora_infer.py](scripts/test_voxcpm_lora_infer.py)

</details>



This document explains how to load and use fine-tuned VoxCPM models for speech synthesis. It covers both full fine-tuning (SFT) and LoRA-based checkpoints. For information about the fine-tuning process itself, see [Full Fine-tuning](6.2) and [LoRA Fine-tuning](6.3). For advanced LoRA management features like hot-swapping and dynamic loading, see [LoRA Management](7.1).

## Overview

Fine-tuned models can be loaded and used through three primary interfaces:
- **Python API**: Using `VoxCPM.from_pretrained()` with checkpoint-specific parameters [src/voxcpm/core.py:34-40]().
- **CLI Scripts**: Using dedicated inference scripts `test_voxcpm_ft_infer.py` [scripts/test_voxcpm_ft_infer.py:1-23]() and `test_voxcpm_lora_infer.py` [scripts/test_voxcpm_lora_infer.py:1-23]().
- **LoRA WebUI**: A Gradio-based interface for interactive training and inference with LoRA adapters [lora_ft_webui.py:28-57]().

The loading process differs significantly between full fine-tuning and LoRA checkpoints due to their distinct storage formats and the metadata requirements for LoRA adapters.

Sources: [scripts/test_voxcpm_ft_infer.py:1-23](), [scripts/test_voxcpm_lora_infer.py:1-23](), [lora_ft_webui.py:1-57]()

---

## Checkpoint Structure and Metadata

### Full Fine-tuning Checkpoints
Full fine-tuning produces a complete model directory. The `VoxCPM.from_pretrained` method treats this directory as a standalone model, loading the weights into the `VoxCPMModel` or `VoxCPM2Model` architecture [scripts/test_voxcpm_ft_infer.py:102-108]().

### LoRA Checkpoints and lora_config.json
LoRA checkpoints save only the adapter parameters in `lora_weights.safetensors` [lora_ft_webui.py:165-168](). To ensure the inference environment matches the training environment, a `lora_config.json` file is automatically generated and read during inference. This file contains:
- `base_model`: The path or ID of the pretrained model used during training [lora_ft_webui.py:178-178](), [scripts/test_voxcpm_lora_infer.py:127-127]().
- `lora_config`: The structural parameters (rank, alpha, target modules) required to initialize the adapter layers [lora_ft_webui.py:201-203](), [scripts/test_voxcpm_lora_infer.py:132-133]().

**LoRA Metadata Association**

```mermaid
graph TD
    subgraph "LoRA Checkpoint Directory"
        Weights["lora_weights.safetensors"]
        ConfigJSON["lora_config.json"]
    end

    subgraph "Code Entity Space"
        LoRAConfigClass["LoRAConfig (Class)"]
        VoxCPMClass["VoxCPM.from_pretrained()"]
    end

    ConfigJSON -- "contains r, alpha, target_modules" --> LoRAConfigClass
    ConfigJSON -- "specifies base_model path" --> VoxCPMClass
    Weights -- "loaded into" --> VoxCPMClass
    LoRAConfigClass -- "initializes adapters in" --> VoxCPMClass
```

Sources: [lora_ft_webui.py:170-181](), [lora_ft_webui.py:194-203](), [scripts/test_voxcpm_lora_infer.py:110-133]()

---

## Loading Full Fine-tuned Models

Full fine-tuned checkpoints are self-contained and can be loaded directly by specifying the checkpoint directory path as the `hf_model_id`.

### Python API
```python
from voxcpm.core import VoxCPM

# Load full fine-tuned model
model = VoxCPM.from_pretrained(
    hf_model_id="/path/to/checkpoints/step_0001000",
    load_denoiser=False,
    optimize=True,
)
```

### CLI Script
The `test_voxcpm_ft_infer.py` script facilitates testing these checkpoints [scripts/test_voxcpm_ft_infer.py:8-13]():
```bash
python scripts/test_voxcpm_ft_infer.py \
    --ckpt_dir /path/to/checkpoints/step_0001000 \
    --text "Hello, I am the finetuned VoxCPM." \
    --output ft_test.wav
```

Sources: [scripts/test_voxcpm_ft_infer.py:102-108](), [scripts/test_voxcpm_ft_infer.py:8-13]()

---

## Loading LoRA Fine-tuned Models

LoRA inference requires associating the small adapter weights with a large base model.

### Python API (Manual Configuration)
```python
from voxcpm.core import VoxCPM
from voxcpm.model.voxcpm import LoRAConfig

lora_cfg = LoRAConfig(r=32, alpha=16, enable_lm=True, enable_dit=True)

model = VoxCPM.from_pretrained(
    hf_model_id="openbmb/VoxCPM2",
    lora_config=lora_cfg,
    lora_weights_path="checkpoints/lora_step_2000"
)
```

### Automated Loading via lora_config.json
The `test_voxcpm_lora_infer.py` script demonstrates how to automate this by reading the `lora_config.json` file saved during training [scripts/test_voxcpm_lora_infer.py:115-133]().

```python
# Extracting config from checkpoint directory
with open(ckpt_dir / "lora_config.json", "r") as f:
    lora_info = json.load(f)

pretrained_path = lora_info.get("base_model")
lora_cfg = LoRAConfig(**lora_info.get("lora_config", {}))

# Load using the extracted metadata
model = VoxCPM.from_pretrained(
    hf_model_id=pretrained_path,
    lora_config=lora_cfg,
    lora_weights_path=str(ckpt_dir)
)
```

**LoRA Inference Logic Flow**

```mermaid
flowchart TD
    Start["test_voxcpm_lora_infer.py"] --> ReadJSON["Read lora_config.json"]
    ReadJSON --> ExtractBase["Extract base_model path"]
    ReadJSON --> ExtractLoRA["Extract LoRAConfig params"]
    
    ExtractBase --> Init["VoxCPM.from_pretrained"]
    ExtractLoRA --> Init
    
    subgraph "VoxCPM Loading"
        LoadBase["Load Base Weights"]
        InjectLoRA["Inject LoRA Layers"]
        LoadAdapter["Load lora_weights.safetensors"]
    end
    
    Init --> LoadBase
    LoadBase --> InjectLoRA
    InjectLoRA --> LoadAdapter
    LoadAdapter --> Ready["Model Ready"]
```

Sources: [scripts/test_voxcpm_lora_infer.py:110-152](), [lora_ft_webui.py:194-203]()

---

## Interactive Inference with WebUI

The LoRA WebUI (`lora_ft_webui.py`) provides a graphical interface for inference. It includes a "Refresh" function to scan the `lora/` directory for new checkpoints [lora_ft_webui.py:149-191]().

### Features:
1.  **Checkpoint Scanning**: Recursively looks for `lora_weights.safetensors` and attempts to read `base_model` info from `lora_config.json` [lora_ft_webui.py:165-181]().
2.  **ASR Integration**: Uses `iic/SenseVoiceSmall` via `funasr` to automatically transcribe reference audio for voice cloning prompts [lora_ft_webui.py:122-133]().
3.  **Hot-Swapping**: Can load new LoRA weights into an existing model instance without restarting the application [lora_ft_webui.py:194-203]().

### WebUI Inference Workflow:
- Select a LoRA checkpoint from the dropdown menu [lora_ft_webui.py:49-49]().
- Input target text [lora_ft_webui.py:45-45]().
- (Optional) Upload reference audio for cloning; the UI will use `recognize_audio` to fill the reference text field [lora_ft_webui.py:136-146]().
- Click "Generate Audio" [lora_ft_webui.py:53-53]().

Sources: [lora_ft_webui.py:28-57](), [lora_ft_webui.py:122-146](), [lora_ft_webui.py:165-181]()

---

## Testing and Validation

The codebase includes comprehensive test scripts to verify fine-tuned model performance.

### LoRA Management Verification
The `test_voxcpm_lora_infer.py` script performs a sequence of tests to ensure the LoRA adapters are correctly applied and can be toggled:
1.  **Test 1 (With LoRA)**: Standard inference with adapters active [scripts/test_voxcpm_lora_infer.py:163-180]().
2.  **Test 2 (Disable LoRA)**: Uses `model.set_lora_enabled(False)` to verify the model reverts to base behavior [scripts/test_voxcpm_lora_infer.py:183-201]().
3.  **Test 3 (Re-enable)**: Verifies the `set_lora_enabled(True)` state restoration [scripts/test_voxcpm_lora_infer.py:204-218]().

### Full Fine-tune Verification
The `test_voxcpm_ft_infer.py` script supports both standard synthesis and voice cloning using the updated weights:
- **Cloning**: Pass `--prompt_audio` and `--prompt_text` to test how the fine-tuned model handles zero-shot adaptation [scripts/test_voxcpm_ft_infer.py:17-23]().

Sources: [scripts/test_voxcpm_lora_infer.py:162-218](), [scripts/test_voxcpm_ft_infer.py:102-142]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)

</details>



This page covers advanced features and optimization techniques in VoxCPM that enable sophisticated usage patterns beyond basic text-to-speech synthesis. These features are designed for users who need fine-grained control over voice characteristics, real-time synthesis, or multi-turn conversational generation.

**Scope**: This page provides an overview of three advanced capabilities:
- LoRA Management: Dynamic loading and hot-swapping of voice adaptation models.
- Streaming Generation: Real-time chunk-based audio synthesis.
- Prompt Caching: Voice stability across multi-turn generation.

For detailed API reference, see [Core API](#9.1) and [Model API](#9.2). For basic usage patterns, see [Quick Start Guide](#2.2).

---

## LoRA Management

VoxCPM supports Low-Rank Adaptation (LoRA) for parameter-efficient fine-tuning and voice customization. The LoRA management system allows dynamic loading, unloading, and hot-swapping of LoRA checkpoints at runtime without restarting the inference pipeline. This enables efficient multi-voice synthesis where different voice styles can be switched on-demand.

### Key Capabilities

| Feature | Description | Method |
|---------|-------------|--------|
| **Load Weights** | Load LoRA weights from checkpoint | `load_lora_weights()` |
| **Unload Weights** | Reset LoRA to initial state | `reset_lora_weights()` |
| **Toggle Enable** | Enable/disable LoRA without unloading | `set_lora_enabled(bool)` |
| **Export State** | Get current LoRA parameters | `get_lora_state_dict()` |
| **Hot-Swap** | Switch between checkpoints at runtime | `load_lora_weights(path)` |

### LoRA Management Architecture

The diagram below illustrates how the high-level `VoxCPM` class orchestrates LoRA operations across the underlying `VoxCPM2Model` components.

```mermaid
graph TB
    subgraph "VoxCPM [core.py]"
        VoxCPM_init["__init__(lora_weights_path)"]
        VoxCPM_load["load_lora_weights(path)"]
    end
    
    subgraph "VoxCPM2Model [voxcpm2.py]"
        Model_load["load_lora_weights(path)"]
        Model_reset["reset_lora_weights()"]
        Model_toggle["set_lora_enabled(bool)"]
        Model_export["get_lora_state_dict()"]
        Model_iter["_iter_lora_modules()"]
    end
    
    subgraph "LoRA Modules [layers/lora.py]"
        BaseLM["base_lm LoRA layers"]
        ResLM["residual_lm LoRA layers"]
        DiT["dit LoRA layers"]
        Proj["Projection layers"]
    end
    
    subgraph "Checkpoint Storage"
        Safetensors["lora_weights.safetensors"]
        PyTorch["lora_weights.ckpt"]
    end
    
    VoxCPM_init --> Model_load
    VoxCPM_load --> Model_load
    
    Model_load --> Safetensors
    Model_load --> PyTorch
    Model_reset --> Model_iter
    Model_toggle --> Model_iter
    Model_export --> Model_iter
    
    Model_iter --> BaseLM
    Model_iter --> ResLM
    Model_iter --> DiT
    Model_iter --> Proj
```

**Sources**: [src/voxcpm/core.py:85-90](), [src/voxcpm/model/voxcpm2.py:138-153]()

### Implementation Details

The LoRA system operates at multiple levels:

1. **Module Selection**: LoRA can be selectively applied via `LoRAConfig` flags:
   - `enable_lm`: Apply to `base_lm` and `residual_lm` attention layers [src/voxcpm/model/voxcpm2.py:139-139]().
   - `enable_dit`: Apply to `VoxCPMLocDiT` attention layers [src/voxcpm/model/voxcpm2.py:140-140]().
   - `enable_proj`: Apply to projection layers such as `enc_to_lm_proj` and `lm_to_dit_proj` [src/voxcpm/model/voxcpm2.py:141-141]().

2. **Weight Format Support**: The `load_lora_weights()` method handles both SafeTensors and standard PyTorch checkpoints, utilizing `SAFETENSORS_AVAILABLE` checks [src/voxcpm/model/voxcpm2.py:33-38]().

3. **Dynamic Application**: The `apply_lora_to_named_linear_modules` function is used during model initialization to inject `LoRALinear` layers into the target modules specified in `LoRAConfig` [src/voxcpm/model/voxcpm2.py:44-44]().

For details, see [LoRA Management](#7.1).

**Sources**: [src/voxcpm/model/voxcpm2.py:138-153](), [src/voxcpm/core.py:48-59]()

---

## Streaming Generation

Streaming generation enables real-time audio synthesis where audio chunks are produced and returned incrementally. This reduces "Time to First Byte" (TTFB) and allows playback to begin before the entire utterance is generated.

### Streaming API Layers

VoxCPM provides streaming at two levels:

| Level | Method | Returns | Use Case |
|-------|--------|---------|----------|
| **High-level** | `VoxCPM.generate_streaming()` | `Generator[np.ndarray]` | End-user applications [src/voxcpm/core.py:157-158]() |
| **Low-level** | `VoxCPM2Model.generate_streaming()` | `Generator[torch.Tensor]` | Internal model pipeline [src/voxcpm/model/voxcpm2.py:23-23]() |

### Streaming Pipeline

```mermaid
graph LR
    subgraph "VoxCPM [core.py]"
        GenStream["generate_streaming()"]
        GenPrivate["_generate(streaming=True)"]
    end
    
    subgraph "VoxCPM2Model [voxcpm2.py]"
        ModelGenStream["generate_streaming()"]
        ModelInf["_inference(streaming=True)"]
    end
    
    subgraph "Generation Loop"
        BaseLM["base_lm step"]
        ResLM["residual_lm step"]
        DiT["dit sampling"]
        YieldLatent["yield latent_chunk"]
    end
    
    subgraph "Audio Decoding"
        VAEDecode["audio_vae.decode()"]
        Enhance["denoiser (optional)"]
    end
    
    GenStream --> GenPrivate
    GenPrivate --> ModelGenStream
    ModelGenStream --> ModelInf
    
    ModelInf --> BaseLM
    BaseLM --> ResLM
    ResLM --> DiT
    DiT --> YieldLatent
    YieldLatent --> VAEDecode
    VAEDecode --> Enhance
    Enhance --> GenStream
```

**Sources**: [src/voxcpm/core.py:157-190](), [src/voxcpm/model/voxcpm2.py:183-200]()

### Chunk-Based Generation

The streaming mechanism utilizes specific parameters to control latency and quality:
- **Streaming Prefix**: `streaming_prefix_len` determines the context window for chunked decoding to ensure acoustic continuity.
- **VAD Trimming**: The internal `_trim_audio_silence_vad` function can be used to clean up generated chunks by removing silence based on energy thresholds [src/voxcpm/model/voxcpm2.py:60-98]().

For details, see [Streaming Generation](#7.2).

**Sources**: [src/voxcpm/model/voxcpm2.py:60-98](), [src/voxcpm/core.py:157-190]()

---

## Prompt Caching

Prompt caching enables efficient multi-turn generation by pre-computing and reusing representations of reference audio and text. This is essential for maintaining voice stability across multiple synthesis calls and reducing redundant computation.

### Cache Structure

In VoxCPM2, the prompt cache system is tightly integrated with the `MiniCPMModel` KV-cache mechanism.
- **Base LM Cache**: Stores KV states for the text-semantic language model [src/voxcpm/model/voxcpm2.py:184-184]().
- **Residual LM Cache**: Stores KV states for the acoustic residual language model [src/voxcpm/model/voxcpm2.py:199-199]().

### Cache Lifecycle

```mermaid
graph TB
    subgraph "Cache Building"
        RefWav["reference_wav"]
        VAEEnc["audio_vae.encode()"]
        LocEnc["voxcpm_loc_enc"]
        BuildCache["build_prompt_cache()"]
    end
    
    subgraph "Inference with Cache"
        CachedKV["KV Cache (Static)"]
        NewText["target_text"]
        LMForward["base_lm.forward()"]
        Generate["generate_with_prompt_cache()"]
    end
    
    RefWav --> VAEEnc --> LocEnc --> BuildCache
    BuildCache --> CachedKV
    CachedKV --> LMForward
    NewText --> LMForward
    LMForward --> Generate
```

**Sources**: [src/voxcpm/model/voxcpm2.py:183-210](), [src/voxcpm/model/minicpm4.py:1-20]()

### Performance Benefits

Prompt caching significantly reduces the computational overhead for long-form synthesis:
1. **Zero Redundancy**: Reference audio is only encoded once via `VoxCPMLocEnc` [src/voxcpm/model/voxcpm2.py:201-208]().
2. **Instant Context**: The `base_lm` skips processing the prompt prefix and starts directly on the target text generation.
3. **Voice Consistency**: Reusing the exact hidden states of the prompt ensures the generated speech perfectly matches the reference voice's characteristics.

For details, see [Prompt Caching](#7.3).

**Sources**: [src/voxcpm/model/voxcpm2.py:182-210](), [src/voxcpm/model/minicpm4.py:1-20]()

---

# Page: LoRA Management

# LoRA Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lora_ft_webui.py](lora_ft_webui.py)
- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/modules/layers/lora.py](src/voxcpm/modules/layers/lora.py)

</details>



This page documents the LoRA (Low-Rank Adaptation) management system in VoxCPM, which enables dynamic loading, unloading, and hot-swapping of LoRA adapters at runtime. LoRA management allows switching between different voice styles or model behaviors without reloading the base model, enabling efficient multi-style inference and real-time experimentation via the LoRA WebUI.

For information about training LoRA adapters, see **LoRA Fine-tuning (6.3)**.

---

## Overview

VoxCPM's LoRA management system provides a runtime API for controlling LoRA adapters independently of the base model. The system supports:

- **Dynamic Loading**: Load LoRA weights from checkpoints without model reinitialization via `load_lora_weights` [src/voxcpm/core.py:88-89]().
- **Hot-swapping**: Switch between different LoRA adapters at inference time by updating existing model parameters [lora_ft_webui.py:201-240]().
- **Enable/Disable**: Toggle LoRA on/off without unloading weights via scaling control [src/voxcpm/modules/layers/lora.py:73-76]().
- **State Inspection**: Export and examine current LoRA parameters through `state_dict` integration [src/voxcpm/modules/layers/lora.py:11-20]().
- **Compile Compatibility**: All operations work correctly with `torch.compile` optimizations by using in-place buffer updates [src/voxcpm/modules/layers/lora.py:38-40]().

The API is exposed through both the high-level `VoxCPM` class and the underlying `VoxCPMModel` / `VoxCPM2Model` classes.

**Sources:** [src/voxcpm/core.py:14-90](), [src/voxcpm/modules/layers/lora.py:9-81]()

---

## LoRA Architecture and Data Flow

### Architecture Mapping

The following diagram bridges the natural language concept of "Voice Adaptation" to the code entities that implement it, showing how `LoRALinear` wraps standard layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VoiceStyle["Voice Style / Speaker Adaptation"]
    end

    subgraph "Code Entity Space (src/voxcpm/modules/layers/lora.py)"
        LoRALinear["LoRALinear (Class)"]
        lora_A["lora_A (nn.Parameter)"]
        lora_B["lora_B (nn.Parameter)"]
        scaling["scaling (Buffer)"]
        
        subgraph "Forward Logic"
            BaseLin["F.linear(x, weight, bias)"]
            AdapPath["F.linear(F.linear(x, lora_A), lora_B) * scaling"]
            Add["Result = Base + Adapter"]
        end
    end

    VoiceStyle -->|Implemented by| LoRALinear
    LoRALinear --> lora_A
    LoRALinear --> lora_B
    LoRALinear --> scaling
    BaseLin --> Add
    AdapPath --> Add
```

**Sources:** [src/voxcpm/modules/layers/lora.py:9-65]()

### Component Mapping

The `LoRAConfig` class defines which model components receive LoRA adapters. In VoxCPM2, this includes the Language Model (LM) and the Diffusion Transformer (DiT).

| Flag | Target Modules (Code) | Affected Class |
|------|-----------------------|----------------|
| `enable_lm` | `q_proj`, `v_proj`, `k_proj`, `o_proj` | `MiniCPMModel` |
| `enable_dit` | `q_proj`, `v_proj`, `k_proj`, `o_proj` | `VoxCPMLocDiTV2` |
| `enable_proj` | `enc_to_lm_proj`, `lm_to_dit_proj`, `res_to_dit_proj` | `VoxCPM2Model` |

**Sources:** [src/voxcpm/core.py:57-58](), [src/voxcpm/model/voxcpm.py:9-10]()

---

## Initialization and Loading

### Pattern: Initialization with Weights

When initializing `VoxCPM`, providing a `lora_weights_path` triggers the loading sequence. If no `lora_config` is provided, the system attempts to load `lora_config.json` from the weights directory to ensure rank (`r`) and `alpha` match the checkpoint [src/voxcpm/core.py:50-55]().

```python
# src/voxcpm/core.py:50-59
if lora_weights_path is not None and lora_config is None:
    cfg_path = os.path.join(lora_weights_path, "lora_config.json")
    if os.path.isdir(lora_weights_path) and os.path.isfile(cfg_path):
        with open(cfg_path, "r", encoding="utf-8") as f:
            lora_config = LoRAConfig(**json.load(f)["lora_config"])
    else:
        lora_config = LoRAConfig(enable_lm=True, enable_dit=True, enable_proj=False)
```

The `load_lora_weights` method handles the actual weight transfer after the model is instantiated with the correct architecture [src/voxcpm/core.py:86-89]().

**Sources:** [src/voxcpm/core.py:48-59](), [src/voxcpm/core.py:85-90]()

---

## LoRA WebUI (lora_ft_webui.py)

The `lora_ft_webui.py` provides a graphical interface for managing LoRA training and inference. It includes a dynamic checkpoint scanner and a hot-swapping inference engine.

### Checkpoint Management

The WebUI scans for checkpoints by looking for `lora_weights.safetensors` files recursively within the `lora/` directory [lora_ft_webui.py:165-168]().

```mermaid
graph LR
    subgraph "WebUI Logic (lora_ft_webui.py)"
        Scan["scan_lora_checkpoints()"]
        LoadCfg["load_lora_config_from_checkpoint()"]
        HotSwap["load_model() / Hot-swap"]
    end

    subgraph "Filesystem"
        Dir["lora/"]
        CKPT["lora_weights.safetensors"]
        JSON["lora_config.json"]
    end

    Scan -->|Walks| Dir
    Scan -->|Finds| CKPT
    LoadCfg -->|Reads| JSON
    HotSwap -->|Updates| current_model
```

**Sources:** [lora_ft_webui.py:149-191](), [lora_ft_webui.py:194-203]()

### Key WebUI Functions

- **`scan_lora_checkpoints(root_dir, with_info)`**: Recursively searches for valid LoRA weight files and extracts base model info from `lora_config.json` [lora_ft_webui.py:149-191]().
- **`load_model(pretrained_path, lora_path)`**: The core hot-swapping logic. It manages a global `current_model` instance, loading new LoRA weights onto the existing base model if possible to save VRAM and time [lora_ft_webui.py:201-240]().
- **`recognize_audio(audio_path)`**: Integrates `SenseVoiceSmall` (ASR) via `funasr` to automatically transcribe reference audio for cloning [lora_ft_webui.py:136-146]().

---

## State Management API

### `LoRALinear` Control

The `LoRALinear` class implements a "zero-cost" toggle mechanism. Instead of removing the LoRA matrices from the computational graph (which would break `torch.compile`), it modifies a `scaling` buffer [src/voxcpm/modules/layers/lora.py:38-40]().

- **`set_enabled(enabled: bool)`**: Updates the `scaling` buffer using `fill_()`. If disabled, scaling becomes `0.0`, effectively nullifying the LoRA path's contribution without changing the graph structure [src/voxcpm/modules/layers/lora.py:73-76]().
- **`reset_lora_parameters()`**: Re-initializes `lora_A` with Kaiming uniform and `lora_B` with zeros [src/voxcpm/modules/layers/lora.py:67-71]().

### Dynamic Loading Workflow

The WebUI demonstrates how to switch LoRAs dynamically:

1. **Scan**: Identify available checkpoints in the `lora/` folder [lora_ft_webui.py:149-160]().
2. **Select**: User chooses a checkpoint from the `gr.Dropdown` (aliased as `select_lora` in the language dict) [lora_ft_webui.py:49]().
3. **Load**: `load_model` is called. If the base model is already loaded, it calls `load_lora_weights` to overwrite the current LoRA parameters in-place [lora_ft_webui.py:201-240]().

**Sources:** [lora_ft_webui.py:149-240](), [src/voxcpm/modules/layers/lora.py:67-81]()

---

## Technical Best Practices

- **Configuration Sync**: Always ensure the `lora_config.json` is present in the checkpoint directory. The `VoxCPM` class relies on this to match the `r` (rank) and `alpha` parameters during weight loading [src/voxcpm/core.py:50-55]().
- **ASR Integration**: When using the WebUI for cloning, use the `recognize_audio` function to ensure the `ref_text` accurately matches the `ref_audio`, which is critical for the `RALM` component's stability [lora_ft_webui.py:136-146]().
- **Memory Management**: The WebUI uses a global `current_model` and `asr_model` to prevent multiple model instances from competing for GPU memory [lora_ft_webui.py:94-95]().

**Sources:** [src/voxcpm/core.py:50-55](), [lora_ft_webui.py:94-146]()

---

# Page: Streaming Generation

# Streaming Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



## Purpose and Scope

This document describes VoxCPM's streaming synthesis capability, which enables real-time, chunk-based audio generation. Streaming generation allows audio output to begin before the complete synthesis is finished, reducing perceived latency for interactive applications.

For general generation concepts and parameters, see [4.3 Generation Parameters](). For prompt caching mechanisms that optimize multi-turn generation, see [7.3 Prompt Caching](). For LoRA model management during inference, see [7.1 LoRA Management]().

---

## Overview

VoxCPM supports streaming synthesis through a generator-based API that yields audio chunks as they are produced. This enables:

- **Low Latency**: Audio playback can begin before complete synthesis finishes.
- **Memory Efficiency**: Only the current chunk and a small prefix buffer need to be stored in memory.
- **Real-Time Applications**: High throughput and low RTF (Real-Time Factor) enable interactive use cases.
- **Incremental Decoding**: Each chunk is decoded and returned immediately after generation.

The streaming API is available at two levels:
1. **High-level API** (`VoxCPM.generate_streaming`): Simplified interface with text normalization and denoising [src/voxcpm/core.py:157-158]().
2. **Low-level API** (`VoxCPMModel.generate_streaming`, `VoxCPMModel.inference_streaming`): Direct model access with fine-grained control [src/voxcpm/model/voxcpm.py:337-338](), [src/voxcpm/model/voxcpm.py:702-703]().

Sources: [src/voxcpm/core.py:157-158](), [src/voxcpm/model/voxcpm.py:337-338](), [src/voxcpm/model/voxcpm.py:567-570](), [src/voxcpm/model/voxcpm.py:702-703]()

---

## Streaming Architecture

### Data Flow Diagram

The following diagram illustrates the flow from input text to streamed audio chunks, highlighting the interaction between the high-level `VoxCPM` class and the underlying `VoxCPMModel`.

```mermaid
flowchart TB
    Input["Input Text"]
    PromptCache["Prompt Cache<br/>(Optional)"]
    
    subgraph "VoxCPM Core API"
        GenStream["generate_streaming()<br/>src/voxcpm/core.py:157"]
        Generate["_generate()<br/>streaming=True<br/>src/voxcpm/core.py:160"]
    end
    
    subgraph "VoxCPMModel / VoxCPM2Model"
        GenWithCache["_generate_with_prompt_cache()<br/>streaming=True<br/>src/voxcpm/model/voxcpm.py:574"]
        Inference["_inference()<br/>streaming=True<br/>src/voxcpm/model/voxcpm.py:706"]
    end
    
    subgraph "Generation Loop"
        BaseLM["base_lm.forward_step()<br/>Language Model"]
        ResidualLM["residual_lm.forward_step()<br/>Residual LM"]
        FSQ["fsq_layer<br/>Quantization"]
        DiT["feat_decoder<br/>LocDiT CFM"]
        Encoder["feat_encoder<br/>LocEnc"]
    end
    
    subgraph "Chunk Processing"
        PrefixBuffer["streaming_prefix_len=3<br/>Buffer last patches"]
        Rearrange["rearrange()<br/>b t p d -> b d (t p)"]
        VAEDecode["audio_vae.decode()"]
        ChunkExtract["Extract last patch_len<br/>patch_len = patch_size * chunk_size"]
    end
    
    Output["yield audio_chunk<br/>np.ndarray"]
    
    Input --> GenStream
    PromptCache --> GenStream
    GenStream --> Generate
    Generate --> GenWithCache
    GenWithCache --> Inference
    
    Inference --> BaseLM
    BaseLM --> FSQ
    FSQ --> ResidualLM
    BaseLM --> DiT
    ResidualLM --> DiT
    DiT --> Encoder
    
    Encoder --> PrefixBuffer
    PrefixBuffer --> Rearrange
    Rearrange --> VAEDecode
    VAEDecode --> ChunkExtract
    ChunkExtract --> Output
    
    Output -.->|"loop continues"| BaseLM
```

**Streaming Inference Flow**: The generation loop operates autoregressively, producing one audio patch per iteration. In streaming mode, the last 3 predicted patches are buffered (`streaming_prefix_len=3`) to provide context for smooth `AudioVAE` decoding [src/voxcpm/model/voxcpm.py:797-801](). Each iteration yields only the newest chunk (last `patch_len` samples) to minimize latency.

Sources: [src/voxcpm/core.py:160-233](), [src/voxcpm/model/voxcpm.py:775-820](), [src/voxcpm/model/voxcpm.py:451-456]()

---

### Streaming vs Non-Streaming Comparison

The core difference lies in when the `AudioVAE` decoder is invoked. In non-streaming mode, features are accumulated and decoded at once [src/voxcpm/model/voxcpm.py:449-472](). In streaming mode, the generator yields chunks incrementally [src/voxcpm/model/voxcpm.py:797-820]().

```mermaid
flowchart LR
    subgraph "Non-Streaming Mode"
        NS1["Generate all<br/>audio features"]
        NS2["Concatenate<br/>all patches"]
        NS3["Single VAE<br/>decode"]
        NS4["Return complete<br/>audio"]
        NS1 --> NS2 --> NS3 --> NS4
    end
    
    subgraph "Streaming Mode"
        S1["Generate<br/>patch 1"]
        S2["Decode & yield<br/>chunk 1"]
        S3["Generate<br/>patch 2"]
        S4["Decode & yield<br/>chunk 2"]
        S5["Generate<br/>patch N"]
        S6["Decode & yield<br/>chunk N"]
        S1 --> S2 --> S3 --> S4 --> S5 --> S6
    end
    
    NS4 -.->|"High latency<br/>Complete before output"| Output1["Complete Audio"]
    S2 -.->|"Low latency<br/>Incremental output"| Output2["Audio Stream"]
    S4 -.-> Output2
    S6 -.-> Output2
```

Sources: [src/voxcpm/model/voxcpm.py:449-472](), [src/voxcpm/model/voxcpm.py:797-820]()

---

## API Usage

### High-Level Streaming API

The `VoxCPM.generate_streaming` method is the primary entry point for users. It handles text normalization, prompt audio denoising, and chunk generation [src/voxcpm/core.py:160-233]().

```python
from voxcpm import VoxCPM
import soundfile as sf
import numpy as np

# Load model
model = VoxCPM.from_pretrained("openbmb/VoxCPM2")

# Streaming generation
chunks = []
for chunk in model.generate_streaming(
    text="Streaming generation allows for real-time interaction.",
    cfg_value=2.0,
    inference_timesteps=10
):
    # chunk is np.ndarray (float32)
    chunks.append(chunk)
    # Process or play chunk immediately...

# Combine for final file
full_audio = np.concatenate(chunks)
sf.write("output.wav", full_audio, model.tts_model.sample_rate)
```

Sources: [src/voxcpm/core.py:157-158](), [src/voxcpm/core.py:160-233]()

---

### Low-Level Streaming API

For developers needing direct access to the model tensors or hidden states, the `VoxCPMModel` (or `VoxCPM2Model`) provides direct streaming methods.

| Method | Description | Source |
| :--- | :--- | :--- |
| `generate_streaming` | Generates audio chunks directly from text and prompt inputs. | [src/voxcpm/model/voxcpm.py:337]() |
| `generate_with_prompt_cache_streaming` | Uses a pre-built `prompt_cache` for faster, multi-turn streaming. | [src/voxcpm/model/voxcpm.py:567]() |
| `inference_streaming` | Lowest level generator; yields `(audio_chunk, text_tokens, audio_features)`. | [src/voxcpm/model/voxcpm.py:702]() |

Sources: [src/voxcpm/model/voxcpm.py:337-338](), [src/voxcpm/model/voxcpm.py:567-570](), [src/voxcpm/model/voxcpm.py:702-703]()

---

## Implementation Details

### Chunk Size and Buffering

Streaming quality depends on the context provided to the `AudioVAE`. VoxCPM uses a sliding window of audio patches.

- **patch_len**: Calculated as `patch_size * chunk_size`. For VoxCPM2, `patch_size` is 4 [src/voxcpm/model/voxcpm2.py:122]() and `chunk_size` is 320, resulting in 1280 samples per patch.
- **streaming_prefix_len**: Default is 3 [src/voxcpm/model/voxcpm.py:717](). The model buffers the last 3 generated patches to decode a larger segment, but only yields the newest `patch_len` samples to the user [src/voxcpm/model/voxcpm.py:797-810](). This overlap ensures smooth transitions between chunks.

Sources: [src/voxcpm/model/voxcpm.py:797-801](), [src/voxcpm/model/voxcpm.py:717](), [src/voxcpm/model/voxcpm2.py:122]()

### Stop Detection

The model monitors for a stop condition at every step. If the `stop_head` predicts the stop token (and the minimum length `min_len` has been reached), the generator terminates [src/voxcpm/model/voxcpm.py:803-805]().

```python
# Stop Predictor in _inference
stop_flag = self.stop_head(self.stop_actn(self.stop_proj(lm_hidden))).argmax(dim=-1)[0].cpu().item()
if i > min_len and stop_flag == 1:
    break
```

Sources: [src/voxcpm/model/voxcpm.py:803-805](), [src/voxcpm/model/voxcpm.py:190-194]()

---

## Performance and Constraints

### Latency vs. Quality

Streaming involves a trade-off between the number of `inference_timesteps` and the generation speed. Fewer timesteps result in faster chunk delivery but may reduce audio fidelity.

### Unsupported Features in Streaming

- **Retry on Bad Case**: The `retry_badcase` logic is automatically disabled during streaming [src/voxcpm/model/voxcpm.py:355-357](). This is because a "bad case" (e.g., the model stopping too early or late) can only be fully assessed after the entire sequence is generated.
- **Global Normalization**: Volume normalization can only be applied to individual chunks in streaming mode, which might lead to inconsistent loudness across the whole sentence if not handled carefully.

Sources: [src/voxcpm/model/voxcpm.py:355-357](), [src/voxcpm/model/voxcpm.py:608-610]()

---

## Summary of Key Entities

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `VoxCPM.generate_streaming` | [src/voxcpm/core.py:157]() | Main entry point for streaming. |
| `VoxCPMModel._inference` | [src/voxcpm/model/voxcpm.py:706]() | Core loop implementing the `streaming` flag logic. |
| `streaming_prefix_len` | [src/voxcpm/model/voxcpm.py:717]() | Controls the context window for `AudioVAE` decoding. |
| `stop_head` | [src/voxcpm/model/voxcpm.py:193]() | Predicts when to terminate generation. |
| `AudioVAE.decode` | [src/voxcpm/modules/audiovae/model.py:284]() | Converts latent features to waveform chunks. |

Sources: [src/voxcpm/core.py:157-158](), [src/voxcpm/model/voxcpm.py:706-820](), [src/voxcpm/model/voxcpm.py:190-194]()

---

# Page: Prompt Caching

# Prompt Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



## Purpose and Scope

This document explains the prompt caching system in VoxCPM, which enables efficient multi-turn generation and voice consistency by pre-computing and reusing audio features from reference prompts. Prompt caching avoids redundant audio encoding operations when generating multiple utterances with the same voice reference, significantly improving performance in interactive and batch scenarios.

For information about LoRA hot-swapping and voice style management, see [LoRA Management](7.1). For details on real-time audio generation, see [Streaming Generation](7.2). For the core model architecture, see [VoxCPMModel and VoxCPM2Model](5.2).

---

## Overview

The prompt cache system addresses a key performance bottleneck: when generating multiple utterances with the same reference voice, the reference audio must be loaded, resampled, and encoded through the `AudioVAE` for each generation call. Prompt caching eliminates this redundancy by pre-computing and storing the encoded audio features, allowing them to be reused across multiple generations without reprocessing.

**Key Benefits:**
- **Performance**: Eliminates redundant audio encoding (VAE encode step).
- **Consistency**: Ensures identical voice characteristics across generations.
- **Multi-turn Dialogue**: Supports accumulating context for natural conversations via `merge_prompt_cache`.
- **Memory Efficiency**: Stores only processed features, not raw audio.

```mermaid
graph TB
    subgraph "Traditional Generation Flow"
        T1["Reference Audio<br/>.wav file"]
        T2["Audio Loading<br/>torchaudio.load"]
        T3["Preprocessing<br/>resample, pad"]
        T4["VAE Encode<br/>audio_vae.encode"]
        T5["Generation<br/>_inference"]
        T6["Output Audio"]
        
        T1 --> T2
        T2 --> T3
        T3 --> T4
        T4 --> T5
        T5 --> T6
    end
    
    subgraph "Cached Generation Flow"
        C1["Build Cache Once<br/>build_prompt_cache"]
        C2["Prompt Cache Dict<br/>{prompt_text, audio_feat}"]
        C3["Generation 1<br/>_generate_with_prompt_cache"]
        C4["Generation 2<br/>_generate_with_prompt_cache"]
        C5["Generation N<br/>_generate_with_prompt_cache"]
        C6["Output Audio 1"]
        C7["Output Audio 2"]
        C8["Output Audio N"]
        
        C1 --> C2
        C2 --> C3
        C2 --> C4
        C2 --> C5
        C3 --> C6
        C4 --> C7
        C5 --> C8
    end
```

**Diagram: Traditional vs Cached Generation Flow**

Sources: [src/voxcpm/model/voxcpm.py:474-523](), [src/voxcpm/model/voxcpm.py:573-697](), [src/voxcpm/core.py:160-232]()

---

## Cache Structure

A prompt cache is a Python dictionary containing two primary fields:

| Field | Type | Description |
|-------|------|-------------|
| `prompt_text` | `str` | Raw text transcript of the reference audio. |
| `audio_feat` | `torch.Tensor` | Pre-encoded audio features, shape `(T, P, D)`. |

The `audio_feat` tensor contains the VAE-encoded representation of the reference audio:
- **T**: Number of time patches (sequence length).
- **P**: Patch size (defined by `config.patch_size`, typically 2 in v1 or 4 in v2).
- **D**: AudioVAE latent dimension (defined by `config.feat_dim`, typically 64).

**Important Design Decision**: The cache stores raw text (`prompt_text`) rather than tokenized text. This ensures text tokenization is performed consistently during generation, as tokenization depends on the combined context of prompt + target text [src/voxcpm/model/voxcpm.py:620-631]().

```mermaid
graph LR
    subgraph "Prompt Cache Dictionary"
        Cache["prompt_cache"]
        Text["'prompt_text'<br/>str"]
        Feat["'audio_feat'<br/>Tensor(T, P, D)"]
        
        Cache --> Text
        Cache --> Feat
    end
    
    subgraph "Audio Features Tensor (Code Space)"
        Dim1["T: Time Patches<br/>Variable"]
        Dim2["P: patch_size<br/>voxcpm.py:126"]
        Dim3["D: feat_dim<br/>voxcpm.py:125"]
        
        Feat --> Dim1
        Feat --> Dim2
        Feat --> Dim3
    end
```

**Diagram: Prompt Cache Data Structure**

Sources: [src/voxcpm/model/voxcpm.py:125-126](), [src/voxcpm/model/voxcpm2.py:169-170](), [src/voxcpm/model/voxcpm.py:518-522]()

---

## Building a Prompt Cache

The `build_prompt_cache` method constructs a cache from reference audio and text. This operation should be performed once per reference voice.

### Method Signature

```python
# Defined in both VoxCPMModel and VoxCPM2Model
def build_prompt_cache(
    self,
    prompt_text: str,
    prompt_wav_path: str,
) -> dict
```

### Processing Pipeline

```mermaid
flowchart TD
    Input1["Input: prompt_wav_path"]
    Input2["Input: prompt_text"]
    
    Step1["Load Audio<br/>torchaudio.load"]
    Step2["Convert to Mono<br/>audio.mean(dim=0)"]
    Step3["Resample<br/>torchaudio.functional.resample"]
    Step4["Calculate Length<br/>patch_size * chunk_size"]
    Step5["Left-Pad Audio<br/>F.pad"]
    Step6["VAE Encode<br/>audio_vae.encode"]
    Step7["Reshape Features<br/>view + permute"]
    Step8["Build Cache Dict<br/>{prompt_text, audio_feat}"]
    
    Output["Return: prompt_cache"]
    
    Input1 --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Input2 --> Step8
    Step7 --> Step8
    Step8 --> Output
```

**Diagram: build_prompt_cache Processing Pipeline**

### Implementation Details

The method performs the following operations [src/voxcpm/model/voxcpm.py:474-523]():

1. **Audio Loading**: Load audio file using `torchaudio.load`.
2. **Mono Conversion**: If stereo, average channels to mono.
3. **Resampling**: Resample to model's `sample_rate` if needed (e.g., 16kHz for encoding).
4. **Padding**: Left-pad audio to align with patch boundaries. The audio length must be a multiple of `patch_size * chunk_size` [src/voxcpm/model/voxcpm.py:504-508]().
5. **VAE Encoding**: Encode audio to latent features using `self.audio_vae.encode`.
6. **Reshaping**: Reshape from `(B, D, T)` to `(T, P, D)` format to match transformer input expectations [src/voxcpm/model/voxcpm.py:515-517]().
7. **Cache Creation**: Store text and features in dictionary.

Sources: [src/voxcpm/model/voxcpm.py:474-523](), [src/voxcpm/model/voxcpm2.py:537-586]()

---

## Using a Prompt Cache for Generation

The `_generate_with_prompt_cache` method generates audio using a pre-built cache, bypassing the `audio_vae.encode` step.

### Processing Flow

```mermaid
flowchart TD
    Input1["Input: target_text"]
    Input2["Input: prompt_cache"]
    
    Check{"prompt_cache<br/>is None?"}
    
    PathA1["Use Empty Prompt<br/>audio_feat = empty tensor"]
    PathA2["text = target_text"]
    
    PathB1["Extract from Cache<br/>prompt_audio_feat = cache['audio_feat']"]
    PathB2["prompt_text = cache['prompt_text']"]
    PathB3["text = prompt_text + target_text"]
    
    Step1["Tokenize Combined Text<br/>text_tokenizer(text)"]
    Step2["Prepare Masks<br/>text_mask, audio_mask"]
    Step3["Concatenate Features<br/>audio_feat = [pad, prompt_audio_feat]"]
    Step4["Call _inference<br/>Core generation loop"]
    Step5["Decode Audio<br/>audio_vae.decode"]
    
    Output["Return: (audio, text_token, audio_feat)"]
    
    Input1 --> Check
    Input2 --> Check
    
    Check -->|Yes| PathA1
    PathA1 --> PathA2
    PathA2 --> Step1
    
    Check -->|No| PathB1
    PathB1 --> PathB2
    PathB2 --> PathB3
    PathB3 --> Step1
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Output
```

**Diagram: Cached Generation Processing Flow**

### Implementation in VoxCPMModel

The method handles text concatenation and mask preparation [src/voxcpm/model/voxcpm.py:573-697]():
- **Text Handling**: Concatenates `prompt_text` and `target_text` before tokenization [src/voxcpm/model/voxcpm.py:620]().
- **Token Masking**: Correctly masks out prompt tokens so the model only predicts the target sequence [src/voxcpm/model/voxcpm.py:643-645]().
- **Feature Concatenation**: Prepends a padding patch to the `prompt_audio_feat` to satisfy architectural requirements [src/voxcpm/model/voxcpm.py:633-639]().

In **VoxCPM2**, the method additionally handles reference audio features (`ref_audio_feat`) if provided, allowing for sophisticated multi-reference scenarios [src/voxcpm/model/voxcpm2.py:640-776]().

Sources: [src/voxcpm/model/voxcpm.py:573-697](), [src/voxcpm/model/voxcpm2.py:640-776]()

---

## Merging Cache for Multi-Turn Generation

The `merge_prompt_cache` method enables multi-turn generation by accumulating previously generated content into the prompt cache.

### Implementation

The merge operation concatenates text and audio features along the time dimension [src/voxcpm/model/voxcpm.py:526-560]():

```python
# Concatenate text
merged_prompt_text = original_cache["prompt_text"] + new_text

# Concatenate audio features along time dimension
merged_audio_feat = torch.cat([
    original_cache["audio_feat"],
    new_audio_feat
], dim=0)
```

### Use Case: Conversation Continuity

```mermaid
flowchart LR
    subgraph "Turn 1"
        T1A["Generate with<br/>initial cache"]
        T1B["Output: audio1<br/>+ audio_feat1"]
    end
    
    subgraph "Merge Logic (voxcpm.py:526)"
        M1["merge_prompt_cache"]
    end
    
    subgraph "Turn 2"
        T2A["Generate with<br/>merged cache"]
        T2B["Output: audio2"]
    end
    
    T1A --> T1B
    T1B --> M1
    M1 --> T2A
    T2A --> T2B
```

**Diagram: Multi-Turn Dialogue Flow with Cache Merging**

Sources: [src/voxcpm/model/voxcpm.py:526-560](), [src/voxcpm/model/voxcpm2.py:589-623]()

---

## Integration with Core API

The `VoxCPM` class in `core.py` provides high-level management of the prompt cache.

### Automatic Cache Management

In the high-level `generate` methods, the system:
1. Checks if a `prompt_wav_path` is provided.
2. If provided, it calls `self.tts_model.build_prompt_cache` once [src/voxcpm/core.py:199]().
3. It uses this `fixed_prompt_cache` for all subsequent synthesis chunks if the input text is split [src/voxcpm/core.py:214]().
4. It also supports optional denoising via `ZipEnhancer` before building the cache [src/voxcpm/core.py:192-197]().

### Denoising Reference Prompts

If `enable_denoiser` is set during `VoxCPM` initialization [src/voxcpm/core.py:19-20](), the reference audio is cleaned before encoding into the cache. This ensures that background noise from the prompt does not leak into the generated speech.

Sources: [src/voxcpm/core.py:15-46](), [src/voxcpm/core.py:160-232]()

---

## Relationship to KV Cache

Prompt caching is distinct from the KV (key-value) cache used in the language models.

| Cache Type | Entity in Code | Purpose | Scope |
|------------|----------------|---------|----------|
| **Prompt Cache** | `dict` in `VoxCPMModel` | Store pre-encoded audio features | Cross-generation |
| **KV Cache** | `StaticKVCache` in `MiniCPMModel` | Store attention keys/values | Intra-generation |

The KV cache [src/voxcpm/model/voxcpm.py:140]() stores intermediate attention states during autoregressive generation in `base_lm` and `residual_lm`, while the prompt cache stores the initial audio context used as a prefix to seed the generation.

Sources: [src/voxcpm/model/voxcpm.py:140](), [src/voxcpm/model/voxcpm.py:152](), [src/voxcpm/model/voxcpm2.py:184](), [src/voxcpm/model/voxcpm2.py:199]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



This page provides high-level information for developers working on or contributing to the VoxCPM codebase. It serves as a central hub for understanding the development environment, build system, and core infrastructure components.

## Project Overview

VoxCPM is a tokenizer-free TTS system built with a modern Python stack. The development workflow is centered around `pyproject.toml` for dependency management and `setuptools` for building and distribution.

### Core Technology Stack
- **Language:** Python ≥ 3.10 [pyproject.toml:23-26]()
- **Deep Learning:** PyTorch ≥ 2.5.0, Torchaudio ≥ 2.5.0 [pyproject.toml:28-29]()
- **Audio Processing:** `torchcodec`, `soundfile`, `librosa`, `funasr` [pyproject.toml:30,44-45,47]()
- **Text Normalization:** `wetext`, `inflect` [pyproject.toml:34,36]()
- **Model Distribution:** `modelscope`, `huggingface-hub` [pyproject.toml:37,39]()

## Development Infrastructure

The following diagram illustrates the relationship between the natural language development requirements and the specific code entities that implement them.

### Development Workflow Mapping
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        req_dep["Dependency Management"]
        req_build["Build & Versioning"]
        req_fmt["Code Quality"]
        req_cli["Command Line Access"]
    end

    subgraph "Code Entity Space"
        file_toml["pyproject.toml"]
        pkg_scm["setuptools_scm"]
        tool_black["tool.black"]
        entry_cli["project.scripts: voxcpm"]
        src_dir["src/voxcpm/"]
    end

    req_dep --> file_toml
    req_build --> pkg_scm
    req_build --> file_toml
    req_fmt --> tool_black
    req_cli --> entry_cli
    entry_cli --> src_dir
```
**Sources:** [pyproject.toml:1-85]()

## Sub-System Documentation

Development of VoxCPM is divided into four major areas. For detailed technical specifications, please refer to the respective child pages.

### 1. Project Structure
The codebase follows a standard `src/` layout where the package is defined under `src/voxcpm/` [pyproject.toml:75-80](). The logic is organized into functional modules such as `model/` for architecture definitions, `training/` for the optimization pipeline, and `utils/` for helper functions.
For details, see [Project Structure](#8.1).

### 2. Build and Distribution
VoxCPM uses `setuptools_scm` for dynamic versioning based on Git tags [pyproject.toml:82-83](). The build process is configured via `pyproject.toml` using the `setuptools.build_meta` backend [pyproject.toml:1-3]().
For details, see [Build and Distribution](#8.2).

### 3. Configuration Files
The system relies on YAML-based configuration located in the `conf/` directory. These files define critical hyperparameters including `pretrained_path`, `learning_rate`, and LoRA settings such as `rank` and `alpha`.
For details, see [Configuration Files](#8.3).

### 4. Training Infrastructure
The training subsystem manages the complexities of distributed training (DDP) and mixed-precision (AMP). It includes specialized components for handling variable-length audio and logging training states.
For details, see [Training Infrastructure](#8.4).

## System Integration Mapping

This diagram bridges high-level system components to their corresponding file locations and identifiers within the repository.

### Codebase Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Core API"
        "CLI Tool"
        "Package Config"
        "Dev Dependencies"
    end

    subgraph "Code Entity Space"
        "voxcpm.cli:main"["voxcpm.cli:main"]
        "src/voxcpm/"["src/voxcpm/"]
        "pyproject.toml"["pyproject.toml"]
        "project.optional-dependencies.dev"["project.optional-dependencies.dev"]
    end

    "Core API" --- "src/voxcpm/"
    "CLI Tool" --- "voxcpm.cli:main"
    "Package Config" --- "pyproject.toml"
    "Dev Dependencies" --- "project.optional-dependencies.dev"
```
**Sources:** [pyproject.toml:54-61](), [pyproject.toml:66-67](), [pyproject.toml:75-80]()

## Code Standards

Developers must adhere to the following standards:
- **Formatting:** Code must be formatted using `black` with a line length of 120 [pyproject.toml:85-86]().
- **Exclusions:** Temporary files and build artifacts like `__pycache__`, `.venv/`, and `voxcpm.egg-info` are excluded via `.gitignore` [.gitignore:2-4]().
- **Entry Points:** The main CLI tool is mapped to `voxcpm.cli:main` [pyproject.toml:67]().
- **Versioning:** Versioning is handled dynamically; do not manually hardcode version strings in `__init__.py` [pyproject.toml:7,82]().

**Sources:** [pyproject.toml:1-101](), [.gitignore:1-8]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/voxcpm/__init__.py](src/voxcpm/__init__.py)
- [src/voxcpm/modules/__init__.py](src/voxcpm/modules/__init__.py)

</details>



This document describes the organization of the VoxCPM codebase, including the package layout, module hierarchy, and key files. Understanding this structure is essential for developers working with or contributing to VoxCPM.

## Repository Overview

VoxCPM follows a standard Python package structure with a `src/` layout. The repository contains the core package, training modules, and utility components. The build system is managed via `setuptools` and `setuptools_scm` for dynamic versioning [pyproject.toml:1-7]().

### High-Level Directory Structure

```
VoxCPM/
├── src/voxcpm/           # Main Python package
│   ├── model/            # Model architectures (LM, VAE, DiT)
│   ├── modules/          # Reusable neural network components
│   ├── training/         # Training logic and data processing
│   ├── utils/            # Text normalization and audio utilities
│   ├── core.py           # High-level API (VoxCPM class)
│   └── cli.py            # Command Line Interface entry point
├── pyproject.toml        # Package metadata and dependencies
└── README.md             # Project documentation
```

**Sources:** [pyproject.toml:75-81](), [src/voxcpm/__init__.py:1-5](), [src/voxcpm/cli.py:67-67]()

The `src/` layout separates the installable package from development artifacts, ensuring that the `voxcpm` namespace is clean and manageable. Dependencies include `torch >= 2.5.0`, `transformers`, and `gradio` for the web interface [pyproject.toml:27-52]().

## Core Package Structure

The `src/voxcpm/` package contains all user-facing APIs and core functionality. The package is organized into several key modules that correspond to the system architecture stages (Text -> LM -> Diffusion -> Audio).

### Package Module Organization

**Module Organization Diagram**
```mermaid
graph TB
    subgraph "src/voxcpm/"
        Core["core.py<br/>VoxCPM class<br/>generate()"]
        Init["__init__.py<br/>Exposes VoxCPM"]
        CLI["cli.py<br/>main() entry point"]
        
        subgraph "model/"
            VoxCPMModel["voxcpm_model.py<br/>VoxCPMModel / VoxCPM2Model"]
            MiniCPM["minicpm.py<br/>MiniCPMModel backbone"]
            AudioVAE["audiovae.py<br/>AudioVAE / AudioVAEV2"]
            LocDiT["locdit.py<br/>VoxCPMLocDiT"]
            LocEnc["locenc.py<br/>VoxCPMLocEnc"]
        end
        
        subgraph "utils/"
            TextNorm["text_normalize.py<br/>TextNormalizer"]
            Enhancer["zipenhancer.py<br/>ZipEnhancer"]
        end
        
        subgraph "training/"
            Trainer["trainer.py<br/>Training loops"]
            Dataset["dataset.py<br/>Data loading"]
        end
    end
    
    Init --> Core
    CLI --> Core
    Core --> VoxCPMModel
    Core --> TextNorm
    Core --> Enhancer
    
    VoxCPMModel --> MiniCPM
    VoxCPMModel --> AudioVAE
    VoxCPMModel --> LocDiT
    VoxCPMModel --> LocEnc
```

**Sources:** [src/voxcpm/__init__.py:1-5](), [src/voxcpm/core.py:1-5](), [pyproject.toml:66-67]()

### Key Modules and Roles

| Module | Key Entities | Purpose |
|--------|--------------|---------|
| `core.py` | `VoxCPM` | The primary entry point for users. Handles model loading via `from_pretrained` and high-level generation orchestration [src/voxcpm/core.py:1-5](). |
| `cli.py` | `main` | Entry point for the `voxcpm` command-line tool defined in `pyproject.toml` [pyproject.toml:66-67](). |
| `model/voxcpm_model.py` | `VoxCPMModel`, `VoxCPM2Model` | Orchestrates the four-stage pipeline: Local Encoder, Language Model, Local Diffusion, and Audio VAE. |
| `model/minicpm.py` | `MiniCPMModel` | The language model backbone (MiniCPM-4 architecture) used for predicting semantic and acoustic tokens. |
| `model/audiovae.py` | `AudioVAE`, `AudioVAEV2` | Asymmetric VAE that compresses 16kHz/48kHz audio into latent space and decodes it back. |
| `model/locdit.py` | `VoxCPMLocDiT` | The Local Diffusion Transformer that performs Conditional Flow Matching (CFM) on audio latents. |
| `model/locenc.py` | `VoxCPMLocEnc` | Encodes reference audio features into the hidden dimension of the Language Model. |
| `utils/text_normalize.py`| `TextNormalizer` | Handles multilingual text cleaning, number expansion, and phonemization. |
| `utils/zipenhancer.py` | `ZipEnhancer` | Denoises and normalizes prompt audio before it is used for voice cloning. |

**Sources:** [src/voxcpm/core.py:1-5](), [pyproject.toml:66-67](), [src/voxcpm/modules/__init__.py:1]()

## Data Flow and Logic

The structure is designed to support a sequential data flow from raw text to high-fidelity audio.

**System Data Flow**
```mermaid
sequenceDiagram
    participant U as User (API/CLI)
    participant C as core.VoxCPM
    participant T as utils.TextNormalizer
    participant M as model.VoxCPM2Model
    participant V as model.AudioVAEV2

    U->>C: generate(text, prompt_wav)
    C->>T: normalize(text)
    T-->>C: normalized_text
    Note over C: _generate() orchestration
    C->>M: _inference(normalized_text, prompt_latents)
    Note over M: 1. LocEnc encodes prompt
    Note over M: 2. MiniCPM predicts tokens
    Note over M: 3. LocDiT generates latents
    M-->>C: generated_latents
    C->>V: decode(generated_latents)
    V-->>U: 48kHz Audio Output
```

**Sources:** [src/voxcpm/core.py:1-5](), [src/voxcpm/__init__.py:1-5]()

## Development and Build Files

The repository includes standard Python development files to manage the environment and build process.

### Configuration and Build

*   **`pyproject.toml`**: Defines project metadata, dependencies, and entry points. It specifies `voxcpm = "voxcpm.cli:main"` as a console script [pyproject.toml:5-67]().
*   **`src/voxcpm/__init__.py`**: Exposes the `VoxCPM` class for simple imports like `from voxcpm import VoxCPM` [src/voxcpm/__init__.py:1-5]().

**Build Dependencies:**
```mermaid
graph LR
    subgraph "Build Requirements"
        S["setuptools >= 64"]
        W["wheel"]
        SCM["setuptools_scm >= 8"]
    end
    
    S --> B["build-backend: setuptools.build_meta"]
    W --> B
    SCM --> B
```

**Sources:** [pyproject.toml:1-3]()

### Internal Modules

The `src/voxcpm/modules/` directory contains low-level neural network building blocks used across different model components, such as custom attention layers or normalization modules.

**Sources:** [src/voxcpm/modules/__init__.py:1]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page covers the build system configuration, dependency management, and automated distribution pipeline for VoxCPM. It explains how the project is packaged for PyPI distribution and the CI/CD processes that enable automated releases.

For information about development environment setup and project structure, see [Project Structure (8.1)](). For API usage and integration patterns, see [Python API (3.1)]().

## Build System Configuration

VoxCPM uses a modern Python packaging approach based on `setuptools` with `pyproject.toml` configuration. The build system is configured to support dynamic versioning and standardized package distribution.

### Package Structure

The project follows the `src` layout pattern with all source code located in `src/voxcpm/`.

```mermaid
graph TD
    subgraph "Package Layout"
        Root["VoxCPM Repository Root"]
        SrcDir["src/"]
        VoxcpmPkg["src/voxcpm/"]
        PyprojectToml["pyproject.toml"]
        BuildDir["build/"]
        DistDir["dist/"]
    end
    
    Root --> SrcDir
    Root --> PyprojectToml
    SrcDir --> VoxcpmPkg
    Root --> BuildDir
    Root --> DistDir
    
    subgraph "Build Process"
        SetuptoolsScm["setuptools_scm<br/>Version Detection"]
        Setuptools["setuptools<br/>Build Backend"]
        WheelBuild["Wheel Generation"]
        SdistBuild["Source Distribution"]
    end
    
    PyprojectToml --> SetuptoolsScm
    PyprojectToml --> Setuptools
    Setuptools --> WheelBuild
    Setuptools --> SdistBuild
    WheelBuild --> DistDir
    SdistBuild --> DistDir
```

**Package Structure Configuration**

The build system configuration is defined in the `[tool.setuptools]` and `[tool.setuptools_scm]` sections of the project configuration file [pyproject.toml:75-84]():
- `where = ["src"]` specifies the source directory location [pyproject.toml:76]().
- `include = ["voxcpm*"]` includes all voxcpm packages and subpackages [pyproject.toml:77]().
- `"" = "src"` maps the package root to the src directory [pyproject.toml:80]().
- `setuptools_scm` provides automated version detection from Git tags [pyproject.toml:82-84]().

Sources: [pyproject.toml:75-84]()

### Build Backend

The project uses `setuptools` as the primary build backend with `setuptools_scm` for version management:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `setuptools>=64` | Build backend and packaging | [pyproject.toml:2]() |
| `wheel` | Binary distribution format | [pyproject.toml:2]() |
| `setuptools_scm>=8` | Git-based version management | [pyproject.toml:2,82]() |

The version scheme uses `post-release` format [pyproject.toml:83](), automatically generating versions from Git tags and commit history.

Sources: [pyproject.toml:1-3,82-83]()

## Package Metadata and Dependencies

### Core Package Information

VoxCPM is distributed as a standard Python package with comprehensive metadata defined in the `[project]` section:

```mermaid
graph LR
    subgraph "Package Metadata"
        Name["voxcpm"]
        Version["Dynamic from Git"]
        Description["Tokenizer-Free TTS"]
        License["Apache-2.0"]
        Authors["OpenBMB"]
    end
    
    subgraph "Distribution Info"
        PyPIUrl["pypi.org/p/voxcpm"]
        GitHubRepo["github.com/OpenBMB/VoxCPM"]
        PythonVersions["Python 3.10-3.11"]
        DevStatus["Alpha"]
    end
    
    Name --> PyPIUrl
    License --> PyPIUrl
    Authors --> GitHubRepo
    Version --> PyPIUrl
```

**Package Classification**

The package is classified in [pyproject.toml:18-25]() as:
- Development Status: Alpha (3) [pyproject.toml:19]()
- Intended for developers and researchers [pyproject.toml:20]()
- Cross-platform compatibility (OS Independent) [pyproject.toml:21]()
- Python 3.10+ requirement [pyproject.toml:26]()

Sources: [pyproject.toml:5-26]()

### Dependency Management

VoxCPM defines a comprehensive dependency tree organized into core runtime dependencies and optional development dependencies. The project also utilizes a `uv.lock` file for reproducible dependency resolution across Python versions [uv.lock:1-9]().

#### Runtime Dependencies

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Deep Learning** | `torch>=2.5.0`, `torchaudio>=2.5.0`, `torchcodec` | Core neural network framework and audio codecs [pyproject.toml:28-30]() |
| **ML Infrastructure** | `transformers>=4.36.2`, `einops`, `safetensors` | Hugging Face integration, tensor operations [pyproject.toml:31-32,50]() |
| **Audio Processing** | `soundfile`, `librosa`, `funasr`, `matplotlib` | Audio I/O, speech recognition, and visualization [pyproject.toml:44-47]() |
| **Text Processing** | `wetext`, `inflect` | Text normalization and number handling [pyproject.toml:34,36]() |
| **Model Hub** | `huggingface-hub`, `modelscope>=1.22.0` | Model downloading and caching [pyproject.toml:37,39]() |
| **Data Handling** | `datasets>=3,<4`, `pydantic` | Dataset management and validation [pyproject.toml:38,40]() |
| **UI Components** | `gradio>=6,<7`, `spaces` | Web interface for demos [pyproject.toml:33,48]() |
| **Utilities** | `addict`, `tqdm`, `simplejson`, `sortedcontainers`, `argbind` | Configuration, progress bars, and CLI argument binding [pyproject.toml:35,41-43,49]() |

#### Optional Dependencies  

Optional extras are defined in [pyproject.toml:54-64]():
- `dev`: Testing and code quality tools including `pytest`, `black`, and `flake8` [pyproject.toml:55-61]().
- `timestamps`: Includes `stable-ts` for precise timestamping capabilities [pyproject.toml:62-64]().

Sources: [pyproject.toml:27-64](), [uv.lock:1-9]()

### CLI Entry Point

The package provides a command-line interface through the `voxcpm` script entry point:

```mermaid
graph LR
    PyPIInstall["pip install voxcpm"] --> CLIAvailable["voxcpm command available"]
    CLIAvailable --> CLIModule["voxcpm.cli:main"]
    CLIModule --> CLIFunctionality["Speech synthesis, voice cloning, batch processing"]
```

The entry point is configured in [pyproject.toml:66-67]() to map the `voxcpm` command to the `main` function in `voxcpm.cli`.

Sources: [pyproject.toml:66-67]()

## Automated Distribution Pipeline

VoxCPM uses GitHub Actions for automated building and publishing to PyPI through a trusted publisher workflow.

### CI/CD Workflow Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        GitTag["Git Tag Push<br/>refs/tags/*"]
        GitHubRelease["GitHub Release<br/>Created"]
    end
    
    subgraph "Build Job"
        CheckoutCode["actions/checkout@v4<br/>Fetch Source Code"]
        SetupPython["actions/setup-python@v5<br/>Python 3.x"]
        InstallBuild["pip install build<br/>Install Build Tools"]
        BuildPackages["python3 -m build<br/>Generate Distributions"]
        UploadArtifacts["actions/upload-artifact@v4<br/>Store Packages"]
    end
    
    subgraph "Publish Job"
        DownloadArtifacts["actions/download-artifact@v4<br/>Retrieve Packages"]
        PyPIPublish["pypa/gh-action-pypi-publish@release/v1<br/>Upload to PyPI"]
    end
    
    subgraph "PyPI Environment"
        TrustedPublisher["OIDC Trusted Publisher<br/>No API Keys Required"]
        PyPIPackage["pypi.org/p/voxcpm<br/>Public Distribution"]
    end
    
    GitHubRelease --> CheckoutCode
    GitTag --> CheckoutCode
    CheckoutCode --> SetupPython
    SetupPython --> InstallBuild  
    InstallBuild --> BuildPackages
    BuildPackages --> UploadArtifacts
    UploadArtifacts --> DownloadArtifacts
    DownloadArtifacts --> PyPIPublish
    PyPIPublish --> TrustedPublisher
    TrustedPublisher --> PyPIPackage
```

**Workflow Stages**

The automated distribution consists of two main jobs defined in `.github/workflows/publish-to-pypi.yml`:

1. **Build Job** ([.github/workflows/publish-to-pypi.yml:8-32]())
   - Sets up Python 3.x environment using `actions/setup-python@v5` [.github/workflows/publish-to-pypi.yml:17-19]().
   - Installs the `build` package [.github/workflows/publish-to-pypi.yml:21-25]().
   - Runs `python3 -m build` to create binary wheel and source tarball [.github/workflows/publish-to-pypi.yml:27]().
   - Uploads distribution packages as artifacts named `python-package-distributions` [.github/workflows/publish-to-pypi.yml:29-32]().

2. **Publish Job** ([.github/workflows/publish-to-pypi.yml:34-54]())
   - Conditional execution only on tag pushes matching `refs/tags/` [.github/workflows/publish-to-pypi.yml:37]().
   - Downloads distribution artifacts from the build job [.github/workflows/publish-to-pypi.yml:48-52]().
   - Publishes to PyPI using `pypa/gh-action-pypi-publish@release/v1` [.github/workflows/publish-to-pypi.yml:53-54]().

Sources: [.github/workflows/publish-to-pypi.yml:1-55]()

### Security and Authentication

The workflow uses OpenID Connect (OIDC) trusted publishers for secure authentication to PyPI:

| Security Feature | Implementation | Benefit |
|------------------|----------------|---------|
| **OIDC Authentication** | `id-token: write` permission | No API keys required [.github/workflows/publish-to-pypi.yml:45]() |
| **Environment Protection** | `pypi` environment | Additional safety checks and URL mapping [.github/workflows/publish-to-pypi.yml:41-43]() |
| **Conditional Publishing** | `startsWith(github.ref, 'refs/tags/')` | Prevents accidental releases from non-tag branches [.github/workflows/publish-to-pypi.yml:37]() |
| **Artifact Isolation** | Separate build/publish jobs | Clean separation of build and deployment concerns [.github/workflows/publish-to-pypi.yml:7,34]() |

Sources: [.github/workflows/publish-to-pypi.yml:34-55]()

## Development Tools Configuration

The project includes configuration for code quality and development tools within `pyproject.toml`.

### Code Formatting

The Black code formatter is configured to maintain consistent style:

| Parameter | Value | Source |
|-----------|-------|--------|
| `line-length` | 120 | [pyproject.toml:86]() |
| `target-version` | `py310` | [pyproject.toml:87]() |
| `include` | `\.pyi?$` | [pyproject.toml:88]() |
| `extend-exclude` | `.git`, `.venv`, `build`, `dist`, etc. | [pyproject.toml:89-100]() |

Sources: [pyproject.toml:85-101]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/voxcpm_v1.5/voxcpm_finetune_all.yaml](conf/voxcpm_v1.5/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v1.5/voxcpm_finetune_lora.yaml](conf/voxcpm_v1.5/voxcpm_finetune_lora.yaml)
- [conf/voxcpm_v1/voxcpm_finetune_all.yaml](conf/voxcpm_v1/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v1/voxcpm_finetune_lora.yaml](conf/voxcpm_v1/voxcpm_finetune_lora.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_all.yaml](conf/voxcpm_v2/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_lora.yaml](conf/voxcpm_v2/voxcpm_finetune_lora.yaml)
- [examples/train_data_example.jsonl](examples/train_data_example.jsonl)
- [src/voxcpm/modules/locdit/unified_cfm.py](src/voxcpm/modules/locdit/unified_cfm.py)

</details>



This document describes the YAML configuration file format used for training and fine-tuning VoxCPM models. These configuration files control all aspects of the training process, including data loading, optimization parameters, checkpoint management, and version-specific architectural settings for VoxCPM v1, v1.5, and v2.

For information about the actual fine-tuning process and workflows, see [Fine-tuning](#6). For data preparation requirements, see [Data Preparation](#6.1).

## Overview

VoxCPM uses YAML configuration files to specify training parameters. Configuration files are organized by model version within the `conf/` directory. The training scripts consume these files to initialize the model architecture, data pipelines, and optimization loops.

### Configuration Locations
- **VoxCPM v2 (2B, 48kHz):** `conf/voxcpm_v2/` [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:1-24]()]
- **VoxCPM v1.5 (0.5B, 44.1kHz):** `conf/voxcpm_v1.5/` [[conf/voxcpm_v1.5/voxcpm_finetune_all.yaml:1-22]()]
- **VoxCPM v1 (0.5B, 16kHz):** `conf/voxcpm_v1/` [[conf/voxcpm_v1/voxcpm_finetune_all.yaml:1-22]()]

Two primary configuration types exist for each version:
- **Full Fine-tuning** (`voxcpm_finetune_all.yaml`): Updates all model parameters.
- **LoRA Fine-tuning** (`voxcpm_finetune_lora.yaml`): Updates only low-rank adapter parameters.

## Configuration Flow Architecture

The following diagram illustrates how configuration files are consumed by the training system and mapped to specific code components.

### System Configuration Logic
```mermaid
graph TB
    ConfigFile["voxcpm_finetune_*.yaml<br/>YAML Configuration"]
    
    subgraph "Parsing Logic"
        YAMLLoad["yaml.safe_load()<br/>Parse Configuration"]
        ConfigDict["config: dict<br/>Parameters"]
    end
    
    subgraph "Model Initialization"
        ModelInit["VoxCPMModel.from_pretrained()<br/>pretrained_path"]
        LoRASetup["LoRAConfig<br/>lora.* settings"]
        V2Check["VoxCPM2Model<br/>if sample_rate=48000"]
    end
    
    subgraph "Data Pipeline"
        ManifestLoad["VoxCPMDataset<br/>train_manifest"]
        TokenFilter["max_batch_tokens<br/>Length Filtering"]
        SRSetting["sample_rate<br/>16k / 44.1k / 48k"]
    end
    
    subgraph "Optimization"
        AdamW["AdamW Optimizer<br/>learning_rate, weight_decay"]
        LossCalc["Loss Lambdas<br/>loss/diff, loss/stop"]
    end
    
    ConfigFile --> YAMLLoad
    YAMLLoad --> ConfigDict
    
    ConfigDict --> ModelInit
    ConfigDict --> LoRASetup
    ConfigDict --> V2Check
    
    ConfigDict --> ManifestLoad
    ConfigDict --> TokenFilter
    ConfigDict --> SRSetting
    
    ConfigDict --> AdamW
    ConfigDict --> LossCalc
```
Sources: [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:1-32]()] [[conf/voxcpm_v1.5/voxcpm_finetune_lora.yaml:1-31]()]

## Version-Specific Configurations

The configuration parameters vary primarily by `sample_rate`, `batch_size`, and `learning_rate` across different model generations. VoxCPM v2 requires a significantly lower batch size per GPU due to its 2B parameter size, compensated by higher gradient accumulation.

### Version Comparison Table

| Parameter | VoxCPM v1 | VoxCPM v1.5 | VoxCPM v2 |
|-----------|-----------|-------------|-----------|
| `sample_rate` | 16000 | 44100 | 16000 (Enc) / 48000 (Dec) |
| `batch_size` | 16 | 16 | 2 |
| `grad_accum_steps` | 1 | 1 | 8 |
| `learning_rate` (LoRA) | 0.0001 | 0.0001 | 0.0001 |
| `learning_rate` (SFT) | 0.00001 | 0.00001 | 0.00001 |
| `max_batch_tokens` | 8192 | 8192 | 8192 |

Sources: [[conf/voxcpm_v1/voxcpm_finetune_lora.yaml:4-16]()] [[conf/voxcpm_v1.5/voxcpm_finetune_lora.yaml:4-16]()] [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:4-17]()]

## Configuration Parameters Reference

### Core Training Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| `pretrained_path` | string | Local path or HF ID for the base model. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:1]()] |
| `train_manifest` | string | Path to training JSONL. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:2]()] |
| `sample_rate` | int | AudioVAE encoder input rate; must match model config. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:4]()] |
| `out_sample_rate` | int | AudioVAE decoder output rate; used for logging. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:5]()] |
| `batch_size` | int | Samples per GPU. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:6]()] |
| `grad_accum_steps` | int | Steps to accumulate gradients before update. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:7]()] |
| `max_batch_tokens` | int | Max total tokens in a batch to prevent OOM. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:17]()] |

### Optimization and Intervals
| Parameter | Type | Description |
|-----------|------|-------------|
| `learning_rate` | float | Base LR (e.g., 1e-4 for LoRA, 1e-5 for SFT). [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:13]()] |
| `warmup_steps` | int | Linear warmup step count. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:15]()] |
| `log_interval` | int | Frequency of console/tensorboard logs. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:10]()] |
| `save_interval` | int | Frequency of checkpoint saving. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:12]()] |
| `lambdas` | dict | Loss weights for `loss/diff` and `loss/stop`. [[conf/voxcpm_v2/voxcpm_finetune_all.yaml:21-23]()] |

## LoRA Configuration Settings

The `lora:` block defines the adapter architecture and which modules are targeted for adaptation.

### LoRA Implementation Mapping
```mermaid
graph LR
    subgraph "YAML Config [conf/voxcpm_v2/voxcpm_finetune_lora.yaml]"
        LR["lora.r"]
        LA["lora.alpha"]
        ELM["lora.enable_lm"]
        EDIT["lora.enable_dit"]
        EPROJ["lora.enable_proj"]
    end
    
    subgraph "Code Entity Space"
        LConfig["LoRAConfig class"]
        BaseLM["base_lm: MiniCPMModel"]
        ResLM["residual_lm: MiniCPMModel"]
        DiT["estimator: VoxCPMLocDiT"]
        Proj["audio_proj: Linear"]
    end
    
    LR --> LConfig
    LA --> LConfig
    ELM -- "targets" --> BaseLM
    ELM -- "targets" --> ResLM
    EDIT -- "targets" --> DiT
    EPROJ -- "targets" --> Proj
```
Sources: [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:26-32]()] [[src/voxcpm/modules/locdit/unified_cfm.py:23-45]()]

### LoRA Parameters
- **`r`**: Rank of the update matrices (e.g., 32 for v2, 8 for v1). [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:30]()]
- **`alpha`**: LoRA scaling factor. [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:31]()]
- **`enable_lm`**: If true, applies LoRA to the MiniCPM backbone. [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:27]()]
- **`enable_dit`**: If true, applies LoRA to the Diffusion Transformer (`estimator`). [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:28]()]
- **`enable_proj`**: If true, applies LoRA to the linear projection layers. [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:29]()]

## Data Manifest Format

The `train_manifest` path points to a JSONL file. Each line represents one training sample.

### Example Manifest Structure
```json
{"audio": "path/to/audio.wav", "text": "Transcript of the audio."}
{"audio": "data/sample2.wav", "text": "Another transcript.", "duration": 5.2}
```
- **`audio`**: Path to the WAV file. [[examples/train_data_example.jsonl:1-3]()]
- **`text`**: Corresponding transcription. [[examples/train_data_example.jsonl:1-3]()]
- **`duration`** (Optional): Audio length in seconds. If provided, used to speed up `max_batch_tokens` filtering by skipping audio header loading. [[examples/train_data_example.jsonl:4-5]()]
- **`dataset_id`** (Optional): Integer ID for multi-dataset training. [[examples/train_data_example.jsonl:6]()]

## Distribution Options

LoRA configurations include optional distribution settings for model sharing and Hugging Face integration.

- **`distribute`**: Boolean flag. If `false` (default), `pretrained_path` is saved as the `base_model` in `lora_config.json`. [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:35-38]()]
- **`hf_model_id`**: The Hugging Face ID (e.g., `"openbmb/VoxCPM2"`) to be recorded if `distribute` is `true`. [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:37]()]

Sources: [[conf/voxcpm_v2/voxcpm_finetune_lora.yaml:34-38]()] [[conf/voxcpm_v1.5/voxcpm_finetune_lora.yaml:32-36]()]

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train_voxcpm_finetune.py](scripts/train_voxcpm_finetune.py)
- [src/voxcpm/training/__init__.py](src/voxcpm/training/__init__.py)
- [src/voxcpm/training/accelerator.py](src/voxcpm/training/accelerator.py)
- [src/voxcpm/training/config.py](src/voxcpm/training/config.py)
- [src/voxcpm/training/packers.py](src/voxcpm/training/packers.py)
- [src/voxcpm/training/state.py](src/voxcpm/training/state.py)
- [src/voxcpm/training/tracker.py](src/voxcpm/training/tracker.py)

</details>



The VoxCPM training infrastructure is a high-performance subsystem designed to handle multimodal data (text and 48kHz audio) across distributed environments. It provides a robust framework for Distributed Data Parallel (DDP) training, Automatic Mixed Precision (AMP), and complex sequence packing for Transformer-based models.

## Training Orchestration and Accelerator

The `Accelerator` class serves as the central hub for hardware abstraction. It manages the distributed process group initialization, device placement, and mixed-precision scaling.

### Distributed Training (DDP)
When launched via `torchrun`, the `Accelerator` detects the `WORLD_SIZE` and initializes the process group using the NCCL backend [[src/voxcpm/training/accelerator.py:24-27]](). It provides a `prepare_model` method that:
1. Moves the model to the correct local GPU [[src/voxcpm/training/accelerator.py:87]]().
2. Converts standard Batch Normalization to `SyncBatchNorm` [[src/voxcpm/training/accelerator.py:89]]().
3. Wraps the model in `DistributedDataParallel` [[src/voxcpm/training/accelerator.py:90]]().

### Automatic Mixed Precision (AMP)
The system utilizes `torch.amp` for memory efficiency and speed. The `Accelerator` maintains a `GradScaler` [[src/voxcpm/training/accelerator.py:49]]() and provides a context manager for `autocast` [[src/voxcpm/training/accelerator.py:117-118]]().

### Gradient Accumulation Support
To support large effective batch sizes on limited hardware, the `Accelerator` includes a `no_sync` context manager [[src/voxcpm/training/accelerator.py:95-104]](). This prevents redundant gradient synchronizations across GPUs during intermediate micro-batch steps in an accumulation cycle.

**Sources:** [[src/voxcpm/training/accelerator.py:15-164]]()

---

## Data Pipeline and Packing

VoxCPM uses a specialized data pipeline to convert raw audio and text into a "packed" format where audio features are interleaved with text tokens.

### Data Flow: Raw to Packed
The pipeline follows this sequence:
1. **Loading**: `load_audio_text_datasets` loads JSONL manifests and casts columns to HuggingFace `Audio` types [[scripts/train_voxcpm_finetune.py:111-115]]().
2. **Filtering**: `compute_sample_lengths` estimates the final sequence length (text tokens + VAE frames / patch size) to filter out samples exceeding `max_batch_tokens` [[scripts/train_voxcpm_finetune.py:138-156]]().
3. **Collation**: The dataloader uses `build_dataloader` to handle distributed sampling and batching [[scripts/train_voxcpm_finetune.py:158-175]]().
4. **Processing**: The `BatchProcessor` takes the collated batch and passes it to the `AudioFeatureProcessingPacker` [[scripts/train_voxcpm_finetune.py:177-182]]().

### AudioFeatureProcessingPacker
This component is responsible for the multimodal transformation. It uses a pre-trained `AudioVAE` to encode raw waveforms into latent features via `encode_audio` [[src/voxcpm/training/packers.py:51-68]](). It handles special tokens for audio boundaries (IDs 101-104) and text EOS (ID 2) [[src/voxcpm/training/packers.py:15-19]]().

**Entity Mapping: Data Processing**
| Code Entity | Role |
| :--- | :--- |
| `HFVoxCPMDataset` | Wrapper for datasets returning PyTorch tensors [[src/voxcpm/training/data.py:13]](). |
| `AudioFeatureProcessingPacker` | Logic for interleaving text and audio latent features [[src/voxcpm/training/packers.py:8]](). |
| `BatchProcessor` | High-level orchestrator that moves data to device and triggers packing [[src/voxcpm/training/data.py:15]](). |

**Data Packing Diagram**
```mermaid
graph TD
    A["Raw Data (JSONL)"] --> B["load_audio_text_datasets"]
    B --> C["build_dataloader (Padding)"]
    C --> D["BatchProcessor"]
    D --> E["AudioVAE.encode (via encode_audio)"]
    E --> F["AudioFeatureProcessingPacker"]
    F --> G["Packed Representation"]
    G --> H["Model Forward Pass"]

    subgraph "Packed Representation [B, T, D]"
        G1["Text Tokens"]
        G2["Audio Latents (Patched)"]
        G3["Task/Dataset IDs"]
    end
```
**Sources:** [[scripts/train_voxcpm_finetune.py:111-182]](), [[src/voxcpm/training/packers.py:1-168]]()

---

## Training State and Tracking

The training loop's state is encapsulated to allow for clean checkpointing and resumption.

### TrainingState Container
The `TrainingState` dataclass holds references to all vital components of the training session [[src/voxcpm/training/state.py:7-21]]():
* `generator`: The model (VoxCPM/VoxCPM2).
* `optimizer` & `scheduler`: Optimization state.
* `train_loader` & `val_loader`: Data iteration state.
* `tracker`: Metrics and step progress.
* `batch_processor`: The packer configuration.

### TrainingTracker
The `TrainingTracker` handles rank-aware logging and visualization. It ensures that only the master process (`rank == 0`) performs I/O operations [[src/voxcpm/training/tracker.py:39-44]]().
* **TensorBoard**: Integrates via a `SummaryWriter` to log scalars like loss and learning rate [[src/voxcpm/training/tracker.py:56-59]]().
* **Log Interval**: Automatically calculates and prints the time elapsed between log steps [[src/voxcpm/training/tracker.py:47-55]]().
* **State Persistence**: Implements `state_dict` and `load_state_dict` to preserve the global step count across restarts [[src/voxcpm/training/tracker.py:67-71]]().

**Sources:** [[src/voxcpm/training/state.py:1-21]](), [[src/voxcpm/training/tracker.py:10-79]]()

---

## Configuration Management

VoxCPM uses `argbind` to unify YAML-based configuration with Command Line Interface (CLI) arguments.

### parse_args_with_config
This utility function allows developers to provide a base configuration file (e.g., `voxcpm_finetune_lora.yaml`) while overriding specific parameters via the command line [[src/voxcpm/training/config.py:21-38]]().

**System Configuration Diagram**
```mermaid
graph LR
    YAML["YAML Config File"] -- "load_yaml_config" --> Merger["argbind Merger"]
    CLI["CLI Arguments"] -- "argbind.parse_args" --> Merger
    Merger --> FinalArgs["Final Scoped Arguments"]
    FinalArgs --> Init["scripts/train_voxcpm_finetune.py:train"]
```
**Sources:** [[src/voxcpm/training/config.py:9-39]](), [[scripts/train_voxcpm_finetune.py:45-72]]()

---

## Checkpointing and Signal Handling

The training infrastructure supports robust checkpointing and pre-emption handling:
1. **Signal Handling**: The training script imports `signal` to handle termination gracefully [[scripts/train_voxcpm_finetune.py:17]]().
2. **Barrier Synchronization**: `Accelerator.barrier()` ensures all processes are aligned before directory creation or saving [[scripts/train_voxcpm_finetune.py:88]]().
3. **Model Unwrapping**: `Accelerator.unwrap()` extracts the base model from the `DistributedDataParallel` wrapper to ensure the saved `state_dict` is compatible with standard inference [[scripts/train_voxcpm_finetune.py:191]]().
4. **SafeTensors**: Supports saving in `.safetensors` format if the library is available, otherwise falling back to standard PyTorch format [[scripts/train_voxcpm_finetune.py:22-28]]().

**Sources:** [[scripts/train_voxcpm_finetune.py:17-191]](), [[src/voxcpm/training/accelerator.py:70-163]]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



This section provides complete API documentation for all public classes, methods, and utilities in VoxCPM. The API is organized into three layers:

1.  **Core API** ([Core API](#9.1)) - High-level `VoxCPM` class for speech synthesis and voice cloning.
2.  **Model API** ([Model API](#9.2)) - Lower-level `VoxCPMModel` and `VoxCPM2Model` classes and configuration objects for fine-tuning and advanced usage.
3.  **Utility APIs** ([Utility APIs](#9.3)) - Supporting utilities for text normalization and audio enhancement.

For usage examples and quick start code, see [Quick Start Guide](#2.2). For architectural details about how these APIs interact with internal components, see [Architecture](#5).

---

## API Organization

The VoxCPM package exposes APIs at different abstraction levels to support various use cases:

**User-Facing APIs**: The `VoxCPM` class provides the primary interface for speech synthesis, voice cloning, and streaming generation. It handles model selection (v1 vs v2) based on the `architecture` field in `config.json`. [src/voxcpm/core.py:14-83]()

**Model-Level APIs**: The `VoxCPMModel` and `VoxCPM2Model` classes provide direct access to the TTS model for fine-tuning, prompt caching, and custom inference pipelines. These classes manage the Text-Semantic LM (`base_lm`), Residual Acoustic LM (`residual_lm`), and Local DiT (`feat_decoder`) components. [src/voxcpm/model/voxcpm.py:113-195](), [src/voxcpm/model/voxcpm2.py:157-245]()

**Configuration APIs**: `VoxCPMConfig`, `LoRAConfig`, and other configuration classes define model architecture and fine-tuning parameters using Pydantic for validation. [src/voxcpm/model/voxcpm.py:58-109](), [src/voxcpm/model/voxcpm2.py:101-154]()

**Utility APIs**: `TextNormalizer` and `ZipEnhancer` provide preprocessing capabilities for text and audio inputs. [src/voxcpm/core.py:91-98]()

---

## Class Hierarchy

```mermaid
graph TB
    subgraph "Core API Layer"
        VoxCPM["VoxCPM<br/>src/voxcpm/core.py"]
    end
    
    subgraph "Model API Layer"
        VoxCPMModel["VoxCPMModel (v1/v1.5)<br/>src/voxcpm/model/voxcpm.py"]
        VoxCPM2Model["VoxCPM2Model (v2)<br/>src/voxcpm/model/voxcpm2.py"]
        VoxCPMConfig["VoxCPMConfig<br/>Pydantic model"]
        LoRAConfig["LoRAConfig<br/>Pydantic model"]
    end
    
    subgraph "Component Layer"
        MiniCPMModel["MiniCPMModel<br/>Language Model<br/>src/voxcpm/modules/minicpm4/model.py"]
        AudioVAE["AudioVAE / AudioVAEV2<br/>Audio Codec<br/>src/voxcpm/modules/audiovae"]
        UnifiedCFM["UnifiedCFM<br/>Diffusion Model<br/>src/voxcpm/modules/locdit"]
        VoxCPMLocEnc["VoxCPMLocEnc<br/>Feature Encoder<br/>src/voxcpm/modules/locenc"]
    end
    
    subgraph "Utility Layer"
        TextNormalizer["TextNormalizer<br/>Text Processing<br/>src/voxcpm/utils/text_normalize.py"]
        ZipEnhancer["ZipEnhancer<br/>Audio Denoising<br/>src/voxcpm/zipenhancer"]
    end
    
    VoxCPM -->|"initializes"| VoxCPMModel
    VoxCPM -->|"initializes"| VoxCPM2Model
    VoxCPM -->|"optionally uses"| TextNormalizer
    VoxCPM -->|"optionally uses"| ZipEnhancer
    
    VoxCPMModel -->|"configured by"| VoxCPMConfig
    VoxCPM2Model -->|"configured by"| VoxCPMConfig
    VoxCPMModel -->|"configured by"| LoRAConfig
    
    VoxCPMModel -->|"contains"| MiniCPMModel
    VoxCPMModel -->|"contains"| AudioVAE
    VoxCPMModel -->|"contains"| UnifiedCFM
    VoxCPMModel -->|"contains"| VoxCPMLocEnc
```

**Sources:** [src/voxcpm/core.py:14-83](), [src/voxcpm/model/voxcpm.py:113-195](), [src/voxcpm/model/voxcpm2.py:157-245]()

---

## API Method Flow

```mermaid
flowchart TD
    subgraph "Initialization"
        from_pretrained["VoxCPM.from_pretrained()"]
        init["VoxCPM.__init__()"]
        from_local_v1["VoxCPMModel.from_local()"]
        from_local_v2["VoxCPM2Model.from_local()"]
    end
    
    subgraph "Inference Methods"
        generate["VoxCPM.generate()"]
        generate_streaming["VoxCPM.generate_streaming()"]
        _generate["VoxCPM._generate()"]
        
        model_generate["VoxCPMModel.generate()"]
        _inference["VoxCPMModel._inference()"]
    end
    
    subgraph "Prompt Caching"
        build_prompt_cache["VoxCPMModel.build_prompt_cache()"]
        generate_with_cache["VoxCPMModel._generate_with_prompt_cache()"]
    end
    
    subgraph "LoRA Management"
        load_lora_init["VoxCPM (constructor)"]
        load_lora_weights["VoxCPMModel.load_lora_weights()"]
    end
    
    from_pretrained --> init
    init --> from_local_v1
    init --> from_local_v2
    
    generate --> _generate
    generate_streaming --> _generate
    _generate --> model_generate
    
    model_generate --> _inference
    _generate --> generate_with_cache
    generate_with_cache --> _inference
    
    init --> load_lora_init
    load_lora_init --> load_lora_weights
```

**Sources:** [src/voxcpm/core.py:14-150](), [src/voxcpm/model/voxcpm.py:334-954]()

---

## Public API Summary

| Class | Module | Purpose | Documentation |
|-------|--------|---------|---------------|
| `VoxCPM` | `src/voxcpm/core.py` | High-level TTS interface for synthesis and voice cloning | [Core API](#9.1) |
| `VoxCPMModel` | `src/voxcpm/model/voxcpm.py` | Core TTS model (v1/v1.5) with training and inference | [Model API](#9.2) |
| `VoxCPM2Model` | `src/voxcpm/model/voxcpm2.py` | Enhanced 2B parameter model (v2) supporting Voice Design | [Model API](#9.2) |
| `VoxCPMConfig` | `src/voxcpm/model/voxcpm.py` | Model architecture configuration (Pydantic) | [Model API](#9.2) |
| `LoRAConfig` | `src/voxcpm/model/voxcpm.py` | LoRA fine-tuning configuration (Pydantic) | [Model API](#9.2) |
| `TextNormalizer` | `src/voxcpm/utils/text_normalize.py` | Text preprocessing and normalization | [Utility APIs](#9.3) |
| `ZipEnhancer` | `src/voxcpm/zipenhancer.py` | Audio denoising and enhancement | [Utility APIs](#9.3) |

**Sources:** [src/voxcpm/core.py:14-120](), [src/voxcpm/model/voxcpm.py:58-113]()

---

## Core API Methods

The `VoxCPM` class provides the following public methods:

### Initialization Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(voxcpm_model_path, zipenhancer_model_path, enable_denoiser, optimize, ...)` | Initialize from local model files. Detects architecture from `config.json`. [src/voxcpm/core.py:14-87]() |
| `from_pretrained` | `(hf_model_id, load_denoiser, zipenhancer_model_id, cache_dir, ...)` | Load from Hugging Face Hub snapshot. [src/voxcpm/core.py:107-150]() |

### Generation Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `generate` | `(target_text, prompt_wav_path, prompt_text, reference_wav_path, ...)` | `np.ndarray` | Synthesize complete audio. Supports `reference_wav_path` for VoxCPM2 voice cloning. [src/voxcpm/core.py:154-180]() |
| `generate_streaming` | `(target_text, ...)` | `Generator` | Yield audio chunks in real-time. [src/voxcpm/core.py:182-208]() |

**Sources:** [src/voxcpm/core.py:14-208]()

---

## Model API Methods

The `VoxCPMModel` and `VoxCPM2Model` classes provide the following public methods:

### Initialization and Loading

| Method | Signature | Description |
|--------|-----------|-------------|
| `from_local` | `(path, optimize, training, lora_config, device)` | Factory method to load model from a directory. [src/voxcpm/model/voxcpm.py:824-886]() |
| `load_lora_weights` | `(lora_path, device)` | Load LoRA weights from a checkpoint file or directory. [src/voxcpm/model/voxcpm.py:888-937]() |

### Inference and Caching

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `generate` | `(target_text, prompt_text, prompt_wav_path, ...)` | `torch.Tensor` | High-level generation on the model object. [src/voxcpm/model/voxcpm.py:334-454]() |
| `build_prompt_cache` | `(prompt_text, prompt_wav_path)` | `dict` | Pre-processes prompt audio/text for reuse. [src/voxcpm/model/voxcpm.py:475-524]() |
| `_inference` | `(text, text_mask, feat, feat_mask, ...)` | `Tuple` | Low-level internal inference call. [src/voxcpm/model/voxcpm.py:706-822]() |

**Sources:** [src/voxcpm/model/voxcpm.py:334-954]()

---

## Configuration Classes

```mermaid
classDiagram
    class VoxCPMConfig {
        +MiniCPM4Config lm_config
        +int patch_size
        +int feat_dim
        +int residual_lm_num_layers
        +int scalar_quantization_latent_dim
        +int scalar_quantization_scale
        +VoxCPMEncoderConfig encoder_config
        +VoxCPMDitConfig dit_config
        +AudioVAEConfig audio_vae_config
        +int max_length
        +str device
        +str dtype
        +bool dit_mean_mode
    }
    
    class LoRAConfig {
        +bool enable_lm
        +bool enable_dit
        +bool enable_proj
        +int r
        +int alpha
        +float dropout
        +list target_modules_lm
        +list target_modules_dit
        +list target_proj_modules
    }
```

**Sources:** [src/voxcpm/model/voxcpm.py:58-109]()

---

## Return Type Reference

### Generation Return Types

**`VoxCPM.generate()`** returns `np.ndarray`:
- Shape: `(num_samples,)` - 1D audio waveform.
- Dtype: `float32`.
- Sample rate: 48kHz (VoxCPM2) or 16kHz/44.1kHz (depending on VAE version). [src/voxcpm/core.py:154-180]()

**`VoxCPM.generate_streaming()`** yields `np.ndarray`:
- Each chunk: `(chunk_samples,)` - 1D audio segment. [src/voxcpm/core.py:182-208]()

### LoRA Return Types

**`load_lora_weights()`** returns `tuple`:
- `(loaded_keys, skipped_keys)` - lists of parameter names (strings) successfully loaded or skipped. [src/voxcpm/model/voxcpm.py:888-937]()

**Sources:** [src/voxcpm/core.py:154-208](), [src/voxcpm/model/voxcpm.py:888-937]()

---

## Configuration Parameter Reference

### VoxCPM Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `voxcpm_model_path` | `str` | Required | Local path to model directory. |
| `enable_denoiser` | `bool` | `True` | Initialize `ZipEnhancer` pipeline. [src/voxcpm/core.py:19]() |
| `optimize` | `bool` | `True` | Apply `torch.compile` optimizations. [src/voxcpm/core.py:20]() |

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target_text` | `str` | Required | Target text to synthesize. |
| `prompt_wav_path` | `str` | `None` | Audio for Controllable Cloning. |
| `reference_wav_path` | `str` | `None` | Audio for Ultimate Cloning (VoxCPM2 specific). [src/voxcpm/core.py:165]() |
| `cfg_value` | `float` | `2.0` | Classifier-free guidance scale. [src/voxcpm/core.py:166]() |
| `inference_timesteps` | `int` | `10` | Diffusion sampling steps. [src/voxcpm/core.py:167]() |

**Sources:** [src/voxcpm/core.py:14-208]()

---

For detailed documentation of each API layer, see:
- [Core API](#9.1) — Complete `VoxCPM` class reference.
- [Model API](#9.2) — Complete `VoxCPMModel` and `VoxCPM2Model` class reference.
- [Utility APIs](#9.3) — Text and audio preprocessing utilities.

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/__init__.py](src/voxcpm/__init__.py)
- [src/voxcpm/core.py](src/voxcpm/core.py)

</details>



This page documents the `VoxCPM` class, which is the primary user-facing API for speech synthesis. It provides a high-level interface for text-to-speech generation, zero-shot voice cloning, voice design, and LoRA-based model customization.

For internal model architecture details, see [9.2 Model API](). For text processing utilities, see [9.3 Utility APIs](). For usage examples and integration patterns, see [3.1 Python API]().

---

## Overview

The `VoxCPM` class orchestrates the complete TTS pipeline by wrapping three core components:
- **VoxCPMModel / VoxCPM2Model**: The underlying neural TTS model (determined by configuration).
- **ZipEnhancer**: Optional acoustic noise suppression for reference audio.
- **TextNormalizer**: Optional text preprocessing and normalization.

**Class Definition**: The `VoxCPM` class is defined at [src/voxcpm/core.py:14-280]().

### Architecture Diagram

```mermaid
graph TB
    subgraph "Core API Layer [core.py]"
        VoxCPM["VoxCPM<br/>[src/voxcpm/core.py:14]"]
    end
    
    subgraph "Model Layer"
        VoxCPM2Model["VoxCPM2Model<br/>[src/voxcpm/model/voxcpm2.py]"]
        VoxCPMModel["VoxCPMModel<br/>[src/voxcpm/model/voxcpm.py]"]
        LoRAConfig["LoRAConfig<br/>[src/voxcpm/model/voxcpm.py]"]
    end
    
    subgraph "Utility Layer"
        ZipEnhancer["ZipEnhancer<br/>[src/voxcpm/zipenhancer.py]"]
        TextNormalizer["TextNormalizer<br/>[src/voxcpm/utils/text_normalize.py]"]
    end
    
    subgraph "External Services"
        HFHub["Hugging Face Hub<br/>snapshot_download"]
        ModelScope["ModelScope<br/>Denoiser Models"]
    end
    
    VoxCPM -->|"tts_model (arch: voxcpm2)"| VoxCPM2Model
    VoxCPM -->|"tts_model (arch: voxcpm)"| VoxCPMModel
    VoxCPM -->|"denoiser (optional)"| ZipEnhancer
    VoxCPM -->|"text_normalizer (optional)"| TextNormalizer
    VoxCPM -->|"lora_config"| LoRAConfig
    
    VoxCPM -.->|"from_pretrained"| HFHub
    ZipEnhancer -.->|"model download"| ModelScope
    
    VoxCPM2Model -->|"load_lora_weights"| LoRAConfig
    VoxCPMModel -->|"load_lora_weights"| LoRAConfig
```

**Sources**: [src/voxcpm/core.py:1-280](), [src/voxcpm/model/voxcpm.py:9-10](), [src/voxcpm/model/voxcpm2.py:10]()

---

## Initialization

### Constructor

The `VoxCPM` class can be instantiated directly using the `__init__` constructor or via the `from_pretrained` class method. It automatically detects the model version (v1 vs v2) from the `config.json` file [src/voxcpm/core.py:61-66]().

**Method Signature**: [src/voxcpm/core.py:15-42]()

```python
def __init__(
    self,
    voxcpm_model_path: str,
    zipenhancer_model_path: str | None = "iic/speech_zipenhancer_ans_multiloss_16k_base",
    enable_denoiser: bool = True,
    optimize: bool = True,
    device: str | None = None,
    lora_config: Optional[LoRAConfig] = None,
    lora_weights_path: Optional[str] = None,
)
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `voxcpm_model_path` | `str` | Required | Local filesystem path to VoxCPM model directory containing weights and configs. |
| `zipenhancer_model_path` | `str` | `"iic/..."` | ModelScope model ID or local path for audio denoising. |
| `enable_denoiser` | `bool` | `True` | Whether to initialize ZipEnhancer for prompt audio denoising. |
| `optimize` | `bool` | `True` | Whether to apply `torch.compile` optimization to the model. |
| `device` | `str` | `None` | Runtime device. If `None`, selects automatically (CUDA > MPS > CPU). |
| `lora_config` | `Optional[LoRAConfig]` | `None` | LoRA configuration. Auto-created if `lora_weights_path` is provided. |
| `lora_weights_path` | `Optional[str]` | `None` | Path to pre-trained LoRA checkpoint (`.pth` or directory). |

#### Initialization Flow

```mermaid
flowchart TD
    Start["VoxCPM.__init__ [src/voxcpm/core.py:15]"] --> LoadConfig["Read config.json<br/>[src/voxcpm/core.py:61]"]
    LoadConfig --> CheckArch{"architecture == 'voxcpm2'?"}
    
    CheckArch -->|"Yes"| InitV2["VoxCPM2Model.from_local<br/>[src/voxcpm/core.py:67]"]
    CheckArch -->|"No"| InitV1["VoxCPMModel.from_local<br/>[src/voxcpm/core.py:75]"]
    
    InitV2 --> CheckLoRA
    InitV1 --> CheckLoRA
    
    CheckLoRA{"lora_weights_path<br/>provided?"} -->|"Yes"| LoadLoRA["tts_model.load_lora_weights<br/>[src/voxcpm/core.py:88]"]
    CheckLoRA -->|"No"| InitDenoiser
    
    LoadLoRA --> InitDenoiser
    InitDenoiser["Initialize ZipEnhancer<br/>[src/voxcpm/core.py:93-96]"] --> Warmup["Warmup generation<br/>[src/voxcpm/core.py:101-104]"]
```

**Sources**: [src/voxcpm/core.py:48-105]()

---

### from_pretrained Class Method

The recommended way to instantiate `VoxCPM` is via `from_pretrained`, which handles downloading snapshots from Hugging Face Hub.

**Method Signature**: [src/voxcpm/core.py:107-119]()

```python
@classmethod
def from_pretrained(
    cls,
    hf_model_id: str = "openbmb/VoxCPM2",
    load_denoiser: bool = True,
    zipenhancer_model_id: str = "iic/speech_zipenhancer_ans_multiloss_16k_base",
    cache_dir: str = None,
    local_files_only: bool = False,
    optimize: bool = True,
    device: str | None = None,
    lora_config: Optional[LoRAConfig] = None,
    lora_weights_path: Optional[str] = None,
    **kwargs,
)
```

**Sources**: [src/voxcpm/core.py:107-152]()

---

## Speech Generation

The `VoxCPM` class provides `generate` for complete audio and `generate_streaming` for real-time chunk-based output. Both wrap the internal `_generate` method.

### generate Method
Returns a complete 1D float32 audio waveform by concatenating chunks from the generator.
**Method Signature**: [src/voxcpm/core.py:154-155]()

### generate_streaming Method
Yields audio chunks as they are generated by the underlying model.
**Method Signature**: [src/voxcpm/core.py:157-158]()

### _generate Internal Method

This method handles the core logic, including **Voice Design** (via `text` instructions) and **Voice Cloning** (via `prompt_wav_path` or `reference_wav_path`).

**Method Signature**: [src/voxcpm/core.py:160-181]()

```python
def _generate(
    self,
    text: str,
    prompt_wav_path: str = None,
    prompt_text: str = None,
    reference_wav_path: str = None,
    cfg_value: float = 2.0,
    inference_timesteps: int = 10,
    min_len: int = 2,
    max_len: int = 4096,
    normalize: bool = False,
    denoise: bool = False,
    retry_badcase: bool = True,
    retry_badcase_max_times: int = 3,
    retry_badcase_ratio_threshold: float = 6.0,
    streaming: bool = False,
) -> Generator[np.ndarray, None, None]
```

#### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | Required | Input text. Can include control instructions like `(joyful voice)`. |
| `prompt_wav_path` | `str` | `None` | Reference audio for **Controllable Cloning**. Requires `prompt_text`. |
| `prompt_text` | `str` | `None` | Transcript for `prompt_wav_path`. |
| `reference_wav_path` | `str` | `None` | **VoxCPM2 Specific**: Reference audio for **Ultimate Cloning** (no transcript needed). |
| `cfg_value` | `float` | `2.0` | Classifier-Free Guidance scale. Higher values increase prompt adherence. |
| `denoise` | `bool` | `False` | If `True`, uses `ZipEnhancer` to clean prompt audio [src/voxcpm/core.py:194-197](). |
| `normalize` | `bool` | `False` | If `True`, applies `TextNormalizer` to the input `text` [src/voxcpm/core.py:206-209](). |

#### Generation Data Flow

```mermaid
flowchart TD
    Start["_generate [src/voxcpm/core.py:160]"] --> CheckRef{"reference_wav_path<br/>provided? (v2)"}
    CheckRef -->|"Yes"| BuildRefCache["tts_model.build_prompt_cache<br/>[src/voxcpm/core.py:198]"]
    CheckRef -->|"No"| CheckPrompt{"prompt_wav_path<br/>provided?"}
    
    CheckPrompt -->|"Yes"| BuildPromptCache["tts_model.build_prompt_cache<br/>[src/voxcpm/core.py:200]"]
    CheckPrompt -->|"No"| NoCache["fixed_prompt_cache = None"]
    
    BuildRefCache --> CallModel
    BuildPromptCache --> CallModel
    NoCache --> CallModel
    
    CallModel["tts_model._generate_with_prompt_cache<br/>[src/voxcpm/core.py:211]"] --> Yield["Yield audio chunks"]
```

**Sources**: [src/voxcpm/core.py:160-232]()

---

## LoRA Management Interface

`VoxCPM` delegates LoRA operations to the underlying model. This allows hot-swapping voice adapters at runtime.

### LoRA Methods

| Method | Description | Source |
|--------|-------------|--------|
| `load_lora(path)` | Loads LoRA weights from a `.pth` or checkpoint directory. | [src/voxcpm/core.py:237-255]() |
| `unload_lora()` | Resets LoRA weights to initial state. | [src/voxcpm/core.py:257-259]() |
| `set_lora_enabled(bool)`| Toggles LoRA influence without unloading weights. | [src/voxcpm/core.py:261-267]() |
| `get_lora_state_dict()` | Returns current LoRA parameters as a dictionary. | [src/voxcpm/core.py:269-275]() |

**Sources**: [src/voxcpm/core.py:234-280]()

---

## Component Dependencies

The `VoxCPM` class coordinates three key dependencies:

| Component | Module | Purpose | When Initialized |
|-----------|--------|---------|------------------|
| `tts_model` | `VoxCPMModel` / `VoxCPM2Model` | Core TTS neural network | Always (required) [src/voxcpm/core.py:67-80]() |
| `denoiser` | `ZipEnhancer` | Audio denoising for prompts | When `enable_denoiser=True` [src/voxcpm/core.py:93-96]() |
| `text_normalizer` | `TextNormalizer` | Text preprocessing | On first use with `normalize=True` [src/voxcpm/core.py:206-209]() |

**Sources**: [src/voxcpm/core.py:58-98](), [src/voxcpm/core.py:206-209]()

---

# Page: Model API

# Model API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/model/utils.py](src/voxcpm/model/utils.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



This page documents the core model classes and configuration structures in VoxCPM. The API is centered around `VoxCPMModel` (v1/v1.5) and `VoxCPM2Model` (v2), which orchestrate the multi-stage generation pipeline involving language models, local encoders, and diffusion transformers.

## Overview

The Model API provides the internal building blocks for VoxCPM. While the `VoxCPM` class in `core.py` provides a high-level interface, the classes documented here handle the actual neural network forward passes, state management, and parameter-efficient fine-tuning (LoRA) logic.

### Key Classes
- **`VoxCPMModel` / `VoxCPM2Model`**: The top-level `nn.Module` containing the LM backbone, Local Encoder, and Local DiT. [src/voxcpm/model/voxcpm.py:113-114](), [src/voxcpm/model/voxcpm2.py:157-158]()
- **`VoxCPMConfig`**: Pydantic-based configuration for model hyperparameters, layer counts, and dimensions. [src/voxcpm/model/voxcpm.py:76-77](), [src/voxcpm/model/voxcpm2.py:120-121]()
- **`LoRAConfig`**: Configuration for applying Low-Rank Adaptation to specific model sub-modules. [src/voxcpm/model/voxcpm.py:94-95](), [src/voxcpm/model/voxcpm2.py:138-139]()

**Sources:** [src/voxcpm/model/voxcpm.py:76-114](), [src/voxcpm/model/voxcpm2.py:120-158]()

---

## Configuration API

VoxCPM uses Pydantic for structured configuration. The `VoxCPMConfig` aggregates configurations for the Language Model (LM), Encoder, and Diffusion Transformer (DiT).

### VoxCPMConfig
| Parameter | Type | Description |
|:---|:---|:---|
| `lm_config` | `MiniCPM4Config` | Configuration for the base MiniCPM-4 model. [src/voxcpm/model/voxcpm.py:77]() |
| `patch_size` | `int` | Temporal downsampling factor (2 for v1, 4 for v2). [src/voxcpm/model/voxcpm.py:78](), [src/voxcpm/model/voxcpm2.py:122]() |
| `feat_dim` | `int` | Dimension of audio features (default: 64). [src/voxcpm/model/voxcpm.py:79]() |
| `residual_lm_num_layers` | `int` | Number of layers in the Residual Acoustic LM. [src/voxcpm/model/voxcpm.py:80]() |
| `scalar_quantization_latent_dim`| `int` | Dimension for the FSQ layer. [src/voxcpm/model/voxcpm.py:81]() |
| `encoder_config` | `VoxCPMEncoderConfig`| Configuration for the `VoxCPMLocEnc`. [src/voxcpm/model/voxcpm.py:84]() |
| `dit_config` | `VoxCPMDitConfig` | Configuration for the `UnifiedCFM` and `VoxCPMLocDiT`. [src/voxcpm/model/voxcpm.py:85]() |

**Sources:** [src/voxcpm/model/voxcpm.py:76-92](), [src/voxcpm/model/voxcpm2.py:120-136]()

### LoRAConfig
The `LoRAConfig` allows targeted application of LoRA adapters to different parts of the architecture.

| Parameter | Type | Default | Description |
|:---|:---|:---|:---|
| `enable_lm` | `bool` | `False` | Apply LoRA to `base_lm` and `residual_lm`. [src/voxcpm/model/voxcpm.py:95]() |
| `enable_dit` | `bool` | `False` | Apply LoRA to `feat_decoder` (LocDiT). [src/voxcpm/model/voxcpm.py:96]() |
| `enable_proj` | `bool` | `False` | Apply LoRA to projection layers. [src/voxcpm/model/voxcpm.py:97]() |
| `r` | `int` | `8` | LoRA rank. [src/voxcpm/model/voxcpm.py:99]() |
| `alpha` | `int` | `16` | LoRA alpha scaling. [src/voxcpm/model/voxcpm.py:100]() |

**Sources:** [src/voxcpm/model/voxcpm.py:94-109](), [src/voxcpm/model/voxcpm2.py:138-153]()

---

## VoxCPMModel and VoxCPM2Model

These classes are the primary implementation of the architecture. `VoxCPM2Model` extends the capabilities of the original model with support for reference audio tokens and higher compression ratios.

### Internal Architecture Mapping

The following diagram maps the high-level system components to the specific class attributes and modules within the code.

```mermaid
graph TD
    subgraph "VoxCPM2Model [src/voxcpm/model/voxcpm2.py]"
        BaseLM["base_lm (MiniCPMModel)"]
        ResLM["residual_lm (MiniCPMModel)"]
        LocEnc["feat_encoder (VoxCPMLocEnc)"]
        LocDiT["feat_decoder (UnifiedCFM)"]
        FSQ["fsq_layer (ScalarQuantizationLayer)"]
        
        subgraph "Projection Layers"
            E2L["enc_to_lm_proj (Linear)"]
            L2D["lm_to_dit_proj (Linear)"]
            R2D["res_to_dit_proj (Linear)"]
            FCP["fusion_concat_proj (Linear)"]
        end
    end

    AudioVAE["AudioVAEV2 [src/voxcpm/modules/audiovae.py]"]
    
    AudioVAE -- "Latents" --> LocEnc
    LocEnc -- "Hidden States" --> E2L
    E2L -- "Conditioning" --> BaseLM
    BaseLM -- "Semantic" --> FSQ
    FSQ -- "Tokens" --> ResLM
    
    BaseLM -- "Hidden" --> L2D
    ResLM -- "Hidden" --> R2D
    L2D -- "Concat" --> FCP
    R2D -- "Concat" --> FCP
    FCP -- "Conditioning" --> LocDiT
```

**Sources:** [src/voxcpm/model/voxcpm2.py:183-228]()

### Key Methods

#### `from_local` (Static Factory)
Loads a model from a local directory containing `config.json` and model weights.
- It detects the model version and initializes either `VoxCPMModel` or `VoxCPM2Model` [src/voxcpm/model/voxcpm.py:214-255]().
- It supports both `.bin` and `.safetensors` formats [src/voxcpm/model/voxcpm.py:257-268]().

#### `forward`
Used primarily during training. It computes the multi-stage loss:
1. **Semantic Loss**: Cross-entropy on `base_lm` output [src/voxcpm/model/voxcpm.py:328]().
2. **Acoustic Loss**: Cross-entropy on `residual_lm` tokens [src/voxcpm/model/voxcpm.py:344]().
3. **Diffusion Loss**: Flow matching loss from `feat_decoder` [src/voxcpm/model/voxcpm.py:368]().
4. **Stop Loss**: Binary cross-entropy for the end-of-speech predictor [src/voxcpm/model/voxcpm.py:356]().

#### `_inference`
The core internal generation loop. It performs autoregressive sampling for semantic and acoustic tokens, followed by parallel diffusion for audio features.
- In **VoxCPM2**, it handles `ref_audio_tokens` for zero-shot cloning [src/voxcpm/model/voxcpm2.py:465-475]().
- It utilizes `base_lm.generate` for semantic token prediction [src/voxcpm/model/voxcpm.py:532]().

#### `build_prompt_cache`
Encodes a prompt (text + audio) and stores the KV cache to accelerate subsequent generations.
- It processes the prompt audio through the `feat_encoder` [src/voxcpm/model/voxcpm.py:657]().
- It runs the `base_lm` forward pass to populate the static KV cache [src/voxcpm/model/voxcpm.py:686]().

**Sources:** [src/voxcpm/model/voxcpm.py:314-375](), [src/voxcpm/model/voxcpm.py:483-633](), [src/voxcpm/model/voxcpm.py:635-711](), [src/voxcpm/model/voxcpm2.py:440-520]()

---

## Data Flow: Natural Language to Code Entities

This diagram illustrates how a user's natural language request is transformed into specific code entity operations during inference.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserText["'Speak this text...'"]
        UserVoice["Reference Audio (WAV)"]
    end

    subgraph "Code Entity Space: VoxCPM2Model"
        Tokenizer["text_tokenizer (CharTokenizerWrapper)"]
        VAE["audio_vae (AudioVAEV2)"]
        Encoder["feat_encoder (VoxCPMLocEnc)"]
        LM["base_lm (MiniCPMModel)"]
        DiT["feat_decoder (UnifiedCFM)"]
    end

    UserText -- "tokenize()" --> Tokenizer
    UserVoice -- "encode()" --> VAE
    VAE -- "latents" --> Encoder
    Encoder -- "hidden" --> LM
    Tokenizer -- "input_ids" --> LM
    LM -- "generate()" --> DiT
    DiT -- "solve_euler()" --> VAE
    VAE -- "decode()" --> FinalAudio["48kHz Audio"]
```

**Sources:** [src/voxcpm/model/voxcpm2.py:440-520](), [src/voxcpm/model/utils.py:64-138]()

---

## Internal Model APIs

### Local Encoder (`VoxCPMLocEnc`)
Bridges the Audio VAE latent space and the Language Model hidden space. It uses a small transformer to process local acoustic features before they are projected into the LM [src/voxcpm/model/voxcpm.py:154-162]().

### UnifiedCFM (`UnifiedCFM`)
The interface for the diffusion process. It wraps the `VoxCPMLocDiT` and provides the `solve_euler` method used during `_inference` to sample audio features from noise [src/voxcpm/model/voxcpm.py:172-177]().

### Scalar Quantization (`ScalarQuantizationLayer`)
Implements Finite Scalar Quantization (FSQ) to map the continuous hidden states of the `base_lm` into discrete tokens for the `residual_lm` [src/voxcpm/model/voxcpm.py:180-185]().

### Tokenizer Wrapper (`CharTokenizerWrapper`)
A utility returned by `mask_multichar_chinese_tokens` that ensures Chinese text is tokenized character-by-character to prevent inconsistent subword splits [src/voxcpm/model/utils.py:40-138]().

**Sources:** [src/voxcpm/model/voxcpm.py:149-185](), [src/voxcpm/model/utils.py:40-138]()

---

# Page: Utility APIs

# Utility APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/model/__init__.py](src/voxcpm/model/__init__.py)
- [src/voxcpm/modules/layers/__init__.py](src/voxcpm/modules/layers/__init__.py)
- [src/voxcpm/modules/layers/lora.py](src/voxcpm/modules/layers/lora.py)
- [src/voxcpm/modules/layers/scalar_quantization_layer.py](src/voxcpm/modules/layers/scalar_quantization_layer.py)
- [src/voxcpm/timestamps/__init__.py](src/voxcpm/timestamps/__init__.py)
- [src/voxcpm/timestamps/postprocess.py](src/voxcpm/timestamps/postprocess.py)
- [src/voxcpm/timestamps/stable_ts.py](src/voxcpm/timestamps/stable_ts.py)
- [src/voxcpm/utils/text_normalize.py](src/voxcpm/utils/text_normalize.py)
- [src/voxcpm/zipenhancer.py](src/voxcpm/zipenhancer.py)
- [tests/test_timestamps.py](tests/test_timestamps.py)

</details>



This page documents VoxCPM's utility APIs, including `TextNormalizer` for text preprocessing, `ZipEnhancer` for audio denoising, `StableTSAligner` for audio-text alignment, and neural network helper layers like `LoRALinear` and `ScalarQuantizationLayer`. These utilities provide supporting functionality for the core synthesis pipeline and model architecture.

For the main VoxCPM API, see page 9.1. For model-level APIs, see page 9.2. For text processing pipeline architecture, see page 5.6.

## TextNormalizer API

The `TextNormalizer` class provides text preprocessing for Chinese and English inputs, including language detection, normalization, cleaning, and segmentation.

### Class Definition

```mermaid
graph TB
    TextNormalizer["TextNormalizer<br/>text_normalize.py:163"]
    
    subgraph "InstanceAttributes[Instance Attributes]"
        tokenizer["tokenizer<br/>Optional tokenizer"]
        zh_tn["zh_tn_model<br/>Normalizer(lang='zh')"]
        en_tn["en_tn_model<br/>Normalizer(lang='en')"]
        inflect["inflect_parser<br/>inflect.engine()"]
    end
    
    subgraph "PublicMethods[Public Methods]"
        normalize["normalize(text, split=False)<br/>text_normalize.py:170-188"]
    end
    
    subgraph "HelperFunctions[Helper Functions]"
        contains_chinese["contains_chinese(text)<br/>text_normalize.py:11-12"]
        clean_text["clean_text(text)<br/>text_normalize.py:151-160"]
        split_paragraph["split_paragraph(text, ...)<br/>text_normalize.py:58-107"]
        replace_corner_mark["replace_corner_mark(text)<br/>text_normalize.py:16-22"]
    end
    
    TextNormalizer --> tokenizer
    TextNormalizer --> zh_tn
    TextNormalizer --> en_tn
    TextNormalizer --> inflect
    
    TextNormalizer --> normalize
    normalize --> contains_chinese
    normalize --> clean_text
    normalize --> replace_corner_mark
```

**TextNormalizer Component Architecture**

Sources: [src/voxcpm/utils/text_normalize.py:163-188]()

### Constructor

**`__init__(tokenizer=None)`**

Initialize TextNormalizer with optional tokenizer.

| Parameter | Type | Description |
|-----------|------|-------------|
| `tokenizer` | Optional | Tokenizer instance for text segmentation (default: None) |

**Instance Attributes:**

- `zh_tn_model`: `Normalizer(lang="zh", operator="tn", remove_erhua=True)` - Chinese text normalizer [src/voxcpm/utils/text_normalize.py:166]().
- `en_tn_model`: `Normalizer(lang="en", operator="tn")` - English text normalizer [src/voxcpm/utils/text_normalize.py:167]().
- `inflect_parser`: `inflect.engine()` - English number-to-word converter [src/voxcpm/utils/text_normalize.py:168]().

Sources: [src/voxcpm/utils/text_normalize.py:164-168]()

### normalize()

**`normalize(text: str, split: bool = False) -> str`**

Main text normalization method. Automatically detects language and applies appropriate normalization rules.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | (required) | Input text to normalize |
| `split` | `bool` | `False` | Whether to split text into utterances |

**Returns:** Normalized text string (or list of utterances if `split=True`)

**Processing Pipeline:**

1. Language detection via `contains_chinese(text)` [src/voxcpm/utils/text_normalize.py:172]().
2. Markdown and emoji removal via `clean_text(text)` [src/voxcpm/utils/text_normalize.py:173]().
3. Language-specific normalization:
   - **Chinese**: Replaces `=` with "等于" [src/voxcpm/utils/text_normalize.py:175-177](), handles negative numbers [src/voxcpm/utils/text_normalize.py:178-179](), applies WeText normalization [src/voxcpm/utils/text_normalize.py:180](), replaces blanks [src/voxcpm/utils/text_normalize.py:181](), replaces corner marks [src/voxcpm/utils/text_normalize.py:182](), and removes brackets [src/voxcpm/utils/text_normalize.py:183]().
   - **English**: Applies WeText normalization [src/voxcpm/utils/text_normalize.py:185]() and spells out numbers via `inflect` [src/voxcpm/utils/text_normalize.py:186]().

Sources: [src/voxcpm/utils/text_normalize.py:170-188]()

### Helper Functions

#### contains_chinese()
**`contains_chinese(text: str) -> bool`**
Detect if text contains Chinese characters using regex range `\u4e00-\u9fff` [src/voxcpm/utils/text_normalize.py:11-12]().

#### clean_text()
**`clean_text(text: str) -> str`**
Removes markdown syntax via `clean_markdown()`, strips emojis using `regex.UNICODE` patterns, and normalizes whitespace/quotes [src/voxcpm/utils/text_normalize.py:151-160]().

#### split_paragraph()
**`split_paragraph(text: str, tokenize, lang: str = "zh", ...)`**
Segments text into chunks based on punctuation and length constraints [src/voxcpm/utils/text_normalize.py:58-107]().

## ZipEnhancer API

The `ZipEnhancer` class provides audio denoising using ModelScope's acoustic noise suppression pipeline.

### Class Definition

```mermaid
graph TB
    ZipEnhancer["ZipEnhancer<br/>zipenhancer.py:16"]
    
    subgraph "Attributes[Instance Attributes]"
        model_path["model_path: str"]
        pipeline["_pipeline<br/>ModelScope ANS Pipeline"]
    end
    
    subgraph "Methods[Public Methods]"
        enhance["enhance(input_path, output_path, normalize_loudness)<br/>zipenhancer.py:40-72"]
    end
    
    subgraph "Private[Private Methods]"
        normalize_loudness["_normalize_loudness(wav_path)<br/>zipenhancer.py:28-38"]
    end
    
    ZipEnhancer --> model_path
    ZipEnhancer --> pipeline
    ZipEnhancer --> enhance
    enhance --> normalize_loudness
```

**ZipEnhancer API Structure**

Sources: [src/voxcpm/zipenhancer.py:16-72]()

### enhance()

**`enhance(input_path: str, output_path: Optional[str] = None, normalize_loudness: bool = True) -> str`**

Perform audio denoising enhancement on input file.

1. **Denoising**: Uses `self._pipeline` initialized from `iic/speech_zipenhancer_ans_multiloss_16k_base` [src/voxcpm/zipenhancer.py:26, 60]().
2. **Normalization**: If enabled, calls `_normalize_loudness()` which uses `torchaudio.functional.loudness` to adjust gain to `-20dB` [src/voxcpm/zipenhancer.py:37, 63]().

Sources: [src/voxcpm/zipenhancer.py:40-72]()

## Timestamp Alignment API

VoxCPM provides utilities for aligning text to audio to generate timestamps at the segment, word, or character level.

### StableTSAligner

**`StableTSAligner(model_name="base", device=None, language=None)`**

A wrapper around `stable-whisper` for precise timestamp alignment [src/voxcpm/timestamps/stable_ts.py:8-25]().

- **`align(audio_path, text, ...)`**: Aligns the provided text to the audio file and returns a `TimestampResult` [src/voxcpm/timestamps/stable_ts.py:27-44]().
- **`split_word_items_to_chars(words)`**: A helper function that evenly distributes word duration across its characters to provide character-level timestamps [src/voxcpm/timestamps/stable_ts.py:81-99]().

### align_audio_file()

A high-level utility function to perform alignment using the `stable-ts` backend [src/voxcpm/timestamps/postprocess.py:6-34]().

Sources: [src/voxcpm/timestamps/stable_ts.py:8-99](), [src/voxcpm/timestamps/postprocess.py:6-34]()

## Neural Network Layer Utilities

### LoRALinear

The `LoRALinear` class implements Low-Rank Adaptation for linear layers while maintaining compatibility with standard `nn.Linear` state dictionaries.

- **Weight Storage**: Directly holds `weight` and `bias` from the original layer to avoid key conversion [src/voxcpm/modules/layers/lora.py:42-44]().
- **Scaling**: Calculated as `alpha / r`. Stored in a non-persistent buffer to avoid `torch.compile` recompilation when toggling LoRA [src/voxcpm/modules/layers/lora.py:36-40]().
- **Enable/Disable**: Controlled via `set_enabled(bool)`, which fills the scaling buffer with either the base scaling value or zero [src/voxcpm/modules/layers/lora.py:73-76]().

Sources: [src/voxcpm/modules/layers/lora.py:9-81]()

### ScalarQuantizationLayer

A utility layer for performing differentiable scalar quantization, typically used in the latent space of audio models.

- **Forward Pass**: Projects input to a `latent_dim`, applies `tanh`, and then quantizes values by scaling and rounding [src/voxcpm/modules/layers/scalar_quantization_layer.py:16-26]().
- **Straight-Through Estimator**: During training, it uses the `.detach()` trick (`hidden + (quantized - hidden).detach()`) to pass gradients through the non-differentiable `round` operation [src/voxcpm/modules/layers/scalar_quantization_layer.py:20-22]().

Sources: [src/voxcpm/modules/layers/scalar_quantization_layer.py:5-27]()

---

# Page: Release Notes

# Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)

</details>



This page documents the version history of VoxCPM, including major releases, feature additions, breaking changes, and upgrade paths between versions. VoxCPM has evolved from a 0.5B parameter proof-of-concept to a 2B parameter multilingual system supporting 30 languages and creative voice design.

---

## Version Overview

VoxCPM follows a rapid release cycle, with each major version introducing significant architectural improvements and expanded capabilities.

| Version | Release Date | Status | Model ID | Key Features |
|---------|--------------|--------|----------|--------------|
| **VoxCPM2** | April 2026 | **Latest** | `openbmb/VoxCPM2` | 2B Params, 30 Languages, Voice Design, 48kHz |
| **VoxCPM1.5** | December 2025 | Stable | `openbmb/VoxCPM1.5` | 800M Params, 44.1kHz, SFT & LoRA Support |
| **VoxCPM-0.5B** | September 2025 | Legacy | `openbmb/VoxCPM-0.5B` | 640M Params, 16kHz, Initial Release |

**Sources:** [README.md:59-62]()

---

## Version Timeline

```mermaid
gantt
    title VoxCPM Release & Feature Timeline
    dateFormat YYYY-MM-DD
    axisFormat %Y-%m
    section Releases
    "VoxCPM-0.5B (16kHz)"        :milestone, m1, 2025-09-01, 0d
    "VoxCPM1.5 (44.1kHz + LoRA)" :milestone, m2, 2025-12-01, 0d
    "VoxCPM2 (48kHz + Design)"   :milestone, m3, 2026-04-01, 0d
    section Capabilities
    "Bilingual (ZH/EN)"          :2025-09-01, 2026-04-01
    "30-Language Support"        :2026-04-01, 2026-07-01
    "Voice Design (NL Prompt)"   :2026-04-01, 2026-07-01
    "Controllable Cloning"       :2026-04-01, 2026-07-01
```

**Sources:** [README.md:39-53](), [README.md:59-62]()

---

## VoxCPM2 (April 2026)

### Overview
VoxCPM2 represents the most significant upgrade to the system, scaling the backbone to **2B parameters** based on a [MiniCPM-4](https://github.com/OpenBMB/MiniCPM) backbone. It introduces **Voice Design** (generating voices from text descriptions) and expands language support to **30 languages**.

**Sources:** [README.md:39-40]()

### Major Innovations

#### 1. Voice Design and Controllable Cloning
VoxCPM2 moves beyond simple continuation-based cloning. It introduces a prompt-based control mechanism where users can specify voice characteristics using natural language instructions in parentheses.

- **Voice Design**: Create a voice from scratch using `text="(A deep male voice with a calm tone)Your message here"`.
- **Controllable Cloning**: Use a reference audio for timbre but override style with style guidance instructions.

**Sources:** [README.md:44-46](), [README_zh.md:145-155]()

#### 2. AudioVAE V2: 48kHz Studio Quality
The system now features a built-in super-resolution capability. While it accepts 16kHz reference audio, the `AudioVAEV2` decoder outputs 48kHz audio directly, eliminating the need for external upsamplers.

**Sources:** [README.md:47](), [README_zh.md:47]()

#### 3. 30-Language Multilingual Support
VoxCPM2 is trained on over 2 million hours of data, supporting 30 languages and various Chinese dialects (Sichuanese, Cantonese, Wu, etc.) without requiring explicit language tags.

**Sources:** [README.md:52-55](), [README_zh.md:52-56]()

---

## VoxCPM1.5 (December 2025)

### Key Changes

#### 1. AudioVAE Sampling Rate Upgrade: 16kHz → 44.1kHz
The initial `AudioVAE` component in the 1.5 branch was upgraded to 44.1kHz, significantly improving fidelity over the 0.5B version.

#### 2. Token Rate Optimization
The language model processing rate was optimized by increasing patch sizes in the local diffusion components, improving generation speed while maintaining quality.

#### 3. Fine-tuning Support
Introduced comprehensive SFT and LoRA fine-tuning capabilities, allowing users to adapt the model to specific speakers or styles with minimal data.

**Sources:** [README.md:60](), [README_zh.md:62]()

---

## Technical Mapping: System Concepts to Code Entities

The following diagrams illustrate how release features map to specific classes and methods in the `voxcpm` codebase.

### Inference Data Flow and Class Association
This diagram maps the high-level synthesis modes introduced in VoxCPM2 to the internal `VoxCPM` orchestration class.

```mermaid
graph LR
    subgraph "Natural Language Space (Input)"
        TEXT["Input Text"]
        VD_PROMPT["Voice Design Prompt '(gentle voice)'"]
        REF_WAV["Reference Audio (WAV)"]
        PROMPT_WAV["Prompt Audio (WAV)"]
    end

    subgraph "Code Entity Space (voxcpm.core.VoxCPM)"
        VOX["class VoxCPM"]
        GEN["VoxCPM.generate()"]
        GEN_STR["VoxCPM.generate_streaming()"]
        PRE["VoxCPM.from_pretrained()"]
    end

    subgraph "Model Backend (voxcpm.model)"
        V2M["class VoxCPM2Model"]
        V1M["class VoxCPMModel"]
        VAEV2["class AudioVAEV2"]
    end

    TEXT --> GEN
    VD_PROMPT -- "Instruction Prefix" --> GEN
    REF_WAV -- "reference_wav_path" --> GEN
    PROMPT_WAV -- "prompt_wav_path" --> GEN

    VOX --> GEN
    VOX --> GEN_STR
    PRE --> VOX

    GEN -->|if v2| V2M
    GEN -->|if v1.5| V1M
    V2M --> VAEV2
```

**Sources:** [README.md:103-116](), [README.md:148-155](), [README.md:162-176]()

### Voice Cloning Modes Architecture
This diagram distinguishes between the "Controllable Cloning" (New in v2) and "Ultimate Cloning" (Legacy v1.5/v2) implementations.

```mermaid
graph TD
    subgraph "Cloning Logic"
        CC["Controllable Cloning"]
        UC["Ultimate Cloning"]
    end

    subgraph "Code Implementation (voxcpm.model.VoxCPM2Model)"
        REF_PARAM["parameter: reference_wav_path"]
        PRMT_PARAM["parameter: prompt_wav_path"]
        PRMT_TXT["parameter: prompt_text"]
        LOC_ENC["class VoxCPMLocEnc"]
        DIT["class VoxCPMLocDiTV2"]
    end

    CC --> REF_PARAM
    UC --> PRMT_PARAM
    UC --> PRMT_TXT

    REF_PARAM --> LOC_ENC
    PRMT_PARAM --> LOC_ENC
    LOC_ENC --> DIT
    DIT -->|"Flow Matching"| OUT["48kHz Waveform"]
```

**Sources:** [README.md:45-46](), [README.md:162-190]()

---

## Migration and Breaking Changes

### Upgrading from v1.5 to v2

#### 1. API Changes
The `VoxCPM.generate` method in VoxCPM2 introduces the `reference_wav_path` parameter for cloning. For "Ultimate Cloning" (continuation mode), both `prompt_wav_path` and `prompt_text` are still supported but can be combined with `reference_wav_path` for maximum similarity.

```python
# VoxCPM1.5 (Ultimate Cloning)
wav = model.generate(text="text", prompt_wav_path="ref.wav", prompt_text="ref transcript")

# VoxCPM2 (Controllable Cloning)
wav = model.generate(text="text", reference_wav_path="ref.wav")
```

#### 2. Sample Rate Handling
Ensure your playback and saving logic accounts for the new 48kHz default. Using `model.tts_model.sample_rate` is the recommended way to handle version-agnostic saving.

```python
# Recommended: Always use the model's sample_rate property
sf.write("output.wav", wav, model.tts_model.sample_rate)
```

**Sources:** [README.md:114](), [README.md:138](), [README.md:183-190]()

---

## Feature Evolution Matrix

| Feature | VoxCPM-0.5B | VoxCPM1.5 | VoxCPM2 |
|---------|-------------|-----------|---------|
| **Parameters** | 640M | 800M | 2B |
| **Max Sample Rate** | 16kHz | 44.1kHz | 48kHz |
| **Languages** | ZH, EN | ZH, EN | 30 Languages |
| **Voice Design** | No | No | Yes (via text prompt) |
| **Cloning Mode** | Continuation | Continuation | Controllable & Ultimate |
| **RTF (4090)** | ~0.17 | ~0.15 | ~0.13 (accelerated) |

**Sources:** [README.md:39-50](), [README.md:59-62]()

---

## Known Issues and Limitations

- **Long Speech Stability**: While VoxCPM2 is more stable, sequences exceeding 30 seconds may still experience prosody drift.
- **Hardware Requirements**: VoxCPM2 requires at least 12GB VRAM for inference. Python ≥ 3.10 and PyTorch ≥ 2.5.0 are mandatory.
- **Denoising**: If reference audio is noisy, it is highly recommended to set `load_denoiser=True` in `VoxCPM.from_pretrained` to invoke the `ZipEnhancer` utility.

**Sources:** [README.md:93](), [README.md:103-106](), [README.md:236-241]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)
- [scripts/train_voxcpm_finetune.py](scripts/train_voxcpm_finetune.py)
- [src/voxcpm/model/__init__.py](src/voxcpm/model/__init__.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [src/voxcpm/modules/layers/__init__.py](src/voxcpm/modules/layers/__init__.py)
- [src/voxcpm/modules/layers/lora.py](src/voxcpm/modules/layers/lora.py)
- [src/voxcpm/modules/layers/scalar_quantization_layer.py](src/voxcpm/modules/layers/scalar_quantization_layer.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used within the VoxCPM codebase. It serves as a reference for engineers to understand the mapping between high-level TTS concepts and their concrete implementations.

## Core System Concepts

### Tokenizer-Free TTS
Unlike traditional TTS systems that convert text into discrete speech tokens (like VQ-VAE indices), VoxCPM directly generates continuous speech representations via an end-to-end diffusion autoregressive architecture. It bypasses discrete tokenization to achieve higher naturalness and expressiveness [README.md:37-39]().

### Voice Design
A feature in VoxCPM2 that allows creating a new voice from a natural-language description (e.g., gender, age, tone, emotion) without providing any reference audio [README.md:44-44](). This is implemented by parsing descriptions provided in parentheses at the start of the input text [README_zh.md:145-147]().

### Controllable Cloning
A mode where the model clones the timbre from a `reference_wav_path` but allows the user to steer the emotion, pace, or style using natural language control instructions [README.md:45-45]().

### Ultimate Cloning
The highest fidelity cloning mode where the user provides both `prompt_wav_path` and `prompt_text`. The model performs a "seamless continuation" of the provided audio, preserving vocal nuances like rhythm and style [README.md:46-46]().

---

## Architectural Components

### Text-Semantic LM (Base LM)
The first stage of the pipeline, responsible for processing text and generating high-level semantic features.
*   **Code Entity:** `self.base_lm` in `VoxCPM2Model` [src/voxcpm/model/voxcpm2.py:183-184]().
*   **Backbone:** Based on `MiniCPMModel` [src/voxcpm/model/voxcpm2.py:47-47]().

### Residual Acoustic LM
A secondary language model that refines the semantic features into detailed acoustic representations.
*   **Code Entity:** `self.residual_lm` in `VoxCPM2Model` [src/voxcpm/model/voxcpm2.py:198-198]().
*   **Configuration:** Uses a specific number of layers (default 8 for V2) defined by `residual_lm_num_layers` [src/voxcpm/model/voxcpm2.py:124-124]().

### Local Encoder (LocEnc)
Encodes raw audio features from the VAE into the hidden dimension used by the language models.
*   **Code Entity:** `VoxCPMLocEnc` [src/voxcpm/modules/locenc.py:1-10]() (referenced in [src/voxcpm/model/voxcpm2.py:209-209]()).
*   **Function:** Bridges the gap between audio feature space and LM embedding space.

### Local DiT (Diffusion Transformer)
A transformer-based diffusion model that converts acoustic features into high-fidelity latent representations.
*   **Code Entity:** `VoxCPMLocDiTV2` [src/voxcpm/model/voxcpm2.py:45-45]().
*   **Framework:** Wrapped in a `UnifiedCFM` (Conditional Flow Matching) module [src/voxcpm/model/voxcpm2.py:219-224]().

### Audio VAE
The Variational Autoencoder responsible for encoding audio into latents and decoding them back to waveforms. VoxCPM2 uses an asymmetric design (16kHz input to 48kHz output) with built-in super-resolution [README.md:47-47]().
*   **Code Entity:** `AudioVAEV2` [src/voxcpm/model/voxcpm2.py:42-42]().

### System Data Flow
The following diagram illustrates how data flows through these entities during inference.

**Inference Pipeline Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Text["Input Text"]
        RefWav["reference_wav_path"]
    end

    subgraph "Language Modeling Stage"
        Tokenizer["LlamaTokenizerFast"]
        BaseLM["base_lm (MiniCPMModel)"]
        ResLM["residual_lm (MiniCPMModel)"]
    end

    subgraph "Acoustic Generation Stage"
        LocEnc["feat_encoder (VoxCPMLocEnc)"]
        LocDiT["feat_decoder (UnifiedCFM/LocDiTV2)"]
        FSQ["fsq_layer (ScalarQuantizationLayer)"]
    end

    subgraph "Audio Synthesis Stage"
        VAE["audio_vae (AudioVAEV2)"]
        Output["48kHz Audio Output"]
    end

    Text --> Tokenizer
    Tokenizer --> BaseLM
    RefWav -- "16kHz" --> VAE
    VAE -- "Latents" --> LocEnc
    LocEnc -- "Projection" --> BaseLM
    BaseLM --> FSQ
    FSQ --> ResLM
    ResLM --> LocDiT
    LocDiT --> VAE
    VAE -- "Decode" --> Output

    style BaseLM stroke-width:2px
    style ResLM stroke-width:2px
    style LocDiT stroke-width:2px
```
**Sources:** [src/voxcpm/model/voxcpm2.py:157-236](), [README.md:37-50]().

---

## Training & Fine-tuning Terms

### CFG (Classifier-Free Guidance)
A technique used during inference to improve the alignment between the generated audio and the input text or voice design description.
*   **Parameter:** `cfg_value` (recommended range around 2.0) [README.md:110-110]().

### LoRA (Low-Rank Adaptation)
A parameter-efficient fine-tuning method supported for the LM, DiT, and projection layers to adapt the model to specific voices or styles.
*   **Config:** `LoRAConfig` [src/voxcpm/model/voxcpm2.py:138-152]().
*   **Application:** Implemented via `LoRALinear` and `apply_lora_to_named_linear_modules` [src/voxcpm/modules/layers/lora.py:9-131]().

### ZipEnhancer
An external denoising and enhancement model used to clean up reference audio (removing background noise, etc.) before it is used for cloning.
*   **Model ID:** `iic/speech_zipenhancer_ans_multiloss_16k_base` [scripts/train_voxcpm_finetune.py:183-185]().

### BatchProcessor
A utility class used during training to handle the preparation of audio and text features, including VAE encoding and sequence padding.
*   **Code Entity:** `BatchProcessor` [scripts/train_voxcpm_finetune.py:177-182]().

---

## Code Entity Mapping

This diagram maps natural language concepts to the specific Python classes and configuration objects used in the codebase.

**Concept to Code Mapping**
```mermaid
classDiagram
    class "Core Interface" {
        VoxCPM (core.py)
        generate()
        generate_streaming()
    }
    class "Model Backbone" {
        VoxCPM2Model (voxcpm2.py)
        MiniCPMModel (minicpm4/model.py)
    }
    class "Diffusion Engine" {
        UnifiedCFM (locdit.py)
        VoxCPMLocDiTV2 (locdit.py)
    }
    class "Configurations" {
        VoxCPMConfig (voxcpm2.py)
        LoRAConfig (voxcpm2.py)
        MiniCPM4Config (minicpm4/config.py)
    }
    class "Audio Processing" {
        AudioVAEV2 (audiovae.py)
        ScalarQuantizationLayer (scalar_quantization_layer.py)
    }

    "Core Interface" ..> "Model Backbone" : orchestrates
    "Model Backbone" ..> "Configurations" : initialized by
    "Model Backbone" ..> "Diffusion Engine" : contains
    "Model Backbone" ..> "Audio Processing" : uses for latents
```
**Sources:** [src/voxcpm/model/voxcpm2.py:157-165](), [src/voxcpm/modules/layers/scalar_quantization_layer.py:5-26](), [scripts/train_voxcpm_finetune.py:32-41]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **GQA** | Grouped Query Attention | Efficient attention mechanism used in the MiniCPM backbone. | [src/voxcpm/model/voxcpm2.py:104-104]() |
| **FSQ** | Finite Scalar Quantization | A quantization layer used to compress hidden representations between LM stages. | [src/voxcpm/modules/layers/scalar_quantization_layer.py:5-5]() |
| **RTF** | Real-Time Factor | Ratio of processing time to audio duration (e.g., 0.13 means 1s of audio takes 0.13s to generate). | [README.md:49-49]() |
| **muP** | Maximal Update Parameterization | A scaling method for stable training and transfer of hyperparameters across model sizes. | [src/voxcpm/model/voxcpm2.py:47-47]() |
| **LocEnc** | Local Encoder | The module responsible for encoding local audio features. | [src/voxcpm/modules/locenc.py:1-10]() |

**Sources:** [src/voxcpm/model/voxcpm2.py:1-200](), [README.md:1-60]().