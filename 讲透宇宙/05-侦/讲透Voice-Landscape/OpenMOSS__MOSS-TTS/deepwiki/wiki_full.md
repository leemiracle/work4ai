# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/OpenMOSS_Logo.png](assets/OpenMOSS_Logo.png)
- [assets/VS_Open-Source_Models.jpg](assets/VS_Open-Source_Models.jpg)
- [assets/VS_Proprietary_Models.png](assets/VS_Proprietary_Models.png)
- [assets/arch_moss_audio_tokenizer.png](assets/arch_moss_audio_tokenizer.png)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



## Purpose and Scope

The **MOSS-TTS Family** is an open-source suite of five specialized speech and sound generation models developed by [MOSI.AI](https://mosi.cn/#hero) and the [OpenMOSS team](https://www.open-moss.com/) [README.md:32-32](). It is designed for high-fidelity, expressive audio synthesis in complex real-world scenarios, covering long-form speech, multi-speaker dialogue, voice design, environmental sound effects, and real-time streaming [README.md:32-32]().

The family unifies these capabilities through a shared discrete audio representation layer, allowing models to be used independently or composed into complete production pipelines [README.md:87-87]().

**Sources:** [README.md:31-33](), [README.md:81-87](), [README_zh.md:33-33](), [README_zh.md:84-90]()

---

## System Architecture

The MOSS-TTS Family architecture bridges Natural Language processing with discrete Audio Codec modeling. It utilizes three core architectural patterns—**Delay**, **Local**, and **Realtime**—to address different performance and latency tradeoffs [README.md:106-110]().

### High-Level Data Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI_TTS["moss_tts_app.py"]
        UI_TTSD["moss_ttsd_app.py"]
        UI_VG["moss_voice_generator_app.py"]
        UI_SE["moss_sound_effect_app.py"]
        API["AutoProcessor / AutoModel"]
    end
    
    subgraph "Model Backbone Layer"
        BACK_DELAY["MossTTSDelayModel<br/>(8B / 1.7B)"]
        BACK_LOCAL["MossTTSLocalModel<br/>(1.7B)"]
        BACK_REAL["MossTTSRealtimeModel<br/>(1.7B)"]
    end
    
    subgraph "Discrete Audio Layer"
        CAT["MOSS-Audio-Tokenizer (Cat)<br/>MossCausalAudioTokenizer<br/>32-layer RVQ"]
    end
    
    UI_TTS & UI_TTSD & UI_VG & UI_SE --> API
    API --> BACK_DELAY & BACK_LOCAL & BACK_REAL
    
    BACK_DELAY & BACK_LOCAL & BACK_REAL <-->|Discrete Tokens| CAT
    CAT <-->|24kHz Waveform| AUDIO_OUT["Audio Output / Reference"]
```

**Diagram: MOSS-TTS System Data Flow**

The system operates by converting input text and reference audio into a unified discrete token space. The **MOSS-Audio-Tokenizer (Cat)** serves as the interface, compressing 24kHz audio into a 12.5Hz frame rate using a 32-layer Residual Vector Quantizer (RVQ) [README.md:358-364]().

**Sources:** [README.md:106-110](), [README.md:358-364](), [README_zh.md:106-110](), [README_zh.md:367-374]()

---

## Model-to-Code Mapping

Each production model in the family maps to specific implementation classes and configuration files within the repository.

```mermaid
graph LR
    subgraph "Production Models"
        M_TTS["MOSS-TTS<br/>(Flagship)"]
        M_TTSD["MOSS-TTSD<br/>(Dialogue)"]
        M_VG["MOSS-VoiceGenerator<br/>(Design)"]
        M_SE["MOSS-SoundEffect<br/>(SFX)"]
        M_RT["MOSS-TTS-Realtime<br/>(Streaming)"]
    end
    
    subgraph "Core Code Entities"
        C_DELAY["MossTTSDelayModel<br/>moss_tts_delay/modeling_moss_tts.py"]
        C_LOCAL["MossTTSLocalModel<br/>moss_tts_local/modeling_moss_tts_local.py"]
        C_REAL["MossTTSRealtimeModel<br/>moss_tts_realtime/modeling_moss_tts_realtime.py"]
        
        P_DELAY["MossTTSDelayProcessor<br/>moss_tts_delay/processing_moss_tts.py"]
        P_REAL["MossTTSRealtimeProcessor<br/>moss_tts_realtime/processing_mossttsrealtime.py"]
    end

    M_TTS -->|8B variant| C_DELAY
    M_TTS -->|1.7B variant| C_LOCAL
    M_TTSD --> C_DELAY
    M_VG --> C_DELAY
    M_SE --> C_DELAY
    M_RT --> C_REAL
    
    C_DELAY --> P_DELAY
    C_REAL --> P_REAL
```

**Diagram: Production Model Implementation Mapping**

### Implementation Components
- **Model Classes**: Handle the autoregressive generation of audio tokens. `MossTTSDelayModel` uses a multi-head parallel RVQ prediction with delay scheduling [docs/moss_tts_model_card.md:42-45]().
- **Processor Classes**: Manage text tokenization and audio encoding/decoding. For example, `MossTTSRealtimeProcessor` prepares the mixed text/audio token layout [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29]().
- **Configuration**: `MossTTSDelayConfig` and `MossTTSLocalConfig` define hyperparameters like `audio_pad_token_id` and `channels` [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:34-53]().

**Sources:** [README.md:115-125](), [docs/moss_tts_model_card.md:42-55](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-53]()

---

## The MOSS-TTS Family

The family consists of five production-ready models:

| Model | Architecture | Size | Primary Capability |
| :--- | :--- | :--- | :--- |
| **MOSS-TTS** | `MossTTSDelay` / `Local` | 8B / 1.7B | Zero-shot voice cloning, long-form synthesis (1hr), Pinyin/IPA control [docs/moss_tts_model_card.md:21-35]() |
| **MOSS-TTSD** | `MossTTSDelay` | 8B | Multi-speaker dialogue (1-5 speakers), expressive turn-taking [docs/moss_ttsd_model_card.md:19-21]() |
| **MOSS-VoiceGenerator** | `MossTTSDelay` | 1.7B | Instruction-driven voice design without reference audio [docs/moss_voice_generator_model_card.md:11-14]() |
| **MOSS-TTS-Realtime** | `MossTTSRealtime` | 1.7B | Low-latency streaming (TTFB ~180ms), multi-turn context [README_zh.md:95-95]() |
| **MOSS-SoundEffect** | `MossTTSDelay` | 8B | Environmental soundscapes and action-level cues from text [docs/moss_sound_effect_model_card.md:18-24]() |

### Unified Audio Foundation: MOSS-Audio-Tokenizer (Cat)
All models share the **Cat** (Causal Audio Tokenizer) [README.md:358-358]().
- **Architecture**: 1.6B parameter CNN-free Causal Transformer [README.md:358-360]().
- **Compression**: 24kHz audio compressed to 12.5Hz [README.md:364-364]().
- **Interface**: Uses a 32-layer RVQ to provide discrete codes for the LLM backbones [README.md:364-364]().

**Sources:** [README.md:89-96](), [README_zh.md:92-96](), [docs/moss_tts_model_card.md:21-35](), [docs/moss_ttsd_model_card.md:19-21](), [docs/moss_voice_generator_model_card.md:11-14](), [docs/moss_sound_effect_model_card.md:18-24]()

---

## Architectural Variants

The family is built upon three distinct architectural patterns:

### 1. MossTTSDelay (The "Delay" Pattern)
The flagship architecture used for **MOSS-TTS (8B)**, **MOSS-TTSD**, **MOSS-VoiceGenerator**, and **MOSS-SoundEffect** [README.md:108-108]().
- **Mechanism**: Single Transformer backbone with `(n_vq + 1)` heads [docs/moss_tts_model_card.md:43-43]().
- **Scheduling**: Uses **delay scheduling** for multi-codebook audio tokens, ensuring strong long-context stability and efficient inference [docs/moss_tts_model_card.md:44-45]().

### 2. MossTTSLocal
Used for the **MOSS-TTS-Local (1.7B)** variant [README.md:109-109]().
- **Mechanism**: A backbone produces a global latent per time step, which a lightweight **Local Transformer** uses to emit a token block [docs/moss_tts_model_card.md:48-49]().
- **Benefit**: Streaming-friendly with simpler alignment (no delay scheduling) and high objective benchmark performance [docs/moss_tts_model_card.md:50-54]().

### 3. MossTTSRealtime
A specialized architecture for real-time voice agents [README.md:110-110]().
- **Mechanism**: Employs hierarchical text-audio inputs to model multi-turn context [README.md:110-110]().
- **Streaming**: Supports incremental synthesis with KV cache reuse via the `MossTTSRealtimeStreamingSession` [README_zh.md:95-95]().

**Sources:** [README.md:106-110](), [docs/moss_tts_model_card.md:42-55](), [README_zh.md:106-110]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page provides an overview of the initial setup and usage workflow for MOSS-TTS models. For detailed installation instructions, see [Installation](#2.1). For a complete end-to-end example, see [Quick Start](#2.2).

## Prerequisites

Before installing MOSS-TTS, ensure your system meets these requirements:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Python** | ≥ 3.10 | Modern language features required |
| **Operating System** | Linux, Windows, or macOS | All platforms supported |
| **GPU** | NVIDIA GPU with Compute Capability ≥ 8.0 (Ampere or newer) | Optional but strongly recommended |
| **CUDA** | 12.8 | Required for GPU acceleration |
| **RAM** | 16 GB minimum | More required for FlashAttention compilation |
| **Disk Space** | ~20 GB | For models and dependencies |

CPU-only operation is supported for testing, but GPU acceleration is required for practical production use.

**Sources**: [README.md:120-155](), [README_zh.md:62-66]()

---

## Setup Workflow

The MOSS-TTS setup follows a standard Python package installation pattern with optional GPU optimization:

```mermaid
graph TB
    START["Start Setup"]
    
    CREATE_ENV["Create Python Environment<br/><code>conda create -n moss-tts python=3.12</code>"]
    ACTIVATE["Activate Environment<br/><code>conda activate moss-tts</code>"]
    
    CLONE["Clone Repository<br/><code>git clone https://github.com/OpenMOSS/MOSS-TTS.git</code>"]
    CD["Navigate to Directory<br/><code>cd MOSS-TTS</code>"]
    
    INSTALL_BASE["Install Base Dependencies<br/><code>pip install --extra-index-url<br/>https://download.pytorch.org/whl/cu128 -e .</code>"]
    
    FLASH_Q{"Install FlashAttention?<br/>Optional 2-4x speedup"}
    
    INSTALL_FLASH["Install with FlashAttention<br/><code>pip install -e '.[flash-attn]'</code>"]
    
    VERIFY["Verify Installation<br/><code>python -c 'import torch; from transformers import AutoModel'</code>"]
    
    READY["Ready to Use"]
    
    START --> CREATE_ENV
    CREATE_ENV --> ACTIVATE
    ACTIVATE --> CLONE
    CLONE --> CD
    CD --> INSTALL_BASE
    INSTALL_BASE --> FLASH_Q
    FLASH_Q -->|"Yes<br/>GPU with CC >= 8.0"| INSTALL_FLASH
    FLASH_Q -->|"No<br/>or compilation issues"| VERIFY
    INSTALL_FLASH --> VERIFY
    VERIFY --> READY
```

**Key Dependencies Installed**:
- `torch`: Core deep learning framework [moss_tts_delay/modeling_moss_tts.py:21-23]()
- `transformers`: Model loading and management via `AutoModel` and `AutoProcessor` [moss_tts_delay/processing_moss_tts.py:28-36]()
- `torchaudio`: Audio signal processing and I/O [moss_tts_delay/processing_moss_tts.py:21]()
- `gradio`: Web interface framework for demos [README.md:45-47]()
- `flash-attn` (optional): Optimized attention implementation [moss_tts_delay/modeling_moss_tts.py:97-98]()

**Sources**: [README.md:62-64](), [README_zh.md:64-65]()

---

## Basic Usage Pattern

All MOSS-TTS models follow a consistent three-stage workflow using the Hugging Face Transformers API:

```mermaid
graph LR
    subgraph "Stage 1: Load"
        LOAD_PROC["AutoProcessor.from_pretrained()<br/>path/to/model"]
        LOAD_MODEL["AutoModel.from_pretrained()<br/>path/to/model"]
        CONFIGURE["Configure:<br/>- attn_implementation<br/>- torch_dtype<br/>- device"]
    end
    
    subgraph "Stage 2: Prepare"
        BUILD_MSG["processor.build_user_message()<br/>text, reference, tokens"]
        BATCH["processor(conversations)<br/>mode='generation'"]
        TENSORS["Returns:<br/>input_ids<br/>attention_mask"]
    end
    
    subgraph "Stage 3: Generate"
        GENERATE["model.generate()<br/>input_ids, attention_mask<br/>max_new_tokens"]
        DECODE["processor.decode(outputs)<br/>Returns AssistantMessage list"]
        EXTRACT["message.audio_codes_list[0]<br/>numpy array at 24kHz"]
        SAVE["torchaudio.save()<br/>path, audio, sample_rate"]
    end
    
    LOAD_PROC --> LOAD_MODEL
    LOAD_MODEL --> CONFIGURE
    CONFIGURE --> BUILD_MSG
    BUILD_MSG --> BATCH
    BATCH --> TENSORS
    TENSORS --> GENERATE
    GENERATE --> DECODE
    DECODE --> EXTRACT
    EXTRACT --> SAVE
```

**Sources**: [README.md:171-277](), [moss_tts_delay/processing_moss_tts.py:148-162]()

---

## Core API Components

The following table maps high-level concepts to concrete code entities:

| Concept | Code Entity | Location | Purpose |
|---------|-------------|----------|---------|
| **Model Loading** | `AutoModel.from_pretrained()` | `transformers` | Load any MOSS-TTS model variant |
| **Text/Audio Processing** | `AutoProcessor.from_pretrained()` | `transformers` | Handle tokenization and encoding |
| **Processor Implementation** | `MossTTSDelayProcessor` | [moss_tts_delay/processing_moss_tts.py:148-192]() | Logic for building prompts and handling audio tokens |
| **Message Building** | `UserMessage` | [moss_tts_delay/processing_moss_tts.py:54-121]() | Structured container for text, reference, and control fields |
| **Generation** | `MossTTSDelayModel.generate()` | `MossTTSDelayModel` | Autoregressive audio synthesis from text/audio prompts |
| **Output Decoding** | `AssistantMessage` | [moss_tts_delay/processing_moss_tts.py:124-133]() | Container for generated audio codes |
| **Realtime Processing** | `MossTTSRealtimeProcessor` | [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-53]() | Specialized processor for low-latency streaming |

**Sources**: [moss_tts_delay/processing_moss_tts.py:48-192](), [moss_tts_delay/modeling_moss_tts.py:159-163]()

---

## Minimal Working Example

This code block shows the essential imports and workflow steps:

```python
import torch
import torchaudio
from transformers import AutoModel, AutoProcessor

# Configure PyTorch backends for stable attention
torch.backends.cuda.enable_cudnn_sdp(False)
torch.backends.cuda.enable_flash_sdp(True)

# Load model and processor
processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True
)
# Audio tokenizer is part of the processor
processor.audio_tokenizer = processor.audio_tokenizer.to("cuda")

model = AutoModel.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16
).to("cuda").eval()

# Build input message using UserMessage format
from moss_tts_delay.processing_moss_tts import UserMessage
conversation = [UserMessage(text="Hello, world.")]
batch = processor(conversation, mode="generation")

# Generate audio
with torch.no_grad():
    outputs = model.generate(
        input_ids=batch["input_ids"].to("cuda"),
        attention_mask=batch["attention_mask"].to("cuda"),
        max_new_tokens=4096
    )

# Extract and save audio from AssistantMessage
message = processor.decode(outputs)[0]
audio = message.audio_codes_list[0]
torchaudio.save("output.wav", audio.unsqueeze(0), 24000)
```

**Key Steps**:
1. Configure PyTorch SDPA backends (lines 6-8) [README.md:177-182]()
2. Load `AutoProcessor` and `AutoModel` with `trust_remote_code=True` [README.md:184-187]()
3. Initialize `UserMessage` with generation parameters [moss_tts_delay/processing_moss_tts.py:54-63]()
4. Process conversation to tensors with `processor()` [README.md:255-260]()
5. Generate with `model.generate()` [README.md:264-270]()
6. Decode outputs to `AssistantMessage` objects [moss_tts_delay/processing_moss_tts.py:124-133]()

**Sources**: [README.md:171-277](), [moss_tts_delay/processing_moss_tts.py:48-133]()

---

## Model Selection

The MOSS-TTS Family includes five specialized models. Choose based on your use case:

```mermaid
graph TB
    DECISION["What is your use case?"]
    
    DECISION --> TTS["General TTS<br/>Voice Cloning"]
    DECISION --> DIALOG["Multi-speaker<br/>Long Dialogue"]
    DECISION --> VOICE_DESIGN["Voice Design<br/>No Reference"]
    DECISION --> REALTIME["Real-time<br/>Voice Agents"]
    DECISION --> SOUND["Sound Effects<br/>Environmental Audio"]
    
    TTS --> TTS_8B["MOSS-TTS 8B<br/><code>OpenMOSS-Team/MOSS-TTS</code><br/>MossTTSDelay<br/>Production-optimized"]
    TTS --> TTS_LOCAL["MOSS-TTS-Local 1.7B<br/><code>OpenMOSS-Team/MOSS-TTS-Local-Transformer</code><br/>MossTTSLocal<br/>Research-grade metrics"]
    
    DIALOG --> TTSD["MOSS-TTSD-v1.0 8B<br/><code>OpenMOSS-Team/MOSS-TTSD-v1.0</code><br/>Up to 5 speakers, 60 min"]
    
    VOICE_DESIGN --> VG["MOSS-VoiceGenerator 1.7B<br/><code>OpenMOSS-Team/MOSS-VoiceGenerator</code><br/>Instruction-to-voice"]
    
    REALTIME --> REAL["MOSS-TTS-Realtime 1.7B<br/><code>OpenMOSS-Team/MOSS-TTS-Realtime</code><br/>Streaming, multi-turn context"]
    
    SOUND --> SE["MOSS-SoundEffect 8B<br/><code>OpenMOSS-Team/MOSS-SoundEffect</code><br/>Environmental + action sounds"]
```

All models use the same API pattern—simply change the model identifier.

**Sources**: [README.md:89-101](), [README_zh.md:92-96]()

---

## Attention Implementation Selection

MOSS-TTS models support three attention backends with automatic fallback logic defined in the model class:

```mermaid
graph TB
    START["Determine attn_implementation"]
    
    CHECK_GPU{"device == 'cuda'?"}
    CHECK_FLASH{"flash_attn installed?"}
    CHECK_DTYPE{"dtype in<br/>{float16, bfloat16}?"}
    CHECK_CC{"GPU Compute<br/>Capability >= 8.0?"}
    
    USE_FLASH["attn_implementation =<br/>'flash_attention_2'<br/>2-4x speedup"]
    USE_SDPA["attn_implementation =<br/>'sdpa'<br/>PyTorch CUDA kernels"]
    USE_EAGER["attn_implementation =<br/>'eager'<br/>Standard attention"]
    
    START --> CHECK_GPU
    CHECK_GPU -->|Yes| CHECK_FLASH
    CHECK_GPU -->|No| USE_EAGER
    
    CHECK_FLASH -->|Yes| CHECK_DTYPE
    CHECK_FLASH -->|No| USE_SDPA
    
    CHECK_DTYPE -->|Yes| CHECK_CC
    CHECK_DTYPE -->|No| USE_SDPA
    
    CHECK_CC -->|Yes| USE_FLASH
    CHECK_CC -->|No| USE_SDPA
```

The `MossTTSDelayPreTrainedModel` explicitly declares support for these backends:
- `_supports_flash_attn_2 = True` [moss_tts_delay/modeling_moss_tts.py:98]()
- `_supports_sdpa = True` [moss_tts_delay/modeling_moss_tts.py:99]()

**Sources**: [README.md:189-209](), [moss_tts_delay/modeling_moss_tts.py:91-101]()

---

## Common Input Patterns

The `UserMessage` class handles various input parameters for different synthesis modes:

| Pattern | Parameters | Use Case |
|---------|-----------|----------|
| **Direct TTS** | `text` | Generate speech with default voice [moss_tts_delay/processing_moss_tts.py:55]() |
| **Voice Cloning** | `text`, `reference` | Clone voice from reference audio [moss_tts_delay/processing_moss_tts.py:56]() |
| **Duration Control** | `text`, `tokens` | Specify output length (~12.5 tokens/sec) [moss_tts_delay/processing_moss_tts.py:58]() |
| **Ambient Sound** | `ambient_sound` | Background noise for synthesis [moss_tts_delay/processing_moss_tts.py:61]() |
| **Sound Effects** | `sound_event` | Generate specific environmental sounds [moss_tts_delay/processing_moss_tts.py:60]() |

**Sources**: [moss_tts_delay/processing_moss_tts.py:54-82](), [README.md:217-242]()

---

## Next Steps

- **[Installation](#2.1)**: Detailed step-by-step installation instructions, including environment setup and dependency troubleshooting.
- **[Quick Start](#2.2)**: Complete end-to-end example with full code, demonstrating voice cloning and batch processing.
- **[Models](#4)**: Detailed documentation for each of the five production models.
- **[Architecture](#3)**: Deep dive into the MOSS-TTS system architecture and architecture variants.

**Sources**: [README.md:56-60](), [README_zh.md:56-62]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [moss_tts_delay/finetuning/sft.py](moss_tts_delay/finetuning/sft.py)
- [moss_tts_local/finetuning/sft.py](moss_tts_local/finetuning/sft.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed installation instructions for the MOSS-TTS Family, covering environment setup, dependency management for different backends (PyTorch vs. llama.cpp), and optional performance optimizations like FlashAttention 2.

---

## Prerequisites

### System Requirements

*   **Python Version**: Python ≥ 3.10 is required [pyproject.toml:10]().
*   **Operating System**: Linux, Windows, and macOS are supported.
*   **Hardware**:
    *   **GPU**: NVIDIA GPU with Compute Capability ≥ 8.0 (Ampere+) is recommended for FlashAttention 2 [moss_tts_delay/finetuning/sft.py:172-174]().
    *   **VRAM**: 8B models can fit into 8GB GPUs after optimization [README.md:42]().
*   **CUDA Runtime**: CUDA 12.8 is the targeted environment for the default PyTorch stack [pyproject.toml:45-47]().

---

## Installation Methods

### Method 1: Standard PyTorch Installation (Recommended for Research/Finetuning)

This method installs the full suite of dependencies required for model training, finetuning, and standard inference.

```bash
# Create and activate environment
conda create -n moss-tts python=3.10 -y
conda activate moss-tts

# Clone the repository
git clone https://github.com/OpenMOSS/MOSS-TTS.git
cd MOSS-TTS

# Install core dependencies and PyTorch 2.9.1 with CUDA 12.8 support
pip install -e ".[torch-runtime]" --extra-index-url https://download.pytorch.org/whl/cu128
```

**Sources**: [README.md:62-63](), [pyproject.toml:44-49]()

### Method 2: Lightweight llama.cpp Backend (Torch-Free Inference)

For deployment scenarios requiring minimal overhead or PyTorch-free environments, use the `llama-cpp` optional dependencies.

```bash
# Install for llama.cpp + ONNX Runtime (CPU/GPU)
pip install -e ".[llama-cpp-onnx]"
```

**Sources**: [README.md:43](), [pyproject.toml:51-65]()

### Method 3: Optional Performance Optimization (FlashAttention 2)

FlashAttention 2 provides significant speedups for the attention mechanism in `MossTTSDelay` and `MossTTSLocal` architectures.

```bash
# Install FlashAttention 2
pip install -e ".[flash-attn]"
```

**Sources**: [README.md:63](), [pyproject.toml:32]()

---

## Dependency Architecture

The MOSS-TTS ecosystem is built on a layered architecture that bridges high-level generative tasks to low-level hardware acceleration.

### System-to-Code Mapping

The following diagram maps logical system components to their specific implementation entities in the codebase.

**Logic to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Text-to-Speech Generation"]
        B["Audio Tokenization"]
        C["Streaming Control"]
    end

    subgraph "Code Entity Space"
        A1["MossTTSDelayModel"]
        A2["MossTTSLocalModel"]
        B1["MossAudioTokenizer (Cat)"]
        C1["MossTTSRealtimeStreamingSession"]
    end

    A --> A1
    A --> A2
    B --> B1
    C --> C1

    subgraph "Implementation Files"
        A1_F["moss_tts_delay/modeling_moss_tts.py"]
        A2_F["moss_tts_local/modeling_moss_tts.py"]
        B1_F["moss_audio_tokenizer/"]
        C1_F["moss_tts_realtime/mossttsrealtime/streaming_utils.py"]
    end

    A1 --- A1_F
    A2 --- A2_F
    B1 --- B1_F
    C1 --- C1_F
```
**Sources**: [moss_tts_delay/finetuning/sft.py:42](), [moss_tts_local/finetuning/sft.py:42](), [pyproject.toml:81]()

### Detailed Dependency Flow

The `pyproject.toml` defines several dependency groups to support different hardware backends and use cases.

**Data Flow and Dependency Hierarchy**
```mermaid
graph BT
    subgraph "Hardware Layer"
        CUDA["NVIDIA CUDA 12.8"]
        CPU["x86/ARM CPU"]
    end

    subgraph "Framework Layer (pyproject.toml)"
        TORCH["torch-runtime group"]
        LLAMA["llama-cpp group"]
    end

    subgraph "Optimization Layer"
        FA2["flash-attn"]
        ONNX["onnxruntime-gpu"]
    end

    subgraph "Model Architectures"
        DELAY["MossTTSDelay"]
        LOCAL["MossTTSLocal"]
        REALTIME["MossTTSRealtime"]
    end

    TORCH --> CUDA
    LLAMA --> CPU
    LLAMA --> CUDA
    
    FA2 --> TORCH
    ONNX --> LLAMA
    
    DELAY --> TORCH
    DELAY --> LLAMA
    LOCAL --> TORCH
    REALTIME --> TORCH
```
**Sources**: [pyproject.toml:31-78](), [README.md:106-110]()

---

## Attention Implementation Resolution

The codebase dynamically selects the most efficient attention mechanism available at runtime. This logic is primarily handled within the model's initialization and the `resolve_attn_implementation` utility.

| Implementation | Condition | Benefit |
| :--- | :--- | :--- |
| `flash_attention_2` | GPU Capability ≥ 8.0 AND `flash_attn` installed AND dtype in {fp16, bf16} | Highest speed, lowest memory |
| `sdpa` | PyTorch 2.0+ available | Balanced performance (Scaled Dot Product Attention) |
| `eager` | Default fallback | Maximum compatibility |

**Implementation Logic in Code**:
The function `resolve_attn_implementation` in the SFT scripts determines the backend:
1. It checks if `flash_attn` is importable [moss_tts_delay/finetuning/sft.py:169]().
2. It verifies CUDA device capability [moss_tts_delay/finetuning/sft.py:172-174]().
3. It defaults to `sdpa` if FlashAttention is unavailable [moss_tts_delay/finetuning/sft.py:175]().

**Sources**: [moss_tts_delay/finetuning/sft.py:163-175](), [moss_tts_local/finetuning/sft.py:163-175]()

---

## Verification Steps

After installation, verify the environment using the following steps:

### 1. Environment and Hardware Check
Ensure PyTorch can access the GPU and the correct versions are installed.
```python
import torch
print(f"CUDA Available: {torch.cuda.is_available()}")
print(f"Device Name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
```

### 2. Model Loading Verification
Verify that the `AutoProcessor` and `AutoModel` can be instantiated.
```python
from transformers import AutoProcessor, AutoModel

# This will trigger remote code execution; ensure trust_remote_code=True
processor = AutoProcessor.from_pretrained("OpenMOSS-Team/MOSS-TTS", trust_remote_code=True)
model = AutoModel.from_pretrained("OpenMOSS-Team/MOSS-TTS", trust_remote_code=True)
print("Model and Processor loaded successfully.")
```

### 3. Backend Optimization Check
Check if FlashAttention is correctly recognized by the finetuning logic.
```python
from moss_tts_delay.finetuning.sft import resolve_attn_implementation
import torch

dtype = torch.bfloat16
impl = resolve_attn_implementation("auto", dtype)
print(f"Resolved Attention Implementation: {impl}")
```
**Sources**: [moss_tts_delay/finetuning/sft.py:163-175](), [README.md:160-170]()

---

## Troubleshooting

*   **FlashAttention Installation**: If installation fails, ensure `ninja` is installed (`pip install ninja`) to speed up and stabilize the build process [pyproject.toml:25]().
*   **Memory Issues**: For 8B models on 8GB GPUs, ensure you are using the optimized `llama.cpp` pipeline or have enabled `gradient_checkpointing` during finetuning [README.md:42](), [moss_tts_delay/finetuning/sft.py:129]().
*   **Import Errors**: If `MossTTSDelayProcessor` is not found, ensure you have installed the package in editable mode (`-e .`) so that the `PYTHONPATH` includes the repository root [moss_tts_delay/finetuning/sft.py:36-43]().

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page walks through a complete end-to-end example of generating speech using the MOSS-TTS system. It demonstrates loading models, preparing input, running inference, and saving audio output using the standard `AutoProcessor` and `AutoModel` interfaces.

---

## Overview

The basic workflow for generating speech with MOSS-TTS follows a standard Hugging Face pattern, extended with custom processing for discrete audio tokens:

```mermaid
graph LR
    A["Import libraries<br/>torch, transformers"]
    B["Configure device<br/>and attention"]
    C["Load AutoProcessor<br/>+ audio tokenizer"]
    D["Load AutoModel<br/>with attn_implementation"]
    E["Build conversations<br/>processor.build_user_message()"]
    F["Process batch<br/>processor(conversations)"]
    G["Generate audio tokens<br/>model.generate()"]
    H["Decode tokens<br/>processor.decode()"]
    I["Save audio<br/>torchaudio.save()"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Sources**: [README.md:171-277](), [docs/moss_tts_model_card.md:89-194]()

---

## Step 1: Environment Setup

The system requires specific CUDA backend configurations to ensure stability and performance. Disabling the cuDNN SDPA backend is recommended to avoid known compatibility issues with discrete audio modeling.

```mermaid
graph TB
    subgraph "Import Stage"
        IMPORT_PATH["from pathlib import Path"]
        IMPORT_UTIL["import importlib.util"]
        IMPORT_TORCH["import torch<br/>import torchaudio"]
        IMPORT_TRANS["from transformers import<br/>AutoModel, AutoProcessor"]
    end
    
    subgraph "Backend Configuration"
        CUDNN_DISABLE["torch.backends.cuda<br/>.enable_cudnn_sdp(False)"]
        FLASH_ENABLE["torch.backends.cuda<br/>.enable_flash_sdp(True)"]
        MEM_ENABLE["torch.backends.cuda<br/>.enable_mem_efficient_sdp(True)"]
        MATH_ENABLE["torch.backends.cuda<br/>.enable_math_sdp(True)"]
    end
    
    subgraph "Device Selection"
        DEVICE["device = 'cuda' if<br/>torch.cuda.is_available()<br/>else 'cpu'"]
        DTYPE["dtype = torch.bfloat16 if<br/>device == 'cuda'<br/>else torch.float32"]
    end
    
    IMPORT_PATH --> DEVICE
    IMPORT_UTIL --> DEVICE
    IMPORT_TORCH --> CUDNN_DISABLE
    IMPORT_TRANS --> DEVICE
    CUDNN_DISABLE --> FLASH_ENABLE
    FLASH_ENABLE --> MEM_ENABLE
    MEM_ENABLE --> MATH_ENABLE
    MATH_ENABLE --> DEVICE
    DEVICE --> DTYPE
```

The backend configuration follows this pattern from [docs/moss_tts_model_card.md:95-100]():

- `torch.backends.cuda.enable_cudnn_sdp(False)`: Disables the potentially broken cuDNN SDPA backend.
- `torch.backends.cuda.enable_flash_sdp(True)`: Enables FlashAttention SDPA kernel.
- `torch.backends.cuda.enable_mem_efficient_sdp(True)`: Enables memory-efficient attention.
- `torch.backends.cuda.enable_math_sdp(True)`: Enables standard math attention as fallback.

**Sources**: [README.md:172-187](), [docs/moss_tts_model_card.md:90-106]()

---

## Step 2: Attention Implementation Resolution

The system selects an appropriate attention implementation based on hardware capabilities and installed packages. The `resolve_attn_implementation()` function implements a fallback chain to optimize inference speed.

```mermaid
graph TD
    START["resolve_attn_implementation()"]
    CHECK_CUDA{"device == 'cuda'?"}
    CHECK_FLASH{"flash_attn installed?"}
    CHECK_DTYPE{"dtype in {fp16, bf16}?"}
    CHECK_COMPUTE{"compute_capability >= 8?"}
    
    RETURN_FLASH["return 'flash_attention_2'"]
    RETURN_SDPA["return 'sdpa'"]
    RETURN_EAGER["return 'eager'"]
    
    START --> CHECK_CUDA
    CHECK_CUDA -->|No| RETURN_EAGER
    CHECK_CUDA -->|Yes| CHECK_FLASH
    CHECK_FLASH -->|No| RETURN_SDPA
    CHECK_FLASH -->|Yes| CHECK_DTYPE
    CHECK_DTYPE -->|No| RETURN_SDPA
    CHECK_DTYPE -->|Yes| CHECK_COMPUTE
    CHECK_COMPUTE -->|No| RETURN_SDPA
    CHECK_COMPUTE -->|Yes| RETURN_FLASH
```

The function logic at [docs/moss_tts_model_card.md:107-123]():

1. **FlashAttention 2** (preferred): Requires CUDA device, `flash_attn` package, half-precision dtype (bf16/fp16), and Ampere+ GPU (compute capability ≥ 8.0).
2. **SDPA** (fallback for CUDA): Uses PyTorch's built-in scaled dot-product attention kernels.
3. **Eager** (CPU fallback): Standard attention implementation for CPU execution.

**Sources**: [README.md:189-209](), [docs/moss_tts_model_card.md:107-127]()

---

## Step 3: Loading Processor and Tokenizer

The `AutoProcessor` handles text and audio preprocessing. It includes the audio tokenizer (Cat) which must be moved to the target device to perform RVQ decoding.

```mermaid
graph LR
    subgraph "Processor Loading"
        FROM_PRETRAINED["AutoProcessor.from_pretrained(<br/>model_name,<br/>trust_remote_code=True)"]
        PROCESSOR["processor<br/>(MossTTSDelayProcessor)"]
    end
    
    subgraph "Tokenizer Setup"
        AUDIO_TOK["processor.audio_tokenizer"]
        TO_DEVICE["audio_tokenizer.to(device)"]
    end
    
    subgraph "Core Functions"
        BUILD_USER["processor.build_user_message()"]
        PROCESS_CONV["processor()"]
        DECODE["processor.decode()"]
    end
    
    FROM_PRETRAINED --> PROCESSOR
    PROCESSOR --> AUDIO_TOK
    AUDIO_TOK --> TO_DEVICE
    PROCESSOR --> BUILD_USER
    PROCESSOR --> PROCESS_CONV
    PROCESSOR --> DECODE
```

Key operations at [docs/moss_tts_model_card.md:129-133]():

- `AutoProcessor.from_pretrained()`: Loads the `MossTTSDelayProcessor` [moss_tts_delay/processing_moss_tts.py:148]().
- `trust_remote_code=True`: Required for custom processor logic.
- `processor.audio_tokenizer.to(device)`: Moves the underlying codec model to GPU/CPU.

The processor provides the main interface for data flow:
- `build_user_message()`: Constructs `UserMessage` objects [moss_tts_delay/processing_moss_tts.py:54]().
- `processor()`: The `__call__` method converts messages into model-ready tensors.
- `decode()`: Converts model-generated RVQ indices back to audio waveforms.

**Sources**: [README.md:211-215](), [docs/moss_tts_model_card.md:129-133](), [moss_tts_delay/processing_moss_tts.py:148-215]()

---

## Step 4: Loading the Model

The `AutoModel` loads the TTS model with the selected attention implementation and precision:

```mermaid
graph TB
    subgraph "Model Loading"
        FROM_PRETRAINED["AutoModel.from_pretrained(<br/>model_name,<br/>trust_remote_code=True,<br/>attn_implementation=attn_impl,<br/>torch_dtype=dtype)"]
        TO_DEVICE["model.to(device)"]
        EVAL["model.eval()"]
    end
    
    subgraph "Model Object"
        MODEL["model<br/>(MossTTSDelayModel)"]
    end
    
    subgraph "Generation Method"
        GENERATE["model.generate(<br/>input_ids,<br/>attention_mask,<br/>max_new_tokens,<br/>audio_temperature,<br/>...)"]
    end
    
    FROM_PRETRAINED --> TO_DEVICE
    TO_DEVICE --> EVAL
    EVAL --> MODEL
    MODEL --> GENERATE
```

Model loading at [docs/moss_tts_model_card.md:163-169]():

| Parameter | Purpose |
|-----------|---------|
| `pretrained_model_name_or_path` | Model identifier (e.g., "OpenMOSS-Team/MOSS-TTS") |
| `trust_remote_code=True` | Loads the custom `MossTTSDelayModel` [moss_tts_delay/modeling_moss_tts.py:159]() |
| `attn_implementation` | Attention backend ("flash_attention_2", "sdpa", or "eager") |
| `torch_dtype` | Precision (e.g., `torch.bfloat16`) |

**Sources**: [README.md:245-251](), [docs/moss_tts_model_card.md:163-169](), [moss_tts_delay/modeling_moss_tts.py:159-165]()

---

## Step 5: Building Conversations

Conversations are constructed using `processor.build_user_message()` which creates structured `UserMessage` objects. This allows for diverse input modes like zero-shot cloning or sound effect generation.

```mermaid
graph TB
    subgraph "Input Types"
        TEXT_ONLY["Text-only<br/>processor.build_user_message(<br/>text=text)"]
        WITH_REF["With reference audio<br/>processor.build_user_message(<br/>text=text,<br/>reference=[audio_path])"]
        SFX["Sound Effect<br/>processor.build_user_message(<br/>ambient_sound=text)"]
        VOICE_GEN["Voice Design<br/>processor.build_user_message(<br/>text=text,<br/>instruction=style)"]
    end
    
    subgraph "UserMessage Entity"
        USER_MSG["UserMessage<br/>(moss_tts_delay/processing_moss_tts.py)"]
    end
    
    subgraph "Conversation Format"
        CONV["conversation =<br/>[[UserMessage]]"]
    end
    
    TEXT_ONLY --> USER_MSG
    WITH_REF --> USER_MSG
    SFX --> USER_MSG
    VOICE_GEN --> USER_MSG
    USER_MSG --> CONV
```

Example conversation structures:

1. **Direct TTS**: `[processor.build_user_message(text=text_1)]` [docs/moss_tts_model_card.md:136]().
2. **Voice cloning**: `[processor.build_user_message(text=text_1, reference=[ref_audio])]` [docs/moss_tts_model_card.md:156]().
3. **Sound Effects**: `[processor.build_user_message(ambient_sound=text_1)]` [docs/moss_sound_effect_model_card.md:99]().
4. **Voice Design**: `[processor.build_user_message(text=text1, instruction=instruction1)]` [docs/moss_voice_generator_model_card.md:94]().

**Sources**: [README.md:217-243](), [docs/moss_tts_model_card.md:135-161](), [moss_tts_delay/processing_moss_tts.py:54-121]()

---

## Step 6: Processing and Generation

The conversation list is processed in batches and passed to `model.generate()`. The `MossTTSDelayProcessor` handles the multi-codebook delay pattern alignment during this stage.

```mermaid
graph LR
    subgraph "Batch Processing"
        CONVERSATIONS["conversations =<br/>[[UserMessage], ...]"]
        PROCESSOR_CALL["batch = processor(<br/>conversations,<br/>mode='generation')"]
    end
    
    subgraph "Model Inputs"
        INPUT_IDS["input_ids"]
        ATTENTION_MASK["attention_mask"]
    end
    
    subgraph "Generation"
        GENERATE["outputs = model.generate(<br/>input_ids,<br/>attention_mask,<br/>max_new_tokens)"]
    end
    
    CONVERSATIONS --> PROCESSOR_CALL
    PROCESSOR_CALL --> INPUT_IDS
    PROCESSOR_CALL --> ATTENTION_MASK
    INPUT_IDS --> GENERATE
    ATTENTION_MASK --> GENERATE
```

Processing flow at [docs/moss_tts_model_card.md:171-187]():

1. **Processor call**: `processor(batch_conversations, mode="generation")` returns tensors.
2. **Generation**: `model.generate()` autoregressively produces RVQ tokens.
3. **Output format**: Raw token IDs representing the multi-head prediction.

The `max_new_tokens` parameter controls output duration: **1 second ≈ 12.5 tokens** for most models.

**Sources**: [README.md:253-269](), [docs/moss_tts_model_card.md:171-187](), [moss_tts_delay/modeling_moss_tts.py:53-87]()

---

## Step 7: Decoding and Saving

The generated token IDs are decoded back to waveforms using the processor and saved as 24kHz audio files.

```mermaid
graph TB
    subgraph "Decoding"
        OUTPUTS["outputs<br/>(raw token IDs)"]
        DECODE["messages =<br/>processor.decode(outputs)"]
    end
    
    subgraph "Audio Extraction"
        AUDIO_CODES["message.audio_codes_list[0]"]
        WAVEFORM["audio waveform<br/>(24kHz)"]
    end
    
    subgraph "File Saving"
        SAVE["torchaudio.save(<br/>path,<br/>audio,<br/>sampling_rate)"]
    end
    
    OUTPUTS --> DECODE
    DECODE --> AUDIO_CODES
    AUDIO_CODES --> WAVEFORM
    WAVEFORM --> SAVE
```

Decoding and saving at [docs/moss_tts_model_card.md:189-193]():

| Step | Code | Purpose |
|------|------|---------|
| Decode | `processor.decode(outputs)` | Converts token IDs to `AssistantMessage` objects containing waveforms. |
| Extract | `message.audio_codes_list[0]` | Retrieves the generated waveform tensor. |
| Save | `torchaudio.save(path, audio, sr)` | Writes a standard WAV file. |

**Sources**: [README.md:271-275](), [docs/moss_tts_model_card.md:189-193](), [moss_tts_delay/processing_moss_tts.py:124-133]()

---

## Usage Summary Table

| Use Case | Input Parameter | Example |
|----------|-----------------|---------|
| **Standard TTS** | `text` | `text="Hello world"` |
| **Voice Cloning** | `reference` | `reference=["path/to/ref.wav"]` |
| **Sound Effects** | `ambient_sound` | `ambient_sound="Thunder storm"` |
| **Voice Design** | `instruction` | `instruction="A raspy old man"` |
| **Duration Control**| `tokens` | `tokens=125` (approx 10s) |

**Sources**: [docs/moss_sound_effect_model_card.md:138-143](), [docs/moss_voice_generator_model_card.md:135-141](), [docs/moss_tts_model_card.md:27-34]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/archi_delay.png](assets/archi_delay.png)
- [assets/archi_local.png](assets/archi_local.png)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



## Purpose and Scope

This document explains the high-level architecture of the MOSS-TTS system, focusing on the structural organization of the five production models, the shared audio tokenizer infrastructure, and the three architectural variants that implement different generation strategies. 

For detailed information about specific models and their capabilities, see [Models](#4). For implementation details including code components and generation pipelines, see [Implementation Guide](#5). For setup and usage instructions, see [Getting Started](#2).

## Architectural Philosophy

The MOSS-TTS Family is designed around three core principles:

1. **Unified Audio Representation**: All models share a common discrete audio interface through the MOSS-Audio-Tokenizer (Cat), enabling consistent audio quality and potential model composability across the family. [README.md:72-76]()

2. **Specialized Models for Specific Tasks**: Rather than building a single monolithic model, the system decomposes speech generation into five specialized models (MOSS-TTS, MOSS-TTSD, MOSS-VoiceGenerator, MOSS-TTS-Realtime, MOSS-SoundEffect), each optimized for distinct use cases. [README.md:81-97]()

3. **Architecture Diversity with Common Interfaces**: Three architectural variants (`MossTTSDelay`, `MossTTSLocal`, `MossTTSRealtime`) provide different performance-quality trade-offs while maintaining consistent APIs through `AutoProcessor` and `AutoModel`. [README_zh.md:99-110]()

**Sources**: [README.md:72-97](), [README_zh.md:99-110]()

## System Architecture Overview

The MOSS-TTS system consists of five production models built on three architectural variants, unified by a shared audio tokenizer:

```mermaid
graph TB
    subgraph "Five Production Models"
        TTS["MOSS-TTS<br/>8B Delay / 1.7B Local<br/>Zero-shot TTS"]
        TTSD["MOSS-TTSD-v1.0<br/>8B Delay<br/>Multi-speaker Dialogue"]
        VG["MOSS-VoiceGenerator<br/>1.7B Delay<br/>Voice Design"]
        TTSR["MOSS-TTS-Realtime<br/>1.7B Realtime<br/>Streaming TTS"]
        SE["MOSS-SoundEffect<br/>8B Delay<br/>Sound Generation"]
    end
    
    subgraph "Architectural Variants"
        DELAY["MossTTSDelay<br/>Multi-head Parallel RVQ<br/>Delay-Pattern Scheduling"]
        LOCAL["MossTTSLocal<br/>Global + Local Transformer<br/>Time-Synchronous RVQ"]
        REAL["MossTTSRealtime<br/>Hierarchical Text-Audio<br/>Multi-turn Context"]
    end
    
    subgraph "Unified Audio Foundation"
        CAT["MOSS-Audio-Tokenizer Cat<br/>1.6B Causal Transformer<br/>32-layer RVQ<br/>24kHz → 12.5Hz"]
    end
    
    TTS -->|"uses"| DELAY
    TTS -->|"uses"| LOCAL
    TTSD -->|"uses"| DELAY
    VG -->|"uses"| DELAY
    SE -->|"uses"| DELAY
    TTSR -->|"uses"| REAL
    
    DELAY -->|"encodes/decodes"| CAT
    LOCAL -->|"encodes/decodes"| CAT
    REAL -->|"encodes/decodes"| CAT
```

**Model-Architecture Mapping**:

| Model | Architecture | Size | Primary Use Case |
|-------|-------------|------|-----------------|
| MOSS-TTS | `MossTTSDelay` | 8B | Production-stable zero-shot TTS [docs/moss_tts_model_card.md:67]() |
| MOSS-TTS | `MossTTSLocal` | 1.7B | Research-grade high-metric TTS [docs/moss_tts_model_card.md:68]() |
| MOSS-TTSD-v1.0 | `MossTTSDelay` | 8B | Long-form multi-speaker dialogue [docs/moss_ttsd_model_card.md:40]() |
| MOSS-VoiceGenerator | `MossTTSDelay` | 1.7B | Text-to-voice design [docs/moss_voice_generator_model_card.md:21]() |
| MOSS-TTS-Realtime | `MossTTSRealtime` | 1.7B | Low-latency voice agents [README_zh.md:95]() |
| MOSS-SoundEffect | `MossTTSDelay` | 8B | Environmental audio generation [docs/moss_sound_effect_model_card.md:34]() |

**Sources**: [README.md:89-97](), [docs/moss_tts_model_card.md:42-69](), [docs/moss_ttsd_model_card.md:30-40]()

## The Shared Foundation: MOSS-Audio-Tokenizer (Cat)

The critical unifying component across all five models is the **MOSS-Audio-Tokenizer (Cat)**, which provides a unified discrete audio representation: [README.md:72-75]()

```mermaid
graph LR
    subgraph "Cat Tokenizer Architecture"
        INPUT["Raw Audio<br/>24kHz WAV"]
        ENCODER["Causal Transformer Encoder<br/>~800M params"]
        RVQ["32-layer RVQ<br/>Variable Bitrate"]
        DECODER["Causal Transformer Decoder<br/>~800M params"]
        OUTPUT["Reconstructed Audio<br/>24kHz WAV"]
    end
    
    INPUT -->|"encode"| ENCODER
    ENCODER -->|"quantize"| RVQ
    RVQ -->|"decode"| DECODER
    DECODER --> OUTPUT
    
    subgraph "Key Characteristics"
        CHARS["• Total: 1.6B parameters<br/>• CNN-free Transformer<br/>• 12.5Hz frame rate<br/>• 3M hours training<br/>• Causal for streaming"]
    end
```

**Technical Specifications**:

- **Architecture**: Pure Causal Transformer (no CNNs), enabling homogeneous structure.
- **Compression**: 24kHz audio → 12.5Hz frame rate (1920× temporal compression).
- **Quantization**: 32-layer Residual Vector Quantization (RVQ) supporting variable bitrates.
- **Training Scale**: 3 million hours of diverse audio (speech, sound effects, music).
- **Design Philosophy**: Native streaming support through causal architecture.

The Cat tokenizer acts as the "lingua franca" for all MOSS-TTS models. All reference audio encoding and generated audio decoding pass through this shared component. [README.md:358-368]()

**Sources**: [README.md:72-75](), [README.md:358-368]()

## Layered Architecture

The system implements a five-layer architecture stack:

```mermaid
graph TB
    subgraph "Layer 1: Application Layer"
        DEMOS["Gradio Web Demos<br/>moss_tts_app.py<br/>moss_ttsd_app.py"]
        SCRIPTS["CLI Scripts<br/>Batch Processing"]
    end
    
    subgraph "Layer 2: Model Interface Layer"
        AUTOPROC["AutoProcessor<br/>from_pretrained()<br/>build_user_message()"]
        AUTOMODEL["AutoModel<br/>from_pretrained()<br/>generate()"]
    end
    
    subgraph "Layer 3: Model Architecture Layer"
        DELAY_IMPL["MossTTSDelayModel<br/>MossTTSDelayProcessor"]
        LOCAL_IMPL["MossTTSLocalModel<br/>MossTTSLocalProcessor"]
        REAL_IMPL["MossTTSRealtimeModel<br/>MossTTSRealtimeProcessor"]
    end
    
    subgraph "Layer 4: Audio Foundation Layer"
        TOKENIZER["MOSS-Audio-Tokenizer<br/>processor.audio_tokenizer<br/>encode() / decode()"]
    end
    
    subgraph "Layer 5: Framework Layer"
        PYTORCH["PyTorch<br/>torch.nn.Module"]
        TRANSFORMERS["Transformers<br/>PreTrainedModel"]
    end
    
    DEMOS --> AUTOPROC
    AUTOPROC --> DELAY_IMPL
    AUTOPROC --> LOCAL_IMPL
    AUTOPROC --> REAL_IMPL
    
    AUTOMODEL --> DELAY_IMPL
    AUTOMODEL --> LOCAL_IMPL
    AUTOMODEL --> REAL_IMPL
    
    DELAY_IMPL --> TOKENIZER
    LOCAL_IMPL --> TOKENIZER
    REAL_IMPL --> TOKENIZER
```

**Layer Responsibilities**:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Application** | User-facing interfaces | Gradio demos, CLI scripts |
| **Model Interface** | Unified API abstraction | `AutoProcessor`, `AutoModel` [docs/moss_tts_model_card.md:129-130]() |
| **Model Architecture** | Generation logic | `MossTTSDelayModel`, `MossTTSLocalModel`, `MossTTSRealtimeModel` |
| **Audio Foundation** | Discrete audio representation | `MOSS-Audio-Tokenizer` (Cat) [README.md:72]() |
| **Framework** | Computational substrate | PyTorch, Transformers [docs/moss_tts_model_card.md:92-94]() |

**Sources**: [docs/moss_tts_model_card.md:129-132](), [README.md:72-101]()

## Three Architectural Variants

The MOSS-TTS Family implements three distinct architectural patterns, each optimized for different scenarios: [README_zh.md:101-110]()

### Architectural Comparison

| Architecture | Core Mechanism | Models Using | Primary Optimization |
|--------------|---------------|--------------|---------------------|
| `MossTTSDelay` | Multi-head parallel RVQ prediction with delay-pattern scheduling | MOSS-TTS, MOSS-TTSD, MOSS-VoiceGenerator, MOSS-SoundEffect | Production stability, long-context handling |
| `MossTTSLocal` | Global Transformer + Local Transformer with time-synchronous RVQ | MOSS-TTS | Objective metrics, variable bitrate |
| `MossTTSRealtime` | Hierarchical text-audio inputs with KV cache reuse | MOSS-TTS-Realtime | Low-latency streaming, multi-turn context |

```mermaid
graph TB
    subgraph "MossTTSDelay"
        D_BACKBONE["Transformer Backbone"]
        D_HEADS["(n_vq + 1) Parallel Heads"]
        D_DELAY["Delay Scheduling<br/>Multi-codebook Tokens"]
        
        D_BACKBONE --> D_HEADS
        D_HEADS --> D_DELAY
    end
    
    subgraph "MossTTSLocal"
        L_GLOBAL["Global Transformer<br/>Qwen3-1.7B"]
        L_LOCAL["Local Transformer<br/>Token Block per Step"]
        
        L_GLOBAL --> L_LOCAL
    end
    
    subgraph "MossTTSRealtime"
        R_HIER["Hierarchical Text-Audio Input"]
        R_CACHE["KV Cache Reuse<br/>Multi-turn Context"]
        R_STREAM["Low-latency Streaming"]
        
        R_HIER --> R_CACHE
        R_CACHE --> R_STREAM
    end
```

**Design Rationale**:

- **MossTTSDelay**: The production workhorse. It uses a single backbone with multiple heads and delay scheduling for multi-codebook audio tokens, ensuring strong long-context stability. [docs/moss_tts_model_card.md:42-45]()
- **MossTTSLocal**: Separates global context modeling from local token emission. It is streaming-friendly with simpler alignment and excels on objective benchmarks. [docs/moss_tts_model_card.md:47-50]()
- **MossTTSRealtime**: Purpose-built for conversational AI. It models multi-turn context by processing historical text and audio signals to maintain coherence and identity consistency. [README.md:92-95]()

For detailed architecture specifications, see [Architecture Variants](#3.3).

**Sources**: [docs/moss_tts_model_card.md:42-50](), [README.md:92-95](), [README_zh.md:101-110]()

## Component Interaction Flow

The following diagram illustrates how system entities interact during the generation process:

```mermaid
sequenceDiagram
    participant P as "MossTTSDelayProcessor"
    participant T as "MOSS-Audio-Tokenizer (Cat)"
    participant M as "MossTTSDelayModel"
    
    Note over P,T: Audio Encoding Phase
    P->>T: encode_audios_from_wav(ref_audio)
    T-->>P: audio_codes [32, T]
    P->>P: apply_delay_pattern(audio_codes)
    
    Note over P,M: Generation Phase
    P->>M: input_ids (Text + Padded Audio)
    M->>M: backbone.forward()
    M->>M: multi_head_prediction()
    M-->>P: generated_codes
    
    Note over P,T: Audio Decoding Phase
    P->>P: apply_de_delay_pattern(generated_codes)
    P->>T: decode(audio_codes)
    T-->>P: raw_waveform (24kHz)
```

**Key Interaction Points**:

1. **Audio Encoding**: `AutoProcessor` uses the internal tokenizer to convert reference waveforms into discrete RVQ codes. [docs/moss_ttsd_model_card.md:132]()
2. **Delay Pattern**: For `MossTTSDelay` models, codes are time-shifted using a delay pattern before being fed into the transformer. [docs/moss_tts_model_card.md:44]()
3. **Model Generation**: The `generate()` method handles the autoregressive loop, predicting multiple RVQ layers in parallel. [docs/moss_tts_model_card.md:123-127]()
4. **Audio Decoding**: Predicted codes are shifted back and decoded by the Cat tokenizer into 24kHz audio. [docs/moss_tts_model_card.md:129-133]()

**Sources**: [docs/moss_tts_model_card.md:123-133](), [docs/moss_ttsd_model_card.md:132](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:44-53]()

## Summary

The MOSS-TTS architecture provides a robust, modular framework for diverse audio generation tasks. By unifying the audio representation layer (Cat) while allowing for specialized backbone architectures (Delay, Local, Realtime), the system balances production stability with research flexibility.

For details on the individual sub-topics, see:
- [System Overview](#3.1) — Details on the five production models.
- [MOSS-Audio-Tokenizer (Cat)](#3.2) — Technical details of the 1.6B parameter foundation.
- [Architecture Variants](#3.3) — Deep dive into Delay, Local, and Realtime patterns.

**Sources**: [README.md:1-100](), [README_zh.md:1-110]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This document describes the MOSS-TTS Family architecture at a systems level, explaining how five specialized production models form a unified speech and sound generation ecosystem. For detailed architecture of individual variants, see sections [3.3.1]() (MossTTSDelay), [3.3.2]() (MossTTSLocal), and [3.3.3]() (MossTTSRealtime). For model-specific usage and capabilities, see section [4]().

## Family Architecture Principle

The MOSS-TTS Family implements a **specialized models, unified foundation** architecture pattern. Rather than building a single monolithic TTS system, the codebase provides five production-ready models, each optimized for specific use cases, while sharing a common audio tokenization layer. This design enables:

- **Independent operation**: Each model can be loaded and used standalone.
- **Composable pipelines**: Models can be chained (e.g., `MOSS-VoiceGenerator` → `MOSS-TTS`).
- **Consistent audio representation**: All models operate in the same discrete token space via the shared `Cat` tokenizer.
- **Unified API surface**: All models expose the same `AutoProcessor` + `AutoModel` interface.

## The Five Production Models

The MOSS-TTS Family consists of five models, each targeting distinct production requirements:

### System Component Diagram
```mermaid
graph TB
    subgraph Family["MOSS-TTS Family<br/>(github.com/OpenMOSS/MOSS-TTS)"]
        CORE["Unified Audio Foundation<br/>MOSS-Audio-Tokenizer (Cat)<br/>1.6B params, 32-layer RVQ"]
    end
    
    subgraph Models["Five Production Models"]
        TTS["MOSS-TTS<br/>General-purpose TTS<br/>Zero-shot voice cloning"]
        TTSD["MOSS-TTSD-v1.0<br/>Multi-speaker dialogue<br/>Up to 60 min continuous"]
        VG["MOSS-VoiceGenerator<br/>Voice design from text<br/>No reference audio needed"]
        TTSR["MOSS-TTS-Realtime<br/>Streaming synthesis<br/>Multi-turn context aware"]
        SE["MOSS-SoundEffect<br/>Environmental sound FX<br/>Controllable duration"]
    end
    
    subgraph Arch["Three Architecture Variants"]
        DELAY["MossTTSDelay<br/>moss_tts_delay/"]
        LOCAL["MossTTSLocal<br/>moss_tts_local/"]
        REAL["MossTTSRealtime<br/>moss_tts_realtime/"]
    end
    
    TTS -->|"8B variant"| DELAY
    TTS -->|"1.7B variant"| LOCAL
    TTSD --> DELAY
    VG --> DELAY
    SE --> DELAY
    TTSR --> REAL
    
    DELAY --> CORE
    LOCAL --> CORE
    REAL --> CORE
```

**Model-Architecture-Code Mapping:**

| Model | Primary Use Case | Architecture | Size | Model ID (Hugging Face) | Code Path |
|-------|-----------------|--------------|------|------------------------|-----------|
| **MOSS-TTS** | General-purpose TTS, voice cloning | `MossTTSDelay` | 8B | `OpenMOSS-Team/MOSS-TTS` | [moss_tts_delay/]() |
| **MOSS-TTS** | Lightweight, variable bitrate | `MossTTSLocal` | 1.7B | `OpenMOSS-Team/MOSS-TTS-Local-Transformer` | [moss_tts_local/]() |
| **MOSS-TTSD-v1.0** | Multi-speaker dialogue, podcasts | `MossTTSDelay` | 8B | `OpenMOSS-Team/MOSS-TTSD-v1.0` | [moss_tts_delay/]() |
| **MOSS-VoiceGenerator** | Voice design without reference | `MossTTSDelay` | 1.7B | `OpenMOSS-Team/MOSS-VoiceGenerator` | [moss_tts_delay/]() |
| **MOSS-TTS-Realtime** | Real-time voice agents | `MossTTSRealtime` | 1.7B | `OpenMOSS-Team/MOSS-TTS-Realtime` | [moss_tts_realtime/]() |
| **MOSS-SoundEffect** | Environmental sound generation | `MossTTSDelay` | 8B | `OpenMOSS-Team/MOSS-SoundEffect` | [moss_tts_delay/]() |

Sources: [README.md:81-110](), [README_zh.md:84-110](), [docs/moss_tts_model_card.md:63-69]()

### Model Selection Decision Flow
```mermaid
graph TD
    START["User Requirement"]
    
    START --> Q1{"Primary Task?"}
    
    Q1 -->|"General TTS + Voice Cloning"| TTS_CHOICE["MOSS-TTS"]
    Q1 -->|"Multi-speaker Dialogue"| TTSD["MOSS-TTSD-v1.0<br/>MossTTSDelayModel"]
    Q1 -->|"Voice Design (no reference)"| VG["MOSS-VoiceGenerator<br/>MossTTSDelayModel"]
    Q1 -->|"Real-time Agent"| TTSR["MOSS-TTS-Realtime<br/>MossTTSRealtimeModel"]
    Q1 -->|"Sound Effects"| SE["MOSS-SoundEffect<br/>MossTTSDelayModel"]
    
    TTS_CHOICE --> Q2{"Priority?"}
    Q2 -->|"Production Stability"| TTS_DELAY["MOSS-TTS 8B<br/>MossTTSDelayModel<br/>OpenMOSS-Team/MOSS-TTS"]
    Q2 -->|"Variable Bitrate / Research"| TTS_LOCAL["MOSS-TTS-Local 1.7B<br/>MossTTSLocalModel<br/>OpenMOSS-Team/MOSS-TTS-Local-Transformer"]
    
    TTS_DELAY --> LOAD["AutoModel.from_pretrained()"]
    TTS_LOCAL --> LOAD
    TTSD --> LOAD
    VG --> LOAD
    TTSR --> LOAD
    SE --> LOAD
```

Sources: [README.md:87-97](), [docs/moss_tts_model_card.md:42-55]()

## Unified Audio Foundation: MOSS-Audio-Tokenizer (Cat)

The **critical unifying component** across all five models is the MOSS-Audio-Tokenizer, based on the `Cat` (**C**ausal **A**udio **T**okenizer with **T**ransformer) architecture. `Cat` serves as the discrete audio interface that enables all models to operate in a shared token space.

### Cat Architecture Characteristics
```mermaid
graph LR
    subgraph Input["Input Audio"]
        WAV["24kHz Waveform<br/>(torch.Tensor)"]
    end
    
    subgraph Cat["MOSS-Audio-Tokenizer (Cat)<br/>1.6B parameters"]
        ENC["CausalTransformerEncoder<br/>Causal Transformer blocks<br/>CNN-free architecture"]
        RVQ["32-layer RVQ<br/>Residual Vector Quantization<br/>Variable bitrate: 0.125-4 kbps"]
        DEC["CausalTransformerDecoder<br/>Causal Transformer blocks<br/>Waveform reconstruction"]
    end
    
    subgraph Output["Discrete Tokens"]
        TOKENS["12.5Hz frame rate<br/>[B, T, 32] audio codes<br/>T = duration_sec * 12.5"]
    end
    
    WAV --> ENC
    ENC --> RVQ
    RVQ --> TOKENS
    TOKENS --> DEC
    DEC --> WAV
```

**Key Technical Properties:**
- **Compression ratio**: 24,000 Hz → 12.5 Hz (1920:1 temporal compression).
- **Token structure**: 32 RVQ layers per frame, each layer quantized to one of 32,768 codebook entries.
- **Bitrate flexibility**: Models can use 1-32 RVQ layers for variable quality/bitrate tradeoffs.
- **Training scale**: 3 million hours of diverse audio (speech, sound effects, music).
- **Architecture**: Pure Causal Transformer blocks (no CNNs), enabling streaming inference.

The tokenizer is accessed by all models through `processor.audio_tokenizer`:
```python
# Example: processor initialization loads the shared tokenizer
processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True,
)
processor.audio_tokenizer = processor.audio_tokenizer.to(device)
```

Sources: [README.md:72-78](), [README_zh.md:74-77]()

## Three Architecture Variants

While all models share the `Cat` tokenizer, they implement three distinct transformer architectures optimized for different performance characteristics:

### Architecture Variant Overview
```mermaid
graph TB
    subgraph DELAY["MossTTSDelay Architecture"]
        DELAY_DESC["Multi-head Parallel RVQ Prediction<br/>Delay-Pattern Scheduling<br/>Production-optimized for stability"]
        DELAY_MODELS["Used by:<br/>• MOSS-TTS (8B)<br/>• MOSS-TTSD-v1.0 (8B)<br/>• MOSS-VoiceGenerator (1.7B)<br/>• MOSS-SoundEffect (8B)"]
    end
    
    subgraph LOCAL["MossTTSLocal Architecture"]
        LOCAL_DESC["Global + Local Transformer<br/>Time-Synchronous RVQ Blocks<br/>Progressive Sequence Dropout"]
        LOCAL_MODELS["Used by:<br/>• MOSS-TTS-Local (1.7B)"]
    end
    
    subgraph REAL["MossTTSRealtime Architecture"]
        REAL_DESC["Hierarchical Text-Audio Inputs<br/>Multi-turn Context Modeling<br/>KV Cache Reuse"]
        REAL_MODELS["Used by:<br/>• MOSS-TTS-Realtime (1.7B)"]
    end
    
    DELAY_DESC --> DELAY_MODELS
    LOCAL_DESC --> LOCAL_MODELS
    REAL_DESC --> REAL_MODELS
```

**Architecture Code Mapping:**

| Architecture | Core Model Class | Processor Class | Primary Feature | Used By |
|--------------|-----------------|-----------------|----------------|---------|
| `MossTTSDelay` | `MossTTSDelayModel` | `MossTTSDelayProcessor` | Multi-head parallel RVQ with delay patterns | 4 models |
| `MossTTSLocal` | `MossTTSLocalModel` | `MossTTSLocalProcessor` | Global-then-local transformer hierarchy | 1 model |
| `MossTTSRealtime` | `MossTTSRealtimeModel` | `MossTTSRealtimeProcessor` | Streaming with multi-turn context | 1 model |

Sources: [README.md:99-110](), [README_zh.md:99-110](), [docs/moss_tts_model_card.md:42-55]()

### Architecture Comparison

| Aspect | MossTTSDelay | MossTTSLocal | MossTTSRealtime |
|--------|--------------|--------------|-----------------|
| **RVQ Strategy** | Delay pattern (time-shifted prediction) | Time-synchronous (coarse-to-fine) | Hierarchical with context |
| **Primary Goal** | Long-context stability, production speed | Variable bitrate, research metrics | Low-latency streaming |
| **Context Window** | Very long (stable over 60+ min) | Standard | Multi-turn with KV reuse |
| **Generation Mode** | Non-streaming (full utterance) | Non-streaming or streaming | Streaming only |
| **Typical Use** | Audiobooks, dialogue, narration | Research, quality benchmarks | Real-time voice agents |

Sources: [README.md:106-110](), [README_zh.md:106-110](), [docs/moss_tts_model_card.md:42-55]()

## Layered System Architecture

The system implements a clear separation of concerns across four layers:

### Code Entity Space Mapping
```mermaid
graph TB
    subgraph Layer4["Application Layer"]
        DEMO["Gradio Demos<br/>moss_tts_app.py<br/>moss_ttsd_app.py<br/>moss_voice_generator_app.py<br/>moss_sound_effect_app.py"]
        CLI["CLI Scripts<br/>clis/"]
        API_USER["End-user Applications<br/>via transformers API"]
    end
    
    subgraph Layer3["Model Interface Layer"]
        PROC["AutoProcessor<br/>• build_user_message()<br/>• build_assistant_message()<br/>• encode/decode audio"]
        MODEL["AutoModel<br/>• from_pretrained()<br/>• generate()<br/>• forward()"]
    end
    
    subgraph Layer2["Model Implementation Layer"]
        DELAY_IMPL["MossTTSDelayModel<br/>MossTTSDelayProcessor<br/>moss_tts_delay/"]
        LOCAL_IMPL["MossTTSLocalModel<br/>MossTTSLocalProcessor<br/>moss_tts_local/"]
        REAL_IMPL["MossTTSRealtimeModel<br/>MossTTSRealtimeProcessor<br/>moss_tts_realtime/"]
    end
    
    subgraph Layer1["Audio Foundation Layer"]
        CAT["MOSS-Audio-Tokenizer (Cat)<br/>processor.audio_tokenizer<br/>encode(): audio → tokens<br/>decode(): tokens → audio"]
    end
    
    DEMO --> PROC
    CLI --> PROC
    API_USER --> MODEL
    
    PROC --> DELAY_IMPL
    PROC --> LOCAL_IMPL
    PROC --> REAL_IMPL
    
    MODEL --> DELAY_IMPL
    MODEL --> LOCAL_IMPL
    MODEL --> REAL_IMPL
    
    DELAY_IMPL --> CAT
    LOCAL_IMPL --> CAT
    REAL_IMPL --> CAT
```

Sources: [docs/moss_tts_model_card.md:129-134](), [docs/moss_ttsd_model_card.md:91-103](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-30]()

### Layer Responsibilities

**Layer 4 - Application Layer:**
- Entry points for users (Gradio UIs, CLI tools).
- Example code paths: `clis/moss_tts_app.py`, `clis/moss_ttsd_app.py`.

**Layer 3 - Model Interface Layer:**
- `AutoProcessor`: Handles text tokenization, audio encoding/decoding, conversation building.
- `AutoModel`: Provides unified loading and generation interface.
- Abstracts architecture differences from end users.

**Layer 2 - Model Implementation Layer:**
- Architecture-specific implementations (`MossTTSDelayModel`, `MossTTSLocalModel`, `MossTTSRealtimeModel`).
- Forward pass logic, attention mechanisms, generation loops.
- Code paths: `moss_tts_delay/`, `moss_tts_local/`, `moss_tts_realtime/`.

**Layer 1 - Audio Foundation Layer:**
- Shared `Cat` tokenizer for all models.
- Bidirectional transformation between waveforms and discrete tokens.
- Consistent 24kHz audio, 12.5Hz token rate across entire family.

Sources: [docs/moss_tts_model_card.md:129-134](), [docs/moss_ttsd_model_card.md:91-103]()

## Model Independence and Composition

### Independent Operation

Each model is self-contained and can be used standalone:
```python
# Example: Loading any model independently
from transformers import AutoProcessor, AutoModel

# Works identically for all five models
processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",  # or MOSS-TTSD-v1.0, MOSS-VoiceGenerator, etc.
    trust_remote_code=True,
)
model = AutoModel.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
).to("cuda")

# All models expose the same generate() interface
outputs = model.generate(input_ids=..., attention_mask=...)
```

### Composable Pipelines

Models can be chained to create sophisticated workflows:
```mermaid
graph LR
    subgraph Pipeline1["Voice Design + TTS Pipeline"]
        VG_STEP["MOSS-VoiceGenerator<br/>Design voice from text instruction"]
        TTS_STEP["MOSS-TTS<br/>Use designed voice for synthesis"]
        VG_STEP --> TTS_STEP
    end
    
    subgraph Pipeline2["Dialogue + Real-time Pipeline"]
        TTSD_STEP["MOSS-TTSD-v1.0<br/>Generate multi-speaker dialogue"]
        TTSR_STEP["MOSS-TTS-Realtime<br/>Stream dialogue in real-time"]
        TTSD_STEP --> TTSR_STEP
    end
    
    subgraph Pipeline3["Content Creation Pipeline"]
        TTS_STEP2["MOSS-TTS<br/>Generate narration"]
        SE_STEP["MOSS-SoundEffect<br/>Add environmental audio"]
        TTS_STEP2 --> SE_STEP
    end
```

**Example composition workflow:**
1. Use **MOSS-VoiceGenerator** to create a voice from description (e.g., "young female speaker with energetic tone").
2. Extract the generated audio as reference.
3. Pass reference audio to **MOSS-TTS** or **MOSS-TTSD** for content synthesis.
4. Result: Full control over voice characteristics without needing real reference audio.

Sources: [docs/moss_voice_generator_model_card.md:11-12](), [docs/moss_sound_effect_model_card.md:27-29]()

## Multi-Language Support Architecture

Three models support 20 languages directly: `MOSS-TTS`, `MOSS-TTSD`, and `MOSS-TTS-Realtime`. The language support is built into the models through multilingual training on the `Cat` tokenizer.

**Language Coverage:**
- **East Asian**: Chinese (zh), Japanese (ja), Korean (ko)
- **Western European**: English (en), German (de), Spanish (es), French (fr), Italian (it), Portuguese (pt)
- **Eastern European**: Russian (ru), Polish (pl), Czech (cs), Hungarian (hu)
- **Scandinavian**: Danish (da), Swedish (sv)
- **Mediterranean**: Greek (el)
- **Middle Eastern**: Arabic (ar), Hebrew (he), Persian (fa), Turkish (tr)

**Model-Specific Language Support:**

| Model | Language Support | Input Modalities |
|-------|-----------------|------------------|
| **MOSS-TTS** | 20 languages, code-switching | Native text, Pinyin, IPA, mixed |
| **MOSS-TTSD** | 20 languages, multi-speaker | Native text |
| **MOSS-TTS-Realtime** | 20 languages, multi-turn | Native text |
| **MOSS-VoiceGenerator** | Language-agnostic | Text descriptions (voice characteristics) |
| **MOSS-SoundEffect** | Language-agnostic | Text descriptions (environmental audio) |

Sources: [README.md:89-96](), [docs/moss_tts_model_card.md:28-34](), [docs/moss_ttsd_model_card.md:28-29]()

---

# Page: MOSS-Audio-Tokenizer (Cat)

# MOSS-Audio-Tokenizer (Cat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/llama_cpp/conversion/README.md](moss_tts_delay/llama_cpp/conversion/README.md)
- [moss_tts_delay/llama_cpp/conversion/README_zh.md](moss_tts_delay/llama_cpp/conversion/README_zh.md)
- [moss_tts_delay/llama_cpp/conversion/extract_weights.py](moss_tts_delay/llama_cpp/conversion/extract_weights.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



**Purpose**: This document provides a comprehensive technical overview of the MOSS-Audio-Tokenizer (Cat), the unified discrete audio interface that serves as the audio encoding/decoding backbone for all five models in the MOSS-TTS Family. It explains the 1.6B parameter Transformer-based architecture, the 32-layer Residual Vector Quantization (RVQ) mechanism, and its integration into the generation pipeline.

---

## Overview

The **MOSS-Audio-Tokenizer**, based on the **Cat** (**C**ausal **A**udio **T**okenizer with **T**ransformer) architecture, is a 1.6-billion-parameter audio codec that provides a consistent discrete audio representation across the entire MOSS-TTS ecosystem. Unlike traditional audio codecs that rely on convolutional neural networks, Cat is a "CNN-free" homogeneous tokenizer built entirely from Causal Transformer blocks.

**Key Characteristics**:
- **Parameter Count**: 1.6 billion parameters [README.md:364]()
- **Architecture**: Pure Causal Transformer blocks (encoder + 32-layer RVQ + decoder) [README.md:365]()
- **Compression**: 24kHz audio → 12.5Hz discrete token stream (1,920× time compression) [README.md:365]()
- **Bitrate Range**: Variable from 0.125 kbps to 4 kbps [README.md:365]()
- **Training Data**: 3 million hours of diverse audio (speech, sound effects, music) [README.md:366]()
- **Sampling Rate**: 24kHz native [README.md:365]()
- **Frame Rate**: 12.5Hz (80ms per frame) [README.md:365]()

The tokenizer acts as a shared foundation that enables consistent audio quality and allows potential model composability across MOSS-TTS, MOSS-TTSD, MOSS-VoiceGenerator, MOSS-SoundEffect, and MOSS-TTS-Realtime.

**Sources**: [README.md:358-368](), [README_zh.md:370-377]()

---

## Role in the MOSS-TTS Ecosystem

Cat serves as the **unified discrete bridge** between continuous audio waveforms and the discrete token space that all MOSS-TTS models operate in. Every model in the family relies on Cat for both encoding reference audio (during voice cloning or continuation) and decoding generated tokens back to waveforms.

### System Data Flow

The following diagram illustrates how `CatAudioTokenizer` interfaces with the broader system, specifically through the `AutoProcessor` and the various generation models.

```mermaid
graph TB
    subgraph "Audio Domain"
        RAW["Raw Audio Waveform<br/>24kHz PCM"]
        OUT["Reconstructed Audio<br/>24kHz Waveform"]
    end
    
    subgraph "MOSS-Audio-Tokenizer (Cat)"
        ENC["Causal Transformer Encoder<br/>1.6B params"]
        RVQ["32-layer RVQ<br/>Variable bitrate<br/>0.125-4 kbps"]
        DEC["Causal Transformer Decoder<br/>Reconstruction"]
    end
    
    subgraph "Discrete Token Domain"
        CODES["Audio Codes<br/>Shape: [batch, time, rvq_layers]<br/>Frame rate: 12.5Hz"]
    end
    
    subgraph "TTS Models"
        TTS_MODELS["MOSS-TTS<br/>MOSS-TTSD<br/>MOSS-VoiceGenerator<br/>MOSS-SoundEffect<br/>MOSS-TTS-Realtime"]
    end
    
    RAW --> ENC
    ENC --> RVQ
    RVQ --> CODES
    
    CODES --> TTS_MODELS
    TTS_MODELS --> CODES
    
    CODES --> DEC
    DEC --> OUT
```

**Integration Points**:

1. **Reference Audio Encoding**: When users provide reference audio for voice cloning, `processor.encode_audios_from_wav` [docs/moss_ttsd_model_card.md:132]() uses Cat to encode it into discrete tokens.
2. **Generated Audio Decoding**: After the TTS model generates discrete audio codes, `processor.decode` [docs/moss_tts_model_card.md:271]() converts them back to continuous waveforms.
3. **Continuation Mode**: For long-form generation in MOSS-TTSD [docs/moss_ttsd_model_card.md:50](), previously generated audio is re-encoded through Cat and used as context.

**Sources**: [README.md:364](), [README.md:215](), [docs/moss_ttsd_model_card.md:50](), [docs/moss_ttsd_model_card.md:132]()

---

## Architecture

### CNN-Free Causal Transformer Design

Unlike traditional audio codecs (e.g., EnCodec, SoundStream) that use convolutional encoders/decoders, Cat employs a pure Transformer architecture. This design choice provides several advantages:

- **Scalability**: Transformer blocks scale more predictably with model size.
- **Streaming-Native**: Causal attention naturally supports streaming inference, as seen in the `MossTTSRealtime` implementation [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:53]().
- **Long-Range Dependencies**: Self-attention captures temporal dependencies across longer time spans.

### 32-Layer Residual Vector Quantization (RVQ)

The RVQ module implements a hierarchical quantization scheme where each layer refines the representation. The `n_vq` parameter in the model configuration typically defaults to 32 [moss_tts_delay/llama_cpp/conversion/extract_weights.py:102]().

- **Layer 1** (coarsest): Captures primary acoustic structure, prosody, speaker identity.
- **Layers 2-8**: Capture phonetic content, pitch contours, energy.
- **Layers 9-16**: Capture fine-grained spectral details.
- **Layers 17-32** (finest): Capture high-frequency detail and room acoustics.

**Variable Bitrate Support**: By decoding with fewer RVQ layers, the effective bitrate can be reduced. For instance, the `MossTTSRealtimeProcessor` allows specifying `channels=16` [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:40]() to operate at a lower bitrate.

**Sources**: [README.md:365-366](), [moss_tts_delay/llama_cpp/conversion/extract_weights.py:102](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:40-49]()

---

## Compression Pipeline

### Encoding Process

The encoding pipeline transforms raw audio into discrete codes:

1. **Input Processing**: 24kHz audio waveform is normalized.
2. **Causal Encoding**: Transformer encoder processes audio patches autoregressively.
3. **RVQ Quantization**: Hidden states pass through RVQ layers, producing discrete codes.
4. **Output**: Discrete codes with shape `[batch_size, time_frames, 32]` where `time_frames = audio_duration_seconds * 12.5` [docs/moss_sound_effect_model_card.md:142]().

**Example**: A 1-second audio clip produces ~12.5 tokens [docs/moss_sound_effect_model_card.md:142]().

### Decoding Process

The decoding pipeline reconstructs audio from discrete codes:

1. **Codebook Lookup**: Discrete codes are mapped to continuous embeddings via learned codebooks.
2. **Residual Summation**: Embeddings from RVQ layers are summed to produce decoder input.
3. **Causal Decoding**: Transformer decoder processes embeddings.
4. **Projection**: Decoder outputs are projected to waveform space at the target sampling rate (e.g., 24kHz) [docs/moss_ttsd_model_card.md:117]().

**Sources**: [README.md:365-367](), [docs/moss_sound_effect_model_card.md:142](), [docs/moss_ttsd_model_card.md:117]()

---

## Training

### Data and Objectives

Cat is trained from scratch on **3 million hours** of diverse audio data [README.md:366]().

- **Data Composition**: Speech (~60%), Music (~20%), and Sound Effects (~20%) [README.md:366]().
- **Training Objective**: Combines reconstruction loss, multi-scale spectral loss, perceptual loss, and adversarial loss to ensure high-fidelity and naturalness [README.md:367]().

**Sources**: [README.md:366-367](), [README_zh.md:376]()

---

## Performance and Evaluation

MOSS-Audio-Tokenizer achieves state-of-the-art reconstruction quality. Evaluation on LibriSpeech test-clean subset shows leading performance in:

| Metric | Description |
|--------|-------------|
| **SIM** | Speaker similarity (WavLM cosine) |
| **STOI** | Short-Time Objective Intelligibility |
| **PESQ-NB/WB** | Perceptual Evaluation of Speech Quality |

**Bitrate Performance**:
- **4 kbps (32 layers)**: Near-transparent reconstruction [README.md:383]().
- **2 kbps (16 layers)**: High-quality speech with minimal artifacts [README.md:384]().

**Sources**: [README.md:383-388](), [README_zh.md:393-399]()

---

## Usage in MOSS-TTS

### Integration via AutoProcessor

All MOSS-TTS models access Cat through the `AutoProcessor` interface. The tokenizer is loaded automatically when instantiating the processor [docs/moss_tts_model_card.md:129-132]().

```python
processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True,
)
# Move tokenizer to GPU for faster encoding/decoding
processor.audio_tokenizer = processor.audio_tokenizer.to(device)
```

### Weight Extraction for llama.cpp

For deployment via `llama.cpp`, the tokenizer's embedding tables and heads are extracted into `.npy` files [moss_tts_delay/llama_cpp/conversion/extract_weights.py:92-95]().

```bash
python moss_tts_delay/llama_cpp/conversion/extract_weights.py \
    --model OpenMOSS-Team/MOSS-TTS \
    --output weights/extracted
```

This splits the weights into:
- `embeddings/emb_ext_*.npy`: Audio embedding codebooks [moss_tts_delay/llama_cpp/conversion/extract_weights.py:158]().
- `lm_heads/lm_head_audio_*.npy`: Audio LM heads [moss_tts_delay/llama_cpp/conversion/extract_weights.py:168]().

**Sources**: [docs/moss_tts_model_card.md:129-133](), [moss_tts_delay/llama_cpp/conversion/extract_weights.py:92-170]()

---

## Code Entity Mapping

### Key Classes and Operations

The following diagram bridges the natural language concepts of audio processing with the specific code entities in the MOSS-TTS repository.

```mermaid
graph TB
    subgraph "Processor Logic"
        PROC["AutoProcessor"]
        ENC_WAV["processor.encode_audios_from_wav()"]
        DEC_WAV["processor.decode()"]
    end
    
    subgraph "Tokenizer Component"
        TOKENIZER["processor.audio_tokenizer<br/>(CatAudioTokenizer)"]
        ENCODE["audio_tokenizer.encode()"]
        DECODE["audio_tokenizer.decode()"]
    end
    
    subgraph "Weight Extraction"
        EXTRACT["extract_weights.py"]
        EMB_EXT["emb_ext_*.npy"]
        LM_HEAD_A["lm_head_audio_*.npy"]
    end
    
    PROC --> TOKENIZER
    ENC_WAV --> ENCODE
    DEC_WAV --> DECODE
    
    EXTRACT --> EMB_EXT
    EXTRACT --> LM_HEAD_A
```

**Key Code Entities**:
- `processor.audio_tokenizer`: The instance of the Cat tokenizer [docs/moss_tts_model_card.md:133]().
- `processor.encode_audios_from_wav`: Method used to convert raw waveforms to discrete codes [docs/moss_ttsd_model_card.md:132]().
- `extract_weights.py`: Script to decompose the model for optimized backends [moss_tts_delay/llama_cpp/conversion/extract_weights.py:10]().

**Sources**: [docs/moss_tts_model_card.md:133](), [docs/moss_ttsd_model_card.md:132](), [moss_tts_delay/llama_cpp/conversion/extract_weights.py:10]()

---

# Page: Architecture Variants

# Architecture Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_tts_realtime_model_card.md](docs/moss_tts_realtime_model_card.md)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



## Purpose and Scope

This page introduces the three core architectural patterns used across the MOSS-TTS Family: **MossTTSDelay**, **MossTTSLocal**, and **MossTTSRealtime**. Each variant addresses different design priorities and use cases, sharing the same audio tokenizer foundation ([MOSS-Audio-Tokenizer (Cat)](#3.2)) but differing in their approach to RVQ code generation, context modeling, and inference characteristics.

For detailed implementation of each architecture, see:
- [MossTTSDelay](#3.3.1) - Production-optimized architecture with delay-pattern scheduling.
- [MossTTSLocal](#3.3.2) - Research-grade architecture with hierarchical transformers.
- [MossTTSRealtime](#3.3.3) - Streaming architecture for conversational AI.

For information about specific production models built on these architectures, see [Models](#4).

**Sources**: [README.md:32-45](), [README.md:81-96]()

---

## Design Philosophy

The MOSS-TTS Family employs a **multi-architecture strategy** rather than a single universal architecture. This approach recognizes that different deployment scenarios have conflicting requirements:

- **MossTTSDelay** and **MossTTSLocal** serve as **complementary research baselines** under unified training and evaluation frameworks. Delay emphasizes long-context stability, inference speed, and production readiness; Local emphasizes lightweight flexibility, state-of-the-art objective metrics, and streaming-oriented capabilities. [moss_tts_local/README.md:92-102]()

- **MossTTSRealtime** is a **capability-driven design** specifically engineered for voice agents. It models multi-turn context using both historical text and user acoustic information to deliver low-latency streaming synthesis with cross-turn coherence. [docs/moss_tts_realtime_model_card.md:2-4]()

This architectural diversity allows practitioners to select the optimal variant for their specific constraints while benefiting from the shared Cat tokenizer and common API surface.

**Sources**: [README.md:87-96](), [moss_tts_local/README.md:92-102](), [docs/moss_tts_realtime_model_card.md:8-21]()

---

## Architecture Comparison

| Architecture | Core Mechanism | RVQ Strategy | Primary Use Cases | Parameter Scales | Models Using It |
|---|---|---|---|---|---|
| `MossTTSDelay` | Multi-head parallel RVQ prediction | Delay-pattern scheduling | Production TTS, long-form synthesis, dialogue, sound effects | 1.7B - 8B | MOSS-TTS (8B), MOSS-TTSD, MOSS-VoiceGenerator, MOSS-SoundEffect |
| `MossTTSLocal` | Global + Local transformer hierarchy | Time-Synchronous RVQ blocks | Research evaluation, variable bitrate, streaming TTS | 1.7B | MOSS-TTS-Local |
| `MossTTSRealtime` | Hierarchical text-audio context | Multi-turn KV cache reuse | Real-time voice agents, conversational AI | 1.7B | MOSS-TTS-Realtime |

**Sources**: [README.md:89-96](), [moss_tts_local/README.md:25-33](), [moss_tts_local/README.md:94-100]()

---

## Architecture-to-Model Mapping

The following diagram bridges the high-level system names with their corresponding code entities and model checkpoints:

```mermaid
graph TB
    subgraph "Architecture Variants"
        DELAY["MossTTSDelay<br/>moss_tts_local/configuration_moss_tts.py"]
        LOCAL["MossTTSLocal<br/>moss_tts_local/modeling_moss_tts.py"]
        REAL["MossTTSRealtime<br/>mossttsrealtime/modeling_mossttsrealtime.py"]
    end
    
    subgraph "Production Models"
        TTS8B["MOSS-TTS 8B<br/>OpenMOSS-Team/MOSS-TTS"]
        TTS17B["MOSS-TTS-Local 1.7B<br/>OpenMOSS-Team/MOSS-TTS-Local-Transformer"]
        TTSD["MOSS-TTSD-v1.0 8B<br/>OpenMOSS-Team/MOSS-TTSD-v1.0"]
        VG["MOSS-VoiceGenerator 1.7B<br/>OpenMOSS-Team/MOSS-VoiceGenerator"]
        SE["MOSS-SoundEffect 8B<br/>OpenMOSS-Team/MOSS-SoundEffect"]
        TTSR["MOSS-TTS-Realtime 1.7B<br/>OpenMOSS-Team/MOSS-TTS-Realtime"]
    end
    
    subgraph "Model Classes"
        DELAY_MODEL["MossTTSDelayModel<br/>(Inherits from PreTrainedModel)"]
        LOCAL_MODEL["MossTTSLocalTransformer<br/>moss_tts_local/modeling_moss_tts.py:178"]
        REAL_MODEL["MossTTSRealtime<br/>mossttsrealtime/modeling_mossttsrealtime.py"]
    end
    
    subgraph "Processor Classes"
        DELAY_PROC["MossTTSDelayProcessor<br/>moss_tts_local/processing_moss_tts.py:148"]
        REAL_PROC["MossTTSRealtimeProcessor<br/>mossttsrealtime/processing_mossttsrealtime.py:25"]
    end
    
    DELAY --> DELAY_MODEL
    DELAY --> DELAY_PROC
    LOCAL --> LOCAL_MODEL
    REAL --> REAL_MODEL
    REAL --> REAL_PROC
    
    DELAY_MODEL --> TTS8B
    DELAY_MODEL --> TTSD
    DELAY_MODEL --> VG
    DELAY_MODEL --> SE
    LOCAL_MODEL --> TTS17B
    REAL_MODEL --> TTSR
```

**Sources**: [moss_tts_local/modeling_moss_tts.py:178](), [moss_tts_local/processing_moss_tts.py:148](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25](), [README.md:89-96]()

---

## Architectural Differences

### High-Level Comparison Diagram

```mermaid
graph TB
    subgraph "MossTTSDelay (Architecture A)"
        D_INPUT["UserMessage / AssistantMessage<br/>processing_moss_tts.py:54"]
        D_BACKBONE["Backbone Transformer<br/>Qwen or GPT"]
        D_HEADS["Multiple Prediction Heads<br/>Head 0, Head 1, ..., Head N"]
        D_DELAY["Delay Pattern<br/>apply_delay_pattern()"]
        D_OUTPUT["RVQ Codes<br/>32 Layers"]
        
        D_INPUT --> D_BACKBONE
        D_BACKBONE --> D_HEADS
        D_HEADS --> D_DELAY
        D_DELAY --> D_OUTPUT
    end
    
    subgraph "MossTTSLocal (Architecture B)"
        L_INPUT["Text + Reference Audio"]
        L_GLOBAL["Qwen3Model<br/>modeling_moss_tts.py:178"]
        L_LOCAL["MossTTSLocalTransformer<br/>Temporal + Depth Modeling"]
        L_SYNC["Time-Synchronous Blocks<br/>no cross-step shifting"]
        L_OUTPUT["Variable Bitrate<br/>n_vq_for_inference"]
        
        L_INPUT --> L_GLOBAL
        L_GLOBAL --> L_LOCAL
        L_LOCAL --> L_SYNC
        L_SYNC --> L_OUTPUT
    end
    
    subgraph "MossTTSRealtime"
        R_HIER["Hierarchical Input<br/>make_user_prompt()"]
        R_CACHE["KV Cache Reuse<br/>Multi-turn context"]
        R_STREAM["Streaming Generation<br/>push_text() / drain()"]
        R_OUTPUT["Low-latency Audio<br/>24kHz Cat Tokens"]
        
        R_HIER --> R_CACHE
        R_CACHE --> R_STREAM
        R_STREAM --> R_OUTPUT
    end
```

**Sources**: [moss_tts_local/README.md:11-19](), [moss_tts_local/processing_moss_tts.py:54-133](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:131-155](), [docs/moss_tts_realtime_model_card.md:2-4]()

---

## Key Characteristics

### MossTTSDelay

**Core Innovation**: Multi-head parallel RVQ prediction with delay-pattern scheduling.

- **RVQ Generation**: Predicts multiple RVQ layers in parallel using separate prediction heads.
- **Stability**: Delay pattern reduces exposure bias in autoregressive generation, improving long-context stability.
- **Implementation**: Utilizes `UserMessage` and `AssistantMessage` classes for structured prompting. [moss_tts_local/processing_moss_tts.py:54-133]()
- **Production Focus**: Optimized for throughput and reliability in production deployment (MOSS-TTS 8B, MOSS-TTSD). [README.md:89-90]()

### MossTTSLocal

**Core Innovation**: Hierarchical Global + Local transformer with time-synchronous RVQ blocks. [moss_tts_local/README.md:11-17]()

- **Two-Stage Architecture**: 
  - **Global Transformer**: Responsible for long-range dependencies and linguistic context. [moss_tts_local/README.md:16]()
  - **Local Transformer**: Models dependencies between RVQ codebook layers within a single time step. [moss_tts_local/README.md:17]()
- **Variable Bitrate**: Supports **Progressive Sequence Dropout** during training, allowing inference at different depths (e.g., `n_vq_for_inference=4`). [moss_tts_local/README.md:37-60]()
- **Objective Quality**: Achieves state-of-the-art SIM (Speaker Similarity) results on Seed-TTS-Eval. [moss_tts_local/README.md:81-87]()

### MossTTSRealtime

**Core Innovation**: Hierarchical text-audio input modeling for multi-turn context awareness. [docs/moss_tts_realtime_model_card.md:10-21]()

- **Context Modeling**: Encodes both historical dialogue text and previously generated audio tokens.
- **KV Cache Reuse**: Efficiently reuses computed key-value pairs across turns, reducing TTFB (Time To First Byte). [docs/moss_tts_realtime_model_card.md:36-45]()
- **Streaming Synthesis**: Designed for low-latency conversational voice agents. [docs/moss_tts_realtime_model_card.md:2-4]()
- **Implementation**: Uses `MossTTSRealtimeProcessor` to build interleaved prompt layouts. [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-53]()

---

## Delay Pattern Mechanism

The delay pattern is a key distinguishing feature of the `MossTTSDelay` variant. Unlike the time-synchronous approach of `MossTTSLocal`, it staggers the prediction of different RVQ layers across timesteps to improve stability.

- **Before Model**: The processor applies temporal offsets to reference audio codes.
- **After Model**: The processor removes offsets from generated codes to reconstruct the physical audio frames.
- **Benefit**: Reduces autoregressive error accumulation, improving long-form generation stability.

**Sources**: [README.md:89-90](), [moss_tts_local/README.md:94-100]()

---

## RVQ Generation Strategies

| Aspect | MossTTSDelay | MossTTSLocal | MossTTSRealtime |
|---|---|---|---|
| **RVQ Prediction** | Parallel multi-head | Sequential per-layer (Depth) | Parallel multi-head |
| **Temporal Order** | Delay-shifted | Time-synchronous blocks | Standard autoregressive |
| **Bitrate Control** | Fixed (32 layers) | Variable (4-32 layers) | Fixed (32 layers) |
| **Primary Advantage** | Long-context stability | Objective metric quality | Multi-turn coherence |

**Sources**: [moss_tts_local/README.md:11-19](), [moss_tts_local/README.md:94-100](), [docs/moss_tts_realtime_model_card.md:10-21]()

---

## Summary

The MOSS-TTS Family's multi-architecture approach provides:

1. **Production Reliability** (MossTTSDelay): Battle-tested delay-pattern scheduling for stable long-form generation.
2. **Research Excellence** (MossTTSLocal): State-of-the-art objective metrics with hierarchical transformer design and variable bitrate support.
3. **Agent-Ready** (MossTTSRealtime): Purpose-built hierarchical context modeling for low-latency conversational AI.

All three architectures share the same [MOSS-Audio-Tokenizer (Cat)](#3.2) foundation, ensuring consistent audio quality while optimizing for different deployment scenarios.

For detailed implementation of each architecture, see:
- [MossTTSDelay](#3.3.1)
- [MossTTSLocal](#3.3.2)
- [MossTTSRealtime](#3.3.3)

**Sources**: [README.md:81-96](), [moss_tts_local/README.md:92-102]()

---

# Page: MossTTSDelay

# MossTTSDelay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/README.md](moss_tts_delay/README.md)
- [moss_tts_delay/configuration_moss_tts.py](moss_tts_delay/configuration_moss_tts.py)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)

</details>



MossTTSDelay is a production-optimized architecture variant in the MOSS-TTS Family that uses **multi-head parallel RVQ prediction with delay-pattern scheduling** to generate high-fidelity speech. It serves as the backbone for four models in the family: MOSS-TTS-8B, MOSS-TTSD-v1.0, MOSS-VoiceGenerator, and MOSS-SoundEffect. This architecture prioritizes long-context stability, inference speed, and production readiness.

For information about the alternative MossTTSLocal architecture, see [3.3.2](). For the streaming-focused MossTTSRealtime architecture, see [3.3.3](). For general system architecture overview, see [3.1]().

---

## Architecture Overview

### Core Design Philosophy

MossTTSDelay implements a **delay-pattern scheduling approach** to multi-codebook audio generation. Rather than predicting all RVQ layers synchronously at each time step, the architecture staggers predictions across time steps, allowing each codebook layer to benefit from previously predicted layers in a causal manner.

**Key characteristics:**

| Property | Specification |
|----------|-------------|
| **Backbone** | Single Transformer (based on **Qwen-8B** scale) [moss_tts_delay/README.md:27]() |
| **Prediction Heads** | **33 LM Heads** (1 Main Text + 32 RVQ Heads) [moss_tts_delay/README.md:28]() |
| **Audio Tokenizer** | **Cat** (Causal Audio Tokenizer) [moss_tts_delay/README.md:29]() |
| **Frame Rate** | 12.5 Hz (1s ≈ 12.5 tokens) [moss_tts_delay/README.md:31]() |
| **Scheduling** | Delay pattern: each RVQ layer offset by 1 time step [moss_tts_delay/README.md:19]() |
| **Primary Advantage** | Inference speed & Long-context stability (up to 1 hour) [moss_tts_delay/README.md:34-75]() |

**Sources:** [moss_tts_delay/README.md:11-35](), [moss_tts_delay/modeling_moss_tts.py:159-195](), [docs/moss_tts_model_card.md:42-46]()

---

### Architectural Positioning

The diagram below illustrates how `MossTTSDelay` fits into the broader MOSS-TTS family and maps its conceptual traits to specific code entities like `Qwen3Model` and `emb_ext`.

```mermaid
graph TB
    subgraph "MOSS-TTS Architecture Variants"
        DELAY["MossTTSDelay<br/>Production-Optimized"]
        LOCAL["MossTTSLocal<br/>Research-Grade"]
    end
    
    subgraph "Code Entity Space: MossTTSDelay"
        BACKBONE["Qwen3Model<br/>(Backbone Transformer)"]
        HEADS["lm_heads<br/>(ModuleList of 33 Heads)"]
        EMB["emb_ext<br/>(ModuleList of RVQ Embeddings)"]
        DELAY_LOGIC["apply_delay_pattern()<br/>(Processor Logic)"]
    end
    
    subgraph "Models Using MossTTSDelay"
        TTS8B["MOSS-TTS 8B<br/>(General TTS)"]
        TTSD["MOSS-TTSD-v1.0<br/>(Dialogue Model)"]
        VG["MOSS-VoiceGenerator<br/>(Voice Design)"]
        SE["MOSS-SoundEffect<br/>(SFX Model)"]
    end
    
    DELAY --> BACKBONE
    DELAY --> HEADS
    DELAY --> EMB
    DELAY --> DELAY_LOGIC
    
    DELAY -.->|"implemented in"| TTS8B
    DELAY -.->|"implemented in"| TTSD
    DELAY -.->|"implemented in"| VG
    DELAY -.->|"implemented in"| SE
```

**Sources:** [docs/moss_tts_model_card.md:63-69](), [docs/moss_ttsd_model_card.md:32-41](), [docs/moss_voice_generator_model_card.md:20-21](), [docs/moss_sound_effect_model_card.md:33-34]()

---

## Delay Pattern Mechanism

### Conceptual Overview

The delay pattern is a **time-shifting schedule** for multi-layer RVQ prediction. Instead of predicting all 32 RVQ codebook indices at position `t` simultaneously, the model predicts them at staggered positions. This creates a **diagonal dependency pattern** where later RVQ layers can condition on earlier layers' predictions within the same acoustic frame.

**The Pattern Logic:**
- Head 1 predicts Layer 1 of Frame $t$.
- Head 2 predicts Layer 2 of Frame $t-1$.
- Head 3 predicts Layer 3 of Frame $t-2$.
- ... and so on.

Because the Transformer is causal, when the model predicts tokens for "Step $t$", it has already seen the tokens from "Step $t-1$" in its context. This allows Layer $k$ to effectively "see" information from Layer $k-1$ from the previous time step.

**Sources:** [moss_tts_delay/README.md:48-60]()

---

### Delay Pattern Implementation

The delay pattern is applied during preprocessing by the `MossTTSDelayProcessor`.

**Algorithm (`apply_delay_pattern`):**
The function takes audio codes of shape `[T, n_vq]` and returns delayed tokens of shape `[T + n_vq - 1, n_vq]`.

```python
# [moss_tts_delay/processing_moss_tts.py:516-525]()
@staticmethod
def apply_delay_pattern(codes: torch.Tensor, pad_code: int) -> torch.Tensor:
    delayed_tokens = torch.full(
        (codes.shape[0] + codes.shape[1] - 1, codes.shape[1]),
        pad_code,
        device=codes.device,
        dtype=codes.dtype,
    )
    for i in range(codes.shape[1]):
        delayed_tokens[i : i + codes.shape[0], i] = codes[:, i]
    return delayed_tokens
```

**Example (n_vq=4, T=3):**

| Step | RVQ 0 | RVQ 1 | RVQ 2 | RVQ 3 |
|---|---|---|---|---|
| 0 | C[0,0] | PAD | PAD | PAD |
| 1 | C[1,0] | C[0,1] | PAD | PAD |
| 2 | C[2,0] | C[1,1] | C[0,2] | PAD |
| 3 | PAD | C[2,1] | C[1,2] | C[0,3] |

**Sources:** [moss_tts_delay/processing_moss_tts.py:516-525]()

---

## Model Architecture

### MossTTSDelayModel Structure

The diagram below maps the data flow from inputs to the multi-head output projections.

```mermaid
graph TB
    subgraph "Input Space"
        INPUT["input_ids<br/>[B, S, 1+n_vq]"]
    end

    subgraph "Embedding Logic (get_input_embeddings)"
        TEXT_EMB["language_model.embed_tokens<br/>(Channel 0)"]
        VQ_EMB["emb_ext ModuleList<br/>(Channels 1 to n_vq)"]
        SUM["Additive Sum<br/>[B, S, hidden_size]"]
    end

    subgraph "Backbone"
        QWEN["Qwen3Model<br/>(Transformer Layers)"]
    end

    subgraph "Output Space (lm_heads)"
        H0["lm_heads[0]<br/>(Text Head)"]
        H1["lm_heads[1]<br/>(RVQ Layer 1)"]
        HN["lm_heads[32]<br/>(RVQ Layer 32)"]
    end

    INPUT --> TEXT_EMB
    INPUT --> VQ_EMB
    TEXT_EMB --> SUM
    VQ_EMB --> SUM
    SUM --> QWEN
    QWEN --> H0
    QWEN --> H1
    QWEN --> HN
```

**Key Code Components:**
- **`emb_ext`**: A `nn.ModuleList` of `nn.Embedding` layers, one for each of the `n_vq` audio channels. [moss_tts_delay/modeling_moss_tts.py:180-183]()
- **`lm_heads`**: A `nn.ModuleList` containing the text head (index 0) and `n_vq` audio heads. [moss_tts_delay/modeling_moss_tts.py:185-191]()
- **`language_model`**: The core `Qwen3Model` backbone. [moss_tts_delay/modeling_moss_tts.py:177]()

**Sources:** [moss_tts_delay/modeling_moss_tts.py:159-195](), [moss_tts_delay/README.md:38-45]()

---

### Embedding Combination

The model combines text and audio embeddings additively in the `get_input_embeddings` method:

```python
# [moss_tts_delay/modeling_moss_tts.py:196-213]()
def get_input_embeddings(self, input_ids: torch.LongTensor) -> torch.Tensor:
    # Channel 0 is text/semantic
    inputs_embeds = self.language_model.get_input_embeddings()(input_ids[..., 0])
    
    # Channels 1 to n_vq are RVQ codebooks
    for i, embed_layer in enumerate(self.emb_ext):
        inputs_embeds = inputs_embeds + embed_layer(input_ids[..., i + 1])
    
    return inputs_embeds
```

**Sources:** [moss_tts_delay/modeling_moss_tts.py:196-213]()

---

## Processing Pipeline

### MossTTSDelayProcessor

The processor manages the conversion between raw audio/text and the structured `input_ids` required by the model. It handles the `UserMessage` and `AssistantMessage` abstractions.

**Key Processor Functions:**
- **`build_user_message`**: Constructs a structured text prompt including references and instructions. [moss_tts_delay/processing_moss_tts.py:54-121]()
- **`encode_audios_from_wav`**: Uses the `audio_tokenizer` (Cat) to convert waveforms into discrete codes. [moss_tts_delay/processing_moss_tts.py:273-294]()
- **`decode`**: Converts model-generated token IDs back into audio waveforms via the tokenizer's `decode` method. [moss_tts_delay/processing_moss_tts.py:656-681]()

**Sources:** [moss_tts_delay/processing_moss_tts.py:148-230](), [moss_tts_delay/processing_moss_tts.py:656-681]()

---

## Generation Process

### Autoregressive Loop

The `generate()` method in `MossTTSDelayModel` implements the autoregressive sampling loop. It manages `past_key_values` for efficient inference and applies specific sampling logic for the delay pattern.

**Sampling Logic Highlights:**
1. **Text Sampling**: The model checks if it is currently in an audio segment or a text segment.
2. **Audio Sampling**: It uses `audio_lengths` and `delayed_lengths` counters to determine which RVQ heads should be sampled at the current step.
3. **Hyperparameters**: Generation uses `audio_temperature`, `audio_top_p`, and `audio_top_k` to control audio variety. [docs/moss_voice_generator_model_card.md:143-152]()

**Sources:** [moss_tts_delay/modeling_moss_tts.py:392-525](), [docs/moss_tts_model_card.md:70-75]()

---

## Loss Calculation

### Multi-Head Channel Loss

During training, the model calculates a weighted sum of losses across all prediction heads.

- **Text Loss**: Standard CrossEntropy on channel 0.
- **Audio Loss**: CrossEntropy on channels 1 through `n_vq`.
- **Weighting**: Uses `channelwise_loss_weight` to balance text vs. audio importance.

```python
# [moss_tts_delay/modeling_moss_tts.py:364-373]()
normalized_losses = all_sum_losses / token_counts_safe
sample_losses = (normalized_losses * w_tensor).sum(dim=1) / w_tensor.sum()

total_loss_per_channel = all_sum_losses.sum(dim=0)
total_tokens_per_channel = all_token_nums.sum(dim=0).float().clamp(min=1.0)
channel_losses = total_loss_per_channel / total_tokens_per_channel

loss = (channel_losses * w_tensor).sum() / w_tensor.sum()
```

**Sources:** [moss_tts_delay/modeling_moss_tts.py:309-379]()

---

## Technical Specifications

| Feature | Specification |
|:---|:---|
| **Backbone Model** | Qwen-8B scale [moss_tts_delay/README.md:27]() |
| **Prediction Heads** | 33 Parallel Heads (1 Text + 32 RVQ) [moss_tts_delay/README.md:28]() |
| **Sampling Rate** | 24,000 Hz [moss_tts_delay/README.md:30]() |
| **Codebooks** | 32 RVQ layers (10-bit each) [moss_tts_delay/README.md:32]() |
| **Generation Mode** | Parallel Autoregressive (Delay-Pattern) [moss_tts_delay/README.md:33]() |

**Sources:** [moss_tts_delay/README.md:23-35](), [moss_tts_delay/configuration_moss_tts.py:25-58]()

---

# Page: MossTTSLocal

# MossTTSLocal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/configuration_moss_tts.py](moss_tts_local/configuration_moss_tts.py)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)

</details>



This document provides a detailed technical specification of the **MossTTSLocal** architecture, one of three core architecture variants in the MOSS-TTS family. MossTTSLocal is designed for research applications, objective quality benchmarking, and scenarios requiring variable bitrate control. It achieves state-of-the-art speaker similarity metrics through a hierarchical two-stage transformer design.

**Scope**: This page covers the architecture design, generation mechanism, and implementation details of MossTTSLocal. For information about how MossTTSLocal fits into the broader MOSS-TTS ecosystem, see [System Overview](#3.1). For the alternative delay-pattern architecture used in production models, see [MossTTSDelay](#3.3.1). For practical usage examples, see [MOSS-TTS](#4.1).

---

## 1. Architecture Overview

MossTTSLocal employs a **hierarchical two-stage autoregressive framework** that separates temporal modeling from depth modeling. Unlike the delay-pattern architecture which staggers RVQ codes across time steps, MossTTSLocal performs **time-synchronous generation**: at each temporal position $t$, the model predicts all RVQ layers for that audio frame in a single block.

```mermaid
graph TB
    subgraph "Input Stage"
        TEXT["Text Input<br/>(Tokenized)"]
        REF["Reference Audio<br/>(Optional, Encoded to RVQ)"]
    end
    
    subgraph "Global Transformer Stage"
        GLOBAL["Global Transformer<br/>(Qwen3Model Backbone)<br/>Temporal Context Modeling"]
        GLOBAL_OUT["Global Latent g_t<br/>Per-frame representation"]
    end
    
    subgraph "Local Transformer Stage"
        LOCAL["MossTTSLocalTransformer<br/>(4 Blocks, Hidden=1536)<br/>Depth Modeling"]
        RVQ_LAYERS["RVQ Layer Generation<br/>Layer 1 → Layer 2 → ... → Layer K"]
    end
    
    subgraph "Audio Tokenizer"
        CAT["Cat Tokenizer Decoder<br/>32-layer RVQ<br/>12.5Hz frame rate"]
        WAVE["24kHz Waveform"]
    end
    
    TEXT --> GLOBAL
    REF --> GLOBAL
    GLOBAL --> GLOBAL_OUT
    GLOBAL_OUT --> LOCAL
    LOCAL --> RVQ_LAYERS
    RVQ_LAYERS --> CAT
    CAT --> WAVE
```

**Diagram: MossTTSLocal Two-Stage Pipeline**

The architecture consists of two cascaded transformers:

1.  **Global Transformer**: Processes the entire input sequence to model long-range dependencies, linguistic context, and global prosody. It is initialized from the **Qwen3-1.7B** backbone [moss_tts_local/README.md:27]().
2.  **Local Transformer**: Implemented as `MossTTSLocalTransformer` [moss_tts_local/modeling_moss_tts.py:178](), this lightweight module models the coarse-to-fine dependencies between RVQ codebook layers within a single time step [moss_tts_local/README.md:17]().

**Sources**: [moss_tts_local/README.md:1-19](), [moss_tts_local/modeling_moss_tts.py:178-186]()

---

## 2. Technical Specifications

| Feature | Specification |
| :--- | :--- |
| **Backbone Model** | Initialized from **Qwen3-1.7B** |
| **Depth Transformer** | 4 Transformer blocks (`local_num_layers`) |
| **Local Hidden Size** | 1536 (`local_hidden_size`) |
| **Local FFN Size** | 8960 (`local_ffn_hidden_size`) |
| **Audio Tokenizer** | **Cat** (Causal Audio Tokenizer) |
| **Sampling Rate** | 24,000 Hz |
| **Frame Rate** | 12.5 Hz (1s ≈ 12.5 tokens/blocks) |
| **Codebooks** | 32 RVQ layers (10-bit each) |
| **Generation Mode** | Purely Autoregressive (AR) |

**Sources**: [moss_tts_local/README.md:25-33](), [moss_tts_local/configuration_moss_tts.py:79-81]()

---

## 3. Time-Synchronous RVQ Generation

### 3.1 Generation Topology

MossTTSLocal generates audio using a **nested autoregressive structure**:

1.  **Temporal Autoregression**: Frame $t$ depends on all previous frames $t' < t$.
2.  **Depth Autoregression**: Within frame $t$, RVQ layer $k$ depends on the global latent $g_t$ and all preceding layers $1 \dots k-1$ [moss_tts_local/README.md:67-68]().

```mermaid
graph LR
    subgraph "Frame t-1"
        T1L1["RVQ Layer 1"]
        T1L2["RVQ Layer 2"]
        T1LK["RVQ Layer K"]
        T1L1 --> T1L2
        T1L2 -.-> T1LK
    end
    
    subgraph "Frame t"
        GT["Global Latent g_t"]
        TL1["RVQ Layer 1"]
        TL2["RVQ Layer 2"]
        TL3["RVQ Layer 3"]
        TLK["RVQ Layer K"]
        
        GT --> TL1
        TL1 --> TL2
        TL2 --> TL3
        TL3 -.-> TLK
    end
    
    subgraph "Frame t+1"
        T2L1["RVQ Layer 1"]
        T2L2["RVQ Layer 2"]
        T2LK["RVQ Layer K"]
        T2L1 --> T2L2
        T2L2 -.-> T2LK
    end
    
    T1LK -.->|"Temporal Dependency"| GT
    TLK -.->|"Temporal Dependency"| T2L1
```

**Diagram: Nested Autoregressive Dependencies**

### 3.2 Block Structure

At each temporal position $t$, the model emits a **synchronous block** $Y[t]$:
$Y[t] = [ \text{Audio Token Layer}_1, \text{Audio Token Layer}_2, \dots, \text{Audio Token Layer}_K ]$

There is **no cross-step token shifting**; all tokens in the block correspond to the same physical audio frame [moss_tts_local/README.md:71-73]().

**Sources**: [moss_tts_local/README.md:64-75]()

---

## 4. Progressive Sequence Dropout

A distinguishing feature of MossTTSLocal is its support for **Variable Bitrate Synthesis** without architectural changes [moss_tts_local/README.md:39](). This is achieved through **Progressive Sequence Dropout** during training.

### 4.1 Training Strategy

*   With probability $p$, the model randomly samples a prefix length $K \in \{1, \dots, N_q - 1\}$ [moss_tts_local/README.md:42]().
*   RVQ layers beyond $K$ are discarded, forcing the model to learn conditional generation under varying bitrates [moss_tts_local/README.md:43]().
*   This removes the train-test mismatch when decoding at reduced depths [moss_tts_local/README.md:44]().

### 4.2 Inference Control

During inference, users can explicitly control the synthesis bitrate by selecting a depth $K_{infer}$ via the `n_vq_for_inference` parameter [moss_tts_local/README.md:47-51]():

```python
outputs = model.generate(
    input_ids=input_ids,
    attention_mask=attention_mask,
    max_new_tokens=4096,
    n_vq_for_inference=4,  # or 8, 16, 32  
)
```

**Sources**: [moss_tts_local/README.md:37-60]()

---

## 5. Code Implementation

### 5.1 Core Components

The implementation relies on specialized layers to handle the hierarchical structure:

*   **MossTTSRMSNorm**: Custom RMSNorm implementation for stability [moss_tts_local/modeling_moss_tts.py:34-44]().
*   **MossTTSMLP**: An HF-style MLP adapter equivalent to Megatron's SwiGLU FFN, supporting optional pre-normalization [moss_tts_local/modeling_moss_tts.py:47-95]().
*   **MossTTSAttentionWithoutPositionalEmbedding**: A modified attention mechanism that removes positional embeddings for the local transformer, as depth layers do not have the same temporal relationship as sequences [moss_tts_local/modeling_moss_tts.py:126-176]().
*   **MossTTSLocalTransformer**: The depth transformer backbone, inheriting from `Qwen3Model` but replacing standard attention with the position-less variant [moss_tts_local/modeling_moss_tts.py:178-186]().

```mermaid
graph TB
    subgraph "AutoModel Interface"
        AUTOMODEL["AutoModel.from_pretrained()"]
    end
    
    subgraph "MossTTSLocal Implementation"
        MODEL["MossTTSLocalModel<br/>(Conceptual Wrapper)"]
        GLOBAL_BACKBONE["Qwen3Model<br/>Global Backbone"]
        DEPTH_TRANSFORMER["MossTTSLocalTransformer<br/>Local Backbone"]
        
        MODEL --> GLOBAL_BACKBONE
        MODEL --> DEPTH_TRANSFORMER
    end
    
    subgraph "Local Components"
        ATTN["MossTTSAttentionWithoutPositionalEmbedding"]
        MLP["MossTTSMLP<br/>(SwiGLU)"]
        NORM["MossTTSRMSNorm"]
        
        DEPTH_TRANSFORMER --> ATTN
        DEPTH_TRANSFORMER --> MLP
        DEPTH_TRANSFORMER --> NORM
    end
    
    subgraph "Processor"
        PROCESSOR["MossTTSDelayProcessor"]
        USER_MSG["UserMessage"]
        ASST_MSG["AssistantMessage"]
        
        PROCESSOR --> USER_MSG
        PROCESSOR --> ASST_MSG
    end
    
    AUTOMODEL --> MODEL
    PROCESSOR -.->|"prepares BatchFeature for"| MODEL
```

**Diagram: MossTTSLocal Code Entity Space**

### 5.2 Processor and Messages

The `MossTTSDelayProcessor` (reused across variants) handles the transformation of text and audio into the unified format [moss_tts_local/processing_moss_tts.py:148]().

*   **UserMessage**: Encapsulates text, reference audio, and generation instructions [moss_tts_local/processing_moss_tts.py:54](). It uses an internal template to format metadata into a structured string [moss_tts_local/processing_moss_tts.py:65-82]().
*   **AssistantMessage**: Represents the generated output, containing the resulting `audio_codes_list` [moss_tts_local/processing_moss_tts.py:124-133]().

**Sources**: [moss_tts_local/modeling_moss_tts.py:34-186](), [moss_tts_local/processing_moss_tts.py:48-145]()

---

## 6. Evaluation & Performance

The **MossTTSLocal-1.7B** achieves state-of-the-art results on zero-shot TTS benchmarks:

| Metric | Result (Seed-TTS-Eval) |
| :--- | :--- |
| **EN SIM (Speaker Similarity)** | **0.7342** (Highest among open-source models) |
| **ZH SIM (Speaker Similarity)** | **0.7882** (Highest among open-source models) |
| **EN WER (Word Error Rate)** | **1.85%** |
| **ZH CER (Char Error Rate)** | **1.20%** |

**Conclusion**: MossTTSLocal excels in objective reconstruction metrics and speaker identity preservation, making it the ideal choice for research, quality-critical applications, and bitrate-sensitive environments [moss_tts_local/README.md:79-88]().

---

## 7. Architecture Comparison

| Aspect | MossTTSLocal | MossTTSDelay |
| :--- | :--- | :--- |
| **Structure** | Temporal + Depth Transformers | Single Transformer (Multi-head) |
| **Scheduling** | Per-step Synchronous Blocks | Delay-Pattern Scheduling |
| **Bitrate** | Variable (via Dropout) | Fixed (usually full depth) |
| **Streaming** | Naturally streaming-friendly | Requires alignment buffering |
| **Best For** | Research, Quality Benchmarks | Production, Long-form Stability |

**Sources**: [moss_tts_local/README.md:94-100]()

---

# Page: MossTTSRealtime

# MossTTSRealtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_tts_realtime_model_card.md](docs/moss_tts_realtime_model_card.md)
- [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py)
- [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py)

</details>



**MossTTSRealtime** is a specialized neural architecture for low-latency, context-aware streaming text-to-speech synthesis. It models multi-turn dialogue context by conditioning speech generation on both textual and acoustic history from previous conversation turns, enabling natural and coherent voice agent interactions [docs/moss_tts_realtime_model_card.md:2-4](). This page documents the architectural design, core components, and streaming synthesis mechanisms.

For information about the production model built on this architecture, see [MOSS-TTS-Realtime](4.4). For the other two architecture variants in the MOSS-TTS family, see [MossTTSDelay](3.3.1) and [MossTTSLocal](3.3.2).

---

## Architecture Overview

MossTTSRealtime implements a hierarchical transformer architecture consisting of a backbone language model (based on Qwen3) and a local transformer that generates audio tokens autoregressively [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:81-99](). The architecture is specifically designed to support incremental text input and streaming audio output while maintaining conversation context across multiple turns [docs/moss_tts_realtime_model_card.md:10-10]().

**Key Design Principles:**

- **Hierarchical Input Processing**: Text tokens and audio tokens are processed at different levels; the backbone handles global context while the local transformer handles fine-grained RVQ generation [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:134-171]().
- **Multi-Turn Context Modeling**: The system conditions speech generation on both prior textual dialogue and previous acoustic responses [docs/moss_tts_realtime_model_card.md:13-13]().
- **KV Cache Reuse**: Maintains conversation state across turns for efficient low-latency generation [docs/moss_tts_realtime_model_card.md:17-17]().
- **Streaming-First Design**: Optimized for Time-To-First-Byte (TTFB) and Real-Time Factor (RTF) in interactive applications [docs/moss_tts_realtime_model_card.md:36-41]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "MossTTSRealtime Model Structure"
        INPUT["Hierarchical Input<br/>[Batch, Seq, RVQ+1]"]
        EMBED["nn.ModuleList[Embedding]<br/>(1 text + 16 audio)"]
        BACKBONE["language_model<br/>(Qwen3Model)"]
        LOCAL["local_transformer<br/>(MossTTSRealtimeLocalTransformer)"]
        OUTPUT["Audio Token Logits<br/>(16 RVQ heads)"]
    end
    
    subgraph "Data Flow"
        T_IN["Text Tokens<br/>(Channel 0)"]
        A_IN["Audio RVQ Codes<br/>(Channels 1-16)"]
        SUM["Element-wise Sum<br/>of Embeddings"]
    end
    
    T_IN --> EMBED
    A_IN --> EMBED
    EMBED --> SUM
    SUM --> BACKBONE
    BACKBONE -- "last_hidden_state" --> LOCAL
    LOCAL --> OUTPUT
```

**Sources:** [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:80-109](), [docs/moss_tts_realtime_model_card.md:23-27]()

---

## Key Components

The MossTTSRealtime system is implemented through specialized classes that manage the transformer hierarchy and the streaming lifecycle.

### Core Class Hierarchy

```mermaid
graph TB
    subgraph "Model Components"
        M_MAIN["MossTTSRealtime<br/>(modeling_mossttsrealtime.py)"]
        M_LOCAL["MossTTSRealtimeLocalTransformer<br/>(modeling_mossttsrealtime_local.py)"]
        M_CFG["MossTTSRealtimeConfig<br/>(configuration_mossttsrealtime.py)"]
    end
    
    subgraph "Inference & Streaming"
        I_INF["MossTTSRealtimeInference<br/>(inferencer.py)"]
        I_SES["MossTTSRealtimeStreamingSession<br/>(streaming_mossttsrealtime.py)"]
        I_DEC["AudioStreamDecoder<br/>(streaming_mossttsrealtime.py)"]
    end
    
    M_CFG --> M_MAIN
    M_MAIN --> M_LOCAL
    M_MAIN --> I_INF
    I_INF --> I_SES
    I_SES --> I_DEC
```

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Backbone** | `self.language_model` | A `Qwen3Model` that processes the fused text-audio embeddings [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:97-97](). |
| **Local Head** | `self.local_transformer` | A `MossTTSRealtimeLocalTransformerForCausalLM` that predicts RVQ codes [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:98-98](). |
| **Embeddings** | `self.embed_tokens` | A `nn.ModuleList` containing one text embedding and 16 audio embeddings (one per RVQ layer) [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:84-96](). |
| **Configuration** | `MossTTSRealtimeConfig` | Manages nested configs for both the language backbone and local transformer [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:85-114](). |

**Sources:** [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:80-99](), [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:85-114]()

---

## Hierarchical Input Design

MossTTSRealtime employs a unique hierarchical input structure where text tokens and audio tokens occupy different "channels" in a multi-dimensional input tensor.

### Input Tensor Structure

The model expects an `input_ids` tensor of shape `[batch, sequence_length, rvq + 1]` [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:101-109](). 

- **Channel 0**: Contains text vocabulary IDs.
- **Channels 1 to 16**: Contain audio RVQ code IDs.

The `get_input_embeddings` method performs the fusion:
1. It retrieves the text embedding from `embed_tokens[0]` using the IDs in channel 0 [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:104-104]().
2. It iterates through channels 1 to 16, retrieving audio embeddings from `embed_tokens[1:]` and adding them element-wise to the text embedding [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:105-108]().

### Local Transformer Prediction

While the backbone processes the sequence globally, the `local_transformer` handles the fine-grained generation of the 16 RVQ layers. During inference, the backbone's `last_hidden_state` is passed to the local transformer to condition the generation of audio codes for the current time step [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:158-165]().

**Sources:** [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:101-109](), [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:158-165]()

---

## Streaming and Multi-Turn Workflow

The system is optimized for real-time interaction through incremental processing and KV cache management.

### Streaming Session Lifecycle

The `MossTTSRealtimeStreamingSession` (found in `streaming_mossttsrealtime.py`) coordinates the flow between incoming text and outgoing audio chunks.

1. **Initialization**: The session is initialized with a `MossTTSRealtimeInference` object.
2. **Turn Reset**: `reset_turn()` prepares the model for a new dialogue turn. It can optionally reset the KV cache (`reset_cache=True`) or reuse it for multi-turn context [docs/moss_tts_realtime_model_card.md:169-171]().
3. **Incremental Text**: `push_text()` accepts text deltas from an LLM. Once a prefill threshold (e.g., 12 tokens) is reached, audio generation begins [docs/moss_tts_realtime_model_card.md:43-45]().
4. **Drain and Flush**: `drain()` continues generating audio until an EOS token is hit, and the `AudioStreamDecoder` flushes the final waveform chunks [docs/moss_tts_realtime_model_card.md:141-143]().

### Performance Metrics

On a single L20 GPU with `torch.compile` enabled:
- **TTFB (Time To First Byte)**: ~180ms [docs/moss_tts_realtime_model_card.md:41-41]().
- **RTF (Real-Time Factor)**: ~0.51 [docs/moss_tts_realtime_model_card.md:41-41]().
- **Combined Latency**: When paired with an LLM (e.g., Qwen3.5-9B), the total time to start speaking is approximately 377ms [docs/moss_tts_realtime_model_card.md:45-45]().

**Sources:** [docs/moss_tts_realtime_model_card.md:36-45](), [docs/moss_tts_realtime_model_card.md:169-171]()

---

## Configuration and Hyperparameters

The architecture is configured via `MossTTSRealtimeConfig`, which encapsulates the parameters for both the 1.7B backbone and the 200M local transformer.

### Default Local Transformer Parameters
The local transformer is a smaller, high-speed module designed for RVQ prediction:
- **Hidden Size**: 2048 [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:42-42]().
- **Layers**: 4 [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:44-44]().
- **Attention Heads**: 16 [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:46-46]().
- **Intermediate Size**: 6144 [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:45-45]().

### Recommended Decoding Settings
For optimal speech quality and naturalness:
- **Temperature**: 0.8 [docs/moss_tts_realtime_model_card.md:33-33]().
- **Top_p**: 0.6 [docs/moss_tts_realtime_model_card.md:33-33]().
- **Top_k**: 30 [docs/moss_tts_realtime_model_card.md:33-33]().
- **Repetition Penalty**: 1.1 (with a window of 50) [docs/moss_tts_realtime_model_card.md:33-33]().

**Sources:** [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:35-83](), [docs/moss_tts_realtime_model_card.md:30-33]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_tts_realtime_model_card.md](docs/moss_tts_realtime_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page provides an overview of the five production-ready models in the MOSS-TTS Family: **MOSS-TTS**, **MOSS-TTSD**, **MOSS-VoiceGenerator**, **MOSS-TTS-Realtime**, and **MOSS-SoundEffect**. Each model is specialized for distinct use cases while sharing the unified MOSS-Audio-Tokenizer foundation.

For detailed architectural information about the three core architecture variants (MossTTSDelay, MossTTSLocal, MossTTSRealtime), see [Architecture Variants](#3.3). For information about the shared audio tokenizer, see [MOSS-Audio-Tokenizer (Cat)](#3.2). For implementation details of specific components, see [Implementation Guide](#5).

---

## Model Family Overview

The MOSS-TTS Family consists of five models designed for different production scenarios. The following table summarizes their key characteristics:

| Model | Architecture | Size | Primary Use Case | Key Capability |
|-------|-------------|------|------------------|----------------|
| **MOSS-TTS** | `MossTTSDelay` | 8B | General-purpose TTS | Zero-shot voice cloning, long-form generation |
| **MOSS-TTS** | `MossTTSLocal` | 1.7B | Research/streaming TTS | Variable bitrate, global+local transformer |
| **MOSS-TTSD** | `MossTTSDelay` | 8B | Multi-speaker dialogue | 1-5 speakers, up to 60 minutes continuous |
| **MOSS-VoiceGenerator** | `MossTTSDelay` | 1.7B | Voice design | Text-to-voice without reference audio |
| **MOSS-TTS-Realtime** | `MossTTSRealtime` | 1.7B | Voice agents | Multi-turn context, streaming synthesis |
| **MOSS-SoundEffect** | `MossTTSDelay` | 8B | Environmental audio | Sound effects, controllable duration |

**Sources:** [README.md:87-94](), [docs/moss_tts_model_card.md:65-68](), [docs/moss_ttsd_model_card.md:38-40]()

---

## Model Architecture Mapping

The following diagram shows how the five production models map to their underlying architecture implementations and the code classes used for loading them:

```mermaid
graph TB
    subgraph "Production Models"
        TTS_8B["MOSS-TTS (8B)<br/>OpenMOSS-Team/MOSS-TTS"]
        TTS_LOCAL["MOSS-TTS-Local (1.7B)<br/>OpenMOSS-Team/MOSS-TTS-Local-Transformer"]
        TTSD["MOSS-TTSD-v1.0 (8B)<br/>OpenMOSS-Team/MOSS-TTSD-v1.0"]
        VG["MOSS-VoiceGenerator (1.7B)<br/>OpenMOSS-Team/MOSS-VoiceGenerator"]
        SE["MOSS-SoundEffect (8B)<br/>OpenMOSS-Team/MOSS-SoundEffect"]
        TTSR["MOSS-TTS-Realtime (1.7B)<br/>OpenMOSS-Team/MOSS-TTS-Realtime"]
    end
    
    subgraph "Architecture Implementations"
        DELAY_ARCH["MossTTSDelayModel<br/>moss_tts_delay/modeling_moss_tts.py"]
        LOCAL_ARCH["MossTTSLocalModel<br/>moss_tts_local/modeling_moss_tts_local.py"]
        REAL_ARCH["MossTTSRealtime<br/>moss_tts_realtime/modeling_moss_tts_realtime.py"]
    end
    
    subgraph "Processor Classes"
        DELAY_PROC["MossTTSDelayProcessor<br/>moss_tts_delay/processing_moss_tts.py"]
        LOCAL_PROC["MossTTSLocalProcessor<br/>moss_tts_local/processing_moss_tts_local.py"]
        REAL_PROC["MossTTSRealtimeProcessor<br/>moss_tts_realtime/processing_mossttsrealtime.py"]
    end
    
    subgraph "Unified Loading Interface"
        AUTO_MODEL["AutoModel.from_pretrained()"]
        AUTO_PROC["AutoProcessor.from_pretrained()"]
    end
    
    subgraph "Shared Foundation"
        TOKENIZER["MOSS-Audio-Tokenizer (Cat)<br/>MossAudioTokenizer"]
    end
    
    TTS_8B --> DELAY_ARCH
    TTSD --> DELAY_ARCH
    VG --> DELAY_ARCH
    SE --> DELAY_ARCH
    
    TTS_LOCAL --> LOCAL_ARCH
    
    TTSR --> REAL_ARCH
    
    DELAY_ARCH --> DELAY_PROC
    LOCAL_ARCH --> LOCAL_PROC
    REAL_ARCH --> REAL_PROC
    
    AUTO_MODEL --> DELAY_ARCH
    AUTO_MODEL --> LOCAL_ARCH
    AUTO_MODEL --> REAL_ARCH
    
    AUTO_PROC --> DELAY_PROC
    AUTO_PROC --> LOCAL_PROC
    AUTO_PROC --> REAL_PROC
    
    DELAY_PROC --> TOKENIZER
    LOCAL_PROC --> TOKENIZER
    REAL_PROC --> TOKENIZER
```

**Sources:** [docs/moss_tts_model_card.md:42-50](), [docs/moss_tts_realtime_model_card.md:86-87](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29]()

---

## Model Selection Decision Flow

```mermaid
graph TD
    START["Model Selection"]
    
    START --> Q_USECASE{"Primary Use Case?"}
    
    Q_USECASE -->|"General TTS<br/>Voice Cloning"| TTS_CHOICE["MOSS-TTS"]
    Q_USECASE -->|"Multi-speaker<br/>Dialogue/Podcast"| TTSD_CHOICE["MOSS-TTSD-v1.0"]
    Q_USECASE -->|"Voice Design<br/>No Reference"| VG_CHOICE["MOSS-VoiceGenerator"]
    Q_USECASE -->|"Real-time Agent<br/>Low Latency"| TTSR_CHOICE["MOSS-TTS-Realtime"]
    Q_USECASE -->|"Sound Effects<br/>Environmental Audio"| SE_CHOICE["MOSS-SoundEffect"]
    
    TTS_CHOICE --> TTS_VARIANT{"Priority?"}
    TTS_VARIANT -->|"Production Stability<br/>Long Context"| TTS_8B_FINAL["MOSS-TTS 8B<br/>MossTTSDelay"]
    TTS_VARIANT -->|"Research Quality<br/>Variable Bitrate"| TTS_LOCAL_FINAL["MOSS-TTS-Local 1.7B<br/>MossTTSLocal"]
    
    TTSD_CHOICE --> TTSD_FINAL["MOSS-TTSD-v1.0 8B<br/>Up to 5 speakers<br/>60 min dialogue"]
    VG_CHOICE --> VG_FINAL["MOSS-VoiceGenerator 1.7B<br/>Instruction-driven<br/>Zero-shot design"]
    TTSR_CHOICE --> TTSR_FINAL["MOSS-TTS-Realtime 1.7B<br/>Streaming synthesis<br/>Context-aware"]
    SE_CHOICE --> SE_FINAL["MOSS-SoundEffect 8B<br/>Wide category coverage<br/>Controllable duration"]
```

**Sources:** [README.md:87-94](), [docs/moss_tts_model_card.md:63-69](), [docs/moss_ttsd_model_card.md:3-16]()

---

## MOSS-TTS

### Overview
MOSS-TTS is the flagship foundational TTS model designed for high-fidelity, zero-shot voice cloning and long-form speech generation. For details, see [MOSS-TTS](#4.1).

### Model Specifications
| Specification | MOSS-TTS (8B) | MOSS-TTS-Local (1.7B) |
|--------------|---------------|----------------------|
| Architecture | `MossTTSDelay` | `MossTTSLocal` |
| Parameters | 8 billion | 1.7 billion |
| Model ID (HF) | `OpenMOSS-Team/MOSS-TTS` | `OpenMOSS-Team/MOSS-TTS-Local-Transformer` |

### Key Capabilities
* **Zero-shot Voice Cloning**: Clone timbre from short reference audio (3-10s) [docs/moss_tts_model_card.md:25]().
* **Ultra-long Speech**: Supports up to 1 hour of stable generation [docs/moss_tts_model_card.md:26]().
* **Pronunciation Control**: Supports Pinyin, IPA, and mixed input modalities [docs/moss_tts_model_card.md:28-32]().

**Sources:** [docs/moss_tts_model_card.md:1-22](), [docs/moss_tts_model_card.md:63-69]()

---

## MOSS-TTSD

### Overview
MOSS-TTSD is a specialized model for generating expressive, multi-speaker dialogues with ultra-long continuity. For details, see [MOSS-TTSD](#4.2).

### Model Specifications
| Specification | Value |
|--------------|-------|
| Architecture | `MossTTSDelay` |
| Parameters | 8 billion |
| Max Speakers | 1-5 concurrent speakers |
| Max Duration | Up to 60 minutes continuous |

### Key Capabilities
* **Multi-Party Conversational Generation**: Handles natural turn-taking and persona maintenance [docs/moss_ttsd_model_card.md:19]().
* **Continuation Workflow**: Uses a prefix-based continuation for long dialogues [docs/moss_ttsd_model_card.md:48-50]().

**Sources:** [docs/moss_ttsd_model_card.md:1-26](), [docs/moss_ttsd_model_card.md:36-40]()

---

## MOSS-VoiceGenerator

### Overview
MOSS-VoiceGenerator is a voice design model that generates diverse voices and speaking styles directly from text instructions, without requiring reference audio. For details, see [MOSS-VoiceGenerator](#4.3).

### Model Specifications
| Specification | Value |
|--------------|-------|
| Architecture | `MossTTSDelay` |
| Parameters | 1.7 billion |
| Operation Mode | Instruction-driven (Zero-shot) |

### Key Capabilities
* **Instruction-driven Synthesis**: Unifies timbre design and style control via free-form text prompts [docs/moss_voice_generator_model_card.md:21]().
* **Highly Expressive**: Dynamic emotional delivery with authentic breathing and pauses [docs/moss_voice_generator_model_card.md:14-15]().

**Sources:** [docs/moss_voice_generator_model_card.md:1-21]()

---

## MOSS-TTS-Realtime

### Overview
MOSS-TTS-Realtime is a specialized model for real-time voice agents that maintains multi-turn context awareness across conversations. For details, see [MOSS-TTS-Realtime](#4.4).

### Model Specifications
| Specification | Value |
|--------------|-------|
| Architecture | `MossTTSRealtime` |
| Parameters | 1.7 billion |
| Latency (TTFB) | ~180ms (on L20 GPU) |

### Key Capabilities
* **Context-Aware Generation**: Conditions speech on both textual and acoustic history from previous turns [docs/moss_tts_realtime_model_card.md:2-4]().
* **Streaming Session**: Uses `MossTTSRealtimeInference` for incremental audio response generation [docs/moss_tts_realtime_model_card.md:121-143]().

**Sources:** [docs/moss_tts_realtime_model_card.md:1-41](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29]()

---

## MOSS-SoundEffect

### Overview
MOSS-SoundEffect is a content creation model specialized in generating environmental sound effects and audio from textual descriptions. For details, see [MOSS-SoundEffect](#4.5).

### Model Specifications
| Specification | Value |
|--------------|-------|
| Architecture | `MossTTSDelay` |
| Parameters | 8 billion |
| Input Format | `ambient_sound` text descriptions |

### Key Capabilities
* **Category Coverage**: Natural environments, urban scenes, animals, and human actions [docs/moss_sound_effect_model_card.md:20-24]().
* **Controllable Duration**: Duration controlled via token count (1s ≈ 12.5 tokens) [docs/moss_sound_effect_model_card.md:142]().

**Sources:** [docs/moss_sound_effect_model_card.md:1-34](), [docs/moss_sound_effect_model_card.md:139-143]()

---

## Multi-turn Context Architecture (Realtime)

```mermaid
graph LR
    subgraph "Context Inputs"
        PREV_TEXT["Previous Turn Text<br/>text_history"]
        PREV_AUDIO["Acoustic History<br/>audio_tokens"]
    end
    
    subgraph "Current Turn"
        CURR_TEXT["Current Text<br/>push_text()"]
        REF_AUDIO["Reference Audio<br/>(timbre)"]
    end
    
    subgraph "MossTTSRealtime"
        PROC["MossTTSRealtimeProcessor<br/>make_ensemble() / make_user_prompt()"]
        BACKBONE["Transformer Backbone<br/>Context Modeling"]
        STREAM_GEN["Streaming Generation<br/>drain()"]
    end
    
    PREV_TEXT --> PROC
    PREV_AUDIO --> PROC
    CURR_TEXT --> PROC
    REF_AUDIO --> PROC
    
    PROC --> BACKBONE
    BACKBONE --> STREAM_GEN
    STREAM_GEN --> OUTPUT["Audio Chunks"]
```

**Sources:** [docs/moss_tts_realtime_model_card.md:10-17](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:107-131]()

---

# Page: MOSS-TTS

# MOSS-TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/moss_tts_app.py](clis/moss_tts_app.py)
- [clis/moss_voice_generator_app.py](clis/moss_voice_generator_app.py)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)

</details>



MOSS-TTS is the flagship foundational text-to-speech model in the MOSS-TTS Family, designed for production-grade voice synthesis with zero-shot voice cloning, ultra-long generation (up to 1 hour), fine-grained pronunciation control (Pinyin/IPA), multilingual support (20 languages), and code-switching capabilities. This document covers the model's capabilities, usage patterns, hyperparameters, and API interfaces.

For information about multi-speaker dialogue generation, see [MOSS-TTSD](#4.2). For voice design without reference audio, see [MOSS-VoiceGenerator](#4.3). For real-time streaming synthesis, see [MOSS-TTS-Realtime](#4.4).

---

## Model Variants

MOSS-TTS is released in two architectural variants, each serving different deployment scenarios:

| Variant | Architecture | Parameters | Model ID | Recommended Use Case |
|---------|-------------|------------|----------|---------------------|
| **MOSS-TTS-8B** | `MossTTSDelay` | 8B | `OpenMOSS-Team/MOSS-TTS` | Production deployment; faster inference; stronger long-context stability |
| **MOSS-TTS-Local-1.7B** | `MossTTSLocal` | 1.7B | `OpenMOSS-Team/MOSS-TTS-Local-Transformer` | Research evaluation; SOTA objective metrics; streaming-friendly |

### Architecture Comparison

```mermaid
graph TB
    MOSS_TTS["MOSS-TTS Model Family"]
    
    subgraph "8B Delay Variant"
        DELAY_MODEL["MossTTSDelay<br/>8B Parameters"]
        DELAY_MECH["Multi-head Parallel RVQ<br/>Delay Pattern Scheduling"]
        DELAY_CHAR["Long-context stability<br/>Production-ready<br/>Fast inference"]
    end
    
    subgraph "1.7B Local Variant"
        LOCAL_MODEL["MossTTSLocal<br/>1.7B Parameters"]
        LOCAL_MECH["Global Transformer<br/>+ Local Transformer<br/>Time-synchronous RVQ"]
        LOCAL_CHAR["SOTA objective metrics<br/>Streaming-friendly<br/>Lightweight"]
    end
    
    MOSS_TTS --> DELAY_MODEL
    MOSS_TTS --> LOCAL_MODEL
    
    DELAY_MODEL --> DELAY_MECH
    DELAY_MECH --> DELAY_CHAR
    
    LOCAL_MODEL --> LOCAL_MECH
    LOCAL_MECH --> LOCAL_CHAR
    
    DELAY_MODEL -.->|"see page 3.3.1"| DELAY_ARCH[MossTTSDelay Architecture]
    LOCAL_MODEL -.->|"see page 3.3.2"| LOCAL_ARCH[MossTTSLocal Architecture]
```

**Sources**: [docs/moss_tts_model_card.md:38-68](), [moss_tts_local/README.md:1-19]()

---

## Core Capabilities

### Capability Matrix

```mermaid
graph LR
    subgraph "MOSS-TTS Capabilities"
        CLONE["Zero-shot Voice Cloning<br/>3-10s reference audio"]
        LONG["Ultra-long Generation<br/>Up to 1 hour continuous"]
        DURATION["Token-level Duration Control<br/>1s ≈ 12.5 tokens"]
        PRONUN["Phoneme-level Pronunciation<br/>Pinyin / IPA / Mixed"]
        MULTI["Multilingual Support<br/>20 languages"]
        CODE_SWITCH["Code-switching<br/>Within-utterance language mix"]
    end
    
    subgraph "Input Modalities"
        TEXT["Plain Text Input"]
        PINYIN["Pinyin Input<br/>nin2 hao3"]
        IPA["IPA Input<br/>/həloʊ/"]
        MIXED["Mixed Input<br/>Text + Pinyin + IPA"]
        REF_AUDIO["Reference Audio<br/>File path or URL"]
    end
    
    subgraph "Generation Modes"
        DIRECT["Direct Generation<br/>mode='generation'"]
        CONTINUATION["Continuation<br/>mode='continuation'"]
    end
    
    TEXT --> DIRECT
    PINYIN --> DIRECT
    IPA --> DIRECT
    MIXED --> DIRECT
    REF_AUDIO --> CLONE
    CLONE --> DIRECT
    CLONE --> CONTINUATION
    
    DURATION --> DIRECT
    PRONUN --> DIRECT
    PRONUN --> CONTINUATION
```

**Zero-shot Voice Cloning**: Clone speaker timbre and partial speaking style from 3-10 seconds of reference audio without fine-tuning. Supports both generation mode (reference in `UserMessage.reference`) and continuation mode (prefix audio in `AssistantMessage.audio_codes_list`).

**Ultra-long Generation**: Maintains speaker identity and prosodic consistency for up to 1 hour of continuous synthesis in a single inference session, suitable for audiobooks, podcasts, and long-form narration.

**Token-level Duration Control**: Specify expected output length via `UserMessage.tokens` parameter, where 1 second ≈ 12.5 audio tokens at 24kHz sampling rate and 12.5Hz frame rate.

**Phoneme-level Pronunciation Control**: 
- **Pinyin**: Tone-numbered Chinese phonetic input (e.g., `nin2 hao3`)
- **IPA**: International Phonetic Alphabet wrapped in `/.../ ` (e.g., `/həloʊ/`)
- **Mixed**: Arbitrary combinations within a single utterance (e.g., `您好，请问您来自哪 zuo4 cheng2 shi4？`)

**Multilingual & Code-switching**: Supports 20 languages with seamless within-utterance language mixing, maintaining consistent speaker identity across language boundaries.

**Sources**: [docs/moss_tts_model_card.md:20-35](), [moss_tts_local/README.md:31-32]()

---

## Usage Pattern: Model Loading and Inference

### Basic Inference Pipeline

```mermaid
graph TB
    subgraph "1. Initialize Components"
        PROC_LOAD["AutoProcessor.from_pretrained()"]
        MODEL_LOAD["AutoModel.from_pretrained()"]
        TOKENIZER_TO_DEVICE["processor.audio_tokenizer.to(device)"]
    end
    
    subgraph "2. Construct Message"
        BUILD_USER["processor.build_user_message()"]
        BUILD_ASST["processor.build_assistant_message()"]
        CONV["conversation = [[UserMessage, AssistantMessage]]"]
    end
    
    subgraph "3. Prepare Batch"
        PROCESS["processor(conversations, mode)"]
        BATCH_OUT["input_ids, attention_mask"]
    end
    
    subgraph "4. Generate"
        GENERATE["model.generate()"]
        GEN_PARAMS["max_new_tokens<br/>audio_temperature<br/>audio_top_p<br/>audio_top_k<br/>audio_repetition_penalty"]
    end
    
    subgraph "5. Decode Output"
        DECODE["processor.decode(outputs)"]
        EXTRACT["message.audio_codes_list[0]"]
        SAVE["torchaudio.save()"]
    end
    
    PROC_LOAD --> TOKENIZER_TO_DEVICE
    MODEL_LOAD --> GENERATE
    TOKENIZER_TO_DEVICE --> BUILD_USER
    
    BUILD_USER --> CONV
    BUILD_ASST -.->|optional| CONV
    CONV --> PROCESS
    PROCESS --> BATCH_OUT
    BATCH_OUT --> GENERATE
    GEN_PARAMS --> GENERATE
    
    GENERATE --> DECODE
    DECODE --> EXTRACT
    EXTRACT --> SAVE
```

### Code Implementation

The following code demonstrates the complete inference pipeline for MOSS-TTS-8B (Delay variant):

```python
# 1. Model Loading
from transformers import AutoModel, AutoProcessor
import torch

pretrained_model_name_or_path = "OpenMOSS-Team/MOSS-TTS"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
dtype = torch.bfloat16 if device.type == "cuda" else torch.float32

processor = AutoProcessor.from_pretrained(
    pretrained_model_name_or_path,
    trust_remote_code=True
)
processor.audio_tokenizer = processor.audio_tokenizer.to(device)

model = AutoModel.from_pretrained(
    pretrained_model_name_or_path,
    trust_remote_code=True,
    attn_implementation="flash_attention_2",  # or "sdpa" or "eager"
    torch_dtype=dtype
).to(device)
model.eval()

# 2. Message Construction
conversations = [
    [processor.build_user_message(text="你好，世界。", reference=["ref.wav"])]
]

# 3. Batch Processing
batch = processor(conversations, mode="generation")
input_ids = batch["input_ids"].to(device)
attention_mask = batch["attention_mask"].to(device)

# 4. Generation
outputs = model.generate(
    input_ids=input_ids,
    attention_mask=attention_mask,
    max_new_tokens=4096,
    audio_temperature=1.7,
    audio_top_p=0.8,
    audio_top_k=25,
    audio_repetition_penalty=1.0
)

# 5. Decoding
messages = processor.decode(outputs)
audio = messages[0].audio_codes_list[0]  # numpy array or torch.Tensor
```

**Key Components**:
- `AutoProcessor`: Handles text tokenization, message construction, audio encoding/decoding via `MossTTSDelayProcessor` [moss_tts_delay/processing_moss_tts.py:148-153]()
- `AutoModel`: Loads the transformer model (`MossTTSDelayModel` [moss_tts_delay/modeling_moss_tts.py:159]() or `MossTTSLocalTransformer` [moss_tts_local/modeling_moss_tts.py:178]())
- `processor.audio_tokenizer`: Instance of `CatAudioTokenizer` (MOSS-Audio-Tokenizer), must be moved to device separately [clis/moss_tts_app.py:95]()
- `build_user_message()`: Constructs `UserMessage` dataclass [moss_tts_delay/processing_moss_tts.py:54-121]()
- `processor()`: Encodes conversation into `input_ids` and `attention_mask` tensors [moss_tts_delay/processing_moss_tts.py:148]()
- `model.generate()`: Autoregressive generation with sampling hyperparameters [moss_tts_local/modeling_moss_tts.py:54-60]()
- `processor.decode()`: Decodes output tokens back to audio waveforms [clis/moss_tts_app.py:186]()

**Sources**: [docs/moss_tts_model_card.md:89-194](), [clis/moss_tts_app.py:80-108](), [moss_tts_delay/processing_moss_tts.py:54-121]()

---

## Message Format Reference

### UserMessage Structure

```mermaid
graph TB
    subgraph "UserMessage Dataclass"
        UM["UserMessage"]
        TEXT["text: str<br/>Required<br/>Text to synthesize"]
        REF["reference: List[str] | None<br/>Optional<br/>Reference audio paths/URLs"]
        TOKENS["tokens: int | None<br/>Optional<br/>Expected audio token count"]
    end
    
    subgraph "Text Input Variations"
        PLAIN["Plain Text<br/>'Hello, world'"]
        PINYIN_IN["Pinyin<br/>'nin2 hao3'"]
        IPA_IN["IPA<br/>'/həloʊ/'"]
        MIXED_IN["Mixed<br/>'您好 nin2 hao3'"]
    end
    
    subgraph "Reference Audio Usage"
        CLONE_MODE["Voice Cloning<br/>mode='generation'"]
        CONT_CLONE["Continuation + Clone<br/>mode='continuation'"]
    end
    
    UM --> TEXT
    UM --> REF
    UM --> TOKENS
    
    TEXT --> PLAIN
    TEXT --> PINYIN_IN
    TEXT --> IPA_IN
    TEXT --> MIXED_IN
    
    REF --> CLONE_MODE
    REF --> CONT_CLONE
    
    TOKENS -.->|"1s ≈ 12.5 tokens"| DURATION_CALC["Duration Estimation"]
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | `str` | Yes | Text to synthesize. Supports plain text, Pinyin (tone-numbered), IPA (wrapped in `/.../ `), or mixed input. |
| `reference` | `List[str] \| None` | No | List of reference audio file paths or URLs for voice cloning. |
| `tokens` | `int \| None` | No | Expected number of audio tokens. Use `1 second ≈ 12.5 tokens` as estimation rule. |

**Construction**:
```python
# Direct generation (no reference)
user_msg = processor.build_user_message(text="Hello, world.")

# Voice cloning
user_msg = processor.build_user_message(
    text="Hello, world.",
    reference=["path/to/reference.wav"]
)

# Duration control
user_msg = processor.build_user_message(
    text="Hello, world.",
    tokens=125  # ~10 seconds
)
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:54-121](), [clis/moss_tts_app.py:150-158]()

### AssistantMessage Structure

```mermaid
graph TB
    subgraph "AssistantMessage Dataclass"
        AM["AssistantMessage"]
        AUDIO_CODES["audio_codes_list: List[str]<br/>Prefix audio for continuation"]
    end
    
    subgraph "Continuation Workflow"
        PREFIX_TEXT["Prefix Text in UserMessage.text"]
        PREFIX_AUDIO["Prefix Audio in AssistantMessage.audio_codes_list"]
        MODEL_CONT["Model continues from prefix"]
    end
    
    subgraph "Conversation Structure"
        CONV["conversation = [<br/>  [UserMessage, AssistantMessage]<br/>]"]
        MODE["processor(conversation, mode='continuation')"]
    end
    
    AM --> AUDIO_CODES
    AUDIO_CODES --> PREFIX_AUDIO
    PREFIX_TEXT --> MODEL_CONT
    PREFIX_AUDIO --> MODEL_CONT
    MODEL_CONT --> CONV
    CONV --> MODE
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `audio_codes_list` | `List[str]` | Only for continuation | List of prefix audio file paths or URLs. The model continues synthesis from the end of this audio. |

**Usage**: Continuation mode requires the prefix audio transcript to be **prepended to `UserMessage.text`**. The model will skip generating audio for the prefix portion and continue from where the prefix audio ends.

```python
ref_text = "The solar system has eight major planets."
continuation_text = "Among them, Earth is the only planet known to harbor life."
full_text = ref_text + continuation_text

# Continuation + voice cloning
conversation = [
    [
        processor.build_user_message(text=full_text, reference=["ref_audio.wav"]),
        processor.build_assistant_message(audio_codes_list=["prefix_audio.wav"])
    ]
]

batch = processor(conversation, mode="continuation")
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:124-133](), [clis/moss_tts_app.py:24-26](), [docs/moss_ttsd_model_card.md:50-51]()

---

## Generation Modes

### Mode Selection Logic

```mermaid
graph TB
    START["Inference Request"]
    
    HAS_REF{"Reference Audio<br/>Provided?"}
    HAS_ASST{"AssistantMessage<br/>Provided?"}
    MODE_SELECT{"Selected Mode"}
    
    DIRECT["Direct Generation<br/>mode='generation'<br/>No reference audio"]
    CLONE["Voice Cloning<br/>mode='generation'<br/>UserMessage.reference"]
    CONT["Continuation<br/>mode='continuation'<br/>AssistantMessage.audio_codes_list"]
    CONT_CLONE["Continuation + Clone<br/>mode='continuation'<br/>Both reference and prefix"]
    
    START --> HAS_REF
    HAS_REF -->|No| DIRECT
    HAS_REF -->|Yes| HAS_ASST
    HAS_ASST -->|No| CLONE
    HAS_ASST -->|Yes| MODE_SELECT
    MODE_SELECT -->|"Clone mode"| CLONE
    MODE_SELECT -->|"Continue mode"| CONT
    MODE_SELECT -->|"Continue + Clone"| CONT_CLONE
```

| Mode | `processor()` mode argument | UserMessage.reference | AssistantMessage.audio_codes_list | Description |
|------|---------------------------|----------------------|-----------------------------------|-------------|
| **Direct Generation** | `"generation"` | `None` | `None` | Standard TTS without voice cloning |
| **Voice Cloning** | `"generation"` | `[audio_path]` | `None` | Clone speaker from reference audio |
| **Continuation** | `"continuation"` | `None` | `[prefix_audio]` | Continue from prefix audio |
| **Continuation + Clone** | `"continuation"` | `[audio_path]` | `[prefix_audio]` | Continue with voice cloning |

**Sources**: [clis/moss_tts_app.py:28-30](), [docs/moss_ttsd_model_card.md:50-51]()

---

## Generation Hyperparameters

### Parameter Reference Table

| Parameter | Type | Delay-8B Default | Local-1.7B Default | Description |
|-----------|------|------------------|-------------------|-------------|
| `max_new_tokens` | `int` | 4096 | 4096 | Maximum number of audio tokens to generate. |
| `audio_temperature` | `float` | 1.7 | 1.0 | Sampling temperature. Higher = more variation. |
| `audio_top_p` | `float` | 0.8 | 0.95 | Nucleus sampling cutoff. |
| `audio_top_k` | `int` | 25 | 50 | Top-K sampling cutoff. |
| `audio_repetition_penalty` | `float` | 1.0 | 1.1 | Penalty for repeating audio tokens. |

**Sources**: [docs/moss_tts_model_card.md:72-75](), [moss_tts_local/README.md:53-60]()

---

## Pronunciation Control

MOSS-TTS supports fine-grained control via Pinyin and IPA inputs.

### Pinyin Input
Tone-numbered Chinese phonetic input (e.g., `nin2 hao3`). Tone numbers 1-4 represent the standard tones, while 5 represents the neutral tone.

### IPA Input
International Phonetic Alphabet sequences wrapped in `/.../` (e.g., `/həloʊ/`).

### Mixed Input
Arbitrary combinations within a single utterance (e.g., `您好，请问您来自哪 zuo4 cheng2 shi4？`).

**Sources**: [docs/moss_tts_model_card.md:28-32](), [moss_tts_local/README.md:170]()

---

## Duration Control

MOSS-TTS allows specifying the output length via audio tokens (1s ≈ 12.5 tokens).

**Estimation Factors**:
- **Chinese**: 3.098 tokens/char
- **English**: 0.867 tokens/char

```python
# Create user message with duration control for ~10 seconds
user_msg = processor.build_user_message(text=text, tokens=125)
```

**Sources**: [clis/moss_tts_app.py:31-32](), [clis/moss_tts_app.py:150-158](), [docs/moss_sound_effect_model_card.md:142]()

---

## Attention Implementation Resolution

The model dynamically selects the best attention implementation based on the hardware and software environment.

```python
def resolve_attn_implementation() -> str:
    # Prefer FlashAttention 2 on Ampere+ GPUs
    if (device == "cuda" and has_flash_attn and is_bfloat16):
        if major_capability >= 8:
            return "flash_attention_2"
    # Fallback to SDPA on other CUDA devices
    if device == "cuda":
        return "sdpa"
    # CPU fallback
    return "eager"
```

**Sources**: [clis/moss_tts_app.py:111-135](), [moss_tts_local/README.md:127-146]()

---

## Evaluation Results

### Seed-TTS-Eval Benchmarks

| Metric | MossTTSLocal-1.7B | MossTTSDelay-8B |
| :--- | :--- | :--- |
| **EN SIM (Speaker Similarity)** | **0.7342** | 0.7146 |
| **ZH SIM (Speaker Similarity)** | **0.7882** | 0.7705 |
| **EN WER (Word Error Rate)** | 1.85% | **1.79%** |
| **ZH CER (Char Error Rate)** | **1.20%** | 1.32% |

**Sources**: [moss_tts_local/README.md:79-87](), [docs/moss_tts_model_card.md:399-427]()

---

# Page: MOSS-TTSD

# MOSS-TTSD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/moss_sound_effect_app.py](clis/moss_sound_effect_app.py)
- [clis/moss_ttsd_app.py](clis/moss_ttsd_app.py)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)

</details>



**MOSS-TTSD** is a specialized long-form multi-speaker dialogue generation model within the MOSS-TTS Family. This document covers its multi-speaker capabilities (1-5 speakers), ultra-long dialogue support (up to 60 minutes), continuation workflow, input format, and evaluation results.

For general TTS capabilities including zero-shot voice cloning with single speakers, see [MOSS-TTS](#4.1). For real-time streaming synthesis with multi-turn context, see [MOSS-TTS-Realtime](#4.4). For architectural details of the underlying MossTTSDelay pattern, see [MossTTSDelay](#3.3.1).

---

## Overview

MOSS-TTSD-v1.0 transforms multi-speaker text scripts into coherent, long-form conversational audio. Unlike traditional TTS models optimized for single-speaker reading, MOSS-TTSD specializes in capturing the natural rhythm, turn-taking dynamics, and speaker identity maintenance required for authentic dialogue synthesis.

**Key Capabilities**:
- **Multi-party conversation**: Supports 1 to 5 distinct speakers with flexible control, handling natural turn-taking and overlapping speech patterns [docs/moss_ttsd_model_card.md:19-19]().
- **Extreme Long-Context Modeling**: Architected for stability over long durations, supporting up to 60 minutes of coherent audio in a single session [docs/moss_ttsd_model_card.md:21-21]().
- **Zero-shot voice cloning**: Requires only 3-10 seconds of reference audio per speaker [docs/moss_ttsd_model_card.md:28-28]().
- **Diverse Scenario Adaptation**: Fine-tuned for podcasts, interviews, sports/esports commentary, audiobooks, and crosstalk [docs/moss_ttsd_model_card.md:23-26]().
- **Multilingual support**: Robust cross-lingual performance across Chinese, English, Japanese, and European languages [docs/moss_ttsd_model_card.md:28-29]().

**Sources**: [docs/moss_ttsd_model_card.md:1-29](), [clis/moss_ttsd_app.py:26-27]()

---

## Model Architecture

MOSS-TTSD is built on the **MossTTSDelay** architecture, an 8-billion parameter transformer-based model with multi-head parallel RVQ prediction using delay-pattern scheduling [docs/moss_ttsd_model_card.md:32-34]().

| Specification | Value |
|---|---|
| Architecture | MossTTSDelay |
| Parameters | 8B |
| RVQ Layers (NVQ) | 16 |
| Tokenizer | MOSS-Audio-Tokenizer (Cat) |
| Audio Codec | 24kHz, 12.5Hz frame rate |
| Supported Languages | 20+ |

**Sources**: [docs/moss_ttsd_model_card.md:32-40](), [clis/moss_ttsd_app.py:22-23]()

---

## Workflow Modes

MOSS-TTSD operates in two distinct modes determined by whether reference audio is provided. The mode selection happens automatically in the processing pipeline.

```mermaid
graph TB
    Input["Input: Dialogue Text + Optional Reference Audio"]
    
    CheckRef{"Reference Audio<br/>Provided?"}
    
    GenMode["Generation Mode"]
    GenMsg["UserMessage<br/>text: dialogue_text"]
    GenConv["Conversation:<br/>[UserMessage]"]
    
    ContMode["Continuation Mode"]
    ContRef["Encode Reference Audio<br/>processor.encode_audios_from_wav"]
    ContPrompt["Build Prompt Audio<br/>Concatenate all speaker refs"]
    ContUser["UserMessage<br/>text: prefix + dialogue_text<br/>reference: per-speaker codes"]
    ContAsst["AssistantMessage<br/>audio_codes_list: [prompt_audio]"]
    ContConv["Conversation:<br/>[UserMessage, AssistantMessage]"]
    
    Process["processor(conversations, mode)"]
    Generate["model.generate()"]
    Decode["processor.decode()"]
    Output["Audio Output"]
    
    Input --> CheckRef
    CheckRef -->|No| GenMode
    CheckRef -->|Yes| ContMode
    
    GenMode --> GenMsg
    GenMsg --> GenConv
    GenConv --> Process
    
    ContMode --> ContRef
    ContRef --> ContPrompt
    ContPrompt --> ContUser
    ContUser --> ContAsst
    ContAsst --> ContConv
    ContConv --> Process
    
    Process --> Generate
    Generate --> Decode
    Decode --> Output
```

**Diagram: MOSS-TTSD Workflow Mode Selection**

### Generation Mode

When no reference audio is provided, MOSS-TTSD generates dialogue using learned speaker representations. The model selects prosody and voice characteristics automatically based on the text content.

**Input Structure**:
- `text`: Dialogue text with speaker tags (`[S1]`, `[S2]`, etc.)
- `reference`: Not provided

### Continuation Mode

MOSS-TTSD uses a **continuation** workflow: providing reference audio for each speaker, their transcripts as a prefix, and the dialogue text to generate [docs/moss_ttsd_model_card.md:50-50]().

**Workflow Details**:
1. Load and resample reference audio for each cloned speaker [docs/moss_ttsd_model_card.md:115-128]().
2. Encode each reference to audio codes via `processor.encode_audios_from_wav()` [docs/moss_ttsd_model_card.md:132-132]().
3. Build prompt text: concatenate each speaker's transcribed prompt [docs/moss_ttsd_model_card.md:136-136]().
4. Concatenate all speaker reference audio as single prompt context [docs/moss_ttsd_model_card.md:133-134]().
5. Construct conversation with both `UserMessage` (text + references) and `AssistantMessage` (prompt audio) [docs/moss_ttsd_model_card.md:138-148]().
6. Model continues from the prompt audio, maintaining speaker identities [docs/moss_ttsd_model_card.md:50-50]().

**Sources**: [docs/moss_ttsd_model_card.md:50-148](), [clis/moss_ttsd_app.py:258-281]()

---

## Speaker Management System

MOSS-TTSD uses explicit speaker tags to manage multi-party conversations. The system supports 1-5 concurrent speakers [clis/moss_ttsd_app.py:26-27]().

```mermaid
graph TB
    subgraph "Input Processing"
        Text["Dialogue Text with Tags<br/>[S1] Hello<br/>[S2] Hi there"]
        
        RefAudio["Reference Audio Files<br/>speaker1.wav<br/>speaker2.wav"]
        
        PromptText["Prompt Text per Speaker<br/>[S1] This is speaker one<br/>[S2] This is speaker two"]
    end
    
    subgraph "Validation"
        ValidateCount["validate_dialogue_text<br/>Check max speaker ID ≤ speaker_count"]
        ValidatePairs["Check ref audio + prompt text<br/>must be provided together"]
    end
    
    subgraph "Audio Encoding"
        LoadAudio["_load_audio<br/>torchaudio.load"]
        Resample["_resample_wav<br/>Interpolate to target SR"]
        Encode["processor.encode_audios_from_wav<br/>WAV → audio codes"]
        BuildRefList["_encode_reference_audio_codes<br/>Map speaker_id → audio codes"]
    end
    
    subgraph "Text Processing"
        NormalizeText["normalize_text<br/>Clean punctuation, standardize tags"]
        BuildPrefix["_build_prefixed_text<br/>Prepend prompt text"]
        NormalizePrompt["_normalize_prompt_text<br/>Ensure [Sx] prefix"]
    end
    
    subgraph "Conversation Building"
        UserMsg["UserMessage<br/>text: full_text<br/>reference: [codes1, codes2, ...]"]
        AsstMsg["AssistantMessage<br/>audio_codes_list: [concat_prompt]"]
        Conv["Conversation<br/>[[UserMsg, AsstMsg]]"]
    end
    
    Text --> ValidateCount
    RefAudio --> ValidatePairs
    PromptText --> ValidatePairs
    
    ValidateCount --> NormalizeText
    ValidatePairs --> LoadAudio
    
    LoadAudio --> Resample
    Resample --> Encode
    Encode --> BuildRefList
    
    NormalizeText --> BuildPrefix
    PromptText --> NormalizePrompt
    NormalizePrompt --> BuildPrefix
    
    BuildRefList --> UserMsg
    BuildPrefix --> UserMsg
    BuildRefList --> AsstMsg
    UserMsg --> Conv
    AsstMsg --> Conv
```

**Diagram: Speaker Management Pipeline (Code Entity Mapping)**

### Speaker Tag Format

Speaker tags use the format `[S1]`, `[S2]`, ..., `[S5]`. Tags can appear anywhere in the text and are automatically normalized [clis/moss_ttsd_app.py:180-180]().

**Tag Normalization**: The `normalize_text()` function converts shorthand formats like `[1]` to `[S1]` and cleans non-standard characters [clis/moss_ttsd_app.py:180-181]().

### Per-Speaker Voice Cloning

Each speaker can optionally have:
- **Reference audio**: Clean speech (3-10s recommended) [docs/moss_ttsd_model_card.md:28-28]().
- **Prompt text**: Transcript of the reference audio, prefixed with the speaker tag [clis/moss_ttsd_app.py:30-35]().

### Reference Audio Encoding

Reference audio files are processed through several stages:

1. **Loading**: [clis/moss_ttsd_app.py:164-176]() - Load via `torchaudio.load()`, convert to mono.
2. **Resampling**: [clis/moss_ttsd_app.py:150-161]() - Interpolate waveform to the target sampling rate (usually 24kHz).
3. **Encoding**: [clis/moss_ttsd_app.py:244-256]() - Convert waveforms to discrete audio codes via `processor.encode_audios_from_wav()`.
4. **Mapping**: [clis/moss_ttsd_app.py:251-255]() - Create list indexed by speaker ID (1-based) mapping to audio codes.

**Sources**: [clis/moss_ttsd_app.py:150-176](), [clis/moss_ttsd_app.py:244-256]()

---

## Input Format and Message Structure

### UserMessage Fields

For MOSS-TTSD continuation mode:

| Field | Type | Required | Description |
|---|---|---|---|
| `text` | `str` | Yes | Full dialogue text including prompt transcripts and generation target, all with speaker tags [docs/moss_ttsd_model_card.md:136-136](). |
| `reference` | `List[Optional[torch.Tensor]]` | Yes | Per-speaker audio codes list, indexed by speaker ID (0-based) [docs/moss_ttsd_model_card.md:132-132](). |

### AssistantMessage Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `audio_codes_list` | `List[torch.Tensor]` | Yes | Single-element list containing concatenated prompt audio codes for all cloned speakers [docs/moss_ttsd_model_card.md:144-146](). |

### Conversation Structure

```python
# Example structure for 2-speaker continuation
conversations = [
    [
        processor.build_user_message(
            text="[S1] Prompt for S1. [S2] Prompt for S2. [S1] New dialogue...",
            reference=[audio_codes_s1, audio_codes_s2],
        ),
        processor.build_assistant_message(
            audio_codes_list=[concatenated_prompt_audio]
        ),
    ],
]
```

**Sources**: [docs/moss_ttsd_model_card.md:130-148]()

---

## Text Normalization

The `normalize_text()` function implements production-grade text cleaning specifically tuned for dialogue synthesis [clis/moss_ttsd_app.py:179-221]().

### Normalization Steps

1. **Speaker Tag Standardization**: Convert `[1]` → `[S1]`, `[2]` → `[S2]`, etc [clis/moss_ttsd_app.py:180-180]().
2. **Special Character Removal**: Remove characters like `【】《》（）『』「」` and various quote marks [clis/moss_ttsd_app.py:181-181]().
3. **Laughter Detection**: Convert repeated "哈" or "ha ha" to `[笑]` / `[laugh]` tokens [clis/moss_ttsd_app.py:194-195]().
4. **Punctuation Mapping**: Replace long dashes (`——`, `……`, `...`) with commas to manage pauses [clis/moss_ttsd_app.py:197-201]().
5. **Tag Merging**: `_merge_consecutive_speaker_tags` ensures segments from the same speaker are combined to avoid redundant tag overhead [clis/moss_ttsd_app.py:200-221]().

**Implementation**: [clis/moss_ttsd_app.py:179-221]()

---

## Generation Hyperparameters

MOSS-TTSD provides control over audio generation characteristics through sampling hyperparameters [docs/moss_ttsd_model_card.md:42-46]().

| Parameter | Type | Recommended | Description |
|---|---|---:|---|
| `audio_temperature` | `float` | 1.1 | Higher values increase prosodic variation [docs/moss_ttsd_model_card.md:46-46](). |
| `audio_top_p` | `float` | 0.9 | Nucleus sampling cutoff [docs/moss_ttsd_model_card.md:46-46](). |
| `audio_top_k` | `int` | 50 | Restricts choices to top K tokens [docs/moss_ttsd_model_card.md:46-46](). |
| `audio_repetition_penalty` | `float` | 1.1 | Discourages repeating audio patterns [docs/moss_ttsd_model_card.md:46-46](). |
| `max_new_tokens` | `int` | 2000 | Total audio tokens to generate. 1s ≈ 12.5 tokens [clis/moss_ttsd_app.py:21-25](). |

**Sources**: [docs/moss_ttsd_model_card.md:42-46](), [clis/moss_ttsd_app.py:21-25]()

---

## Evaluation Results

MOSS-TTSD-v1.0 has been evaluated using both objective metrics (TTSD-eval) and subjective human preference testing.

### Objective Evaluation: TTSD-eval

The evaluation framework uses forced alignment and speaker verification to measure performance:

```mermaid
graph LR
    Input["Generated Dialogue Audio"]
    
    subgraph "TTSD-eval Framework"
        Align["Forced Alignment<br/>Segment audio by speaker"]
        
        Extract["Speaker Embedding Extraction<br/>SIM Metric"]
        
        ASR["ASR Engine<br/>WER Metric"]
        
        subgraph "Metrics"
            ACC["Speaker Attribution Accuracy<br/>Correct speaker assignment %"]
            SIM["Speaker Similarity<br/>Embedding cosine similarity"]
            WER["Word Error Rate<br/>Transcription accuracy"]
        end
    end
    
    Output["Metric Scores<br/>ACC, SIM, WER"]
    
    Input --> Align
    Align --> Extract
    Align --> ASR
    Extract --> SIM
    Align --> ACC
    ASR --> WER
    
    ACC --> Output
    SIM --> Output
    WER --> Output
```

**Diagram: TTSD-eval Evaluation Framework**

### Performance Summary

MOSS-TTSD demonstrates state-of-the-art results in multi-speaker scenarios:
- **Speaker Attribution Accuracy (ACC)**: Consistently high (>95%) across both Chinese and English, ensuring the right voice speaks the right text.
- **Speaker Similarity (SIM)**: Superior identity maintenance compared to commercial closed-source models like Eleven V3 and Gemini-TTS in zero-shot cloning tasks.
- **Naturalness**: Subjective Elo ratings indicate MOSS-TTSD leads in prosody and authentic interaction rhythm.

---

## Technical Implementation Details

### Audio Encoding Pipeline

Reference audio encoding follows a multi-stage pipeline:

```mermaid
graph TB
    Input["Reference Audio Files<br/>Various formats"]
    
    Load["_load_audio<br/>torchaudio.load<br/>Mono conversion"]
    
    ResampleTarget["_resample_wav<br/>Resample to 24kHz"]
    
    Encode["processor.encode_audios_from_wav<br/>WAV → discrete codes"]
    
    Map["_encode_reference_audio_codes<br/>Map codes to speaker IDs"]
    
    Concat["Concatenate speaker WAVs<br/>for prompt context"]
    
    EncodePrompt["Encode concatenated prompt<br/>for AssistantMessage"]
    
    Output["reference_audio_codes: List[Optional[Tensor]]<br/>prompt_audio: Tensor"]
    
    Input --> Load
    Load --> ResampleTarget
    ResampleTarget --> Encode
    
    Encode --> Map
    Load --> Concat
    Concat --> EncodePrompt
    
    Map --> Output
    EncodePrompt --> Output
```

**Diagram: Reference Audio Encoding Pipeline**

### Prompt Text Construction

Prompt text must be prepended to the dialogue text in continuation mode:

1. **Normalize Prompt**: Ensure each speaker transcript has the correct `[Sx]` prefix [clis/moss_ttsd_app.py:224-232]().
2. **Build Prefix**: Concatenate prompts for all cloned speakers in order [clis/moss_ttsd_app.py:235-241]().
3. **Merge with Dialogue**: Append dialogue text after prompt prefix and normalize the entire sequence [clis/moss_ttsd_app.py:335-342]().

**Sources**: [clis/moss_ttsd_app.py:224-342]()

### Model Access

**Hugging Face Hub**: `OpenMOSS-Team/MOSS-TTSD-v1.0` [clis/moss_ttsd_app.py:22-22]().
**Audio Tokenizer**: `OpenMOSS-Team/MOSS-Audio-Tokenizer` [clis/moss_ttsd_app.py:23-23]().

---

# Page: MOSS-VoiceGenerator

# MOSS-VoiceGenerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/moss_tts_app.py](clis/moss_tts_app.py)
- [clis/moss_voice_generator_app.py](clis/moss_voice_generator_app.py)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)

</details>



This page documents the **MOSS-VoiceGenerator** model, a production-ready voice design system that generates expressive speech from text descriptions without requiring reference audio. For general TTS capabilities with voice cloning from reference audio, see [MOSS-TTS](#4.1). For multi-speaker dialogue generation, see [MOSS-TTSD](#4.2). For implementation details of the underlying MossTTSDelay architecture, see [MossTTSDelay](#3.3.1).

---

## 1. Model Overview

MOSS-VoiceGenerator is a 1.7B parameter instruction-driven voice synthesis model that unifies voice design, style control, and content synthesis into a single system. Unlike traditional TTS systems that require reference audio for voice cloning, MOSS-VoiceGenerator generates custom voices directly from free-form text descriptions (instructions) that specify characteristics such as gender, age, emotion, accent, pace, and tone.

**Key Characteristics:**
- **Architecture**: MossTTSDelay (1.7B parameters) [docs/moss_voice_generator_model_card.md:20-21]()
- **Zero-shot voice design**: No reference audio required [docs/moss_voice_generator_model_card.md:11]()
- **Instruction-timbre alignment**: Learns correspondence between text descriptions and acoustic features [docs/moss_voice_generator_model_card.md:21]()
- **Dual-mode operation**: Standalone synthesis or voice design layer for downstream TTS [docs/moss_voice_generator_model_card.md:11]()
- **Language support**: High-quality synthesis in Chinese and English [docs/moss_voice_generator_model_card.md:16]()
- **Sampling rate**: 24 kHz [clis/moss_voice_generator_app.py:131]()

**Sources**: [docs/moss_voice_generator_model_card.md:1-27](), [clis/moss_voice_generator_app.py:21-131]()

---

## 2. Architecture and Position in Family

### 2.1 Family Integration

```mermaid
graph TB
    subgraph "Voice_Design_Workflow"
        INST["Text Instruction<br/>Gender Age Emotion Accent"]
        TEXT["Content Text<br/>To Synthesize"]
        VG["MOSS-VoiceGenerator<br/>1.7B MossTTSDelay<br/>Instruction-Timbre Alignment"]
        AUDIO["Generated Audio<br/>Custom Voice"]
    end
    
    subgraph "Optional_Voice_Design_Layer"
        VG_DESIGN["VoiceGenerator<br/>Voice Design"]
        DOWNSTREAM["MOSS-TTS<br/>MOSS-TTSD<br/>Downstream Synthesis"]
        VOICE_REF["Generated Voice<br/>as Reference"]
    end
    
    subgraph "Code_Entities"
        PROC["AutoProcessor<br/>normalize_inputs=True"]
        MODEL["AutoModel<br/>MossTTSDelayModel"]
        TOKENIZER["Cat Audio Tokenizer<br/>24kHz to 12.5Hz"]
    end
    
    INST --> PROC
    TEXT --> PROC
    PROC --> MODEL
    MODEL --> TOKENIZER
    TOKENIZER --> AUDIO
    
    VG_DESIGN -.-> VOICE_REF
    VOICE_REF -.-> DOWNSTREAM
    
    VG --> PROC
```

**Diagram 1**: MOSS-VoiceGenerator integration in the MOSS-TTS Family ecosystem.

**Sources**: [docs/moss_voice_generator_model_card.md:9-11](), [clis/moss_voice_generator_app.py:113-128]()

### 2.2 MossTTSDelay Architecture Usage

MOSS-VoiceGenerator employs the `MossTTSDelay` architecture. Voice description instructions and the target text are concatenated and jointly tokenized. This drives the speech generation, enabling unified modeling of timbre design and content synthesis.

**Architectural components:**
- **Backbone**: `MossTTSDelay` transformer with multi-head parallel prediction [docs/moss_voice_generator_model_card.md:21]()
- **Input concatenation**: `instruction` + `text` → tokenized sequence [docs/moss_voice_generator_model_card.md:21]()
- **Delay scheduling**: Time-shifted RVQ layer predictions [docs/moss_voice_generator_model_card.md:21]()
- **Audio tokenizer**: Cat (shared across family) for audio encoding/decoding [clis/moss_voice_generator_app.py:119]()

**Sources**: [docs/moss_voice_generator_model_card.md:20-21](), [clis/moss_voice_generator_app.py:113-128]()

---

## 3. Input and Output Interface

### 3.1 UserMessage Structure

MOSS-VoiceGenerator uses a specialized `UserMessage` structure via `processor.build_user_message` [clis/moss_voice_generator_app.py:143]():

| Field | Type | Required | Description |
|---|---|:---:|---|
| `text` | `str` | Yes | Content text to synthesize. Supports Chinese and English. [docs/moss_voice_generator_model_card.md:139]() |
| `instruction` | `str` | Yes | Voice characteristics description (emotion, speed, pitch, etc.). [docs/moss_voice_generator_model_card.md:140]() |

**Input normalization**: The processor is initialized with `normalize_inputs=True`, which applies text and instruction normalization before tokenization [clis/moss_voice_generator_app.py:116]().

**Sources**: [docs/moss_voice_generator_model_card.md:133-141](), [clis/moss_voice_generator_app.py:113-143]()

### 3.2 Generation Pipeline

```mermaid
graph LR
    subgraph "Input_Processing"
        INST_IN["instruction str"]
        TEXT_IN["text str"]
        BUILD["processor.build_user_message"]
        NORM["normalize_inputs=True"]
        TOK["Tokenization"]
    end
    
    subgraph "Model_Generation"
        BATCH["processor(mode='generation')"]
        GEN["model.generate"]
        DELAY["MossTTSDelay Logic"]
    end
    
    subgraph "Output_Decoding"
        DECODE["processor.decode"]
        EXTRACT["audio_codes_list[0]"]
        AUDIO_OUT["24kHz Waveform"]
    end
    
    INST_IN --> BUILD
    TEXT_IN --> BUILD
    BUILD --> NORM
    NORM --> TOK
    TOK --> BATCH
    BATCH --> GEN
    GEN --> DELAY
    DELAY --> DECODE
    DECODE --> EXTRACT
    EXTRACT --> AUDIO_OUT
```

**Diagram 2**: Data flow from instruction/text inputs to final audio waveform.

**Sources**: [clis/moss_voice_generator_app.py:135-207](), [docs/moss_voice_generator_model_card.md:33-130]()

---

## 4. Usage Patterns

### 4.1 Standalone Voice Generation

The primary usage pattern is standalone generation from instruction and text.

**Code example** [docs/moss_voice_generator_model_card.md:33-130]():

```python
# Initialize processor with normalization
processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-VoiceGenerator",
    trust_remote_code=True,
    normalize_inputs=True,
)

# Build message with instruction
message = processor.build_user_message(
    text="Hey there, stranger!", 
    instruction="Hearty, jovial tavern owner's voice"
)

# Generate
outputs = model.generate(input_ids=input_ids, attention_mask=attention_mask)
audio = processor.decode(outputs)[0].audio_codes_list[0]
```

**Sources**: [docs/moss_voice_generator_model_card.md:33-130](), [clis/moss_voice_generator_app.py:135-143]()

### 4.2 Voice Design Layer Pattern

MOSS-VoiceGenerator can serve as a "design layer" for downstream TTS systems [docs/moss_voice_generator_model_card.md:11](). Users generate a voice timbre using a text instruction, and the resulting audio is then used as reference audio for `MOSS-TTS` or `MOSS-TTSD` to perform high-fidelity voice cloning for long-form content.

**Sources**: [docs/moss_voice_generator_model_card.md:11]()

---

## 5. Hyperparameters and Configuration

### 5.1 Recommended Sampling Parameters

MOSS-VoiceGenerator is **sensitive to decoding hyperparameters** [docs/moss_voice_generator_model_card.md:152]().

| Parameter | Type | Default | Description |
|---|---|---:|---|
| `audio_temperature` | `float` | 1.5 | Controls variation. Higher = more diverse prosody. [docs/moss_voice_generator_model_card.md:147]() |
| `audio_top_p` | `float` | 0.6 | Nucleus sampling cutoff. [docs/moss_voice_generator_model_card.md:148]() |
| `audio_top_k` | `int` | 50 | Top-K sampling. [docs/moss_voice_generator_model_card.md:149]() |
| `audio_repetition_penalty` | `float` | 1.1 | Discourages repeating patterns. [docs/moss_voice_generator_model_card.md:150]() |

**Sources**: [docs/moss_voice_generator_model_card.md:25-27](), [docs/moss_voice_generator_model_card.md:143-152]()

---

## 6. Evaluation and Performance

MOSS-VoiceGenerator was evaluated against other zero-shot voice design systems using 160 internal test samples [docs/moss_voice_generator_model_card.md:160]().

**Evaluation Dimensions:**
1. **Overall Preference**: General subjective quality.
2. **Instruction Following**: Accuracy in reflecting gender, age, tone, and emotion from text.
3. **Naturalness**: Authenticity of breathing, pauses, and vocal nuances.

**Results**: The model outperforms top-tier competitors in arena ratings and subjective win rates across all dimensions [docs/moss_voice_generator_model_card.md:161]().

**Sources**: [docs/moss_voice_generator_model_card.md:158-161]()

---

## 7. Gradio Demo Interface

The model can be interacted with via `clis/moss_voice_generator_app.py` [clis/moss_voice_generator_app.py:1-13]().

### 7.1 Interface Components

```mermaid
graph TB
    subgraph "Gradio_UI_Layout"
        INST_UI["Instruction Textbox"]
        TEXT_UI["Target Text Textbox"]
        GEN_BTN["Generate Button"]
        AUDIO_OUT["Audio Component"]
        EXAMPLES["Example Table"]
    end
    
    subgraph "Backend_Logic"
        LOAD["load_backend (LRU Cache)"]
        INF["run_inference"]
        BUILD_C["build_conversation"]
    end
    
    EXAMPLES -- "Select" --> INST_UI
    EXAMPLES -- "Select" --> TEXT_UI
    GEN_BTN --> INF
    INF --> AUDIO_OUT
    LOAD --> INF
    BUILD_C --> INF
```

**Diagram 3**: UI architecture of the Voice Generator application.

**Key functions**:
- `load_backend`: Caches the model and processor on the specified device [clis/moss_voice_generator_app.py:103-132]().
- `run_inference`: Handles the full pipeline from input to `torchaudio` compatible output [clis/moss_voice_generator_app.py:146-207]().
- `apply_example_selection`: Populates the UI from predefined examples in `assets/text/moss_voice_generator_example_texts.jsonl` [clis/moss_voice_generator_app.py:60-73]().

**Sources**: [clis/moss_voice_generator_app.py:60-207](), [clis/moss_voice_generator_app.py:210-364]()

---

# Page: MOSS-TTS-Realtime

# MOSS-TTS-Realtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_tts_realtime_model_card.md](docs/moss_tts_realtime_model_card.md)
- [moss_tts_realtime/README.md](moss_tts_realtime/README.md)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/example_llm_stream_to_tts.py](moss_tts_realtime/example_llm_stream_to_tts.py)
- [moss_tts_realtime/example_multiturn_stream_to_tts.py](moss_tts_realtime/example_multiturn_stream_to_tts.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



MOSS-TTS-Realtime is a context-aware, multi-turn streaming text-to-speech foundation model designed for real-time voice agents. It natively models dialogue context by conditioning speech generation on both textual and acoustic history from previous conversation turns, enabling incremental audio synthesis with voice consistency and discourse coherence across extended interactions.

This page documents the model's architecture, streaming APIs, and integration patterns for building low-latency voice agents.

---

## 1. Overview

### 1.1 Key Capabilities

MOSS-TTS-Realtime is specialized for interactive spoken dialogue applications:

| Capability | Description |
|------------|-------------|
| **Multi-Turn Context Modeling** | Conditions speech generation on both text and audio from prior dialogue turns, maintaining voice consistency and conversational coherence [docs/moss_tts_realtime_model_card.md:2-4]() |
| **Incremental Streaming Synthesis** | Generates audio incrementally as text arrives, enabling low-latency responses for voice agents [docs/moss_tts_realtime_model_card.md:10-11]() |
| **Zero-Shot Voice Cloning** | Achieves high voice similarity from 3-10s reference audio, with consistency maintained across turns [docs/moss_tts_realtime_model_card.md:14-15]() |
| **Long-Context Support** | Handles up to 32K tokens (approximately 40 minutes) of conversation history via KV cache reuse [docs/moss_tts_realtime_model_card.md:17-18]() |
| **High Performance** | Optimized TTFB of ~180ms and RTF of 0.51 on a single L20 GPU [docs/moss_tts_realtime_model_card.md:39-41]() |

**Sources:** [docs/moss_tts_realtime_model_card.md:1-21](), [moss_tts_realtime/README.md:1-9]()

---

## 2. Architecture

### 2.1 Model Structure

```mermaid
graph TB
    subgraph "Input Space"
        TextTokens["Text Tokens<br/>(from tokenizer)"]
        AudioTokens["Audio Tokens<br/>(from Cat tokenizer)"]
        Context["Historical Context<br/>(previous turns)"]
    end
    
    subgraph "Backbone: MossTTSRealtime.language_model"
        TextEncoder["Text Encoder<br/>32 Transformer Layers<br/>1.7B parameters"]
        KVCache["DynamicCache/StaticCache<br/>Reusable across turns"]
    end
    
    subgraph "Local: MossTTSRealtime.local_transformer"
        LocalTF["Local Transformer<br/>4 Transformer Layers<br/>200M parameters"]
        RVQBlocks["16 RVQ Layers<br/>Autoregressive Generation"]
    end
    
    subgraph "Output Space"
        AudioCodes["Audio Codes<br/>[T, 16] tensor"]
        CatDecoder["AudioStreamDecoder<br/>Tokens → Waveform"]
        Waveform["Audio Waveform<br/>24kHz"]
    end
    
    TextTokens --> TextEncoder
    AudioTokens --> TextEncoder
    Context --> KVCache
    KVCache --> TextEncoder
    
    TextEncoder --> LocalTF
    LocalTF --> RVQBlocks
    RVQBlocks --> AudioCodes
    AudioCodes --> CatDecoder
    CatDecoder --> Waveform
    
    TextEncoder -.->|"Hidden states exposed"| LocalTF
```

The model adopts a hierarchical input design where text tokens and speech tokens are processed at different levels [moss_tts_realtime/README.md:8-9](). 

1.  **Backbone (Qwen3-1.7B)**: Initialized from Qwen3-1.7B [moss_tts_realtime/README.md:16](), this 1.7B-parameter backbone encodes linguistic and contextual information and exposes hidden states to the local Transformer [moss_tts_realtime/README.md:6]().
2.  **Local Transformer**: A 4-block Transformer [moss_tts_realtime/README.md:17]() that autoregressively generates RVQ-based audio tokens [moss_tts_realtime/README.md:6]().
3.  **Cat (Causal Audio Tokenizer)**: Used for high-fidelity waveform synthesis from 16 RVQ layers at 24kHz [moss_tts_realtime/README.md:18-21]().

**Sources:** [moss_tts_realtime/README.md:1-22](), [docs/moss_tts_realtime_model_card.md:23-26]()

---

## 3. Core Components and APIs

### 3.1 Component Architecture

```mermaid
graph TB
    subgraph "Model Layer"
        Model["MossTTSRealtime<br/>(modeling_mossttsrealtime.py)"]
        Tokenizer["AutoTokenizer<br/>(HuggingFace)"]
        Codec["MOSS-Audio-Tokenizer<br/>(Cat)"]
    end
    
    subgraph "Processing Layer"
        Processor["MossTTSRealtimeProcessor<br/>(processing_mossttsrealtime.py)"]
        Inferencer["MossTTSRealtimeInference<br/>(streaming_mossttsrealtime.py)"]
    end
    
    subgraph "Streaming Layer"
        Session["MossTTSRealtimeStreamingSession<br/>(streaming_mossttsrealtime.py)"]
        Decoder["AudioStreamDecoder<br/>(streaming_mossttsrealtime.py)"]
    end
    
    subgraph "Application Layer"
        GradioApp["app.py<br/>(Gradio Demo)"]
        LLMStream["example_llm_stream_to_tts.py"]
        MultiTurn["example_multiturn_stream_to_tts.py"]
    end
    
    Model --> Inferencer
    Tokenizer --> Processor
    Codec --> Decoder
    
    Inferencer --> Session
    Processor --> Session
    Codec --> Session
    
    Session --> GradioApp
    Session --> LLMStream
    Session --> MultiTurn
```

**Sources:** [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-185](), [moss_tts_realtime/example_llm_stream_to_tts.py:139-185]()

### 3.2 Key Classes

#### MossTTSRealtimeInference
A step-wise inference wrapper that exposes a prefill/step/finish API for streaming usage [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-39](). It manages the `past_key_values` and `attention_mask` for context reuse [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:63-64]().

#### MossTTSRealtimeStreamingSession
The primary interface for handling incremental text deltas. It supports:
- `push_text(text_delta)`: Receives string fragments and returns generated audio frames [moss_tts_realtime/example_llm_stream_to_tts.py:164]().
- `end_text()`: Signals the end of a text stream and flushes remaining buffers [moss_tts_realtime/example_llm_stream_to_tts.py:169]().
- `drain()`: Continues generating audio until the EOS token is reached [moss_tts_realtime/example_llm_stream_to_tts.py:175]().
- `reset_turn()`: Prepares for a new turn while optionally keeping the KV cache for context [moss_tts_realtime/example_multiturn_stream_to_tts.py:321-326]().

#### AudioStreamDecoder
Buffers and decodes audio tokens into waveforms.
- `push_tokens(tokens)`: Adds RVQ tokens to the decoder buffer [moss_tts_realtime/example_llm_stream_to_tts.py:81]().
- `audio_chunks()`: Yields decoded PCM chunks [moss_tts_realtime/example_llm_stream_to_tts.py:82]().

**Sources:** [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:16-185](), [moss_tts_realtime/example_llm_stream_to_tts.py:139-186]()

---

## 4. Usage Patterns

### 4.1 Incremental Synthesis with LLMs

MOSS-TTS-Realtime is designed to work with streaming LLM outputs. As the LLM yields characters or tokens, they are pushed to the TTS session.

```python
# From example_llm_stream_to_tts.py
def run_streaming_tts(session, codec, decoder, text_deltas):
    with codec.streaming(batch_size=1):
        for delta in text_deltas:
            # Feed incremental text
            audio_frames = session.push_text(delta)
            # Yield playable audio chunks
            yield from decode_audio_frames(audio_frames, decoder, ...)
        
        # Finalize turn
        audio_frames = session.end_text()
        yield from decode_audio_frames(audio_frames, decoder, ...)
        
        # Drain until EOS
        while True:
            audio_frames = session.drain(max_steps=1)
            if not audio_frames: break
            yield from decode_audio_frames(audio_frames, decoder, ...)
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:139-186](), [moss_tts_realtime/example_multiturn_stream_to_tts.py:115-145]()

### 4.2 Multi-Turn Context Awareness

To maintain voice consistency and discourse coherence, the `reset_turn` method allows reusing the KV cache from previous turns [moss_tts_realtime/example_multiturn_stream_to_tts.py:170-178]().

```python
# Turn 1
session.reset_turn(user_text="Hi!", include_system_prompt=True, reset_cache=True)
# ... generate Turn 1 audio ...

# Turn 2 (Reuse context)
session.reset_turn(user_text="What's the weather?", include_system_prompt=False, reset_cache=False)
# ... generate Turn 2 audio ...
```

**Sources:** [moss_tts_realtime/example_multiturn_stream_to_tts.py:321-344](), [docs/moss_tts_realtime_model_card.md:10-11]()

---

## 5. Gradio Demo Usage

The Gradio application (`app.py`) demonstrates real-time streaming using a `BufferedAudioTracker` to manage playback timing and a `TokenChunkStream` to simulate incremental text arrival [moss_tts_realtime/app.py:162-198]().

### Running the Demo
```bash
python3 app.py
```
The demo includes a `StreamingTTSDemo` class that orchestrates the `MossTTSRealtimeStreamingSession` and handles the pre-buffering logic required for smooth audio playback over web interfaces [moss_tts_realtime/app.py:801-970]().

**Sources:** [moss_tts_realtime/app.py:13-25](), [docs/moss_tts_realtime_model_card.md:147-154]()

---

# Page: MOSS-SoundEffect

# MOSS-SoundEffect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/moss_sound_effect_app.py](clis/moss_sound_effect_app.py)
- [clis/moss_ttsd_app.py](clis/moss_ttsd_app.py)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)

</details>



**MOSS-SoundEffect** is the environmental sound and sound effect generation model in the MOSS-TTS Family. It specializes in generating high-fidelity ambient soundscapes, action sounds, and acoustic effects directly from text descriptions. Unlike the speech-focused models in the family (MOSS-TTS, MOSS-TTSD, MOSS-TTS-Realtime), MOSS-SoundEffect targets **non-speech audio generation** for content creation workflows including film, games, podcasts, and immersive interactive experiences [docs/moss_sound_effect_model_card.md:1-10]().

For speech synthesis capabilities, see [MOSS-TTS](#4.1). For multi-speaker dialogue, see [MOSS-TTSD](#4.2). For architectural details of the underlying pattern scheduling system, see [MossTTSDelay](#3.3.1).

Sources: [docs/moss_sound_effect_model_card.md:1-10](), [docs/moss_sound_effect_model_card.md:26-29]()

---

## 1. System Overview

MOSS-SoundEffect is an 8-billion parameter model built on the `MossTTSDelay` architecture [docs/moss_sound_effect_model_card.md:33-34](). It accepts text descriptions of sounds (via the `ambient_sound` parameter) and generates corresponding audio at 24kHz sampling rate [clis/moss_sound_effect_app.py:51](). The model achieves controllable duration synthesis through explicit token count specification, where approximately **12.5 tokens correspond to 1 second** of audio [clis/moss_sound_effect_app.py:21]().

The model operates in the same discrete audio token space as other MOSS-TTS Family members, using the shared **MOSS-Audio-Tokenizer (Cat)** for encoding and decoding [docs/moss_sound_effect_model_card.md:33-34](). This architectural unification enables consistent audio quality and potential composability with speech models for complex soundscape design.

Sources: [docs/moss_sound_effect_model_card.md:33-34](), [clis/moss_sound_effect_app.py:21,51]()

---

## 2. Architecture and Technical Foundation

### 2.1 Core Architecture

MOSS-SoundEffect implements the **MossTTSDelay** architecture, characterized by:

- **Multi-head parallel RVQ prediction** with delay-pattern scheduling [docs/moss_sound_effect_model_card.md:33-34]().
- **Residual Vector Quantization (RVQ)** codebook structure [docs/moss_sound_effect_model_card.md:34]().
- **Autoregressive token generation** with time-shifted codebook alignment [docs/moss_sound_effect_model_card.md:34]().
- **Frame rate**: 12.5 Hz (80ms per frame) [clis/moss_sound_effect_app.py:21]().
- **Sampling rate**: 24,000 Hz [clis/moss_sound_effect_app.py:51]().

**MOSS-SoundEffect: From Natural Language to Audio Codes**
```mermaid
graph TB
    subgraph Input["Input Processing Space"]
        TEXT["ambient_sound text<br/>'Thunder rolls while rain falls...'"]
        DURATION["tokens parameter<br/>(1s ≈ 12.5 tokens)"]
    end
    
    subgraph Processor["Code Entity: AutoProcessor / MossTTSDelayProcessor"]
        BUILD_MSG["build_user_message()<br/>[clis/moss_sound_effect_app.py:82-93]"]
        TOKENIZE["Text Tokenization<br/>via tiktoken"]
        BATCH["processor(mode='generation')<br/>[clis/moss_sound_effect_app.py:121]"]
    end
    
    subgraph Model["Code Entity: AutoModel / MossTTSDelayModel (8B)"]
        GENERATE["model.generate()<br/>[clis/moss_sound_effect_app.py:123-134]"]
        BACKBONE["Qwen3 Transformer Backbone"]
        DELAY["Delay Pattern Scheduling<br/>[docs/moss_sound_effect_model_card.md:33-34]"]
    end
    
    subgraph Tokenizer["Code Entity: MOSS-Audio-Tokenizer (Cat)"]
        DECODE["processor.decode()<br/>[clis/moss_sound_effect_app.py:136]"]
        WAVEFORM["Waveform Reconstruction<br/>24kHz Audio"]
    end
    
    TEXT --> BUILD_MSG
    DURATION --> BUILD_MSG
    BUILD_MSG --> TOKENIZE
    TOKENIZE --> BATCH
    BATCH --> GENERATE
    GENERATE --> BACKBONE
    BACKBONE --> DELAY
    DELAY --> DECODE
    DECODE --> WAVEFORM
```

Sources: [docs/moss_sound_effect_model_card.md:33-34](), [clis/moss_sound_effect_app.py:21,82-93,121-136]()

### 2.2 Delay Pattern Scheduling

The delay pattern mechanism staggers RVQ codebook predictions across timesteps, enabling stable long-form generation and reducing error propagation [docs/moss_sound_effect_model_card.md:33-34](). A text prompt is tokenized and fed into the Delay-pattern autoregressive model to predict RVQ audio tokens over time [docs/moss_sound_effect_model_card.md:34]().

Sources: [docs/moss_sound_effect_model_card.md:33-34]()

---

## 3. Sound Categories and Coverage

MOSS-SoundEffect supports a broad sound taxonomy covering four primary categories [docs/moss_sound_effect_model_card.md:20-24]():

| Category | Examples | Use Cases |
|----------|----------|-----------|
| **Natural Environments** | "Fresh snow crunching under footsteps", "Thunder and rain" | Documentary, nature scenes, ambient background |
| **Urban Environments** | "Sports car roaring past on highway", "Subway train arriving" | City scenes, transportation, public spaces |
| **Animals & Creatures** | "Early morning park with birds chirping", "Crickets at night" | Wildlife, pets, natural soundscapes |
| **Human Actions** | "Clear footsteps echoing on concrete", "Door creaking open" | Foley effects, action cues, interactive feedback |

The model is trained to generate sounds with realistic acoustic characteristics including environmental texture and action-level cues [docs/moss_sound_effect_model_card.md:18-19]().

Sources: [docs/moss_sound_effect_model_card.md:18-24]()

---

## 4. Input Format and Message Structure

### 4.1 UserMessage Fields

MOSS-SoundEffect uses specific fields in `UserMessage` to specify sound descriptions and constraints [docs/moss_sound_effect_model_card.md:138-142]():

**MOSS-SoundEffect Message Data Flow**
```mermaid
graph LR
    subgraph Input_Data["Input Data"]
        S_DESC["'雷声隆隆，雨声淅沥。'"]
        S_DUR["Duration: 5.0s"]
    end
    
    subgraph Processor_Entity["Code Entity: AutoProcessor"]
        BUILD["build_user_message()<br/>[clis/moss_sound_effect_app.py:82]"]
        CALC["expected_tokens = dur * 12.5<br/>[clis/moss_sound_effect_app.py:87]"]
    end
    
    subgraph Message_Object["Code Entity: UserMessage"]
        AMBIENT["field: ambient_sound"]
        TOKENS["field: tokens"]
    end
    
    S_DESC --> BUILD
    S_DUR --> CALC
    BUILD --> AMBIENT
    CALC --> TOKENS
```

**Field Specifications** [docs/moss_sound_effect_model_card.md:138-142]():

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `ambient_sound` | `str` | Yes | Description of environment sound & sound effect |
| `tokens` | `int` | No | Expected number of audio tokens. **1s ≈ 12.5 tokens**. |

Sources: [docs/moss_sound_effect_model_card.md:138-142](), [clis/moss_sound_effect_app.py:82-87]()

### 4.2 Duration Control

Duration is controlled via the `tokens` parameter. The Gradio demo [clis/moss_sound_effect_app.py:87-91]() provides a user-friendly mechanism that converts seconds to tokens automatically:

```python
# From clis/moss_sound_effect_app.py:87
expected_tokens = max(1, int(float(duration_seconds) * TOKENS_PER_SECOND))
user_kwargs = {
    "ambient_sound": ambient_sound,
    "tokens": expected_tokens,
}
```

Sources: [clis/moss_sound_effect_app.py:21,87-91](), [docs/moss_sound_effect_model_card.md:142]()

---

## 5. Usage Patterns

### 5.1 Basic Generation Workflow

The minimal workflow for sound effect generation [docs/moss_sound_effect_model_card.md:49-134]():

1.  **Initialize Processor**: Load `AutoProcessor` and move the `audio_tokenizer` to the target device [docs/moss_sound_effect_model_card.md:89-93]().
2.  **Initialize Model**: Load `AutoModel` with specific `attn_implementation` and `torch_dtype` [docs/moss_sound_effect_model_card.md:103-108]().
3.  **Prepare Conversation**: Use `processor.build_user_message(ambient_sound=...)` [docs/moss_sound_effect_model_card.md:98-101]().
4.  **Generate**: Call `model.generate()` with the processed batch [docs/moss_sound_effect_model_card.md:123-127]().
5.  **Decode**: Use `processor.decode()` to retrieve audio codes and save via `torchaudio` [docs/moss_sound_effect_model_card.md:129-133]().

Sources: [docs/moss_sound_effect_model_card.md:89-133]()

### 5.2 Gradio Web Interface

A production-ready Gradio demo is provided at `clis/moss_sound_effect_app.py` [clis/moss_sound_effect_app.py:18-209]().

**Key Interface Components**:
- **Ambient Sound Description**: Textbox for sound specification [clis/moss_sound_effect_app.py:221-225]().
- **Duration slider**: 1-60 seconds with automatic token conversion [clis/moss_sound_effect_app.py:226-232]().
- **Sampling parameters**: Accordion for `audio_temperature`, `audio_top_p`, etc. [clis/moss_sound_effect_app.py:234-269]().

Sources: [clis/moss_sound_effect_app.py:18-269]()

---

## 6. Generation Hyperparameters

### 6.1 Recommended Settings

MOSS-SoundEffect uses specific recommended defaults for optimal audio quality [docs/moss_sound_effect_model_card.md:40-42]():

| Parameter | Recommended Default | Description |
|-----------|---------------------|-------------|
| `audio_temperature` | **1.5** | Higher values increase variation in texture and timing. |
| `audio_top_p` | **0.6** | Nucleus sampling threshold. Lower values are more conservative. |
| `audio_top_k` | **50** | Limits sampling vocabulary to top-K tokens. |
| `audio_repetition_penalty` | **1.2** | Discourages repetitive looping patterns in audio. |
| `max_new_tokens` | **4096** | Maximum length of the generated sequence. |

Sources: [docs/moss_sound_effect_model_card.md:40-42](), [clis/moss_sound_effect_app.py:20,130-133]()

---

## 7. Implementation Details

### 7.1 Attention Backend Resolution

The model supports multiple attention implementations with automatic fallback logic in `clis/moss_sound_effect_app.py` [clis/moss_sound_effect_app.py:55-79]():

1.  **FlashAttention 2**: Preferred for CUDA devices with compute capability >= 8.0 [clis/moss_sound_effect_app.py:65-72]().
2.  **SDPA**: PyTorch Scaled Dot Product Attention for standard CUDA fallback [clis/moss_sound_effect_app.py:75-76]().
3.  **Eager**: Standard implementation for CPU fallback [clis/moss_sound_effect_app.py:79]().

Sources: [clis/moss_sound_effect_app.py:55-79]()

### 7.2 Backend Loading and Caching

The system uses `functools.lru_cache` to ensure the model and processor are loaded only once during application runtime [clis/moss_sound_effect_app.py:24-52]():

```python
# clis/moss_sound_effect_app.py:24
@functools.lru_cache(maxsize=1)
def load_backend(model_path: str, device_str: str, attn_implementation: str):
    # ... logic to load AutoProcessor and AutoModel ...
    return model, processor, device, sample_rate
```

Sources: [clis/moss_sound_effect_app.py:24-52]()

---

## 8. Model Specifications

| Specification | Value |
|---------------|-------|
| **Model Name** | MOSS-SoundEffect [docs/moss_sound_effect_model_card.md:1]() |
| **Architecture** | MossTTSDelay [docs/moss_sound_effect_model_card.md:33]() |
| **Parameters** | 8B (Shared with Delay backbone) [docs/moss_ttsd_model_card.md:40]() |
| **Sampling Rate** | 24,000 Hz [clis/moss_sound_effect_app.py:51]() |
| **Token-to-Time Ratio** | 12.5 tokens/second [clis/moss_sound_effect_app.py:21]() |
| **Max New Tokens** | 4096 [clis/moss_sound_effect_app.py:20]() |
| **Hugging Face Path** | `OpenMOSS-Team/MOSS-SoundEffect` [clis/moss_sound_effect_app.py:18]() |

Sources: [docs/moss_sound_effect_model_card.md:1,33](), [docs/moss_ttsd_model_card.md:40](), [clis/moss_sound_effect_app.py:18,20,21,51]()

---

# Page: Implementation Guide

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



This document provides a comprehensive technical reference for developers and researchers implementing, extending, or debugging MOSS-TTS models. It covers the internal architecture of the delay-pattern models (`MossTTSDelay`), the hierarchical local transformer models (`MossTTSLocal`), the streaming inference pipeline, and attention implementation details.

For architectural overview and model selection guidance, see [Architecture](#3). For API usage patterns and end-user interfaces, see [User Interfaces](#6).

---

## 5.1 Core Components

The MOSS-TTS implementation is built around specialized model classes, processors, and structured message protocols. While the family shares a common interface, implementations diverge between the **Delay** (multi-head parallel) and **Local** (temporal + depth) architectures.

### Component Architecture (Delay & Realtime)

```mermaid
graph TB
    subgraph "User Input Layer"
        UM["UserMessage"]
        AM["AssistantMessage"]
    end
    
    subgraph "Processing Layer"
        PROC["MossTTSDelayProcessor"]
        NORM["_normalize_message()"]
        UNIFY["_get_unified_codes()"]
        PAD["_pad()"]
        ENC_PATH["encode_audios_from_path()"]
    end
    
    subgraph "Model Layer"
        MODEL["MossTTSDelayModel / MossTTSRealtime"]
        EMB["get_input_embeddings()"]
        LM["language_model: Qwen3Model"]
        EMB_EXT["emb_ext: ModuleList"]
        HEADS["lm_heads: ModuleList"]
    end
    
    subgraph "Generation Layer"
        FWD["forward()"]
        GEN["generate()"]
        STR["MossTTSRealtimeInference"]
    end
    
    subgraph "Audio Tokenizer Layer"
        TOKENIZER["MOSS-Audio-Tokenizer (Cat)"]
        BATCH_ENC["batch_encode()"]
        DECODE["decode()"]
    end
    
    UM --> PROC
    AM --> PROC
    PROC --> NORM
    NORM --> UNIFY
    UNIFY --> PAD
    PAD --> MODEL
    
    PROC --> ENC_PATH
    ENC_PATH --> TOKENIZER
    
    MODEL --> EMB
    EMB --> LM
    EMB --> EMB_EXT
    MODEL --> FWD
    MODEL --> GEN
    FWD --> HEADS
    
    STR --> MODEL
    
    MODEL --> TOKENIZER
    TOKENIZER --> DECODE
```

**Sources:** [moss_tts_delay/modeling_moss_tts.py:159-195](), [moss_tts_delay/processing_moss_tts.py:148-230](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-68]()

### Key Classes

| Class | Purpose | Source |
|:---|:---|:---|
| `MossTTSDelayModel` | Multi-head transformer for 8B models. | [moss_tts_delay/modeling_moss_tts.py:159-165]() |
| `MossTTSLocalTransformer` | Hierarchical temporal+depth model (1.7B). | [moss_tts_local/modeling_moss_tts.py:178-185]() |
| `MossTTSDelayProcessor` | Handles tokenization, audio encoding, and delay patterns. | [moss_tts_delay/processing_moss_tts.py:148-160]() |
| `UserMessage` | Dataclass for structured user prompts and references. | [moss_tts_delay/processing_moss_tts.py:54-63]() |
| `AssistantMessage` | Dataclass for model-generated text and audio codes. | [moss_tts_delay/processing_moss_tts.py:124-127]() |

For details, see [Core Components](#5.1).

---

## 5.2 Generation Pipeline

The generation pipeline handles the transformation of text and audio embeddings through the backbone to predict multi-channel RVQ tokens.

### Forward Pass Logic
The models use an additive embedding strategy where text embeddings from the backbone are summed with audio embeddings from `emb_ext`.

```python
# Additive embedding combination in MossTTSDelay
inputs_embeds = self.language_model.get_input_embeddings()(input_ids[..., 0])
for i, embed_layer in enumerate(self.emb_ext):
    inputs_embeds = inputs_embeds + embed_layer(input_ids[..., i + 1])
```
**Sources:** [moss_tts_delay/modeling_moss_tts.py:196-213]()

### Autoregressive Loop
The `generate()` method manages a complex state machine to handle audio start/stop tokens and the delay pattern scheduling.

1. **Text Sampling:** Predicted from `lm_heads[0]`.
2. **Audio Sampling:** Predicted from `lm_heads[1:n_vq+1]`.
3. **Delay Scheduling:** Logic in `generate()` ensures that audio codes are only sampled when the `delayed_lengths` counter matches the RVQ layer index.

**Sources:** [moss_tts_delay/modeling_moss_tts.py:392-525](), [moss_tts_local/README.md:64-74]()

For details, see [Generation Pipeline](#5.2).

---

## 5.3 Audio Processing

Audio is interfaced through discrete codes generated by the **Cat** (Causal Audio Tokenizer).

### Delay Pattern Mechanism
The `MossTTSDelay` architecture uses a staggered pattern to allow the model to predict multiple RVQ layers in a single forward pass while maintaining causality.

```python
# Staggering codes: VQ_0 starts at T=0, VQ_1 at T=1, etc.
for i in range(codes.shape[1]):
    delayed_tokens[i : i + codes.shape[0], i] = codes[:, i]
```
**Sources:** [moss_tts_delay/processing_moss_tts.py:516-525]()

### Local Transformer Synchronization
In contrast, `MossTTSLocal` uses **Time-Synchronous Generation**. In each time step $t$, the model predicts the entire block of RVQ tokens for that frame using a lightweight **Depth Transformer**.

**Sources:** [moss_tts_local/README.md:11-19](), [moss_tts_local/README.md:71-74]()

### Real-time Streaming
Streaming is implemented via `MossTTSRealtimeStreamingSession`, which utilizes `AudioStreamDecoder` to incrementally convert generated tokens into playable PCM audio.

**Sources:** [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:237-250](), [moss_tts_realtime/app.py:200-210]()

For details, see [Audio Processing](#5.3).

---

## 5.4 Attention Implementation

MOSS-TTS dynamically selects the most efficient attention backend based on the available hardware and environment.

### Backend Resolution Logic

```mermaid
graph TD
    START["resolve_attn_implementation()"]
    CUDA{"Is CUDA?"}
    FLASH_INST{"flash_attn installed?"}
    AMP_CAP{"Compute Capability >= 8.0?"}
    DTYPE{"Dtype BF16/FP16?"}
    
    FLASH2["flash_attention_2"]
    SDPA["sdpa (PyTorch)"]
    EAGER["eager"]
    
    START --> CUDA
    CUDA -- No --> EAGER
    CUDA -- Yes --> FLASH_INST
    FLASH_INST -- No --> SDPA
    FLASH_INST -- Yes --> DTYPE
    DTYPE -- No --> SDPA
    DTYPE -- Yes --> AMP_CAP
    AMP_CAP -- Yes --> FLASH2
    AMP_CAP -- No --> SDPA
```

**Sources:** [moss_tts_local/README.md:127-147](), [moss_tts_delay/modeling_moss_tts.py:97-100]()

### Key Implementation Details
- **FlashAttention 2:** Preferred for Ampere+ GPUs (A100, H100, RTX 30/40 series).
- **SDPA:** Uses PyTorch's `scaled_dot_product_attention` which kernels like memory-efficient attention.
- **Eager:** Fallback implementation for CPUs or debugging.

For details, see [Attention Implementation](#5.4).

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_delay/configuration_moss_tts.py](moss_tts_delay/configuration_moss_tts.py)
- [moss_tts_delay/inference_utils.py](moss_tts_delay/inference_utils.py)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)

</details>



This page documents the fundamental classes and data structures that implement the MOSS-TTS Delay architecture. It covers the model class (`MossTTSDelayModel`), processor class (`MossTTSDelayProcessor`), and message classes (`UserMessage`, `AssistantMessage`) that work together to perform text-to-speech generation. For details on the generation pipeline and forward pass mechanics, see [Generation Pipeline](#5.2). For audio encoding/decoding specifics, see [Audio Processing](#5.3).

---

## Component Overview

The MOSS-TTS Delay architecture is built on four core components that form a complete processing pipeline:

**Natural Language Space to Code Entity Space Mapping**

```mermaid
graph TB
    subgraph "Message Layer (Data Structures)"
        UM["UserMessage<br/>[moss_tts_delay/processing_moss_tts.py:54-121]"]
        AM["AssistantMessage<br/>[moss_tts_delay/processing_moss_tts.py:123-134]"]
    end
    
    subgraph "Processor Layer (Orchestration)"
        PROC["MossTTSDelayProcessor<br/>[moss_tts_delay/processing_moss_tts.py:148-931]"]
        TOK["tokenizer<br/>PreTrainedTokenizerBase"]
        ATOKENIZER["audio_tokenizer<br/>MOSS-Audio-Tokenizer"]
    end
    
    subgraph "Model Layer (Computation)"
        MODEL["MossTTSDelayModel<br/>[moss_tts_delay/modeling_moss_tts.py:159-526]"]
        LM["language_model<br/>Qwen3Model"]
        EMB["emb_ext<br/>ModuleList[Embedding]"]
        HEADS["lm_heads<br/>ModuleList[Linear]"]
    end
    
    subgraph "Output Layer (Results)"
        OUT["MossTTSDelayOutputWithPast<br/>[moss_tts_delay/modeling_moss_tts.py:53-87]"]
    end
    
    UM -->|"build_user_message()"| PROC
    AM -->|"build_assistant_message()"| PROC
    
    PROC -->|"__call__()"| MODEL
    TOK -->|"encode/decode text"| PROC
    ATOKENIZER -->|"encode/decode audio"| PROC
    
    MODEL -->|"forward()"| OUT
    LM -->|"backbone processing"| MODEL
    EMB -->|"VQ embeddings"| MODEL
    HEADS -->|"multi-head prediction"| MODEL
    
    OUT -->|"decode()"| PROC
    PROC -->|"returns"| AM
```

**Sources**: [moss_tts_delay/modeling_moss_tts.py:1-526](), [moss_tts_delay/processing_moss_tts.py:1-931]()

---

## MossTTSDelayModel

### Class Definition and Inheritance

`MossTTSDelayModel` is the primary model class for the Delay Pattern architecture. It inherits from `MossTTSDelayPreTrainedModel`, which provides standard HuggingFace integration:

```mermaid
graph TB
    PTM["PreTrainedModel<br/>transformers.modeling_utils"]
    MPTM["MossTTSDelayPreTrainedModel<br/>[moss_tts_delay/modeling_moss_tts.py:91-136]"]
    MDM["MossTTSDelayModel<br/>[moss_tts_delay/modeling_moss_tts.py:159-526]"]
    
    PTM -->|"inherits"| MPTM
    MPTM -->|"inherits"| MDM
    
    MPTM -.->|"supports"| FA2["_supports_flash_attn_2 = True"]
    MPTM -.->|"supports"| SDPA["_supports_sdpa = True"]
    MPTM -.->|"supports"| GC["supports_gradient_checkpointing = True"]
```

**Key class attributes**:
- `config_class = MossTTSDelayConfig` [moss_tts_delay/modeling_moss_tts.py:92-92]()
- `base_model_prefix = "model"` [moss_tts_delay/modeling_moss_tts.py:93-93]()
- `_supports_flash_attn_2 = True` [moss_tts_delay/modeling_moss_tts.py:98-98]()
- `_supports_sdpa = True` [moss_tts_delay/modeling_moss_tts.py:99-99]()
- `_no_split_modules = ["Qwen3DecoderLayer"]` [moss_tts_delay/modeling_moss_tts.py:95-95]()

**Sources**: [moss_tts_delay/modeling_moss_tts.py:91-135]()

---

### Model Architecture Components

The model consists of four primary components initialized in `__init__()`:

| Component | Type | Shape/Size | Purpose |
|-----------|------|------------|---------|
| `language_model` | `Qwen3Model` | Based on `MossTTSDelayConfig.language_config` | Backbone transformer for sequence processing |
| `emb_ext` | `nn.ModuleList[Embedding]` | `[n_vq]` embeddings | VQ channel embeddings (channels 1 to n_vq) |
| `lm_heads` | `nn.ModuleList[Linear]` | `[n_vq + 1]` heads | Multi-head prediction layers |
| `config` | `MossTTSDelayConfig` | — | Model configuration |

**Embedding architecture**:
```mermaid
graph LR
    INPUT["input_ids<br/>[B, S, n_vq+1]"]
    
    subgraph "Channel 0: Text/Semantic"
        EMB0["language_model.embed_tokens<br/>vocab_size → hidden_size"]
    end
    
    subgraph "Channels 1 to n_vq: VQ Codes"
        EMB1["emb_ext[0]<br/>audio_vocab_size+1 → hidden_size"]
        EMB2["emb_ext[1]<br/>audio_vocab_size+1 → hidden_size"]
        EMBDOTS["..."]
        EMBN["emb_ext[n_vq-1]<br/>audio_vocab_size+1 → hidden_size"]
    end
    
    SUM["Sum embeddings<br/>inputs_embeds<br/>[B, S, hidden_size]"]
    
    INPUT -->|"[:, :, 0]"| EMB0
    INPUT -->|"[:, :, 1]"| EMB1
    INPUT -->|"[:, :, 2]"| EMB2
    INPUT -->|"[:, :, n_vq]"| EMBN
    
    EMB0 -->|"+"| SUM
    EMB1 -->|"+"| SUM
    EMB2 -->|"+"| SUM
    EMBN -->|"+"| SUM
```

**Sources**: [moss_tts_delay/modeling_moss_tts.py:164-194](), [moss_tts_delay/modeling_moss_tts.py:196-213]()

---

### Multi-Head Prediction

The model uses `(n_vq + 1)` prediction heads for parallel token generation [moss_tts_delay/modeling_moss_tts.py:185-191]():

| Head Index | Vocabulary Size | Purpose | Masking |
|------------|-----------------|---------|---------|
| 0 | `language_config.vocab_size` | Text/semantic tokens | None |
| 1 to n_vq | `audio_vocab_size + 1` | VQ codebook tokens | Last token masked to `-inf` |

The masking logic prevents prediction of the padding token index (defined as `audio_pad_code` in config) [moss_tts_delay/modeling_moss_tts.py:292-300]():

```python
# From forward() method
for i, (hs, head) in enumerate(zip(hidden_states_for_heads, self.lm_heads)):
    logits = head(hs)
    if i > 0:  # Audio heads only
        logits[..., -1] = float("-inf") # Mask audio_pad_code
    layer_logits.append(logits)
```

**Sources**: [moss_tts_delay/modeling_moss_tts.py:185-191](), [moss_tts_delay/modeling_moss_tts.py:292-300](), [moss_tts_delay/configuration_moss_tts.py:56-57]()

---

### Key Methods

#### `get_input_embeddings(input_ids)`

Combines embeddings from all channels (text + VQ) into a single representation [moss_tts_delay/modeling_moss_tts.py:196-213]():

```python
def get_input_embeddings(self, input_ids: torch.LongTensor) -> torch.Tensor:
    """
    Args:
        input_ids: Shape (Batch, Seq_Len, 1 + n_vq)
    Returns:
        inputs_embeds: Shape (Batch, Seq_Len, hidden_size)
    """
    # Base text/semantic embedding
    inputs_embeds = self.language_model.get_input_embeddings()(input_ids[..., 0])
    
    # Add VQ embeddings from emb_ext ModuleList
    for i, embed_layer in enumerate(self.emb_ext):
        inputs_embeds = inputs_embeds + embed_layer(input_ids[..., i + 1])
    
    return inputs_embeds
```

**Sources**: [moss_tts_delay/modeling_moss_tts.py:196-213]()

#### `forward(input_ids, attention_mask, labels, ...)`

Performs the forward pass with multi-head loss calculation [moss_tts_delay/modeling_moss_tts.py:225-390](). Key steps:

1. **Embedding**: Combine text and VQ embeddings via `get_input_embeddings()`.
2. **Backbone**: Process through `Qwen3Model` to get hidden states.
3. **Projection**: Apply each head in `lm_heads` to corresponding hidden states.
4. **Loss**: Calculate per-channel cross-entropy loss with optional `channelwise_loss_weight` [moss_tts_delay/modeling_moss_tts.py:309-378]().

The method returns `MossTTSDelayOutputWithPast` [moss_tts_delay/modeling_moss_tts.py:53-87]().

**Sources**: [moss_tts_delay/modeling_moss_tts.py:225-390]()

#### `generate(input_ids, attention_mask, max_new_tokens, ...)`

Autoregressive generation loop with delay pattern scheduling [moss_tts_delay/modeling_moss_tts.py:392-525](). This method implements the core Delay Pattern logic where VQ channels are generated with time offsets. Key features:

- **Delay tracking**: Uses `audio_lengths` and `delayed_lengths` to manage VQ channel generation timing [moss_tts_delay/modeling_moss_tts.py:438-450]().
- **Sampling control**: Uses `sample_token` utility with separate temperature/top-p/top-k for text vs audio [moss_tts_delay/modeling_moss_tts.py:480-510]().
- **Repetition penalty**: Applied via `apply_repetition_penalty_delay_pattern` to prevent repetitive audio [moss_tts_delay/inference_utils.py:62-108]().

**Sources**: [moss_tts_delay/modeling_moss_tts.py:392-525](), [moss_tts_delay/inference_utils.py:62-146]()

---

## MossTTSDelayProcessor

### Role and Responsibilities

`MossTTSDelayProcessor` extends `ProcessorMixin` [moss_tts_delay/processing_moss_tts.py:148-148]() and serves as the interface between raw inputs and model tensors. It manages three critical components:

```mermaid
graph TB
    PROC["MossTTSDelayProcessor<br/>[moss_tts_delay/processing_moss_tts.py:148-148]"]
    
    subgraph "Component Attributes"
        TOK["tokenizer<br/>PreTrainedTokenizerBase<br/>[moss_tts_delay/processing_moss_tts.py:165-165]"]
        ATOK["audio_tokenizer<br/>MOSS-Audio-Tokenizer<br/>[moss_tts_delay/processing_moss_tts.py:166-166]"]
        CFG["model_config<br/>MossTTSDelayConfig<br/>[moss_tts_delay/processing_moss_tts.py:169-169]"]
    end
    
    subgraph "Special Token Management"
        T1["audio_user_slot_token<br/>[moss_tts_delay/processing_moss_tts.py:181-183]"]
        T2["audio_assistant_gen_slot_token<br/>[moss_tts_delay/processing_moss_tts.py:184-186]"]
        T3["audio_assistant_delay_slot_token<br/>[moss_tts_delay/processing_moss_tts.py:187-189]"]
        T4["audio_start_token<br/>[moss_tts_delay/processing_moss_tts.py:190-190]"]
        T5["audio_end_token<br/>[moss_tts_delay/processing_moss_tts.py:191-191]"]
    end
    
    PROC --> TOK
    PROC --> ATOK
    PROC --> CFG
    
    CFG --> T1
    CFG --> T2
    CFG --> T3
    CFG --> T4
    CFG --> T5
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:148-192]()

---

### Text and Audio Tokenization

The processor provides bidirectional encoding/decoding for both modalities:

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `tokenizer.encode()` | Text string | Token IDs `[S]` | Convert text to token IDs |
| `encode_audios_from_path()` | WAV file path(s) | Audio codes `List[Tensor(T, NQ)]` | Encode audio to discrete codes [moss_tts_delay/processing_moss_tts.py:778-852]() |
| `encode_audios_from_wav()` | WAV tensor(s) | Audio codes `List[Tensor(T, NQ)]` | Encode in-memory audio [moss_tts_delay/processing_moss_tts.py:854-878]() |
| `decode_audio_codes()` | Audio codes `List[Tensor(T, NQ)]` | WAV tensors `List[Tensor(T,)]` | Decode codes to waveforms [moss_tts_delay/processing_moss_tts.py:880-930]() |

**Sources**: [moss_tts_delay/processing_moss_tts.py:778-930]()

---

### Message Processing Pipeline

The `__call__()` method is the main entry point for converting conversations to model inputs [moss_tts_delay/processing_moss_tts.py:231-354]():

```mermaid
graph TB
    INPUT["Conversations<br/>List[List[Message/Dict]]"]
    
    NORM["_normalize_message()<br/>[moss_tts_delay/processing_moss_tts.py:356-388]"]
    TEMPLATE["Apply chat template<br/>[moss_tts_delay/processing_moss_tts.py:390-442]"]
    
    subgraph "Audio Processing"
        MERGE["_merge_consecutive_audio_placeholders()"]
        REPLACE["_replace_audio_placeholders()"]
        ENCODE["encode_audios_from_path()"]
    end
    
    UNIFIED["_get_unified_codes()<br/>[moss_tts_delay/processing_moss_tts.py:488-513]"]
    DELAY["apply_delay_pattern()<br/>[moss_tts_delay/processing_moss_tts.py:515-537]"]
    PAD["_pad()<br/>[moss_tts_delay/processing_moss_tts.py:735-776]"]
    
    OUTPUT["BatchFeature<br/>input_ids: [B, S, NQ+1]<br/>attention_mask: [B, S]"]
    
    INPUT --> NORM
    NORM --> TEMPLATE
    TEMPLATE --> MERGE
    MERGE --> REPLACE
    REPLACE --> ENCODE
    ENCODE --> UNIFIED
    UNIFIED --> DELAY
    DELAY --> PAD
    PAD --> OUTPUT
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:231-354](), [moss_tts_delay/processing_moss_tts.py:539-641]()

---

### Delay Pattern Application

The delay pattern is critical for the Delay architecture. It staggers VQ codes across time steps [moss_tts_delay/processing_moss_tts.py:515-537]():

**Original codes** (no delay):
```
T0: [text, vq0, vq1, vq2]
T1: [text, vq0, vq1, vq2]
T2: [text, vq0, vq1, vq2]
```

**After `apply_delay_pattern()`**:
```
T0: [text, vq0, PAD, PAD]
T1: [text, vq0, vq1, PAD]
T2: [text, vq0, vq1, vq2]
T3: [text, PAD, vq1, vq2]
T4: [text, PAD, PAD, vq2]
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:515-537]()

---

### Decoding Generated Outputs

The `decode()` method converts model outputs back to `AssistantMessage` objects [moss_tts_delay/processing_moss_tts.py:643-709]():

```mermaid
graph LR
    GEN["Model output<br/>List[Tuple[start_length, generation_ids]]"]
    
    TEXT["_parse_text_codes()<br/>[moss_tts_delay/processing_moss_tts.py:711-733]"]
    AUDIO["_parse_audio_codes()<br/>[moss_tts_delay/processing_moss_tts.py:668-709]"]
    
    MSG["AssistantMessage<br/>content: str<br/>audio_codes_list: List[Tensor]"]
    
    GEN -->|"text channel"| TEXT
    GEN -->|"audio channels"| AUDIO
    TEXT --> MSG
    AUDIO --> MSG
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:643-733]()

---

## Message Classes

### UserMessage

`UserMessage` is a dataclass representing user input with optional control parameters [moss_tts_delay/processing_moss_tts.py:54-121]():

| Field | Type | Purpose |
|-------|------|---------|
| `text` | `Optional[str]` | Text to synthesize |
| `reference` | `Optional[List[Union[str, Tensor]]]` | Reference audio for voice cloning |
| `instruction` | `Optional[str]` | Voice characteristics |
| `tokens` | `Optional[int]` | Target duration in tokens (~12.5 tokens/second) |
| `ambient_sound` | `Optional[str]` | Ambient sound description |

**Sources**: [moss_tts_delay/processing_moss_tts.py:53-120]()

---

### AssistantMessage

`AssistantMessage` represents model output or continuation prefix [moss_tts_delay/processing_moss_tts.py:123-134]():

| Field | Type | Purpose |
|-------|------|---------|
| `audio_codes_list` | `List[Union[str, Tensor]]` | Audio segments (file paths or code tensors) |
| `content` | `str` | Text content with audio placeholders |

**Sources**: [moss_tts_delay/processing_moss_tts.py:123-133]()

---

## MossTTSDelayOutputWithPast

Output dataclass returned by `forward()` [moss_tts_delay/modeling_moss_tts.py:53-87]():

| Field | Type | Purpose |
|-------|------|---------|
| `loss` | `Optional[FloatTensor]` | Weighted sum of channel losses |
| `channel_losses` | `Optional[FloatTensor]` | Average loss per channel `[n_vq+1]` |
| `logits` | `Optional[List[FloatTensor]]` | Prediction scores from each head |
| `past_key_values` | `Optional[Cache]` | KV cache for efficient generation |

**Sources**: [moss_tts_delay/modeling_moss_tts.py:52-86](), [moss_tts_delay/modeling_moss_tts.py:309-378]()

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)

</details>



This document provides a detailed walkthrough of the generation pipeline for MOSS-TTS models, focusing on the `forward()` method's training pass and the `generate()` method's autoregressive inference loop. This covers the internal mechanics of how input embeddings are combined, how the transformer backbone processes sequences, how multi-head prediction produces output logits, and how the autoregressive loop generates audio tokens.

For information about preprocessing and message construction, see [Core Components](5.1). For audio encoding/decoding and delay pattern mechanics, see [Audio Processing](5.3).

---

## Overview of Pipeline Stages

The MOSS-TTS generation pipeline operates in two distinct modes:

1.  **Training Mode** (`forward()`): Processes complete sequences with labels to compute multi-channel losses for gradient updates.
2.  **Inference Mode** (`generate()`): Autoregressively generates new tokens one step at a time, managing KV cache and sampling strategies.

Both modes share the core embedding and backbone processing logic but differ in their output handling and iteration patterns.

**Sources**: [moss_tts_delay/modeling_moss_tts.py:159-526]()

---

## Input Embedding Combination

### Multi-Channel Embedding Architecture

MOSS-TTS uses a multi-channel input representation where `input_ids` has shape `(batch_size, sequence_length, 1 + n_vq)`. The first channel (`input_ids[..., 0]`) contains text/semantic tokens from the language model's vocabulary, while channels 1 through `n_vq` contain RVQ audio codes.

**Natural Language to Code Entity Space: Input Embedding Flow**

```mermaid
graph TB
    Input["input_ids<br/>(B, S, 1+n_vq)"]
    
    subgraph "Channel Decomposition"
        Channel0["Channel 0<br/>Text/Semantic Tokens"]
        Channel1["Channel 1<br/>VQ Layer 0 Codes"]
        ChannelN["Channels 2..N<br/>VQ Layers 1..n_vq-1"]
    end
    
    subgraph "Embedding Layers"
        LMEmbed["language_model.get_input_embeddings()<br/>Qwen3 Text Embeddings"]
        ExtEmbed0["emb_ext[0]<br/>Audio Embedding Layer 0"]
        ExtEmbedN["emb_ext[1..n_vq-1]<br/>Audio Embedding Layers"]
    end
    
    Sum["Summed inputs_embeds<br/>(B, S, hidden_size)"]
    
    Input --> Channel0
    Input --> Channel1
    Input --> ChannelN
    
    Channel0 --> LMEmbed
    Channel1 --> ExtEmbed0
    ChannelN --> ExtEmbedN
    
    LMEmbed --> Sum
    ExtEmbed0 --> Sum
    ExtEmbedN --> Sum
    
    Sum --> Backbone["Qwen3Model<br/>language_model"]
```

The `get_input_embeddings()` method combines embeddings from all channels:

1.  **Base Text Embedding**: `input_ids[..., 0]` is passed through the language model's standard embedding layer (`self.language_model.get_input_embeddings()`).
2.  **Audio VQ Embeddings**: For each VQ layer `i`, `input_ids[..., i+1]` is passed through `self.emb_ext[i]`, an independent embedding layer of size `(audio_vocab_size + 1, hidden_size)`.
3.  **Summation**: All embeddings are summed element-wise to produce the final `inputs_embeds` tensor of shape `(B, S, hidden_size)`.

This additive approach allows the model to simultaneously process text and multi-layer audio information in a unified sequence representation.

**Sources**: [moss_tts_delay/modeling_moss_tts.py:196-213]()

---

## Forward Pass

### Complete Forward Pass Data Flow

```mermaid
graph TB
    InputIDs["input_ids<br/>(B, S, 1+n_vq)"]
    AttentionMask["attention_mask<br/>(B, S)"]
    Labels["labels (optional)<br/>(B, S, 1+n_vq)"]
    
    GetEmbed["get_input_embeddings()<br/>Combine Text + Audio VQ"]
    InputsEmbeds["inputs_embeds<br/>(B, S, hidden_size)"]
    
    Backbone["language_model<br/>Qwen3Model Forward"]
    Outputs["CausalLMOutputWithPast<br/>last_hidden_state<br/>hidden_states<br/>past_key_values"]
    
    LayerSelect["Select Hidden States<br/>hidden_out_layers or [-1]"]
    HiddenPerHead["hidden_states_for_heads<br/>List of (B, S, hidden_size)"]
    
    MultiHead["Multi-Head Projection<br/>lm_heads[0..n_vq]"]
    Logits["layer_logits<br/>List of (B, S, vocab_size)"]
    
    LossCalc["Loss Calculation<br/>CrossEntropyLoss per head<br/>Weighted aggregation"]
    
    Output["MossTTSDelayOutputWithPast<br/>loss, logits, past_key_values"]
    
    InputIDs --> GetEmbed
    GetEmbed --> InputsEmbeds
    
    InputsEmbeds --> Backbone
    AttentionMask --> Backbone
    
    Backbone --> Outputs
    Outputs --> LayerSelect
    LayerSelect --> HiddenPerHead
    
    HiddenPerHead --> MultiHead
    MultiHead --> Logits
    
    Logits --> LossCalc
    Labels --> LossCalc
    LossCalc --> Output
    
    Outputs --> Output
```

**Sources**: [moss_tts_delay/modeling_moss_tts.py:225-390]()

### Backbone Processing

After embedding combination, the `inputs_embeds` tensor is passed to the Qwen3 transformer backbone. In `MossTTSDelayModel`, this is the `language_model` attribute:

```python
outputs = self.language_model(
    input_ids=None,
    position_ids=position_ids,
    attention_mask=attention_mask,
    past_key_values=past_key_values,
    inputs_embeds=inputs_embeds,
    use_cache=use_cache,
    output_attentions=output_attentions,
    output_hidden_states=True,
    return_dict=True,
    cache_position=cache_position,
)
```

Key aspects:
*   `input_ids=None` because we pass `inputs_embeds` directly.
*   `output_hidden_states=True` is always enabled for multi-head projection.
*   `use_cache=True` during generation to reuse KV cache.
*   Returns `CausalLMOutputWithPast` with `last_hidden_state`, `hidden_states`, and `past_key_values`.

**Sources**: [moss_tts_delay/modeling_moss_tts.py:264-276]()

### Multi-Head Projection

MOSS-TTS employs `(n_vq + 1)` independent projection heads, one for text and `n_vq` for audio VQ layers:

| Head Index | Purpose | Vocabulary Size | Special Processing |
| :--- | :--- | :--- | :--- |
| 0 | Text/Semantic tokens | `language_config.vocab_size` | None |
| 1..n_vq | Audio VQ codes | `audio_vocab_size + 1` | Mask last token to `-inf` |

The model can optionally use different transformer layers for different heads via `hidden_out_layers` (similar to MusicGen's multi-stage decoding). By default, all heads use `last_hidden_state`.

```python
# Select hidden states for each head
if hidden_out_layers is None:
    hidden_states_for_heads = [last_hidden_state] * len(self.lm_heads)
else:
    all_hs = outputs.hidden_states
    hidden_states_for_heads = [all_hs[idx] for idx in hidden_out_layers]

# Project each head
layer_logits = []
for i, (hs, head) in enumerate(zip(hidden_states_for_heads, self.lm_heads)):
    logits = head(hs)
    # Mask invalid last token for audio heads
    if i > 0:
        logits[..., -1] = float("-inf")
    layer_logits.append(logits)
```

The masking of the last token index for audio heads (indices > 0) prevents the model from predicting the `(audio_vocab_size + 1)`-th token, which is reserved for padding in input but invalid for output.

**Sources**: [moss_tts_delay/modeling_moss_tts.py:278-300]()

### Loss Calculation

Loss computation handles per-channel weighted aggregation with proper masking for padded positions:

```mermaid
graph TB
    Labels["labels<br/>(B, S, 1+n_vq)"]
    Logits["layer_logits<br/>List of (B, S, vocab_size)"]
    
    PerHead["For each head i:"]
    CurLabels["labels[..., i]<br/>(B, S)"]
    CurLogits["logits[i]<br/>(B, S, vocab_size)"]
    
    Flatten["Flatten to (B*S, V)<br/>and (B*S,)"]
    CE["CrossEntropyLoss<br/>reduction='none'"]
    
    PerToken["per_token_loss<br/>(B*S,)"]
    Reshape["Reshape to (B, S)"]
    SumSeq["Sum over sequence<br/>per_sample_loss (B,)"]
    
    Stack["Stack all heads<br/>all_sum_losses (B, n_heads)"]
    
    Weights["channelwise_loss_weight<br/>Optional weights per head"]
    TokenNums["all_token_nums<br/>(B, n_heads) valid tokens"]
    
    Normalize["Normalize by token count<br/>normalized_losses (B, n_heads)"]
    WeightedSum["Weighted sum<br/>sample_losses (B,)"]
    
    ChannelAgg["Aggregate over batch<br/>channel_losses (n_heads,)"]
    FinalLoss["Scalar loss<br/>weighted mean"]
    
    Labels --> PerHead
    Logits --> PerHead
    PerHead --> CurLabels
    PerHead --> CurLogits
    
    CurLabels --> Flatten
    CurLogits --> Flatten
    Flatten --> CE
    CE --> PerToken
    
    PerToken --> Reshape
    Reshape --> SumSeq
    SumSeq --> Stack
    
    Stack --> Normalize
    TokenNums --> Normalize
    Weights --> WeightedSum
    Normalize --> WeightedSum
    
    Stack --> ChannelAgg
    ChannelAgg --> FinalLoss
    WeightedSum --> FinalLoss
```

The loss computation process:

1.  **Per-Head Loss**: For each head, compute `CrossEntropyLoss` with `reduction='none'` to get per-token losses.
2.  **Per-Sample Aggregation**: Sum losses over the sequence dimension for each sample, yielding `all_sum_losses` of shape `(B, n_heads)`.
3.  **Token Counting**: Count valid (non-masked) tokens per sample and channel: `all_token_nums = torch.sum(labels != -100, dim=1)`.
4.  **Weighted Aggregation**: If `channelwise_loss_weight` is provided:
    *   Normalize each channel's loss by its token count.
    *   Apply channel-specific weights.
    *   Average across channels and samples.
5.  **Output**: Return `loss` (scalar), `sample_losses` (B,), `channel_losses` (n_heads,), and statistics.

**Sources**: [moss_tts_delay/modeling_moss_tts.py:303-378]()

---

## Autoregressive Generation

### Generation Loop Architecture

The `generate()` method implements a complex autoregressive loop that handles parallel generation of text and delayed audio RVQ codes.

**Natural Language to Code Entity Space: Inference Loop**

```mermaid
graph TB
    Init["Initialize State<br/>past_key_values=None<br/>is_stopping=False<br/>audio_lengths=0"]
    
    Loop["for time_step in range(max_new_tokens)"]
    
    Forward["Forward Pass<br/>self.forward(input_ids, attention_mask, past_key_values, use_cache=True)"]
    UpdateKV["Update KV Cache<br/>past_key_values = outputs.past_key_values"]
    
    ExtractLogits["Extract Last Token Logits<br/>next_token_logits = [logit[:, -1, :] / temperature]"]
    
    MaskLogits["Mask Invalid Tokens<br/>Exclude text tokens for audio mode<br/>Exclude audio tokens for text mode"]
    
    SampleText["sample_token(logits, top_p, top_k)<br/>Next Text ID"]
    SampleAudio["sample_token()<br/>For each VQ layer with repetition_penalty"]
    
    UpdateState["Update State Variables<br/>audio_lengths, delayed_lengths<br/>is_audio, is_stopping"]
    
    Concat["Concatenate to generation_ids<br/>Prepare next input_ids"]
    
    Check{"All samples<br/>stopped?"}
    
    Decode["Extract and Return<br/>List of (start_length, generation_ids)"]
    
    Init --> Loop
    Loop --> Forward
    Forward --> UpdateKV
    UpdateKV --> ExtractLogits
    
    ExtractLogits --> MaskLogits
    MaskLogits --> SampleText
    MaskLogits --> SampleAudio
    
    SampleText --> UpdateState
    SampleAudio --> UpdateState
    
    UpdateState --> Concat
    Concat --> Check
    
    Check -->|No| Loop
    Check -->|Yes| Decode
```

**Sources**: [moss_tts_delay/modeling_moss_tts.py:392-525]()

### State Management During Generation

The generation loop maintains several critical state variables:

| Variable | Type | Purpose |
| :--- | :--- | :--- |
| `generation_ids` | `(B, seq_len, 1+n_vq)` | Accumulated generated tokens. |
| `past_key_values` | `Cache` | KV cache for efficient attention. |
| `is_stopping` | `(B,)` bool | Whether sample has emitted `<|im_end|>`. |
| `is_audio` | `(B,)` bool | Whether sample is in audio generation mode. |
| `audio_lengths` | `(B,)` int64 | Number of audio time steps generated. |
| `delayed_lengths` | `(B,)` int64 | Progress through delay pattern (`torch_int64_max` when not in delay). |

### Delay Pattern Coordination

The Delay Pattern architecture staggers RVQ code generation across time steps. State tracking logic:

```python
# Initialize delayed_lengths to infinity
delayed_lengths = torch.full((batch_size,), torch_int64_max, dtype=torch.int64, device=device)

# When encountering first delay slot token, start counting
delayed_lengths[(delayed_lengths == torch_int64_max) & (next_text_token == audio_assistant_delay_slot_token_id)] = 0

# Increment delay counter each step
delayed_lengths[delayed_lengths != torch_int64_max] += 1

# Reset when delay pattern completes
delayed_lengths[delayed_lengths > n_vq] = torch_int64_max
```

Audio tokens are only sampled when:
*   `audio_lengths[i] > vq_layer_idx` (prefix audio has reached this layer).
*   `delayed_lengths[i] > vq_layer_idx` (delay pattern has exposed this layer).

**Sources**: [moss_tts_delay/modeling_moss_tts.py:427-509]()

### Token Sampling Strategy

MOSS-TTS uses different sampling parameters for text and audio:

```mermaid
graph TB
    Logits["next_token_logits<br/>List of (B, vocab_size)"]
    
    TextHead["Text Head (index 0)<br/>temperature=text_temperature"]
    AudioHeads["Audio Heads (1..n_vq)<br/>temperature=audio_temperature"]
    
    TextMask["Apply Text Masks<br/>Exclude pad, delay tokens when not in audio<br/>Exclude most tokens when in audio mode"]
    AudioMask["Apply Audio Masks<br/>Exclude pad code<br/>Apply sampling masks based on state"]
    
    TextSample["sample_token()<br/>top_p, top_k, do_sample"]
    AudioSample["sample_token()<br/>top_p, top_k, do_sample<br/>repetition_penalty"]
    
    NextText["next_text_token (B,)"]
    NextAudio["next_audio_tokens (B, n_vq)"]
    
    Logits --> TextHead
    Logits --> AudioHeads
    
    TextHead --> TextMask
    AudioHeads --> AudioMask
    
    TextMask --> TextSample
    AudioMask --> AudioSample
    
    TextSample --> NextText
    AudioSample --> NextAudio
```

**Text Sampling Logic**:
1.  Force `audio_assistant_delay_slot_token` when `delayed_lengths < n_vq` (delay pattern in progress).
2.  Force `audio_end_token` when `delayed_lengths == n_vq` (delay pattern complete).
3.  Mask out padding and special audio tokens when not in audio mode.
4.  Mask out most text vocabulary when in audio mode.
5.  Sample remaining valid tokens using `top_p`, `top_k`.

**Audio Sampling Logic**:
1.  Determine which VQ layers should be sampled based on `audio_lengths` and `delayed_lengths`.
2.  Mask out `audio_pad_code` from valid predictions.
3.  Apply `repetition_penalty` to previous tokens in `generation_ids[:, :, vq_layer]`.
4.  Sample using audio-specific `top_p`, `top_k`, `temperature`.

**Sources**: [moss_tts_delay/modeling_moss_tts.py:451-503]()

### Stopping Conditions

Generation terminates when either:
1.  All samples in batch have `is_stopping == True` (emitted `<|im_end|>`).
2.  Maximum token limit `max_new_tokens` is reached.

Upon completion, the method extracts the generated assistant response by finding the last `<|im_start|>` token and returning everything after it (excluding the system prompt and user message).

```python
start_indices = find_last_equal_C(input_ids[..., 0], self.config.im_start_token_id) + 3
start_lengths = seq_len - start_indices

output = []
for start_idx, start_length, cur_generation_ids in zip(start_indices, start_lengths, generation_ids):
    output.append((start_length, cur_generation_ids[start_idx:]))

return output
```

The returned list contains tuples of `(start_length, generation_ids)`, where `start_length` indicates how many tokens of the assistant's response were present in the input (for continuation mode).

**Sources**: [moss_tts_delay/modeling_moss_tts.py:515-525]()

---

## Local Architecture Differences

The **MossTTSLocal** architecture (1.7B variant) does **not** use delay patterns. It performs **Time-Synchronous Generation**, where the model predicts the entire sequence of RVQ tokens for a specific frame in one step.

| Aspect | MossTTSDelay | MossTTSLocal |
| :--- | :--- | :--- |
| **Delay Pattern** | Applied via `apply_delay_pattern()` | Not applied |
| **Audio Token Organization** | Time-shifted across steps | Time-synchronous blocks |
| **Generation Slot Token** | Separate `gen_slot` and `delay_slot` | Only `gen_slot` |
| **Bitrate Control** | Fixed (usually full depth) | Variable (via `n_vq_for_inference`) |
| **Implementation** | [moss_tts_delay/modeling_moss_tts.py:159-526]() | [moss_tts_local/modeling_moss_tts.py:34-1100]() |

In the Local architecture, at each step $t$, the model emits a block $Y[t]$:
$Y[t] = [ \text{Audio Token Layer}_1, \text{Audio Token Layer}_2, \dots, \text{Audio Token Layer}_K ]$

**Sources**: [moss_tts_local/README.md:11-75](), [moss_tts_local/processing_moss_tts.py:607-625]()

---

## Performance Considerations

### Memory and Compute Optimization

1.  **KV Cache Reuse**: Setting `use_cache=True` during generation dramatically reduces compute by reusing attention keys/values from previous steps.
2.  **Batch Generation**: All samples in a batch are processed simultaneously, with per-sample stopping managed via masks.
3.  **Mixed Precision**: Using `torch.bfloat16` or `torch.float16` reduces memory footprint and speeds up matrix operations on modern GPUs.
4.  **Attention Implementation**: The pipeline resolves attention backends (FlashAttention 2, SDPA, or Eager) based on hardware capability to maximize throughput.

### Sampling Parameter Trade-offs

| Parameter | Effect on Quality | Effect on Diversity | Recommended Range |
| :--- | :--- | :--- | :--- |
| `temperature` | Lower = more conservative | Lower = less variation | Text: 1.5, Audio: 1.7 |
| `top_p` | Controls tail probability mass | Higher = more options | Text: 1.0, Audio: 0.8 |
| `top_k` | Hard limit on candidates | Lower = safer choices | Text: 50, Audio: 25 |
| `repetition_penalty` | Reduces loops | Can harm coherence if too high | Audio: 1.0-1.1 |

**Sources**: [docs/moss_tts_model_card.md:70-76](), [moss_tts_delay/modeling_moss_tts.py:392-405]()

---

## Summary

The generation pipeline implements a sophisticated multi-channel autoregressive system:

*   **Input**: Multi-channel embeddings combine text and audio VQ codes through summation.
*   **Forward**: Qwen3 backbone processes unified representations, with multi-head projection to text and audio vocabularies.
*   **Loss**: Per-channel cross-entropy with weighted aggregation for training.
*   **Generation**: Stateful autoregressive loop managing text/audio mode transitions and delay pattern coordination (or synchronous blocks for Local).
*   **Output**: Sequences of text tokens and synchronized audio codes ready for decoding.

For details on how generated sequences are decoded back into waveforms, see [Audio Processing](5.3). For configuring generation parameters, see [Generation Hyperparameters](8.1).

**Sources**: [moss_tts_delay/modeling_moss_tts.py:159-526](), [moss_tts_local/modeling_moss_tts.py:178-1100]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [moss_tts_delay/llama_cpp/conversion/README.md](moss_tts_delay/llama_cpp/conversion/README.md)
- [moss_tts_delay/llama_cpp/conversion/README_zh.md](moss_tts_delay/llama_cpp/conversion/README_zh.md)
- [moss_tts_delay/llama_cpp/conversion/extract_weights.py](moss_tts_delay/llama_cpp/conversion/extract_weights.py)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_delay/processing_moss_tts_delay_with_codec.py](moss_tts_delay/processing_moss_tts_delay_with_codec.py)
- [scripts/fuse_moss_tts_delay_with_codec.py](scripts/fuse_moss_tts_delay_with_codec.py)

</details>



This page documents the audio processing implementation in MOSS-TTS models, covering the encoding and decoding of audio through the MOSS-Audio-Tokenizer, the delay pattern mechanism for MossTTSDelay architecture, and the unification of audio codes with text tokens.

## Overview

Audio processing in MOSS-TTS serves three primary functions:

1.  **Encoding**: Converting raw audio waveforms to discrete token sequences via the MOSS-Audio-Tokenizer.
2.  **Decoding**: Reconstructing audio waveforms from discrete token sequences.
3.  **Pattern Management**: Applying and removing delay patterns for architectures that require time-shifted RVQ generation.

All audio processing operations are implemented in the `MossTTSDelayProcessor` class, which serves as the unified interface between the TTS models and the audio tokenizer [moss_tts_delay/processing_moss_tts.py:148-192]().

**Sources:** [moss_tts_delay/processing_moss_tts.py:148-192](), [moss_tts_delay/modeling_moss_tts.py:159-165]()

## Audio Tokenizer Interface

The processor maintains a reference to the MOSS-Audio-Tokenizer through the `audio_tokenizer` attribute, which is loaded during processor initialization [moss_tts_delay/processing_moss_tts.py:158-169]().

### Device Management

The processor implements best-effort device inference for the audio tokenizer through the `_get_audio_tokenizer_device()` method to ensure tensors are placed correctly during encoding/decoding [moss_tts_delay/processing_moss_tts.py:750-776]().

```mermaid
graph TB
    Start["_get_audio_tokenizer_device()"]
    CheckExists["Check audio_tokenizer exists"]
    CheckDeviceAttr["Check .device attribute"]
    GetFromParams["Get device from parameters"]
    DeviceAttr["Return device attribute"]
    ParamDevice["Return first parameter's device"]
    DefaultCPU["Return torch.device('cpu')"]
    
    Start --> CheckExists
    CheckExists -->|None| DefaultCPU
    CheckExists -->|Exists| CheckDeviceAttr
    CheckDeviceAttr -->|has .device| DeviceAttr
    CheckDeviceAttr -->|no .device| GetFromParams
    GetFromParams -->|has params| ParamDevice
    GetFromParams -->|no params| DefaultCPU
```

**Sources:** [moss_tts_delay/processing_moss_tts.py:750-776]()

## Audio Encoding Pipeline

Audio encoding converts waveforms to discrete token sequences through a multi-step pipeline involving preprocessing, batching, and tokenizer inference.

### Encoding Architecture

```mermaid
graph LR
    subgraph "Entry Points"
        PathAPI["encode_audios_from_path()"]
        WavAPI["encode_audios_from_wav()"]
    end
    
    subgraph "Preprocessing"
        LoadWav["torchaudio.load()"]
        Resample["torchaudio.functional.resample()"]
        ToMono["torch.mean() if stereo"]
        Normalize["loudness_normalize()"]
    end
    
    subgraph "Tokenizer Inference"
        BatchEncode["audio_tokenizer.batch_encode()"]
        FallbackEncode["audio_tokenizer.encode()"]
    end
    
    subgraph "Postprocessing"
        Transpose["Transpose (NQ,B,T) → (T,NQ)"]
        ToCPU["Move to CPU"]
        ToList["Return List[Tensor]"]
    end
    
    PathAPI --> LoadWav
    LoadWav --> Resample
    Resample --> WavAPI
    WavAPI --> ToMono
    ToMono --> Normalize
    Normalize --> BatchEncode
    BatchEncode -->|new API| Transpose
    BatchEncode -->|fallback| FallbackEncode
    FallbackEncode --> Transpose
    Transpose --> ToCPU
    ToCPU --> ToList
```

**Sources:** [moss_tts_delay/processing_moss_tts.py:778-878]()

### Loudness Normalization

The `loudness_normalize()` static method ensures consistent audio levels by calculating dBFS and applying a clamped gain [moss_tts_delay/processing_moss_tts.py:736-748]().

**Sources:** [moss_tts_delay/processing_moss_tts.py:736-748]()

## Audio Decoding Pipeline

Audio decoding reconstructs waveforms from discrete token sequences using the audio tokenizer's decoder.

### Token-to-Waveform Conversion: `decode_audio_codes()`

The `decode_audio_codes` method handles batch padding and invokes the `audio_tokenizer.decode` method with memory-efficient chunking [moss_tts_delay/processing_moss_tts.py:880-930]().

```mermaid
graph TB
    Input["Input: List[Tensor] each (T,NQ)"]
    CheckEmpty["Check if empty list"]
    ReturnEmpty["Return []"]
    
    subgraph "Format Conversion"
        Transpose["Transpose each (T,NQ) → (NQ,T)"]
        ToDevice["Move to audio_tokenizer device"]
        PadBatch["Pad to (NQ,B,max_T)"]
        CreateMask["Create padding_mask (B,max_T)"]
    end
    
    subgraph "Tokenizer Decoding"
        Decode["audio_tokenizer.decode()"]
        ReturnAudio["Returns audio (B,1,T_wav)"]
        ReturnLengths["Returns audio_lengths (B,)"]
    end
    
    subgraph "Output Preparation"
        TrimBatch["Trim each to actual length"]
        ToFloat32["Convert to float32"]
        ToCPU["Move to CPU"]
        OutputList["Return List[Tensor] each (T_wav,)"]
    end
    
    Input --> CheckEmpty
    CheckEmpty -->|empty| ReturnEmpty
    CheckEmpty -->|not empty| Transpose
    Transpose --> ToDevice
    ToDevice --> PadBatch
    PadBatch --> CreateMask
    CreateMask --> Decode
    Decode --> ReturnAudio
    Decode --> ReturnLengths
    ReturnAudio --> TrimBatch
    ReturnLengths --> TrimBatch
    TrimBatch --> ToFloat32
    ToFloat32 --> ToCPU
    ToCPU --> OutputList
```

**Sources:** [moss_tts_delay/processing_moss_tts.py:880-930]()

## Delay Pattern Mechanism

The delay pattern is a time-shifting technique used in `MossTTSDelay` architectures to enable parallel multi-head RVQ prediction while maintaining causal dependencies between quantizer layers [moss_tts_delay/processing_moss_tts.py:516-537]().

### Delay Pattern Application: `apply_delay_pattern()`

This method staggers the RVQ codes by shifting each subsequent layer by one timestep [moss_tts_delay/processing_moss_tts.py:516-525]().

### Delay Pattern Removal: `apply_de_delay_pattern()`

This method reverses the diagonal offset to recover original alignment for decoding [moss_tts_delay/processing_moss_tts.py:528-537]().

**Sources:** [moss_tts_delay/processing_moss_tts.py:516-537]()

## Audio Code Unification

Audio code unification combines text tokens and audio codes into a single multi-channel tensor.

### Unification Pipeline

The `_get_unified_codes` method orchestrates placeholder replacement, delay application, and channel concatenation [moss_tts_delay/processing_moss_tts.py:539-641]().

```mermaid
graph TB
    Start["_get_unified_codes(role, content, audio_codes_list)"]
    
    subgraph "Content Preparation"
        MergePlaceholders["Merge consecutive audio placeholders"]
        ReplacePlaceholders["Replace with audio tokens"]
        EncodeText["Tokenize text to text_codes"]
    end
    
    subgraph "Delay Pattern Application"
        CheckRole["Check role"]
        UserPath["User: no delay"]
        AssistantPath["Assistant: apply delay"]
        ApplyDelayFn["apply_delay_pattern()"]
    end
    
    subgraph "Audio Code Placement"
        FindAudioMarkers["Find audio_start/end indices"]
        CreatePadTensor["Create pad tensor (T, NQ)"]
        InsertAudio["Insert audio codes at markers"]
    end
    
    subgraph "Final Assembly"
        ConcatCodes["Concatenate text_codes and audio codes"]
        OutputUnified["Output: (T, 1+NQ)"]
    end
    
    Start --> MergePlaceholders
    MergePlaceholders --> ReplacePlaceholders
    ReplacePlaceholders --> EncodeText
    EncodeText --> CheckRole
    CheckRole -->|user| UserPath
    CheckRole -->|assistant| AssistantPath
    AssistantPath --> ApplyDelayFn
    UserPath --> FindAudioMarkers
    ApplyDelayFn --> FindAudioMarkers
    FindAudioMarkers --> CreatePadTensor
    CreatePadTensor --> InsertAudio
    InsertAudio --> ConcatCodes
    ConcatCodes --> OutputUnified
```

**Sources:** [moss_tts_delay/processing_moss_tts.py:539-641](), [moss_tts_delay/processing_moss_tts.py:434-513]()

## Weight Extraction and Unification (Advanced)

For specialized deployments like `llama.cpp` or `SGLang`, the audio processing weights (embeddings and LM heads) are often extracted or fused.

### Weight Extraction for llama.cpp

The `extract_weights.py` script decomposes the model into three groups:
1.  **Qwen3 backbone**: Standard transformer weights [moss_tts_delay/llama_cpp/conversion/extract_weights.py:172-177]().
2.  **Embedding tables**: Text and audio codebooks as `.npy` files [moss_tts_delay/llama_cpp/conversion/extract_weights.py:150-160]().
3.  **LM head weights**: Text and audio prediction heads as `.npy` files [moss_tts_delay/llama_cpp/conversion/extract_weights.py:162-170]().

### Codec Fusion for SGLang

The `fuse_moss_tts_delay_with_codec.py` script combines the model weights with the codec weights into a single safetensors file to simplify high-throughput serving [scripts/fuse_moss_tts_delay_with_codec.py:18-22](). This is accompanied by the `MossTTSDelayWithCodecProcessor` which handles unified processing in a single call [moss_tts_delay/processing_moss_tts_delay_with_codec.py:14-83]().

**Sources:** [moss_tts_delay/llama_cpp/conversion/extract_weights.py:1-177](), [scripts/fuse_moss_tts_delay_with_codec.py:1-111](), [moss_tts_delay/processing_moss_tts_delay_with_codec.py:1-83]()

---

# Page: Attention Implementation

# Attention Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/inference_utils.py](moss_tts_delay/inference_utils.py)
- [moss_tts_local/inference_utils.py](moss_tts_local/inference_utils.py)

</details>



This page documents the attention mechanism resolution logic used throughout the MOSS-TTS Family. It explains how the system selects between FlashAttention 2, PyTorch SDPA (Scaled Dot-Product Attention), and eager attention implementations based on hardware capabilities and runtime conditions, and how backend configurations are applied during model initialization.

For information about the core model generation process, see [Generation Pipeline](5.2). For information about model configuration structures, see [Configuration Reference](8.5).

---

## Overview

The MOSS-TTS system implements a three-tier attention fallback mechanism to optimize performance across different hardware configurations. The attention implementation determines how self-attention and cross-attention operations are computed during forward passes, significantly impacting inference speed and memory consumption.

The selection process prioritizes:
1. **FlashAttention 2** when GPU compute capability and dtype requirements are met (2-4x speedup).
2. **SDPA** (PyTorch's fused kernel) for CUDA devices as a fallback.
3. **Eager** (standard PyTorch implementation) for CPU or when other options are unavailable.

Additionally, the system explicitly disables the cuDNN SDPA backend due to known stability issues in certain PyTorch versions, while keeping other native SDPA kernels enabled.

**Sources:** [docs/moss_tts_model_card.md:95-127](), [docs/moss_ttsd_model_card.md:58-85](), [docs/moss_sound_effect_model_card.md:55-83]()

---

## Attention Backend Types

The system supports three distinct attention implementations, each with different performance characteristics and hardware requirements.

### FlashAttention 2

FlashAttention 2 (`flash_attention_2`) is an optimized attention kernel that provides significant speedups through IO-aware attention computation and memory-efficient algorithms.

**Requirements:**
- CUDA device.
- `flash_attn` package installed.
- `torch.float16` or `torch.bfloat16` dtype.
- GPU compute capability ≥ 8.0 (Ampere architecture or newer, e.g., A100, RTX 3090/4090).

### SDPA (Scaled Dot-Product Attention)

SDPA (`sdpa`) uses PyTorch's built-in `torch.nn.functional.scaled_dot_product_attention`, which automatically selects from multiple fused kernel implementations (flash, memory-efficient, or math) based on tensor properties and device capabilities.

**Requirements:**
- CUDA device.
- PyTorch 2.0+ with CUDA support.

### Eager

Eager (`eager`) uses the standard PyTorch attention implementation with explicit attention matrix materialization and separate softmax/matmul operations.

**Requirements:**
- Any device (CPU or CUDA).

**Characteristics:**
- Slowest but most compatible.
- Used as final fallback.
- Required for CPU inference.

**Sources:** [docs/moss_tts_model_card.md:107-123](), [docs/moss_voice_generator_app.py:50-66]() (Note: Reference to app logic from model card quickstarts)

---

## Attention Resolution Logic

The logic for selecting the backend is encapsulated in a `resolve_attn_implementation()` utility function provided in the model card examples and used across the family's production code.

### Resolution Decision Tree

```mermaid
graph TB
    START["resolve_attn_implementation()"]
    
    CHECK_FLASH["Check FlashAttention 2 Requirements"]
    IS_CUDA_FLASH{"device == 'cuda'?"}
    HAS_PACKAGE{"importlib.util.find_spec<br/>('flash_attn') != None?"}
    VALID_DTYPE{"dtype in<br/>{float16, bfloat16}?"}
    COMPUTE_CAP{"torch.cuda.get_device_capability()<br/>major >= 8?"}
    
    RETURN_FLASH["Return 'flash_attention_2'"]
    
    CHECK_SDPA["Check SDPA Fallback"]
    IS_CUDA_SDPA{"device == 'cuda'?"}
    RETURN_SDPA["Return 'sdpa'"]
    
    RETURN_EAGER["Return 'eager'<br/>(CPU fallback)"]
    
    START --> CHECK_FLASH
    CHECK_FLASH --> IS_CUDA_FLASH
    IS_CUDA_FLASH -->|No| CHECK_SDPA
    IS_CUDA_FLASH -->|Yes| HAS_PACKAGE
    HAS_PACKAGE -->|No| CHECK_SDPA
    HAS_PACKAGE -->|Yes| VALID_DTYPE
    VALID_DTYPE -->|No| CHECK_SDPA
    VALID_DTYPE -->|Yes| COMPUTE_CAP
    COMPUTE_CAP -->|No| CHECK_SDPA
    COMPUTE_CAP -->|Yes| RETURN_FLASH
    
    CHECK_SDPA --> IS_CUDA_SDPA
    IS_CUDA_SDPA -->|Yes| RETURN_SDPA
    IS_CUDA_SDPA -->|No| RETURN_EAGER
```

**Diagram: Attention Implementation Resolution Decision Tree**

The resolution function evaluates conditions in strict order:
1. **FlashAttention 2 Check**: Verified via `importlib.util.find_spec("flash_attn")` and `torch.cuda.get_device_capability()`.
2. **SDPA Fallback**: If on CUDA but Flash requirements are not met.
3. **Eager Fallback**: Default for CPU or incompatible CUDA environments.

**Sources:** [docs/moss_tts_model_card.md:107-123](), [docs/moss_ttsd_model_card.md:69-85](), [docs/moss_sound_effect_model_card.md:67-83]()

---

## Backend Configuration

Before model loading, the system configures PyTorch's CUDA backend settings to disable problematic kernels and enable stable fallbacks.

### CUDA Backend Settings

The following configuration is applied in all production usage examples:

```python
# Disable the broken cuDNN SDPA backend
torch.backends.cuda.enable_cudnn_sdp(False)

# Keep these enabled as fallbacks
torch.backends.cuda.enable_flash_sdp(True)
torch.backends.cuda.enable_mem_efficient_sdp(True)
torch.backends.cuda.enable_math_sdp(True)
```

**Configuration Breakdown:**

| Setting | Value | Rationale |
|---------|-------|-----------|
| `enable_cudnn_sdp()` | `False` | cuDNN's SDPA implementation has known stability issues in recent PyTorch releases. |
| `enable_flash_sdp()` | `True` | Enables PyTorch's internal FlashAttention kernel. |
| `enable_mem_efficient_sdp()` | `True` | Enables memory-efficient attention kernels. |
| `enable_math_sdp()` | `True` | Enables basic math kernels as final fallback. |

**Sources:** [docs/moss_tts_model_card.md:95-100](), [docs/moss_ttsd_model_card.md:58-63](), [docs/moss_voice_generator_model_card.md:39-44]()

---

## Model Loading Integration

The resolved attention implementation is passed to `AutoModel.from_pretrained()` via the `attn_implementation` parameter. This parameter is part of the standard `transformers` library interface and propagates to the underlying Transformer backbone (e.g., Qwen-based architectures used in MOSS-TTS).

### Integration Flow

```mermaid
graph LR
    USER["User Application Code"]
    RESOLVE["resolve_attn_implementation()"]
    RESULT["attn_implementation String"]
    AUTO_MODEL["AutoModel.from_pretrained()"]
    BACKBONE["Transformer Backbone<br/>(e.g. MossTTSDelayModel)"]
    ATTN_MOD["Attention Modules"]
    
    USER --> RESOLVE
    RESOLVE --> RESULT
    RESULT -->|"passed as kwarg"| AUTO_MODEL
    AUTO_MODEL --> BACKBONE
    BACKBONE --> ATTN_MOD
```

**Diagram: Attention Implementation Parameter Flow**

### Implementation in Code

The standard loading pattern ensures the tokenizer remains on the target device while the model backbone receives the correct attention configuration:

```python
# Resolve implementation
attn_implementation = resolve_attn_implementation()

# Load model with resolved implementation
model = AutoModel.from_pretrained(
    pretrained_model_name_or_path,
    trust_remote_code=True,
    attn_implementation=attn_implementation,
    torch_dtype=dtype,
).to(device)
```

**Sources:** [docs/moss_tts_model_card.md:126-173](), [docs/moss_ttsd_model_card.md:88-102](), [docs/moss_voice_generator_model_card.md:69-105]()

---

## Hardware Requirements and Dtypes

The selection of the attention backend is tightly coupled with the `torch.dtype` used for inference.

| Backend | Supported Dtypes | Min Compute Capability |
|---------|-----------------|------------------------|
| **FlashAttention 2** | `bfloat16`, `float16` | 8.0 (Ampere) |
| **SDPA** | `bfloat16`, `float16`, `float32` | N/A (CUDA required) |
| **Eager** | All | N/A |

For production models like **MossTTSDelay-8B**, `torch.bfloat16` is the recommended dtype on CUDA devices to leverage FlashAttention 2 and maintain numerical stability during long-form generation (up to 1 hour).

**Sources:** [docs/moss_tts_model_card.md:105-116](), [docs/moss_ttsd_model_card.md:67-78]()

---

## Summary of Sampling Logic

While attention handles the context processing, the `sample_token` function in the inference utilities interacts with the logits produced by the attention-equipped backbone. It applies `top_k`, `top_p`, and `repetition_penalty` before final token selection.

```python
# From moss_tts_delay/inference_utils.py
def sample_token(
    logits,
    prev_tokens: Optional[torch.LongTensor] = None,
    repetition_penalty: float = 1.0,
    top_p=None,
    top_k=None,
    do_sample=True,
):
    # Repetition Penalty applied per VQ head
    if prev_tokens is not None and repetition_penalty != 1.0:
        logits = apply_repetition_penalty_delay_pattern(logits, prev_tokens, repetition_penalty)
    
    # ... sampling logic ...
```

**Sources:** [moss_tts_delay/inference_utils.py:111-145](), [moss_tts_local/inference_utils.py:100-134]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/moss_sound_effect_app.py](clis/moss_sound_effect_app.py)
- [clis/moss_tts_app.py](clis/moss_tts_app.py)
- [clis/moss_ttsd_app.py](clis/moss_ttsd_app.py)
- [clis/moss_voice_generator_app.py](clis/moss_voice_generator_app.py)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



This page documents the primary interfaces for interacting with MOSS-TTS models: Gradio web applications for interactive exploration, the Python API for programmatic integration, and the specialized streaming interface for real-time synthesis.

---

## Overview

MOSS-TTS provides three distinct access patterns optimized for different technical requirements:

| Interface | Use Case | Models Supported | Key Features |
|-----------|----------|------------------|--------------|
| **Gradio Demos** | Interactive testing, rapid prototyping | All models | Web UI, example presets, visual controls |
| **Python API** | Production integration, batch processing | All models | `AutoProcessor` + `AutoModel`, programmatic control |
| **Streaming Interface** | Real-time voice agents, conversational AI | MOSS-TTS-Realtime | `MossTTSRealtimeStreamingSession`, KV cache reuse |

All interfaces share a unified generation pipeline, ensuring consistent behavior across access methods.

**Sources**: [clis/moss_tts_app.py:1-23](), [clis/moss_ttsd_app.py:22-27](), [moss_tts_realtime/app.py:20-25]()

---

## 6.1 Gradio Demos

The MOSS-TTS family includes specialized Gradio applications located in the `clis/` and `moss_tts_realtime/` directories. These apps provide a high-level abstraction over the `AutoModel` and `AutoProcessor` classes.

### Code Entity Space to User Interface Mapping

The following diagram bridges the code entities used in the backend to the visual components of the Gradio interfaces.

```mermaid
graph TD
    subgraph "Code Entity Space (Backend)"
        LP["load_backend()"]
        AP["AutoProcessor.from_pretrained()"]
        AM["AutoModel.from_pretrained()"]
        BM["processor.build_user_message()"]
        MG["model.generate()"]
        PD["processor.decode()"]
    end

    subgraph "Natural Language Space (UI Components)"
        TXT["'Text to Synthesize' (Textbox)"]
        REF["'Reference Audio' (Audio)"]
        MODE["'Generation Mode' (Radio)"]
        DUR["'Duration Control' (Slider)"]
        OUT["'Generated Audio' (Output)"]
    end

    TXT --> BM
    REF --> BM
    MODE --> BM
    BM --> MG
    MG --> PD
    PD --> OUT
    
    LP --> AP
    LP --> AM
```

**Sources**: [clis/moss_tts_app.py:80-108](), [clis/moss_voice_generator_app.py:103-132](), [clis/moss_sound_effect_app.py:24-52]()

### Application Suite

| File | Target Model | Key Capabilities |
|------|--------------|------------------|
| `clis/moss_tts_app.py` | MOSS-TTS | Zero-shot cloning, continuation, duration control [clis/moss_tts_app.py:21-30]() |
| `clis/moss_ttsd_app.py` | MOSS-TTSD | Multi-speaker (1-5) dialogue generation [clis/moss_ttsd_app.py:22-27]() |
| `clis/moss_voice_generator_app.py` | MOSS-VoiceGenerator | Instruction-driven voice design [clis/moss_voice_generator_app.py:21-26]() |
| `clis/moss_sound_effect_app.py` | MOSS-SoundEffect | Ambient sound and effect synthesis [clis/moss_sound_effect_app.py:18-21]() |
| `moss_tts_realtime/app.py` | MOSS-TTS-Realtime | Low-latency streaming with warmup [moss_tts_realtime/app.py:34-47]() |

For detailed feature documentation, see [Gradio Demos](#6.1).

---

## 6.2 Python API

The programmatic interface follows the Hugging Face Transformers pattern. It centers on the interaction between `AutoProcessor` for data preparation and `AutoModel` for inference.

### Programmatic Generation Workflow

This diagram illustrates how code entities interact to transform text and reference audio into a final waveform.

```mermaid
graph LR
    subgraph "Input Preparation"
        M1["UserMessage"]
        M2["AssistantMessage"]
        PROC["AutoProcessor"]
    end

    subgraph "Model Execution"
        MODEL["AutoModel"]
        GEN["model.generate()"]
    end

    subgraph "Output Processing"
        DEC["processor.decode()"]
        WAV["Audio Waveform"]
    end

    M1 --> PROC
    M2 --> PROC
    PROC -- "input_ids / attention_mask" --> MODEL
    MODEL --> GEN
    GEN -- "audio_codes" --> DEC
    DEC --> WAV
```

**Sources**: [clis/moss_tts_app.py:245-290](), [clis/moss_voice_generator_app.py:146-186](), [clis/moss_sound_effect_app.py:96-136]()

### Standard Usage Pattern

1. **Initialization**: Load the processor and model using `from_pretrained`. Ensure the `audio_tokenizer` is moved to the target device [clis/moss_tts_app.py:90-105]().
2. **Message Building**: Use `processor.build_user_message()` to define the content, reference audio, or instructions [clis/moss_voice_generator_app.py:135-143]().
3. **Encoding**: Pass the conversation list to the processor to generate `input_ids` and `attention_mask` [clis/moss_sound_effect_app.py:121-123]().
4. **Generation**: Call `model.generate()` with specific sampling parameters like `audio_temperature` and `audio_top_p` [clis/moss_tts_app.py:273-281]().
5. **Decoding**: Convert the model's output tokens back into audio using `processor.decode()` [clis/moss_ttsd_app.py:265-266]().

For details, see [Python API](#6.2).

---

## 6.3 Streaming Interface

The streaming interface is specialized for `MOSS-TTS-Realtime`. It utilizes the `MossTTSRealtimeStreamingSession` class to manage incremental state and low-latency decoding.

### Real-time Streaming Components

| Class | Role |
|-------|------|
| `MossTTSRealtimeInference` | Wraps the model for step-wise prefill and generation [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-39]() |
| `MossTTSRealtimeStreamingSession` | High-level session manager for multi-turn text-to-audio streaming [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:534-538]() |
| `AudioStreamDecoder` | Progressively decodes audio tokens into PCM waveforms [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:657-661]() |

### Interaction Flow

1. **Warmup**: The system uses `WARMUP_BASE_ASSISTANT_TEXT` to prime the JIT compiler and avoid cold-start latency [moss_tts_realtime/app.py:44-47]().
2. **Push Text**: Incremental text chunks are sent to the session via `push_text()` [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:588]().
3. **Drain Audio**: Waveform chunks are retrieved using `drain()`, which yields audio as soon as the `AudioStreamDecoder` has enough tokens [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:614-619]().

For details, see [Streaming Interface](#6.3).

**Sources**: [moss_tts_realtime/app.py:20-25](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-100](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:534-630]()

---

# Page: Gradio Demos

# Gradio Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/moss_sound_effect_app.py](clis/moss_sound_effect_app.py)
- [clis/moss_tts_app.py](clis/moss_tts_app.py)
- [clis/moss_ttsd_app.py](clis/moss_ttsd_app.py)
- [clis/moss_voice_generator_app.py](clis/moss_voice_generator_app.py)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



The MOSS-TTS repository provides standalone Gradio web applications that enable interactive testing and exploration of the production models. Each application exposes model-specific capabilities through a browser-based interface, allowing users to experiment with synthesis parameters, upload reference audio, and generate speech or sound effects without writing code.

---

## Overview

Five Gradio applications are provided in the repository, covering the core model family and real-time streaming capabilities:

| Application | Model | Script | Purpose |
|-------------|-------|--------|---------|
| **MOSS-TTS** | MOSS-TTS (8B/1.7B) | [clis/moss_tts_app.py]() | Zero-shot voice cloning, continuation, duration control |
| **MOSS-TTSD** | MOSS-TTSD-v1.0 (8B) | [clis/moss_ttsd_app.py]() | Multi-speaker dialogue synthesis (1-5 speakers) |
| **MOSS-VoiceGenerator** | MOSS-VoiceGenerator (1.7B) | [clis/moss_voice_generator_app.py]() | Voice design from text instructions |
| **MOSS-SoundEffect** | MOSS-SoundEffect (8B) | [clis/moss_sound_effect_app.py]() | Environmental sound generation |
| **MOSS-Realtime** | MOSS-TTS-Realtime | [moss_tts_realtime/app.py]() | Low-latency streaming synthesis with KV cache reuse |

**Sources**: [clis/moss_tts_app.py:21](), [clis/moss_ttsd_app.py:22](), [clis/moss_voice_generator_app.py:21](), [clis/moss_sound_effect_app.py:18](), [moss_tts_realtime/app.py:34]()

---

## Common Architecture

The non-streaming demos ([clis/]()) share a unified implementation pattern designed for production deployment with minimal cold-start latency.

### Backend Loading and Caching

```mermaid
graph TB
    subgraph "Startup Sequence"
        MAIN["main()"]
        ARGS["argparse.ArgumentParser<br/>--model_path<br/>--device<br/>--attn_implementation"]
        RESOLVE["resolve_attn_implementation()<br/>Determine flash_attention_2|sdpa|eager"]
        PRELOAD["load_backend()<br/>@functools.lru_cache(maxsize=1)"]
    end
    
    subgraph "Backend Components"
        PROC["AutoProcessor.from_pretrained()<br/>trust_remote_code=True"]
        TOK["processor.audio_tokenizer.to(device)"]
        MODEL["AutoModel.from_pretrained()<br/>torch_dtype=dtype<br/>attn_implementation=resolved"]
        EVAL["model.eval()"]
    end
    
    subgraph "Runtime"
        UI["demo.queue().launch()"]
        REQ["User Request"]
        CACHED["load_backend() cache hit<br/>No reload needed"]
        INFER["run_inference()"]
    end
    
    MAIN --> ARGS
    ARGS --> RESOLVE
    RESOLVE --> PRELOAD
    PRELOAD --> PROC
    PROC --> TOK
    TOK --> MODEL
    MODEL --> EVAL
    EVAL --> UI
    
    UI --> REQ
    REQ --> CACHED
    CACHED --> INFER
```

**Backend Loading Pattern**
Each demo implements a cached `load_backend()` function decorated with `@functools.lru_cache(maxsize=1)`. This ensures the model and processor are loaded exactly once at startup and reused across all inference requests.

1. **Device Resolution**: Select `cuda` if available, fallback to `cpu`. Set dtype to `bfloat16` (CUDA) or `float32` (CPU) [clis/moss_tts_app.py:82-83]().
2. **Attention Implementation**: Call `resolve_attn_implementation()` to choose between `flash_attention_2`, `sdpa`, or `eager` based on hardware capabilities [clis/moss_tts_app.py:111-135]().
3. **Processor Initialization**: Load `AutoProcessor` with `trust_remote_code=True` [clis/moss_tts_app.py:90-93]().
4. **Model Loading**: Load `AutoModel` with the resolved attention implementation and dtype [clis/moss_tts_app.py:101-105]().

**Sources**: [clis/moss_tts_app.py:80-108](), [clis/moss_ttsd_app.py:117-147](), [clis/moss_voice_generator_app.py:103-132](), [clis/moss_sound_effect_app.py:24-52]()

---

## MOSS-TTS Demo

**Script**: [clis/moss_tts_app.py]()  
**Model**: `OpenMOSS-Team/MOSS-TTS`

### Synthesis Modes and Duration Control
The MOSS-TTS demo supports four synthesis modes: **Clone**, **Continuation**, **Continuation + Clone**, and **Direct Generation** [clis/moss_tts_app.py:28-30]().

**Duration Control Implementation**:
- **Language Detection**: `detect_text_language()` counts Chinese vs. Latin characters to determine the predominant language [clis/moss_tts_app.py:138-143]().
- **Token Estimation**: Uses language-specific factors (`ZH_TOKENS_PER_CHAR` vs `EN_TOKENS_PER_CHAR`) to compute a default token count [clis/moss_tts_app.py:150-158]().
- **Dynamic Slider**: `update_duration_controls()` updates the Gradio slider range to `[0.5x, 1.5x]` of the estimated default [clis/moss_tts_app.py:161-202]().

**Sources**: [clis/moss_tts_app.py:138-158](), [clis/moss_tts_app.py:161-202](), [clis/moss_tts_app.py:205-247]()

---

## MOSS-TTSD Demo

**Script**: [clis/moss_ttsd_app.py]()  
**Model**: `OpenMOSS-Team/MOSS-TTSD-v1.0`

### Multi-Speaker Architecture
MOSS-TTSD supports 1-5 speakers [clis/moss_ttsd_app.py:27](). 
- **Speaker Panels**: `update_speaker_panels()` toggles visibility for per-speaker reference audio and prompt text inputs [clis/moss_ttsd_app.py:224-232]().
- **Text Normalization**: `normalize_text()` performs aggressive preprocessing, including speaker tag normalization (`[1]` -> `[S1]`) and laughter token mapping (`哈哈哈` -> `[笑]`) [clis/moss_ttsd_app.py:119-174]().
- **Sample Rate Normalization**: Optional feature to resample all reference audio to a common rate before encoding to prevent quality artifacts [clis/moss_ttsd_app.py:344-357]().

**Sources**: [clis/moss_ttsd_app.py:119-174](), [clis/moss_ttsd_app.py:224-232](), [clis/moss_ttsd_app.py:344-357]()

---

## MOSS-TTS-Realtime Demo

**Script**: [moss_tts_realtime/app.py]()  
**Model**: `OpenMOSS-Team/MOSS-TTS-Realtime`

Unlike the other demos, the Realtime application manages stateful streaming sessions using `MossTTSRealtimeStreamingSession` [moss_tts_realtime/app.py:24]().

### Streaming Data Flow

```mermaid
graph LR
    subgraph "Input Processing"
        USER_TEXT["User Text Input"]
        CHUNKER["TokenChunkStream<br/>Split by text_chunk_tokens"]
    end
    
    subgraph "Streaming Core"
        SESS["MossTTSRealtimeStreamingSession"]
        INF["MossTTSRealtimeInference<br/>prefill() / step()"]
        KV["KV Cache Reuse"]
    end
    
    subgraph "Audio Decoding"
        AF_DEC["AudioFrameDecoder"]
        STREAM_DEC["AudioStreamDecoder<br/>Overlap-Add reconstruction"]
        EMITTER["StreamAudioEmitter<br/>Prebuffer Management"]
    end
    
    USER_TEXT --> CHUNKER
    CHUNKER --> SESS
    SESS --> INF
    INF --> KV
    INF --> AF_DEC
    AF_DEC --> STREAM_DEC
    STREAM_DEC --> EMITTER
    EMITTER --> AUDIO_OUT["Gradio Streaming Output"]
```

**Key Implementation Entities**:
- **MossTTSRealtimeInference**: Wraps the model to expose step-wise generation and KV cache management [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-39]().
- **AudioFrameDecoder**: Sanitizes output tokens and pushes them to the `AudioStreamDecoder` [moss_tts_realtime/app.py:200-230]().
- **StreamAudioEmitter**: Manages a prebuffer (default 0.5s) to ensure smooth playback during network or computation jitter [moss_tts_realtime/app.py:237-242]().
- **WarmupSnapshot**: Tracks the progress of `torch.compile` during the first request to prevent the "cold compile stall" [moss_tts_realtime/app.py:146-160]().

**Sources**: [moss_tts_realtime/app.py:200-242](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-117](), [moss_tts_realtime/app.py:146-160]()

---

## MOSS-VoiceGenerator and SoundEffect

### Voice Design
The `MOSS-VoiceGenerator` demo uses `processor.build_user_message(text=text, instruction=instruction)` to unify voice design and content [clis/moss_voice_generator_app.py:135-143](). It includes a curated example system loaded from JSONL [clis/moss_voice_generator_app.py:36-54]().

### Environmental Sound
The `MOSS-SoundEffect` demo converts a `duration_seconds` slider value into a discrete token count using `TOKENS_PER_SECOND = 12.5` [clis/moss_sound_effect_app.py:21](). This is passed to the model via the `tokens` parameter in `build_user_message` [clis/moss_sound_effect_app.py:82-93]().

**Sources**: [clis/moss_voice_generator_app.py:135-143](), [clis/moss_sound_effect_app.py:82-93](), [clis/moss_sound_effect_app.py:21]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)

</details>



This document describes the programmatic interface for MOSS-TTS models using the Hugging Face Transformers API. It covers model loading, message construction, generation control, and audio output handling.

For interactive web-based usage, see [6.1 Gradio Demos](). For streaming synthesis with MOSS-TTS-Realtime, see [6.3 Streaming Interface](). For low-level implementation details, see [5. Implementation Guide]().

---

## 1. Overview

The MOSS-TTS Python API follows the Hugging Face Transformers pattern with two main components:

- **`AutoProcessor`**: Handles text tokenization, audio encoding/decoding, conversation building, and batch preparation [moss_tts_delay/processing_moss_tts.py:148-160]().
- **`AutoModel`**: Loads the model architecture, manages generation, and produces discrete audio tokens [moss_tts_delay/modeling_moss_tts.py:159-165]().

All five models in the MOSS-TTS family share this unified interface, with model-specific behavior controlled through message construction and generation parameters.

**Workflow**:
```
Load Model & Processor → Build Messages → Preprocess → Generate → Decode → Save Audio
```

**Sources**: [docs/moss_tts_model_card.md:80-134](), [moss_tts_delay/processing_moss_tts.py:148-160]()

---

## 2. Core Components

### 2.1 Component Architecture

The diagram below bridges the high-level Natural Language Space (User Intent) to the Code Entity Space (Classes and Methods).

**System to Code Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        INTENT_TTS["Generate Speech from Text"]
        INTENT_CLONE["Clone Voice from Reference"]
        INTENT_INST["Design Voice from Description"]
    end

    subgraph "Code Entity Space (MOSS-TTS API)"
        subgraph "Data Preparation"
            USER_MSG["UserMessage Class"]
            ASST_MSG["AssistantMessage Class"]
            BUILD_MSG["processor.build_user_message()"]
        end
        
        subgraph "Processing & Inference"
            PROC["MossTTSDelayProcessor"]
            MODEL["MossTTSDelayModel"]
            GEN["model.generate()"]
        end

        subgraph "Audio Reconstruction"
            CODEC["MOSS-Audio-Tokenizer (Cat)"]
            DECODE["processor.decode()"]
        end
    end

    INTENT_TTS --> BUILD_MSG
    INTENT_CLONE --> BUILD_MSG
    INTENT_INST --> BUILD_MSG
    
    BUILD_MSG --> USER_MSG
    USER_MSG --> PROC
    PROC --> MODEL
    MODEL --> GEN
    GEN --> DECODE
    DECODE --> CODEC
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:48-148](), [moss_tts_delay/modeling_moss_tts.py:159-165](), [moss_tts_local/README.md:11-18]()

---

### 2.2 AutoProcessor

The `AutoProcessor` (specifically `MossTTSDelayProcessor` or variant) handles all data preparation and post-processing [moss_tts_delay/processing_moss_tts.py:148-160]().

```python
from transformers import AutoProcessor

processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True,
)
```

**Key Responsibilities**:
- **Text Tokenization**: Handles multilingual scripts and special tokens like `<|im_start|>` [moss_tts_delay/processing_moss_tts.py:171-172]().
- **Audio Encoding**: Via `processor.audio_tokenizer` (MOSS-Audio-Tokenizer) [moss_tts_delay/processing_moss_tts.py:153-158]().
- **Message Construction**: Wraps inputs into `UserMessage` templates [moss_tts_delay/processing_moss_tts.py:65-82]().
- **Batch Preparation**: Converts conversations into `input_ids` and `attention_mask`.

**Sources**: [moss_tts_delay/processing_moss_tts.py:148-215](), [docs/moss_tts_model_card.md:129-133]()

---

### 2.3 AutoModel

The `AutoModel` loads the backbone (e.g., `MossTTSDelayModel` or `MossTTSLocalTransformer`) and manages inference [moss_tts_delay/modeling_moss_tts.py:159-165]().

```python
from transformers import AutoModel

model = AutoModel.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True,
    attn_implementation="flash_attention_2",
    torch_dtype=torch.bfloat16,
).to(device)
model.eval()
```

**Parameters**:
- `attn_implementation`: Selects the attention backend (`flash_attention_2`, `sdpa`, or `eager`) [moss_tts_delay/modeling_moss_tts.py:97-100]().
- `torch_dtype`: Model precision, typically `torch.bfloat16` for GPU [docs/moss_tts_model_card.md:105]().

**Sources**: [moss_tts_delay/modeling_moss_tts.py:91-101](), [docs/moss_tts_model_card.md:163-169]()

---

### 2.4 Attention Implementation Selection

MOSS-TTS supports multiple attention backends. The `resolve_attn_implementation` helper is recommended to choose the best one for the hardware [docs/moss_tts_model_card.md:107-124]().

**Attention Decision Logic**
```mermaid
graph TD
    START["Start Loading Model"]
    IS_CUDA{"Is CUDA available?"}
    HAS_FLASH{"flash_attn installed?"}
    IS_AMPERE{"Compute Capability >= 8.0?"}
    
    FLASH2["'flash_attention_2'<br/>Fastest, Memory Efficient"]
    SDPA["'sdpa'<br/>PyTorch Native Optimization"]
    EAGER["'eager'<br/>Standard Implementation"]

    START --> IS_CUDA
    IS_CUDA -- No --> EAGER
    IS_CUDA -- Yes --> HAS_FLASH
    HAS_FLASH -- No --> SDPA
    HAS_FLASH -- Yes --> IS_AMPERE
    IS_AMPERE -- Yes --> FLASH2
    IS_AMPERE -- No --> SDPA
```

**Sources**: [docs/moss_tts_model_card.md:107-127](), [moss_tts_local/modeling_moss_tts.py:151-160]()

---

## 3. Message Construction

### 3.1 UserMessage

`UserMessage` is the primary input structure. It uses a specific template to organize metadata and text [moss_tts_delay/processing_moss_tts.py:65-82]().

**Key Fields**:
| Field | Description | Models |
| :--- | :--- | :--- |
| `text` | Text to synthesize | All |
| `reference` | List of reference audio paths for cloning | TTS, TTSD |
| `instruction` | Voice design description | VoiceGenerator |
| `tokens` | Expected audio token count (1s ≈ 12.5 tokens) | All |
| `ambient_sound` | Environment sound description | SoundEffect |

**Sources**: [moss_tts_delay/processing_moss_tts.py:54-62](), [docs/moss_sound_effect_model_card.md:138-143]()

### 3.2 AssistantMessage

Used for **continuation mode**, where the model continues from existing audio [moss_tts_delay/processing_moss_tts.py:124-133]().

```python
# Continuation example
conversation = [
    processor.build_user_message(text="Full text including prefix..."),
    processor.build_assistant_message(audio_codes_list=["path/to/prefix.wav"])
]
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:124-133](), [docs/moss_ttsd_model_card.md:130-143]()

---

## 4. Generation and Decoding

### 4.1 model.generate()

The `generate()` method performs autoregressive sampling of audio tokens.

**Hyperparameters**:
| Parameter | Default (Delay) | Default (Local) | Description |
| :--- | :--- | :--- | :--- |
| `audio_temperature` | 1.7 | 1.0 | Sampling randomness |
| `audio_top_p` | 0.8 | 0.95 | Nucleus sampling cutoff |
| `audio_top_k` | 25 | 50 | Top-K sampling limit |
| `audio_repetition_penalty`| 1.0 | 1.1 | Discourages repeating patterns |

**Sources**: [docs/moss_tts_model_card.md:72-75](), [moss_tts_delay/modeling_moss_tts.py:38](), [moss_tts_local/modeling_moss_tts.py:22]()

### 4.2 processor.decode()

Converts the raw token output from `model.generate()` back into playable audio waveforms using the internal `audio_tokenizer` [docs/moss_tts_model_card.md:189-193]().

```python
outputs = model.generate(input_ids=input_ids, max_new_tokens=4096)
for message in processor.decode(outputs):
    audio_waveform = message.audio_codes_list[0]
    # audio_waveform is a torch.Tensor at 24kHz
```

**Sources**: [docs/moss_tts_model_card.md:129-133](), [moss_tts_delay/processing_moss_tts.py:124-133]()

---

## 5. Model-Specific Patterns

### 5.1 MOSS-TTS-Local Bitrate Control
`MossTTSLocal` supports variable bitrate synthesis via `n_vq_for_inference` [moss_tts_local/README.md:53-60]().

```python
outputs = model.generate(
    input_ids=input_ids,
    n_vq_for_inference=4,  # Use only 4 RVQ layers for faster/low-bitrate generation
)
```

**Sources**: [moss_tts_local/README.md:37-60]()

### 5.2 MOSS-VoiceGenerator Instruction
Requires `normalize_inputs=True` in the processor for best instruction-timbre alignment [docs/moss_voice_generator_model_card.md:72-76]().

```python
processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-VoiceGenerator",
    trust_remote_code=True,
    normalize_inputs=True,
)
msg = processor.build_user_message(text="Hello", instruction="Warm female voice")
```

**Sources**: [docs/moss_voice_generator_model_card.md:72-76](), [docs/moss_voice_generator_model_card.md:133-141]()

### 5.3 MOSS-SoundEffect
Uses the `ambient_sound` field in `UserMessage` [docs/moss_sound_effect_model_card.md:98-101]().

```python
msg = processor.build_user_message(ambient_sound="Thunder and heavy rain.")
```

**Sources**: [docs/moss_sound_effect_model_card.md:98-101](), [docs/moss_sound_effect_model_card.md:138-143]()

---

# Page: Streaming Interface

# Streaming Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_realtime/README.md](moss_tts_realtime/README.md)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/example_llm_stream_to_tts.py](moss_tts_realtime/example_llm_stream_to_tts.py)
- [moss_tts_realtime/example_multiturn_stream_to_tts.py](moss_tts_realtime/example_multiturn_stream_to_tts.py)
- [moss_tts_realtime/fast_api.py](moss_tts_realtime/fast_api.py)
- [moss_tts_realtime/infer.py](moss_tts_realtime/infer.py)
- [moss_tts_realtime/inferencer.py](moss_tts_realtime/inferencer.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)
- [moss_tts_realtime/tts_client.py](moss_tts_realtime/tts_client.py)

</details>



This document describes the streaming interface for **MOSS-TTS-Realtime**, which enables incremental text-to-speech synthesis with multi-turn context awareness. This interface is specifically designed for real-time voice agent applications where text arrives incrementally from streaming language models.

For general MOSS-TTS-Realtime model capabilities and architecture, see [MOSS-TTS-Realtime](#4.4). For batch (non-streaming) usage of MOSS-TTS models, see [Python API](#6.2). For the Gradio web interface, see [Gradio Demos](#6.1).

---

## Overview

The streaming interface provides low-latency speech synthesis by processing text incrementally as it arrives, rather than waiting for complete sentences. The core component is `MossTTSRealtimeStreamingSession`, which maintains state across a conversation turn and supports:

- **Incremental text feeding**: Text can be pushed character-by-character or token-by-token.
- **Streaming audio output**: Audio frames are generated as text arrives.
- **Multi-turn context**: KV cache is preserved across dialogue turns via `reset_turn(reset_cache=False)`.
- **Voice consistency**: Reference audio maintains speaker identity throughout.
- **Prefill optimization**: Text accumulation before generation starts.

**Sources:** [moss_tts_realtime/README.md:1-10](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:14-39]()

---

## Architecture Components

The streaming system consists of four primary components that work together to transform incremental text into streaming audio.

### System to Code Entity Mapping

The following diagram maps high-level streaming concepts to the specific Python classes and methods implemented in the codebase.

```mermaid
graph TB
    subgraph "Session Management"
        SESSION["MossTTSRealtimeStreamingSession<br/>[mossttsrealtime/streaming_mossttsrealtime.py]"]
    end
    
    subgraph "Generation Engine"
        INFERENCER["MossTTSRealtimeInference<br/>[mossttsrealtime/streaming_mossttsrealtime.py]"]
    end
    
    subgraph "Text Processing"
        PROCESSOR["MossTTSRealtimeProcessor<br/>[mossttsrealtime/inferencer.py]"]
    end
    
    subgraph "Audio Decoding"
        DECODER["AudioStreamDecoder<br/>[mossttsrealtime/streaming_mossttsrealtime.py]"]
    end
    
    subgraph "External Models"
        CODEC["MOSS-Audio-Tokenizer (Cat)<br/>AutoModel.from_pretrained()"]
        MODEL["MossTTSRealtime<br/>modeling_mossttsrealtime.py"]
    end
    
    SESSION -->|"wraps"| INFERENCER
    SESSION -->|"uses"| PROCESSOR
    SESSION -->|"calls codec.streaming()"| CODEC
    
    INFERENCER -->|"runs forward on"| MODEL
    DECODER -->|"calls codec.decode()"| CODEC
    
    SESSION -- "push_text()" --> INFERENCER
    INFERENCER -- "yields audio_tokens" --> DECODER
```

### Component Roles

| Component | File Location | Primary Responsibilities |
|-----------|--------------|--------------------------|
| `MossTTSRealtimeStreamingSession` | [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:1-28]() | High-level session state, turn management, incremental feeding |
| `MossTTSRealtimeInference` | [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-39]() | Step-wise inference API (prefill/step/finish), KV cache control |
| `MossTTSRealtimeProcessor` | [moss_tts_realtime/inferencer.py:11-27]() | Text tokenization, system prompt building, ensemble construction |
| `AudioStreamDecoder` | [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:17-25]() | Buffering RVQ tokens and decoding into waveform chunks |
| `MossTTSRealtime` | [moss_tts_realtime/modeling_mossttsrealtime.py]() | 1.7B Backbone + Local Transformer model architecture |

**Sources:** [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:14-68](), [moss_tts_realtime/inferencer.py:11-82]()

---

## Session Lifecycle

A streaming session progresses through distinct phases, from initialization through text accumulation, audio generation, and finalization.

```mermaid
stateDiagram-v2
    [*] --> Initialized: Create session
    Initialized --> VoiceSet: set_voice_prompt_tokens()
    VoiceSet --> TurnReset: reset_turn()
    
    TurnReset --> Prefilling: push_text() / push_text_tokens()
    Prefilling --> Prefilling: Accumulating tokens
    Prefilling --> Generating: Tokens >= prefill_text_len
    
    Generating --> Generating: push_text() yields frames
    Generating --> TextEnded: end_text()
    
    TextEnded --> Draining: drain()
    Draining --> Draining: session.drain(max_steps=1)
    Draining --> Complete: inferencer.is_finished = True
    
    Complete --> TurnReset: Next turn (KV cache reuse)
    Complete --> [*]: Session close
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:139-185](), [moss_tts_realtime/example_multiturn_stream_to_tts.py:115-145]()

---

## Session Initialization

### Creating a Session

A session requires an `inferencer`, `processor`, and `codec` reference.

```python
# Initialize components
inferencer = MossTTSRealtimeInference(model, tokenizer, max_length=3000)
processor = MossTTSRealtimeProcessor(tokenizer)

# Create session
session = MossTTSRealtimeStreamingSession(
    inferencer=inferencer,
    processor=processor,
    codec=codec,
    codec_sample_rate=24000,
    prefill_text_len=12,  # Start generation after 12 tokens
    temperature=0.8,
    top_p=0.6,
    top_k=30,
    do_sample=True,
    repetition_penalty=1.1,
    repetition_window=50,
)
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:262-275](), [moss_tts_realtime/app.py:416-429]()

### Setting Voice Prompt

The voice prompt defines the speaker identity for generated audio. Reference audio is encoded into RVQ codes and passed to the session.

```python
# Encode reference audio
prompt_audio = _load_audio(Path("prompt.wav"), target_sample_rate=24000)
prompt_result = codec.encode(prompt_audio.unsqueeze(0).to(device))
prompt_tokens = prompt_result["audio_codes"].cpu().numpy().squeeze(1)

# Set voice prompt for session
session.set_voice_prompt_tokens(prompt_tokens)
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:254-276](), [moss_tts_realtime/app.py:431-434]()

---

## Turn Management

### reset_turn()

The `reset_turn()` method initializes a new dialogue turn. It handles context management via the `reset_cache` parameter.

#### Text-Only Mode
Used when starting a turn with only a text prompt.
```python
session.reset_turn(
    input_ids=turn_input_ids, # Pre-constructed tokens [T, 17]
    include_system_prompt=True,
    reset_cache=True,
)
```

#### User Audio Mode
Used for voice-to-voice scenarios where user speech is provided as input.
```python
session.reset_turn(
    user_text="Hello!",
    user_audio_tokens=encoded_user_codes,
    include_system_prompt=True,
    reset_cache=True,
)
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:278-293](), [moss_tts_realtime/app.py:436-446]()

---

## Incremental Text Input

### push_text() and push_text_tokens()

These methods feed text to the session. `push_text()` handles raw strings, while `push_text_tokens()` accepts integer IDs.

```python
with codec.streaming(batch_size=1):
    for text_delta in llm_stream:
        # Returns list[torch.Tensor] of audio tokens [T, 16]
        audio_frames = session.push_text(text_delta)
        # Yield audio frames to decoder...
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:162-167](), [moss_tts_realtime/app.py:514-518]()

### end_text()

Signals that no more text will be provided for this turn. This triggers generation for any remaining buffered text.

```python
audio_frames = session.end_text()
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:169-172](), [moss_tts_realtime/app.py:522-524]()

### drain()

Continues audio generation after text input has ended. This should be called in a loop until `inferencer.is_finished` is true.

```python
while not session.inferencer.is_finished:
    audio_frames = session.drain(max_steps=1)
    if not audio_frames:
        break
    # Process audio frames...
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:174-183](), [moss_tts_realtime/app.py:526-533]()

---

## Audio Decoding

### AudioStreamDecoder

The `AudioStreamDecoder` manages the transformation of discrete RVQ tokens back into raw audio waveforms using the codec.

```mermaid
graph LR
    subgraph "Token Input"
        T["audio_frames<br/>[T, 16]"] --> S["_sanitize_tokens()<br/>[example_llm_stream_to_tts.py:43]"]
    end
    
    subgraph "Buffering"
        S --> P["decoder.push_tokens()<br/>[streaming_mossttsrealtime.py]"]
    end
    
    subgraph "Waveform Synthesis"
        P --> C["decoder.audio_chunks()"]
        C --> D["codec.decode()"]
        D --> W["Waveform chunk"]
    end
```

### Sanitization and Flushing

Tokens must be sanitized to remove the `audio_eos_token` (1026) and any out-of-range values before decoding.

```python
# From example_llm_stream_to_tts.py:43-64
def _sanitize_tokens(tokens, codebook_size, audio_eos_token):
    # ... logic to truncate at EOS or invalid token ...
    return tokens, is_stop
```

After the generation loop ends, `decoder.flush()` must be called to retrieve the final remaining audio samples.

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:43-92](), [moss_tts_realtime/app.py:202-254]()

---

## Integration with Streaming LLMs

The typical integration pattern involves a `fake_llm_text_stream` or a real API response (OpenAI/vLLM) feeding into the `run_streaming_tts` pipeline.

```python
# From example_llm_stream_to_tts.py:139-185
def run_streaming_tts(session, codec, decoder, text_deltas):
    with codec.streaming(batch_size=1):
        for delta in text_deltas:
            audio_frames = session.push_text(delta)
            yield from decode_audio_frames(audio_frames, decoder, ...)
            
        audio_frames = session.end_text()
        yield from decode_audio_frames(audio_frames, decoder, ...)
        
        while True:
            audio_frames = session.drain(max_steps=1)
            if not audio_frames or session.inferencer.is_finished:
                break
            yield from decode_audio_frames(audio_frames, decoder, ...)
            
        yield from flush_decoder(decoder)
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:139-185](), [moss_tts_realtime/example_multiturn_stream_to_tts.py:115-145]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page documents advanced features and specialized use cases of the MOSS-TTS Family. It covers multilingual synthesis, fine-grained pronunciation control, voice cloning techniques, multi-speaker dialogue generation, real-time streaming synthesis, and duration control mechanisms.

For basic model usage and API reference, see [Quick Start](#2.2) and [Python API](#6.2). For model architecture details, see [Architecture Variants](#3.3). For complete parameter specifications, see [Generation Hyperparameters](#8.1).

---

## 7.1 Multilingual Support

The MOSS-TTS Family supports **20 languages** across six major linguistic groups. Multilingual capabilities are implemented at the audio tokenizer level through the MOSS-Audio-Tokenizer, which provides a unified discrete audio interface.

### Supported Languages

| Language Group | Languages |
|---|---|
| **East Asian** | Chinese, Japanese, Korean |
| **Western European** | English, German, Spanish, French, Italian, Portuguese |
| **Eastern European** | Russian, Polish, Czech, Hungarian |
| **Scandinavian** | Danish, Swedish |
| **Mediterranean** | Greek |
| **Middle Eastern** | Arabic, Hebrew, Persian, Turkish |

### Model-Specific Language Support

MOSS-TTS, MOSS-TTSD, and MOSS-TTS-Realtime provide full multilingual and code-switching support. MOSS-VoiceGenerator currently focuses on high-quality synthesis in Chinese and English.

**Sources**: [README.md:59](), [docs/moss_tts_model_card.md:33](), [docs/moss_voice_generator_model_card:16]()

### Code-Switching Capabilities

MOSS-TTS supports **code-switching**: generating speech that naturally transitions between languages within a single utterance (e.g., Chinese–English). This is enabled by a shared acoustic space and joint multilingual training, ensuring smooth transitions and consistent speaker identity.

**Sources**: [docs/moss_tts_model_card.md:34](), [README.md:89]()

For details, see [Multilingual Support](#7.1).

---

## 7.2 Pronunciation Control

MOSS-TTS provides fine-grained pronunciation control through multiple input modalities: native text, tone-numbered Pinyin, and IPA phonetic notation.

### Input Modalities

*   **Pinyin**: Tone-numbered format (e.g., `ni3 hao3`) for precise Mandarin control.
*   **IPA**: International Phonetic Alphabet sequences wrapped in `/.../` delimiters (e.g., `/həˈloʊ/`).
*   **Mixed Mode**: Arbitrary combinations of Chinese, English, Pinyin, and IPA in a single string.

### System Flow: Text to Phonetic Space

```mermaid
graph TD
    subgraph "Text_Input_Space"
        T1["Native Script (UTF-8)"]
        T2["Pinyin (Tone-Numbered)"]
        T3["IPA (Wrapped in /.../)"]
    end

    subgraph "Code_Entity_Space"
        PROC["MossTTSDelayProcessor / MossTTSLocalProcessor"]
        BUM["build_user_message()"]
        TOKENIZER["PreTrainedTokenizerBase"]
    end

    T1 --> BUM
    T2 --> BUM
    T3 --> BUM
    BUM --> PROC
    PROC --> TOKENIZER
    TOKENIZER --> MODEL_INPUTS["input_ids"]
```

**Sources**: [docs/moss_tts_model_card.md:28-32](), [README.md:89]()

For details, see [Pronunciation Control](#7.2).

---

## 7.3 Voice Cloning

MOSS-TTS implements zero-shot voice cloning, enabling synthesis in a target speaker's voice using only a short reference audio sample (3-10 seconds).

### Cloning Modes

1.  **Generation Mode**: Reference audio informs the voice timbre, but the synthesized text is independent.
2.  **Continuation Mode**: Synthesizes text as a direct continuation of the reference audio, ensuring seamless flow and identity consistency.

**Sources**: [docs/moss_tts_model_card.md:25-26](), [docs/moss_ttsd_model_card.md:50]()

For details, see [Voice Cloning](#7.3).

---

## 7.4 Multi-speaker Dialogue

MOSS-TTSD is specialized for multi-party conversational speech synthesis. It handles natural turn-taking, overlapping patterns, and distinct persona maintenance for 1 to 5 speakers.

### Dialogue Specification

Speakers are identified using tags like `[S1]`, `[S2]`, etc. Each tag is mapped to a corresponding reference audio sample provided in the `reference` list.

```python
# Mapping speaker tags to reference audios in MOSS-TTSD
text = "[S1] Hello there. [S2] Hi! How are you?"
refs = [ref_audio_s1, ref_audio_s2]
conversation = [processor.build_user_message(text=text, reference=refs)]
```

**Sources**: [docs/moss_ttsd_model_card.md:19-21](), [docs/moss_ttsd_model_card.md:110-113]()

For details, see [Multi-speaker Dialogue](#7.4).

---

## 7.5 Streaming and Real-time Synthesis

MOSS-TTS-Realtime is designed for low-latency voice agents. It uses incremental generation and multi-turn KV cache reuse to minimize response time.

### Streaming Pipeline

The system uses a `MossTTSRealtimeStreamingSession` to manage state across turns. Text is pushed via `push_text()`, and audio chunks are retrieved via `drain()`.

```mermaid
graph LR
    subgraph "Realtime_API_Entities"
        SESS["MossTTSRealtimeStreamingSession"]
        PT["push_text()"]
        DR["drain()"]
        RT_PROC["MossTTSRealtimeProcessor"]
    end

    subgraph "Inference_Engine"
        MODEL["MossTTSRealtimeModel"]
        KV["KV Cache (Reuse)"]
        ASD["AudioStreamDecoder"]
    end

    PT --> SESS
    SESS --> RT_PROC
    RT_PROC --> MODEL
    MODEL --> KV
    MODEL --> ASD
    ASD --> DR
    DR --> AUDIO_CHUNKS["24kHz Audio Chunks"]
```

**Sources**: [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-53](), [README.md:92]()

For details, see [Streaming and Real-time Synthesis](#7.5).

---

## 7.6 Duration Control

MOSS-TTS supports precise timing control through the `tokens` parameter. Because the audio tokenizer operates at a fixed rate, the relationship is deterministic.

### Timing Logic

*   **Rate**: 1 second ≈ 12.5 tokens.
*   **Mechanism**: The `tokens` field in `UserMessage` specifies the target length for the synthesized segment.
*   **Support**: Available in MOSS-TTS, MOSS-TTSD, and MOSS-SoundEffect.

**Sources**: [docs/moss_tts_model_card.md:27](), [docs/moss_sound_effect_model_card.md:142]()

For details, see [Duration Control](#7.6).

---

# Page: Multilingual Support

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page documents the multilingual capabilities of the MOSS-TTS Family, including the 20 supported languages, language group classifications, model-specific coverage, input modality options (native scripts, Pinyin, IPA, mixed input), and code-switching functionality.

---

## Overview

The MOSS-TTS Family provides comprehensive multilingual support across three of its five production models. **MOSS-TTS**, **MOSS-TTSD**, and **MOSS-TTS-Realtime** support **20 languages** spanning six major linguistic groups [README.md:89-95](). **MOSS-VoiceGenerator** and **MOSS-SoundEffect** operate in language-agnostic mode, as they generate voice characteristics and environmental audio from text descriptions rather than synthesizing speech in specific languages [docs/moss_voice_generator_model_card.md:21-22](), [docs/moss_sound_effect_model_card.md:33-34]().

The multilingual architecture is unified across supported models through the shared **MOSS-Audio-Tokenizer (Cat)**, which provides a consistent discrete audio representation trained on 3 million hours of diverse multilingual data [README.md:358-368]().

**Sources**: [README.md:89-95](), [README_zh.md:92-96](), [docs/moss_tts_model_card.md:3-16]()

---

## Supported Languages

The MOSS-TTS Family supports 20 languages across six linguistic groups. The table below provides language names, ISO 639-1 codes, and linguistic classification.

| Language | Code | Language Group |
|---|---|---|
| Chinese | `zh` | East Asian |
| Japanese | `ja` | East Asian |
| Korean | `ko` | East Asian |
| English | `en` | Western European (Germanic) |
| German | `de` | Western European (Germanic) |
| Spanish | `es` | Western European (Romance) |
| French | `fr` | Western European (Romance) |
| Italian | `it` | Western European (Romance) |
| Portuguese | `pt` | Western European (Romance) |
| Russian | `ru` | Eastern European (Slavic) |
| Polish | `pl` | Eastern European (Slavic) |
| Czech | `cs` | Eastern European (Slavic) |
| Danish | `da` | Scandinavian |
| Swedish | `sv` | Scandinavian |
| Hungarian | `hu` | Eastern European (Uralic) |
| Greek | `el` | Mediterranean |
| Arabic | `ar` | Middle Eastern (Semitic) |
| Hebrew | `he` | Middle Eastern (Semitic) |
| Persian (Farsi) | `fa` | Middle Eastern (Indo-Iranian) |
| Turkish | `tr` | Middle Eastern (Turkic) |

**Coverage spans**:
- **3 East Asian languages**: Chinese, Japanese, Korean [docs/moss_ttsd_model_card.md:28]()
- **6 Western European languages**: English, German, Spanish, French, Italian, Portuguese [docs/moss_ttsd_model_card.md:28]()
- **4 Eastern European languages**: Russian, Polish, Czech, Hungarian
- **2 Scandinavian languages**: Danish, Swedish
- **1 Mediterranean language**: Greek
- **4 Middle Eastern languages**: Arabic, Hebrew, Persian, Turkish

**Sources**: [README.md:89-95](), [README_zh.md:92-96](), [docs/moss_ttsd_model_card.md:28]()

---

## Model-Specific Language Coverage

Model-Specific Language Support Architecture
```mermaid
graph TB
    subgraph "Language Support Matrix"
        LANGS["20 Supported Languages"]
    end
    
    subgraph "Speech Synthesis Models"
        MOSS_TTS["MOSS-TTS<br/>(MossTTSDelay 8B / MossTTSLocal 1.7B)"]
        MOSS_TTSD["MOSS-TTSD<br/>(MossTTSDelay 8B)"]
        MOSS_TTSR["MOSS-TTS-Realtime<br/>(MossTTSRealtime 1.7B)"]
    end
    
    subgraph "Language-Agnostic Models"
        MOSS_VG["MOSS-VoiceGenerator<br/>(Voice Design)"]
        MOSS_SE["MOSS-SoundEffect<br/>(Environmental Audio)"]
    end
    
    LANGS -->|"Full multilingual synthesis"| MOSS_TTS
    LANGS -->|"Multi-speaker dialogue"| MOSS_TTSD
    LANGS -->|"Real-time streaming"| MOSS_TTSR
    
    LANGS -.->|"Instruction text only"| MOSS_VG
    LANGS -.->|"Description text only"| MOSS_SE
    
    MOSS_TTS -->|"Code-switching capability"| CODE_SWITCH["Mixed Language Utterances"]
    MOSS_TTSD -->|"Per-speaker language"| CODE_SWITCH
```
**Sources**: [README.md:89-95](), [docs/moss_tts_model_card.md:33-34](), [docs/moss_ttsd_model_card.md:28]()

### MOSS-TTS
Both **MossTTSDelay-8B** and **MossTTSLocal-1.7B** support all 20 languages for direct text-to-speech synthesis, zero-shot voice cloning with multilingual reference audio, and code-switching [docs/moss_tts_model_card.md:33-34]().

### MOSS-TTSD
**MOSS-TTSD-v1.0** (8B) supports all 20 languages for multi-speaker dialogue generation. Each speaker in a dialogue can use a different language, and speakers maintain consistent voice characteristics across language switches [docs/moss_ttsd_model_card.md:28]().

### MOSS-TTS-Realtime
**MOSS-TTS-Realtime** (1.7B) supports all 20 languages for low-latency streaming synthesis with multi-turn context awareness [README.md:95](). It maintains language consistency across conversation turns while preserving voice characteristics.

### MOSS-VoiceGenerator and MOSS-SoundEffect
These models are language-agnostic. They accept instruction text or ambient descriptions (primarily in Chinese and English) but do not synthesize speech content in those languages [docs/moss_voice_generator_model_card.md:16](), [docs/moss_sound_effect_model_card.md:33-34]().

---

## Input Modalities

The MOSS-TTS system supports four distinct input modalities for text input, enabling precise control over pronunciation across all supported languages.

Input Modality Processing Pipeline
```mermaid
graph LR
    subgraph "Input Text Variants"
        NATIVE["Native Script Text<br/>UTF-8 in language-specific scripts"]
        PINYIN["Pinyin Input<br/>Tone-numbered Chinese"]
        IPA["IPA Phonetic Input<br/>Wrapped in /.../"]
        MIXED["Mixed Input<br/>Combination of above"]
    end
    
    subgraph "Processing Layer"
        PROCESSOR["AutoProcessor"]
        BUILD_MSG["processor.build_user_message()"]
        TOKENIZE["Text Tokenization"]
    end
    
    subgraph "Model Layer"
        MODEL["MossTTSDelayModel / MossTTSLocalModel"]
        GENERATE["model.generate()"]
    end
    
    NATIVE --> BUILD_MSG
    PINYIN --> BUILD_MSG
    IPA --> BUILD_MSG
    MIXED --> BUILD_MSG
    
    BUILD_MSG --> PROCESSOR
    PROCESSOR --> TOKENIZE
    TOKENIZE --> MODEL
    MODEL --> GENERATE
```
**Sources**: [docs/moss_tts_model_card.md:28-34](), [docs/moss_tts_model_card.md:84-88]()

### Native Script Text
The `AutoProcessor` accepts UTF-8 encoded text in any supported script, including Latin, Cyrillic, Han characters, Hiragana/Katakana/Hangul, Arabic, Hebrew, and Greek [docs/moss_tts_model_card.md:33]().

### Pinyin Input
Pinyin input enables pronunciation control for Chinese text using tone-numbered romanization (e.g., `ni3 hao3`) [docs/moss_tts_model_card.md:30](). This is useful for disambiguating homographs and controlling tone variations.

### IPA Input
IPA (International Phonetic Alphabet) input provides universal phonetic control for all supported languages. IPA sequences must be wrapped in forward slashes: `/.../` [docs/moss_tts_model_card.md:31]().

### Mixed Input
Mixed input combines native text, Pinyin, and IPA within a single utterance (e.g., `您好，请问您来自哪 zuo4 cheng2 shi4？`) [docs/moss_tts_model_card.md:32]().

**Sources**: [docs/moss_tts_model_card.md:28-34]()

---

## Code-Switching

Code-switching refers to the ability to generate speech that naturally transitions between multiple languages within a single utterance. MOSS-TTS and MOSS-TTSD support code-switching as a first-class capability [docs/moss_tts_model_card.md:34]().

**Implementation**: Code-switching is handled transparently. Users provide mixed-language text to `processor.build_user_message()` [docs/moss_tts_model_card.md:34](). The model automatically detects language boundaries and applies appropriate phonetic rules while maintaining voice identity consistency.

**Sources**: [docs/moss_tts_model_card.md:34](), [docs/moss_ttsd_model_card.md:28]()

---

## Implementation Details

### Processor Interface
Language handling is implemented through `AutoProcessor`, which uses a `tokenizer` to convert text into IDs [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:31-32]().

```python
# From docs/moss_tts_model_card.md:129-132
processor = AutoProcessor.from_pretrained(
    pretrained_model_name_or_path,
    trust_remote_code=True,
)
```

### Real-time Multilingual Processing
For streaming scenarios, the `MossTTSRealtimeProcessor` manages a mixed text/audio token layout [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:26-29](). It uses special tokens like `<|text_pad|>` and `<|audio_pad|>` to align multilingual text with audio codebooks [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:37-38]().

Natural Language Space to Code Entity Space
```mermaid
classDiagram
    class "AutoProcessor" {
        +tokenizer
        +audio_tokenizer
        +build_user_message(text, reference)
    }
    class "MossTTSRealtimeProcessor" {
        +tokenizer
        +audio_pad_token_id
        +text_pad_token_id
        +make_user_prompt(text, audio_tokens)
    }
    class "MossTTSDelayModel" {
        +backbone
        +generate(input_ids, attention_mask)
    }
    
    "AutoProcessor" ..> "MossTTSRealtimeProcessor" : specialized for streaming
    "AutoProcessor" --> "MossTTSDelayModel" : provides inputs to
```
**Sources**: [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-46](), [docs/moss_tts_model_card.md:129-140]()

### Summary Table

| Feature | MOSS-TTS | MOSS-TTSD | MOSS-TTS-Realtime | MOSS-VoiceGenerator | MOSS-SoundEffect |
|---|---|---|---|---|---|
| **Languages Supported** | 20 | 20 | 20 | 2 (ZH/EN) | N/A |
| **Pinyin/IPA Support** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Code-Switching** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Primary Architecture** | Delay/Local | Delay | Realtime | Delay | Delay |

**Sources**: [README.md:89-95](), [docs/moss_tts_model_card.md:63-68](), [docs/moss_ttsd_model_card.md:38-40]()

---

# Page: Pronunciation Control

# Pronunciation Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



## Purpose and Scope

This document explains the fine-grained pronunciation control capabilities of MOSS-TTS models, which enable precise specification of how text should be pronounced. The system supports four input modalities: native text, tone-numbered Pinyin, IPA phonetic notation, and mixed combinations of these formats. This functionality is essential for handling proper nouns, technical terms, tonal corrections, and cross-linguistic content where standard text-to-speech pronunciation may be insufficient.

For information about multilingual text synthesis (language selection and code-switching), see [Multilingual Support](#7.1). For voice characteristics and speaker identity control, see [Voice Cloning](#7.3).

---

## Overview

MOSS-TTS provides pronunciation control through specialized input formatting that allows users to override default pronunciation behavior. This capability addresses common TTS challenges:

- **Proper nouns**: Names, places, brands that may have non-standard pronunciations.
- **Tonal precision**: Chinese tones that require exact specification.
- **Technical terminology**: Domain-specific words with specific phonetic requirements.
- **Ambiguous characters**: Words with multiple valid pronunciations depending on context (polyphones).
- **Cross-linguistic elements**: Foreign words embedded in native text.

The system processes these specialized inputs through the `AutoProcessor` class, which detects and handles each format appropriately before tokenization and model inference.

**Sources**: [README.md:89-90](), [docs/moss_tts_model_card.md:3-4](), [docs/moss_tts_model_card.md:28-34]()

---

## Input Modalities

### Native Text Input

Native text is the default input mode, accepting UTF-8 encoded text in any of the 20 supported languages. The system applies language-specific text normalization and phoneme prediction based on trained models.

```python
# Standard Chinese text
text = "您好，请问您来自哪座城市？"

# Standard English text
text = "Hello, may I ask which city you are from?"

# Processed via standard pipeline
conversation = [processor.build_user_message(text=text)]
```

This mode works well for most content but may produce unexpected pronunciations for ambiguous words or proper nouns.

**Sources**: [docs/moss_tts_model_card.md:33-34](), [docs/moss_tts_model_card.md:135-136]()

---

### Pinyin Input (Tone-Numbered)

Pinyin input provides precise control over Chinese pronunciation by specifying both phonemes and tones explicitly. Tones are indicated with digits 1-5 (representing the four tones plus neutral tone) appended to each syllable.

#### Format Specification

- Each syllable is represented as `[consonant][vowel][tone_number]`.
- Syllables are space-separated.
- Punctuation marks should not have spaces before them (preserved from original Chinese formatting).
- Example: `ni3 hao3` (你好), `nin2` (您), `qing3 wen4` (请问).

#### Practical Example

```python
# Original Chinese
text_original = "您好，请问您来自哪座城市？"

# Pinyin with tone 3 for 问 (original tone)
text_pinyin_1 = "nin2 hao3，qing3 wen4 nin2 lai2 zi4 na3 zuo4 cheng2 shi4？"

# Pinyin with tone 4 for 问 (modified pronunciation)
text_pinyin_2 = "nin2 hao3，qing4 wen3 nin2 lai2 zi4 na4 zuo3 cheng4 shi3？"
```

The second example demonstrates tonal modification: changing `wen4` to `wen3` and adjusting other tones to create different prosodic patterns.

**Sources**: [docs/moss_tts_model_card.md:30-32](), [docs/moss_tts_model_card.md:137-138]()

#### Conversion Utility

The `pypinyin` library provides automatic conversion from Chinese text to tone-numbered Pinyin:

```python
import re
from pypinyin import pinyin, Style

CN_PUNCT = r"，。！？；：、（）""''"

def fix_punctuation_spacing(s: str) -> str:
    s = re.sub(rf"\s+([{CN_PUNCT}])", r"\1", s)
    s = re.sub(rf"([{CN_PUNCT}])\s+", r"\1", s)
    return s

def zh_to_pinyin_tone3(text: str, strict: bool = True) -> str:
    result = pinyin(
        text,
        style=Style.TONE3,
        heteronym=False,
        strict=strict,
        errors="default",
    )
    s = " ".join(item[0] for item in result)
    return fix_punctuation_spacing(s)

# Usage
text = zh_to_pinyin_tone3("您好，请问您来自哪座城市？")
# Output: nin2 hao3，qing3 wen4 nin2 lai2 zi4 na3 zuo4 cheng2 shi4？
```

Users can then manually adjust individual tone numbers to achieve desired pronunciation effects.

**Sources**: [docs/moss_tts_model_card.md:336-370]()

---

### IPA Input (Phonetic Notation)

International Phonetic Alphabet (IPA) input enables language-agnostic phonetic specification. IPA sequences must be wrapped in forward slashes (`/.../`) to distinguish them from regular text.

#### Format Specification

- IPA sequences enclosed in `/.../` delimiters.
- Standard IPA symbols for consonants, vowels, and prosodic markers.
- Suitable for any language supported by IPA notation.
- Useful for precise phonetic control when Pinyin is not applicable.

#### Example

```python
# IPA representation of English phrase
text_ipa = "/həloʊ, meɪ aɪ æsk wɪtʃ sɪti juː ɑːr frʌm?/"

conversation = [processor.build_user_message(text=text_ipa)]
```

**Sources**: [docs/moss_tts_model_card.md:31-32](), [docs/moss_tts_model_card.md:140]()

#### Conversion Utility

The `DeepPhonemizer` library converts English text to IPA notation:

```python
from dp.phonemizer import Phonemizer

# Download checkpoint from:
# https://public-asai-dl-models.s3.eu-central-1.amazonaws.com/DeepPhonemizer/en_us_cmudict_ipa_forward.pt
model_path = "<path-to-phonemizer-checkpoint>"
phonemizer = Phonemizer.from_checkpoint(model_path)

english_text = "Hello, may I ask which city you are from?"
phoneme_outputs = phonemizer(
    english_text,
    lang="en_us",
    batch_size=8
)
model_input_text = f"/{phoneme_outputs}/"
# Output: /həloʊ, meɪ aɪ æsk wɪtʃ sɪti juː ɑːr frʌm?/
```

**Sources**: [docs/moss_tts_model_card.md:374-396]()

---

### Mixed Input Mode

Mixed input combines native text with Pinyin or IPA segments, enabling fine-grained control over specific words while maintaining natural text for the remainder. This is particularly useful for:

- Proper nouns within natural sentences.
- Technical terms requiring specific pronunciation.
- Partial corrections without rewriting entire sentences.

#### Format Rules

- Native text, Pinyin, and IPA can be freely intermixed.
- Pinyin segments use space-separated syllables with tone numbers.
- IPA segments must be wrapped in `/.../`.
- No special delimiter required between native and Pinyin segments.
- The processor automatically detects format boundaries.

#### Example

```python
# Chinese text with Pinyin override for "哪座城市"
text_mixed = "您好，请问您来自哪 zuo4 cheng2 shi4？"
#           [native Chinese]      [Pinyin]

conversation = [processor.build_user_message(text=text_mixed)]
```

In this example, "您好，请问您来自哪" uses default Chinese pronunciation, while "zuo4 cheng2 shi4" specifies exact Pinyin for "座城市".

**Sources**: [docs/moss_tts_model_card.md:32](), [docs/moss_tts_model_card.md:139]()

---

## Input Processing Architecture

The following diagram illustrates how the `AutoProcessor` handles different input modalities and routes them to the unified phoneme space used by the `MossTTSDelayModel`.

### Diagram: Input Processing Data Flow

```mermaid
graph TB
    subgraph "Input Layer"
        NATIVE["Native Text Input<br/>(UTF-8 in supported language)"]
        PINYIN["Pinyin Input<br/>(space-separated, tone-numbered)"]
        IPA["IPA Input<br/>(wrapped in /.../)"]
        MIXED["Mixed Input<br/>(native + Pinyin/IPA segments)"]
    end
    
    subgraph "AutoProcessor Detection"
        PARSER["Text Parser<br/>AutoProcessor.from_pretrained()"]
        DETECTOR["Format Detector<br/>Identifies Pinyin/IPA patterns"]
    end
    
    subgraph "Format-Specific Processing"
        NATIVE_NORM["Native Text Normalization<br/>Language-specific rules"]
        PINYIN_CONV["Pinyin to Phoneme<br/>Tone number interpretation"]
        IPA_CONV["IPA to Phoneme<br/>Direct phoneme mapping"]
        MIXED_SEG["Segment Splitter<br/>Partition native/controlled"]
    end
    
    subgraph "Unified Phoneme Representation"
        PHONEME["Phoneme Sequence"]
        TOKEN["Text Tokenization"]
    end
    
    subgraph "Model Input"
        INPUT_IDS["input_ids tensor<br/>Combined text + phoneme tokens"]
        BUILD_MSG["processor.build_user_message()"]
    end
    
    NATIVE --> PARSER
    PINYIN --> PARSER
    IPA --> PARSER
    MIXED --> PARSER
    
    PARSER --> DETECTOR
    
    DETECTOR -->|"native detected"| NATIVE_NORM
    DETECTOR -->|"pinyin detected"| PINYIN_CONV
    DETECTOR -->|"IPA detected (/.../)"| IPA_CONV
    DETECTOR -->|"mixed detected"| MIXED_SEG
    
    MIXED_SEG --> NATIVE_NORM
    MIXED_SEG --> PINYIN_CONV
    MIXED_SEG --> IPA_CONV
    
    NATIVE_NORM --> PHONEME
    PINYIN_CONV --> PHONEME
    IPA_CONV --> PHONEME
    
    PHONEME --> TOKEN
    TOKEN --> INPUT_IDS
    BUILD_MSG --> INPUT_IDS
```

**Sources**: [docs/moss_tts_model_card.md:129-133](), [docs/moss_tts_model_card.md:135-140](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29]()

---

## Pronunciation Control Pipeline

This diagram shows the relationship between code entities involved in processing pronunciation-controlled input from the user API down to model inference.

### Diagram: Pronunciation Control Code Entity Map

```mermaid
graph LR
    subgraph "User API"
        USER["User calls<br/>processor.build_user_message(text=...)"]
    end
    
    subgraph "AutoProcessor Entities"
        BUILD["build_user_message()<br/>processor.py"]
        USER_MSG["UserMessage dataclass<br/>text field"]
    end
    
    subgraph "Internal Processing"
        TOKENIZE["Text Tokenizer<br/>Handles Pinyin/IPA/Mixed"]
        NORMALIZE["Text Normalization<br/>(normalize_inputs=True)"]
        PHONEME_MAP["Phoneme Mapping<br/>Convert to internal representation"]
    end
    
    subgraph "Batch Construction"
        CALL["processor(conversations, mode='generation')"]
        BATCH["Batch dict with input_ids"]
    end
    
    subgraph "Model Inference"
        GENERATE["MossTTSDelayModel.generate()"]
        OUTPUTS["Generated RVQ audio tokens"]
    end
    
    subgraph "Decoding"
        DECODE["processor.decode(outputs)"]
        AUDIO["Audio waveform with<br/>controlled pronunciation"]
    end
    
    USER --> BUILD
    BUILD --> USER_MSG
    USER_MSG --> TOKENIZE
    TOKENIZE --> NORMALIZE
    NORMALIZE --> PHONEME_MAP
    PHONEME_MAP --> CALL
    CALL --> BATCH
    BATCH --> GENERATE
    GENERATE --> OUTPUTS
    OUTPUTS --> DECODE
    DECODE --> AUDIO
```

**Sources**: [docs/moss_tts_model_card.md:129-132](), [docs/moss_tts_model_card.md:146-161](), [docs/moss_voice_generator_model_card.md:72-76](), [docs/moss_sound_effect_model_card.md:123-127]()

---

## Complete Usage Examples

### Example 1: Native Text

```python
from transformers import AutoModel, AutoProcessor
import torch
import torchaudio

processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True
)
processor.audio_tokenizer = processor.audio_tokenizer.to("cuda")

model = AutoModel.from_pretrained(
    "OpenMOSS-Team/MOSS-TTS",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16
).to("cuda")

# Native Chinese text - uses default pronunciation
text = "您好，请问您来自哪座城市？"
conversation = [[processor.build_user_message(text=text)]]

batch = processor(conversation, mode="generation")
outputs = model.generate(
    input_ids=batch["input_ids"].to("cuda"),
    attention_mask=batch["attention_mask"].to("cuda"),
    max_new_tokens=512
)

message = processor.decode(outputs)[0]
audio = message.audio_codes_list[0]
torchaudio.save("output_native.wav", audio.unsqueeze(0), 24000)
```

**Sources**: [docs/moss_tts_model_card.md:89-133](), [docs/moss_tts_model_card.md:171-194]()

---

### Example 2: Pinyin Control

```python
# Same processor and model as above

# Pinyin with tone numbers - precise tonal control
text_pinyin = "nin2 hao3，qing3 wen4 nin2 lai2 zi4 na3 zuo4 cheng2 shi4？"
conversation = [[processor.build_user_message(text=text_pinyin)]]

batch = processor(conversation, mode="generation")
outputs = model.generate(
    input_ids=batch["input_ids"].to("cuda"),
    attention_mask=batch["attention_mask"].to("cuda"),
    max_new_tokens=512
)

message = processor.decode(outputs)[0]
audio = message.audio_codes_list[0]
torchaudio.save("output_pinyin.wav", audio.unsqueeze(0), 24000)
```

**Sources**: [docs/moss_tts_model_card.md:151](), [docs/moss_tts_model_card.md:188-194]()

---

### Example 3: IPA Control

```python
# IPA phonetic notation for English
text_ipa = "/həloʊ, meɪ aɪ æsk wɪtʃ sɪti juː ɑːr frʌm?/"
conversation = [[processor.build_user_message(text=text_ipa)]]

batch = processor(conversation, mode="generation")
outputs = model.generate(
    input_ids=batch["input_ids"].to("cuda"),
    attention_mask=batch["attention_mask"].to("cuda"),
    max_new_tokens=512
)

message = processor.decode(outputs)[0]
audio = message.audio_codes_list[0]
torchaudio.save("output_ipa.wav", audio.unsqueeze(0), 24000)
```

**Sources**: [docs/moss_tts_model_card.md:154](), [docs/moss_tts_model_card.md:188-194]()

---

### Example 4: Mixed Input

```python
# Mixed Chinese text with Pinyin override for specific words
text_mixed = "您好，请问您来自哪 zuo4 cheng2 shi4？"
conversation = [[processor.build_user_message(text=text_mixed)]]

batch = processor(conversation, mode="generation")
outputs = model.generate(
    input_ids=batch["input_ids"].to("cuda"),
    attention_mask=batch["attention_mask"].to("cuda"),
    max_new_tokens=512
)

message = processor.decode(outputs)[0]
audio = message.audio_codes_list[0]
torchaudio.save("output_mixed.wav", audio.unsqueeze(0), 24000)
```

**Sources**: [docs/moss_tts_model_card.md:153](), [docs/moss_tts_model_card.md:188-194]()

---

## Input Format Comparison

The following table summarizes when to use each input modality:

| Input Type | Format | Use Cases | Example |
|------------|--------|-----------|---------|
| **Native Text** | UTF-8 in supported language | General text with standard pronunciation | `您好，请问您来自哪座城市？` |
| **Pinyin** | Space-separated syllables with tone numbers | Chinese pronunciation control, tonal corrections | `nin2 hao3，qing3 wen4 nin2 lai2 zi4 na3 zuo4 cheng2 shi4？` |
| **IPA** | Phonetic symbols wrapped in `/.../` | Language-agnostic phonetic specification | `/həloʊ, meɪ aɪ æsk wɪtʃ sɪti juː ɑːr frʌm?/` |
| **Mixed** | Combination of above formats | Selective pronunciation control for specific words | `您好，请问您来自哪 zuo4 cheng2 shi4？` |

**Sources**: [docs/moss_tts_model_card.md:30-34](), [docs/moss_tts_model_card.md:135-140]()

---

## Model Support Matrix

Pronunciation control features are primarily available in the flagship foundational models. Specialized models like `MOSS-VoiceGenerator` and `MOSS-SoundEffect` prioritize high-level descriptions over phoneme-level control.

| Model | Native Text | Pinyin | IPA | Mixed Input |
|-------|-------------|--------|-----|-------------|
| **MOSS-TTS** (8B Delay) | ✅ | ✅ | ✅ | ✅ |
| **MOSS-TTS** (1.7B Local) | ✅ | ✅ | ✅ | ✅ |
| **MOSS-TTSD** | ✅ | ⚠️ Limited | ⚠️ Limited | ⚠️ Limited |
| **MOSS-TTS-Realtime** | ✅ | ⚠️ Limited | ⚠️ Limited | ⚠️ Limited |
| **MOSS-VoiceGenerator** | ✅ | ❌ | ❌ | ❌ |
| **MOSS-SoundEffect** | ✅ | ❌ | ❌ | ❌ |

**Legend**:
- ✅ Full support with extensive testing.
- ⚠️ Supported but may require additional validation for conversational context.
- ❌ Not supported (model designed for instruction-based or ambient generation).

**Sources**: [docs/moss_tts_model_card.md:67-68](), [docs/moss_ttsd_model_card.md:40](), [docs/moss_voice_generator_model_card.md:139-140](), [docs/moss_sound_effect_model_card.md:141]()

---

## Technical Considerations

### Performance Impact

Pronunciation control modes have minimal performance impact compared to native text processing, as the heavy lifting occurs during the `AutoProcessor` pre-processing stage rather than during `MossTTSDelayModel` inference.

### Tokenization Behavior

The processor handles different input formats during tokenization:

1. **Detection phase**: Identifies format markers (spaces between syllables, `/.../` wrappers).
2. **Segmentation phase**: Splits mixed input into homogeneous segments.
3. **Normalization phase**: Applies format-specific rules (e.g., `normalize_inputs=True` for VoiceGenerator).
4. **Unification phase**: Combines all segments into unified phoneme sequence for `input_ids` construction.

This pipeline ensures consistent tokenization regardless of input format.

**Sources**: [docs/moss_voice_generator_model_card.md:72-76](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:115-129]()

---

## Limitations and Best Practices

### Limitations

1. **Pinyin syllable boundaries**: Must use spaces to separate syllables; connected Pinyin strings may be misinterpreted.
2. **IPA delimiter requirement**: IPA sequences without `/.../` wrappers are treated as native text.
3. **Mixed input complexity**: Highly fragmented input (frequent switching) may reduce naturalness if prosodic boundaries are not respected.
4. **Model Specificity**: Models like `MOSS-SoundEffect` do not accept Pinyin or IPA as they process `ambient_sound` descriptions.

### Best Practices

1. **Start with native text**: Only apply pronunciation control where default synthesis is inaccurate.
2. **Use minimal overrides**: Apply Pinyin/IPA to specific problem words rather than entire sentences to preserve model-predicted prosody.
3. **Validate tone numbers**: Incorrect Pinyin tone numbers (1-5) can produce unnatural pitch contours.
4. **Normalize inputs**: Set `normalize_inputs=True` in `AutoProcessor` to ensure text and instruction inputs are cleaned before processing.

**Sources**: [docs/moss_tts_model_card.md:304-396](), [docs/moss_voice_generator_model_card.md:75-76](), [docs/moss_sound_effect_model_card.md:141-142]()

---

# Page: Voice Cloning

# Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/audio/reference_02_s1.wav](assets/audio/reference_02_s1.wav)
- [assets/audio/reference_02_s2.wav](assets/audio/reference_02_s2.wav)
- [assets/audio/reference_en.m4a](assets/audio/reference_en.m4a)
- [assets/audio/reference_zh.wav](assets/audio/reference_zh.wav)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)

</details>



## Purpose and Scope

This document describes the zero-shot voice cloning capabilities in the MOSS-TTS Family. Voice cloning enables the models to replicate a target speaker's timbre and speaking style from short reference audio (3-10 seconds) without requiring speaker-specific fine-tuning [docs/moss_tts_model_card.md:25-26]().

This page covers:
- Zero-shot cloning workflow for MOSS-TTS single-speaker synthesis.
- Generation mode vs. continuation mode for voice cloning [docs/moss_ttsd_model_card.md:48-51]().
- Reference audio requirements and processing [docs/moss_ttsd_model_card.md:117-129]().
- Multi-speaker voice cloning in MOSS-TTSD [docs/moss_ttsd_model_card.md:18-22]().

For pronunciation control independent of voice identity, see [Pronunciation Control](7.2). For multi-speaker dialogue synthesis, see [Multi-speaker Dialogue](7.4).

---

## Zero-Shot Voice Cloning Overview

Zero-shot voice cloning allows MOSS-TTS models to synthesize speech in a target speaker's voice using only a short audio sample as reference, without any model fine-tuning or training on that speaker's data [docs/moss_tts_model_card.md:25-26](). The model extracts timbre characteristics and partial speaking style from the reference audio and applies them to generate new speech content.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Reference Duration** | 3-10 seconds of clean reference audio [docs/moss_ttsd_model_card.md:28-29]() |
| **Training-Free** | No speaker-specific fine-tuning required [docs/moss_tts_model_card.md:25-26]() |
| **Cross-Lingual** | Can clone voices across different languages (e.g., Chinese, English, Japanese) [docs/moss_ttsd_model_card.md:28-29]() |
| **Timbre Extraction** | Captures voice characteristics including pitch range and vocal texture [docs/moss_tts_model_card.md:25-26]() |
| **Style Transfer** | Partially preserves speaking style and delivery characteristics [docs/moss_tts_model_card.md:25-26]() |

**Supported Models:**
- **MOSS-TTS** (`MossTTSDelay-8B` and `MossTTSLocal-1.7B`): Single-speaker cloning [docs/moss_tts_model_card.md:63-69]().
- **MOSS-TTSD**: Multi-speaker cloning (1-5 speakers) with per-speaker references [docs/moss_ttsd_model_card.md:19-22]().
- **MOSS-TTS-Realtime**: Real-time synthesis with voice cloning support.

Sources: [docs/moss_tts_model_card.md:25-26](), [docs/moss_ttsd_model_card.md:18-29](), [docs/moss_tts_model_card.md:63-69]()

---

## Cloning Modes

MOSS-TTS provides two distinct modes for voice cloning, managed through the `MossTTSDelayProcessor` [moss_tts_delay/processing_moss_tts.py:148-151]().

### Mode Decision Flow

Title: Voice Cloning Mode Decision Flow
```mermaid
graph TB
    subgraph "Generation Mode"
        GM_INPUT["Text + Reference Audio"]
        GM_PROC["MossTTSDelayProcessor.build_user_message<br/>text=..., reference=[...]"]
        GM_GEN["MossTTSDelayModel.generate()"]
        GM_OUTPUT["New Speech in Reference Voice"]
        
        GM_INPUT --> GM_PROC
        GM_PROC --> GM_GEN
        GM_GEN --> GM_OUTPUT
    end
    
    subgraph "Continuation Mode"
        CM_INPUT["Text + Reference Audio + Prefix Audio"]
        CM_USER["UserMessage<br/>text=prefix+new, reference=[...]"]
        CM_ASST["AssistantMessage<br/>audio_codes_list=[prefix]"]
        CM_PROC["processor(conversations, mode='continuation')"]
        CM_GEN["MossTTSDelayModel.generate()"]
        CM_OUTPUT["Seamless Continuation in Same Voice"]
        
        CM_INPUT --> CM_USER
        CM_INPUT --> CM_ASST
        CM_USER --> CM_PROC
        CM_ASST --> CM_PROC
        CM_PROC --> CM_GEN
        CM_GEN --> CM_OUTPUT
    end
    
    CHOICE{"Use Case?"}
    CHOICE -->|"Clone voice for<br/>new content"| GM_INPUT
    CHOICE -->|"Continue existing<br/>audio seamlessly"| CM_INPUT
```
Sources: [moss_tts_delay/processing_moss_tts.py:54-133](), [moss_tts_delay/modeling_moss_tts.py:159-165]()

### Generation Mode
Generation mode synthesizes entirely new speech using a reference audio as a voice template. The `UserMessage` class handles the text and reference paths [moss_tts_delay/processing_moss_tts.py:54-62]().

**When to Use:**
- Synthesizing new content in a target voice.
- Creating speech with no existing audio prefix.

**API Pattern:**
```python
conversation = [
    processor.build_user_message(
        text="Text to synthesize",
        reference=["path/to/reference.wav"]
    )
]
batch = processor(conversation, mode="generation")
```
Sources: [moss_tts_delay/processing_moss_tts.py:64-121](), [docs/moss_tts_model_card.md:89-132]()

### Continuation Mode
Continuation mode extends existing audio by seamlessly continuing from a prefix audio clip. This mode requires both the prefix audio and its transcript to be provided via `AssistantMessage` [moss_tts_delay/processing_moss_tts.py:124-133]().

**When to Use:**
- Extending existing recordings.
- Maintaining perfect voice continuity across segments.

**API Pattern:**
```python
conversation = [
    processor.build_user_message(
        text="Prefix transcript + new text to generate",
        reference=["path/to/reference.wav"]
    ),
    processor.build_assistant_message(
        audio_codes_list=["path/to/prefix_audio.wav"]
    )
]
batch = processor(conversation, mode="continuation")
```
Sources: [moss_tts_delay/processing_moss_tts.py:124-133](), [docs/moss_ttsd_model_card.md:48-51]()

---

## Reference Audio Requirements

### Specifications

| Requirement | Specification | Notes |
|-------------|--------------|-------|
| **Duration** | 3-10 seconds | Optimal range for capturing voice characteristics [docs/moss_ttsd_model_card.md:28-29]() |
| **Sample Rate** | 24 kHz | Internal target for `audio_tokenizer` [docs/moss_ttsd_model_card.md:117-129]() |
| **Channels** | Mono | Stereo is averaged to mono during loading [docs/moss_ttsd_model_card.md:121-124]() |
| **Format** | WAV, M4A, MP3 | Supported by `torchaudio` [docs/moss_ttsd_model_card.md:118-119]() |

### Audio Preprocessing Pipeline

Title: Reference Audio Preprocessing Pipeline
```mermaid
graph LR
    INPUT["Reference Audio File<br/>(URL or local path)"]
    LOAD["torchaudio.load()"]
    STEREO_CHECK{"Stereo?"}
    MONO["Convert to mono<br/>mean(dim=0)"]
    SR_CHECK{"Sample rate<br/>≠ 24kHz?"}
    RESAMPLE["torchaudio.functional.resample()"]
    ENCODE["MossTTSDelayProcessor.encode_audios_from_wav<br/>WAV → RVQ Codes"]
    OUTPUT["Reference Audio Codes"]
    
    INPUT --> LOAD
    LOAD --> STEREO_CHECK
    STEREO_CHECK -->|"Yes"| MONO
    STEREO_CHECK -->|"No"| SR_CHECK
    MONO --> SR_CHECK
    SR_CHECK -->|"Yes"| RESAMPLE
    SR_CHECK -->|"No"| ENCODE
    RESAMPLE --> ENCODE
    ENCODE --> OUTPUT
```
Sources: [docs/moss_ttsd_model_card.md:117-134](), [moss_tts_delay/processing_moss_tts.py:148-155]()

---

## Multi-Speaker Voice Cloning (MOSS-TTSD)

MOSS-TTSD supports complex multi-party interactions with up to 5 speakers [docs/moss_ttsd_model_card.md:19-22]().

### Per-Speaker Reference Mapping

The `reference` field in `UserMessage` accepts a list where each index corresponds to a speaker tag (`[S1]`, `[S2]`, etc.) [moss_tts_delay/processing_moss_tts.py:84-97]().

Title: Multi-Speaker Reference Mapping
```mermaid
graph LR
    TEXT["Dialogue Text:<br/>[S1] Hello [S2] Hi"]
    REF_LIST["UserMessage.reference:<br/>[ref1_path, ref2_path]"]
    PARSE["MossTTSDelayProcessor.build_user_message"]
    MAP["Map [S1] → ref1_codes<br/>Map [S2] → ref2_codes"]
    GEN["MossTTSDelayModel.generate"]
    OUTPUT["Multi-Speaker Audio"]
    
    TEXT --> PARSE
    REF_LIST --> PARSE
    PARSE --> MAP
    MAP --> GEN
    GEN --> OUTPUT
```
Sources: [moss_tts_delay/processing_moss_tts.py:84-113](), [docs/moss_ttsd_model_card.md:130-148]()

### Speaker Tags and Indices
- `[S1]`: Maps to `reference[0]`
- `[S2]`: Maps to `reference[1]`
- Up to `[S5]` is supported in MOSS-TTSD [docs/moss_ttsd_model_card.md:19-22]().

---

## Model-Specific Recommendations

### Generation Hyperparameters

| Parameter | `MossTTSDelay-8B` | `MossTTSLocal-1.7B` | `MOSS-TTSD` |
|-----------|-------------------|--------------------|-------------|
| `audio_temperature` | 1.7 | 1.0 | 1.1 |
| `audio_top_p` | 0.8 | 0.95 | 0.9 |
| `audio_top_k` | 25 | 50 | 50 |
| `audio_repetition_penalty` | 1.0 | 1.1 | 1.1 |

Sources: [docs/moss_tts_model_card.md:72-75](), [docs/moss_ttsd_model_card.md:44-46]()

### Voice Consistency
For ultra-long generation (up to 1 hour), `MossTTSDelay-8B` is recommended due to its superior long-context stability [docs/moss_tts_model_card.md:67-68](). It uses a multi-head parallel prediction with a delay-pattern scheduling mechanism to maintain identity over extended durations [docs/moss_tts_model_card.md:42-45]().

Sources: [docs/moss_tts_model_card.md:42-45](), [docs/moss_tts_model_card.md:67-68]()

---

# Page: Multi-speaker Dialogue

# Multi-speaker Dialogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/moss_sound_effect_app.py](clis/moss_sound_effect_app.py)
- [clis/moss_ttsd_app.py](clis/moss_ttsd_app.py)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)

</details>



This page explains MOSS-TTSD's multi-speaker dialogue generation capabilities, including speaker tagging format, text normalization, reference audio requirements, and the conversation building workflow. For general information about the MOSS-TTSD model architecture and use cases, see [MOSS-TTSD](#4.2). For voice cloning concepts applicable to single-speaker TTS, see [Voice Cloning](#7.3).

---

## Overview

Multi-speaker dialogue generation in the MOSS-TTS family is handled by the **MOSS-TTSD** model, which supports 1-5 simultaneous speakers in a single conversation with consistent voice attribution across extended durations (up to 60 minutes) [docs/moss_ttsd_model_card.md:3-21](). The system uses explicit speaker tags (`[S1]`, `[S2]`, etc.) embedded in the text to control speaker turns and can operate in two distinct modes:

- **Generation Mode**: Synthesizes dialogue without reference audio, using model-learned speaker characteristics [clis/moss_ttsd_app.py:264-265]().
- **Continuation Mode**: Clones specific voices from reference audio and continues dialogue in those identities [clis/moss_ttsd_app.py:267-280]().

**Sources**: [docs/moss_ttsd_model_card.md:1-28](), [clis/moss_ttsd_app.py:22-27]()

---

## Speaker Tagging Format

### Tag Structure

Speaker identity is controlled through inline tags in the dialogue text following the pattern `[S<N>]` where `N` is an integer from 1 to 5 [clis/moss_ttsd_app.py:26-27]().

```
[S1] Listen, let's talk business. China. I'm hearing things.
[S2] Well, the pace of innovation there is extraordinary, honestly.
[S1] Extraordinary? I don't like that. I want us to be extraordinary.
```

Tags must appear at the start of each speaker's turn. The parser splits text on speaker tag boundaries and processes each segment independently [clis/moss_ttsd_app.py:183-191]().

**Sources**: [clis/moss_ttsd_app.py:37-50](), [clis/moss_ttsd_app.py:183-191]()

### Tag Normalization

The system automatically normalizes numeric tags in square brackets to the speaker tag format. For example, `[1]` is normalized to `[S1]` [clis/moss_ttsd_app.py:180]().

**Diagram: Tag Normalization Logic**
```mermaid
graph LR
    INPUT["Input Text<br/>'[1] Hello [2] Hi'"] --> NORMALIZE["normalize_text()<br/>clis/moss_ttsd_app.py:179"]
    NORMALIZE --> REGEX["re.sub(r'\[(\d+)\]', r'[S\1]', text)<br/>Line 180"]
    REGEX --> OUTPUT["Normalized Text<br/>'[S1] Hello [S2] Hi'"]
```

**Sources**: [clis/moss_ttsd_app.py:179-180]()

### Tag Validation

Before generation, the system validates that speaker tags are consistent with the requested speaker count [clis/moss_ttsd_app.py:219-233]().

**Diagram: Speaker Tag Validation**
```mermaid
graph TB
    START["dialogue_text + speaker_count"] --> EXTRACT["Extract tags:<br/>re.findall(r'\[S(\d+)\]', text)"]
    EXTRACT --> CHECK1{"Tags found?"}
    CHECK1 -->|No| ERROR1["ValueError:<br/>'Dialogue must include<br/>speaker tags'"]
    CHECK1 -->|Yes| CHECK2{"max(tag_nums) ><br/>speaker_count?"}
    CHECK2 -->|Yes| ERROR2["ValueError:<br/>'Dialogue contains [SN],<br/>but speaker count is M'"]
    CHECK2 -->|No| VALID["Valid dialogue text"]
```

**Sources**: [clis/moss_ttsd_app.py:219-233]()

---

## Text Normalization

The `normalize_text()` function performs comprehensive text cleaning and punctuation normalization to improve synthesis quality [clis/moss_ttsd_app.py:179-216]().

### Normalization Pipeline

**Diagram: Text Normalization Pipeline**
```mermaid
graph TB
    INPUT["Raw Dialogue Text"] --> SPLIT["Split on speaker tags:<br/>re.split(r'(?=\[S\d+\])', text)"]
    SPLIT --> PROCESS["For each segment:"]
    
    PROCESS --> STEP1["1. Remove decorative chars:<br/>【】《》（）『』「」"]
    STEP1 --> STEP2["2. Collapse laughter:<br/>哈哈哈→[笑]<br/>ha ha ha→[laugh]"]
    STEP2 --> STEP3["3. Replace dashes/ellipsis:<br/>——→，<br/>……→，<br/>...→，"]
    STEP3 --> STEP4["4. Normalize internal punct:<br/>；→，<br/>：→，<br/>、→，"]
    STEP4 --> STEP5["5. Deduplicate punctuation:<br/>，，→，"]
    STEP5 --> STEP6["6. Fix sentence endings:<br/>Final '，' → '。'"]
    
    STEP6 --> MERGE["Merge consecutive<br/>same-speaker segments"]
    MERGE --> OUTPUT["Cleaned Dialogue Text"]
```

**Sources**: [clis/moss_ttsd_app.py:179-216]()

### Character Removal and Mapping

The normalization removes decorative brackets and standardizes punctuation to commas [clis/moss_ttsd_app.py:181-205]().

| Category | Characters / Mapping |
|----------|-------------------|
| Removed Brackets | `【】《》（）『』「」` |
| Quotes Removed | `" - _ “ ” ～ ~ ‘ ’` |
| Punctuation to `，` | `；` `:` `、` `——` `……` `...` |
| Laughter Mapping | `哈哈哈` → `[笑]`, `ha ha` → `[laugh]` |

**Sources**: [clis/moss_ttsd_app.py:181-205]()

---

## Operation Modes

MOSS-TTSD operates in two distinct modes determined by the presence of reference audio [clis/moss_ttsd_app.py:258-280]().

**Diagram: Mode Selection Logic**
```mermaid
graph TB
    START["User Input"] --> CHECK{"Reference audio<br/>provided for any<br/>speaker?"}
    
    CHECK -->|No| GEN_MODE["Generation Mode"]
    CHECK -->|Yes| CONT_MODE["Continuation Mode"]
    
    GEN_MODE --> GEN_CONV["build_conversation()<br/>mode='generation'"]
    GEN_CONV --> GEN_MSG["UserMessage:<br/>- text only"]
    
    CONT_MODE --> CONT_CONV["build_conversation()<br/>mode='continuation'"]
    CONT_CONV --> CONT_MSG["UserMessage + AssistantMessage:<br/>- text with speaker tags<br/>- reference audio codes<br/>- prompt audio"]
```

**Sources**: [clis/moss_ttsd_app.py:258-280]()

---

## Reference Audio Requirements

### Per-Speaker Audio Specification

Each speaker requiring voice cloning must provide both reference audio and prompt text [clis/moss_ttsd_app.py:313-329]().

**Diagram: Speaker Config Validation**
```mermaid
graph LR
    SPEAKER1["Speaker 1"] --> REF1["reference_audio_1.wav"]
    SPEAKER1 --> PROMPT1["prompt_text_1"]
    
    REF1 --> VALIDATE["Validation:<br/>has_reference == has_prompt_text"]
    PROMPT1 --> VALIDATE
    
    VALIDATE --> ERROR{"Mismatch?"}
    ERROR -->|Yes| FAIL["ValueError: Must provide<br/>both audio and text together"]
    ERROR -->|No| SUCCESS["Valid speaker config"]
```

**Sources**: [clis/moss_ttsd_app.py:313-329]()

### Audio Processing Pipeline

Reference audio is converted to mono and resampled to the target rate [clis/moss_ttsd_app.py:150-176]().

**Diagram: Reference Audio Processing**
```mermaid
graph TB
    INPUT["Reference Audio Files"] --> LOAD["_load_audio()"]
    
    LOAD --> STEREO{"Stereo?"}
    STEREO -->|Yes| MONO["Convert to mono:<br/>wav.mean(dim=0, keepdim=True)"]
    STEREO -->|No| CHECK_SR
    MONO --> CHECK_SR
    
    CHECK_SR["Resample to target SR<br/>(24kHz)"] --> ENCODE["encode_audios_from_wav()"]
    ENCODE --> CODES["Per-speaker audio codes"]
```

**Sources**: [clis/moss_ttsd_app.py:150-176](), [clis/moss_ttsd_app.py:344-367]()

---

## Building Multi-speaker Conversations

### Reference Audio Code Structure

For continuation mode, reference audio codes are organized as a list indexed by speaker ID [clis/moss_ttsd_app.py:244-255]().

```python
# clis/moss_ttsd_app.py:244-255
# Structure: List[Optional[torch.Tensor]]
# Index 0 = Speaker 1, Index 1 = Speaker 2, etc.
reference_audio_codes = [
    speaker1_codes,  # torch.Tensor
    speaker2_codes,  # torch.Tensor
    None,            # Speaker 3 not cloned
]
```

**Sources**: [clis/moss_ttsd_app.py:244-255]()

### Prompt Audio Construction

When multiple speakers are cloned, their reference audio is concatenated to form a single prompt audio sequence for the `AssistantMessage` [docs/moss_ttsd_model_card.md:133-134]().

**Diagram: Prompt Audio Concatenation**
```mermaid
graph LR
    S1_WAV["speaker1_wav"] --> CONCAT["torch.cat([wav1, wav2, ...], dim=-1)"]
    S2_WAV["speaker2_wav"] --> CONCAT
    
    CONCAT --> ENCODE["processor.encode_audios_from_wav(<br/>  [concat_prompt_wav])"]
    ENCODE --> PROMPT["prompt_audio"]
```

**Sources**: [docs/moss_ttsd_model_card.md:133-134](), [clis/moss_ttsd_app.py:366-367]()

---

## Speaker Attribution Evaluation

MOSS-TTSD achieves high speaker attribution accuracy (ACC) and similarity (SIM) across long-form dialogues [docs/moss_ttsd_model_card.md:223-242]().

### Benchmark Results

| Language | SIM | ACC | WER |
|----------|-----|-----|-----|
| Chinese (ZH) | 0.7949 | **95.87%** | 4.85% |
| English (EN) | 0.7326 | **96.26%** | 9.88% |

The ACC metric indicates that the model correctly maintains speaker identity in over 95% of generated segments [docs/moss_ttsd_model_card.md:223-242]().

**Sources**: [docs/moss_ttsd_model_card.md:223-242]()

---

# Page: Streaming and Real-time Synthesis

# Streaming and Real-time Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_tts_realtime_model_card.md](docs/moss_tts_realtime_model_card.md)
- [moss_tts_realtime/README.md](moss_tts_realtime/README.md)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/example_llm_stream_to_tts.py](moss_tts_realtime/example_llm_stream_to_tts.py)
- [moss_tts_realtime/example_multiturn_stream_to_tts.py](moss_tts_realtime/example_multiturn_stream_to_tts.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



## Purpose and Scope

This document explains the streaming synthesis capabilities of the MOSS-TTS system, focusing on incremental audio generation, latency optimization, and multi-turn context management. Streaming synthesis enables real-time speech generation where audio output begins before the complete input text is available, making it suitable for voice agent applications where text arrives incrementally from a streaming language model.

**Related pages:**
- For the MOSS-TTS-Realtime model architecture and capabilities, see [MOSS-TTS-Realtime](4.4)
- For the programmatic streaming API (`MossTTSRealtimeStreamingSession`), see [Streaming Interface](6.3)
- For multi-speaker dialogue generation (non-streaming), see [Multi-speaker Dialogue](7.4)

---

## Overview

Streaming synthesis differs fundamentally from batch synthesis. In batch mode, the complete text input is available before audio generation begins. In streaming mode, text arrives incrementally (character-by-character or token-by-token), and the TTS system generates audio as soon as sufficient context is available. This enables:

- **Low time-to-first-byte (TTFB)**: Audio playback begins while text is still being generated. MOSS-TTS-Realtime achieves a TTFB of approximately 180ms after warmup [docs/moss_tts_realtime_model_card.md:36-41]().
- **Continuous output**: Audio streams without waiting for complete text.
- **Interactive responsiveness**: Suitable for conversational AI where latency matters.
- **Multi-turn coherence**: Context carries across dialogue turns via KV cache reuse.

MOSS-TTS-Realtime is specifically designed for streaming synthesis, using a hierarchical input architecture that separates text tokens (processed by the backbone) from audio tokens (generated by the local transformer) [moss_tts_realtime/README.md:5-9]().

**Sources:** [docs/moss_tts_realtime_model_card.md:1-41](), [moss_tts_realtime/README.md:1-28]()

---

## Streaming Architecture

### Hierarchical Input Design

MOSS-TTS-Realtime uses a two-level architecture that naturally supports streaming:

Title: MOSS-TTS-Realtime Streaming Architecture
```mermaid
graph TB
    subgraph "Input Processing"
        TEXT_STREAM["Incremental Text Stream<br/>(from LLM)"]
        TEXT_TOKENS["Text Tokens<br/>(tokenized incrementally)"]
    end
    
    subgraph "Backbone Processing"
        BACKBONE["Qwen3-1.7B Backbone<br/>(processes text tokens)"]
        HIDDEN["Hidden States<br/>(linguistic + context)"]
        KV_CACHE["KV Cache<br/>(multi-turn history)"]
    end
    
    subgraph "Local Transformer"
        LOCAL["4-Layer Local Transformer"]
        RVQ_GEN["16-Layer RVQ Generation<br/>(autoregressive)"]
    end
    
    subgraph "Audio Decoding"
        AUDIO_TOKENS["Audio Tokens<br/>(12.5Hz frame rate)"]
        DECODER["AudioStreamDecoder"]
        WAV_CHUNKS["Streaming WAV Chunks<br/>(24kHz audio)"]
    end
    
    TEXT_STREAM --> TEXT_TOKENS
    TEXT_TOKENS --> BACKBONE
    BACKBONE --> HIDDEN
    BACKBONE --> KV_CACHE
    HIDDEN --> LOCAL
    LOCAL --> RVQ_GEN
    RVQ_GEN --> AUDIO_TOKENS
    AUDIO_TOKENS --> DECODER
    DECODER --> WAV_CHUNKS
    
    KV_CACHE -.->|"reused across turns"| BACKBONE
```

**Key architectural features:**

1. **Text-level streaming**: The backbone processes text tokens incrementally as they arrive.
2. **Audio-level generation**: The local transformer generates audio tokens frame-by-frame at 12.5Hz [moss_tts_realtime/README.md:20-22]().
3. **Decoupled processing**: Text and audio processing happen at different rates, enabling flexible buffering.
4. **State preservation**: KV cache captures both textual and acoustic history for multi-turn coherence [docs/moss_tts_realtime_model_card.md:10-14]().

**Sources:** [moss_tts_realtime/README.md:5-23](), [docs/moss_tts_realtime_model_card.md:23-26]()

---

## Incremental Generation Pipeline

### Push-Drain Pattern

The streaming API follows a push-drain pattern implemented by `MossTTSRealtimeStreamingSession` [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:19-25]():

Title: Push-Drain Generation Flow
```mermaid
graph LR
    subgraph "Text Input Phase"
        PUSH["push_text(delta)<br/>or push_text_tokens(tokens)"]
        ACCUMULATE["Text Accumulator<br/>(builds context)"]
        END["end_text()<br/>(signals completion)"]
    end
    
    subgraph "Generation Phase"
        PREFILL_CHECK["Prefill Check<br/>(enough tokens?)"]
        GENERATE["Incremental Generation<br/>(autoregressive)"]
        DRAIN["drain(max_steps)<br/>(extract pending audio)"]
    end
    
    subgraph "Audio Output"
        AUDIO_FRAMES["Audio Frame Batches<br/>(list[torch.Tensor])"]
        DECODE["AudioStreamDecoder<br/>.push_tokens()"]
        WAV["Playable WAV Chunks<br/>(numpy arrays)"]
    end
    
    PUSH --> ACCUMULATE
    ACCUMULATE --> PREFILL_CHECK
    PREFILL_CHECK -->|"sufficient context"| GENERATE
    GENERATE --> AUDIO_FRAMES
    END --> DRAIN
    DRAIN --> AUDIO_FRAMES
    AUDIO_FRAMES --> DECODE
    DECODE --> WAV
```

### Core Methods

The streaming session exposes three core methods in `MossTTSRealtimeStreamingSession`:

| Method | Purpose | Returns | Timing |
|--------|---------|---------|--------|
| `push_text(delta: str)` | Feed incremental text | `list[torch.Tensor]` | Returns audio frames if prefill threshold met [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:164-168]() |
| `end_text()` | Signal text completion | `list[torch.Tensor]` | Returns remaining buffered audio [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:169-172]() |
| `drain(max_steps: int)` | Extract pending generation | `list[torch.Tensor]` | Called repeatedly until empty [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:175-180]() |

**Example usage pattern:**

```python
# From example_llm_stream_to_tts.py:161-182
with codec.streaming(batch_size=1):
    for delta in text_deltas:
        print(delta, end="", flush=True)
        audio_frames = session.push_text(delta)
        yield from decode_audio_frames(
            audio_frames, decoder, codebook_size, audio_eos_token
        )

    audio_frames = session.end_text()
    yield from decode_audio_frames(
        audio_frames, decoder, codebook_size, audio_eos_token
    )

    while True:
        audio_frames = session.drain(max_steps=1)
        if not audio_frames:
            break
        yield from decode_audio_frames(
            audio_frames, decoder, codebook_size, audio_eos_token
        )
```

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:161-182](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:153-184]()

---

## Prefill and Latency Optimization

### Prefill Requirements

Streaming synthesis requires a minimum amount of text (prefill) before audio generation can begin. This ensures the model has sufficient linguistic context to generate coherent speech prosody.

Title: Prefill Logic and Thresholds
```mermaid
graph TB
    subgraph "Text Accumulation"
        DELTA1["Text Delta 1"]
        DELTA2["Text Delta 2"]
        DELTA3["Text Delta N"]
        BUFFER["Text Buffer<br/>(accumulates tokens)"]
    end
    
    subgraph "Prefill Check"
        COUNT["Token Count Check"]
        THRESHOLD["prefill_text_len<br/>(default: processor.delay_tokens_len)"]
        DECISION{"len >= threshold?"}
    end
    
    subgraph "Generation Trigger"
        PREFILL["Prefill Phase<br/>(process accumulated context)"]
        GENERATE["Begin Generation<br/>(output first audio frame)"]
        INCREMENTAL["Incremental Mode<br/>(continuous generation)"]
    end
    
    DELTA1 --> BUFFER
    DELTA2 --> BUFFER
    DELTA3 --> BUFFER
    BUFFER --> COUNT
    COUNT --> DECISION
    THRESHOLD --> DECISION
    DECISION -->|"Yes"| PREFILL
    DECISION -->|"No"| BUFFER
    PREFILL --> GENERATE
    GENERATE --> INCREMENTAL
```

**Key parameters:**

- `prefill_text_len`: Minimum tokens before generation starts (set during `MossTTSRealtimeStreamingSession` initialization).
- Default value: `processor.delay_tokens_len` (architecture-specific, typically 8-12 tokens).
- Trade-off: Lower values = faster TTFB but less context; higher values = better quality but higher latency.

### Latency Optimization Strategies

The system employs several strategies to minimize latency:

| Strategy | Implementation | Impact |
|----------|----------------|--------|
| **Minimal prefill** | Set `prefill_text_len` to smallest viable value | Reduces TTFB significantly [moss_tts_realtime/example_llm_stream_to_tts.py:199-205]() |
| **Chunked decoding** | `AudioStreamDecoder` with `chunk_frames=3` | Enables incremental playback without waiting for complete utterance [moss_tts_realtime/example_llm_stream_to_tts.py:201]() |
| **KV cache reuse** | Cache preserved across turns | Eliminates re-processing of dialogue history [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:108-113]() |
| **Flash Attention** | `attn_implementation="flash_attention_2"` | Faster attention computation on supported hardware [moss_tts_realtime/app.py:94-110]() |
| **Torch Compile** | `torch.compile(model)` | Optimized kernel execution [moss_tts_realtime/app.py:27, 105]() |

**Sources:** [moss_tts_realtime/app.py:27, 94-110](), [moss_tts_realtime/example_llm_stream_to_tts.py:199-205](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:108-113]()

---

## Multi-turn Context Management

### KV Cache Reuse Across Turns

MOSS-TTS-Realtime maintains conversational coherence through KV cache persistence. The `MossTTSRealtimeInference` class manages `past_key_values` to preserve both textual and acoustic history across dialogue turns [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:63-68]().

Title: Multi-turn Session Lifecycle
```mermaid
graph TB
    subgraph "Turn 0 (First Turn)"
        INIT0["Initialize Session<br/>inferencer.reset_generation_state(keep_cache=False)"]
        PROMPT0["Set Voice Prompt<br/>session.set_voice_prompt_tokens(prompt)"]
        RESET0["Reset Turn<br/>reset_turn(reset_cache=True, include_system_prompt=True)"]
        GEN0["Generate Turn 0<br/>push_text → drain"]
    end
    
    subgraph "Turn 1+ (Subsequent Turns)"
        RESET1["Reset Turn<br/>reset_turn(reset_cache=False, include_system_prompt=False)"]
        CONTEXT1["Append User Context<br/>(text + audio tokens)"]
        GEN1["Generate Turn 1<br/>(reuses KV cache from Turn 0)"]
    end
    
    subgraph "KV Cache"
        CACHE["KV Cache Storage<br/>(preserved across turns)"]
        HISTORY["Dialogue History<br/>(text tokens + audio tokens)"]
    end
    
    INIT0 --> PROMPT0
    PROMPT0 --> RESET0
    RESET0 --> GEN0
    GEN0 --> CACHE
    CACHE --> HISTORY
    
    HISTORY --> RESET1
    RESET1 --> CONTEXT1
    CONTEXT1 --> GEN1
    GEN1 --> CACHE
```

### Context-aware Generation

Multi-turn context enables:

1. **Voice consistency**: Speaker identity maintained across turns via acoustic history [docs/moss_tts_realtime_model_card.md:14-15]().
2. **Discourse coherence**: Prosody adapts to conversation flow.
3. **Reduced computation**: Avoid re-processing entire dialogue history each turn.
4. **Long-context support**: Up to 32K tokens (~40 minutes of dialogue) [docs/moss_tts_realtime_model_card.md:16-17]().

**Sources:** [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:63-118](), [docs/moss_tts_realtime_model_card.md:10-17]()

---

## AudioStreamDecoder

### Purpose and Architecture

`AudioStreamDecoder` bridges discrete audio tokens (RVQ codes) to continuous waveforms in a streaming fashion. It handles token buffering and chunked decoding to ensure smooth audio output [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:17-25]().

Title: AudioStreamDecoder Data Flow
```mermaid
graph TB
    subgraph "Token Input"
        TOKENS["Audio Tokens<br/>[T, C] tensor<br/>T=time, C=16 RVQ layers"]
        PUSH["decoder.push_tokens(tokens)"]
    end
    
    subgraph "Buffering and Chunking"
        BUFFER["Internal Token Buffer"]
        CHUNK_CHECK{"len >= chunk_frames?"}
        EXTRACT["Extract chunk_frames tokens"]
    end
    
    subgraph "Codec Decoding"
        CODEC["Cat Tokenizer Decode<br/>codec.decode(chunk)"]
        WAVEFORM["WAV chunk<br/>[1, samples] tensor"]
    end
    
    subgraph "Output"
        YIELD["Yield via audio_chunks()"]
        PLAYBACK["Playable Audio<br/>(float32 numpy)"]
    end
    
    TOKENS --> PUSH
    PUSH --> BUFFER
    BUFFER --> CHUNK_CHECK
    CHUNK_CHECK -->|"Yes"| EXTRACT
    CHUNK_CHECK -->|"No"| BUFFER
    EXTRACT --> CODEC
    CODEC --> WAVEFORM
    WAVEFORM --> YIELD
    YIELD --> PLAYBACK
```

### Usage Pattern

The decoder is used in conjunction with the streaming session to process frames returned by `push_text` or `drain`:

```python
# From example_llm_stream_to_tts.py:66-86
def decode_audio_frames(
    audio_frames: list[torch.Tensor],
    decoder: AudioStreamDecoder,
    codebook_size: int,
    audio_eos_token: int,
) -> Iterator[np.ndarray]:
    for frame in audio_frames:
        tokens = frame
        if tokens.dim() == 3:
            tokens = tokens[0]
        tokens, _ = _sanitize_tokens(tokens, codebook_size, audio_eos_token)
        if tokens.numel() == 0:
            continue
        decoder.push_tokens(tokens.detach())
        for wav in decoder.audio_chunks():
            if wav.numel() == 0:
                continue
            yield wav.detach().cpu().numpy().reshape(-1)
```

**Important methods:**

- `push_tokens(tokens)`: Add tokens to buffer.
- `audio_chunks()`: Iterator yielding decoded audio as available.
- `flush()`: Decode and return any remaining buffered tokens [moss_tts_realtime/example_llm_stream_to_tts.py:88-93]().

**Sources:** [moss_tts_realtime/example_llm_stream_to_tts.py:66-93](), [moss_tts_realtime/app.py:200-236]()

---

## Performance Characteristics

### Latency and RTF

MOSS-TTS-Realtime is optimized for low-latency interactive applications:

| Metric | Result (Single L20 GPU) | Condition |
|--------|-------------------------|-----------|
| **TTFB** | 180 ms | After warmup, SDPA + torch.compile [docs/moss_tts_realtime_model_card.md:41]() |
| **RTF** | 0.51 | Real-time factor [docs/moss_tts_realtime_model_card.md:41]() |

When integrated with an LLM (e.g., Qwen3.5-9B), the total latency from user input to first audio byte is approximately **377ms** (197ms LLM first-sentence generation + 180ms TTS TTFB) [docs/moss_tts_realtime_model_card.md:43-45]().

**Sources:** [docs/moss_tts_realtime_model_card.md:36-45]()

---

# Page: Duration Control

# Duration Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page documents the duration control mechanism in MOSS-TTS models, which allows users to specify expected audio length at the token level. This feature is a key capability of the **MOSS-TTS** flagship model and **MOSS-SoundEffect**, enabling precise pacing and rhythm for production workflows.

## Overview

Duration control enables precise specification of generated audio length by providing an expected token count to the model. The system uses a fixed conversion rate where **1 second of audio ≈ 12.5 tokens** at 24kHz sampling rate and 12.5Hz token frame rate [docs/moss_tts_model_card.md:3]().

Duration control is implemented through the `tokens` parameter in the `UserMessage` class [moss_tts_delay/processing_moss_tts.py:58](), which instructs the model to generate approximately the specified number of audio tokens. This mechanism operates independently of the `max_new_tokens` generation parameter—`tokens` sets the target duration, while `max_new_tokens` sets the hard generation budget [docs/moss_tts_model_card.md:126]().

Sources: [docs/moss_tts_model_card.md:3](), [moss_tts_delay/processing_moss_tts.py:58](), [docs/moss_tts_model_card.md:126]()

## Duration-to-Token Conversion

The token frame rate is determined by the **MOSS-Audio-Tokenizer (Cat)**, which compresses 24kHz audio to 12.5Hz discrete tokens through 32-layer RVQ [README.md:32](). This yields the standard conversion factor used across the family.

### Conversion Logic
| Audio Duration | Token Count (approx.) | Formula |
| :--- | :--- | :--- |
| 1 Second | 12.5 Tokens | $T = D \times 12.5$ |
| 5 Seconds | 62.5 Tokens | $T = 5 \times 12.5$ |
| 10 Seconds | 125 Tokens | $T = 10 \times 12.5$ |
| 60 Seconds | 750 Tokens | $T = 60 \times 12.5$ |

### Natural Language to Code Entity Space: Tokenization
This diagram bridges the conceptual "Duration" to the specific code entities that handle the conversion and processing.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DUR["Desired Duration (seconds)"]
        TEXT["Input Text"]
    end

    subgraph "Code Entity Space (Processor)"
        MSG["UserMessage(tokens=int)"]
        PROC["MossTTSDelayProcessor"]
        TOK["AutoTokenizer"]
        CAT["MOSS-Audio-Tokenizer (Cat)"]
    end

    subgraph "Logic Flow"
        CALC["tokens = duration * 12.5"]
    end

    DUR --> CALC
    CALC --> MSG
    TEXT --> MSG
    MSG --> PROC
    PROC --> TOK
    PROC --> CAT
```

Sources: [README.md:32](), [docs/moss_sound_effect_model_card.md:142](), [moss_tts_delay/processing_moss_tts.py:104-110]()

## Model Support Matrix

Duration control is primarily supported by models using the `MossTTSDelay` architecture that accept a `tokens` field in their message template.

| Model | Support | Implementation Detail |
| :--- | :--- | :--- |
| **MOSS-TTS** | ✅ Yes | Supported in `UserMessage` for direct generation and voice cloning [docs/moss_tts_model_card.md:27](). |
| **MOSS-SoundEffect** | ✅ Yes | Supported via `ambient_sound` input; uses `tokens` for length control [docs/moss_sound_effect_model_card.md:142](). |
| **MOSS-TTSD** | ❌ No | Duration is determined by multi-speaker dialogue flow and turn-taking [docs/moss_ttsd_model_card.md:19](). |
| **MOSS-VoiceGenerator** | ❌ No | Duration is driven by text content and style instructions [docs/moss_voice_generator_app.py:137-140](). |
| **MOSS-TTS-Realtime** | ❌ No | Streaming mode uses incremental generation without a fixed total duration target [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29](). |

Sources: [docs/moss_tts_model_card.md:27](), [docs/moss_sound_effect_model_card.md:142](), [docs/moss_ttsd_model_card.md:19](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29]()

## Practical Examples

### Controlling Speech Rate in MOSS-TTS
By adjusting the `tokens` parameter relative to the text length, users can force the model to speak faster or slower.

```python
# Standard MOSS-TTS usage with duration control
from transformers import AutoProcessor, AutoModel

processor = AutoProcessor.from_pretrained("OpenMOSS-Team/MOSS-TTS", trust_remote_code=True)
model = AutoModel.from_pretrained("OpenMOSS-Team/MOSS-TTS", trust_remote_code=True)

# 10 seconds of audio target (125 tokens)
message = processor.build_user_message(
    text="This is a demonstration of precise duration control.",
    tokens=125 
)

# The processor encodes this into the prompt template
# Sources: [moss_tts_delay/processing_moss_tts.py:65-82]
```

### Duration Control in MOSS-SoundEffect
For sound effects, the `tokens` parameter is essential for defining the length of ambient loops or specific actions.

```python
# MOSS-SoundEffect example
# Sources: [docs/moss_sound_effect_model_card.md:98-101]
message = processor.build_user_message(
    ambient_sound="Clear footsteps echoing on concrete at a steady rhythm.",
    tokens=250 # ~20 seconds of footsteps
)
```

Sources: [moss_tts_delay/processing_moss_tts.py:65-82](), [docs/moss_sound_effect_model_card.md:98-101]()

## Implementation and Data Flow

The duration control value travels from the user input through the `UserMessage` object, into the `MossTTSDelayProcessor`, and finally influences the `MossTTSDelayModel.generate()` loop.

### Code Entity Space: Generation Pipeline
This diagram tracks the `tokens` parameter from initialization to model output.

```mermaid
graph LR
    subgraph "Input Definition"
        UM["UserMessage class"]
        T_PARAM["tokens field"]
    end

    subgraph "Processing"
        PROC["MossTTSDelayProcessor.build_user_message"]
        TEMP["Prompt Template<br/>- Tokens: {tokens}"]
    end

    subgraph "Inference"
        MODEL["MossTTSDelayModel"]
        GEN["generate() method"]
        STOP["Stop Condition:<br/>EOS or max_new_tokens"]
    end

    T_PARAM --> UM
    UM --> PROC
    PROC --> TEMP
    TEMP --> MODEL
    MODEL --> GEN
    GEN --> STOP
```

### Prompt Template Integration
The `tokens` value is injected into a specific tag in the `UserMessage` template:
`- Tokens: {tokens}` [moss_tts_delay/processing_moss_tts.py:70-71]().
The model is trained to attend to this numerical value to determine the appropriate density of audio tokens relative to the input text.

Sources: [moss_tts_delay/processing_moss_tts.py:58](), [moss_tts_delay/processing_moss_tts.py:70-71](), [moss_tts_delay/modeling_moss_tts.py:159]()

## Interaction with max_new_tokens

It is important to distinguish between the `tokens` parameter (the duration goal) and `max_new_tokens` (the generation limit).

1.  **`tokens` (UserMessage)**: A soft constraint provided in the prompt that guides the model's internal pacing [moss_tts_delay/processing_moss_tts.py:58]().
2.  **`max_new_tokens` (generate)**: A hard constraint in the `generate()` function that terminates the autoregressive loop regardless of whether the model has finished the sentence or reached its duration goal [moss_tts_delay/modeling_moss_tts.py:126]().

**Recommendation**: When using duration control, ensure `max_new_tokens` is set to a value slightly higher than the `tokens` parameter (e.g., `max_new_tokens = tokens + 100`) to allow for natural audio endings.

Sources: [moss_tts_delay/processing_moss_tts.py:58](), [moss_tts_delay/modeling_moss_tts.py:126]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page provides comprehensive reference documentation for the MOSS-TTS Family, including generation hyperparameters, model specifications, evaluation metrics, message format structures, and configuration classes. This reference is intended for developers and researchers who need precise technical details about APIs, parameters, and system specifications.

For implementation details about how these components work together, see [Implementation Guide](#5). For practical usage patterns, see individual model documentation ([MOSS-TTS](#4.1), [MOSS-TTSD](#4.2), [MOSS-VoiceGenerator](#4.3), [MOSS-TTS-Realtime](#4.4), [MOSS-SoundEffect](#4.5)).

---

## 8.1 Generation Hyperparameters

The MOSS-TTS Family uses a set of generation hyperparameters to control the sampling behavior during autoregressive audio token generation. These parameters are passed to the `model.generate()` method and affect the quality, diversity, and stability of the synthesized audio.

### Core Generation Parameters

| Parameter | Type | Required | Description | Impact |
|---|---|---|---|---|
| `max_new_tokens` | `int` | Yes | Maximum number of audio tokens to generate. Controls duration. | **1 second ≈ 12.5 tokens**. For 30s audio, use ~375 tokens; for 1 minute, use ~750 tokens. |
| `audio_temperature` | `float` | No | Controls randomness in sampling distribution. | Higher values (>1.5) increase prosodic variation and expressiveness. Lower values (<1.0) produce more stable, conservative output. |
| `audio_top_p` | `float` | No | Nucleus sampling threshold. Considers tokens with cumulative probability ≥ p. | Lower values (0.7-0.8) are more conservative; higher values (0.9-0.95) allow more diversity. |
| `audio_top_k` | `int` | No | Limits sampling to top-k most probable tokens. | Lower values (10-25) tighten the sampling space; higher values (50-100) allow broader exploration. |
| `audio_repetition_penalty` | `float` | No | Penalizes previously generated tokens to reduce repetition. | Values >1.0 discourage repetition. Typical range: 1.0-1.2. |

**Sources:** [docs/moss_voice_generator_model_card.md:143-151](), [docs/moss_tts_model_card.md:70-76]()

### Model-Specific Recommended Settings

Optimal hyperparameter settings vary across the family based on architecture and training objectives.

| Model | audio_temperature | audio_top_p | audio_top_k | audio_repetition_penalty |
|---|---:|---:|---:|---:|
| **MOSS-TTS (Delay, 8B)** | 1.7 | 0.8 | 25 | 1.0 |
| **MOSS-TTS (Local, 1.7B)** | 1.0 | 0.95 | 50 | 1.1 |
| **MOSS-TTSD-v1.0** | 1.1 | 0.9 | 50 | 1.1 |
| **MOSS-VoiceGenerator** | 1.5 | 0.6 | 50 | 1.1 |
| **MOSS-SoundEffect** | 1.5 | 0.6 | 50 | 1.2 |

**Sources:** [docs/moss_tts_model_card.md:70-76](), [docs/moss_ttsd_model_card.md:44-46](), [docs/moss_sound_effect_model_card.md:40-42](), [docs/moss_voice_generator_model_card.md:25-27]()

### Duration Control

The `tokens` parameter in `UserMessage` provides target duration hints. 
- **1 second ≈ 12.5 audio tokens** (at 12.5 Hz frame rate from Cat tokenizer).
- For 10 seconds: `tokens=125`.

**Sources:** [docs/moss_sound_effect_model_card.md:142](), [docs/moss_tts_model_card.md:22-27]()

### Parameter Interaction Diagram

```mermaid
graph TB
    subgraph "Generation Control Flow"
        INPUT["Input: text, reference, tokens"]
        ENCODE["Processor Encoding"]
        GENERATE["model.generate()"]
        
        subgraph "Sampling Parameters"
            TEMP["audio_temperature<br/>Randomness Control"]
            TOPP["audio_top_p<br/>Nucleus Sampling"]
            TOPK["audio_top_k<br/>Top-K Filtering"]
            REP["audio_repetition_penalty<br/>Repetition Suppression"]
        end
        
        subgraph "Length Control"
            MAX["max_new_tokens<br/>Hard Upper Bound"]
            TARGET["tokens (in UserMessage)<br/>Target Duration Hint"]
        end
        
        DECODE["processor.decode()"]
        OUTPUT["Output: audio waveform"]
    end
    
    INPUT --> ENCODE
    ENCODE --> GENERATE
    
    TARGET -.->|"influences"| GENERATE
    MAX -->|"limits"| GENERATE
    TEMP -->|"modulates"| GENERATE
    TOPP -->|"filters"| GENERATE
    TOPK -->|"constrains"| GENERATE
    REP -->|"adjusts"| GENERATE
    
    GENERATE --> DECODE
    DECODE --> OUTPUT
```

**Sources:** [docs/moss_voice_generator_model_card.md:143-151](), [docs/moss_sound_effect_model_card.md:123-127]()

---

## 8.2 Model Specifications

### Complete Model Comparison Table

| Model | Architecture | Parameters | Sampling Rate | NVQ Layers | Key Capabilities |
|---|---|---:|---:|---:|---|
| **MOSS-TTS** (Delay) | `MossTTSDelay` | 8B | 24 kHz | 16-32 | Zero-shot cloning, long-form stable generation |
| **MOSS-TTS** (Local) | `MossTTSLocal` | 1.7B | 24 kHz | 32 (variable) | SOTA objective metrics, variable bitrate |
| **MOSS-TTSD** | `MossTTSDelay` | 8B | 24 kHz | 16 | Multi-speaker (1-5), ultra-long dialogue (60 min) |
| **MOSS-VoiceGenerator** | `MossTTSDelay` | 1.7B | 24 kHz | 32 | Instruction-to-voice design |
| **MOSS-TTS-Realtime** | `MossTTSRealtime` | 1.7B | 24 kHz | 16 | Real-time streaming, multi-turn context |
| **MOSS-SoundEffect** | `MossTTSDelay` | 8B | 24 kHz | 32 | Environmental sound FX generation |

**Sources:** [docs/moss_tts_model_card.md:65-68](), [docs/moss_ttsd_model_card.md:38-40](), [README.md:89-101]()

### Architecture Overview

```mermaid
graph TB
    subgraph "MOSS-TTS Family Architectures"
        
        subgraph "MossTTSDelay"
            DELAY_CORE["Single Transformer Backbone<br/>(n_vq + 1) prediction heads"]
            DELAY_PATTERN["Delay Pattern Scheduling"]
            DELAY_MODELS["Used by:<br/>MOSS-TTS (8B), MOSS-TTSD,<br/>VoiceGenerator, SoundEffect"]
            
            DELAY_CORE --> DELAY_PATTERN
            DELAY_PATTERN --> DELAY_MODELS
        end
        
        subgraph "MossTTSLocal"
            LOCAL_GLOBAL["Global Transformer<br/>Qwen3-1.7B"]
            LOCAL_LOCAL["Local Transformer<br/>RVQ block generator"]
            LOCAL_MODELS["Used by:<br/>MOSS-TTS-Local (1.7B)"]
            
            LOCAL_GLOBAL --> LOCAL_LOCAL
            LOCAL_LOCAL --> LOCAL_MODELS
        end
        
        subgraph "MossTTSRealtime"
            REAL_HIER["Hierarchical Input<br/>Text + Audio Context"]
            REAL_KV["KV Cache Reuse"]
            REAL_MODELS["Used by:<br/>MOSS-TTS-Realtime (1.7B)"]
            
            REAL_HIER --> REAL_KV
            REAL_KV --> REAL_MODELS
        end
    end
    
    subgraph "Interface"
        TOKENIZER["MOSS-Audio-Tokenizer (Cat)<br/>24kHz → 12.5Hz"]
    end
    
    DELAY_MODELS -.-> TOKENIZER
    LOCAL_MODELS -.-> TOKENIZER
    REAL_MODELS -.-> TOKENIZER
```

**Sources:** [docs/moss_tts_model_card.md:38-55](), [README.md:72-75]()

---

## 8.3 Evaluation and Benchmarks

### MOSS-TTS: Seed-TTS-eval Benchmark

| Model | EN WER (%) ↓ | EN SIM (%) ↑ | ZH CER (%) ↓ | ZH SIM (%) ↑ |
|---|---:|---:|---:|---:|
| **MossTTSDelay-8B** | **1.79** | **71.46** | **1.32** | **77.05** |
| **MossTTSLocal-1.7B** | **1.85** | **73.42** | **1.20** | **78.82** |

**Sources:** [README.md:313-314]()

### MOSS-TTSD: TTSD-eval Benchmark

| Model | ZH - SIM | ZH - ACC | ZH - WER | EN - SIM | EN - ACC | EN - WER |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **MOSS-TTSD-v1.0** | **0.7949** | **0.9587** | **0.0485** | **0.7326** | **0.9626** | 0.0988 |

**Sources:** [README.md:325]()

---

## 8.4 Message Format Reference

### UserMessage Structure

Constructed via `processor.build_user_message()`.

| Field | Type | Models | Description |
|---|---|---|---|
| `text` | `str` | All Speech | Text to synthesize. Supports Pinyin/IPA. |
| `reference` | `List[str]` | TTS, TTSD | Audio file paths for voice cloning. |
| `instruction` | `str` | VoiceGenerator | Text description of desired voice. |
| `ambient_sound` | `str` | SoundEffect | Description of sound to generate. |
| `tokens` | `int` | All | Target duration (1s ≈ 12.5 tokens). |

**Sources:** [docs/moss_sound_effect_model_card.md:138-143](), [docs/moss_voice_generator_model_card.md:135-141]()

### AssistantMessage Structure

| Field | Type | Description |
|---|---|---|
| `audio_codes_list` | `List[str]` | Audio file paths used for continuation mode prefix. |

**Sources:** [docs/moss_ttsd_model_card.md:132-140]()

---

## 8.5 Configuration Reference

### MossTTSDelayConfig

Key fields used by `MossTTSDelayModel`:

- `sampling_rate`: Default 24000. [docs/moss_ttsd_model_card.md:117]()
- `n_codebooks`: Number of RVQ layers (typically 16 or 32). [docs/moss_ttsd_model_card.md:40]()
- `audio_bos_token`: Token ID for audio start. [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:42]()
- `audio_eos_token`: Token ID for audio end. [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:43]()

### MossTTSRealtimeProcessor

Specific parameters for real-time processing:
- `delay_tokens_len`: Number of text tokens to prefill before audio start (default 12). [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:44]()
- `audio_channel_pad`: Padding value for audio channels (default 1024). [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:41]()

**Sources:** [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:34-53]()

---

# Page: Generation Hyperparameters

# Generation Hyperparameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This document provides a comprehensive reference for all generation hyperparameters used across the MOSS-TTS Family models. These parameters control the sampling behavior during autoregressive audio token generation, enabling fine-tuned control over quality, diversity, and stability trade-offs.

For information about model architecture selection and use cases, see [Overview](#1). For details on the generation pipeline mechanics, see [Generation Pipeline](#5.2). For message format and input parameters, see [Message Format Reference](#8.4).

---

## 1. Overview

Generation hyperparameters control the **sampling strategy** used during autoregressive token prediction. MOSS-TTS models generate audio by predicting discrete tokens from the Cat tokenizer's vocabulary at each time step, with sampling behavior governed by these parameters.

### Sampling Process Flow

The sampling logic is implemented in `sample_token` [moss_tts_delay/inference_utils.py:1-50]() and called within the `generate` loop of the model.

```mermaid
graph TB
    subgraph "Generation Loop"
        INPUT["Input Context<br/>(text + optional reference)"]
        LOGITS["Model Forward Pass<br/>produces logits<br/>shape: [batch, vocab_size]"]
        TEMP["Apply Temperature<br/>logits = logits / temperature"]
        REPPENALTY["Apply Repetition Penalty<br/>penalize recently generated tokens"]
        TOPK["Apply Top-K Filter<br/>keep only top_k highest logits"]
        TOPP["Apply Top-P Filter<br/>nucleus sampling<br/>keep tokens with cumulative prob > top_p"]
        SAMPLE["Sample Token<br/>from filtered distribution"]
        OUTPUT["Generated Token<br/>append to sequence"]
    end
    
    INPUT --> LOGITS
    LOGITS --> TEMP
    TEMP --> REPPENALTY
    REPPENALTY --> TOPK
    TOPK --> TOPP
    TOPP --> SAMPLE
    SAMPLE --> OUTPUT
    OUTPUT -.->|"next step"| INPUT
    
    SETTINGS["Hyperparameters<br/>audio_temperature<br/>audio_repetition_penalty<br/>audio_top_k<br/>audio_top_p"]
    
    SETTINGS -.->|"controls"| TEMP
    SETTINGS -.->|"controls"| REPPENALTY
    SETTINGS -.->|"controls"| TOPK
    SETTINGS -.->|"controls"| TOPP
```

**Sources**: [moss_tts_delay/modeling_moss_tts.py:38](), [moss_tts_delay/inference_utils.py:1-50]()

---

## 2. Core Hyperparameters

### 2.1 `max_new_tokens`

**Type**: `int`  
**Default**: None (required)  
**Model API Parameter**: `model.generate(max_new_tokens=...)`

Controls the maximum number of audio tokens to generate. This directly determines the **duration** of the generated audio.

**Duration Mapping**:
- **1 second ≈ 12.5 tokens** [docs/moss_sound_effect_model_card.md:142]()
- Frame rate: 12.5 Hz (from Cat tokenizer compression) [README.md:32]()
- Example: 10 seconds → `max_new_tokens=125`

**Implementation Note**: For `MossTTSDelayModel`, each "token" represents a time step containing multiple RVQ codebook predictions managed via a delay pattern [moss_tts_delay/modeling_moss_tts.py:159-165]().

**Sources**: [docs/moss_sound_effect_model_card.md:142](), [README.md:32]()

---

### 2.2 `audio_temperature`

**Type**: `float`  
**Range**: (0, ∞)  
**Typical Range**: 0.5 - 2.0

Controls the **randomness** of token sampling by scaling logits before softmax. Higher values increase variation; lower values stabilize prosody [docs/moss_voice_generator_model_card.md:147]().

**Practical Guidelines**:
- Use **lower temperatures** (1.0-1.1) for:
  - Research evaluation benchmarks [docs/moss_tts_model_card.md:75]()
  - Multi-speaker dialogue stability [docs/moss_ttsd_model_card.md:46]()
- Use **higher temperatures** (1.5-1.7) for:
  - Production long-form narration [docs/moss_tts_model_card.md:74]()
  - Creative sound design [docs/moss_sound_effect_model_card.md:42]()
  - Expressive voice generation [docs/moss_voice_generator_model_card.md:27]()

**Sources**: [docs/moss_tts_model_card.md:72-75](), [docs/moss_voice_generator_model_card.md:147]()

---

### 2.3 `audio_top_p`

**Type**: `float`  
**Range**: (0, 1]  
**Typical Range**: 0.6 - 0.95

Implements **nucleus sampling**. Selects the smallest set of tokens whose cumulative probability mass exceeds `top_p`. Lower values are more conservative [docs/moss_voice_generator_model_card.md:148]().

**Effects**:
- **Lower values (0.6)**: Recommended for instruction-driven voice and sound generation to maintain high fidelity to the prompt [docs/moss_voice_generator_model_card.md:27](), [docs/moss_sound_effect_model_card.md:42]().
- **Higher values (0.8-0.95)**: Recommended for standard TTS and dialogue to allow natural speech variation [docs/moss_tts_model_card.md:74-75]().

**Sources**: [docs/moss_voice_generator_model_card.md:148](), [docs/moss_sound_effect_model_card.md:42]()

---

### 2.4 `audio_top_k`

**Type**: `int`  
**Range**: [1, vocab_size]  
**Typical Range**: 25 - 50

Restricts sampling to the **top-k** most probable tokens at each step. Lower values tighten the sampling space [docs/moss_voice_generator_model_card.md:149]().

**Relationship to Model Size**:
- **MossTTSDelay-8B**: Uses **top_k=25** for production stability [docs/moss_tts_model_card.md:74]().
- **Smaller models/Specialized tasks**: Use **top_k=50** to allow more flexibility in dialogue and sound effects [docs/moss_ttsd_model_card.md:46](), [docs/moss_sound_effect_model_card.md:42]().

**Sources**: [docs/moss_tts_model_card.md:74](), [docs/moss_voice_generator_model_card.md:149]()

---

### 2.5 `audio_repetition_penalty`

**Type**: `float`  
**Range**: [1.0, ∞)  
**Typical Range**: 1.0 - 1.2

Discourages repeating patterns in audio generation. Values > 1.0 penalize tokens that have appeared in the recent context [docs/moss_voice_generator_model_card.md:150]().

**Recommended Defaults**:
- **1.0 (No penalty)**: Best for high-capacity 8B models in standard TTS [docs/moss_tts_model_card.md:74]().
- **1.1**: Standard for dialogue and voice generation [docs/moss_ttsd_model_card.md:46](), [docs/moss_voice_generator_model_card.md:27]().
- **1.2**: Stronger penalty for sound effects to prevent metallic looping artifacts [docs/moss_sound_effect_model_card.md:42]().

**Sources**: [docs/moss_voice_generator_model_card.md:150](), [docs/moss_sound_effect_model_card.md:42]()

---

## 3. Model-Specific Recommendations

The MOSS-TTS Family provides tuned defaults for each specialized architecture.

### 3.1 Recommended Defaults by Model

| Model | `audio_temperature` | `audio_top_p` | `audio_top_k` | `audio_repetition_penalty` | Primary Use Case |
|-------|-------------------:|-------------:|-------------:|---------------------------:|----------|
| **MossTTSDelay-8B** | 1.7 | 0.8 | 25 | 1.0 | Production TTS, Long-form |
| **MossTTSLocal-1.7B** | 1.0 | 0.95 | 50 | 1.1 | Evaluation, Research |
| **MOSS-TTSD** | 1.1 | 0.9 | 50 | 1.1 | Multi-speaker Dialogue |
| **MOSS-VoiceGenerator** | 1.5 | 0.6 | 50 | 1.1 | Zero-shot Voice Design |
| **MOSS-SoundEffect** | 1.5 | 0.6 | 50 | 1.2 | Environmental SFX |

**Sources**: [docs/moss_tts_model_card.md:72-76](), [docs/moss_ttsd_model_card.md:44-47](), [docs/moss_voice_generator_model_card.md:25-28](), [docs/moss_sound_effect_model_card.md:40-43]()

---

### 3.2 Hyperparameter Strategy by Architecture

The relationship between code entities and the sampling strategy is defined by the backbone model type.

```mermaid
graph LR
    subgraph "MossTTSDelay Models"
        DELAY_MODELS["MossTTSDelayModel<br/>(8B Backbone)"]
        DELAY_STRAT["Strategy: High Temperature<br/>Lower Top-P/Top-K<br/>Stable Long-Context"]
    end
    
    subgraph "MossTTSLocal Models"
        LOCAL_MODELS["MossTTSLocal (1.7B)<br/>Global + Local Transformer"]
        LOCAL_STRAT["Strategy: Moderate Temperature<br/>High Top-P/Top-K<br/>SOTA Objective Metrics"]
    end
    
    subgraph "MossTTSRealtime Models"
        REALTIME_MODELS["MossTTSRealtime<br/>Hierarchical KV Cache"]
        REALTIME_STRAT["Strategy: Adaptive<br/>Context-Aware<br/>Low-Latency Optimized"]
    end
    
    DELAY_MODELS --> DELAY_STRAT
    LOCAL_MODELS --> LOCAL_STRAT
    REALTIME_MODELS --> REALTIME_STRAT
    
    DELAY_STRAT -.->|"temperature: 1.1-1.7<br/>top_p: 0.6-0.9<br/>top_k: 25-50"| PARAMS1["Sampling Space"]
    LOCAL_STRAT -.->|"temperature: 1.0<br/>top_p: 0.95<br/>top_k: 50"| PARAMS2["Sampling Space"]
```

**Sources**: [docs/moss_tts_model_card.md:42-50](), [moss_tts_delay/modeling_moss_tts.py:159-165]()

---

## 4. Usage Examples

### 4.1 Basic Generation with Custom Hyperparameters

Hyperparameters are passed directly to the `generate()` method of the `MossTTSDelayModel` [moss_tts_delay/modeling_moss_tts.py:159]().

```python
# MossTTSDelay-8B production example
outputs = model.generate(
    input_ids=input_ids,
    attention_mask=attention_mask,
    max_new_tokens=250,  # ~20 seconds
    audio_temperature=1.7,
    audio_top_p=0.8,
    audio_top_k=25,
    audio_repetition_penalty=1.0
)
```

**Sources**: [docs/moss_tts_model_card.md:74](), [docs/moss_tts_model_card.md:183-187]()

---

### 4.2 Specialized Generation (Sound Effects)

Sound effect generation requires higher repetition penalties to maintain acoustic variety [docs/moss_sound_effect_model_card.md:42]().

```python
# MOSS-SoundEffect example
outputs = model.generate(
    input_ids=input_ids,
    attention_mask=attention_mask,
    max_new_tokens=4096,
    audio_temperature=1.5,
    audio_top_p=0.6,
    audio_top_k=50,
    audio_repetition_penalty=1.2
)
```

**Sources**: [docs/moss_sound_effect_model_card.md:123-128](), [docs/moss_sound_effect_model_card.md:42]()

---

## 5. Implementation Details

### 5.1 The `sample_token` Function

The core sampling logic resides in `moss_tts_delay/inference_utils.py`. It applies filters sequentially:
1. **Repetition Penalty**: Modifies logits of tokens found in `generated_tokens`.
2. **Temperature**: Scales the modified logits.
3. **Top-K**: Sets logits outside the top K to `-inf`.
4. **Top-P**: Sets logits outside the cumulative probability threshold to `-inf`.
5. **Multinomial Sampling**: Draws the final token ID from the resulting distribution.

**Sources**: [moss_tts_delay/inference_utils.py:1-50]()

### 5.2 Real-time Streaming Parameters

In `MossTTSRealtime`, the `delay_tokens_len` (default 12) [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:44]() affects the lookahead window and latency. This parameter is used during the construction of the user prompt to align text and audio tokens correctly.

```mermaid
graph TD
    subgraph "MossTTSRealtimeProcessor"
        MAKE_USER["make_user_prompt"]
        DELAY_PARAM["delay_tokens_len"]
        TEXT_PAD["text_pad_token"]
    end
    
    MAKE_USER -->|"offsets audio by"| DELAY_PARAM
    DELAY_PARAM -->|"determines"| PADDING["Padded Text Length"]
```

**Sources**: [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:131-155]()

---

# Page: Model Specifications

# Model Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_tts_realtime_model_card.md](docs/moss_tts_realtime_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page provides a comprehensive tabular reference of technical specifications for all models in the MOSS-TTS Family. It includes parameter counts, architecture variants, audio processing capabilities, language support, and operational constraints.

For information about generation hyperparameters (temperature, top_p, etc.), see [Generation Hyperparameters](#8.1). For evaluation results and benchmark scores, see [Evaluation and Benchmarks](#8.3). For configuration class details, see [Configuration Reference](#8.5).

---

## Model Variant Overview

The MOSS-TTS Family consists of five production models built on three distinct architectures. Each model targets specific use cases while sharing the unified MOSS-Audio-Tokenizer (Cat) foundation.

### Model Hierarchy and Architecture Mapping

```mermaid
graph TB
    subgraph "Production Models"
        TTS8B["MOSS-TTS<br/>8B Parameters"]
        TTS17B["MOSS-TTS-Local<br/>1.7B Parameters"]
        TTSD["MOSS-TTSD-v1.0<br/>8B Parameters"]
        VG["MOSS-VoiceGenerator<br/>1.7B Parameters"]
        TTSR["MOSS-TTS-Realtime<br/>1.7B Parameters"]
        SE["MOSS-SoundEffect<br/>8B Parameters"]
    end
    
    subgraph "Architecture Implementations"
        DELAY["MossTTSDelay<br/>Multi-head Parallel RVQ"]
        LOCAL["MossTTSLocal<br/>Global + Local Transformer"]
        REAL["MossTTSRealtime<br/>Hierarchical Text-Audio"]
    end
    
    subgraph "Shared Foundation"
        CAT["MOSS-Audio-Tokenizer Cat<br/>1.6B Parameters<br/>32-layer RVQ"]
    end
    
    TTS8B --> DELAY
    TTS17B --> LOCAL
    TTSD --> DELAY
    VG --> DELAY
    TTSR --> REAL
    SE --> DELAY
    
    DELAY --> CAT
    LOCAL --> CAT
    REAL --> CAT
```

**Sources:** [README.md:81-101](), [docs/moss_tts_model_card.md:42-55](), [docs/moss_ttsd_model_card.md:32-40]()

---

### Complete Model Specifications Table

| Model | Architecture | Parameters | HF Model ID | Use Case | Languages |
|-------|-------------|------------|-------------|----------|-----------|
| **MOSS-TTS** | `MossTTSDelay` | 8B | `OpenMOSS-Team/MOSS-TTS` | General-purpose TTS, long-form generation, voice cloning | 20+ languages |
| **MOSS-TTS-Local** | `MossTTSLocal` | 1.7B | `OpenMOSS-Team/MOSS-TTS-Local-Transformer` | Research, streaming, variable bitrate | 20+ languages |
| **MOSS-TTSD-v1.0** | `MossTTSDelay` | 8B | `OpenMOSS-Team/MOSS-TTSD-v1.0` | Multi-speaker dialogue (1-5 speakers, up to 60 min) | 20+ languages |
| **MOSS-VoiceGenerator** | `MossTTSDelay` | 1.7B | `OpenMOSS-Team/MOSS-VoiceGenerator` | Voice design from text instructions, no reference needed | ZH, EN |
| **MOSS-TTS-Realtime** | `MossTTSRealtime` | 1.7B | `OpenMOSS-Team/MOSS-TTS-Realtime` | Real-time streaming, multi-turn context, voice agents | 10+ languages |
| **MOSS-SoundEffect** | `MossTTSDelay` | 8B | `OpenMOSS-Team/MOSS-SoundEffect` | Environmental sound effects, controllable duration | N/A (Audio-only) |

**Sources:** [README.md:87-101](), [docs/moss_tts_model_card.md:63-69](), [docs/moss_ttsd_model_card.md:36-40](), [docs/moss_tts_realtime_model_card.md:21-33]()

---

## Architecture Specifications

Each architecture variant implements a distinct approach to autoregressive audio token generation, optimized for different deployment scenarios.

### MossTTSDelay Architecture

The `MossTTSDelay` architecture utilizes a single Transformer backbone with multiple prediction heads (typically 17 or 33) to handle Residual Vector Quantization (RVQ) codebooks in parallel using a delay-pattern schedule.

| Specification | Value |
|---------------|-------|
| **Backbone** | `Qwen2ForCausalLM` (8B or 1.7B) |
| **RVQ Heads** | 16 or 32 parallel prediction heads + 1 text head |
| **Delay Pattern** | Time-shifted scheduling to stabilize multi-codebook generation |
| **Context Length** | 8192 tokens (standard) up to 32K (specialized) |
| **Used By** | MOSS-TTS (8B), MOSS-TTSD-v1.0, MOSS-VoiceGenerator, MOSS-SoundEffect |

**Sources:** [docs/moss_tts_model_card.md:42-46](), [docs/moss_ttsd_model_card.md:32-34](), [docs/moss_voice_generator_model_card.md:21-22]()

---

### MossTTSLocal Architecture

The `MossTTSLocal` architecture separates semantic reasoning from acoustic detail through a two-stage Transformer approach.

| Specification | Value |
|---------------|-------|
| **Global Transformer** | `Qwen3-1.7B` for text-level semantic modeling |
| **Local Transformer** | Depth transformer with time-synchronous RVQ blocks |
| **RVQ Strategy** | 8 blocks of 4 layers each (32 total), coarse-to-fine generation |
| **Variable Bitrate** | Progressive sequence dropout enables 4-32 RVQ layers |
| **Used By** | MOSS-TTS-Local (1.7B) |

**Sources:** [docs/moss_tts_model_card.md:47-50](), [README.md:39-39]()

---

### MossTTSRealtime Architecture

The `MossTTSRealtime` architecture is specifically designed for multi-turn interactions, maintaining context across dialogue boundaries.

| Specification | Value |
|---------------|-------|
| **Base Model** | 1.7B parameters |
| **Context Modeling** | Hierarchical text-audio inputs for multi-turn dialogue |
| **Context Length** | 32K tokens (approx. 40 minutes) |
| **Streaming Mode** | Native incremental token generation |
| **Latency (TTFB)** | ~180ms (on L20 GPU after warm-up) |
| **Used By** | MOSS-TTS-Realtime |

**Sources:** [docs/moss_tts_realtime_model_card.md:17-41](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-53]()

---

## Audio Processing Specifications

All models use the unified MOSS-Audio-Tokenizer (Cat) for discrete audio representation.

### Cat Tokenizer Specifications

| Parameter | Value | Description |
|-----------|-------|-------------|
| **Model Size** | 1.6B parameters | CNN-free, Causal Transformer-based architecture |
| **Input Sampling Rate** | 24 kHz | Standard high-quality audio sampling rate |
| **Output Frame Rate** | 12.5 Hz | Extreme compression: 1920:1 ratio |
| **RVQ Layers** | 32 layers | Residual Vector Quantization depth |
| **Codebook Size** | 1024 codes per layer | 10 bits per layer per frame |
| **Training Data** | 3 million hours | Speech, sound effects, and music |

**Sources:** [README.md:362-367](), [docs/moss_tts_realtime_model_card.md:89-89]()

### Audio Token Format

```mermaid
graph LR
    RAW["Raw Audio<br/>24kHz WAV"]
    ENCODER["Cat Encoder<br/>(Causal Transformer)"]
    RVQ["32-layer RVQ<br/>Quantization"]
    TOKENS["Audio Codes<br/>(B, T_frames, 32)"]
    DECODER["Cat Decoder<br/>(Causal Transformer)"]
    RECON["Reconstructed Audio<br/>24kHz WAV"]
    
    RAW --> ENCODER
    ENCODER --> RVQ
    RVQ --> TOKENS
    TOKENS --> DECODER
    DECODER --> RECON
```

**Sources:** [README.md:362-367]()

---

## Language and Input Support

### Language Matrix

| Language | MOSS-TTS | MOSS-TTSD | MOSS-TTS-Realtime | VoiceGenerator |
|----------|----------|-----------|-------------------|----------------|
| Chinese (zh) | ✅ | ✅ | ✅ | ✅ |
| English (en) | ✅ | ✅ | ✅ | ✅ |
| German (de) | ✅ | ✅ | ✅ | ❌ |
| French (fr) | ✅ | ✅ | ✅ | ❌ |
| Japanese (ja) | ✅ | ✅ | ✅ | ❌ |
| Korean (ko) | ✅ | ✅ | ✅ | ❌ |
| Spanish (es) | ✅ | ✅ | ❌ | ❌ |

**Sources:** [README.md:105-115](), [docs/moss_tts_realtime_model_card.md:21-22](), [docs/moss_voice_generator_model_card.md:16-17]()

### Input Capabilities

| Feature | MOSS-TTS | MOSS-TTSD | MOSS-VoiceGenerator | SoundEffect |
|---------|----------|-----------|---------------------|-------------|
| **Pinyin Input** | ✅ | ❌ | ❌ | ❌ |
| **IPA Input** | ✅ | ❌ | ❌ | ❌ |
| **Zero-shot Clone** | ✅ | ✅ | ❌ (Design-based) | ❌ |
| **Multi-speaker** | ❌ | ✅ (1-5) | ❌ | ❌ |
| **Duration Control**| ✅ | ✅ | ❌ | ✅ |
| **Ambient Description**| ❌ | ❌ | ❌ | ✅ |

**Sources:** [docs/moss_tts_model_card.md:22-34](), [docs/moss_ttsd_model_card.md:19-28](), [docs/moss_sound_effect_model_card.md:21-29]()

---

## Performance and Latency

Metrics tested on a single NVIDIA L20/A100 GPU using SDPA and `torch.compile`.

| Model | RTF (Real-Time Factor) | TTFB (Time to First Byte) |
|-------|------------------------|---------------------------|
| **MOSS-TTS-Realtime** | 0.51 | 180 ms |
| **MOSS-TTS (8B)** | ~0.25 | ~350 ms |
| **MOSS-TTS (1.7B)** | ~0.12 | ~200 ms |

**Sources:** [docs/moss_tts_realtime_model_card.md:36-45](), [README.md:40-42]()

---

## Hardware Requirements

### Memory and Compute

| Specification | Minimum (1.7B) | Recommended (8B) |
|---------------|----------------|------------------|
| **VRAM (Inference)** | 8 GB (Quantized) | 24-40 GB (BF16) |
| **VRAM (Fine-tuning)** | 24 GB (LoRA) | 80 GB (Full/FSDP) |
| **Compute Capability** | 8.0 (Ampere) | 8.0+ |
| **Dtype** | `float16` / `bfloat16` | `bfloat16` |

**Sources:** [README.md:42-43](), [docs/moss_tts_realtime_model_card.md:91-92](), [docs/moss_tts_model_card.md:104-105]()

---

# Page: Evaluation and Benchmarks

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)
- [scripts/batch_eval_llama_cpp.py](scripts/batch_eval_llama_cpp.py)

</details>



This page documents the evaluation frameworks, metrics, and benchmark results for the MOSS-TTS Family models. Each model uses specialized evaluation protocols designed for its specific use case: `Seed-TTS-eval` for foundational TTS (MOSS-TTS), `TTSD-eval` for multi-speaker dialogue (MOSS-TTSD), and subjective preference studies for instruction-driven models (MOSS-VoiceGenerator).

---

## 1. Evaluation Framework Overview

The MOSS-TTS Family employs a multi-tiered evaluation strategy that combines objective metrics (error rates, speaker similarity) with subjective human assessments (preference ratings, Elo scores).

### System to Code Mapping: Evaluation Entities
The following diagram bridges high-level evaluation concepts to specific code implementations and processing logic found in the repository.

```mermaid
graph TB
    subgraph "Code Implementation Space"
        BATCH_SCRIPT["batch_eval_llama_cpp.py<br/>Batch Benchmark Runner"]
        PROCESSOR["MossTTSDelayProcessor<br/>decode() method"]
        REALTIME_PROC["MossTTSRealtimeProcessor<br/>_normalize_audio_tokens()"]
        CONFIG["MossTTSDelayConfig<br/>sampling_rate / channels"]
    end

    subgraph "Evaluation Logic"
        TASK_DISCOVERY["discover_cases()<br/>Finds prompt.wav / label.txt"]
        RUN_BATCH["run_batch()<br/>Executes model.generate()"]
        SUMMARY["write_summary()<br/>Calculates RTF / Success Rate"]
    end

    subgraph "External Metrics (Logical)"
        WER["WER/CER<br/>Whisper-large-v3"]
        SIM["Speaker Similarity<br/>wespeaker / WavLM"]
        ACC["Speaker Attribution<br/>MMS-FA alignment"]
    end

    BATCH_SCRIPT --> TASK_DISCOVERY
    BATCH_SCRIPT --> RUN_BATCH
    RUN_BATCH --> PROCESSOR
    RUN_BATCH --> SUMMARY
    PROCESSOR --> CONFIG
    SUMMARY -.-> WER
    SUMMARY -.-> SIM
```

**Sources**: [scripts/batch_eval_llama_cpp.py:38-60](), [scripts/batch_eval_llama_cpp.py:89-106](), [scripts/batch_eval_llama_cpp.py:176-212](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-53]()

---

## 2. Seed-TTS-eval: Zero-shot TTS Benchmark

`Seed-TTS-eval` is the standard open-source benchmark for evaluating zero-shot voice cloning quality across Chinese and English. The repository provides a dedicated batch script `batch_eval_llama_cpp.py` to automate this process using the `llama.cpp` backend for efficiency.

### 2.1 Automated Evaluation Pipeline
The evaluation script expects a specific directory structure for benchmark tasks like `seed-tts-zeroshot-zh` or `cv3-zeroshot-en`.

```mermaid
graph LR
    subgraph "Input Data Layout"
        WAV["prompt.wav<br/>Reference Audio"]
        TXT["label.txt<br/>Target Text"]
    end

    subgraph "Inference Execution [batch_eval_llama_cpp.py]"
        LOAD["LlamaCppPipeline<br/>Load GGUF + ONNX"]
        GEN["pipeline.generate()<br/>Inference Loop"]
        SAVE["sf.write()<br/>pred.wav"]
    end

    subgraph "Performance Metrics"
        RTF["Real-Time Factor<br/>gen_time / audio_dur"]
        SR["Success Rate<br/>success / total"]
    end

    WAV --> LOAD
    TXT --> GEN
    GEN --> SAVE
    SAVE --> RTF
    GEN --> SR
```

**Metrics**:
- **WER (Word Error Rate)** / **CER (Character Error Rate)**: Measures transcription accuracy.
- **SIM (Speaker Similarity)**: Measures cosine distance between speaker embeddings.
- **RTF (Real-Time Factor)**: Generation speed efficiency, calculated in `write_summary` [scripts/batch_eval_llama_cpp.py:193-194]().

**Sources**: [scripts/batch_eval_llama_cpp.py:1-22](), [scripts/batch_eval_llama_cpp.py:123-164]()

### 2.2 MOSS-TTS Benchmark Results

Both `MossTTSDelay` (8B) and `MossTTSLocal` (1.7B) achieve state-of-the-art results among open-source models.

| Model | Params | EN WER (%) ↓ | EN SIM (%) ↑ | ZH CER (%) ↓ | ZH SIM (%) ↑ |
|---|---:|---:|---:|---:|---:|
| **MossTTSDelay** | **8B** | 1.79 | 71.46 | 1.32 | 77.05 |
| **MossTTSLocal** | **1.7B** | 1.85 | **73.42** | 1.2 | **78.82** |

**Key Observations**:
- `MossTTSLocal-1.7B` is recommended for research and evaluation due to its SOTA objective metrics [docs/moss_tts_model_card.md:68]().
- `MossTTSDelay-8B` is recommended for production due to superior long-context stability [docs/moss_tts_model_card.md:67]().

**Sources**: [README.md:424-453](), [docs/moss_tts_model_card.md:63-75]()

---

## 3. TTSD-eval: Multi-speaker Dialogue Evaluation

`TTSD-eval` assesses multi-speaker conversational synthesis, focusing on speaker attribution accuracy (ACC) and voice consistency in long-form dialogue (up to 60 minutes).

### 3.1 Objective Comparison Results

`MOSS-TTSD-v1.0` (8B Delay architecture) achieves industry-leading performance, outperforming proprietary models like Gemini 2.5-pro in similarity metrics.

| Model | ZH - SIM | ZH - ACC | ZH - WER | EN - SIM | EN - ACC | EN - WER |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **MOSS-TTSD-v1.0** | **0.7949** | **0.9587** | **0.0485** | **0.7326** | **0.9626** | 0.0988 |
| MOSS-TTSD-v0.7 | 0.7423 | 0.9391 | 0.0517 | 0.6743 | 0.9266 | 0.1612 |

**Sources**: [README.md:455-478](), [docs/moss_ttsd_model_card.md:38-40]()

---

## 4. Subjective Elo Ratings and Win Rates

For instruction-driven models like `MOSS-VoiceGenerator`, evaluation relies on human preference testing across dimensions like Instruction Following and Naturalness.

### 4.1 MOSS-VoiceGenerator Performance
MOSS-VoiceGenerator surpasses other top-tier voice design models in arena ratings [README.md:91]().

- **Instruction Following**: Measures how well the model matches the textual description (e.g., "疲惫沙哑的老年声音" [docs/moss_voice_generator_model_card.md:82]()).
- **Naturalness**: Evaluates human-like qualities including authentic breathing and vocal nuances [docs/moss_voice_generator_model_card.md:15]().

**Sources**: [README.md:507-514](), [docs/moss_voice_generator_model_card.md:13-17]()

---

## 5. Audio Tokenizer Quality (Cat)

The **MOSS-Audio-Tokenizer (Cat)** is evaluated on LibriSpeech reconstruction. It uses a 32-layer RVQ to compress 24kHz audio into 12.5Hz discrete tokens [README.md:112-114]().

### 5.1 Reconstruction Metrics
| Bitrate | SIM ↑ | STOI ↑ | PESQ-WB ↑ |
|---|---|---|---|
| 0.5 kbps | 0.65 | 0.88 | 2.1 |
| 4.0 kbps | 0.82 | 0.96 | 3.4 |

The tokenizer's `channels` (typically 16 for TTS tasks) and `audio_channel_pad` tokens are critical for maintaining reconstruction fidelity [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:40-41]().

**Sources**: [README.md:539-545](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:40-53]()

---

## 6. Summary of Recommended Hyperparameters

Evaluation performance is highly sensitive to decoding hyperparameters. The following table lists the settings used to achieve the benchmark results above.

| Model | audio_temp | audio_top_p | audio_top_k | repetition_penalty |
|---|---:|---:|---:|---:|
| **MossTTSDelay-8B** | 1.7 | 0.8 | 25 | 1.0 |
| **MossTTSLocal-1.7B** | 1.0 | 0.95 | 50 | 1.1 |
| **MOSS-TTSD** | 1.1 | 0.9 | 50 | 1.1 |
| **MOSS-VoiceGenerator** | 1.5 | 0.6 | 50 | 1.1 |
| **MOSS-SoundEffect** | 1.5 | 0.6 | 50 | 1.2 |

**Sources**: [docs/moss_tts_model_card.md:72-75](), [docs/moss_ttsd_model_card.md:44-46](), [docs/moss_voice_generator_model_card.md:25-27](), [docs/moss_sound_effect_model_card.md:40-42]()

---

# Page: Message Format Reference

# Message Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)

</details>



This document provides a complete reference for the `UserMessage` and `AssistantMessage` data structures used to interact with all MOSS-TTS models. These message formats define how users specify synthesis requests (text, audio references, control parameters) and how models return generated audio outputs.

For information about the processing pipeline that consumes these messages, see [5.2 Generation Pipeline](). For model-specific usage examples, see the individual model documentation pages: [4.1 MOSS-TTS](), [4.2 MOSS-TTSD](), [4.3 MOSS-VoiceGenerator](), [4.4 MOSS-TTS-Realtime](), and [4.5 MOSS-SoundEffect]().

## Message Architecture Overview

The MOSS-TTS system uses a conversation-style interface where synthesis requests are structured as messages exchanged between a user and an assistant. This design enables both single-turn generation and multi-turn continuation workflows.

### Message to Code Entity Mapping
The following diagram bridges the natural language concepts of "Messages" to the specific class entities and field names found in the implementation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Synthesis Request"]
        AsstResp["Assistant Audio Response"]
    end

    subgraph "Code Entity Space (processing_moss_tts.py)"
        UM["class UserMessage(Message)"]
        AM["class AssistantMessage(Message)"]
        
        subgraph "UserMessage Fields"
            UM_TEXT["text: Optional[str]"]
            UM_REF["reference: Optional[List]"]
            UM_INST["instruction: Optional[str]"]
            UM_TOK["tokens: Optional[int]"]
            UM_QUAL["quality: Optional[str]"]
            UM_SE["sound_event: Optional[str]"]
            UM_AMB["ambient_sound: Optional[str]"]
            UM_LANG["language: Optional[str]"]
        end
        
        subgraph "AssistantMessage Fields"
            AM_CODES["audio_codes_list: List"]
            AM_CONTENT["content: str = '<|audio|>'"]
        end
    end
    
    UserReq -.-> UM
    AsstResp -.-> AM
    
    UM --> UM_TEXT
    UM --> UM_REF
    UM --> UM_INST
    UM --> UM_TOK
    UM --> UM_QUAL
    UM --> UM_SE
    UM --> UM_AMB
    UM --> UM_LANG
    
    AM --> AM_CODES
    AM --> AM_CONTENT
    
    subgraph "Conversion Logic"
        DICT["to_dict() method"]
        ROLE["'role': 'user' | 'assistant'"]
        CONT["'content': str (formatted)"]
        AUD["'audio_codes_list': List"]
    end
    
    UM -- "calls" --> DICT
    AM -- "calls" --> DICT
    DICT --> ROLE
    DICT --> CONT
    DICT --> AUD
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:47-133](), [moss_tts_local/processing_moss_tts.py:47-133]()

## UserMessage

The `UserMessage` dataclass specifies a synthesis request. It is defined identically in both the Delay and Local architecture processors.

### Field Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | `Optional[str]` | Conditional | Text to synthesize. Required for TTS/TTSD/Realtime. Supports native scripts, Pinyin (tone-numbered), IPA (wrapped in `/.../`), and mixed input. [docs/moss_tts_model_card.md:28-32]() |
| `reference` | `Optional[List]` | No | List of reference audio for voice cloning. Elements can be file paths, URLs, or `torch.Tensor`. For multi-speaker scenarios (TTSD), provide one reference per speaker. [moss_tts_delay/processing_moss_tts.py:56-56]() |
| `instruction` | `Optional[str]` | Conditional | Voice design instruction. **Required for MOSS-VoiceGenerator**. Describes desired voice characteristics. [docs/moss_voice_generator_model_card.md:140-140]() |
| `tokens` | `Optional[int]` | No | Expected duration in audio tokens. **1 second ≈ 12.5 tokens**. Used for duration control. [docs/moss_sound_effect_model_card.md:142-142]() |
| `quality` | `Optional[str]` | No | Reserved field for quality control (currently unused). [moss_tts_delay/processing_moss_tts.py:59-59]() |
| `sound_event` | `Optional[str]` | No | Reserved field for sound event specification. [moss_tts_delay/processing_moss_tts.py:60-60]() |
| `ambient_sound` | `Optional[str]` | Conditional | Ambient sound description. **Required for MOSS-SoundEffect**. [docs/moss_sound_effect_model_card.md:141-141]() |
| `language` | `Optional[str]` | No | Target language specification hint. [moss_tts_delay/processing_moss_tts.py:62-62]() |

### Internal Template Structure

When a `UserMessage` is instantiated, it formats its fields into an XML-like template used by the model backbone:

```xml
<user_inst>
- Reference(s):
{reference}
- Instruction:
{instruction}
- Tokens:
{tokens}
- Quality:
{quality}
- Sound Event:
{sound_event}
- Ambient Sound:
{ambient_sound}
- Language:
{language}
- Text:
{text}
</user_inst>
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:65-82](), [moss_tts_local/processing_moss_tts.py:65-82]()

## AssistantMessage

The `AssistantMessage` represents audio generated by the model or provided as prefix audio for continuation.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `audio_codes_list` | `List[Union[str, torch.Tensor]]` | Yes | List of audio segments. [moss_tts_delay/processing_moss_tts.py:125-125]() |
| `content` | `str` | No | Text content, defaults to `<|audio|>`. [moss_tts_delay/processing_moss_tts.py:126-126]() |

**Sources**: [moss_tts_delay/processing_moss_tts.py:124-133](), [moss_tts_local/processing_moss_tts.py:124-133]()

## Message Processing Pipeline

The `MossTTSDelayProcessor` (or `MossTTSLocalProcessor`) converts these high-level messages into the multi-channel `input_ids` required by the model.

```mermaid
graph LR
    subgraph "Input Processing (ProcessorMixin)"
        MSG["User/Assistant Message"]
        NORM["_normalize_message()"]
    end
    
    subgraph "Audio Tokenization (Cat)"
        ENCODE["encode_audios_from_path()"]
        WAV["Wav/URL/Tensor"]
        CODES["Discrete Audio Codes (T, n_vq)"]
    end
    
    subgraph "Architecture Scheduling"
        DELAY["apply_delay_pattern()"]
        UNIFY["_get_unified_codes()"]
    end
    
    subgraph "Model Input Space"
        IDS["input_ids (B, S, 1+n_vq)"]
        MASK["attention_mask (B, S)"]
    end
    
    MSG --> NORM
    NORM -- "Extract Audio" --> WAV
    WAV --> ENCODE
    ENCODE --> CODES
    CODES -- "If Delay Arch" --> DELAY
    DELAY --> UNIFY
    NORM -- "Tokenize Text" --> UNIFY
    UNIFY --> IDS
    UNIFY --> MASK
```

**Sources**: [moss_tts_delay/processing_moss_tts.py:231-354](), [moss_tts_delay/processing_moss_tts.py:390-641](), [moss_tts_local/processing_moss_tts.py:395-643]()

### Key Processing Steps

1.  **Normalization** (`_normalize_message`): Standardizes `Message` objects into dictionary formats with `role`, `content`, and `audio_codes_list`. [moss_tts_delay/processing_moss_tts.py:231-274]()
2.  **Audio Encoding**: Converts paths/URLs into discrete tokens using the `audio_tokenizer` (Cat). [moss_tts_delay/processing_moss_tts.py:304-344]()
3.  **Slot Replacement**: Replaces `<|audio|>` in text with the correct number of `audio_gen_slot` or `audio_user_slot` tokens. [moss_tts_delay/processing_moss_tts.py:433-476]()
4.  **Delay Patterning** (Delay Arch only): Staggers RVQ channels to allow the model to predict multiple codebooks per step. [moss_tts_delay/processing_moss_tts.py:539-586]()

## Usage Patterns by Model

### MOSS-TTS: Voice Cloning (Zero-Shot)
Requires a `UserMessage` with a 3-10s reference audio.

```python
conversation = [
    processor.build_user_message(
        text="Hello, this is a cloned voice.",
        reference=["path/to/ref.wav"]
    )
]
```
**Sources**: [docs/moss_tts_model_card.md:146-161]()

### MOSS-TTSD: Multi-Speaker Dialogue
Requires speaker tags `[S1]`, `[S2]` and a list of references.

```python
conversation = [
    processor.build_user_message(
        text="[S1] Hi there! [S2] Hello speaker one.",
        reference=[wav1, wav2] # One per speaker
    )
]
```
**Sources**: [docs/moss_ttsd_model_card.md:132-148]()

### MOSS-VoiceGenerator: Instruction-Driven
Requires the `instruction` field instead of reference audio.

```python
conversation = [
    processor.build_user_message(
        text="I am an old man complaining about my back.",
        instruction="A tired, raspy elderly male voice, slow pace."
    )
]
```
**Sources**: [docs/moss_voice_generator_model_card.md:80-98]()

### MOSS-SoundEffect: Environmental
Requires the `ambient_sound` field.

```python
conversation = [
    processor.build_user_message(
        ambient_sound="Thunder rumbling with light rain pattering."
    )
]
```
**Sources**: [docs/moss_sound_effect_model_card.md:95-101]()

## Model-Specific Field Requirements

| Model | `text` | `reference` | `instruction` | `ambient_sound` |
| :--- | :--- | :--- | :--- | :--- |
| **MOSS-TTS** | Required | Optional | N/A | N/A |
| **MOSS-TTSD** | Required | Required | N/A | N/A |
| **MOSS-VoiceGenerator** | Required | N/A | Required | N/A |
| **MOSS-SoundEffect** | N/A | N/A | N/A | Required |

**Sources**: [moss_tts_delay/processing_moss_tts.py:54-145](), [docs/moss_voice_generator_model_card.md:133-141](), [docs/moss_sound_effect_model_card.md:136-143]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_delay/configuration_moss_tts.py](moss_tts_delay/configuration_moss_tts.py)
- [moss_tts_local/configuration_moss_tts.py](moss_tts_local/configuration_moss_tts.py)
- [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py)

</details>



This page provides a comprehensive reference for configuration classes and parameters used throughout the MOSS-TTS system. Configuration objects control model architecture, special token assignments, codec settings, and runtime behavior.

For information about generation hyperparameters (temperature, top_p, etc.), see [Generation Hyperparameters](#8.1). For message structure and field definitions, see [Message Format Reference](#8.4).

---

## Configuration Class Overview

The MOSS-TTS system uses a hierarchical configuration structure where the main model configuration contains nested configurations for language models and local transformer components.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        MAIN["MossTTSDelayConfig / MossTTSRealtimeConfig<br/>(Main Configuration)"]
        LANG["language_config<br/>(Qwen3Config)"]
        LOCAL["local_config<br/>(MossTTSRealtimeLocalTransformerConfig)"]
        PROC["Processor Config<br/>(stored in processor)"]
    end
    
    subgraph "Core Parameters"
        TOKENS["Special Token IDs<br/>- audio_start_token_id<br/>- audio_end_token_id<br/>- audio_user_slot_token_id<br/>- audio_assistant_gen_slot_token_id<br/>- audio_assistant_delay_slot_token_id<br/>- reference_audio_pad<br/>- text_pad"]
        
        AUDIO["Audio Parameters<br/>- n_vq / rvq<br/>- audio_vocab_size<br/>- audio_pad_code / audio_pad_token<br/>- sampling_rate"]
        
        ARCH["Architecture Settings<br/>- hidden_size (from language_config)<br/>- local_hidden_size<br/>- local_num_layers<br/>- attn_implementation"]
    end
    
    MAIN --> LANG
    MAIN --> LOCAL
    MAIN --> PROC
    
    MAIN --> TOKENS
    MAIN --> AUDIO
    LANG --> ARCH
    LOCAL --> ARCH
```

**Sources:** [moss_tts_delay/configuration_moss_tts.py:25-58](), [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:85-114]()

---

## MossTTSDelayConfig

The primary configuration class for MossTTSDelay models, used by MOSS-TTS (8B), MOSS-TTSD-v1.0, MOSS-VoiceGenerator, and MOSS-SoundEffect.

### Core Configuration Parameters

| Parameter | Type | Description | Default/Typical Value |
|-----------|------|-------------|----------------------|
| `n_vq` | `int` | Number of RVQ layers in the audio tokenizer | 32 |
| `audio_vocab_size` | `int` | Vocabulary size for audio tokens (codebook size) | 1024 |
| `audio_pad_code` | `int` | Padding value for audio token sequences | 1024 |
| `sampling_rate` | `int` | Audio sampling rate in Hz | 24000 |
| `language_config` | `Qwen3Config` | Nested configuration for the language backbone | (See below) |

**Sources:** [moss_tts_delay/configuration_moss_tts.py:62-96]()

### Language Model Configuration

The `language_config` field contains a nested `Qwen3Config` object that defines the transformer backbone. In the `MossTTSDelayConfig` constructor, the `hidden_size` and `vocab_size` are inherited from this object.

| Parameter | Type | Description |
|-----------|------|-------------|
| `hidden_size` | `int` | Transformer hidden dimension (used for embeddings and projections) |
| `vocab_size` | `int` | Text vocabulary size for the language model |
| `initializer_range` | `float` | Standard deviation for weight initialization |

**Sources:** [moss_tts_delay/configuration_moss_tts.py:80-85](), [moss_tts_delay/configuration_moss_tts.py:98-99]()

---

## MossTTSRealtimeConfig

The configuration for real-time streaming models involves two distinct transformer configurations: a global language model and a local transformer for audio generation.

### Local Transformer Configuration (`MossTTSRealtimeLocalTransformerConfig`)

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `num_hidden_layers` | `int` | Layers in the local transformer | 4 |
| `hidden_size` | `int` | Hidden dimension of local blocks | 2048 |
| `intermediate_size` | `int` | FFN intermediate dimension | 6144 |
| `rvq` | `int` | Number of RVQ levels | 16 |
| `audio_vocab_size` | `int` | Size of audio codebooks | 1027 |

**Sources:** [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:35-83]()

### Realtime Main Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `language_config` | `Qwen3Config` | The global backbone (e.g., Qwen3-1.7B) |
| `local_config` | `MossTTSRealtimeLocalTransformerConfig` | The local audio generation transformer |
| `reference_audio_pad` | `int` | Padding ID for reference audio inputs |
| `text_pad` | `int` | Padding ID for text inputs |

**Sources:** [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:85-114]()

---

## Special Token Configuration

Special tokens control the structure of audio generation sequences. These tokens are inserted during message formatting and control the delay pattern scheduling or audio boundaries.

### Token ID Reference Table

| Token Name | Delay Config Field | Realtime Config Field | Purpose |
|------------|--------------------|-----------------------|---------|
| **Audio Start** | `audio_start_token_id` | - | Marks the beginning of an audio segment |
| **Audio End** | `audio_end_token_id` | - | Marks the end of an audio segment |
| **User Slot** | `audio_user_slot_token_id` | - | Placeholder for user reference audio |
| **Assistant Gen Slot** | `audio_assistant_gen_slot_token_id` | - | Trigger for TTS generation |
| **Assistant Delay Slot** | `audio_assistant_delay_slot_token_id` | - | Delay pattern scheduling slot |
| **Audio Pad** | `audio_pad_code` | `audio_pad_token` | Padding within audio VQ codebooks |
| **Reference Pad** | - | `reference_audio_pad` | Padding for realtime reference audio |
| **Text Pad** | `pad_token_id` | `text_pad` | Padding for text sequences |

**Sources:** [moss_tts_delay/configuration_moss_tts.py:42-57](), [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:92-96]()

### Token Flow in Delay Pattern

```mermaid
graph LR
    subgraph "User Message Structure"
        U1["im_start_token_id"]
        U2["...text content..."]
        U3["audio_start_token_id"]
        U4["audio_user_slot_token_id × T"]
        U5["audio_end_token_id"]
        U6["im_end_token_id"]
    end
    
    subgraph "Assistant Message Structure"
        A1["im_start_token_id"]
        A2["...text response..."]
        A3["audio_start_token_id"]
        A4["audio_assistant_gen_slot_token_id × T"]
        A5["audio_assistant_delay_slot_token_id × (n_vq - 1)"]
        A6["audio_end_token_id"]
        A7["im_end_token_id"]
    end
    
    U1 --> U2
    U2 --> U3
    U3 --> U4
    U4 --> U5
    U5 --> U6
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A5
    A5 --> A6
    A6 --> A7
    
    U6 -.->|"conversation flow"| A1
```

**Notes:**
- In **Delay architecture**: audio segments contain `T` generation slots followed by `n_vq - 1` delay slots to accommodate the staggered RVQ levels.
- In **Realtime architecture**: uses `reference_audio_pad` and `text_pad` for hierarchical input processing.

**Sources:** [moss_tts_delay/configuration_moss_tts.py:44-51](), [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:95-96]()

---

## Audio Codec Settings

These parameters define the audio tokenizer behavior and are shared across models through the configuration.

| Parameter | Delay (8B) | Local (1.7B) | Realtime |
|-----------|------------|--------------|----------|
| `n_vq` / `rvq` | 32 | 32 | 16 |
| `audio_vocab_size` | 1024 | 1024 | 1027 |
| `audio_pad_code` | 1024 | 1024 | 1024 |
| `sampling_rate` | 24000 | 24000 | - |

**Sources:** [moss_tts_delay/configuration_moss_tts.py:66-77](), [moss_tts_local/configuration_moss_tts.py:72-81](), [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:92-94]()

---

## MossTTSLocal Configuration Differences

The MossTTSLocal architecture (used by MOSS-TTS-Local-1.7B) introduces additional parameters for its local transformer blocks that handle time-synchronous RVQ prediction:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `additional_mlp_ffn_hidden_size` | `int` | 2048 | Hidden size for the projection MLP |
| `local_ffn_hidden_size` | `int` | 8960 | FFN dimension in local blocks |
| `local_hidden_size` | `int` | 1536 | Hidden dimension for local transformer |
| `local_num_layers` | `int` | 4 | Number of local transformer layers |

**Sources:** [moss_tts_local/configuration_moss_tts.py:78-81]()

---

## Configuration Loading and Usage

### Loading Configuration from Pretrained Models

Configuration objects are automatically loaded when using `AutoConfig.from_pretrained()` or when instantiating a model.

```python
from transformers import AutoConfig

# Load configuration for Delay model
config = AutoConfig.from_pretrained(
    "OpenMOSS/mosstts-8b",
    trust_remote_code=True
)

print(f"Backbone: {config.language_config.model_type}")
print(f"RVQ Layers: {config.n_vq}")
```

**Sources:** [moss_tts_delay/configuration_moss_tts.py:25-29]()

### Initialization Logic

The configuration classes ensure that nested configurations are properly instantiated. For example, `MossTTSRealtimeConfig` uses a helper function `_ensure_config` to convert dictionaries into full configuration objects:

```python
# From mossttsrealtime/configuration_mossttsrealtime.py
def _ensure_config(cfg: Any, cls: type[PretrainedConfig]) -> PretrainedConfig:
    if isinstance(cfg, cls):
        return cfg
    if cfg is None:
        return cls()
    if isinstance(cfg, dict):
        return cls(**cfg)
```

**Sources:** [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:25-32](), [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:107-108]()

---

## Summary Table: Configuration Parameters by Usage

| Parameter | Used In | Primary Purpose |
|-----------|---------|-----------------|
| `n_vq` / `rvq` | Model | Define RVQ depth and multi-head architecture |
| `audio_vocab_size` | Model | Set embedding and projection layer sizes |
| `audio_pad_code` | Model, Processor | Padding value for audio sequences |
| `sampling_rate` | Processor | Audio resampling during encoding |
| `audio_start_token_id` | Model, Processor | Detect and format audio segments |
| `audio_end_token_id` | Model, Processor | Terminate audio segments |
| `audio_assistant_delay_slot_token_id` | Model, Processor | Apply delay pattern scheduling |
| `local_num_layers` | Local/Realtime Model | Depth of the audio-specific transformer |
| `language_config` | All Models | Define the global text/context backbone |

**Sources:** [moss_tts_delay/configuration_moss_tts.py](), [moss_tts_local/configuration_moss_tts.py](), [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py]()

---

# Page: Fine-tuning and Training

# Fine-tuning and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_delay/finetuning/README.md](moss_tts_delay/finetuning/README.md)
- [moss_tts_delay/finetuning/README_zh.md](moss_tts_delay/finetuning/README_zh.md)
- [moss_tts_delay/finetuning/sft.py](moss_tts_delay/finetuning/sft.py)
- [moss_tts_local/finetuning/sft.py](moss_tts_local/finetuning/sft.py)
- [moss_tts_realtime/finetuning/README.md](moss_tts_realtime/finetuning/README.md)
- [moss_tts_realtime/finetuning/README_zh.md](moss_tts_realtime/finetuning/README_zh.md)
- [pyproject.toml](pyproject.toml)

</details>



MOSS-TTS provides a comprehensive Supervised Fine-Tuning (SFT) framework designed to adapt its multi-modal foundation models to specific voices, styles, or tasks. The framework is built on `accelerate` and supports scaling from single-GPU hobbyist setups to multi-node industrial clusters using FSDP or DeepSpeed ZeRO-3.

### Unified Training Workflow

Across all architectures, the training pipeline follows a consistent three-step process:
1.  **Data Preparation**: Using `prepare_data.py` to pre-calculate audio codes using the `MOSS-Audio-Tokenizer` (Cat) to save compute during training [moss_tts_delay/finetuning/README.md:106-117]().
2.  **Dataset Mapping**: Organizing text and audio pairs into a JSONL format that maps to `processor.build_user_message()` [moss_tts_delay/finetuning/README.md:31-35]().
3.  **Distributed Training**: Executing `sft.py` via `accelerate launch` with configurations for DDP, FSDP, or ZeRO-3 [moss_tts_delay/finetuning/README.md:161-235]().

### Architecture to Training Entity Mapping

The following diagram illustrates how high-level training concepts map to specific code entities within the MOSS-TTS repository.

**Training System Architecture**
```mermaid
graph TD
    subgraph "Data Preparation Space"
        A["JSONL Input"] --> B["prepare_data.py"]
        B --> C["MossAudioTokenizer"]
        C --> D["Rank-Sharded JSONL"]
    end

    subgraph "Training Core"
        D --> E["MossTTSSFTDataset"]
        E --> F["DataLoader"]
        F --> G["sft.py (Main Loop)"]
        G --> H["MossTTSDelayModel"]
    end

    subgraph "Optimization & Scaling"
        G --> I["accelerate.Accelerator"]
        I --> J["FSDP / DeepSpeed"]
        G --> K["AdamW Optimizer"]
    end
    
    style H stroke-width:4px
    style G stroke-width:4px
```
Sources: [moss_tts_delay/finetuning/sft.py:28-43](), [moss_tts_delay/finetuning/README.md:5-9]()

### Training Configurations and Requirements

To enable fine-tuning, the environment must be installed with specific dependency groups defined in `pyproject.toml`.

| Dependency Group | Key Packages | Use Case |
| :--- | :--- | :--- |
| `finetune` | `accelerate`, `wandb` | Standard SFT and DDP training [pyproject.toml:33-36]() |
| `finetune-deepspeed` | `deepspeed` | Memory-efficient ZeRO-3 training for 8B models [pyproject.toml:37-41]() |
| `flash-attn` | `flash-attn` | Hardware acceleration for long-sequence training [pyproject.toml:31-32]() |

### Architecture-Specific Guides

MOSS-TTS supports fine-tuning across its three primary architectural variants. Each variant has specific data format requirements and optimization strategies.

#### [MossTTSDelay Fine-tuning](#9.1)
The flagship pipeline for the 8B foundation model and specialized variants like `MOSS-TTSD` (Dialogue) and `MOSS-SoundEffect`. It emphasizes **channelwise loss weighting** [moss_tts_delay/finetuning/sft.py:131-139]() to balance text and multi-head audio code prediction.
For details, see [MossTTSDelay Fine-tuning](#9.1).

#### [MossTTSLocal Fine-tuning](#9.2)
Optimized for the 1.7B Local Transformer architecture. This pipeline focuses on efficient training of the Global-Local hierarchical structure and handles variable bitrates through specific sequence considerations.
For details, see [MossTTSLocal Fine-tuning](#9.2).

#### [MossTTSRealtime Fine-tuning](#9.3)
Designed for low-latency streaming models. The data format uses a `conversations` multi-turn structure [moss_tts_realtime/finetuning/README.md:30-31]() to maintain context awareness and KV-cache efficiency during synthesized dialogue.
For details, see [MossTTSRealtime Fine-tuning](#9.3).

#### [LoRA and Community Fine-tuning](#9.4)
Covers Parameter-Efficient Fine-Tuning (PEFT) methods. This includes instructions for using LoRA adapters to adapt models with minimal VRAM requirements, referencing community implementations like the Norwegian LoRA adapter.
For details, see [LoRA and Community Fine-tuning](#9.4).

### Cross-Model Entity Relationships

This diagram shows how different training scripts interact with the core model classes across the repository.

**Model-Training Interaction**
```mermaid
graph LR
    subgraph "Finetuning Scripts"
        SFT_D["moss_tts_delay/finetuning/sft.py"]
        SFT_L["moss_tts_local/finetuning/sft.py"]
        SFT_R["moss_tts_realtime/finetuning/sft.py"]
    end

    subgraph "Core Modeling Entities"
        MDM["MossTTSDelayModel"]
        MDP["MossTTSDelayProcessor"]
    end

    SFT_D -- "instantiates" --> MDM
    SFT_D -- "uses" --> MDP
    SFT_L -- "imports" --> MDM
    SFT_R -- "trains" --> MDM

    subgraph "Data Entities"
        DS["MossTTSSFTDataset"]
    end

    SFT_D -- "wraps" --> DS
    SFT_L -- "wraps" --> DS
```
Sources: [moss_tts_delay/finetuning/sft.py:41-43](), [moss_tts_local/finetuning/sft.py:41-43]()

---

# Page: MossTTSDelay Fine-tuning

# MossTTSDelay Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_delay/finetuning/README.md](moss_tts_delay/finetuning/README.md)
- [moss_tts_delay/finetuning/README_zh.md](moss_tts_delay/finetuning/README_zh.md)
- [moss_tts_delay/finetuning/common.py](moss_tts_delay/finetuning/common.py)
- [moss_tts_delay/finetuning/configs/accelerate_ddp_8gpu.yaml](moss_tts_delay/finetuning/configs/accelerate_ddp_8gpu.yaml)
- [moss_tts_delay/finetuning/configs/accelerate_fsdp_8b.yaml](moss_tts_delay/finetuning/configs/accelerate_fsdp_8b.yaml)
- [moss_tts_delay/finetuning/configs/accelerate_zero3_8b.yaml](moss_tts_delay/finetuning/configs/accelerate_zero3_8b.yaml)
- [moss_tts_delay/finetuning/dataset.py](moss_tts_delay/finetuning/dataset.py)
- [moss_tts_delay/finetuning/prepare_data.py](moss_tts_delay/finetuning/prepare_data.py)
- [moss_tts_delay/finetuning/sft.py](moss_tts_delay/finetuning/sft.py)
- [moss_tts_local/finetuning/sft.py](moss_tts_local/finetuning/sft.py)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the Supervised Fine-tuning (SFT) pipeline for the **MossTTSDelay** architecture family, including the flagship 8B model, MOSS-TTSD (Dialogue), MOSS-VoiceGenerator, and MOSS-SoundEffect. The pipeline is designed to handle large-scale distributed training using PyTorch FSDP or DeepSpeed ZeRO-3.

## Overview

The fine-tuning workflow consists of two primary stages:
1.  **Data Preparation**: Pre-extracting discrete audio codes using the `MOSS-Audio-Tokenizer` to reduce computational overhead during training.
2.  **Supervised Fine-tuning**: Training the model using teacher-forcing on the extracted codes with channelwise loss weighting across the RVQ (Residual Vector Quantization) heads.

Sources: [moss_tts_delay/finetuning/README.md:1-10](), [moss_tts_delay/finetuning/sft.py:83-142]()

## Data Preparation

The `prepare_data.py` script is used to convert raw audio files into discrete tokens (`audio_codes`). This step is critical because the `MossTTSDelayModel` predicts multiple codebook levels in parallel using a delay-pattern scheduling.

### JSONL Input Format
The preparation script accepts a JSONL file where each record contains a target `audio` path and optional conditioning fields.

| Field | Description | Example |
| :--- | :--- | :--- |
| `audio` | **Required**. Path to the target speech/sound to be generated. | `./data/target.wav` |
| `text` | Transcription of the target audio. | "Hello world." |
| `ref_audio` | Reference audio for zero-shot voice cloning. | `./data/ref.wav` |
| `instruction` | Natural language description of the voice/style. | "A tired, hoarse voice." |
| `ambient_sound` | Description for sound effect generation. | "Steady rainfall." |

### Execution and Sharding
For large datasets, `prepare_data.py` supports multi-GPU parallel preprocessing via `accelerate launch`. It automatically shards the input data and saves rank-specific JSONL files.

```bash
# Multi-GPU Preprocessing
accelerate launch --num_processes 8 moss_tts_delay/finetuning/prepare_data.py \
    --model-path OpenMOSS-Team/MOSS-TTS \
    --input-jsonl train_raw.jsonl \
    --output-jsonl prepared/train_with_codes.jsonl
```

The script produces files named `train_with_codes.rank00000-of-00008.jsonl`, which are then consumed by the training script.

Sources: [moss_tts_delay/finetuning/README.md:29-74](), [moss_tts_delay/finetuning/prepare_data.py:152-200](), [moss_tts_delay/finetuning/common.py:95-100]()

## Training Pipeline Implementation

The training logic is implemented in `sft.py`, which utilizes the `MossTTSSFTDataset` to pack sequences for teacher-forcing.

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how raw JSONL data is transformed into tensors ready for the `MossTTSDelayModel`.

**SFT Data Transformation Flow**
```mermaid
graph TD
    subgraph "Data Space"
        JSONL["JSONL Record"]
        WAV["WAV Files"]
    end

    subgraph "Processing Space"
        PD["prepare_data.py"]
        PROC["MossTTSDelayProcessor"]
        DS["MossTTSSFTDataset"]
    end

    subgraph "Tensor Space"
        IDS["input_ids"]
        LM["loss_mask"]
    end

    JSONL --> PD
    WAV --> PD
    PD -- "audio_codes" --> DS
    DS -- "build_user_message()" --> PROC
    PROC -- "mode='computing_loss'" --> DS
    DS --> IDS
    DS --> LM
    IDS --> MODEL["MossTTSDelayModel"]
```
Sources: [moss_tts_delay/finetuning/dataset.py:125-160](), [moss_tts_delay/finetuning/prepare_data.py:170-193]()

### Distributed Training (FSDP & DeepSpeed)
For the 8B model, standard data parallelism is often insufficient due to memory constraints. The pipeline supports:
*   **FSDP (Fully Sharded Data Parallel)**: Shards parameters, gradients, and optimizer states. Configuration is provided in `accelerate_fsdp_8b.yaml`.
*   **DeepSpeed ZeRO-3**: Advanced sharding for multi-node setups, configured via `accelerate_zero3_8b.yaml`.

**Training Configuration Bridge**
```mermaid
graph LR
    subgraph "CLI / Shell"
        ACC["accelerate launch"]
        SFT_PY["sft.py"]
    end

    subgraph "Code Entities"
        ACCL["Accelerator (accelerate)"]
        DDPK["DistributedDataParallelKwargs"]
        MDL["MossTTSDelayModel"]
    end

    subgraph "Configurations"
        FSDP_CFG["accelerate_fsdp_8b.yaml"]
        DS_CFG["accelerate_zero3_8b.yaml"]
    end

    ACC -- "reads" --> FSDP_CFG
    ACC -- "reads" --> DS_CFG
    ACC -- "executes" --> SFT_PY
    SFT_PY -- "initializes" --> ACCL
    ACCL -- "wraps" --> MDL
```
Sources: [moss_tts_delay/finetuning/sft.py:250-300](), [moss_tts_delay/finetuning/configs/accelerate_fsdp_8b.yaml:1-20](), [moss_tts_delay/finetuning/configs/accelerate_zero3_8b.yaml:1-15]()

## Key Training Features

### Channelwise Loss Weighting
The `MossTTSDelayModel` predicts a text token and multiple RVQ audio tokens simultaneously. Since lower RVQ layers (e.g., VQ0, VQ1) contain more acoustic information than higher layers, the trainer supports weighting their contribution to the total loss.

The `--channelwise-loss-weight` argument accepts:
*   Two values: `(text_weight, total_audio_weight)`, where the audio weight is distributed evenly.
*   `n_vq + 1` values: Specific weights for `(text, vq0, vq1, ..., vqN)`.

Example: `--channelwise-loss-weight 1,32` assigns a weight of 1 to text and 32/N to each audio head.

Sources: [moss_tts_delay/finetuning/sft.py:131-140](), [moss_tts_delay/finetuning/README.md:163-178]()

### Loss Masking
The `MossTTSSFTDataset` creates a `loss_mask` to ensure the model is only penalized for predicting the assistant's response (audio codes), not the user's prompt (text/reference instructions). This is achieved by:
1.  Calculating the `prompt_length` using the processor in `generation` mode.
2.  Setting the `loss_mask` to `True` only for indices starting from `prompt_length - 1`.

Sources: [moss_tts_delay/finetuning/dataset.py:150-160]()

### Checkpoint Saving
Checkpoints are saved using the `Accelerator` object. The process involves:
1.  Waiting for all processes to reach the sync point.
2.  Unwrapping the model from FSDP/DeepSpeed wrappers.
3.  Saving the state dict and copying essential inference files (e.g., `modeling_moss_tts.py`, `tokenizer.json`) to the output directory to ensure the checkpoint is standalone.

Sources: [moss_tts_delay/finetuning/sft.py:400-450](), [moss_tts_delay/finetuning/sft.py:56-73]()

---

# Page: MossTTSLocal Fine-tuning

# MossTTSLocal Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_delay/finetuning/sft.py](moss_tts_delay/finetuning/sft.py)
- [moss_tts_local/finetuning/README.md](moss_tts_local/finetuning/README.md)
- [moss_tts_local/finetuning/README_zh.md](moss_tts_local/finetuning/README_zh.md)
- [moss_tts_local/finetuning/dataset.py](moss_tts_local/finetuning/dataset.py)
- [moss_tts_local/finetuning/prepare_data.py](moss_tts_local/finetuning/prepare_data.py)
- [moss_tts_local/finetuning/sft.py](moss_tts_local/finetuning/sft.py)
- [pyproject.toml](pyproject.toml)

</details>



The MossTTSLocal (1.7B) fine-tuning pipeline provides a Supervised Fine-Tuning (SFT) workflow designed for high-efficiency speech synthesis tasks. This pipeline supports diverse tasks including zero-shot voice cloning, multi-speaker dialogue (MOSS-TTSD), instruction-driven voice design (MOSS-VoiceGenerator), and sound effect generation (MOSS-SoundEffect). The architecture utilizes a Global Transformer (Qwen3-1.7B) combined with a Local Transformer to handle time-synchronous RVQ blocks [moss_tts_local/finetuning/README.md:1-9]().

## Data Preparation Pipeline

Before training, raw audio must be converted into discrete tokens (audio codes) using the `MOSS-Audio-Tokenizer`. The `prepare_data.py` script automates this by extracting target audio codes and reference audio codes into a JSONL format suitable for teacher-forcing [moss_tts_local/finetuning/prepare_data.py:39-41]().

### Input JSONL Format
The pipeline expects a JSONL file where each record contains an `audio` path (the target) and task-specific metadata [moss_tts_local/finetuning/README.md:31-35]().

| Task | Required Fields | Description |
| :--- | :--- | :--- |
| **MOSS-TTS** | `audio`, `text`, `language` | Standard TTS pairs. |
| **Voice Cloning** | `audio`, `text`, `ref_audio` | Reference audio for zero-shot cloning. |
| **MOSS-TTSD** | `audio`, `text`, `reference` | `reference` is a list of paths or `null` for multi-speaker. |
| **MOSS-SoundEffect**| `audio`, `ambient_sound` | Natural language description of sound. |
| **MOSS-VoiceGenerator**| `audio`, `text`, `instruction` | Detailed voice style instructions. |

### Distributed Preprocessing
For large datasets, `prepare_data.py` supports multi-GPU sharding via `accelerate launch`. It splits the input JSONL into $N$ shards, where $N$ is the world size, and each rank processes and saves its own shard [moss_tts_local/finetuning/prepare_data.py:158-164]().

**Data Flow: From Raw Audio to SFT-Ready JSONL**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input JSONL (raw)"] -- "text/instruction" --> B["prepare_data.py"]
    end

    subgraph "Code Entity Space"
        B -- "calls" --> C["MossTTSDelayProcessor.encode_audios_from_path"]
        C -- "uses" --> D["MossAudioTokenizer"]
        D -- "outputs" --> E["audio_codes (T, n_vq)"]
        E -- "saved to" --> F["JSONL (with_codes)"]
    end

    subgraph "Training Preparation"
        F -- "loaded by" --> G["MossTTSSFTDataset"]
        G -- "calls" --> H["processor.build_user_message"]
        H -- "creates" --> I["Teacher-Forcing Samples"]
    end
```
Sources: [moss_tts_local/finetuning/prepare_data.py:106-110](), [moss_tts_local/finetuning/dataset.py:125-147](), [moss_tts_local/finetuning/README.md:118-130]()

## Training Configuration

The training entry point is `sft.py`, which integrates with the Hugging Face `accelerate` ecosystem for distributed training [moss_tts_local/finetuning/sft.py:84-86]().

### Loss Calculation and Weighting
The model employs a channel-wise loss weighting strategy. Since the architecture predicts multiple RVQ heads (text + audio heads), the `--channelwise-loss-weight` argument allows balancing the importance of text versus acoustic details [moss_tts_local/finetuning/sft.py:131-140]().
* **Default (`1,32`)**: Distributes weight evenly across the text head and all audio heads.
* **Custom**: Can be provided as a list of $n\_vq + 1$ values for fine-grained control.

### Progressive Sequence Dropout
MossTTSLocal models are trained with considerations for variable bitrate. The `MossTTSSFTDataset` class handles the packing of `UserMessage` and `AssistantMessage` into teacher-forcing sequences, ensuring the `loss_mask` correctly identifies the assistant's tokens for optimization [moss_tts_local/finetuning/dataset.py:154-160]().

### Key Hyperparameters
| Parameter | Default | Description |
| :--- | :--- | :--- |
| `--learning-rate` | `1e-5` | Initial LR for AdamW [moss_tts_local/finetuning/sft.py:98](). |
| `--weight-decay` | `0.1` | Regularization factor [moss_tts_local/finetuning/sft.py:99](). |
| `--lr-scheduler-type`| `linear`| Supports `cosine`, `inverse_sqrt`, etc [moss_tts_local/finetuning/sft.py:105](). |
| `--mixed-precision` | `bf16` | Precision mode (no, fp16, bf16) [moss_tts_local/finetuning/sft.py:125](). |

Sources: [moss_tts_local/finetuning/sft.py:98-140](), [moss_tts_local/finetuning/dataset.py:154-160]()

## Distributed Training Options

MossTTSLocal (1.7B) is compatible with several distributed backends depending on hardware availability [moss_tts_local/finetuning/README.md:185-190]().

### 1. Data Parallel (DDP)
The standard approach for single-node multi-GPU setups. It replicates the model across GPUs and synchronizes gradients. Recommended for the 1.7B variant when GPU VRAM is sufficient (e.g., 24GB+ per card) [moss_tts_local/finetuning/README.md:167-172]().

### 2. Fully Sharded Data Parallel (FSDP)
Shards model parameters, gradients, and optimizer states. It is more memory-efficient than DDP. The pipeline includes a specific configuration for 1.7B models (`accelerate_fsdp_1.7b.yaml`) [moss_tts_local/finetuning/README.md:192-197]().

### 3. DeepSpeed ZeRO-3
The most aggressive sharding strategy, suitable for multi-node clusters or very large batch sizes. It requires the `finetune-deepspeed` dependency group [pyproject.toml:37-41]().

**Implementation Bridge: Fine-tuning Components**

```mermaid
classDiagram
    class MossTTSSFTDataset {
        +records: List
        +processor: MossTTSDelayProcessor
        +_pack_record(record)
        +collate_fn(batch)
    }
    class sft_py {
        +main()
        +train_loop()
    }
    class MossTTSDelayModel {
        +forward(input_ids, labels)
    }
    class Accelerator {
        +prepare(model, optimizer, dataloader)
        +backward(loss)
    }

    sft_py --> MossTTSSFTDataset : "instantiates"
    sft_py --> MossTTSDelayModel : "loads"
    sft_py --> Accelerator : "orchestrates"
    MossTTSSFTDataset --> MossTTSDelayProcessor : "uses for build_user_message"
    MossTTSDelayModel --|> torch_nn_Module : "inherits"
```
Sources: [moss_tts_local/finetuning/sft.py:41-43](), [moss_tts_local/finetuning/dataset.py:59-67](), [moss_tts_local/finetuning/README.md:7-9]()

## Execution Workflow

1.  **Installation**: Ensure dependencies from the `finetune` group are installed [pyproject.toml:33-36]().
2.  **Data Extraction**: Run `prepare_data.py` to generate `audio_codes` [moss_tts_local/finetuning/README.md:98-104]().
3.  **Training**: Execute `sft.py` via `accelerate launch`.

Example for 8-GPU DDP training:
```bash
accelerate launch \
    --config_file moss_tts_local/finetuning/configs/accelerate_ddp_8gpu.yaml \
    moss_tts_local/finetuning/sft.py \
    --model-path OpenMOSS-Team/MOSS-TTS-Local-Transformer \
    --train-jsonl 'prepared/train_with_codes.rank*.jsonl' \
    --output-dir output/moss_tts_local_sft_ddp \
    --per-device-batch-size 1 \
    --gradient-accumulation-steps 4 \
    --mixed-precision bf16 \
    --channelwise-loss-weight 1,32 \
    --gradient-checkpointing
```
Sources: [moss_tts_local/finetuning/README.md:172-183](), [moss_tts_local/finetuning/sft.py:87-142]()

---

# Page: MossTTSRealtime Fine-tuning

# MossTTSRealtime Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_realtime/finetuning/README.md](moss_tts_realtime/finetuning/README.md)
- [moss_tts_realtime/finetuning/README_zh.md](moss_tts_realtime/finetuning/README_zh.md)
- [moss_tts_realtime/finetuning/dataset.py](moss_tts_realtime/finetuning/dataset.py)
- [moss_tts_realtime/finetuning/prepare_data.py](moss_tts_realtime/finetuning/prepare_data.py)
- [moss_tts_realtime/finetuning/sft.py](moss_tts_realtime/finetuning/sft.py)

</details>



This page documents the Supervised Fine-tuning (SFT) pipeline for the `MOSS-TTS-Realtime` architecture. The pipeline is designed to handle streaming-specific data formats, including multi-turn dialogues with hierarchical text-audio structures, and supports large-scale distributed training using FSDP or DeepSpeed ZeRO-3.

## 1. Overview of the SFT Pipeline

The fine-tuning workflow consists of three primary stages: data preparation (audio encoding), dataset assembly, and model training. Unlike standard TTS models, the Realtime variant requires maintaining context across multiple turns while ensuring the audio tokens are correctly aligned with text prompts for low-latency streaming.

### Key Components
- **`prepare_data.py`**: A preprocessing script to pre-extract RVQ (Residual Vector Quantization) audio codes using the `MOSS-Audio-Tokenizer` [moss_tts_realtime/finetuning/README.md:5-5]().
- **`dataset.py`**: Implements `MossTTSRealtimeSFTDataset`, which handles teacher-forcing logic and turn-based masking [moss_tts_realtime/finetuning/dataset.py:62-67]().
- **`sft.py`**: The main training entry point supporting single-GPU, DDP, FSDP, and DeepSpeed [moss_tts_realtime/finetuning/sft.py:7-8]().

Sources: [moss_tts_realtime/finetuning/README.md:1-9](), [moss_tts_realtime/finetuning/dataset.py:14-30](), [moss_tts_realtime/finetuning/sft.py:1-44]()

## 2. Data Preparation and Formats

### 2.1 Input JSONL Format
The pipeline uses a unified `conversations` format. Each record represents a dialogue session where `user` turns provide context and `assistant` turns provide the training target (speech) [moss_tts_realtime/finetuning/README.md:28-31]().

| Field | Description |
| :--- | :--- |
| `id` | Unique identifier for the record. |
| `ref_wav` | Optional path to reference audio for zero-shot voice cloning [moss_tts_realtime/finetuning/README.md:30-30](). |
| `conversations` | List of turns containing `role`, `text`, and `wav` (path to audio) [moss_tts_realtime/finetuning/README.md:30-30](). |

### 2.2 Pre-encoding Audio
To accelerate training, audio files are pre-encoded into discrete RVQ codes using `prepare_data.py`. This script supports multi-GPU parallel processing via `accelerate launch`, where each rank processes a shard of the data [moss_tts_realtime/finetuning/README.md:73-84]().

**Data Flow: From Raw Audio to RVQ Codes**
The following diagram illustrates how raw audio paths are converted into the code-space required for training.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSONL Record"] --> B["'wav' File Path"]
        A --> C["'ref_wav' File Path"]
    end

    subgraph "Code Entity Space"
        B --> D["_load_and_resample()"]
        C --> E["_load_and_resample()"]
        D --> F["_encode_batch_with_codec()"]
        E --> F
        F --> G["MOSS-Audio-Tokenizer (Codec)"]
        G --> H["audio_codes (T, 16)"]
        H --> I["dump_jsonl()"]
    end
    
    style G stroke-width:2px
```
Sources: [moss_tts_realtime/finetuning/prepare_data.py:112-166](), [moss_tts_realtime/finetuning/README.md:53-60]()

## 3. Dataset Implementation

The `MossTTSRealtimeSFTDataset` class transforms pre-encoded JSONL data into tensors. It applies the hierarchical input structure where text and audio codes are interleaved.

### 3.1 Hierarchical Packing Logic
For each turn, the dataset builds `input_ids` and `labels`. Labels are strictly masked (-100) for `user` turns and the BOS token, ensuring the model only learns to predict `assistant` audio codes [moss_tts_realtime/finetuning/dataset.py:113-118]().

- **Channel 0**: Contains text tokens and `<|text_pad|>` tokens [moss_tts_realtime/finetuning/dataset.py:127-133]().
- **Channels 1-16**: Contains audio RVQ codes, with `audio_bos_token` (1025) and `audio_eos_token` (1026) marking boundaries [moss_tts_realtime/finetuning/dataset.py:137-138]().

### 3.2 System Entity Mapping
The following diagram maps the dataset processing functions to the resulting tensor structures.

```mermaid
graph LR
    subgraph "Dataset Logic"
        DS["MossTTSRealtimeSFTDataset"] --> PB["_pack_record()"]
        PB --> BT["_build_turn()"]
    end

    subgraph "Tensor Structure (Code Entities)"
        BT --> ID["input_ids [Seq, 17]"]
        BT --> LB["labels [Seq, 17]"]
        ID --> CH0["Channel 0: Text Tokens"]
        ID --> CH1_16["Channels 1-16: Audio Codes"]
    end

    subgraph "Processor Constants"
        PC["MossTTSRealtimeProcessor"] --> BOS["audio_bos_token (1025)"]
        PC --> EOS["audio_eos_token (1026)"]
        PC --> PAD["audio_channel_pad (1024)"]
    end
```
Sources: [moss_tts_realtime/finetuning/dataset.py:62-164](), [moss_tts_realtime/finetuning/sft.py:41-43]()

## 4. Training Configuration

The training script `sft.py` manages the optimization loop and distributed environment setup.

### 4.1 Execution Modes
| Mode | Command/Config | Use Case |
| :--- | :--- | :--- |
| **Single GPU** | `python sft.py ...` | Debugging or small datasets. |
| **DDP** | `accelerate_ddp_8gpu.yaml` | Standard multi-GPU training [moss_tts_realtime/finetuning/README.md:125-135](). |
| **FSDP** | `accelerate_fsdp_1.7b.yaml` | Sharded parameters/gradients for 1.7B model [moss_tts_realtime/finetuning/README.md:147-157](). |
| **ZeRO-3** | `accelerate_zero3_1.7b.yaml` | Full sharding for multi-node or memory-constrained setups [moss_tts_realtime/finetuning/README.md:162-172](). |

### 4.2 Hyperparameters
The default configuration for the 1.7B model typically uses:
- **Learning Rate**: `1e-5` [moss_tts_realtime/finetuning/sft.py:96-96]()
- **Weight Decay**: `0.1` [moss_tts_realtime/finetuning/sft.py:97-97]()
- **Precision**: `bf16` (recommended for stability) [moss_tts_realtime/finetuning/sft.py:123-123]()
- **Optimizer**: `AdamW` with `beta1=0.9`, `beta2=0.95` [moss_tts_realtime/finetuning/sft.py:98-99]()

Sources: [moss_tts_realtime/finetuning/sft.py:78-130](), [moss_tts_realtime/finetuning/README.md:104-118]()

## 5. Checkpoint Management

When saving checkpoints, the script ensures they are self-contained. It copies the entire `mossttsrealtime` modeling package into each checkpoint directory [moss_tts_realtime/finetuning/sft.py:56-58](). This allows the model to be loaded via `AutoModel.from_pretrained()` without requiring the original repository structure.

The following files are bundled:
- Model weights (`pytorch_model.bin` or sharded variants)
- Tokenizer assets (`vocab.json`, `merges.txt`, etc.) [moss_tts_realtime/finetuning/sft.py:60-68]()
- Processor configuration (`preprocessor_config.json`) [moss_tts_realtime/finetuning/sft.py:70-75]()

Sources: [moss_tts_realtime/finetuning/sft.py:56-75]()

---

# Page: LoRA and Community Fine-tuning

# LoRA and Community Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/norwegian-lora/README.md](community/norwegian-lora/README.md)
- [community/norwegian-lora/run_train.sh](community/norwegian-lora/run_train.sh)
- [community/norwegian-lora/train_lora.py](community/norwegian-lora/train_lora.py)

</details>



This page documents the implementation and usage of Parameter-Efficient Fine-Tuning (PEFT) via Low-Rank Adaptation (LoRA) for the MOSS-TTS family. It specifically focuses on the Norwegian LoRA adapter as a reference implementation for extending MOSS-TTS to new languages and dialects without retraining the full 8B parameter backbone.

## Overview of LoRA for MOSS-TTS

LoRA allows for fine-tuning MOSS-TTS by injecting trainable rank-decomposition matrices into the transformer layers while keeping the pre-trained weights frozen. This significantly reduces VRAM requirements and enables community contributors to share small adapter weights (typically <100MB) rather than full model checkpoints.

The reference implementation is provided in the `community/norwegian-lora/` directory, which demonstrates fine-tuning the `OpenMOSS-Team/MOSS-TTS` base model on Norwegian speech data [community/norwegian-lora/README.md:1-22]().

### Key LoRA Configuration
The community-contributed Norwegian adapter uses the following hyperparameters:
*   **Target Modules**: `mlp` (gate_proj, up_proj, down_proj) [community/norwegian-lora/README.md:16]().
*   **Rank (r)**: 16 [community/norwegian-lora/README.md:17]().
*   **Alpha**: 32 [community/norwegian-lora/README.md:18]().
*   **Learning Rate**: 2e-6 with 100 warmup steps [community/norwegian-lora/README.md:20-21]().

## Technical Implementation

The fine-tuning logic is encapsulated in `train_lora.py`, which utilizes the `peft` library alongside `accelerate` for distributed training.

### PEFT Compatibility Patches
Because `MossTTSDelayModel` uses a custom architecture with multiple LM heads and a specific input embedding logic, `train_lora.py` implements two critical monkey-patches to ensure compatibility with the `peft` library:

1.  **Input Embeddings Patch**: PEFT calls `get_input_embeddings()` without arguments to locate the embedding layer. `MossTTSDelayModel.get_input_embeddings` requires `input_ids`. The script patches this to return the language model's embeddings when no IDs are provided [community/norwegian-lora/train_lora.py:155-164]().
2.  **Forward Pass Patch**: To prevent "multiple values for keyword argument" errors when PEFT injects `output_hidden_states`, the `forward` method is wrapped to safely handle these arguments before passing them to the base model [community/norwegian-lora/train_lora.py:174-191]().

### Fine-tuning Data Flow
The following diagram illustrates how the LoRA adapter interacts with the MOSS-TTS backbone during the fine-tuning process.

**LoRA Fine-tuning Architecture**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["MossTTSDataset"] --> B["collate_fn"]
        B --> C["DataLoader"]
    end

    subgraph "Model Initialization"
        D["AutoModel (MOSS-TTS 8B)"] --> E["apply_lora_to_language_backbone"]
        E --> F["get_peft_model"]
        F --> G["PeftModel (Trainable)"]
    end

    subgraph "Training Loop"
        C --> H["Forward Pass"]
        G -- "Frozen Weights" --> H
        G -- "Trainable LoRA Matrices" --> H
        H --> I["Loss Calculation"]
        I --> J["Accelerator.backward()"]
        J --> K["Optimizer.step()"]
    end

    Sources["Sources: community/norwegian-lora/train_lora.py:11-20, 138-172"]
```

## LM Heads Mode Configuration

MOSS-TTS employs 33 distinct LM heads (1 for text/global, 32 for RVQ audio codes). The fine-tuning script provides an `--lm-heads-mode` argument to control which heads are targeted by LoRA [community/norwegian-lora/train_lora.py:81-85]():

| Mode | Description | Target Modules |
| :--- | :--- | :--- |
| `none` | Standard LoRA. Only backbone layers are adapted. | `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj` |
| `audio` | Adapts the backbone plus audio prediction heads (indices 1-32). | Backbone + `lm_heads.1` through `lm_heads.32` |
| `all` | Adapts the backbone and all heads, including the text head (index 0). | Backbone + `lm_heads.0` through `lm_heads.32` |

The `build_lora_target_modules` function dynamically generates these module names based on the selected mode [community/norwegian-lora/train_lora.py:127-135]().

## Training Workflow

The reference training process uses `accelerate` for hardware abstraction and supports automatic fallback between attention implementations (`flash_attention_2` -> `sdpa` -> `default`) to ensure the model loads on various GPU architectures [community/norwegian-lora/train_lora.py:89-111]().

### Execution Example
The `run_train.sh` script provides a production-ready execution command, including environment variables for CUDA memory management and logging [community/norwegian-lora/run_train.sh:4-22]().

```bash
# Example execution from run_train.sh
python train_lora.py \
  --gpu 0 \
  --trainable-lora-modules mlp \
  --lora-r 16 \
  --lora-alpha 32 \
  --lm-heads-mode none \
  --lr 2e-6 \
  --max-train-steps 30000 \
  --output-dir ./checkpoints
```
[community/norwegian-lora/run_train.sh:5-21]()

### Code Entity Mapping
This diagram maps the training concepts to specific classes and functions in the implementation.

**Fine-tuning Entity Map**
```mermaid
graph LR
    subgraph "Core Training Logic"
        main["train_lora.py: main()"]
        load["load_model_with_attention_fallback()"]
        lora_apply["apply_lora_to_language_backbone()"]
    end

    subgraph "External Libraries"
        peft["PEFT: get_peft_model()"]
        accel["Accelerate: Accelerator()"]
    end

    subgraph "MOSS Components"
        model["MossTTSDelayModel"]
        dataset["MossTTSDataset"]
    end

    main --> load
    main --> lora_apply
    lora_apply --> peft
    lora_apply -- "monkey-patch" --> model
    main -- "manages" --> accel
    main -- "iterates" --> dataset

    Sources["Sources: community/norwegian-lora/train_lora.py:89, 138, 155-191"]
```

## Adapter Export and Usage

Once training is complete, the LoRA adapter can be saved and shared independently of the base model. Community members can then load the adapter using the standard `PeftModel.from_pretrained` method.

**Loading a Community Adapter:**
```python
from transformers import AutoModel
from peft import PeftModel

base_model = AutoModel.from_pretrained("OpenMOSS-Team/MOSS-TTS")
model = PeftModel.from_pretrained(base_model, "ToSee-Norway/MOSS-TTS-Norwegian-LoRA")
```
[community/norwegian-lora/README.md:28-34]()

Sources:
* `community/norwegian-lora/README.md`
* `community/norwegian-lora/train_lora.py`
* `community/norwegian-lora/run_train.sh`

---

# Page: Deployment Backends

# Deployment Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [moss_tts_delay/processing_moss_tts_delay_with_codec.py](moss_tts_delay/processing_moss_tts_delay_with_codec.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)
- [scripts/fuse_moss_tts_delay_with_codec.py](scripts/fuse_moss_tts_delay_with_codec.py)

</details>



The MOSS-TTS family supports three primary inference backends designed to cover the spectrum from research and development to high-throughput production serving and edge deployment. While the PyTorch backend serves as the reference implementation for all models, specialized backends like `llama.cpp` and `SGLang` provide significant optimizations for specific hardware and scale requirements.

### Backend Overview

| Backend | Primary Use Case | Key Features | Supported Architectures |
| :--- | :--- | :--- | :--- |
| **PyTorch** | Research, Fine-tuning, Reference | Full feature support, native `transformers` integration | All |
| **llama.cpp** | Edge Deployment, Low VRAM | GGUF quantization, Torch-free, C++ performance | `MossTTSDelay`, `MossTTSLocal` |
| **SGLang** | High-throughput Serving | 3x throughput, fused model/codec, REST API | `MossTTSDelay` |

Sources: [README.md:38-43](), [README.md:106-110]()

---

### Inference Flow and System Architecture

The following diagram illustrates how the different backends bridge the gap between high-level Python processing and low-level execution entities.

**Backend Execution Architecture**
```mermaid
graph TD
    subgraph "Python_Entry_Points"
        A["AutoModel.from_pretrained"]
        B["MossTTSDelayModel"]
        C["MossTTSRealtimeStreamingSession"]
    end

    subgraph "Backends"
        direction TB
        PT["PyTorch (Eager/SDPA/FlashAttn2)"]
        LC["llama.cpp (GGUF + ONNX/TRT)"]
        SG["SGLang (Fused Model + Codec)"]
    end

    subgraph "Code_Entities"
        PT_C["moss_tts_delay/modeling_moss_tts_delay.py"]
        LC_C["moss-tts-llama-cpp CLI"]
        SG_C["scripts/fuse_moss_tts_delay_with_codec.py"]
    end

    A --> PT
    B --> PT
    C --> PT
    
    PT --> PT_C
    LC --> LC_C
    SG --> SG_C
```
Sources: [README.md:106-110](), [moss_tts_delay/modeling_moss_tts_delay.py:1-20](), [scripts/fuse_moss_tts_delay_with_codec.py:24-29]()

---

### 1. llama.cpp (Torch-Free Inference)
The `llama.cpp` backend enables lightweight, PyTorch-free deployment. It utilizes the GGUF format for the LLM backbone and couples it with an ONNX Runtime or TensorRT implementation for the audio tokenizer (Cat). This path is highly optimized for consumer hardware, allowing an 8B model to fit within 8GB of VRAM.

*   **Weight Pipeline**: Uses `extract_weights.py` to decompose the model into backbone, embeddings, and LM heads.
*   **Quantization**: Supports various GGUF formats including `Q4_K_M`, `Q5_K_M`, `Q6_K`, and `Q8_0`.
*   **Bridge**: Implements a C bridge for multi-head decoding required by the delay pattern.

For implementation details, see [llama.cpp Backend](#10.1) and [Weight Conversion and Quantization](#10.2).

Sources: [README.md:38-43](), [README_zh.md:40-45]()

---

### 2. SGLang (High-throughput Serving)
For production environments requiring massive concurrency, MOSS-TTS integrates with SGLang. This backend achieves approximately **3x faster** generation throughput compared to the standard PyTorch implementation.

*   **Fused Architecture**: The `fuse_moss_tts_delay_with_codec.py` script merges the language model and the audio codec into a single computational graph.
*   **Processor**: Uses `MossTTSDelayWithCodecProcessor` to handle the unified token space.
*   **API**: Provides a standard `/generate` REST endpoint accepting JSON payloads.

For setup and API reference, see [SGLang High-throughput Serving](#10.3).

**SGLang Fusing Logic**
```mermaid
graph LR
    subgraph "Source_Components"
        LM["Qwen3 Backbone"]
        CD["Cat Codec"]
    end

    subgraph "Fusing_Process"
        FS["fuse_moss_tts_delay_with_codec.py"]
    end

    subgraph "Deployed_Entity"
        FM["Fused MossTTSDelay Model"]
        PR["MossTTSDelayWithCodecProcessor"]
    end

    LM --> FS
    CD --> FS
    FS --> FM
    FS --> PR
```
Sources: [scripts/fuse_moss_tts_delay_with_codec.py:18-30](), [moss_tts_delay/processing_moss_tts_delay_with_codec.py:14-33]()

---

### 3. PyTorch (Reference Backend)
The PyTorch backend is the primary interface for development. It supports multiple attention backends, including FlashAttention 2, SDPA, and Eager mode, automatically selected based on hardware capabilities.

*   **Key Class**: `MossTTSDelayModel` [moss_tts_delay/modeling_moss_tts_delay.py]().
*   **Streaming**: `MossTTSRealtimeProcessor` [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25]() manages the complex interleaved text/audio token buffers for real-time sessions.

Sources: [README.md:63-67](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-45]()

---

# Page: llama.cpp Backend

# llama.cpp Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [configs/llama_cpp/cpu-only.yaml](configs/llama_cpp/cpu-only.yaml)
- [configs/llama_cpp/default.yaml](configs/llama_cpp/default.yaml)
- [configs/llama_cpp/trt-8gb.yaml](configs/llama_cpp/trt-8gb.yaml)
- [configs/llama_cpp/trt.yaml](configs/llama_cpp/trt.yaml)
- [moss_tts_delay/llama_cpp/README.md](moss_tts_delay/llama_cpp/README.md)
- [moss_tts_delay/llama_cpp/README_zh.md](moss_tts_delay/llama_cpp/README_zh.md)
- [moss_tts_delay/llama_cpp/backbone.py](moss_tts_delay/llama_cpp/backbone.py)
- [moss_tts_delay/llama_cpp/backbone_bridge.c](moss_tts_delay/llama_cpp/backbone_bridge.c)
- [moss_tts_delay/llama_cpp/conversion/README.md](moss_tts_delay/llama_cpp/conversion/README.md)
- [moss_tts_delay/llama_cpp/conversion/README_zh.md](moss_tts_delay/llama_cpp/conversion/README_zh.md)
- [moss_tts_delay/llama_cpp/conversion/extract_weights.py](moss_tts_delay/llama_cpp/conversion/extract_weights.py)
- [moss_tts_delay/llama_cpp/delay_state.py](moss_tts_delay/llama_cpp/delay_state.py)
- [moss_tts_delay/llama_cpp/embedding.py](moss_tts_delay/llama_cpp/embedding.py)
- [moss_tts_delay/llama_cpp/gpu_monitor.py](moss_tts_delay/llama_cpp/gpu_monitor.py)
- [moss_tts_delay/llama_cpp/lm_heads.py](moss_tts_delay/llama_cpp/lm_heads.py)
- [moss_tts_delay/llama_cpp/pipeline.py](moss_tts_delay/llama_cpp/pipeline.py)
- [moss_tts_delay/llama_cpp/sampling.py](moss_tts_delay/llama_cpp/sampling.py)

</details>



The **llama.cpp backend** provides a high-performance, C++ based inference path for the MOSS-TTS-Delay architecture [moss_tts_delay/llama_cpp/README.md:1-9](). It is designed to be **torch-free** or **torch-optional**, allowing for low-latency speech synthesis on both consumer GPUs and CPU-only environments [moss_tts_delay/llama_cpp/README.md:5-11](). By decomposing the model into a GGUF backbone and external NumPy/ONNX components, it achieves significant memory savings and compatibility with the llama.cpp ecosystem [moss_tts_delay/llama_cpp/README.md:186-215]().

## System Architecture and Data Flow

The backend separates the heavy Transformer backbone from the multi-head audio logic. While llama.cpp handles the core attention mechanism and feed-forward blocks, Python-based components (using NumPy or optionally PyTorch) manage the complex delay-pattern state machine and audio-specific LM heads [moss_tts_delay/llama_cpp/pipeline.py:1-10]().

### Inference Pipeline Diagram
This diagram illustrates the transition from text input to audio waveform through the various code entities in the llama.cpp backend.

```mermaid
graph TD
    Input["Text Input"] --> Proc["Tokenizer / Processor"]
    Proc --> Emb["EmbeddingLookup (.npy)"]
    
    subgraph "C++ / llama.cpp Space"
        Emb --> Bridge["backbone_bridge.c"]
        Bridge --> GGUF["LlamaCppBackbone (GGUF)"]
        GGUF --> Hidden["Hidden States (H,)"]
    end
    
    subgraph "Inference Logic Space"
        Hidden --> Heads["LMHeads (Numpy/Torch)"]
        Heads --> Sample["sampling.py (top-k/p)"]
        Sample --> Delay["delay_state.py (State Machine)"]
    end
    
    Delay --> Loop{"EOS reached?"}
    Loop -- "No" --> Emb
    Loop -- "Yes" --> Codes["Audio Codes"]
    
    subgraph "Audio Backend Space"
        Codes --> Decoder["AudioTokenizer (ONNX/TRT)"]
        Decoder --> Wav["Waveform (.wav)"]
    end
```
**Sources:** [moss_tts_delay/llama_cpp/README.md:188-215](), [moss_tts_delay/llama_cpp/pipeline.py:1-10](), [moss_tts_delay/llama_cpp/backbone.py:116-122]()

## Weight Extraction and GGUF Conversion

The MOSS-TTS model is not a standard LLM; it contains 33 separate LM heads (1 text, 32 audio) and 33 embedding tables [moss_tts_delay/llama_cpp/conversion/README.md:72-97](). To use llama.cpp, the weights must be decomposed:

1.  **Extraction**: `extract_weights.py` splits the original HuggingFace model into a standard Qwen3 backbone and separate `.npy` files for heads and embeddings [moss_tts_delay/llama_cpp/conversion/README.md:13-25]().
2.  **Conversion**: The extracted backbone is converted to GGUF using llama.cpp's `convert_hf_to_gguf.py` [moss_tts_delay/llama_cpp/conversion/README.md:99-110]().
3.  **Quantization**: The GGUF file is quantized (e.g., `Q4_K_M`, `Q8_0`) to reduce VRAM footprint [moss_tts_delay/llama_cpp/conversion/README.md:112-125]().

**Sources:** [moss_tts_delay/llama_cpp/conversion/README.md:11-32](), [moss_tts_delay/llama_cpp/conversion/README.md:72-97]()

## The C Bridge

Because MOSS-TTS requires feeding raw embedding vectors (to combine text and multi-head audio tokens) and extracting hidden states (to pass to 33 separate heads), it uses a custom C bridge, `backbone_bridge.c` [moss_tts_delay/llama_cpp/backbone_bridge.c:1-11]().

| Function | Description |
| :--- | :--- |
| `bridge_create` | Initializes the `llama_model` and `llama_context` with custom KV cache and Flash Attention settings [moss_tts_delay/llama_cpp/backbone_bridge.c:30-79](). |
| `bridge_decode_embd` | Feeds a single embedding vector into the transformer at a specific position [moss_tts_delay/llama_cpp/backbone_bridge.c:84-101](). |
| `bridge_decode_embd_batch` | Efficiently processes multiple embeddings during the "prefill" stage [moss_tts_delay/llama_cpp/backbone_bridge.c:108-129](). |
| `bridge_get_embeddings` | Retrieves the hidden state (final RMSNorm output) for a given token index [moss_tts_delay/llama_cpp/backbone_bridge.c:134-137](). |
| `bridge_clear_kv` | Resets the KV cache for new generation sessions [moss_tts_delay/llama_cpp/backbone_bridge.c:161-167](). |

**Sources:** [moss_tts_delay/llama_cpp/backbone_bridge.c:1-177](), [moss_tts_delay/llama_cpp/backbone.py:38-79]()

## Configuration and Runtime Options

The backend is configured via YAML files in `configs/llama_cpp/`. Key settings include the choice of audio backend and the LM head computation method [configs/llama_cpp/default.yaml:1-40]().

### Backend Options
*   **`heads_backend`**:
    *   `numpy`: Runs on CPU, saves ~3GB of VRAM [configs/llama_cpp/trt-8gb.yaml:32-34]().
    *   `torch`: Uses PyTorch for GPU acceleration (~30x faster than NumPy) [moss_tts_delay/llama_cpp/README.md:11]().
*   **`audio_backend`**:
    *   `onnx`: Recommended for general use; uses ONNX Runtime [configs/llama_cpp/default.yaml:30-32]().
    *   `trt`: Maximum performance using NVIDIA TensorRT engines [configs/llama_cpp/trt.yaml:1-30]().
*   **`low_memory`**: When enabled, the pipeline loads/unloads the encoder, backbone, and decoder sequentially to keep peak VRAM below 6GB for 8GB GPUs [moss_tts_delay/llama_cpp/pipeline.py:12-17](), [configs/llama_cpp/trt-8gb.yaml:1-15]().

**Sources:** [configs/llama_cpp/default.yaml:1-71](), [configs/llama_cpp/trt-8gb.yaml:1-69](), [moss_tts_delay/llama_cpp/pipeline.py:12-23]()

## Multi-Head Sampling

Since MOSS-TTS-Delay predicts 33 tokens per step, the sampling logic in `sampling.py` provides NumPy-based implementations of standard LLM sampling techniques [moss_tts_delay/llama_cpp/sampling.py:1-6]().

*   **`apply_top_k` / `apply_top_p`**: Filters logits to the most likely candidates [moss_tts_delay/llama_cpp/sampling.py:13-44]().
*   **`apply_repetition_penalty`**: Penalizes previously generated audio tokens per VQ head to prevent artifacts [moss_tts_delay/llama_cpp/sampling.py:47-84]().
*   **`sample_token`**: The main entry point that orchestrates filtering and multinomial sampling [moss_tts_delay/llama_cpp/sampling.py:104-142]().

**Sources:** [moss_tts_delay/llama_cpp/sampling.py:1-143]()

## Usage and CLI

The primary interface is the `LlamaCppPipeline` class and its associated CLI module [moss_tts_delay/llama_cpp/pipeline.py:129-133]().

### CLI Example
```bash
python -m moss_tts_delay.llama_cpp \
    --config configs/llama_cpp/default.yaml \
    --text "Hello, world!" \
    --reference ref.wav \
    --output output.wav
```
**Sources:** [moss_tts_delay/llama_cpp/README.md:99-124]()

### GPU Monitoring
The backend includes a `GpuMonitor` to track VRAM usage across different stages (prefill, generation, decoding) [moss_tts_delay/llama_cpp/gpu_monitor.py:1-25](). It uses NVML or `nvidia-smi` to report device-level memory deltas [moss_tts_delay/llama_cpp/gpu_monitor.py:61-71]().

**Sources:** [moss_tts_delay/llama_cpp/gpu_monitor.py:129-182]()

---

# Page: Weight Conversion and Quantization

# Weight Conversion and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [moss_tts_delay/llama_cpp/conversion/README.md](moss_tts_delay/llama_cpp/conversion/README.md)
- [moss_tts_delay/llama_cpp/conversion/README_zh.md](moss_tts_delay/llama_cpp/conversion/README_zh.md)
- [moss_tts_delay/llama_cpp/conversion/extract_weights.py](moss_tts_delay/llama_cpp/conversion/extract_weights.py)
- [moss_tts_delay/processing_moss_tts_delay_with_codec.py](moss_tts_delay/processing_moss_tts_delay_with_codec.py)
- [scripts/batch_eval_llama_cpp.py](scripts/batch_eval_llama_cpp.py)
- [scripts/extract_weights_llama_cpp.py](scripts/extract_weights_llama_cpp.py)
- [scripts/fuse_moss_tts_delay_with_codec.py](scripts/fuse_moss_tts_delay_with_codec.py)

</details>



This page documents the pipeline for converting MOSS-TTS models from their native HuggingFace formats into optimized representations for deployment backends like `llama.cpp` and `SGLang`. This includes weight decomposition into modular components, GGUF conversion for C++ inference, and model fusion for high-throughput serving.

## Weight Extraction for llama.cpp

The `llama.cpp` backend requires the MOSS-TTS model (specifically the Delay architecture) to be decomposed into a standard LLM backbone and external audio-specific matrices. This is handled by `extract_weights.py`.

### The Decomposition Process
The extraction script splits the original model into three distinct groups:
1.  **Qwen3 Backbone**: A standalone `Qwen3ForCausalLM` comprising the core transformer blocks.
2.  **Embedding Tables**: Text and audio embedding codebooks saved as `.npy` files.
3.  **LM Heads**: The text prediction head and 32 parallel audio prediction heads saved as `.npy` files.

### Implementation Details
The script `moss_tts_delay/llama_cpp/conversion/extract_weights.py` uses `safetensors` lazy loading to minimize memory overhead during extraction, ensuring peak memory usage is limited to roughly one weight shard (~5 GB) `[moss_tts_delay/llama_cpp/conversion/extract_weights.py:14-15]()`.

#### Tensor Remapping
Tensors are renamed from the `MossTTSDelay` convention to the standard `Qwen3ForCausalLM` convention to ensure compatibility with `llama.cpp`'s conversion tools `[moss_tts_delay/llama_cpp/conversion/extract_weights.py:36-48]()`.

| Original Name | Remapped Name |
| :--- | :--- |
| `language_model.embed_tokens.weight` | `model.embed_tokens.weight` |
| `language_model.layers.N.*` | `model.layers.N.*` |
| `language_model.norm.weight` | `model.norm.weight` |
| `lm_heads.0.weight` | `lm_head.weight` |

### Extraction Workflow Diagram
The following diagram illustrates the data flow from a HuggingFace checkpoint to the extracted components.

**MOSS-TTS Weight Extraction Pipeline**
```mermaid
graph TD
    HF["HuggingFace Checkpoint (MOSS-TTS)"] --> EW["extract_weights.py"]
    
    subgraph "Extracted Groups"
        EW --> QB["qwen3_backbone/"]
        EW --> ET["embeddings/"]
        EW --> LH["lm_heads/"]
    end
    
    QB -->|safetensors| GGUF["convert_hf_to_gguf.py"]
    GGUF --> F16["backbone_f16.gguf"]
    F16 --> LQ["llama-quantize"]
    LQ --> QNT["backbone_q4km.gguf"]
    
    ET --> NPY_E["*.npy files"]
    LH --> NPY_H["*.npy files"]
    
    QNT -.-> LCPP["llama.cpp Backend"]
    NPY_E -.-> LCPP
    NPY_H -.-> LCPP
```
**Sources:** `[moss_tts_delay/llama_cpp/conversion/README.md:19-32]()`, `[moss_tts_delay/llama_cpp/conversion/extract_weights.py:88-95]()`.

## GGUF Conversion and Quantization

Once the backbone is extracted into the `qwen3_backbone/` directory, it is converted to the GGUF format for use in C++ environments.

### Step-by-Step Conversion
1.  **Backbone to GGUF**: Use the `llama.cpp` utility `convert_hf_to_gguf.py`. This step produces a full-precision (f16) GGUF file `[moss_tts_delay/llama_cpp/conversion/README.md:104-108]()`.
2.  **Quantization**: The f16 GGUF is then compressed using `llama-quantize` `[moss_tts_delay/llama_cpp/conversion/README.md:117-121]()`.

### Supported Quantization Formats
The system supports standard `llama.cpp` K-Quants. Recommended formats for MOSS-TTS include:

| Type | Bits Per Weight (BPW) | Approx. Size (8B Model) | Recommendation |
| :--- | :--- | :--- | :--- |
| `Q4_K_M` | 4.91 | ~4.8 GB | Recommended default `[moss_tts_delay/llama_cpp/conversion/README.md:129]()` |
| `Q5_K_M` | 5.69 | ~5.7 GB | Better audio quality `[moss_tts_delay/llama_cpp/conversion/README.md:130]()` |
| `Q6_K` | 6.56 | ~6.6 GB | Near-lossless `[moss_tts_delay/llama_cpp/conversion/README.md:131]()` |
| `Q8_0` | 8.50 | ~8.7 GB | Highest quality `[moss_tts_delay/llama_cpp/conversion/README.md:132]()` |

**Sources:** `[moss_tts_delay/llama_cpp/conversion/README.md:127-132]()`.

## Model Fusion for SGLang

For high-throughput serving, the MOSS-TTS model is "fused" with its codec and specialized processor using the `fuse_moss_tts_delay_with_codec.py` script. This creates a unified model structure compatible with the SGLang serving engine.

### Implementation: `fuse_moss_tts_delay_with_codec.py`
This script performs several critical operations:
*   **Prefix Remapping**: It converts internal model prefixes from `language_model.` to `model.` to match standard transformer implementations `[scripts/fuse_moss_tts_delay_with_codec.py:18-19]()`.
*   **Codec Integration**: It bundles the codec model weights (prefixed with `codec_model.`) into the same safetensors shards as the language model `[scripts/fuse_moss_tts_delay_with_codec.py:20]()`.
*   **Processor Injection**: It copies `processing_moss_tts_delay_with_codec.py` into the output directory and generates a `processor_config.json` `[scripts/fuse_moss_tts_delay_with_codec.py:24-25]()`.

### The Unified Processor
The `MossTTSDelayWithCodecProcessor` class handles the interleaving of text tokens and audio placeholder tokens. It maps specific tokens to their corresponding IDs, such as `audio_start_token`, `audio_end_token`, and `audio_assistant_gen_slot_token` `[moss_tts_delay/processing_moss_tts_delay_with_codec.py:54-66]()`.

### Fusion Architecture Diagram
The diagram below maps the code entities involved in the fusion process to the resulting serving-ready model.

**SGLang Fusion Logic**
```mermaid
graph LR
    subgraph "Source Components"
        L_MOD["language_model.*"]
        C_MOD["codec_model.*"]
        T_CFG["tokenizer_config.json"]
    end

    subgraph "fuse_moss_tts_delay_with_codec.py"
        MAP["_remap_fused_tensor_name()"]
        IDX["load_source_index()"]
        PROC["resolve_processor_token_strings()"]
    end

    subgraph "Fused Output (SGLang Ready)"
        F_MOD["model.* (LM Weights)"]
        F_COD["codec_model.* (Codec Weights)"]
        F_PRC["MossTTSDelayWithCodecProcessor"]
    end

    L_MOD --> MAP
    C_MOD --> MAP
    MAP --> F_MOD
    MAP --> F_COD
    T_CFG --> PROC
    PROC --> F_PRC
```
**Sources:** `[scripts/fuse_moss_tts_delay_with_codec.py:18-20]()`, `[scripts/fuse_moss_tts_delay_with_codec.py:157-175]()`, `[moss_tts_delay/processing_moss_tts_delay_with_codec.py:14-33]()`.

## Technical Summary of Scripts

| Script | Purpose | Key Function/Class |
| :--- | :--- | :--- |
| `extract_weights.py` | Decomposes model for llama.cpp | `extract()` `[moss_tts_delay/llama_cpp/conversion/extract_weights.py:88]()` |
| `fuse_moss_tts_delay_with_codec.py` | Prepares model for SGLang | `main()` `[scripts/fuse_moss_tts_delay_with_codec.py:534]()` |
| `processing_moss_tts_delay_with_codec.py` | Unified text/audio processor | `MossTTSDelayWithCodecProcessor` `[moss_tts_delay/processing_moss_tts_delay_with_codec.py:14]()` |

**Sources:** `[moss_tts_delay/llama_cpp/conversion/extract_weights.py:1-15]()`, `[scripts/fuse_moss_tts_delay_with_codec.py:1-30]()`.

---

# Page: SGLang High-throughput Serving

# SGLang High-throughput Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [moss_tts_delay/processing_moss_tts_delay_with_codec.py](moss_tts_delay/processing_moss_tts_delay_with_codec.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)
- [scripts/fuse_moss_tts_delay_with_codec.py](scripts/fuse_moss_tts_delay_with_codec.py)

</details>



The SGLang serving backend provides a high-performance inference path for the `MossTTSDelay` architecture (used by MOSS-TTS 8B and MOSS-SoundEffect). By fusing the language model backbone with the audio codec and leveraging SGLang's optimized runtime, this backend achieves approximately **3× faster** generation throughput compared to standard PyTorch inference [README.md:40-42]().

## System Architecture and Data Flow

The SGLang serving stack operates by treating the MOSS-TTS model as a unified multimodal entity. This requires a fusion step where the `language_model` (Qwen3 backbone) and the `codec_model` (MOSS-Audio-Tokenizer) are combined into a single set of weights and configuration [scripts/fuse_moss_tts_delay_with_codec.py:18-20]().

### Serving Components Diagram
The following diagram illustrates how the Python entities and serving infrastructure interact during a request.

**High-throughput Serving Infrastructure**
```mermaid
graph TD
    subgraph "Client Space"
        User["User/Application"]
        Payload["JSON Payload"]
    end

    subgraph "SGLang Serving Process"
        API["/generate REST Endpoint"]
        
        subgraph "Model Space"
            FusedModel["Fused MossTTSDelayModel"]
            Backbone["Qwen3 Backbone"]
            Codec["Audio Tokenizer (Cat)"]
            
            FusedModel --> Backbone
            FusedModel --> Codec
        end
        
        Processor["MossTTSDelayWithCodecProcessor"]
    end

    User -->|POST| API
    API --> Payload
    Payload --> Processor
    Processor -->|Tokenized Input| FusedModel
    FusedModel -->|Audio Codes| Processor
    Processor -->|PCM Audio| User
```
Sources: [scripts/fuse_moss_tts_delay_with_codec.py:18-29](), [moss_tts_delay/processing_moss_tts_delay_with_codec.py:14-33]()

## Model Fusion and Preparation

Before serving via SGLang, the model must be prepared using the `fuse_moss_tts_delay_with_codec.py` script. This script performs several critical transformations:

1.  **Prefix Mapping**: It renames weights from `language_model.*` to `model.*` and integrates `codec_model.*` parameters [scripts/fuse_moss_tts_delay_with_codec.py:18-20]().
2.  **Processor Injection**: It bundles `MossTTSDelayWithCodecProcessor` into the output directory, ensuring the serving instance can handle the complex multi-head RVQ tokens [scripts/fuse_moss_tts_delay_with_codec.py:24-29]().
3.  **Config Synthesis**: It merges the LLM configuration with codec-specific parameters like `n_vq` (number of residual vector quantization layers, typically 32) and `downsample_rate` (1920 for 24kHz audio) [moss_tts_delay/processing_moss_tts_delay_with_codec.py:30-32]().

### Code Entity Association: Fusion Pipeline
This diagram bridges the conversion script logic to the resulting deployment artifacts.

**Weight Fusion and Configuration Mapping**
```mermaid
graph LR
    subgraph "Source: scripts/fuse_moss_tts_delay_with_codec.py"
        Load["load_source_index()"]
        Map["resolve_processor_token_strings()"]
        Save["save_file()"]
    end

    subgraph "Deployment Artifacts"
        MConfig["config.json"]
        PConfig["processor_config.json"]
        Weights["model.safetensors"]
        PClass["MossTTSDelayWithCodecProcessor"]
    end

    Load --> Weights
    Map --> PConfig
    Map --> PClass
    Save --> Weights
```
Sources: [scripts/fuse_moss_tts_delay_with_codec.py:157-175](), [scripts/fuse_moss_tts_delay_with_codec.py:195-200]()

## REST API and Payload Format

The SGLang backend exposes a `/generate` endpoint that accepts JSON payloads. The `MossTTSDelayWithCodecProcessor` handles the conversion between raw text/audio and the unified token format [moss_tts_delay/processing_moss_tts_delay_with_codec.py:74-83]().

### Request Structure
The processor expects a specific text format that includes role indicators and placeholders for audio tokens.

| Field | Type | Description |
| :--- | :--- | :--- |
| `text` | `str` | Input text formatted with `<|im_start|>user` and `<|im_end|>` tags [moss_tts_delay/processing_moss_tts_delay_with_codec.py:86-93](). |
| `audios` | `np.ndarray` | (Optional) Reference audio for zero-shot voice cloning [moss_tts_delay/processing_moss_tts_delay_with_codec.py:81-83](). |
| `sampling_params` | `dict` | Parameters including `audio_temperature`, `audio_top_p`, and `audio_top_k`. |

### Processing Logic
When a request is received, the `MossTTSDelayWithCodecProcessor.__call__` method:
1.  Wraps text in chat templates if not already formatted [moss_tts_delay/processing_moss_tts_delay_with_codec.py:86-87]().
2.  Normalizes reference audio loudness [moss_tts_delay/processing_moss_tts_delay_with_codec.py:124]().
3.  Inserts `<|audio_start_token|>` and `<|audio_user_slot_token|>` into the token stream to represent the reference audio codes [moss_tts_delay/processing_moss_tts_delay_with_codec.py:127-140]().

Sources: [moss_tts_delay/processing_moss_tts_delay_with_codec.py:74-144]()

## Performance Characteristics

The SGLang backend is optimized for the `MossTTSDelay` architecture's specific requirements:

*   **Multi-head Parallel Prediction**: SGLang handles the 32-head RVQ output structure efficiently, allowing simultaneous prediction of multiple audio codebooks [moss_tts_delay/processing_moss_tts_delay_with_codec.py:30]().
*   **Throughput**: By utilizing SGLang's continuous batching and PagedAttention, the system achieves a 3× speedup over the standard PyTorch `generate()` loop [README.md:40-42]().
*   **Memory Efficiency**: The fusion process ensures that only one model instance is loaded into VRAM, despite the logical separation of LLM and Codec [scripts/fuse_moss_tts_delay_with_codec.py:18-20]().

Sources: [README.md:40-42](), [moss_tts_delay/processing_moss_tts_delay_with_codec.py:30-33]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/llama_cpp/conversion/README.md](moss_tts_delay/llama_cpp/conversion/README.md)
- [moss_tts_delay/llama_cpp/conversion/README_zh.md](moss_tts_delay/llama_cpp/conversion/README_zh.md)
- [moss_tts_delay/llama_cpp/conversion/extract_weights.py](moss_tts_delay/llama_cpp/conversion/extract_weights.py)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



This page provides definitions for codebase-specific terms, architectural patterns, and domain concepts used throughout the MOSS-TTS project.

## Core Architectural Terms

### Delay Pattern (MossTTSDelay)
An architectural approach where a single Transformer backbone predicts multiple Residual Vector Quantization (RVQ) codebooks using a time-shifted scheduling mechanism. In this pattern, prediction heads for subsequent codebooks are delayed by one or more time steps relative to the previous codebook, allowing the model to capture hierarchical dependencies within a single forward pass [docs/moss_tts_model_card.md:42-45](). It is the primary architecture for `MOSS-TTS-8B`, `MOSS-TTSD`, and `MOSS-SoundEffect` [docs/moss_tts_model_card.md:67-67]().

### Local Transformer (MossTTSLocal)
A hierarchical architecture consisting of a **Global Transformer** (Temporal backbone) and a **Local Transformer** (Depth backbone) [moss_tts_local/README.md:11-17](). Unlike the Delay Pattern, it performs **Time-Synchronous Generation**, predicting all RVQ tokens for a specific frame at once in each time step [moss_tts_local/README.md:13-13](). It supports variable bitrate synthesis through Progressive Sequence Dropout [moss_tts_local/README.md:37-39]().

### Cat (Causal Audio Tokenizer)
The unified discrete audio interface used across the entire MOSS-TTS family. It is a 1.6B parameter model with a 32-layer RVQ that compresses 24kHz audio into a 12.5Hz token stream [README.md:72-75](). It provides the underlying discrete tokens that the LLM backbones predict [moss_tts_local/README.md:18-18]().

### Real-time Architecture (MossTTSRealtime)
A specialized design for voice agents that models multi-turn context by using both historical text and user audio acoustic information [README.md:95-95](). It utilizes KV cache reuse and incremental synthesis to achieve low Time To First Byte (TTFB) latencies (~180ms) [README.md:95-95]().

### RVQ (Residual Vector Quantization)
A quantization technique used by the audio tokenizer to represent continuous audio signals as multiple layers of discrete tokens. MOSS-TTS models typically handle 16 to 32 RVQ layers (codebooks) [moss_tts_local/README.md:32-32](), [docs/moss_ttsd_model_card.md:40-40]().

---
**Sources:** [docs/moss_tts_model_card.md:42-67](), [moss_tts_local/README.md:11-39](), [README.md:72-95](), [docs/moss_ttsd_model_card.md:40-40]()

## Code Entity Mapping

The following diagram maps high-level system concepts to specific classes and files within the codebase.

**System to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input/Prompt"]
        B["Audio Stream"]
        C["Model Backbone"]
    end

    subgraph "Code Entity Space"
        A --> D["UserMessage Class"]
        A --> E["MossTTSDelayProcessor"]
        B --> F["AudioStreamDecoder"]
        B --> G["MossTTSRealtimeStreamingSession"]
        C --> H["MossTTSDelayModel"]
        C --> I["MossTTSLocalTransformer"]
    end

    D -- "Defined in" --> D1["moss_tts_local/processing_moss_tts.py"]
    E -- "Defined in" --> E1["moss_tts_local/processing_moss_tts.py"]
    F -- "Defined in" --> F1["moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py"]
    G -- "Defined in" --> G1["moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py"]
    H -- "Implements Delay Pattern" --> H1["moss_tts_delay/modeling_moss_tts.py"]
    I -- "Implements Local Pattern" --> I1["moss_tts_local/modeling_moss_tts.py"]
```
**Sources:** [moss_tts_local/processing_moss_tts.py:54-148](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-35](), [moss_tts_local/modeling_moss_tts.py:178-178]()

## Domain-Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Zero-shot Voice Cloning** | Synthesizing speech in a target voice using only a 3-10s reference clip without fine-tuning. | [docs/moss_tts_model_card.md:25-25]() |
| **Code-switching** | Mixing multiple languages (e.g., Chinese and English) within a single generated sentence. | [docs/moss_tts_model_card.md:34-34]() |
| **GGUF** | A binary file format used by `llama.cpp` for efficient inference and quantization. | [moss_tts_delay/llama_cpp/conversion/README.md:1-5]() |
| **TTFB** | Time To First Byte; the latency from sending text to receiving the first chunk of audio. | [README.md:95-95]() |
| **Progressive Sequence Dropout** | A training technique for `MossTTSLocal` where RVQ layers are randomly discarded to enable variable bitrate inference. | [moss_tts_local/README.md:37-44]() |
| **Streaming Session** | An object managing state (KV cache, buffers) for continuous incremental audio generation. | [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:24-24]() |

---
**Sources:** [docs/moss_tts_model_card.md:25-34](), [moss_tts_delay/llama_cpp/conversion/README.md:1-5](), [README.md:95-95](), [moss_tts_local/README.md:37-44]()

## Data Flow: Text to Audio (Streaming)

This diagram illustrates the data transformation from raw text input to PCM audio chunks in the real-time pipeline.

**Streaming Data Flow**
```mermaid
sequenceDiagram
    participant U as User/LLM
    participant S as MossTTSRealtimeStreamingSession
    participant I as MossTTSRealtimeInference
    participant D as AudioStreamDecoder

    U->>S: push_text("Hello world")
    S->>I: prefill() / step()
    Note over I: Uses KV Cache in DynamicCache
    I->>S: Yields [1, 16] Audio Tokens
    S->>D: push_tokens(tokens)
    D->>D: Decode via AudioTokenizer (Cat)
    D->>S: Yields PCM chunks (float32)
    S->>U: drain() -> Audio samples
```
**Sources:** [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-166](), [moss_tts_realtime/app.py:200-230]()

## Implementation Details

### Message Objects
The codebase uses structured message classes to handle multi-modal inputs:
*   `UserMessage`: Contains `text`, `reference` audio, `instruction`, and metadata like `language` or `tokens` (duration) [moss_tts_local/processing_moss_tts.py:54-62]().
*   `AssistantMessage`: Represents the model's response, containing the generated `audio_codes_list` [moss_tts_local/processing_moss_tts.py:124-133]().

### Inference Backends
1.  **PyTorch**: The native research and development backend [README.md:64-64]().
2.  **llama.cpp**: A C++ implementation using GGUF weights and ONNX audio tokenizers for high-performance, Torch-free deployment [README.md:43-43](), [moss_tts_delay/llama_cpp/conversion/README.md:11-32]().
3.  **SGLang**: A high-throughput serving backend specifically optimized for the `MossTTSDelay` architecture [README.md:40-40]().

---
**Sources:** [moss_tts_local/processing_moss_tts.py:54-133](), [README.md:40-64](), [moss_tts_delay/llama_cpp/conversion/README.md:11-32]()