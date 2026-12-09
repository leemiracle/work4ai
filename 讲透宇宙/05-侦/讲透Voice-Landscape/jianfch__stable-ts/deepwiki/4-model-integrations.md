<!-- source: DeepWiki mcp.deepwiki.com · repo jianfch/stable-ts · page 4 Model Integrations · fetched 2026-12-09 -->

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_compatibility.py](stable_whisper/whisper_compatibility.py)

</details>



This page documents how stable-ts integrates with four different Whisper implementations (vanilla Whisper, Faster-Whisper, Hugging Face Transformers, MLX-Whisper) and generic ASR models. The integration architecture provides a unified interface while leveraging backend-specific optimizations.

## Overview of Model Integration Architecture

Stable-ts supports multiple Whisper backends through a compatibility layer that abstracts differences between implementations. Each backend has a dedicated loader function and integration module:

**Model Integration Architecture**
```mermaid
graph TB
    subgraph User["User Code Space"]
        U[User Application]
    end
    
    subgraph Loaders["Loader Functions"]
        LM["load_model()"]
        LFW["load_faster_whisper()"]
        LHF["load_hf_whisper()"]
        LMLX["load_mlx_whisper()"]
    end
    
    subgraph Compat["whisper_compatibility.py"]
        WC["warn_compatibility_issues()"]
        GT["get_tokenizer()"]
        GVL["get_valid_language()"]
    end
    
    subgraph Integrations["Integration Modules"]
        OW["stable_whisper/whisper_word_level/\noriginal_whisper.py"]
        FW["stable_whisper/whisper_word_level/\nfaster_whisper.py"]
        HF["stable_whisper/whisper_word_level/\nhf_whisper.py"]
        MLX["stable_whisper/whisper_word_level/\nmlx_whisper.py"]
    end
    
    subgraph Backend["Backend Libraries"]
        VW["whisper.model.Whisper"]
        FWM["faster_whisper.WhisperModel"]
        HFP["transformers.Pipeline"]
        MLXM["mlx_whisper"]
    end
    
    subgraph Methods["Unified Interface"]
        TR["transcribe()"]
        AL["align()"]
        ALW["align_words()"]
        REF["refine()"]
        LOC["locate()"]
    end
    
    U --> LM
    U --> LFW
    U --> LHF
    U --> LMLX
    
    LM --> OW
    LFW --> FW
    LHF --> HF
    LMLX --> MLX
    
    OW --> VW
    FW --> FWM
    HF --> HFP
    MLX --> MLXM
    
    OW --> WC
    FW --> WC
    HF --> WC
    MLX --> WC
    
    OW --> TR
    FW --> TR
    HF --> TR
    MLX --> TR
    
    OW --> AL
    FW --> AL
    HF --> AL
    MLX --> AL
    
    OW --> ALW
    FW --> ALW
    HF --> ALW
    MLX --> ALW
    
    OW --> REF
    FW --> REF
    HF --> REF
    MLX --> REF
    
    OW --> LOC
```

Sources: [README.md:88-91](), [README.md:383-396](), [README.md:525-533](), [README.md:552-560](), [stable_whisper/whisper_compatibility.py:1-353]()
</thinking>

## Compatibility Layer

The `whisper_compatibility.py` module provides cross-version and cross-backend compatibility, allowing stable-ts to work with multiple Whisper versions and implementations seamlessly.

**Compatibility Layer Architecture**
```mermaid
graph LR
    subgraph Apps["Application Layer"]
        TC["transcribe()"]
        AL["align()"]
    end
    
    subgraph Compat["whisper_compatibility.py"]
        WCV["warn_compatibility_issues()"]
        GT["get_tokenizer()"]
        GVL["get_valid_language()"]
        IFWP["is_faster_whisper_on_pt()"]
    end
    
    subgraph Constants["Compatibility Constants"]
        CV["_COMPATIBLE_WHISPER_VERSIONS"]
        TP["_TOKENIZER_PARAMS"]
        IWA["IS_WHISPER_AVAILABLE"]
    end
    
    subgraph Backends["Backend Models"]
        W["whisper.model.Whisper"]
        FW["faster_whisper.WhisperModel"]
        HF["transformers.Pipeline"]
    end
    
    TC --> WCV
    AL --> WCV
    TC --> GT
    AL --> GT
    TC --> GVL
    
    WCV --> CV
    GT --> TP
    GT --> IWA
    
    GT --> W
    GT --> FW
    GT --> HF
    
    GVL --> W
    GVL --> FW
```

