<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Omni · page 6 API Reference · fetched 2026-11-18 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides comprehensive technical documentation for the Qwen2.5-Omni API. It covers the core classes, methods, and utility functions needed to interact with the Qwen2.5-Omni model for multimodal processing of text, images, audio, and video inputs, as well as generating text and speech outputs. For information about installing and setting up the model, see [Installation and Setup](#3).

## API Overview

```mermaid
graph TD
    subgraph "Core Components"
        Model["Qwen2_5OmniForConditionalGeneration"]
        Processor["Qwen2_5OmniProcessor"]
        Utils["qwen_omni_utils"]
    end
    
    subgraph "API Flow"
        Init["1. Initialize model & processor"]
        PrepConv["2. Prepare conversation"]
        ProcMedia["3. Process multimedia"]
        ApplyTemplate["4. Apply chat template"]
        ProcInputs["5. Process inputs"]
        Generate["6. Generate outputs"]
    end
    
    Init --> Model
    Init --> Processor
    PrepConv --> ConvFormat["Conversation structure"]
    ConvFormat --> ProcMedia
    ProcMedia --> Utils
    Utils --> MediaOutputs["Audio, image & video tensors"]
    ConvFormat --> ApplyTemplate
    ApplyTemplate --> Processor
    MediaOutputs --> ProcInputs
    ApplyTemplate --> ProcInputs
    ProcInputs --> Processor
    ProcInputs --> ModelInputs["Model-ready inputs"]
    ModelInputs --> Generate
    Generate --> Model
    Generate --> Outputs["Text & Audio outputs"]
```

Sources: [README.md:666-717]()

## 1. Core Classes

### 1.1 Qwen2_5OmniForConditionalGeneration

This is the main model class responsible for the Thinker-Talker architecture that processes multimodal inputs and generates text and speech outputs.

#### Initialization

```python
from transformers import Qwen2_5OmniForConditionalGeneration

model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype="auto",
    device_map="auto",
    attn_implementation="flash_attention_2"  # Optional for acceleration
)
```

**Parameters:**
- `pretrained_model_name_or_path` (str): Model identifier or path to model weights
- `torch_dtype` (str or torch.dtype): Data type for model weights ("auto", torch.float16, torch.bfloat16, etc.)
- `device_map` (str or dict): Device placement strategy ("auto", "balanced", or custom dict)
- `attn_implementation` (str): Attention implementation (None or "flash_attention_2")

#### Methods

##### generate()

Generates text and optionally audio based on the provided inputs.

```python
text_ids, audio = model.generate(
    **inputs,
    use_audio_in_video=True,
    return_audio=True,
    speaker="Chelsie"
)
```

**Parameters:**
- `**inputs`: Input tensors from the processor
- `use_audio_in_video` (bool): Whether to use audio tracks in video inputs (default: False)
- `return_audio` (bool): Whether to return audio output (default: True)
- `speaker` (str): Voice type for audio generation ("Chelsie" or "Ethan")

**Returns:**
- `text_ids` (torch.Tensor): Token IDs of the generated text
- `audio` (torch.Tensor, optional): Generated audio data if return_audio=True

##### disable_talker()

Disables the audio generation capability to save approximately 2GB of GPU memory.

```python
model.disable_talker()
```

After calling this method, `return_audio` must be set to False in all generate() calls.

Sources: [README.md:666-717](), [README.md:871-894]()

### 1.2 Qwen2_5OmniProcessor

This processor class handles tokenization and preparation of multimodal inputs for the model.

#### Initialization

```python
from transformers import Qwen2_5OmniProcessor

processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")
```

#### Methods

##### apply_chat_template()

Formats conversation history according to the model's expected chat template.

```python
text = processor.apply_chat_template(
    conversation, 
    add_generation_prompt=True, 
    tokenize=False
)
```

**Parameters:**
- `conversation` (list or list of lists): Conversation history or batch of conversations
- `add_generation_prompt` (bool): Whether to add a generation prompt (default: True)
- `tokenize` (bool): Whether to tokenize the result (default: False)

**Returns:**
- String or list of strings (if tokenize=False)
- Token IDs as torch.Tensor (if tokenize=True)

##### __call__()

Processes inputs and converts them to tensors for the model.

```python
inputs = processor(
    text=text,
    audio=audios,
    images=images,
    videos=videos,
    return_tensors="pt",
    padding=True,
    use_audio_in_video=True
)
```

**Parameters:**
- `text` (str or list): Text input or list of text inputs
- `audio` (list): Audio inputs from process_mm_info
- `images` (list): Image inputs from process_mm_info
- `videos` (list): Video inputs from process_mm_info
- `return_tensors` (str): Format of returned tensors (default: "pt" for PyTorch)
- `padding` (bool): Whether to pad sequences to the same length (default: True)
- `use_audio_in_video` (bool): Whether to use audio tracks in video inputs (default: False)

**Returns:**
- Dictionary of input tensors for the model

##### batch_decode()

Decodes token IDs back to text.

```python
text = processor.batch_decode(
    text_ids,
    skip_special_tokens=True,
    clean_up_tokenization_spaces=False
)
```

**Parameters:**
- `text_ids` (torch.Tensor): Tensor of token IDs
- `skip_special_tokens` (bool): Whether to remove special tokens (default: True)
- `clean_up_tokenization_spaces` (bool): Whether to clean up tokenization artifacts (default: False)

**Returns:**
- Decoded text string or list of strings

Sources: [README.md:666-717]()

## 2. Utility Functions

### 2.1 process_mm_info()

From the `qwen_omni_utils` package, this function processes multimodal information from conversation history.

```python
from qwen_omni_utils import process_mm_info

audios, images, videos = process_mm_info(
    conversation,
    use_audio_in_video=True
)
```

**Parameters:**
- `conversation` (list or list of lists): Conversation history or batch of conversations
- `use_audio_in_video` (bool): Whether to extract audio from videos (default: False)

**Returns:**
- `audios` (list): Processed audio inputs
- `images` (list): Processed image inputs
- `videos` (list): Processed video inputs

**Supported input formats:**
- File paths
- URLs (with backend-dependent compatibility)
- Base64-encoded data

Sources: [README.md:649-657](), [README.md:700-704]()

## 3. Data Structures

### 3.1 Conversation Format

Conversations are represented as lists of message dictionaries, with each message having "role" and "content" fields.

**Example:**
```python
conversation = [
    {
        "role": "system",
        "content": [
            {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."}
        ],
    },
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "What's in this image?"},
            {"type": "image", "image": "/path/to/image.jpg"}
        ],
    },
]
```

**Roles:**
- `system`: System instructions (typically the first message)
- `user`: User messages
- `assistant`: Model responses

**Note:** For audio output, the system message must include the exact text shown above.

### 3.2 Content Types

Content items in messages can have different types:

**Text:**
```python
{"type": "text", "text": "Your text content here"}
```

**Image:**
```python
{"type": "image", "image": "/path/to/image.jpg"}  # Local file path
# or URL or base64-encoded string
```

**Audio:**
```python
{"type": "audio", "audio": "/path/to/audio.wav"}  # Local file path
# or URL or base64-encoded string
```

**Video:**
```python
{"type": "video", "video": "/path/to/video.mp4"}  # Local file path
# or URL or base64-encoded string
```

Sources: [README.md:681-694](), [README.md:846-850]()

## 4. Technical Specifications

### 4.1 GPU Memory Requirements

```mermaid
graph LR
    subgraph "Memory Requirements by Video Length"
        GB15["15s Video: 31.11 GB (BF16)"]
        GB30["30s Video: 41.85 GB (BF16)"]
        GB60["60s Video: 60.19 GB (BF16)"]
        FP32["FP32: Not recommended for videos"]
    end
```

**Notes:**
- The values represent theoretical minimum requirements
- Actual memory usage is typically at least 1.2x higher
- BF16 measurements are with Flash Attention 2 enabled

### 4.2 Video URL Compatibility

| Backend | HTTP | HTTPS |
|---------|------|-------|
| torchvision ≥ 0.19.0 | ✅ | ✅ |
| torchvision < 0.19.0 | ❌ | ❌ |
| decord | ✅ | ❌ |

**Notes:**
- The default backend can be overridden with environment variables:
  - `FORCE_QWENVL_VIDEO_READER=torchvision`
  - `FORCE_QWENVL_VIDEO_READER=decord`

### 4.3 Voice Options

| Voice Type | Gender | Description |
|------------|--------|-------------|
| Chelsie | Female | A honeyed, velvety voice with gentle warmth and luminous clarity |
| Ethan | Male | A bright, upbeat voice with infectious energy and warm, approachable vibe |

Sources: [README.md:720-741](), [README.md:731-741](), [README.md:896-912]()

## 5. Batch Processing

The API supports batch processing of inputs with mixed modality types.

```python
# Prepare batch of conversations
conversations = [conversation1, conversation2, conversation3, ...]

# Process batch
text = processor.apply_chat_template(conversations, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversations, use_audio_in_video=USE_AUDIO_IN_VIDEO)

# Create batch inputs
inputs = processor(
    text=text, 
    audio=audios, 
    images=images, 
    videos=videos, 
    return_tensors="pt", 
    padding=True,
    use_audio_in_video=USE_AUDIO_IN_VIDEO
)

# Batch inference (text-only output)
text_ids = model.generate(**inputs, use_audio_in_video=USE_AUDIO_IN_VIDEO, return_audio=False)
text = processor.batch_decode(text_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
```

**Limitations:**
- Batch processing is only supported with `return_audio=False` (text-only output)
- The batch can contain mixed media types

Sources: [README.md:744-832]()

## 6. Usage Flow Diagram

The following sequence diagram illustrates the typical flow when using the Qwen2.5-Omni API:

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Utils as qwen_omni_utils
    participant Proc as Qwen2_5OmniProcessor
    participant Model as Qwen2_5OmniForConditionalGeneration
    
    App->>App: Prepare conversation with media
    App->>Utils: process_mm_info(conversation, use_audio_in_video)
    Utils->>App: Return audios, images, videos
    App->>Proc: apply_chat_template(conversation)
    Proc->>App: Return formatted text
    App->>Proc: processor(text, audio, images, videos, use_audio_in_video)
    Proc->>App: Return input tensors
    App->>Model: generate(**inputs, use_audio_in_video, return_audio, speaker)
    Model->>App: Return text_ids and optionally audio
    App->>Proc: batch_decode(text_ids)
    Proc->>App: Return decoded text
```

Sources: [README.md:666-717]()

## 7. Common Usage Examples

### 7.1 Basic Usage with Text and Image

```python
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
import soundfile as sf

# Load model and processor
model = Qwen2_5OmniForConditionalGeneration.from_pretrained("Qwen/Qwen2.5-Omni-7B", torch_dtype="auto", device_map="auto")
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")

# Prepare conversation
conversation = [
    {
        "role": "system",
        "content": [
            {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."}
        ],
    },
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "What's in this image?"},
            {"type": "image", "image": "/path/to/image.jpg"}
        ],
    },
]

