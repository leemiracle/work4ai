<!-- source: DeepWiki mcp.deepwiki.com · repo neonbjb/tortoise-tts · page 4 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tortoise/api.py](tortoise/api.py)
- [tortoise/api_fast.py](tortoise/api_fast.py)
- [tortoise/models/hifigan_decoder.py](tortoise/models/hifigan_decoder.py)
- [tortoise/models/stream_generator.py](tortoise/models/stream_generator.py)
- [tortoise/read_fast.py](tortoise/read_fast.py)

</details>



This document provides a comprehensive reference for the programmatic interfaces of the Tortoise Text-to-Speech (TTS) system. It covers the standard API, optimized API, streaming capabilities, and configuration options for developers integrating Tortoise TTS into their applications.

For information about using Tortoise via command-line tools, see [Command-line Interfaces](#3). For details about the underlying system architecture, see [System Architecture](#6).

## API Architecture Overview

Tortoise TTS provides several API interfaces to accommodate different requirements, from high-quality speech generation to real-time streaming:

```mermaid
graph TD
    subgraph "API Interfaces"
        StandardAPI["TextToSpeech (api.py)"]
        FastAPI["TextToSpeech (api_fast.py)"]
        StreamAPI["tts_stream Method"]
    end
    
    subgraph "Generation Pipeline"
        Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> AR["UnifiedVoice<br>(Autoregressive Model)"]
        Voice["Voice Samples"] --> Conditioning["Conditioning Encoder"]
        Conditioning --> AR
        AR --> Diffusion["DiffusionTts"]
        Diffusion --> Vocoder["UnivNetGenerator/HifiganGenerator"]
        Vocoder --> Audio["Audio Output"]
    end
    
    StandardAPI --> |"Full Pipeline"| Generation
    FastAPI --> |"Optimized Pipeline"| Generation
    StreamAPI --> |"Real-time Generation"| Generation
    
    subgraph "Generation"
        ArGen["Autoregressive Generation"]
        DiffGen["Diffusion Generation"]
        VocoderGen["Vocoder Generation"]
        ArGen --> DiffGen --> VocoderGen
    end
```

Sources: [tortoise/api.py:174-610]()), [tortoise/api_fast.py:173-516]())

## Standard API (api.py)

The primary entry point to Tortoise TTS is the `TextToSpeech` class in `api.py`, which implements the full three-stage generation pipeline.

### Initialization

```python
TextToSpeech(
    autoregressive_batch_size=None,
    models_dir=MODELS_DIR,
    enable_redaction=True, 
    kv_cache=False, 
    use_deepspeed=False, 
    half=False, 
    device=None, 
    tokenizer_vocab_file=None, 
    tokenizer_basic=False
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `autoregressive_batch_size` | `int` | Number of samples per batch. Auto-selected based on available memory if `None`. |
| `models_dir` | `str` | Directory containing model weights. Default is `~/.cache/tortoise/models`. |
| `enable_redaction` | `bool` | When `True`, text in brackets is redacted from speech but still processed. |
| `kv_cache` | `bool` | Whether to use key-value caching for faster inference. |
| `use_deepspeed` | `bool` | Whether to use DeepSpeed for model parallelism and acceleration. |
| `half` | `bool` | Whether to use half-precision (float16) for inference. |
| `device` | `str` | Device to use (`'cuda'`, `'cpu'`, `'mps'`). Auto-selected if `None`. |
| `tokenizer_vocab_file` | `str` | Path to custom tokenizer vocabulary file. |
| `tokenizer_basic` | `bool` | Whether to use basic text cleaning instead of default cleaners. |

Sources: [tortoise/api.py:179-211]()), [tortoise/api.py:211-244]())

### Main Methods

#### tts_with_preset

```python
tts_with_preset(text, preset='fast', **kwargs)
```

Generates speech using predefined parameter combinations for quality/speed tradeoffs.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Text to convert to speech. |
| `preset` | `str` | One of: `'ultra_fast'`, `'fast'`, `'standard'`, `'high_quality'`. |
| `**kwargs` | `dict` | Additional parameters that override preset settings. |

**Returns:** Audio as a PyTorch tensor (shape [1, S] where S is sample length).

Sources: [tortoise/api.py:311-332]())

#### tts

```python
tts(
    text, 
    voice_samples=None, 
    conditioning_latents=None, 
    k=1, 
    verbose=True, 
    use_deterministic_seed=None, 
    return_deterministic_state=False,
    # autoregressive parameters
    num_autoregressive_samples=512, 
    temperature=.8, 
    length_penalty=1, 
    repetition_penalty=2.0, 
    top_p=.8, 
    max_mel_tokens=500,
    # CVVP parameters
    cvvp_amount=.0,
    # diffusion parameters
    diffusion_iterations=100, 
    cond_free=True, 
    cond_free_k=2, 
    diffusion_temperature=1.0,
    **hf_generate_kwargs
)
```

Full method with fine-grained control over the generation process.

**Basic Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Text to be spoken. |
| `voice_samples` | `List[Tensor]` | Reference audio clips for voice cloning. |
| `conditioning_latents` | `Tuple` | Precomputed voice characteristics (alternative to `voice_samples`). |
| `k` | `int` | Number of candidate outputs to generate (best one returned). |
| `verbose` | `bool` | Whether to print progress messages. |
| `use_deterministic_seed` | `int` | Seed for reproducible results. |
| `return_deterministic_state` | `bool` | Whether to return state for reproducibility. |

**Autoregressive Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_autoregressive_samples` | `int` | Number of samples to generate from autoregressive model. |
| `temperature` | `float` | Controls randomness (higher = more diverse). |
| `length_penalty` | `float` | Higher values produce more terse outputs. |
| `repetition_penalty` | `float` | Prevents repeating words/sounds. |
| `top_p` | `float` | Controls diversity via nucleus sampling (0-1). |
| `max_mel_tokens` | `int` | Maximum output length (each unit is 1/20 second). |