Key compatibility functions:

| Function | Purpose |
|----------|---------|
| `warn_compatibility_issues()` | Checks installed Whisper version against compatible versions, warns if mismatch detected |
| `get_tokenizer()` | Unified tokenizer creation for both vanilla and Faster-Whisper backends |
| `get_valid_language()` | Validates and normalizes language codes across different backends |
| `is_faster_whisper_on_pt()` | Detects if Faster-Whisper is using PyTorch backend |

The compatibility layer maintains a list of compatible Whisper versions in `_COMPATIBLE_WHISPER_VERSIONS` [stable_whisper/whisper_compatibility.py:11-21](). When an incompatible version is detected, `warn_compatibility_issues()` alerts the user [stable_whisper/whisper_compatibility.py:246-274]().

Sources: [stable_whisper/whisper_compatibility.py:1-353]()

## Integration Methods

Stable-ts uses two primary approaches to integrate with different Whisper backends:

**Integration Approach by Backend**
```mermaid
graph TB
    subgraph VanillaFW["Vanilla & Faster-Whisper"]
        VFM["Model Instance"]
        MM["modify_model()"]
        PATCH["Direct Method Patching"]
    end
    
    subgraph HFMLX["HF & MLX"]
        HFM["Model Instance"]
        WC["Wrapper Class"]
        WRAP["WhisperHF / WhisperMLX"]
    end
    
    VFM --> MM
    MM --> PATCH
    PATCH --> METHODS1["transcribe(), align(),\nalign_words(), refine()"]
    
    HFM --> WC
    WC --> WRAP
    WRAP --> METHODS2["transcribe(), align(),\nalign_words(), refine()"]
```

### Direct Patching (Vanilla & Faster-Whisper)

The `modify_model()` function adds enhanced methods directly to vanilla Whisper and Faster-Whisper model instances. This approach preserves the original model object while extending its capabilities.

### Wrapper Classes (HF & MLX)

`WhisperHF` and `WhisperMLX` wrapper classes encapsulate their respective backend models and provide the unified interface. These wrappers delegate core inference to the underlying model while adding stable-ts enhancements.

Sources: [README.md:88-91](), [README.md:383-396](), [README.md:525-533](), [README.md:552-560]()

## Original Whisper Integration

The vanilla Whisper integration uses `modify_model()` to patch the official OpenAI Whisper implementation with enhanced methods for timestamp stability.

### Loading Function: `load_model()`

**Function Flow: load_model()**
```mermaid
graph LR
    LM["load_model()"]
    WLM["whisper.load_model()"]
    WCI["warn_compatibility_issues()"]
    MM["modify_model()"]
    ENH["Enhanced Model"]
    
    LM --> WLM
    LM --> WCI
    WLM --> MM
    MM --> ENH
    ENH --> TR["transcribe()"]
    ENH --> TS["transcribe_stable()"]
    ENH --> TM["transcribe_minimal()"]
    ENH --> AL["align()"]
    ENH --> ALW["align_words()"]
    ENH --> REF["refine()"]
    ENH --> LOC["locate()"]
```

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | required | Model size: 'tiny', 'base', 'small', 'medium', 'large-v1', 'large-v2', 'large-v3' |
| `device` | str/torch.device | None | PyTorch device for model |
| `download_root` | str | "~/.cache/whisper" | Model download location |
| `in_memory` | bool | False | Preload weights to host memory |
| `cpu_preload` | bool | True | Load to CPU first to reduce GPU memory spike |
| `dq` | bool | False | Apply Dynamic Quantization (CPU only) |
| `engine` | str | None | Dynamic Quantization engine |

