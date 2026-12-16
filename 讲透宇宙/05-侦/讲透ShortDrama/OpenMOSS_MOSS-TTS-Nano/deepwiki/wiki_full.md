# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- assets/images/concept.png

</details>



MOSS-TTS-Nano is an open-source, multilingual, "tiny" speech generation model developed by [MOSI.AI](https://mosi.cn/#hero) and the [OpenMOSS team](https://www.open-moss.com/) [README.md:29-29](). With only **0.1 billion parameters**, it is specifically engineered for real-time performance on commodity hardware, including 4-core CPUs, without requiring a GPU [README.md:29-30, 89-89, 94-94]().

The system employs a pure autoregressive pipeline consisting of a discrete **Audio Tokenizer** and a **Large Language Model (LLM)** to produce high-fidelity, 48 kHz stereo audio [README.md:85-92]().

## Key Capabilities

*   **Efficiency**: 0.1B parameter LLM footprint designed for low-latency streaming [README.md:89-93]().
*   **High Fidelity**: Native support for **48 kHz, 2-channel (stereo)** output [README.md:90-90]().
*   **Multilingual**: Supports 20 languages, including Chinese, English, Japanese, and several European languages [README.md:104-113]().
*   **Zero-Shot Voice Cloning**: Capability to mimic a speaker's voice using a short reference audio clip (Voice Clone mode) [README.md:146-154]().
*   **Long-form Synthesis**: Automatic chunking logic to handle extended text inputs [README.md:95-95]().
*   **ONNX Support**: A standalone ONNX CPU version is available, delivering nearly **2x** the processing efficiency of the PyTorch original [README.md:47-47, 170-171]().

## System Components

The MOSS-TTS-Nano ecosystem is divided into three primary functional layers: the neural architecture, the runtime service, and the application interfaces.

### 1. Neural Pipeline
The core of the system is a two-stage process. First, the **MOSS-Audio-Tokenizer-Nano** (based on the **Cat** architecture) converts audio into discrete tokens using 16-codebook **RVQ** (Residual Vector Quantization) [README.md:46-46, 92-92](). Second, a transformer-based LLM predicts these audio tokens based on text input.

### 2. Runtime Orchestration
The `NanoTTSService` class acts as the central controller in the PyTorch stack, managing model loading, hardware device selection (CPU/CUDA), and synthesis modes [README.md:158-163](). For ONNX-based deployments, the `OnnxTtsRuntime` provides a high-performance alternative [README.md:47-47]().

### 3. Text Processing
Input text undergoes a "sandwich" normalization pipeline (Robust Pre-processing → WeTextProcessing → Robust Post-processing) to ensure that URLs, abbreviations, and mixed-language scripts are correctly formatted for the TTS engine [README_zh.md:130-144]().

For a deeper dive into these components, see [System Architecture](#1.1) and [Key Concepts & Terminology](#1.2).

## High-Level Data Flow

The following diagram illustrates the path from raw text input to the final audio waveform, mapping conceptual stages to specific code entities.

### Text-to-Audio Pipeline
```mermaid
graph LR
    subgraph ["Input_Space"]
        A["Raw_Text"]
        B["Reference_Audio_wav"]
    end

    subgraph ["Processing_Space"]
        C["prepare_tts_request_texts"]
        D["NanoTTSService_synthesize"]
        E["MOSS_Audio_Tokenizer_Nano"]
    end

    subgraph ["Output_Space"]
        F["48kHz_Stereo_Waveform"]
    end

    A --> C
    C --> D
    B --> E
    E --> D
    D --> F
```
Sources: [README.md:85-102](), [README.md:150-154]()

### System Entity Map
This diagram bridges the high-level functional blocks with the primary entry points and classes found in the codebase.

```mermaid
graph TD
    subgraph ["User_Interfaces"]
        CLI["moss_tts_nano_cli_py"]
        WEB["app_py_FastAPI"]
        SCR["infer_py"]
        ONX["infer_onnx_py"]
    end

    subgraph ["Core_Runtime"]
        SVC["NanoTTSService"]
        ORT["OnnxTtsRuntime"]
        WUP["WarmupManager"]
    end

    subgraph ["Neural_Models"]
        LLM["AutoModelForCausalLM"]
        TOK["MOSS_Audio_Tokenizer_Nano"]
        G_DATA["moss_tts_global_shared_data"]
    end

    CLI --> SVC
    WEB --> SVC
    SCR --> SVC
    ONX --> ORT
    
    SVC --> LLM
    SVC --> TOK
    ORT --> G_DATA
    WEB --> WUP
```
Sources: [README.md:47-47](), [README.md:66-72](), [README.md:158-163]()

## Related Pages
*   **[System Architecture](#1.1)**: Details on the Cat/RVQ tokenizer and the autoregressive LLM logic.
*   **[Key Concepts & Terminology](#1.2)**: Definitions for streaming budgets, chunked cloning, and normalization rules.

Sources: [README.md:29-102](), [README.md:170-171]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- assets/images/arch_moss_audio_tokenizer_nano.png
- assets/images/arch_moss_tts_nano.png

</details>



MOSS-TTS-Nano implements a two-stage autoregressive pipeline designed for high-fidelity, low-latency speech synthesis. The system bypasses traditional acoustic features (like mel-spectrograms) in favor of a unified discrete token space where text and audio are treated as a continuous sequence for a Large Language Model (LLM).

## Two-Stage Pipeline Overview

The architecture consists of two primary components:
1.  **Audio Tokenizer (Cat/RVQ):** A neural codec that compresses 48 kHz stereo audio into discrete tokens and reconstructs waveforms from those tokens.
2.  **Autoregressive LLM:** A 0.1B parameter Transformer that predicts the next audio token given a sequence of text and prompt audio tokens.

### Data Flow: Text to 48 kHz Stereo

The synthesis process follows a strictly defined data flow from raw string input to the final audio buffer:

1.  **Text Normalization:** Raw text is processed through a "sandwich" pipeline (Pre-processing → WeTextProcessing → Post-processing) to convert symbols, numbers, and abbreviations into spoken forms.
2.  **Tokenization:** 
    *   Text is converted into subword tokens using a standard tokenizer.
    *   Reference audio (for voice cloning) is converted into discrete tokens by the `AudioTokenizer` [moss_tts_nano_runtime.py:156]().
3.  **Prompt Construction:** Text tokens and audio tokens are concatenated. In `voice_clone` mode, the model receives reference audio tokens followed by the target text tokens.
4.  **Autoregressive Generation:** The LLM predicts audio tokens frame-by-frame. In streaming mode, these are emitted as they are generated.
5.  **Waveform Reconstruction:** The `AudioTokenizer` decodes the predicted tokens back into a 48 kHz stereo waveform [README_zh.md:87-90]().

**Sources:** [README.md:85-96](), [README_zh.md:82-93](), [moss_tts_nano_runtime.py:150-162]()

---

## Audio Tokenizer (Cat/RVQ)

The **MOSS-Audio-Tokenizer-Nano** is a "Causal Audio Tokenizer with Transformer" (Cat). Unlike traditional CNN-based codecs (e.g., EnCodec), it uses a transformer-only architecture to maintain causal consistency, which is critical for streaming.

| Feature | Specification |
| :--- | :--- |
| **Architecture** | Causal Transformer (No CNN) |
| **Sample Rate** | 48 kHz |
| **Channels** | 2 (Stereo) |
| **Token Frequency** | 12.5 Hz |
| **Quantization** | Residual Vector Quantization (RVQ) with 16 codebooks |
| **Bitrate** | 0.125 kbps to 2 kbps |

The tokenizer is implemented as a standalone model loaded via `AutoModel` [moss_tts_nano_runtime.py:15-18](). It maps high-resolution audio to a discrete latent space that the LLM can process.

**Sources:** [README.md:46-47](), [README_zh.md:43-44](), [moss_tts_nano_runtime.py:130-145]()

---

## LLM & Token Unification

The core of MOSS-TTS-Nano is a **0.1B parameter Transformer** [README.md:29](). It operates on a unified vocabulary that includes both text tokens and audio tokens.

### Unified Token Space
The model treats audio tokens as a "language" of sound. By interleaving these tokens in the context window, the model learns the cross-modal relationship between phonemes (text) and acoustic realizations (audio tokens).

### Inference Modes
The `NanoTTSService` class [moss_tts_nano_runtime.py:130]() manages the two primary generation modes:
*   **Voice Clone:** Uses a short reference audio clip to condition the speaker identity for new text.
*   **Continuation:** Extends an existing audio-text sequence seamlessly.

### Hardware Optimization
The runtime dynamically selects the best attention backend for the hardware:
*   **flash_attention_2:** Used on NVIDIA GPUs with `fp16` or `bf16` [moss_tts_nano_runtime.py:165-168]().
*   **sdpa:** Scaled Dot Product Attention (PyTorch native) for general acceleration.
*   **eager:** Standard PyTorch implementation for maximum compatibility.

**Sources:** [moss_tts_nano_runtime.py:150-188](), [README.md:66-77](), [README.md:89-94]()

---

## System Component Diagram

The following diagram illustrates the relationship between the high-level system components and the specific classes/files in the codebase.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Input Layer"
        A["Raw Text String"] --> B["text_normalization_pipeline.py"]
        C["Reference Audio (.wav)"] --> D["AudioTokenizer (Cat)"]
    end

    subgraph "Core Runtime (moss_tts_nano_runtime.py)"
        B --> E["NanoTTSService.synthesize()"]
        D --> E
        E --> F["LLM (AutoModelForCausalLM)"]
    end

    subgraph "Output Layer"
        F --> G["Audio Token Stream"]
        G --> H["AudioTokenizer.decode()"]
        H --> I["48 kHz Stereo Waveform"]
    end

    style F stroke-width:4px
    style E stroke-width:4px
```
**Sources:** [moss_tts_nano_runtime.py:130-156](), [README.md:66-73](), [README.md:99-102]()

---

## Detailed Data Flow

This sequence diagram details the internal calls made during a synthesis request, highlighting how the `NanoTTSService` orchestrates the model components.

### Synthesis Sequence
```mermaid
sequenceDiagram
    participant U as User/App
    participant S as NanoTTSService
    participant T as AudioTokenizer
    participant M as LLM (Transformer)

    U->>S: synthesize(text, prompt_audio)
    Note over S: resolve_device() & resolve_dtype()
    S->>T: encode(prompt_audio)
    T-->>S: prompt_tokens
    Note over S: Construct Input Sequence (Prompt + Text)
    loop Autoregressive Generation
        S->>M: forward(sequence)
        M-->>S: next_audio_token
    end
    S->>T: decode(generated_tokens)
    T-->>S: raw_waveform (Tensor)
    S->>S: waveform_to_numpy()
    S-->>U: Final Audio (.wav/pcm)
```
**Sources:** [moss_tts_nano_runtime.py:68-100](), [moss_tts_nano_runtime.py:150-162](), [README_zh.md:90-93]()

---

# Page: Key Concepts & Terminology

# Key Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- assets/images/evaluation_fig_moss_audio_tokenizer.png
- assets/images/evaluation_table_moss_audio_tokenizer_nano.png

</details>



This page defines the core technical concepts, domain-specific terminology, and architectural components of the MOSS-TTS-Nano system. It provides a bridge between high-level speech synthesis theory and the specific implementation details found in the codebase.

## Core Architecture & Components

MOSS-TTS-Nano is built on a two-stage autoregressive pipeline that unifies text and audio into a single token space.

### Cat Architecture
The **Cat** (**C**ausal **A**udio **T**okenizer with **T**ransformer) is a CNN-free audio tokenizer architecture composed entirely of causal Transformer blocks [README.md:85-87](). Unlike traditional tokenizers that use convolutional encoders, Cat relies on the self-attention mechanism to compress 48 kHz stereo audio into a discrete token stream [README.md:89-92]().

### RVQ (Residual Vector Quantization)
To represent continuous audio signals as discrete tokens, the system uses **Residual Vector Quantization**. MOSS-Audio-Tokenizer-Nano utilizes 16 codebooks [README.md:46-47](). Each codebook captures the "residual" error left by the previous one, allowing for variable bitrates and high-fidelity reconstruction.

### LLM Backbone
The primary synthesis engine is a **0.1B parameter Large Language Model** [README.md:29-30](). It is responsible for predicting the next audio tokens based on a prefix of text tokens and optional prompt audio tokens [README.md:85-87]().

**System Data Flow: From Text to Audio Tokens**
The following diagram illustrates how the code entities interact to transform input into discrete tokens.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Input Text"]
        B["Prompt Audio (WAV)"]
    end

    subgraph "CodeEntitySpace_Inference"
        C["NanoTTSService.synthesize()"]
        D["AutoModelForCausalLM"]
        E["AudioTokenizer"]
        F["WeTextProcessingManager"]
    end

    A --> F
    F -- "Normalized Text" --> C
    B -- "Reference Tokens" --> E
    E --> C
    C --> D
    D -- "Predicted Tokens" --> E
    E -- "48kHz Waveform" --> G["Output Audio"]
```
Sources: [README.md:85-93](), [README.md:151-153]()

---

## Inference Modes

MOSS-TTS-Nano supports two primary modes of operation, typically handled by the runtime layer.

| Mode | Description |
| :--- | :--- |
| **Voice Clone** | Zero-shot speaker mimicry using a short (e.g., 5s) reference audio [README.md:66-67](). |
| **Continuation** | Extending an existing audio-text pair (useful for maintaining prosody) [README.md:148-150](). |

### Chunked Voice Cloning
For long input texts that exceed the model's context window, the system implements **chunked voice cloning** [README.md:95-95](). The text is split into manageable segments, and each segment is synthesized using the same reference prompt to maintain speaker consistency across the entire output.

---

## Streaming & Real-time Execution

### Streaming Inference
Streaming inference allows the system to return audio chunks before the entire generation is finished, significantly reducing **Time To First Byte (TTFB)** [README.md:93-93]().

*   **Lead Seconds:** A mechanism to track the buffer of generated audio to prevent playback underruns during network delivery.
*   **Ramp-up Logic:** The system uses an adaptive frame budget (e.g., 4→6→8→12 frames) to quickly produce the initial audio while stabilizing for long-term generation.

### Hardware Targets & Attention Backends
The runtime automatically resolves the best hardware configuration based on the environment.

*   **CPU Friendly:** Optimized to run on a 4-core CPU [README.md:94-94]().
*   **ONNX CPU Version:** A specialized backend that removes the PyTorch dependency, offering nearly 2x processing efficiency on architectures like Apple M4 [README.md:47-47]().
*   **Attention Implementations:**
    *   `flash_attention_2`: High-performance backend for NVIDIA GPUs.
    *   `sdpa`: Scaled Dot Product Attention (PyTorch native).
    *   `eager`: Standard manual attention implementation.

**Hardware & Model Loading Logic**
```mermaid
graph LR
    subgraph "RuntimeInitialization"
        direction TB
        RD["resolve_device"]
        RT["resolve_dtype"]
        RA["resolve_attn_implementation"]
    end

    subgraph "ModelManagement"
        NS["NanoTTSService"]
        LM["AutoModelForCausalLM"]
        TK["AudioTokenizer"]
    end

    RD --> NS
    RT --> NS
    RA --> NS
    NS -- "Lazy Loading" --> LM
    NS -- "Preload" --> TK
```
Sources: [README.md:89-96](), [README.md:47-47]()

---

## Text Normalization Pipeline

The system uses a multi-stage pipeline to prepare raw text for the LLM, ensuring that non-semantic tokens (URLs, Markdown, etc.) do not degrade speech quality.

### WeTextProcessing
An external library used for semantic text normalization (TN). It handles complex rules for numbers, dates, and currency. In MOSS-TTS-Nano, it is recommended to install this via Conda to handle the `pynini` dependency [README.md:134-142]().

### Robust Normalizer
A custom "non-semantic" cleaning layer that prepares text before it reaches the semantic normalization stage.
*   **Protected Spans:** Tokens like URLs, emails, and file paths are identified and "protected" so they are not broken apart by subsequent normalization steps.
*   **Structural Punctuation:** Converts brackets and CJK structural markers into standard quotes or pauses.

### CJK/Latin Detection
The pipeline detects if the input is primarily Chinese (`zh`), English (`en`), or other supported languages (20 total) to determine which normalization rules and model prefixes to apply [README.md:106-113]().

Sources: [README.md:108-113](), [README.md:134-144]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- pyproject.toml
- requirements.txt

</details>



This page provides a practical guide for setting up and running **MOSS-TTS-Nano** locally. MOSS-TTS-Nano is designed for high-efficiency, multilingual speech generation with a small footprint (0.1B parameters), making it suitable for both GPU and CPU-only environments [README.md:29-30]().

The project offers three primary ways to interact with the model:
1.  **CLI**: A packaged command-line interface for quick generation and serving.
2.  **Web UI**: A FastAPI-based browser interface for interactive testing.
3.  **Python Script**: Direct inference via `infer.py` for integration or custom experimentation.

## Installation & Dependencies

MOSS-TTS-Nano requires **Python 3.10+** [pyproject.toml:10](). The environment setup involves installing core deep learning libraries (`torch`, `transformers`) and specialized text processing tools.

### Core Installation Steps
The recommended approach is to install the repository in editable mode. This registers the `moss-tts-nano` command to your shell [README.md:96-98]().

```bash
git clone https://github.com/OpenMOSS/MOSS-TTS-Nano.git
cd MOSS-TTS-Nano
pip install -r requirements.txt
pip install -e .
```

### Key Dependencies
*   **Torch & Torchaudio (v2.7.0)**: Core tensor operations and audio I/O [pyproject.toml:19-20]().
*   **Transformers (v4.57.1)**: Used to load the LLM backbone via `AutoModelForCausalLM` [pyproject.toml:21]().
*   **WeTextProcessing**: Handles complex text normalization (e.g., numbers, dates) [requirements.txt:10]().
*   **FastAPI & Uvicorn**: Powers the web server and REST API [pyproject.toml:16,22]().
*   **ONNX Runtime**: Required for the high-efficiency CPU backend [pyproject.toml:23]().

For a detailed breakdown of environment configuration and manual dependency resolution (e.g., `pynini`), see **[Installation & Dependencies](#2.1)**.

**Sources:** [README.md:101-120](), [pyproject.toml:14-23](), [requirements.txt:1-11]()

---

## Model Weight Acquisition

MOSS-TTS-Nano utilizes two distinct model components that are automatically downloaded from Hugging Face by default:

| Component | Default Path (Hugging Face) | Role |
| :--- | :--- | :--- |
| **LLM Backbone** | `OpenMOSS-Team/MOSS-TTS-Nano` | Predicts audio tokens from text and prompt [moss_tts_nano/defaults.py:10]() |
| **Audio Tokenizer** | `OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano` | Encodes/Decodes raw audio into discrete tokens [moss_tts_nano/defaults.py:11]() |

These paths are defined as constants in the codebase and can be overridden via CLI flags or script arguments [moss_tts_nano/defaults.py:10-11]().

**Sources:** [moss_tts_nano/defaults.py:6-11](), [README.md:99]()

---

## Quick Start: Running Inference

### CLI Usage
The `moss-tts-nano` command is the entry point for most users. It provides two sub-commands: `generate` for one-off synthesis and `serve` for launching the API/Web UI [pyproject.toml:31-32]().

**Example: Voice Cloning via CLI**
```bash
moss-tts-nano generate \
  --prompt-speech assets/audio/zh_1.wav \
  --text "Hello, this is a test of MOSS-TTS-Nano."
```
For a full reference of flags like `--device`, `--dtype`, and `--mode`, see **[CLI Usage (moss-tts-nano)](#2.2)**.

### Web Interface
To launch the interactive browser-based demo, run:
```bash
python app.py
```
This starts a server at `http://127.0.0.1:18083` [README.md:138-141](). The web UI allows you to select voice presets from the `assets/audio/` directory and perform streaming synthesis.

### Direct Script Inference
For developers who prefer a single-file entry point without package installation, `infer.py` provides a direct interface [README.md:121-126]().

**Example: Script-based Inference**
```bash
python infer.py --text "Text to synthesize" --prompt-audio-path assets/audio/en_1.wav
```
For details on argument parsing and output handling in the script, see **[Script-based Inference (infer.py)](#2.3)**.

---

## System Flow Overview

The following diagrams illustrate how user inputs translate into code entities and the subsequent data flow during a "Getting Started" session.

### Interface to Code Entity Mapping
This diagram bridges the natural language commands to the specific Python modules and entry points defined in the codebase.

```mermaid
graph TD
    User["User Interaction"] -- "Command: moss-tts-nano" --> CLI["moss_tts_nano/cli.py"]
    User -- "Command: python app.py" --> App["app.py"]
    User -- "Command: python infer.py" --> Infer["infer.py"]

    CLI -- "subcommand: generate" --> Service["NanoTTSService (moss_tts_nano_runtime.py)"]
    CLI -- "subcommand: serve" --> App
    App -- "FastAPI Endpoints" --> Service
    Infer -- "Direct Call" --> Service

    subgraph "Core Logic"
        Service
    end
```
**Sources:** [pyproject.toml:31-46](), [README.md:121-165]()

### Quick Start Execution Flow
This diagram shows the sequence of operations when a user runs the basic "Voice Clone" example using the PyTorch runtime.

```mermaid
sequenceDiagram
    participant U as User (CLI/Script)
    participant R as Runtime (NanoTTSService)
    participant T as Tokenizer (MOSS-Audio-Tokenizer)
    participant L as LLM (MOSS-TTS-Nano)

    U->>R: provide --text and --prompt-speech
    R->>T: Load weights from OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano
    R->>L: Load weights from OpenMOSS-Team/MOSS-TTS-Nano
    R->>T: Encode prompt audio to tokens
    R->>L: Generate new audio tokens (Autoregressive)
    L-->>R: Audio Token Stream
    R->>T: Decode tokens to 48kHz Waveform
    R->>U: Save to generated_audio/infer_output.wav
```
**Sources:** [README.md:121-131](), [moss_tts_nano/defaults.py:8-11](), [moss_tts_nano_runtime.py:1-50]()

**Sources:**
*   `README.md`: Overall setup instructions and feature list.
*   `pyproject.toml`: Dependency list and CLI entry points.
*   `moss_tts_nano/defaults.py`: Default model paths and directories.
*   `requirements.txt`: Explicit version requirements for libraries.
*   `moss_tts_nano/cli.py`: CLI implementation logic.

---

# Page: Installation & Dependencies

# Installation & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- pyproject.toml
- requirements.txt

</details>



MOSS-TTS-Nano is designed for a lightweight footprint, requiring a specific set of dependencies to enable its 0.1B parameter autoregressive pipeline to run efficiently on both CPU and GPU. This page covers the environment setup, core dependencies, and optional acceleration backends.

## 1. Environment Setup

The recommended installation method is via a clean Python environment (3.10 or higher) using the project's editable mode. This registers the `moss-tts-nano` CLI command for system-wide access within the environment [pyproject.toml:10-32]().

### Standard Installation

```bash
# 1. Create and activate environment
conda create -n moss-tts-nano python=3.10 -y
conda activate moss-tts-nano

# 2. Clone repository
git clone https://github.com/OpenMOSS/MOSS-TTS-Nano.git
cd MOSS-TTS-Nano

# 3. Install base dependencies
pip install -r requirements.txt

# 4. Install project in editable mode
pip install -e .
```
Sources: [README.md:144-153](), [pyproject.toml:1-32]()

### Special Handling for WeTextProcessing
`WeTextProcessing` is critical for Chinese text normalization but requires `pynini`, which can be difficult to build from source on some systems. If the standard `pip install` fails, the following sequence is recommended:

```bash
conda install -c conda-forge pynini=2.1.6.post1 -y
pip install git+https://github.com/WhizZest/WeTextProcessing.git
```
Sources: [README.md:155-160](), [requirements.txt:10]()

---

## 2. Core Dependencies

The system relies on several key libraries to manage the data flow from raw text to 48 kHz stereo audio.

| Dependency | Purpose | File Reference |
|:---|:---|:---|
| `torch` (2.7.0) | Core tensor operations and model execution. | [pyproject.toml:19]() |
| `transformers` (4.57.1) | Loading the LLM backbone via `AutoModelForCausalLM`. | [pyproject.toml:21]() |
| `torchaudio` (2.7.0) | Audio I/O and RVQ/Tokenizer operations. | [pyproject.toml:20]() |
| `WeTextProcessing` | Semantic text normalization (dates, numbers, currency). | [requirements.txt:10]() |
| `fastapi` & `uvicorn` | Web server and API hosting for `app.py`. | [pyproject.toml:16-22]() |
| `soundfile` | Writing output `.wav` files in `infer.py`. | [requirements.txt:11]() |
| `onnxruntime` | Execution backend for the standalone ONNX version. | [pyproject.toml:23]() |

Sources: [pyproject.toml:14-24](), [requirements.txt:1-12]()

---

## 3. Implementation Data Flow

The installation sets up a pipeline where text is normalized, converted to tokens, processed by a transformer, and finally decoded into audio.

### System Entity Mapping: Text to Audio
This diagram maps the natural language processing stages to the specific code entities established during installation.

```mermaid
graph TD
    subgraph "Text_Space"
        Input["Raw Text String"]
        Normalizer["tts_robust_normalizer_single_script.py"]
        WeText["WeTextProcessingManager"]
    end

    subgraph "Code_Entity_Space"
        Pipeline["text_normalization_pipeline.py"]
        Service["NanoTTSService (moss_tts_nano_runtime.py)"]
        LLM["transformers.AutoModelForCausalLM"]
        Tokenizer["Audio Tokenizer (Cat/RVQ)"]
    end

    Input --> Pipeline
    Pipeline --> Normalizer
    Pipeline --> WeText
    WeText --> Service
    Service --> LLM
    LLM --> Tokenizer
    Tokenizer --> Output["48kHz Stereo Waveform"]
```
Sources: [text_normalization_pipeline.py:1-40](), [moss_tts_nano_runtime.py:1-100](), [README.md:85-96]()

---

## 4. Hardware & Acceleration Backends

MOSS-TTS-Nano supports multiple attention backends to optimize performance based on the installed environment.

### Attention Implementation Selection
The runtime automatically selects the best available attention mechanism during model initialization in `NanoTTSService`.

| Backend | Requirement | Description |
|:---|:---|:---|
| `flash_attention_2` | `flash-attn` package + NVIDIA GPU | Highest performance for long-text synthesis. |
| `sdpa` | `torch >= 2.0` | Scaled Dot Product Attention (Standard PyTorch optimization). |
| `eager` | None | Baseline implementation for older hardware or specific debugging. |

### CPU Threading and ONNX Acceleration
For CPU-based inference, the system manages performance via `torch.set_num_threads()`. Additionally, the project includes an ONNX backend that provides nearly 2x efficiency over PyTorch on CPU targets.

```mermaid
graph LR
    subgraph "Hardware_Target"
        CPU["CPU (4-core+)"]
        GPU["NVIDIA GPU"]
    end

    subgraph "Optimization_Layer"
        Threads["torch.set_num_threads"]
        ORT["onnxruntime"]
        FA2["flash-attn (Optional)"]
        SDPA["PyTorch SDPA"]
    end

    CPU --> Threads
    CPU --> ORT
    GPU --> FA2
    GPU --> SDPA
    
    Threads --> Service["NanoTTSService"]
    ORT --> ONNX_Runtime["OnnxTtsRuntime"]
    FA2 --> Service
    SDPA --> Service
```
Sources: [README.md:47-50](), [pyproject.toml:19-23](), [moss_tts_nano_runtime.py:1-200]()

---

## 5. Package Structure Internals

The `pip install -e .` command utilizes the `pyproject.toml` configuration to map internal modules and provide the `moss-tts-nano` command.

*   **`moss_tts_nano`**: The core package containing `cli.py` and `defaults.py` [pyproject.toml:35]().
*   **`moss-tts-nano`**: The console script entry point mapped to `moss_tts_nano.cli:main` [pyproject.toml:32]().
*   **Top-level Modules**: Several scripts are registered as modules to support direct execution and import [pyproject.toml:36-46]():
    *   `app.py` / `app_onnx.py`: Web server implementations.
    *   `infer.py` / `infer_onnx.py`: CLI inference entrypoints.
    *   `moss_tts_nano_runtime.py`: Core PyTorch runtime service.
    *   `onnx_tts_runtime.py` / `ort_cpu_runtime.py`: ONNX-specific runtimes.
    *   `text_normalization_pipeline.py`: Text preprocessing orchestration.

Sources: [pyproject.toml:31-47](), [README.md:144-153]()

---

# Page: CLI Usage (moss-tts-nano)

# CLI Usage (moss-tts-nano)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- moss_tts_nano/cli.py

</details>



The `moss-tts-nano` command-line interface provides a unified entry point for both batch audio generation and web service deployment. It is installed as a console script via `pip install -e .` [README.md:111-112](), mapping to the `moss_tts_nano.cli:main` function [moss_tts_nano/__main__.py:3-7]().

## Overview of CLI Structure

The CLI uses a sub-command architecture built on `argparse` [moss_tts_nano/cli.py:13-18](). It acts as a wrapper that resolves default paths and forwards arguments to the underlying core scripts: `infer.py` (or `infer_onnx.py`) for generation and `app.py` (or `app_onnx.py`) for serving [moss_tts_nano/cli.py:135-210]().

### Data Flow and Code Entity Mapping

The following diagram illustrates how the CLI sub-commands interface with the core logic and the choice between PyTorch and ONNX backends.

**CLI Execution Flow**
```mermaid
graph TD
    subgraph "CLI Entrypoint"
        A["moss-tts-nano (console_script)"] --> B["moss_tts_nano.cli:main"]
        B --> C{"Sub-command?"}
    end

    subgraph "Generate Command"
        C -- "generate" --> D["_run_generate()"]
        D --> E{"Backend?"}
        E -- "pytorch" --> F1["infer.py:main()"]
        E -- "onnx" --> F2["infer_onnx.py:main()"]
        F1 --> G1["NanoTTSService.synthesize()"]
        F2 --> G2["OnnxTtsRuntime.synthesize()"]
    end

    subgraph "Serve Command"
        C -- "serve" --> H["_run_serve()"]
        H --> I{"Backend?"}
        I -- "pytorch" --> J1["app.py:main()"]
        I -- "onnx" --> J2["app_onnx.py:main()"]
    end

    subgraph "Defaults & Assets"
        K["moss_tts_nano.defaults"] -.-> D
        K -.-> H
    end
```
**Sources:** [moss_tts_nano/cli.py:13-132](), [moss_tts_nano/__main__.py:1-7](), [moss_tts_nano/defaults.py:6-11]()

---

## Sub-command: `generate`

The `generate` command is used for one-off synthesis of text into speech. It supports two primary inference modes: `voice_clone` (default) and `continuation` [moss_tts_nano/cli.py:58-62]().

### Primary Arguments

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--backend` | `pytorch` | Inference backend: `pytorch` or `onnx` [moss_tts_nano/cli.py:25-29](). |
| `--text` | None | String of text to synthesize. Mutually exclusive with `--text-file`. |
| `--text-file` | None | Path to a UTF-8 text file for synthesis [moss_tts_nano/cli.py:54-56](). |
| `--prompt-speech` | None | Path to the reference audio for voice cloning [moss_tts_nano/cli.py:63-70](). |
| `--mode` | `voice_clone` | `voice_clone` for zero-shot mimicry or `continuation` to extend a prompt. |
| `--output` | `.../moss_tts_nano_output.wav` | Destination path for the generated `.wav` file [moss_tts_nano/cli.py:48-53](). |

### Sampling & Hardware Parameters

The CLI exposes fine-grained control over the autoregressive generation process [moss_tts_nano/cli.py:100-124]():

*   **Model Config**: `--checkpoint` (PT) or `--onnx-model-dir` (ONNX) allow overriding model sources [moss_tts_nano/cli.py:30-46]().
*   **Hardware**: `--device` (auto/cpu/cuda), `--dtype` (auto/float32/float16/bfloat16), and `--cpu-threads` (ONNX only) [moss_tts_nano/cli.py:81-93]().
*   **Sampling**: Includes `--text-temperature`, `--text-top-p`, `--audio-temperature`, `--audio-top-p`, and `--audio-repetition-penalty` (default 1.2).
*   **ONNX Specific**: `--sample-mode` (greedy/fixed/full) and `--realtime-streaming-decode` (0/1) [moss_tts_nano/cli.py:103-116]().
*   **Text Processing**: `--enable-wetext-processing` enables the `WeTextProcessing` frontend for better normalization [moss_tts_nano/cli.py:126-129]().

### Example Invocations

**Basic Voice Cloning (PyTorch):**
```bash
moss-tts-nano generate \
  --prompt-speech assets/audio/zh_1.wav \
  --text "欢迎使用 MOSS-TTS-Nano。"
```
[README.md:148-151]()

**High-Efficiency Inference (ONNX):**
```bash
moss-tts-nano generate \
  --backend onnx \
  --prompt-speech assets/audio/en_1.wav \
  --text "This is running on the ONNX backend." \
  --sample-mode fixed
```
[moss_tts_nano/cli.py:25-29](), [moss_tts_nano/cli.py:103-107]()

**Sources:** [moss_tts_nano/cli.py:20-135](), [README.md:143-158]()

---

## Sub-command: `serve`

The `serve` command launches a FastAPI-based web server that provides both a browser-based UI and a REST API [README.md:159-166]().

### Configuration Flags

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--backend` | `pytorch` | Choice of `pytorch` or `onnx` server implementation [moss_tts_nano/cli.py:142-146](). |
| `--host` | `localhost` | Network interface to bind the server to [moss_tts_nano/cli.py:201](). |
| `--port` | `18083` | Port for the web interface [moss_tts_nano/cli.py:202](). |
| `--attn-implementation` | `auto` | PT Backend only: `sdpa`, `flash_attention_2`, or `eager` [moss_tts_nano/cli.py:177-181](). |
| `--execution-provider` | `cpu` | ONNX Backend only: `cpu` or `cuda` [moss_tts_nano/cli.py:189-194](). |

### Implementation Detail: Backend Dispatch

The CLI handles the branching logic to call either the PyTorch `app.py` or the ONNX `app_onnx.py` based on the `--backend` flag [moss_tts_nano/cli.py:198-210]().

**Server Component Interaction**
```mermaid
graph LR
    subgraph "moss-tts-nano serve"
        S["cli.py:_run_serve"] --> BRANCH{"Backend?"}
        BRANCH -- "pytorch" --> APP_PT["app.py:main"]
        BRANCH -- "onnx" --> APP_ONNX["app_onnx.py:main"]
    end

    subgraph "Runtime Adapters"
        APP_PT --> NS["NanoTTSService"]
        APP_ONNX --> ONS["OnnxNanoTTSServiceAdapter"]
    end

    subgraph "Network"
        APP_PT --- UV1["Uvicorn (18083)"]
        APP_ONNX --- UV2["Uvicorn (18083)"]
    end
```
**Sources:** [moss_tts_nano/cli.py:137-210](), [README.md:159-166]()

---

## Default Paths & Constants

The CLI relies on `moss_tts_nano.defaults` to resolve paths relative to the package installation or repository root [moss_tts_nano/defaults.py:6-11]():

*   **`DEFAULT_CHECKPOINT_PATH`**: `"OpenMOSS-Team/MOSS-TTS-Nano"`
*   **`DEFAULT_AUDIO_TOKENIZER_PATH`**: `"OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano"`
*   **`DEFAULT_OUTPUT_DIR`**: Resolves to a `generated_audio` folder in the project root.

**Sources:** [moss_tts_nano/defaults.py:1-12]()

---

# Page: Script-based Inference (infer.py)

# Script-based Inference (infer.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The `infer.py` script serves as the primary direct Python entrypoint for MOSS-TTS-Nano. It provides a comprehensive command-line interface (CLI) for performing speech synthesis without requiring the FastAPI web server or the packaged `moss-tts-nano` command. It handles the end-to-end flow from argument parsing and hardware initialization to model loading and waveform generation.

## Entrypoint Workflow

The execution flow of `infer.py` follows a linear sequence of initialization, data preparation, and synthesis.

### 1. Argument Parsing & Configuration
The script uses `argparse` to define a wide array of parameters including model paths, inference modes, and sampling hyperparameters [infer.py:38-180](). It resolves default paths for the checkpoint and audio tokenizer from the project's global defaults [infer.py:11-15](), [moss_tts_nano/defaults.py:10-11]().

### 2. Device and Dtype Resolution
The script automatically determines the optimal execution environment:
*   **Device**: If set to `auto`, it checks for CUDA availability; otherwise, it defaults to CPU [infer.py:214-221]().
*   **Dtype**: If set to `auto`, it selects `bfloat16` for CUDA devices (if supported) and `float32` for CPU [infer.py:223-231]().

### 3. Model Loading
The model is loaded using the Hugging Face `transformers` library.
*   **Main LLM**: Loaded via `AutoModelForCausalLM.from_pretrained()` using the resolved device and dtype [infer.py:237-244]().
*   **Audio Tokenizer**: The script initializes the tokenizer specified by `--audio-tokenizer-pretrained-name-or-path`, defaulting to the path in `DEFAULT_AUDIO_TOKENIZER_PATH` [infer.py:61-64](), [infer.py:19-19]().

### 4. Text Normalization
Before synthesis, input text is processed through the `text_normalization_pipeline`. This involves:
*   Loading the `WeTextProcessingManager` if enabled via `--enable-wetext-processing` [infer.py:143-155](), [infer.py:246-248]().
*   Running `prepare_tts_request_texts` to handle CJK/Latin detection and robust cleaning [infer.py:250-256]().

### 5. Synthesis Execution
The script utilizes the `NanoTTSService` (via the `synthesize` method) to perform the actual inference [infer.py:280-309](). It supports two primary modes:
*   **Voice Clone**: Requires a reference audio (`--prompt-audio-path`) and target text [infer.py:67-73]().
*   **Continuation**: Extends an existing audio-text pair or performs plain TTS [infer.py:67-73]().

### 6. Output Handling
The resulting waveform is converted to a NumPy array and saved as a 48 kHz stereo WAV file using the `soundfile` library [infer.py:313-321](). The default output location is `infer_output.wav` in the default output directory [infer.py:20-20]().

**Sources:** [infer.py:1-325](), [moss_tts_nano/defaults.py:1-12]()

## System Entity Map: Logic to Code

The following diagram maps the logical inference steps to the specific functions and classes defined in the codebase.

### Logic Flow to Code Entities
```mermaid
graph TD
    subgraph "Initialization"
        A["CLI Arguments"] --> B["parse_args()"]
        B --> C["set_logging()"]
    end

    subgraph "Model Management"
        D["AutoModelForCausalLM"] --> E["LLM Instance"]
        F["Audio Tokenizer Path"] --> G["Tokenizer Instance"]
    end

    subgraph "Synthesis Core"
        H["synthesize()"] --> I["NanoTTSService"]
        I --> J["voice_clone mode"]
        I --> K["continuation mode"]
    end

    B -- "Resolved Paths" --> D
    B -- "Text/Files" --> L["prepare_tts_request_texts()"]
    L -- "Normalized Text" --> H
    E -- "Model Object" --> I
    G -- "Tokenizer Object" --> I
    J -- "Waveform" --> M["soundfile.write()"]
    K -- "Waveform" --> M
```
**Sources:** [infer.py:38-180](), [infer.py:237-244](), [infer.py:280-309](), [text_normalization_pipeline.py:16-16]()

## Data Flow: Text to Waveform

The diagram below illustrates how data moves through the script, from raw user input to the final audio file.

### Inference Data Pipeline
```mermaid
flowchart LR
    subgraph "Input Space"
        T["Raw Text / --text"]
        A["Ref Audio / --prompt-audio-path"]
    end

    subgraph "Normalization (text_normalization_pipeline.py)"
        N["prepare_tts_request_texts"]
        W["WeTextProcessingManager"]
    end

    subgraph "Model Space (transformers)"
        M["AutoModelForCausalLM"]
        AT["Audio Tokenizer"]
    end

    subgraph "Output Space"
        WV["Waveform (NumPy)"]
        F["WAV File / --output-audio-path"]
    end

    T --> N
    W <--> N
    N -- "Cleaned Tokens" --> M
    A -- "Prompt Tokens" --> AT
    AT -- "Latents" --> M
    M -- "Generated Tokens" --> AT
    AT -- "Decode" --> WV
    WV --> F
```
**Sources:** [infer.py:51-58](), [infer.py:75-83](), [infer.py:246-256](), [infer.py:313-321]()

## Sampling Parameters

The `infer.py` script exposes fine-grained control over the autoregressive generation process. These parameters are passed directly to the `synthesize` method of the underlying service [infer.py:280-309]().

| Parameter | Argument | Default | Description |
| :--- | :--- | :--- | :--- |
| **Temperature** | `--text-temperature` | 1.5 | Controls randomness in text token generation [infer.py:130-130](). |
| **Top-P** | `--text-top-p` | 1.0 | Nucleus sampling threshold for text tokens [infer.py:131-131](). |
| **Top-K** | `--text-top-k` | 50 | Limits text vocabulary to top K most likely tokens [infer.py:132-132](). |
| **Audio Temp** | `--audio-temperature` | 1.7 | Controls randomness in audio token generation [infer.py:133-133](). |
| **Audio Top-P** | `--audio-top-p` | 0.8 | Nucleus sampling threshold for audio tokens [infer.py:134-134](). |
| **Repetition Penalty** | `--audio-repetition-penalty` | 1.0 | Penalizes repeated audio tokens to reduce artifacts [infer.py:137-141](). |
| **Max Frames** | `--max-new-frames` | 375 | Maximum length of the generated audio sequence [infer.py:97-97](). |

**Sources:** [infer.py:122-142](), [infer.py:280-309]()

## Usage Examples

### Voice Cloning
To clone a voice from a reference sample:
```bash
python infer.py \
  --prompt-audio-path assets/audio/zh_1.wav \
  --text "Hello, this is a voice cloning test." \
  --mode voice_clone
```

### Continuation Mode
To extend an existing recording:
```bash
python infer.py \
  --prompt-audio-path assets/audio/en_1.wav \
  --prompt-text "Original text in the audio file." \
  --text "And this is the text that continues after it." \
  --mode continuation
```

**Sources:** [README.md:121-131](), [infer.py:66-73]()

---

# Page: Core Runtime

# Core Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The Core Runtime layer of MOSS-TTS-Nano provides the orchestration logic necessary to transform high-level synthesis requests into audio waveforms. It manages the lifecycle of the underlying Transformer models, abstracts hardware-specific configurations (CPU/GPU/DType), and implements the high-level synthesis modes like voice cloning and streaming.

At the heart of this layer is the `NanoTTSService` class, which serves as the primary entry point for both the CLI and the Web API.

## Runtime Architecture

The runtime bridges the gap between raw model weights and usable TTS features. It handles lazy loading to conserve memory, thread-safety for concurrent requests, and hardware optimization to ensure real-time performance.

### System-to-Code Mapping

The following diagram illustrates how high-level runtime concepts map to specific classes and methods within the codebase.

**Runtime Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Orchestrator"]
        B["Hardware Backend"]
        C["Synthesis Modes"]
        D["Audio Output"]
    end

    subgraph "Code Entity Space"
        A1["class NanoTTSService"]
        B1["resolve_device()"]
        B2["resolve_dtype()"]
        C1["NanoTTSService.synthesize()"]
        C2["NanoTTSService.synthesize_stream()"]
        D1["waveform_to_numpy()"]
    end

    A --- A1
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1

    A1 --> C1
    A1 --> C2
    C1 --> D1
```
Sources: [moss_tts_nano_runtime.py:130-141](), [moss_tts_nano_runtime.py:68-85](), [moss_tts_nano_runtime.py:88-99]()

## Component Overview

### NanoTTSService
The `NanoTTSService` class [moss_tts_nano_runtime.py:130-141]() manages the `AutoModelForCausalLM` and the Audio Tokenizer. It implements a thread-safe `_lock` [moss_tts_nano_runtime.py:154]() to prevent race conditions during model initialization or inference. It also maintains `VoicePreset` objects [moss_tts_nano_runtime.py:49-54]() which define the reference audio used for zero-shot cloning. It provides a `warmup()` method [app.py:218]() to pre-load weights and initialize CUDA kernels.

For details, see [NanoTTSService](#3.1).

### Inference Modes
The runtime supports two primary modes of operation via the `synthesize()` method:
1.  **Voice Clone**: Uses a short reference audio clip to mimic a speaker's voice for new text [infer.py:71]().
2.  **Continuation**: Extends an existing audio-text pair, maintaining the prosody and environment of the prompt [infer.py:70]().

The runtime handles complex logic such as "Chunked Voice Cloning" [infer.py:103-104]() to process long input texts by breaking them into manageable segments based on a token budget.

For details, see [Inference Modes: Voice Clone & Continuation](#3.2).

### Streaming Inference
For real-time applications, `synthesize_stream()` [app.py:26]() provides an iterator that yields audio chunks as they are generated. This implementation includes a "ramp-up" logic that yields smaller initial chunks (e.g., 4 or 6 frames) to reduce First-Byte Latency (FBL) before transitioning to larger chunks for efficiency. It also tracks `lead_seconds` to prevent browser playback underruns.

For details, see [Streaming Inference](#3.3).

### Hardware & Attention Backends
The runtime automatically detects the best available hardware. It resolves the `torch.device` [moss_tts_nano_runtime.py:68-71]() and `torch.dtype` [moss_tts_nano_runtime.py:74-85](), favoring `bfloat16` on supported NVIDIA GPUs [moss_tts_nano_runtime.py:82-83](). It also manages three attention implementations:
*   `flash_attention_2`: High-performance kernels for supported GPUs [moss_tts_nano_runtime.py:178]().
*   `sdpa`: Scaled Dot Product Attention (PyTorch native) [moss_tts_nano_runtime.py:187]().
*   `eager`: Standard implementation for maximum compatibility [moss_tts_nano_runtime.py:174]().

For details, see [Hardware & Attention Backends](#3.4).

## Data Flow

The following diagram demonstrates the data flow from a synthesis request through the runtime components to the final waveform.

**Synthesis Data Flow**
```mermaid
sequenceDiagram
    participant API as "Web API / CLI"
    participant Svc as "NanoTTSService"
    participant Model as "LLM (Transformers)"
    participant Tk as "Audio Tokenizer"

    API->>Svc: synthesize(text, voice_preset)
    Svc->>Svc: get_model()
    Svc->>Model: generate(input_ids, ...)
    Model-->>Svc: audio_tokens
    Svc->>Tk: decode(audio_tokens)
    Tk-->>Svc: raw_waveform
    Svc->>Svc: waveform_to_numpy()
    Svc-->>API: float32_ndarray
```
Sources: [moss_tts_nano_runtime.py:216](), [infer.py:9-15](), [moss_tts_nano_runtime.py:88-99]()

## Related Pages
- [NanoTTSService](#3.1)
- [Inference Modes: Voice Clone & Continuation](#3.2)
- [Streaming Inference](#3.3)
- [Hardware & Attention Backends](#3.4)

---

# Page: NanoTTSService

# NanoTTSService

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The `NanoTTSService` class is the central orchestration layer of the MOSS-TTS-Nano runtime. It manages the lifecycle of the neural network models, handles hardware abstraction (device and dtype resolution), and provides a thread-safe interface for both batch and streaming speech synthesis.

## Core Responsibilities

The service acts as a bridge between the raw model weights and the application layer (CLI or Web API). Its primary responsibilities include:
*   **Lazy Loading**: Models are only loaded into memory when first required or during an explicit `preload()` call [moss_tts_nano_runtime.py:155-156]().
*   **Thread Safety**: Uses a Reentrant Lock (`threading.RLock`) to ensure that model inference and state transitions are thread-safe [moss_tts_nano_runtime.py:154]().
*   **Hardware Abstraction**: Automatically detects optimal `torch.device` and `torch.dtype` based on available hardware (CUDA vs. CPU) [moss_tts_nano_runtime.py:68-85]().
*   **Attention Backend Selection**: Resolves the most efficient attention implementation (`flash_attention_2`, `sdpa`, or `eager`) supported by the environment [moss_tts_nano_runtime.py:164-188]().

## System Entity Mapping

The following diagram maps the high-level system concepts to the specific code entities within `NanoTTSService`.

### Logic to Code Entity Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Voice Preset"]
        B["Hardware Target"]
        C["Model Backend"]
        D["Audio Output"]
    end

    subgraph "Code Entity Space (moss_tts_nano_runtime.py)"
        A --> E["VoicePreset (dataclass)"]
        B --> F["resolve_device() / resolve_dtype()"]
        C --> G["NanoTTSService._model (AutoModelForCausalLM)"]
        C --> H["NanoTTSService._audio_tokenizer (AutoModel)"]
        D --> I["waveform_to_numpy()"]
    end

    E --> J["build_default_voice_presets()"]
    G --> K["_resolve_attn_implementation()"]
```
Sources: [moss_tts_nano_runtime.py:49-53](), [moss_tts_nano_runtime.py:68-85](), [moss_tts_nano_runtime.py:88-99](), [moss_tts_nano_runtime.py:130-163]().

## Initialization and Lifecycle

The `NanoTTSService` follows a specific lifecycle to minimize memory footprint while ensuring readiness for low-latency requests.

### Initialization
Upon instantiation, the service resolves paths for the checkpoint and tokenizer but does **not** load the tensors into VRAM immediately [moss_tts_nano_runtime.py:142-153](). It also initializes the `VoicePreset` library from the default assets [moss_tts_nano_runtime.py:147]().

### Preload and Warmup
The service provides two methods to transition from an idle state to a ready state:
1.  **`preload()`**: Loads the LLM and Audio Tokenizer into the specified device and dtype. It checks for existing models to avoid redundant loads [moss_tts_nano_runtime.py:214-230]().
2.  **`warmup()`**: Executes a dummy inference pass. This is critical for initializing CUDA kernels and JIT optimizations, ensuring that the first user request does not suffer from "cold start" latency [moss_tts_nano_runtime.py:260-285]().

In the web application context, the `WarmupManager` class orchestrates this lifecycle in a background thread to prevent blocking the server startup [app.py:156-234]().

### Initialization Data Flow
```mermaid
sequenceDiagram
    participant App as "app.py / infer.py"
    participant Service as "NanoTTSService"
    participant Torch as "PyTorch / Transformers"

    App->>Service: "__init__(device='auto')"
    Service->>Service: "resolve_device()"
    Service->>Service: "resolve_dtype()"
    Note over Service: Paths stored, models=None

    App->>Service: "preload()"
    Service->>Service: "_lock.acquire()"
    Service->>Torch: "AutoModelForCausalLM.from_pretrained()"
    Service->>Torch: "AutoModel.from_pretrained(tokenizer)"
    Service->>Service: "_lock.release()"

    App->>Service: "warmup()"
    Service->>Service: "synthesize(text='warmup')"
    Note over Service: CUDA Kernels Initialized
```
Sources: [moss_tts_nano_runtime.py:131-163](), [moss_tts_nano_runtime.py:214-230](), [moss_tts_nano_runtime.py:260-285](), [app.py:213-225]().

## Key Components

### VoicePreset Dataclass
The `VoicePreset` is a frozen dataclass used to store metadata for reference voices used in "Voice Clone" mode.
*   `name`: Unique identifier for the voice [moss_tts_nano_runtime.py:51]().
*   `prompt_audio_path`: Path to the reference `.wav` or `.mp3` file [moss_tts_nano_runtime.py:52]().
*   `description`: Human-readable description of the voice characteristics [moss_tts_nano_runtime.py:53]().

### Waveform Processing Utility
The `waveform_to_numpy` function is a critical utility that ensures audio data is in a standard format before being returned to the caller or saved to disk.
*   **Tensor Conversion**: Automatically detaches and moves `torch.Tensor` objects from GPU to CPU [moss_tts_nano_runtime.py:89-90]().
*   **Dimensionality Handling**: Ensures the output is 2D (time, channels). If the input is 1D, it casts it to `float32`. If the input is transposed (channels, time), it transposes it to the standard (time, channels) format [moss_tts_nano_runtime.py:93-99]().

### Thread-Safe Lock Management
All state-changing operations and inference calls are wrapped in `self._lock` (a `threading.RLock`). This prevents race conditions where multiple requests might attempt to load different models, modify hardware configuration, or access shared model weights simultaneously [moss_tts_nano_runtime.py:154](), [moss_tts_nano_runtime.py:215](), [moss_tts_nano_runtime.py:311]().

Sources: [moss_tts_nano_runtime.py:49-53](), [moss_tts_nano_runtime.py:88-99](), [moss_tts_nano_runtime.py:154](), [moss_tts_nano_runtime.py:311]().

---

# Page: Inference Modes: Voice Clone & Continuation

# Inference Modes: Voice Clone & Continuation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



MOSS-TTS-Nano supports two primary synthesis modes via the `NanoTTSService.synthesize()` method: `voice_clone` and `continuation`. These modes determine how the autoregressive LLM uses prompt audio and text to condition the generation of new speech tokens. The system also implements automatic chunking for long-form text in voice clone mode to maintain quality and stay within memory constraints.

## 1. Mode Definitions

The choice of mode significantly alters the data flow and prompt construction within the `NanoTTSService` and the underlying model's `generate` method.

| Mode | Description | Key Use Case |
| :--- | :--- | :--- |
| `voice_clone` | Zero-shot speaker mimicry. Uses a reference audio clip to extract speaker characteristics and applies them to new, unrelated text. | General TTS where the user provides a custom voice sample. |
| `continuation` | Extends an existing audio-text sequence. The model "completes" the speech based on a provided transcript and its corresponding audio. | Natural conversational completion or fixing/extending specific recordings. |

### Data Flow: Mode Resolution
The `NanoTTSService.synthesize` method acts as the entry point, resolving the mode and preparing the necessary tensors before calling the model [moss_tts_nano_runtime.py:530-560]().

**Diagram: Synthesis Mode Selection and Execution**
```mermaid
graph TD
    A["NanoTTSService.synthesize()"] --> B{"mode == 'voice_clone'?"}
    B -- "Yes" --> C["NanoTTSService._synthesize_voice_clone()"]
    B -- "No" --> D["NanoTTSService._synthesize_continuation()"]
    
    C --> E["NanoTTSService._prepare_voice_clone_prompt_tensors()"]
    D --> F["NanoTTSService._prepare_continuation_prompt_tensors()"]
    
    E --> G["AutoModelForCausalLM.generate()"]
    F --> G
    G --> H["Audio Tokenizer Decode"]
    H --> I["Return Waveform"]
```
Sources: [moss_tts_nano_runtime.py:530-610](), [moss_tts_nano_runtime.py:643-680](), [infer.py:66-73]()

---

## 2. Voice Clone Mode

In `voice_clone` mode, the system performs zero-shot synthesis. The reference audio is encoded into tokens, but unlike continuation mode, the reference transcript is not required. The model treats the audio tokens as a style prompt and the target text as the content to be synthesized.

### Implementation Details
1.  **Audio Prompt Encoding**: The reference audio is processed by the `AudioTokenizer` to produce discrete tokens [moss_tts_nano_runtime.py:615-625]().
2.  **Prompt Masking**: In this mode, the model internally masks the relationship between the prompt audio and prompt text (if any) to focus on extracting the speaker embedding for the new target text.
3.  **Chunked Synthesis**: For texts exceeding a certain length, the system automatically splits the input into smaller chunks to prevent degradation and OOM (Out of Memory) errors [moss_tts_nano_runtime.py:734-750]().

### Chunked Voice Cloning
When `voice_clone_max_text_tokens` is set (default: 75), the `NanoTTSService` invokes `_synthesize_voice_clone_chunked`. This method:
*   Segments the text into semantic units (sentences/phrases) [moss_tts_nano_runtime.py:760-780]().
*   Iteratively generates audio for each chunk.
*   Concatenates the resulting waveforms into a single output [moss_tts_nano_runtime.py:840-850]().

Sources: [moss_tts_nano_runtime.py:643-670](), [moss_tts_nano_runtime.py:734-850](), [infer.py:99-106]()

---

## 3. Continuation Mode

`continuation` mode is designed for tasks where the model needs to follow a specific prefix of both text and audio. This is the "classic" autoregressive completion.

### Implementation Details
*   **Prompt Alignment**: The user provides `prompt_text` and `prompt_speech`. The model uses these to establish the context (speaker, prosody, and linguistic state) [moss_tts_nano_runtime.py:560-580]().
*   **Text Prefixing**: The target text is appended to the `prompt_text`. The model then generates audio tokens starting from the end of the `prompt_speech` [moss_tts_nano_runtime.py:585-600]().
*   **No Automatic Chunking**: Unlike voice clone mode, continuation mode typically assumes a single contiguous sequence, as the internal state depends heavily on the preceding prompt.

Sources: [moss_tts_nano_runtime.py:538-610](), [infer.py:66-73]()

---

## 4. Code Entity Interaction

The following diagram bridges the high-level modes to the specific internal methods and class members that handle the transformation.

**Diagram: Code Entity Mapping for Inference Modes**
```mermaid
graph LR
    subgraph "NanoTTSService"
        M1["synthesize()"]
        M2["_synthesize_voice_clone()"]
        M3["_synthesize_continuation()"]
        M4["_synthesize_voice_clone_chunked()"]
    end

    subgraph "Transformers Model"
        G["AutoModelForCausalLM.generate()"]
    end

    subgraph "Audio Tokenizer"
        E["AudioTokenizer.encode()"]
        D["AudioTokenizer.decode()"]
    end

    M1 -- "mode='voice_clone'" --> M2
    M1 -- "mode='continuation'" --> M3
    M2 -- "if text > voice_clone_max_text_tokens" --> M4
    M2 & M3 & M4 --> E
    E --> G
    G --> D
```
Sources: [moss_tts_nano_runtime.py:130-140](), [moss_tts_nano_runtime.py:530-550](), [moss_tts_nano_runtime.py:734-740](), [infer.py:9-15]()

## 5. Parameter Comparison

The `synthesize()` method and the `infer.py` CLI expose several parameters that behave differently depending on the mode.

| Parameter | Voice Clone Behavior | Continuation Behavior |
| :--- | :--- | :--- |
| `prompt_audio_path` | Required. Used for speaker identity. | Required. Used as the starting audio prefix. |
| `prompt_text` | Ignored (usually). | Required. The transcript of the `prompt_speech`. |
| `text` | The new content to be spoken. | The text that follows the `prompt_text`. |
| `voice_clone_max_text_tokens` | Controls chunking threshold (default 75). | Not applicable. |
| `nq` | Number of RVQ layers used for prompt and decoding. | Number of RVQ layers used for prompt and decoding. |

Sources: [moss_tts_nano_runtime.py:530-550](), [infer.py:38-100](), [infer.py:91-96]()

---

# Page: Streaming Inference

# Streaming Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



Streaming inference in MOSS-TTS-Nano allows for the incremental generation and playback of audio, significantly reducing the Time to First Audio (TTFA). This is achieved through a specialized generator function that yields audio chunks as they are decoded, combined with a "ramp-up" logic to ensure stable playback in browser environments.

## Overview of `synthesize_stream()`

The core of the streaming capability is the `synthesize_stream()` method within the `NanoTTSService` class [app.py:1046-1048](). Unlike the standard `synthesize()` method which waits for the entire sequence to complete, `synthesize_stream()` returns a Python `Iterator` that yields `np.ndarray` audio chunks.

### Implementation Details
The function initializes the model and tokenizer, prepares the prompt (either via voice cloning or continuation), and enters a generation loop. Key behaviors include:

1.  **Model Patching**: Before generation starts, the model's `generate` method is patched using `patch_moss_nano_stream_decode_budget` [app.py:1146-1148](). This ensures the autoregressive loop respects streaming constraints by overriding the default generation budget.
2.  **Prompt Processing**: The system handles both `voice_clone` and `continuation` modes by encoding the reference audio into tokens using the `audio_tokenizer` before starting the LLM generation [app.py:1083-1104]().
3.  **Token-to-Audio Conversion**: As the LLM produces new audio tokens, they are passed to the `audio_tokenizer.decode()` method to produce raw waveforms [app.py:1162-1170]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Generator** | Yields `np.ndarray` (float32) chunks. | [app.py:1046-1048]() |
| **Sample Rate** | Fixed at 48,000 Hz. | [app.py:1186]() |
| **Locking** | Uses `self._lock` (RLock) to ensure thread-safe model access. | [app.py:1063](), [moss_tts_nano_runtime.py:154]() |

Sources: [app.py:1046-1188](), [moss_tts_nano_runtime.py:130-154]()

## Ramp-up Logic and Decode Budget

To prevent browser playback underruns (stuttering), MOSS-TTS-Nano employs a "ramp-up" strategy for the number of frames decoded per chunk. Initial chunks are small to minimize TTFA, while subsequent chunks grow in size to increase throughput efficiency and maintain a stable buffer.

### Frame Schedule
The generation loop follows a specific sequence of frame counts per yielded chunk based on the iteration index `i`:
1.  **4 frames** (Initial chunk, `i == 0`)
2.  **6 frames** (`i == 1`)
3.  **8 frames** (`i == 2`)
4.  **12 frames** (Steady state, `i >= 3`)

This logic is implemented by calculating a `decode_budget` that increases as the iteration count `i` grows [app.py:1152-1158]().

### Stream Decode Budget Patch
The `patch_moss_nano_stream_decode_budget` function [app.py:1146]() modifies the underlying model behavior. It ensures that the number of tokens generated in the autoregressive loop matches the requested `decode_budget` for that specific streaming step, preventing the model from over-generating or under-generating relative to the consumer's request.

Sources: [app.py:1146-1160]()

## Data Flow: From LLM to Browser

The following diagram illustrates how tokens flow from the `AutoModelForCausalLM` through the `NanoTTSService` and into the web frontend via `StreamingJob`.

**Streaming Data Flow Architecture**
```mermaid
graph TD
    subgraph "LLM_Engine"
        A["AutoModelForCausalLM"] -- "yields tokens" --> B["patch_moss_nano_stream_decode_budget"]
    end

    subgraph "NanoTTSService_Runtime"
        B -- "token indices" --> C["synthesize_stream()"]
        C -- "RVQ tokens" --> D["audio_tokenizer.decode()"]
        D -- "float32 PCM" --> E["yield chunk"]
    end

    subgraph "Web_Server_app.py"
        E -- "audio_queue.put()" --> F["StreamingJob"]
        F -- "PCM to Bytes" --> G["GET /api/generate-stream/{id}/audio"]
    end

    G -- "HTTP Stream" --> H["Browser AudioContext"]
```
Sources: [app.py:1046-1188](), [app.py:794-815](), [moss_tts_nano_runtime.py:15-20]()

## Playback Synchronization

The `StreamingJob` class in `app.py` manages the state of an active stream, ensuring that the frontend can synchronize audio playback with UI elements like text highlighting.

### Lead Seconds and Underrun Prevention
*   **`lead_seconds`**: The system tracks the cumulative duration of audio generated so far [app.py:743-745](). This is updated every time a new chunk is pushed to the job.
*   **`audio_queue`**: A `queue.Queue` stores generated PCM chunks [app.py:738](). The background synthesis thread populates this queue while the FastAPI `StreamingResponse` (via `_stream_audio_generator`) consumes it.
*   **`audio_chunk_ranges`**: This list stores metadata about each chunk, specifically the start and end timestamps (in seconds) relative to the beginning of the stream [app.py:746-748](). This allows the frontend to track playback progress precisely.

### Code Entity Mapping
The following diagram maps the logical streaming concepts to the specific classes and methods in the codebase.

**Streaming Logic Entity Map**
```mermaid
classDiagram
    class NanoTTSService {
        +synthesize_stream(text, prompt_speech)
        -audio_tokenizer
        -model
    }
    class StreamingJob {
        +audio_queue: Queue
        +lead_seconds: float
        +audio_chunk_ranges: list
        +push_chunk(pcm_data)
    }
    class AppRoute {
        +GET "/api/generate-stream/{id}/audio"
        +POST "/api/generate-stream/start"
    }

    NanoTTSService ..> StreamingJob : "feeds PCM data via push_chunk()"
    AppRoute ..> StreamingJob : "polls status/audio via audio_queue"
    StreamingJob ..> NanoTTSService : "orchestrates synthesis thread"
```

Sources: [app.py:733-765](), [app.py:840-865](), [app.py:930-955]()

## Key Runtime Functions

### `synthesize_stream()`
The primary entry point for streaming within the `NanoTTSService` class [app.py:1046](). It handles the `torch.inference_mode()` context and ensures that the `audio_tokenizer` and `model` are moved to the correct `device` and `dtype` before processing [app.py:1065-1075](). It also manages the iterative calling of the patched model generator.

### `_stream_audio_generator()`
An internal helper function in the FastAPI layer (`app.py`) that converts the raw `float32` numpy arrays yielded by the service into the binary format (PCM 16-bit or raw float) required for HTTP streaming [app.py:794-815](). It monitors the `StreamingJob.audio_queue` and yields bytes until the job is marked as finished or the queue times out.

Sources: [app.py:1046-1055](), [app.py:794-805]()

---

# Page: Hardware & Attention Backends

# Hardware & Attention Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



This page documents how MOSS-TTS-Nano handles hardware abstraction, numerical precision, and optimized attention implementations. The system is designed to automatically resolve the most efficient backend based on the available environment (CPU vs. NVIDIA GPU) and installed libraries.

## Device and Dtype Auto-Resolution

The runtime utilizes a two-step resolution process to determine the execution `torch.device` and the numerical `torch.dtype`. This ensures that the model runs at peak performance on high-end GPUs while remaining functional on standard CPUs.

### Implementation Logic
1.  **Device Resolution**: The `resolve_device` function handles the `--device` argument. If set to `auto`, it prioritizes `cuda` if `torch.cuda.is_available()` returns true; otherwise, it defaults to `cpu` [moss_tts_nano_runtime.py:68-71]().
2.  **Dtype Resolution**: The `resolve_dtype` function selects the bit-depth. On CUDA devices, it attempts to use `bfloat16` if supported by the hardware via `torch.cuda.is_bf16_supported()`, falling back to `float16`. On CPU, it defaults to `float32` for numerical stability [moss_tts_nano_runtime.py:74-85]().

### Hardware Resolution Flow
The following diagram illustrates the decision logic within `moss_tts_nano_runtime.py`.

**Title: Device and Precision Resolution Logic**
```mermaid
graph TD
    Start["Start resolve_device()"] --> DeviceArg{"device_arg == 'auto'?"}
    DeviceArg -- "Yes" --> CudaAvail{"torch.cuda.is_available()?"}
    CudaAvail -- "Yes" --> SetCuda["device = 'cuda'"]
    CudaAvail -- "No" --> SetCPU["device = 'cpu'"]
    DeviceArg -- "No" --> SetManual["device = device_arg"]
    
    SetCuda --> ResolveDtype["Start resolve_dtype()"]
    SetCPU --> ResolveDtype
    SetManual --> ResolveDtype
    
    ResolveDtype --> IsCuda{"device.type == 'cuda'?"}
    IsCuda -- "No" --> BF32["dtype = torch.float32"]
    IsCuda -- "Yes" --> BF16Supp{"is_bf16_supported()?"}
    BF16Supp -- "Yes" --> BF16["dtype = torch.bfloat16"]
    BF16Supp -- "No" --> F16["dtype = torch.float16"]
```
Sources: [moss_tts_nano_runtime.py:68-85]()

---

## Attention Implementations

MOSS-TTS-Nano supports three distinct attention backends via the `transformers` library's `attn_implementation` parameter. The choice of backend significantly impacts inference speed and memory consumption.

| Backend | Requirement | Description |
| :--- | :--- | :--- |
| `flash_attention_2` | NVIDIA GPU (Turing+), `flash-attn` lib, FP16/BF16 | Most efficient. Uses tiling to reduce memory IO [moss_tts_nano_runtime.py:178-188](). |
| `sdpa` | PyTorch 2.0+ | Scaled Dot Product Attention. Uses `torch.nn.functional.scaled_dot_product_attention` for kernel fusion. |
| `eager` | None | Standard PyTorch implementation. Slowest, used for debugging or legacy compatibility. |

### Selection Logic
The `NanoTTSService` class determines the implementation during initialization. If `attn_implementation` is set to `auto`, the system checks `_can_use_flash_attention()` which verifies the device is CUDA, the dtype is in `FLASH_ATTENTION_DTYPES` ({`torch.float16`, `torch.bfloat16`}), and the `flash_attn` module is importable [moss_tts_nano_runtime.py:46](), [moss_tts_nano_runtime.py:164-168]().

Sources: [moss_tts_nano_runtime.py:121-128](), [moss_tts_nano_runtime.py:152-188]()

---

## CPU Thread Management

For CPU-bound inference, MOSS-TTS-Nano manages computational resources through `torch.set_num_threads()`. This is particularly important in multi-tenant environments to prevent a single synthesis request from saturating all available CPU cores.

In the CLI and `infer.py`, this is handled globally via the `--device` and `--dtype` flags which influence the `NanoTTSService` initialization [infer.py:84-90](). In the web application `app.py`, the `RequestRuntimeManager` facilitates this by maintaining a thread pool and dynamically adjusting thread counts during the request lifecycle.

### Threading Architecture
**Title: RequestRuntimeManager Thread Control**
```mermaid
sequenceDiagram
    participant R as "RequestRuntimeManager"
    participant T as "torch"
    participant S as "NanoTTSService"
    
    Note over R: Request arrives
    R->>T: "set_num_threads(config.threads)"
    R->>S: "synthesize()"
    S-->>R: Waveform result
    Note over R: Resetting threads
    R->>T: "set_num_threads(default_threads)"
```
Sources: [app.py:156-160](), [infer.py:84-90]()

---

## Runtime Model Lifecycle

The `NanoTTSService` manages the lifecycle of the LLM and Audio Tokenizer. It employs a "lazy loading" strategy where models are only instantiated when `get_model()` is called [moss_tts_nano_runtime.py:216-230]().

### Configuration Changes & Reloading
The runtime detects if the requested hardware configuration (device, dtype, or attention backend) differs from the currently loaded model. If a mismatch is detected, the service discards the existing model and reloads it from disk to ensure the internal buffers and weights match the new hardware context.

1.  **Lock Acquisition**: All model access is protected by `self._lock` (a `threading.RLock`) [moss_tts_nano_runtime.py:154]().
2.  **Comparison**: The service compares `self.device` and `self.dtype` against the configuration of the loaded `_model` [moss_tts_nano_runtime.py:155-162]().
3.  **Discard/Reload**: If `_model` exists but parameters differ, `_model` is set to `None` to trigger a fresh `AutoModelForCausalLM.from_pretrained` call with the updated `device_map` and `torch_dtype` [moss_tts_nano_runtime.py:216-270]().

### Model Loading Data Flow
**Title: NanoTTSService.get_model() Lifecycle**
```mermaid
graph TD
    Call["get_model()"] --> Lock["Acquire self._lock"]
    Lock --> CheckExist{"self._model is None?"}
    CheckExist -- "No" --> CheckConfig{"Config Changed?"}
    CheckConfig -- "Yes" --> Clear["Set self._model = None"]
    Clear --> Load
    CheckConfig -- "No" --> Return["Return self._model"]
    CheckExist -- "Yes" --> Load["AutoModelForCausalLM.from_pretrained"]
    Load --> Assign["Assign self._model"]
    Assign --> Return
```
Sources: [moss_tts_nano_runtime.py:154-155](), [moss_tts_nano_runtime.py:216-270]()

---

# Page: Web Application & API

# Web Application & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The MOSS-TTS-Nano web application is a high-concurrency, [FastAPI](https://fastapi.tiangolo.com/)-based server that provides both a user-friendly web interface and a robust REST API for speech synthesis. It orchestrates the lifecycle of the `NanoTTSService` runtime, manages background model warming, and handles complex streaming state for real-time audio generation.

The server is defined primarily in `app.py`, which serves as the integration point for the model runtime, text normalization pipeline, and asynchronous job management.

### System Architecture Overview

The web application acts as a coordinator between several decoupled sub-systems. When a request arrives, the `app.py` logic ensures the model is loaded, text is normalized, and synthesis is dispatched to the appropriate hardware-optimized thread pool.

#### Web Server Component Map

The following diagram maps the logical components of the web application to their corresponding code entities:

"Web Application Component Mapping"
```mermaid
graph TD
    subgraph "FastAPI Application (app.py)"
        API["REST Endpoints"]
        WM["WarmupManager (app.py:156)"]
        RRM["RequestRuntimeManager (app.py:270)"]
        SJM["Streaming Job Manager"]
    end

    subgraph "Core Services"
        NTTS["NanoTTSService (moss_tts_nano_runtime.py:130)"]
        TNP["Text Normalization (text_normalization_pipeline.py)"]
    end

    API --> RRM
    API --> SJM
    SJM --> NTTS
    RRM --> NTTS
    WM --> NTTS
    API --> TNP
```
Sources: [app.py:26-36](), [app.py:156-160](), [app.py:270-275](), [moss_tts_nano_runtime.py:130]()

### Startup & Lifecycle

Upon initialization, the server performs several non-blocking background tasks to ensure low-latency responses for the first user request.

1.  **Demo Metadata Loading**: The server reads `assets/demo.jsonl` via `_load_demo_entries()` to populate the frontend's voice selection menu [app.py:53-105]().
2.  **Warmup Sequence**: A `WarmupManager` instance is created to pre-load the model weights via `runtime.get_model()` and execute a dummy synthesis via `runtime.warmup()` in a background thread [app.py:156-218](). This ensures that CUDA kernels are initialized and the `NanoTTSService` is ready for immediate use.
3.  **Normalization Readiness**: If `WeTextProcessing` is enabled, the `WeTextProcessingManager` begins its own background initialization to load linguistic rules [app.py:220-225]().

### Sub-System Coordination

The `app.py` server manages three primary sub-systems to handle the complexities of TTS generation:

#### 1. REST API Reference
The server exposes a series of endpoints for both standard "generate-and-download" workflows (e.g., `/api/generate`) and advanced "real-time streaming" workflows (e.g., `/api/generate-stream/start`). It handles multipart file uploads for voice cloning and returns JSON metadata alongside audio binary data.
*   **For details, see [REST API Reference](#4.1)**.

#### 2. Streaming Job Lifecycle
To support low-latency "first-byte" audio, the server implements a `StreamingJob` manager. This system coordinates a background synthesis thread that pushes PCM chunks into an `audio_queue`, which are then consumed by the client via a dedicated streaming endpoint. It tracks `lead_seconds` to ensure the frontend `AudioContext` remains synchronized.
*   **For details, see [Streaming Job Lifecycle](#4.2)**.

#### 3. Runtime & Warmup Management
The `WarmupManager` tracks the model's readiness state [app.py:141-154](), while the `RequestRuntimeManager` dynamically adjusts the execution environment, such as setting `torch.set_num_threads()` based on whether the request is running on CPU [app.py:270-285]().
*   **For details, see [WarmupManager & RequestRuntimeManager](#4.3)**.

### Request Execution Flow

This diagram bridges the Natural Language "Request" to the Code Entities that process it:

"Request Execution Trace"
```mermaid
sequenceDiagram
    participant Client
    participant API as "app.py: POST /api/generate"
    participant RRM as "RequestRuntimeManager:enter_request"
    participant TNP as "shared_prepare_tts_request_texts"
    participant NTTS as "NanoTTSService:synthesize"

    Client->>API: Send Text & Prompt Audio
    API->>RRM: Call enter_request() [app.py:442]
    API->>TNP: Call shared_prepare_tts_request_texts() [app.py:448]
    API->>NTTS: Call synthesize() [app.py:483]
    NTTS-->>API: Return Waveform (NumPy)
    API->>Client: Return Audio (WAV/JSON)
    API->>RRM: Call exit_request() [app.py:516]
```
Sources: [app.py:433-520](), [app.py:270-310](), [text_normalization_pipeline.py:32-36]()

### Configuration & Environment
The web application respects several environment variables and CLI flags passed via `moss-tts-nano serve`. It manages a temporary directory for uploaded voice prompts defined by `PROMPT_UPLOAD_DIR` [app.py:41]() and ensures that generated files are cleaned up according to the runtime policy using `_maybe_delete_file()` [app.py:219]().

Sources: [app.py:1-42](), [app.py:156-230](), [app.py:270-300](), [moss_tts_nano_runtime.py:17-31]()

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The MOSS-TTS-Nano REST API provides a standardized interface for zero-shot text-to-speech synthesis, streaming generation, and system health monitoring. It is built using FastAPI and coordinates the `NanoTTSService` runtime with a background `WarmupManager` to ensure model readiness before request processing.

## Base Configuration

The API server is implemented in `app.py` and uses `uvicorn` as the ASGI web server. It manages model lifecycles, text normalization pipelines, and thread-safe inference through a centralized runtime manager.

### Service Initialization Flow

The server initializes several managers during startup to handle the complex state of a TTS system:

1.  **`NanoTTSService`**: Orchestrates the core model (LLM + Audio Tokenizer) [app.py:26-31]().
2.  **`WarmupManager`**: Executes a background thread to load weights and perform a "warmup" synthesis to JIT-compile kernels [app.py:156-174]().
3.  **`WeTextProcessingManager`**: Manages the state of the C++-based text normalization engine [app.py:32-36]().

```mermaid
graph TD
    subgraph "Server Startup"
        A["app.py: main()"] --> B["NanoTTSService Init"]
        B --> C["WarmupManager.start()"]
        C --> D["Background Thread: _run()"]
        D --> E["NanoTTSService.get_model()"]
        E --> F["NanoTTSService.warmup()"]
    end
    
    subgraph "Request Lifecycle"
        G["HTTP Request"] --> H["RequestRuntimeManager"]
        H --> I["Text Normalization"]
        I --> J["NanoTTSService.synthesize()"]
    end
```
**Sources:** [app.py:26-36](), [app.py:156-218]()

---

## System Endpoints

### `GET /`
Returns the main Web UI (HTML).
*   **Implementation**: Serves an `HTMLResponse` containing the frontend application [app.py:465-470]().

### `GET /health`
A simple health check endpoint to verify the server is reachable.
*   **Returns**: `{"status": "ok"}` [app.py:473-475]().

### `GET /api/warmup-status`
Retrieves the current state of the model loading and warmup process.
*   **Response Model**: `WarmupSnapshot` [app.py:141-155]().
*   **Fields**:
    *   `state`: `"pending"`, `"running"`, `"ready"`, or `"failed"`.
    *   `progress`: Float (0.0 to 1.0).
    *   `message`: Human-readable status string.
    *   `error`: Error message if state is `"failed"`.
**Sources:** [app.py:141-155](), [app.py:478-480]()

---

## Synthesis Endpoints

### `POST /api/generate`
Standard non-streaming synthesis. This endpoint blocks until the entire audio file is generated.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `text` | `Form[str]` | The text to be synthesized. |
| `prompt_speech` | `File` | (Optional) Reference audio file for voice cloning. |
| `prompt_text` | `Form[str]` | (Optional) Transcript of the prompt speech. |
| `mode` | `Form[str]` | `voice_clone` or `continuation`. |

**Internal Flow**:
1.  Calls `prepare_tts_request_texts` to normalize input [app.py:494-500]().
2.  Invokes `NanoTTSService.synthesize()` [app.py:534-545]().
3.  Returns a `FileResponse` containing the generated WAV file.

**Sources:** [app.py:483-550](), [app.py:32-36]()

---

## Streaming API (Job-Based)

Streaming in MOSS-TTS-Nano uses a job-based architecture where a generation job is started, and chunks are retrieved via a unique `job_id`.

### `POST /api/generate-stream/start`
Initiates a background streaming synthesis job.

*   **Request**: Same parameters as `/api/generate`.
*   **Returns**: `{"job_id": str}`.
*   **Implementation**: Creates a `StreamingJob` object and starts a background thread [app.py:553-610]().

### `GET /api/generate-stream/{id}/audio`
Retrieves the next available audio chunks for a specific job.

*   **Returns**: `StreamingResponse` (audio/wav).
*   **Behavior**: Consumes chunks from the `StreamingJob.audio_queue`. If no chunks are ready, it waits until the generator produces more or the job completes [app.py:643-665]().

### `GET /api/generate-stream/{id}/status`
Checks the progress of a streaming job.
*   **Returns**: JSON containing `state`, `progress`, and `lead_seconds` (the amount of audio buffered ahead of real-time) [app.py:613-625]().

### `GET /api/generate-stream/{id}/result`
Retrieves the final metadata and full audio path once a job is finished.
*   **Returns**: `{"audio_path": str, "duration": float, ...}` [app.py:628-640]().

### `POST /api/generate-stream/{id}/close`
Terminates a job and cleans up temporary files.
*   **Implementation**: Signals the background thread to stop and deletes the `StreamingJob` instance from the server's memory [app.py:668-675]().

---

## Code Entity Mapping

The following diagram illustrates how REST API concepts map to specific classes and functions within the `app.py` and `moss_tts_nano_runtime` files.

### API to Runtime Mapping
```mermaid
classDiagram
    class FastAPI_App {
        +POST /api/generate
        +POST /api/generate-stream/start
    }
    class StreamingJob {
        +audio_queue: Queue
        +stop_event: Event
        +lead_seconds: float
    }
    class NanoTTSService {
        +synthesize()
        +synthesize_stream()
    }
    class WarmupManager {
        +snapshot()
        +ensure_ready()
    }

    FastAPI_App --> WarmupManager : checks readiness
    FastAPI_App --> StreamingJob : creates for stream
    StreamingJob --> NanoTTSService : calls synthesize_stream()
    FastAPI_App --> NanoTTSService : calls synthesize()
```
**Sources:** [app.py:156-183](), [app.py:26-31](), [app.py:553-610]()

### Streaming Data Flow
```mermaid
sequenceDiagram
    participant Client
    participant App as "app.py"
    participant Job as "StreamingJob"
    participant Service as "NanoTTSService"

    Client->>App: POST /api/generate-stream/start
    App->>Job: Initialize(job_id)
    Job->>Service: synthesize_stream()
    App-->>Client: 200 OK {job_id}

    loop Until Finished
        Client->>App: GET /api/generate-stream/{id}/audio
        Service->>Job: Put PCM Chunk in audio_queue
        Job-->>App: Yield Chunk
        App-->>Client: Streaming Response (WAV)
    end
```
**Sources:** [app.py:553-610](), [app.py:643-665]()

---

# Page: Streaming Job Lifecycle

# Streaming Job Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The streaming job lifecycle manages the transition from raw text input to a real-time audio stream. It orchestrates background synthesis, buffering, and synchronization to ensure gapless playback and visual feedback (script highlighting) in the frontend.

## StreamingJob Architecture

A `StreamingJob` is a stateful container that encapsulates the entire lifecycle of a single streaming request. It acts as the bridge between the high-latency model inference thread and the low-latency HTTP response stream.

### Key Data Structures

| Entity | Role |
| :--- | :--- |
| `StreamingJob` | Dataclass tracking job state, thread handles, and output queues. [app.py:270-297]() |
| `audio_queue` | A `queue.Queue` of `np.ndarray` chunks containing generated PCM data. [app.py:284-284]() |
| `audio_chunk_ranges` | Tracks the start and end sample indices for each text segment. [app.py:285-285]() |
| `lead_seconds` | Tracks the total duration of audio generated to maintain playback buffers. [app.py:287-287]() |

### Implementation Details
The `StreamingJob` uses a `threading.Thread` to execute the synthesis logic without blocking the main FastAPI event loop [app.py:330-333](). It maintains an `is_complete` flag and an `error` string to communicate status to the `/api/generate-stream/{id}/status` endpoint [app.py:289-291]().

**Sources:** `app.py` [270-297](), [330-333]()

---

## Synthesis Data Flow

The synthesis process follows a producer-consumer pattern. The background thread produces audio tokens which are decoded into PCM chunks and pushed to a queue, while the FastAPI `StreamingResponse` consumes them.

### Lifecycle Diagram: Request to Audio Stream

This diagram maps the natural language request flow to the internal code entities and their interactions.

"Streaming Synthesis Pipeline"
```mermaid
sequenceDiagram
    participant FE as "Frontend (AudioContext)"
    participant API as "app.py: start_streaming_job()"
    participant SJ as "app.py: StreamingJob"
    participant RT as "moss_tts_nano_runtime.py: NanoTTSService"
    participant MQ as "app.py: audio_queue"

    FE->>API: POST /api/generate-stream/start
    API->>SJ: Instantiate StreamingJob
    SJ->>RT: Start background thread: _run_streaming_synthesis()
    API-->>FE: Return job_id
    
    loop Inference
        RT->>RT: synthesize_stream() (chunked tokens)
        RT->>MQ: Put PCM chunk (np.ndarray)
        MQ->>SJ: Update lead_seconds & audio_chunk_ranges
    end

    FE->>API: GET /api/generate-stream/{id}/audio
    API->>MQ: Get chunk via audio_endpoint()
    MQ-->>API: Return PCM bytes
    API-->>FE: HTTP Stream (application/octet-stream)
```
**Sources:** `app.py` [270-297](), [310-360](), [563-597](), [661-715]()

---

## Background Synthesis Thread

The core logic resides in `_run_streaming_synthesis` [app.py:310-310](). This function manages the interaction between the text normalization pipeline and the model runtime.

### Lead Seconds and Buffer Management
The system tracks `lead_seconds` to prevent "underruns" (where the player reaches the end of the buffer before new audio is generated). 
1. The `synthesize_stream` method in the runtime returns an iterator of waveforms [app.py:348-350]().
2. As each chunk is received, the job calculates its duration based on the sample rate (48,000 Hz) [app.py:352-353]().
3. The chunk is added to the `audio_queue`, and `lead_seconds` is incremented [app.py:354-355]().

### Audio Chunk Ranges
To support script highlighting, the job tracks which audio samples correspond to which text segment. 
- `audio_chunk_ranges` stores a list of dictionaries containing `start_sec`, `end_sec`, and the corresponding `text` [app.py:285-285]().
- During the synthesis loop, the `start_sec` is set to the current `lead_seconds`, and `end_sec` is updated after the chunk is processed [app.py:351-358]().
- This allows the frontend to query `/api/generate-stream/{id}/status` and determine exactly which word should be highlighted based on the current playback time of the `AudioContext`.

**Sources:** `app.py` [284-287](), [338-360](), [644-659]()

---

## PCM Chunk Emission and Synchronization

The `audio_endpoint` function [app.py:661-661]() serves the raw PCM data. It uses a generator to yield bytes from the `audio_queue` until the job is marked as complete.

### Code Entity Mapping: Stream Consumption

This diagram shows how the `StreamingResponse` interacts with the `StreamingJob` state and the runtime.

"Audio Emission Logic"
```mermaid
graph TD
    subgraph "FastAPI Response Loop"
        A["app.py: audio_endpoint()"] --> B{"job.audio_queue.get()"}
        B -- "Chunk Found" --> C["Convert to bytes (tobytes)"]
        C --> D["Yield to StreamingResponse"]
        D --> B
        B -- "Timeout / Empty" --> E{"job.is_complete?"}
        E -- "Yes" --> F["End Stream"]
        E -- "No" --> B
    end

    subgraph "Background Thread"
        G["moss_tts_nano_runtime.py: synthesize_stream"] --> H["audio_queue.put(chunk)"]
    end

    H -.-> B
```

### Implementation Details
- **Data Format:** The stream emits raw 16-bit PCM (S16LE) at 48kHz. The `np.ndarray` from the model is converted to bytes using `chunk.tobytes()` [app.py:702-705]().
- **Gapless Playback:** By yielding chunks as soon as they are generated by the model's autoregressive loop, the frontend can begin playback while the rest of the sentence is still being synthesized.
- **Cleanup:** Once the stream is closed or the job is finished, the `StreamingJobManager` removes the job from its internal cache to free memory [app.py:307-308]().

**Sources:** `app.py` [300-308](), [661-715](), [702-705](), `moss_tts_nano_runtime.py` [130-131]()

---

# Page: WarmupManager & RequestRuntimeManager

# WarmupManager & RequestRuntimeManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The `WarmupManager` and `RequestRuntimeManager` are utility components within the FastAPI application layer (`app.py`) designed to optimize the user experience and hardware utilization. The `WarmupManager` ensures that the heavy model loading and initial JIT (Just-In-Time) compilation/optimization steps occur in the background upon server startup, while the `RequestRuntimeManager` dynamically adjusts the execution environment (specifically CPU threading) based on the incoming request's hardware requirements.

## WarmupManager

The `WarmupManager` handles the lifecycle of the model's initial state. Because loading the LLM and Audio Tokenizer weights can take several seconds and the first inference (warmup) often triggers one-time optimizations in `torch`, this manager prevents the first user request from experiencing a significant delay.

### Implementation Details

The manager operates as a background thread, tracking progress through a `WarmupSnapshot` dataclass.

*   **Thread Safety**: It uses a `threading.Lock` to manage state transitions across the main FastAPI thread and the background warmup thread [[app.py:160-161]]().
*   **Lazy Activation**: It can be started explicitly via `start()` [[app.py:168-174]()] or on-demand via `ensure_ready()`, which blocks until completion [[app.py:185-194]]().
*   **State Machine**: It transitions through `pending` -> `running` -> `ready` (or `failed`) [[app.py:163-166]]().

### Warmup Workflow

The background `_run()` method performs a sequence of high-latency operations:

1.  **Model Loading**: Calls `self.runtime.get_model()` to trigger the initial download/loading of weights into memory [[app.py:216-216]]().
2.  **Synthesis Warmup**: Executes `self.runtime.warmup()`, which runs a dummy inference to prime the execution engine [[app.py:218-218]]().
3.  **Text Normalizer Warmup**: If a `WeTextProcessingManager` is provided, it waits for the normalizer's internal state to reach a `ready` status [[app.py:220-224]]().

**Warmup Execution Flow**

```mermaid
sequenceDiagram
    participant "App" as FastAPI_App
    participant "WM" as WarmupManager
    participant "RT" as NanoTTSService
    participant "WTP" as WeTextProcessingManager

    App->>"WM": "start()"
    Note over WM: Spawns "nano-tts-warmup" thread
    WM->>"RT": "get_model()"
    RT-->>WM: "Model Loaded"
    WM->>"WM": "_set_state(progress=0.1)"
    WM->>"RT": "warmup()"
    RT-->>WM: "Warmup Synthesis Complete"
    WM->>"WM": "_set_state(progress=0.6)"
    WM->>"WTP": "snapshot()"
    WTP-->>WM: "state='ready'"
    WM->>"WM": "_set_state(state='ready', progress=1.0)"
```
Sources: [app.py:156-230]()

## RequestRuntimeManager

The `RequestRuntimeManager` is a context manager used to wrap synthesis requests. Its primary role is to manage the number of CPU threads used by `torch` during a specific request, ensuring that CPU-bound inference does not starve the rest of the system or conflict with global settings.

### Threading Logic

When the `NanoTTSService` is configured to use the `cpu` device, the manager dynamically adjusts `torch.set_num_threads()` [[app.py:277-279]]().

*   **Entrance**: It stores the original global thread count via `torch.get_num_threads()` and applies the request-specific `cpu_threads` limit [[app.py:277-278]]().
*   **Exit**: It restores the original thread count in the `__exit__` block to ensure system stability regardless of whether the request succeeded or failed [[app.py:281-282]]().

### Data Flow & Entity Association

The following diagram bridges the high-level request handling to the specific code entities responsible for runtime management.

**Request Lifecycle and Runtime Selection**

```mermaid
graph TD
    subgraph "API_Space"
        REQ["POST /api/generate"]
        STR["POST /api/generate-stream/start"]
    end

    subgraph "Code_Entity_Space_(app.py)"
        RRM["RequestRuntimeManager"]
        WM["WarmupManager"]
    end

    subgraph "Runtime_Space_(moss_tts_nano_runtime.py)"
        NTS["NanoTTSService"]
        TORCH["torch.set_num_threads()"]
    end

    REQ --> RRM
    STR --> RRM
    RRM -- "1. __enter__: Save original threads" --> TORCH
    RRM -- "2. Execute synthesis" --> NTS
    RRM -- "3. __exit__: Restore threads" --> TORCH
    
    WM -- "Pre-warms" --> NTS
```

| Entity | Code Reference | Responsibility |
| :--- | :--- | :--- |
| `WarmupSnapshot` | [app.py:141-154]() | Data container for the current state of the background warmup. |
| `WarmupManager` | [app.py:156-166]() | Manages the `nano-tts-warmup` daemon thread. |
| `RequestRuntimeManager` | [app.py:266-282]() | Context manager for request-scoped `torch` thread settings. |
| `_set_state` | [app.py:196-212]() | Thread-safe internal method for updating warmup progress. |

Sources: [app.py:141-282](), [moss_tts_nano_runtime.py:130-154]()

## Integration in API Endpoints

The managers are utilized in the main API handlers to ensure requests are only processed when the system is ready and are executed with the correct resources.

1.  **Readiness Check**: Endpoints like `/api/generate` call `warmup_manager.snapshot()` to verify if the model is ready. If the state is `failed`, they return a `503 Service Unavailable` error [[app.py:534-541]]().
2.  **Resource Scoping**: The synthesis call is wrapped in a `with RequestRuntimeManager(...)` block, passing the `cpu_threads` parameter extracted from the request [[app.py:575-578]]().

Sources: [app.py:534-578]()

---

# Page: Text Normalization Pipeline

# Text Normalization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- text_normalization_pipeline.py
- tts_robust_normalizer_single_script.py

</details>



The **Text Normalization (TN)** pipeline in MOSS-TTS-Nano is a multi-stage system designed to transform raw, potentially "noisy" input text into a clean, phonetically predictable format suitable for the TTS model. It combines a custom **Robust Normalizer** for non-semantic cleaning with the **WeTextProcessing** library for semantic expansions (e.g., converting "100$" to "one hundred dollars").

## Pipeline Overview

The normalization process follows a "sandwich" architecture where the robust cleaning layer wraps around the semantic processing layer. This ensures that technical tokens (like URLs or file paths) are protected before semantic expansion and that the final output adheres to strict punctuation and spacing rules.

### The Three-Stage Workflow

1.  **Robust Pre-processing (`robust_pre`)**: Initial cleaning, Markdown removal, and protection of technical tokens (URLs, emails, etc.) using `normalize_tts_text` [text_normalization_pipeline.py:214-222]().
2.  **Semantic Normalization (`wetext`)**: Language-specific expansion of numbers, dates, and units using `WeTextProcessingManager.normalize()`. This stage also includes specialized hyphen handling for Chinese to prevent misreading "-" as "minus" (`减`) [text_normalization_pipeline.py:141-190, 233-248]().
3.  **Robust Post-processing (`robust_post`)**: Final punctuation enforcement and whitespace refinement via a second pass of `normalize_tts_text` [text_normalization_pipeline.py:250-261]().

### Data Flow and Code Entity Mapping

The following diagram illustrates how raw text transitions through the pipeline stages and which code entities manage each transition.

**Diagram: Text Normalization Logic Flow**
```mermaid
graph TD
    Input["Raw Input Text"] --> Pre["robust_pre Stage"]
    
    subgraph "Stage 1: Robust Pre-processing"
        Pre --> RN1["normalize_tts_text()"]
        RN1 --> Prot["_protect_spans()"]
    end

    Prot --> LangDet["resolve_text_normalization_language()"]
    
    subgraph "Stage 2: Semantic Expansion"
        LangDet --> WTM["WeTextProcessingManager.normalize()"]
        WTM --> Hyphen["_rewrite_hyphens_before_zh_wetext()"]
        Hyphen --> ZH["tn.chinese.normalizer.Normalizer"]
        WTM --> EN["tn.english.normalizer.Normalizer"]
    end

    ZH --> Post["robust_post Stage"]
    EN --> Post["robust_post Stage"]

    subgraph "Stage 3: Final Refinement"
        Post --> RN2["normalize_tts_text()"]
        RN2 --> Punct["_ensure_terminal_punctuation_by_line()"]
    end

    Punct --> Output["Final TTS-Ready Text"]
```
**Sources:** [text_normalization_pipeline.py:193-261](), [tts_robust_normalizer_single_script.py:98-113]()

---

## Pipeline Orchestration

The orchestration is handled by `prepare_tts_request_texts()`, which coordinates the interaction between the static robust normalizer and the stateful `WeTextProcessingManager`.

### Key Components

*   **`prepare_tts_request_texts()`**: The main entry point that executes the three-stage pipeline and returns a dictionary containing normalized text and metadata [text_normalization_pipeline.py:193-201]().
*   **`resolve_text_normalization_language()`**: Detects whether to use Chinese (`zh`) or English (`en`) normalization based on CJK character presence, Latin alphabet presence, or a set of known `ENGLISH_VOICES` [text_normalization_pipeline.py:11, 131-138]().
*   **`WeTextProcessingManager`**: Manages the lifecycle of heavy `WeTextProcessing` resource loading. It uses a state machine (`pending` -> `running` -> `ready` / `failed`) to handle asynchronous initialization [text_normalization_pipeline.py:29-55]().

For implementation details on the state machine and language detection, see **[Pipeline Orchestration (text_normalization_pipeline.py)](#5.1)**.

**Sources:** [text_normalization_pipeline.py:29-138, 193-261]()

---

## Robust Normalizer

The `tts_robust_normalizer_single_script.py` module provides a non-semantic cleaning layer. Its primary goal is "Robustness Cleaning" rather than deciding how a word should be read.

### Primary Functions

*   **Token Protection**: Uses regex to identify and shield high-risk tokens like `_URL_RE`, `_FILELIKE_RE`, or `_DOT_TOKEN_RE` from being mangled by subsequent processing [tts_robust_normalizer_single_script.py:65-84, 159-178]().
*   **Structural Conversion**: Converts brackets (e.g., `【】`, `[]`, `{}`) into quotes via `_normalize_structural_punctuation` and collapses repeated punctuation (e.g., `......` becomes `。`) [tts_robust_normalizer_single_script.py:107-108, 232-236]().
*   **Script-Aware Spacing**: Implements rules for CJK/Latin boundaries in `_normalize_spaces`, ensuring appropriate spacing for mixed-language synthesis [tts_robust_normalizer_single_script.py:203-229]().

For details on specific regex patterns and cleaning rules, see **[Robust Normalizer (tts_robust_normalizer_single_script.py)](#5.2)**.

**Sources:** [tts_robust_normalizer_single_script.py:5-46, 98-113, 159-178, 203-236]()

---

## Resource Management

Because `WeTextProcessing` involves loading large finite-state transducer (FST) graphs, the system manages these resources lazily and thread-safely.

**Diagram: WeTextProcessing Resource Lifecycle**
```mermaid
sequenceDiagram
    participant App as "app.py / cli.py"
    participant WTM as "WeTextProcessingManager"
    participant TN as "WeTextProcessing Library"

    App->>WTM: "start()"
    Note over WTM: "Spawns 'wetext-preload' thread"
    WTM->>TN: "_ensure_normalizers_loaded()"
    Note right of TN: "Loads 'zh' and 'en' FST graphs"
    TN-->>WTM: "ZhNormalizer / EnNormalizer"
    WTM-->>App: "state = 'ready'"
    
    rect rgb(240, 240, 240)
    Note over App, TN: "During Inference"
    App->>WTM: "normalize(text, language)"
    WTM->>TN: "normalizer.normalize(text)"
    TN-->>WTM: "expanded_text"
    WTM-->>App: "normalized_text"
    end
```
**Sources:** [text_normalization_pipeline.py:57-74, 95-128]()

### Configuration Summary

| Feature | Component | Purpose |
| :--- | :--- | :--- |
| **Markdown Cleaning** | `_normalize_markdown_and_lines` | Removes `#`, `>`, and converts `text` to `text url` [tts_robust_normalizer_single_script.py:132-156](). |
| **Number Expansion** | `WeTextProcessing` | Converts `123` to `one hundred and twenty three` [text_normalization_pipeline.py:100-113](). |
| **CJK/Latin Spacing** | `_normalize_spaces` | Adds spaces between Chinese and English characters for clarity [tts_robust_normalizer_single_script.py:214-216](). |
| **Terminal Punctuation** | `_ensure_terminal_punctuation_by_line` | Ensures every line ends with a valid stop (e.g., `.`, `!`, `?`, `。`) [tts_robust_normalizer_single_script.py:113](). |

**Sources:** [tts_robust_normalizer_single_script.py:113, 132-156, 214-216](), [text_normalization_pipeline.py:100-113]()

---

# Page: Pipeline Orchestration (text_normalization_pipeline.py)

# Pipeline Orchestration (text_normalization_pipeline.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- text_normalization_pipeline.py
- tts_robust_normalizer_single_script.py

</details>



The text normalization pipeline serves as the preprocessing backbone of MOSS-TTS-Nano. Its primary purpose is to transform raw, potentially "noisy" input text (containing Markdown, URLs, or irregular punctuation) into a clean, standardized format suitable for the Text-to-Speech (TTS) engine [text_normalization_pipeline.py:193-202](). It coordinates a multi-stage "sandwich" process that combines heuristic cleaning with sophisticated linguistic normalization via `WeTextProcessing`.

## Pipeline Architecture

The orchestration logic follows a three-stage sequence designed to maximize robustness while ensuring semantic accuracy for Chinese and English text. This is primarily handled within `prepare_tts_request_texts()` [text_normalization_pipeline.py:193-210]().

### The Three-Stage Sandwich
1.  **Robust Pre-processing (`robust_pre`)**: Uses `normalize_tts_text` to perform non-semantic cleaning, such as stripping Markdown syntax, protecting URLs/emails from corruption, and converting structural brackets to quotes [text_normalization_pipeline.py:214-222]().
2.  **Linguistic Normalization (`wetext`)**: If enabled, the text is passed to `WeTextProcessingManager`. This stage performs semantic expansion (e.g., converting "123" to "one hundred twenty-three"). For Chinese text, it includes a specialized hyphen-rewriting step to prevent minus signs from being misread as "减" (jiǎn) in non-numeric contexts [text_normalization_pipeline.py:224-245]().
3.  **Robust Post-processing (`robust_post`)**: A final pass of `normalize_tts_text` ensures that any artifacts introduced by the linguistic normalizer (such as trailing spaces or inconsistent terminal punctuation) are resolved before synthesis [text_normalization_pipeline.py:247-255]().

### Data Flow Diagram
The following diagram illustrates the transformation of a raw request into normalized text ready for the model.

**TTS Text Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Input Text"]
    end

    subgraph "Code Entity Space (text_normalization_pipeline.py)"
        B["prepare_tts_request_texts()"]
        C["normalize_tts_text() (Stage: robust_pre)"]
        D["resolve_text_normalization_language()"]
        E["WeTextProcessingManager.normalize() (Stage: wetext)"]
        F["_rewrite_hyphens_before_zh_wetext()"]
        G["normalize_tts_text() (Stage: robust_post)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E -- "if language == 'zh'" --> F
    F --> G
    E -- "else" --> G
    G --> H["Final Normalized Text"]

    style B stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [text_normalization_pipeline.py:193-260](), [tts_robust_normalizer_single_script.py:98-114]()

---

## Language Resolution

Before linguistic normalization occurs, the system must determine the target locale. The function `resolve_text_normalization_language()` applies a prioritized heuristic [text_normalization_pipeline.py:131-138]():

| Priority | Logic | Result |
| :--- | :--- | :--- |
| 1 | Presence of CJK characters (`\u3400-\u9fff`) | `zh` |
| 2 | Presence of Latin letters (`[A-Za-z]`) | `en` |
| 3 | Voice name matches `ENGLISH_VOICES` (e.g., "Trump", "Bella") | `en` |
| 4 | Default fallback | `zh` |

**Sources:** [text_normalization_pipeline.py:11-11](), [text_normalization_pipeline.py:131-138]()

---

## WeTextProcessingManager

The `WeTextProcessingManager` class manages the lifecycle of the heavy `WeTextProcessing` normalization graphs. Since loading these graphs is computationally expensive and memory-intensive, the manager implements a state machine to handle lazy, asynchronous loading [text_normalization_pipeline.py:29-39]().

### State Machine
The manager tracks the initialization status using the following states [text_normalization_pipeline.py:35-37]():
*   **`pending`**: Initial state, waiting for the preload trigger.
*   **`running`**: Currently loading the `ZhNormalizer` and `EnNormalizer` instances into memory.
*   **`ready`**: Normalizers are loaded and available for use.
*   **`failed`**: An error occurred during loading (e.g., missing dependencies).

### Implementation Details
*   **Thread Safety**: Uses `threading.Lock` to prevent race conditions during state transitions and `_normalize_lock` to ensure sequential access to the underlying C++ normalizer bindings [text_normalization_pipeline.py:31-32]().
*   **Asynchronous Preloading**: The `start()` method spawns a daemon thread (`wetext-preload`) to load graphs without blocking the main application startup [text_normalization_pipeline.py:57-63]().
*   **Cache Management**: Chinese normalization uses a custom cache directory (`.cache/wetext_zh_no_erhua_keep_punct`) to store compiled FST (Finite State Transducer) graphs [text_normalization_pipeline.py:12-12](), [text_normalization_pipeline.py:104-111]().

**Component Relationship Diagram**
```mermaid
classDiagram
    class WeTextProcessingManager {
        -threading.Lock _lock
        -threading.Lock _normalize_lock
        -str _state
        -dict _normalizers
        +start()
        +ensure_ready()
        +normalize(text, prompt_text, language)
    }
    class TextNormalizationSnapshot {
        +str state
        +bool ready
        +bool available
    }
    class ZhNormalizer {
        +normalize(text)
    }
    class EnNormalizer {
        +normalize(text)
    }

    WeTextProcessingManager --> TextNormalizationSnapshot : snapshot()
    WeTextProcessingManager --> ZhNormalizer : _ensure_normalizers_loaded()
    WeTextProcessingManager --> EnNormalizer : _ensure_normalizers_loaded()
```
**Sources:** [text_normalization_pipeline.py:29-49](), [text_normalization_pipeline.py:95-114]()

---

## Robust Normalizer Integration

While `WeTextProcessing` handles linguistic rules, the `normalize_tts_text()` function (defined in `tts_robust_normalizer_single_script.py`) handles the structural integrity of the text. 

Key operations orchestrated by the pipeline via this module include:
1.  **Span Protection**: Identifying URLs, Emails, and Mentions and replacing them with placeholders (`___PROT0___`) so they are not split or altered by subsequent normalization steps [tts_robust_normalizer_single_script.py:159-178]().
2.  **Whitespace Handling**: Enforcing specific rules for CJK/Latin boundaries (adding a space between Chinese characters and English words) while removing spaces within Chinese character sequences [tts_robust_normalizer_single_script.py:203-229]().
3.  **Terminal Punctuation**: Ensuring every line ends with a valid terminal punctuation mark (e.g., `。`, `！`, or `？`) to provide the TTS model with clear prosodic boundaries [tts_robust_normalizer_single_script.py:113-113]().
4.  **Markdown Cleaning**: Stripping headers, list prefixes, and link syntax to prevent the model from attempting to "read" structural characters [tts_robust_normalizer_single_script.py:132-156]().

**Sources:** [tts_robust_normalizer_single_script.py:98-114](), [text_normalization_pipeline.py:214-222]()

---

# Page: Robust Normalizer (tts_robust_normalizer_single_script.py)

# Robust Normalizer (tts_robust_normalizer_single_script.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- text_normalization_pipeline.py
- tts_robust_normalizer_single_script.py

</details>



The Robust Normalizer is a non-semantic text cleaning layer designed to prepare raw input for TTS synthesis. Unlike semantic Text Normalization (TN) which expands numbers or dates into words, this module focuses on "robustness cleaning": protecting technical tokens (URLs, file paths), handling Markdown artifacts, normalizing punctuation, and enforcing whitespace rules for CJK (Chinese, Japanese, Korean) and Latin scripts.

## Overview and Purpose

The primary goal of `tts_robust_normalizer_single_script.py` is to ensure that the text fed into the model is free of structural noise that could cause synthesis glitches or unnatural prosody [tts_robust_normalizer_single_script.py:7-13](). It acts as both the first and last stage of the text normalization pipeline [text_normalization_pipeline.py:205-245]().

### Key Objectives
*   **Non-Semantic Cleaning**: Does not expand numbers, units, or dates [tts_robust_normalizer_single_script.py:9-9]().
*   **Token Protection**: Prevents corruption of high-risk tokens like `.map` files, URLs, emails, and hashtags [tts_robust_normalizer_single_script.py:10-10]().
*   **Structural Normalization**: Converts various brackets (`[]`, `{}`, `【】`) into standard quotes and collapses repeated punctuation [tts_robust_normalizer_single_script.py:11-19]().
*   **Script-Aware Whitespace**: Handles the specific spacing requirements between CJK characters and Latin tokens [tts_robust_normalizer_single_script.py:20-24]().

**Sources:** [tts_robust_normalizer_single_script.py:4-46](), [text_normalization_pipeline.py:205-245]()

---

## Normalization Pipeline Flow

The normalization process follows a strict sequence of transformations. The entry point is the `normalize_tts_text` function [tts_robust_normalizer_single_script.py:98-114]().

### Data Flow Diagram
This diagram maps the logical stages of normalization to the internal functions of the script.

"Text Normalization Flow"
```mermaid
graph TD
    Input["Raw Text Input"] --> Base["_base_cleanup()"]
    Base --> MD["_normalize_markdown_and_lines()"]
    MD --> Flow["_normalize_flow_arrows()"]
    Flow --> Prot["_protect_spans()"]
    Prot --> Underscore["_normalize_visible_underscores()"]
    Underscore --> Space1["_normalize_spaces()"]
    Space1 --> Struct["_normalize_structural_punctuation()"]
    Struct --> Repeat["_normalize_repeated_punctuation()"]
    Repeat --> Space2["_normalize_spaces()"]
    Space2 --> Restore["_restore_spans()"]
    Restore --> Term["_ensure_terminal_punctuation_by_line()"]
    Term --> Output["Normalized Text"]

    subgraph "Protection Layer"
        Prot
        Underscore
        Restore
    end
```
**Sources:** [tts_robust_normalizer_single_script.py:98-114]()

---

## Implementation Details

### 1. Base Cleanup and Markdown
The process begins by removing zero-width characters and normalizing line endings [tts_robust_normalizer_single_script.py:120-129](). It then strips Markdown syntax:
*   **Links**: `text` is converted to `text url` [tts_robust_normalizer_single_script.py:134-134]().
*   **Block Elements**: Removes headers (`#`), blockquotes (`>`), and list prefixes (`-`, `*`, `1.`) [tts_robust_normalizer_single_script.py:142-145]().
*   **Line Merging**: Individual lines are merged, ensuring each line ends with terminal punctuation [tts_robust_normalizer_single_script.py:151-156]().

### 2. Protected Span Substitution
To prevent the normalizer from breaking technical strings (like file extensions or URLs), the script uses a "Protect and Restore" pattern.

| Token Type | Regex Identifier | Example |
| :--- | :--- | :--- |
| URLs | `_URL_RE` | `https://example.com` |
| Emails | `_EMAIL_RE` | `user@domain.com` |
| Mentions/Hashtags | `_MENTION_RE`, `_HASHTAG_RE` | `@OpenMOSS`, `#TTS` |
| Dot Tokens | `_DOT_TOKEN_RE` | `.gitignore`, `.map` |
| File-like Paths | `_FILELIKE_RE` | `v2.3.1`, `app.js.map` |

**Mechanism**:
1.  `_protect_spans` identifies these tokens and replaces them with placeholders like `___PROT0___` [tts_robust_normalizer_single_script.py:159-178]().
2.  `_normalize_visible_underscores` converts `_` to spaces, but only for text *not* inside a protected placeholder [tts_robust_normalizer_single_script.py:187-193]().
3.  After all punctuation and whitespace rules are applied, `_restore_spans` swaps the placeholders back for the original strings [tts_robust_normalizer_single_script.py:181-184]().

### 3. CJK/Latin Whitespace Rules
The normalizer applies specific logic for `_CJK` (Chinese/Japanese characters) and `_LATINISH` (Latin letters or protected tokens) [tts_robust_normalizer_single_script.py:59-88]().

*   **Internal CJK**: Spaces between two CJK characters are deleted [tts_robust_normalizer_single_script.py:208-208]().
*   **CJK-Latin Boundary**: A single space is enforced between a CJK character and a Latin/Protected token [tts_robust_normalizer_single_script.py:215-216]().
*   **CJK-Digit Boundary**: Spaces between CJK and pure digits are removed [tts_robust_normalizer_single_script.py:211-212]().
*   **Punctuation Spacing**: Spaces are removed before/after Chinese punctuation [tts_robust_normalizer_single_script.py:222-225]().

### 4. Punctuation Normalization
The script collapses various symbols to prevent the TTS model from encountering unexpected character sequences.

*   **Structural**: `[]`, `{}`, `【】`, `『』`, and `「」` are converted to standard double quotes [tts_robust_normalizer_single_script.py:234-236]().
*   **Repeated Symbols**: `......` or `……` are collapsed to a single full stop `。` [tts_robust_normalizer_single_script.py:257-257](). Multiple `!!!` or `???` are simplified to `!` or `?!` [tts_robust_normalizer_single_script.py:258-259]().
*   **Arrows**: Flow symbols like `->` or `→` are converted to commas `，` to provide a natural pause [tts_robust_normalizer_single_script.py:196-200]().
*   **Terminal Enforcement**: Every line is forced to end with a valid terminal punctuation mark via `_ensure_terminal_punctuation_by_line` [tts_robust_normalizer_single_script.py:113-113]().

**Sources:** [tts_robust_normalizer_single_script.py:120-278]()

---

## Integration in Pipeline

The Robust Normalizer is integrated into the `prepare_tts_request_texts` function in `text_normalization_pipeline.py`. It is typically run in a "sandwich" configuration around the semantic `WeTextProcessing` stage [text_normalization_pipeline.py:205-245]().

"Integration with Orchestration Layer"
```mermaid
graph LR
    Raw["Raw Text"] -- "Stage: robust_pre" --> RobustPre["normalize_tts_text()"]
    RobustPre -- "Stage: wetext" --> WeText["WeTextProcessingManager.normalize()"]
    WeText -- "Stage: robust_post" --> RobustPost["normalize_tts_text()"]
    RobustPost --> Final["Final TTS Input"]

    subgraph "text_normalization_pipeline.py"
        RobustPre
        WeText
        RobustPost
    end
    subgraph "tts_robust_normalizer_single_script.py"
        normalize_tts_text["normalize_tts_text()"]
    end
    
    RobustPre -.-> normalize_tts_text
    RobustPost -.-> normalize_tts_text
```

**Sources:** [text_normalization_pipeline.py:205-245](), [text_normalization_pipeline.py:9-9]()

---

# Page: ONNX Backend

# ONNX Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app_onnx.py
- infer_onnx.py
- onnx/export_hf_to_tts_onnx.py
- onnx/export_moss_tts_browser_onnx.py
- onnx_tts_runtime.py
- ort_cpu_runtime.py

</details>



The **ONNX Backend** provides a high-performance inference stack for MOSS-TTS-Nano that eliminates the dependency on PyTorch for production environments. This backend is designed for deployment on edge devices and servers where low latency and minimal resource overhead are critical. It consists of an export pipeline that converts HuggingFace models into optimized ONNX sub-graphs, a native `onnxruntime` implementation for autoregressive generation, and a web adapter for seamless integration into the FastAPI application.

### Architecture Overview

The ONNX backend replaces the `torch`-based `NanoTTSService` with an `OnnxTtsRuntime` that manages model execution via `onnxruntime`.

Title: ONNX Backend Component Relationship
```mermaid
graph TD
    subgraph "Export Pipeline"
        A["export_hf_to_tts_onnx.py"] --> B["ONNX Sub-graphs"]
        B --> C["Shared Weights (.data)"]
    end

    subgraph "Runtime Layer"
        D["OnnxTtsRuntime"] --> E["OrtCpuRuntime"]
        E --> F["ONNX Sessions"]
        F --> G["KV-Cache Management"]
    end

    subgraph "Interface Layer"
        H["app_onnx.py"] --> D
        I["infer_onnx.py"] --> D
    end

    C -.-> F
```
Sources: [onnx/export_hf_to_tts_onnx.py:1-20](), [onnx_tts_runtime.py:1-30](), [app_onnx.py:42-61]()

---

### 6.1 ONNX Model Export
The export process decomposes the monolithic transformer into specialized sub-graphs to optimize for different stages of the generation process (prefill vs. decoding).

*   **Pipeline**: Uses `export_hf_to_tts_onnx.py` to orchestrate the conversion of both the TTS model and the Audio Tokenizer (Codec).
*   **Sub-graphs**: Generates five specific graphs: `prefill`, `decode_step`, `local_decoder`, `local_cached_step`, and `local_fixed_sampled_frame`.
*   **Weight De-duplication**: To reduce disk footprint and memory usage, shared weights are extracted into `moss_tts_global_shared.data` and `moss_tts_local_shared.data`.
*   **Graph Patching**: Includes specialized logic for RoPE (Rotary Positional Embeddings) and KV-cache flattening to ensure compatibility with `onnxruntime`.

For details, see [ONNX Model Export](#6.1).

Sources: [onnx/export_hf_to_tts_onnx.py:147-166](), [onnx/export_moss_tts_browser_onnx.py:85-116]()

---

### 6.2 ONNX Runtime Layer
The runtime layer implements the complex two-level autoregressive generation loop (Text-to-Audio and Audio-to-Waveform) using `onnxruntime` sessions.

*   **OrtCpuRuntime**: A low-level class that manages ONNX sessions, execution providers (CPU/CUDA), and the internal generation state including KV-caches and sampling.
*   **OnnxTtsRuntime**: A high-level interface that handles asset management, HuggingFace auto-downloads, and the full synthesis pipeline. It coordinates inter-chunk pause insertion and reference audio encoding.
*   **Streaming**: Implements `CodecStreamingDecodeSession` for real-time audio playback, allowing audio to be emitted before the entire sequence is generated.

For details, see [ONNX Runtime Layer (OrtCpuRuntime & OnnxTtsRuntime)](#6.2).

Title: Runtime Code Entity Mapping
```mermaid
graph LR
    subgraph "onnx_tts_runtime.py"
        RUNTIME["OnnxTtsRuntime"]
    end

    subgraph "ort_cpu_runtime.py"
        ORT["OrtCpuRuntime"]
        SESS["CodecStreamingDecodeSession"]
        SAMP["_sample_from_scores"]
    end

    RUNTIME -- "calls" --> ORT
    ORT -- "manages" --> SESS
    ORT -- "uses" --> SAMP
```
Sources: [onnx_tts_runtime.py:230-250](), [ort_cpu_runtime.py:137-179](), [ort_cpu_runtime.py:734-760]()

---

### 6.3 ONNX Inference Scripts & Web App
The ONNX backend is exposed through CLI tools and a specialized version of the web application.

*   **infer_onnx.py**: A standalone script for testing ONNX inference. It supports various sampling modes (`greedy`, `fixed`, `full`) and streaming flags.
*   **app_onnx.py**: Adapts the existing FastAPI web application to use the ONNX backend. It uses the `OnnxNanoTTSServiceAdapter` to monkeypatch the UI and handle request management via `OnnxRequestRuntimeManager`.
*   **Execution Providers**: Allows users to select between `cpu` and `cuda` (if `onnxruntime-gpu` is installed) via the `--execution-provider` flag.

For details, see [ONNX Inference Scripts & Web App](#6.3).

Title: Web Application Integration
```mermaid
graph TD
    subgraph "app_onnx.py"
        ADAPT["OnnxNanoTTSServiceAdapter"]
        MGR["OnnxRequestRuntimeManager"]
    end

    subgraph "onnx_tts_runtime.py"
        ONNX_RT["OnnxTtsRuntime"]
    end

    subgraph "infer_onnx.py"
        CLI["main()"]
    end

    ADAPT -- "wraps" --> ONNX_RT
    CLI -- "instantiates" --> ONNX_RT
    MGR -- "allocates threads for" --> ADAPT
```
Sources: [app_onnx.py:42-75](), [infer_onnx.py:151-180](), [app_onnx.py:314-340]()

---

# Page: ONNX Model Export

# ONNX Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- onnx/export_hf_to_tts_onnx.py
- onnx/export_moss_tts_browser_onnx.py

</details>



The MOSS-TTS-Nano codebase provides a specialized export pipeline to convert PyTorch Hugging Face checkpoints into optimized ONNX artifacts. This process is designed to enable high-performance, cross-platform inference (including browser-based execution) by removing the PyTorch dependency and implementing custom graph optimizations such as KV-cache flattening and weight de-duplication.

## Export Pipeline Overview

The export process is orchestrated by two primary scripts:
1.  **`export_hf_to_tts_onnx.py`**: The high-level entry point that manages the end-to-end workflow, including script orchestration, shared weight extraction, and metadata generation [onnx/export_hf_to_tts_onnx.py:17-35]().
2.  **`export_moss_tts_browser_onnx.py`**: The core export logic that defines the sub-graph architectures, performs the actual `torch.onnx.export` calls, and implements graph-level patches for RoPE and attention [onnx/export_moss_tts_browser_onnx.py:36-48]().

### Data Flow and Sub-graph Architecture

The pipeline decomposes the monolithic TTS model into five distinct sub-graphs to optimize for different stages of the autoregressive generation process.

| Sub-graph | Purpose | Key Inputs |
| :--- | :--- | :--- |
| **Prefill** | Processes the initial prompt (text + audio tokens) to generate the first set of KV-caches. | `input_ids`, `attention_mask` |
| **Decode Step** | Generates a single token for the global transformer using existing KV-caches. | `input_ids`, `past_key_values`, `attention_mask` |
| **Local Decoder** | Processes the local (RVQ) decoder's initial state. | `input_ids` |
| **Local Cached Step** | Autoregressive step for the local decoder using KV-caches. | `input_ids`, `past_key_values` |
| **Local Fixed Sampled** | A fused graph containing the local decoder and sampling logic with fixed hyperparameters. | `input_ids`, `past_key_values` |

**Sources:** [onnx/export_hf_to_tts_onnx.py:147-166](), [onnx/export_moss_tts_browser_onnx.py:1120-1160]()

## Implementation Details

### KV-Cache Flattening
To maintain compatibility with ONNX Runtime's requirement for static or predictable input/output counts, the nested tuple structure of PyTorch's `past_key_values` is flattened into a linear sequence of tensors [onnx/export_moss_tts_browser_onnx.py:61-65](). Each layer contributes two tensors (Key and Value) to the flattened list.

### RoPE Attention Graph Patching
Standard RoPE (Rotary Positional Embedding) implementations using `torch.stack` can lead to incorrect axis lowering in ONNX [onnx/export_moss_tts_browser_onnx.py:68-70](). The exporter uses a custom `rotate_half` function that employs `torch.cat` on a specific dimension to ensure the RoPE logic remains mathematically sound within the exported graph [onnx/export_moss_tts_browser_onnx.py:71-74]().

### Shared Weight De-duplication
Since the five sub-graphs share a significant portion of their weights (e.g., the transformer layers are shared between Prefill and Decode Step), the pipeline extracts these into shared external data files to reduce the total disk footprint [onnx/export_hf_to_tts_onnx.py:97-128]().

*   **`moss_tts_global_shared.data`**: Contains shared weights for the global transformer sub-graphs [onnx/export_hf_to_tts_onnx.py:151-152]().
*   **`moss_tts_local_shared.data`**: Contains shared weights for the local decoder sub-graphs [onnx/export_hf_to_tts_onnx.py:153-155]().

## System Entity Map

The following diagram illustrates the relationship between the export scripts and the resulting ONNX artifacts.

**Export Pipeline Entity Relationship**
```mermaid
graph TD
    A["export_hf_to_tts_onnx.py"] -- "Calls" --> B["export_moss_tts_browser_onnx.py"]
    B -- "Exports" --> C["moss_tts_prefill.onnx"]
    B -- "Exports" --> D["moss_tts_decode_step.onnx"]
    B -- "Exports" --> E["moss_tts_local_decoder.onnx"]
    
    A -- "Extracts Shared Weights" --> F["moss_tts_global_shared.data"]
    A -- "Extracts Shared Weights" --> G["moss_tts_local_shared.data"]
    
    C -. "References" .-> F
    D -. "References" .-> F
    E -. "References" .-> G
    
    A -- "Generates" --> H["moss_tts_onnx_config.json"]
    
    subgraph "Export Artifacts"
        C
        D
        E
        F
        G
        H
    end
```
**Sources:** [onnx/export_hf_to_tts_onnx.py:147-166](), [onnx/export_hf_to_tts_onnx.py:187-210]()

## Internal Export Logic

The `export_moss_tts_browser_onnx.py` script wraps the original model in helper classes like `ExportableGlobalTransformerCore` to provide ONNX-friendly interfaces for attention and mask generation.

**Sub-graph Generation Flow**
```mermaid
graph TD
    Start["AutoModelForCausalLM.from_pretrained"] --> Wrap["Wrap in ExportableGlobalTransformerCore"]
    Wrap --> Prefill["Export Prefill Graph"]
    Wrap --> Decode["Export Decode Step Graph"]
    
    subgraph "Optimization Layer"
        Flatten["_flatten_past_key_values"]
        RoPE["apply_rotary_pos_emb"]
        Heads["_split_heads / _merge_heads"]
    end
    
    Prefill --> Flatten
    Decode --> Flatten
    Flatten --> RoPE
```
**Sources:** [onnx/export_moss_tts_browser_onnx.py:85-106](), [onnx/export_moss_tts_browser_onnx.py:1120-1160]()

### Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `merge_shared_external_data` | `export_hf_to_tts_onnx.py` | Scans initializers across models and merges identical tensors into a single `.data` file [onnx/export_hf_to_tts_onnx.py:97-128](). |
| `externalize_onnx_file` | `export_hf_to_tts_onnx.py` | Converts a standard ONNX model to use external data storage [onnx/export_hf_to_tts_onnx.py:49-69](). |
| `_run_attention` | `export_moss_tts_browser_onnx.py` | Re-implementation of the GPT-2 style attention for the Prefill stage with explicit mask handling [onnx/export_moss_tts_browser_onnx.py:107-168](). |
| `_run_decode_attention` | `export_moss_tts_browser_onnx.py` | Optimized attention for single-token decoding using KV-caches [onnx/export_moss_tts_browser_onnx.py:170-220](). |

**Sources:** [onnx/export_hf_to_tts_onnx.py:49-128](), [onnx/export_moss_tts_browser_onnx.py:85-220]()

---

# Page: ONNX Runtime Layer (OrtCpuRuntime & OnnxTtsRuntime)

# ONNX Runtime Layer (OrtCpuRuntime & OnnxTtsRuntime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- onnx_tts_runtime.py
- ort_cpu_runtime.py

</details>



The ONNX Runtime Layer provides a high-performance, PyTorch-independent inference stack for MOSS-TTS-Nano. It is designed for production environments and edge deployment, utilizing `onnxruntime` to execute exported model graphs. This layer is divided into two primary components: `OrtCpuRuntime`, which handles low-level session management and the complex two-level autoregressive generation loop, and `OnnxTtsRuntime`, which manages high-level assets, text preprocessing, and the synthesis pipeline.

## OrtCpuRuntime: Session & Generation Logic

The `OrtCpuRuntime` class serves as the core engine for executing ONNX models. It manages multiple `ort.InferenceSession` instances corresponding to the exported sub-graphs (prefill, decode_step, local_decoder, etc.) and implements the sampling logic required for the Cat/RVQ architecture.

### Key Responsibilities
- **Session Management**: Initializes ONNX sessions with specific execution providers (CPU or CUDA) [ort_cpu_runtime.py:34-58]().
- **Two-Level Autoregressive Loop**: Implements the `generate()` method, which orchestrates the generation of global (text/semantic) tokens and local (acoustic/RVQ) tokens [ort_cpu_runtime.py:533-685]().
- **Adaptive Streaming Budget**: Dynamically adjusts the number of frames decoded per stream chunk to maintain real-time performance [ort_cpu_runtime.py:447-463]().

### CodecStreamingDecodeSession
For streaming inference, `OrtCpuRuntime` utilizes a `CodecStreamingDecodeSession`. This session maintains the internal state of the EnCodec/Audio-Tokenizer decoder, allowing for incremental waveform generation without re-processing the entire token sequence [ort_cpu_runtime.py:404-445]().

### Adaptive Budget Logic
The `_resolve_stream_decode_frame_budget` function calculates how many audio frames to decode in a single burst based on the current generation progress. It uses a "ramp-up" strategy (e.g., 4, 6, 8, 12 frames) to minimize initial latency while ensuring long-term throughput [ort_cpu_runtime.py:447-463]().

| Parameter | Role | Source |
| :--- | :--- | :--- |
| `SAMPLE_MODE_FULL` | Full autoregressive sampling (standard) | [ort_cpu_runtime.py:15]() |
| `SAMPLE_MODE_FIXED` | Fixed sampling for deterministic output | [ort_cpu_runtime.py:14]() |
| `SAMPLE_MODE_GREEDY` | Greedy decoding (highest probability) | [ort_cpu_runtime.py:13]() |

**Sources:** [ort_cpu_runtime.py:1-800]()

---

## OnnxTtsRuntime: Asset & Pipeline Management

The `OnnxTtsRuntime` class wraps `OrtCpuRuntime` to provide a user-friendly API for speech synthesis. It handles the "Natural Language" side of the process, including text normalization and reference audio encoding.

### Asset Management and Auto-Download
`OnnxTtsRuntime` includes logic to automatically fetch required ONNX models from HuggingFace if they are not found locally. It verifies the presence of a `browser_poc_manifest.json` to ensure the model directory is valid [onnx_tts_runtime.py:154-173]().

### Synthesis Pipeline Flow
The synthesis process follows these steps:
1.  **Text Normalization**: Uses `prepare_tts_request_texts` to clean and structure input [onnx_tts_runtime.py:16]().
2.  **Reference Encoding**: If in `voice_clone` mode, the reference audio is encoded into tokens using the ONNX-based Audio Tokenizer [onnx_tts_runtime.py:410-441]().
3.  **Chunked Synthesis**: Long texts are split into sentences or clauses.
4.  **Inter-chunk Pause Insertion**: Inserts silent frames between synthesized chunks to improve prosody and naturalness [onnx_tts_runtime.py:38-42]().

### Data Flow: Text to Waveform
The following diagram illustrates the data flow from raw text input through the ONNX runtime entities to the final audio output.

**Title: ONNX Runtime Data Flow**
```mermaid
graph TD
    InputText["Raw Text Input"] --> Normalizer["prepare_tts_request_texts()"]
    Normalizer --> Chunker["_prepare_text_for_sentence_chunking()"]
    Chunker --> Runtime["OnnxTtsRuntime.synthesize()"]
    
    subgraph "OnnxTtsRuntime (High Level)"
        Runtime --> RefEncoder["_encode_reference_audio()"]
        RefEncoder --> GenLoop["OrtCpuRuntime.generate()"]
    end
    
    subgraph "OrtCpuRuntime (Low Level)"
        GenLoop --> Prefill["Session: prefill_session"]
        Prefill --> DecodeStep["Session: decode_step_session"]
        DecodeStep --> LocalDec["Session: local_decoder_session"]
        LocalDec --> Codec["Session: codec_decoder_session"]
    end
    
    Codec --> Waveform["Final Waveform (NumPy)"]
```
**Sources:** [onnx_tts_runtime.py:1-500](), [ort_cpu_runtime.py:533-750]()

---

## Code Entity Mapping

To assist developers in navigating the codebase, the following diagram maps system components to their specific class and function implementations within the ONNX layer.

**Title: ONNX Layer Entity Mapping**
```mermaid
graph LR
    subgraph "Asset Layer"
        A1["Asset Manager"] --- E1["ensure_browser_onnx_model_dir"]
        A2["Downloader"] --- E2["_snapshot_download_repo"]
    end

    subgraph "Execution Layer"
        B1["Session Wrapper"] --- F1["OrtCpuRuntime"]
        B2["Stream State"] --- F2["CodecStreamingDecodeSession"]
        B3["Budgeter"] --- F3["_resolve_stream_decode_frame_budget"]
    end

    subgraph "Sampling Layer"
        C1["Logit Processor"] --- G1["_apply_repetition_penalty"]
        C2["Sampler"] --- G2["_sample_from_scores"]
    end

    E1 -.-> F1
    F1 -.-> G1
    F1 -.-> G2
```
**Sources:** [onnx_tts_runtime.py:154-173](), [ort_cpu_runtime.py:6-28](), [ort_cpu_runtime.py:105-113](), [ort_cpu_runtime.py:137-180]()

### Generation Loop Details
The `OrtCpuRuntime.generate` function implements a complex nested loop:
1.  **Global Prefill**: Processes the prompt (text + reference audio) to initialize the KV-cache [ort_cpu_runtime.py:588-605]().
2.  **Global Decoding**: Generates the next text/semantic token [ort_cpu_runtime.py:608-624]().
3.  **Local Decoding**: For each global token, the `local_decoder` generates multiple acoustic tokens (RVQ levels) [ort_cpu_runtime.py:643-662]().
4.  **Audio Decoding**: The acoustic tokens are passed to the codec session to produce PCM samples [ort_cpu_runtime.py:673-685]().

**Sources:** [ort_cpu_runtime.py:533-750]()

---

# Page: ONNX Inference Scripts & Web App

# ONNX Inference Scripts & Web App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app_onnx.py
- infer_onnx.py

</details>



This page documents the user-facing entrypoints and the web application adapter for the ONNX-based inference stack. These components allow running MOSS-TTS-Nano without a PyTorch dependency, utilizing `onnxruntime` for high-performance CPU or GPU execution.

## CLI Entrypoint: infer_onnx.py

`infer_onnx.py` serves as the primary command-line interface for the ONNX runtime. It orchestrates the lifecycle of the `OnnxTtsRuntime`, from model acquisition to waveform generation.

### Key Capabilities
*   **Automatic Asset Management**: If `--model-dir` is omitted, the script automatically downloads ONNX assets to the default directory [infer_onnx.py:25-31]().
*   **Sampling Modes**: Supports three distinct sampling strategies via `--sample-mode`: `greedy`, `fixed` (hyperparameter sampled frame), and `full` (host-sampled full frame) [infer_onnx.py:53-57]().
*   **Streaming Flag**: Includes `--realtime-streaming-decode` to toggle the internal codec streaming decode path, which is optimized for low-latency output [infer_onnx.py:68-75]().
*   **Text Processing**: Integrates the normalization pipeline, allowing users to enable or disable `WeTextProcessing` and robust cleanup via CLI flags [infer_onnx.py:98-123]().

### Data Flow in infer_onnx.py
The script follows a linear execution path to transform raw text into a saved `.wav` file.

Title: infer_onnx.py Execution Flow
```mermaid
graph TD
    A["main() [infer_onnx.py:151]"] --> B["parse_args() [infer_onnx.py:22]"]
    B --> C["OnnxTtsRuntime Init [infer_onnx.py:154]"]
    C --> D["resolve_text() [infer_onnx.py:133]"]
    D --> E["prepare_synthesis_text() [infer_onnx.py:173]"]
    E --> F["synthesize_to_file() [infer_onnx.py:186]"]
    F --> G["_write_waveform_to_wav() [onnx_tts_runtime.py]"]
```
Sources: [infer_onnx.py:22-186](), [onnx_tts_runtime.py:8-24]()

## Web Application: app_onnx.py

`app_onnx.py` provides a FastAPI-based web interface specifically tailored for the ONNX backend. It reuses the frontend and API routing logic from the standard `app.py` but replaces the PyTorch `NanoTTSService` with an ONNX-compatible adapter.

### OnnxNanoTTSServiceAdapter
This class acts as a shim to make `OnnxTtsRuntime` compatible with the service interface expected by the FastAPI routes.

*   **Hardware Abstraction**: It maps `onnxruntime` execution providers (EPs) to a standard `device` object for UI compatibility [app_onnx.py:34-40]().
*   **Attribute Monkeypatching**: It simulates PyTorch-specific attributes like `dtype` and `attn_implementation` to satisfy the web UI's status displays [app_onnx.py:66-72]().
*   **Warmup Logic**: Implements a `warmup()` method that synthesizes a short string ("Warmup.") to initialize the ONNX sessions and prevent first-request latency [app_onnx.py:80-98]().

### OnnxRequestRuntimeManager
To handle thread safety and execution provider selection per request, the application uses a specialized manager.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `OnnxRequestRuntimeManager` | Manages a singleton `OnnxNanoTTSServiceAdapter` and provides context-managed access. | [app_onnx.py:214-230]() |
| `OnnxDeviceInfo` | Translates ONNX Execution Providers into human-readable device strings (e.g., "cuda", "cpu"). | [app_onnx.py:34-40]() |
| `UI Monkeypatching` | Modifies the legacy `index.html` template to include ONNX-specific controls like `sample_mode`. | [app_onnx.py:260-290]() |

### Implementation Details

#### Execution Provider Selection
The adapter allows selecting between `cpu` and `cuda` (if `onnxruntime-gpu` is installed) via the `execution_provider` argument [app_onnx.py:49-59](). It configures the `intra_op_num_threads` based on the `cpu_threads` parameter to optimize performance on multi-core systems [app_onnx.py:75-76]().

#### UI Customization
Since the ONNX backend supports different sampling modes than the PyTorch backend, `app_onnx.py` overrides the `_render_index_html` function. It injects a "Sampling Mode" dropdown into the web interface, allowing users to switch between `fixed`, `full`, and `greedy` at runtime [app_onnx.py:267-279]().

Title: ONNX Web App Architecture
```mermaid
graph LR
    subgraph "Web Layer"
        FastAPI["FastAPI App [app.py]"]
        Adapter["OnnxNanoTTSServiceAdapter [app_onnx.py:42]"]
    end

    subgraph "Management"
        Manager["OnnxRequestRuntimeManager [app_onnx.py:214]"]
        Normalizer["WeTextProcessingManager [text_normalization_pipeline.py]"]
    end

    subgraph "Inference Engine"
        Runtime["OnnxTtsRuntime [onnx_tts_runtime.py]"]
        ORT["onnxruntime Session"]
    end

    FastAPI --> Manager
    Manager --> Adapter
    Adapter --> Runtime
    Runtime --> Normalizer
    Runtime --> ORT
```
Sources: [app_onnx.py:42-230](), [app_onnx.py:260-290](), [text_normalization_pipeline.py:25-25]()

## Key Functions & Methods

### Sampling Mode Resolution
The adapter includes logic to ensure that if `do_sample` is disabled in the UI, the backend correctly falls back to `greedy` mode regardless of the dropdown selection.
[app_onnx.py:133-141]()

### Result Payload Formatting
The `_format_result_payload` method constructs the JSON response for the frontend, ensuring that ONNX-specific metadata (like the execution provider used) is correctly reported to the client.
[app_onnx.py:142-166]()

Sources: [app_onnx.py:1-290](), [infer_onnx.py:1-186]()

---

# Page: Finetuning

# Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- finetuning/README.md
- finetuning/README_zh.md
- finetuning/sft.py

</details>



The `finetuning/` directory provides a comprehensive Supervised Finetuning (SFT) workflow for the MOSS-TTS-Nano architecture. This pipeline is designed to transform raw audio-text pairs into specialized model checkpoints for tasks such as specific speaker adaptation or reference-conditioned voice cloning.

The workflow follows a strict linear progression: raw data collection, audio code pre-computation (encoding), teacher-forcing sample packing, and finally distributed training using the `accelerate` library.

### High-Level Workflow

The finetuning process is orchestrated through several specialized scripts:

1.  **Data Preparation**: `prepare_data.py` uses the audio codec to convert raw waveforms into discrete tokens (`audio_codes`).
2.  **Dataset Packing**: `dataset.py` handles the logic of merging text, instructions, and audio tokens into sequences suitable for the LLM.
3.  **Training**: `sft.py` executes the training loop with support for mixed-precision (bf16) and Distributed Data Parallel (DDP).
4.  **Verification**: `verify.py` provides a lightweight inference utility to test the resulting checkpoints.

For a streamlined experience, the `run_train.sh` shell script can chain these steps together [finetuning/README.md:200-206]().

### Finetuning Data Flow
The following diagram illustrates the transformation of raw input data into a deployable model checkpoint.

**Diagram: Finetuning Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Raw Input Space"
        A["raw_data.jsonl"] --> B["prepare_data.py"]
        WAV["*.wav files"] --> B
    end

    subgraph "Code Entity Space"
        B -- "Encode via MOSS-Audio-Tokenizer-Nano" --> C["prepared_data.jsonl"]
        C --> D["MossTTSNanoSFTDataset"]
        D -- "Teacher Forcing Packing" --> E["sft.py"]
        
        subgraph "Training Process"
            E --> F["Accelerator.backward()"]
            F --> G["Checkpoint Save"]
        end
    end

    subgraph "Output Space"
        G --> H["checkpoint-last/"]
        H --> I["verify.py"]
    end
```
Sources: [finetuning/README.md:3-9](), [finetuning/sft.py:26-27](), [finetuning/README.md:237-246]()

---

## Data Preparation

Before training can begin, raw audio must be converted into the discrete representation used by the model. The `prepare_data.py` script manages this by loading the `MOSS-Audio-Tokenizer-Nano` and processing a JSONL manifest containing file paths and text.

The pipeline supports two primary formats:
*   **Plain Pairs**: Simple `text` and `audio` fields [finetuning/README.md:34-39]().
*   **Voice Cloning**: Includes an additional `ref_audio` field used to condition the model on a specific speaker [finetuning/README.md:41-52]().

To handle large datasets, `prepare_data.py` supports multi-GPU parallel encoding via `accelerate launch`, which outputs sharded JSONL files (e.g., `rank00000-of-00016.jsonl`) [finetuning/README.md:99-116]().

For details, see [Data Preparation (prepare_data.py & dataset.py)](#7.1).

---

## Training & Verification

Training is performed by `sft.py`, which implements a standard supervised finetuning loop for causal language models. The script is optimized for efficiency, with a peak memory usage of approximately **3.23 GiB** on a single GPU using `bf16` mixed precision and a sequence length of 1024 [finetuning/README.md:186-188]().

### Training Configuration
The trainer uses several key parameters to balance text and audio learning:
*   `--channelwise-loss-weight`: Allows weighting the loss differently for the text head versus the multiple RVQ audio heads [finetuning/sft.py:83-90]().
*   `--max-length`: Defines the fixed sequence length for sample truncation and padding [finetuning/sft.py:63-63]().
*   `--mixed-precision`: Defaults to `bf16` for modern GPU architectures [finetuning/sft.py:80-80]().

### Verification
Once training is complete, `verify.py` is used to run quick inference checks in either `voice_clone` or `continuation` modes to ensure the model has learned the target patterns [finetuning/README.md:230-236]().

For details, see [Training & Verification (sft.py, run_train.sh, verify.py)](#7.2).

---

## System Integration
This diagram maps the finetuning components to the core runtime entities described in earlier sections of the documentation.

**Diagram: Finetuning to Runtime Mapping**
```mermaid
graph LR
    subgraph "Finetuning Components"
        SFT["sft.py"]
        PREP["prepare_data.py"]
    end

    subgraph "Core Runtime Entities"
        MODEL["AutoModelForCausalLM"]
        TOKENIZER["AutoTokenizer"]
        CODEC["MOSS-Audio-Tokenizer-Nano"]
    end

    PREP -- "uses" --> CODEC
    SFT -- "loads" --> MODEL
    SFT -- "loads" --> TOKENIZER
    SFT -- "outputs" --> CKPT["Checkpoint Directory"]
    CKPT -- "compatible with" --> NanoTTSService["NanoTTSService (Section 3.1)"]
```
Sources: [finetuning/sft.py:19-20](), [finetuning/sft.py:54-55](), [finetuning/README.md:192-198]()

---

# Page: Data Preparation (prepare_data.py & dataset.py)

# Data Preparation (prepare_data.py & dataset.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- finetuning/dataset.py
- finetuning/datasets/seed_tts_eval_text_speech_pair.codes.sample10.jsonl
- finetuning/prepare_data.py

</details>



This page documents the data preprocessing and loading pipeline for finetuning MOSS-TTS-Nano. The pipeline transforms raw text-audio pairs into quantized audio codes and packs them into a format suitable for autoregressive training.

## 1. Overview

The data preparation pipeline consists of two primary stages:
1.  **Offline Pre-computation (`prepare_data.py`)**: Uses the MOSS-Audio-Tokenizer-Nano codec to convert raw audio files into discrete tokens (audio codes). This process supports multi-GPU parallelization to handle large datasets efficiently.
2.  **On-the-fly Dataset Loading (`dataset.py`)**: Implements the `MossTTSNanoSFTDataset` which handles text tokenization, sequence packing, and the creation of teacher-forcing labels with appropriate masking.

### Data Flow Diagram

The following diagram illustrates the transition from raw input files to the tensors consumed by the trainer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSONL (Raw)"] -- "text: 'Hello'" --> B["prepare_data.py"]
        WAV["WAV Files"] -- "Audio Waveform" --> B
    end

    subgraph "Intermediate Space"
        B -- "batch_encode()" --> C["JSONL (Encoded)"]
        C -- "audio_codes: [[...]]" --> D["MossTTSNanoSFTDataset"]
    end

    subgraph "Code Entity Space"
        D -- "collate_fn()" --> E["Model Training (sft.py)"]
        F["HuggingFace Tokenizer"] -- "encode_text()" --> D
        G["Model Config"] -- "audio_pad_token_id" --> D
    end
```

**Sources:** [finetuning/prepare_data.py:31-49](), [finetuning/dataset.py:67-81]()

---

## 2. Pre-computation Pipeline (`prepare_data.py`)

The `prepare_data.py` script is designed to process large-scale datasets by pre-encoding audio into the discrete codes required by the LLM. This prevents the training process from being bottlenecked by audio loading and codec inference.

### Key Features
*   **Multi-GPU Parallelism**: Uses `accelerate launch` to shard the input JSONL across multiple processes [finetuning/prepare_data.py:173-187]().
*   **Audio Normalization**: Automatically resamples audio to the codec's target sample rate (e.g., 48kHz) and handles channel conversion (mono to stereo or vice versa) [finetuning/prepare_data.py:96-113]().
*   **Partial VQ Encoding**: Supports the `--n-vq` flag to truncate the number of quantizer layers stored, reducing storage space if only a subset of codebooks is needed [finetuning/prepare_data.py:38-38]().

### Data Sharding & Output
The script divides records based on the `world_size` and `rank` of the current process [finetuning/prepare_data.py:181-187](). Output files are named using a shard convention (e.g., `output.jsonl.shard-00001-of-00008`) when the `--save-shard-suffix` flag is used [finetuning/prepare_data.py:47-47]().

### Audio Code Generation Flow
```mermaid
graph LR
    subgraph "Audio Processing Loop"
        P1["load_audio_for_codec"] --> P2["resample/remix"]
        P2 --> P3["codec.batch_encode"]
        P3 --> P4["transpose & tolist"]
    end
    
    subgraph "Record Management"
        R1["resolve_record_audio_paths"] --> P1
        P4 --> R2["attach_reference_audio_codes"]
    end
```

**Sources:** [finetuning/prepare_data.py:96-113](), [finetuning/prepare_data.py:116-141](), [finetuning/prepare_data.py:155-169]()

---

## 3. Dataset Implementation (`dataset.py`)

The `MossTTSNanoSFTDataset` class prepares samples for the causal LLM. It supports two main modes: plain text-to-speech pairs and reference-conditioned voice cloning.

### Record Schema
The dataset expects a JSONL format where each line contains:
*   `text`: The target transcript [finetuning/dataset.py:90-91]().
*   `audio_codes`: Pre-computed codes for the target speech [finetuning/dataset.py:92-93]().
*   `ref_audio_codes` (Optional): Codes for the reference voice prompt [finetuning/dataset.py:100-100]().

### Sequence Construction
The dataset packs the sequence into a single 2D tensor of shape `(L, n_vq + 1)`, where `L` is the sequence length. The first column contains text tokens (or special audio tokens), and the subsequent `n_vq` columns contain the audio codebook indices.

| Component | Logic |
| :--- | :--- |
| **Prompt Rows** | Constructed from user instruction and reference audio codes (if any) [finetuning/dataset.py:102-102](). |
| **Target Rows** | The target audio codes prefixed with an `audio_assistant_slot_token_id` [finetuning/dataset.py:103-106](). |
| **End Rows** | Terminated with an `audio_end_token_id` [finetuning/dataset.py:107-107](). |

### Teacher Forcing & Masking
The `collate_fn` handles batching and label generation:
*   **Input IDs**: The sequence is shifted by one for causal prediction [finetuning/dataset.py:161-161]().
*   **Loss Masking**: Loss is only calculated on the "assistant" part of the sequence (the target audio). The prompt/instruction part is masked with `-100` [finetuning/dataset.py:150-153]().
*   **Padding**: Audio tokens use `audio_pad_token_id`, while text tokens use the standard `pad_token_id` [finetuning/dataset.py:134-139]().

**Sources:** [finetuning/dataset.py:102-128](), [finetuning/dataset.py:130-164]()

---

## 4. Key Functions and Classes

### `MossTTSNanoSFTDataset`
The core `torch.utils.data.Dataset` implementation.
*   **`__getitem__`**: Calls `_build_example` to process a single record [finetuning/dataset.py:86-87]().
*   **`_build_example`**: Handles the logic of concatenating prompt, target, and end tokens while ensuring the total length does not exceed `max_length` [finetuning/dataset.py:89-128]().
*   **`collate_fn`**: Aggregates samples into batches, applies padding, and generates the `labels` tensor for `CrossEntropyLoss` [finetuning/dataset.py:130-164]().

### Helper Utilities
*   **`encode_text`**: Wraps the tokenizer to handle different tokenizer API behaviors [finetuning/dataset.py:25-29]().
*   **`normalize_audio_codes`**: Ensures audio codes are `torch.LongTensor` with shape `(T, n_vq)` [finetuning/dataset.py:32-36]().
*   **`load_audio_for_codec`**: Handles the heavy lifting of reading audio from disk and converting it to the exact format required by the tokenizer [finetuning/prepare_data.py:96-113]().

**Sources:** [finetuning/dataset.py:25-36](), [finetuning/dataset.py:89-164](), [finetuning/prepare_data.py:96-113]()

---

# Page: Training & Verification (sft.py, run_train.sh, verify.py)

# Training & Verification (sft.py, run_train.sh, verify.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- finetuning/common.py
- finetuning/configs/accelerate_ddp_8gpu.yaml
- finetuning/run_train.sh
- finetuning/sft.py
- finetuning/verify.py

</details>



This page details the supervised finetuning (SFT) and verification workflow for MOSS-TTS-Nano. It covers the core training script, the automation wrapper for multi-GPU execution, and the utility for validating trained checkpoints.

## Training Orchestration with sft.py

The `sft.py` script is the primary entry point for supervised finetuning. It utilizes the Hugging Face `accelerate` library to handle distributed training, mixed precision, and device management [finetuning/sft.py:14-16]().

### Key Training Arguments

| Argument | Description | Default |
| :--- | :--- | :--- |
| `--max-length` | Fixed full sequence length (text + audio tokens) before shifting for teacher forcing [finetuning/sft.py:63](). | 1024 |
| `--channelwise-loss-weight` | Specifies loss scaling for text vs. audio heads. Can be `text,audio` or per-head [finetuning/sft.py:83-90](). | `1,32` |
| `--mixed-precision` | Precision mode for training (no, fp16, bf16) [finetuning/sft.py:80](). | bf16 |
| `--save-every-epochs` | Frequency of checkpoint saving [finetuning/sft.py:78](). | 1 |
| `--learning-rate` | Initial learning rate for the AdamW optimizer [finetuning/sft.py:66](). | 1e-5 |

### Loss Calculation and Weighting
The model employs a multi-head architecture where text and audio tokens (from multiple RVQ levels) are predicted simultaneously. `sft.py` implements a channel-wise cross-entropy loss [finetuning/sft.py:178-195](). By default, the audio loss is weighted significantly higher (`32`) than the text loss (`1`) to ensure the model prioritizes acoustic fidelity during finetuning [finetuning/sft.py:85]().

### Training Data Flow
The script uses `MossTTSNanoSFTDataset` to load pre-computed audio codes and text [finetuning/sft.py:27](). Data is shuffled and batched through a standard `DataLoader` [finetuning/sft.py:18]().

Title: SFT Training Data Flow
```mermaid
graph TD
    "JSONL_Shards"["Prepared JSONL Shards"] --> "Dataset"["MossTTSNanoSFTDataset"]
    "Dataset" --> "DataLoader"["DataLoader (DDP Aware)"]
    "DataLoader" --> "TrainLoop"["sft.py Training Loop"]
    "TrainLoop" --> "Forward"["Model Forward Pass"]
    "Forward" --> "Loss"["Channelwise Cross-Entropy Loss"]
    "Loss" --> "Optimizer"["AdamW Optimizer"]
    "Optimizer" --> "Checkpoint"["Checkpoint (model.safetensors)"]
```
Sources: [finetuning/sft.py:17-28](), [finetuning/sft.py:178-195](), [finetuning/dataset.py:1-50]()

## Multi-GPU Execution (run_train.sh)

The `run_train.sh` script provides a one-click wrapper for the entire pipeline, from data preparation to training [finetuning/run_train.sh:1-2]().

### Environment Overrides
The script uses environment variables to configure paths and training parameters without modifying the code:
- `MODEL_PATH`: Path to the base MOSS-TTS-Nano weights [finetuning/run_train.sh:8]().
- `RAW_JSONL`: Input raw text/audio pairs [finetuning/run_train.sh:11]().
- `ACCELERATE_CONFIG_FILE`: Path to a YAML config for distributed training [finetuning/run_train.sh:17]().

### Distributed Configuration
The project includes `accelerate_ddp_8gpu.yaml`, which pre-configures a multi-GPU environment using 8 processes and `bf16` mixed precision [finetuning/configs/accelerate_ddp_8gpu.yaml:8-10]().

Title: Training Script Interaction
```mermaid
graph LR
    "User" -- "bash run_train.sh" --> "Wrapper"["run_train.sh"]
    subgraph "Execution Logic"
        "Wrapper" -- "Optional" --> "Prep"["prepare_data.py"]
        "Wrapper" -- "accelerate launch" --> "SFT"["sft.py"]
    end
    "SFT" -- "reads" --> "Config"["accelerate_ddp_8gpu.yaml"]
    "SFT" -- "saves" --> "Out"["output/moss_tts_nano_sft/"]
```
Sources: [finetuning/run_train.sh:86-118](), [finetuning/configs/accelerate_ddp_8gpu.yaml:1-14]()

## Checkpoint Format and Support Files

When `sft.py` saves a checkpoint, it does not just save the weights (`model.safetensors`). It copies essential modeling files to ensure the output directory is a standalone Hugging Face compatible model [finetuning/sft.py:42-49]().

Files copied to the output directory include:
- `configuration_moss_tts_nano.py`
- `modeling_moss_tts_nano.py`
- `gpt2_decoder.py`
- `prompting.py`
- `tokenization_moss_tts_nano.py`

Sources: [finetuning/sft.py:42-50]()

## Verification (verify.py)

`verify.py` is a lightweight utility for performing quick inference checks on trained checkpoints without starting the full web server [finetuning/verify.py:19]().

### Inference Modes
It supports the two primary synthesis modes of MOSS-TTS-Nano:
1.  **voice_clone**: Uses a reference audio file to mimic a speaker's voice [finetuning/verify.py:31-33]().
2.  **continuation**: Extends a prompt audio and its corresponding transcript [finetuning/verify.py:28-31]().

### Usage Example
The script automatically resolves the device (CUDA/CPU) and dtype (bf16/fp16/fp32) based on hardware availability [finetuning/verify.py:63-80](). It calls the `model.inference()` method directly to generate a `.wav` file [finetuning/verify.py:100-115]().

Title: Verification Logic Space
```mermaid
graph TD
    "verify.py"["verify.py (main)"] --> "Parser"["parse_args"]
    "Parser" --> "Mode"{"--mode?"}
    "Mode" -- "voice_clone" --> "Ref"["--reference-audio-path"]
    "Mode" -- "continuation" --> "Prompt"["--prompt-audio-path + --prompt-text"]
    "Ref" --> "Inf"["model.inference()"]
    "Prompt" --> "Inf"
    "Inf" --> "Audio"["finetune_verify.wav"]
```
Sources: [finetuning/verify.py:18-46](), [finetuning/verify.py:83-120]()

---

# Page: Demo Assets & Sample Data

# Demo Assets & Sample Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/audio/jp_2.wav
- assets/demo.jsonl
- assets/images/moss_tts_family.jpeg
- assets/videos/demo_video.mp4

</details>



The `assets/` directory contains the essential data files required for the MOSS-TTS-Nano demonstration environment and web UI. This includes a structured manifest of sample texts, a library of high-quality reference audio files across multiple languages, and visual media for documentation. These assets are primarily consumed by the Gradio-based web interface to provide users with one-click synthesis examples and reference voices for zero-shot cloning.

## Directory Structure

The assets are organized by media type and locale:

*   `assets/demo.jsonl`: The primary configuration file mapping display names to audio files and text prompts [assets/demo.jsonl:1-11]().
*   `assets/audio/`: A collection of WAV files used as reference speakers [assets/audio/jp_2.wav:1]().
    *   `zh_*.wav`: Mandarin Chinese samples (e.g., standard, news, emotional, dialects) [assets/demo.jsonl:1-6]().
    *   `en_*.wav`: English samples (e.g., news, literary, persona-based) [assets/demo.jsonl:7-11]().
    *   `jp_*.wav`: Japanese samples [assets/audio/jp_2.wav:1]().
*   `assets/images/`: Visual assets such as `moss_tts_family.jpeg` [assets/images/moss_tts_family.jpeg:1]().
*   `assets/videos/`: Demonstration media such as `demo_video.mp4` [assets/videos/demo_video.mp4:1]().

## System Interaction Diagram

The following diagram illustrates how the `app.py` server utilizes these assets to populate the frontend and initialize synthesis requests.

**Asset Consumption Flow**
```mermaid
graph TD
    subgraph "Storage_assets_dir"
        ["demo.jsonl"]
        ["audio_wav_files"]
    end

    subgraph "Server_Logic"
        ["app_py_Gradio_Interface"]
        ["synthesize_logic"]
    end

    subgraph "Client_Web_UI"
        ["Dropdown_Selection"]
        ["Audio_Player"]
    end

    ["demo.jsonl"] -->| "Parses_JSONL_Lines" | ["app_py_Gradio_Interface"]
    ["app_py_Gradio_Interface"] -->| "Populates_Examples" | ["Dropdown_Selection"]
    ["Dropdown_Selection"] -->| "User_Selects_Preset" | ["synthesize_logic"]
    ["audio_wav_files"] -->| "Reference_Prompt_Speech" | ["synthesize_logic"]
    ["synthesize_logic"] -->| "Generated_Waveform" | ["Audio_Player"]
```
Sources: [assets/demo.jsonl:1-11](), [assets/audio/jp_2.wav:1]()

## Demo Manifest (demo.jsonl)

The `demo.jsonl` file serves as the registry for the "Demo Examples" section in the web UI. Each line is a JSON object containing:
*   `name`: The display label shown in the UI dropdown, typically including emoji flags (e.g., "🇨🇳 深夜温柔晚安") [assets/demo.jsonl:2]().
*   `role`: The relative path to the reference audio file in `assets/audio/` [assets/demo.jsonl:1]().
*   `text`: The default text prompt associated with that voice, ranging from short greetings to long literary passages [assets/demo.jsonl:1-6]().

For details on the schema and content categories, see [Demo Manifest (demo.jsonl)](#8.1).

Sources: [assets/demo.jsonl:1-11]()

## Audio Sample Library

The `assets/audio/` directory contains the source material for the system's voice cloning capabilities. These files are typically RIFF/WAV containers [assets/audio/jp_2.wav:1](). The library includes diverse speaking styles, such as:
*   **Narrative/News**: Clear, professional delivery (e.g., `en_4.wav` for English News, `zh_10.wav` for Cultural Logic) [assets/demo.jsonl:5,9]().
*   **Emotional/Gentle**: Softer tones for storytelling (e.g., `zh_6.wav` "Late Night Goodnight", `en_3.wav` "A Gentle Reminder") [assets/demo.jsonl:2,10]().
*   **Persona/Dialect**: Specific character voices or regional accents like "Taiwanese accent" (`zh_4.wav`) or "Beijing Hutong chat" (`zh_3.wav`) [assets/demo.jsonl:3,4]().
*   **Celebrity/Style**: Persona-based clones like "Taylor Swift" (`en_7.wav`) or "Yang Mi" (`zh_11.wav`) [assets/demo.jsonl:6,11]().

For details on formats and naming conventions, see [Audio Sample Library](#8.2).

Sources: [assets/demo.jsonl:1-11](), [assets/audio/jp_2.wav:1]()

## Media & Visuals

The codebase includes high-level documentation assets to assist with onboarding and public demonstrations.

| Asset | Path | Description |
| :--- | :--- | :--- |
| **Family Diagram** | `assets/images/moss_tts_family.jpeg` | Visual representation of the MOSS-TTS model family [assets/images/moss_tts_family.jpeg:1](). |
| **Demo Video** | `assets/videos/demo_video.mp4` | A recorded walkthrough of the TTS capabilities and UI features [assets/videos/demo_video.mp4:1](). |

Sources: [assets/images/moss_tts_family.jpeg:1](), [assets/videos/demo_video.mp4:1]()

## Asset Integration in Code

The assets are integrated into the runtime primarily through the web server initialization. The system uses these paths to resolve the `prompt_speech` parameter during a synthesis request.

**Code Entity Relationship**
```mermaid
graph LR
    subgraph "Code_Entities"
        ["app_py"]
        ["NanoTTSService"]
        ["VoicePreset_Dataclass"]
    end

    subgraph "Asset_Entities"
        ["demo_jsonl"]
        ["audio_wav_library"]
    end

    ["demo_jsonl"] -->| "Loaded_into_UI_Examples" | ["app_py"]
    ["app_py"] -->| "Instantiates" | ["VoicePreset_Dataclass"]
    ["audio_wav_library"] -->| "Passed_as_prompt_speech" | ["NanoTTSService"]
    ["NanoTTSService"] -->| "Audio_Tokenizer_Encoding" | ["audio_wav_library"]
```
Sources: [assets/demo.jsonl:1-11](), [assets/audio/jp_2.wav:1]()

---

# Page: Demo Manifest (demo.jsonl)

# 8.1 Demo Manifest (demo.jsonl)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/audio/jp_2.wav
- assets/demo.jsonl

</details>



The `demo.jsonl` manifest serves as the central registry for pre-configured synthesis examples used by the MOSS-TTS-Nano web interface. It defines the relationship between human-readable names, reference audio prompts, and the target text for the "Voice Clone" and "Continuation" inference modes.

## Purpose and Scope

The primary purpose of the demo manifest is to populate the "Presets" or "Demo" selection menu in the Web UI. By providing a structured JSONL (JSON Lines) file, the system can quickly load a variety of content categories—ranging from news and literary readings to emotional and persona-driven speech—without requiring manual input for every field.

The manifest coordinates three primary data points:
1.  **Metadata**: Display names for the UI.
2.  **Reference Audio**: Paths to `.wav` files used as speaker prompts.
3.  **Target Content**: Sample text optimized for the specific voice or style.

## Schema Definition

The `demo.jsonl` file follows a strict JSON Lines format where each line is a self-contained JSON object.

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | String | The label displayed in the Web UI dropdown. Often includes emojis for locale identification. |
| `role` | String | File path to the reference audio sample, typically located in `assets/audio/`. |
| `text` | String | The text to be synthesized when this demo is selected. |

**Example Entry:**
```json
{"name": "🇨🇳 欢迎关注模思智能", "role": "assets/audio/zh_1.wav", "text": "欢迎关注模思智能、上海创智学院与复旦大学自然语言处理实验室。"}
```
*Source: [assets/demo.jsonl:1-1]()*

## Content Categories and Locales

The manifest includes a diverse set of samples designed to showcase the model's zero-shot cloning and multi-lingual capabilities.

### 1. Locale-based Naming Convention
The `role` field points to files in `assets/audio/` that follow a language-prefixed naming convention:
*   `zh_*`: Chinese (Mandarin, regional accents like Beijing or Taiwan). [assets/demo.jsonl:1-6]()
*   `en_*`: English (Standard American, British, etc.). [assets/demo.jsonl:7-11]()
*   `jp_*`: Japanese. [assets/demo.jsonl:12-12]()

### 2. Content Types
The manifest is curated to test different prosodic requirements:
*   **News/Formal**: High clarity, neutral tone (e.g., "English News"). [assets/demo.jsonl:9-9]()
*   **Literary/Philosophical**: Longer passages requiring consistent rhythm (e.g., "The Bitter Lesson" or "中国人的时间观念"). [assets/demo.jsonl:5-5](), [assets/demo.jsonl:8-8]()
*   **Emotional/Gentle**: Soft delivery for relaxation (e.g., "深夜温柔晚安"). [assets/demo.jsonl:2-2]()
*   **Persona/Celebrity**: Mimicking specific speech patterns (e.g., "杨幂 - 与自己同行", "Taylor Swift"). [assets/demo.jsonl:6-6](), [assets/demo.jsonl:11-11]()
*   **Dialects**: Showcasing regional variations (e.g., "京味胡同闲聊", "台湾腔"). [assets/demo.jsonl:3-4]()

## Implementation and Data Flow

The `demo.jsonl` file is consumed by the FastAPI application (`app.py`) to serve the frontend and initialize synthesis requests.

### System Entity Mapping: Manifest to UI
This diagram illustrates how the JSONL entries are transformed into interactive elements in the `app.py` server and the browser.

**Manifest Integration Diagram**
```mermaid
graph TD
    subgraph "Storage Space (Disk)"
        JSONL["assets/demo.jsonl"]
        WAV["assets/audio/*.wav"]
    end

    subgraph "Code Entity Space (app.py)"
        Load["json.loads() Loop"]
        Route["FastAPI StaticFiles Mount"]
    end

    subgraph "Web UI Space (Browser)"
        Dropdown["HTML Select Element"]
        AudioRef["HTML5 Audio Player (Reference)"]
        TextInput["Textarea (Target Text)"]
    end

    JSONL --> Load
    Load --> Dropdown
    WAV --> Route
    Dropdown -- "onChange Event" --> AudioRef
    Dropdown -- "onChange Event" --> TextInput
```
*Sources: [assets/demo.jsonl:1-12]()*

### Synthesis Workflow using Manifest Data
When a user selects an item from the manifest, the data flows into the `NanoTTSService.synthesize` method or the streaming equivalent.

**Data Flow Diagram**
```mermaid
sequenceDiagram
    participant UI as Web Interface
    participant API as app.py (FastAPI)
    participant SVC as NanoTTSService
    
    UI->>API: POST /api/generate (name, role, text)
    API->>SVC: synthesize(prompt_speech_path=role, text=text)
    Note over SVC: Loads WAV from assets/audio/ via soundfile
    SVC->>SVC: Audio Tokenizer (Cat/RVQ Encoder)
    SVC->>SVC: LLM Prefix Prefill
    SVC->>SVC: Autoregressive Inference
    SVC-->>API: Waveform (Numpy Array)
    API-->>UI: Audio/MPEG Binary Stream
```
*Sources: [assets/demo.jsonl:1-1]()*

## Technical Details

### Audio File Requirements
The files referenced in the `role` field (e.g., `assets/audio/jp_2.wav`) must be compatible with the system's audio processing pipeline.
*   **Format**: RIFF/WAVE container. [assets/audio/jp_2.wav:1-1]()
*   **Sample Rate**: The model typically expects 48kHz for high-fidelity output, though the tokenizer handles resampling.
*   **Usage**: These files are loaded within the `NanoTTSService` to generate the prompt tokens required for the LLM's prefix, enabling zero-shot speaker mimicry.

### Text Handling
The `text` field in the manifest can contain complex formatting:
*   **Newlines**: Represented as `\n` to indicate natural pauses or paragraph breaks, which the `text_normalization_pipeline.py` uses to segment the request. [assets/demo.jsonl:2-2]()
*   **Multi-lingual tokens**: Mixed CJK and Latin characters, which are subsequently processed by `resolve_text_normalization_language()` to determine the appropriate `WeTextProcessing` frontend. [assets/demo.jsonl:1-1]()
*   **Punctuation**: Manifest samples use specific punctuation (e.g., `——`, `...`, `。`) to guide the model's prosody and terminal inflection. [assets/demo.jsonl:6-6]()

Sources: [assets/demo.jsonl:1-12](), [assets/audio/jp_2.wav:1-1]()

---

# Page: Audio Sample Library

# Audio Sample Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/audio/en_2.wav
- assets/audio/en_7.wav
- assets/audio/en_8.wav
- assets/audio/jp_2.wav
- assets/audio/zh_1.wav
- assets/audio/zh_10.wav
- assets/audio/zh_11.wav
- assets/demo.jsonl

</details>



The `assets/audio/` directory serves as the repository for high-quality audio reference prompts used by the MOSS-TTS-Nano inference engine. These samples are critical for the **Voice Clone** mode, where they provide the acoustic features (timbre, prosody, and recording environment) that the model mimics to synthesize new speech.

## 1. Supported Languages and Dialects

The library contains a curated set of samples covering three primary languages, categorized by filename prefixes. These samples showcase the model's ability to handle various linguistic nuances and regional accents:

| Prefix | Language | Dialect / Style Notes |
| :--- | :--- | :--- |
| `zh_` | Chinese (Mandarin) | Includes standard news broadcast [assets/demo.jsonl:5](), emotional storytelling [assets/demo.jsonl:2](), and specific dialects like "Taiwanese accent" [assets/demo.jsonl:3]() and "Beijing Hutong" style [assets/demo.jsonl:4](). |
| `en_` | English | Includes General American news [assets/demo.jsonl:9](), philosophical narration ("The Bitter Lesson") [assets/demo.jsonl:8](), and celebrity-style personas [assets/demo.jsonl:11](). |
| `jp_` | Japanese | Includes standard Japanese (Hyōjungo) with varied emotional ranges [assets/demo.jsonl:12](). |

These samples are indexed by the `assets/demo.jsonl` manifest, which maps specific audio files to descriptive roles and text content for the web UI [assets/demo.jsonl:1-11]().

## 2. File Naming Convention

Files follow a strict naming scheme to ensure compatibility with the `NanoTTSService` and the frontend asset loader:

`{language_code}_{index}.wav`

- **language_code**: `zh`, `en`, or `jp`.
- **index**: A numeric identifier (e.g., `en_8.wav`, `zh_11.wav`).

## 3. Audio Format Details

The samples are provided in standardized formats to ensure consistent tokenization by the Audio Tokenizer (Cat/RVQ). While the extension is typically `.wav`, the underlying containers vary based on the source material's compression requirements.

### Container and Encoding
- **RIFF/WAVE**: Standard uncompressed PCM is used for many samples (e.g., `jp_2.wav`, `en_2.wav`) [assets/audio/jp_2.wav:1](), [assets/audio/en_2.wav:1-2]().
- **FLAC**: High-fidelity samples like `zh_1.wav` use the Free Lossless Audio Codec (FLAC) to preserve the full frequency spectrum for better cloning results [assets/audio/zh_1.wav:1-2]().
- **Bit Depth**: 16-bit PCM.
- **Sampling Rate**: Predominantly 48 kHz (the native output rate of the MOSS-TTS pipeline) or 44.1 kHz.

### Metadata and Headers
The files contain standard encoding metadata from common tools:
- **LAME**: Several files (e.g., `en_7.wav`, `en_8.wav`) include LAME 3.101 encoding tags within the header, indicating they may be MP3-encoded streams wrapped in a WAV container or transcoded assets [assets/audio/en_7.wav:1](), [assets/audio/en_8.wav:1]().
- **Lavf/Lavc**: Many Chinese samples (e.g., `zh_10.wav`, `zh_11.wav`) utilize Libavformat (Lavf) and Libavcodec (Lavc) headers, identifying them as outputs from FFmpeg-based processing pipelines [assets/audio/zh_10.wav:1](), [assets/audio/zh_11.wav:1]().

## 4. Technical Implementation: Voice Clone Workflow

The audio samples in this library act as the `prompt_speech` input for the `synthesize` function. The system extracts acoustic tokens from these files to condition the LLM.

### Data Flow: Sample to Synthesis
The following diagram illustrates how an asset from `assets/audio/` is processed into a voice clone.

**Voice Cloning Data Flow**
```mermaid
graph TD
    A["assets/audio/*.wav"] -->|Load File| B["soundfile.read()"]
    B --> C["waveform_to_numpy()"]
    C --> D["NanoTTSService.synthesize()"]
    D --> E["Audio Tokenizer (Cat/RVQ)"]
    E -->|Extract Prompt Tokens| F["LLM Context"]
    G["Input Text"] -->|Normalization| H["Text Tokens"]
    H --> F
    F -->|Autoregressive Gen| I["Output Audio Tokens"]
    I -->|Decode| J["48kHz Waveform"]
```
*Sources: [assets/audio/en_7.wav:1-5](), [assets/audio/zh_11.wav:1-5]()*

### Implementation Details in Code

The runtime environment interacts with these library assets through the following logic:

1.  **Loading**: Reference audio is loaded from the `assets/audio/` path specified in the `role` field of the manifest [assets/demo.jsonl:1-11]().
2.  **Prompting**: In `voice_clone` mode, the `prompt_speech` (the waveform derived from a file in `assets/audio/`) is passed to the model. The model uses the first few seconds of this audio to "prime" the autoregressive generation.
3.  **Continuation**: For `continuation` mode, the library samples provide the initial audio segment that the model extends, ensuring the generated speech matches the tone and rhythm of the prompt [assets/demo.jsonl:1-5]().

**Entity Mapping: Audio Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Sample["Audio Sample File"]
        Clone["Voice Mimicry"]
        Persona["Speaker Persona"]
    end

    subgraph "Code Entity Space"
        Sample --- SF["assets/audio/*.wav"]
        Clone --- DJ["demo.jsonl (manifest)"]
        Persona --- Role["'role' field in demo.jsonl"]
    end
```
*Sources: [assets/demo.jsonl:1-11](), [assets/audio/en_7.wav:1-10]()*

## 5. Usage in Web UI
The web application dynamically loads these samples to populate the "Character" or "Voice" selection menu. When a user selects a character (e.g., "🇨🇳 深夜温柔晚安"), the server retrieves `assets/audio/zh_6.wav` [assets/demo.jsonl:2](). This file is then sent to the inference engine as the reference prompt for all subsequent synthesis requests from that user session.

*Sources: [assets/demo.jsonl:1-11](), [assets/audio/en_8.wav:1-5](), [assets/audio/zh_10.wav:1-5]()*

---

# Page: Package Structure & Configuration

# Package Structure & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- moss_tts_nano/__init__.py
- moss_tts_nano/defaults.py
- pyproject.toml

</details>



This section describes the physical layout and build configuration of the **MOSS-TTS-Nano** repository. The project is structured as an installable Python package that integrates several standalone modules into a unified command-line interface and API service.

The codebase follows a hybrid structure where the core CLI logic resides within the `moss_tts_nano/` package, while major functional components (the runtime, text normalization, and web server) are maintained as top-level modules for ease of access and development.

### System Packaging Overview

The following diagram illustrates how the "Natural Language" concepts of the TTS system map to specific "Code Entities" defined in the package configuration.

**Diagram: Mapping System Concepts to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CLI Entrypoint"]
        B["Build System"]
        C["Package Metadata"]
        D["Module Discovery"]
    end

    subgraph "Code Entity Space"
        A --> E["moss-tts-nano (console_script)"]
        B --> F["setuptools.build_meta"]
        C --> G["pyproject.toml"]
        D --> H["py-modules list"]
    end

    E --> I["moss_tts_nano.cli:main"]
    G --> J["project.dependencies"]
    H --> K["moss_tts_nano_runtime.py"]
    H --> L["text_normalization_pipeline.py"]
```
Sources: [pyproject.toml:1-41](), [pyproject.toml:31-32]()

---

### pyproject.toml & Dependencies

The project uses `pyproject.toml` as the primary configuration file for building and distributing the package. It specifies `setuptools` as the build backend and defines the metadata required for the `moss-tts-nano` package.

Key aspects of the configuration include:
*   **Pinned Dependencies**: To ensure reproducible inference results, core libraries like `torch`, `torchaudio`, and `transformers` are pinned to specific versions (e.g., Torch 2.7.0). [pyproject.toml:19-21]()
*   **Console Scripts**: The configuration registers a `moss-tts-nano` command, which points to the `main` function in the CLI module. [pyproject.toml:31-32]()
*   **Module Declarations**: Since several critical logic files (like `app.py` and `infer.py`) reside at the root, they are explicitly declared in the `py-modules` section to ensure they are included in the distribution. [pyproject.toml:36-46]()

For details, see [pyproject.toml & Dependencies](#9.1).

Sources: [pyproject.toml:1-46]()

---

### moss_tts_nano Package Internals

The `moss_tts_nano/` directory functions as the package namespace. It contains the essential boilerplate and configuration constants used throughout the application.

**Diagram: Internal Package Structure & Flow**
```mermaid
graph LR
    subgraph "moss_tts_nano Package"
        INIT["__init__.py"]
        CLI["cli.py"]
        DEFAULTS["defaults.py"]
    end

    SHELL["Terminal Command: moss-tts-nano"] --> CLI
    CLI --> DEFAULTS
    CLI --> RUNTIME["moss_tts_nano_runtime.py"]
```
Sources: [pyproject.toml:31-32](), [moss_tts_nano/defaults.py:1-12]()

The package internals manage three primary responsibilities:
1.  **Version Control**: Tracking the current release version of the library (e.g., `0.1.0`). [moss_tts_nano/__init__.py:3-3]()
2.  **Execution Logic**: Providing the logic for the `moss-tts-nano` command via the `cli.py` module. [pyproject.toml:32-32]()
3.  **Path Resolution**: Defining `defaults.py`, which calculates the `REPO_ROOT` and sets default paths for model checkpoints and audio tokenizer weights. [moss_tts_nano/defaults.py:6-11]()

For details, see [moss_tts_nano Package Internals](#9.2).

Sources: [moss_tts_nano/__init__.py:1-4](), [moss_tts_nano/defaults.py:1-12]()

---

### Default Path Constants

The system relies on a set of standardized paths to locate assets and save outputs. These are centralized in the `defaults.py` module to prevent hardcoding across the runtime and CLI.

| Constant | Value / Path | Purpose |
| :--- | :--- | :--- |
| `DEFAULT_CHECKPOINT_PATH` | `"OpenMOSS-Team/MOSS-TTS-Nano"` | HuggingFace repo ID for the LLM weights. |
| `DEFAULT_AUDIO_TOKENIZER_PATH` | `"OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano"` | HuggingFace repo ID for the RVQ tokenizer. |
| `DEFAULT_OUTPUT_DIR` | `REPO_ROOT / "generated_audio"` | Default directory for saved WAV files. |
| `DEFAULT_PROMPT_AUDIO_DIR` | `REPO_ROOT / "assets" / "audio"` | Location of reference audio for voice cloning. |

Sources: [moss_tts_nano/defaults.py:8-11]()

---

# Page: pyproject.toml & Dependencies

# pyproject.toml & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- pyproject.toml
- requirements.txt

</details>



This page documents the build system configuration and dependency management for the MOSS-TTS-Nano project. The project utilizes a modern Python packaging structure defined in `pyproject.toml`, specifying strict version constraints for core deep learning libraries to ensure runtime stability and reproducible inference results across both PyTorch and ONNX backends.

## Build System & Metadata

MOSS-TTS-Nano uses `setuptools` as its primary build backend [pyproject.toml:1-3](). The project metadata defines the package name as `moss-tts-nano` [pyproject.toml:6]() and targets Python versions `3.10` or higher [pyproject.toml:10]().

The project structure is hybrid: it includes the core `moss_tts_nano` package while also exposing several top-level modules required for the application, inference logic, and ONNX runtime [pyproject.toml:34-46]().

### Project Structure Mapping
The following diagram illustrates how the `pyproject.toml` configuration maps the physical file structure to the installable Python environment.

**Diagram: Build System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Build System (pyproject.toml)"
        A["[tool.setuptools]"] --> B["packages: ['moss_tts_nano']"]
        A --> C["py-modules: ['app', 'app_onnx', 'infer', 'infer_onnx', 'moss_tts_nano_runtime', 'onnx_tts_runtime', 'ort_cpu_runtime', 'text_normalization_pipeline', 'tts_robust_normalizer_single_script']"]
        D["[project.scripts]"] --> E["'moss-tts-nano' = 'moss_tts_nano.cli:main'"]
    end

    subgraph "Code Entity Space"
        B --> F["moss_tts_nano/__init__.py"]
        B --> G["moss_tts_nano/cli.py"]
        C --> H["app.py / app_onnx.py"]
        C --> I["infer.py / infer_onnx.py"]
        C --> J["moss_tts_nano_runtime.py"]
        C --> K["onnx_tts_runtime.py / ort_cpu_runtime.py"]
        C --> L["text_normalization_pipeline.py"]
        E --> M["moss_tts_nano.cli:main()"]
    end
```
Sources: [pyproject.toml:31-46]()

## Core Dependencies

The project maintains strict version pinning for its most critical deep learning and runtime dependencies to prevent regressions in model loading, tensor operations, and cross-platform compatibility [pyproject.toml:14-24]().

| Dependency | Version | Role |
| :--- | :--- | :--- |
| `torch` | `2.7.0` | Core tensor operations and neural network backend [pyproject.toml:19](). |
| `torchaudio` | `2.7.0` | Audio I/O and waveform processing [pyproject.toml:20](). |
| `transformers` | `4.57.1` | LLM architecture management and tokenizer loading [pyproject.toml:21](). |
| `onnxruntime` | `>=1.20.0` | Backend for optimized CPU/Edge inference [pyproject.toml:23](). |
| `numpy` | `>=1.24` | Numerical processing for audio buffers and feature arrays [pyproject.toml:15](). |
| `sentencepiece`| `>=0.1.99`| Subword tokenization for text inputs [pyproject.toml:18](). |

Sources: [pyproject.toml:14-24](), [requirements.txt:1-12]()

## Web & API Dependencies

For the server-side implementation and streaming API, the following packages are required:

*   **`fastapi` (>=0.110.0):** Used to build the REST API and handle asynchronous streaming responses [pyproject.toml:16]().
*   **`uvicorn` (>=0.29.0):** The ASGI server implementation for running the FastAPI application [pyproject.toml:22]().
*   **`python-multipart` (>=0.0.9):** Required for handling file uploads (e.g., prompt audio files) in API requests [pyproject.toml:17]().

Sources: [pyproject.toml:16-22]()

## Optional & Extended Dependencies

While `pyproject.toml` defines the minimum set for a standard installation, the `requirements.txt` file includes additional libraries necessary for the full text-to-speech pipeline and file handling:

*   **`WeTextProcessing` (>=1.0.4.1):** Utilized by the `text_normalization_pipeline.py` for advanced text normalization, specifically for handling CJK (Chinese, Japanese, Korean) characters and number conversions [requirements.txt:10]().
*   **`soundfile`:** Used for reading and writing various audio formats to disk [requirements.txt:11]().

Sources: [requirements.txt:10-11]()

## Console Entry Points

The package provides a unified command-line interface (CLI) defined in the `[project.scripts]` section.

*   **Command:** `moss-tts-nano`
*   **Entry Point:** `moss_tts_nano.cli:main` [pyproject.toml:32]()

This mapping allows users to execute the TTS system directly from the terminal after installation. The CLI acts as a dispatcher for both direct inference and starting the web server.

**Diagram: CLI Invocation Flow**
```mermaid
flowchart LR
    subgraph "Terminal"
        CMD["'moss-tts-nano' command"]
    end

    subgraph "Package Internals"
        EP["moss_tts_nano.cli:main"]
        SUB1["'generate' subcommand"]
        SUB2["'serve' subcommand"]
    end

    subgraph "Code Entities"
        INF["infer.py (PyTorch)"]
        INF_O["infer_onnx.py (ONNX)"]
        APP["app.py (FastAPI)"]
        APP_O["app_onnx.py (ONNX FastAPI)"]
    end

    CMD --> EP
    EP --> SUB1
    EP --> SUB2
    SUB1 --> INF
    SUB1 --> INF_O
    SUB2 --> APP
    SUB2 --> APP_O
```
Sources: [pyproject.toml:31-32](), [pyproject.toml:36-46]()

---

# Page: moss_tts_nano Package Internals

# moss_tts_nano Package Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- moss_tts_nano/__init__.py
- moss_tts_nano/__main__.py
- moss_tts_nano/cli.py
- moss_tts_nano/defaults.py

</details>



This page provides a technical deep dive into the `moss_tts_nano/` directory, which serves as the core Python package for the MOSS-TTS-Nano system. It covers the package initialization, the entry point for execution, the command-line interface (CLI) logic, and the centralized configuration constants.

## Package Structure Overview

The `moss_tts_nano/` directory is structured as a standard Python package that facilitates both programmatic use and command-line execution. It encapsulates the logic required to bridge the high-level user interface with the underlying inference and server modules.

| File | Purpose |
| :--- | :--- |
| `__init__.py` | Defines the package version and public exports. |
| `__main__.py` | Enables execution via `python -m moss_tts_nano`. |
| `cli.py` | Implements the `argparse` subcommands for generation and serving. |
| `defaults.py` | Stores global path constants and default model identifiers. |

**Sources:**
- `[moss_tts_nano/__init__.py:1-3]()`
- `[moss_tts_nano/__main__.py:1-8]()`
- `[moss_tts_nano/cli.py:13-135]()`
- `[moss_tts_nano/defaults.py:1-12]()`

---

## Constants and Configuration (`defaults.py`)

The `defaults.py` file centralizes path resolution and model identifiers. It uses the `pathlib` library to establish a `REPO_ROOT` based on the file's location in the filesystem [moss_tts_nano/defaults.py:6-6]().

### Key Constants
- **`DEFAULT_CHECKPOINT_PATH`**: Points to the default Hugging Face repository `OpenMOSS-Team/MOSS-TTS-Nano` [moss_tts_nano/defaults.py:10-10]().
- **`DEFAULT_AUDIO_TOKENIZER_PATH`**: Points to `OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano` [moss_tts_nano/defaults.py:11-11]().
- **`DEFAULT_OUTPUT_DIR`**: Resolved to a `generated_audio` folder within the repository root [moss_tts_nano/defaults.py:9-9]().
- **`DEFAULT_PROMPT_AUDIO_DIR`**: Points to the `assets/audio` directory for reference samples [moss_tts_nano/defaults.py:8-8]().

**Sources:**
- `[moss_tts_nano/defaults.py:6-11]()`

---

## Command Line Interface (`cli.py`)

The `cli.py` file defines the `moss-tts-nano` command structure using `argparse`. It supports two primary subcommands: `generate` and `serve`.

### Parser Construction
The `_build_parser()` function initializes the `ArgumentParser` and defines the sub-parsers [moss_tts_nano/cli.py:13-18]().

1.  **`generate`**: Used for offline synthesis. It supports both `pytorch` and `onnx` backends [moss_tts_nano/cli.py:25-29](). It maps arguments to the parameters required by `infer.py`, including text input, inference modes (`voice_clone` or `continuation`), and sampling parameters like `text-temperature` and `audio-repetition-penalty` [moss_tts_nano/cli.py:54-123]().
2.  **`serve`**: Used to launch the FastAPI web interface. It configures server-specific parameters such as `host`, `port`, and `attn-implementation` [moss_tts_nano/cli.py:137-216]().

### Data Flow: CLI to Core Modules

The CLI acts as a wrapper that translates user-provided flags into argument lists for the main entry points of the system.

**CLI Execution Flow**
```mermaid
graph TD
    subgraph "CLI Entry Space"
        main["moss_tts_nano.cli.main()"]
        parser["_build_parser()"]
    end

    subgraph "Command Dispatch"
        gen_handler["_run_generate()"]
        serve_handler["_run_serve()"]
    end

    subgraph "Code Entity Space"
        infer_main["infer.main(infer_argv)"]
        infer_onnx_main["infer_onnx.main(infer_argv)"]
        app_main["app.main(app_argv)"]
        app_onnx_main["app_onnx.main(app_argv)"]
    end

    main --> parser
    parser -- "subcommand: generate" --> gen_handler
    parser -- "subcommand: serve" --> serve_handler
    
    gen_handler -- "backend == pytorch" --> infer_main
    gen_handler -- "backend == onnx" --> infer_onnx_main
    
    serve_handler -- "backend == pytorch" --> app_main
    serve_handler -- "backend == onnx" --> app_onnx_main
```

**Sources:**
- `[moss_tts_nano/cli.py:13-135]()`
- `[moss_tts_nano/cli.py:137-216]()`
- `[moss_tts_nano/cli.py:219-278]()`
- `[moss_tts_nano/cli.py:281-331]()`

---

## Execution Entry Points

The package provides two ways to invoke the system programmatically or via the shell.

### Package Entry Point (`__main__.py`)
The `__main__.py` file allows the package to be executed as a module using `python -m moss_tts_nano`. It imports the `main` function from `cli.py` and passes the system exit code back to the shell [moss_tts_nano/__main__.py:3-7]().

### Versioning (`__init__.py`)
The `__init__.py` file defines the package version (currently `0.1.0`) and exports it via the `__all__` list [moss_tts_nano/__init__.py:1-3]().

**Module Invocation and Initialization**
```mermaid
graph LR
    subgraph "Shell / Environment"
        cmd["python -m moss_tts_nano generate ..."]
    end

    subgraph "Package Internal Space"
        init["__init__.py: __version__"]
        mmain["__main__.py: if __name__ == '__main__'"]
        cli["cli.py: main()"]
    end

    cmd --> mmain
    mmain --> cli
    cli -.-> init
```

**Sources:**
- `[moss_tts_nano/__init__.py:1-3]()`
- `[moss_tts_nano/__main__.py:1-8]()`
- `[moss_tts_nano/cli.py:13-18]()`

---

## Implementation Details of Subcommands

### Generate Command Logic
The `_run_generate` function constructs a list of strings (`infer_argv`) that mimics standard `sys.argv`. It determines which backend module to import (`infer` for PyTorch or `infer_onnx` for ONNX) [moss_tts_nano/cli.py:220-226](). It handles conditional arguments such as `--text` versus `--text-file` [moss_tts_nano/cli.py:245-248]() and backend-specific flags like `--onnx-model-dir` [moss_tts_nano/cli.py:237-238](). Finally, it calls the `main(infer_argv)` function of the selected module [moss_tts_nano/cli.py:278-278]().

### Serve Command Logic
Similar to the generate command, `_run_serve` selects between `app` and `app_onnx` based on the `--backend` choice [moss_tts_nano/cli.py:282-288](). It forwards configuration such as `--checkpoint`, `--host`, and `--port` to the respective `app.main()` or `app_onnx.main()` function [moss_tts_nano/cli.py:331-331](). This allows the FastAPI server to be configured entirely through the `moss-tts-nano` CLI.

**Sources:**
- `[moss_tts_nano/cli.py:219-278]()`
- `[moss_tts_nano/cli.py:281-331]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- app.py
- infer.py
- moss_tts_nano/cli.py
- moss_tts_nano_runtime.py
- onnx/export_hf_to_tts_onnx.py
- onnx/export_moss_tts_browser_onnx.py
- ort_cpu_runtime.py
- text_normalization_pipeline.py
- tts_robust_normalizer_single_script.py

</details>



This page defines the core technical terms, domain-specific concepts, and architectural components of the MOSS-TTS-Nano codebase. It serves as a reference for onboarding engineers to understand how the 0.1B parameter model and its surrounding infrastructure are implemented.

## 1. Domain Concepts & Terminology

### 1.1. Audio Tokenizer (Cat Architecture)
MOSS-TTS-Nano uses a specialized audio tokenizer that converts continuous waveforms into discrete tokens. The "Cat" architecture refers to the underlying model structure used in `MOSS-Audio-Tokenizer-Nano` [moss_tts_nano_runtime.py:24-24](). It utilizes Residual Vector Quantization (RVQ) to compress audio into multiple layers of codebooks.

### 1.2. Residual Vector Quantization (RVQ)
A quantization technique where audio is represented by multiple layers of tokens. Each successive layer quantizes the residual error of the previous layers.
*   **Code Reference:** The `nq` (number of quantizers) parameter in the CLI and inference scripts controls how many RVQ layers are used for encoding and decoding [infer.py:92-96]().
*   **Implementation:** The tokenizer is loaded via `AutoModel.from_pretrained` and is expected to support a `forward` or `encode`/`decode` interface compatible with the MOSS architecture [moss_tts_nano_runtime.py:246-261]().

### 1.3. Inference Modes
The system supports two distinct modes for generating speech:
*   **Voice Clone:** Zero-shot speaker mimicry. It takes a reference audio (prompt speech) and a target text. The model extracts the speaker characteristics from the prompt to synthesize the target text in that voice [infer.py:67-71]().
*   **Continuation:** Extending an existing audio-text pair. It takes a reference audio and its corresponding transcript, then "continues" the speech based on new text [infer.py:70-71]().

### 1.4. Text Normalization (TN)
The process of cleaning and converting raw text into a format suitable for TTS. MOSS-TTS-Nano uses a two-stage pipeline:
1.  **Robust Normalizer:** A non-semantic cleaner that handles Markdown, URLs, and punctuation [tts_robust_normalizer_single_script.py:9-28]().
2.  **WeTextProcessing:** A semantic normalizer that handles language-specific rules (e.g., numbers, dates) [text_normalization_pipeline.py:115-127]().

---

## 2. Code Entity Glossary

### 2.1. Core Runtime Entities

| Entity | File Path | Description |
| :--- | :--- | :--- |
| `NanoTTSService` | [moss_tts_nano_runtime.py:130-130]() | The primary high-level API for loading models and performing synthesis. |
| `VoicePreset` | [moss_tts_nano_runtime.py:49-53]() | Dataclass representing a pre-defined voice (name, audio path, description). |
| `waveform_to_numpy` | [moss_tts_nano_runtime.py:88-99]() | Utility to convert torch tensors to normalized 48kHz stereo numpy arrays. |
| `resolve_device` | [moss_tts_nano_runtime.py:68-71]() | Logic for mapping "auto" or strings to `torch.device`. |
| `OnnxTtsRuntime` | [ort_cpu_runtime.py:11-11]() | The ONNX-equivalent runtime for CPU-optimized inference. |

### 2.2. Web & API Entities

| Entity | File Path | Description |
| :--- | :--- | :--- |
| `WarmupManager` | [app.py:156-166]() | Manages the background thread that pre-loads and warms up models on server start. |
| `StreamingJob` | [app.py:343-360]() | Tracks the state of a single streaming synthesis request, including audio queues. |
| `audio_chunk_ranges` | [app.py:356-356]() | Metadata used to synchronize text highlighting with audio playback in the UI. |
| `WeTextProcessingManager` | [text_normalization_pipeline.py:29-39]() | Orchestrates the lifecycle and loading of WeText Normalizers for zh and en. |

---

## 3. System Diagrams

### 3.1. Text Normalization Data Flow
This diagram illustrates how raw input text is transformed by the `prepare_tts_request_texts` function before being fed into the LLM.

**Text Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw User Text"]
    end

    subgraph "Code Entity Space: text_normalization_pipeline.py"
        PRE["normalize_tts_text (Robust Pre)"]
        WETEXT["WeTextProcessingManager.normalize"]
        POST["normalize_tts_text (Robust Post)"]
        RESOLVE["resolve_text_normalization_language"]
        HYPHEN["_rewrite_hyphens_before_zh_wetext"]
    end

    Input --> PRE
    PRE --> RESOLVE
    RESOLVE --> HYPHEN
    HYPHEN --> WETEXT
    WETEXT --> POST
    POST --> Output["Normalized Tokens"]

    style Input stroke-dasharray: 5 5
    style Output stroke-dasharray: 5 5
```
**Sources:** [text_normalization_pipeline.py:141-201](), [tts_robust_normalizer_single_script.py:98-113]()

### 3.2. Runtime Model Orchestration
This diagram maps the logical synthesis process to the internal methods of `NanoTTSService`.

**Synthesis Lifecycle**
```mermaid
sequenceDiagram
    participant User as "CLI / App"
    participant Svc as "NanoTTSService"
    participant Model as "AutoModelForCausalLM"
    participant Tok as "AudioTokenizer"

    User->>Svc: synthesize(text, prompt_speech)
    Svc->>Svc: get_model()
    Svc->>Tok: encode(prompt_speech)
    Svc->>Model: generate(text_tokens + audio_tokens)
    Model-->>Svc: new_audio_tokens
    Svc->>Tok: decode(new_audio_tokens)
    Svc-->>User: waveform (numpy/wav)
```
**Sources:** [moss_tts_nano_runtime.py:130-153](), [moss_tts_nano_runtime.py:216-218](), [moss_tts_nano_runtime.py:246-261]()

---

## 4. Key Implementation Details

### 4.1. Attention Backends
The `NanoTTSService` resolves the optimal attention implementation based on hardware and data type [moss_tts_nano_runtime.py:170-188]():
*   **`flash_attention_2`**: Used on CUDA with `float16` or `bfloat16` if the `flash_attn` package is installed [moss_tts_nano_runtime.py:164-165]().
*   **`sdpa`**: Scaled Dot Product Attention, the default for most modern PyTorch environments [moss_tts_nano_runtime.py:168-168]().
*   **`eager`**: The standard manual implementation, used as a fallback [moss_tts_nano_runtime.py:174-175]().

### 4.2. Chunked Voice Cloning
For long input texts, the system performs "chunked voice cloning" [README.md:95-95](). This splits the text into smaller segments (controlled by `--voice-clone-max-text-tokens`) and processes them in a way that maintains speaker consistency across chunks [infer.py:99-106]().

### 4.3. ONNX Optimization
The ONNX backend provides a high-performance CPU path. It involves exporting the model into multiple sub-graphs like `prefill` and `decode_step` [onnx/export_hf_to_tts_onnx.py:151-155](). It uses shared external data files (`moss_tts_global_shared.data`) to minimize memory footprint [onnx/export_hf_to_tts_onnx.py:151-152]().

### 4.4. Streaming Logic
The server uses a background thread within a `StreamingJob` to generate audio frames [app.py:11-13](). It implements a "ramp-up" strategy where the first few chunks are smaller to minimize First Byte Latency (FBL), while subsequent chunks are larger to improve throughput efficiency [ort_cpu_runtime.py:115-116]().

**Sources:**
*   `NanoTTSService`: [moss_tts_nano_runtime.py:130-130]()
*   `Text Normalization`: [text_normalization_pipeline.py:193-201]()
*   `CLI Handler`: [moss_tts_nano/cli.py:13-18]()
*   `ONNX Export`: [onnx/export_hf_to_tts_onnx.py:147-166]()
*   `Model Loading`: [moss_tts_nano_runtime.py:246-261]()