**CVVP Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `cvvp_amount` | `float` | Influence of CVVP model in candidate selection (0-1). |

**Diffusion Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `diffusion_iterations` | `int` | Number of refinement steps. More = higher quality but slower. |
| `cond_free` | `bool` | Whether to use conditioning-free diffusion for better realism. |
| `cond_free_k` | `float` | Balance between conditioned and unconditioned signals. |
| `diffusion_temperature` | `float` | Controls noise variance in diffusion process. |

**Returns:** Audio as a PyTorch tensor with shape `[1, S]` for single output or `[k, 1, S]` for multiple outputs.

Sources: [tortoise/api.py:334-597]())

#### get_conditioning_latents

```python
get_conditioning_latents(voice_samples, return_mels=False)
```

Transforms voice samples into conditioning latents that encode voice characteristics.

| Parameter | Type | Description |
|-----------|------|-------------|
| `voice_samples` | `List[Tensor]` | List of reference voice clips (22.05kHz audio tensors). |
| `return_mels` | `bool` | Whether to also return mel spectrograms. |

**Returns:** A tuple of conditioning latents for the autoregressive and diffusion models.

Sources: [tortoise/api.py:258-299]())

#### get_random_conditioning_latents

```python
get_random_conditioning_latents()
```

Generates random voice conditioning when no reference samples are provided.

**Returns:** A tuple of random conditioning latents.

Sources: [tortoise/api.py:301-309]())

### Generation Presets

Tortoise provides predefined parameter combinations for different quality/speed tradeoffs:

| Preset | Description | AR Samples | Diffusion Iterations | Conditioning Free |
|--------|-------------|------------|----------------------|-------------------|
| `ultra_fast` | Fastest generation, lowest quality | 16 | 30 | False |
| `fast` | Good balance of speed and quality | 96 | 80 | True |
| `standard` | High quality, moderate speed | 256 | 200 | True |
| `high_quality` | Highest quality, slowest speed | 256 | 400 | True |

Sources: [tortoise/api.py:324-328]())

## Optimized API (api_fast.py)

The optimized API provides a faster implementation that uses a HiFiGAN vocoder instead of the diffusion model.

```mermaid
graph LR
    Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
    VoiceSamples["Voice Samples"] --> Encoder["Conditioning Encoder"]
    Tokenizer --> AR["UnifiedVoice"]
    Encoder --> AR
    AR --> HiFiGAN["HifiganGenerator"]
    HiFiGAN --> Audio["Audio Output"]
```

Sources: [tortoise/api_fast.py:173-227]())

### Initialization

The constructor has the same parameters as the standard API.

### Main Methods

#### tts_with_preset

```python
tts_with_preset(text, preset='fast', **kwargs)
```

Similar to the standard API, but returns a generator that yields audio frames.

Sources: [tortoise/api_fast.py:261-283]())

#### tts

```python
tts(
    text, 
    voice_samples=None, 
    k=1, 
    verbose=True, 
    use_deterministic_seed=None,
    # autoregressive parameters
    num_autoregressive_samples=512, 
    temperature=.8, 
    length_penalty=1, 
    repetition_penalty=2.0, 
    top_p=.8, 
    max_mel_tokens=500,
    # CVVP parameters
    cvvp_amount=.0,
    **hf_generate_kwargs
)
```

Streamlined version that skips the diffusion step for faster generation.

Sources: [tortoise/api_fast.py:421-503]())

## Streaming API

The streaming API enables real-time audio generation.

```mermaid
graph TD
    subgraph "Streaming Pipeline"
        Input["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> Generator["Stream Generator"]
        Voice["Voice Samples"] --> Conditioning["Conditioning Encoder"]
        Conditioning --> Generator
        Generator --> |"Chunk by Chunk"| HiFiGAN["HifiganGenerator"]
        HiFiGAN --> |"Audio Stream"| Output["Audio Chunks"]
    end
    
    subgraph "Stream Generator Components"
        AR["Autoregressive Model"] 
        StreamLogic["Stream Logic<br>(models/stream_generator.py)"]
        ChunkMgmt["Chunk Management"]
        
        AR --> StreamLogic --> ChunkMgmt
    end
```