### Enhanced Methods

After loading, the model instance has these stable-ts methods added:

- `transcribe()` - Full transcription with timestamp stabilization [README.md:140-297]()
- `transcribe_stable()` - Alias for `transcribe()` with stable-ts enhancements
- `transcribe_minimal()` - Uses original Whisper transcribe with pre/post-processing [README.md:299-377]()
- `align()` - Align text with audio at word-level [README.md:904-1039]()
- `align_words()` - Faster alignment within segment boundaries [README.md:1041-1146]()
- `refine()` - Iteratively improve existing timestamps [README.md:1198-1274]()
- `locate()` - Find specific words in audio without full transcription [README.md:1959-2057]()

### Usage Example

```python
import stable_whisper

# Load model with CPU preload and dynamic quantization
model = stable_whisper.load_model('base', cpu_preload=True, dq=True)

# Full transcription with stability enhancements
result = model.transcribe('audio.mp3', vad=True)

# Alignment of known text
result = model.align('audio.mp3', 'Hello world', language='en')

# Refinement of existing timestamps
model.refine('audio.mp3', result)
```

Sources: [README.md:88-137](), [README.md:140-297](), [README.md:299-377]()

## Faster-Whisper Integration

Faster-Whisper uses CTranslate2 for 2-3x performance improvements. Stable-ts patches Faster-Whisper models similarly to vanilla Whisper using `modify_model()`.

### Loading Function: `load_faster_whisper()`

**Function Flow: load_faster_whisper()**
```mermaid
graph LR
    LFW["load_faster_whisper()"]
    FWWM["faster_whisper.WhisperModel()"]
    MM["modify_model()"]
    ENH["Enhanced FW Model"]
    
    LFW --> FWWM
    FWWM --> MM
    MM --> ENH
    ENH --> TR["transcribe()"]
    ENH --> TRS["transcribe_stable()"]
    ENH --> AL["align()"]
    ENH --> ALW["align_words()"]
    ENH --> REF["refine()"]
```

### Installation

```bash
pip install -U stable-ts[fw]
```

### Usage

```python
import stable_whisper

# Load Faster-Whisper model
model = stable_whisper.load_faster_whisper('base')

# Standard transcription
result = model.transcribe('audio.mp3')

# Batched transcription for higher throughput
result = model.transcribe('audio.mp3', batch_size=16)

# For versions < 2.18.0, use transcribe_stable()
result = model.transcribe_stable('audio.mp3')
```

### Command Line

```bash
stable-ts audio.mp3 -o audio.srt -fw
```

### Key Differences from Vanilla

| Aspect | Behavior |
|--------|----------|
| Performance | 2-3x faster transcription |
| Memory | Lower memory usage |
| Refinement | Significantly slower than vanilla |
| Backend | CTranslate2 (CPU/GPU) |
| Batching | Supports `BatchedInferencePipeline` with `batch_size` parameter |

### Backend-Specific Features

Faster-Whisper supports batched inference through `BatchedInferencePipeline`, which processes multiple audio segments in parallel. This is enabled by passing `batch_size` parameter to `transcribe()`:

```python
# Process 16 segments at once
result = model.transcribe('audio.mp3', batch_size=16)
```

Sources: [README.md:380-517](), [README.md:409-428]()

## Hugging Face Integration

The Hugging Face integration wraps `transformers.AutomaticSpeechRecognitionPipeline` in a `WhisperHF` class to provide up to 9x faster transcription while maintaining stable-ts functionality.

### Loading Function: `load_hf_whisper()`

**Function Flow: load_hf_whisper()**
```mermaid
graph LR
    LHF["load_hf_whisper()"]
    PL["pipeline('automatic-speech-recognition')"]
    WHF["WhisperHF wrapper"]
    ENH["Enhanced HF Model"]
    
    LHF --> PL
    PL --> WHF
    WHF --> ENH
    ENH --> TR["transcribe()"]
    ENH --> AL["align()"]
    ENH --> ALW["align_words()"]
    ENH --> REF["refine()"]
```

