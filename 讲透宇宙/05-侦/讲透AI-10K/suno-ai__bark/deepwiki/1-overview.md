<!-- source: DeepWiki mcp.deepwiki.com · repo suno-ai/bark · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model-card.md](model-card.md)

</details>



This document provides an introduction to Bark, a transformer-based text-to-audio model created by Suno. It covers the system's purpose, capabilities, and high-level architecture. For detailed information on specific components, refer to the other sections in this wiki.

## What is Bark?

Bark is a generative text-to-audio system capable of producing highly realistic, multilingual speech as well as other audio content including music, sound effects, and non-verbal communications (laughing, sighing, etc.). Unlike traditional text-to-speech (TTS) systems, Bark is a fully generative model trained to produce a variety of audio outputs directly from text input.

Key characteristics of Bark include:

- Multilingual support for 13 languages
- Ability to generate diverse audio types beyond just speech
- Support for voice customization via history prompts
- No dependency on intermediate phoneme representations
- Support for special tokens to control output style

Sources: [README.md:18-21](), [README.md:245-247](), [README.md:260-277]()

## System Architecture

Bark uses a cascading generation approach with four distinct stages, each powered by specialized transformer models:

```mermaid
flowchart LR
    subgraph "Bark Generation Pipeline"
        TextInput["Text Input"] --> TextModel["Text Model\n(80M params)"]
        TextModel --> SemanticTokens["Semantic Tokens\n(10,000 vocab)"]
        SemanticTokens --> CoarseModel["Coarse Model\n(80M params)"]
        CoarseModel --> CoarseTokens["Coarse Tokens\n(2x 1,024 vocab)"]
        CoarseTokens --> FineModel["Fine Model\n(80M params)"]
        FineModel --> FineTokens["Fine Tokens\n(8x 1,024 vocab)"]
        FineTokens --> EnCodec["EnCodec Decoder"]
        EnCodec --> Audio["Audio Output\n(24kHz)"]
        
        HistoryPrompt["History Prompt\n(Voice Preset)"] -.-> TextModel
        HistoryPrompt -.-> CoarseModel
        HistoryPrompt -.-> FineModel
    end
```

Sources: [model-card.md:9-21](), [model-card.md:23-27]()

### Component Description

| Component | Purpose | Architecture | Input | Output |
|-----------|---------|--------------|-------|--------|
| Text Model | Converts text to semantic tokens | 80M param transformer with causal attention | Text tokenized with BERT | Semantic tokens (vocab size 10,000) |
| Coarse Model | Generates initial audio structure | 80M param transformer with causal attention | Semantic tokens | First 2 EnCodec codebooks (2 × 1,024 vocab) |
| Fine Model | Adds audio details | 80M param transformer with non-causal attention | Coarse tokens | Complete 8 EnCodec codebooks (8 × 1,024 vocab) |
| EnCodec Decoder | Converts tokens to waveform | Facebook's EnCodec audio codec | 8 codebook tokens | Audio waveform (24kHz) |

Sources: [model-card.md:10-27]()

## User Interfaces

Bark provides multiple interfaces for generating audio:

```mermaid
graph TD
    User([User]) --> API["Python API"]
    User --> CLI["Command Line Interface"]
    User --> HF["Hugging Face Integration"]
    
    API --> CoreEngine["Bark Core Engine"]
    CLI --> CoreEngine
    HF --> CoreEngine
    
    subgraph "Python API"
        generate_audio["generate_audio()"]
        preload_models["preload_models()"]
        text_to_semantic["text_to_semantic()"]
        semantic_to_waveform["semantic_to_waveform()"]
    end
    
    subgraph "Command Line"
        cmd["python -m bark --text ... --output_filename ..."]
    end
    
    subgraph "Hugging Face"
        hf_processor["AutoProcessor.from_pretrained()"]
        hf_model["BarkModel.from_pretrained()"]
        hf_generate["model.generate()"]
    end
```

Sources: [README.md:52-182](), [README.md:163-166](), [README.md:183-225]()

### Python API

The primary way to interact with Bark is through its Python API:

```python
from bark import SAMPLE_RATE, generate_audio, preload_models
from scipy.io.wavfile import write as write_wav

# download and load all models
preload_models()

# generate audio from text
text_prompt = "Hello, my name is Suno."
audio_array = generate_audio(text_prompt)

# save audio to disk
write_wav("bark_generation.wav", SAMPLE_RATE, audio_array)
```

