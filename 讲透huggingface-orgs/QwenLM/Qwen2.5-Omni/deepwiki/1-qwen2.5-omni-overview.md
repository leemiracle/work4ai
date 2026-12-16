<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Omni · page 1 Qwen2.5-Omni Overview · fetched 2026-11-18 -->

# Qwen2.5-Omni Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a technical overview of Qwen2.5-Omni, a flagship end-to-end multimodal model in the Qwen series. It covers the model's architecture, key components, capabilities, and how these elements work together to enable multimodal perception and generation. For specific implementation details about model classes and processors, see [Model and Processor Classes](#6.1). For deployment instructions, see [Deployment Options](#5).

## Introduction

Qwen2.5-Omni is an end-to-end multimodal language model that processes multiple input modalities (text, images, audio, and video) while generating both text and speech outputs in a streaming manner. It features a novel Thinker-Talker architecture with Time-aligned Multimodal RoPE (TMRoPE) position embedding that synchronizes timestamps of different modalities for enhanced cross-modal understanding.

## Architecture Overview

### Thinker-Talker Architecture

Qwen2.5-Omni employs a Thinker-Talker architecture that separates perception from generation:

```mermaid
flowchart TD
    subgraph "Qwen2_5OmniForConditionalGeneration"
        subgraph "Thinker"
            Perception["Multimodal Perception"]
            TMRoPE["TMRoPE Position Encoding"]
            CrossModal["Cross-modal Understanding"]
        end
        
        subgraph "Talker"
            TextGen["Text Generation"]
            SpeechGen["Speech Synthesis"]
        end
    end
    
    Inputs[/"Text, Images, Audio, Video"/] --> Perception
    Perception --> TMRoPE
    TMRoPE --> CrossModal
    CrossModal --> TextGen
    CrossModal --> SpeechGen
    TextGen --> TextOut[/"Text Response"/]
    SpeechGen --> AudioOut[/"Speech Output"/]
```

The architecture consists of:

1. **Thinker**: Handles multimodal perception and understanding
   - Processes diverse input modalities
   - Uses TMRoPE to align temporal information across modalities
   - Enables cross-modal reasoning and comprehension

2. **Talker**: Manages output generation
   - Produces text responses based on multimodal understanding
   - Synthesizes natural speech when audio output is requested

Sources: [README.md:75-79]()

### Core Implementation Components

The implementation is organized around these key components:

```mermaid
classDiagram
    class Qwen2_5OmniForConditionalGeneration {
        +generate()
        +disable_talker()
    }
    
    class Qwen2_5OmniProcessor {
        +apply_chat_template()
        +__call__()
        +batch_decode()
    }
    
    class process_mm_info {
        +process audio data
        +process image data
        +process video data
    }
    
    process_mm_info --> Qwen2_5OmniProcessor: provides processed media
    Qwen2_5OmniProcessor --> Qwen2_5OmniForConditionalGeneration: prepares inputs
```

- **Qwen2_5OmniForConditionalGeneration**: The main model class implementing both Thinker and Talker components
- **Qwen2_5OmniProcessor**: Handles tokenization and preparation of inputs
- **process_mm_info()**: Utility function for processing multimodal data

Sources: [README.md:60-62]()

## Input and Output Processing

### Data Flow Pipeline

The following sequence diagram illustrates the typical processing flow:

```mermaid
sequenceDiagram
    participant User
    participant Processor as Qwen2_5OmniProcessor
    participant Utils as process_mm_info
    participant Model as Qwen2_5OmniForConditionalGeneration
    
    User->>Processor: conversation with multimodal content
    Processor->>Processor: apply_chat_template()
    Processor->>Utils: process_mm_info(conversation, use_audio_in_video)
    Utils-->>Processor: processed audios, images, videos
    Processor->>Processor: tokenize & prepare tensors
    Processor-->>Model: formatted inputs
    
    Note over Model: Thinker processes multimodal inputs
    
    Model->>Model: generate(use_audio_in_video, return_audio, speaker)
    
    alt return_audio = True
        Model-->>User: text response + audio file
    else return_audio = False
        Model-->>User: text response only
    end
```

This pipeline enables:
1. Seamless processing of mixed-modality inputs
2. Token-wise alignment of different modalities
3. Option to generate either text-only or text+speech outputs

Sources: [README.md:700-714]()

### Input Modalities

Qwen2.5-Omni supports comprehensive input modalities:

| Modality | Supported Formats | Processing Path |
|----------|-------------------|-----------------|
| Text     | Plain text        | Direct tokenization |
| Images   | Local files, URLs, Base64 | Processed via `process_mm_info()` |
| Audio    | WAV, MP3, etc. (local files, URLs) | Processed via `process_mm_info()` |
| Video    | MP4, etc. (local files, URLs) | Processed via `process_mm_info()`, with option to extract audio |

Sources: [README.md:681-693]()

## Key Capabilities

Qwen2.5-Omni offers several distinctive features:

