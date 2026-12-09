<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · page 4 Input Processing · fetched 2026-12-09 -->

# Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



This document describes how FlashLabs Chroma processes multimodal inputs before feeding them to the model for generation. Input processing handles conversation formatting, text tokenization, and audio loading/resampling through the `ChromaProcessor` class.

For information about how to load and use the model with processed inputs, see [Model Usage](#5). For details about the generation process itself, see [Generation and Inference](#5.2).

## Overview

Chroma accepts two types of inputs that are processed separately:

1. **Thinker Inputs**: Conversation history containing text and optional audio from user interactions
2. **Prompt Inputs**: Reference audio and text used for voice cloning to control the style of generated speech

The `ChromaProcessor` class located in [chroma/processing_chroma.py]() orchestrates this dual-stream processing by inheriting from `Qwen2_5OmniProcessor` and adding Chroma-specific audio handling capabilities.

```mermaid
graph TB
    subgraph "Input Sources"
        Conv["Conversations<br/>(text + audio messages)"]
        PromptAudio["Prompt Audio<br/>(reference voice files)"]
        PromptText["Prompt Text<br/>(reference transcripts)"]
    end
    
    subgraph "ChromaProcessor"
        ChatTemplate["apply_chat_template()"]
        LoadAudio["load_audio()"]
        ParentCall["Qwen2_5OmniProcessor.__call__()"]
        Tokenizer["tokenizer"]
        FeatureExtractor["feature_extractor"]
    end
    
    subgraph "Output Tensors"
        ThinkerOut["thinker_input_ids<br/>thinker_attention_mask<br/>thinker_audio_input_features"]
        PromptOut["input_ids<br/>attention_mask<br/>input_values<br/>input_values_cutoffs"]
    end
    
    Conv --> ChatTemplate
    ChatTemplate --> ParentCall
    ParentCall --> Tokenizer
    ParentCall --> FeatureExtractor
    Tokenizer --> ThinkerOut
    FeatureExtractor --> ThinkerOut
    
    PromptText --> Tokenizer
    PromptAudio --> LoadAudio
    Tokenizer --> PromptOut
    LoadAudio --> PromptOut
    
    style ChromaProcessor fill:#f9f9f9
```

**Sources**: [chroma/processing_chroma.py:111-174](), [README.md:133-140]()

## ChromaProcessor Class

The `ChromaProcessor` class is defined at [chroma/processing_chroma.py:111-220]() and serves as the main entry point for input processing.

### Class Hierarchy

```mermaid
classDiagram
    direction TB
    
    class ProcessorMixin {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
    }
    
    class Qwen2_5OmniProcessor {
        <<transformers>>
        +image_processor
        +video_processor
        +feature_extractor
        +tokenizer
        +__call__()
        +apply_chat_template()
    }
    
    class ChromaProcessor {
        +__call__(conversations, prompt_audio, prompt_text)
        +load_audio(audio_path, target_sample_rate)
        +apply_chat_template(conversations, chat_template)
    }
    
    ProcessorMixin <|-- Qwen2_5OmniProcessor
    Qwen2_5OmniProcessor <|-- ChromaProcessor
```

**Sources**: [chroma/processing_chroma.py:111-131]()

### Initialization

The processor is initialized with four components inherited from `Qwen2_5OmniProcessor`:

| Component | Type | Purpose |
|-----------|------|---------|
| `image_processor` | `Qwen2VLImageProcessor` | Processes image inputs (not used in current version) |
| `video_processor` | `Qwen2VLVideoProcessor` | Processes video inputs (not used in current version) |
| `feature_extractor` | `WhisperFeatureExtractor` | Extracts features from audio at 16kHz for the thinker |
| `tokenizer` | `Qwen2TokenizerFast` | Tokenizes text inputs |
| `chat_template` | `str` (optional) | Jinja2 template for formatting conversations |

**Sources**: [chroma/processing_chroma.py:129-131]()

### Main Processing Method

The `__call__` method at [chroma/processing_chroma.py:133-174]() is the primary interface for processing inputs.

**Method Signature**:
```python
def __call__(
    self,
    conversations: List[List[dict]],
    prompt_audio: List[str],
    prompt_text: List[str],
    **kwargs: Unpack[ChromaProcessorKwargs]
) -> BatchFeature
```

**Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `conversations` | `List[List[dict]]` | Batch of conversation histories, each containing message dictionaries |
| `prompt_audio` | `List[str]` | List of file paths to reference audio files (one per conversation) |
| `prompt_text` | `List[str]` | List of reference text transcripts (one per conversation) |
| `kwargs` | `ChromaProcessorKwargs` | Additional processing parameters |

**Returns**: `BatchFeature` containing both thinker and prompt input tensors

**Sources**: [chroma/processing_chroma.py:133-174]()

## Conversation Structure

Conversations are structured as nested lists where each conversation is a list of message dictionaries. Each message must contain:

- `role`: One of `"system"`, `"user"`, or `"assistant"`
- `content`: A list of content items, each with a `type` field

### Message Content Types

| Type | Required Fields | Description |
|------|----------------|-------------|
| `text` | `type`, `text` | Plain text content |
| `audio` | `type`, `audio` | Audio input (various formats supported) |
| `video` | `type`, `video` | Video with audio track (when `use_audio_in_video=True`) |

### Example Conversation Structure

```mermaid
graph TD
    Conv["Conversation (List)"]
    Msg1["Message 1 (dict)"]
    Msg2["Message 2 (dict)"]
    
    Conv --> Msg1
    Conv --> Msg2
    
    Msg1 --> Role1["role: 'system'"]
    Msg1 --> Content1["content: List"]
    
    Content1 --> TextItem1["Item 1:<br/>{type: 'text',<br/>text: '...'}"]
    
    Msg2 --> Role2["role: 'user'"]
    Msg2 --> Content2["content: List"]
    
    Content2 --> AudioItem["Item 1:<br/>{type: 'audio',<br/>audio: 'path.wav'}"]
```

**Example from Code**:
```python
conversation = [[
    {
        "role": "system",
        "content": [
            {"type": "text", "text": "You are Chroma..."}
        ],
    },
    {
        "role": "user",
        "content": [
            {"type": "audio", "audio": "example/make_taco.wav"}, 
        ],
    },
]]
```

**Sources**: [README.md:100-119](), [chroma/processing_chroma.py:41-86]()

## Audio Processing Pipeline

The audio processing pipeline handles multiple input formats and performs necessary conversions.

### Supported Audio Sources

The `process_audio_info` function at [chroma/processing_chroma.py:41-86]() extracts audio from conversations and supports:

| Source Type | Format | Processing |
|-------------|--------|------------|
| Local file path | `.wav`, `.mp3`, etc. | `librosa.load(path, sr=16000)` |
| File URI | `file://path/to/audio` | Strip prefix and load with librosa |
| HTTP(S) URL | `http://` or `https://` | Load via `audioread.ffdec.FFmpegAudioFile` |
| Base64 encoded | `data:audio;base64,...` | Decode and load from BytesIO |
| NumPy array | `np.ndarray` (mono) | Use directly |

**Sources**: [chroma/processing_chroma.py:41-86]()

### Audio Loading and Resampling

The `load_audio` method at [chroma/processing_chroma.py:176-198]() handles audio file loading and resampling:

```mermaid
graph LR
    Input["Audio File Path"]
    Load["torchaudio.load()"]
    StereoCheck{"Stereo?"}
    ToMono["torch.mean(dim=0)"]
    Resample["torchaudio.functional.resample()"]
    Output["Audio Tensor<br/>(target_sample_rate)"]
    
    Input --> Load
    Load --> StereoCheck
    StereoCheck -->|Yes| ToMono
    StereoCheck -->|No| Resample
    ToMono --> Resample
    Resample --> Output
```

**Process Steps**:

1. Load audio file using `torchaudio.load()` which returns tensor and sample rate
2. Convert stereo to mono by averaging channels if needed
3. Resample to target sample rate (default: 24000 Hz for prompt audio, 16000 Hz for conversation audio)
4. Return as 1D tensor

**Sources**: [chroma/processing_chroma.py:176-198]()

### Dual Sample Rate Processing

Chroma processes audio at different sample rates depending on usage:

| Audio Type | Sample Rate | Component | Purpose |
|------------|-------------|-----------|---------|
| Conversation audio (thinker) | 16 kHz | `WhisperFeatureExtractor` | Speech recognition features |
| Prompt audio | 24 kHz | `MimiModel` codec | High-quality audio encoding |

**Sources**: [chroma/processing_chroma.py:96-108](), [chroma/processing_chroma.py:160]()

## Processing Pipeline Flow

The complete processing flow in the `__call__` method follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant ChromaProcessor
    participant apply_chat_template
    participant Qwen2_5OmniProcessor
    participant load_audio
    participant Tokenizer
    participant FeatureExtractor
    
    User->>ChromaProcessor: __call__(conversations, prompt_audio, prompt_text)
    
    Note over ChromaProcessor: Step 1: Process Thinker Inputs
    ChromaProcessor->>apply_chat_template: format conversations
    apply_chat_template->>ChromaProcessor: text, audios (16kHz)
    ChromaProcessor->>Qwen2_5OmniProcessor: super().__call__(text, audio)
    Qwen2_5OmniProcessor->>Tokenizer: tokenize text
    Qwen2_5OmniProcessor->>FeatureExtractor: extract audio features
    Qwen2_5OmniProcessor->>ChromaProcessor: thinker_input_ids, thinker_attention_mask, thinker_audio_input_features
    
    Note over ChromaProcessor: Step 2: Process Prompt Inputs
    ChromaProcessor->>Qwen2_5OmniProcessor: super().__call__(text=prompt_text)
    Qwen2_5OmniProcessor->>Tokenizer: tokenize prompt text
    Qwen2_5OmniProcessor->>ChromaProcessor: input_ids, attention_mask
    
    ChromaProcessor->>load_audio: load prompt_audio (24kHz)
    load_audio->>ChromaProcessor: audio tensors
    ChromaProcessor->>ChromaProcessor: pad sequence, compute cutoffs
    
    ChromaProcessor->>User: BatchFeature(thinker_inputs + prompt_inputs)
```

**Sources**: [chroma/processing_chroma.py:133-174]()

### Step 1: Thinker Input Processing

Lines [chroma/processing_chroma.py:149-157]():

1. Apply chat template to format conversations into text strings
2. Extract embedded audio from conversation messages using `process_audio_info`
3. Call parent `Qwen2_5OmniProcessor.__call__` with text and audio
4. Parent processor tokenizes text and extracts 16kHz audio features
5. Prefix all keys with `thinker_` to distinguish from prompt inputs

### Step 2: Prompt Input Processing

Lines [chroma/processing_chroma.py:159-164]():

1. Tokenize prompt text using parent processor
2. Load and resample each prompt audio file to 24kHz
3. Calculate cutoff lengths for each audio (for later slicing)
4. Pad audio tensors to same length and add channel dimension
5. Combine into output dictionary

**Sources**: [chroma/processing_chroma.py:149-174]()

## Output Format

The processor returns a `BatchFeature` object containing two sets of tensors:

### Thinker Input Tensors

| Tensor Name | Shape | Description |
|-------------|-------|-------------|
| `thinker_input_ids` | `[batch_size, seq_len]` | Tokenized conversation text |
| `thinker_attention_mask` | `[batch_size, seq_len]` | Attention mask for text tokens |
| `thinker_audio_input_features` | `[batch_size, audio_seq_len, feature_dim]` | 16kHz audio features from WhisperFeatureExtractor |

### Prompt Input Tensors

| Tensor Name | Shape | Description |
|-------------|-------|-------------|
| `input_ids` | `[batch_size, prompt_seq_len]` | Tokenized prompt text |
| `attention_mask` | `[batch_size, prompt_seq_len]` | Attention mask for prompt tokens |
| `input_values` | `[batch_size, 1, max_audio_len]` | Padded 24kHz audio waveforms |
| `input_values_cutoffs` | `[batch_size]` | Actual length of each audio (before padding) |

**Sources**: [chroma/processing_chroma.py:166-174]()

## Processing Configuration

The `ChromaProcessorKwargs` class at [chroma/processing_chroma.py:92-108]() defines default processing parameters:

### Text Processing Defaults

```python
"text_kwargs": {
    "padding": True,
    "padding_side": "left",
    "add_special_tokens": False,
}
```

### Audio Processing Defaults

```python
"audio_kwargs": {
    "sampling_rate": 16000,
    "padding": "max_length",
    "target_sample_rate": 24000
}
```

### Common Parameters

```python
"common_kwargs": {
    "return_tensors": "pt"
}
```

**Sources**: [chroma/processing_chroma.py:92-108]()

## Usage Example

Complete example showing input preparation:

```python
from transformers import AutoProcessor

# Load processor
processor = AutoProcessor.from_pretrained("FlashLabs/Chroma-4B", trust_remote_code=True)

# Define conversation
conversation = [[
    {
        "role": "system",
        "content": [{"type": "text", "text": "You are Chroma..."}],
    },
    {
        "role": "user",
        "content": [{"type": "audio", "audio": "user_query.wav"}],
    },
]]

# Define prompt for voice cloning
prompt_text = ["The transcript of reference audio"]
prompt_audio = ["reference_voice.wav"]

# Process inputs
inputs = processor(
    conversation,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text,
    add_generation_prompt=True,
    tokenize=False
)

# Result: BatchFeature with thinker and prompt tensors
# inputs.keys(): ['thinker_input_ids', 'thinker_attention_mask', 
#                 'thinker_audio_input_features', 'input_ids', 
#                 'attention_mask', 'input_values', 'input_values_cutoffs']
```

**Sources**: [README.md:133-145](), [chroma/processing_chroma.py:133-174]()

## Integration with Model

The processed inputs are consumed by `ChromaForConditionalGeneration` in two ways:

1. **Thinker inputs** are passed to the `thinker` component (Qwen2.5-Omni) for context understanding
2. **Prompt inputs** are encoded by the `codec_model` (Mimi) to provide audio conditioning

See [ChromaForConditionalGeneration](#6.1) for details on how the model consumes these inputs during generation.

**Sources**: [chroma/processing_chroma.py:133-174](), Architecture diagrams

---

