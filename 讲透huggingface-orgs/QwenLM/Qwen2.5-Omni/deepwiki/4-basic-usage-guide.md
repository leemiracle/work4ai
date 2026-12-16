<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Omni · page 4 Basic Usage Guide · fetched 2026-11-18 -->

# Basic Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbooks/multi_round_omni_chatting.ipynb](cookbooks/multi_round_omni_chatting.ipynb)

</details>



This guide provides practical instructions for using the Qwen2.5-Omni model to process multimodal inputs and generate outputs. It covers the fundamental usage patterns, including loading the model, processing various input types, and generating responses. For more specific applications like audio processing or video analysis, refer to [Working with Audio](#4.1) and [Working with Video](#4.2).

## Getting Started

Qwen2.5-Omni is an end-to-end multimodal model capable of handling text, images, audio, and video inputs while generating both text and speech outputs. The model follows a Thinker-Talker architecture where the Thinker processes multimodal inputs and the Talker generates outputs.

### Basic Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant Processor as "Qwen2_5OmniProcessor"
    participant Utils as "process_mm_info"
    participant Model as "Qwen2_5OmniForConditionalGeneration"
    
    User->>Processor: conversation history
    Processor->>Processor: apply_chat_template()
    Processor->>Utils: process_mm_info(conversation, use_audio_in_video)
    Utils-->>Processor: audios, images, videos
    Processor->>Processor: tokenize & prepare tensors
    Processor-->>Model: inputs
    
    alt return_audio = True
        Model-->>User: text response + audio file
    else return_audio = False
        Model-->>User: text response only
    end
```

Sources: [README.md:662-718]()

## Installation Requirements

Before using Qwen2.5-Omni, ensure you have the required dependencies:

1. Install the latest version of Hugging Face Transformers:
```
pip uninstall transformers
pip install git+https://github.com/huggingface/transformers
pip install accelerate
```

2. Install the utility package for handling multimodal inputs:
```
pip install qwen-omni-utils[decord] -U
```

Sources: [README.md:639-657]()

## Loading the Model

### Using Hugging Face Transformers

```python
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor

# Basic loading
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B", 
    torch_dtype="auto", 
    device_map="auto"
)

processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")
```

### With Flash Attention 2 (Recommended)

```python
# First install Flash Attention 2
# pip install -U flash-attn --no-build-isolation

model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype="auto",
    device_map="auto",
    attn_implementation="flash_attention_2",
)
```

Sources: [README.md:662-682](), [README.md:914-936]()

## Basic Input Processing and Generation

The following example demonstrates using Qwen2.5-Omni with a video input:

```python
import soundfile as sf
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info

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
            {"type": "video", "video": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2.5-Omni/draw.mp4"},
        ],
    },
]

# Process inputs
USE_AUDIO_IN_VIDEO = True
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation, use_audio_in_video=USE_AUDIO_IN_VIDEO)
inputs = processor(text=text, audio=audios, images=images, videos=videos, return_tensors="pt", padding=True, use_audio_in_video=USE_AUDIO_IN_VIDEO)
inputs = inputs.to(model.device).to(model.dtype)

# Generate outputs
text_ids, audio = model.generate(**inputs, use_audio_in_video=USE_AUDIO_IN_VIDEO)

