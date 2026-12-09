<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to FlashLabs Chroma 1.0, explaining what it is, its architectural design, and its core capabilities. This overview focuses on the system's purpose as a real-time end-to-end spoken dialogue model with personalized voice cloning capabilities.

For detailed installation instructions, see [Installation](#2.1). For in-depth architectural details, see [Architecture](#3). For usage examples, see [Quick Start](#2.2).

**Sources:** [README.md:1-233]()

---

## What is FlashLabs Chroma 1.0?

FlashLabs Chroma 1.0 is a multimodal causal language model designed for real-time spoken dialogue with voice cloning. It processes conversational audio and text inputs, generating coherent speech responses that can mimic reference voices. The system operates as an end-to-end solution, directly converting spoken input to spoken output without intermediate text transcription steps.

**Model Specifications:**

| Property | Value |
|----------|-------|
| Model Type | Multimodal Causal Language Model |
| Developer | FlashLabs |
| Primary Language | English |
| License | Apache-2.0 |
| Audio Sampling Rate | 24kHz |
| Codebook Count | 32 audio codebooks |
| Repository | https://github.com/FlashLabs-AI-Corp/FlashLabs-Chroma |
| Hugging Face Model | FlashLabs/Chroma-4B |

**Sources:** [README.md:21-33]()

---

## System Architecture

FlashLabs Chroma 1.0 implements a four-component architecture orchestrated by the `ChromaForConditionalGeneration` class. Each component serves a specialized role in the speech understanding and generation pipeline.

### Architecture Overview Diagram

```mermaid
graph TB
    subgraph "User Interface"
        User["User Application"]
        AutoModelForCausalLM["transformers.AutoModelForCausalLM"]
        AutoProcessor["transformers.AutoProcessor"]
    end
    
    subgraph "Main Orchestrator"
        ChromaForConditionalGeneration["ChromaForConditionalGeneration<br/>[modeling_chroma.py]"]
        ChromaProcessor["ChromaProcessor<br/>[processing_chroma.py]"]
    end
    
    subgraph "Core Components"
        Thinker["Qwen2_5OmniThinker<br/>Qwen2.5-Omni-3B<br/>Context Processing"]
        Backbone["ChromaBackboneForCausalLM<br/>[modeling_chroma.py]<br/>16 layers, 2048 hidden<br/>Codebook 0 Generation"]
        Decoder["ChromaDecoderForCausalLM<br/>[modeling_chroma.py]<br/>4 layers, 1024 hidden<br/>Codebooks 1-31 Generation"]
        Codec["MimiModel<br/>24kHz Audio Codec<br/>Encoding/Decoding"]
    end
    
    subgraph "Configuration"
        ChromaConfig["ChromaConfig<br/>[configuration_chroma.py]"]
        BackboneConfig["ChromaBackboneConfig<br/>[configuration_chroma.py]"]
        DecoderConfig["ChromaDecoderConfig<br/>[configuration_chroma.py]"]
    end
    
    User --> AutoModelForCausalLM
    User --> AutoProcessor
    AutoModelForCausalLM --> ChromaForConditionalGeneration
    AutoProcessor --> ChromaProcessor
    
    ChromaProcessor -->|"formatted inputs"| ChromaForConditionalGeneration
    
    ChromaForConditionalGeneration --> Thinker
    ChromaForConditionalGeneration --> Backbone
    ChromaForConditionalGeneration --> Decoder
    ChromaForConditionalGeneration --> Codec
    
    ChromaConfig --> ChromaForConditionalGeneration
    BackboneConfig --> Backbone
    DecoderConfig --> Decoder
```

**Sources:** [README.md:29-33](), High-level system diagrams

---

## Core Components

The system is built on four specialized components that work together to process and generate multimodal content:

### Component Architecture

| Component | Base Model | Architecture | Primary Function |
|-----------|-----------|--------------|------------------|
| **Thinker** | Qwen2.5-Omni-3B | External pre-trained model | Processes conversational context and text, generates reasoning tokens to guide audio generation |
| **Backbone** | Llama3 | 16 layers, 2048 hidden size | Generates the first audio codebook (codebook 0) and creates multimodal representations from thinker output |
| **Decoder** | Llama3 | 4 layers, 1024 hidden size | Expands codebook 0 into codebooks 1-31 for high-fidelity audio |
| **Codec** | Mimi | 32 quantizers, 24kHz | Encodes input audio into codebooks and decodes generated codebooks into audio waveforms |

The asymmetric design (larger Backbone, smaller Decoder) reflects the computational distribution: the Backbone performs heavy multimodal processing, while the Decoder focuses on rapid codebook expansion.

**Sources:** [README.md:29-33](), High-level system diagrams

---

## Implementation Structure

The following diagram maps system components to their code implementations:

```mermaid
graph LR
    subgraph "chroma Directory"
        modeling["modeling_chroma.py"]
        processing["processing_chroma.py"]
        configuration["configuration_chroma.py"]
        generation["generation_chroma.py"]
    end
    
    subgraph "Key Classes"
        ChromaForConditionalGeneration["ChromaForConditionalGeneration"]
        ChromaBackboneForCausalLM["ChromaBackboneForCausalLM"]
        ChromaDecoderForCausalLM["ChromaDecoderForCausalLM"]
        ChromaProcessor["ChromaProcessor"]
        ChromaConfig["ChromaConfig"]
        ChromaGenerationMixin["ChromaGenerationMixin"]
    end
    
    modeling --> ChromaForConditionalGeneration
    modeling --> ChromaBackboneForCausalLM
    modeling --> ChromaDecoderForCausalLM
    processing --> ChromaProcessor
    configuration --> ChromaConfig
    generation --> ChromaGenerationMixin
    
    ChromaForConditionalGeneration -->|"composes"| ChromaBackboneForCausalLM
    ChromaForConditionalGeneration -->|"composes"| ChromaDecoderForCausalLM
    ChromaForConditionalGeneration -->|"uses"| ChromaGenerationMixin
```

**Sources:** Repository structure analysis

---

## Key Capabilities

### Speech Understanding

Chroma 1.0 directly processes raw audio input without requiring separate speech-to-text transcription. The system handles:
- Conversational audio embedded in message history
- Prompt audio for voice cloning
- Reference audio for style transfer

The `ChromaProcessor` class handles audio loading, resampling to 24kHz, and feature extraction for the Thinker component.

**Sources:** [README.md:43]()

---

### Multimodal Generation

The model generates both text and audio simultaneously through a 1:2 interleaving pattern:
1. **Thinker turn**: Generates reasoning tokens about the response
2. **Audio turn**: Uses the reasoning to generate corresponding audio frames

This interleaving enables the model to maintain coherence between semantic content and acoustic realization.

**Sources:** [README.md:44](), High-level data flow diagram

---

### Voice Cloning

Chroma 1.0 supports personalized voice cloning through reference audio and text prompts. Users provide:
- **Prompt audio**: WAV file(s) containing reference voice samples
- **Prompt text**: Transcription(s) of the reference audio

The system uses these prompts to condition the audio generation, reproducing the prosody, timbre, and speaking style of the reference voice.

**Example usage pattern:**
```python
# Reference voice specification
prompt_text = ["Hello, this is a reference voice sample."]
prompt_audio = ["reference_audio.wav"]

# Process with voice cloning
inputs = processor(
    conversation,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)
```

**Sources:** [README.md:45](), [README.md:122-139]()

---

## Generation Pipeline

The following diagram illustrates the data flow during inference:

```mermaid
sequenceDiagram
    participant User
    participant ChromaProcessor
    participant ChromaForConditionalGeneration
    participant Thinker as "Qwen2_5OmniThinker"
    participant Backbone as "ChromaBackboneForCausalLM"
    participant Decoder as "ChromaDecoderForCausalLM"
    participant Codec as "MimiModel"
    
    User->>ChromaProcessor: "conversation + prompt_audio + prompt_text"
    ChromaProcessor->>ChromaProcessor: "apply_chat_template()"
    ChromaProcessor->>ChromaProcessor: "load_audio() & resample"
    ChromaProcessor->>ChromaForConditionalGeneration: "BatchFeature with inputs"
    
    ChromaForConditionalGeneration->>Codec: "encode(input_values)"
    Codec-->>ChromaForConditionalGeneration: "audio_codes [32, T]"
    
    loop "Generation Loop (1:2 interleaving)"
        alt "Thinker Turn"
            ChromaForConditionalGeneration->>Thinker: "forward(thinker_input_ids)"
            Thinker-->>ChromaForConditionalGeneration: "hidden_states"
        else "Audio Turn"
            Note over ChromaForConditionalGeneration: "Use previous audio frame"
        end
        
        ChromaForConditionalGeneration->>Backbone: "forward() with embeddings"
        Backbone-->>ChromaForConditionalGeneration: "codebook0_logits + hidden_states"
        
        ChromaForConditionalGeneration->>Decoder: "generate() with codebook0"
        Decoder-->>ChromaForConditionalGeneration: "codebooks 1-31"
    end
    
    ChromaForConditionalGeneration->>Codec: "decode(all_codebooks)"
    Codec-->>ChromaForConditionalGeneration: "audio_values [1, T_samples]"
    ChromaForConditionalGeneration-->>User: "Generated audio waveform"
```

The generation process alternates between reasoning (Thinker) and audio synthesis (Backbone + Decoder), enabling the model to plan responses before generating corresponding audio.

**Sources:** High-level data flow diagram, [README.md:92-162]()

---

## Audio Codebook Architecture

Chroma 1.0 uses a hierarchical codebook structure for audio representation:

| Codebook Level | Generator | Hidden Size | Description |
|----------------|-----------|-------------|-------------|
| Codebook 0 | Backbone | 2048 | Coarse audio structure, semantic content |
| Codebooks 1-31 | Decoder | 1024 | Fine-grained acoustic details, prosody |

This two-stage approach enables:
- **Backbone**: Focuses computational resources on semantic coherence and alignment with thinker reasoning
- **Decoder**: Rapidly generates fine-grained acoustic details given the coarse structure

The Mimi Codec converts between audio waveforms (24kHz PCM) and the 32-codebook representation.

**Sources:** [README.md:29-33](), High-level system diagrams

---

## Integration with Hugging Face Ecosystem

Chroma 1.0 integrates with the Hugging Face Transformers library:

```mermaid
graph TB
    subgraph "transformers Library"
        PreTrainedModel["PreTrainedModel"]
        GenerationMixin["GenerationMixin"]
        PretrainedConfig["PretrainedConfig"]
        ProcessorMixin["ProcessorMixin"]
    end
    
    subgraph "Chroma Implementation"
        ChromaForConditionalGeneration["ChromaForConditionalGeneration"]
        ChromaBackboneForCausalLM["ChromaBackboneForCausalLM"]
        ChromaDecoderForCausalLM["ChromaDecoderForCausalLM"]
        ChromaConfig["ChromaConfig"]
        ChromaProcessor["ChromaProcessor"]
    end
    
    PreTrainedModel -->|"extends"| ChromaForConditionalGeneration
    PreTrainedModel -->|"extends"| ChromaBackboneForCausalLM
    PreTrainedModel -->|"extends"| ChromaDecoderForCausalLM
    GenerationMixin -->|"extends"| ChromaForConditionalGeneration
    PretrainedConfig -->|"extends"| ChromaConfig
    ProcessorMixin -->|"extends"| ChromaProcessor
```

This design enables:
- Standard model loading via `AutoModelForCausalLM.from_pretrained()`
- Standard processing via `AutoProcessor.from_pretrained()`
- Compatibility with Hugging Face Hub for model distribution
- Integration with existing Transformers utilities (device placement, quantization, etc.)

**Sources:** [README.md:73-88](), High-level class hierarchy diagram

---

## Key Design Decisions

### Real-Time Optimization

The system design prioritizes low-latency inference:
- **Frame-based generation**: Audio generated in fixed-size frames (1920 samples at 24kHz)
- **Lightweight decoder**: 4-layer decoder with 1024 hidden size for fast codebook expansion
- **Interleaved processing**: 1:2 thinker-to-audio ratio reduces reasoning overhead

### External Model Composition

Rather than training all components from scratch, Chroma 1.0 composes pre-trained models:
- **Thinker**: Qwen2.5-Omni-3B for text understanding
- **Codec**: Mimi for audio encoding/decoding

This compositional approach enables rapid development and leverages state-of-the-art capabilities from specialized models.

### Configuration Hierarchy

The `ChromaConfig` aggregates four sub-configurations:
- `thinker_config`: Qwen2.5-Omni configuration
- `backbone_config`: ChromaBackboneConfig
- `decoder_config`: ChromaDecoderConfig  
- `codec_config`: Mimi configuration

This hierarchical structure enables independent configuration of each component while maintaining consistency through shared parameters (e.g., `audio_num_codebooks=32`).

**Sources:** [README.md:29-33](), High-level architecture diagrams

---

## Technical Requirements

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU Memory | 12GB | 24GB+ |
| System RAM | 16GB | 32GB+ |
| CUDA Version | 12.1+ | 12.6 |
| Python Version | 3.11 | 3.11+ |

### Software Dependencies

| Category | Key Dependencies |
|----------|------------------|
| Deep Learning | PyTorch 2.7.1, torchvision 0.22.1, torchaudio 2.7.1 |
| Transformers | transformers 5.0.0rc0 |
| Audio Processing | librosa 0.11.0+, soundfile 0.13.0+, av 14.0.0+ |
| Model Distribution | huggingface-hub 1.3.0+ |

For complete installation instructions, see [Installation](#2.1). For dependency details, see [Core Dependencies](#7.1).

**Sources:** [README.md:51-69]()

---

## Model Loading Example

Basic model loading follows standard Transformers patterns:

```python
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"

# Load model with automatic device placement
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True,  # Required for custom model code
    device_map="auto"         # Automatic GPU/CPU placement
)

# Load processor for input handling
processor = AutoProcessor.from_pretrained(
    model_id, 
    trust_remote_code=True
)
```

The `trust_remote_code=True` parameter is required because Chroma uses custom modeling code not included in the base Transformers library.

**Sources:** [README.md:73-88]()

---

## Usage Pattern

A typical inference workflow:

1. **Prepare conversation**: Structure input as conversation history with system prompt, user audio, and assistant turns
2. **Load reference audio**: Provide prompt audio and text for voice cloning (optional)
3. **Process inputs**: Use `ChromaProcessor` to format inputs
4. **Generate**: Call `model.generate()` with generation parameters
5. **Decode audio**: Extract audio waveform from codec model

Detailed usage examples can be found in [Quick Start](#2.2) and [Generation and Inference](#5.2).

**Sources:** [README.md:92-162]()

---

## Next Steps

- **Getting Started**: See [Installation](#2.1) and [Quick Start](#2.2) to run your first inference
- **Architecture Deep Dive**: See [Architecture](#3) for detailed component explanations
- **Advanced Usage**: See [Voice Cloning](#5.3) and [Generation and Inference](#5.2) for advanced features
- **API Reference**: See [API Reference](#9) for complete class and method documentation

**Sources:** Table of contents structure

---