### WhisperHF Wrapper Class

The `WhisperHF` class wraps the Hugging Face pipeline and provides the unified interface:

```python
class WhisperHF:
    def __init__(self, pipeline, ...)
    def transcribe(self, audio, ...)  # Delegates to pipeline
    def align(self, audio, text, ...)
    def align_words(self, audio, result, ...)
    def refine(self, audio, result, ...)
```

### Installation

```bash
pip install -U stable-ts[hf]
```

### Usage

```python
import stable_whisper

# Load default HF model
model = stable_whisper.load_hf_whisper('base')

# Load specific HF model identifier
model = stable_whisper.load_hf_whisper('openai/whisper-base.en')

# Use with pipeline_kwargs for custom configuration
model = stable_whisper.load_hf_whisper(
    'base',
    pipeline_kwargs={'device': 0, 'torch_dtype': 'float16'}
)

# Transcribe
result = model.transcribe('audio.mp3')
```

### Command Line

```bash
stable-ts audio.mp3 -o audio.srt -hw
```

### Key Features

| Aspect | Details |
|--------|---------|
| Performance | Up to 9x faster than vanilla Whisper |
| Backend | PyTorch with optimized transformers pipeline |
| Model Support | All Whisper models on Hugging Face Hub |
| Configuration | Supports `pipeline_kwargs` for custom setup |

Sources: [README.md:522-546]()

## MLX Integration

MLX-Whisper is optimized for Apple Silicon (M1/M2/M3) devices. The `WhisperMLX` wrapper class provides stable-ts functionality with MLX backend optimizations.

### Loading Function: `load_mlx_whisper()`

**Function Flow: load_mlx_whisper()**
```mermaid
graph LR
    LMLX["load_mlx_whisper()"]
    MLX["mlx_whisper.load_model()"]
    WMLX["WhisperMLX wrapper"]
    ENH["Enhanced MLX Model"]
    
    LMLX --> MLX
    MLX --> WMLX
    WMLX --> ENH
    ENH --> TR["transcribe()"]
    ENH --> AL["align()"]
    ENH --> ALW["align_words()"]
    ENH --> REF["refine()"]
```

### WhisperMLX Wrapper Class

The `WhisperMLX` class wraps the MLX model and provides the unified interface:

```python
class WhisperMLX:
    def __init__(self, model, ...)
    def transcribe(self, audio, ...)  # Delegates to mlx_whisper
    def align(self, audio, text, ...)
    def align_words(self, audio, result, ...)
    def refine(self, audio, result, ...)
```

### Installation

```bash
pip install -U stable-ts[mlx]
```

### Usage

```python
import stable_whisper

# Load MLX model (requires Apple Silicon)
model = stable_whisper.load_mlx_whisper('base')

# Transcribe with MLX optimizations
result = model.transcribe('audio.mp3')
```

### Command Line

```bash
stable-ts audio.mp3 -o audio.srt -mlx
```

### Key Features

| Aspect | Details |
|--------|---------|
| Hardware | Optimized for Apple Silicon (M1/M2/M3) |
| Backend | MLX framework |
| Performance | Leverages Metal acceleration |
| Memory | Efficient unified memory usage |

Sources: [README.md:550-572]()

## Generic Model Support

The `transcribe_any()` function allows integration with non-Whisper ASR models while still benefiting from stable-ts preprocessing and postprocessing capabilities.

### Function: `transcribe_any()`

**Generic ASR Integration Flow**
```mermaid
graph TB
    subgraph Input["Input Processing"]
        AUD["Audio Input"]
        AL["AudioLoader"]
        PP["Preprocessing"]
    end
    
    subgraph External["External ASR"]
        ASR["inference_func()"]
        RES["Raw Transcription"]
    end
    
    subgraph StableTS["stable-ts Processing"]
        TA["transcribe_any()"]
        ALIGN["Aligner"]
        SUPP["Silence Suppression"]
        REG["Regrouping"]
    end
    
    subgraph Output["Output"]
        WR["WhisperResult"]
    end
    
    AUD --> AL
    AL --> PP
    PP --> ASR
    PP --> TA
    ASR --> RES
    RES --> TA
    TA --> ALIGN
    ALIGN --> SUPP
    SUPP --> REG
    REG --> WR
```