# Process outputs
text = processor.batch_decode(text_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
print(text)
sf.write(
    "output.wav",
    audio.reshape(-1).detach().cpu().numpy(),
    samplerate=24000,
)
```

Sources: [README.md:662-718]()

## Input Modalities and Processing

Qwen2.5-Omni supports various input modalities that are processed through a structured pipeline:

```mermaid
graph TD
    subgraph "Input Modalities"
        TextIn["Text Input"]
        ImageIn["Image Input"]
        AudioIn["Audio Input"]
        VideoIn["Video Input"]
    end
    
    subgraph "Processing Components"
        Chat["apply_chat_template() - Formats conversation"]
        MM["process_mm_info() - Processes multimedia"]
        Proc["processor() - Tokenizes and prepares tensors"]
    end
    
    subgraph "Model Inference"
        Generate["model.generate() - Produces outputs"]
    end
    
    subgraph "Output Modalities"
        TextOut["Text Output"]
        AudioOut["Audio Output (Optional)"]
    end
    
    TextIn --> Chat
    ImageIn & AudioIn & VideoIn --> MM
    
    Chat --> Proc
    MM --> Proc
    
    Proc --> Generate
    
    Generate --> TextOut
    Generate --> AudioOut
```

Sources: [README.md:662-718]()

### Conversation Format

Inputs to Qwen2.5-Omni are structured as conversations with different modality types:

| Modality | Format |
|----------|--------|
| Text | `{"type": "text", "text": "Your text here"}` |
| Image | `{"type": "image", "image": "/path/to/image.jpg"}` |
| Audio | `{"type": "audio", "audio": "/path/to/audio.wav"}` |
| Video | `{"type": "video", "video": "/path/to/video.mp4"}` |

Example of a multimodal conversation:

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
            {"type": "image", "image": "/path/to/image.jpg"},
            {"type": "audio", "audio": "/path/to/audio.wav"},
            {"type": "text", "text": "What's in this image and what do you hear in the audio?"},
        ],
    },
]
```

Sources: [README.md:747-815]()

## Key Configuration Options

### Audio in Video

When processing videos, you can choose whether to extract and use the audio track:

```python
# Enable audio in video - must be consistent across all three places
# 1. Data preprocessing
audios, images, videos = process_mm_info(conversation, use_audio_in_video=True)

# 2. Model processor
inputs = processor(text=text, audio=audios, images=images, videos=videos, 
                  return_tensors="pt", padding=True, use_audio_in_video=True)

# 3. Model inference
model.generate(**inputs, use_audio_in_video=True)
```

Sources: [README.md:856-871]()

### Audio Output Control

You can control whether the model generates audio output:

```python
# Option 1: Disable audio generation capability entirely (saves ~2GB GPU memory)
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype="auto",
    device_map="auto"
)
model.disable_talker()

# Option 2: Selectively disable audio for a specific generation
text_ids = model.generate(**inputs, return_audio=False)
```

Sources: [README.md:872-894]()

### Voice Type Selection

Qwen2.5-Omni supports two voice types for audio output:

| Voice Type | Gender | Description |
|------------|--------|-------------|
| Chelsie (default) | Female | A honeyed, velvety voice with gentle warmth and luminous clarity |
| Ethan | Male | A bright, upbeat voice with infectious energy and warm, approachable vibe |

```python
# Generate with female voice
text_ids, audio = model.generate(**inputs, speaker="Chelsie")

# Generate with male voice
text_ids, audio = model.generate(**inputs, speaker="Ethan")
```

Sources: [README.md:896-912]()

## Batch Processing

You can process multiple conversations with different modalities in a single batch:

```python
# Combine multiple conversations
conversations = [conversation1, conversation2, conversation3, conversation4]

# Process batch inputs
text = processor.apply_chat_template(conversations, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversations, use_audio_in_video=USE_AUDIO_IN_VIDEO)
inputs = processor(text=text, audio=audios, images=images, videos=videos, 
                  return_tensors="pt", padding=True, use_audio_in_video=USE_AUDIO_IN_VIDEO)

# Generate batch outputs (text only)
text_ids = model.generate(**inputs, use_audio_in_video=USE_AUDIO_IN_VIDEO, return_audio=False)
```

**Important**: Batch processing only works when `return_audio=False` since audio generation cannot be batched.

Sources: [README.md:747-815]()

## System Requirements and Performance Considerations

### GPU Memory Requirements

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16      | 31.11 GB  | 41.85 GB  | 60.19 GB  |

Note: Actual memory usage may be at least 1.2x higher than these theoretical minimums.

Sources: [README.md:720-741]()

### Video URL Compatibility

| Backend | HTTP | HTTPS |
|---------|------|-------|
| torchvision >= 0.19.0 | ✅ | ✅ |
| torchvision < 0.19.0 | ❌ | ❌ |
| decord | ✅ | ❌ |

You can force a specific backend with environment variables:
```
FORCE_QWENVL_VIDEO_READER=torchvision
# or
FORCE_QWENVL_VIDEO_READER=decord
```

Sources: [README.md:732-741]()

## Prompt for Audio Output

If you need audio output, you must use a specific system prompt:

```python
{
    "role": "system",
    "content": [
        {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."}
    ]
}
```

Without this exact system prompt, audio output may not work as expected.

Sources: [README.md:844-853]()

## Customization Settings

Since Qwen2.5-Omni does not support direct prompt settings when using audio output, you can control the model's behavior by adding instructions at the beginning of the conversation:

```python
conversation = [
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "You are a shopping guide, now responsible for introducing various products."},
        ],
    },
    {
        "role": "assistant",
        "content": [
            {"type": "text", "text": "Sure, I got it."},
        ],
    },
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "Tell me about this product."},
            {"type": "image", "image": "/path/to/product.jpg"}
        ],
    },
]
```

Sources: [README.md:1016-1041]()

## Troubleshooting

### Common Issues

1. `KeyError: 'qwen2_5_omni'` - This occurs when using an outdated version of transformers. Update to the latest version or use the provided Docker image.

2. Video loading issues - Verify that you have the correct backend (torchvision or decord) and check URL compatibility.

3. Audio output not working - Ensure you're using the correct system prompt and that `return_audio=True` when generating.

Sources: [README.md:639-648]()

## Advanced Use Cases

For more complex usage scenarios, refer to the cookbooks provided in the repository:

1. [Universal Audio Understanding](#4.1) - For speech recognition, translation, and audio analysis
2. [Voice Chatting](#4.1) - For voice input and output interactions
3. [Screen Recording Interaction](#4.2) - For analyzing screen recordings
4. [Video Information Extraction](#4.2) - For extracting information from videos
5. [Domain-Specific Applications](#4.3) - For music and mathematics tasks

Sources: [README.md:938-948]()

## Next Steps

For deployment options including vLLM and Docker, see [Deployment Options](#5). For API integration, see [API Integration](#5.4). For advanced configurations like performance optimization and memory management, see [Advanced Configuration](#7).

Sources: [README.md:1093-1152]()

---