# Process inputs
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation)
inputs = processor(text=text, audio=audios, images=images, videos=videos, return_tensors="pt", padding=True)
inputs = inputs.to(model.device).to(model.dtype)

# Generate outputs
text_ids, audio = model.generate(**inputs)

# Process outputs
text = processor.batch_decode(text_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
print(text)

# Save audio output
sf.write("output.wav", audio.reshape(-1).detach().cpu().numpy(), samplerate=24000)
```

### 7.2 Video Processing with Audio

```python
# Prepare conversation with video
conversation = [
    {
        "role": "system",
        "content": [
            {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."}
        ],
    },
    {
        "role": "user",
        "content": [
            {"type": "video", "video": "https://example.com/video.mp4"},
        ],
    },
]

# Important: use_audio_in_video must be set consistently in all three places
USE_AUDIO_IN_VIDEO = True

# Process inputs
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation, use_audio_in_video=USE_AUDIO_IN_VIDEO)
inputs = processor(text=text, audio=audios, images=images, videos=videos, return_tensors="pt", padding=True, use_audio_in_video=USE_AUDIO_IN_VIDEO)
inputs = inputs.to(model.device).to(model.dtype)

# Generate outputs
text_ids, audio = model.generate(**inputs, use_audio_in_video=USE_AUDIO_IN_VIDEO)
```

### 7.3 Memory Optimization

```python
# Use Flash Attention 2 for better memory efficiency
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype=torch.bfloat16,
    device_map="auto",
    attn_implementation="flash_attention_2"
)

# Disable audio generation to save ~2GB of GPU memory
model.disable_talker()

# Must use return_audio=False after disabling talker
text_ids = model.generate(**inputs, return_audio=False)
```

### 7.4 Voice Selection

```python
# Generate with default female voice
text_ids, audio = model.generate(**inputs, speaker="Chelsie")

# Generate with male voice
text_ids, audio = model.generate(**inputs, speaker="Ethan")
```

Sources: [README.md:666-717](), [README.md:854-894](), [README.md:896-912](), [README.md:915-935]()

---