### Integration Requirements

To use `transcribe_any()`, you need:

1. **Inference Function**: A function that takes audio and returns segments with text and timestamps
2. **Format Converter**: Convert ASR output to stable-ts compatible format
3. **Configuration**: Specify language and other parameters

### Usage Example

```python
from stable_whisper import transcribe_any

def my_asr_inference(audio):
    # Your ASR model inference here
    # Return list of dicts with 'text', 'start', 'end'
    return [
        {'text': 'Hello world', 'start': 0.0, 'end': 1.5},
        {'text': 'How are you', 'start': 2.0, 'end': 3.5}
    ]

# Transcribe with preprocessing and postprocessing
result = transcribe_any(
    inference_func=my_asr_inference,
    audio='audio.mp3',
    language='en',
    vad=True,  # Use VAD for silence detection
    regroup=True  # Apply regrouping algorithm
)

# Use all WhisperResult methods
result.to_srt_vtt('output.srt')
```

### Available Preprocessing Options

- Audio denoising (Demucs, DeepFilterNet, noisereduce)
- Voice frequency filtering (200-5000 Hz)
- Silence detection (VAD or non-VAD)

### Available Postprocessing Options

- Silence suppression and timestamp adjustment
- Word-level timestamp alignment (if ASR provides word tokens)
- Regrouping algorithms
- All WhisperResult manipulation methods

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `inference_func` | Callable | Function that performs ASR inference |
| `audio` | str/array | Audio input |
| `language` | str | Language code |
| `vad` | bool/dict | Enable Silero VAD |
| `regroup` | str/bool | Apply regrouping algorithm |
| `suppress_silence` | bool | Adjust timestamps based on silence |

Sources: [README.md:2362-2363]()

## Model Selection Guide

### Feature Comparison Matrix

| Feature | Vanilla Whisper | Faster-Whisper | HF Whisper | MLX Whisper |
|---------|-----------------|----------------|------------|-------------|
| **Performance** | Baseline | 2-3x faster | Up to 9x faster | Optimized for Apple Silicon |
| **Backend** | PyTorch | CTranslate2 | Transformers | MLX |
| **Hardware** | CPU/GPU | CPU/GPU | CPU/GPU | Apple Silicon only |
| **Refinement Speed** | Fast | Significantly slower | Medium | Medium |
| **Memory Usage** | High | Lower | Medium | Optimized (unified) |
| **Batching** | No | Yes (`batch_size`) | Pipeline batching | No |
| **Installation** | `stable-ts` | `stable-ts[fw]` | `stable-ts[hf]` | `stable-ts[mlx]` |
| **Loading Function** | `load_model()` | `load_faster_whisper()` | `load_hf_whisper()` | `load_mlx_whisper()` |
| **Integration Method** | `modify_model()` | `modify_model()` | `WhisperHF` wrapper | `WhisperMLX` wrapper |
| **CLI Flag** | (none/default) | `-fw` | `-hw` | `-mlx` |
| **locate() Support** | ✓ | ✓ | ✓ | ✗ |

### Decision Tree

**Model Backend Selection**
```mermaid
graph TD
    Start["Choose Backend"] --> HW{"Hardware\nType?"}
    
    HW -->|"Apple Silicon\nM1/M2/M3"| MLX["MLX Whisper\nload_mlx_whisper()"]
    HW -->|"NVIDIA GPU"| GPU["GPU Options"]
    HW -->|"CPU Only"| CPU["CPU Options"]
    
    GPU --> GPUQ{"Primary\nGoal?"}
    GPUQ -->|"Maximum Speed"| HF["HF Whisper\nload_hf_whisper()\n9x faster"]
    GPUQ -->|"Balance"| FWG["Faster-Whisper\nload_faster_whisper()\n2-3x faster"]
    GPUQ -->|"Need Refinement"| VG["Vanilla Whisper\nload_model()\nBest refinement"]
    
    CPU --> CPUQ{"Memory\nConstraint?"}
    CPUQ -->|"Limited Memory"| FWC["Faster-Whisper\nload_faster_whisper()\nLower memory"]
    CPUQ -->|"Need Speed"| DQ["Vanilla with DQ\nload_model(dq=True)"]
    CPUQ -->|"Need Accuracy"| VC["Vanilla Whisper\nload_model()"]
```

