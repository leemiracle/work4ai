<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/SALMONN · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_inference.py](cli_inference.py)
- [index.html](index.html)
- [models/salmonn.py](models/salmonn.py)
- [web_demo.py](web_demo.py)

</details>



## Purpose and Scope

The SALMONN (Speech Audio Language Music Open Neural Network) repository implements a multimodal AI system designed to understand and generate text responses based on audio, speech, and video inputs. SALMONN serves as a foundation model for audio-language understanding, capable of performing diverse tasks such as speech recognition, audio description, audio question answering, and music understanding.

This overview introduces the key components and architecture of the SALMONN system. For detailed information about specific components, refer to their dedicated pages in this wiki.

Sources: [models/salmonn.py:33-506]()

## Core Architecture

SALMONN integrates several specialized neural networks to process multimodal inputs and generate coherent text responses:

```mermaid
graph TD
    subgraph "Input_Processing"
        A["Audio/Speech Input"] --> C["WhisperEncoder"]
        A --> D["BEATs Encoder"]
        B["Video Input"] --> E["ImageBind/BLIP"]
    end
    
    subgraph "Feature_Alignment"
        C --> F["QFormer"]
        D --> F
        E --> F
    end
    
    subgraph "Text_Generation"
        F --> G["LLaMA Projection"]
        H["Text Prompt"] --> I["LLaMA/Vicuna LLM"]
        G --> I
        I --> J["Generated Text Response"]
    end

    classDef primary stroke-width:2px;
    class F,I primary;
```

The system processes inputs through three main stages:
1. **Input Processing**: Audio and speech are encoded using Whisper and BEATs, while video is processed with ImageBind/BLIP
2. **Feature Alignment**: The QFormer aligns features from different modalities
3. **Text Generation**: Aligned features are projected to the LLaMA input space and combined with text prompts to generate responses

Sources: [models/salmonn.py:33-264]()

## Key Components

### SALMONN Model

The core `SALMONN` class integrates multiple specialized neural networks:

- **Speech/Audio Encoders**: Uses Whisper for speech encoding and optionally BEATs for additional audio feature extraction
- **Feature Alignment**: Employs a QFormer to align audio features with the text modality
- **Text Generation**: Leverages the LLaMA/Vicuna language model with projection layers

```mermaid
classDiagram
    class SALMONN {
        +speech_encoder: WhisperModel
        +beats: BEATs
        +speech_Qformer: BertLMHeadModel
        +speech_llama_proj: Linear
        +llama_model: LlamaForCausalLM
        +llama_tokenizer: LlamaTokenizer
        +encode_speech()
        +generate()
        +forward()
    }
    
    class WhisperModel {
        +encoder
    }
    
    class BEATs {
        +extract_features()
    }
    
    class BertLMHeadModel {
        +bert
    }
    
    class LlamaForCausalLM {
        +model
        +generate()
    }
    
    SALMONN --> WhisperModel: uses
    SALMONN --> BEATs: uses
    SALMONN --> BertLMHeadModel: uses
    SALMONN --> LlamaForCausalLM: uses
```

The model supports various configuration options, including:
- Window-level QFormer processing for temporal audio analysis
- LoRA fine-tuning for efficient adaptation
- Multi-prompt processing for different tasks

Sources: [models/salmonn.py:33-506]()

### Video SALMONN Extension

The Video SALMONN extends the base model to handle video inputs, adding visual understanding capabilities through integration with vision models like ImageBind or BLIP. For more details, see [Video SALMONN Extension](#2.1).

### Modality Processing Pipeline

The following diagram illustrates how audio/speech/video inputs flow through the system:

```mermaid
flowchart LR
    subgraph "Input_Preparation"
        A["Audio File"] --> B["WhisperFeatureExtractor"]
        C["Raw Waveform"] --> D["BEATs Feature Extractor"]
        E["Video Frames"] --> F["Vision Encoder"]
    end
    
    subgraph "Feature_Processing"
        B --> G["Speech Embeddings"]
        D --> H["Audio Embeddings"]
        F --> I["Visual Embeddings"]
        G --> J["LayerNorm"]
        H --> K["LayerNorm"]
        I --> L["LayerNorm"]
    end
    
    subgraph "Feature_Alignment"
        J --> M["QFormer"]
        K --> M
        L --> M
        M --> N["LLaMA Projection"]
    end
    
    subgraph "Text_Generation"
        O["Prompt Template"] --> P["Prompt Wrapping"]
        N --> P
        P --> Q["LLaMA Model"]
        Q --> R["Generated Response"]
    end
```

This pipeline highlights how:
1. Input features are extracted from audio/video inputs
2. Features are normalized and processed
3. The QFormer aligns these features
4. Prompts guide the LLaMA model's text generation

Sources: [models/salmonn.py:264-440](), [cli_inference.py:50-59]()

## User Interfaces

SALMONN provides two primary interfaces:

### Web Demo

The web-based demo uses Gradio to create an interactive interface where users can:
- Upload audio files
- Input text prompts
- Receive generated responses
- Adjust generation parameters (beam size, temperature, top-p)

For more details, see [Web Demo](#5.1).

Sources: [web_demo.py:15-168](), [index.html:1-17]()

### CLI Interface

The command-line interface allows for programmatic interaction with the model, suitable for batch processing or integration with other systems. For more details, see [CLI Inference](#5.2).

Sources: [cli_inference.py:15-61]()

## Configuration System

SALMONN uses a structured configuration system to define model parameters, including:

| Configuration Category | Description | Examples |
|------------------------|-------------|----------|
| Model Paths | Paths to pretrained model weights | LLaMA, Whisper, BEATs paths |
| Model Parameters | Model-specific configuration | QFormer settings, window size |
| Training Parameters | Parameters for fine-tuning | LoRA config (rank, alpha, dropout) |
| Generation Parameters | Text generation settings | Max tokens, beam size, temperature |

For more details, see [Configuration System](#3).

Sources: [models/salmonn.py:442-506](), [cli_inference.py:36-37](), [web_demo.py:38-39]()

## Prompting System

The prompting system manages templates that guide the model's responses for various tasks. It supports:
- Task-specific prompt templates
- Prompt insertion with `<SpeechHere>` tags
- Multi-prompt processing for batch inputs

For more details, see [Prompting System](#4).

Sources: [models/salmonn.py:206-218](), [models/salmonn.py:275-315]()

## Evaluation Frameworks

SALMONN includes evaluation frameworks for assessing model performance:

1. **Quality Assessment**: Evaluates speech and audio processing capabilities using metrics like MOS (Mean Opinion Score). For more details, see [Quality Assessment](#6).

2. **SAVEBench**: A benchmark suite for audio-visual understanding tasks. For more details, see [SAVEBench](#7).

## System Requirements and Deployment

SALMONN requires:
- CUDA-capable GPU (recommended)
- PyTorch with CUDA support
- Transformer libraries
- Access to pretrained model weights

The system supports both high-resource configurations and low-resource options (with 8-bit quantization) for deployment on systems with limited GPU memory.

Sources: [models/salmonn.py:92-133](), [web_demo.py:26-29]()

---

