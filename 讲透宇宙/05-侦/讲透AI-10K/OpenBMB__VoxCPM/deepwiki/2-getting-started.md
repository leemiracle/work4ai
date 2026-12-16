<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 2 Getting Started · fetched 2026-11-19 -->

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

