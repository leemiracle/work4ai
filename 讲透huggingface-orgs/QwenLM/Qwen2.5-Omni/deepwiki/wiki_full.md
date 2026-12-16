# Page: Qwen2.5-Omni Overview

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

# Page: Key Features and Benchmarks

# Key Features and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Purpose and Scope

This page documents the key features and performance benchmarks of the Qwen2.5-Omni model. It focuses specifically on the model's distinguishing capabilities across text, image, audio, and video modalities, and provides detailed performance comparisons with other models. For information about the model's architecture, see [System Architecture](#2), and for details on supported input and output modalities, see [Input and Output Modalities](#2.1).

## Key Features

Qwen2.5-Omni is an end-to-end multimodal model with several innovative features:

1. **Thinker-Talker Architecture**: An innovative dual-component architecture where the "Thinker" handles multimodal perception and cross-modal understanding, while the "Talker" manages text and speech generation.

2. **TMRoPE Position Embedding**: A novel position embedding technique that synchronizes timestamps of video inputs with audio for better temporal alignment in multimodal processing.

3. **Real-Time Voice and Video Interaction**: Architecture designed specifically for fully real-time interactions, supporting chunked input processing and immediate output generation.

4. **Natural Speech Generation**: Robust speech synthesis capabilities that outperform many existing streaming and non-streaming alternatives in naturalness and content accuracy.

5. **Strong Cross-Modal Performance**: Exceptional performance across all modalities when benchmarked against similarly sized single-modality models.

### Key Architectural Elements

```mermaid
flowchart TD
    subgraph "Qwen2.5-Omni Architecture"
        subgraph "Thinker Component"
            QM["QwenModel"]
            TMR["TMRoPE"]
            MP["Multimodal Perception"]
            CM["Cross-modal Understanding"]
        end
        
        subgraph "Talker Component"
            TG["Text Generation"]
            SG["Speech Generation"]
        end
        
        QM --> TMR
        TMR --> MP
        MP --> CM
        CM --> TG
        CM --> SG
    end
    
    subgraph "Input Modalities"
        T["Text"]
        I["Images"]
        A["Audio"]
        V["Video"]
    end
    
    subgraph "Output Modalities"
        TO["Text Output"]
        AO["Audio Output"]
    end
    
    T --> QM
    I --> QM
    A --> QM
    V --> QM
    
    TG --> TO
    SG --> AO
```

Sources: [README.md:63-73]()

## Benchmark Performance Overview

Qwen2.5-Omni has been evaluated across a wide range of benchmarks covering various modalities. The following sections highlight its performance compared to other models.

### Performance by Domain

```mermaid
graph TD
    subgraph "Qwen2.5-Omni Benchmark Performance"
        subgraph "Multimodal"
            M1["OmniBench: 56.13% (SOTA)"]
            M2["MMMU: 59.2%"]
        end
        
        subgraph "Audio"
            A1["ASR (Common Voice): Multiple SOTA"]
            A2["S2TT (CoVoST2): SOTA on en-de, zh-en"]
            A3["Audio Reasoning (MMAU): 65.60% (SOTA)"]
            A4["VoiceBench: 74.12% (SOTA)"]
        end
        
        subgraph "Vision"
            V1["MMStar: 64.0% (SOTA)"]
            V2["MVBench: 70.3% (SOTA)"]
            V3["EgoSchema: 68.6% (SOTA)"]
        end
        
        subgraph "Text"
            T1["GSM8K: 88.7%"]
            T2["MMLU-redux: 71.0%"]
        end
        
        subgraph "Speech Generation"
            S1["SEED: Strong performance"]
        end
    end
```

Sources: [README.md:81-83]()

### Multimodal Understanding (OmniBench)

Qwen2.5-Omni achieves state-of-the-art performance on OmniBench, a comprehensive benchmark for multimodal understanding:

| Model | Speech | Sound Event | Music | Average |
|-------|--------|-------------|-------|---------|
| Qwen2.5-Omni-7B | **55.25%** | **60.00%** | 52.83% | **56.13%** |
| Gemini-1.5-Pro | 42.67% | 42.26% | 46.23% | 42.91% |
| Baichuan-Omni-1.5 | - | - | - | 42.90% |
| MiniCPM-o | - | - | - | 40.50% |
| UnifiedIO2-xlarge | 39.56% | 36.98% | 29.25% | 38.00% |
| video-SALMONN | 34.11% | 31.70% | **56.60%** | 35.64% |

Sources: [README.md:89-134]()

### Audio Processing Capabilities

#### Audio Reasoning (MMAU)

| Model | Sound | Music | Speech | Average |
|-------|-------|-------|--------|---------|
| Qwen2.5-Omni-7B | **67.87%** | **69.16%** | **59.76%** | **65.60%** |
| Gemini-Pro-V1.5 | 56.75% | 49.40% | 58.55% | 54.90% |
| Qwen2-Audio | 54.95% | 50.98% | 42.04% | 49.20% |

Sources: [README.md:387-398]()

#### Automatic Speech Recognition (ASR)

Selected results from key ASR benchmarks:

| Dataset | Metric | Qwen2.5-Omni-7B | Best Model | Best Score |
|---------|--------|-----------------|------------|------------|
| Librispeech test-other | WER | 3.4 | Seed-ASR-Multilingual | **2.8** |
| Common Voice 15 (en) | WER | **7.6** | MinMo | 7.9 |
| Common Voice 15 (zh) | WER | **5.2** | Qwen2-Audio | 6.9 |
| Fleurs (zh) | WER | **3.0** | MinMo | 3.0 |

Sources: [README.md:144-277]()

#### Speech-to-Text Translation (S2TT)

Performance on CoVoST2 translation tasks:

| Language Pair | Qwen2.5-Omni-7B | Best Model | Best Score |
|---------------|-----------------|------------|------------|
| en-de | **30.2** | Qwen2.5-Omni-7B | 30.2 |
| de-en | 37.7 | MinMo | **39.9** |
| en-zh | 41.4 | MiniCPM-o | **48.2** |
| zh-en | **29.4** | Qwen2.5-Omni-7B | 29.4 |

Sources: [README.md:282-313]()

#### Voice Chatting (VoiceBench)

| Model | AlpacaEval | CommonEval | SD-QA | MMSU | Avg |
|-------|------------|------------|-------|------|-----|
| Qwen2.5-Omni-7B | 4.49 | 3.93 | **55.71** | **61.32** | **74.12** |
| Ultravox-v0.4.1-LLaMA-3.1-8B | **4.55** | 3.90 | 53.35 | 47.17 | 71.45 |
| MiniCPM-o | 4.42 | **4.15** | 50.72 | 54.78 | 71.69 |
| Baichuan-Omni-1.5 | 4.50 | 4.05 | 43.40 | 57.25 | 71.14 |

Sources: [README.md:403-467]()

### Image Understanding

Qwen2.5-Omni performs competitively on various image understanding benchmarks:

| Dataset | Qwen2.5-Omni-7B | Qwen2.5-VL-7B | GPT-4o-mini |
|---------|-----------------|---------------|-------------|
| MMMU (val) | 59.2 | 58.6 | **60.0** |
| MathVista (testmini) | 67.9 | 68.2 | 52.5 |
| MMVet (turbo) | 66.8 | 67.1 | 66.9 |
| MMStar | **64.0** | 63.9 | 54.8 |
| MME (sum) | 2340 | 2347 | 2003 |

Sources: [README.md:474-495]()

### Video Understanding

On video understanding tasks, Qwen2.5-Omni achieves state-of-the-art results:

| Dataset | Qwen2.5-Omni-7B | Other Best | Qwen2.5-VL-7B | GPT-4o-mini |
|---------|-----------------|------------|---------------|-------------|
| MVBench | **70.3** | 67.2 | 69.6 | - |
| EgoSchema (test) | **68.6** | 63.2 | 65.0 | - |
| Video-MME (w/ sub) | **72.4** | 67.9 | 71.6 | - |

Sources: [README.md:516-520]()

### Zero-shot Speech Generation

For speech generation, Qwen2.5-Omni demonstrates strong capabilities in content consistency and speaker similarity:

| Metric | Dataset | Qwen2.5-Omni-7B (RL) | Best Model | Best Score |
|--------|---------|----------------------|------------|------------|
| Content Consistency | SEED test-zh | 1.42 | Seed-TTS_RL | **1.00** |
| Content Consistency | SEED test-en | 2.32 | F5-TTS | **1.83** |
| Content Consistency | SEED test-hard | 6.54 | Seed-TTS_RL | **6.42** |
| Speaker Similarity | SEED test-zh | 0.754 | Seed-TTS_RL | **0.801** |
| Speaker Similarity | SEED test-en | 0.641 | Seed-TTS_RL | **0.766** |
| Speaker Similarity | SEED test-hard | 0.752 | Seed-TTS_RL | **0.782** |

Sources: [README.md:533-612]()

### Text Understanding

While focused on multimodal capabilities, Qwen2.5-Omni also performs well on text-only benchmarks:

| Dataset | Qwen2.5-Omni-7B | Qwen2.5-7B | Qwen2-7B | Llama3.1-8B | Gemma2-9B |
|---------|-----------------|------------|----------|-------------|-----------|
| MMLU-redux | 71.0 | **75.4** | 67.3 | 67.2 | 72.8 |
| GSM8K | 88.7 | **91.6** | 85.7 | 84.5 | 76.7 |
| HumanEval | 78.7 | **84.8** | 79.9 | 72.6 | 68.9 |
| MBPP | 73.2 | **79.2** | 67.2 | 69.6 | 74.9 |

Sources: [README.md:620-631]()

## Key Components and Benchmark Relationship

The following diagram illustrates how different components of the Qwen2.5-Omni architecture contribute to its performance on various benchmarks:

```mermaid
flowchart TD
    subgraph "Qwen2_5OmniForConditionalGeneration Class"
        subgraph "Thinker"
            QM["QwenModel"]
            PE["TMRoPE"]
            MHA["MultiheadAttention"]
            MLP["MLP Layers"]
        end
        
        subgraph "Talker"
            LMH["LMHead"]
            AH["AudioHead"]
        end
    end
    
    QM --> PE
    PE --> MHA
    MHA --> MLP
    MLP --> LMH
    MLP --> AH
    
    subgraph "Benchmarks"
        B1["OmniBench: 56.13% (SOTA)"]
        B2["MMAU: 65.60% (SOTA)"]
        B3["MVBench: 70.3% (SOTA)"]
        B4["ASR: Multiple SOTA"]
        B5["MMMU: 59.2%"]
        B6["GSM8K: 88.7%"]
        B7["SEED: Strong Performance"]
    end
    
    QM --> B1
    QM --> B2
    PE --> B3
    MHA --> B4
    MLP --> B5
    LMH --> B6
    AH --> B7
```

Sources: [README.md:76-79](), [README.md:81-83]()

## Supported Voice Types

Qwen2.5-Omni supports two voice types for speech generation:

| Voice Type | Gender | Description |
|------------|--------|-------------|
| Chelsie | Female | A honeyed, velvety voice that carries a gentle warmth and luminous clarity |
| Ethan | Male | A bright, upbeat voice with infectious energy and a warm, approachable vibe |

Sources: [README.md:898-903]()

## Hardware Requirements

The minimum GPU memory requirements for running Qwen2.5-Omni with different video lengths:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32 | 93.56 GB | Not Recommended | Not Recommended |
| BF16 with Flash Attention 2 | 31.11 GB | 41.85 GB | 60.19 GB |

Note: Actual memory usage is typically at least 1.2 times higher than these theoretical minimums.

Sources: [README.md:723-728]()

## Performance Across Key Benchmarks

This diagram demonstrates Qwen2.5-Omni's performance across key benchmarks compared to other models, highlighting its versatility and strength across modalities:

```mermaid
graph LR
    subgraph "Benchmark Performance"
        subgraph "Audio Processing"
            A1["Common Voice (en): 7.6% WER"]
            A2["MMAU: 65.6%"]
            A3["VoiceBench: 74.12%"]
        end
        
        subgraph "Vision Processing"
            V1["MMMU: 59.2%"]
            V2["MMStar: 64.0%"]
            V3["MVBench: 70.3%"]
        end
        
        subgraph "Multimodal"
            M1["OmniBench: 56.13%"]
        end
        
        subgraph "Language"
            L1["GSM8K: 88.7%"]
            L2["MMLU-redux: 71.0%"]
        end
    end
    
    Q["Qwen2.5-Omni-7B"] --> A1
    Q --> A2
    Q --> A3
    Q --> V1
    Q --> V2
    Q --> V3
    Q --> M1
    Q --> L1
    Q --> L2
    
    style A1 stroke:#333,stroke-width:1px
    style A2 stroke:#333,stroke-width:1px
    style A3 stroke:#333,stroke-width:1px
    style V1 stroke:#333,stroke-width:1px
    style V2 stroke:#333,stroke-width:1px
    style V3 stroke:#333,stroke-width:1px
    style M1 stroke:#333,stroke-width:1px
    style L1 stroke:#333,stroke-width:1px
    style L2 stroke:#333,stroke-width:1px
    style Q stroke:#333,stroke-width:2px
```

Sources: [README.md:81-83]()

## Conclusion

Qwen2.5-Omni represents a significant advancement in multimodal AI models, demonstrating state-of-the-art performance across various modalities. The model's Thinker-Talker architecture with TMRoPE position embedding enables effective end-to-end processing of diverse inputs and generation of both text and speech outputs.

The model's exceptional performance on benchmarks including OmniBench (56.13%), MMAU (65.60%), MVBench (70.3%), and various audio processing tasks demonstrates its versatility and effectiveness across modalities. Its ability to handle text, images, audio, and video inputs while generating both text and speech outputs makes it suitable for a wide range of applications.

For practical usage examples and implementation details, see [Basic Usage Guide](#4), [Working with Audio](#4.1), and [Working with Video](#4.2).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document outlines the system architecture of Qwen2.5-Omni, focusing on the core Thinker-Talker architecture, TMRoPE position embedding, primary components, and their interactions. For information about model capabilities and benchmarks, see [Key Features and Benchmarks](#1.1), and for installation instructions, see [Installation and Setup](#3).

## Thinker-Talker Architecture Overview

Qwen2.5-Omni uses a novel end-to-end multimodal architecture organized into Thinker and Talker components that enable perception of multiple input modalities and generation of text and speech outputs.

```mermaid
flowchart TD
    subgraph "Thinker Component"
        Perception["Multimodal Perception"]
        TMRoPE["TMRoPE Position Encoding"]
        CrossModal["Cross-modal Understanding"]
    end
    
    subgraph "Talker Component"
        TextGen["Text Generation"]
        SpeechGen["Speech Synthesis"]
    end
    
    Inputs["Text, Images, Audio, Video"] --> Perception
    Perception --> TMRoPE
    TMRoPE --> CrossModal
    CrossModal --> TextGen
    CrossModal --> SpeechGen
    
    TextGen --> TextOut["Text Output"]
    SpeechGen --> AudioOut["Audio Output"]
```

The Thinker component handles perception and understanding of multimodal inputs, while the Talker component generates responses in text and speech formats. This architecture enables true end-to-end processing from raw multimodal input to synthesized output.

Sources: [README.md:63-66](), [README.md:76-79]()

## Core Components

### Thinker Component

The Thinker component consists of three main elements:

1. **Multimodal Perception**: Processes different input modalities (text, images, audio, video)
2. **TMRoPE (Time-aligned Multimodal RoPE)**: A novel position embedding technique that synchronizes timestamps of video inputs with audio
3. **Cross-modal Understanding**: Integrates information across modalities for comprehensive understanding

This component enables the model to process diverse modalities and understand relationships between elements in different modalities, such as matching visual events with their associated sounds in videos.

Sources: [README.md:65-65](), [README.md:76-79]()

### Talker Component

The Talker component handles generation and consists of:

1. **Text Generation**: Produces text responses based on the understanding from the Thinker
2. **Speech Synthesis**: Creates natural speech output for voice responses

The Talker can operate in text-only mode (to save memory) or in full mode to provide both text and speech outputs in a streaming manner.

Sources: [README.md:66-66](), [README.md:76-79]()

### TMRoPE Position Encoding

```mermaid
flowchart LR
    subgraph "TMRoPE (Time-aligned Multimodal RoPE)"
        direction TB
        VideoFrames["Video Frames"] --> VideoTiming["Frame Timestamps"]
        AudioStream["Audio Stream"] --> AudioTiming["Audio Timestamps"]
        VideoTiming --> Alignment["Temporal Alignment"]
        AudioTiming --> Alignment
        Alignment --> Embedding["Position Embedding"]
    end
    
    Embedding --> Transformer["Transformer Layers"]
```

TMRoPE (Time-aligned Multimodal RoPE) is a key innovation that enables effective multimodal processing:

- Aligns the temporal dimensions of video and audio inputs
- Synchronizes timestamps between visual and audio modalities
- Enables the model to understand relationships between visual elements and their corresponding sounds
- Extends rotary position embedding to handle multimodal temporal data

This position embedding technique is crucial for tasks that involve temporal correlation between audio and visual content.

Sources: [README.md:65-65](), [README.md:76-79]()

## Input and Output Processing

### Input Modalities

The system supports multiple input modalities:

| Modality | Description | Processing |
|----------|-------------|------------|
| Text | Standard text input | Tokenized directly by the processor |
| Images | Static visual content | Processed into visual embeddings |
| Audio | Sound input (speech, music, etc.) | Converted to audio embeddings |
| Video | Moving visual content | Processed as frame sequences with optional audio |

When working with videos, the `use_audio_in_video` parameter determines whether the audio track is processed as part of the input.

Sources: [README.md:56-57](), [README.md:856-871]()

### Data Flow Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Processor as "Qwen2_5OmniProcessor"
    participant Utils as "process_mm_info()"
    participant Model as "Qwen2_5OmniForConditionalGeneration"
    
    User->>Processor: conversation history
    Processor->>Processor: apply_chat_template()
    Processor->>Utils: process_mm_info(conversation, use_audio_in_video)
    Utils-->>Processor: audios, images, videos
    Processor->>Processor: tokenize & prepare tensors
    Processor-->>Model: inputs
    
    Note over Model: Thinker processes multimodal inputs
    
    Model->>Model: generate(use_audio_in_video, return_audio, speaker)
    
    alt return_audio = True
        Model-->>User: text response + audio file
    else return_audio = False
        Model-->>User: text response only
    end
```

The data processing pipeline follows these steps:

1. User provides conversation history with potentially multimodal content
2. The `Qwen2_5OmniProcessor` prepares the input using `apply_chat_template()`
3. The processor calls `process_mm_info()` to extract and process audio, images, and videos
4. The processor tokenizes and prepares tensor inputs for the model
5. The `Qwen2_5OmniForConditionalGeneration` model processes the inputs through the Thinker component
6. The model generates outputs based on configuration parameters

Sources: [README.md:663-714]()

### Output Configuration

Qwen2.5-Omni can be configured to produce different types of output:

1. **Text-only mode**:
   - Use `model.disable_talker()` to save approximately 2GB of GPU memory
   - Set `return_audio=False` in the `generate()` method

2. **Text and Speech mode**:
   - Requires the specific system prompt: "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."
   - Can customize the voice using the `speaker` parameter

| Voice Type | Gender | Description |
|------------|--------|-------------|
| Chelsie    | Female | A honeyed, velvety voice with gentle warmth and luminous clarity |
| Ethan      | Male   | A bright, upbeat voice with infectious energy and warm approachability |

Sources: [README.md:842-855](), [README.md:872-912]()

## Code Structure

### Main Classes and Utilities

```mermaid
classDiagram
    class Qwen2_5OmniForConditionalGeneration {
        +generate(use_audio_in_video, return_audio, speaker)
        +disable_talker()
    }
    
    class Qwen2_5OmniProcessor {
        +apply_chat_template()
        +tokenize()
        +__call__(text, audio, images, videos, use_audio_in_video)
        +batch_decode()
    }
    
    class process_mm_info {
        +process_mm_info(conversation, use_audio_in_video)
    }
    
    Qwen2_5OmniProcessor ..> process_mm_info : uses
    Qwen2_5OmniProcessor --> Qwen2_5OmniForConditionalGeneration : prepares input for
```

The codebase is organized around three primary components:

1. **`Qwen2_5OmniForConditionalGeneration`**:
   - The core model class implementing the Thinker-Talker architecture
   - Processes inputs through the Thinker component
   - Generates outputs through the Talker component
   - Provides configuration options for audio output and speaker selection
   - Includes the `disable_talker()` method to optimize memory usage

2. **`Qwen2_5OmniProcessor`**:
   - Handles preprocessing of inputs and postprocessing of outputs
   - Applies the chat template to conversation history
   - Tokenizes text inputs
   - Prepares tensor inputs for the model
   - Decodes output tokens into text

3. **`qwen_omni_utils`**:
   - Contains utility functions like `process_mm_info()`
   - Extracts and processes audio, images, and videos from conversation history
   - Handles different input formats including file paths, URLs, and base64-encoded data

Sources: [README.md:668-669](), [README.md:700-707]()

### Integration Example

Here's a typical integration flow for using the Qwen2.5-Omni architecture:

```mermaid
flowchart TD
    Start["Start"] --> LoadModel["Load Model & Processor"]
    LoadModel --> PrepareConversation["Prepare Conversation"]
    PrepareConversation --> ProcessChat["process_mm_info() & apply_chat_template()"]
    ProcessChat --> ModelInput["Prepare Tensor Inputs"]
    ModelInput --> Generate["Call model.generate()"]
    Generate --> ParseOutput["Parse Text & Audio Output"]
    ParseOutput --> End["End"]
```

This flow represents the typical sequence of operations in [README.md:663-714](), which demonstrates how the various components interact to process multimodal inputs and generate outputs.

Sources: [README.md:663-714]()

## Performance Considerations

### Memory Requirements

Minimum GPU memory requirements depend on input modalities and precision:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16      | 31.11 GB  | 41.85 GB  | 60.19 GB  |

Note: Actual memory usage is typically at least 1.2 times higher than the theoretical minimum.

Sources: [README.md:721-726]()

### Optimization Options

1. **Flash Attention 2**:
   - Install with: `pip install -U flash-attn --no-build-isolation`
   - Requires compatible hardware
   - Only works with `torch.float16` or `torch.bfloat16` precision
   - Enable with `attn_implementation="flash_attention_2"` when loading the model

2. **Thinker-only Mode**:
   - Use `model.disable_talker()` after initializing the model
   - Saves approximately 2GB of GPU memory
   - Only text output will be available (`return_audio` must be `False`)

3. **Batch Processing**:
   - Available when `return_audio=False`
   - Can process mixed batches with different modality combinations

Sources: [README.md:914-934](), [README.md:872-892]()

## Deployment Options

Qwen2.5-Omni supports multiple deployment methods to accommodate different use cases:

```mermaid
flowchart TB
    subgraph "Qwen2.5-Omni Deployment"
        Model["Qwen2.5-Omni"] --> Local["Local Deployment"]
        Model --> Cloud["Cloud Services"]
        
        subgraph "Local Deployment"
            Local --> HF["Hugging Face Transformers"]
            Local --> MS["ModelScope"]
            Local --> VL["vLLM"]
            Local --> Docker["Docker Container"]
            
            HF --> WebUI["Web UI Demo"]
            VL --> BatchInf["Batch Inference"]
            VL --> APIServer["API Server"]
            Docker --> WebUIDocker["Web UI Demo"]
        end
        
        subgraph "Cloud Services"
            Cloud --> OAIAPI["OpenAI-compatible API"]
            Cloud --> DashScope["Aliyun DashScope"]
        end
    end
```

1. **Hugging Face Transformers**:
   - Standard deployment using the Transformers library
   - Supports all features including audio output
   - Can be accelerated using Flash Attention 2

2. **ModelScope**:
   - Optimized for users in mainland China
   - Uses `snapshot_download` to handle network issues

3. **vLLM**:
   - Optimized inference performance
   - Two main usage options:
     - End-to-end offline inference with support for audio output
     - API server with OpenAI-compatible interface (text output only)

4. **Docker**:
   - Pre-built environment for easier deployment
   - Includes all dependencies and can run the web demo

5. **API Services**:
   - OpenAI-compatible API and Aliyun DashScope
   - Provides hosted inference without local setup

Sources: [README.md:1093-1152](), [README.md:1154-1169]()

## Real-Time Interaction Capabilities

Qwen2.5-Omni supports real-time interaction through:

1. **Chunked input processing**: Allows the model to process input in chunks for low-latency responses
2. **Streaming output generation**: Enables immediate text and speech output as it's generated
3. **Voice and video chat interfaces**: Available through the Qwen Chat platform

The Thinker-Talker architecture is specifically designed to support these real-time interaction capabilities, making the model suitable for interactive applications like voice assistants and real-time multimodal chatbots.

Sources: [README.md:67-67](), [README.md:1089-1091]()

---

# Page: Input and Output Modalities

# Input and Output Modalities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [qwen-omni-utils/README.md](qwen-omni-utils/README.md)

</details>



This page details the supported input modalities (text, images, audio, video) and output capabilities (text, audio) of the Qwen2.5-Omni model. It explains how different types of inputs are processed by the system and how outputs are generated, including the underlying data flow and processing pipeline. For information about the broader system architecture and the Thinker-Talker design, see [System Architecture](#2).

## Input Modalities

Qwen2.5-Omni supports four primary input modalities that can be combined in various ways to create multimodal conversations:

| Modality | Supported Formats | Description |
|----------|-------------------|-------------|
| Text     | Plain text strings | Standard text input as in traditional LLMs |
| Images   | Local files, URLs, base64, PIL.Image objects | Static visual content (photos, diagrams, documents, etc.) |
| Audio    | WAV files, URLs, NumPy arrays | Sound data including speech, music, and other audio |
| Video    | Local files, URLs, frame sequences | Motion visual content, optionally with audio tracks |

The model can accept any combination of these modalities in a single conversation turn, allowing for rich multimodal interactions.

Sources: [README.md:654-656](), [qwen-omni-utils/README.md:20-47]()

## Input Processing Pipeline

The processing of multimodal inputs follows a structured pipeline that extracts and prepares each modality for the model:

```mermaid
flowchart TD
    subgraph "Input Processing Pipeline"
        A["Conversation History"]
        B["apply_chat_template()"]
        C["process_mm_info()"]
        D["Tokenization & Tensor Preparation"]
        E["Model Input Tensors"]
        
        A --> B
        A --> C
        C -->|"audios[]"| D
        C -->|"images[]"| D
        C -->|"videos[]"| D
        B -->|"text"| D
        D --> E
    end
    
    subgraph "Input Modalities"
        Text["Text Input"]
        Image["Image Input"]
        Audio["Audio Input"]
        Video["Video Input"]
    end
    
    Text --> A
    Image --> A
    Audio --> A
    Video --> A
```

### Conversation Format

Inputs to the model are structured as a conversation with specific formats for each modality:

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
            {"type": "image", "image": "path/to/image.jpg"}
        ],
    }
]
```

### Processing Steps

1. **Chat Template Application**: The conversation is formatted using the processor's `apply_chat_template` method
2. **Multimodal Information Extraction**: The `process_mm_info` function extracts audio, image, and video data
3. **Tensor Preparation**: The processor converts all modalities into tensor format for model input

Sources: [README.md:700-704](), [qwen-omni-utils/README.md:51-54]()

### Audio in Video Handling

Qwen2.5-Omni can process both the visual and audio components of videos. This is controlled by the `use_audio_in_video` parameter which must be consistently set across the processing pipeline:

```python
# Extract multimedia components
audios, images, videos = process_mm_info(conversation, use_audio_in_video=USE_AUDIO_IN_VIDEO)

# Process all modalities
inputs = processor(text=text, audio=audios, images=images, videos=videos, 
                  return_tensors="pt", padding=True, use_audio_in_video=USE_AUDIO_IN_VIDEO)

# Generate response
output = model.generate(**inputs, use_audio_in_video=USE_AUDIO_IN_VIDEO)
```

Sources: [README.md:855-869]()

## Input Format Specifications

### Text Input

Text input follows the standard format for LLMs, with support for multiple turns of conversation.

### Image Input

Images can be provided in several formats:

- **Local file path**: `{"type": "image", "image": "file:///path/to/image.jpg"}`
- **URL**: `{"type": "image", "image": "http://example.com/image.jpg"}`
- **Base64 encoded**: `{"type": "image", "image": "data:image;base64,/9j/..."}`
- **PIL Image object**: `{"type": "image", "image": pil_image}`

Optional parameters for images:
- `resized_height`: Custom height for resizing the image
- `resized_width`: Custom width for resizing the image

### Audio Input

Audio can be provided as:

- **Local file path**: `{"type": "audio", "audio": "file:///path/to/audio.wav"}`
- **URL**: `{"type": "audio", "audio": "http://example.com/audio.wav"}`
- **NumPy array**: `{"type": "audio", "audio": numpy_audio}`

### Video Input

Videos can be provided as:

- **Local file path**: `{"type": "video", "video": "file:///path/to/video.mp4"}`
- **URL**: `{"type": "video", "video": "http://example.com/video.mp4"}`
- **Frame sequence**: `{"type": "video", "video": ["frame1.jpg", "frame2.jpg", ...]}`

Optional parameters for videos:
- `fps`: Frames per second to sample from the video
- `resized_height`: Custom height for video frames
- `resized_width`: Custom width for video frames

Sources: [qwen-omni-utils/README.md:20-47](), [README.md:729-741]()

## Output Modalities

Qwen2.5-Omni supports two primary output modalities:

| Modality | Format | Description |
|----------|--------|-------------|
| Text     | Token sequences | Standard text output from language models |
| Audio    | WAV audio (24kHz) | Synthesized speech with customizable voice types |

```mermaid
flowchart LR
    subgraph "Output Generation"
        direction TB
        A["Model Inputs"] --> B["Qwen2_5OmniForConditionalGeneration"]
        B --> C["generate() Method"]
        C -->|"return_audio=True"| D["Text + Audio Output"]
        C -->|"return_audio=False"| E["Text Output Only"]
    end
    
    subgraph "Talker Components"
        direction TB
        TextGen["Text Generation Component"]
        SpeechGen["Speech Generation Component"]
    end
    
    C --> TextGen
    C --> SpeechGen
    TextGen --> E
    TextGen --> D
    SpeechGen --> D
```

Sources: [README.md:58-61](), [README.md:873-881]()

## Audio Output Capabilities

### Voice Customization

The model supports changing the voice of the output audio. The default checkpoint includes two voice types:

| Voice Type | Gender | Description |
|------------|--------|-------------|
| Chelsie    | Female | A honeyed, velvety voice with gentle warmth and luminous clarity |
| Ethan      | Male   | A bright, upbeat voice with infectious energy and warm, approachable vibe |

Voice selection is controlled using the `speaker` parameter:

```python
# Generate with female voice (default)
text_ids, audio = model.generate(**inputs, speaker="Chelsie")

# Generate with male voice
text_ids, audio = model.generate(**inputs, speaker="Ethan")
```

Sources: [README.md:896-912]()

### Controlling Audio Output

The model can generate text-only responses when audio output is not needed:

1. **Disabling audio generation on a per-request basis**:
   ```python
   text_ids = model.generate(**inputs, return_audio=False)
   ```

2. **Disabling the audio generation capability entirely** (saves ~2GB of GPU memory):
   ```python
   model.disable_talker()
   ```

Sources: [README.md:872-892]()

### System Prompt Requirement

For audio output to work properly, a specific system prompt must be included:

```python
{
    "role": "system",
    "content": [
        {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."}
    ]
}
```

Sources: [README.md:842-851]()

## Modality Processing Architecture

The processing of input and output modalities follows the Thinker-Talker architecture of Qwen2.5-Omni:

```mermaid
flowchart TB
    subgraph "Thinker-Talker Architecture"
        subgraph "Thinker" 
            direction TB
            TMRoPE["TMRoPE Position Encoding"]
            Perception["Multimodal Perception"]
            CrossModal["Cross-modal Understanding"]
            
            Perception --> TMRoPE
            TMRoPE --> CrossModal
        end
        
        subgraph "Talker"
            direction TB
            TextGen["Text Generation"]
            SpeechGen["Speech Synthesis"]
        end
        
        CrossModal --> TextGen
        CrossModal --> SpeechGen
    end
    
    subgraph "Input Modalities"
        Text["Text Input"]
        Image["Image Input"]
        Audio["Audio Input"]
        Video["Video Input"]
    end
    
    subgraph "Output Modalities"
        TextOut["Text Output"]
        AudioOut["Audio Output"]
    end
    
    Text & Image & Audio & Video --> Perception
    TextGen --> TextOut
    SpeechGen --> AudioOut
```

### TMRoPE (Time-aligned Multimodal RoPE)

A key component for multimodal integration is the TMRoPE (Time-aligned Multimodal RoPE) position embedding, which synchronizes the timestamps of video inputs with audio to provide temporal alignment across modalities.

Sources: [README.md:65-66]()

## Core Classes and Methods

The following classes and methods are central to working with input and output modalities:

| Component | Description |
|-----------|-------------|
| `Qwen2_5OmniProcessor` | Handles tokenization and preparation of all input modalities |
| `Qwen2_5OmniForConditionalGeneration` | Core model class that processes inputs and generates outputs |
| `process_mm_info()` | Utility function that extracts multimedia information from conversations |
| `apply_chat_template()` | Formats conversation history for model input |
| `generate()` | Method that produces text and optional audio output |

### Key Parameters

Important parameters for modality processing:

| Parameter | Description |
|-----------|-------------|
| `use_audio_in_video` | Controls whether to extract and process audio from video inputs |
| `return_audio` | Controls whether to generate audio output along with text |
| `speaker` | Specifies the voice type for audio output |

Sources: [README.md:666-670](), [README.md:700-714]()

## Batch Processing Support

The model supports batch processing of mixed modality inputs when `return_audio=False` is set:

```mermaid
flowchart TD
    subgraph "Batch Inputs"
        Input1["Video Only Input"]
        Input2["Audio Only Input"]
        Input3["Text Only Input"]
        Input4["Mixed Modality Input"]
    end
    
    subgraph "Processing"
        PM["process_mm_info()"]
        ACT["apply_chat_template()"]
        Proc["processor()"]
    end
    
    subgraph "Model"
        MG["model.generate()"]
    end
    
    subgraph "Output"
        TextOut["Text Outputs"]
    end
    
    Input1 & Input2 & Input3 & Input4 --> ACT
    Input1 & Input2 & Input3 & Input4 --> PM
    ACT --> Proc
    PM -->|"audios[], images[], videos[]"| Proc
    Proc --> MG
    MG -->|"return_audio=False"| TextOut
```

Sources: [README.md:740-834]()

## Memory Requirements

Working with multimodal inputs, especially videos, requires significant GPU memory:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16      | 31.11 GB  | 41.85 GB  | 60.19 GB |

Note: Actual memory usage is typically at least 1.2 times higher than these theoretical minimums.

Sources: [README.md:720-729]()

## URL Resource Compatibility

Video URL compatibility depends on the third-party library version:

| Backend | HTTP | HTTPS |
|---------|------|-------|
| torchvision ≥ 0.19.0 | ✅ | ✅ |
| torchvision < 0.19.0 | ❌ | ❌ |
| decord | ✅ | ❌ |

This can be controlled using environment variables: `FORCE_QWENVL_VIDEO_READER=torchvision` or `FORCE_QWENVL_VIDEO_READER=decord`

Sources: [README.md:729-741]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen-omni-utils/README.md](qwen-omni-utils/README.md)
- [requirements_web_demo.txt](requirements_web_demo.txt)

</details>



This page provides comprehensive instructions for installing and setting up the Qwen2.5-Omni multimodal model. It covers the necessary dependencies, different installation methods, and initial configuration steps to get the model working properly. For information about basic usage patterns and examples, see [Basic Usage Guide](#4).

## Prerequisites and System Requirements

Before installing Qwen2.5-Omni, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | 3.8 or higher |
| CUDA      | 11.8 or higher (for GPU acceleration) |
| GPU Memory | Minimum 32GB for 7B model with BF16 precision |
| Storage   | At least 15GB for model weights |
| Dependencies | Transformers, accelerate, ffmpeg |

```mermaid
flowchart TD
    subgraph "Hardware Requirements"
        GPU["GPU with ≥32GB VRAM"]
        Storage["≥15GB Storage"]
    end
    
    subgraph "Software Requirements"
        Python["Python ≥3.8"]
        CUDA["CUDA ≥11.8"]
        FFMPEG["ffmpeg"]
    end
    
    GPU --> Usage
    Storage --> Usage
    Python --> Usage
    CUDA --> Usage
    FFMPEG --> Usage
    
    Usage["Run Qwen2.5-Omni"]
```

**Diagram: Hardware and Software Prerequisites**

Sources: [README.md:625-733]()

### GPU Memory Requirements

Qwen2.5-Omni is a large model that requires substantial GPU memory, especially when processing videos. The memory requirements vary based on precision and input length:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16      | 31.11 GB  | 41.85 GB  | 60.19 GB  |

Note: The above table shows theoretical minimum requirements. In practice, actual memory usage is typically at least 1.2 times higher.

Sources: [README.md:720-733]()

## Installation Methods

Qwen2.5-Omni can be installed and used through several methods:

```mermaid
flowchart LR
    subgraph "Installation Options"
        Transformers["Hugging Face\nTransformers"]
        ModelScope["ModelScope"]
        Docker["Docker Container"]
        vLLM["vLLM Deployment"]
    end
    
    subgraph "Web Interface"
        WebUI["Web Demo UI"]
    end
    
    Transformers --> Setup
    ModelScope --> Setup
    Docker --> Setup
    vLLM --> Setup
    
    Setup["Run Qwen2.5-Omni"]
    Setup --> WebUI
```

**Diagram: Installation Methods Overview**

Sources: [README.md:636-655]()

### Method 1: Installing with Transformers

To install the required packages for using Qwen2.5-Omni with Hugging Face Transformers:

1. Install the latest version of Transformers from the source:
```bash
pip uninstall transformers
pip install git+https://github.com/huggingface/transformers
pip install accelerate
```

2. Install the utility package for handling multimodal inputs:
```bash
# Recommended installation with decord support for faster video loading
pip install qwen-omni-utils[decord] -U
```

For systems where installing decord through PyPI isn't possible, use:
```bash
pip install qwen-omni-utils -U
```

3. Ensure your system has `ffmpeg` installed for audio and video processing.

Sources: [README.md:636-655](), [requirements_web_demo.txt:1-9]()

### Method 2: Using Docker

For a simpler setup experience, you can use the official Docker image:

1. Pull the Docker image:
```bash
docker pull qwenllm/qwen-omni:2.5-cu121
```

2. Run the container:
```bash
docker run --gpus all --ipc=host --network=host --rm --name qwen2.5-omni -it qwenllm/qwen-omni:2.5-cu121 bash
```

This provides a pre-built environment with all necessary dependencies installed.

Sources: [README.md:1154-1169]()

### Method 3: Installing vLLM for Optimized Deployment

For high-performance inference and deployment, you can use vLLM:

1. Clone the repository with Qwen2.5-Omni support:
```bash
git clone -b qwen2_omni_public https://github.com/fyabc/vllm.git
cd vllm
git checkout 729feed3ec2beefe63fda30a345ef363d08062f8
```

2. Install dependencies:
```bash
pip install setuptools_scm torchdiffeq resampy x_transformers qwen-omni-utils accelerate
pip install -r requirements/cuda.txt 
pip install .
pip install git+https://github.com/huggingface/transformers
```

Sources: [README.md:1093-1106]()

## Model Loading and Configuration

After installing the required packages, you need to load the model properly. The following diagram illustrates the model loading workflow:

```mermaid
flowchart TD
    subgraph "Model Loading Process"
        Processor["Qwen2_5OmniProcessor"]
        Model["Qwen2_5OmniForConditionalGeneration"]
        FlashAttn["Flash Attention 2\n(Optional)"]
        DisableTalker["disable_talker()\n(Optional)"]
    end
    
    InstallDeps["Install Dependencies"] --> LoadProcessor["Load Processor"]
    LoadProcessor --> Processor
    Processor --> ProcessInputs["Process Inputs"]
    
    InstallDeps --> LoadModel["Load Model"]
    LoadModel --> Model
    FlashAttn -- "Enable for performance" --> Model
    DisableTalker -- "For text-only output" --> Model
    
    Model --> Generate["Generate Output"]
    ProcessInputs --> Generate
```

**Diagram: Model Loading and Configuration Workflow**

Sources: [README.md:666-683]()

### Basic Model Loading

To load the model and processor:

```python
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor

# Default: Load the model on available device(s)
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B", 
    torch_dtype="auto", 
    device_map="auto"
)
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")
```

Sources: [README.md:666-683]()

### FlashAttention-2 for Performance Optimization

To enhance performance, especially for processing multiple images or videos, use FlashAttention-2:

1. Install Flash Attention 2:
```bash
pip install -U flash-attn --no-build-isolation
```

2. Load the model with Flash Attention enabled:
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    device_map="auto",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

Note: FlashAttention-2 can only be used when a model is loaded in `torch.float16` or `torch.bfloat16` precision.

Sources: [README.md:916-936](), [requirements_web_demo.txt:14-16]()

### Memory Optimization Options

For memory-constrained environments, you can use these optimization techniques:

1. **Disable Audio Output Capability**: This saves approximately 2GB of GPU memory
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype="auto",
    device_map="auto"
)
model.disable_talker()
```

2. **Use BF16 Precision**: Significantly reduces memory usage compared to FP32
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype=torch.bfloat16,
    device_map="auto"
)
```

3. **Optional Audio Output**: Generate text-only responses for faster inference
```python
text_ids = model.generate(**inputs, return_audio=False)
```

Sources: [README.md:872-894]()

## Setting Up the Web Demo UI

The Qwen2.5-Omni repository includes a web-based UI demo that allows for easy interaction with the model.

### Installation for Web Demo

1. Install web demo dependencies:
```bash
pip install -r requirements_web_demo.txt
```

2. Run the web demo:
```bash
python web_demo.py
```

3. For enhanced performance with FlashAttention-2:
```bash
python web_demo.py --flash-attn2
```

After running the command, you'll see a link in the terminal (typically `http://127.0.0.1:7860/`). Open this URL in your browser to access the web UI.

Sources: [README.md:1048-1086](), [requirements_web_demo.txt:1-16]()

### Running Web Demo from Docker

If you're using the Docker container, you can launch the web demo directly:

```bash
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B
```

With FlashAttention-2:
```bash
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B --flash-attn2
```

Sources: [README.md:1162-1169]()

## Integration with Multimodal Processing

Qwen2.5-Omni requires special handling for multimodal inputs. The following diagram shows how different types of inputs are processed:

```mermaid
flowchart LR
    subgraph "Input Processing Workflow"
        Text["Text Input"]
        Image["Image Input"]
        Audio["Audio Input"]
        Video["Video Input"]
        
        ProcessInputs["process_mm_info()"]
        ChatTemplate["apply_chat_template()"]
        
        ProcessorFn["processor()"]
        
        ModelInput["Model Input Tensors"]
    end
    
    Text & Image & Audio & Video --> ProcessInputs
    Text --> ChatTemplate
    
    ProcessInputs -- "audios, images, videos" --> ProcessorFn
    ChatTemplate -- "text" --> ProcessorFn
    
    ProcessorFn --> ModelInput
```

**Diagram: Multimodal Input Processing Workflow**

Sources: [README.md:683-706](), [qwen-omni-utils/README.md:15-54]()

### Using the Multimodal Utility Functions

The `qwen-omni-utils` package provides functions to handle various input formats:

```python
from qwen_omni_utils import process_mm_info

# Prepare conversation with multimodal inputs
conversation = [
    {
        "role": "system",
        "content": [
            {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team..."}
        ],
    },
    {
        "role": "user",
        "content": [
            {"type": "image", "image": "/path/to/image.jpg"},
            {"type": "video", "video": "/path/to/video.mp4"},
            {"type": "audio", "audio": "/path/to/audio.wav"},
            {"type": "text", "text": "Describe what you see and hear."},
        ],
    }
]

# Process inputs
USE_AUDIO_IN_VIDEO = True
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation, use_audio_in_video=USE_AUDIO_IN_VIDEO)
inputs = processor(
    text=text, 
    audio=audios, 
    images=images, 
    videos=videos, 
    return_tensors="pt", 
    padding=True, 
    use_audio_in_video=USE_AUDIO_IN_VIDEO
)
```

Sources: [README.md:683-706](), [qwen-omni-utils/README.md:15-54]()

## Troubleshooting Common Issues

### KeyError: 'qwen2_5_omni'

This error occurs when using an older version of the Transformers library that doesn't support Qwen2.5-Omni. To resolve this:

```bash
pip uninstall transformers
pip install git+https://github.com/huggingface/transformers
```

Sources: [README.md:642-648]()

### Video URL Compatibility Issues

Video URL compatibility depends on the third-party library version:

| Backend | HTTP | HTTPS |
|---------|------|-------|
| torchvision >= 0.19.0 | ✓ | ✓ |
| torchvision < 0.19.0 | ✗ | ✗ |
| decord | ✓ | ✗ |

To change the backend:
```bash
# Set environment variable
export FORCE_QWENVL_VIDEO_READER=torchvision
# or
export FORCE_QWENVL_VIDEO_READER=decord
```

Sources: [README.md:734-741]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements_web_demo.txt](requirements_web_demo.txt)

