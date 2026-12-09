<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 2 Getting Started · fetched 2026-12-09 -->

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