### Multimodal Understanding

The model demonstrates strong capabilities across modalities:

```mermaid
graph TD
    subgraph "Qwen2.5-Omni Capabilities"
        Core["Multimodal Understanding & Generation"]
        
        Core --> Text["Text Processing"]
        Core --> Vision["Visual Understanding"]
        Core --> Audio["Audio Processing"]
        Core --> Speech["Speech Generation"]
        
        Vision --> Images["Image Understanding"]
        Vision --> Videos["Video Understanding"]
        
        Audio --> ASR["Speech Recognition"]
        Audio --> S2TT["Speech-to-Text Translation"]
        Audio --> SER["Speech Emotion Recognition"]
        Audio --> VSC["Vocal Sound Classification"]
        Audio --> Music["Music Understanding"]
    end
```

### Performance Benchmarks

Qwen2.5-Omni demonstrates strong performance across various benchmarks:

| Benchmark | Score | Description |
|-----------|-------|-------------|
| OmniBench | 56.13% (SOTA) | Multimodal understanding of speech, sound events, and music |
| MMMU | 59.2% | Multimodal university-level knowledge comprehension |
| MVBench | 70.3% (SOTA) | Video understanding |
| MMAU | Strong performance | Audio understanding across various categories |
| Common Voice | Strong performance on multiple languages | Speech recognition |
| CoVoST2 | Strong performance | Speech-to-text translation |

Sources: [README.md:81-87]()

### Voice Output Capabilities

The model supports two distinct voice types for speech generation:

| Voice Type | Gender | Description |
|------------|--------|-------------|
| Chelsie    | Female | A honeyed, velvety voice with gentle warmth and clarity |
| Ethan      | Male   | A bright, upbeat voice with infectious energy |

Sources: [README.md:898-903]()

## Usage Example

Below is a basic example for using Qwen2.5-Omni:

```python
import soundfile as sf
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info

# Load model and processor
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B", 
    torch_dtype="auto", 
    device_map="auto"
)
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")

# Set up conversation with multimodal content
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
            {"type": "video", "video": "path/to/video.mp4"},
            {"type": "text", "text": "What's happening in this video?"}
        ],
    },
]

# Process inputs
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation, use_audio_in_video=True)
inputs = processor(
    text=text, 
    audio=audios, 
    images=images, 
    videos=videos, 
    return_tensors="pt", 
    padding=True, 
    use_audio_in_video=True
)
inputs = inputs.to(model.device).to(model.dtype)

# Generate response
text_ids, audio = model.generate(**inputs, use_audio_in_video=True)

# Process output
text = processor.batch_decode(text_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
print(text)
sf.write("output.wav", audio.reshape(-1).detach().cpu().numpy(), samplerate=24000)
```

Sources: [README.md:662-714]()

## Configuration Options

Qwen2.5-Omni provides several customization options:

### Audio Output Control

You can control whether the model generates audio:

```python
# Disable Talker completely to save memory
model.disable_talker()  # Saves ~2GB of GPU memory

# Or selectively disable audio output for specific generations
text_ids = model.generate(**inputs, return_audio=False)
```

Sources: [README.md:872-894]()

### Voice Type Selection

You can specify the voice type for audio output:

```python
# Generate with female voice (default)
text_ids, audio = model.generate(**inputs, speaker="Chelsie")

# Generate with male voice
text_ids, audio = model.generate(**inputs, speaker="Ethan")
```

Sources: [README.md:904-912]()

### Performance Optimization

For better performance, you can enable Flash Attention 2:

```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    device_map="auto",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

Sources: [README.md:917-934]()

## Deployment Options

Qwen2.5-Omni can be deployed through various methods:

```mermaid
graph TD
    Model["Qwen2.5-Omni Model"] --> Local["Local Deployment"]
    Model --> Cloud["Cloud Services"]
    
    subgraph "Local Deployment"
        Local --> HF["Hugging Face Transformers"]
        Local --> MS["ModelScope"]
        Local --> VL["vLLM"]
        Local --> Docker["Docker Container"]
        
        VL --> TextOnly["Text-only Output"]
        VL --> TextAudio["Text+Audio Output"]
        
        Docker --> WebDemo["Web Demo UI"]
    end
    
    subgraph "Cloud Services"
        Cloud --> API["OpenAI-compatible API"]
        Cloud --> QwenChat["Qwen Chat Platform"]
    end
```

For detailed deployment instructions, see [Deployment Options](#5), [vLLM Deployment](#5.3), and [Docker Deployment](#5.1).

Sources: [README.md:1051-1086](), [README.md:1093-1152]()

## Memory Requirements

Minimum GPU memory requirements for different video lengths:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| BF16 with FA2 | 31.11 GB | 41.85 GB | 60.19 GB |
| FP32 | 93.56 GB | Not Recommended | Not Recommended |

Note: Actual memory usage is typically at least 1.2 times higher than these theoretical minimums.

Sources: [README.md:723-729]()

---