### Backend-Specific Considerations

**Vanilla Whisper**
- Best choice when using `refine()` extensively
- Full feature support including `locate()`
- Highest memory usage
- Use `dq=True` for CPU optimization
- Use `cpu_preload=True` to reduce GPU memory spikes

**Faster-Whisper**
- Best for production transcription workloads
- Supports batched inference (`batch_size` parameter)
- Significantly slower refinement operations
- Lower memory footprint
- CTranslate2 backend provides good CPU performance

**HF Whisper**
- Best for maximum transcription speed
- Leverages transformers optimizations
- Access to all models on Hugging Face Hub
- Supports custom `pipeline_kwargs`
- Good for research and experimentation

**MLX Whisper**
- Only option for Apple Silicon optimization
- Efficient unified memory architecture
- Metal acceleration
- No `locate()` support currently

### Quick Reference Commands

```bash
# Vanilla Whisper
stable-ts audio.mp3 -o output.srt

# Faster-Whisper with batching
stable-ts audio.mp3 -o output.srt -fw --batch_size 16

# HF Whisper
stable-ts audio.mp3 -o output.srt -hw

# MLX Whisper (Apple Silicon)
stable-ts audio.mp3 -o output.srt -mlx
```

Sources: [README.md:88-137](), [README.md:380-517](), [README.md:522-546](), [README.md:550-572]()

## Integration Implementation Details

The stable-ts library implements model integrations by patching or wrapping the original model implementations. This approach allows it to maintain a consistent interface while leveraging the specific features of each backend.

```mermaid
classDiagram
    class WhisperResult {
        +segments: List[Segment]
        +language: str
        +to_srt_vtt()
        +to_ass()
        +to_tsv()
        +to_txt()
        +save_as_json()
    }
    
    class ModelLoader {
        +load_model()
        +load_faster_whisper()
        +load_hf_whisper()
        +load_mlx_whisper()
    }
    
    class TranscriptionEngine {
        +transcribe()
        +align()
        +align_words()
        +refine()
        +locate()
    }
    
    class AudioPreprocessing {
        +denoising
        +voice_isolation
        +vad
    }
    
    class PostProcessing {
        +suppress_silence
        +timestamp_refinement
        +regrouping
    }
    
    ModelLoader --> TranscriptionEngine : creates
    TranscriptionEngine --> AudioPreprocessing : uses
    TranscriptionEngine --> PostProcessing : applies
    TranscriptionEngine --> WhisperResult : produces
```

Each model implementation follows the same general pattern:
1. A loader function that initializes the appropriate model
2. Patching/wrapping the model to add stable-ts specific functionality
3. Implementing the common interface for transcription and post-processing

Sources: [README.md:88-91](), [README.md:374-396](), [README.md:514-536](), [README.md:542-563]()

## Use Cases for Different Model Integrations

Different model integrations are suitable for different use cases:

1. **Original Whisper**: Best for compatibility and when refinement is important
2. **Faster-Whisper**: Best for general performance improvement while maintaining feature parity
3. **HF Whisper**: Best for maximum speed improvement
4. **MLX Whisper**: Best for Apple Silicon devices
5. **Non-Whisper ASR**: Best when you need to use a specialized ASR system but still want timestamp stabilization

When selecting a model integration, consider your specific requirements for:
- Hardware compatibility
- Processing speed
- Memory usage
- Feature compatibility (especially refinement functionality)

Sources: [README.md:88-91](), [README.md:374-396](), [README.md:514-536](), [README.md:542-563](), [README.md:2362-2363]()

---

