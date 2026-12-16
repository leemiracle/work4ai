<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 3 Core Components · fetched 2026-11-12 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- API_FLAGS.txt
- fish_speech/content_sequence.py
- fish_speech/conversation.py
- fish_speech/models/dac/inference.py
- fish_speech/models/dac/modded_dac.py
- fish_speech/models/text2semantic/inference.py
- fish_speech/models/text2semantic/lit_module.py
- fish_speech/models/text2semantic/llama.py
- fish_speech/tokenizer.py
- fish_speech/train.py

</details>



## Purpose and Scope

This page provides an overview of the major model components that comprise the Fish Audio S2 text-to-speech system: Text-to-Semantic models, Audio Codec, and Text Processing. Each component is introduced at a high level, with implementation details covered in the following subsections:

- For detailed architecture of transformer models, including the `DualARTransformer` and LoRA support, see [Text-to-Semantic Models](#3.1).
- For audio encoding/decoding specifics using the modified DAC architecture, see [Audio Codec (DAC/VQGAN)](#3.2).
- For tokenization and multimodal message structures, see [Text Processing and Tokenization](#3.3).

## System Component Overview

Fish Audio S2 consists of three primary components that work together to transform text into speech:

| Component | Primary Classes | Responsibility |
|-----------|----------------|----------------|
| **Text-to-Semantic** | `NaiveTransformer`, `DualARTransformer` | Convert text tokens to semantic codebook indices using autoregressive generation. |
| **Audio Codec** | `CodecMixin`, `Snake1d`, `VQResult` | Encode audio to discrete codes and reconstruct waveforms using a modified DAC architecture. |
| **Text Processing** | `FishTokenizer`, `Conversation`, `Message` | Tokenize text, manage multimodal content, and handle multi-turn dialogue structures. |

Sources: [fish_speech/models/text2semantic/llama.py:86-93](), [fish_speech/models/dac/modded_dac.py:10-25](), [fish_speech/tokenizer.py:55-58]()

## High-Level Component Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        Text["Input Text"]
        RefAudio["Reference Audio<br/>(optional)"]
    end
    
    subgraph "Text Processing Layer"
        FishTokenizer["FishTokenizer<br/>(tiktoken-based)"]
        Conversation["Conversation Builder<br/>(Message/ContentSequence)"]
    end
    
    subgraph "Text-to-Semantic Generation"
        BaseTransformer["BaseTransformer<br/>(Abstract base)"]
        NaiveTransformer["NaiveTransformer<br/>(Single-stage AR)"]
        DualARTransformer["DualARTransformer<br/>(Slow AR + Fast AR)"]
        
        BaseTransformer -.inherits.-> NaiveTransformer
        BaseTransformer -.inherits.-> DualARTransformer
    end
    
    subgraph "Audio Codec Layer"
        VQEncoder["DAC Encoder<br/>(Audio → Codes)"]
        DACDecoder["DAC Decoder<br/>(Codes → Waveform)"]
        Codebooks["10 Codebooks<br/>(RVQ structure)"]
        
        VQEncoder --> Codebooks
        Codebooks --> DACDecoder
    end
    
    Text --> FishTokenizer
    RefAudio --> VQEncoder
    
    FishTokenizer --> Conversation
    Conversation --> NaiveTransformer
    Conversation --> DualARTransformer
    
    NaiveTransformer --> Codebooks
    DualARTransformer --> Codebooks
    
    DACDecoder --> OutputAudio["Output Audio<br/>Waveform"]
```

**High-Level Component Flow**: Text is tokenized by `FishTokenizer` [fish_speech/tokenizer.py:55]() and structured into a `ContentSequence` [fish_speech/content_sequence.py:76](). Reference audio is encoded to VQ codes via the DAC encoder [fish_speech/models/dac/inference.py:88-91](). The transformer model generates semantic tokens using `decode_n_tokens` [fish_speech/models/text2semantic/inference.py:184](), which are then decoded back to audio via the DAC decoder `model.from_indices` [fish_speech/models/dac/inference.py:112]().

Sources: [fish_speech/models/text2semantic/llama.py:249-828](), [fish_speech/content_sequence.py:76-85](), [fish_speech/models/dac/modded_dac.py:10-25](), [fish_speech/models/text2semantic/inference.py:184-222]()

## Text-to-Semantic Models

The text-to-semantic subsystem generates discrete semantic tokens from text input. It consists of transformer-based model classes with a shared inheritance hierarchy.

### Model Class Hierarchy

```mermaid
graph TB
    BaseModelArgs["BaseModelArgs<br/>(dataclass)"]
    NaiveModelArgs["NaiveModelArgs<br/>(model_type='naive')"]
    DualARModelArgs["DualARModelArgs<br/>(model_type='dual_ar')"]
    
    BaseTransformer["BaseTransformer<br/>(nn.Module)"]
    NaiveTransformer["NaiveTransformer<br/>(Single-stage codebook)"]
    DualARTransformer["DualARTransformer<br/>(Slow AR + Fast AR)"]
    
    BaseModelArgs -.config.-> BaseTransformer
    NaiveModelArgs -.config.-> NaiveTransformer
    DualARModelArgs -.config.-> DualARTransformer
    
    BaseModelArgs --> NaiveModelArgs
    BaseModelArgs --> DualARModelArgs
    
    BaseTransformer --> NaiveTransformer
    BaseTransformer --> DualARTransformer
```

**Model Architecture Hierarchy**: All models inherit from `BaseTransformer` [fish_speech/models/text2semantic/llama.py:249]() and use corresponding configuration dataclasses derived from `BaseModelArgs`. The `BaseModelArgs.from_pretrained` method dynamically selects the class based on `model_type`, including support for remapping `fish_qwen3_omni` configurations [fish_speech/models/text2semantic/llama.py:75-93]().

Sources: [fish_speech/models/text2semantic/llama.py:28-194](), [fish_speech/models/text2semantic/llama.py:249-828]()

### Configuration Structure

The configuration system uses dataclasses to define model hyperparameters:

| Configuration Class | Model Type | Key Parameters |
|-------------------|-----------|----------------|
| `BaseModelArgs` | Base configuration | `vocab_size`, `n_layer`, `dim`, `codebook_size`, `num_codebooks` |
| `NaiveModelArgs` | `"naive"` | Inherits all base parameters [fish_speech/models/text2semantic/llama.py:151-152](). |
| `DualARModelArgs` | `"dual_ar"` | Adds `n_fast_layer`, `fast_dim`, `fast_n_head` [fish_speech/models/text2semantic/llama.py:156-167](). |

**Key Configuration Parameters**:
- `vocab_size`: Text token vocabulary size (default: 32000) [fish_speech/models/text2semantic/llama.py:31]().
- `codebook_size`: VQ codebook vocabulary per layer (default: 160) [fish_speech/models/text2semantic/llama.py:48]().
- `num_codebooks`: Number of RVQ layers (default: 4) [fish_speech/models/text2semantic/llama.py:49]().
- `semantic_begin_id` / `semantic_end_id`: Token IDs marking the semantic token range [fish_speech/models/text2semantic/llama.py:51-52]().

Sources: [fish_speech/models/text2semantic/llama.py:27-194]()

## Audio Codec System

The audio codec provides bidirectional transformation between continuous audio waveforms and discrete token sequences using a modified DAC (Descript Audio Codec) architecture [fish_speech/models/dac/modded_dac.py:10]().

### Codec Architecture

```mermaid
graph LR
    Audio["Audio Waveform"]
    
    subgraph "Encoder Path"
        DACEncoder["DAC Encoder<br/>(Snake1d activation)"]
        VQQuantizer["VQ Quantizer<br/>(10 Codebooks)"]
    end
    
    subgraph "Decoder Path"
        DACDecoder["DAC Decoder<br/>(WNConvTranspose1d)"]
    end
    
    Codes["VQ Codes<br/>(.npy format)<br/>Shape: (T, 10)"]
    
    Audio --> DACEncoder
    DACEncoder --> VQQuantizer
    VQQuantizer --> Codes
    Codes --> DACDecoder
    DACDecoder --> Audio
```

**Codec Data Flow**: Audio is encoded through convolutional layers with `Snake1d` activations [fish_speech/models/dac/modded_dac.py:11](), quantized to multiple codebook indices via the `RVQ` module, and reconstructed using `WNConvTranspose1d` layers. Inference is handled by the `load_model` utility [fish_speech/models/dac/inference.py:23]().

Sources: [fish_speech/models/dac/modded_dac.py:1-112](), [fish_speech/models/dac/inference.py:88-122]()

## Text Processing Pipeline

The text processing layer converts raw text and reference audio into structured inputs for the transformer models.

### FishTokenizer

The system utilizes `FishTokenizer`, which wraps `AutoTokenizer` and manages semantic token mapping [fish_speech/tokenizer.py:55-58](). It identifies the range of semantic tokens in the vocabulary (e.g., `<|semantic:0|>`) to facilitate audio synthesis [fish_speech/tokenizer.py:35-36]().

Sources: [fish_speech/tokenizer.py:14-52]()

### Conversation and Message Structures

The system uses structured representations for multi-turn and multi-modal inputs:

- `ContentSequence`: A flexible sequence of content parts (`TextPart`, `VQPart`, `AudioPart`) supporting interleaved formats [fish_speech/content_sequence.py:76-85]().
- `Message`: Represents a single turn in a conversation with a specific `role` (system, user, assistant) and optional modality tags [fish_speech/conversation.py:20-26]().
- `Conversation`: Manages a collection of `Message` objects and handles their encoding into model-ready tensors using `_build_content_sequence` [fish_speech/conversation.py:33-42]().

Sources: [fish_speech/content_sequence.py:24-61](), [fish_speech/conversation.py:8-16]()

## Training and Optimization

### Training Integration

The `TextToSemantic` class is a `LightningModule` that handles the core training logic [fish_speech/models/text2semantic/lit_module.py:16-25]():
- **Loss Calculation**: Combines `base_loss` (cross-entropy on the first semantic token) and `semantic_loss` (cross-entropy on residual codebooks) [fish_speech/models/text2semantic/lit_module.py:128-147]().
- **Optimizer Setup**: Configures weight decay specifically for non-bias and non-norm parameters [fish_speech/models/text2semantic/lit_module.py:43-73]().
- **LoRA Support**: Capability to save only LoRA parameters during checkpointing via `on_save_checkpoint` [fish_speech/models/text2semantic/lit_module.py:32-41]().

Sources: [fish_speech/models/text2semantic/lit_module.py:1-211](), [fish_speech/train.py:57-58]()

---

