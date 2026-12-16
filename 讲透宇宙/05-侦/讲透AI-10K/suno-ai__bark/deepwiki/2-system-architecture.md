<!-- source: DeepWiki mcp.deepwiki.com · repo suno-ai/bark · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bark/generation.py](bark/generation.py)
- [model-card.md](model-card.md)

</details>



This document provides a comprehensive overview of the Bark text-to-audio system architecture, detailing its components, interactions, and implementation. It covers the core generation pipeline, model architecture, and key system components. For specific information about how to use the system, see [User Interfaces](#3).

## Overview

Bark is a transformer-based text-to-audio model consisting of multiple cascaded components that progressively transform text input into high-quality audio output. The system employs a series of specialized models that together form a complete generation pipeline.

```mermaid
flowchart TD
    subgraph "Bark Text-to-Audio System"
        Text["Text Input"] --> TextProc["Text Processing\nNormalization & Tokenization"]
        TextProc --> TextModel["Text Model\n(Text to Semantic)"]
        TextModel --> Semantic["Semantic Tokens"]
        
        Semantic --> CoarseModel["Coarse Model\n(Semantic to Coarse)"]
        CoarseModel --> Coarse["Coarse Tokens"]
        
        Coarse --> FineModel["Fine Model\n(Coarse to Fine)"]
        FineModel --> Fine["Fine Tokens"]
        
        Fine --> CodecDecode["EnCodec Decoder"]
        CodecDecode --> Audio["Audio Output"]
        
        HistoryPrompt["History Prompt\n(Optional Voice Preset)"] -.-> TextModel
        HistoryPrompt -.-> CoarseModel
        HistoryPrompt -.-> FineModel
    end
```

Sources: [bark/generation.py:377-821](), [README.md:18-19](), [model-card.md:9-21]()

## Core Models

Bark uses a cascade of transformer-based models, each specialized for a different stage of the generation process. All models are based on GPT-style transformers with specific adaptations for audio generation.

| Model | Parameters | Attention Type | Input | Output | Vocabulary Size |
|-------|------------|---------------|-------|--------|-----------------|
| Text Model | 80M | Causal | Text tokens | Semantic tokens | 10,000 |
| Coarse Model | 80M | Causal | Semantic tokens | Coarse tokens (first 2 codebooks) | 2 x 1,024 |
| Fine Model | 80M | Non-causal | Coarse tokens | Fine tokens (all 8 codebooks) | 8 x 1,024 |
| EnCodec Decoder | - | - | Fine tokens | Audio waveform | - |

The system uses the following key constants defined in the codebase:

- `SEMANTIC_VOCAB_SIZE = 10_000`
- `CODEBOOK_SIZE = 1024`
- `N_COARSE_CODEBOOKS = 2`
- `N_FINE_CODEBOOKS = 8`
- `SAMPLE_RATE = 24_000`

Sources: [bark/generation.py:42-52](), [model-card.md:22-28]()

## Model Loading and Management

Bark implements an efficient model loading and management system that handles device placement, model caching, and resource optimization.

```mermaid
flowchart TD
    subgraph "Model Management System"
        Load["load_model(model_type)"] --> CheckCache{"Model in\ncache?"}
        CheckCache -->|Yes| GetCached["Return cached model"]
        CheckCache -->|No| Download["Download checkpoint\nif needed"]
        Download --> LoadFromDisk["Load model\nfrom checkpoint"]
        LoadFromDisk --> ConfigureModel["Configure model"]
        ConfigureModel --> CacheModel["Cache model\nglobally"]
        CacheModel --> PlaceDevice["Place on appropriate\ndevice"]
        PlaceDevice --> ReturnModel["Return model"]
        
        Preload["preload_models()"] --> LoadText["Load Text Model"]
        Preload --> LoadCoarse["Load Coarse Model"]
        Preload --> LoadFine["Load Fine Model"]
        Preload --> LoadCodec["Load EnCodec Model"]
    end
```

The system uses global variables to cache models and track their device placement:

```python
# Global model cache
global models
models = {}

# Track model device assignments
global models_devices
models_devices = {}
```

Key functions for model management:
- `load_model()`: Loads a specific model (text, coarse, or fine)
- `load_codec_model()`: Loads the EnCodec model
- `preload_models()`: Preloads all models for the pipeline
- `clean_models()`: Frees models from memory

Resource optimization is handled through environment variables:
- `SUNO_USE_SMALL_MODELS`: Use smaller versions of models (~8GB VRAM)
- `SUNO_OFFLOAD_CPU`: Offload models to CPU when not in use
- `SUNO_ENABLE_MPS`: Enable Apple Metal support

Sources: [bark/generation.py:34-40](), [bark/generation.py:185-330](), [bark/generation.py:91-95]()

## Generation Pipeline

The generation pipeline consists of four distinct stages, each handled by a specialized component:

```mermaid
flowchart LR
    subgraph "Generation Pipeline"
        direction LR
        Text["Text Input"] --> TextToSemantic["generate_text_semantic()"]
        TextToSemantic --> Semantic["Semantic Tokens"]
        Semantic --> SemanticToCoarse["generate_coarse()"]
        SemanticToCoarse --> Coarse["Coarse Tokens"]
        Coarse --> CoarseToFine["generate_fine()"]
        CoarseToFine --> Fine["Fine Tokens"]
        Fine --> FineToAudio["codec_decode()"]
        FineToAudio --> Audio["Audio Output"]
        
        History["History Prompt"] -.-> HistoryLoader["_load_history_prompt()"]
        HistoryLoader -.-> TextToSemantic
        HistoryLoader -.-> SemanticToCoarse
        HistoryLoader -.-> CoarseToFine
    end
```

### Text to Semantic

The first stage converts normalized text into semantic tokens that represent the audio content:

1. Text is normalized using `_normalize_whitespace()`
2. Text is tokenized using a BERT tokenizer
3. The text model generates semantic tokens autoregressively with optional temperature controls
4. Output is a sequence of integers in the range [0, 10000)

Key function: `generate_text_semantic()` [bark/generation.py:377-514]()

### Semantic to Coarse

The second stage converts semantic tokens into coarse audio tokens (first 2 EnCodec codebooks):

1. Semantic tokens are processed to align with audio timing
2. The coarse model generates the first two codebooks of EnCodec tokens autoregressively
3. Output is an array of shape [2, sequence_length] with values in range [0, 1024)

Key function: `generate_coarse()` [bark/generation.py:531-688]()

### Coarse to Fine

The third stage expands the coarse tokens into all eight codebooks required for high-quality audio:

1. Coarse tokens (first 2 codebooks) are used as input
2. The fine model fills in the remaining 6 codebooks using non-causal attention
3. Output is an array of shape [8, sequence_length] with values in range [0, 1024)

Key function: `generate_fine()` [bark/generation.py:691-797]()

### Fine to Audio

The final stage converts the fine tokens into an audio waveform:

1. Fine tokens (all 8 codebooks) are passed to the EnCodec decoder
2. The decoder converts the tokens into a continuous audio waveform
3. Output is a 1D array representing audio samples at 24kHz

Key function: `codec_decode()` [bark/generation.py:800-821]()

Sources: [bark/generation.py:377-821](), [model-card.md:10-21]()

## Voice Customization with History Prompts

The system supports voice customization through "history prompts" that contain pre-generated tokens for a specific voice, style, or acoustic environment.

```mermaid
flowchart TD
    subgraph "History Prompt System"
        Input["History Prompt Input"] --> TypeCheck{"Input Type?"}
        
        TypeCheck -->|"String (.npz file)"| LoadNPZ["Load from NPZ file"]
        TypeCheck -->|"String (preset name)"| LoadPreset["Load from built-in presets"]
        TypeCheck -->|"Dictionary"| ValidateDict["Validate dictionary format"]
        
        LoadNPZ --> Extract["Extract token arrays"]
        LoadPreset --> Extract
        ValidateDict --> Extract
        
        Extract --> SemanticHistory["Semantic history tokens"]
        Extract --> CoarseHistory["Coarse history tokens"]
        Extract --> FineHistory["Fine history tokens"]
        
        SemanticHistory --> TextModel["Text Model"]
        CoarseHistory --> CoarseModel["Coarse Model"]
        FineHistory --> FineModel["Fine Model"]
    end
```

History prompts contain three components:
- `semantic_prompt`: Pre-generated semantic tokens for voice/style
- `coarse_prompt`: Pre-generated coarse tokens (first 2 codebooks)
- `fine_prompt`: Pre-generated fine tokens (all 8 codebooks)

The core function handling history prompts is `_load_history_prompt()` [bark/generation.py:356-374]()

Sources: [bark/generation.py:356-374](), [README.md:130-142]()

## Implementation Details and Optimization

The system includes several optimization techniques to improve generation speed and resource usage:

1. **KV Caching**: Key-value caching for transformer attention to speed up autoregressive generation
   ```python
   logits, kv_cache = model(x_input, use_cache=use_kv_caching, past_kv=kv_cache)
   ```

2. **Model Offloading**: Moving models to CPU when not in use to reduce VRAM requirements
   ```python
   if OFFLOAD_CPU:
       models_devices[model_key] = device
       device = "cpu"
   ```

3. **Mixed Precision**: Using BFloat16 when available for faster computation
   ```python
   autocast = funcy.partial(torch.cuda.amp.autocast, dtype=torch.bfloat16)
   ```

4. **Sliding Window Generation**: Processing long sequences in manageable chunks
   ```python
   n_window_steps = int(np.ceil(n_steps / sliding_window_len))
   ```

Sources: [bark/generation.py:173-176](), [bark/generation.py:91-95](), [bark/generation.py:20-31]()

## Device Management

The system dynamically selects the most appropriate device for computation:

```mermaid
flowchart TD
    subgraph "Device Selection"
        Check["_grab_best_device()"] --> CUDACheck{"CUDA\navailable?"}
        CUDACheck -->|Yes| UseCUDA["Use CUDA (GPU)"]
        CUDACheck -->|No| MPSCheck{"MPS available\nand enabled?"}
        MPSCheck -->|Yes| UseMPS["Use MPS (Apple Silicon)"]
        MPSCheck -->|No| UseCPU["Use CPU"]
    end
```

The device selection logic is implemented in `_grab_best_device()` [bark/generation.py:132-139]():

```python
def _grab_best_device(use_gpu=True):
    if torch.cuda.device_count() > 0 and use_gpu:
        device = "cuda"
    elif torch.backends.mps.is_available() and use_gpu and GLOBAL_ENABLE_MPS:
        device = "mps"
    else:
        device = "cpu"
    return device
```

Sources: [bark/generation.py:132-139](), [bark/generation.py:91-95]()

## End-to-End Generation Process

The complete generation process is orchestrated by the following high-level functions:

1. `generate_audio()`: Main entry point that handles the full text-to-audio pipeline
2. `text_to_semantic()`: Converts text to semantic tokens
3. `semantic_to_waveform()`: Converts semantic tokens to audio waveform

These high-level functions delegate to the stage-specific generation functions described earlier.

Sources: [README.md:57-76]()

---