</details>



This page provides comprehensive instructions for setting up your environment to use Qwen2.5-Omni. It covers the installation of required dependencies, configuration of optional components, and preparation for various deployment methods. For specific deployment options, see [Deployment Options](#5) and for basic usage after setup, see [Basic Usage Guide](#4).

## Hardware Requirements

Before setting up the software environment, ensure your hardware meets the minimum requirements for running Qwen2.5-Omni:

```mermaid
graph TD
    subgraph "Hardware Requirements"
        GPU["GPU Requirements"]
        CPU["CPU Requirements"]
        RAM["System Memory"]
        Storage["Storage"]
    end
    
    GPU --> VRAM["VRAM: ≥24GB for 7B model<br>≥32GB recommended for video"]
    GPU --> CUDA["CUDA-compatible<br>NVIDIA GPUs"]
    
    CPU --> Cores["Multi-core CPU<br>8+ cores recommended"]
    
    RAM --> RAMSize["≥16GB RAM<br>≥32GB recommended"]
    
    Storage --> Disk["≥50GB free space<br>for model and data"]
```

Sources: [README.md:722-729]()

## Core Dependencies

Qwen2.5-Omni requires several core packages and their dependencies to function properly.

### Basic Installation

For basic usage of Qwen2.5-Omni, install the following core dependencies:

```bash
# Install Transformers from source
pip uninstall transformers
pip install git+https://github.com/huggingface/transformers

# Install Accelerate
pip install accelerate
```

This provides the basic environment required to run Qwen2.5-Omni.

Sources: [README.md:639-648]()

### Multimodal Utilities Installation

For handling multimodal inputs (audio, images, video), install the `qwen-omni-utils` package:

```bash
# Recommended: With decord for faster video loading
pip install qwen-omni-utils[decord] -U

# Alternative: Without decord
pip install qwen-omni-utils -U
```

The `qwen-omni-utils` package helps process various input types including base64, URLs, and interleaved audio, images, and videos.

#### System Dependencies

Ensure your system has `ffmpeg` installed for audio and video processing:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

Sources: [README.md:649-657]()

## Environment Components and Relationships

The following diagram illustrates the key components of the Qwen2.5-Omni environment and their relationships:

```mermaid
flowchart TD
    subgraph "Environment Components"
        Core["Core Libraries"]
        Utils["Multimedia Utilities"]
        Optim["Optional Performance<br>Optimizations"]
        Dep["Deployment Tools"]
    end
    
    Core --> trans["transformers<br>Source Version"]
    Core --> acc["accelerate"]
    Core --> torch["PyTorch ≥2.0"]
    
    Utils --> qwen_utils["qwen-omni-utils"]
    Utils --> ffmpeg["ffmpeg"]
    Utils --> sf["soundfile"]
    
    qwen_utils --> process_mm["process_mm_info()"]
    
    Optim --> flash["flash-attention-2"]
    
    Dep --> vllm["vLLM"]
    Dep --> docker["Docker"]
    Dep --> web["Web Demo<br>Requirements"]
    
    web --> gradio["gradio"]
    web --> additional["Additional<br>Libraries"]
    
    trans --> Qwen_model["Qwen2_5OmniForConditionalGeneration"]
    trans --> Qwen_proc["Qwen2_5OmniProcessor"]
    
    qwen_utils --> Qwen_proc
    qwen_utils --> process_mm
```

Sources: [README.md:635-648](), [README.md:649-657](), [README.md:915-923]()

## Performance Optimization

### Flash-Attention 2

For improved performance, especially with multiple images and video processing, install Flash-Attention 2:

```bash
pip install -U flash-attn --no-build-isolation
```

Flash-Attention 2 provides significant memory usage and speed improvements. Note the following requirements:

* Compatible hardware (NVIDIA GPUs with compute capability ≥ 8.0 recommended)
* Model must be loaded in `torch.float16` or `torch.bfloat16` precision

Sources: [README.md:915-936]()

## Deployment-Specific Setup

The environment setup varies depending on the deployment method. Here are the specific requirements for each option:

```mermaid
flowchart LR
    setup["Environment Setup"]
    
    setup --> trans["Transformers<br>Deployment"]
    setup --> vllm["vLLM<br>Deployment"]
    setup --> docker["Docker<br>Deployment"]
    setup --> web["Web Demo<br>Deployment"]
    
    trans --> trans_reqs["• transformers (source)<br>• accelerate<br>• qwen-omni-utils<br>• soundfile"]
    
    vllm --> vllm_reqs["• vLLM (custom branch)<br>• setuptools_scm<br>• torchdiffeq<br>• resampy<br>• x_transformers<br>• transformers (source)"]
    
    docker --> docker_reqs["• NVIDIA GPU drivers<br>• Docker<br>• NVIDIA Container Toolkit"]
    
    web --> web_reqs["• gradio<br>• gradio_client<br>• qwen-omni-utils<br>• librosa<br>• ffmpeg<br>• ffmpeg-python<br>• soundfile<br>• modelscope_studio"]
```

### vLLM Deployment Setup

For fast inference with vLLM, follow these installation steps:

```bash
git clone -b qwen2_omni_public https://github.com/fyabc/vllm.git
cd vllm
git checkout 729feed3ec2beefe63fda30a345ef363d08062f8
pip install setuptools_scm torchdiffeq resampy x_transformers qwen-omni-utils accelerate
pip install -r requirements/cuda.txt 
pip install .
pip install git+https://github.com/huggingface/transformers
```

Sources: [README.md:1098-1106]()

### Web Demo Setup

To run the web demo interface, install the required dependencies:

```bash
pip install -r requirements_web_demo.txt
```

The requirements file includes:

| Category | Packages |
|----------|----------|
| UI Framework | gradio==5.23.1, gradio_client==1.8.0 |
| Multimedia Processing | qwen-omni-utils==0.0.4, librosa==0.11.0, ffmpeg==1.4, ffmpeg-python==0.2.0, soundfile==0.13.1 |
| Model Integration | modelscope_studio==1.2.2, git+https://github.com/huggingface/transformers, accelerate, av |
| Optional | flash-attn==2.7.4.post1 (commented by default) |

Sources: [requirements_web_demo.txt:1-17](), [README.md:1056-1058]()

### Docker Deployment

For Docker deployment, ensure you have:

1. Docker installed on your system
2. NVIDIA Container Toolkit for GPU support
3. Appropriate GPU drivers

Pull the official Docker image:

```bash
docker pull qwenllm/qwen-omni:2.5-cu121
```

Run the Docker container:

```bash
docker run --gpus all --ipc=host --network=host --rm --name qwen2.5-omni -it qwenllm/qwen-omni:2.5-cu121 bash
```

Sources: [README.md:1156-1169]()

## Memory Requirements

Memory requirements vary based on the model usage, particularly with video inputs:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16 with Flash Attention 2 | 31.11 GB | 41.85 GB | 60.19 GB |

Note: Actual memory usage is typically at least 1.2 times higher than theoretical minimum requirements.

Sources: [README.md:722-729]()

## Video Format Support

When using video URLs, compatibility depends on the backend library:

| Backend | HTTP | HTTPS |
|---------|------|-------|
| torchvision >= 0.19.0 | ✅ | ✅ |
| torchvision < 0.19.0 | ❌ | ❌ |
| decord | ✅ | ❌ |

You can specify the video backend using environment variables:

```bash
# Force using torchvision
export FORCE_QWENVL_VIDEO_READER=torchvision

# Force using decord
export FORCE_QWENVL_VIDEO_READER=decord
```

Sources: [README.md:733-741]()

## Troubleshooting

### Common Issues

1. **KeyError: 'qwen2_5_omni'**
   - **Solution**: Ensure you've installed transformers from source
   ```bash
   pip uninstall transformers
   pip install git+https://github.com/huggingface/transformers
   ```

2. **Decord Installation Issues**
   - **Solution**: Install from source if PyPI installation fails
   ```bash
   git clone --recursive https://github.com/dmlc/decord
   cd decord
   mkdir build && cd build
   cmake .. -DUSE_CUDA=ON -DCMAKE_BUILD_TYPE=Release
   make
   cd ../python
   pip install -e .
   ```

3. **Video Loading Failures**
   - **Solution**: Check backend compatibility or switch backend using environment variables

Sources: [README.md:639-648](), [README.md:657](), [README.md:733-741]()

## Summary

The proper environment setup for Qwen2.5-Omni depends on your specific use case and deployment method. The basic requirements include transformers (from source), accelerate, and qwen-omni-utils. For optimal performance, consider installing Flash-Attention 2. For specific deployment options like vLLM or Docker, additional setup steps are required as outlined in this guide.

After completing the environment setup, proceed to [Basic Usage Guide](#4) to learn how to use Qwen2.5-Omni.

---

# Page: Basic Usage Guide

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

# Page: Working with Audio

# Working with Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/universal_audio_understanding.ipynb](cookbooks/universal_audio_understanding.ipynb)
- [cookbooks/voice_chatting.ipynb](cookbooks/voice_chatting.ipynb)
- [qwen-omni-utils/pyproject.toml](qwen-omni-utils/pyproject.toml)
- [qwen-omni-utils/src/qwen_omni_utils/v2_5/audio_process.py](qwen-omni-utils/src/qwen_omni_utils/v2_5/audio_process.py)

</details>



This document explains how to leverage Qwen2.5-Omni's advanced audio capabilities, including speech recognition, audio understanding, and voice output generation. For information about working with video (which may also include audio components), see [Working with Video](#4.2).

## 1. Audio Capabilities Overview

Qwen2.5-Omni supports a wide range of audio-related tasks through its multimodal architecture. The model can:

- Perform speech recognition (ASR)
- Execute speech-to-text translation
- Conduct audio analysis (music, vocal sounds, ambient sounds)
- Generate spoken responses with synthesized speech
- Extract information from audio embedded in videos

```mermaid
flowchart TD
    subgraph "Audio Processing Capabilities"
        ASR["Speech Recognition"]
        S2TT["Speech-to-Text Translation"]
        SER["Speech Emotion Recognition"]
        VSC["Vocal Sound Classification"]
        Music["Music Understanding"]
        VAG["Voice Audio Generation"]
    end
    
    subgraph "Architecture Components"
        ProcessorIn["Qwen2_5OmniProcessor\nInput Processing"]
        ProcessAudio["process_audio_info()\nLoads and processes audio"]
        ModelIn["Model Audio Encoder"]
        ModelOut["Model Text-to-Speech"]
    end
    
    Audio["Audio Input"] --> ProcessorIn
    ProcessorIn --> ProcessAudio
    ProcessAudio --> ModelIn
    ModelIn --> ASR
    ModelIn --> S2TT
    ModelIn --> SER
    ModelIn --> VSC
    ModelIn --> Music
    
    Text["Text Generation"] --> ModelOut
    ModelOut --> VAG
    VAG --> AudioOut["Audio Output"]
```

Sources: [cookbooks/universal_audio_understanding.ipynb:1-30](), [cookbooks/voice_chatting.ipynb:1-30]()

## 2. Audio Processing Architecture

Audio processing in Qwen2.5-Omni follows a specific pipeline from input to output:

```mermaid
sequenceDiagram
    participant User
    participant Processor as Qwen2_5OmniProcessor
    participant Process as process_audio_info
    participant Model as Qwen2_5OmniForConditionalGeneration
    
    User->>Processor: Provide audio through messages
    Processor->>Processor: apply_chat_template()
    Processor->>Process: process_mm_info(messages, use_audio_in_video)
    Process-->>Processor: processed audio array(s)
    Processor->>Processor: prepare input tensors
    Processor->>Model: forward audio tensors
    
    Note over Model: Model processes audio input
    
    alt return_audio=True
        Model-->>User: text response + audio file
    else return_audio=False
        Model-->>User: text response only
    end
```

Sources: [cookbooks/universal_audio_understanding.ipynb:60-82](), [cookbooks/voice_chatting.ipynb:60-82]()

### 2.1 Audio Processing Function

The core component for audio processing is the `process_audio_info` function in the `qwen_omni_utils` package. This function handles loading and processing audio from various sources:

```mermaid
flowchart TD
    start["process_audio_info(conversations, use_audio_in_video)"] --> check_conv["Check conversation format"]
    check_conv --> iterate["Iterate through messages"]
    
    iterate --> audio_check{"Is element type 'audio'?"}
    audio_check -->|Yes| source_check{"Check audio source"}
    audio_check -->|No| video_check{"Is element type 'video'\nAND use_audio_in_video=True?"}
    
    source_check -->|NumPy array| validate["Validate mono audio"]
    source_check -->|Base64| decode["Decode base64 data"]
    source_check -->|URL| url_load["Load audio from URL"]
    source_check -->|File path| file_load["Load audio from file"]
    
    validate --> append["Append to audios list"]
    decode --> load_decoded["Load with librosa (sr=16000)"]
    url_load --> load_url["Load with librosa (sr=16000)"]
    file_load --> load_file["Load with librosa (sr=16000)"] 
    
    load_decoded --> append
    load_url --> append
    load_file --> append
    
    video_check -->|Yes| check_has_audio["Check if video has audio"]
    video_check -->|No| next_element["Continue to next element"]
    
    check_has_audio --> video_load["Load audio from video"]
    video_load --> append
    
    next_element --> iterate
    
    append --> check_empty{"Are there any audios?"}
    check_empty -->|Yes| return_audios["Return audios list"]
    check_empty -->|No| return_none["Return None"]
```

Sources: [qwen-omni-utils/src/qwen_omni_utils/v2_5/audio_process.py:18-62]()

## 3. Using Audio Input

### 3.1 Supported Audio Formats and Sources

Qwen2.5-Omni supports audio input from multiple sources:

| Source Type | Description | Example |
|-------------|-------------|---------|
| File path | Local audio file | `"path/to/audio.wav"` |
| URL | Remote audio file | `"https://example.com/audio.mp3"` |
| Base64 data | Base64-encoded audio | `"data:audio/wav;base64,..."` |
| NumPy array | Direct audio data | `np.array([...])` |
| Video files | Audio extracted from video | `"path/to/video.mp4"` (with `use_audio_in_video=True`) |

Sources: [qwen-omni-utils/src/qwen_omni_utils/v2_5/audio_process.py:18-62]()

### 3.2 Providing Audio Input to the Model

To use audio input with Qwen2.5-Omni, you need to:

1. Format your input as a conversation with audio content
2. Process the input using the `process_mm_info` function
3. Pass the processed data to the model

Here's a basic example:

```python
# Format the input conversation
messages = [
    {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
    {"role": "user", "content": [
        {"type": "audio", "audio": "path/to/audio.wav"},
        {"type": "text", "text": "What is being said in this audio?"}
    ]}
]

# Process the input
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
audios, images, videos = process_mm_info(messages, use_audio_in_video=True)
inputs = processor(text=text, audio=audios, images=images, videos=videos, return_tensors="pt")

# Generate output
output = model.generate(**inputs, use_audio_in_video=True, return_audio=False)
```

Sources: [cookbooks/universal_audio_understanding.ipynb:60-82]()

## 4. Audio Tasks

### 4.1 Speech Recognition (ASR)

To perform speech recognition, you can use the same basic pattern shown above with a prompt that indicates you want a transcription:

```python
messages = [
    {"role": "system", "content": [{"type": "text", "text": "Transcribe the following audio accurately."}]},
    {"role": "user", "content": [
        {"type": "audio", "audio": audio_path},
    ]}
]
```

Sources: [cookbooks/universal_audio_understanding.ipynb:164-166]()

### 4.2 Speech-to-Text Translation

For speech-to-text translation, specify the target language in your prompt:

```python
messages = [
    {"role": "system", "content": [{"type": "text", "text": "Translate the speech in the audio to English."}]},
    {"role": "user", "content": [
        {"type": "audio", "audio": audio_path},
    ]}
]
```

Sources: [cookbooks/universal_audio_understanding.ipynb:164-166]()

### 4.3 Audio Analysis

For audio analysis tasks such as emotion recognition or sound classification:

```python
messages = [
    {"role": "system", "content": [{"type": "text", "text": "Analyze the audio and describe what you hear, including emotions, background sounds, and music."}]},
    {"role": "user", "content": [
        {"type": "audio", "audio": audio_path},
    ]}
]
```

Sources: [cookbooks/universal_audio_understanding.ipynb:164-166]()

## 5. Voice Output Generation

Qwen2.5-Omni can generate voice responses in addition to text. To enable this feature, set the `return_audio` parameter to `True` when calling the `generate` method:

```python
messages = [
    {"role": "system", "content": [{"type": "text", "text": "You are Qwen, capable of generating text and speech."}]},
    {"role": "user", "content": [
        {"type": "text", "text": "Please tell me about the solar system in a few sentences."}
    ]}
]

text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = processor(text=text, return_tensors="pt")

# Set return_audio=True to get both text and audio output
output = model.generate(**inputs, return_audio=True)

# Unpack the results
text_output = processor.batch_decode(output[0], skip_special_tokens=True)
audio_output = output[1]  # This contains the generated audio data
```

Sources: [cookbooks/voice_chatting.ipynb:63-82]()

### 5.1 Voice Chatting

You can create a voice chat interface by combining audio input and output:

```python
def voice_chat(audio_input_path):
    messages = [
        {"role": "system", "content": [
            {"type": "text", "text": "You are Qwen, a virtual assistant capable of perceiving auditory inputs and generating speech."}
        ]},
        {"role": "user", "content": [
            {"type": "audio", "audio": audio_input_path},
        ]}
    ]
    
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    audios, images, videos = process_mm_info(messages, use_audio_in_video=True)
    inputs = processor(text=text, audio=audios, images=images, videos=videos, return_tensors="pt")
    
    # Generate both text and audio response
    output = model.generate(**inputs, use_audio_in_video=True, return_audio=True)
    
    text_response = processor.batch_decode(output[0], skip_special_tokens=True)
    audio_response = output[1]
    
    return text_response, audio_response
```

Sources: [cookbooks/voice_chatting.ipynb:63-82](), [cookbooks/voice_chatting.ipynb:164-166]()

## 6. Technical Requirements

To work with audio in Qwen2.5-Omni, you need to install the following dependencies:

```python
!pip install qwen-omni-utils
!pip install librosa
!pip install av  # For video audio extraction
```

The core audio processing capabilities rely on these libraries:

| Library | Purpose |
|---------|---------|
| librosa | Audio loading and processing |
| audioread | Audio file reading |
| av | Video handling and audio extraction |
| numpy | Audio data manipulation |

Sources: [qwen-omni-utils/pyproject.toml:8-14](), [cookbooks/universal_audio_understanding.ipynb:26-29]()

## 7. Best Practices

When working with audio in Qwen2.5-Omni, keep these recommendations in mind:

1. **Audio Format**: The system works with mono audio at a 16kHz sample rate
2. **Audio Length**: For optimal performance, keep audio clips under 30 seconds
3. **Clear Instructions**: Provide clear instructions in your prompts about what you want the model to do with the audio
4. **Mixed Modalities**: You can combine audio with text and other modalities in the same message
5. **Resource Usage**: Audio processing and generation can be resource-intensive, so optimize for your hardware constraints

## 8. Limitations

- The model works best with clear audio without excessive background noise
- Very long audio files may be truncated or lead to incomplete understanding
- Audio generation quality depends on model size and available compute resources
- Currently supports a limited set of voice characteristics for generated speech

Sources: [cookbooks/universal_audio_understanding.ipynb](), [cookbooks/voice_chatting.ipynb]()

---

# Page: Working with Video

# Working with Video

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/screen_recording_interaction.ipynb](cookbooks/screen_recording_interaction.ipynb)
- [cookbooks/video_information_extracting.ipynb](cookbooks/video_information_extracting.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive guide on leveraging Qwen2.5-Omni's video processing capabilities. It covers how to extract information from videos, analyze screen recordings, and interact with video content through queries. For audio-specific functionality, see [Working with Audio](#4.1).

## Video Processing Overview

Qwen2.5-Omni can process video content to extract semantic information, recognize objects, track actions, read text, and understand the context of scenes. The model handles videos similarly to other multimodal inputs while accounting for the temporal dimension inherent to video data.

```mermaid
flowchart TD
    subgraph "Video Processing Pipeline"
        Video["Video Input"]
        Process["process_mm_info()"]
        Processor["Qwen2_5OmniProcessor"]
        Model["Qwen2_5OmniForConditionalGeneration"]
        Response["Text Response"]
    end

    Video --> Process
    Process --> |"videos"| Processor
    Processor --> |"tokenized inputs"| Model
    Model --> |"generate()"| Response

    classDef entity stroke:#333,stroke-width:1px;
    class Video,Process,Processor,Model,Response entity;
```

Sources: [cookbooks/screen_recording_interaction.ipynb:63-81](), [cookbooks/video_information_extracting.ipynb:63-81]()

## Basic Usage

### Setting up the Environment

Before working with video in Qwen2.5-Omni, ensure you have the necessary dependencies installed:

```python
pip install git+https://github.com/huggingface/transformers
pip install qwen-omni-utils
pip install flash-attn --no-build-isolation
```

### Loading the Model

To process videos, load the Qwen2.5-Omni model and processor:

```python
import torch
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor

model_path = "Qwen/Qwen2.5-Omni-7B"
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    model_path,
    torch_dtype=torch.bfloat16,
    device_map="auto",
    attn_implementation="flash_attention_2",
)
processor = Qwen2_5OmniProcessor.from_pretrained(model_path)
```

Sources: [cookbooks/screen_recording_interaction.ipynb:130-140](), [cookbooks/video_information_extracting.ipynb:130-140]()

### Processing Video Inputs

The core workflow for working with videos involves:

1. Structuring the conversation with a video input
2. Processing the multimodal information
3. Generating a response

Here's a typical inference function for video processing:

```mermaid
sequenceDiagram
    participant App as Application
    participant Msg as Messages
    participant Proc as Processor
    participant MM as process_mm_info
    participant Model as Model

    App->>Msg: Create message with video path and prompt
    Msg->>Proc: Apply chat template
    Proc->>MM: Extract multimodal information
    MM-->>Proc: Return processed videos
    Proc->>Model: Create model inputs
    Model->>App: Generate response
```

Sources: [cookbooks/screen_recording_interaction.ipynb:63-81](), [cookbooks/video_information_extracting.ipynb:63-81]()

## Video Use Cases

### Screen Recording Interaction

Qwen2.5-Omni can analyze screen recordings to extract information about UI elements, displayed content, and user interactions. This is particularly useful for:

1. **UI Element Identification**: Determining what browser or application is visible in the recording
2. **OCR (Optical Character Recognition)**: Reading and extracting text displayed on screen
3. **Content Summarization**: Creating concise summaries of documents or articles shown in the recording
4. **Translation**: Translating visible text into other languages

#### Example: Browser Identification

```python
video_path = "path/to/screen_recording.mp4"
prompt = "What browser is used in this video?"
```

#### Example: Document OCR

```python
prompt = "Who are the authors of this paper?"
```

#### Example: Content Summarization

```python
prompt = "Summarize this paper in short."
```

Sources: [cookbooks/screen_recording_interaction.ipynb:158-362]()

### Video Information Extraction

Qwen2.5-Omni can extract detailed information from general video content by:

1. **Object Identification**: Recognizing and counting objects in scenes
2. **Action Tracking**: Following and reporting on actions that occur in the video
3. **Detail Reading**: Extracting specific information from objects (text, measurements, etc.)

#### Example: Object Identification

```python
video_path = "path/to/video.mp4"
prompt = "How many kind of drinks can you see in the video?"
```

#### Example: Action Tracking

```python
prompt = "How many bottles of drinks have I picked up?"
```

#### Example: Detail Reading

```python
prompt = "How many milliliters are there in the bottle I picked up second time?"
```

Sources: [cookbooks/video_information_extracting.ipynb:158-353]()

## Implementation Details

### Video Processing Function

The `inference` function for video processing contains the following key components:

```mermaid
flowchart TD
    subgraph "inference Function Implementation"
        Messages["Create message structure"]
        Template["Apply chat template"]
        ProcessMM["process_mm_info()"]
        Inputs["Create model inputs"]
        Generate["model.generate()"]
        Decode["Process response"]
    end

    Messages --> Template
    Template --> ProcessMM
    ProcessMM --> |"audios, images, videos"| Inputs
    Inputs --> Generate
    Generate --> Decode

    classDef component stroke:#333,stroke-width:1px;
    class Messages,Template,ProcessMM,Inputs,Generate,Decode component;
```

1. **Message Structure**: Create a message dictionary with system prompt and user content (including video path)
2. **Chat Template**: Apply the chat template to format the conversation
3. **Multimodal Processing**: Extract video data using `process_mm_info`
4. **Input Preparation**: Create tokenized inputs for the model
5. **Generation**: Call model's generate method with appropriate parameters
6. **Decoding**: Process the model's output into human-readable text

Sources: [cookbooks/screen_recording_interaction.ipynb:63-81](), [cookbooks/video_information_extracting.ipynb:63-81]()

### Key Parameters

When working with videos, the following parameters are important:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `use_audio_in_video` | Whether to process audio in video | `False` |
| `return_audio` | Whether to generate audio response | `False` |
| `padding` | Apply padding to batch inputs | `True` |
| `return_tensors` | Type of tensors to return | `"pt"` (PyTorch) |

Sources: [cookbooks/screen_recording_interaction.ipynb:63-81](), [cookbooks/video_information_extracting.ipynb:63-81]()

## Best Practices

### Formulating Effective Prompts

When working with videos, craft prompts that:

1. **Clearly specify** what information you're looking for
2. **Provide context** about which part of the video is relevant (if applicable)
3. **Ask one question** at a time for more precise answers

### Performance Considerations

- Video processing is more resource-intensive than text or image processing
- Consider using shorter video clips when possible
- The model only processes a limited number of frames from the video

### Common Pitfalls

- Extremely long videos may be truncated during processing
- Very low-resolution videos might result in less accurate information extraction
- Complex queries with multiple parts may receive incomplete answers

## Conclusion

Qwen2.5-Omni's video processing capabilities enable a wide range of applications from screen recording analysis to general video understanding. By following the examples and best practices in this guide, you can effectively leverage these capabilities in your projects.

---

# Page: Domain-Specific Applications

# Domain-Specific Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/omni_chatting_for_math.ipynb](cookbooks/omni_chatting_for_math.ipynb)
- [cookbooks/omni_chatting_for_music.ipynb](cookbooks/omni_chatting_for_music.ipynb)

</details>



This document explores specialized applications of Qwen2.5-Omni in specific domains, demonstrating how the model's multimodal capabilities can be leveraged for targeted use cases. While Qwen2.5-Omni is a general-purpose multimodal model, it excels in certain domain-specific scenarios such as mathematical reasoning, music understanding, scientific visualization analysis, and more.

For basic usage patterns and general capabilities, see [Basic Usage Guide](#4), and for specific modality interactions, refer to [Working with Audio](#4.1) and [Working with Video](#4.2).

## 1. Mathematical Reasoning

Qwen2.5-Omni demonstrates strong mathematical reasoning capabilities, making it particularly suitable for applications requiring mathematical problem-solving, equation interpretation, and step-by-step solution generation.

### 1.1 Mathematical Problem Solving

The model can interpret and solve a wide range of mathematical problems, from basic arithmetic to complex word problems. It processes both text-based math problems and those presented in images, such as handwritten equations or textbook pages.

```mermaid
flowchart LR
    subgraph "Mathematical Problem Solving"
        Input["Input: Math Problem"]
        Process["Problem Processing"]
        Reasoning["Mathematical Reasoning"]
        Solution["Step-by-Step Solution"]
    end

    Input --> Process
    Process --> Reasoning
    Reasoning --> Solution

    subgraph "Input Types"
        TextProblem["Text Math Problem"]
        ImageProblem["Image with Equations"]
        HandwrittenMath["Handwritten Mathematics"]
    end

    TextProblem --> Input
    ImageProblem --> Input
    HandwrittenMath --> Input
```

### 1.2 Performance Benchmarks

Qwen2.5-Omni demonstrates strong performance on mathematical reasoning benchmarks:

| Benchmark | Description | Performance |
|-----------|-------------|------------|
| GSM8K     | Grade School Math problems | Strong performance |
| MMLU (Math subset) | Massive Multitask Language Understanding - Math questions | Strong performance |

### 1.3 Example Applications

- Step-by-step math tutoring
- Equation interpretation from images
- Mathematical derivation explanation
- Scientific/engineering calculations
- Geometry problem solving

## 2. Music Understanding and Analysis

Qwen2.5-Omni can process and interpret musical content, making it suitable for applications involving music analysis, music theory, and audio content understanding.

### 2.1 Music Analysis Capabilities

```mermaid
flowchart TB
    subgraph "Music Understanding Flow"
        AudioInput["Audio Input: Music File"]
        Processing["Audio Processing"]
        Analysis["Music Analysis"]
        Output["Analysis Output"]
    end

    AudioInput --> Processing
    Processing --> Analysis
    Analysis --> Output

    subgraph "Analysis Types"
        Genre["Genre Classification"]
        Structure["Musical Structure"]
        Theory["Music Theory Analysis"]
        Instruments["Instrument Identification"]
        Mood["Mood/Emotional Content"]
    end

    Analysis --> Genre
    Analysis --> Structure
    Analysis --> Theory
    Analysis --> Instruments
    Analysis --> Mood
```

### 2.2 Example Applications

- Music genre classification
- Music theory explanation
- Musical structure analysis
- Instrument identification
- Mood/emotion detection in music
- Song information retrieval
- Music recommendation

## 3. Scientific Visualization Analysis

Qwen2.5-Omni can analyze and interpret scientific visualizations, including charts, graphs, and specialized scientific imagery.

### 3.1 Scientific Visualization Capabilities

```mermaid
flowchart LR
    subgraph "Scientific Visualization Analysis"
        Input["Scientific Visualization Input"]
        VisionProc["Visual Processing"]
        Analysis["Technical Analysis"]
        Response["Detailed Explanation"]
    end

    Input --> VisionProc
    VisionProc --> Analysis
    Analysis --> Response

    subgraph "Visualization Types"
        Charts["Charts & Graphs"]
        Plots["Scientific Plots"]
        Microscopy["Microscopy Images"]
        Diagrams["Technical Diagrams"]
        MedicalImaging["Medical Imaging"]
    end

    Charts --> Input
    Plots --> Input
    Microscopy --> Input
    Diagrams --> Input
    MedicalImaging --> Input
```

### 3.2 Example Applications

- Data visualization interpretation
- Medical image analysis assistance
- Scientific figure explanation
- Technical diagram interpretation
- Research paper figure analysis
- Educational visualization explanation

## 4. Domain-Specific Multimodal Interaction Architecture

This diagram illustrates how domain-specific applications integrate with Qwen2.5-Omni's architecture:

```mermaid
flowchart TB
    subgraph "Qwen2.5-Omni System"
        Model["Qwen2_5OmniForConditionalGeneration"]
        Processor["Qwen2_5OmniProcessor"]
        Utils["process_mm_info Function"]
    end

    subgraph "Domain-Specific Inputs"
        MathInput["Mathematical Problems"]
        MusicInput["Music Audio Files"]
        ScienceViz["Scientific Visualizations"]
        SpecializedDocs["Domain-Specific Documents"]
    end

    subgraph "Processing Path"
        PreProcess["Preprocessing"]
        Perception["Multimodal Perception"]
        DomainReasoning["Domain-Specific Reasoning"]
        Response["Domain-Knowledgeable Response"]
    end

    MathInput & MusicInput & ScienceViz & SpecializedDocs --> Utils
    Utils --> Processor
    Processor --> Model
    
    MathInput & MusicInput & ScienceViz & SpecializedDocs --> PreProcess
    PreProcess --> Perception
    Perception --> DomainReasoning
    DomainReasoning --> Response
```

## 5. Implementation Example: Math Problem Solving

When using Qwen2.5-Omni for mathematical problem-solving, users typically follow this pattern:

```python
from qwen_omni import Qwen2_5OmniProcessor, Qwen2_5OmniForConditionalGeneration

# Initialize the model and processor
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni")
model = Qwen2_5OmniForConditionalGeneration.from_pretrained("Qwen/Qwen2.5-Omni")

# For a text-based math problem
math_problem = "If a rectangle has a length of 10 cm and a width of 5 cm, what is its area?"
messages = [{"role": "user", "content": math_problem}]
text = processor.apply_chat_template(messages, tokenize=False)
inputs = processor(text, return_tensors="pt")
outputs = model.generate(**inputs, max_new_tokens=512)
response = processor.decode(outputs[0], skip_special_tokens=True)
print(response)

# For an image-based math problem (e.g., screenshot of equation)
from PIL import Image
math_image = Image.open("equation_image.jpg")
messages = [{"role": "user", "content": [{"type": "image", "image": math_image}, 
                                         {"type": "text", "text": "Solve this equation and show your steps."}]}]
# Process and generate as above
```

## 6. Implementation Example: Music Analysis

For music analysis applications, you can use Qwen2.5-Omni to process audio files and provide detailed musical insights:

```python
from qwen_omni import Qwen2_5OmniProcessor, Qwen2_5OmniForConditionalGeneration
import numpy as np

# Initialize the model and processor
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni")
model = Qwen2_5OmniForConditionalGeneration.from_pretrained("Qwen/Qwen2.5-Omni")

# For music analysis
music_file = "music_sample.mp3"
messages = [{"role": "user", "content": [{"type": "audio", "audio": music_file}, 
                                        {"type": "text", "text": "Analyze this music piece. What genre is it? Can you identify the instruments and describe its structure?"}]}]
text = processor.apply_chat_template(messages, tokenize=False)
mm_info = processor.process_mm_info(messages)
inputs = processor(text, audios=mm_info["audios"], return_tensors="pt")
outputs = model.generate(**inputs, max_new_tokens=512)
response = processor.decode(outputs[0], skip_special_tokens=True)
print(response)
```

## 7. Best Practices for Domain-Specific Applications

### 7.1 Prompting Strategies

For optimal results in domain-specific applications, consider these prompting strategies:

| Domain | Effective Prompting Strategies |
|--------|--------------------------------|
| Mathematics | Be specific about notation preferences, ask for step-by-step solutions, request explanations of concepts |
| Music | Specify aspects to analyze (rhythm, harmony, etc.), ask for comparisons to other styles/periods |
| Science | Request specific analysis parameters, ask for connections to relevant scientific concepts |

### 7.2 Performance Optimization

Domain-specific applications often involve complex reasoning. To optimize performance:

- Use longer generation settings (`max_new_tokens`) for detailed explanations
- Consider breaking complex tasks into smaller sequential steps
- For image-based content, ensure images are clear and well-cropped
- For audio content, ensure adequate audio quality and appropriate duration

## 8. Integration with External Domain Tools

For advanced domain-specific applications, consider integrating Qwen2.5-Omni with specialized tools:

```mermaid
flowchart LR
    subgraph "Domain-Specific Application Integration"
        Model["Qwen2.5-Omni Model"]
        Tools["Specialized Domain Tools"]
        Interface["Integration Interface"]
        Application["Domain Application"]
    end

    subgraph "Example Integrations"
        MathTools["Mathematical Libraries"]
        MusicTools["Audio Processing Tools"]
        SciTools["Scientific Visualization Software"]
    end

    Model <--> Interface
    Tools <--> Interface
    Interface --> Application

    MathTools --> Tools
    MusicTools --> Tools
    SciTools --> Tools
```

By integrating Qwen2.5-Omni with specialized domain tools, developers can create powerful applications that combine the model's multimodal understanding capabilities with domain-specific processing.

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a detailed overview of the various ways to deploy and serve the Qwen2.5-Omni model. It covers local deployment options, containerized solutions, and cloud API services, helping you choose the most appropriate deployment method based on your requirements for performance, memory usage, features, and ease of setup. For information about installation prerequisites, see [Installation and Setup](#3).

## Deployment Options Overview

Qwen2.5-Omni supports multiple deployment methods, each with different trade-offs:

```mermaid
flowchart TD
    User((User)) --> Deploy

    subgraph Deploy["Deployment Options"]
        HF["🤗 Transformers"]
        MS["🤖 ModelScope"]
        VL["vLLM"]
        Docker["Docker Container"]
        WebUI["Web Demo UI"]
        API["OpenAI-compatible API"]
    end

    subgraph Features["Key Capabilities"]
        T["Text Generation"]
        A["Audio Output"]
        MM["Multimodal Input"]
        TP["Tensor Parallelism"]
        RT["Real-time Interaction"]
        S["Streaming Output"]
    end

    HF --> T & A & MM
    MS --> T & A & MM
    VL --> T & MM & TP & S
    VL -.-> A
    Docker --> HF & VL & WebUI
    WebUI --> T & A & MM & RT
    API --> T & A & MM & S & RT
```

Sources: [README.md:46-53](), [README.md:1051-1086](), [README.md:1093-1152](), [README.md:1154-1169]()

### Comparison of Deployment Options

| Deployment Option | Text Output | Audio Output | Multi-GPU | Memory Efficiency | Setup Complexity | Real-time Interaction |
|-------------------|-------------|--------------|-----------|-------------------|------------------|----------------------|
| 🤗 Transformers   | ✓           | ✓            | ✗         | Low               | Low              | ✗                    |
| 🤖 ModelScope     | ✓           | ✓            | ✗         | Low               | Low              | ✗                    |
| Web Demo UI       | ✓           | ✓            | ✗         | Low               | Medium           | ✓                    |
| vLLM              | ✓           | ✓*           | ✓         | High              | High             | ✗                    |
| Docker            | ✓           | ✓            | ✓         | Varies            | Low              | ✓                    |
| OpenAI API        | ✓           | ✓            | N/A       | N/A               | Very Low         | ✓                    |

*vLLM API serving supports text-only output currently, but offline inference supports audio output.

Sources: [README.md:641-715](), [README.md:1093-1152]()

## 🤗 Transformers Deployment

Hugging Face Transformers provides the most straightforward way to deploy Qwen2.5-Omni for local inference, suitable for development and experimentation.

### Basic Implementation

The core deployment involves loading the model and processor, then setting up the generation pipeline:

```python
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info

# Load model
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B", 
    torch_dtype="auto", 
    device_map="auto"
)
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")

# Process input
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation, use_audio_in_video=True)
inputs = processor(text=text, audio=audios, images=images, videos=videos, 
                   return_tensors="pt", padding=True, use_audio_in_video=True)
inputs = inputs.to(model.device).to(model.dtype)

# Generate output
text_ids, audio = model.generate(**inputs, use_audio_in_video=True)
```

Sources: [README.md:661-714]()

### Memory Requirements

Memory usage varies significantly based on precision and input modalities, especially video length:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16      | 31.11 GB  | 41.85 GB  | 60.19 GB  |

*Note: Actual memory usage is typically at least 1.2x higher than these theoretical minimum values.

Sources: [README.md:723-727]()

### Performance Optimizations

#### Flash Attention 2

Enabling Flash Attention 2 significantly improves inference speed and reduces memory usage:

```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype=torch.bfloat16,
    device_map="auto",
    attn_implementation="flash_attention_2"
)
```

Flash Attention 2 requires compatible hardware and only works with `torch.float16` or `torch.bfloat16` precision.

Sources: [README.md:914-934]()

#### Disabling Audio Output

If you don't need audio generation, you can save approximately 2GB of GPU memory by either:

1. Disabling the Talker component entirely:
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype="auto",
    device_map="auto"
)
model.disable_talker()
```

2. Disabling audio output for specific generation calls:
```python
text_ids = model.generate(**inputs, return_audio=False)
```

Sources: [README.md:872-890]()

## 🤖 ModelScope Deployment

ModelScope is recommended for users in China as it helps solve issues with downloading checkpoints through the `snapshot_download` functionality. The usage pattern is similar to Transformers but leverages ModelScope's infrastructure for model hosting and retrieval.

Sources: [README.md:835-836]()

## Web Demo UI Deployment

The web demo provides an interactive interface for Qwen2.5-Omni through a browser, with minimal setup required.

### Setup and Installation

1. Install dependencies:
```bash
pip install -r requirements_web_demo.txt
```

2. Launch the demo:
```bash
# Standard launch
python web_demo.py

# Launch with Flash Attention 2 (recommended for better performance)
python web_demo.py --flash-attn2
```

3. Access the demo through the provided URL (typically `http://127.0.0.1:7860/`).

Sources: [README.md:1052-1086]()

### Web Demo Architecture

```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant WebUI as "Gradio Web Interface"
    participant Processor as "Qwen2_5OmniProcessor"
    participant Model as "Qwen2_5OmniForConditionalGeneration"
    
    User->>WebUI: Upload media (text/image/audio/video)
    WebUI->>Processor: Format conversation
    Processor->>Processor: apply_chat_template()
    Processor->>Processor: process_mm_info()
    Processor->>Model: Process inputs & generate
    
    alt Flash Attention 2 Enabled
        Model->>Model: Use accelerated attention
    else Standard Mode
        Model->>Model: Use standard attention
    end
    
    alt Audio Output Requested
        Model->>WebUI: Return text + audio
        WebUI->>User: Display text & play audio
    else Text-only Output
        Model->>WebUI: Return text
        WebUI->>User: Display text
    end
```

Sources: [README.md:1051-1086]()

## vLLM Deployment

vLLM provides optimized inference for Qwen2.5-Omni with better memory efficiency and support for tensor parallelism across multiple GPUs.

### Installation

To use vLLM with Qwen2.5-Omni, you need to install from a specific branch:

```bash
git clone -b qwen2_omni_public https://github.com/fyabc/vllm.git
cd vllm
git checkout 729feed3ec2beefe63fda30a345ef363d08062f8
pip install setuptools_scm torchdiffeq resampy x_transformers qwen-omni-utils accelerate
pip install -r requirements/cuda.txt 
pip install .
pip install git+https://github.com/huggingface/transformers
```

Sources: [README.md:1097-1106]()

### Offline Inference

vLLM supports both text-only and audio output generation:

```bash
# Text-only output with single GPU
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --thinker-only

# Text-only output with multiple GPUs
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --thinker-only \
    --thinker-devices [0,1,2,3] --thinker-gpu-memory-utilization 0.9 

# Audio output with single GPU
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager \
    --do-wave --voice-type Chelsie --warmup-voice-type Chelsie --output-dir output_wav

# Audio output with multiple GPUs
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager \
    --do-wave --voice-type Chelsie --warmup-voice-type Chelsie --thinker-devices [0,1] \
    --talker-devices [2] --code2wav-devices [3] --thinker-gpu-memory-utilization 0.9 \
    --talker-gpu-memory-utilization 0.9 --output-dir output_wav
```

Sources: [README.md:1112-1129]()

### Multi-GPU Architecture

```mermaid
flowchart LR
    subgraph "vLLM Multi-GPU Deployment"
        subgraph "Thinker Component (GPUs 0,1)"
            direction TB
            TP["Tensor Parallel Model"]
            TM["Text Generation"]
            TP --> TM
        end
        
        subgraph "Talker Component (GPU 2)"
            direction TB
            AC["Audio Codes Generation"]
        end
        
        subgraph "Audio Conversion (GPU 3)"
            direction TB
            C2W["Code to Waveform"]
        end
    end
    
    User["User Input"] --> TP
    TM --> AC
    AC --> C2W
    TM --> TextOut["Text Output"]
    C2W --> AudioOut["Audio Output"]
```

Sources: [README.md:1112-1129]()

### API Serving

vLLM can serve Qwen2.5-Omni through an OpenAI-compatible API endpoint:

```bash
# Single GPU serving
VLLM_USE_V1=0 vllm serve /path/to/Qwen2.5-Omni-7B/ --port 8000 --host 127.0.0.1 --dtype bfloat16

# Multi-GPU serving with tensor parallelism
VLLM_USE_V1=0 vllm serve /path/to/Qwen2.5-Omni-7B/ --port 8000 --host 127.0.0.1 --dtype bfloat16 -tp 4
```

Currently, vLLM API serving only supports text output (Thinker component) for Qwen2.5-Omni.

Sources: [README.md:1132-1152]()

## Docker Deployment

Docker provides a pre-built environment for running Qwen2.5-Omni without managing dependency installation.

### Running Docker Containers

```bash
# Run basic container
docker run --gpus all --ipc=host --network=host --rm --name qwen2.5-omni -it qwenllm/qwen-omni:2.5-cu121 bash

# Launch web demo from Docker
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B

# Launch web demo with Flash Attention 2
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B --flash-attn2
```

The Docker container includes all necessary dependencies for using Transformers, vLLM, and the web demo.

Sources: [README.md:1154-1169]()

## OpenAI-compatible API Integration

Qwen2.5-Omni is available through OpenAI-compatible API interfaces, providing the easiest deployment option without managing infrastructure.

### API Usage

```python
import base64
import numpy as np
import soundfile as sf
from openai import OpenAI

client = OpenAI(
    api_key="your_api_key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

messages = [
    {
        "role": "system",
        "content": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech.",
    },
    {
        "role": "user",
        "content": [
            {"type": "video_url", "video_url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2.5-Omni/draw.mp4"},
        ],
    },
]

# Qwen-Omni only supports stream mode
completion = client.chat.completions.create(
    model="qwen-omni-turbo",
    messages=messages,
    modalities=["text", "audio"],
    audio={
        "voice": "Cherry", # Cherry, Ethan, Serena, Chelsie available
        "format": "wav"
    },
    stream=True,
    stream_options={"include_usage": True}
)

text = []
audio_string = ""
for chunk in completion:
    if chunk.choices:
        if hasattr(chunk.choices[0].delta, "audio"):
            try:
                audio_string += chunk.choices[0].delta.audio["data"]
            except Exception as e:
                text.append(chunk.choices[0].delta.audio["transcript"])
    else:
        print(chunk.usage)

print("".join(text))
wav_bytes = base64.b64decode(audio_string)
wav_array = np.frombuffer(wav_bytes, dtype=np.int16)
sf.write("output.wav", wav_array, samplerate=24000)
```

For more details on the API, refer to the [Aliyun Model Studio documentation](https://help.aliyun.com/zh/model-studio/user-guide/qwen-omni).

Sources: [README.md:965-1011]()

## Deployment Decision Guide

When selecting a deployment option, consider these key factors:

```mermaid
flowchart TD
    Start["Deployment Decision"] --> Q1{"Need to modify/fine-tune<br>the model?"}
    Q1 -->|Yes| Q2{"Have GPU resources?"}
    Q1 -->|No| Q3{"Need advanced features?<br>(voice output, real-time)"}
    
    Q2 -->|Yes, high-end| HF["🤗 Transformers<br>with FlashAttn2"]
    Q2 -->|Yes, multiple GPUs| VLLM["vLLM<br>with tensor parallelism"]
    Q2 -->|No/Limited| API["OpenAI-compatible API"]
    
    Q3 -->|Yes| Q4{"Need ease of setup?"}
    Q3 -->|No| Q5{"Need batch processing?"}
    
    Q4 -->|Yes| Docker["Docker Container<br>with Web UI"]
    Q4 -->|No| WEBUI["Custom Web UI<br>Installation"]
    
    Q5 -->|Yes| VLLM2["vLLM for<br>batch processing"]
    Q5 -->|No| API2["OpenAI-compatible API"]
```

Sources: [README.md:1051-1152](), [README.md:1154-1169](), [README.md:950-1011]()

### Feature Compatibility Matrix

| Feature | 🤗 Transformers | 🤖 ModelScope | Web UI | vLLM | Docker | API |
|---------|----------------|--------------|--------|------|--------|-----|
| Text output | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Audio output | ✓ | ✓ | ✓ | ✓* | ✓ | ✓ |
| Video input | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Audio in video | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Voice customization | ✓ | ✓ | ✓ | ✓* | ✓ | ✓ |
| Multi-GPU | ✗ | ✗ | ✗ | ✓ | ✓ | N/A |
| Streaming output | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ |
| Real-time interaction | ✗ | ✗ | ✓ | ✗ | ✓ | ✓ |
| Batch processing | ✓ | ✓ | ✗ | ✓ | ✓ | ✗ |

*vLLM API serving supports text-only output currently, but offline inference supports audio output.

Sources: [README.md:723-934](), [README.md:1051-1152](), [README.md:1154-1169](), [README.md:965-1011]()

## Summary

This page has covered the various deployment options for Qwen2.5-Omni, from local inference using Transformers to fully managed API services. Each option has different trade-offs in terms of setup complexity, resource requirements, and feature support.

For detailed instructions on Docker deployment, see [Docker Deployment](#5.1).
For setting up and customizing the web demo, see [Web Demo Setup](#5.2).
For more details on vLLM deployment, see [vLLM Deployment](#5.3).
For comprehensive API integration information, see [API Integration](#5.4).

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile-omni-2.5-cu121](docker/Dockerfile-omni-2.5-cu121)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)

</details>



This page provides a comprehensive guide for deploying Qwen2.5-Omni using Docker containers. Docker deployment offers an isolated, consistent environment with all dependencies pre-configured, making it one of the easiest ways to run Qwen2.5-Omni. For other deployment options, see [Deployment Options](#5), [vLLM Deployment](#5.3), or [Web Demo Setup](#5.2).

## 1. Docker Deployment Overview

Qwen2.5-Omni provides an official Docker image with all dependencies pre-installed, including support for CUDA, the Qwen model framework, and necessary utilities for multimodal processing. This approach offers several advantages:

- Consistent environment across different host systems
- Pre-configured dependencies and optimal versions
- Easy deployment with minimal setup requirements
- Support for GPU acceleration through NVIDIA Container Toolkit
- Optional optimizations like Flash Attention

The Docker deployment can be used to run the web demo interface, providing a user-friendly way to interact with the model's multimodal capabilities.

## 2. Prerequisites

Before deploying Qwen2.5-Omni with Docker, ensure you have:

- Docker Engine installed (version 19.03 or later)
- NVIDIA Container Toolkit installed (for GPU support)
- At least one NVIDIA GPU with sufficient VRAM (recommended 16GB+)
- Qwen2.5-Omni model weights downloaded locally
- Sufficient disk space (approximately 30GB for the Docker image plus model weights)

## 3. Docker Deployment Architecture

```mermaid
flowchart TD
    subgraph "Host System"
        GPU["NVIDIA GPU"]
        ModelCheckpoint["Local Qwen2.5-Omni Checkpoint"]
        Browser["Web Browser"]
    end
    
    subgraph "Docker Container"
        subgraph "Base Layers"
            NVIDIACuda["NVIDIA CUDA 12.1 + cuDNN8"]
            Ubuntu["Ubuntu 22.04"]
        end
        
        subgraph "Runtime Environment"
            Python["Python 3"]
            Torch["PyTorch 2.6.0"]
            Transformers["Hugging Face Transformers"]
            QwenUtils["qwen-omni-utils"]
        end
        
        subgraph "Optional Components"
            FlashAttention["Flash Attention 2"]
            VLLM["vLLM (Optimized Fork)"]
        end
        
        subgraph "Application"
            WebDemo["web_demo.py"]
        end
    end
    
    GPU <-.-> NVIDIACuda
    ModelCheckpoint <-.-> WebDemo
    Browser <-.-> WebDemo

    NVIDIACuda --> Ubuntu
    Ubuntu --> Python
    Python --> Torch
    Torch --> Transformers
    Transformers --> QwenUtils
    QwenUtils --> FlashAttention
    FlashAttention --> VLLM
    VLLM --> WebDemo
```

Sources: [docker/Dockerfile-omni-2.5-cu121:3-34](), [docker/Dockerfile-omni-2.5-cu121:46-104]()

## 4. Deployment Process

```mermaid
sequenceDiagram
    participant User
    participant Script as docker_web_demo.sh
    participant Docker as Docker Engine
    participant Container as Qwen2.5-Omni Container
    participant Model as Qwen2.5-Omni Model
    
    User->>Script: Execute with parameters
    Script->>Script: Validate checkpoint path
    Script->>Docker: Pull qwenllm/qwen-omni:2.5-cu121
    Docker-->>Script: Image pulled
    
    Script->>Docker: Run container with mounted model path
    Docker->>Container: Create and start
    Container->>Model: Load model from mounted path
    Container->>Container: Start web server on port 8901
    
    Container-->>Script: Container started successfully
    Script-->>User: Display access URL and management commands
    
    User->>Container: Access web UI via browser
    Container->>Model: Process user inputs
    Model-->>Container: Generate responses
    Container-->>User: Display model outputs
```

Sources: [docker/docker_web_demo.sh:4-73]()

## 5. Deployment Instructions

### 5.1 Using the Automated Script

The repository provides a convenient shell script (`docker_web_demo.sh`) that automates the process of pulling the Docker image and running the container.

1. **Basic Usage:**

```bash
bash docker/docker_web_demo.sh -c /path/to/Qwen2.5-Omni-7B
```

2. **Custom Configuration:**

```bash
bash docker/docker_web_demo.sh \
  -i qwenllm/qwen-omni:2.5-cu121 \
  -c /path/to/Qwen2.5-Omni-7B \
  -n my-qwen-container \
  --port 8080 \
  --flash-attn2
```

### 5.2 Script Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `-i, --image-name` | Docker image name | `qwenllm/qwen-omni:2.5-cu121` |
| `-c, --checkpoint` | Path to model checkpoint directory | Required parameter |
| `-n, --container-name` | Name for the Docker container | `qwen2.5-omni` |
| `--port` | Host port to map to container's port 8901 | `8901` |
| `--flash-attn2` | Enable Flash Attention 2 optimization | Disabled by default |
| `-h, --help` | Display help information | - |

Sources: [docker/docker_web_demo.sh:5-48]()

### 5.3 Manual Deployment

If you prefer more control over the deployment process, you can run the Docker commands manually:

1. **Pull the Docker image:**

```bash
docker pull qwenllm/qwen-omni:2.5-cu121
```

2. **Run the container:**

```bash
docker run --gpus all -d --restart always --name qwen2.5-omni \
  -v /var/run/docker.sock:/var/run/docker.sock -p 8901:8901 \
  --mount type=bind,source=/path/to/Qwen2.5-Omni-7B,target=/data/shared/Qwen/Qwen2.5-Omni-7B \
  -it qwenllm/qwen-omni:2.5-cu121 \
  python web_demo.py --server-port 8901 --server-name 0.0.0.0 -c /data/shared/Qwen/Qwen2.5-Omni-7B
```

3. **Access the web interface:**
   Open your browser and navigate to `http://localhost:8901`

Sources: [docker/docker_web_demo.sh:65-69]()

## 6. Docker Image Details

The official Qwen2.5-Omni Docker image (`qwenllm/qwen-omni:2.5-cu121`) is built in several stages:

### 6.1 Base Image

The image is built on NVIDIA's CUDA 12.1 image with cuDNN8 and Ubuntu 22.04, providing the necessary CUDA libraries for GPU acceleration.

Sources: [docker/Dockerfile-omni-2.5-cu121:3-6]()

### 6.2 System Dependencies

The image installs various system packages required for building and running the model:

- Development tools: git, git-lfs, python3-dev, cmake
- Audio processing: libsndfile1, ffmpeg
- Utilities: wget, vim, ccache

Sources: [docker/Dockerfile-omni-2.5-cu121:8-31]()

### 6.3 Python Dependencies

The image includes PyTorch 2.6.0 and other important Python packages:

- ML frameworks: torch, torchvision, torchaudio, xformers
- Hugging Face libraries: transformers, accelerate
- Qwen utilities: qwen-omni-utils
- Web interface: gradio
- Audio/video processing: librosa, ffmpeg-python, soundfile, av

Sources: [docker/Dockerfile-omni-2.5-cu121:46-102]()

### 6.4 Optional Optimizations

The image can optionally include performance optimizations:

- **Flash Attention 2**: A faster attention implementation for improved performance
- **vLLM**: An optimized inference engine (from a specific fork tailored for Qwen2.5-Omni)

Sources: [docker/Dockerfile-omni-2.5-cu121:51-90]()

## 7. Managing Docker Containers

### 7.1 Viewing Container Status

```bash
docker ps -a | grep qwen2.5-omni
```

### 7.2 Viewing Container Logs

```bash
docker logs qwen2.5-omni
```

### 7.3 Stopping and Removing the Container

```bash
docker stop qwen2.5-omni
docker rm qwen2.5-omni
```

### 7.4 Restarting the Container

```bash
docker restart qwen2.5-omni
```

## 8. Troubleshooting

### 8.1 Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Container fails to start | GPU not available to Docker | Ensure NVIDIA Container Toolkit is installed and configured |
| Out of memory errors | Insufficient GPU memory | Use a GPU with more VRAM or reduce model batch size |
| Model checkpoint not found | Incorrect path to checkpoint | Verify the checkpoint path contains `config.json` |
| Connection refused | Web server not running or port conflict | Check container logs and ensure port is available |

### 8.2 Docker Image Build Process

If you need to build the Docker image yourself instead of using the pre-built image, you can examine the Dockerfile at [docker/Dockerfile-omni-2.5-cu121]() and build it using:

```bash
docker build -f docker/Dockerfile-omni-2.5-cu121 -t qwenllm/qwen-omni:2.5-cu121 .
```

Note that building the image from scratch will take significant time due to the compilation of various components, especially Flash Attention and vLLM.

Sources: [docker/Dockerfile-omni-2.5-cu121:53-90]()

## 9. Next Steps

After successfully deploying Qwen2.5-Omni using Docker, you can:

1. Explore the web interface to interact with the model
2. Customize the web demo for your specific use case
3. Integrate the Docker container into your application workflows
4. Explore more advanced deployment options like vLLM for improved performance

For more information on using the web demo interface, see [Web Demo Setup](#5.2).

---

# Page: Web Demo Setup

# Web Demo Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo.py](web_demo.py)

</details>



This document provides instructions for setting up and customizing the web demo interface for interacting with Qwen2.5-Omni. For information about Docker deployment, see [Docker Deployment](#5.1), and for vLLM deployment, see [vLLM Deployment](#5.3).

## Overview

The Qwen2.5-Omni web demo provides a user-friendly interface for interacting with the model using text, images, audio, and video inputs. It offers two interaction modes: "Online" for real-time capture using microphone/webcam and "Offline" for uploading files.

```mermaid
flowchart TD
    subgraph "Web Demo Architecture"
        UI["Gradio Web Interface"]
        Processor["Qwen2_5OmniProcessor"]
        Model["Qwen2_5OmniForConditionalGeneration"]
        Utils["process_mm_info"]
    end
    
    subgraph "User Inputs"
        Text["Text Input"]
        Images["Image Upload"]
        Audio["Audio Upload/Recording"]
        Video["Video Upload/Recording"]
    end
    
    subgraph "Processing"
        Format["format_history()"]
        Template["apply_chat_template()"]
        Generation["generate()"]
    end
    
    subgraph "Outputs"
        TextOut["Text Response"]
        AudioOut["Speech Output"]
    end
    
    Text & Images & Audio & Video --> UI
    UI --> Format
    Format --> Template
    Template --> Utils
    Utils --> Processor
    Processor --> Model
    Model --> Generation
    Generation --> TextOut
    Generation --> AudioOut
    TextOut & AudioOut --> UI
```

Sources: [web_demo.py:1-377]()

## Prerequisites

Before setting up the web demo, ensure you have the following dependencies installed:

```bash
pip install -r requirements_web_demo.txt
```

The key dependencies include:

| Dependency | Purpose |
|------------|---------|
| gradio | Web interface framework |
| modelscope_studio | UI components |
| transformers | Model loading and processing |
| ffmpeg | Audio/video processing |
| soundfile | Audio file handling |
| accelerate | Model optimization |

**Optional**: If you plan to use Flash Attention 2 for improved performance, uncomment the `flash-attn==2.7.4.post1` line in the requirements file.

Sources: [requirements_web_demo.txt:1-17]()

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements_web_demo.txt
```

### 2. Launch the Web Demo

The basic command to launch the web demo is:

```bash
python web_demo.py
```

### 3. Command-line Arguments

The web demo supports several command-line arguments for customization:

```mermaid
flowchart LR
    Start["python web_demo.py"] --> Args["Command-line Arguments"]
    Args --> Model["--checkpoint-path\nModel checkpoint"]
    Args --> Hardware["--cpu-only\nCPU only mode"]
    Args --> Optimization["--flash-attn2\nEnable Flash Attention 2"]
    Args --> Networking["--share\n--server-port\n--server-name"]
    Args --> UI["--ui-language\n--inbrowser"]
```

| Argument | Description | Default |
|----------|-------------|---------|
| `-c`, `--checkpoint-path` | Path to model checkpoint | "Qwen/Qwen2.5-Omni-7B" |
| `--cpu-only` | Run on CPU only | False |
| `--flash-attn2` | Use Flash Attention 2 | False |
| `--share` | Create a publicly shareable link | False |
| `--inbrowser` | Auto-launch in browser | False |
| `--server-port` | Port for the web server | 7860 |
| `--server-name` | Server hostname | "127.0.0.1" |
| `--ui-language` | UI language (en/zh) | "en" |

Example with custom settings:

```bash
python web_demo.py --checkpoint-path "/path/to/model" --server-port 8000 --ui-language zh
```

Sources: [web_demo.py:379-407]()

## Web Demo Architecture

The web demo is built using the following key components:

```mermaid
classDiagram
    class _load_model_processor {
        +args → arguments
        +return → model, processor
    }
    
    class _launch_demo {
        +args → arguments
        +model → Qwen2_5OmniForConditionalGeneration
        +processor → Qwen2_5OmniProcessor
    }
    
    class format_history {
        +history → conversation history
        +system_prompt → system instructions
        +return → formatted messages
    }
    
    class predict {
        +messages → formatted messages
        +voice → selected voice
        +return → text and audio response
    }
    
    class media_predict {
        +audio → audio input
        +video → video input
        +history → conversation history
        +system_prompt → system instructions
        +voice_choice → selected voice
    }
    
    class chat_predict {
        +text → text input
        +audio → audio input
        +image → image input
        +video → video input
        +history → conversation history
        +system_prompt → system instructions
        +voice_choice → selected voice
    }
    
    _load_model_processor --> _launch_demo
    _launch_demo --> format_history
    format_history --> predict
    media_predict --> format_history
    chat_predict --> format_history
    predict --> Qwen2_5OmniProcessor
    predict --> Qwen2_5OmniForConditionalGeneration
```

Sources: [web_demo.py:18-34](), [web_demo.py:36-128](), [web_demo.py:130-213]()

### Main Components

1. **Model Loading**: Handled by `_load_model_processor()`
2. **UI Creation**: Managed by `_launch_demo()`
3. **Input Processing**: 
   - `format_history()`: Prepares conversation history
   - `process_mm_info()`: Processes multimedia inputs
4. **Prediction Functions**:
   - `predict()`: Core function handling model inference
   - `media_predict()`: Processes inputs from the Online tab
   - `chat_predict()`: Processes inputs from the Offline tab

Sources: [web_demo.py:18-213]()

## User Interface

The web demo provides two primary interaction modes:

```mermaid
flowchart TD
    subgraph "Web Demo Interface"
        Tabs["Tabs"]
        Tabs -->|"Tab 1"| Online["Online Mode"]
        Tabs -->|"Tab 2"| Offline["Offline Mode"]
        
        subgraph "Online Mode Components"
            Microphone["Microphone Recording"]
            Webcam["Webcam Recording"]
            OnlineChatbot["Chatbot Display"]
            OnlineButtons["Submit/Stop/Clear Buttons"]
        end
        
        subgraph "Offline Mode Components"
            TextInput["Text Input"]
            AudioUpload["Audio Upload"]
            ImageUpload["Image Upload"] 
            VideoUpload["Video Upload"]
            OfflineChatbot["Chatbot Display"]
            OfflineButtons["Submit/Stop/Clear Buttons"]
        end
        
        subgraph "Common Components"
            SystemPrompt["System Prompt (Sidebar)"]
            VoiceChoice["Voice Selection"]
        end
    end
```

Sources: [web_demo.py:215-369]()

### Online Mode

The Online mode allows real-time interaction using:
- Microphone for audio recording
- Webcam for video recording with audio

This mode is ideal for live conversation with the model using speech and video.

Sources: [web_demo.py:242-281]()

### Offline Mode

The Offline mode supports:
- Text input through a textbox
- Audio file uploads
- Image file uploads
- Video file uploads

This mode is suitable for prepared content and files.

Sources: [web_demo.py:283-369]()

## Customization Options

### 1. System Prompt

The system prompt defines the model's behavior and can be customized through the sidebar:

```
You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech.
```

Sources: [web_demo.py:41](), [web_demo.py:217-218]()

### 2. Voice Selection

The demo supports multiple voice options:
- Chelsie (default)
- Ethan

These voices are selected through a dropdown menu in the interface.

Sources: [web_demo.py:38-39](), [web_demo.py:238-240]()

### 3. UI Language

The UI language can be set to English or Chinese using the `--ui-language` parameter:

```bash
python web_demo.py --ui-language zh  # For Chinese UI
```

Sources: [web_demo.py:43-50](), [web_demo.py:404]()

## Implementation Details

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio Interface
    participant Processor as Qwen2_5OmniProcessor
    participant Utils as process_mm_info
    participant Model as Qwen2_5OmniForConditionalGeneration
    
    User->>UI: Submit input (text/media)
    UI->>UI: format_history()
    UI->>Processor: apply_chat_template()
    UI->>Utils: process_mm_info()
    Utils-->>UI: processed audios, images, videos
    UI->>Processor: tokenize inputs
    Processor-->>Model: prepared tensors
    Model->>Model: generate()
    Model-->>UI: text response
    Model-->>UI: audio response (if enabled)
    UI-->>User: Display response
```

Sources: [web_demo.py:105-128]()

### Media Processing

For video inputs, the demo converts WebM format (commonly used by browsers) to MP4:

```
function: convert_webm_to_mp4
purpose: Convert browser-captured WebM videos to MP4 format
implementation: Uses ffmpeg to convert with audio settings (16kHz, 192k bitrate)
```

Sources: [web_demo.py:52-63]()

## Launching the Web Server

The demo is launched with the following configuration:

```python
demo.queue(default_concurrency_limit=100, max_size=100).launch(
    max_threads=100,
    ssr_mode=False,
    share=args.share,
    inbrowser=args.inbrowser,
    server_port=args.server_port,
    server_name=args.server_name
)
```

This configures:
- Queue size: 100 requests maximum
- Concurrency limit: 100 concurrent requests
- Max threads: 100 threads for processing
- Server-side rendering: Disabled
- Other parameters from command-line args

Sources: [web_demo.py:371-376]()

## Troubleshooting

### Common Issues

1. **Missing Dependencies**
   - Ensure all requirements are installed using `pip install -r requirements_web_demo.txt`
   - For video functionality, verify ffmpeg is properly installed

2. **Out of Memory Errors**
   - Use a smaller model checkpoint
   - Add `--cpu-only` flag (though this will be much slower)

3. **Video Conversion Failures**
   - Check ffmpeg installation and logs
   - The conversion error is logged in the console: [web_demo.py:60-63]()

4. **Port Already in Use**
   - Change the port with `--server-port`

Sources: [web_demo.py:52-63](), [web_demo.py:402]()

---

# Page: vLLM Deployment

# vLLM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a comprehensive guide for deploying Qwen2.5-Omni using vLLM, a high-performance inference engine specifically optimized for large language models. vLLM offers significant improvements in throughput, latency, and memory efficiency compared to standard deployment methods, making it ideal for production environments.

For standard Transformers-based deployment, see [Basic Usage Guide](#4). For Docker container deployment, see [Docker Deployment](#5.1). For API integration, see [API Integration](#5.4).

## Installation and Setup

vLLM support for Qwen2.5-Omni requires a custom fork with special implementation for this model:

```bash
git clone -b qwen2_omni_public https://github.com/fyabc/vllm.git
cd vllm
git checkout 729feed3ec2beefe63fda30a345ef363d08062f8
pip install setuptools_scm torchdiffeq resampy x_transformers qwen-omni-utils accelerate
pip install -r requirements/cuda.txt 
pip install .
pip install git+https://github.com/huggingface/transformers
```

Sources: [README.md:1097-1106]()

## vLLM Architecture for Qwen2.5-Omni

vLLM's implementation for Qwen2.5-Omni is designed to work with the model's Thinker-Talker architecture, providing both text-only and audio output capabilities.

### Component Architecture

```mermaid
graph TD
    subgraph "vLLM Qwen2.5-Omni Architecture"
        ThinkerComp["Thinker Component"]
        TalkerComp["Talker Component"]
        Code2WavComp["Code2Wav Component"]
    end
    
    Input["Multimodal Input"]
    APIOutput["API Output (Text Only)"]
    OfflineOutput["Offline Output (Text + Audio)"]
    
    Input --> ThinkerComp
    ThinkerComp --> |"API Serving"| APIOutput
    ThinkerComp --> TalkerComp
    TalkerComp --> Code2WavComp
    Code2WavComp --> |"Offline Inference"| OfflineOutput
```

Sources: [README.md:1110-1129]()

## Deployment Options

vLLM offers two primary deployment modes for Qwen2.5-Omni:

### Offline Inference

This method supports the full capabilities of Qwen2.5-Omni, including both text and audio output.

#### Text-Only Output (Thinker-Only Mode)

```bash
# Single GPU
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --thinker-only

# Multiple GPUs
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --thinker-only --thinker-devices [0,1,2,3] --thinker-gpu-memory-utilization 0.9
```

#### Audio Output Mode

```bash
# Single GPU
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --do-wave --voice-type Chelsie --warmup-voice-type Chelsie --output-dir output_wav

# Multiple GPUs (component distribution)
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --do-wave --voice-type Chelsie --warmup-voice-type Chelsie --thinker-devices [0,1] --talker-devices [2] --code2wav-devices [3] --thinker-gpu-memory-utilization 0.9 --talker-gpu-memory-utilization 0.9 --output-dir output_wav
```

Sources: [README.md:1112-1129]()

### Online API Serving

vLLM can serve Qwen2.5-Omni through an OpenAI-compatible API, but currently only supports text output (no audio generation):

```bash
# Single GPU
VLLM_USE_V1=0 vllm serve /path/to/Qwen2.5-Omni-7B/ --port 8000 --host 127.0.0.1 --dtype bfloat16

# Multiple GPUs (tensor parallelism)
VLLM_USE_V1=0 vllm serve /path/to/Qwen2.5-Omni-7B/ --port 8000 --host 127.0.0.1 --dtype bfloat16 -tp 4
```

Sources: [README.md:1133-1137]()

### Deployment Workflow

```mermaid
flowchart TB
    Install["Install Custom vLLM"] --> Choose["Choose Deployment Mode"]
    Choose --> TextOnly["Text-Only Mode"]
    Choose --> AudioOutput["Audio Output Mode"]
    
    TextOnly --> SingleGPUText["Single GPU Deployment"]
    TextOnly --> MultiGPUText["Multi-GPU Deployment"]
    AudioOutput --> SingleGPUAudio["Single GPU Deployment"]
    AudioOutput --> MultiGPUAudio["Multi-GPU Deployment"]
    
    SingleGPUText --> |"VLLM_USE_V1=0 vllm serve"| APIServe["API Serving"]
    MultiGPUText --> |"VLLM_USE_V1=0 vllm serve -tp N"| APIServe
    
    SingleGPUText --> |"--thinker-only"| OfflineText["Offline Text-Only"]
    MultiGPUText --> |"--thinker-only<br>--thinker-devices"| OfflineText
    
    SingleGPUAudio --> |"--do-wave"| OfflineAudio["Offline Audio Output"]
    MultiGPUAudio --> |"--do-wave<br>Component distribution"| OfflineAudio
```

Sources: [README.md:1093-1152]()

## API Usage Example

Once the vLLM server is running, you can interact with it using the OpenAI-compatible API:

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
    "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": "https://modelscope.oss-cn-beijing.aliyuncs.com/resource/qwen.png"}},
        {"type": "audio_url", "audio_url": {"url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2.5-Omni/cough.wav"}},
        {"type": "text", "text": "What is the text in the illustrate ans what it the sound in the audio?"}
    ]}
    ]
    }'
```

Sources: [README.md:1140-1152]()

## Advanced Configuration

### GPU Resource Distribution

When using multiple GPUs, you can distribute components across different devices:

| Component | Parameter | Function |
|-----------|-----------|----------|
| Thinker | `--thinker-devices` | Text generation component |
| Talker | `--talker-devices` | Audio generation component |
| Code2Wav | `--code2wav-devices` | Audio waveform conversion |

### Memory Optimization

For fine-tuned control over memory usage:

- `--thinker-gpu-memory-utilization` controls memory allocation for the Thinker component (default: 0.9)
- `--talker-gpu-memory-utilization` controls memory allocation for the Talker component (default: 0.9)
- For API serving, tensor parallelism (`-tp N`) distributes the model across multiple GPUs
- Text-only mode requires significantly less memory than audio output mode

Sources: [README.md:1122-1129]()

## Docker Deployment

An alternative to manual installation is using the official Docker image, which comes with all dependencies pre-installed:

```bash
docker run --gpus all --ipc=host --network=host --rm --name qwen2.5-omni -it qwenllm/qwen-omni:2.5-cu121 bash
```

Sources: [README.md:1154-1160]()

## Limitations and Troubleshooting

- vLLM API serving currently only supports text output (thinker-only mode)
- For audio output, you must use the offline inference mode
- Audio output support in vLLM for Qwen2.5-Omni is a recent addition (April 2025)
- The custom vLLM implementation requires specific dependency versions as listed in the installation section

For more detailed information about vLLM deployment with multimodal models, refer to the [vLLM official documentation](https://docs.vllm.ai/en/latest/serving/multimodal_inputs.html).

Sources: [README.md:26-26](), [README.md:1095-1096]()

---

# Page: API Integration

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides technical documentation on how to integrate with Qwen2.5-Omni through available remote API services. It focuses specifically on using the OpenAI-compatible API interface provided through Aliyun's DashScope service. For information on local deployment options, see [Docker Deployment](#5.1) and [vLLM Deployment](#5.3).

## API Integration Architecture

The following diagram illustrates how the API integration fits into the overall Qwen2.5-Omni system architecture:

```mermaid
graph TD
    subgraph "Client Applications"
        WebApp["Web Application"]
        MobileApp["Mobile Application"]
        ServerApp["Server Application"]
    end
    
    subgraph "API Gateway"
        OAIClient["OpenAI Client"]
        HTTPReq["Direct HTTP Requests"]
    end
    
    subgraph "DashScope Service"
        APIEndpoint["OpenAI-compatible Endpoint"]
        Auth["Authentication"]
        Routing["Request Routing"]
    end
    
    subgraph "Qwen2.5-Omni Processing"
        Processor["Qwen2_5OmniProcessor"]
        Model["Qwen2_5OmniForConditionalGeneration"]
    end
    
    WebApp & MobileApp & ServerApp --> OAIClient
    WebApp & MobileApp & ServerApp --> HTTPReq
    
    OAIClient & HTTPReq --> APIEndpoint
    APIEndpoint --> Auth
    Auth --> Routing
    Routing --> Processor
    Processor --> Model
    
    Model --> APIEndpoint
```

Sources: [README.md:945-1015]()

## Authentication and Setup

To use the Qwen2.5-Omni API, you'll need an API key from Aliyun DashScope service.

1. Install the OpenAI Python client:
```bash
pip install openai
```

2. Configure your client with the API key and DashScope base URL:
```python
from openai import OpenAI

client = OpenAI(
    api_key="your_api_key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
```

Sources: [README.md:951-968]()

## API Request and Response Flow

This diagram shows the request/response flow when interacting with the Qwen2.5-Omni API:

```mermaid
sequenceDiagram
    participant Client
    participant OpenAIClient as "OpenAI Client"
    participant DashScope as "DashScope API"
    participant Qwen as "Qwen2.5-Omni"
    
    Client->>OpenAIClient: Configure client with API key
    Client->>OpenAIClient: Prepare messages with multimodal content
    OpenAIClient->>DashScope: POST /chat/completions
    Note over OpenAIClient,DashScope: Request with model, messages, modalities
    
    DashScope->>Qwen: Process request
    
    loop Streaming Response
        Qwen-->>DashScope: Generate text chunk
        DashScope-->>OpenAIClient: Stream text chunk
        OpenAIClient-->>Client: text_chunk.choices[0].delta.content
        
        Qwen-->>DashScope: Generate audio chunk
        DashScope-->>OpenAIClient: Stream audio chunk
        OpenAIClient-->>Client: audio_chunk.choices[0].delta.audio["data"]
    end
    
    DashScope-->>OpenAIClient: Usage statistics
    OpenAIClient-->>Client: chunk.usage
```

Sources: [README.md:983-1010]()

## Multimodal Input Support

The API supports various input modalities through structured message formats:

| Input Type | Format | Description |
|------------|--------|-------------|
| Text | `{"type": "text", "text": "Your text here"}` | Regular text input |
| Image | `{"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}}` | Image URL |
| Audio | `{"type": "audio_url", "audio_url": {"url": "https://example.com/audio.wav"}}` | Audio URL |
| Video | `{"type": "video_url", "video_url": {"url": "https://example.com/video.mp4"}}` | Video URL |

Sources: [README.md:969-982]()

## Audio Output Configuration

When requesting audio output, you can customize the voice using the `audio` parameter:

| Voice Option | Description |
|--------------|-------------|
| Cherry | Female voice |
| Ethan | Male voice |
| Serena | Alternative female voice |
| Chelsie | Alternative female voice |

Sources: [README.md:987-991]()

## System Prompt Requirements

**Important**: For audio output functionality, you must use a specific system prompt. Without this exact prompt, audio output may not work as expected:

```json
{
    "role": "system",
    "content": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."
}
```

Sources: [README.md:842-850](), [README.md:969-975]()

## Complete API Usage Example

Below is a comprehensive example of using the Qwen2.5-Omni API with video input and audio output:

```python
import base64
import numpy as np
import soundfile as sf

from openai import OpenAI

client = OpenAI(
    api_key="your_api_key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

messages = [
    {
        "role": "system",
        "content": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech.",
    },
    {
        "role": "user",
        "content": [
            {"type": "video_url", "video_url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2.5-Omni/draw.mp4"},
        ],
    },
]

# Qwen-Omni only supports stream mode
completion = client.chat.completions.create(
    model="qwen-omni-turbo",
    messages=messages,
    modalities=["text", "audio"],
    audio={
        "voice": "Cherry", # Cherry, Ethan, Serena, Chelsie is available
        "format": "wav"
    },
    stream=True,
    stream_options={"include_usage": True}
)

text = []
audio_string = ""
for chunk in completion:
    if chunk.choices:
        if hasattr(chunk.choices[0].delta, "audio"):
            try:
                audio_string += chunk.choices[0].delta.audio["data"]
            except Exception as e:
                text.append(chunk.choices[0].delta.audio["transcript"])
    else:
        print(chunk.usage)

print("".join(text))
wav_bytes = base64.b64decode(audio_string)
wav_array = np.frombuffer(wav_bytes, dtype=np.int16)
sf.write("output.wav", wav_array, samplerate=24000)
```

Sources: [README.md:959-1015]()

## API Parameters Reference

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | string | The model to use (e.g., "qwen-omni-turbo") |
| `messages` | array | Array of message objects with role and content |
| `modalities` | array | Output modalities (e.g., ["text", "audio"]) |
| `audio` | object | Configuration for audio output (voice, format) |
| `stream` | boolean | Whether to stream the response (required for Qwen-Omni) |
| `stream_options` | object | Additional streaming options like usage statistics |

Sources: [README.md:983-996]()

## Processing API Responses

The API response processing flow is illustrated below:

```mermaid
flowchart TD
    subgraph "Response Processing"
        Start["Receive Streaming Response"]
        
        CheckChoices{"Has choices?"}
        CheckAudio{"Has audio?"}
        TryAudio{"Try getting audio data"}
        AppendAudio["Append to audio_string"]
        AppendTranscript["Append to text array"]
        AppendText["Append to text array"]
        ProcessUsage["Process usage statistics"]
        
        DecodeAudio["Decode base64 audio"]
        ConvertAudio["Convert to numpy array"]
        SaveAudio["Save WAV file"]
        JoinText["Join text array"]
        DisplayText["Display text response"]
    end
    
    Start --> CheckChoices
    
    CheckChoices -->|Yes| CheckAudio
    CheckChoices -->|No| ProcessUsage
    
    CheckAudio -->|Yes| TryAudio
    CheckAudio -->|No| AppendText
    
    TryAudio -->|Success| AppendAudio
    TryAudio -->|Error| AppendTranscript
    
    AppendAudio & AppendTranscript & AppendText --> CheckChoices
    
    ProcessUsage --> DecodeAudio
    
    DecodeAudio --> ConvertAudio
    ConvertAudio --> SaveAudio
    
    ProcessUsage --> JoinText
    JoinText --> DisplayText
```

Sources: [README.md:997-1014]()

## Customization Settings

Since Qwen2.5-Omni does not support standard prompt settings when using audio output, you can control model behavior by adding conversations to the message history. For example:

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
            {"type": "text", "text": "Who are you?"},
        ],
    },
]
```

This technique allows you to establish model behavior without changing the required system prompt.

Sources: [README.md:1016-1041]()

## Error Handling

Common errors when using the API include:

| Error | Possible Cause | Resolution |
|-------|----------------|------------|
| Authentication Error | Invalid API key | Check your API key is correct and active |
| InvalidRequestError | Malformed request, missing parameters | Verify request format follows documentation |
| RateLimitError | Too many requests in a time period | Implement backoff strategy and respect rate limits |
| ServiceUnavailableError | DashScope service issues | Implement retry logic with exponential backoff |

## API vs. Local Deployment Comparison

| Aspect | API Integration | Local Deployment |
|--------|----------------|------------------|
| Setup Complexity | Simple API key setup | Requires hardware setup and model loading |
| Hardware Requirements | None (server-side) | Significant GPU memory (31+ GB for BF16) |
| Latency | Network-dependent | Direct compute, potentially lower |
| Scalability | Built-in | Requires manual configuration |
| Customization | Limited to API parameters | Full control over model settings |
| Cost | Usage-based billing | One-time hardware cost |
| Multimodal Support | Full support | Full support |

Sources: [README.md:717-726]()

## Additional Resources

For more detailed information on Qwen2.5-Omni API usage, refer to:
- [Aliyun Model Studio Guide](https://help.aliyun.com/zh/model-studio/user-guide/qwen-omni)
- [Qwen Chat](https://chat.qwenlm.ai/) for interactive examples

---

# Page: API Reference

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

# Page: Model and Processor Classes

# Model and Processor Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides technical documentation for the two core classes in the Qwen2.5-Omni system: `Qwen2_5OmniForConditionalGeneration` and `Qwen2_5OmniProcessor`. These classes form the foundation of Qwen2.5-Omni's multimodal capabilities, enabling it to process diverse input modalities (text, images, audio, video) and generate text and speech outputs.

For information about supporting utility functions like `process_mm_info()`, see [Utility Functions](#6.2).

## Class Overview and Relationship

The model and processor classes work together to transform multimodal inputs into text and audio outputs:

```mermaid
flowchart TB
    subgraph "Input Pipeline"
        conversation["Conversation Data"]
        apply_chat["processor.apply_chat_template()"]
        process_mm["process_mm_info()"]
        processor_call["processor()"]
        inputs["Model Inputs (Tensors)"]
    end
    
    subgraph "Model Classes"
        qwen_processor["Qwen2_5OmniProcessor"]
        qwen_model["Qwen2_5OmniForConditionalGeneration"]
    end
    
    subgraph "Output Pipeline"
        generate["model.generate()"]
        batch_decode["processor.batch_decode()"]
        outputs["Text + Audio Outputs"]
    end
    
    conversation --> apply_chat
    conversation --> process_mm
    apply_chat --> processor_call
    process_mm --> processor_call
    processor_call --> inputs
    inputs --> generate
    generate --> batch_decode
    batch_decode --> outputs
    
    qwen_processor -.-> apply_chat
    qwen_processor -.-> processor_call
    qwen_processor -.-> batch_decode
    qwen_model -.-> generate
```

Sources:
- README.md:669-717

## Qwen2_5OmniProcessor

The `Qwen2_5OmniProcessor` class handles tokenization, multimodal input processing, and output decoding.

### Initialization

```python
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")
```

Sources:
- README.md:682

### Key Methods

#### apply_chat_template()

Formats conversation data according to the model's expected chat template:

```python
text = processor.apply_chat_template(
    conversation,  # List of conversation messages
    add_generation_prompt=True,  # Add prompt token for generation
    tokenize=False  # Return text string, not tokens
)
```

Sources:
- README.md:703
- README.md:824

#### __call__() (Direct Invocation)

Processes multimodal inputs and returns tokenized tensors:

```python
inputs = processor(
    text=text,               # Formatted conversation text
    audio=audios,            # List of audio inputs
    images=images,           # List of image inputs  
    videos=videos,           # List of video inputs
    return_tensors="pt",     # Return PyTorch tensors
    padding=True,            # Pad sequences to same length
    use_audio_in_video=True  # Process audio in videos
)
```

Sources:
- README.md:705
- README.md:827

#### batch_decode()

Converts generated token IDs back to text:

```python
text = processor.batch_decode(
    text_ids,                        # Generated token IDs
    skip_special_tokens=True,        # Skip special tokens
    clean_up_tokenization_spaces=False  # Preserve formatting
)
```

Sources:
- README.md:711
- README.md:832

## Qwen2_5OmniForConditionalGeneration

The `Qwen2_5OmniForConditionalGeneration` class implements Qwen2.5-Omni's Thinker-Talker architecture, processing multimodal inputs and generating text and audio outputs.

### Initialization

```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",   # Model identifier
    torch_dtype="auto",        # Automatic precision selection
    device_map="auto",         # Automatic device mapping
    attn_implementation="flash_attention_2"  # Optional faster attention
)
```

Sources:
- README.md:671-679
- README.md:930

### Key Methods

#### generate()

Produces text and optionally audio outputs:

```python
# For text and audio output
text_ids, audio = model.generate(
    **inputs,                  # Processed input tensors
    use_audio_in_video=True,   # Use audio from videos
    return_audio=True,         # Return audio waveform
    speaker="Chelsie"          # Voice type selection
)

# For text-only output (faster)
text_ids = model.generate(
    **inputs,
    use_audio_in_video=True,
    return_audio=False
)
```

Sources:
- README.md:709
- README.md:831
- README.md:893
- README.md:907

#### disable_talker()

Disables audio generation capabilities to save approximately 2GB of GPU memory:

```python
model.disable_talker()  # After this, return_audio can only be False
```

Sources:
- README.md:876-882

## Thinker-Talker Architecture Implementation

The model implements a Thinker-Talker architecture where the Thinker processes multimodal inputs, and the Talker generates outputs:

```mermaid
flowchart TB
    subgraph "Input Data"
        Text["Text Input"]
        Images["Image Input"]
        Audio["Audio Input"]
        Video["Video Input"]
    end
    
    subgraph "Qwen2_5OmniProcessor"
        Tokenizer["Tokenization"]
        InputProcessor["Multimodal Input Processing"]
        OutputDecoder["Token Decoding"]
    end
    
    subgraph "Qwen2_5OmniForConditionalGeneration"
        subgraph "Thinker Component"
            TMRoPE["TMRoPE Position Encoding"]
            Perception["Multimodal Perception"]
            CrossModal["Cross-modal Understanding"]
        end
        
        subgraph "Talker Component"
            TextGen["Text Generation"]
            SpeechGen["Speech Synthesis"]
        end
        
        Generate["generate() method"]
        DisableTalker["disable_talker() method"]
    end
    
    subgraph "Output"
        TextOutput["Text Response"]
        AudioOutput["Audio Response (Optional)"]
    end
    
    Text --> Tokenizer
    Images --> InputProcessor
    Audio --> InputProcessor
    Video --> InputProcessor
    
    Tokenizer --> Perception
    InputProcessor --> Perception
    
    Perception --> TMRoPE
    TMRoPE --> CrossModal
    CrossModal --> TextGen
    CrossModal --> SpeechGen
    
    TextGen --> Generate
    SpeechGen --> Generate
    DisableTalker --> SpeechGen
    
    Generate --> TextOutput
    Generate --> AudioOutput
    
    OutputDecoder --> TextOutput
```

Sources:
- README.md:65-72
- README.md:77-78

## Data Processing Flow

This sequence diagram shows the detailed flow of data through the model and processor classes:

```mermaid
sequenceDiagram
    participant App as Application
    participant Proc as Qwen2_5OmniProcessor
    participant Utils as process_mm_info
    participant Model as Qwen2_5OmniForConditionalGeneration
    
    App->>Proc: apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
    Proc-->>App: formatted_text
    
    App->>Utils: process_mm_info(conversation, use_audio_in_video=True)
    Utils-->>App: audios, images, videos
    
    App->>Proc: __call__(text, audio, images, videos, return_tensors="pt", padding=True, use_audio_in_video=True)
    Proc-->>App: inputs
    
    Note over App,Model: Pass inputs to model.generate()
    
    App->>Model: generate(**inputs, use_audio_in_video=True, return_audio=True, speaker="Chelsie")
    
    alt return_audio = True
        Model-->>App: text_ids, audio
    else return_audio = False
        Model-->>App: text_ids
    end
    
    App->>Proc: batch_decode(text_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
    Proc-->>App: text
```

Sources:
- README.md:700-717
- README.md:885-894

## Voice Type Support

The model supports different voice types for audio output:

| Voice Type | Gender | Description |
|------------|--------|-------------|
| Chelsie    | Female | A honeyed, velvety voice that carries a gentle warmth and luminous clarity |
| Ethan      | Male   | A bright, upbeat voice with infectious energy and a warm, approachable vibe |

Sources:
- README.md:899-913

## System Prompt Requirement for Audio Output

For audio output to work properly, the system prompt must be:

```json
{
    "role": "system",
    "content": [
        {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."}
    ]
}
```

Sources:
- README.md:844-850

## Memory Requirements

The memory requirements depend on input size and precision:

| Precision | 15(s) Video | 30(s) Video | 60(s) Video |
|-----------|-------------|-------------|-------------|
| FP32      | 93.56 GB    | Not Recommended | Not Recommended |
| BF16      | 31.11 GB    | 41.85 GB    | 60.19 GB    |

Note: Actual memory usage is typically at least 1.2 times higher than these theoretical minimums.

Sources:
- README.md:723-728

## Batch Processing

The model supports batch inference with mixed input types when `return_audio=False`:

```python
# Prepare batch of conversations
conversations = [video_conversation, audio_conversation, text_conversation, mixed_conversation]

# Apply to entire batch
text = processor.apply_chat_template(conversations, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversations, use_audio_in_video=True)
inputs = processor(text=text, audio=audios, images=images, videos=videos, 
                  return_tensors="pt", padding=True, use_audio_in_video=True)

# Batch inference (text output only)
text_ids = model.generate(**inputs, use_audio_in_video=True, return_audio=False)
text = processor.batch_decode(text_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
```

Sources:
- README.md:745-833

## Key Implementation Details

### Consistent use_audio_in_video Setting

When processing videos with audio, the `use_audio_in_video` parameter must be consistent in three places:

1. In `process_mm_info()`:
   ```python
   audios, images, videos = process_mm_info(conversations, use_audio_in_video=True)
   ```

2. In processor call:
   ```python
   inputs = processor(text=text, audio=audios, images=images, videos=videos, 
                     return_tensors="pt", padding=True, use_audio_in_video=True)
   ```

3. In `generate()`:
   ```python
   text_ids, audio = model.generate(**inputs, use_audio_in_video=True)
   ```

Sources:
- README.md:856-869

### Flash-Attention 2 Support

For faster inference and reduced memory usage, Flash-Attention 2 can be enabled:

```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    device_map="auto",
    torch_dtype=torch.bfloat16,  # Only float16 or bfloat16 supported
    attn_implementation="flash_attention_2"
)
```

Note: Requires compatible hardware and `flash-attn` package installed.

Sources:
- README.md:918-934

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-omni-utils/README.md](qwen-omni-utils/README.md)
- [qwen-omni-utils/pyproject.toml](qwen-omni-utils/pyproject.toml)
- [qwen-omni-utils/src/qwen_omni_utils/v2_5/audio_process.py](qwen-omni-utils/src/qwen_omni_utils/v2_5/audio_process.py)

</details>



## Overview

The Qwen2.5-Omni utility functions provide a set of tools for processing multimodal information before feeding it to the Qwen2.5-Omni model. These functions handle various input types including text, images, audio, and video, converting them into formats that the model can process. 

This page focuses specifically on the utility functions in the `qwen_omni_utils` package. For information about the model and processor classes, see [Model and Processor Classes](#6.1).

Sources: [qwen-omni-utils/README.md:1-10]()

## Key Utility Functions

The `qwen_omni_utils` package provides several key utility functions for processing multimodal inputs:

1. `process_mm_info` - The main utility for processing all multimodal information (images, videos, audio)
2. `process_vision_info` - Specifically processes vision-related content (images and videos)
3. `process_audio_info` - Specifically processes audio content, including extracting audio from videos

These functions transform raw input data from various sources (files, URLs, base64 encoded data, numpy arrays) into properly formatted tensors that can be fed directly to the model.

```mermaid
flowchart TD
    subgraph "Utility Functions"
        process_mm_info["process_mm_info()"]
        process_vision_info["process_vision_info()"]
        process_audio_info["process_audio_info()"]
    end
    
    process_mm_info --> process_vision_info
    process_mm_info --> process_audio_info
    
    subgraph "Input Formats"
        local_files["Local Files"]
        urls["URLs"]
        base64["Base64 Encoded Data"]
        numpy_arrays["Numpy Arrays"]
        pil_images["PIL Images"]
    end
    
    subgraph "Output Data"
        images_out["images"]
        videos_out["videos"]
        audios_out["audios"]
        video_kwargs["video_kwargs"]
    end
    
    local_files & urls & base64 & numpy_arrays & pil_images --> process_mm_info
    
    process_vision_info --> images_out
    process_vision_info --> videos_out
    process_vision_info --> video_kwargs
    process_audio_info --> audios_out
```

Sources: [qwen-omni-utils/README.md:14-57](), [qwen-omni-utils/src/qwen_omni_utils/v2_5/audio_process.py:18-62]()

## Process Multimodal Information Function

### `process_mm_info`

This is the primary utility function for processing all types of multimodal information in conversations. It extracts and processes images, videos, and audio from conversation messages.

**Function Signature:**
```
process_mm_info(conversations, use_audio_in_video=False)
```

**Parameters:**
- `conversations`: List of conversation messages in the format expected by the model
- `use_audio_in_video`: Boolean flag to indicate whether to extract audio from videos

**Returns:**
- `audios`: Processed audio data (if present)
- `images`: Processed image data (if present)
- `videos`: Processed video data (if present)

**Usage Pattern:**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant ProcessMM as "process_mm_info()"
    participant ProcessAudio as "process_audio_info()"
    participant ProcessVision as "process_vision_info()"
    participant Processor as "Qwen2_5OmniProcessor"
    participant Model as "Qwen2_5OmniForConditionalGeneration"
    
    User->>Processor: apply_chat_template(messages)
    User->>ProcessMM: process_mm_info(messages, use_audio_in_video)
    ProcessMM->>ProcessVision: Extract images and videos
    ProcessMM->>ProcessAudio: Extract audio data
    ProcessAudio-->>ProcessMM: Return processed audio
    ProcessVision-->>ProcessMM: Return processed images and videos
    ProcessMM-->>User: audios, images, videos
    User->>Processor: processor(text, images, videos, audio)
    Processor-->>User: model inputs
    User->>Model: model.generate(**inputs)
```

Sources: [qwen-omni-utils/README.md:15-57]()

## Audio Processing Functions

The audio processing functionality is primarily handled by the `process_audio_info` function, which extracts and processes audio from various sources.

### `process_audio_info`

This function processes audio information from conversations, supporting multiple input formats.

**Function Signature:**
```
process_audio_info(conversations, use_audio_in_video)
```

**Parameters:**
- `conversations`: List of conversation messages containing audio information
- `use_audio_in_video`: Boolean flag to indicate whether to extract audio from videos

**Returns:**
- `audios`: List of processed audio data as numpy arrays (or None if no audio is present)

**Supported Input Formats:**
- Numpy arrays
- Base64 encoded audio data
- URLs (http/https)
- Local file paths (file:// prefix or direct path)
- Audio from video files (when `use_audio_in_video=True`)

```mermaid
flowchart LR
    subgraph "process_audio_info()"
        check["Parse conversations"]
        format_check["Determine format"]
        process["Process based on format"]
        video_check["Check if video has audio"]
        extract["Extract audio from video"]
    end
    
    conversations["Conversations"] --> check
    
    check --> format_check
    format_check --> |"numpy array"| process
    format_check --> |"base64 data"| process
    format_check --> |"URL"| process
    format_check --> |"local file"| process
    format_check --> |"video with use_audio_in_video=True"| video_check
    
    video_check --> |"Has audio"| extract
    video_check --> |"No audio"| error["Raise ValueError"]
    
    extract --> process
    process --> audios["Processed audios"]
```

**Implementation Details:**

1. Checks if input is a single conversation or a list of conversations
2. Iterates through each message in the conversations
3. Processes audio elements:
   - For numpy arrays: Validates it's mono audio (single dimension)
   - For base64 data: Decodes and loads with librosa
   - For URLs: Loads using FFmpeg through audioread
   - For local files: Loads using librosa
4. Optionally processes audio from video elements if `use_audio_in_video=True`:
   - Checks if video has audio using `_check_if_video_has_audio`
   - Extracts and processes the audio track

### `_check_if_video_has_audio`

An internal helper function to check if a video file contains an audio track.

**Function Signature:**
```
_check_if_video_has_audio(video_path)
```

**Parameters:**
- `video_path`: Path to the video file

**Returns:**
- Boolean: True if video has audio, False otherwise

Sources: [qwen-omni-utils/src/qwen_omni_utils/v2_5/audio_process.py:10-62]()

## Vision Processing Functions

### `process_vision_info`

This function processes vision-related information (images and videos) from conversation messages.

**Function Signature:**
```
process_vision_info(conversations, return_video_kwargs=False)
```

**Parameters:**
- `conversations`: List of conversation messages containing image/video information
- `return_video_kwargs`: Boolean flag to indicate whether to return additional video parameters

**Returns:**
- `images`: Processed image data
- `videos`: Processed video data
- `video_kwargs`: (optional) Additional video parameters if `return_video_kwargs=True`

**Supported Input Formats:**
- Local file paths
- URLs (http/https)
- Base64 encoded images/videos
- PIL Image objects
- Lists of frames for videos

This function supports customization options such as:
- Resized height and width for images
- FPS control for videos
- Frame count management for videos

Sources: [qwen-omni-utils/README.md:62-140]()

## Integration with Model Pipeline

The utility functions are designed to fit seamlessly into the model's processing pipeline, as shown in the diagram below:

```mermaid
graph TD
    subgraph "User Input"
        messages["Conversation Messages"]
    end
    
    subgraph "Preprocessing" 
        chat_template["processor.apply_chat_template()"]
        process_mm["process_mm_info()"]
        processor["processor()"]
    end
    
    subgraph "Model"
        model["model.generate()"]
    end
    
    subgraph "Outputs"
        text_output["Text Response"]
        audio_output["Audio Response (Optional)"]
    end
    
    messages --> chat_template
    messages --> process_mm
    
    chat_template --> |"text"| processor
    process_mm --> |"audios"| processor
    process_mm --> |"images"| processor
    process_mm --> |"videos"| processor
    
    processor --> |"model inputs"| model
    
    model --> text_output
    model --> |"if return_audio=True"| audio_output
```

Sources: [qwen-omni-utils/README.md:14-57]()

## Dependencies

The utility functions rely on several key libraries:

| Library | Purpose |
|---------|---------|
| av | Processing video files and checking for audio |
| librosa | Audio processing and loading |
| audioread | Reading audio from various formats |
| numpy | Array processing for audio data |
| pillow | Image processing |
| requests | Handling URL resources |

These dependencies are specified in the package's `pyproject.toml` file.

Sources: [qwen-omni-utils/pyproject.toml:8-14]()

## Usage Example

Below is a simple usage example that demonstrates how the utility functions integrate with the Qwen2.5-Omni model:

```python
from transformers import Qwen2_5OmniForConditionalGeneration, AutoProcessor
from qwen_omni_utils import process_mm_info

# Prepare multimodal conversation
messages = [
    {"role": "user", "content": [
        {"type": "image", "image": "file:///path/to/image.jpg"}, 
        {"type": "audio", "audio": "file:///path/to/audio.wav"},
        {"type": "text", "text": "What's in this image and audio?"}
    ]}
]

# Load model and processor
processor = AutoProcessor.from_pretrained("model_path")
model = Qwen2_5OmniForConditionalGeneration.from_pretrained("model_path", device_map="auto")

# Process the conversation
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
audios, images, videos = process_mm_info(messages, use_audio_in_video=False)

# Create model inputs
inputs = processor(text=text, images=images, videos=videos, audio=audios, return_tensors="pt")

# Generate response
generated_ids, generated_audio = model.generate(**inputs, return_audio=True)
```

Sources: [qwen-omni-utils/README.md:14-57]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides detailed technical documentation on advanced configuration options for the Qwen2.5-Omni model. It covers performance optimization techniques, memory management strategies, and fine-tuning model behavior beyond basic settings. For specific information about customizing voice and audio output features, please refer to [Voice and Audio Output Customization](#7.1).

## Memory Management and Optimization

Qwen2.5-Omni requires significant computational resources, particularly when processing multimodal inputs like videos. Understanding memory requirements and optimization techniques is essential for efficient deployment.

### GPU Memory Requirements

The following table outlines the minimum GPU memory requirements for different precision settings and video lengths:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16      | 31.11 GB  | 41.85 GB  | 60.19 GB  |

**Note**: These are theoretical minimums. In practice, actual memory usage is typically at least 1.2 times higher.

### Memory Optimization Techniques

```mermaid
flowchart TD
    A["Memory Optimization Techniques"]
    A --> B["Precision Control"]
    A --> C["Module Disabling"]
    A --> D["Attention Optimization"]
    A --> E["Input Chunking"]
    
    B --> B1["Use BF16 instead of FP32\n(~3x memory reduction)"]
    
    C --> C1["model.disable_talker()\n(Saves ~2GB)"]
    
    D --> D1["Flash-Attention 2\n(Reduces attention memory)"]
    
    E --> E1["Process longer videos\nin smaller chunks"]
```

Sources: README.md:720-728, README.md:873-894, README.md:914-935

## Configuration Parameters and Implementation

This diagram maps configuration parameters to their corresponding code implementations in Qwen2.5-Omni:

```mermaid
flowchart TD
    Config["Advanced Configuration Parameters"]
    Config --> P1["return_audio"]
    Config --> P2["use_audio_in_video"]
    Config --> P3["speaker"]
    Config --> P4["attn_implementation"]
    
    P1 --> C1["model.generate(return_audio=bool)"]
    P1 --> C2["model.disable_talker()"]
    
    P2 --> C3["process_mm_info(use_audio_in_video=bool)"]
    P2 --> C4["processor(use_audio_in_video=bool)"]
    P2 --> C5["model.generate(use_audio_in_video=bool)"]
    
    P3 --> C6["model.generate(speaker=\"Chelsie\"|\"Ethan\")"]
    
    P4 --> C7["model.from_pretrained(attn_implementation=\"flash_attention_2\")"]
```

Sources: README.md:855-870, README.md:873-894, README.md:896-912, README.md:914-935

## Thinker-Talker Architecture and Configuration Impact

The following diagram illustrates how different configuration options affect the components of Qwen2.5-Omni's Thinker-Talker architecture:

```mermaid
flowchart TD
    A["Qwen2.5-Omni Model Architecture"]
    A --> Thinker["Thinker Module\n(Multimodal Understanding)"]
    A --> Talker["Talker Module\n(Speech Generation)"]
    
    Thinker --> I1["process_mm_info()"]
    Thinker --> I2["TMRoPE Position Encoding"]
    Thinker --> I3["Multimodal Cross-Attention"]
    
    Talker --> O1["Text Generation"]
    Talker --> O2["Speech Synthesis"]
    
    C1["Configuration: disable_talker()"] -.-> Talker
    C2["Configuration: return_audio=False"] -.-> O2
    C3["Configuration: use_audio_in_video=True"] -.-> I1
    C4["Configuration: speaker=\"Chelsie\""] -.-> O2
    C5["Configuration: flash_attention_2"] -.-> I3
```

Sources: README.md:62-74, README.md:855-870, README.md:873-894, README.md:896-912

## Performance Optimizations

### Flash-Attention 2 Integration

Flash-Attention 2 provides significant speed improvements for both inference and generation while reducing memory usage:

1. Installation:
```bash
pip install -U flash-attn --no-build-isolation
```

2. Enable when loading the model:
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    device_map="auto",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

**Requirements**:
- Compatible hardware (NVIDIA GPUs with Compute Capability ≥ 7.5)
- Model must be loaded in `torch.float16` or `torch.bfloat16`

Sources: README.md:914-935

### Audio Output Control

For applications that only need text responses, you can disable the audio generation capability using either:

1. **Permanent disabling** (saves ~2GB GPU memory):
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype="auto",
    device_map="auto"
)
model.disable_talker()  # Permanently disable audio output
```

2. **Per-request disabling** (keeps capability available but skips for specific requests):
```python
text_ids = model.generate(**inputs, return_audio=False)
```

Sources: README.md:873-894

### Batch Processing

The model supports batch processing multiple inputs of mixed modalities (text, images, audio, and videos) to improve throughput:

```mermaid
sequenceDiagram
    participant App
    participant Processor
    participant Model
    
    App->>Processor: Multiple conversations
    Processor->>Processor: apply_chat_template()
    Processor->>Processor: process_mm_info()
    Processor->>Model: Batched inputs
    Model->>Model: generate(return_audio=False)
    Model->>App: Batched text outputs
```

**Key requirements**:
- Set `return_audio=False` (batch processing not supported with audio output)
- Use consistent `use_audio_in_video` settings across all processing steps

Sources: README.md:744-832

## Input/Output Configuration

### Audio in Video Settings

The `use_audio_in_video` parameter controls whether the model processes audio from video inputs, which can significantly affect comprehension when audio context is important:

```mermaid
flowchart LR
    A["use_audio_in_video=True"]
    A --> B["process_mm_info()"]
    A --> C["processor()"]
    A --> D["model.generate()"]
    
    B --> E["Extracts audio tracks\nfrom video inputs"]
    C --> F["Prepares audio tokens\nfrom video content"]
    D --> G["Uses video audio context\nduring generation"]
    
    H["Warning: Must be consistent\nacross all three steps"]
    H -.- B
    H -.- C
    H -.- D
```

**Important**: This parameter must be consistently set in all three locations to avoid unexpected behavior.

Sources: README.md:855-870

### Video URL Compatibility

Video URL support depends on the backend library version:

| Backend               | HTTP | HTTPS |
|-----------------------|------|-------|
| torchvision >= 0.19.0 | ✅   | ✅    |
| torchvision < 0.19.0  | ❌   | ❌    |
| decord                | ✅   | ❌    |

Override the default video backend using environment variables:
```bash
# Force torchvision backend
FORCE_QWENVL_VIDEO_READER=torchvision

# Force decord backend
FORCE_QWENVL_VIDEO_READER=decord
```

Sources: README.md:733-741

## Deployment Optimizations

### vLLM Deployment

vLLM provides optimized inference for Qwen2.5-Omni with support for both single and multi-GPU setups:

```mermaid
flowchart TD
    A["vLLM Deployment Options"]
    A --> B["Single GPU\n(Text Only)"]
    A --> C["Single GPU\n(Text + Audio)"]
    A --> D["Multi-GPU\n(Text Only)"]
    A --> E["Multi-GPU\n(Text + Audio)"]
    
    B --> B1["vllm serve model\n--dtype bfloat16"]
    
    C --> C1["end2end.py\n--do-wave --voice-type Chelsie"]
    
    D --> D1["vllm serve model\n--dtype bfloat16 -tp 4"]
    
    E --> E1["end2end.py\n--thinker-devices [0,1]\n--talker-devices [2]\n--code2wav-devices [3]"]
```

For multi-GPU deployments, you can customize:
- Device allocation for different model components
- Per-component memory utilization

**Text-Only Serving**:
```bash
# Single GPU
VLLM_USE_V1=0 vllm serve /path/to/Qwen2.5-Omni-7B/ --port 8000 --host 127.0.0.1 --dtype bfloat16

# Multi-GPU with 4 GPUs
VLLM_USE_V1=0 vllm serve /path/to/Qwen2.5-Omni-7B/ --port 8000 --host 127.0.0.1 --dtype bfloat16 -tp 4
```

**Text and Audio Output**:
```bash
# Single GPU
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --do-wave --voice-type Chelsie --output-dir output_wav

# Multi-GPU
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --do-wave --voice-type Chelsie --thinker-devices [0,1] --talker-devices [2] --code2wav-devices [3] --output-dir output_wav
```

Sources: README.md:1093-1152

### Docker Deployment

Docker provides a pre-built environment for Qwen2.5-Omni with all dependencies:

```bash
docker run --gpus all --ipc=host --network=host --rm --name qwen2.5-omni -it qwenllm/qwen-omni:2.5-cu121 bash
```

Launch web demo directly from Docker:
```bash
# Standard launch
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B

# With Flash-Attention 2
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B --flash-attn2
```

Sources: README.md:1154-1169

## Advanced Customization

### Model Behavior and Personality Control

Since Qwen2.5-Omni doesn't support direct prompt settings when using audio output, you can customize model behavior by including instructions within the conversation template:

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
            {"type": "text", "text": "Who are you?"},
        ],
    },
]
```

This technique allows you to influence the model's personality, tone, and domain expertise while maintaining audio output capabilities.

Sources: README.md:1016-1040

## System Requirements and Compatibility

For optimal performance, ensure your system meets these requirements:

1. **GPU hardware**:
   - NVIDIA GPUs with at least 32GB VRAM recommended
   - For Flash-Attention 2: NVIDIA GPUs with Compute Capability ≥ 7.5

2. **Software dependencies**:
   - Python 3.8+
   - PyTorch 2.0+
   - `transformers` from source
   - `qwen-omni-utils` package
   - `ffmpeg` for audio/video processing

3. **Additional optional dependencies**:
   - `flash-attn` (for Flash-Attention 2)
   - `decord` for faster video loading

Sources: README.md:639-656, README.md:914-935

---

# Page: Voice and Audio Output Customization

# Voice and Audio Output Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cookbooks/voice_chatting.ipynb](cookbooks/voice_chatting.ipynb)

</details>



This page explains how to customize the voice and audio output capabilities of the Qwen2.5-Omni model. The model features a Thinker-Talker architecture where the "Talker" component is responsible for generating both text and speech outputs. This documentation covers available voice types, configuration options, and necessary settings to properly enable audio output.

For information on other audio features such as audio input processing, see [Working with Audio](#4.1).

## Architecture Overview

Qwen2.5-Omni's audio output capabilities are implemented through its Thinker-Talker architecture, where the Talker component handles speech synthesis:

```mermaid
flowchart TD
    subgraph "Qwen2.5-Omni Architecture"
        Thinker["Thinker Component"] --> Talker["Talker Component"]
        
        subgraph "Talker Component"
            SpeechGen["Speech Synthesis"]
            TextGen["Text Generation"]
            SpeakerSelection["Speaker Selection"]
        end
        
        User["User Input"] --> Processor["Qwen2_5OmniProcessor"]
        Processor --> |"process inputs"| Thinker
        
        Thinker --> |"semantic understanding"| TextGen
        Thinker --> |"semantic understanding"| SpeechGen
        SpeakerSelection --> |"voice type"| SpeechGen
        
        TextGen --> TextOutput["Text Response"]
        SpeechGen --> AudioOutput["Audio Response"]
    end
```

Sources: README.md:11-74

## Prerequisites for Audio Output

For successful audio generation, these requirements must be met:

1. **Required System Prompt**: A specific system prompt must be used to enable audio output
2. **Talker Component**: The model's Talker component must be enabled (default state)
3. **Return Audio Flag**: The `return_audio` parameter must be set to `True` (default value)

### System Prompt Requirement

The most critical requirement is using the exact system prompt below:

```python
{
    "role": "system",
    "content": [
        {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."}
    ]
}
```

Without this specific prompt, audio generation may not work as expected.

Sources: README.md:842-852

## Available Voice Types

Qwen2.5-Omni supports two voice types with distinct characteristics:

| Voice Type | Gender | Description |
|------------|--------|-------------|
| Chelsie    | Female | A honeyed, velvety voice that carries a gentle warmth and luminous clarity |
| Ethan      | Male   | A bright, upbeat voice with infectious energy and a warm, approachable vibe |

The default voice is Chelsie if no speaker is specified.

Sources: README.md:897-905

## Customization Options

### Selecting Voice Type

To choose a specific voice, use the `speaker` parameter in the `generate()` method:

```python
# Generate with default Chelsie voice
text_ids, audio = model.generate(**inputs, speaker="Chelsie")

# Generate with Ethan voice
text_ids, audio = model.generate(**inputs, speaker="Ethan") 
```

Sources: README.md:907-912

### Enabling/Disabling Audio Output

You have two approaches to control audio output generation:

1. **Disable Talker component completely**:
   ```python
   model.disable_talker()
   ```
   This saves approximately 2GB of GPU memory but prevents any audio generation.

2. **Selectively skip audio generation for specific requests**:
   ```python
   # Generate text only for this specific request
   text_ids = model.generate(**inputs, return_audio=False)
   ```

Sources: README.md:872-891

## Voice Generation Flow

This sequence diagram illustrates the process flow for voice generation:

```mermaid
sequenceDiagram
    participant User
    participant Processor as "Qwen2_5OmniProcessor"
    participant Model as "Qwen2_5OmniForConditionalGeneration"
    participant Thinker as "Thinker Component"
    participant Talker as "Talker Component"
    
    User->>Processor: conversation with system prompt
    Processor->>Processor: apply_chat_template()
    Processor->>Processor: process_mm_info()
    Processor->>Model: processed inputs
    
    Model->>Thinker: forward inputs
    Thinker->>Talker: semantic representation
    
    alt speaker parameter specified
        User->>Model: generate(speaker="Ethan")
        Model->>Talker: use Ethan voice
    else no speaker parameter
        Model->>Talker: use default Chelsie voice
    end
    
    alt return_audio = true (default)
        Talker->>Model: text + audio output
        Model->>User: return text_ids and audio tensor
    else return_audio = false
        Talker->>Model: text output only
        Model->>User: return text_ids only
    end
```

Sources: README.md:705-714

## Complete Usage Example

Below is a complete example demonstrating voice customization:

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

# Required system prompt for audio generation
conversation = [
    {
        "role": "system",
        "content": [
            {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech."}
        ],
    },
    {
        "role": "user",
        "content": "Tell me about yourself."
    },
]

# Process input
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation)
inputs = processor(text=text, audio=audios, images=images, videos=videos, return_tensors="pt", padding=True)
inputs = inputs.to(model.device).to(model.dtype)

# Generate with different voices
text_ids_chelsie, audio_chelsie = model.generate(**inputs, speaker="Chelsie")
text_ids_ethan, audio_ethan = model.generate(**inputs, speaker="Ethan")

# Save audio files
sf.write(
    "output_chelsie.wav",
    audio_chelsie.reshape(-1).detach().cpu().numpy(),
    samplerate=24000
)
sf.write(
    "output_ethan.wav",
    audio_ethan.reshape(-1).detach().cpu().numpy(),
    samplerate=24000
)

# Text-only generation (saves processing time and memory)
text_ids_only = model.generate(**inputs, return_audio=False)
```

Sources: README.md:663-714

## API Voice Customization

When using Qwen2.5-Omni through the API service, you can also customize the voice:

```python
completion = client.chat.completions.create(
    model="qwen-omni-turbo",
    messages=messages,
    modalities=["text", "audio"],
    audio={
        "voice": "Cherry",  # Options: Cherry, Ethan, Serena, Chelsie
        "format": "wav"
    },
    stream=True,
    stream_options={"include_usage": True}
)
```

Note that the API offers additional voice options not available in the local model.

Sources: README.md:988-997

## vLLM Deployment and Audio Output

When using vLLM for deployment, audio output requires specific configuration:

```mermaid
flowchart TD
    subgraph "vLLM Deployment Options"
        SingleGPU["Single GPU Deployment"]
        MultiGPU["Multi-GPU Deployment"]
        
        SingleGPU --> ThinkerOnly["Thinker-only (text output)"]
        SingleGPU --> FullAudio["Full audio output"]
        
        MultiGPU --> ThinkerOnlyMulti["Thinker-only (text output)"]
        MultiGPU --> FullAudioMulti["Full audio output"]
    end
    
    ThinkerOnly --> |"--thinker-only"| TextOutputSingle["Text-only response"]
    FullAudio --> |"--do-wave --voice-type Chelsie"| AudioOutputSingle["Text + Audio response"]
    
    ThinkerOnlyMulti --> |"--thinker-only --thinker-devices [0,1,2,3]"| TextOutputMulti["Text-only response"]
    FullAudioMulti --> |"--do-wave --voice-type Chelsie<br>--thinker-devices [0,1]<br>--talker-devices [2]<br>--code2wav-devices [3]"| AudioOutputMulti["Text + Audio response"]
```

For full audio output with vLLM, you must specify:
1. The voice type using `--voice-type` parameter
2. Enable audio generation with `--do-wave` flag
3. For multi-GPU setups, properly allocate devices for thinker, talker, and code2wav components

Sources: README.md:1117-1129

## Troubleshooting

### Common Issues

If you're having problems with audio output:

1. **No Audio Output**
   - Verify the exact system prompt text is included
   - Check that `model.disable_talker()` wasn't called
   - Ensure `return_audio` isn't set to `False`
   - Confirm you have sufficient GPU memory

2. **Memory Management**
   - Use `return_audio=False` when audio isn't needed
   - Disable the talker entirely for text-only applications
   - For multi-GPU deployments with vLLM, properly allocate different components to specific devices

Sources: README.md:872-891

### Memory Requirements

Audio generation requires additional memory. Here are approximate requirements:

| Operation | Additional Memory |
|-----------|------------------|
| Enabling Talker component | ~2GB |
| Processing long inputs | Varies with input length |

Sources: README.md:872-882

## Customizing Model Personality with Audio Output

Since direct prompt engineering isn't supported when using the audio output functionality, you can customize the model's behavior by including specific instructions in the conversation history:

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
            {"type": "text", "text": "Tell me about this smartphone."},
        ],
    },
]
```

By structuring the conversation this way, you can influence the model's responses while maintaining audio output capabilities.

Sources: README.md:1017-1042