For longer audio generation beyond the default ~13-second context window, Bark provides methods to split and process text in chunks. For details on long-form generation, see [Advanced Usage](#7).

Sources: [README.md:57-76](), [README.md:147-149]()

## Hardware Requirements and Deployment Options

Bark can run on both CPU and GPU, with performance varying by hardware:

```mermaid
flowchart TD
    Hardware["Hardware Options"] --> GPU["GPU Deployment"]
    Hardware --> CPU["CPU Deployment"]
    
    GPU --> FullModel["Full Model\n(~12GB VRAM)"]
    GPU --> SmallModel["Small Model\n(~8GB VRAM)\nSUNO_USE_SMALL_MODELS=True"]
    
    FullModel --> EnterpriseGPU["Enterprise GPU\n(Real-time generation)"]
    FullModel --> StandardGPU["Standard GPU\n(Slower generation)"]
    
    SmallModel --> StandardGPU
    SmallModel --> LimitedGPU["Limited VRAM GPU\n(Down to ~2GB)"]
    
    CPU --> CPUOffload["CPU Offloading\nSUNO_OFFLOAD_CPU=True"]
    
    CPUOffload --> LimitedGPU
    CPUOffload --> CPUOnly["CPU Only\n(Slowest generation)"]
```

Sources: [README.md:232-242](), [README.md:317-324]()

### Resource Requirements

- **Full model**: ~12GB VRAM
- **Small model**: ~8GB VRAM (with `SUNO_USE_SMALL_MODELS=True`)
- **Minimal setup**: ~2GB VRAM (with both small models and CPU offloading)

For environments with limited resources, Bark provides configuration options:

```python
import os
os.environ["SUNO_OFFLOAD_CPU"] = "True"  # Offload parts of the model to CPU
os.environ["SUNO_USE_SMALL_MODELS"] = "True"  # Use smaller model variants
```

Sources: [README.md:238-240](), [README.md:319-324]()

## Data Flow

This diagram illustrates the complete data flow through the Bark system:

```mermaid
graph TD
    Input["Text Input"] --> TextProcessor["Text Processor\n(BERT Tokenizer)"]
    TextProcessor --> TextModel["Text Model"]
    TextModel --> SemanticTokens["Semantic Tokens"]
    SemanticTokens --> CoarseModel["Coarse Model"]
    CoarseModel --> CoarseTokens["Coarse Tokens"]
    CoarseTokens --> FineModel["Fine Model"]
    FineModel --> FineTokens["Fine Tokens"]
    FineTokens --> EnCodec["EnCodec Decoder"]
    EnCodec --> Audio["Audio Output"]
    
    HistoryPrompt["History Prompt\n(Optional)"] --> PromptProcessor["_load_history_prompt()"]
    PromptProcessor --> SemanticHistory["Semantic History"]
    PromptProcessor --> CoarseHistory["Coarse History"]
    PromptProcessor --> FineHistory["Fine History"]
    
    SemanticHistory --> TextModel
    CoarseHistory --> CoarseModel
    FineHistory --> FineModel
    
    ModelLoader["preload_models()"] --> TextModel
    ModelLoader --> CoarseModel
    ModelLoader --> FineModel
    ModelLoader --> EnCodec
```

Sources: [README.md:58-63](), [model-card.md:9-21]()

## Capabilities and Limitations

### Key Capabilities

- **Multilingual Support**: Bark supports 13 languages out-of-the-box
- **Voice Customization**: Over 100 voice presets across supported languages
- **Non-Speech Audio**: Can generate music, sound effects, and non-verbal expressions
- **Special Tokens**: Support for controlling output style (laughter, singing, emphasis)

### Limitations

- **Generation Length**: Default context window limits outputs to ~13-14 seconds
- **Creative Liberties**: As a GPT-style model, Bark may deviate from exact input text
- **Resource Requirements**: Full model requires significant memory

Sources: [README.md:81-258](), [README.md:308-311](), [README.md:315-317]()

For detailed information on specific aspects of Bark, please refer to other sections of this wiki:
- For model architecture details, see [Model Architecture](#2.1)
- For detailed generation pipeline information, see [Generation Pipeline](#2.2)
- For user interface specifics, see [User Interfaces](#3)
- For voice customization, see [Voice Customization](#4)
- For deployment options, see [Deployment Options](#5)
- For advanced usage, see [Advanced Usage](#7)

---

