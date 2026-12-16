<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-TTS · page 5 Python API Reference · fetched 2026-11-18 -->

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_tts/__init__.py](qwen_tts/__init__.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)
- [qwen_tts/inference/qwen3_tts_tokenizer.py](qwen_tts/inference/qwen3_tts_tokenizer.py)

</details>



This document provides a comprehensive reference for the Qwen3-TTS Python API. It covers the main classes, methods, and patterns for programmatic usage of Qwen3-TTS models.

For step-by-step usage examples, see [Quick Start Examples](#2.2). For detailed documentation of specific APIs:
- Loading models and configuration: [Loading Models](#5.1)
- Voice cloning functionality: [Voice Cloning API](#5.2)
- Custom voice generation: [Custom Voice Generation API](#5.3)
- Voice design from descriptions: [Voice Design API](#5.4)
- Audio encoding/decoding: [Tokenizer API](#5.5)

## Package Structure

The `qwen-tts` package exposes two primary classes and one helper data structure:

| Symbol | Type | Purpose |
|--------|------|---------|
| `Qwen3TTSModel` | Class | Main interface for TTS generation across all model variants [qwen_tts/inference/qwen3_tts_model.py:54-68]() |
| `Qwen3TTSTokenizer` | Class | Audio codec for encoding speech to discrete codes and decoding back [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]() |
| `VoiceClonePromptItem` | Data Class | Container for reusable voice clone prompt features [qwen_tts/inference/qwen3_tts_model.py:40-51]() |

### Importing

```python
from qwen_tts import Qwen3TTSModel, Qwen3TTSTokenizer, VoiceClonePromptItem
```

The package entry point is defined in [qwen_tts/__init__.py:21-22]().

**Sources:** [qwen_tts/__init__.py:1-24](), [qwen_tts/inference/qwen3_tts_model.py:40-68](), [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]()

## API Architecture

The following diagram illustrates how the main API classes relate to each other and to the model variants:

```mermaid
graph TB
    subgraph "Entry Points"
        Model["Qwen3TTSModel"]
        Tokenizer["Qwen3TTSTokenizer"]
    end
    
    subgraph "Loading Methods"
        FP["from_pretrained()"]
    end
    
    subgraph "Model Variants"
        Base["Base Model<br/>12Hz-1.7B/0.6B-Base"]
        CV["CustomVoice Model<br/>12Hz-1.7B/0.6B-CustomVoice"]
        VD["VoiceDesign Model<br/>12Hz-1.7B-VoiceDesign"]
    end
    
    subgraph "Generation Methods"
        GVC["generate_voice_clone()"]
        GCVP["create_voice_clone_prompt()"]
        GCV["generate_custom_voice()"]
        GVD["generate_voice_design()"]
    end
    
    subgraph "Codec Methods"
        Enc["encode()"]
        Dec["decode()"]
    end
    
    subgraph "Helper Methods"
        GSS["get_supported_speakers()"]
        GSL["get_supported_languages()"]
    end
    
    subgraph "Data Structures"
        VCPI["VoiceClonePromptItem"]
    end
    
    Model --> FP
    Tokenizer --> FP
    
    FP --> Base
    FP --> CV
    FP --> VD
    
    Base --> GVC
    Base --> GCVP
    CV --> GCV
    CV --> GSS
    CV --> GSL
    VD --> GVD
    VD --> GSL
    
    GCVP --> VCPI
    GVC --> VCPI
    
    Tokenizer --> Enc
    Tokenizer --> Dec
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-121](), [qwen_tts/inference/qwen3_tts_tokenizer.py:64-99]()

## Model Variant Method Matrix

Different model types expose different generation methods via the `Qwen3TTSModel` wrapper. The table below summarizes which methods are available for each variant:

| Method | Base | CustomVoice | VoiceDesign | Description |
|--------|------|-------------|-------------|-------------|
| `generate_voice_clone()` | ✅ | ❌ | ❌ | Clone a voice from 3+ seconds of reference audio |
| `create_voice_clone_prompt()` | ✅ | ❌ | ❌ | Pre-compute reusable voice clone features |
| `generate_custom_voice()` | ❌ | ✅ | ❌ | Generate speech using one of 9 premium speakers |
| `generate_voice_design()` | ❌ | ❌ | ✅ | Create voice from natural language description |
| `get_supported_speakers()` | ❌ | ✅ | ❌ | List available premium speakers [qwen_tts/inference/qwen3_tts_model.py:132-139]() |
| `get_supported_languages()` | ✅ | ✅ | ✅ | List supported languages [qwen_tts/inference/qwen3_tts_model.py:123-130]() |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-139]()

## Generation Workflow by Model Type

### CustomVoice Workflow

```mermaid
flowchart LR
    Input["Input:<br/>text, language,<br/>speaker, instruct"]
    
    Model["Qwen3TTSModel<br/>(CustomVoice)"]
    
    Method["generate_custom_voice()"]
    
    Processor["Qwen3TTSProcessor<br/>(text tokenization)"]
    
    SpeakerEmbed["Speaker Embedding<br/>Lookup"]
    
    Talker["Qwen3TTSForConditionalGeneration<br/>(Talker Module)"]
    
    Decoder["Qwen3TTSTokenizer.decode()"]
    
    Output["Output:<br/>wavs, sample_rate"]
    
    Input --> Method
    Method --> Processor
    Method --> SpeakerEmbed
    Processor --> Talker
    SpeakerEmbed --> Talker
    Talker --> Decoder
    Decoder --> Output
    
    Model -.contains.-> Method
```

### VoiceDesign Workflow

```mermaid
flowchart LR
    Input["Input:<br/>text, language,<br/>instruct (NL desc)"]
    
    Model["Qwen3TTSModel<br/>(VoiceDesign)"]
    
    Method["generate_voice_design()"]
    
    Processor["Qwen3TTSProcessor<br/>(text + instruct)"]
    
    Talker["Qwen3TTSForConditionalGeneration<br/>(Instruct-conditioned LM)"]
    
    Decoder["Qwen3TTSTokenizer.decode()"]
    
    Output["Output:<br/>wavs, sample_rate"]
    
    Input --> Method
    Method --> Processor
    Processor --> Talker
    Talker --> Decoder
    Decoder --> Output
    
    Model -.contains.-> Method
```

### Voice Clone Workflow

```mermaid
flowchart LR
    Input["Input:<br/>text, language,<br/>ref_audio, ref_text"]
    
    Model["Qwen3TTSModel<br/>(Base)"]
    
    CreatePrompt["create_voice_clone_prompt()"]
    
    RefEncode["Qwen3TTSTokenizer.encode()"]
    
    RefMel["extract_mels()"]
    
    XVectorEnc["Speaker Encoder<br/>(ECAPA-TDNN)"]
    
    PromptItem["VoiceClonePromptItem"]
    
    Generate["generate_voice_clone()"]
    
    Processor["Qwen3TTSProcessor"]
    
    Talker["Qwen3TTSForConditionalGeneration<br/>(Prompt-conditioned LM)"]
    
    Decoder["Qwen3TTSTokenizer.decode()"]
    
    Output["Output:<br/>wavs, sample_rate"]
    
    Input --> CreatePrompt
    CreatePrompt --> RefEncode
    CreatePrompt --> RefMel
    RefMel --> XVectorEnc
    RefEncode --> PromptItem
    XVectorEnc --> PromptItem
    
    PromptItem --> Generate
    Input --> Generate
    Generate --> Processor
    Processor --> Talker
    PromptItem --> Talker
    Talker --> Decoder
    Decoder --> Output
    
    Model -.contains.-> CreatePrompt
    Model -.contains.-> Generate
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:40-68](), [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]()

## Common Parameters

### Text Input Parameters

| Parameter | Type | Accepted By | Description |
|-----------|------|-------------|-------------|
| `text` | `str` or `List[str]` | All `generate_*` methods | Text to synthesize. Can be single string or batch list |
| `language` | `str` or `List[str]` | All `generate_*` methods | Language code (e.g., "English", "Chinese"). |
| `instruct` | `str` or `List[str]` | `generate_custom_voice`, `generate_voice_design` | Natural language instruction for controlling tone/emotion |

### Audio Input Parameters

| Parameter | Type | Accepted By | Description |
|-----------|------|-------------|-------------|
| `ref_audio` | `AudioLike` | `generate_voice_clone`, `create_voice_clone_prompt` | Reference audio as file path, URL, base64, or `(numpy_array, sr)` tuple [qwen_tts/inference/qwen3_tts_model.py:31-35]() |
| `ref_text` | `str` or `List[str]` | `generate_voice_clone`, `create_voice_clone_prompt` | Transcript of reference audio (required unless `x_vector_only_mode=True`) |

### Model-Specific Parameters

| Parameter | Type | Accepted By | Description |
|-----------|------|-------------|-------------|
| `speaker` | `str` or `List[str]` | `generate_custom_voice` | Speaker name validated via `_validate_speakers()` [qwen_tts/inference/qwen3_tts_model.py:165-187]() |
| `voice_clone_prompt` | `VoiceClonePromptItem` | `generate_voice_clone` | Pre-computed prompt features [qwen_tts/inference/qwen3_tts_model.py:41-52]() |
| `x_vector_only_mode` | `bool` | `generate_voice_clone`, `create_voice_clone_prompt` | Use only speaker embedding (no audio codes). Default: `False` |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:19-52](), [qwen_tts/inference/qwen3_tts_model.py:141-187]()

## Return Types

### Generation Methods

All `generate_*` methods return a tuple:

```python
(wavs, sample_rate) = model.generate_**(...)
```

| Field | Type | Description |
|-------|------|-------------|
| `wavs` | `List[np.ndarray]` | List of 1D numpy arrays, one per input text. Shape: `(audio_length,)` |
| `sample_rate` | `int` | Sampling rate in Hz (typically 24000 for 12Hz models) |

### Tokenizer Methods

```python
# Encoding
codes = tokenizer.encode(audio_input)  # Returns: List[List[List[int]]]

# Decoding
wavs, sr = tokenizer.decode(codes)      # Returns: (List[np.ndarray], int)
```

| Method | Return Type | Description |
|--------|-------------|-------------|
| `encode()` | `List[List[List[int]]]` | Audio codes with shape `[batch_size, num_codebooks, num_frames]` [qwen_tts/inference/qwen3_tts_tokenizer.py:49]() |
| `decode()` | `(List[np.ndarray], int)` | Tuple of waveforms and sample rate [qwen_tts/inference/qwen3_tts_tokenizer.py:50]() |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:62](), [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]()

## VoiceClonePromptItem Structure

```mermaid
classDiagram
    class VoiceClonePromptItem {
        +ref_code: torch.Tensor
        +ref_spk_embedding: torch.Tensor
        +x_vector_only_mode: bool
        +icl_mode: bool
        +ref_text: str
    }
    
    class Qwen3TTSModel {
        +create_voice_clone_prompt() VoiceClonePromptItem
        +generate_voice_clone(voice_clone_prompt)
    }
    
    Qwen3TTSModel ..> VoiceClonePromptItem : creates
    Qwen3TTSModel ..> VoiceClonePromptItem : consumes
```

The `VoiceClonePromptItem` encapsulates pre-computed features for efficient reuse:

| Attribute | Type | Description |
|-----------|------|-------------|
| `ref_spk_embedding` | `torch.Tensor` | Speaker embedding extracted by ECAPA-TDNN encoder [qwen_tts/inference/qwen3_tts_model.py:48]() |
| `ref_code` | `torch.Tensor` or `None` | Encoded reference audio codes (None if `x_vector_only_mode=True`) [qwen_tts/inference/qwen3_tts_model.py:47]() |
| `x_vector_only_mode` | `bool` | Flag indicating whether prompt uses only speaker embedding [qwen_tts/inference/qwen3_tts_model.py:49]() |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:41-52]()

## Processor Integration

The `Qwen3TTSProcessor` handles text tokenization internally and is not directly exposed in the public API. It wraps the model's core processing logic.

```mermaid
graph LR
    UserText["User Text Input"]
    GenMethod["generate_*() method"]
    Processor["Qwen3TTSProcessor<br/>(internal)"]
    Model["Qwen3TTSForConditionalGeneration"]
    
    UserText --> GenMethod
    GenMethod --> Processor
    Processor --> Model
```

The processor is initialized during `from_pretrained()`:
[qwen_tts/inference/qwen3_tts_model.py:118-121]()

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:70-121]()

## Model Loading Parameters

The `from_pretrained()` class method accepts standard Hugging Face parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrained_model_name_or_path` | `str` | Required | HuggingFace model ID or local directory path [qwen_tts/inference/qwen3_tts_model.py:98-99]() |
| `**kwargs` | `Any` | - | Forwarded to `AutoModel.from_pretrained(...)` (e.g., `device_map`, `dtype`) [qwen_tts/inference/qwen3_tts_model.py:100-103]() |

For detailed loading examples, see [Loading Models](#5.1).

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:83-107]()

## API Usage Patterns

### Pattern 1: Single-Shot Generation

```python
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice")
wavs, sr = model.generate_custom_voice(
    text="Hello world",
    language="English",
    speaker="Ryan"
)
```

### Pattern 2: Batch Generation

```python
wavs, sr = model.generate_custom_voice(
    text=["First sentence", "Second sentence"],
    language=["English", "Chinese"],
    speaker=["Ryan", "Vivian"]
)
```

### Pattern 3: Reusable Prompts

```python
# Create prompt once
prompt = model.create_voice_clone_prompt(
    ref_audio="reference.wav",
    ref_text="Reference transcript"
)

# Reuse for multiple generations
for text in texts:
    wavs, sr = model.generate_voice_clone(
        text=text,
        language="English",
        voice_clone_prompt=prompt
    )
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-68]()

## Error Handling

The API performs validation before inference:

| Exception | When Raised |
|-----------|-------------|
| `ValueError` | Unsupported languages or speakers [qwen_tts/inference/qwen3_tts_model.py:163-187]() |
| `TypeError` | AutoModel returns unexpected class [qwen_tts/inference/qwen3_tts_model.py:113-116]() |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:113-187]()

## Next Steps

- [Loading Models](#5.1): Detailed guide to `from_pretrained()` and device configuration
- [Voice Cloning API](#5.2): Complete reference for `generate_voice_clone()` and `create_voice_clone_prompt()`
- [Custom Voice Generation API](#5.3): Documentation for `generate_custom_voice()` with speaker control
- [Voice Design API](#5.4): Reference for `generate_voice_design()` with natural language descriptions
- [Tokenizer API](#5.5): Low-level `encode()` and `decode()` methods for audio processing

---

