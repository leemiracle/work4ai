<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Omni · page 5 Use Cases & Examples · fetched 2026-11-18 -->

# Use Cases & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/audio_visual_dialogue.ipynb](cookbooks/audio_visual_dialogue.ipynb)
- [cookbooks/audio_visual_question.ipynb](cookbooks/audio_visual_question.ipynb)
- [cookbooks/omni_captioner.ipynb](cookbooks/omni_captioner.ipynb)

</details>



This document provides a comprehensive collection of practical examples demonstrating Qwen3-Omni's capabilities across different domains and modalities. It covers audio processing, visual processing, and multimodal applications through the cookbook examples included in the repository.

For information about system architecture and model variants, see [Core System Architecture](#3). For details about web interfaces and deployment, see [User Interfaces](#4) and [Deployment & Infrastructure](#6).

## Overview of Example Categories

Qwen3-Omni supports three main categories of use cases, each implemented through dedicated cookbook examples that demonstrate specific capabilities and integration patterns.

```mermaid
graph TD
    subgraph "Audio Processing Use Cases"
        A1["audio_caption.ipynb"]
        A2["audio_function_call.ipynb"] 
        A3["speech_recognition.ipynb"]
        A4["speech_translation.ipynb"]
        A5["sound_analysis.ipynb"]
        A6["music_analysis.ipynb"]
        A7["mixed_audio_analysis.ipynb"]
    end
    
    subgraph "Visual Processing Use Cases"
        V1["image_question.ipynb"]
        V2["image_math.ipynb"]
        V3["object_grounding.ipynb"]
        V4["ocr.ipynb"]
        V5["video_description.ipynb"]
        V6["video_navigation.ipynb"]
        V7["video_scene_transition.ipynb"]
    end
    
    subgraph "Multimodal Use Cases"
        M1["audio_visual_dialogue.ipynb"]
        M2["audio_visual_interaction.ipynb"]
        M3["audio_visual_question.ipynb"]
        M4["omni_captioner.ipynb"]
    end
    
    subgraph "Core Processing Pipeline"
        CP["Qwen3OmniMoeProcessor"]
        MM["process_mm_info"]
        RM["run_model"]
    end
    
    A1 --> CP
    A2 --> CP
    A3 --> CP
    A4 --> CP
    A5 --> CP
    A6 --> CP
    A7 --> CP
    
    V1 --> CP
    V2 --> CP
    V3 --> CP
    V4 --> CP
    V5 --> CP
    V6 --> CP
    V7 --> CP
    
    M1 --> CP
    M2 --> CP
    M3 --> CP
    M4 --> CP
    
    CP --> MM
    MM --> RM
```

**Use Case Implementation Pattern**

All cookbook examples follow a consistent implementation pattern using core Qwen3-Omni components:

```mermaid
graph LR
    subgraph "Input Processing"
        I1["Audio Files"]
        I2["Image Files"]
        I3["Video Files"]
        I4["Text Prompts"]
    end
    
    subgraph "Core Components"
        PROC["Qwen3OmniMoeProcessor.from_pretrained"]
        MMINFO["process_mm_info"]
        MODEL["Qwen3OmniMoeForConditionalGeneration / LLM"]
    end
    
    subgraph "Backend Selection"
        TF["USE_TRANSFORMERS = True"]
        VLLM["USE_TRANSFORMERS = False"]
    end
    
    subgraph "Output Generation"
        O1["Text Response"]
        O2["Audio Output"]
        O3["Structured Data"]
    end
    
    I1 --> PROC
    I2 --> PROC
    I3 --> PROC
    I4 --> PROC
    
    PROC --> MMINFO
    MMINFO --> MODEL
    
    TF --> MODEL
    VLLM --> MODEL
    
    MODEL --> O1
    MODEL --> O2
    MODEL --> O3
```

Sources: [cookbooks/audio_visual_dialogue.ipynb:35-57](), [cookbooks/audio_visual_question.ipynb:35-57]()

## Common Implementation Components

### Model Loading and Configuration

All cookbook examples use a standardized model loading pattern through the `_load_model_processor` function:

| Component | Transformers Backend | vLLM Backend |
|-----------|---------------------|--------------|
| Model Class | `Qwen3OmniMoeForConditionalGeneration` | `LLM` |
| Configuration | Flash Attention 2 support, device mapping | GPU memory utilization, tensor parallelism |
| Multimodal Limits | Handled by processor | `limit_mm_per_prompt` parameter |

### Processing Pipeline

The `run_model` function provides a unified interface for both backends:

```mermaid
graph TD
    subgraph "Input Preparation"
        CT["processor.apply_chat_template"]
        PMM["process_mm_info"]
    end
    
    subgraph "Backend Processing"
        TF_PROC["Transformers: processor(text, audio, images, videos)"]
        VLLM_PROC["vLLM: multi_modal_data dict"]
    end
    
    subgraph "Generation Parameters"
        GP1["thinker_max_new_tokens: 8192"]
        GP2["speaker selection"]
        GP3["return_audio flag"]
        GP4["use_audio_in_video flag"]
    end
    
    subgraph "Output Processing"
        DEC["processor.batch_decode"]
        AUD["Audio conversion to int16"]
    end
    
    CT --> TF_PROC
    PMM --> TF_PROC
    CT --> VLLM_PROC
    PMM --> VLLM_PROC
    
    TF_PROC --> GP1
    VLLM_PROC --> GP1
    GP1 --> GP2
    GP2 --> GP3
    GP3 --> GP4
    
    GP4 --> DEC
    DEC --> AUD
```

Sources: [cookbooks/audio_visual_dialogue.ipynb:59-88](), [cookbooks/audio_visual_question.ipynb:59-88]()

## Audio Processing Examples

Audio processing capabilities demonstrate Qwen3-Omni's ability to understand and analyze various types of audio content, from speech to music and environmental sounds.

### Speech Recognition and Processing

| Use Case | Notebook | Key Features |
|----------|----------|--------------|
| Audio Captioning | `audio_caption.ipynb` | Generate descriptive text from audio content |
| Speech Recognition | `speech_recognition.ipynb` | Convert speech to text with high accuracy |
| Speech Translation | `speech_translation.ipynb` | Translate spoken content across 19 languages |
| Function Calling | `audio_function_call.ipynb` | Execute commands based on voice instructions |

### Advanced Audio Analysis

| Use Case | Notebook | Key Features |
|----------|----------|--------------|
| Sound Analysis | `sound_analysis.ipynb` | Identify and classify environmental sounds |
| Music Analysis | `music_analysis.ipynb` | Analyze musical content, tempo, and structure |
| Mixed Audio | `mixed_audio_analysis.ipynb` | Separate and analyze multiple audio sources |

```mermaid
graph TD
    subgraph "Audio Input Types"
        AI1["Speech Audio"]
        AI2["Music Files"]
        AI3["Environmental Sounds"]
        AI4["Mixed Audio Sources"]
    end
    
    subgraph "Processing Capabilities"
        PC1["19 Language Support"]
        PC2["Speaker Recognition"]
        PC3["Audio Captioning"]
        PC4["Command Processing"]
    end
    
    subgraph "Output Formats"
        OF1["Text Transcription"]
        OF2["Structured Analysis"]
        OF3["Function Calls"]
        OF4["Multilingual Translation"]
    end
    
    AI1 --> PC1
    AI2 --> PC2
    AI3 --> PC3
    AI4 --> PC4
    
    PC1 --> OF1
    PC2 --> OF2
    PC3 --> OF3
    PC4 --> OF4
```

Sources: Repository structure analysis from provided diagrams

## Visual Processing Examples

Visual processing capabilities cover both static images and dynamic video content, enabling comprehensive visual understanding and analysis.

### Image Understanding Tasks

| Use Case | Notebook | Key Features |
|----------|----------|--------------|
| Image Q&A | `image_question.ipynb` | Answer questions about image content |
| Mathematical OCR | `image_math.ipynb` | Solve mathematical problems from images |
| Object Grounding | `object_grounding.ipynb` | Locate and identify objects in images |
| Text Recognition | `ocr.ipynb` | Extract text from images with high accuracy |

### Video Analysis Applications

| Use Case | Notebook | Key Features |
|----------|----------|--------------|
| Video Description | `video_description.ipynb` | Generate detailed descriptions of video content |
| Video Navigation | `video_navigation.ipynb` | Navigate and search through video content |
| Scene Transition | `video_scene_transition.ipynb` | Detect and analyze scene changes |

```mermaid
graph TD
    subgraph "Visual Input Processing"
        VIP1["Static Images"]
        VIP2["Video Streams"]
        VIP3["Document Images"]
        VIP4["Mathematical Notation"]
    end
    
    subgraph "Analysis Capabilities"
        AC1["Object Detection"]
        AC2["Text Extraction"]
        AC3["Scene Understanding"]
        AC4["Temporal Analysis"]
    end
    
    subgraph "Application Domains"
        AD1["Educational Content"]
        AD2["Document Processing"]
        AD3["Media Analysis"]
        AD4["Navigation Systems"]
    end
    
    VIP1 --> AC1
    VIP2 --> AC3
    VIP3 --> AC2
    VIP4 --> AC2
    
    AC1 --> AD3
    AC2 --> AD2
    AC3 --> AD1
    AC4 --> AD4
```

Sources: Repository structure analysis from provided diagrams

## Multimodal Applications

Multimodal applications combine audio, visual, and text processing to create sophisticated interactive experiences that leverage Qwen3-Omni's comprehensive understanding capabilities.

### Interactive Dialogue Systems

The `audio_visual_dialogue.ipynb` cookbook demonstrates real-time multimodal conversation capabilities:

```mermaid
graph LR
    subgraph "Input Modalities"
        IM1["Video with Audio"]
        IM2["Images"]
        IM3["Text Queries"]
        IM4["Voice Commands"]
    end
    
    subgraph "Processing Configuration"
        PC1["USE_AUDIO_IN_VIDEO = True"]
        PC2["RETURN_AUDIO = True"]
        PC3["speaker = 'Ethan'"]
        PC4["thinker_do_sample = False"]
    end
    
    subgraph "Output Generation"
        OG1["Text Response"]
        OG2["Synthesized Audio"]
        OG3["Context Understanding"]
    end
    
    IM1 --> PC1
    IM2 --> PC1
    IM3 --> PC2
    IM4 --> PC3
    
    PC1 --> OG1
    PC2 --> OG2
    PC3 --> OG3
    PC4 --> OG3
```

### Question Answering with Media Context

The `audio_visual_question.ipynb` example shows how to perform contextual Q&A with multimedia content:

**Example Usage Pattern:**
```python
messages = [
    {
        "role": "user", 
        "content": [
            {"type": "video", "video": video_path},
            {"type": "text", "text": "What was the first sentence the boy said when he met the girl?"}
        ]
    }
]
```

| Configuration | Transformers Backend | vLLM Backend |
|---------------|---------------------|--------------|
| Model Loading | Flash Attention 2, device mapping | GPU utilization 0.95, tensor parallel |
| Input Processing | `processor(text, audio, images, videos)` | `multi_modal_data` dictionary |
| Generation | `model.generate(**inputs)` | `model.generate(inputs, sampling_params)` |

### Comprehensive Captioning

The `omni_captioner.ipynb` demonstrates unified captioning across all supported modalities:

```mermaid
graph TD
    subgraph "Captioner Model Variant"
        CMV["Qwen3-Omni-30B-A3B-Captioner"]
    end
    
    subgraph "Specialized Processing"
        SP1["Audio Content Analysis"]
        SP2["Visual Scene Description"]
        SP3["Temporal Understanding"]
        SP4["Context Integration"]
    end
    
    subgraph "Output Formats"
        OF1["Detailed Descriptions"]
        OF2["Structured Metadata"]
        OF3["Accessibility Text"]
        OF4["Content Summaries"]
    end
    
    CMV --> SP1
    CMV --> SP2
    CMV --> SP3
    CMV --> SP4
    
    SP1 --> OF1
    SP2 --> OF2
    SP3 --> OF3
    SP4 --> OF4
```

Sources: [cookbooks/audio_visual_dialogue.ipynb:193-212](), [cookbooks/audio_visual_question.ipynb:192-277]()

## Implementation Guidelines

### Backend Selection Criteria

| Requirement | Recommended Backend | Configuration |
|-------------|-------------------|---------------|
| Research & Development | Transformers | `USE_TRANSFORMERS = True`, Flash Attention 2 |
| Production Deployment | vLLM | High throughput, tensor parallelism |
| Audio Output Generation | Transformers | `return_audio = True`, speaker selection |
| Memory Constraints | vLLM | `gpu_memory_utilization = 0.95` |

### Multimodal Processing Configuration

Key parameters for multimodal processing:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `use_audio_in_video` | Extract audio from video files | `True` |
| `limit_mm_per_prompt` | Restrict multimodal inputs per request | `{'image': 1, 'video': 3, 'audio': 3}` |
| `max_model_len` | Maximum sequence length | `32768` |
| `thinker_max_new_tokens` | Maximum reasoning tokens | `8192` |

### Error Handling and Optimization

Common configuration patterns for reliable operation:

```python
# Environment setup for optimal performance
os.environ['VLLM_USE_V1'] = '0'
os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'
os.environ["VLLM_LOGGING_LEVEL"] = "ERROR"

# Warning suppression for clean output
warnings.filterwarnings('ignore', category=DeprecationWarning)
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=UserWarning)
```

Sources: [cookbooks/audio_visual_dialogue.ipynb:18-30](), [cookbooks/audio_visual_question.ipynb:18-30]()

---

