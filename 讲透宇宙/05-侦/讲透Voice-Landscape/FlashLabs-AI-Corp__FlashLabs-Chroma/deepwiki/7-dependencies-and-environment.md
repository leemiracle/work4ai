<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · page 7 Dependencies and Environment · fetched 2026-12-09 -->

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive reference for the software stack, dependency requirements, and environment setup needed to run FlashLabs Chroma 1.0. It covers version requirements, installation order considerations, and the layered architecture of dependencies.

For step-by-step installation instructions, see [Installation](#2.1). For troubleshooting dependency-related issues, see [Troubleshooting](#8).

## Dependency Stack Overview

FlashLabs Chroma 1.0 is built on a layered dependency stack, with each layer serving specific purposes in the model's functionality.

```mermaid
graph TB
    subgraph Application["Application Layer"]
        ChromaModel["chroma/modeling_chroma.py<br/>ChromaForConditionalGeneration"]
        ChromaProcessor["chroma/processing_chroma.py<br/>ChromaProcessor"]
        ChromaConfig["chroma/configuration_chroma.py<br/>ChromaConfig"]
    end
    
    subgraph HFEcosystem["Hugging Face Ecosystem Layer"]
        Transformers["transformers 5.0.0rc0<br/>PretrainedModel, GenerationMixin"]
        Qwen["Qwen2_5OmniForConditionalGeneration<br/>Thinker Component"]
        Mimi["MimiModel<br/>Audio Codec"]
        HFHub["huggingface-hub 1.3.0+<br/>Model Loading & Caching"]
    end
    
    subgraph DLFramework["Deep Learning Framework Layer"]
        PyTorch["torch 2.7.1<br/>Tensor Operations & Autograd"]
        TorchVision["torchvision 0.22.1<br/>Image Processing"]
        TorchAudio["torchaudio 2.7.1<br/>Audio I/O & Transforms"]
    end
    
    subgraph AudioStack["Audio Processing Layer"]
        Librosa["librosa 0.11.0+<br/>Audio Analysis & Feature Extraction"]
        AV["av 14.0.0+<br/>FFmpeg Bindings & Format Support"]
        SoundFile["soundfile 0.13.0+<br/>Audio File I/O"]
        AudioRead["audioread 3.0.0+<br/>Codec Support"]
    end
    
    subgraph Support["Supporting Libraries Layer"]
        NumPy["numpy 2.2.0+<br/>Array Operations"]
        Accelerate["accelerate 1.7.0+<br/>Distributed & Device Mapping"]
        SafeTensors["safetensors 0.5.0+<br/>Model Weight Storage"]
        Pillow["pillow 11.0.0+<br/>Image I/O"]
    end
    
    ChromaModel --> Transformers
    ChromaModel --> Qwen
    ChromaModel --> Mimi
    ChromaModel --> Accelerate
    ChromaModel --> SafeTensors
    
    ChromaProcessor --> Transformers
    ChromaProcessor --> Librosa
    ChromaProcessor --> AV
    ChromaProcessor --> SoundFile
    
    Transformers --> PyTorch
    Transformers --> HFHub
    Qwen --> Transformers
    Mimi --> Transformers
    
    PyTorch --> TorchVision
    PyTorch --> TorchAudio
    
    Librosa --> NumPy
    Librosa --> AudioRead
    AV --> NumPy
    SoundFile --> NumPy
    TorchAudio --> PyTorch
    
    Accelerate --> PyTorch
    SafeTensors --> PyTorch
```

**Dependency Stack Architecture**

Sources: [requirements.txt:1-18](), [README.md:49-69]()

## Complete Dependency List

The following table lists all dependencies with their version requirements and primary purposes:

| Package | Version | Layer | Purpose |
|---------|---------|-------|---------|
| `torch` | 2.7.1 | Framework | Core tensor operations, autograd, neural network primitives |
| `torchvision` | 0.22.1 | Framework | Image processing utilities (required by transformers) |
| `torchaudio` | 2.7.1 | Framework | Audio tensor operations and I/O |
| `transformers` | 5.0.0rc0 | HF Ecosystem | Model loading, tokenization, generation infrastructure |
| `av` | ≥14.0.0 | Audio | FFmpeg bindings for video/audio format support |
| `librosa` | ≥0.11.0 | Audio | Audio analysis, resampling, feature extraction |
| `audioread` | ≥3.0.0 | Audio | Audio codec support backend for librosa |
| `soundfile` | ≥0.13.0 | Audio | Direct audio file reading/writing |
| `pillow` | ≥11.0.0 | Support | Image file I/O |
| `accelerate` | ≥1.7.0 | Support | Device mapping, distributed training |
| `numpy` | ≥2.2.0 | Support | Array operations foundation |
| `safetensors` | ≥0.5.0 | Support | Fast and secure model weight serialization |
| `huggingface-hub` | ≥1.3.0 | Support | Model repository interaction and caching |

Sources: [requirements.txt:1-18]()

## Python Environment Requirements

FlashLabs Chroma 1.0 requires a modern Python environment with GPU support for practical usage.

### Python Version

- **Required:** Python 3.11 or higher
- **Recommended:** Python 3.11
- **Rationale:** Python 3.11 provides performance improvements and is required for compatibility with the dependency versions

### System Requirements

**Hardware:**
- **GPU:** NVIDIA GPU with CUDA support (16GB+ VRAM recommended)
- **RAM:** 32GB+ system RAM recommended for model loading
- **Storage:** 10GB+ for model weights and dependencies

**Software:**
- **CUDA:** 12.6 or compatible version
- **Operating System:** Linux (primary), Windows with WSL2, or macOS (CPU-only)

Sources: [README.md:51-53]()

## Deep Learning Framework Layer

The deep learning framework layer provides the fundamental tensor operations and neural network building blocks.

### PyTorch Core

```mermaid
graph LR
    subgraph PyTorchStack["PyTorch Framework 2.7.1"]
        TorchCore["torch<br/>Core Tensors & Autograd"]
        TorchNN["torch.nn<br/>Neural Network Layers"]
        TorchCUDA["torch.cuda<br/>GPU Operations"]
    end
    
    subgraph Components["Chroma Components"]
        Backbone["ChromaBackboneForCausalLM"]
        Decoder["ChromaDecoderForCausalLM"]
        Embeddings["ChromaAudioEmbedding"]
    end
    
    subgraph Extensions["PyTorch Extensions"]
        TorchVision["torchvision 0.22.1<br/>Image Transforms"]
        TorchAudio["torchaudio 2.7.1<br/>Audio Resampling"]
    end
    
    Backbone --> TorchNN
    Decoder --> TorchNN
    Embeddings --> TorchNN
    
    TorchNN --> TorchCore
    TorchCUDA --> TorchCore
    
    TorchVision --> TorchCore
    TorchAudio --> TorchCore
```

**PyTorch Framework Integration**

**Key Components:**
- **torch 2.7.1:** The core deep learning framework used throughout [chroma/modeling_chroma.py]() for tensor operations, automatic differentiation, and neural network layers
- **torchvision 0.22.1:** Required by `transformers` for image processing capabilities, even though Chroma primarily focuses on audio. Must be installed before `transformers`
- **torchaudio 2.7.1:** Used by [chroma/processing_chroma.py]() for audio resampling operations

**CUDA Requirements:**

The model is designed for GPU execution. CUDA 12.6 is the tested version, though other CUDA 12.x versions may be compatible. The CUDA version must match the PyTorch installation:

```bash
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126
```

Sources: [requirements.txt:2-4](), [README.md:177-179]()

## Transformers Integration

### Hugging Face Transformers

**Version:** 5.0.0rc0 (Release Candidate)

FlashLabs Chroma 1.0 requires a specific release candidate version of the `transformers` library that includes necessary features for the model architecture.

```mermaid
graph TB
    subgraph TransformersCore["transformers 5.0.0rc0"]
        PretrainedModel["PretrainedModel<br/>Base Model Class"]
        GenerationMixin["GenerationMixin<br/>Text Generation"]
        ProcessorMixin["ProcessorMixin<br/>Input Processing"]
        AutoClasses["AutoModelForCausalLM<br/>AutoProcessor"]
    end
    
    subgraph ChromaClasses["Chroma Implementation"]
        ChromaModel["ChromaForConditionalGeneration<br/>Extends PretrainedModel & GenerationMixin"]
        ChromaProc["ChromaProcessor<br/>Extends Qwen2_5OmniProcessor"]
    end
    
    subgraph ExternalModels["External Model Dependencies"]
        QwenThinker["Qwen2_5OmniForConditionalGeneration<br/>Loaded via AutoModel"]
        QwenProcessor["Qwen2_5OmniProcessor<br/>Base for ChromaProcessor"]
        MimiCodec["MimiModel<br/>Loaded via AutoModel"]
    end
    
    ChromaModel --|inherits|--> PretrainedModel
    ChromaModel --|inherits|--> GenerationMixin
    ChromaProc --|inherits|--> QwenProcessor
    
    QwenThinker --> AutoClasses
    QwenProcessor --> ProcessorMixin
    MimiCodec --> AutoClasses
    
    ChromaModel --|uses|--> QwenThinker
    ChromaModel --|uses|--> MimiCodec
    ChromaProc --|uses|--> QwenProcessor
```

**Transformers Library Integration**

**Key Inheritance:**
- `ChromaForConditionalGeneration` extends `PretrainedModel` and `GenerationMixin` from `transformers`, enabling standard Hugging Face model loading patterns
- `ChromaProcessor` extends `Qwen2_5OmniProcessor`, inheriting multimodal processing capabilities

**Why 5.0.0rc0:**
This release candidate includes support for:
- Qwen2.5-Omni model architecture used in the Thinker component
- Enhanced multimodal processing capabilities
- Custom generation logic integration points

### Installation Order Requirement

**Critical:** `transformers` must be installed **after** `torch` and `torchvision`. This is because `transformers` performs environment detection during import to determine available features.

**Problem:** If `torchvision` is not installed when `transformers` is first imported, vision-related features are disabled, causing errors when loading `ChromaProcessor`:

```
TypeError: argument of type 'NoneType' is not iterable
```

**Solution:** Always install in this order:
1. PyTorch stack (`torch`, `torchvision`, `torchaudio`)
2. Transformers library
3. Other dependencies

Sources: [requirements.txt:5](), [README.md:168-180]()

## Audio Processing Stack

FlashLabs Chroma 1.0 uses multiple audio processing libraries, each serving specific purposes in the audio pipeline.

```mermaid
graph TB
    subgraph ProcessorAudio["ChromaProcessor Audio Methods"]
        LoadAudio["load_audio()<br/>chroma/processing_chroma.py"]
        ProcessInputs["__call__()<br/>Process Audio Features"]
    end
    
    subgraph AudioLibs["Audio Processing Libraries"]
        Librosa["librosa 0.11.0+<br/>load(), resample()"]
        AV["av 14.0.0+<br/>av.open(), decode()"]
        SoundFile["soundfile 0.13.0+<br/>read(), write()"]
        AudioRead["audioread 3.0.0+<br/>Backend Codec Support"]
    end
    
    subgraph ThinkerFE["Thinker Feature Extractor"]
        QwenFE["Qwen2_5OmniFeatureExtractor<br/>Audio Feature Processing"]
    end
    
    subgraph Formats["Supported Formats"]
        WAV["WAV Files"]
        MP3["MP3 Files"]
        FLAC["FLAC Files"]
        OGG["OGG Files"]
        URLs["Remote URLs"]
        Base64["Base64 Encoded"]
    end
    
    LoadAudio --> Librosa
    LoadAudio --> AV
    ProcessInputs --> QwenFE
    
    Librosa --> AudioRead
    AV --> Formats
    SoundFile --> Formats
    
    QwenFE --> Librosa
```

**Audio Processing Library Architecture**

### librosa (≥0.11.0)

**Purpose:** Primary audio analysis and manipulation library

**Used For:**
- Audio file loading via `librosa.load()`
- Sample rate resampling via `librosa.resample()`
- Audio feature extraction for the Thinker component

**Key Functions in Code:**
- Referenced in [chroma/processing_chroma.py]() for audio loading and preprocessing
- Used by the `Qwen2_5OmniFeatureExtractor` for audio feature computation

### av (≥14.0.0)

**Purpose:** FFmpeg Python bindings for comprehensive format support

**Used For:**
- Reading audio from various container formats (MP4, MKV, etc.)
- Handling streaming audio from URLs
- Video container audio extraction

**Key Features:**
- Supports a wide range of audio and video codecs through FFmpeg
- Efficient streaming decoding without loading entire files into memory

### soundfile (≥0.13.0)

**Purpose:** Simple and efficient audio file I/O

**Used For:**
- Direct reading/writing of common audio formats
- WAV file operations
- FLAC file support

**Characteristics:**
- Built on libsndfile for efficient audio I/O
- Simpler interface than `librosa` for basic file operations

### audioread (≥3.0.0)

**Purpose:** Backend codec support for librosa

**Used For:**
- Providing additional codec support to `librosa`
- MP3 decoding
- Format compatibility layer

**Note:** Typically used indirectly through `librosa` rather than called directly

Sources: [requirements.txt:8-11]()

## External Model Dependencies

FlashLabs Chroma 1.0 integrates two external pre-trained models as core components. These are loaded dynamically from the Hugging Face Hub.

```mermaid
graph TB
    subgraph ChromaMain["ChromaForConditionalGeneration"]
        MainInit["__init__()<br/>Component Initialization"]
    end
    
    subgraph ExternalComponents["External Pre-trained Models"]
        ThinkerModel["thinker: Qwen2_5OmniForConditionalGeneration<br/>Qwen/Qwen2.5-Omni-3B"]
        CodecModel["codec_model: MimiModel<br/>kyutai/mimi-24k"]
    end
    
    subgraph LoadingMech["Loading Mechanism"]
        AutoModel["AutoModelForCausalLM.from_pretrained()<br/>transformers"]
        HFHub["huggingface_hub<br/>Model Download & Caching"]
    end
    
    subgraph ConfigRefs["Configuration References"]
        ChromaConfig["ChromaConfig"]
        ThinkerConfig["thinker_config<br/>Qwen2_5OmniThinkerConfig"]
        CodecConfig["codec_config<br/>MimiConfig"]
    end
    
    MainInit --> ThinkerModel
    MainInit --> CodecModel
    
    ThinkerModel --> AutoModel
    CodecModel --> AutoModel
    
    AutoModel --> HFHub
    
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> CodecConfig
    
    ThinkerConfig -.configures.-> ThinkerModel
    CodecConfig -.configures.-> CodecModel
```

**External Model Loading Architecture**

### Qwen2.5-Omni-3B (Thinker Component)

**Model ID:** `Qwen/Qwen2.5-Omni-3B`

**Purpose:** The Thinker component processes text and audio context to guide the audio generation process

**Implementation:**
- Loaded as `Qwen2_5OmniForConditionalGeneration` in [chroma/modeling_chroma.py]()
- Configured via `thinker_config` within `ChromaConfig`
- Integrated into the generation pipeline through the 1:2 interleaving pattern

**Configuration:**
- Pre-trained weights are downloaded from Hugging Face Hub on first use
- Cached in `~/.cache/huggingface/hub/` by default
- Configuration stored in `config.thinker_config` section

### Mimi 24kHz Codec

**Model ID:** `kyutai/mimi-24k`

**Purpose:** Audio encoding and decoding with 32 quantization codebooks at 24kHz sampling rate

**Implementation:**
- Loaded as `MimiModel` in [chroma/modeling_chroma.py]()
- Used for encoding input audio into discrete codes
- Used for decoding generated codes back into audio waveforms

**Key Methods:**
- `codec_model.encode(input_values)`: Converts audio waveform to codebook tokens
- `codec_model.decode(audio_codes)`: Converts codebook tokens to audio waveform

**Configuration:**
- Sampling rate: 24kHz
- Number of quantizers: 32
- Configuration stored in `config.codec_config` section

### Loading Process

Both external models are loaded automatically when `ChromaForConditionalGeneration.from_pretrained()` is called:

1. Configuration is parsed from the main model's `config.json`
2. `thinker_config` and `codec_config` contain model IDs or paths
3. `AutoModelForCausalLM.from_pretrained()` loads each component
4. Models are placed on appropriate devices using `device_map` if specified

Sources: [chroma/modeling_chroma.py]() (model initialization), [chroma/configuration_chroma.py]() (config structure)

## Supporting Libraries

Several additional libraries provide essential functionality for model operations, storage, and distributed execution.

### numpy (≥2.2.0)

**Purpose:** Foundation for numerical array operations

**Used By:**
- All audio processing libraries (`librosa`, `av`, `soundfile`)
- PyTorch tensor conversions
- Array manipulation in preprocessing

**Key Role:** NumPy arrays serve as the common interchange format between different libraries

### accelerate (≥1.7.0)

**Purpose:** Simplified device management and distributed training

**Key Features:**
- `device_map="auto"`: Automatic multi-GPU model sharding
- Memory-efficient model loading
- Distributed training infrastructure (not used in inference)

**Usage in Chroma:**
When loading the model with `device_map="auto"`, `accelerate` automatically:
- Distributes model layers across available GPUs
- Minimizes memory usage
- Handles device transfers during forward passes

Example from [README.md:184-191]():
```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",  # Uses accelerate for automatic device mapping
    torch_dtype=torch.bfloat16
)
```

### safetensors (≥0.5.0)

**Purpose:** Fast and secure model weight storage format

**Advantages:**
- Faster loading than pickle-based formats
- Safe against arbitrary code execution
- Memory-mapped loading for large models
- Becoming standard in Hugging Face ecosystem

**Format:** Model weights are stored in `.safetensors` files instead of `.bin` files

### huggingface-hub (≥1.3.0)

**Purpose:** Interaction with Hugging Face Model Hub

**Key Functions:**
- Model downloading and caching
- Authentication for private models
- Repository management

**Integration:**
- Automatically invoked by `from_pretrained()` methods
- Manages local cache at `~/.cache/huggingface/hub/`
- Handles resume downloads and version tracking

### pillow (≥11.0.0)

**Purpose:** Image file I/O and basic processing

**Usage:** Required by `transformers` for image processing capabilities, even though Chroma is primarily audio-focused. The `Qwen2_5OmniProcessor` base class supports images, requiring this dependency.

Sources: [requirements.txt:13-18]()

## Installation Considerations

### Installation Order

The correct installation order prevents dependency detection issues:

```bash
# 1. Install PyTorch stack first
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126

# 2. Install transformers
pip install transformers==5.0.0rc0

# 3. Install remaining dependencies
pip install av>=14.0.0 librosa>=0.11.0 audioread>=3.0.0 soundfile>=0.13.0
pip install pillow>=11.0.0 accelerate>=1.7.0 numpy>=2.2.0 safetensors>=0.5.0 huggingface-hub>=1.3.0
```

**Rationale:**
- `transformers` detects available features during first import
- If `torchvision` is missing during this detection, vision features are disabled
- This causes failures when loading `ChromaProcessor` later

### Using requirements.txt

The provided [requirements.txt:1-18]() lists dependencies in the correct order:

```bash
pip install -r requirements.txt
```

This ensures proper installation sequence automatically.

### Environment Isolation

**Recommended:** Use a conda environment for isolation:

```bash
conda create -n chroma python=3.11 -y
conda activate chroma
pip install -r requirements.txt
```

This prevents conflicts with other Python projects and ensures the correct Python version.

### CUDA Index URL

For GPU support, use the appropriate PyTorch index URL matching your CUDA version:

- **CUDA 12.6:** `--index-url https://download.pytorch.org/whl/cu126`
- **CUDA 12.1:** `--index-url https://download.pytorch.org/whl/cu121`
- **CUDA 11.8:** `--index-url https://download.pytorch.org/whl/cu118`
- **CPU only:** `--index-url https://download.pytorch.org/whl/cpu`

Sources: [README.md:56-69](), [README.md:173-180]()

## Environment Variables

### Hugging Face Cache

By default, model weights are cached in `~/.cache/huggingface/hub/`. This can be customized:

```bash
export HF_HOME=/path/to/cache
export TRANSFORMERS_CACHE=/path/to/cache/transformers
```

### CUDA Settings

```bash
# Specify visible GPUs
export CUDA_VISIBLE_DEVICES=0,1

# Set CUDA memory allocation strategy
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512
```

### Logging

```bash
# Enable transformers logging
export TRANSFORMERS_VERBOSITY=info

# Enable accelerate logging
export ACCELERATE_LOG_LEVEL=info
```

Sources: General Hugging Face and PyTorch documentation patterns

## Version Compatibility Notes

### Transformers 5.0.0rc0

This is a release candidate version, not a stable release. It is required because:
- Stable versions do not include support for Qwen2.5-Omni architecture
- Custom generation features needed by Chroma are only available in this version

**Stability:** While marked as RC, this version is tested and functional for Chroma's use case.

### NumPy 2.x

NumPy 2.2.0+ represents a major version upgrade from NumPy 1.x. Most libraries have been updated for compatibility, but some older packages may have issues.

**Note:** All dependencies listed in [requirements.txt:1-18]() are compatible with NumPy 2.x.

### Minimum vs. Pinned Versions

- **Exact versions** (`==`): Specified for core framework components (`torch`, `torchvision`, `torchaudio`, `transformers`) to ensure consistent behavior
- **Minimum versions** (`>=`): Specified for supporting libraries where newer versions are expected to be compatible

Sources: [requirements.txt:1-18]()

---