Sources: [tortoise/api_fast.py:311-420](), [tortoise/models/stream_generator.py:721-1001]())

### tts_stream Method

```python
tts_stream(
    text, 
    voice_samples=None, 
    conditioning_latents=None, 
    k=1, 
    verbose=True, 
    use_deterministic_seed=None, 
    return_deterministic_state=False, 
    overlap_wav_len=1024, 
    stream_chunk_size=40,
    # autoregressive parameters
    num_autoregressive_samples=512, 
    temperature=.8, 
    length_penalty=1, 
    repetition_penalty=2.0, 
    top_p=.8, 
    max_mel_tokens=500,
    # CVVP parameters
    cvvp_amount=.0,
    # diffusion parameters
    diffusion_iterations=100, 
    cond_free=True, 
    cond_free_k=2, 
    diffusion_temperature=1.0,
    **hf_generate_kwargs
)
```

Streams audio chunks as they're generated for real-time playback.

Additional parameters specific to streaming:

| Parameter | Type | Description |
|-----------|------|-------------|
| `overlap_wav_len` | `int` | Length of audio overlap between chunks for smooth transitions. |
| `stream_chunk_size` | `int` | Size of chunks to generate at a time. |

**Returns:** A generator that yields audio chunks as they're produced.

Sources: [tortoise/api_fast.py:311-420]())

## Common Usage Patterns

### Basic Usage

```python
from tortoise.api import TextToSpeech

# Initialize with default settings
tts = TextToSpeech()

# Generate speech with a preset
audio = tts.tts_with_preset("Hello, world!", preset='fast')
```

### Voice Cloning

```python
from tortoise.api import TextToSpeech
from tortoise.utils.audio import load_audio

# Load reference voice samples
voice_samples = [
    load_audio("sample1.wav", 22050),
    load_audio("sample2.wav", 22050)
]

# Generate speech with the cloned voice
tts = TextToSpeech()
audio = tts.tts("This is my cloned voice.", voice_samples=voice_samples)
```

### Optimized Performance

```python
from tortoise.api import TextToSpeech

# Initialize with performance optimizations
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)

# Generate speech (much faster)
audio = tts.tts_with_preset("This is generated quickly.", preset='fast')
```

### Streaming Generation

```python
from tortoise.api_fast import TextToSpeech

# Initialize the optimized API
tts = TextToSpeech()

# Stream audio chunks
for audio_chunk in tts.tts_stream("This is streaming audio."):
    # Process each chunk (e.g., play it in real-time)
    process_audio_chunk(audio_chunk)
```

Sources: [tortoise/README.md:173-211]())

## Performance Optimization

Tortoise TTS provides several performance optimization options:

```mermaid
graph TD
    subgraph "Optimization Techniques"
        DS["DeepSpeed Integration"] -->|"Model Parallelism"| Performance["Performance Improvement"]
        KV["KV Cache"] -->|"Reduced Computation"| Performance
        FP16["Half Precision (float16)"] -->|"Reduced Memory Usage"| Performance
        Batching["Batch Processing"] -->|"Pipeline Efficiency"| Performance
    end
    
    subgraph "Memory Requirements"
        UltraFast["ultra_fast preset<br>~4GB VRAM"]
        Fast["fast preset<br>~8GB VRAM"]
        Standard["standard preset<br>~10GB VRAM"]
        HighQuality["high_quality preset<br>~12GB+ VRAM"]
    end
    
    Performance -->|"Enables Lower Hardware Requirements"| MemReduction["Memory Reduction"]
    MemReduction --> UltraFast
```

| Technique | Effect | Usage |
|-----------|--------|-------|
| DeepSpeed | Enables model parallelism for faster inference | `use_deepspeed=True` |
| KV Caching | Caches key-value pairs in transformer | `kv_cache=True` |
| Half-Precision | Runs model in float16 | `half=True` |

Combined optimization can significantly reduce memory usage and improve speed:

```python
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
```

Sources: [tortoise/api.py:147-172](), [tortoise/README.md:188-196]())

## Model Loading and Management

Tortoise automatically downloads model weights to `~/.cache/tortoise/models` by default, which can be customized:

```python
tts = TextToSpeech(models_dir="/path/to/models")
```

The following models are loaded:
- `autoregressive.pth`: Autoregressive model for initial token generation
- `diffusion_decoder.pth`: Diffusion model for spectrogram refinement
- `vocoder.pth`: UnivNet vocoder for converting spectrograms to audio
- `clvp2.pth`: CLVP model for candidate scoring
- `cvvp.pth`: CVVP model (loaded only when needed)
- `classifier.pth`: Used for audio classification
- `rlg_auto.pth` and `rlg_diffuser.pth`: Random latent generators for voice generation without samples

Sources: [tortoise/api.py:29-40](), [tortoise/api.py:211-244]())

---

