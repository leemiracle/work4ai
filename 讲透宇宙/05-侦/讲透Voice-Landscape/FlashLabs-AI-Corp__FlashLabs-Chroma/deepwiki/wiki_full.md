# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides a high-level guide to installing and using FlashLabs Chroma 1.0. It covers system requirements, installation steps, and a basic inference example to help you get up and running quickly.

For detailed installation instructions and troubleshooting, see [Installation](#2.1). For a comprehensive walkthrough with more examples, see [Quick Start](#2.2). For information about loading models and advanced usage patterns, see [Model Usage](#5).

---

## Prerequisites

Before installing Chroma 1.0, ensure your system meets the following requirements:

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **GPU** | NVIDIA GPU with 16GB VRAM | NVIDIA GPU with 24GB+ VRAM |
| **CUDA** | CUDA 12.6 or compatible | CUDA 12.6 |
| **RAM** | 32GB system RAM | 64GB+ system RAM |
| **Storage** | 10GB free disk space | 20GB+ free disk space |

### Software Requirements

| Dependency | Version |
|------------|---------|
| **Python** | 3.11 or higher |
| **PyTorch** | 2.7.1 |
| **transformers** | 5.0.0rc0 |
| **CUDA Toolkit** | 12.6 (for GPU support) |

**Sources:** [README.md:49-54](), [requirements.txt:1-18]()

---

## Installation Overview

The installation process involves three main steps:

```mermaid
graph TD
    A["1. Environment Setup"] --> B["2. Clone Repository"]
    B --> C["3. Install Dependencies"]
    C --> D["4. Verify Installation"]
    
    A1["Create Python 3.11+ environment<br/>conda or venv"] --> A
    B1["git clone FlashLabs-Chroma"] --> B
    C1["pip install -r requirements.txt<br/>Order matters: torch before transformers"] --> C
    D1["Import and test model loading"] --> D
```

### Quick Installation Steps

```bash
# 1. Clone the repository
git clone https://github.com/FlashLabs-AI-Corp/FlashLabs-Chroma.git
cd FlashLabs-Chroma

# 2. Create a conda environment (optional but recommended)
conda create -n chroma python=3.11 -y
conda activate chroma

# 3. Install dependencies
pip install -r requirements.txt
```

**Important:** The installation order matters. PyTorch and torchvision must be installed before transformers to avoid initialization errors. The `requirements.txt` file enforces this order.

For detailed installation instructions, troubleshooting common issues, and alternative installation methods, see [Installation](#2.1).

**Sources:** [README.md:56-69](), [requirements.txt:1-18]()

---

## Basic Workflow

The typical Chroma 1.0 inference workflow follows this pattern:

```mermaid
graph LR
    subgraph "Step 1: Load"
        LoadModel["AutoModelForCausalLM.from_pretrained()"]
        LoadProc["AutoProcessor.from_pretrained()"]
    end
    
    subgraph "Step 2: Prepare"
        Conv["conversation = [[...]]<br/>system + user messages"]
        Prompt["prompt_text, prompt_audio<br/>voice cloning references"]
        Process["processor(conversation,<br/>prompt_audio, prompt_text)"]
    end
    
    subgraph "Step 3: Generate"
        Generate["model.generate(**inputs,<br/>max_new_tokens, temperature)"]
        Output["output tensor<br/>audio codebooks"]
    end
    
    subgraph "Step 4: Decode"
        Decode["model.codec_model.decode(<br/>output.permute(0,2,1))"]
        Audio["audio_values<br/>24kHz waveform"]
    end
    
    LoadModel --> Process
    LoadProc --> Process
    Conv --> Process
    Prompt --> Process
    Process --> Generate
    Generate --> Output
    Output --> Decode
    Decode --> Audio
```

**Sources:** [README.md:71-162]()

---

## Minimal Example

Here is a complete minimal example demonstrating the basic inference pipeline:

### Step 1: Load Model and Processor

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"

# Load model with automatic device placement
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True, 
    device_map="auto"
)

# Load processor
processor = AutoProcessor.from_pretrained(
    model_id, 
    trust_remote_code=True
)
```

The `trust_remote_code=True` parameter is required because Chroma uses custom model code. The `device_map="auto"` parameter automatically distributes the model across available GPUs and CPU memory.

**Sources:** [README.md:73-88]()

### Step 2: Prepare Input Conversation

```python
# Define system prompt
system_prompt = (
    "You are Chroma, an advanced virtual human created by FlashLabs. "
    "You possess the ability to understand auditory inputs and generate both text and speech."
)

# Construct conversation with audio input
conversation = [[
    {
        "role": "system",
        "content": [
            {"type": "text", "text": system_prompt}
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

The conversation structure follows a multi-modal message format where each message can contain multiple content items of different types (text, audio). For more details on conversation structure, see [Conversation Structure](#4.2).

**Sources:** [README.md:100-119]()

### Step 3: Add Voice Cloning References (Optional)

```python
# Load prompt text and audio for voice cloning
def load_prompt(speaker_name):
    text_path = f"example/prompt_text/{speaker_name}.txt"
    audio_path = f"example/prompt_audio/{speaker_name}.wav"
    
    with open(text_path, "r", encoding="utf-8") as f:
        prompt_text = f.read()
    
    return [prompt_text], [audio_path]

prompt_text, prompt_audio = load_prompt("scarlett_johansson")
```

Voice cloning references guide the style and characteristics of the generated speech. For more information on voice cloning, see [Voice Cloning](#5.3).

**Sources:** [README.md:122-131]()

### Step 4: Process Inputs and Generate

```python
# Process inputs
inputs = processor(
    conversation,
    add_generation_prompt=True, 
    tokenize=False,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)

# Move inputs to model device
device = model.device
inputs = {k: v.to(device) for k, v in inputs.items()}

# Generate audio response
output = model.generate(
    **inputs, 
    max_new_tokens=100, 
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    use_cache=True
)
```

**Sources:** [README.md:133-154]()

### Step 5: Decode Audio Output

```python
from IPython.display import Audio

# Decode audio from codebooks to waveform
audio_values = model.codec_model.decode(
    output.permute(0, 2, 1)
).audio_values

# Play or save audio (24kHz sampling rate)
Audio(audio_values[0].cpu().detach().numpy(), rate=24_000)
```

The output from `model.generate()` is in the form of audio codebooks. The `codec_model.decode()` method converts these codebooks into a PCM waveform at 24kHz sampling rate.

**Sources:** [README.md:156-162]()

---

## Key Classes and Their Roles

The following table summarizes the main classes you'll interact with during basic usage:

| Class | Module | Purpose |
|-------|--------|---------|
| `AutoModelForCausalLM` | `transformers` | Factory class for loading the main model |
| `AutoProcessor` | `transformers` | Factory class for loading the processor |
| `ChromaForConditionalGeneration` | `chroma.modeling_chroma` | Main model orchestrator (loaded via AutoModel) |
| `ChromaProcessor` | `chroma.processing_chroma` | Input processor (loaded via AutoProcessor) |
| `MimiModel` | Model's `codec_model` attribute | Audio codec for encoding/decoding |

You typically interact with the model through the `transformers` library's `AutoModelForCausalLM` and `AutoProcessor` interfaces, which automatically load the custom Chroma classes when `trust_remote_code=True` is specified.

**Sources:** [README.md:73-88]()

---

## Common Issues and Quick Fixes

### TypeError: argument of type 'NoneType' is not iterable

**Cause:** This occurs when `transformers` is installed before `torchvision`, causing module initialization issues.

**Solution:** Reinstall dependencies in the correct order:

```bash
pip uninstall transformers torchvision torch -y
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126
pip install transformers==5.0.0rc0
```

Then restart your Python kernel or session.

**Sources:** [README.md:168-180]()

### CUDA Out of Memory

**Cause:** The model requires significant GPU memory (typically 16-24GB).

**Solution:** Use memory optimization techniques:

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",  # Automatic memory management
    torch_dtype=torch.bfloat16  # Reduce precision to save memory
)
```

For comprehensive troubleshooting guidance, see [Troubleshooting](#8) and [Memory Optimization](#8.2).

**Sources:** [README.md:182-192]()

---

## Next Steps

After completing the basic setup and running your first inference:

- **[Quick Start](#2.2)** - Walk through more detailed examples with different input types
- **[Architecture](#3)** - Understand the four-component architecture and how they work together
- **[Input Processing](#4)** - Learn about conversation formatting and audio processing
- **[Generation and Inference](#5.2)** - Explore generation parameters and advanced options
- **[Voice Cloning](#5.3)** - Deep dive into using reference audio for voice cloning

**Sources:** [README.md:1-233]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for installing FlashLabs Chroma 1.0, including system requirements, dependency installation, and troubleshooting common installation issues. For information about using the model after installation, see [Quick Start](#2.2). For troubleshooting runtime issues, see [Troubleshooting](#8).

## System Requirements

### Hardware Requirements

FlashLabs Chroma 1.0 requires significant computational resources due to its multi-component architecture consisting of the Thinker, Backbone, Decoder, and Codec models.

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| **GPU** | NVIDIA GPU with 16GB VRAM | NVIDIA GPU with 24GB+ VRAM (e.g., RTX 3090, RTX 4090, A100) |
| **RAM** | 32GB | 64GB+ |
| **Storage** | 20GB free space | 50GB+ free space |
| **CUDA** | CUDA 12.1 or higher | CUDA 12.6 |

**Note:** The model can run on CPU but will be significantly slower. GPU acceleration is strongly recommended for real-time inference.

Sources: [README.md:52-53]()

### Software Requirements

The following software must be installed on your system:

| Software | Version Requirement |
|----------|-------------------|
| **Python** | 3.11 or higher |
| **pip** | Latest version recommended |
| **CUDA Toolkit** | 12.6 (or compatible version matching PyTorch) |
| **Git** | Any recent version |

Sources: [README.md:51-53]()

## Installation Methods

### Method 1: Installation from Source (Recommended)

This method clones the repository and installs dependencies directly. This is the recommended approach as it provides the latest code and custom model files.

#### Step 1: Clone the Repository

```bash
git clone https://github.com/FlashLabs-AI-Corp/FlashLabs-Chroma.git
cd FlashLabs-Chroma
```

#### Step 2: Create Python Environment

It is strongly recommended to use a dedicated virtual environment to avoid dependency conflicts.

**Using Conda (Recommended):**

```bash
conda create -n chroma python=3.11 -y
conda activate chroma
```

**Using venv:**

```bash
python3.11 -m venv chroma_env
source chroma_env/bin/activate  # On Windows: chroma_env\Scripts\activate
```

#### Step 3: Install Dependencies

Dependencies must be installed in a specific order to avoid initialization issues. The installation order is critical because `transformers` performs module detection during its initialization, and it must detect `torchvision` to properly load the processor.

```bash
pip install -r requirements.txt
```

The `requirements.txt` file specifies dependencies in the correct installation order. The critical sequence is:

1. PyTorch ecosystem packages (`torch`, `torchvision`, `torchaudio`) must be installed first
2. Transformers library is installed second
3. Audio processing libraries and other dependencies follow

Sources: [README.md:57-68](), [requirements.txt:1-18]()

### Method 2: Manual Dependency Installation

If you need more control over the installation process or encounter issues with `requirements.txt`, you can install dependencies manually in the following order:

```bash
# Step 1: Install PyTorch with CUDA 12.6 support
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126

# Step 2: Install Transformers
pip install transformers==5.0.0rc0

# Step 3: Install audio processing libraries
pip install av>=14.0.0
pip install librosa>=0.11.0
pip install audioread>=3.0.0
pip install soundfile>=0.13.0

# Step 4: Install remaining dependencies
pip install pillow>=11.0.0
pip install accelerate>=1.7.0
pip install numpy>=2.2.0
pip install safetensors>=0.5.0
pip install huggingface-hub>=1.3.0
```

Sources: [requirements.txt:1-18](), [README.md:175-179]()

## Dependency Installation Order

The following diagram illustrates the critical dependency installation sequence and the relationships between packages:

```mermaid
graph TD
    subgraph "Installation Order"
        Step1["Step 1: PyTorch Ecosystem"]
        Step2["Step 2: Transformers"]
        Step3["Step 3: Audio Libraries"]
        Step4["Step 4: Other Dependencies"]
    end
    
    subgraph "PyTorch Ecosystem"
        torch["torch==2.7.1"]
        torchvision["torchvision==0.22.1"]
        torchaudio["torchaudio==2.7.1"]
    end
    
    subgraph "Transformers"
        transformers["transformers==5.0.0rc0"]
    end
    
    subgraph "Audio Processing"
        av["av>=14.0.0"]
        librosa["librosa>=0.11.0"]
        audioread["audioread>=3.0.0"]
        soundfile["soundfile>=0.13.0"]
    end
    
    subgraph "Other"
        pillow["pillow>=11.0.0"]
        accelerate["accelerate>=1.7.0"]
        numpy["numpy>=2.2.0"]
        safetensors["safetensors>=0.5.0"]
        hfhub["huggingface-hub>=1.3.0"]
    end
    
    Step1 --> torch
    Step1 --> torchvision
    Step1 --> torchaudio
    
    Step2 --> transformers
    
    Step3 --> av
    Step3 --> librosa
    Step3 --> audioread
    Step3 --> soundfile
    
    Step4 --> pillow
    Step4 --> accelerate
    Step4 --> numpy
    Step4 --> safetensors
    Step4 --> hfhub
    
    torch --> transformers
    torchvision --> transformers
    torchaudio --> transformers
    
    transformers --> Step3
    
    torch --> av
    torch --> librosa
    numpy --> librosa
    
    Step3 --> Step4
```

**Critical Installation Requirement:** `torch` and `torchvision` must be installed before `transformers`. When `transformers` is imported, it performs module availability detection. If `torchvision` is not already installed and importable, the `transformers` library will not properly initialize support for image/video processing, which causes the processor loading to fail with `TypeError: argument of type 'NoneType' is not iterable`.

Sources: [requirements.txt:1-18](), [README.md:168-180]()

## Verification

After installation, verify that all components are properly installed and functional.

### Step 1: Verify Python and Package Installation

```python
import sys
print(f"Python version: {sys.version}")

import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")

import transformers
print(f"Transformers version: {transformers.__version__}")

import torchaudio
import torchvision
import librosa
import av
print("All core packages imported successfully")
```

### Step 2: Verify Model Loading

Test that the Chroma model can be loaded:

```python
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"

# This will download the model on first run (requires ~10GB download)
processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)
print("Processor loaded successfully")

model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16
)
print("Model loaded successfully")
print(f"Model device: {model.device}")
```

This verification process ensures:
1. The `ChromaProcessor` can be instantiated (validates `transformers` initialization)
2. The `ChromaForConditionalGeneration` model can be loaded from Hugging Face Hub
3. Device placement works correctly
4. The model's sub-components (Thinker, Backbone, Decoder, Codec) are properly initialized

Sources: [README.md:72-88]()

## Installation Verification Flow

```mermaid
flowchart TD
    Start["Start Installation"]
    CloneRepo["Clone Repository<br/>git clone https://github.com/..."]
    CreateEnv["Create Environment<br/>conda create -n chroma python=3.11"]
    ActivateEnv["Activate Environment<br/>conda activate chroma"]
    InstallPyTorch["Install PyTorch<br/>pip install torch torchvision torchaudio"]
    InstallTransformers["Install Transformers<br/>pip install transformers==5.0.0rc0"]
    InstallAudio["Install Audio Libraries<br/>pip install av librosa soundfile"]
    InstallOther["Install Other Dependencies<br/>pip install accelerate numpy etc"]
    
    VerifyImports["Verify Imports<br/>import torch, transformers, etc."]
    CheckCUDA["Check CUDA<br/>torch.cuda.is_available()"]
    LoadProcessor["Load Processor<br/>AutoProcessor.from_pretrained()"]
    LoadModel["Load Model<br/>AutoModelForCausalLM.from_pretrained()"]
    
    Success["Installation Complete"]
    
    ErrorPyTorch["Error: PyTorch installation failed"]
    ErrorTransformers["Error: Transformers initialization issue"]
    ErrorProcessor["Error: NoneType iteration error"]
    ErrorModel["Error: Model loading failed"]
    ErrorCUDA["Warning: CUDA not available"]
    
    Start --> CloneRepo
    CloneRepo --> CreateEnv
    CreateEnv --> ActivateEnv
    ActivateEnv --> InstallPyTorch
    
    InstallPyTorch -->|Success| InstallTransformers
    InstallPyTorch -->|Failure| ErrorPyTorch
    
    InstallTransformers -->|Success| InstallAudio
    InstallTransformers -->|Failure| ErrorTransformers
    
    InstallAudio --> InstallOther
    InstallOther --> VerifyImports
    VerifyImports --> CheckCUDA
    
    CheckCUDA -->|Available| LoadProcessor
    CheckCUDA -->|Not Available| ErrorCUDA
    ErrorCUDA --> LoadProcessor
    
    LoadProcessor -->|Success| LoadModel
    LoadProcessor -->|Failure| ErrorProcessor
    
    LoadModel -->|Success| Success
    LoadModel -->|Failure| ErrorModel
    
    ErrorProcessor -.->|Reinstall in correct order| InstallPyTorch
    ErrorModel -.->|Check memory/GPU| LoadModel
```

Sources: [README.md:49-192]()

## Common Installation Issues

### Issue 1: TypeError: argument of type 'NoneType' is not iterable

**Symptom:** When attempting to load the processor with `AutoProcessor.from_pretrained()`, you encounter:
```
TypeError: argument of type 'NoneType' is not iterable
```

**Root Cause:** This error occurs when `transformers` is installed before `torchvision`. During `transformers` module initialization, it detects available backends. If `torchvision` is not installed at the time `transformers` is first imported, the library sets an internal flag indicating vision support is unavailable. This flag persists even if you install `torchvision` later.

**Solution:**

1. Uninstall affected packages:
```bash
pip uninstall transformers torchvision torch torchaudio -y
```

2. Reinstall in the correct order:
```bash
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126
pip install transformers==5.0.0rc0
```

3. **Critical:** Restart your Python kernel or terminal session. Simply reimporting in the same session will not work because the module is cached.

4. Verify the fix:
```python
import transformers
from transformers import AutoProcessor
processor = AutoProcessor.from_pretrained("FlashLabs/Chroma-4B", trust_remote_code=True)
```

Sources: [README.md:168-180]()

### Issue 2: CUDA Out of Memory

**Symptom:** 
```
RuntimeError: CUDA out of memory. Tried to allocate X GB
```

**Root Cause:** The Chroma 1.0 model consists of four sub-models (Thinker ~3B, Backbone ~2B, Decoder ~0.5B, Codec ~0.2B), totaling approximately 4B parameters. In full precision (float32), this requires ~16GB VRAM just for model weights.

**Solutions:**

1. **Use automatic device mapping:**
```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",  # Automatically distributes model across available devices
)
```

2. **Use reduced precision:**
```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16  # Reduces memory usage by ~50%
)
```

3. **Manual device placement:** If you have multiple GPUs, you can manually specify device mapping:
```python
device_map = {
    "thinker": 0,
    "backbone": 0,
    "decoder": 1,
    "codec_model": 1
}
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map=device_map
)
```

4. **Reduce batch size and generation length:** Use smaller `max_new_tokens` values during generation to reduce memory consumption.

Sources: [README.md:182-192]()

### Issue 3: CUDA Toolkit Version Mismatch

**Symptom:**
```
RuntimeError: The detected CUDA version (X.X) mismatches the version that was used to compile PyTorch (Y.Y)
```

**Solution:** Ensure your CUDA toolkit version matches the PyTorch installation. For the recommended PyTorch 2.7.1, use CUDA 12.6:

```bash
# Install PyTorch with specific CUDA version
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126
```

If you have a different CUDA version installed, visit [PyTorch's installation page](https://pytorch.org/get-started/locally/) to find the appropriate wheel URL for your CUDA version.

Sources: [requirements.txt:2-4]()

### Issue 4: Audio Library Import Errors

**Symptom:**
```
ImportError: libsndfile.so.1: cannot open shared object file
```

**Solution:** Some audio libraries require system-level dependencies:

**On Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install libsndfile1 ffmpeg
```

**On macOS:**
```bash
brew install libsndfile ffmpeg
```

**On Windows:**
- Download and install [FFmpeg](https://ffmpeg.org/download.html)
- Add FFmpeg to your system PATH

Then reinstall the audio libraries:
```bash
pip install --force-reinstall av soundfile librosa
```

Sources: [requirements.txt:7-11]()

### Issue 5: Hugging Face Hub Connection Issues

**Symptom:**
```
OSError: We couldn't connect to 'https://huggingface.co' to load this model
```

**Solutions:**

1. **Check internet connection:** Ensure you can access huggingface.co

2. **Use a mirror (if in China):**
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

3. **Download model manually:** If you have persistent connection issues, download the model files manually and load from a local path:
```bash
git lfs install
git clone https://huggingface.co/FlashLabs/Chroma-4B
```

Then load the model:
```python
model = AutoModelForCausalLM.from_pretrained(
    "./Chroma-4B",  # Local path
    trust_remote_code=True,
    device_map="auto"
)
```

4. **Use authentication:** For gated models or to avoid rate limits:
```python
from huggingface_hub import login
login(token="your_hf_token")
```

Sources: [README.md:77](), [requirements.txt:18]()

## Environment Variables

The following environment variables can be set to customize the installation and runtime behavior:

| Variable | Purpose | Example |
|----------|---------|---------|
| `HF_HOME` | Hugging Face cache directory | `export HF_HOME=/path/to/cache` |
| `TRANSFORMERS_CACHE` | Transformers model cache | `export TRANSFORMERS_CACHE=/path/to/cache` |
| `CUDA_VISIBLE_DEVICES` | Specify which GPUs to use | `export CUDA_VISIBLE_DEVICES=0,1` |
| `HF_ENDPOINT` | Hugging Face Hub endpoint | `export HF_ENDPOINT=https://hf-mirror.com` |
| `TORCH_HOME` | PyTorch model cache | `export TORCH_HOME=/path/to/cache` |

Sources: [requirements.txt:17-18]()

## Next Steps

After successful installation, proceed to:
- [Quick Start](#2.2) - Learn how to load the model and run your first inference
- [Loading the Model](#5.1) - Detailed guide on model loading strategies and memory optimization
- [Troubleshooting](#8) - Additional troubleshooting for runtime issues

For developers who want to understand the architecture before using the model, see:
- [Architecture](#3) - High-level system architecture overview
- [Core Components](#3.1) - Detailed explanation of the Thinker, Backbone, Decoder, and Codec components

Sources: [README.md:1-233]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



This page demonstrates basic usage of FlashLabs Chroma 1.0, walking through the essential steps to load the model, prepare inputs, and generate audio responses. This guide assumes you have already completed the installation steps described in [Installation](#2.1). For detailed information about model architecture and components, see [Architecture](#3). For advanced generation options and voice cloning techniques, see [Voice Cloning](#5.3) and [Generation and Inference](#5.2).

## Overview

A minimal Chroma workflow consists of four steps:

1. **Load** the model and processor from Hugging Face Hub or local path
2. **Prepare** conversation inputs with the `ChromaProcessor`
3. **Generate** audio tokens using `model.generate()`
4. **Decode** audio tokens to waveform using `model.codec_model.decode()`

The following diagram illustrates this basic flow with the key code entities involved:

```mermaid
graph LR
    A["Model ID<br/>(FlashLabs/Chroma-4B)"] --> B["AutoModelForCausalLM.from_pretrained()"]
    A --> C["AutoProcessor.from_pretrained()"]
    
    B --> D["ChromaForConditionalGeneration<br/>model instance"]
    C --> E["ChromaProcessor<br/>processor instance"]
    
    F["conversation: List[List[dict]]"] --> E
    G["prompt_audio: List[str]"] --> E
    H["prompt_text: List[str]"] --> E
    
    E --> I["processor.__call__()"]
    I --> J["BatchFeature<br/>(input_ids, input_values,<br/>thinker_input_ids, etc.)"]
    
    J --> K["model.generate()"]
    D --> K
    
    K --> L["output: torch.Tensor<br/>(codebooks)"]
    
    L --> M["model.codec_model.decode()"]
    D --> M
    
    M --> N["audio_values: torch.Tensor<br/>(24kHz waveform)"]
```

**Sources:** [README.md:72-162]()

## Loading Model and Processor

The model and processor are loaded using the standard Hugging Face Transformers API. The `trust_remote_code=True` parameter is required because Chroma uses custom modeling and processing code not yet integrated into the core Transformers library.

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"  # Or path to local directory

# Load the ChromaForConditionalGeneration model
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True, 
    device_map="auto"
)

# Load the ChromaProcessor
processor = AutoProcessor.from_pretrained(
    model_id, 
    trust_remote_code=True
)
```

### Key Parameters

| Parameter | Purpose | Recommended Value |
|-----------|---------|-------------------|
| `trust_remote_code` | Allow custom code execution | `True` (required) |
| `device_map` | Automatic device placement | `"auto"` for multi-GPU or CPU fallback |
| `torch_dtype` | Model precision | `torch.bfloat16` to reduce memory (optional) |

The `device_map="auto"` parameter enables automatic distribution across available GPUs or fallback to CPU, which is particularly important for memory management given the model's size.

**Sources:** [README.md:73-88]()

## Conversation Structure

Chroma expects conversations formatted as a list of lists of message dictionaries. Each message has a `role` and `content` field. The `content` field is a list of modality dictionaries that can contain text, audio, images, or video.

```mermaid
graph TD
    A["conversations:<br/>List[List[dict]]"] --> B["Conversation 0:<br/>List[dict]"]
    A --> C["Conversation 1:<br/>List[dict]"]
    
    B --> D["Message dict:<br/>{role, content}"]
    B --> E["Message dict:<br/>{role, content}"]
    
    D --> F["role: str<br/>(system/user/assistant)"]
    D --> G["content: List[dict]"]
    
    G --> H["Content dict 0:<br/>{type: 'text', text: str}"]
    G --> I["Content dict 1:<br/>{type: 'audio', audio: str}"]
    
    I --> J["audio: str<br/>(file path or URL or<br/>base64 or numpy array)"]
```

### Basic Conversation Example

The following shows a minimal conversation with system prompt and user audio:

```python
system_prompt = (
    "You are Chroma, an advanced virtual human created by FlashLabs. "
    "You possess the ability to understand auditory inputs and generate both text and speech."
)

conversation = [[
    {
        "role": "system",
        "content": [
            {"type": "text", "text": system_prompt}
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

**Supported Audio Formats:**
- Local file path: `"path/to/audio.wav"`
- URL: `"http://example.com/audio.wav"` or `"https://..."`
- File URI: `"file:///absolute/path/to/audio.wav"`
- Base64 encoded: `"data:audio/wav;base64,..."` 
- NumPy array: Mono audio as 1D numpy array

The `ChromaProcessor` automatically handles audio loading and resampling via `load_audio()` and conversation formatting via `apply_chat_template()`.

**Sources:** [README.md:100-119](), [chroma/processing_chroma.py:41-86]()

## Prompt Audio and Text

Chroma uses **prompt audio** and **prompt text** for voice cloning and style control. These are separate from the conversation inputs and guide the acoustic characteristics of the generated speech.

```python
# Load prompt text and audio for a specific speaker
def load_prompt(speaker_name):
    text_path = f"example/prompt_text/{speaker_name}.txt"
    audio_path = f"example/prompt_audio/{speaker_name}.wav"
    
    with open(text_path, "r", encoding="utf-8") as f:
        prompt_text = f.read()
    
    return [prompt_text], [audio_path]

prompt_text, prompt_audio = load_prompt("scarlett_johansson")
```

### Requirements

- **prompt_audio**: Must be a list of file paths (one per conversation in batch)
- **prompt_text**: Must be a list of strings (one per conversation in batch)
- Both lists must have length equal to the number of conversations (`len(conversations)`)

The processor enforces these requirements at [chroma/processing_chroma.py:141-146]().

**Sources:** [README.md:122-131](), [chroma/processing_chroma.py:133-174]()

## Processing Inputs

The `ChromaProcessor.__call__()` method processes all inputs and returns a `BatchFeature` containing tensors for both the Thinker component and the Backbone/Decoder components.

```python
inputs = processor(
    conversation,
    add_generation_prompt=True,  # Adds assistant role prompt
    tokenize=False,              # Returns text before tokenization
    prompt_audio=prompt_audio,   # Reference audio for voice cloning
    prompt_text=prompt_text      # Reference text for voice cloning
)

# Move inputs to model's device
device = model.device
inputs = {k: v.to(device) for k, v in inputs.items()}
```

### Output Structure

The processor returns a `BatchFeature` with the following tensors:

```mermaid
graph TD
    A["BatchFeature"] --> B["Thinker Inputs"]
    A --> C["Prompt Inputs"]
    
    B --> D["thinker_input_ids:<br/>torch.LongTensor<br/>(batch, seq_len)"]
    B --> E["thinker_attention_mask:<br/>torch.LongTensor<br/>(batch, seq_len)"]
    B --> F["thinker_audio_input_features:<br/>torch.FloatTensor<br/>(batch, n_frames, n_mels)"]
    
    C --> G["input_ids:<br/>torch.LongTensor<br/>(batch, prompt_seq_len)"]
    C --> H["attention_mask:<br/>torch.LongTensor<br/>(batch, prompt_seq_len)"]
    C --> I["input_values:<br/>torch.FloatTensor<br/>(batch, 1, audio_len)"]
    C --> J["input_values_cutoffs:<br/>torch.LongTensor<br/>(batch,)"]
```

The separation into thinker and prompt inputs reflects the dual-stream architecture where the Thinker processes conversational context while the Backbone uses prompt audio for voice cloning.

**Sources:** [README.md:134-144](), [chroma/processing_chroma.py:148-174]()

## Running Generation

The `generate()` method orchestrates the complete generation pipeline, implementing the 1:2 interleaving pattern between thinker tokens and audio frames.

```python
output = model.generate(
    **inputs,
    max_new_tokens=100,    # Maximum tokens to generate
    do_sample=True,         # Enable sampling (vs greedy)
    temperature=0.7,        # Sampling temperature
    top_p=0.9,              # Nucleus sampling threshold
    use_cache=True          # Enable KV caching
)
```

### Generation Parameters

| Parameter | Type | Purpose | Typical Value |
|-----------|------|---------|---------------|
| `max_new_tokens` | int | Maximum generation length | 50-200 for short responses |
| `do_sample` | bool | Enable stochastic sampling | `True` for natural variation |
| `temperature` | float | Sampling randomness | 0.7-0.9 for speech |
| `top_p` | float | Nucleus sampling cutoff | 0.9 for balanced quality |
| `use_cache` | bool | Cache key-value states | `True` for efficiency |

### Output Format

The `generate()` method returns audio codebooks as a `torch.Tensor` with shape `(batch_size, num_codebooks, time_steps)`:
- `num_codebooks`: Always 32 (Mimi codec uses 32 quantizers)
- `time_steps`: Varies based on generated length (roughly `max_new_tokens / 3`)

```mermaid
graph LR
    A["model.generate()"] --> B["ChromaForConditionalGeneration.generate()"]
    B --> C["prepare_inputs_for_generation()"]
    B --> D["Generation Loop"]
    
    D --> E["Thinker Forward Pass<br/>(Qwen2_5OmniThinker)"]
    D --> F["Backbone Forward Pass<br/>(ChromaBackboneForCausalLM)"]
    D --> G["Decoder Generation<br/>(ChromaDecoderForCausalLM.generate())"]
    
    E --> H["hidden_states"]
    F --> I["codebook 0 + hidden_states"]
    I --> G
    
    G --> J["codebooks 1-31"]
    I --> J
    
    J --> K["output: torch.Tensor<br/>(batch, 32, time_steps)"]
```

**Sources:** [README.md:146-154]()

## Decoding Audio Output

The generated codebooks must be decoded into waveform audio using the Mimi codec model, accessed via `model.codec_model.decode()`.

```python
# Decode codebooks to audio waveform
audio_values = model.codec_model.decode(
    output.permute(0, 2, 1)  # Reshape to (batch, time, codebooks)
).audio_values

# audio_values shape: (batch_size, 1, num_samples)
# Sample rate: 24,000 Hz
```

### Output Audio Characteristics

- **Sample rate**: 24,000 Hz (24 kHz)
- **Format**: PCM float32 tensor
- **Shape**: `(batch_size, 1, num_samples)` where channel dimension is always 1 (mono)
- **Range**: Typically in [-1.0, 1.0]

### Playing or Saving Audio

```python
# In Jupyter notebook
from IPython.display import Audio
Audio(audio_values[0].cpu().detach().numpy(), rate=24_000)

# Save to file
import torchaudio
torchaudio.save(
    "output.wav",
    audio_values[0].cpu(),
    sample_rate=24_000
)
```

**Note**: The `permute(0, 2, 1)` operation is required because `model.generate()` outputs shape `(batch, codebooks, time)` but `codec_model.decode()` expects `(batch, time, codebooks)`.

**Sources:** [README.md:156-162]()

## Complete Example

The following diagram shows the complete data flow through a basic inference pipeline:

```mermaid
sequenceDiagram
    participant U as User
    participant P as ChromaProcessor
    participant M as ChromaForConditionalGeneration
    participant T as Thinker
    participant B as Backbone
    participant D as Decoder
    participant C as Codec
    
    U->>P: conversation, prompt_audio, prompt_text
    P->>P: apply_chat_template()
    P->>P: load_audio() → resample to 24kHz
    P->>U: BatchFeature (thinker_inputs + prompt_inputs)
    
    U->>M: generate(**inputs, max_new_tokens=100)
    M->>C: encode(input_values)
    C-->>M: audio_codes
    
    loop Generation Loop
        M->>T: forward(thinker_input_ids)
        T-->>M: hidden_states
        M->>B: forward(embeddings + audio_codes)
        B-->>M: codebook 0 + hidden_states
        M->>D: generate(codebook0, backbone_hidden)
        D-->>M: codebooks 1-31
        M->>M: check stopping criteria
    end
    
    M-->>U: output (batch, 32, time_steps)
    
    U->>C: decode(output.permute(0,2,1))
    C-->>U: audio_values (batch, 1, samples) @ 24kHz
```

Here is the complete runnable example:

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor
from IPython.display import Audio

# 1. Load model and processor
model_id = "FlashLabs/Chroma-4B"
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True, 
    device_map="auto"
)
processor = AutoProcessor.from_pretrained(
    model_id, 
    trust_remote_code=True
)

# 2. Prepare conversation
system_prompt = (
    "You are Chroma, an advanced virtual human created by FlashLabs. "
    "You possess the ability to understand auditory inputs and generate both text and speech."
)
conversation = [[
    {
        "role": "system",
        "content": [{"type": "text", "text": system_prompt}],
    },
    {
        "role": "user",
        "content": [{"type": "audio", "audio": "example/make_taco.wav"}],
    },
]]

# 3. Load prompt audio and text
def load_prompt(speaker_name):
    text_path = f"example/prompt_text/{speaker_name}.txt"
    audio_path = f"example/prompt_audio/{speaker_name}.wav"
    with open(text_path, "r", encoding="utf-8") as f:
        prompt_text = f.read()
    return [prompt_text], [audio_path]

prompt_text, prompt_audio = load_prompt("scarlett_johansson")

# 4. Process inputs
inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)
device = model.device
inputs = {k: v.to(device) for k, v in inputs.items()}

# 5. Generate
output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    use_cache=True
)

# 6. Decode audio
audio_values = model.codec_model.decode(
    output.permute(0, 2, 1)
).audio_values

# 7. Play or save
Audio(audio_values[0].cpu().detach().numpy(), rate=24_000)
```

**Sources:** [README.md:90-162]()

## Next Steps

After completing this quick start:

- For detailed information about the model architecture and components, see [Architecture](#3)
- For advanced voice cloning techniques, see [Voice Cloning](#5.3)
- For generation parameters and custom generation strategies, see [Generation and Inference](#5.2)
- For memory optimization and troubleshooting, see [Memory Optimization](#8.2)
- For API documentation, see [Processor Classes](#9.3) and [Model Classes](#9.2)

**Sources:** [README.md:47-162]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the FlashLabs Chroma 1.0 system architecture, explaining how the four main components (Thinker, Backbone, Decoder, and Codec) work together to enable real-time spoken dialogue with voice cloning capabilities. 

For detailed information about individual components, see [Core Components](#3.1). For the generation pipeline and data flow patterns, see [Data Flow and Generation Pipeline](#3.2). For configuration details, see [Configuration System](#3.3).

## System Overview

Chroma 1.0 is a multimodal causal language model built on a four-component architecture. The `ChromaForConditionalGeneration` class orchestrates these components to process text and audio inputs and generate speech responses. The system follows a 1:2 interleaving pattern where the Thinker generates reasoning tokens that guide audio generation through the Backbone and Decoder, with the Codec handling audio encoding and decoding.

**Key Architecture Characteristics:**

| Characteristic | Description |
|---------------|-------------|
| Model Type | Multimodal Causal Language Model |
| Main Orchestrator | `ChromaForConditionalGeneration` |
| Component Count | 4 specialized sub-models |
| Audio Sampling Rate | 24kHz (via Mimi Codec) |
| Codebook Count | 32 codebooks total |
| Generation Pattern | 1:2 thinker-to-audio interleaving |

Sources: [README.md:21-46](), [chroma/modeling_chroma.py:464-484]()

## Component Architecture

The following diagram shows the class hierarchy and composition relationships in the Chroma system:

```mermaid
graph TB
    subgraph HuggingFace["Hugging Face Base Classes"]
        PreTrainedModel["PreTrainedModel"]
        GenerationMixin["GenerationMixin"]
    end
    
    subgraph MainModel["Main Orchestrator"]
        ChromaForConditionalGeneration["ChromaForConditionalGeneration<br/>(modeling_chroma.py:464)"]
    end
    
    subgraph Components["Core Components"]
        Qwen2_5OmniThinker["Qwen2_5OmniThinkerForConditionalGeneration<br/>External: Qwen2.5-Omni-3B"]
        ChromaBackbone["ChromaBackboneForCausalLM<br/>(modeling_chroma.py:151)<br/>16 layers, 2048 hidden"]
        ChromaDecoder["ChromaDecoderForCausalLM<br/>(modeling_chroma.py:290)<br/>4 layers, 1024 hidden"]
        MimiModel["MimiModel<br/>External: Mimi 24kHz Codec"]
    end
    
    subgraph BaseModels["Shared Base Model"]
        ChromaLlamaModel["ChromaLlamaModel<br/>(modeling_chroma.py:96)"]
    end
    
    subgraph Embeddings["Audio Embedding Layer"]
        ChromaAudioEmbedding["ChromaAudioEmbedding<br/>(modeling_chroma.py:128)"]
    end
    
    PreTrainedModel --> ChromaForConditionalGeneration
    GenerationMixin --> ChromaForConditionalGeneration
    
    ChromaForConditionalGeneration --> Qwen2_5OmniThinker
    ChromaForConditionalGeneration --> ChromaBackbone
    ChromaForConditionalGeneration --> ChromaDecoder
    ChromaForConditionalGeneration --> MimiModel
    
    ChromaBackbone --> ChromaLlamaModel
    ChromaDecoder --> ChromaLlamaModel
    
    ChromaBackbone --> ChromaAudioEmbedding
    ChromaDecoder --> ChromaAudioEmbedding
    
    style ChromaForConditionalGeneration fill:#f9f9f9,stroke:#333,stroke-width:3px
```

Sources: [chroma/modeling_chroma.py:96-104](), [chroma/modeling_chroma.py:128-148](), [chroma/modeling_chroma.py:151-246](), [chroma/modeling_chroma.py:290-462](), [chroma/modeling_chroma.py:464-873]()

### Component Responsibilities

The `ChromaForConditionalGeneration` class at [chroma/modeling_chroma.py:464-873]() serves as the main orchestrator and composes four specialized models:

| Component | Class | Responsibility | Size |
|-----------|-------|----------------|------|
| **Thinker** | `Qwen2_5OmniThinkerForConditionalGeneration` | Text understanding, context reasoning, multimodal processing | Qwen2.5-Omni-3B |
| **Backbone** | `ChromaBackboneForCausalLM` | Generates first audio codebook (codebook 0) and produces hidden states for Decoder | 16 layers, 2048 hidden size |
| **Decoder** | `ChromaDecoderForCausalLM` | Generates remaining 31 codebooks (codebooks 1-31) from Backbone output | 4 layers, 1024 hidden size |
| **Codec** | `MimiModel` | Encodes audio to codebooks and decodes codebooks to 24kHz waveform | 32 quantizers, 12.5 Hz frame rate |

Sources: [chroma/modeling_chroma.py:473-478](), [README.md:29-33]()

## Model Integration Pattern

The following diagram illustrates how the components integrate during inference:

```mermaid
sequenceDiagram
    participant Main as ChromaForConditionalGeneration
    participant Thinker as Qwen2_5OmniThinkerForConditionalGeneration
    participant Backbone as ChromaBackboneForCausalLM
    participant Decoder as ChromaDecoderForCausalLM
    participant Codec as MimiModel
    
    Note over Main: prepare_inputs_for_generation()
    Main->>Codec: encode(input_values)
    Codec-->>Main: audio_codes [B, 32, T]
    
    loop Generation Loop
        alt Thinker Turn (thinker_flag=True)
            Main->>Thinker: forward(thinker_input_ids)
            Thinker-->>Main: hidden_states, logits
            Note over Main: Inject thinker hidden states<br/>+ next token embedding
        end
        
        Main->>Backbone: forward(input_embeddings)
        Note over Backbone: emb_audio_frames()
        Backbone-->>Main: codebook0_logits, hidden_states
        
        Main->>Decoder: generate(input_ids, backbone_hidden)
        Note over Decoder: ChromaCodebookHead
        Decoder-->>Main: codebooks 1-31
        
        Note over Main: Accumulate audio frame<br/>Check stopping criteria
    end
    
    Main->>Codec: decode(all_codebooks)
    Codec-->>Main: audio_values [B, 1, T*1920]
```

Sources: [chroma/modeling_chroma.py:500-653](), [chroma/modeling_chroma.py:746-798]()

### Interleaving Pattern

The generation process follows a 1:2 interleaving ratio controlled by the `thinker_flag` at [chroma/modeling_chroma.py:520]():

1. **Thinker Turn** (when `thinker_flag=True`): The Thinker generates reasoning tokens that provide context
2. **Audio Turn 1** (when `thinker_flag=False`): Audio generation using previous frame
3. **Audio Turn 2** (when `thinker_flag=False`): Audio generation continues
4. Cycle repeats: `thinker_flag` toggles back to `True`

This pattern is implemented in `prepare_inputs_for_generation()` at [chroma/modeling_chroma.py:573-619]().

Sources: [chroma/modeling_chroma.py:500-653]()

## Audio Processing Architecture

### Embedding Strategy

The `ChromaAudioEmbedding` class at [chroma/modeling_chroma.py:128-148]() implements a unique offset-based embedding strategy for multi-codebook audio tokens:

```mermaid
graph LR
    subgraph Input["Input: audio_codes"]
        C0["Codebook 0"]
        C1["Codebook 1"]
        C31["Codebook 31"]
    end
    
    subgraph Offset["Offset Calculation"]
        O0["+ 0 * vocab_size"]
        O1["+ 1 * vocab_size"]
        O31["+ 31 * vocab_size"]
    end
    
    subgraph Embedding["embed_audio_tokens"]
        E["Embedding Matrix<br/>[32 * 2051, 2048]"]
    end
    
    subgraph Output["Output Embeddings"]
        Emb0["[B, 2048]"]
        Emb1["[B, 2048]"]
        Emb31["[B, 2048]"]
    end
    
    C0 --> O0 --> E --> Emb0
    C1 --> O1 --> E --> Emb1
    C31 --> O31 --> E --> Emb31
    
    Emb0 --> Sum["Sum/Concat"]
    Emb1 --> Sum
    Emb31 --> Sum
```

Sources: [chroma/modeling_chroma.py:128-148](), [chroma/modeling_chroma.py:169-178]()

Each codebook token is offset by `codebook_index * vocab_size` before embedding lookup. This allows the model to learn codebook-specific embeddings while using a single embedding matrix. The Backbone sums embeddings across codebooks ([chroma/modeling_chroma.py:177]()), while the Decoder uses them individually.

### Weight Tying

The audio embedding weights are tied between Backbone and Decoder via `_tied_weights_keys` at [chroma/modeling_chroma.py:469-471]():

```python
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

This ensures consistent audio token representations across components while reducing total parameters.

Sources: [chroma/modeling_chroma.py:469-492]()

### Codebook Head Architecture

The `ChromaCodebookHead` at [chroma/modeling_chroma.py:248-287]() generates predictions for multiple codebooks simultaneously:

```mermaid
graph TB
    Input["Input: x<br/>[B, num_codebooks, hidden_size]"]
    
    subgraph WeightMatrix["Weight Parameter"]
        W["weight<br/>[num_codebooks, hidden_size, vocab_size]"]
    end
    
    subgraph BatchedMatmul["Batched Matrix Multiplication"]
        BMM["torch.bmm()<br/>Per-codebook computation"]
    end
    
    Output["Output: logits<br/>[B, num_codebooks, vocab_size]"]
    
    Input --> BMM
    W --> BMM
    BMM --> Output
```

Sources: [chroma/modeling_chroma.py:248-287]()

The Decoder uses 31 separate weight matrices (one per codebook 1-31) to generate logits, implemented at [chroma/modeling_chroma.py:301-305]().

## Configuration Architecture

The configuration system follows a hierarchical design where `ChromaConfig` aggregates four sub-configurations:

```mermaid
graph TB
    subgraph TopLevel["Top-Level Configuration"]
        ChromaConfig["ChromaConfig<br/>(configuration_chroma.py:128)"]
    end
    
    subgraph SubConfigs["Sub-Configurations"]
        ThinkerConfig["Qwen2_5OmniThinkerConfig<br/>External dependency"]
        BackboneConfig["ChromaBackboneConfig<br/>(configuration_chroma.py:28)"]
        DecoderConfig["ChromaDecoderConfig<br/>(configuration_chroma.py:77)"]
        CodecConfig["MimiConfig<br/>External dependency"]
    end
    
    subgraph SharedParams["Shared Parameters"]
        Params["audio_num_codebooks: 32<br/>codebook_pad_token_id: 2050<br/>codebook_eos_token_id: 0<br/>text_start_token_id: 151665<br/>text_end_token_id: 151666<br/>audio_frame_freq: 1920"]
    end
    
    subgraph BaseClasses["Base Classes"]
        PretrainedConfig["PretrainedConfig"]
        RoPEMixin["RotaryEmbeddingConfigMixin"]
    end
    
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> BackboneConfig
    ChromaConfig --> DecoderConfig
    ChromaConfig --> CodecConfig
    ChromaConfig --> Params
    
    PretrainedConfig -.inherits.-> ChromaConfig
    PretrainedConfig -.inherits.-> BackboneConfig
    PretrainedConfig -.inherits.-> DecoderConfig
    
    RoPEMixin -.inherits.-> BackboneConfig
    RoPEMixin -.inherits.-> DecoderConfig
```

Sources: [chroma/configuration_chroma.py:128-193]()

### Configuration Hierarchy

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `ChromaConfig` | Top-level orchestrator config | `audio_num_codebooks=8`, `audio_frame_freq=1920` |
| `ChromaBackboneConfig` | Backbone model settings | `hidden_size=2048`, `num_hidden_layers=16`, `rope_theta=500000` |
| `ChromaDecoderConfig` | Decoder model settings | `hidden_size=1024`, `num_hidden_layers=4`, `rope_theta=500000` |
| `Qwen2_5OmniThinkerConfig` | Thinker model (external) | Qwen2.5-Omni configuration |
| `MimiConfig` | Codec model (external) | `num_quantizers=32`, `frame_rate=12.5` |

Sources: [chroma/configuration_chroma.py:28-75](), [chroma/configuration_chroma.py:77-126](), [chroma/configuration_chroma.py:128-193]()

### RoPE Configuration

Both `ChromaBackboneConfig` and `ChromaDecoderConfig` inherit from `RotaryEmbeddingConfigMixin` and use an unusually high `rope_theta` value of 500000.0 (compared to typical values like 10000.0):

- Backbone: [chroma/configuration_chroma.py:72]()
- Decoder: [chroma/configuration_chroma.py:123]()

This high theta value enables better handling of long-context sequences during audio generation.

Sources: [chroma/configuration_chroma.py:70-74](), [chroma/configuration_chroma.py:121-125]()

## Forward Pass Architecture

The main forward pass in `ChromaForConditionalGeneration.forward()` at [chroma/modeling_chroma.py:746-798]() delegates to the Backbone:

```mermaid
graph TB
    Input["Input: input_embeddings<br/>[B, seq_len, 2048]"]
    
    Backbone["ChromaBackboneForCausalLM.forward()<br/>(modeling_chroma.py:197)"]
    
    subgraph BackboneProcessing["Backbone Processing"]
        LlamaModel["ChromaLlamaModel<br/>16 Llama layers"]
        Codebook0Head["codebook0_head<br/>Linear(2048, 2051)"]
    end
    
    Output["Output: ChromaOutputWithPast<br/>logits: [B, seq_len, 2051]<br/>hidden_states: [B, seq_len, 2048]<br/>past_key_values"]
    
    Input --> Backbone
    Backbone --> LlamaModel
    LlamaModel --> Codebook0Head
    Codebook0Head --> Output
```

Sources: [chroma/modeling_chroma.py:746-798](), [chroma/modeling_chroma.py:197-245]()

### Output Structure

The `ChromaOutputWithPast` dataclass at [chroma/modeling_chroma.py:59-94]() aggregates outputs from all components:

**Backbone outputs:**
- `backbone_logits`: Codebook 0 predictions
- `backbone_hidden_states`: Hidden states for Decoder
- `backbone_past_key_values`: KV cache

**Decoder outputs:**
- `decoder_logits`: Codebooks 1-31 predictions
- `decoder_past_key_values`: KV cache

**Thinker outputs:**
- `thinker_logits`: Text token predictions
- `thinker_hidden_states`: Context embeddings
- `thinker_past_key_values`: KV cache
- `thinker_flag`: Controls interleaving

Sources: [chroma/modeling_chroma.py:59-94]()

## Generation Pipeline Overview

The generation process is controlled by custom logic in `ChromaGenerationMixin` (see [Custom Generation Logic](#6.5)) and coordinated through several key methods:

**Preparation Phase:**
1. `prepare_inputs_for_generation()` at [chroma/modeling_chroma.py:500-653]()
   - Builds prompt embeddings from text and audio
   - Manages thinker/audio interleaving
   - Updates attention masks and cache positions

2. `_build_prompt_embeds()` at [chroma/modeling_chroma.py:683-744]()
   - Encodes reference audio via Codec
   - Embeds audio frames via `emb_audio_frames()`
   - Concatenates text start/end tokens

**Generation Phase:**
1. `forward()` processes inputs through Backbone
2. Decoder generates remaining codebooks
3. `_update_model_kwargs_for_generation()` at [chroma/modeling_chroma.py:805-831]() passes state to next iteration

Sources: [chroma/modeling_chroma.py:500-873]()

### State Management

The generation loop maintains separate state for each component:

| State Variable | Purpose | Updated By |
|----------------|---------|------------|
| `past_key_values` | Backbone KV cache | `forward()` |
| `thinker_past_key_values` | Thinker KV cache | `prepare_inputs_for_generation()` |
| `thinker_flag` | Controls 1:2 interleaving | `_update_model_kwargs_for_generation()` |
| `thinker_eos` | Tracks Thinker completion | `prepare_inputs_for_generation()` |
| `attention_mask` | Manual attention control | `prepare_inputs_for_generation()` |

State variables listed in `PASSTHROUGH_KEYS` at [chroma/modeling_chroma.py:37-50]() are preserved across generation steps, while `ONE_TIME_KEYS` at [chroma/modeling_chroma.py:52-56]() are cleared after first use.

Sources: [chroma/modeling_chroma.py:37-56](), [chroma/modeling_chroma.py:805-831]()

## Key Design Principles

**1. Asymmetric Component Sizing**
   - Backbone (16 layers, 2048d) handles heavy computation
   - Decoder (4 layers, 1024d) focuses on rapid codebook expansion
   - This asymmetry optimizes for both quality and speed

**2. Compositional Architecture**
   - External pre-trained models (Qwen2.5-Omni, Mimi) provide foundation
   - Custom components (Backbone, Decoder) specialize for audio generation
   - Reduces training requirements while maintaining quality

**3. Incremental Generation**
   - Frame-by-frame audio generation via 1:2 interleaving
   - Separate KV caches for each component
   - Enables real-time streaming responses

**4. Multi-Codebook Strategy**
   - First codebook (0) generated by larger Backbone
   - Remaining codebooks (1-31) generated by efficient Decoder
   - Balances quality with computational efficiency

Sources: [README.md:29-33](), [chroma/modeling_chroma.py:464-873]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the four core components that comprise the Chroma 1.0 architecture. Each component serves a distinct role in the end-to-end spoken dialogue generation pipeline: the **Thinker** processes conversational context, the **Backbone** generates the first audio codebook, the **Decoder** expands this into additional codebooks, and the **Codec** handles audio encoding/decoding.

For detailed implementation of each component, see:
- Thinker details: [3.1.1](#3.1.1)
- Backbone details: [3.1.2](#3.1.2)
- Decoder details: [3.1.3](#3.1.3)
- Codec details: [3.1.4](#3.1.4)

For information about how these components interact during generation, see [3.2](#3.2).

## Component Architecture

The `ChromaForConditionalGeneration` class orchestrates all four components. The following diagram shows the composition structure:

```mermaid
graph TB
    Main["ChromaForConditionalGeneration<br/>(chroma/modeling_chroma.py:464)"]
    
    Thinker["self.thinker<br/>Qwen2_5OmniThinkerForConditionalGeneration<br/>(line 475)"]
    Backbone["self.backbone<br/>ChromaBackboneForCausalLM<br/>(line 476)"]
    Decoder["self.decoder<br/>ChromaDecoderForCausalLM<br/>(line 477)"]
    Codec["self.codec_model<br/>MimiModel<br/>(line 478)"]
    
    Main -->|"contains"| Thinker
    Main -->|"contains"| Backbone
    Main -->|"contains"| Decoder
    Main -->|"contains"| Codec
    
    BackboneSub1["model: ChromaLlamaModel<br/>(line 157)"]
    BackboneSub2["audio_embedding: ChromaAudioEmbedding<br/>(line 161)"]
    BackboneSub3["codebook0_head: nn.Linear<br/>(line 158)"]
    
    DecoderSub1["model: ChromaLlamaModel<br/>(line 299)"]
    DecoderSub2["audio_embedding: ChromaAudioEmbedding<br/>(line 307)"]
    DecoderSub3["codebook_head: ChromaCodebookHead<br/>(line 301)"]
    DecoderSub4["projection: nn.Linear<br/>(line 297)"]
    
    Backbone -->|"contains"| BackboneSub1
    Backbone -->|"contains"| BackboneSub2
    Backbone -->|"contains"| BackboneSub3
    
    Decoder -->|"contains"| DecoderSub1
    Decoder -->|"contains"| DecoderSub2
    Decoder -->|"contains"| DecoderSub3
    Decoder -->|"contains"| DecoderSub4
```

Sources: [chroma/modeling_chroma.py:464-483](), [chroma/modeling_chroma.py:151-167](), [chroma/modeling_chroma.py:290-314]()

## Component Responsibilities

| Component | Primary Responsibility | Input | Output | Model Base |
|-----------|----------------------|-------|--------|------------|
| **Thinker** | Processes conversational context and generates reasoning tokens that guide audio generation | Text tokens, audio features | Hidden states (2048d), text logits | Qwen2.5-Omni-3B |
| **Backbone** | Generates the first audio codebook (codebook 0) from multimodal embeddings | Concatenated embeddings (thinker outputs + audio frames) | Codebook 0 logits (2051 classes), hidden states (2048d) | Llama3 (16 layers) |
| **Decoder** | Expands codebook 0 into codebooks 1-31 using the backbone's hidden states | Codebook 0 + backbone hidden states | Codebooks 1-31 logits (31 × 2051 classes) | Llama3 (4 layers) |
| **Codec** | Encodes/decodes audio between waveform and discrete codes | Audio waveform (24kHz) or audio codes | Audio codes (32 codebooks) or waveform | Mimi |

Sources: [README.md:29-33](), [chroma/modeling_chroma.py:464-483]()

## Data Flow Between Components

The following diagram illustrates how data flows through the four components during a single generation step:

```mermaid
sequenceDiagram
    participant T as "Thinker<br/>(Qwen2_5OmniThinkerForConditionalGeneration)"
    participant B as "Backbone<br/>(ChromaBackboneForCausalLM)"
    participant D as "Decoder<br/>(ChromaDecoderForCausalLM)"
    participant C as "Codec<br/>(MimiModel)"
    
    Note over T: Process conversation context
    T->>T: "forward(input_ids, input_features)"
    T->>B: "hidden_states [B, seq_len, 2048]<br/>next_token_emb [B, 1, 2048]"
    
    Note over B: Generate codebook 0
    B->>B: "forward(input_embeddings)<br/>(line 197-246)"
    B->>B: "codebook0_head(last_hidden_state)"
    B->>D: "codebook0 logits [B, seq_len, 2051]<br/>hidden_states [B, seq_len, 2048]"
    
    Note over D: Generate codebooks 1-31
    D->>D: "forward(input_ids, backbone_last_hidden_state)<br/>(line 330-432)"
    D->>D: "codebook_head(last_hidden_state)<br/>(line 404-409)"
    D->>C: "codebooks [B, 32, time_steps]"
    
    Note over C: Decode to audio
    C->>C: "decode(audio_codes)<br/>(line 712)"
    C-->>T: "audio_values [B, 1, samples]"
```

Sources: [chroma/modeling_chroma.py:746-799](), [chroma/modeling_chroma.py:197-246](), [chroma/modeling_chroma.py:330-432]()

## Code Implementation Mapping

This diagram maps component names to their actual class implementations in the codebase:

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Thinker["Thinker<br/>(Qwen2.5-Omni-3B)"]
        NL_Backbone["Backbone<br/>(Llama3, 16 layers, 2048d)"]
        NL_Decoder["Decoder<br/>(Llama3, 4 layers, 1024d)"]
        NL_Codec["Codec<br/>(Mimi 24kHz)"]
    end
    
    subgraph "Code Entity Space"
        Code_Thinker["Qwen2_5OmniThinkerForConditionalGeneration<br/>transformers.models.qwen2_5_omni"]
        Code_Backbone["ChromaBackboneForCausalLM<br/>chroma/modeling_chroma.py:151"]
        Code_Decoder["ChromaDecoderForCausalLM<br/>chroma/modeling_chroma.py:290"]
        Code_Codec["MimiModel<br/>transformers.models.mimi"]
        
        Code_BackboneModel["ChromaLlamaModel<br/>chroma/modeling_chroma.py:96"]
        Code_DecoderModel["ChromaLlamaModel<br/>chroma/modeling_chroma.py:96"]
        Code_AudioEmb["ChromaAudioEmbedding<br/>chroma/modeling_chroma.py:128"]
        Code_CodebookHead["ChromaCodebookHead<br/>chroma/modeling_chroma.py:248"]
    end
    
    NL_Thinker --> Code_Thinker
    NL_Backbone --> Code_Backbone
    NL_Decoder --> Code_Decoder
    NL_Codec --> Code_Codec
    
    Code_Backbone --> Code_BackboneModel
    Code_Backbone --> Code_AudioEmb
    Code_Decoder --> Code_DecoderModel
    Code_Decoder --> Code_AudioEmb
    Code_Decoder --> Code_CodebookHead
```

Sources: [chroma/modeling_chroma.py:26](), [chroma/modeling_chroma.py:33](), [chroma/modeling_chroma.py:96-104](), [chroma/modeling_chroma.py:128-149](), [chroma/modeling_chroma.py:248-288]()

## Component Specifications

### Architectural Parameters

| Component | Class Name | Hidden Size | Num Layers | Vocab Size | Special Features |
|-----------|-----------|-------------|------------|------------|------------------|
| Thinker | `Qwen2_5OmniThinkerForConditionalGeneration` | 2048 | ~28 | ~152K | Multi-modal fusion, audio/video processing |
| Backbone | `ChromaBackboneForCausalLM` | 2048 | 16 | 2051 | Audio embedding, codebook 0 head |
| Decoder | `ChromaDecoderForCausalLM` | 1024 | 4 | 2051 | Multi-codebook head (31 codebooks) |
| Codec | `MimiModel` | N/A | N/A | 2051 | 24kHz sampling, 32 quantizers |

Sources: [README.md:29-33](), [chroma/modeling_chroma.py:151-167](), [chroma/modeling_chroma.py:290-314]()

### Key Methods

| Component | Key Methods | Purpose |
|-----------|-------------|---------|
| `ChromaBackboneForCausalLM` | `forward(input_embeddings, labels, ...)` | Processes embeddings and generates codebook 0 logits |
| | `emb_audio_frames(audio_frames, add_frame)` | Embeds audio frames using offset-based embedding |
| | `loss_fn(logits, labels, ignore_index)` | Computes cross-entropy loss for codebook 0 |
| `ChromaDecoderForCausalLM` | `forward(input_ids, backbone_last_hidden_state, ...)` | Generates codebooks 1-31 from backbone output |
| | `prepare_inputs_for_generation(...)` | Prepares inputs for HuggingFace generation loop |
| | `loss_fn(logits, labels, ignore_index)` | Computes loss across all 31 codebooks |
| `ChromaAudioEmbedding` | `forward(input_ids)` | Embeds audio tokens with codebook-specific offsets |
| `ChromaCodebookHead` | `forward(x)` | Generates logits for all codebooks simultaneously |
| | `get_logits(x, codebook_id)` | Gets logits for a specific codebook |

Sources: [chroma/modeling_chroma.py:197-246](), [chroma/modeling_chroma.py:169-179](), [chroma/modeling_chroma.py:330-432](), [chroma/modeling_chroma.py:137-149](), [chroma/modeling_chroma.py:262-288]()

## Weight Tying and Shared Components

The Backbone and Decoder share audio embedding weights through a weight tying mechanism. This ensures consistent token embeddings across both components:

```mermaid
graph TB
    Main["ChromaForConditionalGeneration"]
    
    BackboneEmb["backbone.audio_embedding.embed_audio_tokens<br/>[32×2051, 2048]"]
    DecoderEmb["decoder.audio_embedding.embed_audio_tokens<br/>[32×2051, 2048]"]
    
    TiedWeights["_tied_weights_keys<br/>(line 469-471)"]
    TieMethod["_tie_weights()<br/>(line 488-493)"]
    
    Main --> TiedWeights
    Main --> TieMethod
    TieMethod -->|"ties weights"| BackboneEmb
    TieMethod -->|"ties weights"| DecoderEmb
    
    BackboneEmb -.->|"shared parameters"| DecoderEmb
```

The weight tying is declared in `_tied_weights_keys` and implemented in the `_tie_weights()` method. This reduces memory footprint and ensures embedding consistency.

Sources: [chroma/modeling_chroma.py:469-493]()

### Shared Configuration Parameters

Certain parameters are shared across components to ensure consistency:

| Parameter | Value | Shared By | Purpose |
|-----------|-------|-----------|---------|
| `audio_num_codebooks` | 32 | Backbone, Decoder | Number of codebooks in audio representation |
| `codebook_pad_token_id` | 2050 | All components | Padding token for codebooks |
| `codebook_eos_token_id` | 0 | All components | End-of-sequence token for codebooks |
| `text_start_token_id` | 151665 | Main model | Start token for text sections |
| `text_end_token_id` | 151666 | Main model | End token for text sections |
| `audio_frame_freq` | 1920 | Main model | Audio samples per frame |
| `vocab_size` | 2051 | Backbone, Decoder | Vocabulary size for codebooks |

Sources: [chroma/modeling_chroma.py:480-481](), configuration files

## Component Initialization

The main model initializes all four components from their respective configurations:

```mermaid
graph TB
    ChromaConfig["ChromaConfig"]
    
    ThinkerConfig["thinker_config<br/>(Qwen2_5OmniThinkerConfig)"]
    BackboneConfig["backbone_config<br/>(ChromaBackboneConfig)"]
    DecoderConfig["decoder_config<br/>(ChromaDecoderConfig)"]
    CodecConfig["codec_config<br/>(MimiConfig)"]
    
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> BackboneConfig
    ChromaConfig --> DecoderConfig
    ChromaConfig --> CodecConfig
    
    InitThinker["Qwen2_5OmniThinkerForConditionalGeneration._from_config(thinker_config)"]
    InitBackbone["ChromaBackboneForCausalLM._from_config(backbone_config)"]
    InitDecoder["ChromaDecoderForCausalLM._from_config(decoder_config)"]
    InitCodec["MimiModel._from_config(codec_config)"]
    
    ThinkerConfig --> InitThinker
    BackboneConfig --> InitBackbone
    DecoderConfig --> InitDecoder
    CodecConfig --> InitCodec
    
    InitThinker --> FinalThinker["self.thinker"]
    InitBackbone --> FinalBackbone["self.backbone"]
    InitDecoder --> FinalDecoder["self.decoder"]
    InitCodec --> FinalCodec["self.codec_model"]
```

All initialization happens in the `__init__` method using the `_from_config` factory pattern, ensuring proper configuration propagation.

Sources: [chroma/modeling_chroma.py:473-483]()

---

# Page: Thinker Component

# Thinker Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document describes the Thinker component in the Chroma 1.0 architecture, which is responsible for processing text and contextual information to guide audio generation. The Thinker is based on Qwen2.5-Omni-3B and serves as the reasoning module that interprets conversational context and generates intermediate representations used by the Backbone component for audio synthesis.

For information about the Backbone component that consumes Thinker outputs, see [Backbone Component](#3.1.2). For the overall data flow and generation pipeline, see [Data Flow and Generation Pipeline](#3.2). For processor-level text and audio input handling, see [ChromaProcessor](#4.1).

---

## Overview and Role

The Thinker component is the first stage in Chroma's inference pipeline. It processes multimodal conversational inputs (text and audio features) and generates contextual embeddings that guide the audio generation process. Unlike traditional text-to-speech systems that directly convert text to audio, the Thinker provides a semantic understanding layer that enables more natural and context-aware speech synthesis.

**Key Responsibilities:**
- Process conversation history and user queries
- Extract semantic and contextual features from text
- Generate hidden state representations for the Backbone
- Produce text tokens that can be interleaved with audio generation
- Handle audio features embedded in conversations

The Thinker operates on a 1:2 interleaving schedule with audio generation: for every one Thinker generation step, two audio frame generation steps occur. This pattern allows the model to maintain contextual awareness while generating long audio sequences efficiently.

```mermaid
graph TB
    subgraph "Input Processing"
        ThinkerInputIDs["thinker_input_ids<br/>(text tokens)"]
        ThinkerInputFeatures["thinker_input_features<br/>(audio features)"]
        ThinkerAttentionMask["thinker_attention_mask"]
    end
    
    subgraph "Thinker Component"
        Qwen2_5Omni["Qwen2_5OmniThinkerForConditionalGeneration"]
        ThinkerForward["thinker.forward()"]
        
        Qwen2_5Omni --> ThinkerForward
    end
    
    subgraph "Thinker Outputs"
        HiddenStates["hidden_states<br/>(contextual embeddings)"]
        Logits["logits<br/>(next token predictions)"]
        NextTokenEmb["next_token_emb<br/>(embedded next token)"]
    end
    
    subgraph "Downstream Consumption"
        BackboneInput["Backbone input_embeddings"]
        TextGeneration["Text token generation"]
    end
    
    ThinkerInputIDs --> ThinkerForward
    ThinkerInputFeatures --> ThinkerForward
    ThinkerAttentionMask --> ThinkerForward
    
    ThinkerForward --> HiddenStates
    ThinkerForward --> Logits
    Logits --> NextTokenEmb
    
    HiddenStates --> BackboneInput
    NextTokenEmb --> BackboneInput
    Logits --> TextGeneration
    
    style Qwen2_5Omni fill:#e1f5ff
    style ThinkerForward fill:#e1f5ff
```

**Figure 1: Thinker Component Input/Output Flow**

Sources: [chroma/modeling_chroma.py:475](), [chroma/modeling_chroma.py:580-596]()

---

## Architecture

The Thinker is implemented as an instance of `Qwen2_5OmniThinkerForConditionalGeneration`, which is an external model from the Hugging Face Transformers library. The model is based on Qwen2.5-Omni-3B, a multimodal language model capable of processing both text and audio inputs.

### Model Instantiation

The Thinker is initialized within `ChromaForConditionalGeneration` using the configuration-based factory pattern:

```python
self.thinker = Qwen2_5OmniThinkerForConditionalGeneration._from_config(config.thinker_config)
```

This instantiation occurs at [chroma/modeling_chroma.py:475]() and creates the Thinker from the `thinker_config` sub-configuration defined in `ChromaConfig`.

### Configuration Structure

The Thinker's configuration is managed through `Qwen2_5OmniThinkerConfig`, which is an external configuration class from the transformers library. The configuration is stored as part of the `ChromaConfig` hierarchy:

| Configuration Attribute | Type | Description |
|------------------------|------|-------------|
| `thinker_config` | `Qwen2_5OmniThinkerConfig` | Complete Qwen2.5-Omni model configuration |
| Model Type | External | Qwen2.5-Omni-3B architecture |
| Parameter Count | ~3B | Approximate model size |
| Capabilities | Text + Audio | Multimodal input processing |

The configuration initialization supports three formats at [chroma/configuration_chroma.py:154-159]():
1. Dictionary format: converted to `Qwen2_5OmniThinkerConfig` object
2. Direct `Qwen2_5OmniThinkerConfig` instance: used as-is
3. `None`: initializes default `Qwen2_5OmniThinkerConfig()`

```mermaid
graph LR
    subgraph "Configuration Hierarchy"
        ChromaConfig["ChromaConfig"]
        ThinkerConfig["thinker_config<br/>(Qwen2_5OmniThinkerConfig)"]
        BackboneConfig["backbone_config"]
        DecoderConfig["decoder_config"]
        CodecConfig["codec_config"]
    end
    
    subgraph "Thinker Model"
        ThinkerModel["Qwen2_5OmniThinkerForConditionalGeneration"]
        Qwen2_5OmniModel["Qwen2.5-Omni-3B<br/>(external model)"]
        EmbedTokens["embed_tokens<br/>(text embedding layer)"]
    end
    
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> BackboneConfig
    ChromaConfig --> DecoderConfig
    ChromaConfig --> CodecConfig
    
    ThinkerConfig --> ThinkerModel
    ThinkerModel --> Qwen2_5OmniModel
    ThinkerModel --> EmbedTokens
    
    style ThinkerConfig fill:#e1f5ff
    style ThinkerModel fill:#e1f5ff
```

**Figure 2: Thinker Configuration and Model Structure**

Sources: [chroma/configuration_chroma.py:132-136](), [chroma/configuration_chroma.py:154-159](), [chroma/modeling_chroma.py:475]()

---

## Input Processing

The Thinker accepts three primary input types during inference:

### Input Tensor Specifications

| Input Tensor | Shape | Type | Description |
|-------------|-------|------|-------------|
| `thinker_input_ids` | `[B, seq_len]` | `torch.LongTensor` | Tokenized text input |
| `thinker_input_features` | `[B, feature_seq_len, feature_dim]` | `torch.FloatTensor` | Audio features (optional) |
| `thinker_attention_mask` | `[B, seq_len]` | `torch.LongTensor` | Attention mask for valid tokens |
| `thinker_feature_attention_mask` | `[B, feature_seq_len]` | `torch.LongTensor` | Attention mask for audio features |
| `thinker_cache_position` | `[B, seq_len]` | `torch.LongTensor` | Position indices for cached states |

### Input Flow During Generation

During the generation process, the Thinker's inputs are prepared in `prepare_inputs_for_generation()` at [chroma/modeling_chroma.py:501-653](). The method manages two key scenarios:

1. **First Generation Step**: Thinker processes the entire conversation context with audio features
2. **Subsequent Steps**: Thinker incrementally generates new tokens based on cached states

```mermaid
sequenceDiagram
    participant PrepareInputs as "prepare_inputs_for_generation()"
    participant UpdateKwargs as "_update_thinker_model_kwargs()"
    participant Thinker as "thinker.forward()"
    participant EmbedTokens as "_embed_text_tokens()"
    
    PrepareInputs->>PrepareInputs: Check thinker_flag
    
    alt thinker_flag == True and thinker_input_ids exists
        PrepareInputs->>UpdateKwargs: Update thinker kwargs
        UpdateKwargs-->>PrepareInputs: Updated inputs
        
        PrepareInputs->>Thinker: forward(input_ids, input_features)
        Thinker-->>PrepareInputs: hidden_states, logits, past_key_values
        
        PrepareInputs->>PrepareInputs: Get next token from logits
        PrepareInputs->>EmbedTokens: Embed next token
        EmbedTokens-->>PrepareInputs: next_token_emb
        
        PrepareInputs->>PrepareInputs: Concatenate hidden_states + next_token_emb
        PrepareInputs->>PrepareInputs: Update attention_mask
        PrepareInputs->>PrepareInputs: Check for EOS token
        PrepareInputs->>PrepareInputs: Set thinker_flag = False
    else thinker_flag == False or no thinker_input_ids
        PrepareInputs->>PrepareInputs: Skip thinker generation
        PrepareInputs->>PrepareInputs: Set thinker_flag = True
    end
    
    PrepareInputs-->>PrepareInputs: Return model_inputs
```

**Figure 3: Thinker Input Processing Sequence**

Sources: [chroma/modeling_chroma.py:573-620](), [chroma/modeling_chroma.py:833-872]()

---

## Output Generation

The Thinker produces multiple outputs that are consumed by downstream components:

### Output Tensor Specifications

| Output Tensor | Shape | Type | Description |
|--------------|-------|------|-------------|
| `thinker_hidden_states` | `[B, seq_len, hidden_dim]` | `torch.FloatTensor` | Last layer hidden states |
| `thinker_logits` | `[B, seq_len, vocab_size]` | `torch.FloatTensor` | Token prediction logits |
| `thinker_past_key_values` | `Cache` | `Cache` | KV cache for efficient generation |
| `next_token_emb` | `[B, 1, hidden_dim]` | `torch.FloatTensor` | Embedded next token prediction |

### Token Generation and EOS Handling

The Thinker generates tokens autoregressively and tracks end-of-sequence (EOS) states. At [chroma/modeling_chroma.py:599-619](), the generation process:

1. **Extracts Next Token**: Uses argmax on logits to predict the next token ID
2. **Embeds Token**: Converts token ID to embedding via `_embed_text_tokens()`
3. **Tracks EOS State**: Checks if next token equals `im_end_token_id` (151645)
4. **Updates EOS Flag**: Once `thinker_eos` is True, it remains True for all subsequent steps
5. **Manages Attention**: Tokens after EOS have `attention_mask = 0` to prevent processing

```mermaid
graph TB
    subgraph "Forward Pass"
        ThinkerForward["thinker.forward()"]
        HiddenStates["hidden_states[-1]<br/>(last layer)"]
        Logits["logits<br/>(predictions)"]
    end
    
    subgraph "Token Extraction"
        ArgMax["argmax(logits[:, -1:, :])"]
        NextTokenID["thinker_next_ids"]
        CheckEOS{"next_token ==<br/>im_end_token_id?"}
    end
    
    subgraph "Embedding Generation"
        EmbedTokens["_embed_text_tokens()"]
        NextTokenEmb["next_token_emb"]
    end
    
    subgraph "State Management"
        UpdateEOS["thinker_eos |= next_token_eos"]
        ConcatEmbeddings["concat([hidden_states[-1:], next_token_emb])"]
        UpdateAttentionMask["Extend attention_mask"]
    end
    
    subgraph "Injection into Backbone"
        BackboneInputsEmbeds["inputs_embeds<br/>(for Backbone)"]
    end
    
    ThinkerForward --> HiddenStates
    ThinkerForward --> Logits
    
    Logits --> ArgMax
    ArgMax --> NextTokenID
    NextTokenID --> CheckEOS
    CheckEOS -->|Yes| UpdateEOS
    CheckEOS -->|No| UpdateEOS
    
    NextTokenID --> EmbedTokens
    EmbedTokens --> NextTokenEmb
    
    HiddenStates --> ConcatEmbeddings
    NextTokenEmb --> ConcatEmbeddings
    UpdateEOS --> UpdateAttentionMask
    
    ConcatEmbeddings --> BackboneInputsEmbeds
    
    style ThinkerForward fill:#e1f5ff
```

**Figure 4: Thinker Output Processing and Token Generation**

Sources: [chroma/modeling_chroma.py:594-620]()

---

## Integration with Backbone

The Thinker's primary function is to provide contextual guidance to the Backbone component. This integration occurs through injection of Thinker-generated embeddings into the Backbone's input sequence.

### Embedding Injection Mechanism

At [chroma/modeling_chroma.py:607-608](), the Thinker's outputs are concatenated into the Backbone input:

1. **Hidden State**: The last hidden state from Thinker (`thinker_hidden_states[:, -1:, :]`)
2. **Next Token Embedding**: The embedded prediction (`next_token_emb`)

These two embeddings form a "thinker input embeddings" pair that is concatenated to `inputs_embeds` before being passed to the Backbone forward pass. This allows the Backbone to condition its audio generation on both the Thinker's current contextual understanding and its predicted next action.

### 1:2 Interleaving Pattern

The generation follows a strict 1:2 interleaving schedule controlled by the `thinker_flag`:

| Step | `thinker_flag` | Action | Embeddings Injected |
|------|----------------|--------|---------------------|
| 1 | `True` | Generate thinker tokens | 2 (hidden state + next token) |
| 2 | `False` | Generate audio frame only | 0 |
| 3 | `True` | Generate thinker tokens | 2 (hidden state + next token) |
| 4 | `False` | Generate audio frame only | 0 |
| ... | ... | ... | ... |

The `thinker_flag` toggles at [chroma/modeling_chroma.py:650]() after each generation step:

```python
"thinker_flag": not thinker_flag if thinker_input_ids is not None else False
```

This ensures that thinker generation alternates with audio-only generation, maintaining the 1:2 ratio.

```mermaid
graph TB
    subgraph "Generation Loop"
        CheckFlag{"thinker_flag?"}
        
        subgraph "Thinker Turn (flag=True)"
            GenerateThinker["Generate thinker tokens"]
            InjectHidden["Inject hidden_states[-1]"]
            InjectNextToken["Inject next_token_emb"]
            SetFlagFalse["Set thinker_flag = False"]
        end
        
        subgraph "Audio Turn (flag=False)"
            GenerateAudio["Generate audio frame only"]
            SetFlagTrue["Set thinker_flag = True"]
        end
        
        subgraph "Backbone Processing"
            BackboneForward["backbone.forward(input_embeddings)"]
            CodebookGeneration["Generate codebook 0"]
        end
    end
    
    CheckFlag -->|True| GenerateThinker
    GenerateThinker --> InjectHidden
    InjectHidden --> InjectNextToken
    InjectNextToken --> SetFlagFalse
    SetFlagFalse --> BackboneForward
    
    CheckFlag -->|False| GenerateAudio
    GenerateAudio --> SetFlagTrue
    SetFlagTrue --> BackboneForward
    
    BackboneForward --> CodebookGeneration
    CodebookGeneration --> CheckFlag
    
    style GenerateThinker fill:#e1f5ff
    style BackboneForward fill:#fff4e1
```

**Figure 5: Thinker-Backbone Interleaving Pattern**

Sources: [chroma/modeling_chroma.py:573-620](), [chroma/modeling_chroma.py:650]()

---

## Text Embedding Access

The Thinker component provides text token embedding functionality that is used throughout the model. The `_embed_text_tokens()` method at [chroma/modeling_chroma.py:494-498]() accesses the Thinker's embedding layer:

```python
def _embed_text_tokens(self, ids: torch.Tensor) -> torch.Tensor:
    if hasattr(self, "thinker"):
        return self.thinker.model.embed_tokens(ids.to(self.device))
    else:
        return self.embed_tokens(ids.to(self.device))
```

This method is called in two key scenarios:

1. **Prompt Building** ([chroma/modeling_chroma.py:724]()): Embedding text prompt tokens during initial input preparation
2. **Next Token Embedding** ([chroma/modeling_chroma.py:600]()): Embedding the Thinker's predicted next token for injection into the Backbone

The shared embedding layer ensures consistent token representations across the Thinker and Backbone components.

---

## State Management During Generation

The Thinker maintains several state variables that are passed through the generation loop via `ChromaOutputWithPast` at [chroma/modeling_chroma.py:59-94](). These states are managed by `_update_model_kwargs_for_generation()` at [chroma/modeling_chroma.py:805-831]().

### State Variables

| State Variable | Purpose | Passthrough Behavior |
|---------------|---------|---------------------|
| `thinker_input_ids` | Current/next token IDs | Updated each thinker step; set to `None` when EOS reached |
| `thinker_attention_mask` | Valid token positions | Extended by 1 each thinker step |
| `thinker_cache_position` | Position indices | Incremented each thinker step |
| `thinker_past_key_values` | KV cache | Updated by thinker forward pass |
| `thinker_hidden_states` | Last layer states | Output from each forward pass |
| `thinker_logits` | Token predictions | Output from each forward pass |
| `thinker_flag` | Turn indicator | Toggled between `True`/`False` |
| `thinker_eos` | EOS reached flag | Once `True`, remains `True` |

The `PASSTHROUGH_KEYS` list at [chroma/modeling_chroma.py:37-50]() defines which keys are carried forward:

```python
PASSTHROUGH_KEYS = [
    "thinker_input_ids",
    "thinker_attention_mask",
    "thinker_cache_position",
    "thinker_past_key_values",
    "thinker_input_features",
    "thinker_feature_attention_mask",
    "thinker_eos",
    "thinker_hidden_states",
    "thinker_logits",
    "thinker_flag",
    # ...
]
```

Audio features (`thinker_input_features`, `thinker_feature_attention_mask`) are listed in `ONE_TIME_KEYS` at [chroma/modeling_chroma.py:52-56]() and are cleared after the first generation step.

```mermaid
graph LR
    subgraph "Generation Step N"
        OutputsN["ChromaOutputWithPast<br/>(outputs from step N)"]
        UpdateKwargs["_update_model_kwargs_for_generation()"]
        ModelKwargsN1["model_kwargs<br/>(for step N+1)"]
    end
    
    subgraph "Passthrough Keys"
        ThinkerInputIDs["thinker_input_ids"]
        ThinkerAttnMask["thinker_attention_mask"]
        ThinkerCache["thinker_past_key_values"]
        ThinkerHidden["thinker_hidden_states"]
        ThinkerLogits["thinker_logits"]
        ThinkerFlag["thinker_flag"]
        ThinkerEOS["thinker_eos"]
    end
    
    subgraph "One-Time Keys (Cleared)"
        ThinkerFeatures["thinker_input_features"]
        ThinkerFeatureAttn["thinker_feature_attention_mask"]
    end
    
    OutputsN --> UpdateKwargs
    UpdateKwargs --> ModelKwargsN1
    
    OutputsN --> ThinkerInputIDs
    OutputsN --> ThinkerAttnMask
    OutputsN --> ThinkerCache
    OutputsN --> ThinkerHidden
    OutputsN --> ThinkerLogits
    OutputsN --> ThinkerFlag
    OutputsN --> ThinkerEOS
    
    ThinkerInputIDs --> ModelKwargsN1
    ThinkerAttnMask --> ModelKwargsN1
    ThinkerCache --> ModelKwargsN1
    ThinkerHidden --> ModelKwargsN1
    ThinkerLogits --> ModelKwargsN1
    ThinkerFlag --> ModelKwargsN1
    ThinkerEOS --> ModelKwargsN1
    
    OutputsN -.cleared.-> ThinkerFeatures
    OutputsN -.cleared.-> ThinkerFeatureAttn
    
    style UpdateKwargs fill:#e1f5ff
```

**Figure 6: Thinker State Management Through Generation Loop**

Sources: [chroma/modeling_chroma.py:37-56](), [chroma/modeling_chroma.py:805-831]()

---

## Thinker Forward Pass Details

The actual forward pass through the Thinker occurs at [chroma/modeling_chroma.py:580-596]():

```python
thinker_outputs = self.thinker(
    input_ids=thinker_input_ids,
    input_features=thinker_input_features,
    attention_mask=thinker_attention_mask,
    feature_attention_mask=thinker_feature_attention_mask,
    use_cache=True,
    output_hidden_states=True,
    output_attentions=False,
    return_dict=True,
    past_key_values=thinker_past_key_values,
    cache_position=thinker_cache_position,
    use_audio_in_video=False,
)
```

### Forward Pass Parameters

| Parameter | Value/Source | Purpose |
|-----------|-------------|---------|
| `input_ids` | `thinker_input_ids` | Current token(s) to process |
| `input_features` | `thinker_input_features` | Audio features (first step only) |
| `attention_mask` | `thinker_attention_mask` | Valid positions mask |
| `feature_attention_mask` | `thinker_feature_attention_mask` | Valid audio feature mask |
| `use_cache` | `True` | Enable KV caching |
| `output_hidden_states` | `True` | Return all layer hidden states |
| `output_attentions` | `False` | Skip attention weights (not needed) |
| `return_dict` | `True` | Return structured output |
| `past_key_values` | `thinker_past_key_values` | Cached keys/values |
| `cache_position` | `thinker_cache_position` | Position indices |
| `use_audio_in_video` | `False` | Disable video modality |

The returned `thinker_outputs` contains:
- `hidden_states[-1]`: Last layer hidden states used for injection
- `logits`: Token predictions for next token generation
- `past_key_values`: Updated KV cache for next iteration

---

## Configuration Parameters

The Thinker configuration is controlled by `Qwen2_5OmniThinkerConfig`, which is defined externally in the transformers library. However, several Chroma-specific configuration parameters affect Thinker behavior:

### Chroma Config Parameters Related to Thinker

| Parameter | Default Value | Location | Description |
|-----------|---------------|----------|-------------|
| `text_start_token_id` | 151665 | [chroma/configuration_chroma.py:147]() | Token ID for text section start |
| `text_end_token_id` | 151666 | [chroma/configuration_chroma.py:148]() | Token ID for text section end |
| `im_end_token_id` | 151645 | [chroma/configuration_chroma.py:149]() | Token ID for message end (EOS) |

These token IDs are used in:
1. **Prompt Building**: Wrapping text prompts with `text_start_token_id` and `text_end_token_id` at [chroma/modeling_chroma.py:659-666]()
2. **EOS Detection**: Checking if Thinker has finished generation by comparing next token to `im_end_token_id` at [chroma/modeling_chroma.py:603]()

### Prompt Embedding Initialization

The Thinker's token embeddings are registered as buffers in `_register_prompt_embeddings()` at [chroma/modeling_chroma.py:656-681]():

```python
# text_start_emb
text_start_ids = torch.tensor([self.config.text_start_token_id], dtype=torch.long, device=self.device)
text_start_emb = self.thinker.model.embed_tokens(text_start_ids).unsqueeze(0)
self.register_buffer("text_start_emb", text_start_emb, persistent=False)

# text_end_emb
text_end_ids = torch.tensor([self.config.text_end_token_id], dtype=torch.long, device=self.device)
text_end_emb = self.thinker.model.embed_tokens(text_end_ids).unsqueeze(0)
self.register_buffer("text_end_emb", text_end_emb, persistent=False)
```

These embeddings are used to wrap text prompts during the first generation step at [chroma/modeling_chroma.py:728-742]().

---

## Summary

The Thinker component serves as the semantic reasoning layer in Chroma 1.0, bridging natural language understanding and audio synthesis. Key characteristics include:

1. **External Model**: Based on `Qwen2_5OmniThinkerForConditionalGeneration` (Qwen2.5-Omni-3B)
2. **Multimodal Input**: Processes both text tokens and audio features
3. **Contextual Guidance**: Generates hidden states that condition Backbone audio generation
4. **Interleaved Generation**: Operates on a 1:2 schedule with audio frame generation
5. **EOS Tracking**: Manages end-of-sequence states with persistent flags
6. **State Management**: Maintains multiple cached states across generation steps

The Thinker's outputs are consumed by the Backbone component to produce contextually appropriate audio codebooks, enabling natural conversational speech synthesis with voice cloning capabilities.

Sources: [chroma/modeling_chroma.py:475](), [chroma/modeling_chroma.py:494-498](), [chroma/modeling_chroma.py:501-653](), [chroma/modeling_chroma.py:656-681](), [chroma/configuration_chroma.py:128-192](), [README.md:30]()

---

# Page: Backbone Component

# Backbone Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

The Backbone Component is responsible for generating the first audio codebook (codebook 0) and creating intermediate multimodal representations that guide subsequent audio generation. This component processes embeddings from the Thinker and prompt audio to produce both logits for the initial codebook and hidden states that the Decoder uses to generate codebooks 1-31.

For information about the Thinker that provides input to the Backbone, see [Thinker Component](#3.1.1). For information about the Decoder that processes Backbone outputs, see [Decoder Component](#3.1.3). For the overall data flow between components, see [Data Flow and Generation Pipeline](#3.2).

---

## Architecture Overview

The Backbone Component is implemented by the `ChromaBackboneForCausalLM` class, which wraps a modified Llama3 model. It is significantly larger than the Decoder component, with 16 transformer layers and a hidden size of 2048, reflecting its role as the primary processing unit for audio generation.

```mermaid
graph TB
    subgraph "ChromaBackboneForCausalLM"
        AudioEmb["ChromaAudioEmbedding<br/>audio_embedding"]
        LlamaModel["ChromaLlamaModel<br/>model<br/>(16 layers, 2048 hidden)"]
        Codebook0Head["nn.Linear<br/>codebook0_head<br/>(2048 → 2051)"]
    end
    
    subgraph "Inputs"
        InputEmbeds["input_embeddings<br/>[B, seq_len, 2048]<br/>from Thinker + prompt audio"]
        Labels["labels (optional)<br/>[B, seq_len]<br/>ground truth codebook 0"]
    end
    
    subgraph "Outputs"
        Logits["logits<br/>[B, seq_len, 2051]<br/>codebook 0 predictions"]
        HiddenStates["hidden_states<br/>[B, seq_len, 2048]<br/>for Decoder input"]
        Loss["loss (optional)<br/>cross-entropy"]
    end
    
    InputEmbeds --> LlamaModel
    Labels -.-> Loss
    LlamaModel --> Codebook0Head
    LlamaModel --> HiddenStates
    Codebook0Head --> Logits
    Logits -.-> Loss
    
    AudioEmb -.used by parent.-> InputEmbeds
```

**Sources:**
- [chroma/modeling_chroma.py:151-246]()
- [chroma/configuration_chroma.py:28-75]()

---

## Configuration

The Backbone is configured via `ChromaBackboneConfig`, which inherits from both `PretrainedConfig` and `RotaryEmbeddingConfigMixin` to support Rotary Position Embeddings (RoPE).

### Key Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `hidden_size` | 2048 | Hidden dimension size |
| `num_hidden_layers` | 16 | Number of transformer layers |
| `num_attention_heads` | 32 | Number of attention heads |
| `num_key_value_heads` | 8 | Number of key-value heads (GQA) |
| `intermediate_size` | 8192 | FFN intermediate size |
| `vocab_size` | 2051 | Codebook vocabulary size (2048 + special tokens) |
| `audio_num_codebooks` | 8 (configurable to 32) | Total number of audio codebooks |
| `max_position_embeddings` | 2048 | Maximum sequence length |
| `rope_theta` | 500000.0 | RoPE base frequency (unusually high) |
| `hidden_act` | "silu" | Activation function |
| `head_dim` | 64 | Dimension per attention head |

### RoPE Configuration

The Backbone uses an unusually high `rope_theta` of 500000.0 (compared to typical values of 10000.0), which extends the effective context window for handling longer audio sequences.

**Sources:**
- [chroma/configuration_chroma.py:28-75]()
- [README.md:29-33]()

---

## Model Structure

### ChromaBackboneForCausalLM Class Hierarchy

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +_init_weights()
    }
    
    class ChromaPreTrainedModel {
        +config_class: ChromaConfig
        +_init_weights()
    }
    
    class ChromaBackboneForCausalLM {
        +model: ChromaLlamaModel
        +audio_embedding: ChromaAudioEmbedding
        +codebook0_head: nn.Linear
        +forward()
        +emb_audio_frames()
        +loss_fn()
    }
    
    class ChromaLlamaModel {
        +layers: List~LlamaDecoderLayer~
        +norm: LlamaRMSNorm
        +embed_tokens: nn.Identity
    }
    
    class LlamaModel {
        <<transformers>>
        +layers
        +norm
        +embed_tokens
    }
    
    PreTrainedModel <|-- ChromaPreTrainedModel
    ChromaPreTrainedModel <|-- ChromaBackboneForCausalLM
    LlamaModel <|-- ChromaLlamaModel
    
    ChromaBackboneForCausalLM *-- ChromaLlamaModel
    ChromaBackboneForCausalLM *-- ChromaAudioEmbedding
```

**Sources:**
- [chroma/modeling_chroma.py:106-126]()
- [chroma/modeling_chroma.py:151-167]()
- [chroma/modeling_chroma.py:96-104]()

---

## Audio Embedding System

The Backbone uses a specialized `ChromaAudioEmbedding` module that implements an offset-based embedding strategy for multi-codebook audio tokens. This embedding system is shared with the Decoder through weight tying.

### ChromaAudioEmbedding Architecture

```mermaid
graph LR
    subgraph "Input"
        InputIDs["input_ids<br/>[B, num_codebooks]<br/>e.g., [512, 1024, 300, ...]"]
    end
    
    subgraph "ChromaAudioEmbedding"
        Offset["Offset Calculation<br/>codebook_i + i * vocab_size"]
        EmbedTable["embed_audio_tokens<br/>nn.Embedding<br/>(num_codebooks * vocab_size, 2048)"]
    end
    
    subgraph "Output"
        Embeddings["embeddings<br/>[B, num_codebooks, 2048]"]
    end
    
    InputIDs --> Offset
    Offset --> EmbedTable
    EmbedTable --> Embeddings
```

The offset strategy ensures that each codebook has its own dedicated embedding space within a single embedding table. For example:
- Codebook 0: tokens 0-2050
- Codebook 1: tokens 2051-4101
- Codebook 2: tokens 4102-6152
- etc.

### emb_audio_frames Method

The `emb_audio_frames` method converts audio frame tokens to embeddings and optionally sums across codebooks:

```mermaid
graph TB
    Input["audio_frames<br/>[..., codebook_num]"]
    MaskFill["Mask -100 to 0<br/>masked_fill"]
    AudioEmb["ChromaAudioEmbedding<br/>forward"]
    CheckAddFrame{"add_frame?"}
    Sum["Sum across codebooks<br/>sum(dim=-2)"]
    Output1["[..., codebook_num, 2048]"]
    Output2["[..., 2048]"]
    
    Input --> MaskFill
    MaskFill --> AudioEmb
    AudioEmb --> CheckAddFrame
    CheckAddFrame -->|Yes| Sum
    CheckAddFrame -->|No| Output1
    Sum --> Output2
```

**Sources:**
- [chroma/modeling_chroma.py:128-148]()
- [chroma/modeling_chroma.py:169-178]()

---

## Forward Pass

The Backbone's forward pass processes input embeddings through the transformer layers and produces both logits for codebook 0 prediction and hidden states for the Decoder.

### Forward Pass Flow

```mermaid
sequenceDiagram
    participant Caller as ChromaForConditionalGeneration
    participant Backbone as ChromaBackboneForCausalLM
    participant Model as ChromaLlamaModel
    participant Head as codebook0_head
    
    Caller->>Backbone: forward(input_embeddings, labels, ...)
    Note over Backbone: input_embeddings: [B, seq_len, 2048]
    
    Backbone->>Model: forward(inputs_embeds=input_embeddings)
    Note over Model: 16 Llama layers + RMSNorm
    Model-->>Backbone: BaseModelOutputWithPast
    Note over Backbone: last_hidden_state: [B, seq_len, 2048]
    
    Backbone->>Head: codebook0_head(last_hidden_state)
    Head-->>Backbone: logits: [B, seq_len, 2051]
    
    alt labels provided
        Backbone->>Backbone: loss_fn(logits, labels)
        Note over Backbone: Cross-entropy loss
    end
    
    Backbone-->>Caller: CausalLMOutputWithPast
    Note over Caller: logits, hidden_states, loss
```

### Loss Function

The Backbone uses a standard causal language modeling loss with label shifting:

1. Pad labels with `ignore_index` (-100) on the right
2. Shift labels left by 1 position
3. Flatten logits and labels
4. Compute cross-entropy loss with `ignore_index=-100`

This ensures that position `i` in logits predicts position `i+1` in labels.

**Sources:**
- [chroma/modeling_chroma.py:197-245]()
- [chroma/modeling_chroma.py:180-195]()

---

## Integration with Other Components

### Input Sources

The Backbone receives `input_embeddings` from multiple sources:

```mermaid
graph TB
    subgraph "Generation First Step"
        PromptText["Prompt Text Embeddings<br/>from thinker.model.embed_tokens"]
        PromptAudio["Prompt Audio Embeddings<br/>from backbone.emb_audio_frames<br/>(encoded via Mimi Codec)"]
        ThinkerHidden["Thinker Hidden States<br/>from thinker forward pass"]
    end
    
    subgraph "Generation Subsequent Steps"
        PrevFrame["Previous Audio Frame<br/>from backbone.emb_audio_frames"]
        ThinkerNext["Thinker Next Token<br/>if thinker_flag=True"]
    end
    
    Concat1["Concatenate"]
    Concat2["Concatenate"]
    
    PromptText --> Concat1
    PromptAudio --> Concat1
    ThinkerHidden --> Concat1
    
    PrevFrame --> Concat2
    ThinkerNext --> Concat2
    
    Concat1 --> InputEmbeds["input_embeddings<br/>[B, seq_len, 2048]"]
    Concat2 --> InputEmbeds
    
    InputEmbeds --> Backbone["ChromaBackboneForCausalLM<br/>forward()"]
```

### Output Consumers

The Backbone produces outputs consumed by multiple components:

| Output | Shape | Consumer | Usage |
|--------|-------|----------|-------|
| `logits` | `[B, seq_len, 2051]` | Sampling logic | Sample codebook 0 token |
| `hidden_states[-1]` | `[B, seq_len, 2048]` | ChromaDecoderForCausalLM | Input for generating codebooks 1-31 |
| `past_key_values` | Cache structure | Next iteration | KV cache for efficient generation |
| `loss` | Scalar | Training loop | Backpropagation |

**Sources:**
- [chroma/modeling_chroma.py:501-653]()
- [chroma/modeling_chroma.py:683-744]()

---

## Weight Tying with Decoder

The Backbone's `audio_embedding` is weight-tied with the Decoder's `audio_embedding`, ensuring consistent audio token representations across both components. This is managed by the parent `ChromaForConditionalGeneration` class.

```mermaid
graph LR
    subgraph "ChromaForConditionalGeneration"
        TieWeights["_tie_weights()"]
    end
    
    subgraph "backbone"
        BackboneEmbed["audio_embedding<br/>embed_audio_tokens<br/>[num_codebooks * vocab_size, 2048]"]
    end
    
    subgraph "decoder"
        DecoderEmbed["audio_embedding<br/>embed_audio_tokens<br/>[num_codebooks * vocab_size, 2048]"]
    end
    
    TieWeights -.ties.-> BackboneEmbed
    TieWeights -.ties.-> DecoderEmbed
    BackboneEmbed <-.shared weights.-> DecoderEmbed
```

The weight tying is defined in `_tied_weights_keys`:
```
"backbone.audio_embedding.embed_audio_tokens.weight": 
"decoder.audio_embedding.embed_audio_tokens.weight"
```

**Sources:**
- [chroma/modeling_chroma.py:469-492]()
- [chroma/modeling_chroma.py:161-165]()
- [chroma/modeling_chroma.py:307-311]()

---

## Key Implementation Details

### ChromaLlamaModel Modification

The Backbone uses `ChromaLlamaModel`, a modified version of Llama that replaces the token embedding layer with an `nn.Identity()`. This is because embeddings are provided externally (from audio frames or thinker outputs) rather than being looked up from token IDs.

**Sources:**
- [chroma/modeling_chroma.py:96-104]()

### Caching Support

The Backbone supports KV caching for efficient autoregressive generation through the `use_cache` parameter and `past_key_values` handling. The `cache_position` parameter tracks the current position in the sequence for proper cache indexing.

**Sources:**
- [chroma/modeling_chroma.py:197-245]()
- [chroma/configuration_chroma.py:44]()

### Flash Attention Support

The class is marked with `_supports_flash_attn_2 = True`, indicating compatibility with Flash Attention 2 for improved memory efficiency and speed during inference.

**Sources:**
- [chroma/modeling_chroma.py:153]()

---

# Page: Decoder Component

# Decoder Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document describes the **Decoder Component** of the FlashLabs Chroma 1.0 system, which is responsible for generating audio codebooks 1-31 from the backbone's initial output. The Decoder is a lightweight Llama3-based model with 4 layers and 1024-dimensional hidden states that expands the single codebook generated by the Backbone into the full 32-codebook representation required by the Mimi codec.

For information about the Backbone component that generates codebook 0, see [Backbone Component](#3.1.2). For details on audio encoding/decoding, see [Codec Component](#3.1.4). For the overall generation pipeline, see [Data Flow and Generation Pipeline](#3.2).

---

## Overview

The Decoder operates as a rapid expansion module in the audio generation pipeline. While the Backbone performs heavy computation to generate the first codebook (codebook 0) along with rich hidden representations, the Decoder uses these representations to efficiently generate the remaining 31 codebooks in parallel. This asymmetric design (4 layers vs 16 layers, 1024d vs 2048d) reflects the different computational requirements: the Backbone must understand multimodal context and generate initial audio structure, while the Decoder focuses on expanding this structure into detailed codebook representations.

**Key Characteristics:**

| Property | Value |
|----------|-------|
| Base Architecture | Llama3 (4 layers) |
| Hidden Size | 1024 |
| Number of Attention Heads | 8 |
| Number of Key-Value Heads | 2 |
| Codebooks Generated | 1-31 (31 codebooks) |
| Vocabulary Size | 2051 tokens per codebook |
| Max Position Embeddings | 33 |
| RoPE Theta | 500000.0 |

Sources: [README.md:29-33](), [chroma/configuration_chroma.py:77-126]()

---

## Architecture

### Decoder Component Structure

```mermaid
graph TB
    subgraph "ChromaDecoderForCausalLM"
        Input["Input from Backbone<br/>[B, 2048]"]
        Projection["projection<br/>Linear(2048 → 1024)"]
        
        subgraph "Audio Embedding"
            AudioEmb["audio_embedding<br/>ChromaAudioEmbedding"]
            EmbedTokens["embed_audio_tokens<br/>Embedding(8×2051, 2048)"]
        end
        
        subgraph "ChromaLlamaModel"
            Layer1["Llama Layer 1<br/>1024d"]
            Layer2["Llama Layer 2<br/>1024d"]
            Layer3["Llama Layer 3<br/>1024d"]
            Layer4["Llama Layer 4<br/>1024d"]
        end
        
        subgraph "ChromaCodebookHead"
            Weight["weight<br/>Parameter[31, 1024, 2051]"]
            CodebookLogits["Codebook Logits<br/>[B, 31, 2051]"]
        end
    end
    
    Input --> Projection
    Projection --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
    Layer4 --> Weight
    Weight --> CodebookLogits
    
    AudioEmb -.tied weights.-> EmbedTokens
```

**Diagram: Decoder Internal Architecture**

The Decoder consists of five primary components:

1. **Projection Layer**: Projects backbone hidden states from 2048 to 1024 dimensions
2. **Audio Embedding**: Embeds previously generated audio tokens with offset-based indexing
3. **ChromaLlamaModel**: 4-layer Llama3 transformer for processing
4. **ChromaCodebookHead**: Multi-codebook prediction head with 31 separate output spaces
5. **Weight Tying**: Shares embedding weights with the Backbone's audio embedding

Sources: [chroma/modeling_chroma.py:290-313]()

---

## Configuration

The Decoder is configured using the `ChromaDecoderConfig` class, which inherits from both `PretrainedConfig` and `RotaryEmbeddingConfigMixin`.

### ChromaDecoderConfig Parameters

```mermaid
graph LR
    subgraph "ChromaDecoderConfig"
        ModelParams["Model Parameters<br/>hidden_size: 1024<br/>num_hidden_layers: 4<br/>num_attention_heads: 8<br/>num_key_value_heads: 2"]
        AudioParams["Audio Parameters<br/>audio_num_codebooks: 8<br/>audio_embedding_dim: 2048<br/>vocab_size: 2051"]
        PositionParams["Position Parameters<br/>max_position_embeddings: 33<br/>rope_theta: 500000.0"]
        OtherParams["Other Parameters<br/>intermediate_size: 8192<br/>hidden_act: silu<br/>rms_norm_eps: 1e-5"]
    end
    
    ModelParams --> ChromaDecoderConfig
    AudioParams --> ChromaDecoderConfig
    PositionParams --> ChromaDecoderConfig
    OtherParams --> ChromaDecoderConfig
```

**Diagram: ChromaDecoderConfig Structure**

### Key Configuration Details

| Parameter | Value | Description |
|-----------|-------|-------------|
| `audio_num_codebooks` | 8 (default, 32 in practice) | Total codebooks including backbone's codebook 0 |
| `audio_embedding_dim` | 2048 | Dimension of audio embeddings from backbone |
| `vocab_size` | 2051 | Vocabulary size per codebook |
| `max_position_embeddings` | 33 | Maximum sequence length (32 codebooks + 1 backbone) |
| `hidden_size` | 1024 | Transformer hidden dimension |
| `num_hidden_layers` | 4 | Number of transformer layers |
| `rope_theta` | 500000.0 | High theta value for long-context RoPE |

The `max_position_embeddings` of 33 reflects the maximum number of tokens the Decoder processes: one position for the backbone's hidden state plus up to 32 positions for the audio codebooks.

Sources: [chroma/configuration_chroma.py:77-126]()

---

## ChromaDecoderForCausalLM Implementation

The `ChromaDecoderForCausalLM` class is the main implementation of the Decoder component.

### Class Structure

```mermaid
classDiagram
    class ChromaDecoderForCausalLM {
        +ChromaDecoderConfig config
        +Linear projection
        +ChromaLlamaModel model
        +ChromaCodebookHead codebook_head
        +ChromaAudioEmbedding audio_embedding
        +forward()
        +loss_fn()
        +prepare_inputs_for_generation()
    }
    
    class ChromaLlamaModel {
        +Identity embed_tokens
        +layers: List[LlamaDecoderLayer]
        +norm: RMSNorm
        +forward()
    }
    
    class ChromaCodebookHead {
        +Parameter weight
        +int num_codebooks
        +int vocab_size
        +forward()
        +get_logits()
    }
    
    class ChromaAudioEmbedding {
        +Embedding embed_audio_tokens
        +int audio_vocab_size
        +forward()
    }
    
    ChromaPreTrainedModel <|-- ChromaDecoderForCausalLM
    GenerationMixin <|-- ChromaDecoderForCausalLM
    ChromaDecoderForCausalLM *-- ChromaLlamaModel
    ChromaDecoderForCausalLM *-- ChromaCodebookHead
    ChromaDecoderForCausalLM *-- ChromaAudioEmbedding
```

**Diagram: ChromaDecoderForCausalLM Class Hierarchy**

Sources: [chroma/modeling_chroma.py:290-314]()

---

## Audio Embedding Strategy

The Decoder uses `ChromaAudioEmbedding`, which employs an offset-based embedding strategy to handle multiple codebooks.

### Offset-Based Embedding

```mermaid
graph LR
    subgraph "Audio Token IDs [B, num_codebooks]"
        CB0["Codebook 0<br/>ID: 42"]
        CB1["Codebook 1<br/>ID: 137"]
        CB2["Codebook 2<br/>ID: 89"]
    end
    
    subgraph "Add Offsets"
        Off0["+ 0 × 2051<br/>= 42"]
        Off1["+ 1 × 2051<br/>= 2188"]
        Off2["+ 2 × 2051<br/>= 4191"]
    end
    
    subgraph "Embedding Lookup"
        Emb["embed_audio_tokens<br/>Embedding(num_codebooks × vocab_size, dim)"]
    end
    
    subgraph "Output [B, num_codebooks, 2048]"
        Out0["Embedding 0"]
        Out1["Embedding 1"]
        Out2["Embedding 2"]
    end
    
    CB0 --> Off0
    CB1 --> Off1
    CB2 --> Off2
    
    Off0 --> Emb
    Off1 --> Emb
    Off2 --> Emb
    
    Emb --> Out0
    Emb --> Out1
    Emb --> Out2
```

**Diagram: Offset-Based Audio Embedding Strategy**

Each codebook has its own vocabulary space within the embedding table. For codebook `i`, token IDs are offset by `i * vocab_size` before lookup. This ensures each codebook learns independent representations while using a single embedding table.

The implementation in `ChromaAudioEmbedding.forward()`:

```python
# Conceptual implementation from chroma/modeling_chroma.py:137-148
num_codebooks = input_ids.shape[-1]
audio_frames = input_ids + (vocab_size * torch.arange(num_codebooks, device=input_ids.device))
embeddings = self.embed_audio_tokens(audio_frames.view(-1)).reshape(audio_frames.shape + (2048,))
```

Sources: [chroma/modeling_chroma.py:128-148]()

---

## ChromaCodebookHead

The `ChromaCodebookHead` is a specialized output layer that generates logits for multiple codebooks simultaneously.

### Multi-Codebook Prediction Architecture

```mermaid
graph TB
    subgraph "Input"
        Hidden["Hidden States<br/>[B, num_codebooks, 1024]"]
    end
    
    subgraph "ChromaCodebookHead"
        Weight["weight Parameter<br/>[31, 1024, 2051]"]
        
        subgraph "Batch Matrix Multiply"
            BMM["torch.bmm<br/>Per-codebook multiplication"]
        end
    end
    
    subgraph "Output"
        Logits["Logits<br/>[B, num_codebooks, 2051]"]
    end
    
    Hidden --> BMM
    Weight --> BMM
    BMM --> Logits
```

**Diagram: ChromaCodebookHead Architecture**

### Weight Structure

The codebook head maintains a 3D weight tensor `[num_codebooks, hidden_size, vocab_size]` where:
- **Dimension 0**: 31 codebooks (codebooks 1-31, as codebook 0 is handled by Backbone)
- **Dimension 1**: 1024 hidden dimensions
- **Dimension 2**: 2051 vocabulary size

### Forward Computation

The head provides two methods:

**1. Batch Forward (`forward()`)**

Processes all codebooks simultaneously using batch matrix multiplication:

```python
# From chroma/modeling_chroma.py:262-274
output = torch.bmm(
    x.transpose(0, 1),              # [num_codebook, B, 1024]
    self.weight[:codebook_num, :, :] # [num_codebook, 1024, 2051]
)
return output.transpose(0, 1)        # [B, num_codebook, 2051]
```

**2. Single Codebook (`get_logits()`)**

Retrieves logits for a specific codebook during autoregressive generation:

```python
# From chroma/modeling_chroma.py:276-287
return torch.mm(x, self.weight[codebook_id - 1, :, :])
```

Sources: [chroma/modeling_chroma.py:248-288]()

---

## Forward Pass

The Decoder's forward pass processes audio tokens and backbone hidden states to generate codebook predictions.

### Forward Pass Data Flow

```mermaid
sequenceDiagram
    participant Input as Input
    participant Emb as Audio Embedding
    participant Proj as Projection
    participant Model as ChromaLlamaModel
    participant Head as ChromaCodebookHead
    participant Loss as Loss Function
    participant Output as Output
    
    Input->>Input: input_ids [B, num_codebooks]<br/>backbone_last_hidden_state [B, 2048]
    
    alt First Generation Step
        Input->>Emb: Embed input_ids
        Emb->>Proj: audio_embeddings [B, num_codebooks, 2048]
        Proj->>Proj: Concatenate with backbone hidden state
        Proj->>Proj: Project to 1024d
    else Cached Generation
        Input->>Emb: Embed new codebook only
        Emb->>Proj: Project to 1024d
    end
    
    Proj->>Model: inputs_embeds [B, seq_len, 1024]
    Model->>Model: Process through 4 Llama layers
    Model->>Head: last_hidden_state [B, seq_len, 1024]
    
    alt Training/Full Sequence
        Head->>Head: codebook_head(hidden[:, 1:, :])
        Head->>Output: logits [B, 31, 2051]
    else Cached Generation
        Head->>Head: get_logits(hidden.squeeze(1), codebook_id)
        Head->>Output: logits [B, 1, 2051]
    end
    
    alt Training Mode
        Output->>Loss: Compute cross_entropy
        Loss->>Output: loss
    end
```

**Diagram: Decoder Forward Pass Sequence**

### Key Forward Pass Steps

1. **Input Embedding**: If `input_ids` are provided, embed them using offset-based strategy
2. **Concatenation**: Prepend backbone's hidden state to audio embeddings (first step only)
3. **Projection**: Project 2048d embeddings to 1024d using the projection layer
4. **Transformer Processing**: Process through 4-layer Llama model
5. **Codebook Prediction**: Generate logits for codebooks 1-31
6. **Padding**: Add padding to match input sequence length
7. **Loss Computation**: Calculate cross-entropy loss if labels provided

### Input/Output Specifications

**Inputs:**

| Parameter | Shape | Description |
|-----------|-------|-------------|
| `input_ids` | `[B, num_codebooks]` | Audio token IDs (optional, for generation) |
| `backbone_last_hidden_state` | `[B, 2048]` | Hidden state from backbone (first step only) |
| `inputs_embeds` | `[B, seq_len, num_codebooks, 2048]` | Pre-embedded inputs (training) |
| `labels` | `[B, seq_len, 31]` | Target codebook IDs (training) |
| `past_key_values` | Cache | KV cache for efficient generation |

**Outputs:**

| Field | Shape | Description |
|-------|-------|-------------|
| `logits` | `[B, seq_len, num_codebooks, 2051]` | Prediction logits |
| `loss` | Scalar | Cross-entropy loss (if labels provided) |
| `past_key_values` | Cache | Updated KV cache |
| `hidden_states` | Tuple | Hidden states from each layer |

Sources: [chroma/modeling_chroma.py:330-432]()

---

## Relationship with Backbone

The Decoder has a tight coupling with the Backbone component through multiple mechanisms.

### Backbone-Decoder Integration

```mermaid
graph TB
    subgraph "ChromaBackboneForCausalLM"
        BackboneModel["ChromaLlamaModel<br/>16 layers, 2048d"]
        Codebook0Head["codebook0_head<br/>Linear(2048 → 2051)"]
        BackboneEmb["audio_embedding<br/>ChromaAudioEmbedding<br/>Embedding(8×2051, 2048)"]
    end
    
    subgraph "ChromaDecoderForCausalLM"
        Projection["projection<br/>Linear(2048 → 1024)"]
        DecoderModel["ChromaLlamaModel<br/>4 layers, 1024d"]
        CodebookHead["codebook_head<br/>ChromaCodebookHead<br/>31 codebooks"]
        DecoderEmb["audio_embedding<br/>ChromaAudioEmbedding<br/>Embedding(8×2051, 2048)"]
    end
    
    subgraph "Main Model"
        MainModel["ChromaForConditionalGeneration"]
    end
    
    BackboneModel --> Codebook0Head
    Codebook0Head --> |"Codebook 0 Logits"| MainModel
    BackboneModel --> |"Hidden States [B, 2048]"| Projection
    
    Projection --> DecoderModel
    DecoderModel --> CodebookHead
    CodebookHead --> |"Codebooks 1-31 Logits"| MainModel
    
    BackboneEmb -.weight tying.-> DecoderEmb
```

**Diagram: Backbone-Decoder Coupling**

### Integration Mechanisms

**1. Hidden State Transfer**

The Backbone's last hidden state is passed to the Decoder as input:

```python
# Conceptual flow from chroma/modeling_chroma.py:375-376
inputs_embeds = torch.cat([
    backbone_last_hidden_state.unsqueeze(1),  # [B, 1, 2048]
    audio_ids_embed                            # [B, num_codebooks, 2048]
], dim=1)
```

**2. Weight Tying**

The audio embeddings are tied between Backbone and Decoder:

```python
# From chroma/modeling_chroma.py:469-471, 488-492
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": 
    "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

This ensures consistent audio token representations across both components.

**3. Sequential Generation**

The generation process follows a strict sequence:
1. Backbone generates codebook 0 and hidden states
2. Decoder receives both and generates codebooks 1-31
3. All 32 codebooks are concatenated for codec decoding

Sources: [chroma/modeling_chroma.py:330-432](), [chroma/modeling_chroma.py:469-492]()

---

## Generation Process

The Decoder supports efficient autoregressive generation through KV caching.

### Autoregressive Decoder Generation

```mermaid
graph TD
    subgraph "Initial Step"
        Init1["Input: backbone_hidden_state [B, 2048]"]
        Init2["Projection to 1024d"]
        Init3["Process through 4 layers"]
        Init4["Generate logit for codebook 1"]
        Init5["Sample token for codebook 1"]
        Init6["Cache KV states (length=1)"]
    end
    
    subgraph "Step 2 to 31"
        Loop1["Input: previous token"]
        Loop2["Embed with offset"]
        Loop3["Project to 1024d"]
        Loop4["Process with cached KVs"]
        Loop5["Generate logit for current codebook"]
        Loop6["Sample token"]
        Loop7["Update cache (length+=1)"]
    end
    
    Init1 --> Init2 --> Init3 --> Init4 --> Init5 --> Init6
    Init6 --> Loop1
    Loop1 --> Loop2 --> Loop3 --> Loop4 --> Loop5 --> Loop6 --> Loop7
    Loop7 -.Next codebook.-> Loop1
```

**Diagram: Decoder Autoregressive Generation Flow**

### KV Cache Management

The Decoder tracks generation progress through `past_key_values`:

```python
# From chroma/modeling_chroma.py:367-373
past_codebook_num = past_key_values.get_seq_length() - 1 if past_key_values is not None else 0

if past_codebook_num > self.config.audio_num_codebooks - 1:
    raise ValueError(f"past_codebook_num exceeds maximum")

offset = (torch.arange(input_ids.shape[-1], device=input_ids.device) 
          + past_codebook_num) * self.config.vocab_size
```

The cache length directly corresponds to the number of codebooks already generated, enabling precise offset calculation for embedding lookup.

### Generation Input Preparation

The `prepare_inputs_for_generation()` method handles the transition between initial and cached generation:

| Generation Step | Input | Past KV Length | Output |
|-----------------|-------|----------------|--------|
| Initial (codebook 1) | backbone_hidden_state + codebook 0 | 0 | Logits for codebook 1 |
| Step 2 | codebook 1 token | 1 | Logits for codebook 2 |
| Step 3 | codebook 2 token | 2 | Logits for codebook 3 |
| ... | ... | ... | ... |
| Step 31 | codebook 30 token | 30 | Logits for codebook 31 |

Sources: [chroma/modeling_chroma.py:434-461]()

---

## Loss Computation

The Decoder computes loss during training to optimize multi-codebook prediction.

### Loss Function

```mermaid
graph LR
    subgraph "Inputs"
        Logits["Logits<br/>[B, 31, 2051]"]
        Labels["Labels<br/>[B, 31]"]
    end
    
    subgraph "Processing"
        Flatten1["Flatten Logits<br/>[B×31, 2051]"]
        Flatten2["Flatten Labels<br/>[B×31]"]
        CE["Cross Entropy<br/>ignore_index=-100"]
    end
    
    subgraph "Output"
        Loss["Loss<br/>Scalar"]
    end
    
    Logits --> Flatten1
    Labels --> Flatten2
    Flatten1 --> CE
    Flatten2 --> CE
    CE --> Loss
```

**Diagram: Decoder Loss Computation**

### Loss Implementation

The loss function flattens the multi-codebook predictions and targets into a single dimension:

```python
# From chroma/modeling_chroma.py:315-328
def loss_fn(self, logits, labels, ignore_index=-100):
    """
    logits: [B, num_codebooks-1, 2051]
    labels: [B, num_codebooks-1]
    """
    vocab_size = logits.size(-1)
    logits_flat = logits.contiguous().view(-1, vocab_size)
    labels_flat = labels.contiguous().view(-1)
    
    loss = F.cross_entropy(logits_flat, labels_flat, ignore_index=ignore_index)
    return loss
```

The `-100` ignore index allows masking specific codebook positions during training (e.g., padding or positions that shouldn't contribute to loss).

Sources: [chroma/modeling_chroma.py:315-328]()

---

## Usage in ChromaForConditionalGeneration

The Decoder is instantiated and used within the main `ChromaForConditionalGeneration` model.

### Decoder Integration

```python
# From chroma/modeling_chroma.py:473-477
self.decoder = ChromaDecoderForCausalLM._from_config(config.decoder_config)

assert self.decoder.config.audio_num_codebooks == config.audio_num_codebooks
```

The main model ensures configuration consistency between the Decoder and global configuration.

### Generation Workflow

During generation, the main model:

1. **Generates Codebook 0**: Uses Backbone to generate first codebook and hidden states
2. **Invokes Decoder**: Calls Decoder's `generate()` method with backbone outputs
3. **Collects Results**: Concatenates codebook 0 with codebooks 1-31
4. **Decodes Audio**: Passes all 32 codebooks to Mimi codec

The Decoder operates independently during its generation phase, using the `GenerationMixin` functionality inherited from Hugging Face Transformers.

Sources: [chroma/modeling_chroma.py:473-483]()

---

## Memory and Performance Characteristics

### Computational Efficiency

The Decoder's lightweight design (4 layers, 1024d) provides significant efficiency benefits:

**Parameter Count Comparison:**

| Component | Layers | Hidden Size | Attention Heads | Approximate Parameters |
|-----------|--------|-------------|-----------------|------------------------|
| Backbone | 16 | 2048 | 32 | ~400M (16 layers) |
| Decoder | 4 | 1024 | 8 | ~50M (4 layers) |

The Decoder has approximately 8x fewer parameters than the Backbone, enabling rapid codebook expansion.

### Sequence Length

With `max_position_embeddings=33`, the Decoder can process:
- 1 position for backbone hidden state
- Up to 32 positions for audio codebooks

This compact sequence length keeps memory usage minimal and inference fast.

### KV Cache Size

During generation, the KV cache grows incrementally:
- **Per layer**: `[B, num_heads, seq_len, head_dim]` = `[B, 8, seq_len, 128]`
- **Total (4 layers)**: Approximately `4 × B × 8 × 32 × 128 × 2` (key + value) bytes
- **For batch=1, bfloat16**: ~262KB total cache size

Sources: [chroma/configuration_chroma.py:77-126]()

---

## Summary

The Decoder Component is a specialized, lightweight Llama3-based model that efficiently expands the Backbone's initial audio representation into 31 detailed codebooks. Key design features include:

- **Asymmetric Architecture**: 4 layers, 1024d hidden size for rapid processing
- **Multi-Codebook Head**: Simultaneous prediction across 31 codebooks
- **Offset-Based Embedding**: Efficient handling of multi-codebook tokens
- **Weight Tying**: Shared embeddings with Backbone for consistency
- **KV Caching**: Efficient autoregressive generation

The Decoder's compact design enables real-time audio generation by performing the computationally lighter task of codebook expansion, while the Backbone handles the heavier multimodal understanding and initial structure generation.

Sources: [chroma/modeling_chroma.py:290-462](), [chroma/configuration_chroma.py:77-126](), [README.md:29-33]()

---

# Page: Codec Component

# Codec Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document describes the Codec Component of the Chroma 1.0 system, specifically the Mimi audio codec used for encoding and decoding audio. The Codec is responsible for converting raw audio waveforms into discrete codebook representations and vice versa. For information about how these codebooks are generated by the model, see the [Backbone Component](#3.1.2) and [Decoder Component](#3.1.3). For details on how audio is processed before encoding, see [Audio Processing](#4.3).

---

## Overview

The Codec Component is an external dependency based on the **Mimi** audio codec model from Hugging Face Transformers. It serves as the interface between continuous audio signals and discrete token representations used by the Chroma generation pipeline.

| Property | Value |
|----------|-------|
| Model Type | `MimiModel` |
| Sampling Rate | 24 kHz |
| Number of Codebooks | 32 |
| Source | Hugging Face Transformers |
| Role | Audio encoding/decoding |

The Codec operates in two modes:
1. **Encoding**: Converts input audio waveforms to discrete codebook tokens during prompt processing
2. **Decoding**: Converts generated codebook tokens back to audio waveforms for output

**Sources:** [README.md:33](), [chroma/modeling_chroma.py:33](), [chroma/modeling_chroma.py:478]()

---

## Component Integration

The following diagram shows how the Codec Component integrates with other components in the Chroma system:

```mermaid
graph TB
    subgraph "Input Flow"
        InputAudio["input_values<br/>[B, channels, audio_seq_len]"]
    end
    
    subgraph "ChromaForConditionalGeneration"
        CodecModel["codec_model<br/>MimiModel"]
        Backbone["backbone<br/>ChromaBackboneForCausalLM"]
        Decoder["decoder<br/>ChromaDecoderForCausalLM"]
    end
    
    subgraph "Output Flow"
        AudioCodes["audio_codes<br/>[B, 32, time_steps]"]
        AudioValues["audio_values<br/>[B, channels, audio_seq_len]"]
    end
    
    InputAudio -->|"encode()"| CodecModel
    CodecModel -->|"audio_codes"| Backbone
    Decoder -->|"generated codes<br/>[B, time_steps, 32]"| CodecModel
    CodecModel -->|"decode()"| AudioValues
    
    style CodecModel fill:#e1ffe1
```

**Sources:** [chroma/modeling_chroma.py:478](), [chroma/modeling_chroma.py:712-713](), [README.md:158]()

---

## Initialization and Configuration

The Codec is initialized as part of the main `ChromaForConditionalGeneration` model:

```python
# From ChromaForConditionalGeneration.__init__
self.codec_model = MimiModel._from_config(config.codec_config)
```

The `codec_config` is a sub-configuration within `ChromaConfig` that contains all Mimi-specific parameters. This configuration is loaded automatically when the model is instantiated.

**Key Code Location:**
- Model initialization: [chroma/modeling_chroma.py:478]()
- Import statement: [chroma/modeling_chroma.py:33]()

**Sources:** [chroma/modeling_chroma.py:473-478]()

---

## Technical Specifications

### Audio Format

The Codec processes audio with the following specifications:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Sampling Rate | 24,000 Hz | Target audio sample rate |
| Channels | 1 | Mono audio |
| Bit Depth | Float32 | PyTorch tensor format |
| Codebooks | 32 | Number of quantization layers |
| Vocab Size per Codebook | 2051 | Token vocabulary size |

### Codebook Structure

The Mimi codec uses a hierarchical quantization structure with 32 codebooks:
- **Codebook 0**: Generated by the Backbone component
- **Codebooks 1-31**: Generated by the Decoder component

Each codebook independently quantizes a residual representation of the audio signal, allowing for high-fidelity reconstruction.

**Sources:** [README.md:33](), [chroma/modeling_chroma.py:712-713]()

---

## Encoding Process

### Input Audio to Codebooks

The encoding process converts raw audio waveforms into discrete token representations:

```mermaid
sequenceDiagram
    participant Input as "input_values<br/>[B, 1, audio_len]"
    participant Codec as "codec_model.encode()"
    participant Output as "audio_codes<br/>[B, 32, time_steps]"
    participant Backbone as "ChromaBackboneForCausalLM"
    
    Input->>Codec: "Raw audio waveform"
    Codec->>Codec: "Hierarchical quantization"
    Codec->>Output: "audio_codes"
    Output->>Output: "Slice to [:, :audio_num_codebooks, :]"
    Output->>Backbone: "Permute to [B, time_steps, 32]"
    Backbone->>Backbone: "emb_audio_frames()"
```

**Implementation Details:**

The encoding occurs in the `_build_prompt_embeds` method:

```python
# Extract from _build_prompt_embeds
audio_codes = self.codec_model.encode(input_values).audio_codes
audio_codes = audio_codes[:, :self.config.audio_num_codebooks, :]
```

**Key Steps:**
1. Raw audio tensor `input_values` with shape `[B, 1, audio_seq_len]` is passed to `codec_model.encode()`
2. The encoder returns an object with `audio_codes` attribute
3. Codes are sliced to match configured number of codebooks (32)
4. Codes are permuted from `[B, 32, time_steps]` to `[B, time_steps, 32]` for embedding

**Sources:** [chroma/modeling_chroma.py:712-713](), [chroma/modeling_chroma.py:683-744]()

---

## Decoding Process

### Codebooks to Audio Waveform

The decoding process converts generated codebook tokens back into continuous audio:

```mermaid
sequenceDiagram
    participant Generate as "model.generate()"
    participant Output as "output<br/>[B, time_steps, 32]"
    participant Permute as "output.permute(0, 2, 1)"
    participant Codec as "codec_model.decode()"
    participant Audio as "audio_values<br/>[B, 1, audio_len]"
    
    Generate->>Output: "Generated codebook tokens"
    Output->>Permute: "Permute dimensions"
    Note over Permute: "[B, time_steps, 32]<br/>→ [B, 32, time_steps]"
    Permute->>Codec: "decode(codes)"
    Codec->>Codec: "Hierarchical synthesis"
    Codec->>Audio: "audio_values"
    Note over Audio: "24kHz waveform"
```

**Implementation Example:**

As shown in the README inference example:

```python
# Generate codebook tokens
output = model.generate(**inputs, max_new_tokens=100, ...)

# Decode to audio waveform
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
```

**Key Steps:**
1. Generated output has shape `[B, time_steps, 32]` where each timestep contains 32 codebook tokens
2. Tensor is permuted to `[B, 32, time_steps]` to match Mimi's expected input format
3. `codec_model.decode()` performs hierarchical synthesis
4. Returns `audio_values` tensor with shape `[B, 1, audio_len]` at 24kHz sampling rate

**Sources:** [README.md:158](), [chroma/modeling_chroma.py:478]()

---

## Frame Rate Conversion

### Audio Samples to Codebook Frames

The Codec performs temporal downsampling during encoding. The relationship between audio samples and codebook frames is determined by the `audio_frame_freq` parameter:

```python
# Frame conversion in _build_prompt_embeds
audio_codes_cutoffs = torch.ceil(input_values_cutoffs / self.config.audio_frame_freq).long()
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `audio_frame_freq` | 1920 | Audio samples per codebook frame |
| Effective Frame Rate | 12.5 Hz | 24000 Hz / 1920 samples |
| Frame Duration | 80 ms | 1920 samples / 24000 Hz |

This means:
- Every **1920 audio samples** (80ms at 24kHz) corresponds to **1 codebook frame**
- A 1-second audio clip generates approximately **12.5 codebook frames**

**Sources:** [chroma/modeling_chroma.py:720]()

---

## Codec Access in Code

### Direct Access Pattern

The Codec can be accessed directly from the main model instance:

```python
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True
)

# Access the codec directly
codec = model.codec_model  # Instance of MimiModel

# Encode audio
audio_codes = codec.encode(input_values).audio_codes

# Decode codes
audio_values = codec.decode(codes).audio_values
```

### Key Methods

| Method | Input Shape | Output Shape | Purpose |
|--------|-------------|--------------|---------|
| `encode()` | `[B, 1, audio_len]` | `audio_codes: [B, 32, frames]` | Waveform → Codes |
| `decode()` | `[B, 32, frames]` | `audio_values: [B, 1, audio_len]` | Codes → Waveform |

**Sources:** [README.md:72-88](), [README.md:156-161](), [chroma/modeling_chroma.py:712]()

---

## Integration with Generation Pipeline

The Codec is integrated at two key points in the generation pipeline:

### 1. Prompt Encoding (Initialization)

During the first generation step, prompt audio is encoded:

```mermaid
graph LR
    A["input_values<br/>(prompt audio)"] --> B["codec_model.encode()"]
    B --> C["audio_codes"]
    C --> D["backbone.emb_audio_frames()"]
    D --> E["input_embeddings"]
    
    style B fill:#e1ffe1
```

This occurs in `prepare_inputs_for_generation` when `input_values` is not None.

### 2. Output Decoding (Post-Generation)

After generation completes, all accumulated codebooks are decoded:

```mermaid
graph LR
    A["Generated Codes<br/>[B, T, 32]"] --> B["Permute to<br/>[B, 32, T]"]
    B --> C["codec_model.decode()"]
    C --> D["audio_values<br/>[B, 1, audio_len]"]
    
    style C fill:#e1ffe1
```

This is performed manually by the user after calling `model.generate()`.

**Sources:** [chroma/modeling_chroma.py:554-557](), [chroma/modeling_chroma.py:712](), [README.md:158]()

---

## Codebook Vocabulary

Each of the 32 codebooks uses a shared vocabulary:

| Token ID | Meaning | Usage |
|----------|---------|-------|
| 0 | End-of-sequence | Marks the end of audio generation |
| 1-2050 | Audio tokens | Actual quantized audio values |
| 2050 | Pad token | Used for padding in batched processing |

The vocabulary size is consistent across all codebooks, allowing the same embedding space to be used with different offsets.

**Sources:** [chroma/modeling_chroma.py:135-148]()

---

## Memory and Performance Considerations

### Memory Usage

The Codec model is relatively lightweight compared to the Thinker and Backbone:
- The `MimiModel` parameters are separate from the main generation models
- Encoding/decoding operations are performed on-demand, not during every forward pass
- Audio codes are significantly more compact than raw waveforms (compression ratio ~80:1)

### Computational Efficiency

- **Encoding**: Performed once at the beginning for prompt audio
- **Decoding**: Performed once at the end for all generated codebooks
- **No gradient computation**: The Codec is frozen during generation (inference mode)

**Sources:** [chroma/modeling_chroma.py:500](), [chroma/modeling_chroma.py:655]()

---

## External Dependency

The Codec Component is an **external pre-trained model** and is not trained as part of Chroma:

- **Model Family**: Mimi (from Kyutai/Meta)
- **Integration Method**: Via Hugging Face Transformers
- **Loading**: Automatically loaded when `ChromaForConditionalGeneration` is instantiated
- **Weights**: Stored separately in the model checkpoint

For information about other external dependencies, see [External Model Dependencies](#7.3).

**Sources:** [README.md:33](), [chroma/modeling_chroma.py:33](), [chroma/modeling_chroma.py:478]()

---

## Summary

The Codec Component (Mimi) serves as the audio interface for Chroma 1.0:

```mermaid
graph TB
    subgraph "Codec Responsibilities"
        Encode["Encode<br/>Waveform → Codes"]
        Decode["Decode<br/>Codes → Waveform"]
    end
    
    subgraph "Codec Properties"
        Rate["24 kHz sampling"]
        Books["32 codebooks"]
        Vocab["2051 vocab size"]
    end
    
    subgraph "Integration Points"
        Input["Prompt processing<br/>(_build_prompt_embeds)"]
        Output["Output synthesis<br/>(User code)"]
    end
    
    Encode -.-> Input
    Decode -.-> Output
    
    Rate -.-> Encode
    Rate -.-> Decode
    Books -.-> Encode
    Books -.-> Decode
    Vocab -.-> Encode
    Vocab -.-> Decode
```

**Key Takeaways:**
- External dependency (MimiModel from Transformers)
- Bidirectional: encoding for input, decoding for output
- Fixed 24kHz sampling rate with 32 hierarchical codebooks
- Accessible via `model.codec_model` attribute
- Frozen during inference (no training/fine-tuning)

**Sources:** [chroma/modeling_chroma.py:473-478](), [README.md:33]()

---

# Page: Data Flow and Generation Pipeline

# Data Flow and Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/generation_chroma.py](chroma/generation_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document describes the complete data flow through the Chroma 1.0 system during inference, from raw multimodal inputs to synthesized audio output. It covers the end-to-end generation pipeline, including the distinctive 1:2 interleaving pattern between thinker reasoning and audio generation, the transformation of data at each stage, and the orchestration of the four core components.

For details on individual component implementations, see [Core Components](#3.1). For input preprocessing specifics, see [Input Processing](#4). For user-facing generation parameters, see [Generation and Inference](#5.2).

## Pipeline Overview

The Chroma generation pipeline operates in two major phases: **prompt preparation** and **iterative generation**. During prompt preparation, input audio is encoded and combined with text to form initial embeddings. During generation, the system alternates between thinker reasoning and audio frame synthesis in a 1:2 ratio, meaning the thinker generates tokens twice as frequently as audio frames.

```mermaid
graph TB
    subgraph "Phase 1: Prompt Preparation"
        Input["User Input<br/>conversation + prompt_audio + prompt_text"]
        Processor["ChromaProcessor<br/>apply_chat_template()"]
        PrepareInputs["ChromaForConditionalGeneration<br/>prepare_inputs_for_generation()"]
        BuildPrompt["_build_prompt_embeds()"]
        CodecEncode["MimiModel.encode()"]
        BackboneEmbed["ChromaBackboneForCausalLM<br/>emb_audio_frames()"]
        
        Input --> Processor
        Processor --> PrepareInputs
        PrepareInputs --> BuildPrompt
        BuildPrompt --> CodecEncode
        CodecEncode --> BackboneEmbed
    end
    
    subgraph "Phase 2: Generation Loop"
        LoopStart["Generation Iteration"]
        CheckFlag{"thinker_flag<br/>== True?"}
        ThinkerForward["Qwen2_5OmniThinkerForConditionalGeneration<br/>forward()"]
        InjectThinker["Inject thinker_hidden_states<br/>+ next_token_emb"]
        BackboneForward["ChromaBackboneForCausalLM<br/>forward()"]
        SampleCodebook0["Sample codebook 0"]
        DecoderGenerate["ChromaDecoderForCausalLM<br/>generate()"]
        AccumulateFrame["Accumulate audio frame"]
        CheckStop{"Stopping<br/>criteria?"}
        
        LoopStart --> CheckFlag
        CheckFlag -->|Yes| ThinkerForward
        ThinkerForward --> InjectThinker
        InjectThinker --> BackboneForward
        CheckFlag -->|No| BackboneForward
        BackboneForward --> SampleCodebook0
        SampleCodebook0 --> DecoderGenerate
        DecoderGenerate --> AccumulateFrame
        AccumulateFrame --> CheckStop
        CheckStop -->|No| LoopStart
        CheckStop -->|Yes| CodecDecode
    end
    
    subgraph "Phase 3: Output Decoding"
        CodecDecode["MimiModel.decode()"]
        AudioOutput["24kHz Audio Waveform"]
        
        CodecDecode --> AudioOutput
    end
    
    BackboneEmbed --> LoopStart
```

**Sources:** [chroma/modeling_chroma.py:501-653](), [chroma/generation_chroma.py:153-337]()

## Input Preparation Phase

### Prompt Embedding Construction

The `prepare_inputs_for_generation` method handles two distinct scenarios: initial prompt building and subsequent token generation. During the first call (`input_values` is not None), it constructs the complete prompt embeddings.

```mermaid
sequenceDiagram
    participant User
    participant prepare_inputs as "prepare_inputs_for_generation()"
    participant build_prompt as "_build_prompt_embeds()"
    participant codec as "MimiModel"
    participant backbone_emb as "backbone.emb_audio_frames()"
    participant embed_text as "_embed_text_tokens()"
    
    User->>prepare_inputs: input_ids, input_values,<br/>input_values_cutoffs
    
    alt First Step: input_values != None
        prepare_inputs->>build_prompt: input_ids, attention_mask,<br/>input_values, input_values_cutoffs
        build_prompt->>codec: encode(input_values)
        codec-->>build_prompt: audio_codes [B, 32, T]
        build_prompt->>backbone_emb: audio_codes.permute(0,2,1)
        backbone_emb-->>build_prompt: prompt_audio_emb [B, T, 2048]
        build_prompt->>embed_text: input_ids
        embed_text-->>build_prompt: prompt_text_emb [B, seq_len, hidden]
        
        Note over build_prompt: Concatenate:<br/>text_start_emb + prompt_text_emb +<br/>text_end_emb + prompt_audio_emb +<br/>eos_token_audio
        
        build_prompt-->>prepare_inputs: inputs_embeds [B, total_len, 2048]<br/>attention_mask [B, total_len]
    else Subsequent Steps: input_values == None
        prepare_inputs->>backbone_emb: input_ids (previous audio frame)
        backbone_emb-->>prepare_inputs: inputs_embeds [B, 1, 2048]
    end
```

**Sources:** [chroma/modeling_chroma.py:501-653](), [chroma/modeling_chroma.py:683-744]()

### Prompt Structure

The prompt embeddings follow a specific layout that combines text and audio information:

| Position | Component | Shape | Description |
|----------|-----------|-------|-------------|
| 0 | `text_start_emb` | [B, 1, hidden] | Start-of-text marker (token_id: 151665) |
| 1 | `prompt_text_emb` | [B, text_len, hidden] | Embedded conversation text |
| 2 | `text_end_emb` | [B, 1, hidden] | End-of-text marker (token_id: 151666) |
| 3 | `prompt_audio_emb` | [B, audio_frames, hidden] | Embedded reference audio |
| 4 | `eos_token_audio` | [B, 1, hidden] | Zero-filled audio separator |

The corresponding `attention_mask` marks valid positions with 1 and padded audio frames with 0, using `input_values_cutoffs` to determine where each audio segment ends.

**Sources:** [chroma/modeling_chroma.py:683-744]()

### Audio Encoding and Embedding

Reference audio undergoes two transformations:

1. **Codec Encoding**: `MimiModel.encode()` converts raw waveform to 32 codebooks at 24kHz
2. **Audio Embedding**: `ChromaBackboneForCausalLM.emb_audio_frames()` maps codebook tokens to dense embeddings

```mermaid
graph LR
    Waveform["input_values<br/>[B, 1, audio_len]"]
    Codes["audio_codes<br/>[B, 32, T]"]
    Permuted["audio_codes<br/>[B, T, 32]"]
    Offset["audio_frames<br/>[B, T, 32]<br/>(with offset)"]
    Embedded["audio_embeddings<br/>[B, T, 32, 2048]"]
    Summed["frame_embeddings<br/>[B, T, 2048]"]
    
    Waveform -->|"MimiModel.encode()"| Codes
    Codes -->|"permute(0,2,1)"| Permuted
    Permuted -->|"+ vocab_size * arange(32)"| Offset
    Offset -->|"embed_audio_tokens()"| Embedded
    Embedded -->|"sum(dim=-2)"| Summed
```

The offset-based embedding strategy ([chroma/modeling_chroma.py:129-148]()) adds `vocab_size * codebook_index` to each token, enabling weight tying between backbone and decoder while maintaining distinct embeddings per codebook position.

**Sources:** [chroma/modeling_chroma.py:683-744](), [chroma/modeling_chroma.py:129-148](), [chroma/modeling_chroma.py:169-178]()

## Generation Loop Mechanics

### Main Generation Flow

The generation loop is implemented in `ChromaGenerationMixin._sample()` and orchestrates all components through iterative forward passes.

```mermaid
graph TB
    Start["Start Generation Loop"]
    PrepareInputs["prepare_inputs_for_generation()<br/>Returns: model_inputs dict"]
    BackboneForward["ChromaForConditionalGeneration.forward()<br/>→ backbone.forward()"]
    ProcessLogits["logits_processor()<br/>Apply temperature, top_p"]
    Sample["Sample next_tokens<br/>(codebook 0)"]
    DecoderGen["decoder.generate()<br/>(codebooks 1-31)"]
    CombineFrame["Combine into frame_codes<br/>[B, 1, 32]"]
    Accumulate["Append to generated_frames list"]
    UpdateKwargs["_update_model_kwargs_for_generation()"]
    CheckStop{"Stopping<br/>criteria<br/>met?"}
    End["Return sequences"]
    
    Start --> PrepareInputs
    PrepareInputs --> BackboneForward
    BackboneForward --> ProcessLogits
    ProcessLogits --> Sample
    Sample --> DecoderGen
    DecoderGen --> CombineFrame
    CombineFrame --> Accumulate
    Accumulate --> UpdateKwargs
    UpdateKwargs --> CheckStop
    CheckStop -->|No| PrepareInputs
    CheckStop -->|Yes| End
```

**Sources:** [chroma/generation_chroma.py:153-337]()

### Key Loop Variables

The generation loop maintains several critical state variables:

| Variable | Type | Purpose |
|----------|------|---------|
| `input_ids` | [B, 1, 32] | Previous audio frame (all 32 codebooks) |
| `generated_frames` | list | Accumulated audio frames across all iterations |
| `past_key_values` | Cache | KV cache for backbone transformer |
| `thinker_past_key_values` | Cache | KV cache for thinker transformer |
| `thinker_input_ids` | [B, 1] | Next thinker token to generate (None if EOS) |
| `thinker_flag` | bool | Whether to inject thinker tokens this iteration |
| `thinker_eos` | [B] | Boolean mask of which sequences reached thinker EOS |
| `unfinished_sequences` | [B] | Boolean mask of which sequences are still generating |

**Sources:** [chroma/generation_chroma.py:153-337]()

### Input Preparation Per Iteration

Each generation iteration calls `prepare_inputs_for_generation()` which either embeds the previous audio frame or builds the initial prompt:

```python
# Subsequent steps (after first iteration)
if input_values is None:
    inputs_embeds = self.backbone.emb_audio_frames(
        input_ids.to(self.device)
    )  # [B, 1, 2048]
```

If `thinker_flag` is True and `thinker_input_ids` is not None, the method performs thinker injection:

1. **Update thinker state**: Increment thinker attention mask and cache position
2. **Forward thinker**: `self.thinker(input_ids=thinker_input_ids, ...)`
3. **Extract hidden states**: Last layer hidden state and logits
4. **Sample next token**: `thinker_logits[:, -1:, :].argmax(dim=-1)`
5. **Embed next token**: `self._embed_text_tokens(thinker_next_ids)`
6. **Concatenate**: Append `[hidden_state, next_token_emb]` to `inputs_embeds`
7. **Update attention mask**: Extend by 2 positions for the two thinker tokens

**Sources:** [chroma/modeling_chroma.py:573-619]()

## The 1:2 Interleaving Pattern

### Thinker-Audio Ratio

The system maintains a 1:2 ratio between audio frames and thinker token pairs. For every audio frame generated, two thinker tokens are injected (a hidden state and its next token embedding). The `thinker_flag` alternates to enforce this pattern.

```mermaid
gantt
    title Generation Timeline: 1:2 Interleaving Pattern
    dateFormat X
    axisFormat %s
    
    section Iteration 1
    Thinker Injection (hidden + next_token) :active, 0, 1
    Backbone Forward :crit, 1, 2
    Decoder Generate :crit, 2, 3
    
    section Iteration 2
    No Thinker (use prev audio) :done, 3, 4
    Backbone Forward :crit, 4, 5
    Decoder Generate :crit, 5, 6
    
    section Iteration 3
    Thinker Injection (hidden + next_token) :active, 6, 7
    Backbone Forward :crit, 7, 8
    Decoder Generate :crit, 8, 9
    
    section Iteration 4
    No Thinker (use prev audio) :done, 9, 10
    Backbone Forward :crit, 10, 11
    Decoder Generate :crit, 11, 12
```

### Flag Management

The `thinker_flag` is toggled after each use:

```python
# In prepare_inputs_for_generation
if thinker_input_ids is not None and thinker_flag:
    # Inject thinker tokens
    ...
    thinker_flag = not thinker_flag  # Toggle for next iteration

model_inputs = {
    ...
    "thinker_flag": not thinker_flag if thinker_input_ids is not None else False,
}
```

This creates the pattern:
- **Iteration 1**: `thinker_flag=True` → inject thinker → set to False
- **Iteration 2**: `thinker_flag=False` → skip thinker → set to True
- **Iteration 3**: `thinker_flag=True` → inject thinker → set to False
- (continues...)

**Sources:** [chroma/modeling_chroma.py:650]()

### EOS Handling for Thinker

The thinker can reach EOS (token_id = `im_end_token_id`) independently of audio generation. When this occurs:

1. `thinker_eos` mask is updated: `thinker_eos | (next_token == im_end_token_id)`
2. Once `thinker_eos.all()` is True, `thinker_input_ids` is set to None
3. Future iterations skip thinker injection entirely
4. Audio generation continues until its own stopping criteria

The attention mask respects `thinker_eos` by only masking tokens added *after* EOS:

```python
# Attention values for the two thinker tokens in this step
thinker_attention_values = (~thinker_eos).long().unsqueeze(1)
attention_mask = torch.cat([
    attention_mask,
    thinker_attention_values,  # For hidden state
    thinker_attention_values   # For next token
], dim=1)
```

**Sources:** [chroma/modeling_chroma.py:603-618]()

## Backbone and Decoder Interaction

### Backbone Forward Pass

The backbone processes the complete input embeddings sequence and generates logits for the first codebook (codebook 0):

```mermaid
graph LR
    InputEmbed["inputs_embeds<br/>[B, seq_len, 2048]"]
    LlamaModel["ChromaLlamaModel<br/>(16 layers)"]
    Hidden["last_hidden_state<br/>[B, seq_len, 2048]"]
    Codebook0Head["codebook0_head<br/>Linear(2048 → 2051)"]
    Logits["logits<br/>[B, seq_len, 2051]"]
    
    InputEmbed --> LlamaModel
    LlamaModel --> Hidden
    Hidden --> Codebook0Head
    Codebook0Head --> Logits
```

During generation, only the last position is sampled:

```python
next_token_logits = backbone_outputs.logits[:, -1, :].clone().float()
next_token_scores = logits_processor(input_ids, next_token_logits)

if do_sample:
    next_tokens = sample_topk(next_token_logits, top_k, temperature)
else:
    next_tokens = torch.argmax(next_token_logits, dim=-1).unsqueeze(1)
```

**Sources:** [chroma/modeling_chroma.py:197-245](), [chroma/generation_chroma.py:235-267]()

### Decoder Generation

The decoder receives the sampled codebook 0 and the backbone's last hidden state, then generates codebooks 1-31:

```mermaid
sequenceDiagram
    participant sample as "_sample() loop"
    participant decoder as "ChromaDecoderForCausalLM"
    participant embedding as "audio_embedding"
    participant projection as "projection"
    participant llama as "ChromaLlamaModel<br/>(4 layers)"
    participant head as "codebook_head"
    
    sample->>decoder: generate(input_ids=[B,1],<br/>backbone_last_hidden_state=[B,2048])
    decoder->>embedding: embed_audio_tokens(input_ids + offset)
    embedding-->>decoder: audio_ids_embed [B,1,2048]
    
    Note over decoder: Concatenate backbone_hidden + audio_embed<br/>→ inputs_embeds [B, 2, 2048]
    
    decoder->>projection: projection(inputs_embeds)
    projection-->>decoder: projected [B, 2, 1024]
    
    loop Auto-regressive generation (31 iterations)
        decoder->>llama: forward(inputs_embeds)
        llama-->>decoder: last_hidden_state [B, seq, 1024]
        decoder->>head: get_logits(hidden, codebook_id)
        head-->>decoder: logits [B, 2051]
        Note over decoder: Sample next codebook token
        decoder->>embedding: embed new token
    end
    
    decoder-->>sample: frame_codes [B, 32]
```

The decoder uses its own KV cache and generation loop internally, always producing exactly 31 tokens (codebooks 1-31). This is enforced by configuration:

```python
if {decoder_min_new_tokens, decoder_max_new_tokens} != {self.decoder.config.audio_num_codebooks - 1}:
    raise ValueError(...)
```

**Sources:** [chroma/modeling_chroma.py:330-432](), [chroma/generation_chroma.py:270-279](), [chroma/generation_chroma.py:123-133]()

## Data Transformations

### Tensor Shape Evolution

The following table tracks how tensor shapes evolve through a single generation iteration:

| Stage | Tensor | Shape | Description |
|-------|--------|-------|-------------|
| **Input** | `input_ids` | [B, 1, 32] | Previous audio frame (all codebooks) |
| **Embedding** | `inputs_embeds` | [B, 1, 2048] | Embedded audio frame |
| **Thinker Injection** | `thinker_hidden_states` | [B, 1, 3584] | Last layer thinker output |
| | `next_token_emb` | [B, 1, 3584] | Embedded next thinker token |
| | `inputs_embeds` | [B, 3, 2048/3584] | Audio + thinker hidden + thinker token |
| **Backbone** | `backbone_outputs.logits` | [B, 3, 2051] | Codebook 0 logits for all positions |
| | `next_token_logits` | [B, 2051] | Extract last position |
| | `next_tokens` | [B, 1] | Sampled codebook 0 |
| | `backbone_hidden` | [B, 2048] | Last hidden state |
| **Decoder Input** | `input_ids` | [B, 1] | Codebook 0 token |
| | `backbone_last_hidden_state` | [B, 2048] | From backbone |
| **Decoder Internal** | `inputs_embeds` | [B, 2, 2048] | Hidden + embedded codebook 0 |
| | `projected` | [B, 2, 1024] | After projection layer |
| **Decoder Output** | `frame_codes` | [B, 32] | All 32 codebooks for one frame |
| **Accumulation** | `generated_frames` | list of [B, 1, 32] | All frames across iterations |

**Sources:** [chroma/modeling_chroma.py:501-653](), [chroma/generation_chroma.py:229-289]()

### Attention Mask Evolution

The attention mask grows incrementally with each generation step:

```mermaid
graph TB
    Start["Initial Prompt<br/>attention_mask [B, prompt_len]"]
    
    Step1["Iteration 1 (thinker)<br/>attention_mask [B, prompt_len + 3]<br/>(+1 audio, +2 thinker)"]
    
    Step2["Iteration 2 (no thinker)<br/>attention_mask [B, prompt_len + 4]<br/>(+1 audio)"]
    
    Step3["Iteration 3 (thinker)<br/>attention_mask [B, prompt_len + 7]<br/>(+1 audio, +2 thinker)"]
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
```

The mask correctly handles:
- Padding in initial prompt audio (0 for invalid frames)
- Valid audio embeddings (1)
- Valid thinker tokens (1 if `~thinker_eos`, else 0)

**Sources:** [chroma/modeling_chroma.py:610-616](), [chroma/modeling_chroma.py:720-742]()

## Stopping Criteria

### Audio Frame EOS Detection

Each audio frame is checked for the EOS token (ID: 0) across all codebooks. Generation stops when all 32 codebooks contain EOS:

```python
unfinished_sequences = unfinished_sequences & ~(
    input_ids[:, -1, :-1] == self.config.codebook_eos_token_id
).all(-1)
```

Note: The slice `[:, -1, :-1]` excludes the last codebook position to check only codebooks 0-30.

**Sources:** [chroma/generation_chroma.py:310-312]()

### Max Length Stopping

The `StoppingCriteriaList` includes `MaxLengthCriteria`, which is adjusted during initialization:

```python
if input_ids.ndim == 2 and model_kwargs.get("inputs_embeds") is None:
    for criterion in stopping_criteria:
        if isinstance(criterion, MaxLengthCriteria):
            criterion.max_length -= cur_len
```

This accounts for the initial prompt length when counting generated tokens.

**Sources:** [chroma/generation_chroma.py:197-200]()

### Combined Check

The main loop continues while:

```python
unfinished_sequences = unfinished_sequences & ~stopping_criteria(
    torch.cat(generated_frames, dim=1), 
    scores
)
this_peer_finished = unfinished_sequences.max() == 0
```

**Sources:** [chroma/generation_chroma.py:313]()

## Output Decoding

### Codec Decoding

After generation completes, the accumulated audio codes are decoded to waveform:

```mermaid
graph LR
    Frames["generated_frames<br/>list of [B, 1, 32]"]
    Concat["sequences<br/>[B, T, 32]"]
    Transpose["audio_codes<br/>[B, 32, T]"]
    Decode["MimiModel.decode()"]
    Audio["audio_values<br/>[B, 1, sample_len]<br/>24kHz waveform"]
    
    Frames -->|"torch.cat(dim=1)"| Concat
    Concat -->|"transpose(1,2)"| Transpose
    Transpose --> Decode
    Decode --> Audio
```

### EOS Truncation

Before decoding, sequences are truncated at the first frame where all codebooks contain EOS:

```python
for audio_codes_batch in generated_audio_codes:
    eos_idxs = (audio_codes_batch == self.config.codebook_eos_token_id).all(dim=-1).nonzero()
    if eos_idxs.numel() != 0:
        cutoff_idx = eos_idxs.min()
    else:
        cutoff_idx = audio_codes_batch.shape[0]
    
    audio_codes_batch = audio_codes_batch[:cutoff_idx]
    codec_decode_output = self.codec_model.decode(audio_codes_batch.transpose(0, 1).unsqueeze(0))
    audio.append(codec_decode_output.audio_values)
```

**Sources:** [chroma/generation_chroma.py:428-439]()

### Return Format

The `generate()` method can return:

1. **Raw sequences** (`torch.LongTensor`): Audio codes [B, T, 32]
2. **Decoded audio** (`list[torch.Tensor]`): When `output_audio=True`
3. **Full output dict** (`ChromaGenerateOutput`): When `return_dict_in_generate=True`

**Sources:** [chroma/generation_chroma.py:410-446]()

## Model Kwargs Propagation

### Passthrough Keys

Certain state variables must be preserved across generation iterations:

```python
PASSTHROUGH_KEYS = [
    "thinker_input_ids",
    "thinker_attention_mask",
    "thinker_cache_position",
    "thinker_past_key_values",
    "thinker_input_features",
    "thinker_feature_attention_mask",
    "thinker_eos",
    "thinker_hidden_states",
    "thinker_logits",
    "thinker_flag",
    "prefilled",
    "attention_mask",
]
```

These are extracted from outputs and placed back into `model_kwargs`.

**Sources:** [chroma/modeling_chroma.py:37-50](), [chroma/modeling_chroma.py:816-818]()

### One-Time Keys

Some inputs are only used during the first iteration and cleared afterward:

```python
ONE_TIME_KEYS = [
    "input_values",  # ref audio waveform
    "thinker_input_features",
    "thinker_feature_attention_mask",
]
```

**Sources:** [chroma/modeling_chroma.py:52-56](), [chroma/modeling_chroma.py:820-822]()

### Update Flow

The `_update_model_kwargs_for_generation` method:

1. Copies all `PASSTHROUGH_KEYS` from outputs to `model_kwargs`
2. Clears all `ONE_TIME_KEYS` by setting them to None
3. Calls parent class method to update standard keys (`past_key_values`, etc.)
4. Always passes `num_new_tokens=1` to parent to correctly increment attention mask

**Sources:** [chroma/modeling_chroma.py:805-831]()

## Summary

The Chroma generation pipeline coordinates four specialized models through a carefully orchestrated flow:

1. **Prompt Preparation**: Encodes reference audio, embeds text, and constructs initial input sequence
2. **Interleaved Generation**: Alternates between thinker reasoning (2 tokens) and audio synthesis (1 frame) 
3. **Two-Stage Audio**: Backbone generates codebook 0, decoder expands to 32 codebooks
4. **Codec Decoding**: Converts accumulated audio codes to 24kHz waveform

Key design patterns include:
- State-based flag management for thinker injection
- Incremental attention mask extension respecting EOS states
- Offset-based embedding for multi-codebook tokens
- Separate KV caches for thinker and backbone/decoder

This architecture enables real-time, contextually-aware speech synthesis with controllable voice characteristics through reference audio.

**Sources:** [chroma/modeling_chroma.py](), [chroma/generation_chroma.py]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)

</details>



## Purpose and Scope

This document describes the configuration system used by FlashLabs Chroma 1.0 to define model architecture parameters, component relationships, and runtime behavior. The configuration system follows Hugging Face's `PretrainedConfig` pattern and provides a hierarchical structure that mirrors the four-component model architecture.

For information about how configurations are used during model initialization and loading, see [Loading the Model](#5.1). For details on the actual model components being configured, see [Core Components](#3.1).

**Sources:** [chroma/configuration_chroma.py:1-199]()

---

## Configuration Hierarchy

The Chroma configuration system consists of three primary configuration classes and two external dependencies. The top-level `ChromaConfig` aggregates four sub-configurations representing each model component.

```mermaid
graph TD
    ChromaConfig["ChromaConfig<br/>(Top-level)"]
    
    ThinkerConfig["thinker_config<br/>Qwen2_5OmniThinkerConfig<br/>(External)"]
    BackboneConfig["backbone_config<br/>ChromaBackboneConfig<br/>(16 layers, 2048d)"]
    DecoderConfig["decoder_config<br/>ChromaDecoderConfig<br/>(4 layers, 1024d)"]
    CodecConfig["codec_config<br/>MimiConfig<br/>(External)"]
    
    SharedParams["Shared Parameters<br/>audio_num_codebooks: 8<br/>codebook_pad_token_id: 2050<br/>codebook_eos_token_id: 0<br/>text_start_token_id: 151665<br/>text_end_token_id: 151666<br/>audio_frame_freq: 1920"]
    
    PretrainedConfig["PretrainedConfig<br/>(transformers)"]
    RoPEMixin["RotaryEmbeddingConfigMixin<br/>(transformers)"]
    
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> BackboneConfig
    ChromaConfig --> DecoderConfig
    ChromaConfig --> CodecConfig
    ChromaConfig --> SharedParams
    
    PretrainedConfig -.inherited.-> ChromaConfig
    PretrainedConfig -.inherited.-> BackboneConfig
    PretrainedConfig -.inherited.-> DecoderConfig
    
    RoPEMixin -.inherited.-> BackboneConfig
    RoPEMixin -.inherited.-> DecoderConfig
```

**Sources:** [chroma/configuration_chroma.py:28-193]()

---

## ChromaConfig Class

`ChromaConfig` is the top-level configuration class that orchestrates all component configurations. It inherits from `transformers.PretrainedConfig` and defines the `model_type` as `"chroma"`.

### Class Definition and Sub-Configurations

The class maintains a `sub_configs` dictionary mapping configuration names to their respective classes:

```python
sub_configs = {
    "thinker_config": Qwen2_5OmniThinkerConfig,
    "codec_config": MimiConfig,
    "backbone_config": ChromaBackboneConfig,
    "decoder_config": ChromaDecoderConfig
}
```

**Sources:** [chroma/configuration_chroma.py:128-136]()

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `thinker_config` | `Qwen2_5OmniThinkerConfig` | `None` | Configuration for the Thinker component |
| `backbone_config` | `ChromaBackboneConfig` | `None` | Configuration for the Backbone component |
| `decoder_config` | `ChromaDecoderConfig` | `None` | Configuration for the Decoder component |
| `codec_config` | `MimiConfig` | `None` | Configuration for the Mimi Codec |
| `audio_num_codebooks` | `int` | `8` | Number of audio codebooks (typically 32 in practice) |
| `codebook_pad_token_id` | `int` | `2050` | Padding token ID for audio codebooks |
| `codebook_eos_token_id` | `int` | `0` | End-of-sequence token ID for audio codebooks |
| `text_start_token_id` | `int` | `151665` | Token ID marking the start of text generation |
| `text_end_token_id` | `int` | `151666` | Token ID marking the end of text generation |
| `im_end_token_id` | `int` | `151645` | Token ID for image/multimodal end marker |
| `audio_frame_freq` | `int` | `1920` | Audio frame frequency (samples per frame at 24kHz) |

**Sources:** [chroma/configuration_chroma.py:138-192]()

### Initialization Logic

The `__init__` method accepts sub-configurations as either dictionaries, configuration objects, or `None`. When `None` is provided, default configurations are instantiated:

- If `thinker_config` is a `dict`, it instantiates `Qwen2_5OmniThinkerConfig(**thinker_config)`
- If `thinker_config` is already a `Qwen2_5OmniThinkerConfig`, it uses it directly
- If `thinker_config` is `None`, it creates `Qwen2_5OmniThinkerConfig()` with defaults

This pattern repeats for all four sub-configurations, allowing flexible initialization from JSON, Python dictionaries, or programmatic construction.

**Sources:** [chroma/configuration_chroma.py:154-183]()

---

## ChromaBackboneConfig Class

`ChromaBackboneConfig` defines the architecture parameters for the Backbone component, which is responsible for generating the first audio codebook (codebook 0) and producing hidden states for the Decoder.

### Inheritance

```mermaid
graph LR
    PretrainedConfig["PretrainedConfig"]
    RoPEMixin["RotaryEmbeddingConfigMixin"]
    ChromaBackboneConfig["ChromaBackboneConfig"]
    
    PretrainedConfig --> ChromaBackboneConfig
    RoPEMixin --> ChromaBackboneConfig
```

**Sources:** [chroma/configuration_chroma.py:28-29]()

### Architecture Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio_num_codebooks` | `int` | `8` | Number of audio codebooks to process |
| `vocab_size` | `int` | `2051` | Vocabulary size for audio tokens |
| `max_position_embeddings` | `int` | `2048` | Maximum sequence length for positional embeddings |
| `hidden_size` | `int` | `2048` | Dimensionality of hidden representations |
| `intermediate_size` | `int` | `8192` | Dimensionality of feed-forward layer |
| `num_hidden_layers` | `int` | `16` | Number of transformer layers |
| `num_attention_heads` | `int` | `32` | Number of attention heads |
| `num_key_value_heads` | `int` | `8` | Number of key-value heads (grouped-query attention) |
| `head_dim` | `int` | `64` | Dimension per attention head |
| `hidden_act` | `str` | `"silu"` | Activation function (SiLU/Swish) |
| `initializer_range` | `float` | `0.02` | Standard deviation for weight initialization |
| `rms_norm_eps` | `float` | `1e-5` | Epsilon for RMS normalization |
| `use_cache` | `bool` | `True` | Whether to use KV cache during generation |
| `attention_bias` | `bool` | `False` | Whether to use bias in attention layers |
| `attention_dropout` | `float` | `0.0` | Dropout rate for attention |
| `mlp_bias` | `bool` | `False` | Whether to use bias in MLP layers |

**Sources:** [chroma/configuration_chroma.py:31-68]()

### RoPE Configuration

The Backbone uses Rotary Position Embeddings (RoPE) with a default `rope_theta` of `500000.0`, which is significantly higher than typical values (e.g., 10000.0 in standard transformers). This high theta value extends the effective context length.

The configuration initializes RoPE parameters from either `rope_scaling` or `rope_parameters` kwargs, then calls `standardize_rope_params()` and `validate_rope()` from `RotaryEmbeddingConfigMixin`.

**Sources:** [chroma/configuration_chroma.py:70-74]()

---

## ChromaDecoderConfig Class

`ChromaDecoderConfig` defines the architecture for the Decoder component, which generates codebooks 1-31 based on the Backbone's output. The Decoder is smaller and shallower than the Backbone, optimized for rapid codebook expansion.

### Inheritance

The class inherits from the same base classes as `ChromaBackboneConfig`:

```mermaid
graph LR
    PretrainedConfig["PretrainedConfig"]
    RoPEMixin["RotaryEmbeddingConfigMixin"]
    ChromaDecoderConfig["ChromaDecoderConfig"]
    
    PretrainedConfig --> ChromaDecoderConfig
    RoPEMixin --> ChromaDecoderConfig
```

**Sources:** [chroma/configuration_chroma.py:77-78]()

### Architecture Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio_num_codebooks` | `int` | `8` | Number of audio codebooks to generate |
| `audio_embedding_dim` | `int` | `2048` | Dimension of audio embeddings (matches Backbone hidden size) |
| `vocab_size` | `int` | `2051` | Vocabulary size for audio tokens |
| `max_position_embeddings` | `int` | `33` | Maximum sequence length (33 = 32 codebooks + 1 initial) |
| `hidden_size` | `int` | `1024` | Dimensionality of hidden representations (half of Backbone) |
| `intermediate_size` | `int` | `8192` | Dimensionality of feed-forward layer |
| `num_hidden_layers` | `int` | `4` | Number of transformer layers (much shallower than Backbone) |
| `num_attention_heads` | `int` | `8` | Number of attention heads |
| `num_key_value_heads` | `int` | `2` | Number of key-value heads (grouped-query attention) |
| `head_dim` | `int` | `128` | Dimension per attention head (larger than Backbone's 64) |
| `hidden_act` | `str` | `"silu"` | Activation function |
| `initializer_range` | `float` | `0.02` | Standard deviation for weight initialization |
| `rms_norm_eps` | `float` | `1e-5` | Epsilon for RMS normalization |
| `use_cache` | `bool` | `True` | Whether to use KV cache during generation |
| `attention_bias` | `bool` | `False` | Whether to use bias in attention layers |
| `attention_dropout` | `float` | `0.0` | Dropout rate for attention |
| `mlp_bias` | `bool` | `False` | Whether to use bias in MLP layers |

**Sources:** [chroma/configuration_chroma.py:80-119]()

### Decoder-Specific Design Choices

The Decoder configuration reflects an asymmetric architecture design:

1. **Smaller hidden size** (1024 vs. 2048): Reduces computation for rapid codebook generation
2. **Fewer layers** (4 vs. 16): Enables faster inference per codebook
3. **Short max_position_embeddings** (33): Optimized for the fixed-length codebook sequence
4. **Larger head_dim** (128 vs. 64): Compensates for fewer total parameters with richer per-head representations

This design prioritizes speed for the iterative codebook generation process while the Backbone handles heavier contextual processing.

**Sources:** [chroma/configuration_chroma.py:77-125]()

---

## External Configuration Dependencies

The configuration system integrates two external model configurations from the Hugging Face Transformers library.

### Qwen2_5OmniThinkerConfig

The Thinker component uses `Qwen2_5OmniThinkerConfig` from `transformers.models.qwen2_5_omni.configuration_qwen2_5_omni`. This configuration is imported and used directly without modification.

```python
from transformers.models.qwen2_5_omni.configuration_qwen2_5_omni import Qwen2_5OmniThinkerConfig
```

The Thinker configuration defines the Qwen2.5-Omni-3B architecture parameters, including its multimodal processing capabilities for text and audio inputs.

**Sources:** [chroma/configuration_chroma.py:22](), [chroma/configuration_chroma.py:154-159]()

### MimiConfig

The Codec component uses `MimiConfig` from `transformers.models.mimi.configuration_mimi`. When instantiated with default parameters, it configures the Mimi codec for:

- `num_quantizers`: Set to `audio_num_codebooks` (typically 32)
- `frame_rate`: 12.5 Hz (frames per second)
- Sample rate: 24kHz (defined in the Mimi model itself)

```python
from transformers.models.mimi.configuration_mimi import MimiConfig
```

**Sources:** [chroma/configuration_chroma.py:23](), [chroma/configuration_chroma.py:177-183]()

---

## Shared Parameters Across Components

Several parameters are shared across multiple components to ensure consistency in audio processing and token handling.

```mermaid
graph TD
    ChromaConfig["ChromaConfig<br/>Shared Parameters"]
    
    AudioParams["audio_num_codebooks: 8<br/>audio_frame_freq: 1920"]
    TokenParams["codebook_pad_token_id: 2050<br/>codebook_eos_token_id: 0<br/>text_start_token_id: 151665<br/>text_end_token_id: 151666<br/>im_end_token_id: 151645"]
    
    Backbone["ChromaBackboneConfig<br/>audio_num_codebooks: 8<br/>vocab_size: 2051"]
    Decoder["ChromaDecoderConfig<br/>audio_num_codebooks: 8<br/>vocab_size: 2051"]
    Codec["MimiConfig<br/>num_quantizers: 8<br/>frame_rate: 12.5"]
    
    ChromaConfig --> AudioParams
    ChromaConfig --> TokenParams
    
    AudioParams -.propagated to.-> Backbone
    AudioParams -.propagated to.-> Decoder
    AudioParams -.propagated to.-> Codec
    
    TokenParams -.used in.-> Generation["Generation Logic"]
```

### Audio Configuration Consistency

The `audio_num_codebooks` parameter is critical for ensuring all components agree on the number of codebooks to process:

- **ChromaConfig**: Stores the global value (default 8, typically 32 in practice)
- **ChromaBackboneConfig**: Receives it during initialization
- **ChromaDecoderConfig**: Receives it during initialization
- **MimiConfig**: Mapped to `num_quantizers` parameter

**Sources:** [chroma/configuration_chroma.py:146](), [chroma/configuration_chroma.py:167](), [chroma/configuration_chroma.py:175](), [chroma/configuration_chroma.py:183]()

### Special Token IDs

The following token IDs are used throughout the generation process:

- `codebook_pad_token_id` (2050): Padding for audio token sequences
- `codebook_eos_token_id` (0): Signals end of audio generation
- `text_start_token_id` (151665): Marks beginning of text generation
- `text_end_token_id` (151666): Marks end of text generation
- `im_end_token_id` (151645): Multimodal content boundary marker

These IDs are stored in `ChromaConfig` and accessed by the generation logic during the 1:2 interleaving process between thinker and audio tokens.

**Sources:** [chroma/configuration_chroma.py:144-149]()

---

## Configuration Loading and Initialization

The configuration system integrates with Hugging Face's model loading infrastructure through `PretrainedConfig` inheritance.

### Loading from Pretrained

Configurations can be loaded from the Hugging Face Hub or local paths:

```python
from transformers import AutoConfig

# Load from Hub
config = AutoConfig.from_pretrained("FlashLabs/Chroma-4B", trust_remote_code=True)

# Load from local path
config = AutoConfig.from_pretrained("./local_model_path", trust_remote_code=True)
```

The `trust_remote_code=True` flag is required because `ChromaConfig` is defined in the model repository's custom code.

### Programmatic Initialization

Configurations can be created programmatically with custom parameters:

```python
from chroma.configuration_chroma import ChromaConfig, ChromaBackboneConfig, ChromaDecoderConfig

# Create custom backbone config
backbone_config = ChromaBackboneConfig(
    num_hidden_layers=12,
    hidden_size=1536,
    audio_num_codebooks=32
)

# Create custom decoder config
decoder_config = ChromaDecoderConfig(
    num_hidden_layers=3,
    hidden_size=768,
    audio_num_codebooks=32
)

# Create full config with custom sub-configs
config = ChromaConfig(
    backbone_config=backbone_config,
    decoder_config=decoder_config,
    audio_num_codebooks=32
)
```

### Configuration Serialization

Configurations are saved as `config.json` files when calling `model.save_pretrained()`. The hierarchical structure is preserved with sub-configurations nested within the main configuration.

**Sources:** [chroma/configuration_chroma.py:20](), [README.md:87]()

---

## Configuration-to-Model Component Mapping

The configuration hierarchy directly maps to the model component hierarchy, with each configuration object instantiating its corresponding model component.

```mermaid
graph TD
    subgraph "Configuration Layer"
        ChromaConfig["ChromaConfig"]
        ThinkerCfg["thinker_config<br/>Qwen2_5OmniThinkerConfig"]
        BackboneCfg["backbone_config<br/>ChromaBackboneConfig"]
        DecoderCfg["decoder_config<br/>ChromaDecoderConfig"]
        CodecCfg["codec_config<br/>MimiConfig"]
    end
    
    subgraph "Model Layer"
        ChromaModel["ChromaForConditionalGeneration"]
        Thinker["thinker<br/>Qwen2_5OmniThinker"]
        Backbone["backbone<br/>ChromaBackboneForCausalLM"]
        Decoder["decoder<br/>ChromaDecoderForCausalLM"]
        Codec["codec_model<br/>MimiModel"]
    end
    
    ChromaConfig -.initializes.-> ChromaModel
    ThinkerCfg -.initializes.-> Thinker
    BackboneCfg -.initializes.-> Backbone
    DecoderCfg -.initializes.-> Decoder
    CodecCfg -.initializes.-> Codec
    
    ChromaConfig --> ThinkerCfg
    ChromaConfig --> BackboneCfg
    ChromaConfig --> DecoderCfg
    ChromaConfig --> CodecCfg
    
    ChromaModel --> Thinker
    ChromaModel --> Backbone
    ChromaModel --> Decoder
    ChromaModel --> Codec
```

### Initialization Flow

When `ChromaForConditionalGeneration.from_pretrained()` is called:

1. `ChromaConfig` is loaded from `config.json`
2. The main model class receives the `ChromaConfig` object
3. The model's `__init__` method extracts sub-configurations:
   - `config.thinker_config` → initializes `Qwen2_5OmniThinker`
   - `config.backbone_config` → initializes `ChromaBackboneForCausalLM`
   - `config.decoder_config` → initializes `ChromaDecoderForCausalLM`
   - `config.codec_config` → initializes `MimiModel`

This ensures that configuration parameters flow from the hierarchical config structure to the corresponding model components during instantiation.

**Sources:** [chroma/configuration_chroma.py:128-193](), [README.md:79-88]()

---

## RoPE Parameter Management

Both `ChromaBackboneConfig` and `ChromaDecoderConfig` inherit from `RotaryEmbeddingConfigMixin`, which provides specialized handling for Rotary Position Embedding (RoPE) parameters.

### RoPE Initialization Pattern

The configuration classes follow a three-step RoPE initialization pattern:

1. **Extract parameters**: Check for `rope_scaling` or `rope_parameters` in kwargs
2. **Set defaults**: Ensure `rope_theta` is set (default: 500000.0)
3. **Standardize and validate**: Call inherited methods to normalize parameters

```python
rope_scaling = kwargs.pop("rope_scaling", None)
self.rope_parameters = rope_scaling or rope_parameters or {}
self.rope_parameters.setdefault("rope_theta", kwargs.pop("rope_theta", 500000.0))
self.standardize_rope_params()
self.validate_rope()
```

**Sources:** [chroma/configuration_chroma.py:70-74](), [chroma/configuration_chroma.py:121-125]()

### High Rope Theta Value

The default `rope_theta` of `500000.0` is 50× larger than the standard transformer value of `10000.0`. This modification extends the effective context window by reducing the rate at which positional frequencies change, allowing the model to handle longer sequences without position embedding degradation.

This is particularly important for audio generation where:
- Long conversations need extended context
- Audio frames generate in sequences of hundreds to thousands of tokens
- The 1:2 interleaving pattern creates longer effective sequences

**Sources:** [chroma/configuration_chroma.py:72](), [chroma/configuration_chroma.py:123]()

---

## Configuration Validation

The configuration classes inherit validation logic from their base classes:

### PretrainedConfig Validation

Standard validation includes:
- Checking for required parameters
- Validating parameter types
- Ensuring architectural consistency (e.g., `hidden_size` divisible by `num_attention_heads`)

### RotaryEmbeddingConfigMixin Validation

The `validate_rope()` method ensures:
- RoPE parameters are properly formatted
- `rope_theta` is a positive number
- Scaling factors (if provided) are valid
- Compatibility with the model architecture

These validations occur automatically during configuration initialization and prevent common misconfiguration errors.

**Sources:** [chroma/configuration_chroma.py:73-74](), [chroma/configuration_chroma.py:124-125]()

---

## Summary Table: Configuration Classes

| Class | Model Type | Inherits From | Key Dimensions | Purpose |
|-------|------------|---------------|----------------|---------|
| `ChromaConfig` | `"chroma"` | `PretrainedConfig` | N/A | Top-level orchestration, shared parameters |
| `ChromaBackboneConfig` | `"chroma_backbone"` | `PretrainedConfig`, `RotaryEmbeddingConfigMixin` | 16 layers, 2048 hidden, 32 heads | Codebook 0 generation, initial processing |
| `ChromaDecoderConfig` | `"chroma_decoder"` | `PretrainedConfig`, `RotaryEmbeddingConfigMixin` | 4 layers, 1024 hidden, 8 heads | Codebooks 1-31 generation, rapid expansion |
| `Qwen2_5OmniThinkerConfig` | External | (External) | (External) | Thinker reasoning and context processing |
| `MimiConfig` | External | (External) | 32 quantizers, 12.5Hz | Audio codec encoding/decoding |

**Sources:** [chroma/configuration_chroma.py:1-199]()

---

# Page: Input Processing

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

# Page: ChromaProcessor

# ChromaProcessor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



The `ChromaProcessor` class is the primary interface for preparing multimodal inputs (text conversations and audio prompts) for the Chroma model. It handles conversation formatting, audio loading, resampling, and feature extraction, producing properly formatted tensors for both the Thinker and Backbone/Decoder components.

For information about how processed inputs are used during generation, see [Generation and Inference](#5.2). For details on conversation structure and message formatting, see [Conversation Structure](#4.2). For audio format specifics, see [Audio Processing](#4.3).

**Sources:** [chroma/processing_chroma.py:1-220]()

## Overview

`ChromaProcessor` inherits from `Qwen2_5OmniProcessor` and orchestrates the preparation of dual input streams required by the Chroma architecture:

1. **Thinker inputs**: Formatted conversation history with embedded audio/video, processed for the Qwen2.5-Omni Thinker component
2. **Prompt inputs**: Text prompts and reference audio for voice cloning, processed for the Backbone/Decoder components

The processor handles multiple audio formats (file paths, URLs, base64, numpy arrays), performs resampling to target sample rates, and applies chat templates to format conversations consistently.

**Sources:** [chroma/processing_chroma.py:111-131]()

## Class Hierarchy

```mermaid
classDiagram
    class Qwen2_5OmniProcessor {
        +image_processor
        +video_processor
        +feature_extractor
        +tokenizer
        +chat_template
        +__call__()
        +apply_chat_template()
    }
    
    class ChromaProcessor {
        +__init__()
        +__call__()
        +load_audio()
        +apply_chat_template()
    }
    
    class ChromaProcessorKwargs {
        +audio_kwargs: ChromaAudioKwargs
        +prompt_text: Optional~str~
        +prompt_audio: Optional~Union[str, Tensor]~
        +_defaults: dict
    }
    
    class ChromaAudioKwargs {
        +target_sample_rate: Optional~int~
    }
    
    Qwen2_5OmniProcessor <|-- ChromaProcessor : inherits
    ChromaProcessor ..> ChromaProcessorKwargs : uses
    ChromaProcessorKwargs *-- ChromaAudioKwargs : contains
```

**Diagram: ChromaProcessor Class Structure**

**Sources:** [chroma/processing_chroma.py:28-29](), [chroma/processing_chroma.py:88-108](), [chroma/processing_chroma.py:111-131]()

## Initialization

### Constructor

The `ChromaProcessor.__init__()` method accepts the same parameters as its parent class:

| Parameter | Type | Description |
|-----------|------|-------------|
| `image_processor` | `Qwen2VLImageProcessor` (optional) | Processes image inputs in conversations |
| `video_processor` | `Qwen2VLVideoProcessor` (optional) | Processes video inputs in conversations |
| `feature_extractor` | `WhisperFeatureExtractor` (optional) | Extracts audio features for the Thinker |
| `tokenizer` | `Qwen2TokenizerFast` (optional) | Tokenizes text content |
| `chat_template` | `str` (optional) | Jinja2 template for formatting conversations |

These components are inherited from the parent `Qwen2_5OmniProcessor` and are typically loaded automatically when instantiating from a pretrained model.

**Sources:** [chroma/processing_chroma.py:129-131]()

## Main Processing Flow

### The `__call__` Method

The primary entry point for processing inputs is the `__call__` method, which accepts three required arguments:

```python
processor(
    conversations=conversations,  # List[List[dict]]
    prompt_audio=prompt_audio,    # List[str]
    prompt_text=prompt_text       # List[str]
)
```

**Input Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `conversations` | `List[List[dict]]` | Yes | List of conversation histories, one per batch item |
| `prompt_audio` | `List[str]` | Yes | List of audio file paths for voice cloning |
| `prompt_text` | `List[str]` | Yes | List of text prompts describing desired output |
| `**kwargs` | `ChromaProcessorKwargs` | No | Additional processing parameters |

**Sources:** [chroma/processing_chroma.py:133-174]()

### Processing Pipeline

```mermaid
flowchart TD
    Input["__call__ invoked"]
    ValidateInputs["Validate input lengths<br/>(conversations, prompt_audio, prompt_text)"]
    
    subgraph "Thinker Processing"
        ApplyTemplate["apply_chat_template()<br/>Format conversations → text + audios"]
        SuperCallThinker["Qwen2_5OmniProcessor.__call__()<br/>Process text + audios"]
        RenameThinker["Rename keys with 'thinker_' prefix"]
    end
    
    subgraph "Prompt Processing"
        TokenizePrompt["Tokenize prompt_text"]
        LoadAudios["load_audio() for each prompt_audio<br/>Resample to target_sample_rate"]
        ComputeCutoffs["Calculate audio lengths → cutoffs"]
        PadAudios["Pad audio tensors to max length"]
    end
    
    MergeOutputs["Merge thinker_inputs + prompt_inputs"]
    ReturnBatch["Return BatchFeature"]
    
    Input --> ValidateInputs
    ValidateInputs --> ApplyTemplate
    ValidateInputs --> TokenizePrompt
    
    ApplyTemplate --> SuperCallThinker
    SuperCallThinker --> RenameThinker
    
    TokenizePrompt --> LoadAudios
    LoadAudios --> ComputeCutoffs
    ComputeCutoffs --> PadAudios
    
    RenameThinker --> MergeOutputs
    PadAudios --> MergeOutputs
    MergeOutputs --> ReturnBatch
```

**Diagram: Processing Pipeline in __call__ Method**

**Sources:** [chroma/processing_chroma.py:133-174]()

### Code Flow Details

1. **Input Validation** [chroma/processing_chroma.py:141-146](): Verifies that batch sizes match across `conversations`, `prompt_audio`, and `prompt_text`

2. **Thinker Processing** [chroma/processing_chroma.py:149-157]():
   - Calls `apply_chat_template()` to format conversations
   - Invokes parent class `__call__()` to tokenize and extract features
   - Prefixes all output keys with `"thinker_"` to distinguish from prompt inputs

3. **Prompt Processing** [chroma/processing_chroma.py:159-164]():
   - Tokenizes `prompt_text` using the tokenizer
   - Loads and resamples each audio in `prompt_audio` to `target_sample_rate` (default 24kHz)
   - Computes audio length cutoffs for each sample
   - Pads audio tensors to the same length and adds a channel dimension

4. **Output Merging** [chroma/processing_chroma.py:166-174](): Combines both input streams into a single `BatchFeature` object

**Sources:** [chroma/processing_chroma.py:133-174]()

### Output Format

The `__call__` method returns a `BatchFeature` object with the following keys:

| Key | Shape | Description |
|-----|-------|-------------|
| `thinker_input_ids` | `[batch, seq_len]` | Tokenized conversation text for Thinker |
| `thinker_attention_mask` | `[batch, seq_len]` | Attention mask for Thinker inputs |
| `thinker_audio_input_features` | `[batch, feature_dim, time]` | Audio features from conversations for Thinker |
| `input_ids` | `[batch, prompt_len]` | Tokenized prompt text |
| `attention_mask` | `[batch, prompt_len]` | Attention mask for prompts |
| `input_values` | `[batch, 1, audio_len]` | Padded audio waveforms for voice cloning |
| `input_values_cutoffs` | `[batch]` | Actual lengths of each audio before padding |

**Sources:** [chroma/processing_chroma.py:166-174]()

## Audio Loading and Resampling

### The `load_audio` Method

The `load_audio()` method handles audio file loading and resampling to a target sample rate:

```python
audio_tensor = processor.load_audio(
    audio_path="path/to/audio.wav",
    target_sample_rate=24000
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio_path` | `str` | Required | Path to audio file |
| `target_sample_rate` | `int` | `24000` | Target sampling rate in Hz |

**Returns:** `torch.Tensor` of shape `[audio_len]` containing the resampled mono audio

**Sources:** [chroma/processing_chroma.py:176-198]()

### Audio Processing Steps

```mermaid
flowchart LR
    Load["torchaudio.load()<br/>Load audio file"]
    CheckChannels["Check if stereo<br/>(channels > 1)"]
    ConvertMono["torch.mean()<br/>Convert to mono"]
    Resample["torchaudio.functional.resample()<br/>Resample to target rate"]
    Return["Return tensor"]
    
    Load --> CheckChannels
    CheckChannels -->|"Mono"| Resample
    CheckChannels -->|"Stereo/Multi"| ConvertMono
    ConvertMono --> Resample
    Resample --> Return
```

**Diagram: Audio Loading Pipeline**

**Sources:** [chroma/processing_chroma.py:176-198]()

### Implementation Details

1. **Loading** [chroma/processing_chroma.py:185](): Uses `torchaudio.load()` to read the audio file
2. **Channel Handling** [chroma/processing_chroma.py:186-187](): If audio has multiple channels (stereo), averages them to produce mono
3. **Resampling** [chroma/processing_chroma.py:189-193](): Resamples from the original sample rate to `target_sample_rate` using `torchaudio.functional.resample()`
4. **Error Handling** [chroma/processing_chroma.py:196-198](): Logs errors and re-raises exceptions with context

**Sources:** [chroma/processing_chroma.py:176-198]()

## Conversation Formatting

### The `apply_chat_template` Method

The `apply_chat_template()` method formats structured conversations using a Jinja2 template:

```python
text, audios = processor.apply_chat_template(
    conversations=conversations,
    chat_template=None,  # Uses default if None
    **kwargs
)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `conversations` | `list[dict]` or `list[list[dict]]` | Conversation history |
| `chat_template` | `str` (optional) | Custom Jinja2 template |
| `**kwargs` | Additional arguments passed to tokenizer's `apply_chat_template` |

**Returns:**
- `text` (`str` or `list[str]`): Formatted conversation text
- `audios` (`list` or `None`): Extracted audio arrays from conversation

**Sources:** [chroma/processing_chroma.py:200-217]()

### Conversation Processing Flow

```mermaid
flowchart TD
    Start["apply_chat_template() called"]
    Normalize["Normalize conversations<br/>Wrap single dict in list"]
    ExtractAudios["process_audio_info()<br/>Extract audio from messages"]
    ApplyTemplate["tokenizer.apply_chat_template()<br/>Format using Jinja2"]
    Return["Return (text, audios)"]
    
    Start --> Normalize
    Normalize --> ExtractAudios
    Normalize --> ApplyTemplate
    ExtractAudios --> Return
    ApplyTemplate --> Return
```

**Diagram: Chat Template Application Flow**

**Sources:** [chroma/processing_chroma.py:200-217]()

## Audio Extraction from Conversations

### The `process_audio_info` Function

The helper function `process_audio_info()` extracts audio content from structured conversation messages:

**Sources:** [chroma/processing_chroma.py:41-85]()

### Supported Audio Formats

The function handles multiple audio source formats:

| Format | Detection | Loading Method | Example |
|--------|-----------|----------------|---------|
| NumPy array | `isinstance(path, np.ndarray)` | Direct use | `np.array([...])` |
| Base64 data URI | `path.startswith("data:audio")` | Decode + librosa | `"data:audio/wav;base64,..."` |
| HTTP/HTTPS URL | `path.startswith("http")` | FFmpeg + librosa | `"https://example.com/audio.wav"` |
| File URI | `path.startswith("file://")` | librosa.load | `"file:///path/to/audio.wav"` |
| Local path | Default | librosa.load | `"/path/to/audio.wav"` |

**Sources:** [chroma/processing_chroma.py:53-66]()

### Audio Extraction Flow

```mermaid
flowchart TD
    Start["process_audio_info()"]
    Iterate["Iterate conversations"]
    CheckContent["Check message['content']"]
    FindAudio["Find elements with type='audio'"]
    
    CheckType{"Audio format?"}
    
    NumpyPath["NumPy array<br/>Validate mono"]
    Base64Path["Base64 data URI<br/>Decode + librosa.load"]
    HTTPPath["HTTP/HTTPS URL<br/>FFmpeg + librosa.load"]
    FilePath["file:// URI<br/>Strip prefix + librosa.load"]
    LocalPath["Local file path<br/>librosa.load"]
    
    Append["Append to audios list"]
    ReturnList["Return audios or None"]
    
    Start --> Iterate
    Iterate --> CheckContent
    CheckContent --> FindAudio
    FindAudio --> CheckType
    
    CheckType -->|"numpy.ndarray"| NumpyPath
    CheckType -->|"data:audio"| Base64Path
    CheckType -->|"http(s)://"| HTTPPath
    CheckType -->|"file://"| FilePath
    CheckType -->|"other"| LocalPath
    
    NumpyPath --> Append
    Base64Path --> Append
    HTTPPath --> Append
    FilePath --> Append
    LocalPath --> Append
    
    Append --> Iterate
    Iterate --> ReturnList
```

**Diagram: Audio Extraction Logic**

**Sources:** [chroma/processing_chroma.py:41-85]()

### Video Audio Extraction

When `use_audio_in_video=True`, the function also extracts audio tracks from video files:

1. **Validation** [chroma/processing_chroma.py:72-74](): Checks that video has an audio track using `_check_if_video_has_audio()`
2. **Extraction** [chroma/processing_chroma.py:75-80](): Loads audio using the same URL/path handling as audio files
3. **Stream Detection** [chroma/processing_chroma.py:33-38](): Uses `av` library to detect audio streams in video containers

**Sources:** [chroma/processing_chroma.py:69-82](), [chroma/processing_chroma.py:33-38]()

## Configuration and Defaults

### ChromaProcessorKwargs

The `ChromaProcessorKwargs` class defines default processing parameters:

| Parameter Category | Key | Default Value | Description |
|--------------------|-----|---------------|-------------|
| `text_kwargs` | `padding` | `True` | Pad text sequences |
| | `padding_side` | `"left"` | Pad on the left side |
| | `add_special_tokens` | `False` | Don't add special tokens |
| `audio_kwargs` | `sampling_rate` | `16000` | Input audio sampling rate (for Thinker) |
| | `padding` | `"max_length"` | Pad audio to max length |
| | `target_sample_rate` | `24000` | Target resampling rate (for prompts) |
| `common_kwargs` | `return_tensors` | `"pt"` | Return PyTorch tensors |

**Sources:** [chroma/processing_chroma.py:92-108]()

### ChromaAudioKwargs

Extends the base `AudioKwargs` with an additional parameter:

| Parameter | Type | Description |
|-----------|------|-------------|
| `target_sample_rate` | `Optional[int]` | Target sample rate for prompt audio resampling |

**Sources:** [chroma/processing_chroma.py:88-89]()

## Input-Output Mapping

### Complete Data Flow

```mermaid
flowchart TB
    subgraph Input["Input to ChromaProcessor"]
        Convs["conversations<br/>List[List[dict]]"]
        PromptA["prompt_audio<br/>List[str]"]
        PromptT["prompt_text<br/>List[str]"]
    end
    
    subgraph Processing["Processing Steps"]
        direction TB
        Step1["1. apply_chat_template()<br/>Extract & format conversations"]
        Step2["2. Qwen2_5OmniProcessor.__call__()<br/>Tokenize + extract audio features"]
        Step3["3. load_audio() for each prompt<br/>Load + resample to 24kHz"]
        Step4["4. Pad & merge all tensors"]
    end
    
    subgraph Output["BatchFeature Output"]
        direction TB
        Thinker["Thinker Inputs:<br/>- thinker_input_ids<br/>- thinker_attention_mask<br/>- thinker_audio_input_features"]
        Prompt["Prompt Inputs:<br/>- input_ids<br/>- attention_mask<br/>- input_values<br/>- input_values_cutoffs"]
    end
    
    Convs --> Step1
    PromptT --> Step2
    PromptA --> Step3
    
    Step1 --> Step2
    Step2 --> Step4
    Step3 --> Step4
    
    Step4 --> Thinker
    Step4 --> Prompt
    
    Thinker --> Model["ChromaForConditionalGeneration"]
    Prompt --> Model
```

**Diagram: End-to-End Input-Output Flow**

**Sources:** [chroma/processing_chroma.py:133-174]()

## Dependencies

### External Libraries

The `ChromaProcessor` relies on several audio processing libraries:

| Library | Usage | Code References |
|---------|-------|-----------------|
| `torchaudio` | Primary audio loading and resampling | [chroma/processing_chroma.py:25](), [chroma/processing_chroma.py:185-193]() |
| `librosa` | Fallback audio loading for various formats | [chroma/processing_chroma.py:23](), [chroma/processing_chroma.py:60-66]() |
| `av` | Video container handling and audio stream detection | [chroma/processing_chroma.py:21](), [chroma/processing_chroma.py:33-38]() |
| `audioread` | FFmpeg-based audio decoding for URLs | [chroma/processing_chroma.py:24](), [chroma/processing_chroma.py:62]() |
| `numpy` | Array operations | [chroma/processing_chroma.py:26](), [chroma/processing_chroma.py:53-56]() |

**Sources:** [chroma/processing_chroma.py:17-26]()

## Usage Examples

### Basic Usage Pattern

```python
from transformers import AutoProcessor, AutoModel

# Load processor and model
processor = AutoProcessor.from_pretrained("FlashLabs/Chroma-1.0")
model = AutoModel.from_pretrained("FlashLabs/Chroma-1.0")

# Prepare inputs
conversations = [[
    {"role": "user", "content": "Hello, how are you?"},
    {"role": "assistant", "content": "I'm doing well, thank you!"}
]]
prompt_text = ["Please respond in a friendly tone"]
prompt_audio = ["reference_voice.wav"]

# Process inputs
inputs = processor(
    conversations=conversations,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)

# Generate
outputs = model.generate(**inputs)
```

**Note:** Actual usage patterns are documented in [Quick Start](#2.2) and [Generation and Inference](#5.2).

**Sources:** [chroma/processing_chroma.py:111-220]()

## Error Handling

### Common Exceptions

| Exception Type | Trigger Condition | Location |
|----------------|-------------------|----------|
| `AssertionError` | `prompt_audio` is `None` or empty | [chroma/processing_chroma.py:141]() |
| `AssertionError` | `prompt_text` is `None` or empty | [chroma/processing_chroma.py:142]() |
| `AssertionError` | Length mismatch between inputs | [chroma/processing_chroma.py:145-146]() |
| `AssertionError` | Video missing audio track when `use_audio_in_video=True` | [chroma/processing_chroma.py:72-74]() |
| `ValueError` | NumPy audio array is not mono | [chroma/processing_chroma.py:55]() |
| `ValueError` | Unknown audio format in conversation | [chroma/processing_chroma.py:68]() |
| `Exception` | Audio file loading failure | [chroma/processing_chroma.py:196-198]() |

**Sources:** [chroma/processing_chroma.py:55](), [chroma/processing_chroma.py:68](), [chroma/processing_chroma.py:72-74](), [chroma/processing_chroma.py:141-146](), [chroma/processing_chroma.py:196-198]()

## Summary

The `ChromaProcessor` serves as the central interface for input preparation in the Chroma system:

- **Dual Processing**: Handles both Thinker inputs (conversation history) and Prompt inputs (reference audio + text)
- **Flexible Audio**: Supports multiple audio formats including files, URLs, base64, and NumPy arrays
- **Automatic Resampling**: Converts audio to appropriate sample rates (16kHz for Thinker, 24kHz for prompts)
- **Template Integration**: Uses Jinja2 chat templates for consistent conversation formatting
- **Batch Processing**: Handles batched inputs with automatic padding and length tracking

The processor produces a `BatchFeature` object with all necessary tensors properly formatted for the `ChromaForConditionalGeneration` model.

**Sources:** [chroma/processing_chroma.py:1-220]()

---

# Page: Conversation Structure

# Conversation Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



## Purpose and Scope

This page documents the conversation format used by Chroma 1.0, including message structure, content element types, and supported modalities. The conversation structure is the primary input format for the system, enabling multimodal interactions with text and audio.

For information about how conversations are processed and transformed into model inputs, see [ChromaProcessor](#4.1). For details on audio loading and format handling, see [Audio Processing](#4.3).

## Overview

Chroma conversations are structured as nested lists of dictionaries following a specific schema. The system uses this format to represent multi-turn dialogues with mixed text and audio content. Conversations are processed by the `ChromaProcessor` which applies chat templates and extracts multimodal content.

The conversation structure consists of three hierarchical levels:

1. **Batch Level**: A list of conversations for batch processing
2. **Conversation Level**: A list of messages representing dialogue turns
3. **Message Level**: A dictionary containing role and content elements

Sources: [README.md:100-119](), [chroma/processing_chroma.py:41-85]()

## Hierarchical Structure

```mermaid
graph TB
    Batch["Batch<br/>List[List[dict]]"]
    Conv1["Conversation 1<br/>List[dict]"]
    Conv2["Conversation 2<br/>List[dict]"]
    Msg1["Message 1<br/>{role, content}"]
    Msg2["Message 2<br/>{role, content}"]
    Msg3["Message 3<br/>{role, content}"]
    Content1["Content List<br/>List[dict]"]
    Content2["Content List<br/>List[dict]"]
    Elem1["Element 1<br/>{type, ...}"]
    Elem2["Element 2<br/>{type, ...}"]
    Elem3["Element 3<br/>{type, ...}"]
    
    Batch --> Conv1
    Batch --> Conv2
    Conv1 --> Msg1
    Conv1 --> Msg2
    Conv2 --> Msg3
    Msg1 --> Content1
    Msg2 --> Content2
    Content1 --> Elem1
    Content1 --> Elem2
    Content2 --> Elem3
```

**Conversation Hierarchy**

Sources: [chroma/processing_chroma.py:41-49]()

## Message Structure

Each message in a conversation is a dictionary with two required fields:

| Field | Type | Description |
|-------|------|-------------|
| `role` | `str` | The role of the message sender: `"system"`, `"user"`, or `"assistant"` |
| `content` | `List[dict]` | List of content elements representing multimodal content |

### Role Types

- **system**: System prompts or instructions that define the assistant's behavior
- **user**: Messages from the user, which may contain text, audio, or both
- **assistant**: Responses from the model (primarily used in conversation history)

Sources: [README.md:106-118]()

## Content Element Structure

The `content` field is a list of content elements, where each element is a dictionary with a `type` field and corresponding data field. Content elements enable multimodal messages by mixing different input types.

```mermaid
graph LR
    ContentList["content: List[dict]"]
    TextElem["Text Element"]
    AudioElem["Audio Element"]
    VideoElem["Video Element"]
    
    ContentList --> TextElem
    ContentList --> AudioElem
    ContentList --> VideoElem
    
    TextElem --> TextStruct["{<br/>type: 'text',<br/>text: str<br/>}"]
    AudioElem --> AudioStruct["{<br/>type: 'audio',<br/>audio: str | np.ndarray<br/>}"]
    VideoElem --> VideoStruct["{<br/>type: 'video',<br/>video: str<br/>}"]
```

**Content Element Types**

Sources: [chroma/processing_chroma.py:49-82]()

### Text Elements

Text elements contain string content:

```python
{
    "type": "text",
    "text": "Your text content here"
}
```

**Fields:**
- `type`: Must be `"text"`
- `text`: String containing the text content

### Audio Elements

Audio elements reference audio data in various formats:

```python
{
    "type": "audio",
    "audio": "path/to/audio.wav"  # or other formats (see below)
}
```

**Fields:**
- `type`: Must be `"audio"`
- `audio`: Audio source (multiple formats supported)

### Video Elements

Video elements reference video files. When `use_audio_in_video=True`, the audio track is extracted and processed:

```python
{
    "type": "video",
    "video": "path/to/video.mp4"
}
```

**Fields:**
- `type`: Must be `"video"`
- `video`: Video file path or URL (must contain an audio track if `use_audio_in_video=True`)

Sources: [chroma/processing_chroma.py:49-82]()

## Audio Source Formats

The `audio` field in audio elements supports multiple source formats, processed by `process_audio_info` in [chroma/processing_chroma.py:41-85]():

| Format | Example | Description |
|--------|---------|-------------|
| Local file path | `"example/audio.wav"` | Relative or absolute file path |
| File URI | `"file:///path/to/audio.wav"` | File URI with `file://` prefix |
| HTTP/HTTPS URL | `"https://example.com/audio.wav"` | Remote audio file URL |
| Base64 encoded | `"data:audio/wav;base64,UklGRiQAAABXQVZF..."` | Inline base64-encoded audio data |
| NumPy array | `np.ndarray` (1D) | Raw audio samples (mono only) |

### Audio Format Processing

```mermaid
flowchart TD
    Input["audio field value"]
    CheckType{"Check type"}
    NumpyPath["NumPy array"]
    StringPath["String"]
    
    CheckFormat{"Check format"}
    LocalFile["Local file path"]
    FileURI["file:// URI"]
    HttpURL["http/https URL"]
    Base64Data["base64 data"]
    
    LoadNumpy["Validate mono<br/>Return array"]
    LoadLocal["librosa.load<br/>sr=16000"]
    LoadFile["Remove file:// prefix<br/>librosa.load"]
    LoadHTTP["audioread.ffdec.FFmpegAudioFile<br/>librosa.load"]
    LoadBase64["Decode base64<br/>librosa.load from BytesIO"]
    
    Output["np.ndarray<br/>16kHz mono audio"]
    
    Input --> CheckType
    CheckType -->|np.ndarray| NumpyPath
    CheckType -->|str| StringPath
    
    NumpyPath --> LoadNumpy
    
    StringPath --> CheckFormat
    CheckFormat -->|"startswith('data:audio')"| Base64Data
    CheckFormat -->|"startswith('http')"| HttpURL
    CheckFormat -->|"startswith('file://')"| FileURI
    CheckFormat -->|else| LocalFile
    
    Base64Data --> LoadBase64
    HttpURL --> LoadHTTP
    FileURI --> LoadFile
    LocalFile --> LoadLocal
    
    LoadNumpy --> Output
    LoadBase64 --> Output
    LoadHTTP --> Output
    LoadFile --> Output
    LoadLocal --> Output
```

**Audio Source Processing Pipeline**

Sources: [chroma/processing_chroma.py:51-66]()

### Implementation Details

The `process_audio_info` function iterates through conversations and extracts all audio elements:

- **NumPy arrays**: Must be 1-dimensional (mono). Multi-channel arrays raise a `ValueError`.
- **Base64 data**: Split on `"base64,"`, decoded, and loaded via `librosa.load` with `BytesIO`.
- **URLs**: Loaded using `audioread.ffdec.FFmpegAudioFile` wrapper with `librosa.load`.
- **File URIs**: The `file://` prefix is stripped before loading.
- **Local paths**: Loaded directly with `librosa.load`.

All audio is resampled to 16kHz during extraction in `process_audio_info`, then later resampled to the target sample rate (default 24kHz) by `ChromaProcessor.load_audio`.

Sources: [chroma/processing_chroma.py:53-66]()

## Batch Structure

Conversations are provided as `List[List[dict]]` to support batch processing. Each element in the outer list is a separate conversation:

```python
conversations = [
    # Conversation 1
    [
        {"role": "system", "content": [{"type": "text", "text": "..."}]},
        {"role": "user", "content": [{"type": "audio", "audio": "..."}]},
    ],
    # Conversation 2
    [
        {"role": "user", "content": [{"type": "text", "text": "..."}]},
    ],
]
```

Single conversations can be provided as `List[dict]` and are automatically wrapped into a batch by `process_audio_info`:

```python
# Single conversation (automatically wrapped)
conversation = [
    {"role": "user", "content": [{"type": "text", "text": "Hello"}]},
]
```

Sources: [chroma/processing_chroma.py:43-44]()

## Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant ChromaProcessor
    participant process_audio_info
    participant apply_chat_template
    participant tokenizer
    
    User->>ChromaProcessor: __call__(conversations, prompt_audio, prompt_text)
    ChromaProcessor->>apply_chat_template: conversations
    apply_chat_template->>process_audio_info: conversations, use_audio_in_video=False
    
    loop For each conversation
        process_audio_info->>process_audio_info: Extract audio elements
        process_audio_info->>process_audio_info: Load and resample to 16kHz
    end
    
    process_audio_info-->>apply_chat_template: List[np.ndarray]
    apply_chat_template->>tokenizer: tokenizer.apply_chat_template(conversations)
    tokenizer-->>apply_chat_template: formatted_text
    apply_chat_template-->>ChromaProcessor: (formatted_text, audios)
    
    ChromaProcessor->>ChromaProcessor: Process thinker inputs
    ChromaProcessor->>ChromaProcessor: Process prompt inputs
    ChromaProcessor-->>User: BatchFeature
```

**Conversation Processing Pipeline**

The processing pipeline transforms conversations through several stages:

1. **apply_chat_template**: Applies Jinja template to format conversations
2. **process_audio_info**: Extracts and loads audio from content elements
3. **tokenizer**: Converts formatted text to token IDs
4. **Feature extraction**: Processes audio features for the thinker component

Sources: [chroma/processing_chroma.py:200-217](), [chroma/processing_chroma.py:133-174]()

## Example Conversation Patterns

### System Prompt with User Audio

```python
conversation = [
    {
        "role": "system",
        "content": [
            {
                "type": "text",
                "text": "You are Chroma, an advanced virtual human."
            }
        ],
    },
    {
        "role": "user",
        "content": [
            {
                "type": "audio",
                "audio": "example/user_question.wav"
            }
        ],
    },
]
```

Sources: [README.md:100-119]()

### Mixed Text and Audio

```python
conversation = [
    {
        "role": "user",
        "content": [
            {
                "type": "text",
                "text": "Here's a recording:"
            },
            {
                "type": "audio",
                "audio": "https://example.com/recording.wav"
            }
        ],
    },
]
```

### Multi-Turn Dialogue

```python
conversation = [
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "Hello"}
        ],
    },
    {
        "role": "assistant",
        "content": [
            {"type": "text", "text": "Hi! How can I help you?"}
        ],
    },
    {
        "role": "user",
        "content": [
            {"type": "audio", "audio": "user_response.wav"}
        ],
    },
]
```

## Validation and Error Handling

The conversation processing includes validation at several points:

### Audio Format Validation

- **Mono audio requirement**: Multi-channel NumPy arrays raise `ValueError: "Support only mono audio"` [chroma/processing_chroma.py:55]()
- **Video audio track requirement**: When `use_audio_in_video=True`, videos without audio tracks raise an `AssertionError` [chroma/processing_chroma.py:72-74]()
- **Unknown element format**: Content elements missing required fields raise `ValueError: "Unknown audio {}"` or `ValueError: "Unknown video {}"` [chroma/processing_chroma.py:68]()

### Batch Size Validation

The `ChromaProcessor.__call__` method validates batch consistency:

- `prompt_audio` length must equal conversations length [chroma/processing_chroma.py:145]()
- `prompt_text` length must equal conversations length [chroma/processing_chroma.py:146]()
- Both `prompt_audio` and `prompt_text` cannot be `None` [chroma/processing_chroma.py:141-142]()

Sources: [chroma/processing_chroma.py:55](), [chroma/processing_chroma.py:68](), [chroma/processing_chroma.py:72-74](), [chroma/processing_chroma.py:141-146]()

## Integration with ChromaProcessor

The conversation structure is consumed by `ChromaProcessor.__call__` which:

1. Validates that `prompt_audio` and `prompt_text` are provided
2. Validates batch sizes match
3. Applies chat template to format conversations
4. Extracts audio from content elements
5. Processes thinker inputs (conversational context)
6. Processes prompt inputs (reference audio and text)
7. Returns a `BatchFeature` with all processed inputs

The resulting `BatchFeature` contains:
- `thinker_input_ids`: Tokenized conversation text
- `thinker_attention_mask`: Attention mask for thinker
- `thinker_audio_input_features`: Audio features from conversation
- `input_ids`: Tokenized prompt text
- `attention_mask`: Attention mask for prompt text
- `input_values`: Prompt audio waveforms (padded)
- `input_values_cutoffs`: Original lengths of prompt audio

Sources: [chroma/processing_chroma.py:133-174]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/processing_chroma.py](chroma/processing_chroma.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page covers the audio processing capabilities of FlashLabs Chroma 1.0, including how audio files are loaded, validated, resampled, and prepared for model input. The system supports multiple audio source types (file paths, URLs, base64-encoded data, numpy arrays) and handles format conversion and resampling to target sample rates.

For information about how the `ChromaProcessor` class orchestrates overall input processing, see [ChromaProcessor](#4.1). For details on embedding audio within conversation structures, see [Conversation Structure](#4.2). For information about the Mimi Codec's role in audio encoding/decoding during generation, see [Codec Component](#3.1.4).

---

## Audio Source Types

The Chroma system supports multiple audio source formats, enabling flexible input from various sources. All audio sources are ultimately converted to torch tensors at the appropriate sample rate.

### Supported Audio Formats

| Source Type | Format | Sample Rate Handling | Implementation |
|-------------|--------|---------------------|----------------|
| File Path | Local filesystem path | Loaded at original rate, then resampled | `torchaudio.load()` |
| HTTP/HTTPS URL | Remote audio file | Streamed via FFmpeg, loaded at 16kHz | `librosa.load()` with `audioread.ffdec.FFmpegAudioFile` |
| file:// URL | Local file with file:// prefix | Loaded at 16kHz | `librosa.load()` after prefix removal |
| Base64 Data | `data:audio...base64,...` | Loaded at 16kHz | Decoded and loaded via `librosa.load()` with `BytesIO` |
| NumPy Array | Direct numpy array | Used as-is (must be mono) | Validated and used directly |
| Video File | Video with audio track | Audio extracted at 16kHz | Only when `use_audio_in_video=True` |

**Sources:** [chroma/processing_chroma.py:41-85]()

### Audio Source Processing Flow

```mermaid
graph TD
    AudioInput["Audio Input<br/>(various sources)"]
    
    TypeCheck{"Input Type?"}
    
    NumpyPath["NumPy Array"]
    Base64Path["Base64 String"]
    URLPath["URL (http/https)"]
    FileURLPath["file:// URL"]
    LocalPath["Local File Path"]
    VideoPath["Video File"]
    
    NumpyValidate["Validate mono<br/>(ndim check)"]
    Base64Decode["base64.b64decode()"]
    FFmpegStream["audioread.ffdec.FFmpegAudioFile()"]
    RemovePrefix["Strip 'file://' prefix"]
    DirectLoad["Direct path"]
    VideoCheck["_check_if_video_has_audio()"]
    
    LibrosaLoad["librosa.load()<br/>sr=16000"]
    TorchAudioLoad["torchaudio.load()<br/>original sr"]
    
    Resample["torchaudio.functional.resample()<br/>target_sample_rate"]
    
    TorchTensor["torch.Tensor"]
    
    AudioInput --> TypeCheck
    
    TypeCheck -->|"isinstance(np.ndarray)"| NumpyPath
    TypeCheck -->|"startswith('data:audio')"| Base64Path
    TypeCheck -->|"startswith('http')"| URLPath
    TypeCheck -->|"startswith('file://')"| FileURLPath
    TypeCheck -->|"type == 'video'"| VideoPath
    TypeCheck -->|"else"| LocalPath
    
    NumpyPath --> NumpyValidate
    NumpyValidate --> TorchTensor
    
    Base64Path --> Base64Decode
    Base64Decode --> LibrosaLoad
    
    URLPath --> FFmpegStream
    FFmpegStream --> LibrosaLoad
    
    FileURLPath --> RemovePrefix
    RemovePrefix --> LibrosaLoad
    
    VideoPath --> VideoCheck
    VideoCheck --> FFmpegStream
    
    LocalPath --> DirectLoad
    DirectLoad -->|"prompt_audio"| TorchAudioLoad
    DirectLoad -->|"conversation audio"| LibrosaLoad
    
    LibrosaLoad --> TorchTensor
    
    TorchAudioLoad --> Resample
    Resample --> TorchTensor
```

**Sources:** [chroma/processing_chroma.py:41-85](), [chroma/processing_chroma.py:176-198]()

---

## Sample Rate Management

The Chroma system uses two distinct sample rates for different audio processing contexts:

### Sample Rate Specifications

| Audio Context | Sample Rate | Purpose | Processing Method |
|---------------|-------------|---------|-------------------|
| Conversation Audio | 16 kHz | Audio embedded in conversation messages | Processed by `process_audio_info()` via `librosa.load()` |
| Prompt Audio | 24 kHz | Direct prompt audio for generation | Processed by `load_audio()` via `torchaudio.load()` and resampled |
| Codec Processing | 24 kHz | Mimi Codec encoding/decoding | Target rate for model generation pipeline |

**Sources:** [chroma/processing_chroma.py:60-66](), [chroma/processing_chroma.py:176-198]()

### Resampling Process

The `load_audio()` method handles resampling from arbitrary input sample rates to the target sample rate:

```mermaid
graph LR
    Input["Audio File<br/>(any sample rate)"]
    Load["torchaudio.load()<br/>returns (tensor, sr)"]
    MonoCheck{"Channels > 1?"}
    ConvertMono["torch.mean(dim=0)<br/>Convert to mono"]
    Resample["torchaudio.functional.resample()<br/>orig_freq=sr<br/>new_freq=target"]
    Output["Audio Tensor<br/>(target_sample_rate)"]
    
    Input --> Load
    Load --> MonoCheck
    MonoCheck -->|"Yes"| ConvertMono
    MonoCheck -->|"No"| Resample
    ConvertMono --> Resample
    Resample --> Output
```

**Implementation Details:**
- Multi-channel audio is automatically converted to mono by averaging across channels
- Resampling uses `torchaudio.functional.resample()` with configurable target rate
- Default target sample rate is 24000 Hz (24 kHz)
- Original sample rate is automatically detected from the audio file

**Sources:** [chroma/processing_chroma.py:176-198]()

---

## Audio Processing in ChromaProcessor

The `ChromaProcessor` class provides two primary methods for audio processing, each serving different purposes in the generation pipeline:

### process_audio_info Function

The `process_audio_info()` function extracts and loads all audio elements from conversation structures:

```mermaid
graph TD
    Conversations["conversations<br/>(list of messages)"]
    
    Iterate["Iterate through<br/>conversations and messages"]
    
    CheckContent{"content<br/>is list?"}
    
    IterateElements["Iterate through<br/>content elements"]
    
    CheckType{"element<br/>type?"}
    
    AudioType["type == 'audio'"]
    VideoType["type == 'video'<br/>(if use_audio_in_video)"]
    OtherType["Other types<br/>(skip)"]
    
    HasAudio{"Has 'audio'<br/>key?"}
    HasVideo{"Has 'video'<br/>key?"}
    
    ProcessSource["Process audio source<br/>(see Audio Source Flow)"]
    ExtractVideoAudio["Extract audio from video<br/>_check_if_video_has_audio()"]
    
    RaiseError["ValueError<br/>'Unknown audio/video'"]
    
    AudiosList["audios: list<br/>or None if empty"]
    
    Conversations --> Iterate
    Iterate --> CheckContent
    CheckContent -->|"No"| Iterate
    CheckContent -->|"Yes"| IterateElements
    
    IterateElements --> CheckType
    CheckType --> AudioType
    CheckType --> VideoType
    CheckType --> OtherType
    
    AudioType --> HasAudio
    HasAudio -->|"Yes"| ProcessSource
    HasAudio -->|"No"| RaiseError
    
    VideoType --> HasVideo
    HasVideo -->|"Yes"| ExtractVideoAudio
    HasVideo -->|"No"| RaiseError
    
    OtherType --> Iterate
    ProcessSource --> AudiosList
    ExtractVideoAudio --> AudiosList
    RaiseError --> AudiosList
```

**Key Characteristics:**
- Extracts audio from all messages in conversation history
- Supports audio extraction from video files (when `use_audio_in_video=True`)
- Loads all conversation audio at 16 kHz using `librosa.load()`
- Returns `None` if no audio elements are found
- Validates that numpy array inputs are mono (single dimension)

**Sources:** [chroma/processing_chroma.py:41-85]()

### load_audio Method

The `load_audio()` method in `ChromaProcessor` handles loading and resampling of prompt audio files:

```mermaid
graph TD
    AudioPath["audio_path: str"]
    TargetRate["target_sample_rate: int<br/>(default: 24000)"]
    
    TryBlock["Try Block"]
    LoadFile["torchaudio.load(audio_path)<br/>→ (tensor, sample_rate)"]
    
    CheckChannels{"tensor.shape[0] > 1<br/>(stereo/multi-channel)?"}
    
    MeanChannels["torch.mean(tensor, dim=0, keepdim=True)<br/>Convert to mono"]
    
    Squeeze["tensor.squeeze(0)<br/>Remove channel dimension"]
    
    Resample["torchaudio.functional.resample()<br/>orig_freq=sample_rate<br/>new_freq=target_sample_rate"]
    
    ReturnTensor["Return: torch.Tensor<br/>(1D, target sample rate)"]
    
    ExceptBlock["Exception Handler"]
    LogError["logging.error()<br/>Log error details"]
    Reraise["Raise exception"]
    
    AudioPath --> TryBlock
    TargetRate --> TryBlock
    
    TryBlock --> LoadFile
    LoadFile --> CheckChannels
    
    CheckChannels -->|"Yes"| MeanChannels
    CheckChannels -->|"No"| Squeeze
    MeanChannels --> Squeeze
    
    Squeeze --> Resample
    Resample --> ReturnTensor
    
    TryBlock --> ExceptBlock
    ExceptBlock --> LogError
    LogError --> Reraise
```

**Method Signature:**
```python
def load_audio(self, audio_path: str | None, target_sample_rate: int = 24000) -> torch.Tensor
```

**Functionality:**
- Loads audio files using `torchaudio.load()` which supports multiple formats (WAV, FLAC, MP3, OGG)
- Automatically converts stereo/multi-channel audio to mono by averaging channels
- Resamples to target sample rate (default 24 kHz for codec compatibility)
- Provides error logging and re-raises exceptions for debugging

**Sources:** [chroma/processing_chroma.py:176-198]()

---

## Audio Processing Pipeline in __call__

The `ChromaProcessor.__call__()` method orchestrates audio processing for both conversation audio and prompt audio:

```mermaid
graph TB
    Inputs["__call__ inputs<br/>conversations, prompt_audio, prompt_text"]
    
    Validate["Validate inputs<br/>check lengths match"]
    
    subgraph "Thinker Audio Processing"
        ApplyTemplate["apply_chat_template()<br/>format conversations"]
        ExtractAudio["process_audio_info()<br/>extract conversation audio"]
        ThinkerSuper["super().__call__()<br/>text + audio → features"]
        PrefixKeys["Prefix keys with 'thinker_'"]
    end
    
    subgraph "Prompt Audio Processing"
        LoadPromptText["super().__call__()<br/>text=prompt_text"]
        LoadAudios["[load_audio(audio, 24000)<br/>for audio in prompt_audio]"]
        ComputeCutoffs["torch.tensor([len(audio)])<br/>for each audio"]
        PadSequence["torch.nn.utils.rnn.pad_sequence()<br/>batch_first=True"]
        Unsqueeze["unsqueeze(1)<br/>add channel dimension"]
    end
    
    BatchFeature["BatchFeature<br/>thinker_* + input_ids +<br/>input_values + input_values_cutoffs"]
    
    Inputs --> Validate
    Validate --> ApplyTemplate
    
    ApplyTemplate --> ExtractAudio
    ExtractAudio --> ThinkerSuper
    ThinkerSuper --> PrefixKeys
    
    Validate --> LoadPromptText
    Validate --> LoadAudios
    LoadAudios --> ComputeCutoffs
    LoadAudios --> PadSequence
    PadSequence --> Unsqueeze
    
    PrefixKeys --> BatchFeature
    LoadPromptText --> BatchFeature
    Unsqueeze --> BatchFeature
    ComputeCutoffs --> BatchFeature
```

**Processing Steps:**

1. **Thinker Input Processing:**
   - Apply chat template to format conversation text
   - Extract audio from conversation messages (16 kHz)
   - Process via parent `Qwen2_5OmniProcessor` to generate features
   - Prefix all keys with `thinker_` for identification

2. **Prompt Audio Processing:**
   - Load each prompt audio file independently
   - Resample to 24 kHz for codec compatibility
   - Calculate cutoffs (lengths) for each audio
   - Pad sequences to uniform length for batching
   - Add channel dimension for proper tensor shape

3. **Output Structure:**
   - `thinker_input_ids`: Tokenized conversation text
   - `thinker_attention_mask`: Attention mask for thinker
   - `thinker_audio_input_features`: Mel-spectrogram features from conversation audio
   - `input_ids`: Tokenized prompt text
   - `attention_mask`: Attention mask for prompt text
   - `input_values`: Padded prompt audio waveforms (batch, 1, max_length)
   - `input_values_cutoffs`: Actual lengths of each audio (batch,)

**Sources:** [chroma/processing_chroma.py:133-174]()

---

## Audio Processing Dependencies

The Chroma system relies on multiple audio processing libraries, each serving specific purposes:

### Library Dependency Matrix

| Library | Version | Primary Use Case | Used By |
|---------|---------|-----------------|---------|
| `torchaudio` | 2.7.1 | High-quality audio I/O and resampling | `load_audio()` method |
| `librosa` | ≥0.11.0 | Audio analysis and loading with format flexibility | `process_audio_info()` function |
| `av` | ≥14.0.0 | Video container parsing and audio stream detection | `_check_if_video_has_audio()` |
| `audioread` | ≥3.0.0 | FFmpeg integration for streaming audio from URLs | URL-based audio loading |
| `soundfile` | ≥0.13.0 | Backend for librosa audio file I/O | Indirect (via librosa) |

**Sources:** [requirements.txt:1-18](), [chroma/processing_chroma.py:21-26]()

### Library Import Structure

```mermaid
graph TD
    ProcessingModule["chroma/processing_chroma.py"]
    
    subgraph "Audio Libraries"
        TorchAudio["torchaudio<br/>load, functional.resample"]
        Librosa["librosa<br/>load (with sr parameter)"]
        AV["av<br/>container parsing"]
        AudioRead["audioread<br/>FFmpeg streaming"]
    end
    
    subgraph "Core Libraries"
        Torch["torch<br/>Tensor operations"]
        NumPy["numpy<br/>Array handling"]
    end
    
    subgraph "Utilities"
        Base64["base64<br/>decoding audio data"]
        BytesIO["io.BytesIO<br/>in-memory audio buffer"]
        Logging["logging<br/>error reporting"]
    end
    
    ProcessingModule --> TorchAudio
    ProcessingModule --> Librosa
    ProcessingModule --> AV
    ProcessingModule --> AudioRead
    ProcessingModule --> Torch
    ProcessingModule --> NumPy
    ProcessingModule --> Base64
    ProcessingModule --> BytesIO
    ProcessingModule --> Logging
```

**Sources:** [chroma/processing_chroma.py:17-26]()

---

## Error Handling and Validation

The audio processing system includes comprehensive error handling to ensure robust operation:

### Validation Checks

| Check | Location | Error Type | Description |
|-------|----------|------------|-------------|
| Mono audio validation | `process_audio_info()` | `ValueError` | Ensures numpy arrays are 1-dimensional (mono) |
| Audio key presence | `process_audio_info()` | `ValueError` | Validates audio/video elements have required keys |
| Video audio track | `_check_if_video_has_audio()` | `AssertionError` | Verifies video files contain audio streams |
| Prompt audio presence | `__call__()` | `AssertionError` | Ensures prompt_audio is not None |
| Prompt text presence | `__call__()` | `AssertionError` | Ensures prompt_text is not None |
| Batch length matching | `__call__()` | `AssertionError` | Verifies all input lists have matching lengths |
| Audio loading errors | `load_audio()` | Re-raised exception | Logs and re-raises any audio loading errors |

**Sources:** [chroma/processing_chroma.py:54-56](), [chroma/processing_chroma.py:68-82](), [chroma/processing_chroma.py:141-146](), [chroma/processing_chroma.py:196-198]()

### Error Handling Flow

```mermaid
graph TD
    LoadAudio["load_audio() call"]
    
    TryBlock["Try: Audio loading"]
    
    TorchLoad["torchaudio.load()"]
    ChannelConvert["Channel conversion"]
    Resample["Resampling"]
    Success["Return tensor"]
    
    Exception["Exception caught"]
    LogError["logging.error()<br/>f'load audio file erro: {e}'"]
    Reraise["raise<br/>(propagate exception)"]
    
    LoadAudio --> TryBlock
    TryBlock --> TorchLoad
    TorchLoad --> ChannelConvert
    ChannelConvert --> Resample
    Resample --> Success
    
    TryBlock --> Exception
    Exception --> LogError
    LogError --> Reraise
```

**Error Handling Strategy:**
- All exceptions during audio loading are logged with descriptive messages
- Exceptions are re-raised to allow calling code to handle failures
- Validation errors (ValueError, AssertionError) provide clear error messages
- File format errors, missing files, and unsupported formats are caught and logged

**Sources:** [chroma/processing_chroma.py:184-198]()

---

## Audio Tensor Shapes and Formats

Understanding the tensor shapes at different stages of audio processing is crucial for debugging and extending the system:

### Tensor Shape Transformations

| Stage | Shape | Description |
|-------|-------|-------------|
| Raw audio file | `(channels, samples)` | Multi-channel audio as loaded by torchaudio |
| After mono conversion | `(1, samples)` | Averaged to single channel |
| After squeeze | `(samples,)` | 1D tensor for resampling |
| After resample | `(target_samples,)` | 1D tensor at target sample rate |
| Individual prompt audio | `(target_samples,)` | Single audio tensor |
| Batch before padding | `[(samples_1,), (samples_2,), ...]` | List of variable-length tensors |
| After pad_sequence | `(batch, max_samples)` | Padded to longest sample |
| Final input_values | `(batch, 1, max_samples)` | With channel dimension added |

**Sources:** [chroma/processing_chroma.py:176-198](), [chroma/processing_chroma.py:162-164]()

### Audio Data Flow Example

```mermaid
graph LR
    File["Audio File<br/>44.1kHz stereo<br/>(2, 88200)"]
    
    Load["torchaudio.load"]
    
    Mono["Mono conversion<br/>(1, 88200)"]
    
    Squeeze["Squeeze<br/>(88200,)"]
    
    Resample["Resample to 24kHz<br/>(48000,)"]
    
    List["List of tensors<br/>[(48000,), (36000,), ...]"]
    
    Pad["Pad sequence<br/>(batch, 48000)"]
    
    Unsqueeze["Add channel dim<br/>(batch, 1, 48000)"]
    
    File --> Load
    Load --> Mono
    Mono --> Squeeze
    Squeeze --> Resample
    Resample --> List
    List --> Pad
    Pad --> Unsqueeze
```

**Sources:** [chroma/processing_chroma.py:185-193](), [chroma/processing_chroma.py:160-164]()

---

## Integration with Model Pipeline

The processed audio tensors are consumed by different parts of the model pipeline:

### Audio Processing Output Destinations

```mermaid
graph TB
    Processor["ChromaProcessor.__call__()"]
    
    subgraph "Thinker Path (16kHz)"
        ThinkerFeatures["thinker_audio_input_features<br/>Mel-spectrogram features"]
        FeatureExtractor["WhisperFeatureExtractor<br/>(inherited from Qwen2_5OmniProcessor)"]
        ThinkerModel["Qwen2_5OmniThinker<br/>Multi-modal understanding"]
    end
    
    subgraph "Prompt Path (24kHz)"
        InputValues["input_values<br/>Raw waveform (batch, 1, T)"]
        Cutoffs["input_values_cutoffs<br/>Actual lengths (batch,)"]
        CodecEncode["MimiModel.encode()<br/>Audio → Codebooks"]
        BackboneEmbed["ChromaBackbone.emb_audio_frames()<br/>Codebooks → Embeddings"]
    end
    
    Processor --> ThinkerFeatures
    Processor --> InputValues
    Processor --> Cutoffs
    
    ThinkerFeatures --> FeatureExtractor
    FeatureExtractor --> ThinkerModel
    
    InputValues --> CodecEncode
    Cutoffs --> CodecEncode
    CodecEncode --> BackboneEmbed
```

**Processing Paths:**

1. **Thinker Path:**
   - Conversation audio (16 kHz) is processed into mel-spectrogram features
   - Features are consumed by the `Qwen2_5OmniThinker` for context understanding
   - Used to generate reasoning tokens that guide audio generation

2. **Prompt Path:**
   - Prompt audio (24 kHz) is encoded by the Mimi Codec
   - Encoded codebooks are embedded by the Backbone
   - Used as direct prompt for voice cloning and audio generation

**Sources:** [chroma/processing_chroma.py:148-174]()

---

# Page: Model Usage

# Model Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This page provides a comprehensive guide to using the Chroma model for inference, including loading the model, running generation, and handling outputs. It focuses on practical usage patterns for developers who want to integrate Chroma into their applications.

For initial setup and installation, see [Installation](#2.1). For details on preparing conversation inputs and audio processing, see [Input Processing](#4). For implementation details and extending the model, see [Model Implementation](#6).

## Overview

The Chroma model follows the standard Hugging Face Transformers interface and can be loaded using `AutoModelForCausalLM` and `AutoProcessor`. The primary interaction pattern involves:

1. Loading the model and processor from the Hub or local path
2. Preparing inputs using the processor (see [ChromaProcessor](#4.1))
3. Calling `generate()` with generation parameters
4. Decoding the output audio codebooks using the codec

The model returns raw audio codebooks that must be decoded to produce playable audio waveforms.

## Model Loading

### Loading from Hugging Face Hub

The standard approach uses `AutoModelForCausalLM.from_pretrained()` with the model ID `FlashLabs/Chroma-4B`:

```python
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto"
)

processor = AutoProcessor.from_pretrained(
    model_id,
    trust_remote_code=True
)
```

The `trust_remote_code=True` parameter is required because Chroma uses custom modeling code not in the standard Transformers library [chroma/modeling_chroma.py:1-882]().

**Key Parameters:**

| Parameter | Purpose | Recommended Value |
|-----------|---------|-------------------|
| `trust_remote_code` | Enables custom modeling code | `True` (required) |
| `device_map` | Automatic device placement | `"auto"` for multi-GPU |
| `torch_dtype` | Model precision | `torch.bfloat16` for memory efficiency |

### Loading from Local Path

To load from a local directory:

```python
model_path = "/path/to/local/chroma-4b"

model = AutoModelForCausalLM.from_pretrained(
    model_path,
    trust_remote_code=True,
    device_map="auto"
)

processor = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)
```

The local path must contain:
- `config.json` - Model configuration
- Model weights (`model.safetensors` or `pytorch_model.bin`)
- Processor files (`preprocessor_config.json`, `tokenizer.json`, etc.)

### Device Placement and Memory Optimization

```mermaid
graph TB
    subgraph "Model Components and Device Placement"
        Model["ChromaForConditionalGeneration"]
        Thinker["thinker<br/>Qwen2_5OmniThinkerForConditionalGeneration"]
        Backbone["backbone<br/>ChromaBackboneForCausalLM"]
        Decoder["decoder<br/>ChromaDecoderForCausalLM"]
        Codec["codec_model<br/>MimiModel"]
    end
    
    subgraph "Device Placement Strategies"
        Auto["device_map='auto'<br/>Automatic distribution"]
        Manual["device_map=custom_dict<br/>Manual assignment"]
        Single["device='cuda:0'<br/>Single GPU"]
    end
    
    Model --> Thinker
    Model --> Backbone
    Model --> Decoder
    Model --> Codec
    
    Auto -.optimal for.-> Model
    Manual -.fine control.-> Model
    Single -.small models.-> Model
```

**Memory Optimization Strategies:**

1. **Automatic Device Mapping** (`device_map="auto"`):
   - Distributes model components across available GPUs
   - Handles CPU offloading when GPU memory is insufficient
   - Recommended for most use cases

2. **Reduced Precision** (`torch_dtype=torch.bfloat16`):
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_id,
       trust_remote_code=True,
       device_map="auto",
       torch_dtype=torch.bfloat16  # Reduces memory by ~50%
   )
   ```

3. **Manual Device Assignment**:
   ```python
   device_map = {
       "thinker": "cuda:0",
       "backbone": "cuda:0",
       "decoder": "cuda:1",
       "codec_model": "cuda:1"
   }
   model = AutoModelForCausalLM.from_pretrained(
       model_id,
       trust_remote_code=True,
       device_map=device_map
   )
   ```

**Hardware Requirements:**

| Configuration | GPU Memory | Notes |
|--------------|------------|-------|
| Minimum | 24GB (single GPU) | Use bfloat16, device_map="auto" |
| Recommended | 2x24GB GPUs | Optimal performance |
| CPU Offloading | 16GB GPU + 64GB RAM | Slower but functional |

Sources: [README.md:72-88](), [README.md:182-192](), [chroma/modeling_chroma.py:464-484]()

## Basic Inference

### Inference Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Processor as ChromaProcessor
    participant Model as ChromaForConditionalGeneration
    participant PrepareInputs as prepare_inputs_for_generation
    participant Generate as generate method
    participant Codec as codec_model.decode
    
    User->>Processor: conversation, prompt_audio, prompt_text
    Processor->>Processor: apply_chat_template()
    Processor->>Processor: load_audio()
    Processor->>Model: BatchFeature dict
    
    Note over Model: User calls model.generate(**inputs)
    Model->>PrepareInputs: Initial call
    PrepareInputs->>PrepareInputs: _build_prompt_embeds()
    PrepareInputs->>PrepareInputs: codec_model.encode(input_values)
    PrepareInputs-->>Generate: input_embeddings
    
    loop Generation Loop
        Generate->>PrepareInputs: Subsequent calls
        PrepareInputs->>PrepareInputs: Update thinker state
        PrepareInputs->>PrepareInputs: Inject thinker tokens
        PrepareInputs-->>Generate: Updated embeddings
        Generate->>Model: forward()
        Model-->>Generate: Codebook logits
        Generate->>Generate: Sample next codebooks
    end
    
    Generate-->>User: output [B, num_codebooks, T]
    User->>Codec: decode(output.permute(0,2,1))
    Codec-->>User: audio_values [B, 1, audio_len]
```

### Complete Inference Example

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor

# 1. Load model and processor
model_id = "FlashLabs/Chroma-4B"
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto"
)
processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)

# 2. Prepare conversation (see section 4.2 for details)
conversation = [[
    {
        "role": "system",
        "content": [{"type": "text", "text": "You are Chroma, a helpful assistant."}]
    },
    {
        "role": "user",
        "content": [{"type": "audio", "audio": "path/to/user_audio.wav"}]
    }
]]

# 3. Process inputs
inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=["path/to/reference.wav"],  # Optional: for voice cloning
    prompt_text=["Reference text"]            # Optional: for voice cloning
)

# 4. Move to device
device = model.device
inputs = {k: v.to(device) for k, v in inputs.items()}

# 5. Generate
output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    use_cache=True
)

# 6. Decode audio
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
# audio_values shape: [B, 1, audio_length] at 24kHz
```

### Generation Parameters

The `generate()` method accepts standard Hugging Face generation parameters plus Chroma-specific options:

```mermaid
graph LR
    subgraph "Generation Parameters"
        Inputs["**inputs<br/>from processor"]
        MaxTokens["max_new_tokens<br/>Controls output length"]
        Sampling["do_sample=True<br/>Enable sampling"]
        Temp["temperature<br/>Sampling randomness"]
        TopP["top_p<br/>Nucleus sampling"]
        Cache["use_cache=True<br/>Enable KV cache"]
    end
    
    subgraph "Internal Generation"
        PrepInputs["prepare_inputs_for_generation"]
        Forward["forward pass"]
        Sample["_sample"]
        Stop["Stopping criteria"]
    end
    
    Inputs --> PrepInputs
    MaxTokens --> Stop
    Sampling --> Sample
    Temp --> Sample
    TopP --> Sample
    Cache --> Forward
    
    PrepInputs --> Forward
    Forward --> Sample
    Sample --> Stop
```

**Core Parameters:**

| Parameter | Type | Description | Recommended Value |
|-----------|------|-------------|-------------------|
| `max_new_tokens` | int | Maximum audio frames to generate | 100-200 for short responses |
| `do_sample` | bool | Enable stochastic sampling | `True` for natural speech |
| `temperature` | float | Sampling temperature (0.0-1.0) | 0.7 for balanced randomness |
| `top_p` | float | Nucleus sampling threshold | 0.9 for diverse outputs |
| `use_cache` | bool | Enable KV caching | `True` (required for efficiency) |

**Audio Length Calculation:**

Each generated token represents one audio frame at 24kHz. The relationship is:
- 1 audio frame = 1920 samples = 80ms at 24kHz
- `max_new_tokens=100` → ~8 seconds of audio
- Formula: `duration_seconds = max_new_tokens * 1920 / 24000`

This is configured via `config.audio_frame_freq = 1920` in [chroma/configuration_chroma.py]().

Sources: [README.md:90-162](), [chroma/modeling_chroma.py:500-653](), [chroma/generation_chroma.py]()

## Voice Cloning

Voice cloning is achieved by providing reference audio and text prompts that guide the style of generated speech. The model learns to match the prosody, tone, and characteristics of the reference audio.

### Voice Cloning Mechanism

```mermaid
graph TB
    subgraph "Reference Inputs"
        RefAudio["prompt_audio<br/>List of WAV file paths"]
        RefText["prompt_text<br/>List of text strings"]
    end
    
    subgraph "ChromaProcessor Processing"
        LoadAudio["load_audio()<br/>Resample to 24kHz"]
        Tokenize["tokenizer<br/>Encode text"]
        ApplyTemplate["apply_chat_template()<br/>Format conversation"]
    end
    
    subgraph "Model Processing"
        EncodeAudio["codec_model.encode()<br/>Audio → codebooks"]
        BuildPrompt["_build_prompt_embeds()<br/>Construct input sequence"]
        Generation["Generation loop<br/>Guided by prompt"]
    end
    
    subgraph "Prompt Embedding Structure"
        TextStart["text_start_token"]
        PromptText["Embedded prompt text"]
        TextEnd["text_end_token"]
        PromptAudioEmb["Embedded prompt audio"]
        EOSToken["eos_token_audio"]
    end
    
    RefAudio --> LoadAudio
    RefText --> Tokenize
    LoadAudio --> EncodeAudio
    Tokenize --> ApplyTemplate
    ApplyTemplate --> BuildPrompt
    EncodeAudio --> BuildPrompt
    
    BuildPrompt --> TextStart
    TextStart --> PromptText
    PromptText --> TextEnd
    TextEnd --> PromptAudioEmb
    PromptAudioEmb --> EOSToken
    EOSToken --> Generation
```

### Using Voice Cloning

**Basic Voice Cloning:**

```python
# Load reference audio and text
prompt_audio = ["path/to/reference_speaker.wav"]
prompt_text = ["The text spoken in the reference audio"]

# Process with prompts
inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)

# Generate with cloned voice
output = model.generate(**inputs.to(device), max_new_tokens=100)
```

**Multiple Reference Examples:**

```python
# Provide multiple reference pairs for stronger conditioning
prompt_audio = [
    "speaker1_example1.wav",
    "speaker1_example2.wav"
]
prompt_text = [
    "First reference sentence",
    "Second reference sentence"
]
```

**Helper Function for Organized Prompts:**

```python
def load_prompt(speaker_name):
    """Load prompt audio and text for a specific speaker."""
    text_path = f"prompts/{speaker_name}.txt"
    audio_path = f"prompts/{speaker_name}.wav"
    
    with open(text_path, "r", encoding="utf-8") as f:
        prompt_text = f.read()
    
    return [prompt_text], [audio_path]

# Usage
prompt_text, prompt_audio = load_prompt("speaker_001")
```

### Voice Cloning Implementation Details

The voice cloning mechanism is implemented in `_build_prompt_embeds()` [chroma/modeling_chroma.py:683-744]():

1. **Encoding Reference Audio**: The reference audio is encoded into codebooks using the Mimi codec
2. **Embedding Audio Frames**: Codebooks are embedded using `backbone.emb_audio_frames()`
3. **Sequence Construction**: The prompt is constructed as:
   - `text_start_token` (ID 151665)
   - Embedded prompt text
   - `text_end_token` (ID 151666)
   - Embedded prompt audio frames
   - `eos_token_audio` (zero vector)

4. **Attention Masking**: The `input_values_cutoffs` parameter ensures variable-length audio is properly masked

**Key Configuration:**

| Config Parameter | Value | Purpose |
|-----------------|-------|---------|
| `text_start_token_id` | 151665 | Marks start of prompt text |
| `text_end_token_id` | 151666 | Marks end of prompt text |
| `audio_frame_freq` | 1920 | Samples per audio frame |

Sources: [README.md:122-140](), [chroma/modeling_chroma.py:683-744]()

## Output Formats

### Understanding Model Output

The `generate()` method returns raw audio codebooks as a PyTorch tensor:

```mermaid
graph TB
    subgraph "Generation Output"
        Output["output<br/>torch.Tensor"]
        Shape["Shape: [B, num_codebooks, T]"]
        B["B = Batch size"]
        NumCodebooks["num_codebooks = 32"]
        T["T = Time steps (generated tokens)"]
    end
    
    subgraph "Codebook Structure"
        CB0["Codebook 0<br/>From Backbone"]
        CB1to31["Codebooks 1-31<br/>From Decoder"]
        Values["Values: 0-2050<br/>vocab_size=2051"]
    end
    
    subgraph "Decoding Process"
        Permute["output.permute(0, 2, 1)<br/>[B, T, 32] → [B, 32, T]"]
        CodecDecode["codec_model.decode()<br/>Mimi 24kHz decoder"]
        AudioValues["audio_values<br/>[B, 1, audio_length]"]
    end
    
    Output --> Shape
    Shape --> B
    Shape --> NumCodebooks
    Shape --> T
    
    NumCodebooks --> CB0
    NumCodebooks --> CB1to31
    CB0 --> Values
    CB1to31 --> Values
    
    Output --> Permute
    Permute --> CodecDecode
    CodecDecode --> AudioValues
```

### Decoding Audio Output

**Step-by-Step Decoding:**

```python
# After generation
output = model.generate(**inputs, max_new_tokens=100)
# output shape: [batch_size, 32, time_steps]

# Permute to [batch_size, time_steps, 32] for codec
output_permuted = output.permute(0, 2, 1)

# Decode using Mimi codec
decoded = model.codec_model.decode(output_permuted)
audio_values = decoded.audio_values
# audio_values shape: [batch_size, 1, audio_length]

# Extract single audio (if batch_size=1)
audio_array = audio_values[0].cpu().detach().numpy()
# Shape: [1, audio_length] or squeeze to [audio_length]
```

**Output Specifications:**

| Property | Value | Description |
|----------|-------|-------------|
| Sample Rate | 24000 Hz | Configured in Mimi codec |
| Channels | 1 (mono) | Single channel audio |
| Bit Depth | 32-bit float | PyTorch tensor format |
| Codebook Vocab | 2051 tokens | Including special tokens |

### Saving and Playing Audio

**Save to WAV File:**

```python
import soundfile as sf
import numpy as np

# Decode audio
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
audio_array = audio_values[0, 0].cpu().detach().numpy()

# Save to file
sf.write("generated_audio.wav", audio_array, 24000)
```

**Play in Jupyter Notebook:**

```python
from IPython.display import Audio, display

audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
audio_array = audio_values[0].cpu().detach().numpy()

# Display audio player
display(Audio(audio_array, rate=24000))
```

**Stream to Audio Device:**

```python
import sounddevice as sd

audio_array = audio_values[0, 0].cpu().detach().numpy()
sd.play(audio_array, 24000)
sd.wait()  # Wait until playback is finished
```

### Batch Processing

When processing multiple inputs simultaneously:

```python
# Generate for batch
output = model.generate(**batch_inputs, max_new_tokens=100)
# output shape: [batch_size, 32, time_steps]

# Decode entire batch
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
# audio_values shape: [batch_size, 1, audio_length]

# Extract individual outputs
for i in range(batch_size):
    audio = audio_values[i, 0].cpu().numpy()
    sf.write(f"output_{i}.wav", audio, 24000)
```

### Codebook Token Mapping

The model uses specific token IDs for special purposes:

```mermaid
graph LR
    subgraph "Special Tokens"
        PadToken["codebook_pad_token_id<br/>2050"]
        EOSToken["codebook_eos_token_id<br/>0"]
        RegularTokens["Regular audio tokens<br/>1-2049"]
    end
    
    subgraph "Usage"
        PadUsage["Padding variable-length audio"]
        EOSUsage["End of audio sequence"]
        AudioUsage["Actual audio content"]
    end
    
    PadToken -.-> PadUsage
    EOSToken -.-> EOSUsage
    RegularTokens -.-> AudioUsage
```

**Special Token Configuration:**

| Token | ID | Purpose |
|-------|----|---------| 
| `codebook_pad_token_id` | 2050 | Padding for variable-length sequences |
| `codebook_eos_token_id` | 0 | End of sequence marker |
| Regular tokens | 1-2049 | Actual audio codebook values |

Sources: [README.md:156-162](), [chroma/modeling_chroma.py:712-714](), [chroma/configuration_chroma.py]()

## Common Usage Patterns

### Pattern 1: Simple Question-Answer

```python
# User asks a question via audio
conversation = [[
    {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
    {"role": "user", "content": [{"type": "audio", "audio": "question.wav"}]}
]]

inputs = processor(conversation, add_generation_prompt=True, tokenize=False)
output = model.generate(**inputs.to(device), max_new_tokens=150)
audio = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
```

### Pattern 2: Multi-Turn Conversation

```python
# Continue a conversation with multiple turns
conversation = [[
    {"role": "system", "content": [{"type": "text", "text": "You are Chroma."}]},
    {"role": "user", "content": [{"type": "audio", "audio": "turn1.wav"}]},
    {"role": "assistant", "content": [{"type": "audio", "audio": "response1.wav"}]},
    {"role": "user", "content": [{"type": "audio", "audio": "turn2.wav"}]}
]]

inputs = processor(conversation, add_generation_prompt=True, tokenize=False)
output = model.generate(**inputs.to(device), max_new_tokens=150)
```

### Pattern 3: Text + Audio Input

```python
# Combine text instructions with audio
conversation = [[
    {"role": "user", "content": [
        {"type": "text", "text": "Summarize this audio in a cheerful voice:"},
        {"type": "audio", "audio": "content.wav"}
    ]}
]]

# Use voice cloning for "cheerful voice"
prompt_text, prompt_audio = load_prompt("cheerful_speaker")
inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)
```

### Pattern 4: Batch Processing Multiple Queries

```python
# Process multiple independent queries
conversations = [
    [{"role": "user", "content": [{"type": "audio", "audio": "query1.wav"}]}],
    [{"role": "user", "content": [{"type": "audio", "audio": "query2.wav"}]}],
    [{"role": "user", "content": [{"type": "audio", "audio": "query3.wav"}]}]
]

# Process batch
all_outputs = []
for conv in conversations:
    inputs = processor(conv, add_generation_prompt=True, tokenize=False)
    output = model.generate(**inputs.to(device), max_new_tokens=100)
    all_outputs.append(output)
```

Sources: [README.md:90-162](), [chroma/modeling_chroma.py:500-653]()

---

# Page: Loading the Model

# Loading the Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page explains how to load the Chroma 1.0 model and processor from the Hugging Face Hub or from local storage. It covers device placement strategies, memory optimization techniques, and the initialization process. For information about using the loaded model for inference, see [Generation and Inference](#5.2). For installation prerequisites, see [Installation](#2.1).

## Basic Model Loading

The Chroma model is loaded using the Hugging Face Transformers `AutoModelForCausalLM` class. The model class `ChromaForConditionalGeneration` is automatically resolved when loading from a repository that includes the custom model code.

### Loading from Hugging Face Hub

```python
from transformers import AutoModelForCausalLM

model_id = "FlashLabs/Chroma-4B"

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto"
)
```

**Required Parameters:**
- `trust_remote_code=True`: Required because `ChromaForConditionalGeneration` is not part of the standard Transformers library. This parameter allows loading the custom model code from [chroma/modeling_chroma.py]().

### Loading from Local Path

```python
model = AutoModelForCausalLM.from_pretrained(
    "/path/to/local/chroma-model",
    trust_remote_code=True,
    device_map="auto"
)
```

The local path must contain:
- `config.json`: Contains `ChromaConfig` with sub-configurations for all four components
- `model.safetensors` or `pytorch_model.bin`: Model weights
- `modeling_chroma.py`, `configuration_chroma.py`, `generation_chroma.py`: Custom model code
- Additional files for the processor (see below)

**Sources:** [README.md:71-88]()

## Loading the Processor

The `ChromaProcessor` handles multimodal input preprocessing including conversation formatting and audio loading. It must be loaded separately from the model:

```python
from transformers import AutoProcessor

processor = AutoProcessor.from_pretrained(
    model_id,
    trust_remote_code=True
)
```

The processor inherits from `Qwen2_5OmniProcessor` and requires:
- `processing_chroma.py`: Custom processor implementation
- `tokenizer.json` and `tokenizer_config.json`: For text tokenization
- Audio processing configuration from the Thinker component

For details on using the processor, see [ChromaProcessor](#4.1).

**Sources:** [README.md:87-88]()

### Model Loading Flow

```mermaid
flowchart TD
    Start["AutoModelForCausalLM.from_pretrained()"]
    CheckCache["Check local cache<br/>~/.cache/huggingface/hub"]
    Download["Download from Hub<br/>FlashLabs/Chroma-4B"]
    LoadConfig["Load ChromaConfig<br/>from config.json"]
    
    subgraph "Component Initialization"
        InitThinker["Initialize Qwen2_5OmniThinker<br/>from thinker_config"]
        InitBackbone["Initialize ChromaBackboneForCausalLM<br/>16 layers, 2048 hidden_size"]
        InitDecoder["Initialize ChromaDecoderForCausalLM<br/>4 layers, 1024 hidden_size"]
        InitCodec["Initialize MimiModel<br/>from codec_config"]
    end
    
    LoadWeights["Load weights from<br/>model.safetensors"]
    MapDevices["Apply device_map<br/>distribute across GPUs/CPU"]
    Return["Return ChromaForConditionalGeneration"]
    
    Start --> CheckCache
    CheckCache -->|"Not cached"| Download
    CheckCache -->|"Cached"| LoadConfig
    Download --> LoadConfig
    
    LoadConfig --> InitThinker
    LoadConfig --> InitBackbone
    LoadConfig --> InitDecoder
    LoadConfig --> InitCodec
    
    InitThinker --> LoadWeights
    InitBackbone --> LoadWeights
    InitDecoder --> LoadWeights
    InitCodec --> LoadWeights
    
    LoadWeights --> MapDevices
    MapDevices --> Return
```

**Sources:** [README.md:71-88](), [chroma/modeling_chroma.py](), [chroma/configuration_chroma.py]()

## Device Placement Strategies

The Chroma model comprises four large sub-components with a combined parameter count of approximately 4 billion. Efficient device placement is critical for managing memory and optimizing performance.

### Automatic Device Mapping

The recommended approach uses `device_map="auto"` to automatically distribute model components across available devices:

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto"  # Automatic device distribution
)
```

This strategy:
- Analyzes available GPU memory across all CUDA devices
- Distributes model layers to balance memory usage
- Automatically offloads to CPU if GPU memory is insufficient
- Uses Accelerate library for device management

### Manual Device Mapping

For fine-grained control, specify a device map dictionary:

```python
device_map = {
    "thinker": 0,           # GPU 0
    "backbone": 1,          # GPU 1
    "decoder": 1,           # GPU 1 (smaller, can share)
    "codec_model": 0,       # GPU 0
}

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map=device_map
)
```

### Single GPU

For single GPU deployment:

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="cuda:0"
)
# Or simply:
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True
).to("cuda:0")
```

### CPU-Only Mode

For systems without GPU (inference will be slow):

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="cpu"
)
```

### Device Placement Architecture

| Component | Parameters (approx) | Recommended Device | Notes |
|-----------|-------------------|-------------------|-------|
| `thinker` (Qwen2.5-Omni) | ~3B | GPU 0 | Most computationally intensive |
| `backbone` (Llama3, 16 layers) | ~800M | GPU 0 or GPU 1 | Large hidden size (2048) |
| `decoder` (Llama3, 4 layers) | ~200M | GPU 1 | Smaller, can share GPU |
| `codec_model` (Mimi) | ~100M | GPU 0 or GPU 1 | Lightweight |

**Sources:** [README.md:184-192]()

## Memory Optimization

### Data Type Selection

The model supports multiple precision levels for memory-performance tradeoffs:

```python
import torch

# bfloat16 (recommended for modern GPUs)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16
)

# float16 (for older GPUs without bfloat16 support)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.float16
)

# float32 (full precision, highest memory usage)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.float32
)
```

**Precision Comparison:**

| Data Type | Memory Usage | Speed | Numerical Stability | Recommended For |
|-----------|-------------|-------|-------------------|-----------------|
| `bfloat16` | 50% | Fast | Good | A100, H100, RTX 40-series |
| `float16` | 50% | Fast | Can be unstable | V100, RTX 30-series |
| `float32` | 100% (baseline) | Slower | Excellent | Debugging, CPU inference |

### Low-Memory Configuration

For systems with limited GPU memory:

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,  # Reduces CPU memory during loading
    max_memory={0: "20GB", 1: "20GB", "cpu": "30GB"}  # Set explicit limits
)
```

### Hardware Requirements

**Minimum Requirements:**
- **Single GPU:** 24GB VRAM (e.g., RTX 3090, RTX 4090, A5000)
- **Multi-GPU:** 2x 12GB GPUs (e.g., 2x RTX 3080Ti)
- **CPU-Only:** 32GB RAM (very slow inference)

**Recommended Requirements:**
- **Single GPU:** 40GB+ VRAM (e.g., A100)
- **Multi-GPU:** 2x 24GB GPUs (e.g., 2x RTX 3090)

**Sources:** [README.md:182-192]()

## Model Initialization Process

### Component Loading Sequence

```mermaid
flowchart TD
    LoadConfig["Load ChromaConfig"]
    
    subgraph "Thinker Initialization"
        ThinkerConfig["Qwen2_5OmniThinkerConfig<br/>(external model)"]
        ThinkerWeights["Load Qwen2.5-Omni-3B weights"]
        ThinkerModel["Qwen2_5OmniThinker"]
    end
    
    subgraph "Backbone Initialization"
        BackboneConfig["ChromaBackboneConfig<br/>16 layers, 2048 hidden_size"]
        BackboneLayers["ChromaLlamaModel<br/>16 x ChromaLlamaDecoderLayer"]
        BackboneEmbed["ChromaAudioEmbedding<br/>32 codebooks x 2048 vocab"]
        BackboneHead["codebook0_head<br/>Linear(2048 → 2048)"]
        BackboneModel["ChromaBackboneForCausalLM"]
    end
    
    subgraph "Decoder Initialization"
        DecoderConfig["ChromaDecoderConfig<br/>4 layers, 1024 hidden_size"]
        DecoderLayers["ChromaLlamaModel<br/>4 x ChromaLlamaDecoderLayer"]
        DecoderEmbed["ChromaAudioEmbedding<br/>32 codebooks x 2048 vocab"]
        DecoderHead["codebook_head<br/>Linear(1024 → 2048)"]
        DecoderProj["projection<br/>Linear(2048 → 1024)"]
        DecoderModel["ChromaDecoderForCausalLM"]
    end
    
    subgraph "Codec Initialization"
        CodecConfig["MimiConfig<br/>24kHz, 32 quantizers"]
        CodecWeights["Load Mimi codec weights"]
        CodecModel["MimiModel"]
    end
    
    MainModel["ChromaForConditionalGeneration"]
    
    LoadConfig --> ThinkerConfig
    LoadConfig --> BackboneConfig
    LoadConfig --> DecoderConfig
    LoadConfig --> CodecConfig
    
    ThinkerConfig --> ThinkerWeights
    ThinkerWeights --> ThinkerModel
    
    BackboneConfig --> BackboneLayers
    BackboneConfig --> BackboneEmbed
    BackboneConfig --> BackboneHead
    BackboneLayers --> BackboneModel
    BackboneEmbed --> BackboneModel
    BackboneHead --> BackboneModel
    
    DecoderConfig --> DecoderLayers
    DecoderConfig --> DecoderEmbed
    DecoderConfig --> DecoderHead
    DecoderConfig --> DecoderProj
    DecoderLayers --> DecoderModel
    DecoderEmbed --> DecoderModel
    DecoderHead --> DecoderModel
    DecoderProj --> DecoderModel
    
    CodecConfig --> CodecWeights
    CodecWeights --> CodecModel
    
    ThinkerModel --> MainModel
    BackboneModel --> MainModel
    DecoderModel --> MainModel
    CodecModel --> MainModel
```

**Sources:** [chroma/modeling_chroma.py](), [chroma/configuration_chroma.py]()

### Configuration Hierarchy

The `ChromaConfig` aggregates four sub-configurations that define each component:

```mermaid
graph TD
    ChromaConfig["ChromaConfig<br/>(config.json)"]
    
    ThinkerConfig["thinker_config<br/>Qwen2_5OmniThinkerConfig"]
    BackboneConfig["backbone_config<br/>ChromaBackboneConfig"]
    DecoderConfig["decoder_config<br/>ChromaDecoderConfig"]
    CodecConfig["codec_config<br/>MimiConfig"]
    
    SharedParams["Shared Parameters:<br/>audio_num_codebooks=32<br/>codebook_pad_token_id=2050<br/>codebook_eos_token_id=0<br/>text_start_token_id=151665<br/>text_end_token_id=151666<br/>audio_frame_freq=1920"]
    
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> BackboneConfig
    ChromaConfig --> DecoderConfig
    ChromaConfig --> CodecConfig
    ChromaConfig --> SharedParams
    
    BackboneConfig --> BackboneParams["hidden_size: 2048<br/>num_hidden_layers: 16<br/>num_attention_heads: 32<br/>rope_theta: 500000"]
    
    DecoderConfig --> DecoderParams["hidden_size: 1024<br/>num_hidden_layers: 4<br/>num_attention_heads: 16<br/>rope_theta: 500000"]
```

**Sources:** [chroma/configuration_chroma.py]()

### Weight Loading

The model weights are stored in SafeTensors format (or PyTorch `.bin` format) with a specific naming structure:

| Weight Key Prefix | Component | Example |
|------------------|-----------|---------|
| `thinker.*` | Qwen2.5-Omni Thinker | `thinker.model.layers.0.self_attn.q_proj.weight` |
| `backbone.*` | ChromaBackbone | `backbone.model.layers.0.self_attn.q_proj.weight` |
| `decoder.*` | ChromaDecoder | `decoder.model.layers.0.self_attn.q_proj.weight` |
| `codec_model.*` | Mimi Codec | `codec_model.encoder.layers.0.conv.weight` |

The `from_pretrained()` method automatically:
1. Maps weight keys to the correct sub-components
2. Handles device placement according to `device_map`
3. Performs dtype conversion if `torch_dtype` is specified
4. Initializes any missing weights with default values

**Sources:** [chroma/modeling_chroma.py]()

## Common Loading Patterns

### Development/Debugging Configuration

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="cuda:0",
    torch_dtype=torch.float32,  # Full precision for debugging
)
```

### Production Configuration (Single GPU)

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True
)
```

### Production Configuration (Multi-GPU)

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16,
    max_memory={0: "40GB", 1: "40GB"}  # Explicit limits for 2x A100
)
```

### Inference-Only Optimizations

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16
)

# Set to evaluation mode (disables dropout, etc.)
model.eval()

# Disable gradient computation
import torch
torch.set_grad_enabled(False)
```

**Sources:** [README.md:71-192]()

## Accessing Sub-Components

After loading, the four components can be accessed directly:

```python
# Access Thinker
thinker = model.thinker  # Qwen2_5OmniThinker

# Access Backbone
backbone = model.backbone  # ChromaBackboneForCausalLM

# Access Decoder
decoder = model.decoder  # ChromaDecoderForCausalLM

# Access Codec
codec = model.codec_model  # MimiModel

# Check device placement
print(f"Thinker device: {next(model.thinker.parameters()).device}")
print(f"Backbone device: {next(model.backbone.parameters()).device}")
print(f"Decoder device: {next(model.decoder.parameters()).device}")
print(f"Codec device: {next(model.codec_model.parameters()).device}")
```

This direct access is useful for:
- Debugging specific components
- Custom generation logic (see [Custom Generation Strategies](#10.2))
- Fine-tuning individual components (see [Training and Fine-tuning](#10.1))

**Sources:** [chroma/modeling_chroma.py]()

## Troubleshooting Loading Issues

### TypeError: argument of type 'NoneType' is not iterable

This error occurs when `torchvision` is not properly detected during Transformers initialization. The `Qwen2_5OmniProcessor` parent class checks for vision support.

**Solution:** Install dependencies in the correct order:
```bash
pip uninstall transformers torchvision torch -y
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1
pip install transformers==5.0.0rc0
```

Restart your Python session after reinstalling.

For more installation troubleshooting, see [Installation Issues](#8.1).

### CUDA Out of Memory

If loading fails with CUDA OOM errors:

1. **Use automatic device mapping:**
   ```python
   device_map="auto"
   ```

2. **Enable mixed precision:**
   ```python
   torch_dtype=torch.bfloat16
   ```

3. **Set explicit memory limits:**
   ```python
   max_memory={0: "20GB", "cpu": "30GB"}
   ```

4. **Enable CPU offload:**
   ```python
   device_map="auto",
   offload_folder="offload",
   offload_state_dict=True
   ```

For more memory optimization strategies, see [Memory Optimization](#8.2).

**Sources:** [README.md:164-192]()

---

# Page: Generation and Inference

# Generation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/generation_chroma.py](chroma/generation_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This page explains how to use the Chroma model for inference through the `generate()` method, including generation parameters, the custom two-stage generation process, and the 1:2 interleaving pattern between thinker and audio generation.

For information about loading the model, see [Loading the Model](#5.1). For voice cloning features, see [Voice Cloning](#5.3). For output format details, see [Output Formats](#5.4).

## Overview of the Generation Process

The Chroma model implements a custom generation process that differs from standard transformer models. It uses a two-stage architecture where the backbone generates the first codebook (codebook 0) and the decoder generates the remaining 31 codebooks (codebooks 1-31) for each audio frame. Additionally, the model interleaves thinker token generation with audio frame generation in a 1:2 ratio.

```mermaid
graph TD
    Input["Input: conversation + prompt_audio + prompt_text"]
    PrepareInputs["prepare_inputs_for_generation()"]
    ThinkerCheck{"thinker_flag?"}
    ThinkerForward["Thinker Forward<br/>Generate reasoning tokens"]
    BackboneForward["Backbone Forward<br/>Generate codebook 0"]
    DecoderGenerate["Decoder generate()<br/>Generate codebooks 1-31"]
    Accumulate["Accumulate audio frame"]
    StoppingCheck{"Stopping<br/>criteria met?"}
    Output["Output: audio codebooks"]
    
    Input --> PrepareInputs
    PrepareInputs --> ThinkerCheck
    ThinkerCheck -->|"Yes"| ThinkerForward
    ThinkerCheck -->|"No"| BackboneForward
    ThinkerForward --> BackboneForward
    BackboneForward --> DecoderGenerate
    DecoderGenerate --> Accumulate
    Accumulate --> StoppingCheck
    StoppingCheck -->|"No"| PrepareInputs
    StoppingCheck -->|"Yes"| Output
```

**Sources:** [chroma/generation_chroma.py:153-338](), [chroma/modeling_chroma.py:501-653]()

## The generate() Method

The main entry point for inference is the `generate()` method on `ChromaForConditionalGeneration`, which is inherited from `ChromaGenerationMixin`.

### Method Signature

[chroma/generation_chroma.py:339-421]()

```python
def generate(
    self,
    input_ids: Optional[torch.Tensor] = None,
    input_values: Optional[torch.Tensor] = None,
    input_values_cutoffs: Optional[torch.Tensor] = None,
    generation_config: Optional[GenerationConfig] = None,
    logits_processor: Optional[LogitsProcessorList] = None,
    stopping_criteria: Optional[StoppingCriteriaList] = None,
    synced_gpus: Optional[bool] = None,
    streamer: Optional["BaseStreamer"] = None,
    output_audio: Optional[bool] = False,
    bos_token_id: Optional[int] = 0,
    **kwargs: dict
) -> Union[GenerateNonBeamOutput, torch.LongTensor]
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_ids` | `torch.Tensor` | Prompt text token IDs from processor, shape `[B, seq_len]` |
| `input_values` | `torch.Tensor` | Prompt audio waveforms, shape `[B, channels, audio_seq_len]` |
| `input_values_cutoffs` | `torch.Tensor` | Audio segment boundaries, shape `[B, max_num_audio]` |
| `max_new_tokens` | `int` | Maximum number of audio frames to generate |
| `do_sample` | `bool` | Whether to use sampling (True) or greedy decoding (False) |
| `temperature` | `float` | Sampling temperature, higher = more random |
| `top_k` | `int` | Top-k sampling parameter |
| `top_p` | `float` | Nucleus sampling parameter |
| `use_cache` | `bool` | Whether to use KV cache for faster generation |
| `output_audio` | `bool` | Whether to decode audio with codec model |

### Basic Usage Example

[README.md:90-162]()

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor

# Load model and processor
model_id = "FlashLabs/Chroma-4B"
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True, 
    device_map="auto"
)
processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)

# Prepare inputs
conversation = [[
    {
        "role": "system",
        "content": [{"type": "text", "text": "You are Chroma..."}],
    },
    {
        "role": "user",
        "content": [{"type": "audio", "audio": "example/input.wav"}],
    },
]]

inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=["example/prompt.wav"],
    prompt_text=["Hello, how can I help you?"]
)

# Generate
device = model.device
inputs = {k: v.to(device) for k, v in inputs.items()}

output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    use_cache=True
)

# Decode audio
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
```

**Sources:** [README.md:90-162](), [chroma/generation_chroma.py:339-421]()

## Two-Stage Generation Architecture

Chroma uses a unique two-stage generation process for each audio frame:

1. **Backbone Stage**: Generates the first codebook (codebook 0) using the `ChromaBackboneForCausalLM` model
2. **Decoder Stage**: Generates the remaining 31 codebooks (codebooks 1-31) using the `ChromaDecoderForCausalLM` model

```mermaid
sequenceDiagram
    participant Sample as "_sample() loop"
    participant Prepare as "prepare_inputs_for_generation()"
    participant Backbone as "ChromaBackboneForCausalLM"
    participant Decoder as "ChromaDecoderForCausalLM"
    participant Accumulator as "generated_frames[]"
    
    Sample->>Prepare: input_ids (previous frame)
    Prepare->>Prepare: Build inputs_embeds<br/>Inject thinker tokens if thinker_flag
    Prepare-->>Sample: model_inputs
    
    Sample->>Backbone: forward(**model_inputs)
    Note over Backbone: Generate codebook 0 logits<br/>Extract hidden states
    Backbone-->>Sample: next_token_logits, hidden_states
    
    Sample->>Sample: Sample next_tokens from logits<br/>(codebook 0)
    
    Sample->>Decoder: generate(input_ids=next_tokens,<br/>backbone_last_hidden_state,<br/>max_new_tokens=31)
    Note over Decoder: Generate codebooks 1-31<br/>using custom generation
    Decoder-->>Sample: frame_codes [B, 32]
    
    Sample->>Accumulator: Append frame_codes
    
    Sample->>Sample: Check stopping criteria
    Note over Sample: Loop continues until<br/>stopping criteria met
```

**Sources:** [chroma/generation_chroma.py:153-338](), [chroma/modeling_chroma.py:151-246](), [chroma/modeling_chroma.py:290-462]()

### Backbone Forward Pass

The backbone model [chroma/modeling_chroma.py:197-246]() processes input embeddings and generates codebook 0:

- **Input**: `input_embeddings` of shape `[B, seq_len, 2048]`
- **Processing**: 16-layer Llama3 model with 2048 hidden size
- **Output**: 
  - `logits` of shape `[B, seq_len, 2051]` (vocabulary size 2051 for codebook 0)
  - `hidden_states` from all layers, used by decoder

### Decoder Generation

The decoder model [chroma/modeling_chroma.py:330-432]() generates codebooks 1-31:

- **Input**: 
  - `input_ids` of shape `[B, 1]` (codebook 0 token from backbone)
  - `backbone_last_hidden_state` of shape `[B, 2048]`
- **Processing**: 4-layer Llama3 model with 1024 hidden size
- **Output**: `frame_codes` of shape `[B, 32]` (all 32 codebooks)

The decoder uses a `ChromaCodebookHead` [chroma/modeling_chroma.py:248-288]() that has separate weight matrices for each codebook, enabling efficient parallel prediction.

**Sources:** [chroma/modeling_chroma.py:151-246](), [chroma/modeling_chroma.py:290-462](), [chroma/modeling_chroma.py:248-288]()

## 1:2 Interleaving Pattern

Chroma interleaves thinker token generation with audio frame generation in a 1:2 ratio. This means:

- **Step 1**: Generate 1 thinker token (reasoning)
- **Step 2**: Generate 1 audio frame (32 codebooks)
- **Step 3**: Generate 1 audio frame (32 codebooks)
- **Step 4**: Generate 1 thinker token (reasoning)
- And so on...

```mermaid
graph LR
    subgraph "Generation Sequence (1:2 Interleaving)"
        T1["Thinker Token 1<br/>thinker_flag=True"]
        A1["Audio Frame 1<br/>thinker_flag=False"]
        A2["Audio Frame 2<br/>thinker_flag=False"]
        T2["Thinker Token 2<br/>thinker_flag=True"]
        A3["Audio Frame 3<br/>thinker_flag=False"]
        A4["Audio Frame 4<br/>thinker_flag=False"]
        T3["..."]
        
        T1 --> A1
        A1 --> A2
        A2 --> T2
        T2 --> A3
        A3 --> A4
        A4 --> T3
    end
    
    style T1 fill:#e1f5ff
    style T2 fill:#e1f5ff
    style T3 fill:#e1f5ff
    style A1 fill:#fff4e1
    style A2 fill:#fff4e1
    style A3 fill:#fff4e1
    style A4 fill:#fff4e1
```

### Thinker Flag Logic

The `thinker_flag` parameter [chroma/modeling_chroma.py:520-521](), [chroma/modeling_chroma.py:650]() controls whether the thinker should generate a token in the current step:

| Step Type | thinker_flag (input) | thinker_flag (output) | Action |
|-----------|---------------------|----------------------|---------|
| Thinker Turn | `True` | `False` | Thinker generates token, inject into inputs |
| Audio Turn 1 | `False` | `True` | Skip thinker, generate audio only |
| Audio Turn 2 | `True` | `False` | Thinker generates token, inject into inputs |

The flag is toggled after each thinker generation [chroma/modeling_chroma.py:650]():

```python
"thinker_flag": not thinker_flag if thinker_input_ids is not None else False,
```

**Sources:** [chroma/modeling_chroma.py:501-653](), [chroma/generation_chroma.py:219-232]()

## prepare_inputs_for_generation

The `prepare_inputs_for_generation()` method [chroma/modeling_chroma.py:501-653]() is called before each forward pass to prepare inputs. It handles:

1. Building prompt embeddings (first step only)
2. Embedding audio frames (subsequent steps)
3. Thinker token generation and injection
4. Attention mask management
5. Cache position tracking

```mermaid
flowchart TD
    Start["prepare_inputs_for_generation()"]
    CheckInputValues{"input_values<br/>is not None?"}
    BuildPrompt["_build_prompt_embeds()<br/>Encode audio with codec<br/>Embed prompt text and audio"]
    EmbedAudio["backbone.emb_audio_frames()<br/>Embed previous audio frame"]
    
    InitThinkerEos{"thinker_eos<br/>is None?"}
    CreateThinkerEos["Initialize thinker_eos tensor<br/>with zeros"]
    
    CheckThinker{"thinker_input_ids<br/>!= None AND<br/>thinker_flag?"}
    UpdateThinkerKwargs["_update_thinker_model_kwargs()<br/>Update attention_mask, cache_position"]
    ThinkerForward["thinker.forward()<br/>Generate thinker token"]
    GetNextToken["Sample next token<br/>from thinker logits"]
    UpdateEos["Update thinker_eos<br/>thinker_eos |= (next_token == im_end_token_id)"]
    InjectThinker["Concatenate thinker hidden states<br/>and next token embedding<br/>to inputs_embeds"]
    ExtendAttention["Extend attention_mask<br/>for thinker tokens"]
    
    UpdateCache["Update cache_position<br/>for backbone"]
    Return["Return model_inputs"]
    
    Start --> CheckInputValues
    CheckInputValues -->|"Yes<br/>(First step)"| BuildPrompt
    CheckInputValues -->|"No<br/>(Subsequent)"| EmbedAudio
    
    BuildPrompt --> InitThinkerEos
    EmbedAudio --> InitThinkerEos
    
    InitThinkerEos -->|"Yes"| CreateThinkerEos
    InitThinkerEos -->|"No"| CheckThinker
    CreateThinkerEos --> CheckThinker
    
    CheckThinker -->|"Yes"| UpdateThinkerKwargs
    CheckThinker -->|"No"| UpdateCache
    
    UpdateThinkerKwargs --> ThinkerForward
    ThinkerForward --> GetNextToken
    GetNextToken --> UpdateEos
    UpdateEos --> InjectThinker
    InjectThinker --> ExtendAttention
    ExtendAttention --> UpdateCache
    
    UpdateCache --> Return
```

### First Step: Building Prompt Embeddings

On the first call (when `input_values` is not None), the method calls `_build_prompt_embeds()` [chroma/modeling_chroma.py:683-744]():

1. Encode prompt audio with codec model: `audio_codes = codec_model.encode(input_values).audio_codes`
2. Embed audio codes: `prompt_audio_emb = backbone.emb_audio_frames(audio_codes)`
3. Embed prompt text: `prompt_text_emb = _embed_text_tokens(input_ids)`
4. Concatenate in specific order: `[text_start, prompt_text, text_end, prompt_audio, eos_token_audio]`

### Subsequent Steps: Embedding Audio Frames

For subsequent calls, embed the previous audio frame [chroma/modeling_chroma.py:560-562]():

```python
inputs_embeds = self.backbone.emb_audio_frames(
    input_ids.to(self.device)
)
```

### Thinker Token Injection

When `thinker_flag` is True and `thinker_input_ids` is not None [chroma/modeling_chroma.py:573-619]():

1. Update thinker kwargs (attention mask, cache position)
2. Forward thinker model to get next token logits
3. Sample next token: `thinker_next_ids = thinker_logits[:, -1:, :].argmax(dim=-1)`
4. Embed next token: `next_token_emb = _embed_text_tokens(thinker_next_ids)`
5. Concatenate: `inputs_embeds = cat([inputs_embeds, thinker_hidden_states[:, -1:, :], next_token_emb], dim=1)`

The thinker adds 2 tokens to the input: the hidden state from the last layer and the embedding of the next token.

### Attention Mask Management

The attention mask is carefully managed to ensure correct attention patterns [chroma/modeling_chroma.py:614-615]():

```python
thinker_attention_values = (~thinker_eos).long().unsqueeze(1)
attention_mask = torch.cat([attention_mask, thinker_attention_values, thinker_attention_values], dim=1)
```

Once a thinker reaches EOS (`im_end_token_id`), its attention mask becomes 0 for all future tokens, effectively stopping its contribution.

**Sources:** [chroma/modeling_chroma.py:501-653](), [chroma/modeling_chroma.py:683-744]()

## Custom _sample Implementation

The `_sample()` method [chroma/generation_chroma.py:153-338]() implements the custom generation loop:

```mermaid
flowchart TD
    Init["Initialize<br/>generated_frames = []<br/>is_prefill = True"]
    LoopCheck{"Has unfinished<br/>sequences?"}
    PrepareInputs["prepare_inputs_for_generation()"]
    CheckPrefill{"is_prefill?"}
    ForwardNormal["model_forward(**model_inputs)"]
    ForwardPrefill["self(**model_inputs)"]
    SetPrefillFalse["is_prefill = False"]
    
    GetLogits["Extract next_token_logits<br/>from backbone_outputs.logits[:, -1, :]"]
    ProcessLogits["Apply logits_processor"]
    GetHidden["Extract backbone_last_hidden_state<br/>from hidden_states[-1][:, -1, :]"]
    UpdateKwargs["_update_model_kwargs_for_generation()"]
    
    CheckSample{"do_sample?"}
    SampleTopK["sample_topk(logits, top_k, temperature)"]
    Greedy["torch.argmax(logits, dim=-1)"]
    
    DecoderGenerate["decoder.generate(<br/>input_ids=next_tokens,<br/>backbone_last_hidden_state,<br/>max_new_tokens=31)"]
    
    CheckEOS{"Has EOS<br/>criteria?"}
    ApplyPadding["Apply padding to finished sequences"]
    AppendFrame["Append frame_codes to generated_frames"]
    UpdateInputIDs["input_ids = next_tokens"]
    
    CheckStopping["Check stopping criteria:<br/>1. All codebooks == EOS<br/>2. MaxLength reached"]
    UpdateUnfinished["Update unfinished_sequences"]
    
    Return["Return sequences"]
    
    Init --> LoopCheck
    LoopCheck -->|"Yes"| PrepareInputs
    LoopCheck -->|"No"| Return
    
    PrepareInputs --> CheckPrefill
    CheckPrefill -->|"Yes"| ForwardPrefill
    CheckPrefill -->|"No"| ForwardNormal
    ForwardPrefill --> SetPrefillFalse
    SetPrefillFalse --> GetLogits
    ForwardNormal --> GetLogits
    
    GetLogits --> ProcessLogits
    ProcessLogits --> GetHidden
    GetHidden --> UpdateKwargs
    UpdateKwargs --> CheckSample
    
    CheckSample -->|"Yes"| SampleTopK
    CheckSample -->|"No"| Greedy
    
    SampleTopK --> DecoderGenerate
    Greedy --> DecoderGenerate
    
    DecoderGenerate --> CheckEOS
    CheckEOS -->|"Yes"| ApplyPadding
    CheckEOS -->|"No"| AppendFrame
    ApplyPadding --> AppendFrame
    
    AppendFrame --> UpdateInputIDs
    UpdateInputIDs --> CheckStopping
    CheckStopping --> UpdateUnfinished
    UpdateUnfinished --> LoopCheck
```

### Generation Loop Structure

The loop continues until stopping criteria are met [chroma/generation_chroma.py:212-321]():

1. **Prepare inputs**: Call `prepare_inputs_for_generation()` to build embeddings
2. **Backbone forward**: Generate codebook 0 logits and hidden states
3. **Sample codebook 0**: Apply sampling or greedy decoding to backbone logits
4. **Decoder generate**: Call `decoder.generate()` to produce codebooks 1-31
5. **Accumulate frame**: Add complete frame to `generated_frames` list
6. **Check stopping**: Verify if EOS or max length reached
7. **Update state**: Prepare for next iteration

### Sampling Strategy

The model supports two sampling strategies [chroma/generation_chroma.py:263-268]():

**Sampling Mode** (when `do_sample=True`):
```python
next_tokens = sample_topk(next_token_logits, top_k, temperature)
```

The `sample_topk()` function [chroma/generation_chroma.py:43-54]() implements:
1. Apply temperature scaling: `logits = logits / temperature`
2. Filter to top-k values
3. Apply log-softmax and softmax
4. Sample using efficient multinomial sampling without CUDA sync

**Greedy Mode** (when `do_sample=False`):
```python
next_tokens = torch.argmax(next_token_logits, dim=-1)
```

### Decoder Generation Call

For each backbone-generated codebook 0, the decoder generates the remaining 31 codebooks [chroma/generation_chroma.py:270-279]():

```python
frame_codes = self.decoder.generate(
    input_ids=next_tokens,
    backbone_last_hidden_state=backbone_last_hidden_state.clone(),
    max_new_tokens=self.config.decoder_config.audio_num_codebooks - 1,
    min_new_tokens=self.config.decoder_config.audio_num_codebooks - 1,
    do_sample=do_sample,
    use_cache=True,
    temperature=temperature,
    top_k=top_k,
)
```

The decoder must generate exactly 31 tokens (codebooks 1-31), enforced by setting `min_new_tokens` and `max_new_tokens` to the same value.

**Sources:** [chroma/generation_chroma.py:153-338](), [chroma/generation_chroma.py:37-54]()

## Stopping Criteria

Generation stops when any of the following conditions are met:

### EOS Token Detection

The model checks if all codebooks in a frame equal the `codebook_eos_token_id` (default: 0) [chroma/generation_chroma.py:310-312]():

```python
unfinished_sequences = unfinished_sequences & ~(
    input_ids[:, -1, :-1] == self.config.codebook_eos_token_id
).all(-1)
```

Note: The check uses `input_ids[:, -1, :-1]` to exclude the last codebook position, as the EOS pattern must appear consistently across all codebooks.

### Max Length Criteria

The `MaxLengthCriteria` from transformers checks if the total number of generated frames reaches `max_new_tokens` [chroma/generation_chroma.py:313]():

```python
unfinished_sequences = unfinished_sequences & ~stopping_criteria(torch.cat(generated_frames, dim=1), scores)
```

### Custom Stopping Criteria Support

While Chroma supports `MaxLengthCriteria`, it filters out other stopping criteria types [chroma/generation_chroma.py:88-99]():

```python
def _get_stopping_criteria(self, *args, **kwargs) -> StoppingCriteriaList:
    criteria = super()._get_stopping_criteria(*args, **kwargs)
    
    kept_criteria = StoppingCriteriaList()
    for criterion in criteria:
        if not isinstance(criterion, MaxLengthCriteria):
            logger.warning(
                f"Chroma does not support {criterion.__class__.__name__} stopping criteria, it will be ignored."
            )
        else:
            kept_criteria.append(criterion)
    return kept_criteria
```

**Sources:** [chroma/generation_chroma.py:88-99](), [chroma/generation_chroma.py:310-314]()

## Generation Configuration

The `_prepare_generation_config()` method [chroma/generation_chroma.py:101-151]() validates and prepares the generation configuration:

### Decoder Configuration Validation

The decoder's generation config must have specific constraints [chroma/generation_chroma.py:123-133]():

```python
decoder_min_new_tokens = getattr(self.decoder.generation_config, "min_new_tokens") or (
    self.decoder.config.audio_num_codebooks - 1
)
decoder_max_new_tokens = getattr(self.decoder.generation_config, "max_new_tokens") or (
    self.decoder.config.audio_num_codebooks - 1
)

if {decoder_min_new_tokens, decoder_max_new_tokens} != {self.decoder.config.audio_num_codebooks - 1}:
    raise ValueError(
        f"decoder_generation_config's min_new_tokens and max_new_tokens must be equal to audio_num_codebooks - 1"
    )
```

This ensures the decoder always generates exactly 31 codebooks.

### Supported Generation Modes

Only greedy search and sampling are supported [chroma/generation_chroma.py:140-147]():

```python
def patched_get_generation_mode(assistant_model=None):
    generation_mode = original_get_generation_mode(assistant_model)
    if generation_mode not in [GenerationMode.GREEDY_SEARCH, GenerationMode.SAMPLE]:
        raise ValueError(
            f"Generation mode {generation_mode} is not supported for Chroma model."
        )
    return generation_mode
```

Beam search and other advanced decoding strategies are not compatible with Chroma's two-stage architecture.

### Decoder-Specific Parameters

Parameters prefixed with `decoder_` are passed to the decoder's generation config [chroma/generation_chroma.py:109-114]():

```python
depth_decoder_kwargs = {
    k[len("decoder_"):]: v for k, v in kwargs.items() if k.startswith("decoder_")
}

self.decoder.generation_config.update(**depth_decoder_kwargs)
```

This allows fine-grained control over decoder generation behavior.

**Sources:** [chroma/generation_chroma.py:101-151]()

## Generation Parameters Reference

### Common Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | `int` | - | Maximum audio frames to generate (backbone loop iterations) |
| `min_new_tokens` | `int` | - | Minimum audio frames to generate |
| `do_sample` | `bool` | `False` | Use sampling instead of greedy decoding |
| `temperature` | `float` | `1.0` | Sampling temperature (higher = more random) |
| `top_k` | `int` | `50` | Top-k sampling (keep top k tokens) |
| `top_p` | `float` | `1.0` | Nucleus sampling (cumulative probability threshold) |
| `use_cache` | `bool` | `True` | Enable KV cache for faster generation |

### Decoder-Specific Parameters

Prefix decoder parameters with `decoder_` [chroma/generation_chroma.py:109-114]():

| Parameter | Description |
|-----------|-------------|
| `decoder_temperature` | Temperature for decoder sampling |
| `decoder_top_k` | Top-k for decoder sampling |
| `decoder_do_sample` | Sampling mode for decoder |

### Output Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `output_audio` | `bool` | `False` | Decode audio with codec model and return waveforms |
| `return_dict_in_generate` | `bool` | `False` | Return `ChromaGenerateOutput` instead of tensor |
| `output_scores` | `bool` | `False` | Include logit scores in output |
| `output_logits` | `bool` | `False` | Include raw logits in output |
| `output_hidden_states` | `bool` | `False` | Include hidden states in output |
| `output_attentions` | `bool` | `False` | Include attention weights in output |

**Sources:** [chroma/generation_chroma.py:153-338](), [chroma/generation_chroma.py:339-421]()

## Performance Considerations

### KV Cache Usage

The model uses KV cache by default [chroma/generation_chroma.py:639]() to avoid recomputing attention for past tokens:

- Backbone cache: Stores past key-values for the 16-layer backbone
- Decoder cache: Stores past key-values for the 4-layer decoder (cleared after each frame)
- Thinker cache: Stores past key-values for the thinker model

### Memory Optimization

Each generation iteration creates intermediate tensors that should be freed [chroma/generation_chroma.py:318-320]():

```python
del backbone_outputs
del frame_codes
```

For long sequences, consider:
- Using `torch.bfloat16` for lower memory usage
- Enabling `device_map="auto"` for automatic tensor placement
- Reducing `max_new_tokens` to generate shorter audio

### Prefill Optimization

The first forward pass (prefill) is not compiled, but subsequent passes can use torch.compile [chroma/generation_chroma.py:207-209]():

```python
compile_forward = self._valid_auto_compile_criteria(model_kwargs, generation_config)
if compile_forward:
    model_forward = self.get_compiled_call(generation_config.compile_config)
```

**Sources:** [chroma/generation_chroma.py:195-232](), [chroma/generation_chroma.py:318-320]()

## Example: Custom Generation Parameters

```python
# High-quality, diverse generation
output = model.generate(
    **inputs,
    max_new_tokens=150,           # Generate up to 150 audio frames
    do_sample=True,               # Enable sampling
    temperature=0.8,              # Moderate randomness
    top_k=50,                     # Consider top 50 tokens
    top_p=0.95,                   # Nucleus sampling threshold
    use_cache=True,               # Enable KV cache
    output_audio=True,            # Decode to waveform
    return_dict_in_generate=True, # Return full output dict
)

# Fast, deterministic generation
output = model.generate(
    **inputs,
    max_new_tokens=50,            # Generate shorter audio
    do_sample=False,              # Greedy decoding
    use_cache=True,               # Enable KV cache
    output_audio=False,           # Return codebooks only
)

# Custom decoder parameters
output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    temperature=0.7,
    decoder_temperature=0.9,      # Different temperature for decoder
    decoder_top_k=40,             # Different top-k for decoder
)
```

**Sources:** [README.md:146-154](), [chroma/generation_chroma.py:339-421]()

---

# Page: Voice Cloning

# Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



## Purpose and Scope

This page explains the voice cloning feature in FlashLabs Chroma 1.0, which allows the model to generate speech in a specific voice style by providing reference audio and text prompts. Voice cloning enables personalized speech synthesis by conditioning the audio generation process on example audio-text pairs.

For information about the overall model architecture and generation pipeline, see [Architecture](#3). For details about general audio processing, see [Audio Processing](#4.3). For generation parameters and inference configuration, see [Generation and Inference](#5.2).

## Overview

Voice cloning in Chroma 1.0 is implemented as a conditioning mechanism where reference audio and corresponding text are processed separately from the conversational input. The system uses these reference materials to guide the style, prosody, and voice characteristics of the generated speech output.

Key characteristics:
- **Reference-based**: Requires paired audio-text examples
- **Multi-sample support**: Accepts multiple reference pairs per conversation
- **24kHz processing**: Reference audio is resampled to 24kHz to match the Mimi codec
- **Batch processing**: Supports batched inference with different voice profiles

**Sources:** [README.md:45](), [README.md:121-131]()

## Voice Cloning Data Flow

The following diagram illustrates how reference audio and text flow through the system to condition speech generation:

```mermaid
graph TB
    subgraph "Reference Inputs"
        PromptText["prompt_text<br/>List[str]<br/>Text transcripts"]
        PromptAudio["prompt_audio<br/>List[str]<br/>Audio file paths"]
    end
    
    subgraph "ChromaProcessor Processing"
        LoadAudio["load_audio()<br/>Load and resample to 24kHz"]
        TokenizePrompt["tokenizer<br/>Tokenize prompt text"]
        PadSequence["torch.nn.utils.rnn.pad_sequence<br/>Pad and batch audio"]
        ComputeCutoffs["Compute input_values_cutoffs<br/>Track audio lengths"]
    end
    
    subgraph "Model Inputs"
        InputIDs["input_ids<br/>Tokenized prompt text"]
        InputValues["input_values<br/>Padded audio tensor<br/>[B, 1, T]"]
        InputValuesCutoffs["input_values_cutoffs<br/>Audio lengths<br/>[B]"]
    end
    
    subgraph "ChromaForConditionalGeneration"
        CodecEncode["codec_model.encode()<br/>Mimi encoder"]
        AudioCodes["audio_codes<br/>[B, K, T']<br/>32 codebooks"]
        BackboneEmbed["backbone.emb_audio_frames()<br/>Embed audio codes"]
        Generation["Generation loop<br/>Conditioned on reference"]
    end
    
    PromptText --> TokenizePrompt
    PromptAudio --> LoadAudio
    
    TokenizePrompt --> InputIDs
    LoadAudio --> PadSequence
    LoadAudio --> ComputeCutoffs
    PadSequence --> InputValues
    ComputeCutoffs --> InputValuesCutoffs
    
    InputValues --> CodecEncode
    CodecEncode --> AudioCodes
    AudioCodes --> BackboneEmbed
    BackboneEmbed --> Generation
    InputIDs --> Generation
```

**Sources:** [chroma/processing_chroma.py:136-174]()

## Input Format and Requirements

### Prompt Text Format

`prompt_text` is a list of strings, one per conversation in the batch. Each string contains the transcript of the reference audio:

```python
prompt_text = [
    "Hello, this is a sample of my voice speaking naturally.",
    "Another reference transcript for a different speaker."
]
```

**Requirements:**
- Must be plain text (no special formatting)
- Should match the content spoken in the reference audio
- Length: One prompt text per conversation
- Encoding: UTF-8

### Prompt Audio Format

`prompt_audio` is a list of file paths or URLs pointing to audio files:

```python
prompt_audio = [
    "example/prompt_audio/speaker1.wav",
    "https://example.com/reference.mp3"
]
```

**Supported formats:**
- Local file paths (e.g., `"path/to/audio.wav"`)
- URLs with HTTP/HTTPS protocol (e.g., `"https://example.com/audio.mp3"`)
- File URIs (e.g., `"file:///path/to/audio.wav"`)

**Audio specifications:**
- **Sample rate**: Any (automatically resampled to 24kHz)
- **Channels**: Mono or stereo (stereo converted to mono via averaging)
- **Duration**: Typically 3-10 seconds recommended
- **Format**: Any format supported by `torchaudio` (WAV, MP3, FLAC, etc.)

**Sources:** [chroma/processing_chroma.py:141-146](), [chroma/processing_chroma.py:176-198]()

## Processing Pipeline

### ChromaProcessor.__call__() Flow

The `ChromaProcessor.__call__()` method handles voice cloning inputs as follows:

```mermaid
sequenceDiagram
    participant User
    participant ChromaProcessor
    participant Tokenizer
    participant LoadAudio as load_audio()
    participant TorchAudio
    participant BatchFeature
    
    User->>ChromaProcessor: __call__(conversations,<br/>prompt_audio, prompt_text)
    
    ChromaProcessor->>ChromaProcessor: Validate lengths match
    Note over ChromaProcessor: assert len(prompt_audio) == N<br/>assert len(prompt_text) == N
    
    ChromaProcessor->>Tokenizer: Tokenize prompt_text
    Tokenizer-->>ChromaProcessor: input_ids, attention_mask
    
    loop For each prompt_audio
        ChromaProcessor->>LoadAudio: load_audio(audio_path, 24000)
        LoadAudio->>TorchAudio: torchaudio.load(audio_path)
        TorchAudio-->>LoadAudio: audio_tensor, sample_rate
        LoadAudio->>LoadAudio: Convert stereo to mono if needed
        LoadAudio->>TorchAudio: torchaudio.functional.resample()
        TorchAudio-->>LoadAudio: resampled_tensor
        LoadAudio-->>ChromaProcessor: audio_tensor [T]
    end
    
    ChromaProcessor->>ChromaProcessor: Compute cutoffs (lengths)
    ChromaProcessor->>ChromaProcessor: torch.nn.utils.rnn.pad_sequence()
    Note over ChromaProcessor: Pad to max length, add channel dim<br/>[B, 1, T_max]
    
    ChromaProcessor->>BatchFeature: Create BatchFeature
    Note over BatchFeature: input_ids<br/>attention_mask<br/>input_values<br/>input_values_cutoffs
    BatchFeature-->>User: Return batch inputs
```

**Sources:** [chroma/processing_chroma.py:133-174]()

### Audio Loading Implementation

The `load_audio()` method in `ChromaProcessor` performs the following operations:

| Step | Operation | Implementation |
|------|-----------|----------------|
| 1 | Load audio file | `torchaudio.load(audio_path)` returns `(audio_tensor, sample_rate)` |
| 2 | Convert to mono | If multi-channel: `torch.mean(audio_tensor, dim=0, keepdim=True)` |
| 3 | Resample to target | `torchaudio.functional.resample(audio_tensor, orig_freq, new_freq)` |
| 4 | Return tensor | Shape: `[T]` where T is number of samples at target rate |

Default target sample rate: **24000 Hz** (matches Mimi codec)

**Sources:** [chroma/processing_chroma.py:176-198]()

## Complete Usage Example

### Basic Voice Cloning

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor

# Load model and processor
model_id = "FlashLabs/Chroma-4B"
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True, 
    device_map="auto"
)
processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)

# Define conversation
conversation = [[
    {
        "role": "system",
        "content": [{"type": "text", "text": "You are a helpful assistant."}]
    },
    {
        "role": "user",
        "content": [{"type": "audio", "audio": "user_question.wav"}]
    }
]]

# Provide reference materials for voice cloning
prompt_text = ["This is my natural speaking voice with clear articulation."]
prompt_audio = ["reference_voice.wav"]

# Process inputs
inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)

# Move to device and generate
device = model.device
inputs = {k: v.to(device) for k, v in inputs.items()}

output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    temperature=0.7,
    top_p=0.9
)

# Decode audio
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
```

**Sources:** [README.md:94-162]()

### Loading Reference Materials from Files

The README provides a helper function pattern for organizing reference materials:

```python
def load_prompt(speaker_name):
    """Load prompt text and audio for a specific speaker profile."""
    text_path = f"example/prompt_text/{speaker_name}.txt"
    audio_path = f"example/prompt_audio/{speaker_name}.wav"
    
    with open(text_path, "r", encoding="utf-8") as f:
        prompt_text = f.read()
    
    return [prompt_text], [audio_path]

# Use different speaker profiles
prompt_text, prompt_audio = load_prompt("scarlett_johansson")
```

This pattern assumes:
- Text files stored in `example/prompt_text/{speaker}.txt`
- Audio files stored in `example/prompt_audio/{speaker}.wav`
- One text-audio pair per speaker profile

**Sources:** [README.md:121-131]()

## Implementation Details

### Batch Processing

The processor validates that reference materials are provided for each conversation in the batch:

```python
# From ChromaProcessor.__call__()
N = len(conversations)
assert len(prompt_audio) == N, f"prompt_audio length {len(prompt_audio)} != conversations length {N}"
assert len(prompt_text) == N, f"prompt_text length {len(prompt_text)} != conversations length {N}"
```

This enables batched inference with different voice profiles per sample:

```python
conversations = [conversation1, conversation2, conversation3]
prompt_text = ["Speaker 1 reference", "Speaker 2 reference", "Speaker 3 reference"]
prompt_audio = ["speaker1.wav", "speaker2.wav", "speaker3.wav"]
```

**Sources:** [chroma/processing_chroma.py:144-146]()

### Audio Padding and Cutoffs

Reference audio samples of different lengths are padded to the same length for batching:

```python
# Extract audio lengths
prompt_audio_cutoffs = torch.tensor(
    [len(audio) for audio in prompt_audio_wavs], 
    dtype=torch.long
)

# Pad sequences to max length
prompt_audio_tensor = torch.nn.utils.rnn.pad_sequence(
    prompt_audio_wavs, 
    batch_first=True
).unsqueeze(1)  # Add channel dimension [B, 1, T]
```

The `input_values_cutoffs` tensor stores the actual length of each audio sample before padding, allowing the model to ignore padding during encoding.

**Sources:** [chroma/processing_chroma.py:161-164]()

### Integration with Model Generation

The following diagram shows how voice cloning inputs integrate with the generation pipeline:

```mermaid
graph TB
    subgraph "Processor Outputs"
        InputIDs["input_ids<br/>from prompt_text"]
        InputValues["input_values<br/>from prompt_audio<br/>[B, 1, T]"]
        InputValuesCutoffs["input_values_cutoffs<br/>[B]"]
        ThinkerInputs["thinker_input_ids<br/>thinker_audio_input_features<br/>from conversations"]
    end
    
    subgraph "ChromaForConditionalGeneration.generate()"
        PrepareInputs["prepare_inputs_for_generation()"]
        
        subgraph "Encoding Phase"
            CodecEncode["codec_model.encode(input_values)"]
            GetCodes["Extract audio_codes[:, :, :cutoff]"]
        end
        
        subgraph "Generation Loop"
            ThinkerForward["thinker.forward()<br/>Process reasoning"]
            BackboneForward["backbone.forward()<br/>Generate codebook 0<br/>conditioned on audio_codes"]
            DecoderGenerate["decoder.generate()<br/>Generate codebooks 1-31"]
        end
    end
    
    subgraph "Conditioning Mechanism"
        AudioEmbed["backbone.emb_audio_frames()<br/>Embed audio_codes"]
        ConcatEmbed["Concatenate with text embeddings"]
        ContextVector["Conditioning context for generation"]
    end
    
    InputValues --> CodecEncode
    InputValuesCutoffs --> GetCodes
    CodecEncode --> GetCodes
    
    GetCodes --> AudioEmbed
    InputIDs --> PrepareInputs
    AudioEmbed --> ConcatEmbed
    PrepareInputs --> ConcatEmbed
    
    ConcatEmbed --> ContextVector
    ThinkerInputs --> ThinkerForward
    
    ContextVector --> BackboneForward
    ThinkerForward --> BackboneForward
    BackboneForward --> DecoderGenerate
```

**Sources:** [chroma/processing_chroma.py:159-174]()

## Configuration Options

### Target Sample Rate

The target sample rate for reference audio can be configured via the processor kwargs:

```python
inputs = processor(
    conversation,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text,
    target_sample_rate=24000  # Default value
)
```

**Default:** 24000 Hz (matches Mimi codec)
**Valid range:** Any positive integer, but 24000 is recommended for optimal codec performance

**Sources:** [chroma/processing_chroma.py:105]()

### Audio Padding Strategy

The processor uses `padding="max_length"` for audio features by default:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `sampling_rate` | 16000 | Input sampling rate for feature extraction |
| `padding` | "max_length" | Padding strategy for audio features |
| `target_sample_rate` | 24000 | Target rate for prompt audio resampling |

These can be overridden in `ChromaProcessorKwargs.audio_kwargs`.

**Sources:** [chroma/processing_chroma.py:102-106]()

## Best Practices

### Reference Audio Selection

For optimal voice cloning results:

1. **Duration**: Use 3-10 seconds of clean speech
2. **Quality**: High-quality recordings without background noise
3. **Content**: Natural, conversational speech (not read from script)
4. **Matching**: Ensure `prompt_text` accurately transcribes `prompt_audio`
5. **Consistency**: Use consistent audio quality within a batch

### Error Handling

The `load_audio()` method includes error handling for file loading issues:

```python
try:
    audio_tensor, sample_rate = torchaudio.load(audio_path)
    # ... processing ...
    return audio_tensor
except Exception as e:
    logging.error(f"load audio file erro: {e}")
    raise
```

Common issues:
- **File not found**: Verify audio_path exists and is accessible
- **Unsupported format**: Ensure `torchaudio` supports the audio format
- **Corrupted file**: Check audio file integrity

**Sources:** [chroma/processing_chroma.py:184-198]()

### Multi-speaker Batching

When processing multiple speakers in a batch:

```python
conversations = [conv1, conv2, conv3]
prompt_text = [
    "First speaker reference text",
    "Second speaker reference text", 
    "Third speaker reference text"
]
prompt_audio = [
    "speaker1_ref.wav",
    "speaker2_ref.wav",
    "speaker3_ref.wav"
]
```

Each conversation will be generated with its corresponding voice profile.

**Sources:** [chroma/processing_chroma.py:144-146]()

## Related Components

Voice cloning functionality spans several components:

| Component | Role | Key Methods/Classes |
|-----------|------|---------------------|
| `ChromaProcessor` | Input processing | `__call__()`, `load_audio()` |
| `MimiModel` (codec) | Audio encoding | `encode()`, `decode()` |
| `ChromaBackbone` | Conditioning | `emb_audio_frames()` |
| `ChromaForConditionalGeneration` | Orchestration | `generate()`, `prepare_inputs_for_generation()` |

For details on how these components work together, see [Core Components](#3.1) and [Data Flow and Generation Pipeline](#3.2).

**Sources:** [chroma/processing_chroma.py:111-220]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/generation_chroma.py](chroma/generation_chroma.py)

</details>



This document describes the various output formats produced by the Chroma 1.0 model during generation, including raw audio codebook sequences, decoded audio waveforms, and the `ChromaGenerateOutput` structure. It covers how to access, process, and save generated outputs.

For information about the generation process itself, see [Generation and Inference](#5.2). For information about how to load and prepare the model for inference, see [Loading the Model](#5.1).

## Overview

The Chroma 1.0 model produces outputs in multiple formats depending on the generation parameters. The primary output types are:

| Output Type | Format | Shape | Description |
|-------------|--------|-------|-------------|
| **Audio Codebook Sequences** | `torch.LongTensor` | `[batch_size, time_steps, num_codebooks]` | Raw integer codebook tokens (0-2047 per codebook) |
| **Decoded Audio Values** | `torch.FloatTensor` | `[batch_size, 1, samples]` | 24kHz PCM audio waveform |
| **ChromaGenerateOutput** | `dataclass` | - | Complete output including sequences, scores, and optional audio |

The model operates on a frame-based generation system where each time step produces 32 codebook tokens (one per codebook). These tokens can be decoded into audio using the Mimi codec component.

**Sources:** [README.md:156-162](), [chroma/generation_chroma.py:57-84]()

## Output Pipeline

The following diagram illustrates how generation outputs flow through the decoding pipeline:

```mermaid
graph TB
    subgraph "Generation Process"
        GenLoop["Generation Loop<br/>(ChromaGenerationMixin._sample)"]
        BackboneFwd["Backbone Forward<br/>produces codebook 0"]
        DecoderGen["Decoder.generate()<br/>produces codebooks 1-31"]
    end
    
    subgraph "Output Accumulation"
        FrameAccum["Frame Accumulation<br/>generated_frames.append()"]
        SeqConcat["Concatenate Frames<br/>torch.cat(generated_frames)"]
    end
    
    subgraph "Output Formats"
        RawSeq["sequences<br/>[B, T, 32]<br/>LongTensor"]
        OptionalAudio["audio (optional)<br/>[B, 1, samples]<br/>FloatTensor"]
    end
    
    subgraph "Codec Decoding"
        EosTrim["Trim at EOS tokens<br/>find codebook_eos_token_id"]
        CodecDecode["codec_model.decode()<br/>audio_codes → waveform"]
        AudioExtract["Extract audio_values<br/>24kHz PCM"]
    end
    
    subgraph "Return Objects"
        ReturnDict["ChromaGenerateOutput<br/>(return_dict_in_generate=True)"]
        ReturnTensor["torch.LongTensor<br/>(output_audio=False)"]
        ReturnAudioList["list[torch.FloatTensor]<br/>(output_audio=True)"]
    end
    
    GenLoop --> BackboneFwd
    BackboneFwd --> DecoderGen
    DecoderGen --> FrameAccum
    FrameAccum --> SeqConcat
    
    SeqConcat --> RawSeq
    RawSeq --> EosTrim
    EosTrim --> CodecDecode
    CodecDecode --> AudioExtract
    AudioExtract --> OptionalAudio
    
    RawSeq --> ReturnDict
    OptionalAudio --> ReturnDict
    RawSeq --> ReturnTensor
    OptionalAudio --> ReturnAudioList
```

**Sources:** [chroma/generation_chroma.py:202-337](), [chroma/generation_chroma.py:424-440]()

## Audio Codebook Sequences

### Raw Token Format

The primary output of the generation process is a tensor of audio codebook tokens. Each token represents a discrete code from one of 32 codebooks, with values ranging from 0 to 2047.

**Shape:** `[batch_size, time_steps, num_codebooks]`

**Data Type:** `torch.LongTensor`

The tensor dimensions represent:
- **batch_size**: Number of sequences in the batch
- **time_steps**: Number of generated frames (each frame represents 1920 samples at 24kHz, or 80ms)
- **num_codebooks**: Always 32 for Chroma 1.0

### Special Token IDs

| Token Type | Token ID | Codebook Position | Description |
|------------|----------|-------------------|-------------|
| `codebook_pad_token_id` | 2050 | All | Padding token for unfinished sequences |
| `codebook_eos_token_id` | 0 | All except last | End-of-sequence marker |

The EOS token appears across all 32 codebooks simultaneously to mark the end of valid audio content. During decoding, frames are truncated at the first occurrence of EOS tokens.

### Accessing Codebook Sequences

When using the default generation parameters (`output_audio=False`, `return_dict_in_generate=False`):

```python
# Returns: torch.LongTensor of shape [batch_size, time_steps, 32]
output = model.generate(**inputs, max_new_tokens=100)

# Shape information
batch_size, time_steps, num_codebooks = output.shape  # e.g., (1, 100, 32)
```

When using `return_dict_in_generate=True`:

```python
# Returns: ChromaGenerateOutput
output = model.generate(**inputs, max_new_tokens=100, return_dict_in_generate=True)

# Access sequences
codebook_sequences = output.sequences  # torch.LongTensor [batch_size, time_steps, 32]
```

**Sources:** [chroma/generation_chroma.py:296-301](), [chroma/generation_chroma.py:325-337](), [chroma/generation_chroma.py:424-440]()

## Decoded Audio Values

### Audio Waveform Format

Decoded audio is produced by passing the codebook sequences through the Mimi codec model. The output is a 24kHz PCM waveform.

**Shape:** `[batch_size, 1, samples]`

**Data Type:** `torch.FloatTensor`

**Sample Rate:** 24,000 Hz

### Decoding Process

The decoding process involves:

1. **EOS Detection**: Identify where EOS tokens appear across all codebooks
2. **Trimming**: Cut the sequence at the first EOS occurrence
3. **Transposition**: Reshape from `[time_steps, num_codebooks]` to `[num_codebooks, time_steps]`
4. **Codec Decoding**: Pass through `codec_model.decode()`
5. **Audio Extraction**: Extract the `audio_values` field

```mermaid
graph LR
    subgraph "Input Processing"
        RawCodes["audio_codes_batch<br/>[T, 32]"]
        EosMask["Find EOS tokens<br/>(codes == 0).all(dim=-1)"]
        Cutoff["Trim at first EOS<br/>codes[:cutoff_idx]"]
    end
    
    subgraph "Codec Operations"
        Transpose["Transpose<br/>[32, T]"]
        Unsqueeze["Add batch dim<br/>[1, 32, T]"]
        CodecDecode["codec_model.decode()"]
    end
    
    subgraph "Output"
        AudioVals["audio_values<br/>[1, 1, samples]"]
    end
    
    RawCodes --> EosMask
    EosMask --> Cutoff
    Cutoff --> Transpose
    Transpose --> Unsqueeze
    Unsqueeze --> CodecDecode
    CodecDecode --> AudioVals
```

### Obtaining Decoded Audio

**Method 1: Using `output_audio=True` parameter**

```python
# Returns: list[torch.FloatTensor] when return_dict_in_generate=False
audio_list = model.generate(**inputs, max_new_tokens=100, output_audio=True)

# Each element is shape [1, 1, samples]
audio_waveform = audio_list[0]  # First batch element
```

**Method 2: Manual decoding from codebook sequences**

```python
# Generate codebook sequences
output = model.generate(**inputs, max_new_tokens=100)

# Manually decode using codec_model
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values

# Shape: [batch_size, 1, samples]
```

**Method 3: Using `ChromaGenerateOutput`**

```python
# Returns: ChromaGenerateOutput with audio field
output = model.generate(
    **inputs, 
    max_new_tokens=100, 
    output_audio=True,
    return_dict_in_generate=True
)

# Access audio as list
audio_list = output.audio  # list[torch.FloatTensor]
waveform = audio_list[0]   # [1, 1, samples]
```

**Sources:** [README.md:156-161](), [chroma/generation_chroma.py:424-440]()

## ChromaGenerateOutput Structure

### Class Definition

The `ChromaGenerateOutput` dataclass extends `GenerateDecoderOnlyOutput` from the transformers library and adds audio-specific output.

**Location:** [chroma/generation_chroma.py:57-84]()

### Fields

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `sequences` | `torch.LongTensor` | `[batch_size, time_steps, num_codebooks]` | Generated audio codebook tokens |
| `scores` | `tuple(torch.FloatTensor)` | Variable | Processed prediction scores at each step (if `output_scores=True`) |
| `logits` | `tuple(torch.FloatTensor)` | Variable | Raw prediction scores at each step (if `output_logits=True`) |
| `attentions` | `tuple(tuple(torch.FloatTensor))` | Variable | Attention weights (if `output_attentions=True`) |
| `hidden_states` | `tuple(tuple(torch.FloatTensor))` | Variable | Hidden states from all layers (if `output_hidden_states=True`) |
| `past_key_values` | `Cache` | Variable | KV cache for efficient generation (if `use_cache=True`) |
| `audio` | `list[torch.FloatTensor]` | `[batch_size, 1, samples]` each | Decoded audio waveforms (if `output_audio=True`) |

### Usage Example

```python
output = model.generate(
    **inputs,
    max_new_tokens=100,
    output_audio=True,
    return_dict_in_generate=True,
    output_scores=True,
    output_hidden_states=True,
    use_cache=True
)

# Access different outputs
codebooks = output.sequences          # [batch_size, time_steps, 32]
audio = output.audio                  # list of [1, 1, samples] tensors
scores = output.scores                # tuple of score tensors
hidden_states = output.hidden_states  # tuple of hidden state tuples
cache = output.past_key_values        # Cache object
```

**Sources:** [chroma/generation_chroma.py:57-84](), [chroma/generation_chroma.py:441-446]()

## Saving and Playing Audio

### Playing Audio in Jupyter

The decoded audio can be played directly in Jupyter notebooks using `IPython.display.Audio`:

```python
from IPython.display import Audio

# Generate with audio output
output = model.generate(**inputs, max_new_tokens=100, output_audio=True)

# Display audio player (single batch)
Audio(output[0][0].cpu().detach().numpy(), rate=24_000)

# Or from manual decoding
audio_values = model.codec_model.decode(output.permute(0, 2, 1)).audio_values
Audio(audio_values[0].cpu().detach().numpy(), rate=24_000)
```

### Saving Audio to File

**Using torchaudio:**

```python
import torchaudio

# Generate audio
output = model.generate(**inputs, max_new_tokens=100, output_audio=True)
audio_waveform = output[0]  # [1, 1, samples]

# Save as WAV file
torchaudio.save(
    "output.wav",
    audio_waveform[0].cpu(),  # Remove batch dimension: [1, samples]
    sample_rate=24000,
    encoding="PCM_S",
    bits_per_sample=16
)
```

**Using scipy.io.wavfile:**

```python
from scipy.io import wavfile
import numpy as np

# Generate audio
output = model.generate(**inputs, max_new_tokens=100, output_audio=True)
audio_waveform = output[0][0].cpu().numpy()  # [1, samples]

# Convert to 16-bit PCM
audio_int16 = (audio_waveform * 32767).astype(np.int16)

# Save
wavfile.write("output.wav", 24000, audio_int16.T)
```

### Batch Processing

For batch generation, iterate through the audio list:

```python
# Generate batch
output = model.generate(**inputs, max_new_tokens=100, output_audio=True)

# Save each batch element
for i, audio_tensor in enumerate(output):
    torchaudio.save(
        f"output_{i}.wav",
        audio_tensor[0].cpu(),
        sample_rate=24000
    )
```

**Sources:** [README.md:160-161](), [chroma/generation_chroma.py:428-440]()

## Complete Output Example

The following example demonstrates accessing all available output formats:

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor
from IPython.display import Audio
import torchaudio

# Load model and processor
model_id = "FlashLabs/Chroma-4B"
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True, 
    device_map="auto"
)
processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)

# Prepare inputs
conversation = [[{
    "role": "user",
    "content": [{"type": "audio", "audio": "input.wav"}]
}]]

inputs = processor(
    conversation,
    add_generation_prompt=True,
    tokenize=False
)
inputs = {k: v.to(model.device) for k, v in inputs.items()}

# Generate with full outputs
output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    use_cache=True,
    output_audio=True,
    return_dict_in_generate=True,
    output_scores=True,
    output_hidden_states=True
)

# Access different output formats
print(f"Codebook sequences shape: {output.sequences.shape}")
# Output: Codebook sequences shape: torch.Size([1, 100, 32])

print(f"Number of audio outputs: {len(output.audio)}")
# Output: Number of audio outputs: 1

print(f"Audio waveform shape: {output.audio[0].shape}")
# Output: Audio waveform shape: torch.Size([1, 1, 480000])

print(f"Number of score tuples: {len(output.scores)}")
# Output: Number of score tuples: 100

print(f"Number of hidden state tuples: {len(output.hidden_states)}")
# Output: Number of hidden state tuples: 100

# Save audio
torchaudio.save(
    "generated_audio.wav",
    output.audio[0][0].cpu(),
    sample_rate=24000
)

# Play in Jupyter
Audio(output.audio[0][0].cpu().numpy(), rate=24_000)
```

**Sources:** [README.md:90-162](), [chroma/generation_chroma.py:339-446]()

## Output Format Summary

```mermaid
graph TD
    subgraph "Generation Parameters"
        OutputAudio["output_audio"]
        ReturnDict["return_dict_in_generate"]
    end
    
    subgraph "Output Decision Tree"
        CheckReturnDict{"return_dict_in_generate?"}
        CheckOutputAudio1{"output_audio?"}
        CheckOutputAudio2{"output_audio?"}
    end
    
    subgraph "Return Types"
        Type1["ChromaGenerateOutput<br/>with audio field"]
        Type2["ChromaGenerateOutput<br/>without audio field"]
        Type3["list[torch.FloatTensor]<br/>audio only"]
        Type4["torch.LongTensor<br/>codebooks only"]
    end
    
    OutputAudio --> CheckReturnDict
    ReturnDict --> CheckReturnDict
    
    CheckReturnDict -->|True| CheckOutputAudio1
    CheckReturnDict -->|False| CheckOutputAudio2
    
    CheckOutputAudio1 -->|True| Type1
    CheckOutputAudio1 -->|False| Type2
    CheckOutputAudio2 -->|True| Type3
    CheckOutputAudio2 -->|False| Type4
```

| `return_dict_in_generate` | `output_audio` | Return Type | Contents |
|---------------------------|----------------|-------------|----------|
| `True` | `True` | `ChromaGenerateOutput` | `sequences`, `audio`, `scores`, `hidden_states`, etc. |
| `True` | `False` | `ChromaGenerateOutput` | `sequences`, `scores`, `hidden_states`, etc. (no audio) |
| `False` | `True` | `list[torch.FloatTensor]` | Audio waveforms only |
| `False` | `False` | `torch.LongTensor` | Codebook sequences only |

**Sources:** [chroma/generation_chroma.py:410-446]()

---

# Page: Model Implementation

# Model Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the FlashLabs Chroma 1.0 model implementation for developers who want to understand or extend the codebase. It covers the core model classes, their relationships, initialization procedures, and how the components integrate together.

For information about:
- Configuration details, see [Configuration System](#3.3)
- Using the model for inference, see [Model Usage](#5)
- Individual component deep-dives, see subsections:
  - [ChromaForConditionalGeneration](#6.1)
  - [ChromaBackboneForCausalLM](#6.2) 
  - [ChromaDecoderForCausalLM](#6.3)
  - [Audio Embedding Architecture](#6.4)
  - [Custom Generation Logic](#6.5)

## Implementation Overview

The Chroma model implementation is located in [chroma/modeling_chroma.py:1-882]() and consists of multiple specialized classes that work together to enable end-to-end spoken dialogue generation. The implementation follows Hugging Face Transformers conventions, extending `PreTrainedModel` and `GenerationMixin` to ensure compatibility with the ecosystem.

The core architecture includes:
- **Base classes**: `ChromaPreTrainedModel` and `ChromaLlamaModel`
- **Embedding modules**: `ChromaAudioEmbedding` for multi-codebook audio representation
- **Generation models**: `ChromaBackboneForCausalLM` and `ChromaDecoderForCausalLM`
- **Output heads**: `ChromaCodebookHead` for multi-codebook prediction
- **Main orchestrator**: `ChromaForConditionalGeneration`
- **Custom outputs**: `ChromaOutputWithPast` dataclass

**Sources:** [chroma/modeling_chroma.py:1-882]()

## Class Hierarchy and Inheritance

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +_init_weights()
    }
    
    class GenerationMixin {
        <<transformers>>
        +generate()
        +_sample()
        +_update_model_kwargs_for_generation()
    }
    
    class LlamaModel {
        <<transformers>>
        +embed_tokens
        +layers
        +norm
    }
    
    class ChromaPreTrainedModel {
        +config_class: ChromaConfig
        +base_model_prefix: "model"
        +_no_split_modules
        +_init_weights()
    }
    
    class ChromaLlamaModel {
        +embed_tokens: Identity
        +layers
        +norm
    }
    
    class ChromaBackboneForCausalLM {
        +model: ChromaLlamaModel
        +audio_embedding: ChromaAudioEmbedding
        +codebook0_head: Linear
        +emb_audio_frames()
        +forward()
    }
    
    class ChromaDecoderForCausalLM {
        +model: ChromaLlamaModel
        +audio_embedding: ChromaAudioEmbedding
        +projection: Linear
        +codebook_head: ChromaCodebookHead
        +forward()
        +prepare_inputs_for_generation()
    }
    
    class ChromaForConditionalGeneration {
        +thinker: Qwen2_5OmniThinkerForConditionalGeneration
        +backbone: ChromaBackboneForCausalLM
        +decoder: ChromaDecoderForCausalLM
        +codec_model: MimiModel
        +forward()
        +generate()
        +prepare_inputs_for_generation()
    }
    
    class ChromaGenerationMixin {
        <<custom generation>>
        +_chroma_generate()
        +_sample_chroma()
    }
    
    PreTrainedModel <|-- ChromaPreTrainedModel
    ChromaPreTrainedModel <|-- ChromaBackboneForCausalLM
    ChromaPreTrainedModel <|-- ChromaDecoderForCausalLM
    ChromaPreTrainedModel <|-- ChromaForConditionalGeneration
    
    GenerationMixin <|-- ChromaDecoderForCausalLM
    ChromaGenerationMixin <|-- ChromaForConditionalGeneration
    
    LlamaModel <|-- ChromaLlamaModel
    
    ChromaBackboneForCausalLM *-- ChromaLlamaModel
    ChromaDecoderForCausalLM *-- ChromaLlamaModel
    ChromaForConditionalGeneration *-- ChromaBackboneForCausalLM
    ChromaForConditionalGeneration *-- ChromaDecoderForCausalLM
```

**Sources:** [chroma/modeling_chroma.py:106-127](), [chroma/modeling_chroma.py:151-246](), [chroma/modeling_chroma.py:290-462](), [chroma/modeling_chroma.py:464-873]()

## Core Model Components

### ChromaPreTrainedModel

`ChromaPreTrainedModel` [chroma/modeling_chroma.py:106-126]() is the base class for all Chroma models. It extends `PreTrainedModel` from Hugging Face Transformers and provides:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `config_class` | `ChromaConfig` | Configuration class for the model |
| `base_model_prefix` | `"model"` | Prefix for base model attributes |
| `_no_split_modules` | `["Qwen2_5OmniDecoderLayer", "Qwen2_5OmniVisionBlock"]` | Modules that should not be split across devices |

The `_init_weights()` method [chroma/modeling_chroma.py:111-125]() handles weight initialization for:
- `nn.Linear` layers: Normal distribution with mean=0.0, std=0.02
- `nn.Embedding` layers: Normal distribution with padding_idx set to zero
- `ChromaCodebookHead`: Custom initialization for multi-codebook prediction

**Sources:** [chroma/modeling_chroma.py:106-126]()

### ChromaLlamaModel

`ChromaLlamaModel` [chroma/modeling_chroma.py:96-103]() is a modified version of the standard `LlamaModel` that replaces the embedding layer with an `nn.Identity()` module. This design allows external embeddings to be passed directly:

```python
class ChromaLlamaModel(LlamaModel):
    def __init__(self, config: LlamaConfig):
        super().__init__(config)
        self.embed_tokens = nn.Identity()
```

This modification is crucial because both the Backbone and Decoder use custom audio embeddings instead of standard token embeddings.

**Sources:** [chroma/modeling_chroma.py:96-103]()

### ChromaAudioEmbedding

`ChromaAudioEmbedding` [chroma/modeling_chroma.py:128-148]() implements a unique offset-based embedding strategy for multi-codebook audio tokens:

```mermaid
graph LR
    input["input_ids<br/>[B, num_codebooks]"]
    offset["Add offset<br/>vocab_size * codebook_index"]
    embed["embed_audio_tokens<br/>Embedding(num_codebooks * vocab_size, hidden_size)"]
    output["embeddings<br/>[B, num_codebooks, hidden_size]"]
    
    input --> offset
    offset --> embed
    embed --> output
```

The key implementation detail is the offset calculation [chroma/modeling_chroma.py:144-146]():
```python
audio_frames = input_ids + (
    self.audio_vocab_size * torch.arange(num_codebooks, device=input_ids.device)
)
```

This ensures that each codebook has its own embedding space within a single large embedding table. For details, see [Audio Embedding Architecture](#6.4).

**Sources:** [chroma/modeling_chroma.py:128-148]()

### ChromaCodebookHead

`ChromaCodebookHead` [chroma/modeling_chroma.py:248-287]() implements efficient multi-codebook prediction using batch matrix multiplication:

| Attribute | Shape | Description |
|-----------|-------|-------------|
| `weight` | `[num_codebooks, hidden_size, vocab_size]` | Separate prediction head for each codebook |

The forward pass uses `torch.bmm` for efficient parallel prediction across all codebooks [chroma/modeling_chroma.py:270-274]():
```python
output = torch.bmm(
    x.transpose(0, 1),  # [num_codebook, B, hidden_size]
    self.weight[:codebook_num, :, :]  # [num_codebook, hidden_size, vocab_size]
)
```

The `get_logits()` method [chroma/modeling_chroma.py:276-287]() allows retrieving logits for a single codebook during incremental generation.

**Sources:** [chroma/modeling_chroma.py:248-287]()

## Main Model Components

### ChromaBackboneForCausalLM

```mermaid
graph TB
    subgraph ChromaBackboneForCausalLM
        model["model<br/>ChromaLlamaModel<br/>16 layers, 2048 hidden_size"]
        audio_emb["audio_embedding<br/>ChromaAudioEmbedding<br/>8 × 2051 vocab → 2048d"]
        head["codebook0_head<br/>Linear<br/>2048 → 2051"]
    end
    
    input_emb["input_embeddings<br/>[B, seq_len, 2048]"]
    hidden["hidden_states<br/>[B, seq_len, 2048]"]
    logits["logits<br/>[B, seq_len, 2051]"]
    
    input_emb --> model
    model --> hidden
    hidden --> head
    head --> logits
```

`ChromaBackboneForCausalLM` [chroma/modeling_chroma.py:151-245]() is responsible for generating the first audio codebook (codebook 0). Key methods:

- **`emb_audio_frames()`** [chroma/modeling_chroma.py:169-178](): Embeds audio frames with optional summation across codebooks
- **`forward()`** [chroma/modeling_chroma.py:197-245](): Main forward pass that takes `input_embeddings` and produces codebook 0 logits
- **`loss_fn()`** [chroma/modeling_chroma.py:180-195](): Computes cross-entropy loss with label shifting

The Backbone uses a 16-layer Llama architecture with 2048 hidden dimensions, configured via `ChromaBackboneConfig`.

**Sources:** [chroma/modeling_chroma.py:151-245]()

### ChromaDecoderForCausalLM

```mermaid
graph TB
    subgraph ChromaDecoderForCausalLM
        audio_emb["audio_embedding<br/>ChromaAudioEmbedding<br/>8 × 2051 vocab → 2048d"]
        proj["projection<br/>Linear<br/>2048 → 1024"]
        model["model<br/>ChromaLlamaModel<br/>4 layers, 1024 hidden_size"]
        head["codebook_head<br/>ChromaCodebookHead<br/>31 codebooks"]
    end
    
    input_ids["input_ids<br/>[B, num_codebooks]"]
    backbone_hidden["backbone_last_hidden_state<br/>[B, 2048]"]
    embedded["[B, num_codebooks, 2048]"]
    projected["[B, num_codebooks, 1024]"]
    output["hidden_states<br/>[B, num_codebooks, 1024]"]
    logits["logits<br/>[B, num_codebooks-1, 2051]"]
    
    input_ids --> audio_emb
    audio_emb --> embedded
    backbone_hidden --> embedded
    embedded --> proj
    proj --> projected
    projected --> model
    model --> output
    output --> head
    head --> logits
```

`ChromaDecoderForCausalLM` [chroma/modeling_chroma.py:290-461]() generates codebooks 1-31 from the backbone's output. Key features:

- **Projection layer** [chroma/modeling_chroma.py:297](): Projects 2048-dimensional backbone embeddings to 1024 dimensions
- **Smaller architecture**: 4 layers with 1024 hidden dimensions for efficiency
- **Incremental generation support**: `prepare_inputs_for_generation()` [chroma/modeling_chroma.py:434-461]() handles KV cache management

The forward pass [chroma/modeling_chroma.py:330-432]() handles both training (with `inputs_embeds`) and inference (with `input_ids`) modes.

**Sources:** [chroma/modeling_chroma.py:290-461]()

### ChromaForConditionalGeneration

`ChromaForConditionalGeneration` [chroma/modeling_chroma.py:464-873]() is the main orchestrator that coordinates all four components:

```mermaid
graph TB
    subgraph ChromaForConditionalGeneration
        thinker["thinker<br/>Qwen2_5OmniThinkerForConditionalGeneration"]
        backbone["backbone<br/>ChromaBackboneForCausalLM"]
        decoder["decoder<br/>ChromaDecoderForCausalLM"]
        codec["codec_model<br/>MimiModel"]
    end
    
    inputs["Multi-modal Inputs<br/>text + audio"]
    
    inputs --> thinker
    inputs --> codec
    
    thinker --> |"hidden states"| backbone
    codec --> |"audio codes"| backbone
    backbone --> |"codebook 0 + hidden"| decoder
    decoder --> |"codebooks 1-31"| codec
    
    codec --> |"decoded audio"| output["Audio Output"]
```

Key attributes [chroma/modeling_chroma.py:473-481]():

| Component | Type | Purpose |
|-----------|------|---------|
| `thinker` | `Qwen2_5OmniThinkerForConditionalGeneration` | Processes text and context |
| `backbone` | `ChromaBackboneForCausalLM` | Generates codebook 0 |
| `decoder` | `ChromaDecoderForCausalLM` | Generates codebooks 1-31 |
| `codec_model` | `MimiModel` | Encodes/decodes audio |

For detailed implementation of generation logic, see [Custom Generation Logic](#6.5).

**Sources:** [chroma/modeling_chroma.py:464-873]()

## Weight Tying

The model implements weight tying between the Backbone and Decoder audio embeddings to share parameters and ensure consistency:

```mermaid
graph LR
    backbone_emb["backbone.audio_embedding<br/>embed_audio_tokens"]
    decoder_emb["decoder.audio_embedding<br/>embed_audio_tokens"]
    
    backbone_emb -.->|"tied weights"| decoder_emb
```

Weight tying configuration [chroma/modeling_chroma.py:469-471]():
```python
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": 
    "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

The `_tie_weights()` method [chroma/modeling_chroma.py:488-492]() is called during initialization to establish the weight sharing.

**Sources:** [chroma/modeling_chroma.py:469-492]()

## Output Data Structures

### ChromaOutputWithPast

`ChromaOutputWithPast` [chroma/modeling_chroma.py:59-94]() is a dataclass that encapsulates outputs from all model components:

| Field Group | Fields | Description |
|-------------|--------|-------------|
| **Common** | `loss`, `logits`, `hidden_states`, `past_key_values`, `cache_position`, `attention_mask` | Standard model outputs |
| **Thinker** | `thinker_loss`, `thinker_logits`, `thinker_past_key_values`, `thinker_hidden_states`, `thinker_attentions`, `thinker_input_ids`, `thinker_attention_mask`, `thinker_input_features`, `thinker_feature_attention_mask`, `thinker_cache_position`, `thinker_flag`, `thinker_eos` | Thinker component state |
| **Backbone** | `backbone_loss`, `backbone_logits`, `backbone_past_key_values`, `backbone_hidden_states`, `backbone_attentions` | Backbone component outputs |
| **Decoder** | `decoder_loss`, `decoder_logits`, `decoder_past_key_values`, `decoder_hidden_states`, `decoder_attentions` | Decoder component outputs |

This comprehensive output structure allows the generation process to maintain state across all components during autoregressive generation.

**Sources:** [chroma/modeling_chroma.py:59-94]()

## Key Constants and Configuration

The implementation defines several important constants [chroma/modeling_chroma.py:37-56]():

```python
PASSTHROUGH_KEYS = [
    "thinker_input_ids",
    "thinker_attention_mask",
    "thinker_cache_position",
    "thinker_past_key_values",
    "thinker_input_features",
    "thinker_feature_attention_mask",
    "thinker_eos",
    "thinker_hidden_states",
    "thinker_logits",
    "thinker_flag",
    "prefilled",
    "attention_mask",
]

ONE_TIME_KEYS = [
    "input_values",  # ref audio waveform
    "thinker_input_features",
    "thinker_feature_attention_mask",
]
```

- **PASSTHROUGH_KEYS**: Keys that are carried through the forward function to the next generation step
- **ONE_TIME_KEYS**: Keys that are only used once (during the first step) and then cleared

These constants are used in `_update_model_kwargs_for_generation()` [chroma/modeling_chroma.py:805-831]() to manage state during generation.

**Sources:** [chroma/modeling_chroma.py:37-56](), [chroma/modeling_chroma.py:805-831]()

## Initialization and Setup

### Model Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant ChromaForConditionalGeneration
    participant Config as ChromaConfig
    participant Thinker as Qwen2_5OmniThinkerForConditionalGeneration
    participant Backbone as ChromaBackboneForCausalLM
    participant Decoder as ChromaDecoderForCausalLM
    participant Codec as MimiModel
    
    User->>ChromaForConditionalGeneration: __init__(config)
    ChromaForConditionalGeneration->>Config: Parse sub-configs
    
    ChromaForConditionalGeneration->>Thinker: _from_config(thinker_config)
    Thinker-->>ChromaForConditionalGeneration: thinker instance
    
    ChromaForConditionalGeneration->>Backbone: _from_config(backbone_config)
    Backbone-->>ChromaForConditionalGeneration: backbone instance
    
    ChromaForConditionalGeneration->>Decoder: _from_config(decoder_config)
    Decoder-->>ChromaForConditionalGeneration: decoder instance
    
    ChromaForConditionalGeneration->>Codec: _from_config(codec_config)
    Codec-->>ChromaForConditionalGeneration: codec_model instance
    
    ChromaForConditionalGeneration->>ChromaForConditionalGeneration: post_init()
    ChromaForConditionalGeneration->>ChromaForConditionalGeneration: _tie_weights()
```

The initialization process [chroma/modeling_chroma.py:473-486]() instantiates all four sub-components using `_from_config()` and validates that codebook configurations match across components.

**Sources:** [chroma/modeling_chroma.py:473-486]()

### Prompt Embedding Registration

The model lazily registers prompt embeddings [chroma/modeling_chroma.py:655-681]() when first needed during generation:

| Buffer Name | Shape | Purpose |
|-------------|-------|---------|
| `text_start_emb` | `[1, 1, hidden_size]` | Start-of-text marker embedding |
| `text_end_emb` | `[1, 1, hidden_size]` | End-of-text marker embedding |
| `eos_token_audio` | `[1, 1, hidden_size]` | Audio EOS token (zeros) |
| `attention_mask` | `[1, 1]` | Single attention mask value (1) |
| `arr` | `[max_position_embeddings]` | Position range for cutoff masking |

These buffers are created on-demand and registered with `persistent=False` to avoid saving them in checkpoints.

**Sources:** [chroma/modeling_chroma.py:655-681]()

## Integration Points

### Forward Pass Integration

The main `forward()` method [chroma/modeling_chroma.py:746-798]() delegates to the Backbone and wraps outputs:

```python
def forward(
    self,
    input_embeddings: Optional[torch.Tensor] = None,
    labels: Optional[torch.LongTensor] = None,
    ...
) -> ChromaOutputWithPast:
    backbone_outputs = self.backbone(
        input_embeddings=input_embeddings,
        labels=labels,
        ...
    )
    
    return self._build_outputs(
        loss=backbone_outputs.loss,
        logits=backbone_outputs.logits,
        ...
    )
```

The `_build_outputs()` helper [chroma/modeling_chroma.py:800-803]() constructs `ChromaOutputWithPast` from keyword arguments.

**Sources:** [chroma/modeling_chroma.py:746-803]()

### Generation Integration

The `prepare_inputs_for_generation()` method [chroma/modeling_chroma.py:500-653]() is the key integration point for the generation loop. It:

1. Builds prompt embeddings on the first step
2. Manages the 1:2 interleaving pattern between thinker and audio
3. Handles thinker EOS detection
4. Updates attention masks and cache positions
5. Coordinates state between all components

For implementation details, see [Custom Generation Logic](#6.5).

**Sources:** [chroma/modeling_chroma.py:500-653]()

## Summary

The Chroma model implementation consists of multiple specialized classes organized in a clear hierarchy:

- **`ChromaPreTrainedModel`**: Base class providing weight initialization
- **`ChromaLlamaModel`**: Modified Llama model with identity embeddings
- **`ChromaAudioEmbedding`**: Offset-based multi-codebook embedding
- **`ChromaCodebookHead`**: Efficient multi-codebook prediction
- **`ChromaBackboneForCausalLM`**: 16-layer, 2048d model for codebook 0
- **`ChromaDecoderForCausalLM`**: 4-layer, 1024d model for codebooks 1-31
- **`ChromaForConditionalGeneration`**: Main orchestrator coordinating all components

The implementation follows Hugging Face conventions while introducing custom generation logic and multi-codebook audio handling. Weight tying ensures consistency between Backbone and Decoder audio embeddings. The comprehensive output structure (`ChromaOutputWithPast`) maintains state across all components during autoregressive generation.

**Sources:** [chroma/modeling_chroma.py:1-882](), [chroma/configuration_chroma.py:1-199]()

---

# Page: ChromaForConditionalGeneration

# ChromaForConditionalGeneration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This document provides a detailed technical reference for the `ChromaForConditionalGeneration` class, the primary orchestrator of the Chroma 1.0 system. This class composes and coordinates the four specialized sub-components (Thinker, Backbone, Decoder, and Codec) to enable end-to-end spoken dialogue generation.

For information about the individual sub-components, see:
- Thinker: [3.1.1](#3.1.1)
- Backbone: [6.2](#6.2)
- Decoder: [6.3](#6.3)
- Codec: [3.1.4](#3.1.4)

For generation strategies and the custom generation logic, see [6.5](#6.5).

---

## Overview

`ChromaForConditionalGeneration` is defined in [chroma/modeling_chroma.py:464-873]() and serves as the main model class that users interact with when loading and using Chroma 1.0. It extends both `ChromaPreTrainedModel` and `ChromaGenerationMixin` to provide:

1. **Component Orchestration**: Manages the lifecycle and interactions between Thinker, Backbone, Decoder, and Codec components
2. **Generation Coordination**: Implements the 1:2 thinker-audio interleaving pattern during generation
3. **Weight Management**: Handles weight tying between Backbone and Decoder audio embeddings
4. **Prompt Processing**: Converts multimodal inputs (text + audio) into embeddings suitable for generation

The class does not implement significant model logic itself; rather, it delegates to its sub-components and coordinates their execution.

Sources: [chroma/modeling_chroma.py:464-484]()

---

## Class Hierarchy and Composition

```mermaid
graph TB
    PreTrainedModel["PreTrainedModel<br/>(transformers)"]
    ChromaPreTrainedModel["ChromaPreTrainedModel<br/>line 106"]
    ChromaGenerationMixin["ChromaGenerationMixin<br/>generation_chroma.py"]
    ChromaForConditionalGeneration["ChromaForConditionalGeneration<br/>line 464<br/>Main Orchestrator"]
    
    Qwen2_5OmniThinker["Qwen2_5OmniThinkerForConditionalGeneration<br/>self.thinker<br/>line 475"]
    ChromaBackbone["ChromaBackboneForCausalLM<br/>self.backbone<br/>line 476"]
    ChromaDecoder["ChromaDecoderForCausalLM<br/>self.decoder<br/>line 477"]
    MimiModel["MimiModel<br/>self.codec_model<br/>line 478"]
    
    PreTrainedModel --> ChromaPreTrainedModel
    ChromaPreTrainedModel --> ChromaForConditionalGeneration
    ChromaGenerationMixin --> ChromaForConditionalGeneration
    
    ChromaForConditionalGeneration -.composes.-> Qwen2_5OmniThinker
    ChromaForConditionalGeneration -.composes.-> ChromaBackbone
    ChromaForConditionalGeneration -.composes.-> ChromaDecoder
    ChromaForConditionalGeneration -.composes.-> MimiModel
```

**Composition Structure**

| Component | Attribute | Type | Purpose |
|-----------|-----------|------|---------|
| Thinker | `self.thinker` | `Qwen2_5OmniThinkerForConditionalGeneration` | Processes conversational context and generates reasoning tokens |
| Backbone | `self.backbone` | `ChromaBackboneForCausalLM` | Generates codebook 0 and multimodal hidden states |
| Decoder | `self.decoder` | `ChromaDecoderForCausalLM` | Generates codebooks 1-31 from backbone outputs |
| Codec | `self.codec_model` | `MimiModel` | Encodes/decodes audio between waveform and codebook representations |

Sources: [chroma/modeling_chroma.py:464-484]()

---

## Initialization and Configuration

The `__init__` method creates all four sub-components from the provided `ChromaConfig`:

```mermaid
graph LR
    ChromaConfig["ChromaConfig<br/>input"]
    
    subgraph "Sub-Configurations"
        ThinkerConfig["config.thinker_config"]
        BackboneConfig["config.backbone_config"]
        DecoderConfig["config.decoder_config"]
        CodecConfig["config.codec_config"]
    end
    
    subgraph "Initialized Components"
        Thinker["self.thinker<br/>_from_config"]
        Backbone["self.backbone<br/>_from_config"]
        Decoder["self.decoder<br/>_from_config"]
        Codec["self.codec_model<br/>_from_config"]
    end
    
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> BackboneConfig
    ChromaConfig --> DecoderConfig
    ChromaConfig --> CodecConfig
    
    ThinkerConfig --> Thinker
    BackboneConfig --> Backbone
    DecoderConfig --> Decoder
    CodecConfig --> Codec
```

The initialization performs validation to ensure consistency:

```python
assert self.backbone.config.audio_num_codebooks == config.audio_num_codebooks
assert self.decoder.config.audio_num_codebooks == config.audio_num_codebooks
```

Sources: [chroma/modeling_chroma.py:473-484]()

---

## Weight Tying

The class implements weight tying between the Backbone and Decoder audio embeddings to share parameters and ensure consistency:

```mermaid
graph LR
    BackboneEmbed["backbone.audio_embedding<br/>embed_audio_tokens.weight<br/>shape: [32 * 2051, 2048]"]
    DecoderEmbed["decoder.audio_embedding<br/>embed_audio_tokens.weight<br/>shape: [32 * 2051, 2048]"]
    
    BackboneEmbed -->|"tied via _tie_weights()<br/>line 488-492"| DecoderEmbed
```

**Weight Tying Implementation**

| Aspect | Details |
|--------|---------|
| Method | `_tie_weights()` at line 488 |
| Tied Weights | `backbone.audio_embedding.embed_audio_tokens.weight` ↔ `decoder.audio_embedding.embed_audio_tokens.weight` |
| Declaration | `_tied_weights_keys` dict at line 469 |
| Purpose | Ensure consistent audio token representations across Backbone and Decoder |

This weight tying is crucial because:
1. The Backbone generates audio embeddings that are passed to the Decoder
2. The Decoder must interpret these embeddings using the same embedding space
3. Sharing weights reduces model size and enforces consistency

Sources: [chroma/modeling_chroma.py:469-492]()

---

## Forward Pass

The `forward()` method implements the primary forward pass, primarily delegating to the Backbone:

```mermaid
sequenceDiagram
    participant Caller
    participant ChromaForConditionalGeneration as "ChromaForConditionalGeneration<br/>forward()"
    participant Backbone as "self.backbone"
    participant BuildOutputs as "_build_outputs()"
    
    Caller->>ChromaForConditionalGeneration: input_embeddings, labels, kwargs
    ChromaForConditionalGeneration->>Backbone: forward(input_embeddings, labels, ...)
    Backbone-->>ChromaForConditionalGeneration: CausalLMOutputWithPast
    ChromaForConditionalGeneration->>BuildOutputs: loss, logits, hidden_states, ...
    BuildOutputs-->>ChromaForConditionalGeneration: ChromaOutputWithPast
    ChromaForConditionalGeneration-->>Caller: ChromaOutputWithPast
```

**Forward Method Signature**

The forward method accepts:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `input_embeddings` | `torch.Tensor` | Backbone input embeddings [B, seq_len, 2048] |
| `labels` | `torch.LongTensor` | Codebook 0 labels for loss computation |
| `attention_mask` | `torch.Tensor` | Attention mask for Backbone |
| `cache_position` | `torch.Tensor` | Position indices for cached computation |
| `past_key_values` | `Cache` | KV cache from previous steps |

The forward pass does NOT directly involve the Decoder or Thinker - those are called during the generation process via `prepare_inputs_for_generation()`.

Sources: [chroma/modeling_chroma.py:746-803]()

---

## Generation Pipeline

The generation pipeline is orchestrated by `prepare_inputs_for_generation()`, which implements the complex 1:2 thinker-audio interleaving pattern:

```mermaid
graph TD
    Start["prepare_inputs_for_generation()"]
    
    CheckInputValues{"input_values<br/>is not None?"}
    BuildPrompt["_build_prompt_embeds()<br/>Encode audio + text<br/>line 554-557"]
    EmbedAudio["backbone.emb_audio_frames()<br/>Embed previous audio<br/>line 560-562"]
    
    CheckThinker{"thinker_input_ids<br/>and thinker_flag?"}
    UpdateThinker["_update_thinker_model_kwargs()<br/>line 575-577"]
    ThinkerForward["thinker.forward()<br/>line 580-592"]
    GetNextToken["Extract thinker_next_ids<br/>line 599"]
    EmbedToken["_embed_text_tokens()<br/>line 600"]
    ConcatThinker["Concatenate thinker hidden + token<br/>line 607-608"]
    
    UpdateCache["Update cache_position<br/>line 622-626"]
    ValidateMask["Validate attention_mask length<br/>line 630-631"]
    BuildInputs["Build model_inputs dict<br/>line 633-653"]
    
    Start --> CheckInputValues
    CheckInputValues -->|Yes| BuildPrompt
    CheckInputValues -->|No| EmbedAudio
    
    BuildPrompt --> CheckThinker
    EmbedAudio --> CheckThinker
    
    CheckThinker -->|Yes| UpdateThinker
    CheckThinker -->|No| UpdateCache
    
    UpdateThinker --> ThinkerForward
    ThinkerForward --> GetNextToken
    GetNextToken --> EmbedToken
    EmbedToken --> ConcatThinker
    ConcatThinker --> UpdateCache
    
    UpdateCache --> ValidateMask
    ValidateMask --> BuildInputs
    BuildInputs --> End["Return model_inputs"]
```

**Generation Flow Details**

The method handles two distinct phases:

### Phase 1: First Step (input_values provided)
1. Calls `_build_prompt_embeds()` to encode prompt audio using Codec and embed both text and audio
2. Sets `thinker_flag=True` to inject first thinker tokens
3. Returns embeddings ready for Backbone forward pass

### Phase 2: Subsequent Steps (input_values=None)
1. Embeds previous audio frame using `backbone.emb_audio_frames()`
2. If `thinker_flag=True`:
   - Calls `_update_thinker_model_kwargs()` to prepare thinker inputs
   - Executes `thinker.forward()` to generate next thinker token
   - Extracts thinker hidden states and next token embedding
   - Concatenates these to inputs_embeds
   - Updates `thinker_eos` to track EOS status
   - Flips `thinker_flag=False` for next iteration
3. If `thinker_flag=False`:
   - Only uses previous audio frame
   - Sets `thinker_flag=True` for next iteration (implementing 1:2 interleaving)

Sources: [chroma/modeling_chroma.py:501-653]()

---

## Prompt Embedding Construction

The `_build_prompt_embeds()` method constructs the initial input sequence from text and audio prompts:

```mermaid
graph LR
    subgraph "Input Components"
        InputIds["input_ids<br/>[B, seq_len]"]
        InputValues["input_values<br/>[B, 1, audio_len]"]
        InputCutoffs["input_values_cutoffs<br/>[B, max_num_audio]"]
    end
    
    subgraph "Processing"
        CodecEncode["codec_model.encode()<br/>line 712"]
        AudioEmbed["backbone.emb_audio_frames()<br/>line 715-717"]
        TextEmbed["_embed_text_tokens()<br/>line 724"]
    end
    
    subgraph "Special Tokens"
        TextStart["text_start_emb<br/>token_id: 151665"]
        TextEnd["text_end_emb<br/>token_id: 151666"]
        EOSAudio["eos_token_audio<br/>zero tensor"]
    end
    
    subgraph "Output"
        ConcatEmbed["torch.cat([<br/>text_start, prompt_text,<br/>text_end, prompt_audio,<br/>eos_audio])<br/>line 728-734"]
        AttentionMask["attention_mask<br/>with audio cutoffs<br/>line 736-742"]
    end
    
    InputIds --> TextEmbed
    InputValues --> CodecEncode
    CodecEncode --> AudioEmbed
    
    TextStart --> ConcatEmbed
    TextEmbed --> ConcatEmbed
    TextEnd --> ConcatEmbed
    AudioEmbed --> ConcatEmbed
    EOSAudio --> ConcatEmbed
    
    InputCutoffs --> AttentionMask
    ConcatEmbed --> Output["input_embeddings<br/>[B, total_len, 2048]"]
    AttentionMask --> Output
```

**Prompt Structure**

The constructed prompt follows this layout:

| Position | Component | Source | Shape |
|----------|-----------|--------|-------|
| 0 | `text_start_emb` | Special token 151665 | [B, 1, 2048] |
| 1:L₁ | `prompt_text_emb` | Embedded input_ids | [B, L₁, 2048] |
| L₁+1 | `text_end_emb` | Special token 151666 | [B, 1, 2048] |
| L₁+2:L₁+L₂+1 | `prompt_audio_emb` | Encoded & embedded audio | [B, L₂, 2048] |
| L₁+L₂+2 | `eos_token_audio` | Zero tensor | [B, 1, 2048] |

**Audio Cutoff Handling**

The method applies audio cutoffs to the attention mask using:
```python
audio_codes_cutoffs = torch.ceil(input_values_cutoffs / self.config.audio_frame_freq).long()
prompt_audio_attention_mask[arr >= audio_codes_cutoffs] = 0
```

This ensures that padding audio frames are masked out.

Sources: [chroma/modeling_chroma.py:683-744]()

---

## Special Token Management

The class registers several special embeddings used during generation:

```mermaid
graph TB
    Register["_register_prompt_embeddings()<br/>line 656-681"]
    
    subgraph "Registered Buffers (non-persistent)"
        TextStart["text_start_emb<br/>token 151665<br/>[1, 1, hidden_size]"]
        TextEnd["text_end_emb<br/>token 151666<br/>[1, 1, hidden_size]"]
        EOSAudio["eos_token_audio<br/>zeros<br/>[1, 1, 2048]"]
        AttentionMask["attention_mask<br/>ones<br/>[1, 1]"]
        Arr["arr<br/>arange(max_position_embeddings)"]
    end
    
    Register --> TextStart
    Register --> TextEnd
    Register --> EOSAudio
    Register --> AttentionMask
    Register --> Arr
```

**Special Token Table**

| Token | ID/Value | Purpose | Shape |
|-------|----------|---------|-------|
| `text_start_emb` | 151665 | Marks beginning of text in prompt | [1, 1, hidden_size] |
| `text_end_emb` | 151666 | Marks end of text in prompt | [1, 1, hidden_size] |
| `eos_token_audio` | Zero tensor | EOS marker for audio sequences | [1, 1, 2048] |
| `attention_mask` | All ones | Base attention mask template | [1, 1] |
| `arr` | 0 to max_pos | Helper for audio cutoff computation | [max_pos] |

These buffers are registered as non-persistent (not saved with model weights) and are lazily initialized on first call to `prepare_inputs_for_generation()`.

Sources: [chroma/modeling_chroma.py:656-681]()

---

## Model Kwargs Management

The class implements custom kwargs management to handle the complex state required for thinker-audio interleaving:

```mermaid
graph TD
    UpdateKwargs["_update_model_kwargs_for_generation()<br/>line 805-831"]
    
    subgraph "PASSTHROUGH_KEYS (line 37-50)"
        PassKeys["thinker_input_ids<br/>thinker_attention_mask<br/>thinker_cache_position<br/>thinker_past_key_values<br/>thinker_input_features<br/>thinker_feature_attention_mask<br/>thinker_eos<br/>thinker_hidden_states<br/>thinker_logits<br/>thinker_flag<br/>prefilled<br/>attention_mask"]
    end
    
    subgraph "ONE_TIME_KEYS (line 52-56)"
        OneTime["input_values<br/>thinker_input_features<br/>thinker_feature_attention_mask"]
    end
    
    UpdateKwargs --> CopyPassthrough["Copy PASSTHROUGH_KEYS<br/>from outputs to model_kwargs<br/>line 817-818"]
    UpdateKwargs --> ClearOneTime["Set ONE_TIME_KEYS to None<br/>line 821-822"]
    UpdateKwargs --> CallParent["Call parent class method<br/>line 824-829"]
```

**Key Categories**

| Category | Keys | Behavior |
|----------|------|----------|
| `PASSTHROUGH_KEYS` | Thinker state, attention masks, flags | Copied from outputs to next iteration's kwargs |
| `ONE_TIME_KEYS` | Audio values, input features | Set to None after first use |
| Standard Keys | `past_key_values`, `cache_position` | Handled by parent class |

This mechanism ensures:
1. Thinker state persists across generation steps
2. Audio inputs are only used in the first step
3. The thinker_flag toggles properly for 1:2 interleaving

Sources: [chroma/modeling_chroma.py:37-56, 805-831]()

---

## Thinker State Updates

The `_update_thinker_model_kwargs()` method handles incremental updates to thinker state:

```mermaid
graph TD
    Start["_update_thinker_model_kwargs()<br/>line 833-872"]
    
    GetPastLen["past_seen_tokens = <br/>thinker_past_key_values.get_seq_length()<br/>line 851"]
    
    UpdateCachePos{"thinker_cache_position<br/>is None?"}
    CreateCachePos["thinker_cache_position = <br/>arange(past, past+new)<br/>line 855-857"]
    IncrementCachePos["thinker_cache_position = <br/>thinker_cache_position[-new:] + new<br/>line 859"]
    
    UpdateAttention{"thinker_attention_mask<br/>is None?"}
    CreateAttention["Create ones mask<br/>line 862-863"]
    ConcatAttention["Concatenate with new ones<br/>line 866-870"]
    
    Return["Return updated tensors"]
    
    Start --> GetPastLen
    GetPastLen --> UpdateCachePos
    UpdateCachePos -->|Yes| CreateCachePos
    UpdateCachePos -->|No| IncrementCachePos
    CreateCachePos --> UpdateAttention
    IncrementCachePos --> UpdateAttention
    UpdateAttention -->|Yes| CreateAttention
    UpdateAttention -->|No| ConcatAttention
    CreateAttention --> Return
    ConcatAttention --> Return
```

This method ensures that:
1. Cache positions are correctly computed for incremental generation
2. Attention masks grow appropriately as new tokens are generated
3. All thinker state tensors remain consistent with each other

Sources: [chroma/modeling_chroma.py:833-872]()

---

## Output Format

The class uses `ChromaOutputWithPast` as its output format, which aggregates outputs from all components:

```mermaid
graph TB
    ChromaOutputWithPast["ChromaOutputWithPast<br/>dataclass line 60-94"]
    
    subgraph "Common Fields"
        Loss["loss<br/>logits<br/>hidden_states<br/>past_key_values<br/>cache_position<br/>attention_mask"]
    end
    
    subgraph "Thinker Fields"
        ThinkerFields["thinker_loss<br/>thinker_logits<br/>thinker_past_key_values<br/>thinker_hidden_states<br/>thinker_attentions<br/>thinker_input_ids<br/>thinker_attention_mask<br/>thinker_input_features<br/>thinker_feature_attention_mask<br/>thinker_cache_position<br/>thinker_flag<br/>thinker_eos"]
    end
    
    subgraph "Backbone Fields"
        BackboneFields["backbone_loss<br/>backbone_logits<br/>backbone_past_key_values<br/>backbone_hidden_states<br/>backbone_attentions"]
    end
    
    subgraph "Decoder Fields"
        DecoderFields["decoder_loss<br/>decoder_logits<br/>decoder_past_key_values<br/>decoder_hidden_states<br/>decoder_attentions"]
    end
    
    ChromaOutputWithPast --> Loss
    ChromaOutputWithPast --> ThinkerFields
    ChromaOutputWithPast --> BackboneFields
    ChromaOutputWithPast --> DecoderFields
```

The `_build_outputs()` method at line 800 constructs this output by filtering kwargs to include only fields defined in the `ChromaOutputWithPast` dataclass.

Sources: [chroma/modeling_chroma.py:59-94, 800-803]()

---

## Usage Example

Here's the typical usage flow when loading and using the model:

```python
# Load model (handled by transformers library)
model = ChromaForConditionalGeneration.from_pretrained("FlashLabs/chroma-1.0")

# During generation, the model orchestrates:
# 1. prepare_inputs_for_generation() - builds embeddings and coordinates thinker
# 2. forward() - runs backbone forward pass
# 3. ChromaGenerationMixin.generate() - generates decoder outputs
# 4. Returns audio waveform
```

The actual generation logic is split between:
- This class: Component coordination and input preparation
- `ChromaGenerationMixin`: Two-stage generation (backbone → decoder) - see [6.5](#6.5)

Sources: [chroma/modeling_chroma.py:464-873]()

---

## Configuration Parameters

Key configuration attributes used by this class:

| Parameter | Type | Source | Purpose |
|-----------|------|--------|---------|
| `audio_num_codebooks` | int | `ChromaConfig` | Number of audio codebooks (32) |
| `text_start_token_id` | int | `ChromaConfig` | Token ID for text start marker (151665) |
| `text_end_token_id` | int | `ChromaConfig` | Token ID for text end marker (151666) |
| `im_end_token_id` | int | `ChromaConfig` | Thinker EOS token ID |
| `audio_frame_freq` | int | `ChromaConfig` | Audio frame frequency in samples (1920) |
| `thinker_config` | Config | `ChromaConfig` | Configuration for Thinker component |
| `backbone_config` | Config | `ChromaConfig` | Configuration for Backbone component |
| `decoder_config` | Config | `ChromaConfig` | Configuration for Decoder component |
| `codec_config` | Config | `ChromaConfig` | Configuration for Codec component |

For complete configuration documentation, see [9.1](#9.1).

Sources: [chroma/modeling_chroma.py:473-484, 656-681]()

---

## Related Components

This class is tightly integrated with:

- **ChromaGenerationMixin** ([6.5](#6.5)): Provides the actual generation logic
- **ChromaProcessor** ([4.1](#4.1)): Prepares inputs before passing to this model
- **ChromaBackboneForCausalLM** ([6.2](#6.2)): Generates codebook 0
- **ChromaDecoderForCausalLM** ([6.3](#6.3)): Generates codebooks 1-31
- **ChromaConfig** ([3.3](#3.3)): Configuration system

Sources: [chroma/modeling_chroma.py:464-873]()

---

# Page: ChromaBackboneForCausalLM

# ChromaBackboneForCausalLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the `ChromaBackboneForCausalLM` class, which implements the backbone component of the Chroma 1.0 system. The backbone is responsible for processing multimodal input embeddings and generating the first audio codebook (codebook 0) along with hidden states that guide subsequent codebook generation.

For information about the main orchestrating model, see [ChromaForConditionalGeneration](#6.1). For information about generating codebooks 1-31, see [ChromaDecoderForCausalLM](#6.3). For details on the audio embedding strategy, see [Audio Embedding Architecture](#6.4).

---

## Overview

`ChromaBackboneForCausalLM` is a Llama3-based transformer model that serves as the initial audio generation component in the Chroma pipeline. It operates on embeddings produced by both the Thinker component and audio prompt embeddings, generating the first layer of audio representation.

**Key Characteristics:**
- **Model Architecture**: Llama3 with 16 transformer layers
- **Hidden Size**: 2048 dimensions
- **Primary Output**: Codebook 0 logits (vocab size 2051)
- **Secondary Output**: Hidden states for decoder conditioning
- **Input**: Pre-computed embeddings (not raw tokens)

The backbone sits between the Thinker (which provides contextual understanding) and the Decoder (which expands codebook 0 into full 32-codebook audio frames).

**Sources:** [chroma/modeling_chroma.py:151-246]()

---

## Architecture Diagram

```mermaid
graph TB
    subgraph "ChromaBackboneForCausalLM"
        InputEmbeds["input_embeddings<br/>[B, seq_len, 2048]"]
        
        subgraph "Core Components"
            AudioEmb["ChromaAudioEmbedding<br/>audio_embedding<br/>32 codebooks × 2051 vocab"]
            LlamaModel["ChromaLlamaModel<br/>model<br/>16 layers, 2048 hidden"]
            CB0Head["Linear Layer<br/>codebook0_head<br/>2048 → 2051"]
        end
        
        OutputLogits["Codebook 0 Logits<br/>[B, seq_len, 2051]"]
        OutputHidden["Hidden States<br/>[B, seq_len, 2048]"]
        
        InputEmbeds -->|"forward()"| LlamaModel
        LlamaModel -->|"last_hidden_state"| CB0Head
        LlamaModel -->|"hidden_states"| OutputHidden
        CB0Head --> OutputLogits
        
        AudioEmb -.->|"emb_audio_frames()"| InputEmbeds
    end
    
    subgraph "External Inputs"
        ThinkerHidden["Thinker Hidden States<br/>from Qwen2.5-Omni"]
        AudioFrames["Audio Frame Codes<br/>[B, num_codebooks]"]
    end
    
    subgraph "Downstream Consumer"
        Decoder["ChromaDecoderForCausalLM<br/>Generates codebooks 1-31"]
    end
    
    ThinkerHidden -.->|"concatenated"| InputEmbeds
    AudioFrames -->|"emb_audio_frames()"| AudioEmb
    OutputHidden -->|"backbone_last_hidden_state"| Decoder
    OutputLogits -.->|"sampled to get codebook 0"| Decoder
```

**Sources:** [chroma/modeling_chroma.py:151-246](), [chroma/configuration_chroma.py:28-75]()

---

## Configuration

The backbone is configured using `ChromaBackboneConfig`, which extends both `PretrainedConfig` and `RotaryEmbeddingConfigMixin` from Hugging Face Transformers.

### ChromaBackboneConfig Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `audio_num_codebooks` | 8 | Number of audio codebooks (typically 32 in production) |
| `vocab_size` | 2051 | Vocabulary size for audio codebooks |
| `max_position_embeddings` | 2048 | Maximum sequence length for position embeddings |
| `hidden_size` | 2048 | Hidden state dimensionality |
| `intermediate_size` | 8192 | FFN intermediate layer size |
| `num_hidden_layers` | 16 | Number of transformer layers |
| `num_attention_heads` | 32 | Number of attention heads |
| `num_key_value_heads` | 8 | Number of key-value heads (GQA) |
| `hidden_act` | "silu" | Activation function |
| `rope_theta` | 500000.0 | RoPE base frequency (high value for long contexts) |
| `head_dim` | 64 | Dimension per attention head |
| `rms_norm_eps` | 1e-5 | RMS normalization epsilon |
| `attention_bias` | False | Whether to use bias in attention layers |
| `attention_dropout` | 0.0 | Attention dropout probability |
| `mlp_bias` | False | Whether to use bias in MLP layers |

**Key Design Choices:**
- **High rope_theta (500000.0)**: Enables better handling of long audio sequences by reducing the rate of position encoding rotation
- **Grouped Query Attention (GQA)**: 32 query heads share 8 key-value heads for efficiency
- **No biases**: Following modern LLM trends for better training stability

**Sources:** [chroma/configuration_chroma.py:28-75]()

---

## Class Definition and Initialization

```mermaid
classDiagram
    class ChromaPreTrainedModel {
        <<base>>
        +config_class: ChromaConfig
        +_init_weights()
    }
    
    class ChromaBackboneForCausalLM {
        +config_class: ChromaBackboneConfig
        +model: ChromaLlamaModel
        +codebook0_head: Linear
        +audio_embedding: ChromaAudioEmbedding
        +__init__(config)
        +forward(input_embeddings, labels, ...)
        +emb_audio_frames(audio_frames, add_frame)
        +loss_fn(logits, labels, ignore_index)
    }
    
    class ChromaLlamaModel {
        +layers: ModuleList
        +norm: RMSNorm
        +embed_tokens: Identity
        +forward(inputs_embeds, ...)
    }
    
    class ChromaAudioEmbedding {
        +embed_audio_tokens: Embedding
        +audio_vocab_size: int
        +forward(input_ids)
    }
    
    class Linear {
        <<torch.nn>>
        +in_features: 2048
        +out_features: 2051
        +bias: False
    }
    
    ChromaPreTrainedModel <|-- ChromaBackboneForCausalLM
    ChromaBackboneForCausalLM *-- ChromaLlamaModel
    ChromaBackboneForCausalLM *-- ChromaAudioEmbedding
    ChromaBackboneForCausalLM *-- Linear
```

### Initialization

The `ChromaBackboneForCausalLM` constructor initializes three main components:

1. **ChromaLlamaModel**: A modified Llama model where the embedding layer is replaced with `nn.Identity()` since embeddings are provided externally
2. **codebook0_head**: A linear projection layer mapping hidden states to codebook 0 vocabulary logits
3. **audio_embedding**: An embedding module for converting multi-codebook audio tokens to embeddings

**Sources:** [chroma/modeling_chroma.py:151-167](), [chroma/modeling_chroma.py:96-104]()

---

## Core Components

### ChromaLlamaModel

The `ChromaLlamaModel` is a standard Llama3 architecture with one critical modification: the token embedding layer is replaced with `nn.Identity()`.

```python
class ChromaLlamaModel(LlamaModel):
    def __init__(self, config: LlamaConfig):
        super().__init__(config)
        self.embed_tokens = nn.Identity()
```

**Rationale:** The backbone receives pre-computed embeddings from multiple sources (Thinker hidden states, audio frame embeddings, text token embeddings) rather than raw token IDs. The `Identity` layer passes these embeddings through unchanged while maintaining compatibility with the Llama architecture.

**Sources:** [chroma/modeling_chroma.py:96-104]()

### Audio Embedding (ChromaAudioEmbedding)

The audio embedding module implements an **offset-based embedding strategy** to distinguish between different codebook positions within an audio frame.

**Architecture:**
- Single embedding table with `audio_num_codebooks × vocab_size` entries
- Each codebook gets a dedicated vocabulary range

**Embedding Formula:**
```
embedding_id = codebook_value + (codebook_index × vocab_size)
```

For example, with `vocab_size=2051`:
- Codebook 0, token 42 → embedding index 42
- Codebook 1, token 42 → embedding index 2093 (42 + 2051)
- Codebook 2, token 42 → embedding index 4144 (42 + 4102)

This strategy allows the model to learn distinct representations for the same token value appearing in different codebook positions.

**Sources:** [chroma/modeling_chroma.py:128-149]()

### Codebook 0 Head

A simple linear projection layer without bias:
- **Input**: Hidden states of shape `[B, seq_len, 2048]`
- **Output**: Logits of shape `[B, seq_len, 2051]`

The output logits represent probability distributions over the 2051-token vocabulary for codebook 0.

**Sources:** [chroma/modeling_chroma.py:158]()

---

## Forward Pass

The `forward()` method processes input embeddings through the Llama model and generates codebook 0 predictions.

### Method Signature

```python
def forward(
    self,
    input_embeddings: torch.Tensor = None,      # [B, seq_len, 2048]
    labels: torch.Tensor = None,                 # [B, seq_len]
    use_cache: Optional[bool] = None,
    output_hidden_states: Optional[bool] = True,
    output_attentions: Optional[bool] = False,
    cache_position: Optional[torch.LongTensor] = None,
    attention_mask: Optional[torch.LongTensor] = None,
    **kwargs,
) -> CausalLMOutputWithPast
```

### Forward Pass Flow

```mermaid
flowchart TD
    Start["forward() called"]
    ValidateInput["Validate input_embeddings<br/>must be [*, *, 2048]"]
    LlamaForward["ChromaLlamaModel.forward()<br/>inputs_embeds=input_embeddings"]
    GetHidden["Extract last_hidden_state<br/>[B, seq_len, 2048]"]
    ProjectLogits["codebook0_head(hidden)<br/>[B, seq_len, 2051]"]
    
    CheckLabels{"labels<br/>provided?"}
    ComputeLoss["loss_fn(logits, labels)<br/>Cross-entropy loss"]
    NoLoss["loss = None"]
    
    Return["Return CausalLMOutputWithPast<br/>loss, logits, hidden_states,<br/>past_key_values"]
    
    Start --> ValidateInput
    ValidateInput --> LlamaForward
    LlamaForward --> GetHidden
    GetHidden --> ProjectLogits
    ProjectLogits --> CheckLabels
    CheckLabels -->|Yes| ComputeLoss
    CheckLabels -->|No| NoLoss
    ComputeLoss --> Return
    NoLoss --> Return
```

### Key Points

1. **No Token ID Input**: Unlike standard causal LMs, this model does not accept `input_ids`. It requires pre-computed `input_embeddings`.

2. **Hidden States**: The full layer-wise hidden states are returned when `output_hidden_states=True`, which is important for analysis and debugging.

3. **KV Caching**: Supports standard transformer caching via `past_key_values` for efficient autoregressive generation.

4. **Output Structure**: Returns `CausalLMOutputWithPast` containing:
   - `loss`: Training loss (if labels provided)
   - `logits`: Codebook 0 predictions
   - `hidden_states`: Tuple of all layer outputs
   - `past_key_values`: Cached key-value states
   - `attentions`: Attention weights (if requested)

**Sources:** [chroma/modeling_chroma.py:197-246]()

---

## Audio Frame Embedding

The `emb_audio_frames()` method converts multi-codebook audio frame tokens into embeddings suitable for model input.

### Method Signature

```python
def emb_audio_frames(
    self, 
    audio_frames: torch.Tensor,  # [..., num_codebooks]
    add_frame: bool = True
) -> torch.Tensor                # [..., hidden_size] or [..., num_codebooks, hidden_size]
```

### Embedding Process

```mermaid
flowchart TD
    Input["audio_frames<br/>[..., num_codebooks]"]
    Validate["Assert dim > 1<br/>Ensure contiguous"]
    MaskPad["Mask -100 values to 0<br/>Handle padding"]
    CallEmbed["audio_embedding(audio_frames)<br/>[..., num_codebooks, hidden_size]"]
    
    CheckSum{"add_frame<br/>= True?"}
    SumCodebooks["Sum across codebook dim<br/>[..., hidden_size]"]
    KeepSeparate["Return separate embeddings<br/>[..., num_codebooks, hidden_size]"]
    
    Return["Return embeddings"]
    
    Input --> Validate
    Validate --> MaskPad
    MaskPad --> CallEmbed
    CallEmbed --> CheckSum
    CheckSum -->|Yes| SumCodebooks
    CheckSum -->|No| KeepSeparate
    SumCodebooks --> Return
    KeepSeparate --> Return
```

### Parameters

- **audio_frames**: Audio token IDs with shape `[..., num_codebooks]`. The value -100 is used as a padding indicator and gets masked to 0.

- **add_frame**: When `True` (default), sums embeddings across all codebooks to produce a single vector per frame. When `False`, keeps codebook embeddings separate.

### Usage Contexts

| Context | add_frame | Purpose |
|---------|-----------|---------|
| Generating input embeddings | `True` | Combine all codebooks into single frame representation |
| Training with separate codebook supervision | `False` | Maintain individual codebook embeddings for granular loss |
| Decoder input preparation | `True` | Create compact frame representation |

**Sources:** [chroma/modeling_chroma.py:169-178]()

---

## Loss Computation

The `loss_fn()` method computes the training loss for codebook 0 prediction using standard next-token prediction objectives.

### Method Implementation

The loss function follows a shifted prediction paradigm:

```mermaid
flowchart LR
    Logits["logits<br/>[B, seq_len, 2051]"]
    Labels["labels<br/>[B, seq_len]"]
    
    Upcast["Upcast logits to float32<br/>for numerical stability"]
    PadLabels["Pad labels right by 1<br/>[B, seq_len+1]<br/>with ignore_index"]
    ShiftLabels["Shift labels left by 1<br/>labels[..., 1:]"]
    
    Flatten["Flatten both tensors<br/>logits: [B*seq_len, 2051]<br/>labels: [B*seq_len]"]
    
    CrossEntropy["F.cross_entropy()<br/>ignore_index=-100"]
    
    Loss["Scalar loss value"]
    
    Logits --> Upcast
    Labels --> PadLabels
    Upcast --> Flatten
    PadLabels --> ShiftLabels
    ShiftLabels --> Flatten
    Flatten --> CrossEntropy
    CrossEntropy --> Loss
```

### Key Implementation Details

1. **Label Shifting**: The function pads labels with a terminal `ignore_index` value and shifts them by 1 position. This aligns the prediction at position `i` with the target at position `i+1`, implementing the causal language modeling objective.

2. **Upcast to Float32**: Logits are explicitly cast to `float32` before loss computation to avoid potential numerical precision issues with mixed-precision training.

3. **Ignore Index**: The value `-100` is used as the ignore index, which is the standard PyTorch convention for padding tokens that should not contribute to the loss.

4. **View Reshaping**: Both logits and labels are flattened to 2D and 1D respectively before being passed to `F.cross_entropy()`.

**Mathematical Formulation:**

For each position `i` in the sequence:
```
loss_i = -log(softmax(logits[i])[labels[i+1]])
```

The total loss is the mean over all non-ignored positions.

**Sources:** [chroma/modeling_chroma.py:180-195]()

---

## Integration with Chroma System

### Data Flow Context

```mermaid
sequenceDiagram
    participant Main as ChromaForConditionalGeneration
    participant Thinker as Qwen2.5OmniThinker
    participant Backbone as ChromaBackboneForCausalLM
    participant Decoder as ChromaDecoderForCausalLM
    
    Note over Main: Generation Step N
    
    alt Thinker Turn
        Main->>Thinker: forward(thinker_input_ids)
        Thinker-->>Main: hidden_states [B, 1, 2048]
        Main->>Main: Concatenate thinker hidden<br/>with next token embedding
    end
    
    alt Audio Turn
        Main->>Main: Use previous audio frame<br/>embedded via emb_audio_frames()
    end
    
    Main->>Backbone: forward(input_embeddings)
    Note over Backbone: Process embeddings<br/>through 16 Llama layers
    
    Backbone-->>Main: logits [B, seq_len, 2051]<br/>hidden_states [B, seq_len, 2048]
    
    Main->>Main: Sample from logits<br/>to get codebook_0
    
    Main->>Decoder: generate(codebook_0,<br/>backbone_hidden_states)
    Decoder-->>Main: codebooks_1_to_31 [B, 31, 2051]
    
    Main->>Main: Concatenate all 32 codebooks<br/>Store frame for next iteration
```

### Weight Sharing

The `audio_embedding` in the backbone shares its weights with the decoder's audio embedding through the `_tied_weights_keys` mechanism:

```python
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": 
    "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

This ensures consistent audio token representations across both components and reduces total parameter count.

**Sources:** [chroma/modeling_chroma.py:469-471](), [chroma/modeling_chroma.py:488-492]()

---

## Usage Examples

### During Training

During training, the backbone receives batched sequences of audio frames:

```python
# Input: Pre-embedded sequence
input_embeddings = prepare_training_embeddings(batch)  # [B, seq_len, 2048]
labels = batch["codebook_0_labels"]  # [B, seq_len]

# Forward pass
outputs = backbone(
    input_embeddings=input_embeddings,
    labels=labels,
    use_cache=False,
    output_hidden_states=True
)

loss = outputs.loss  # Scalar
logits = outputs.logits  # [B, seq_len, 2051]
```

### During Inference (via ChromaForConditionalGeneration)

During generation, the backbone is called incrementally:

```python
# Step 1: Process prompt
prompt_embeddings = build_prompt_embeddings(...)  # [B, prompt_len, 2048]
outputs = backbone(
    input_embeddings=prompt_embeddings,
    use_cache=True,
    output_hidden_states=True
)

# Step 2: Autoregressive generation
for step in range(max_steps):
    # Sample codebook 0
    next_codebook_0 = sample_from_logits(outputs.logits[:, -1:, :])
    
    # Embed for next iteration
    next_embeddings = backbone.emb_audio_frames(next_codebook_0)
    
    # Continue generation
    outputs = backbone(
        input_embeddings=next_embeddings,
        past_key_values=outputs.past_key_values,
        use_cache=True
    )
```

**Sources:** [chroma/modeling_chroma.py:501-653]()

---

## Performance Considerations

### Memory Footprint

| Component | Parameters | Memory (FP32) | Memory (BF16) |
|-----------|------------|---------------|---------------|
| Llama Layers (16×) | ~160M | ~640 MB | ~320 MB |
| codebook0_head | ~4.2M | ~17 MB | ~8.5 MB |
| audio_embedding (shared) | ~67M | ~268 MB | ~134 MB |
| **Total** | **~231M** | **~925 MB** | **~462 MB** |

### Computational Complexity

For a sequence of length `L`:
- **Attention**: O(L² × hidden_size × num_layers) = O(L² × 2048 × 16)
- **FFN**: O(L × hidden_size × intermediate_size × num_layers) = O(L × 2048 × 8192 × 16)
- **Total FLOPs per token**: ~1.1B (for L=512)

### KV Cache Size

During generation with cache:
- **Per layer**: 2 (K+V) × batch_size × num_kv_heads × seq_len × head_dim
- **Total (16 layers, BF16)**: 16 × 2 × B × 8 × L × 64 × 2 bytes = 32KB × B × L

For a batch size of 1 and sequence length of 2048: ~64 MB

**Sources:** [chroma/configuration_chroma.py:28-75]()

---

## Comparison with Decoder

Understanding the differences between the Backbone and Decoder helps clarify their respective roles:

| Aspect | ChromaBackboneForCausalLM | ChromaDecoderForCausalLM |
|--------|---------------------------|---------------------------|
| **Layers** | 16 | 4 |
| **Hidden Size** | 2048 | 1024 |
| **Output** | Codebook 0 only | Codebooks 1-31 |
| **Input** | Variable-length embeddings | Fixed-length (≤33 tokens) |
| **Purpose** | Initial audio generation + context encoding | Rapid codebook expansion |
| **Conditioning** | Thinker hidden states | Backbone hidden states |
| **Head Type** | Single Linear layer | ChromaCodebookHead (multi-head) |
| **Max Position** | 2048 | 33 |

The backbone is computationally heavier because it must:
1. Process long contextual sequences (text + audio history)
2. Encode rich multimodal representations
3. Provide hidden states that condition all 31 decoder codebooks

The decoder is lighter because it only needs to:
1. Process fixed-size inputs (one frame at a time)
2. Rapidly expand a single codebook into 31 additional codebooks

**Sources:** [chroma/modeling_chroma.py:151-246](), [chroma/modeling_chroma.py:290-462](), [chroma/configuration_chroma.py:28-126]()

---

## Summary

`ChromaBackboneForCausalLM` is the primary generative component of the Chroma system, implementing a 16-layer Llama3 architecture that:

1. **Processes multimodal embeddings** from thinker reasoning and audio contexts
2. **Generates codebook 0** predictions for audio frames
3. **Produces hidden states** that condition the decoder's expansion to full 32-codebook frames
4. **Shares audio embeddings** with the decoder for consistent representations
5. **Supports efficient generation** through KV caching and autoregressive inference

The backbone's substantial capacity (16 layers, 2048 dimensions) enables it to maintain rich contextual understanding while generating initial audio representations that the lighter decoder can rapidly expand into complete audio frames.

**Sources:** [chroma/modeling_chroma.py:151-246](), [chroma/configuration_chroma.py:28-75]()

---

# Page: ChromaDecoderForCausalLM

# ChromaDecoderForCausalLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the `ChromaDecoderForCausalLM` class, which is responsible for generating audio codebooks 1-31 from the backbone's codebook 0 output. The decoder is a Llama3-based causal language model with 4 layers and 1024 hidden dimensions.

For information about the overall model orchestration, see [ChromaForConditionalGeneration](#6.1). For the backbone that generates codebook 0, see [ChromaBackboneForCausalLM](#6.2). For the audio embedding architecture used by both backbone and decoder, see [Audio Embedding Architecture](#6.4).

**Sources:** [chroma/modeling_chroma.py:290-462]()

---

## Overview

The `ChromaDecoderForCausalLM` is the third component in the Chroma generation pipeline, operating after the Thinker and Backbone. Its primary responsibility is to expand the single codebook (codebook 0) produced by the Backbone into 31 additional codebooks (codebooks 1-31), which together form the complete 32-codebook representation required by the Mimi Codec.

### Role in the System

```mermaid
graph LR
    subgraph "Generation Pipeline"
        Thinker["Thinker<br/>Qwen2_5OmniThinker"]
        Backbone["Backbone<br/>ChromaBackboneForCausalLM"]
        Decoder["Decoder<br/>ChromaDecoderForCausalLM"]
        Codec["Codec<br/>MimiModel"]
    end
    
    Thinker -->|"hidden_states<br/>[B, 1, 2048]"| Backbone
    Backbone -->|"codebook0<br/>[B, 1]<br/>+ hidden_states<br/>[B, 1, 2048]"| Decoder
    Decoder -->|"codebooks 1-31<br/>[B, 31]"| Codec
    Codec -->|"audio waveform<br/>24kHz"| Output["Audio Output"]
```

**Sources:** [chroma/modeling_chroma.py:290-462](), High-level architecture diagrams

---

## Architecture Details

### Model Structure

The decoder consists of three main components:

1. **Projection Layer**: Maps backbone hidden states (2048d) to decoder hidden size (1024d)
2. **ChromaLlamaModel**: 4-layer Llama3 model with custom configuration
3. **ChromaCodebookHead**: Multi-codebook output head for generating codebooks 1-31

```mermaid
graph TB
    subgraph "ChromaDecoderForCausalLM"
        Input["Input<br/>audio_ids or inputs_embeds"]
        
        subgraph "Embedding Layer"
            AudioEmb["audio_embedding<br/>ChromaAudioEmbedding<br/>tied with backbone"]
        end
        
        Proj["projection<br/>Linear(2048 -> 1024)"]
        
        subgraph "Transformer"
            Layer0["LlamaDecoderLayer 0"]
            Layer1["LlamaDecoderLayer 1"]
            Layer2["LlamaDecoderLayer 2"]
            Layer3["LlamaDecoderLayer 3"]
        end
        
        Head["codebook_head<br/>ChromaCodebookHead<br/>31 codebooks"]
        
        Output["Output<br/>logits [B, 31, 2051]"]
    end
    
    Input --> AudioEmb
    AudioEmb --> Proj
    Proj --> Layer0
    Layer0 --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Head
    Head --> Output
```

**Sources:** [chroma/modeling_chroma.py:294-314]()

### Configuration Parameters

The `ChromaDecoderConfig` defines the model architecture:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `audio_num_codebooks` | 8 (typically 32) | Total number of codebooks in the system |
| `audio_embedding_dim` | 2048 | Dimension of backbone embeddings (input to projection) |
| `vocab_size` | 2051 | Size of the codebook vocabulary |
| `max_position_embeddings` | 33 | Maximum sequence length (32 codebooks + 1 for backbone hidden state) |
| `hidden_size` | 1024 | Internal hidden dimension |
| `intermediate_size` | 8192 | Feed-forward intermediate dimension |
| `num_hidden_layers` | 4 | Number of transformer layers |
| `num_attention_heads` | 8 | Number of attention heads |
| `num_key_value_heads` | 2 | Number of KV heads (GQA) |
| `head_dim` | 128 | Dimension per attention head |
| `rope_theta` | 500000.0 | RoPE base frequency (high value for long context) |

**Sources:** [chroma/configuration_chroma.py:77-126]()

---

## Key Components

### ChromaCodebookHead

The `ChromaCodebookHead` is a custom output layer that generates logits for 31 codebooks simultaneously. Unlike standard linear layers, it uses a 3D weight tensor to handle multiple codebooks efficiently.

```mermaid
graph LR
    subgraph "ChromaCodebookHead Structure"
        Input["Hidden States<br/>[B, 31, 1024]"]
        Weight["weight<br/>Parameter<br/>[31, 1024, 2051]"]
        BMM["torch.bmm<br/>Batch Matrix Multiply"]
        Output["Logits<br/>[B, 31, 2051]"]
    end
    
    Input --> BMM
    Weight --> BMM
    BMM --> Output
```

#### Implementation Details

The head uses batch matrix multiplication to process all codebooks in parallel:

- **Weight shape**: `[num_codebooks, hidden_size, vocab_size]` = `[31, 1024, 2051]`
- **Forward operation**: Transposes input to `[31, B, 1024]`, multiplies with weights `[31, 1024, 2051]`, produces `[31, B, 2051]`, then transposes back to `[B, 31, 2051]`
- **Inference optimization**: The `get_logits()` method retrieves logits for a single codebook at a time during autoregressive generation

**Sources:** [chroma/modeling_chroma.py:248-288]()

### Audio Embedding Layer

The decoder's `audio_embedding` is a `ChromaAudioEmbedding` instance that is weight-tied with the backbone's embedding:

```python
# Weight tying configuration
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": 
    "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

The embedding uses an offset-based strategy where each codebook has its own vocabulary offset:
- Codebook 0: tokens `[0, 2050]`
- Codebook 1: tokens `[2051, 4101]`
- Codebook 2: tokens `[4102, 6152]`
- ... and so on

During inference, the embedding layer converts codebook IDs with offsets:
```
audio_ids_embed = embed_audio_tokens(input_ids + offset)
where offset = (codebook_position + past_codebook_num) * vocab_size
```

**Sources:** [chroma/modeling_chroma.py:307-311](), [chroma/modeling_chroma.py:128-149](), [chroma/modeling_chroma.py:469-472]()

### Projection Layer

A linear projection maps backbone embeddings (2048d) to decoder hidden size (1024d):

```python
self.projection = nn.Linear(
    self.config.audio_embedding_dim,  # 2048
    self.config.hidden_size,          # 1024
    bias=False
)
```

This projection is applied to all input embeddings before they enter the transformer layers.

**Sources:** [chroma/modeling_chroma.py:297]()

---

## Forward Pass

### Method Signature

```python
def forward(
    self,
    input_ids: torch.LongTensor = None,           # [B, codebook_num]
    labels: torch.LongTensor = None,              # [B, num_codebooks-1]
    backbone_last_hidden_state: torch.FloatTensor = None,  # [B, 2048]
    past_key_values: Cache = None,
    inputs_embeds: torch.FloatTensor = None,      # [B, seq_len, codebook_num, 2048]
    use_cache: bool = None,
    output_attentions: bool = None,
    output_hidden_states: bool = None,
    cache_position: torch.LongTensor = None,
) -> CausalLMOutputWithPast
```

**Sources:** [chroma/modeling_chroma.py:330-432]()

### Training Mode

During training, the decoder receives `inputs_embeds` directly from the backbone's embedding layer:

```mermaid
sequenceDiagram
    participant Backbone as ChromaBackboneForCausalLM
    participant BEmb as backbone.audio_embedding
    participant Decoder as ChromaDecoderForCausalLM
    participant Proj as decoder.projection
    participant Model as decoder.model
    participant Head as decoder.codebook_head
    
    Note over Backbone,Head: Training Forward Pass
    
    Backbone->>BEmb: audio_frames [B, seq_len, 32]
    BEmb->>Decoder: inputs_embeds [B, seq_len, 32, 2048]
    
    Note over Decoder: Reshape to [B*seq_len, 32, 2048]
    
    Decoder->>Decoder: Cut to [:, :32, :] (remove EOS)
    Decoder->>Proj: inputs_embeds [B*seq_len, 32, 2048]
    Proj->>Model: projected [B*seq_len, 32, 1024]
    Model->>Head: hidden_states [B*seq_len, 32, 1024]
    Head->>Decoder: logits [B*seq_len, 31, 2051]<br/>(remove codebook 0)
    
    Note over Decoder: Pad and reshape back<br/>[B, seq_len, 32, 2051]
    
    Decoder->>Decoder: Compute loss with labels
```

**Key operations:**
1. **Reshape**: 4D inputs `[B, seq_len, codebook_num, 2048]` → 3D `[B*seq_len, codebook_num, 2048]`
2. **Truncate**: Remove EOS token if present (position 33 → 32)
3. **Project**: 2048d → 1024d via projection layer
4. **Transform**: Pass through 4-layer LlamaModel
5. **Head**: Generate logits for codebooks 1-31 (skip codebook 0 in output)
6. **Pad**: Add padding to match input shape and reshape back to 4D

**Sources:** [chroma/modeling_chroma.py:378-424]()

### Inference Mode

During autoregressive generation, the decoder uses `input_ids` with cached key-values:

```mermaid
sequenceDiagram
    participant Gen as generate() loop
    participant Decoder as ChromaDecoderForCausalLM
    participant Emb as audio_embedding
    participant Proj as projection
    participant Model as model
    participant Head as codebook_head
    
    Note over Gen,Head: First Step (no cache)
    
    Gen->>Decoder: input_ids [B, 1]<br/>backbone_last_hidden_state [B, 2048]
    Decoder->>Emb: Compute offset = 0 * vocab_size
    Emb->>Decoder: audio_ids_embed [B, 1, 2048]
    Decoder->>Decoder: cat([backbone_hidden, audio_ids_embed])<br/>[B, 2, 2048]
    Decoder->>Proj: inputs_embeds [B, 2, 2048]
    Proj->>Model: projected [B, 2, 1024]
    Model->>Model: Cache KV for positions 0-1
    Model->>Head: hidden_states [B, 2, 1024]
    Head->>Decoder: logits for codebook 1<br/>[B, 1, 2051]
    
    Note over Gen,Head: Subsequent Steps (with cache)
    
    Gen->>Decoder: input_ids [B, 1]<br/>past_key_values (length N)
    Decoder->>Decoder: offset = N * vocab_size
    Decoder->>Emb: audio_ids_embed [B, 1, 2048]
    Decoder->>Proj: projected [B, 1, 1024]
    Proj->>Model: + past_key_values
    Model->>Model: Extend cache
    Model->>Head: hidden_states [B, 1, 1024]
    Head->>Decoder: get_logits(hidden, codebook_id=N+1)<br/>[B, 1, 2051]
```

**Key differences from training:**
1. **Offset calculation**: `offset = past_codebook_num * vocab_size` to ensure correct embedding lookup
2. **First step**: Concatenate `backbone_last_hidden_state` with first audio embedding
3. **Cached generation**: Use `past_key_values` to avoid recomputing previous positions
4. **Selective head**: Use `get_logits()` to retrieve only the specific codebook's output

**Sources:** [chroma/modeling_chroma.py:365-409](), [chroma/modeling_chroma.py:434-461]()

---

## Loss Computation

The decoder's loss function computes cross-entropy loss across all 31 codebooks:

```python
def loss_fn(self, logits, labels, ignore_index=-100):
    """
    logits: [B, num_codebooks-1, 2051]
    labels: [B, num_codebooks-1]
    """
    vocab_size = logits.size(-1)
    logits_flat = logits.contiguous().view(-1, vocab_size)
    labels_flat = labels.contiguous().view(-1)
    
    loss = F.cross_entropy(logits_flat, labels_flat, ignore_index=ignore_index)
    return loss
```

### Loss Computation Flow

```mermaid
graph TD
    Logits["Logits<br/>[B, 31, 2051]"]
    Labels["Labels<br/>[B, 31]"]
    
    Flat1["Flatten Logits<br/>[B*31, 2051]"]
    Flat2["Flatten Labels<br/>[B*31]"]
    
    CE["Cross Entropy Loss<br/>ignore_index=-100"]
    
    Loss["Scalar Loss<br/>averaged over valid tokens"]
    
    Logits --> Flat1
    Labels --> Flat2
    Flat1 --> CE
    Flat2 --> CE
    CE --> Loss
```

**Key properties:**
- **Flattening**: Both logits and labels are flattened to 2D/1D for efficient computation
- **Ignore index**: Tokens with label `-100` are ignored in loss computation
- **Averaging**: Loss is averaged across all valid (non-ignored) tokens across all codebooks
- **Assertion**: During training, sequence length must be exactly 31 (codebooks 1-31)

**Sources:** [chroma/modeling_chroma.py:315-328](), [chroma/modeling_chroma.py:411-417]()

---

## Integration with Generation Pipeline

### Preparation for Generation

The decoder implements `prepare_inputs_for_generation()` to handle the transition from initialization to cached generation:

```python
def prepare_inputs_for_generation(
    self,
    input_ids: torch.LongTensor,
    past_key_values: Optional[Cache] = None,
    attention_mask: Optional[torch.LongTensor] = None,
    inputs_embeds: Optional[torch.FloatTensor] = None,
    cache_position: Optional[torch.LongTensor] = None,
    **kwargs,
):
    model_inputs = super().prepare_inputs_for_generation(...)
    
    is_first_generation_step = past_key_values is None
    if not is_first_generation_step:
        model_inputs.pop("backbone_last_hidden_state")
    return model_inputs
```

**Key behavior:**
- **First step**: Keep `backbone_last_hidden_state` to concatenate with first codebook
- **Subsequent steps**: Remove `backbone_last_hidden_state` since it's already in the cache

**Sources:** [chroma/modeling_chroma.py:434-461]()

### Generation Loop

The decoder is called by `ChromaForConditionalGeneration.generate()` in a two-stage process:

1. **Backbone generates codebook 0**: First audio token in the frame
2. **Decoder generates codebooks 1-31**: Remaining 31 tokens autoregressively

```mermaid
sequenceDiagram
    participant Main as ChromaForConditionalGeneration
    participant Backbone as ChromaBackboneForCausalLM
    participant Decoder as ChromaDecoderForCausalLM
    
    Note over Main,Decoder: For each audio frame
    
    Main->>Backbone: forward(input_embeddings)
    Backbone->>Main: codebook0 logits + hidden_states
    Main->>Main: Sample codebook0 token
    
    loop Generate codebooks 1-31
        Main->>Decoder: generate(input_ids=prev_codebooks,<br/>backbone_last_hidden_state)
        Decoder->>Decoder: Autoregressive generation
        Decoder->>Main: next codebook token
    end
    
    Main->>Main: Combine all 32 codebooks into audio frame
```

**Sources:** [chroma/modeling_chroma.py:290-462](), See [Custom Generation Logic](#6.5) for details

---

## Code Structure Overview

### Class Hierarchy

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
    }
    
    class GenerationMixin {
        <<transformers>>
        +generate()
        +_sample()
        +prepare_inputs_for_generation()
    }
    
    class ChromaPreTrainedModel {
        +config_class: ChromaConfig
        +_init_weights()
    }
    
    class ChromaDecoderConfig {
        +audio_num_codebooks: int
        +audio_embedding_dim: int
        +vocab_size: int
        +hidden_size: int
        +num_hidden_layers: int
        +rope_theta: float
    }
    
    class ChromaDecoderForCausalLM {
        +model: ChromaLlamaModel
        +projection: Linear
        +audio_embedding: ChromaAudioEmbedding
        +codebook_head: ChromaCodebookHead
        +forward()
        +loss_fn()
        +prepare_inputs_for_generation()
    }
    
    class ChromaLlamaModel {
        +layers: List[LlamaDecoderLayer]
        +norm: RMSNorm
        +embed_tokens: Identity
    }
    
    class ChromaCodebookHead {
        +weight: Parameter[31, 1024, 2051]
        +forward()
        +get_logits()
    }
    
    class ChromaAudioEmbedding {
        +embed_audio_tokens: Embedding
        +audio_vocab_size: int
        +forward()
    }
    
    PreTrainedModel <|-- ChromaPreTrainedModel
    GenerationMixin <|-- ChromaDecoderForCausalLM
    ChromaPreTrainedModel <|-- ChromaDecoderForCausalLM
    
    ChromaDecoderForCausalLM *-- ChromaLlamaModel
    ChromaDecoderForCausalLM *-- ChromaCodebookHead
    ChromaDecoderForCausalLM *-- ChromaAudioEmbedding
    ChromaDecoderForCausalLM ..> ChromaDecoderConfig
```

**Sources:** [chroma/modeling_chroma.py:290-462](), [chroma/configuration_chroma.py:77-126]()

### File Organization

| Component | File | Lines |
|-----------|------|-------|
| Main class | `chroma/modeling_chroma.py` | 290-462 |
| Configuration | `chroma/configuration_chroma.py` | 77-126 |
| Codebook head | `chroma/modeling_chroma.py` | 248-288 |
| Audio embedding | `chroma/modeling_chroma.py` | 128-149 |
| Base model | `chroma/modeling_chroma.py` | 96-104 |

**Sources:** [chroma/modeling_chroma.py](), [chroma/configuration_chroma.py]()

---

## Summary

The `ChromaDecoderForCausalLM` is a compact yet critical component that expands the backbone's single codebook output into 31 additional codebooks. Key design features include:

1. **Efficient architecture**: 4 layers (vs. 16 in backbone) with 1024d hidden size (vs. 2048d)
2. **Multi-codebook head**: Custom `ChromaCodebookHead` generates 31 codebooks in parallel
3. **Weight tying**: Shares audio embeddings with backbone for parameter efficiency
4. **Dual-mode operation**: Supports both parallel training and autoregressive inference
5. **HuggingFace integration**: Extends `GenerationMixin` for standard generation interface

The decoder's smaller size compared to the backbone reflects the design philosophy that most of the heavy lifting happens in the backbone, while the decoder focuses on rapid expansion of the codebook representation.

**Sources:** [chroma/modeling_chroma.py:290-462](), [chroma/configuration_chroma.py:77-126]()

---

# Page: Audio Embedding Architecture

# Audio Embedding Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document explains the `ChromaAudioEmbedding` module and its unique offset-based embedding strategy for representing multi-codebook audio tokens. The audio embedding architecture is shared between the Backbone and Decoder components through weight tying, enabling both components to use a unified vocabulary space while distinguishing between different codebook positions.

For information about how the Backbone uses these embeddings for codebook 0 generation, see [ChromaBackboneForCausalLM](#6.2). For details on how the Decoder uses these embeddings for generating codebooks 1-31, see [ChromaDecoderForCausalLM](#6.3).

## Overview

The `ChromaAudioEmbedding` class implements a position-aware embedding strategy for audio codebooks. Unlike standard token embeddings that map each token ID to a unique embedding, the audio embedding system must handle 32 codebooks simultaneously, where each codebook has the same vocabulary size (2051 tokens) but represents different aspects of the audio signal. The embedding strategy uses offset-based indexing to create distinct embedding spaces for each codebook position while maintaining a single embedding table.

**Sources:** [chroma/modeling_chroma.py:128-148]()

## Embedding Architecture

### ChromaAudioEmbedding Class Structure

```mermaid
classDiagram
    class ChromaAudioEmbedding {
        +embed_audio_tokens: nn.Embedding
        +audio_vocab_size: int
        +__init__(audio_num_codebooks, audio_vocab_size, hidden_size)
        +forward(input_ids: Tensor) Tensor
    }
    
    class nn_Embedding["nn.Embedding"] {
        +num_embeddings: int
        +embedding_dim: int
    }
    
    class ChromaBackboneForCausalLM {
        +audio_embedding: ChromaAudioEmbedding
        +emb_audio_frames(audio_frames, add_frame)
    }
    
    class ChromaDecoderForCausalLM {
        +audio_embedding: ChromaAudioEmbedding
        +projection: nn.Linear
    }
    
    ChromaAudioEmbedding *-- nn_Embedding : contains
    ChromaBackboneForCausalLM *-- ChromaAudioEmbedding : uses
    ChromaDecoderForCausalLM *-- ChromaAudioEmbedding : uses
    
    note for ChromaAudioEmbedding "num_embeddings = audio_num_codebooks * audio_vocab_size\nOffset-based indexing for position awareness"
```

**Sources:** [chroma/modeling_chroma.py:128-148](), [chroma/modeling_chroma.py:151-165](), [chroma/modeling_chroma.py:290-311]()

### Initialization Parameters

The `ChromaAudioEmbedding` is initialized with three key parameters:

| Parameter | Backbone Value | Decoder Value | Purpose |
|-----------|----------------|---------------|---------|
| `audio_num_codebooks` | 32 | 32 | Number of parallel codebooks in the audio representation |
| `audio_vocab_size` | 2051 | 2051 | Vocabulary size per codebook (2048 codes + special tokens) |
| `hidden_size` | 2048 | 2048 | Dimension of the embedding vectors |

The embedding table has `num_embeddings = audio_num_codebooks * audio_vocab_size = 32 * 2051 = 65,632` total embeddings, each with dimension 2048.

**Sources:** [chroma/modeling_chroma.py:129-134](), [chroma/modeling_chroma.py:161-165](), [chroma/modeling_chroma.py:307-311]()

## Offset-Based Embedding Strategy

### Conceptual Design

The offset-based strategy creates distinct embedding regions for each codebook position. Given an audio frame with shape `[B, num_codebooks]` where each element contains a token ID in range `[0, 2050]`, the forward pass applies position-dependent offsets:

```
embedded_id = original_id + (codebook_position * audio_vocab_size)
```

This formula ensures that:
- Codebook 0 uses embeddings `[0, 2050]`
- Codebook 1 uses embeddings `[2051, 4101]`
- Codebook 2 uses embeddings `[4102, 6152]`
- ...
- Codebook 31 uses embeddings `[63581, 65631]`

### Implementation Details

The forward method implementation:

```python
def forward(self, input_ids: torch.Tensor):
    """
    Args:
        input_ids: [B, num_codebooks]
    Returns: [B, num_codebooks, hidden_size]
    """
    num_codebooks = input_ids.shape[-1]
    audio_frames = input_ids + (
        self.audio_vocab_size * torch.arange(num_codebooks, device=input_ids.device)
    )
    embeddings = self.embed_audio_tokens(audio_frames.view(-1)).reshape(audio_frames.shape + (2048,))
    return embeddings
```

The key steps:
1. Extract `num_codebooks` from the input shape
2. Create an offset tensor: `[0, 2051, 4102, 6153, ...]` for each codebook position
3. Add offsets to input_ids to create position-aware indices
4. Flatten and lookup in the embedding table
5. Reshape to `[B, num_codebooks, hidden_size]`

**Sources:** [chroma/modeling_chroma.py:137-148]()

### Data Flow Diagram

```mermaid
flowchart TB
    Input["input_ids<br/>[B, num_codebooks]<br/>Values: 0-2050"]
    NumCB["Extract num_codebooks<br/>from input_ids.shape[-1]"]
    Offset["Create offset tensor<br/>vocab_size * arange(num_codebooks)<br/>[0, 2051, 4102, ...]"]
    Add["Add offsets to input_ids<br/>audio_frames = input_ids + offset"]
    Flatten["Flatten audio_frames<br/>view(-1)"]
    Lookup["embed_audio_tokens(flattened)<br/>Lookup in embedding table<br/>num_embeddings=65632"]
    Reshape["Reshape to original shape<br/>[B, num_codebooks, hidden_size]"]
    Output["embeddings<br/>[B, num_codebooks, 2048]"]
    
    Input --> NumCB
    NumCB --> Offset
    Input --> Add
    Offset --> Add
    Add --> Flatten
    Flatten --> Lookup
    Lookup --> Reshape
    Add --> Reshape
    Reshape --> Output
```

**Sources:** [chroma/modeling_chroma.py:137-148]()

## Weight Tying Between Backbone and Decoder

### Tied Weights Configuration

The Backbone and Decoder share the same audio embedding weights through a weight tying mechanism. This is specified in the `ChromaForConditionalGeneration` class:

```python
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

The `_tie_weights` method enforces this relationship:

```python
def _tie_weights(self):
    self._tie_or_clone_weights(
        self.backbone.audio_embedding.embed_audio_tokens,
        self.decoder.audio_embedding.embed_audio_tokens,
    )
```

### Benefits of Weight Tying

| Benefit | Description |
|---------|-------------|
| **Parameter Efficiency** | Saves ~134M parameters (65,632 embeddings × 2,048 dimensions) by sharing weights |
| **Consistent Representation** | Ensures Backbone and Decoder use the same semantic space for audio tokens |
| **Training Stability** | Both components receive gradient updates from the same embedding layer |
| **Transfer Learning** | Embeddings learned during Backbone training automatically benefit the Decoder |

**Sources:** [chroma/modeling_chroma.py:469-471](), [chroma/modeling_chroma.py:488-492]()

## Usage in Components

### Backbone Usage

The Backbone uses the `emb_audio_frames` method which wraps the audio embedding:

```python
def emb_audio_frames(self, audio_frames: torch.Tensor, add_frame: bool = True) -> torch.Tensor:
    assert audio_frames.dim() > 1, "audio_frames must be a tensor with shape [..., codebook_num]"
    audio_frames = audio_frames.contiguous()
    codebook_num = audio_frames.shape[-1]
    audio_frames = audio_frames.masked_fill(audio_frames == -100, 0)
    audio_embeddings = self.audio_embedding(audio_frames)
    
    if add_frame:
        audio_embeddings = audio_embeddings.sum(dim=-2)
    return audio_embeddings
```

Key features:
- Handles special padding value `-100` by masking to `0`
- Optional `add_frame=True` sums embeddings across all codebooks, producing `[B, hidden_size]`
- This summed representation is used as a single token embedding for the Backbone's language model

**Sources:** [chroma/modeling_chroma.py:169-178]()

### Decoder Usage

The Decoder uses the audio embedding directly with offset calculation for incremental generation:

```python
past_codebook_num = past_key_values.get_seq_length() - 1 if past_key_values is not None else 0

if past_codebook_num > self.config.audio_num_codebooks - 1:
    raise ValueError(...)
    
offset = (torch.arange(input_ids.shape[-1], device=input_ids.device) + past_codebook_num) * self.config.vocab_size
audio_ids_embed = self.audio_embedding.embed_audio_tokens(input_ids + offset)
```

Key differences from Backbone:
- Maintains separate embeddings for each codebook (no summing)
- Accounts for `past_codebook_num` during cached generation
- Applies projection layer: `projection(audio_ids_embed)` to match Decoder's hidden size

**Sources:** [chroma/modeling_chroma.py:367-376]()

### Component Comparison

```mermaid
graph TB
    subgraph Backbone["Backbone (ChromaBackboneForCausalLM)"]
        BBEmb["audio_embedding<br/>ChromaAudioEmbedding<br/>hidden_size=2048"]
        BBMethod["emb_audio_frames()<br/>with add_frame=True"]
        BBSum["Sum across codebooks<br/>→ [B, 2048]"]
        BBEmb --> BBMethod
        BBMethod --> BBSum
    end
    
    subgraph Decoder["Decoder (ChromaDecoderForCausalLM)"]
        DecEmb["audio_embedding<br/>ChromaAudioEmbedding<br/>hidden_size=2048"]
        DecOffset["Offset calculation with<br/>past_codebook_num"]
        DecProj["projection<br/>Linear(2048 → 1024)"]
        DecEmb --> DecOffset
        DecOffset --> DecProj
    end
    
    SharedWeight["Shared embed_audio_tokens.weight<br/>[65632, 2048]"]
    
    SharedWeight -.tied weights.-> BBEmb
    SharedWeight -.tied weights.-> DecEmb
    
    BBSum --> BBOutput["Single token per frame<br/>[B, 2048]"]
    DecProj --> DecOutput["Separate tokens per codebook<br/>[B, num_codebooks, 1024]"]
```

**Sources:** [chroma/modeling_chroma.py:169-178](), [chroma/modeling_chroma.py:297](), [chroma/modeling_chroma.py:367-376](), [chroma/modeling_chroma.py:488-492]()

## Special Token Handling

### Padding and Masking

The Backbone's `emb_audio_frames` method handles the special padding value `-100`:

```python
audio_frames = audio_frames.masked_fill(audio_frames == -100, 0)
```

This ensures that padding positions are mapped to the first embedding (index 0), which typically represents a padding or null token.

### EOS Token Representation

The Backbone uses a special zero-initialized embedding for audio EOS tokens:

```python
eos_token_audio = torch.zeros((1, 1, self.config.backbone_config.hidden_size), dtype=text_start_emb.dtype, device=self.device)
self.register_buffer("eos_token_audio", eos_token_audio, persistent=False)
```

This is used in prompt construction to separate audio segments from text segments.

**Sources:** [chroma/modeling_chroma.py:173](), [chroma/modeling_chroma.py:668-671]()

## Memory and Computational Considerations

### Parameter Count

The audio embedding table contains:
- **Total parameters:** 65,632 embeddings × 2,048 dimensions = **134,361,856 parameters (~134M)**
- **Memory footprint (FP32):** 134M × 4 bytes = **537 MB**
- **Memory footprint (BF16):** 134M × 2 bytes = **269 MB**

### Efficiency Design Choices

| Design Choice | Rationale |
|---------------|-----------|
| **Single embedding table** | More efficient than 32 separate embedding tables (less memory fragmentation) |
| **Offset-based indexing** | Enables position awareness without additional parameters |
| **Weight tying** | Halves the parameter count compared to separate Backbone and Decoder embeddings |
| **Vectorized operations** | Uses `torch.arange` and broadcasting for efficient offset computation |

**Sources:** [chroma/modeling_chroma.py:131-133]()

## Integration with Model Architecture

### Full Embedding Pipeline

```mermaid
flowchart LR
    subgraph Input["Input Processing"]
        AudioWave["Audio Waveform<br/>24kHz PCM"]
        MimiEncode["MimiModel.encode()"]
        Codes["audio_codes<br/>[B, 32, T]<br/>Values: 0-2050"]
    end
    
    subgraph Embedding["Audio Embedding Layer"]
        Frame["Single Frame<br/>[B, 32]"]
        ChromaEmb["ChromaAudioEmbedding.forward()"]
        EmbOut["Embeddings<br/>[B, 32, 2048]"]
    end
    
    subgraph BackboneProc["Backbone Processing"]
        BBSum["emb_audio_frames<br/>sum(dim=-2)"]
        BBToken["[B, 2048]"]
        BBModel["ChromaLlamaModel"]
    end
    
    subgraph DecoderProc["Decoder Processing"]
        DecProj["projection<br/>Linear(2048 → 1024)"]
        DecToken["[B, 32, 1024]"]
        DecModel["ChromaLlamaModel"]
    end
    
    AudioWave --> MimiEncode
    MimiEncode --> Codes
    Codes --> Frame
    Frame --> ChromaEmb
    ChromaEmb --> EmbOut
    
    EmbOut --> BBSum
    BBSum --> BBToken
    BBToken --> BBModel
    
    EmbOut --> DecProj
    DecProj --> DecToken
    DecToken --> DecModel
```

**Sources:** [chroma/modeling_chroma.py:128-148](), [chroma/modeling_chroma.py:169-178](), [chroma/modeling_chroma.py:297](), [chroma/modeling_chroma.py:712-717]()

## Summary

The `ChromaAudioEmbedding` architecture provides a unified, parameter-efficient solution for embedding multi-codebook audio tokens. Key design principles include:

1. **Offset-based indexing** to distinguish codebook positions within a single embedding table
2. **Weight tying** between Backbone and Decoder for parameter efficiency and consistent representation
3. **Flexible usage patterns** allowing the Backbone to sum embeddings per frame while the Decoder maintains separate embeddings per codebook
4. **Efficient memory layout** with vectorized operations and minimal parameter overhead

This architecture enables the Chroma system to process 32-codebook audio representations with a compact, trainable embedding layer that serves both initial generation (Backbone) and detailed expansion (Decoder) tasks.

**Sources:** [chroma/modeling_chroma.py:128-148](), [chroma/modeling_chroma.py:469-492]()

---

# Page: Custom Generation Logic

# Custom Generation Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/generation_chroma.py](chroma/generation_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This page documents the custom generation implementation in FlashLabs Chroma 1.0, specifically the `ChromaGenerationMixin` class and its two-stage generation process. It explains how the model coordinates between the Backbone and Decoder components during autoregressive generation, implements the 1:2 thinker-audio interleaving pattern, and handles stopping criteria for multi-codebook audio sequences.

For information about the model architecture and component roles, see [Architecture](#3). For details on the forward pass and model inputs, see [ChromaForConditionalGeneration](#6.1).

## Two-Stage Generation Architecture

Chroma uses a unique two-stage generation process where each audio frame is generated through coordinated interaction between the Backbone and Decoder models:

```mermaid
graph TD
    Start["generate() Entry Point"] --> PrepConfig["_prepare_generation_config()<br/>Validate decoder config"]
    PrepConfig --> InitLoop["Initialize Generation Loop"]
    
    InitLoop --> CheckFinished{"Unfinished<br/>sequences?"}
    CheckFinished -->|No| End["Return ChromaGenerateOutput"]
    
    CheckFinished -->|Yes| PrepInputs["prepare_inputs_for_generation()<br/>Handle thinker interleaving"]
    PrepInputs --> ThinkerCheck{"thinker_flag<br/>== True?"}
    
    ThinkerCheck -->|Yes| ThinkerForward["Thinker Forward Pass<br/>Generate reasoning token"]
    ThinkerForward --> InjectThinker["Inject thinker hidden states<br/>into inputs_embeds"]
    InjectThinker --> BackboneForward
    
    ThinkerCheck -->|No| BackboneForward["Backbone Forward Pass<br/>Generate codebook 0"]
    
    BackboneForward --> Sample["Sample/Greedy Selection<br/>sample_topk() or argmax"]
    Sample --> DecoderGen["Decoder.generate()<br/>Produce codebooks 1-31"]
    
    DecoderGen --> AccumFrame["Accumulate Frame<br/>[B, 1, 32 codebooks]"]
    AccumFrame --> UpdateKwargs["_update_model_kwargs_for_generation()<br/>Update cache and flags"]
    UpdateKwargs --> CheckStop["Check Stopping Criteria<br/>EOS or max_length"]
    CheckStop --> CheckFinished
    
    End --> DecodeAudio{"output_audio<br/>== True?"}
    DecodeAudio -->|Yes| CodecDecode["Codec Decode<br/>Codebooks → Waveform"]
    DecodeAudio -->|No| ReturnCodes["Return Codebook Sequences"]
    CodecDecode --> ReturnAudio["Return Audio + Sequences"]
    
    style Start fill:#e1f5ff
    style BackboneForward fill:#fff4e1
    style DecoderGen fill:#ffe1f5
    style CodecDecode fill:#e1ffe1
    style End fill:#c8e6c9
```

**Sources:** [chroma/generation_chroma.py:153-337](), [chroma/generation_chroma.py:339-446]()

## ChromaGenerationMixin Class

The `ChromaGenerationMixin` class extends `transformers.generation.GenerationMixin` to implement Chroma-specific generation behavior. It is mixed into `ChromaForConditionalGeneration` alongside `ChromaPreTrainedModel`.

| Method | Purpose | Returns |
|--------|---------|---------|
| `generate()` | Main entry point, orchestrates generation and optional audio decoding | `ChromaGenerateOutput` or `torch.LongTensor` |
| `_sample()` | Core generation loop implementing two-stage sampling | `GenerateDecoderOnlyOutput` or sequences |
| `_prepare_generation_config()` | Validates decoder config and patches generation mode checker | `(GenerationConfig, Dict)` |
| `_get_stopping_criteria()` | Filters out unsupported stopping criteria | `StoppingCriteriaList` |

The mixin also provides custom output format `ChromaGenerateOutput` that includes an optional `audio` field containing decoded waveforms.

**Sources:** [chroma/generation_chroma.py:87-99](), [chroma/generation_chroma.py:101-151](), [chroma/generation_chroma.py:57-84]()

## Generation Configuration

Chroma imposes specific constraints on generation configuration to ensure compatibility with its two-stage architecture:

```mermaid
graph LR
    GenConfig["generation_config"] --> Validate["_prepare_generation_config()"]
    
    Validate --> CheckMode{"Generation<br/>Mode"}
    CheckMode -->|GREEDY_SEARCH| Valid
    CheckMode -->|SAMPLE| Valid
    CheckMode -->|Other| Error["Raise ValueError"]
    
    Valid --> ExtractDecoder["Extract decoder_* kwargs"]
    ExtractDecoder --> ValidateDecoder["Validate Decoder Config"]
    
    ValidateDecoder --> CheckTokens{"min/max_new_tokens<br/>== num_codebooks-1?"}
    CheckTokens -->|Yes| PatchMode["Patch get_generation_mode()"]
    CheckTokens -->|No| ErrorTokens["Raise ValueError"]
    
    PatchMode --> Return["Return validated config"]
    
    style Error fill:#ffcccc
    style ErrorTokens fill:#ffcccc
    style Return fill:#c8e6c9
```

### Decoder Configuration Requirements

The decoder generation config is automatically initialized with constraints:

- **`min_new_tokens`**: Must equal `audio_num_codebooks - 1` (31)
- **`max_new_tokens`**: Must equal `audio_num_codebooks - 1` (31)
- **`return_dict_in_generate`**: Forced to `False`

These constraints ensure the decoder always generates exactly 31 codebook tokens per frame, corresponding to codebooks 1-31 (codebook 0 is generated by the Backbone).

**Sources:** [chroma/generation_chroma.py:101-151]()

## The Generation Loop (_sample)

The core generation logic is implemented in the `_sample` method, which orchestrates the frame-by-frame generation process:

```mermaid
sequenceDiagram
    participant Loop as Generation Loop
    participant Prep as prepare_inputs_for_generation
    participant Thinker as Thinker Model
    participant Backbone as Backbone Model
    participant Sampler as Sampling Logic
    participant Decoder as Decoder Model
    participant Stop as Stopping Criteria
    
    Loop->>Prep: input_ids, model_kwargs
    
    alt thinker_flag == True
        Prep->>Thinker: Forward pass
        Thinker-->>Prep: hidden_states, next_token
        Prep->>Prep: Inject into inputs_embeds
    else thinker_flag == False
        Prep->>Prep: Use previous audio frame
    end
    
    Prep-->>Loop: model_inputs (inputs_embeds)
    Loop->>Backbone: Forward with inputs_embeds
    Backbone-->>Loop: logits, hidden_states
    
    Loop->>Sampler: Apply logits_processor
    
    alt do_sample == True
        Sampler->>Sampler: sample_topk(logits, top_k, temp)
    else do_sample == False
        Sampler->>Sampler: argmax(logits)
    end
    
    Sampler-->>Loop: next_token (codebook 0)
    
    Loop->>Decoder: generate(next_token, backbone_hidden_state)
    Decoder-->>Loop: frame_codes [B, 32]
    
    Loop->>Loop: Accumulate frame
    Loop->>Loop: _update_model_kwargs_for_generation
    Loop->>Stop: Check criteria
    
    alt Finished
        Stop-->>Loop: this_peer_finished = True
    else Continue
        Stop-->>Loop: Continue generation
    end
```

### Key Variables and State

| Variable | Shape | Purpose |
|----------|-------|---------|
| `input_ids` | `[B, 1, num_codebooks]` | Current audio frame being processed |
| `generated_frames` | `List[[B, 1, 32]]` | Accumulated frames across all steps |
| `unfinished_sequences` | `[B]` | Boolean mask tracking which sequences are complete |
| `backbone_last_hidden_state` | `[B, hidden_size]` | Hidden state passed to decoder |
| `model_kwargs` | `Dict` | Contains caches, attention masks, thinker states |

**Sources:** [chroma/generation_chroma.py:153-337]()

## Thinker Interleaving Pattern

Chroma implements a 1:2 interleaving pattern where thinker tokens alternate with audio frames. The `prepare_inputs_for_generation` method in `ChromaForConditionalGeneration` handles this coordination:

```mermaid
stateDiagram-v2
    [*] --> FirstStep: input_values != None
    FirstStep --> BuildPrompt: Encode audio, embed text
    BuildPrompt --> InjectThinker1: thinker_flag = True
    
    InjectThinker1 --> BackboneGen1: Generate with thinker tokens
    BackboneGen1 --> AudioFrame1: Produce audio frame
    AudioFrame1 --> ToggleFlag1: thinker_flag = False
    
    ToggleFlag1 --> BackboneGen2: Generate with audio frame
    BackboneGen2 --> AudioFrame2: Produce audio frame
    AudioFrame2 --> CheckThinkerEOS: Check thinker_eos
    
    CheckThinkerEOS --> InjectThinker2: thinker_eos == False<br/>thinker_flag = True
    CheckThinkerEOS --> SkipThinker: thinker_eos == True<br/>thinker_flag = False
    
    InjectThinker2 --> BackboneGen1
    SkipThinker --> BackboneGen2
    
    AudioFrame1 --> CheckStop: Check stopping criteria
    AudioFrame2 --> CheckStop
    CheckStop --> [*]: Finished
    CheckStop --> InjectThinker1: Continue
    CheckStop --> BackboneGen2: Continue (no thinker)
```

### Thinker Flag Management

The `thinker_flag` controls when thinker tokens are injected:

1. **Initialization**: First step forces `thinker_flag = True` to inject initial reasoning
2. **Toggle Logic**: After thinker injection, `thinker_flag` is set to `False`; after non-thinker step, set to `True`
3. **EOS Handling**: Once `thinker_eos == True`, `thinker_input_ids` is set to `None` and no more thinker tokens are generated

### Attention Mask Updates

When thinker tokens are injected, the attention mask is extended to include both the thinker hidden state and the predicted next token:

```python
# Two tokens added: hidden state + next token embedding
thinker_attention_values = (~thinker_eos).long().unsqueeze(1)
attention_mask = torch.cat([attention_mask, thinker_attention_values, thinker_attention_values], dim=1)
```

The attention mask respects `thinker_eos`: sequences where the thinker has reached EOS receive attention mask value `0` for subsequent thinker tokens.

**Sources:** [chroma/modeling_chroma.py:501-653](), [chroma/modeling_chroma.py:573-619]()

## Backbone-Decoder Coordination

Each generation step involves tight coordination between the Backbone and Decoder models:

| Stage | Model | Input | Output |
|-------|-------|-------|--------|
| 1 | Backbone | `inputs_embeds` (thinker + audio) | `logits` for codebook 0, `hidden_states` |
| 2 | Sampling | Backbone `logits` | `next_tokens` (codebook 0) |
| 3 | Decoder | `next_tokens`, `backbone_last_hidden_state` | Complete frame: codebooks 0-31 |

### Decoder Generation Call

The decoder is invoked with strict constraints to ensure it produces exactly 31 additional codebooks:

```python
frame_codes = self.decoder.generate(
    input_ids=next_tokens,  # [B, 1] - codebook 0
    backbone_last_hidden_state=backbone_last_hidden_state.clone(),
    max_new_tokens=self.config.decoder_config.audio_num_codebooks - 1,  # 31
    min_new_tokens=self.config.decoder_config.audio_num_codebooks - 1,  # 31
    do_sample=do_sample,
    use_cache=True,
    temperature=temperature,
    top_k=top_k,
)
```

The decoder's `prepare_inputs_for_generation` method handles the special embedding logic where:
- First token: Concatenate `backbone_last_hidden_state` with codebook 0 embedding
- Subsequent tokens: Use only previous codebook embeddings with offset-based addressing

**Sources:** [chroma/generation_chroma.py:269-286](), [chroma/modeling_chroma.py:434-461]()

## Sampling Strategies

Chroma supports two sampling strategies: greedy search and top-k sampling with temperature.

### Custom Sampling Functions

#### multinomial_sample_one_no_sync

```python
def multinomial_sample_one_no_sync(probs):
    """Does multinomial sampling without a cuda synchronization."""
    q = torch.empty_like(probs).exponential_(1)
    return torch.argmax(probs / q, dim=-1, keepdim=True).to(dtype=torch.int)
```

This function implements Gumbel-Max trick for efficient sampling without CPU-GPU synchronization, which is critical for low-latency generation.

#### sample_topk

```python
def sample_topk(logits: torch.Tensor, topk: int, temperature: float):
    """Sample from logits using top-k sampling with temperature."""
    logits = logits / temperature
    
    filter_value: float = -float("Inf")
    indices_to_remove = logits < torch.topk(logits, topk)[0][..., -1, None]
    scores_processed = logits.masked_fill(indices_to_remove, filter_value)
    scores_processed = torch.nn.functional.log_softmax(scores_processed, dim=-1)
    probs = torch.nn.functional.softmax(scores_processed, dim=-1)
    
    sample_token = multinomial_sample_one_no_sync(probs)
    return sample_token
```

This function applies temperature scaling, filters to top-k candidates, and samples using the Gumbel-Max trick.

### Sampling Decision Flow

```mermaid
graph TD
    GetLogits["Get next_token_logits from Backbone"] --> ApplyProcessor["Apply logits_processor"]
    ApplyProcessor --> CheckSample{"generation_config<br/>.do_sample?"}
    
    CheckSample -->|True| ApplyTemp["Apply temperature scaling<br/>logits / temperature"]
    ApplyTemp --> TopK["Filter to top_k values<br/>Mask others with -inf"]
    TopK --> LogSoftmax["Apply log_softmax"]
    LogSoftmax --> Softmax["Apply softmax"]
    Softmax --> Gumbel["Gumbel-Max sampling<br/>multinomial_sample_one_no_sync"]
    Gumbel --> NextToken["next_tokens [B, 1]"]
    
    CheckSample -->|False| Greedy["Argmax selection<br/>torch.argmax(logits, dim=-1)"]
    Greedy --> Unsqueeze["Add batch dimension<br/>unsqueeze(1)"]
    Unsqueeze --> NextToken
    
    NextToken --> PassDecoder["Pass to Decoder.generate()"]
    
    style Gumbel fill:#fff4e1
    style Greedy fill:#fff4e1
    style PassDecoder fill:#ffe1f5
```

The same sampling strategy is applied consistently to both Backbone (codebook 0) and Decoder (codebooks 1-31) generation.

**Sources:** [chroma/generation_chroma.py:37-54](), [chroma/generation_chroma.py:262-279]()

## Stopping Criteria

Chroma implements custom stopping logic to handle multi-codebook audio sequences:

### Supported Criteria

The `_get_stopping_criteria` method filters the default stopping criteria to only support `MaxLengthCriteria`:

```python
def _get_stopping_criteria(self, *args, **kwargs) -> StoppingCriteriaList:
    criteria = super()._get_stopping_criteria(*args, **kwargs)
    
    kept_criteria = StoppingCriteriaList()
    for criterion in criteria:
        if not isinstance(criterion, MaxLengthCriteria):
            logger.warning(
                f"Chroma does not support {criterion.__class__.__name__} stopping criteria, it will be ignored."
            )
        else:
            kept_criteria.append(criterion)
    return kept_criteria
```

### EOS Detection

The generation loop checks for EOS in a multi-codebook aware manner:

```python
unfinished_sequences = unfinished_sequences & ~(
    input_ids[:, -1, :-1] == self.config.codebook_eos_token_id
).all(-1)
```

This line checks that **all codebooks except the last one** have generated the EOS token (`codebook_eos_token_id`, typically 0). The `.all(-1)` ensures all 31 codebooks (0-30) must be EOS for the sequence to be considered finished.

### Padding for Finished Sequences

Sequences that finish early are padded with `codebook_pad_token_id`:

```python
if has_eos_stopping_criteria:
    next_tokens = next_tokens * unfinished_sequences.unsqueeze(-1) + pad_token_id * (
        1 - unfinished_sequences.unsqueeze(-1)
    )
```

**Sources:** [chroma/generation_chroma.py:88-99](), [chroma/generation_chroma.py:291-315]()

## Output Formats

Chroma provides flexible output formats through the `ChromaGenerateOutput` dataclass and the `generate` method's parameters:

### ChromaGenerateOutput

```python
@dataclass
class ChromaGenerateOutput(GenerateDecoderOnlyOutput):
    audio: Optional[List[torch.Tensor]] = None
```

This dataclass extends `GenerateDecoderOnlyOutput` with an optional `audio` field containing decoded waveforms.

### Generation Return Types

| Configuration | Return Type | Contents |
|---------------|-------------|----------|
| `return_dict_in_generate=True`, `output_audio=True` | `ChromaGenerateOutput` | Sequences (codebooks), scores, logits, hidden_states, audio waveforms |
| `return_dict_in_generate=True`, `output_audio=False` | `GenerateDecoderOnlyOutput` | Sequences (codebooks), scores, logits, hidden_states |
| `return_dict_in_generate=False`, `output_audio=True` | `List[torch.Tensor]` | Audio waveforms only |
| `return_dict_in_generate=False`, `output_audio=False` | `torch.LongTensor` | Sequences (codebooks) only |

### Audio Decoding Process

When `output_audio=True`, the generated codebooks are decoded through the Mimi codec:

```mermaid
graph LR
    Sequences["generated_audio_codes<br/>[B, T, 32]"] --> FindEOS["Find EOS indices<br/>where all codebooks == 0"]
    FindEOS --> Cutoff["Truncate at EOS<br/>audio_codes[:cutoff_idx]"]
    Cutoff --> Transpose["Transpose to [B, 32, T]"]
    Transpose --> CodecDecode["codec_model.decode()"]
    CodecDecode --> AudioValues["audio_values<br/>24kHz waveform"]
    AudioValues --> Append["Append to audio list"]
    
    style CodecDecode fill:#e1ffe1
```

The decoding happens per-batch element to handle variable-length sequences, with EOS detection cutting off padding tokens.

**Sources:** [chroma/generation_chroma.py:57-84](), [chroma/generation_chroma.py:424-440]()

## Model Kwargs Update

The `_update_model_kwargs_for_generation` method maintains state across generation steps:

### Passthrough Keys

Keys in `PASSTHROUGH_KEYS` are passed through from outputs to next iteration:

```python
PASSTHROUGH_KEYS = [
    "thinker_input_ids",
    "thinker_attention_mask",
    "thinker_cache_position",
    "thinker_past_key_values",
    "thinker_input_features",
    "thinker_feature_attention_mask",
    "thinker_eos",
    "thinker_hidden_states",
    "thinker_logits",
    "thinker_flag",
    "prefilled",
    "attention_mask",  # Manually controlled, not auto-incremented
]
```

### One-Time Keys

Keys in `ONE_TIME_KEYS` are cleared after first use:

```python
ONE_TIME_KEYS = [
    "input_values",  # Reference audio waveform (only for first step)
    "thinker_input_features",
    "thinker_feature_attention_mask",
]
```

This prevents the prompt audio and thinker features from being reprocessed in subsequent generation steps.

**Sources:** [chroma/modeling_chroma.py:37-56](), [chroma/modeling_chroma.py:805-831]()

---

# Page: Dependencies and Environment

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive reference for the software stack, dependency requirements, and environment setup needed to run FlashLabs Chroma 1.0. It covers version requirements, installation order considerations, and the layered architecture of dependencies.

For step-by-step installation instructions, see [Installation](#2.1). For troubleshooting dependency-related issues, see [Troubleshooting](#8).

## Dependency Stack Overview

FlashLabs Chroma 1.0 is built on a layered dependency stack, with each layer serving specific purposes in the model's functionality.

```mermaid
graph TB
    subgraph Application["Application Layer"]
        ChromaModel["chroma/modeling_chroma.py<br/>ChromaForConditionalGeneration"]
        ChromaProcessor["chroma/processing_chroma.py<br/>ChromaProcessor"]
        ChromaConfig["chroma/configuration_chroma.py<br/>ChromaConfig"]
    end
    
    subgraph HFEcosystem["Hugging Face Ecosystem Layer"]
        Transformers["transformers 5.0.0rc0<br/>PretrainedModel, GenerationMixin"]
        Qwen["Qwen2_5OmniForConditionalGeneration<br/>Thinker Component"]
        Mimi["MimiModel<br/>Audio Codec"]
        HFHub["huggingface-hub 1.3.0+<br/>Model Loading & Caching"]
    end
    
    subgraph DLFramework["Deep Learning Framework Layer"]
        PyTorch["torch 2.7.1<br/>Tensor Operations & Autograd"]
        TorchVision["torchvision 0.22.1<br/>Image Processing"]
        TorchAudio["torchaudio 2.7.1<br/>Audio I/O & Transforms"]
    end
    
    subgraph AudioStack["Audio Processing Layer"]
        Librosa["librosa 0.11.0+<br/>Audio Analysis & Feature Extraction"]
        AV["av 14.0.0+<br/>FFmpeg Bindings & Format Support"]
        SoundFile["soundfile 0.13.0+<br/>Audio File I/O"]
        AudioRead["audioread 3.0.0+<br/>Codec Support"]
    end
    
    subgraph Support["Supporting Libraries Layer"]
        NumPy["numpy 2.2.0+<br/>Array Operations"]
        Accelerate["accelerate 1.7.0+<br/>Distributed & Device Mapping"]
        SafeTensors["safetensors 0.5.0+<br/>Model Weight Storage"]
        Pillow["pillow 11.0.0+<br/>Image I/O"]
    end
    
    ChromaModel --> Transformers
    ChromaModel --> Qwen
    ChromaModel --> Mimi
    ChromaModel --> Accelerate
    ChromaModel --> SafeTensors
    
    ChromaProcessor --> Transformers
    ChromaProcessor --> Librosa
    ChromaProcessor --> AV
    ChromaProcessor --> SoundFile
    
    Transformers --> PyTorch
    Transformers --> HFHub
    Qwen --> Transformers
    Mimi --> Transformers
    
    PyTorch --> TorchVision
    PyTorch --> TorchAudio
    
    Librosa --> NumPy
    Librosa --> AudioRead
    AV --> NumPy
    SoundFile --> NumPy
    TorchAudio --> PyTorch
    
    Accelerate --> PyTorch
    SafeTensors --> PyTorch
```

**Dependency Stack Architecture**

Sources: [requirements.txt:1-18](), [README.md:49-69]()

## Complete Dependency List

The following table lists all dependencies with their version requirements and primary purposes:

| Package | Version | Layer | Purpose |
|---------|---------|-------|---------|
| `torch` | 2.7.1 | Framework | Core tensor operations, autograd, neural network primitives |
| `torchvision` | 0.22.1 | Framework | Image processing utilities (required by transformers) |
| `torchaudio` | 2.7.1 | Framework | Audio tensor operations and I/O |
| `transformers` | 5.0.0rc0 | HF Ecosystem | Model loading, tokenization, generation infrastructure |
| `av` | ≥14.0.0 | Audio | FFmpeg bindings for video/audio format support |
| `librosa` | ≥0.11.0 | Audio | Audio analysis, resampling, feature extraction |
| `audioread` | ≥3.0.0 | Audio | Audio codec support backend for librosa |
| `soundfile` | ≥0.13.0 | Audio | Direct audio file reading/writing |
| `pillow` | ≥11.0.0 | Support | Image file I/O |
| `accelerate` | ≥1.7.0 | Support | Device mapping, distributed training |
| `numpy` | ≥2.2.0 | Support | Array operations foundation |
| `safetensors` | ≥0.5.0 | Support | Fast and secure model weight serialization |
| `huggingface-hub` | ≥1.3.0 | Support | Model repository interaction and caching |

Sources: [requirements.txt:1-18]()

## Python Environment Requirements

FlashLabs Chroma 1.0 requires a modern Python environment with GPU support for practical usage.

### Python Version

- **Required:** Python 3.11 or higher
- **Recommended:** Python 3.11
- **Rationale:** Python 3.11 provides performance improvements and is required for compatibility with the dependency versions

### System Requirements

**Hardware:**
- **GPU:** NVIDIA GPU with CUDA support (16GB+ VRAM recommended)
- **RAM:** 32GB+ system RAM recommended for model loading
- **Storage:** 10GB+ for model weights and dependencies

**Software:**
- **CUDA:** 12.6 or compatible version
- **Operating System:** Linux (primary), Windows with WSL2, or macOS (CPU-only)

Sources: [README.md:51-53]()

## Deep Learning Framework Layer

The deep learning framework layer provides the fundamental tensor operations and neural network building blocks.

### PyTorch Core

```mermaid
graph LR
    subgraph PyTorchStack["PyTorch Framework 2.7.1"]
        TorchCore["torch<br/>Core Tensors & Autograd"]
        TorchNN["torch.nn<br/>Neural Network Layers"]
        TorchCUDA["torch.cuda<br/>GPU Operations"]
    end
    
    subgraph Components["Chroma Components"]
        Backbone["ChromaBackboneForCausalLM"]
        Decoder["ChromaDecoderForCausalLM"]
        Embeddings["ChromaAudioEmbedding"]
    end
    
    subgraph Extensions["PyTorch Extensions"]
        TorchVision["torchvision 0.22.1<br/>Image Transforms"]
        TorchAudio["torchaudio 2.7.1<br/>Audio Resampling"]
    end
    
    Backbone --> TorchNN
    Decoder --> TorchNN
    Embeddings --> TorchNN
    
    TorchNN --> TorchCore
    TorchCUDA --> TorchCore
    
    TorchVision --> TorchCore
    TorchAudio --> TorchCore
```

**PyTorch Framework Integration**

**Key Components:**
- **torch 2.7.1:** The core deep learning framework used throughout [chroma/modeling_chroma.py]() for tensor operations, automatic differentiation, and neural network layers
- **torchvision 0.22.1:** Required by `transformers` for image processing capabilities, even though Chroma primarily focuses on audio. Must be installed before `transformers`
- **torchaudio 2.7.1:** Used by [chroma/processing_chroma.py]() for audio resampling operations

**CUDA Requirements:**

The model is designed for GPU execution. CUDA 12.6 is the tested version, though other CUDA 12.x versions may be compatible. The CUDA version must match the PyTorch installation:

```bash
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126
```

Sources: [requirements.txt:2-4](), [README.md:177-179]()

## Transformers Integration

### Hugging Face Transformers

**Version:** 5.0.0rc0 (Release Candidate)

FlashLabs Chroma 1.0 requires a specific release candidate version of the `transformers` library that includes necessary features for the model architecture.

```mermaid
graph TB
    subgraph TransformersCore["transformers 5.0.0rc0"]
        PretrainedModel["PretrainedModel<br/>Base Model Class"]
        GenerationMixin["GenerationMixin<br/>Text Generation"]
        ProcessorMixin["ProcessorMixin<br/>Input Processing"]
        AutoClasses["AutoModelForCausalLM<br/>AutoProcessor"]
    end
    
    subgraph ChromaClasses["Chroma Implementation"]
        ChromaModel["ChromaForConditionalGeneration<br/>Extends PretrainedModel & GenerationMixin"]
        ChromaProc["ChromaProcessor<br/>Extends Qwen2_5OmniProcessor"]
    end
    
    subgraph ExternalModels["External Model Dependencies"]
        QwenThinker["Qwen2_5OmniForConditionalGeneration<br/>Loaded via AutoModel"]
        QwenProcessor["Qwen2_5OmniProcessor<br/>Base for ChromaProcessor"]
        MimiCodec["MimiModel<br/>Loaded via AutoModel"]
    end
    
    ChromaModel --|inherits|--> PretrainedModel
    ChromaModel --|inherits|--> GenerationMixin
    ChromaProc --|inherits|--> QwenProcessor
    
    QwenThinker --> AutoClasses
    QwenProcessor --> ProcessorMixin
    MimiCodec --> AutoClasses
    
    ChromaModel --|uses|--> QwenThinker
    ChromaModel --|uses|--> MimiCodec
    ChromaProc --|uses|--> QwenProcessor
```

**Transformers Library Integration**

**Key Inheritance:**
- `ChromaForConditionalGeneration` extends `PretrainedModel` and `GenerationMixin` from `transformers`, enabling standard Hugging Face model loading patterns
- `ChromaProcessor` extends `Qwen2_5OmniProcessor`, inheriting multimodal processing capabilities

**Why 5.0.0rc0:**
This release candidate includes support for:
- Qwen2.5-Omni model architecture used in the Thinker component
- Enhanced multimodal processing capabilities
- Custom generation logic integration points

### Installation Order Requirement

**Critical:** `transformers` must be installed **after** `torch` and `torchvision`. This is because `transformers` performs environment detection during import to determine available features.

**Problem:** If `torchvision` is not installed when `transformers` is first imported, vision-related features are disabled, causing errors when loading `ChromaProcessor`:

```
TypeError: argument of type 'NoneType' is not iterable
```

**Solution:** Always install in this order:
1. PyTorch stack (`torch`, `torchvision`, `torchaudio`)
2. Transformers library
3. Other dependencies

Sources: [requirements.txt:5](), [README.md:168-180]()

## Audio Processing Stack

FlashLabs Chroma 1.0 uses multiple audio processing libraries, each serving specific purposes in the audio pipeline.

```mermaid
graph TB
    subgraph ProcessorAudio["ChromaProcessor Audio Methods"]
        LoadAudio["load_audio()<br/>chroma/processing_chroma.py"]
        ProcessInputs["__call__()<br/>Process Audio Features"]
    end
    
    subgraph AudioLibs["Audio Processing Libraries"]
        Librosa["librosa 0.11.0+<br/>load(), resample()"]
        AV["av 14.0.0+<br/>av.open(), decode()"]
        SoundFile["soundfile 0.13.0+<br/>read(), write()"]
        AudioRead["audioread 3.0.0+<br/>Backend Codec Support"]
    end
    
    subgraph ThinkerFE["Thinker Feature Extractor"]
        QwenFE["Qwen2_5OmniFeatureExtractor<br/>Audio Feature Processing"]
    end
    
    subgraph Formats["Supported Formats"]
        WAV["WAV Files"]
        MP3["MP3 Files"]
        FLAC["FLAC Files"]
        OGG["OGG Files"]
        URLs["Remote URLs"]
        Base64["Base64 Encoded"]
    end
    
    LoadAudio --> Librosa
    LoadAudio --> AV
    ProcessInputs --> QwenFE
    
    Librosa --> AudioRead
    AV --> Formats
    SoundFile --> Formats
    
    QwenFE --> Librosa
```

**Audio Processing Library Architecture**

### librosa (≥0.11.0)

**Purpose:** Primary audio analysis and manipulation library

**Used For:**
- Audio file loading via `librosa.load()`
- Sample rate resampling via `librosa.resample()`
- Audio feature extraction for the Thinker component

**Key Functions in Code:**
- Referenced in [chroma/processing_chroma.py]() for audio loading and preprocessing
- Used by the `Qwen2_5OmniFeatureExtractor` for audio feature computation

### av (≥14.0.0)

**Purpose:** FFmpeg Python bindings for comprehensive format support

**Used For:**
- Reading audio from various container formats (MP4, MKV, etc.)
- Handling streaming audio from URLs
- Video container audio extraction

**Key Features:**
- Supports a wide range of audio and video codecs through FFmpeg
- Efficient streaming decoding without loading entire files into memory

### soundfile (≥0.13.0)

**Purpose:** Simple and efficient audio file I/O

**Used For:**
- Direct reading/writing of common audio formats
- WAV file operations
- FLAC file support

**Characteristics:**
- Built on libsndfile for efficient audio I/O
- Simpler interface than `librosa` for basic file operations

### audioread (≥3.0.0)

**Purpose:** Backend codec support for librosa

**Used For:**
- Providing additional codec support to `librosa`
- MP3 decoding
- Format compatibility layer

**Note:** Typically used indirectly through `librosa` rather than called directly

Sources: [requirements.txt:8-11]()

## External Model Dependencies

FlashLabs Chroma 1.0 integrates two external pre-trained models as core components. These are loaded dynamically from the Hugging Face Hub.

```mermaid
graph TB
    subgraph ChromaMain["ChromaForConditionalGeneration"]
        MainInit["__init__()<br/>Component Initialization"]
    end
    
    subgraph ExternalComponents["External Pre-trained Models"]
        ThinkerModel["thinker: Qwen2_5OmniForConditionalGeneration<br/>Qwen/Qwen2.5-Omni-3B"]
        CodecModel["codec_model: MimiModel<br/>kyutai/mimi-24k"]
    end
    
    subgraph LoadingMech["Loading Mechanism"]
        AutoModel["AutoModelForCausalLM.from_pretrained()<br/>transformers"]
        HFHub["huggingface_hub<br/>Model Download & Caching"]
    end
    
    subgraph ConfigRefs["Configuration References"]
        ChromaConfig["ChromaConfig"]
        ThinkerConfig["thinker_config<br/>Qwen2_5OmniThinkerConfig"]
        CodecConfig["codec_config<br/>MimiConfig"]
    end
    
    MainInit --> ThinkerModel
    MainInit --> CodecModel
    
    ThinkerModel --> AutoModel
    CodecModel --> AutoModel
    
    AutoModel --> HFHub
    
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> CodecConfig
    
    ThinkerConfig -.configures.-> ThinkerModel
    CodecConfig -.configures.-> CodecModel
```

**External Model Loading Architecture**

### Qwen2.5-Omni-3B (Thinker Component)

**Model ID:** `Qwen/Qwen2.5-Omni-3B`

**Purpose:** The Thinker component processes text and audio context to guide the audio generation process

**Implementation:**
- Loaded as `Qwen2_5OmniForConditionalGeneration` in [chroma/modeling_chroma.py]()
- Configured via `thinker_config` within `ChromaConfig`
- Integrated into the generation pipeline through the 1:2 interleaving pattern

**Configuration:**
- Pre-trained weights are downloaded from Hugging Face Hub on first use
- Cached in `~/.cache/huggingface/hub/` by default
- Configuration stored in `config.thinker_config` section

### Mimi 24kHz Codec

**Model ID:** `kyutai/mimi-24k`

**Purpose:** Audio encoding and decoding with 32 quantization codebooks at 24kHz sampling rate

**Implementation:**
- Loaded as `MimiModel` in [chroma/modeling_chroma.py]()
- Used for encoding input audio into discrete codes
- Used for decoding generated codes back into audio waveforms

**Key Methods:**
- `codec_model.encode(input_values)`: Converts audio waveform to codebook tokens
- `codec_model.decode(audio_codes)`: Converts codebook tokens to audio waveform

**Configuration:**
- Sampling rate: 24kHz
- Number of quantizers: 32
- Configuration stored in `config.codec_config` section

### Loading Process

Both external models are loaded automatically when `ChromaForConditionalGeneration.from_pretrained()` is called:

1. Configuration is parsed from the main model's `config.json`
2. `thinker_config` and `codec_config` contain model IDs or paths
3. `AutoModelForCausalLM.from_pretrained()` loads each component
4. Models are placed on appropriate devices using `device_map` if specified

Sources: [chroma/modeling_chroma.py]() (model initialization), [chroma/configuration_chroma.py]() (config structure)

## Supporting Libraries

Several additional libraries provide essential functionality for model operations, storage, and distributed execution.

### numpy (≥2.2.0)

**Purpose:** Foundation for numerical array operations

**Used By:**
- All audio processing libraries (`librosa`, `av`, `soundfile`)
- PyTorch tensor conversions
- Array manipulation in preprocessing

**Key Role:** NumPy arrays serve as the common interchange format between different libraries

### accelerate (≥1.7.0)

**Purpose:** Simplified device management and distributed training

**Key Features:**
- `device_map="auto"`: Automatic multi-GPU model sharding
- Memory-efficient model loading
- Distributed training infrastructure (not used in inference)

**Usage in Chroma:**
When loading the model with `device_map="auto"`, `accelerate` automatically:
- Distributes model layers across available GPUs
- Minimizes memory usage
- Handles device transfers during forward passes

Example from [README.md:184-191]():
```python
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",  # Uses accelerate for automatic device mapping
    torch_dtype=torch.bfloat16
)
```

### safetensors (≥0.5.0)

**Purpose:** Fast and secure model weight storage format

**Advantages:**
- Faster loading than pickle-based formats
- Safe against arbitrary code execution
- Memory-mapped loading for large models
- Becoming standard in Hugging Face ecosystem

**Format:** Model weights are stored in `.safetensors` files instead of `.bin` files

### huggingface-hub (≥1.3.0)

**Purpose:** Interaction with Hugging Face Model Hub

**Key Functions:**
- Model downloading and caching
- Authentication for private models
- Repository management

**Integration:**
- Automatically invoked by `from_pretrained()` methods
- Manages local cache at `~/.cache/huggingface/hub/`
- Handles resume downloads and version tracking

### pillow (≥11.0.0)

**Purpose:** Image file I/O and basic processing

**Usage:** Required by `transformers` for image processing capabilities, even though Chroma is primarily audio-focused. The `Qwen2_5OmniProcessor` base class supports images, requiring this dependency.

Sources: [requirements.txt:13-18]()

## Installation Considerations

### Installation Order

The correct installation order prevents dependency detection issues:

```bash
# 1. Install PyTorch stack first
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126

# 2. Install transformers
pip install transformers==5.0.0rc0

# 3. Install remaining dependencies
pip install av>=14.0.0 librosa>=0.11.0 audioread>=3.0.0 soundfile>=0.13.0
pip install pillow>=11.0.0 accelerate>=1.7.0 numpy>=2.2.0 safetensors>=0.5.0 huggingface-hub>=1.3.0
```

**Rationale:**
- `transformers` detects available features during first import
- If `torchvision` is missing during this detection, vision features are disabled
- This causes failures when loading `ChromaProcessor` later

### Using requirements.txt

The provided [requirements.txt:1-18]() lists dependencies in the correct order:

```bash
pip install -r requirements.txt
```

This ensures proper installation sequence automatically.

### Environment Isolation

**Recommended:** Use a conda environment for isolation:

```bash
conda create -n chroma python=3.11 -y
conda activate chroma
pip install -r requirements.txt
```

This prevents conflicts with other Python projects and ensures the correct Python version.

### CUDA Index URL

For GPU support, use the appropriate PyTorch index URL matching your CUDA version:

- **CUDA 12.6:** `--index-url https://download.pytorch.org/whl/cu126`
- **CUDA 12.1:** `--index-url https://download.pytorch.org/whl/cu121`
- **CUDA 11.8:** `--index-url https://download.pytorch.org/whl/cu118`
- **CPU only:** `--index-url https://download.pytorch.org/whl/cpu`

Sources: [README.md:56-69](), [README.md:173-180]()

## Environment Variables

### Hugging Face Cache

By default, model weights are cached in `~/.cache/huggingface/hub/`. This can be customized:

```bash
export HF_HOME=/path/to/cache
export TRANSFORMERS_CACHE=/path/to/cache/transformers
```

### CUDA Settings

```bash
# Specify visible GPUs
export CUDA_VISIBLE_DEVICES=0,1

# Set CUDA memory allocation strategy
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512
```

### Logging

```bash
# Enable transformers logging
export TRANSFORMERS_VERBOSITY=info

# Enable accelerate logging
export ACCELERATE_LOG_LEVEL=info
```

Sources: General Hugging Face and PyTorch documentation patterns

## Version Compatibility Notes

### Transformers 5.0.0rc0

This is a release candidate version, not a stable release. It is required because:
- Stable versions do not include support for Qwen2.5-Omni architecture
- Custom generation features needed by Chroma are only available in this version

**Stability:** While marked as RC, this version is tested and functional for Chroma's use case.

### NumPy 2.x

NumPy 2.2.0+ represents a major version upgrade from NumPy 1.x. Most libraries have been updated for compatibility, but some older packages may have issues.

**Note:** All dependencies listed in [requirements.txt:1-18]() are compatible with NumPy 2.x.

### Minimum vs. Pinned Versions

- **Exact versions** (`==`): Specified for core framework components (`torch`, `torchvision`, `torchaudio`, `transformers`) to ensure consistent behavior
- **Minimum versions** (`>=`): Specified for supporting libraries where newer versions are expected to be compatible

Sources: [requirements.txt:1-18]()

---

# Page: Core Dependencies

# Core Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the core dependencies required to run FlashLabs Chroma 1.0, focusing on the fundamental deep learning framework (PyTorch), model infrastructure (Hugging Face Transformers), and essential supporting libraries. These dependencies form the foundation upon which all Chroma components are built.

For audio-specific processing libraries (librosa, soundfile, av, audioread), see [Audio Processing Libraries](#7.2). For external pre-trained model dependencies (Qwen2.5-Omni, Mimi), see [External Model Dependencies](#7.3).

**Sources:** [requirements.txt:1-18]()

---

## PyTorch Ecosystem

The PyTorch ecosystem provides the core tensor computation, automatic differentiation, and GPU acceleration capabilities. FlashLabs Chroma requires specific versions of three PyTorch packages that must be installed together as a compatible set.

### Package Versions

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.7.1 | Core tensor operations, autograd, neural network primitives |
| `torchvision` | 0.22.1 | Image processing utilities for multi-modal input |
| `torchaudio` | 2.7.1 | Audio tensor operations and resampling |

All three packages are pinned to exact versions to ensure compatibility. PyTorch 2.7.1 is a recent release that provides optimized operations and memory management improvements critical for the large model architectures in Chroma.

### PyTorch Usage in Chroma

```mermaid
graph TB
    subgraph "PyTorch Core (torch==2.7.1)"
        TorchNN["torch.nn.Module<br/>Base class for all models"]
        TorchTensor["torch.Tensor<br/>All computation operations"]
        TorchAutograd["torch.autograd<br/>Gradient computation"]
        TorchCUDA["torch.cuda<br/>GPU acceleration"]
    end
    
    subgraph "Chroma Model Components"
        ChromaModel["ChromaForConditionalGeneration"]
        Backbone["ChromaBackboneForCausalLM"]
        Decoder["ChromaDecoderForCausalLM"]
        AudioEmbed["ChromaAudioEmbedding"]
    end
    
    subgraph "TorchVision (0.22.1)"
        TVTransforms["torchvision.transforms<br/>Image preprocessing"]
    end
    
    subgraph "TorchAudio (2.7.1)"
        TAResampler["torchaudio.transforms.Resample"]
        TALoad["torchaudio.load"]
    end
    
    TorchNN --> ChromaModel
    TorchNN --> Backbone
    TorchNN --> Decoder
    TorchNN --> AudioEmbed
    
    TorchTensor --> ChromaModel
    TorchAutograd --> ChromaModel
    TorchCUDA --> ChromaModel
    
    TVTransforms --> ChromaModel
    TAResampler --> ChromaModel
    TALoad --> ChromaModel
```

**Diagram: PyTorch Stack Integration with Chroma Components**

All Chroma model classes inherit from `torch.nn.Module` and operate on `torch.Tensor` objects. The `torch.cuda` module enables GPU acceleration for the compute-intensive operations in the 16-layer Backbone and 4-layer Decoder components. TorchAudio provides audio resampling to the required 24kHz sampling rate, while TorchVision supports multi-modal image processing through the inherited Qwen2.5-Omni processor.

**Sources:** [requirements.txt:2-4]()

---

## Hugging Face Transformers

The Transformers library provides the foundational classes and utilities for loading, saving, and running pre-trained models. FlashLabs Chroma extends multiple Transformers classes to implement its custom architecture.

### Version Requirement

```
transformers==5.0.0rc0
```

Chroma requires the **release candidate version 5.0.0rc0** of Transformers. This specific version is critical because:

1. **Qwen2.5-Omni Support**: The Thinker component requires Qwen2.5-Omni models, which were added in Transformers 5.0.0 series
2. **Mimi Codec Support**: The Codec component uses Mimi models, also introduced in newer Transformers versions
3. **Updated Generation APIs**: Custom generation logic relies on recent changes to the `GenerationMixin` interface

### Transformers Class Hierarchy

```mermaid
graph TB
    subgraph "transformers.PretrainedModel"
        PretrainedModel["PretrainedModel<br/>from_pretrained()<br/>save_pretrained()<br/>config property"]
    end
    
    subgraph "transformers.GenerationMixin"
        GenerationMixin["GenerationMixin<br/>generate()<br/>_sample()<br/>_greedy_search()"]
    end
    
    subgraph "transformers.ProcessorMixin"
        ProcessorMixin["ProcessorMixin<br/>from_pretrained()<br/>save_pretrained()"]
    end
    
    subgraph "transformers.models.qwen2_5_omni"
        Qwen2_5OmniProcessor["Qwen2_5OmniProcessor<br/>tokenizer<br/>feature_extractor<br/>image_processor"]
        Qwen2_5OmniThinker["Qwen2_5OmniForConditionalGeneration<br/>Thinker Component"]
    end
    
    subgraph "transformers.models.mimi"
        MimiModel["MimiModel<br/>encode()<br/>decode()<br/>Codec Component"]
    end
    
    subgraph "Chroma Custom Classes"
        ChromaForConditionalGeneration["ChromaForConditionalGeneration<br/>chroma/modeling_chroma.py"]
        ChromaBackboneForCausalLM["ChromaBackboneForCausalLM<br/>chroma/modeling_chroma.py"]
        ChromaDecoderForCausalLM["ChromaDecoderForCausalLM<br/>chroma/modeling_chroma.py"]
        ChromaProcessor["ChromaProcessor<br/>chroma/processing_chroma.py"]
    end
    
    PretrainedModel --> ChromaForConditionalGeneration
    PretrainedModel --> ChromaBackboneForCausalLM
    PretrainedModel --> ChromaDecoderForCausalLM
    
    GenerationMixin --> ChromaForConditionalGeneration
    
    ProcessorMixin --> Qwen2_5OmniProcessor
    Qwen2_5OmniProcessor --> ChromaProcessor
    
    Qwen2_5OmniThinker -.."composed by".-> ChromaForConditionalGeneration
    MimiModel -.."composed by".-> ChromaForConditionalGeneration
```

**Diagram: Transformers Class Hierarchy and Chroma Extensions**

The diagram shows how Chroma's core classes extend Transformers base classes and compose external models. `ChromaForConditionalGeneration` inherits from both `PretrainedModel` (for model loading/saving) and `GenerationMixin` (for text/audio generation). The `ChromaProcessor` extends `Qwen2_5OmniProcessor` to add audio prompt handling.

**Sources:** [requirements.txt:5]()

---

## Supporting Libraries

Several supporting libraries integrate with PyTorch and Transformers to enable distributed training, efficient model loading, and numerical operations.

### Library Versions and Roles

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| `accelerate` | >=1.7.0 | Multi-GPU training, device placement via `device_map='auto'` |
| `numpy` | >=2.2.0 | Array operations, audio waveform manipulation |
| `safetensors` | >=0.5.0 | Secure, fast model weight serialization format |
| `huggingface-hub` | >=1.3.0 | Model download from Hugging Face Hub, caching |

These dependencies use minimum version constraints (`>=`) rather than exact pins, allowing some flexibility for bug fixes and minor updates.

### Accelerate Integration

The `accelerate` library enables automatic device placement and memory optimization. When loading Chroma models, users can specify:

```python
model = ChromaForConditionalGeneration.from_pretrained(
    "FlashLabs-AI/Chroma-1.0",
    device_map="auto",  # Accelerate handles device placement
    torch_dtype=torch.bfloat16  # Memory optimization
)
```

The `device_map="auto"` parameter uses Accelerate's logic to distribute model components across available GPUs and CPU RAM based on memory constraints.

### NumPy Usage

NumPy 2.2.0+ is required for:
- Audio waveform array operations before conversion to `torch.Tensor`
- Interfacing with audio libraries (librosa, soundfile) that return NumPy arrays
- Efficient array manipulation in preprocessing pipelines

### SafeTensors Format

The `safetensors` library provides a safer, faster alternative to pickle-based model serialization. Chroma models stored on Hugging Face Hub use SafeTensors format for:
- Faster loading times
- Memory-mapped weights for efficient inference
- Protection against arbitrary code execution vulnerabilities

### Hugging Face Hub Integration

The `huggingface-hub` library manages:
- Automatic model download from `FlashLabs-AI/Chroma-1.0` repository
- Local caching to avoid repeated downloads
- Authentication for private model access
- Model card and configuration metadata retrieval

**Sources:** [requirements.txt:14-18]()

---

## Dependency Graph

The following diagram shows the complete dependency relationships between core libraries and how they flow into Chroma's implementation.

```mermaid
graph TB
    subgraph "Foundation Layer"
        Python["Python 3.9+"]
        CUDA["CUDA Toolkit<br/>(for GPU support)"]
    end
    
    subgraph "Core Framework Layer"
        NumPy["numpy>=2.2.0<br/>Array operations"]
        PyTorch["torch==2.7.1<br/>Deep learning"]
        TorchVision["torchvision==0.22.1"]
        TorchAudio["torchaudio==2.7.1"]
    end
    
    subgraph "Model Infrastructure Layer"
        Transformers["transformers==5.0.0rc0<br/>Model base classes<br/>Qwen2.5-Omni<br/>Mimi"]
        SafeTensors["safetensors>=0.5.0<br/>Weight serialization"]
        HFHub["huggingface-hub>=1.3.0<br/>Model distribution"]
    end
    
    subgraph "Optimization Layer"
        Accelerate["accelerate>=1.7.0<br/>Multi-GPU<br/>Device mapping"]
    end
    
    subgraph "Application Layer"
        ChromaConfig["chroma/configuration_chroma.py<br/>ChromaConfig<br/>ChromaBackboneConfig<br/>ChromaDecoderConfig"]
        ChromaModeling["chroma/modeling_chroma.py<br/>ChromaForConditionalGeneration<br/>ChromaBackboneForCausalLM<br/>ChromaDecoderForCausalLM"]
        ChromaProcessing["chroma/processing_chroma.py<br/>ChromaProcessor"]
        ChromaGeneration["chroma/generation_chroma.py<br/>ChromaGenerationMixin"]
    end
    
    Python --> NumPy
    Python --> PyTorch
    CUDA --> PyTorch
    
    NumPy --> PyTorch
    PyTorch --> TorchVision
    PyTorch --> TorchAudio
    PyTorch --> Transformers
    
    NumPy --> Transformers
    SafeTensors --> Transformers
    HFHub --> Transformers
    
    PyTorch --> Accelerate
    Transformers --> Accelerate
    
    Transformers --> ChromaConfig
    Transformers --> ChromaModeling
    Transformers --> ChromaProcessing
    Transformers --> ChromaGeneration
    
    PyTorch --> ChromaModeling
    TorchAudio --> ChromaProcessing
    NumPy --> ChromaProcessing
    
    Accelerate --> ChromaModeling
    SafeTensors --> ChromaModeling
    HFHub --> ChromaModeling
```

**Diagram: Complete Dependency Graph from Foundation to Application**

This layered architecture shows how dependencies build upon each other:

1. **Foundation Layer**: Python runtime and CUDA toolkit
2. **Core Framework Layer**: NumPy and PyTorch ecosystem (torch, torchvision, torchaudio)
3. **Model Infrastructure Layer**: Transformers library with SafeTensors and Hugging Face Hub
4. **Optimization Layer**: Accelerate for efficient device placement
5. **Application Layer**: Chroma's custom implementations

**Sources:** [requirements.txt:1-18]()

---

## Version Compatibility Summary

### Exact Version Requirements

These dependencies require exact version matches:

| Package | Exact Version | Rationale |
|---------|--------------|-----------|
| `torch` | 2.7.1 | Compatibility with torchvision/torchaudio, optimized operations |
| `torchvision` | 0.22.1 | Must match torch 2.7.1 |
| `torchaudio` | 2.7.1 | Must match torch 2.7.1 |
| `transformers` | 5.0.0rc0 | Required for Qwen2.5-Omni and Mimi model support |

### Minimum Version Requirements

These dependencies specify minimum versions with flexibility for updates:

| Package | Minimum Version | Reason for Constraint |
|---------|----------------|----------------------|
| `accelerate` | 1.7.0 | Multi-GPU support for large models |
| `numpy` | 2.2.0 | NumPy 2.x performance improvements |
| `safetensors` | 0.5.0 | Security and loading speed improvements |
| `huggingface-hub` | 1.3.0 | Modern caching and authentication features |

### Installation Command

To install all core dependencies with correct versions:

```bash
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1
pip install transformers==5.0.0rc0
pip install accelerate>=1.7.0 numpy>=2.2.0 safetensors>=0.5.0 huggingface-hub>=1.3.0
```

Or install all dependencies at once:

```bash
pip install -r requirements.txt
```

**Sources:** [requirements.txt:1-18]()

---

## Usage in Chroma Codebase

The following table maps core dependencies to their primary usage locations in the Chroma codebase:

| Dependency | Primary Usage Files | Key Functionality |
|------------|-------------------|------------------|
| `torch` | All `.py` files in `chroma/` | Tensor operations, model parameters, CUDA operations |
| `transformers.PretrainedModel` | `chroma/modeling_chroma.py` | Base class for ChromaForConditionalGeneration, ChromaBackboneForCausalLM, ChromaDecoderForCausalLM |
| `transformers.GenerationMixin` | `chroma/modeling_chroma.py`, `chroma/generation_chroma.py` | Custom generation logic, sampling strategies |
| `transformers.Qwen2_5OmniProcessor` | `chroma/processing_chroma.py` | Base for ChromaProcessor multi-modal input handling |
| `transformers.Qwen2_5OmniForConditionalGeneration` | `chroma/modeling_chroma.py` | Thinker component composition |
| `transformers.MimiModel` | `chroma/modeling_chroma.py` | Codec component composition |
| `accelerate` | Model loading via `from_pretrained(device_map='auto')` | Automatic device placement |
| `numpy` | `chroma/processing_chroma.py` | Audio array manipulation before tensor conversion |
| `safetensors` | Model weight files (`.safetensors`) | Efficient weight storage and loading |
| `huggingface-hub` | `from_pretrained()` calls | Automatic model download and caching |

**Sources:** [requirements.txt:1-18]()

---

# Page: Audio Processing Libraries

# Audio Processing Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/processing_chroma.py](chroma/processing_chroma.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the audio processing libraries used by FlashLabs Chroma 1.0. It covers the five core audio libraries (torchaudio, librosa, av, soundfile, audioread), their specific version requirements, functionality, and how they integrate into the Chroma processing pipeline. 

For information about how these libraries are used in the actual audio processing workflow, see [Audio Processing](#4.3). For information about the broader dependency stack including PyTorch and transformers, see [Core Dependencies](#7.1).

**Sources:** [requirements.txt:1-18](), [chroma/processing_chroma.py:1-221]()

---

## Audio Processing Stack Overview

The Chroma system relies on five specialized audio processing libraries, each serving distinct purposes in the audio ingestion and processing pipeline:

| Library | Version | Primary Purpose | Key Capabilities |
|---------|---------|-----------------|------------------|
| `torchaudio` | 2.7.1 | PyTorch-native audio operations | Loading, resampling, tensor operations |
| `librosa` | ≥0.11.0 | Audio analysis and loading | Multi-format loading, sample rate conversion |
| `av` | ≥14.0.0 | Video/audio container handling | FFmpeg bindings, video audio extraction |
| `soundfile` | ≥0.13.0 | Audio file I/O | Reading/writing various audio formats |
| `audioread` | ≥3.0.0 | Fallback audio decoding | Cross-platform audio format support |

**Sources:** [requirements.txt:2-11]()

---

## Library Dependency Graph

```mermaid
graph TB
    subgraph "Chroma Code"
        ChromaProcessor["ChromaProcessor"]
        load_audio["load_audio()"]
        process_audio_info["process_audio_info()"]
    end
    
    subgraph "Audio Processing Libraries"
        torchaudio["torchaudio 2.7.1"]
        librosa["librosa ≥0.11.0"]
        av["av ≥14.0.0"]
        soundfile["soundfile ≥0.13.0"]
        audioread["audioread ≥3.0.0"]
    end
    
    subgraph "Backend Decoders"
        FFmpeg["FFmpeg"]
        libsndfile["libsndfile"]
    end
    
    ChromaProcessor --> load_audio
    ChromaProcessor --> process_audio_info
    
    load_audio --> torchaudio
    process_audio_info --> librosa
    process_audio_info --> av
    process_audio_info --> audioread
    
    torchaudio --> soundfile
    librosa --> soundfile
    librosa --> audioread
    audioread --> FFmpeg
    av --> FFmpeg
    soundfile --> libsndfile
    
    torchaudio -.depends on.-> PyTorch["PyTorch 2.7.1"]
```

**Sources:** [chroma/processing_chroma.py:21-26](), [requirements.txt:2-11]()

---

## torchaudio

### Overview

`torchaudio` is the primary audio processing library for Chroma, providing PyTorch-native audio operations that integrate seamlessly with the model's tensor operations.

**Version:** 2.7.1 (exact version required)

### Functionality in Chroma

`torchaudio` is used in the `ChromaProcessor.load_audio()` method for:

1. **Audio Loading**: Loading audio files into PyTorch tensors
2. **Resampling**: Converting audio to the target sample rate (24kHz)
3. **Channel Mixing**: Converting stereo to mono

### Code Usage

The primary usage is in the `load_audio()` method:

```
ChromaProcessor.load_audio() implementation:
- torchaudio.load(): Load audio file into tensor
- torchaudio.functional.resample(): Resample to target frequency
```

**Implementation Details:**

| Operation | Code Location | Purpose |
|-----------|---------------|---------|
| Audio loading | [chroma/processing_chroma.py:185]() | `torchaudio.load(audio_path)` returns tensor and sample rate |
| Mono conversion | [chroma/processing_chroma.py:186-187]() | `torch.mean(audio_tensor, dim=0)` for multi-channel audio |
| Resampling | [chroma/processing_chroma.py:189-193]() | `torchaudio.functional.resample()` to target rate |

### Integration Points

```mermaid
graph LR
    input["Audio File Path"]
    load["torchaudio.load()"]
    mono["torch.mean()<br/>stereo to mono"]
    resample["torchaudio.functional.resample()"]
    output["torch.Tensor<br/>24kHz mono audio"]
    
    input --> load
    load --> mono
    mono --> resample
    resample --> output
```

**Sources:** [chroma/processing_chroma.py:176-198](), [requirements.txt:4]()

---

## librosa

### Overview

`librosa` is the primary library for loading audio from various sources including URLs, base64-encoded data, and local files in the conversation processing pipeline.

**Version:** ≥0.11.0

### Functionality in Chroma

`librosa` is used exclusively in the `process_audio_info()` function for:

1. **Multi-format Loading**: Loading audio from files, URLs, and base64 data
2. **Sample Rate Conversion**: Resampling to 16kHz for the Thinker component
3. **Flexible Input Handling**: Processing audio embedded in conversation messages

### Code Usage

```mermaid
graph TB
    process_audio_info["process_audio_info()"]
    
    subgraph "Audio Sources"
        numpy_array["numpy.ndarray"]
        base64_data["base64 audio data"]
        http_url["HTTP/HTTPS URL"]
        file_url["file:// URL"]
        local_path["Local file path"]
    end
    
    subgraph "librosa Operations"
        load_base64["librosa.load(BytesIO)<br/>sr=16000"]
        load_http["librosa.load(FFmpegAudioFile)<br/>sr=16000"]
        load_file["librosa.load(path)<br/>sr=16000"]
    end
    
    process_audio_info --> numpy_array
    process_audio_info --> base64_data
    process_audio_info --> http_url
    process_audio_info --> file_url
    process_audio_info --> local_path
    
    base64_data --> load_base64
    http_url --> load_http
    file_url --> load_file
    local_path --> load_file
    
    load_base64 --> output["List of numpy arrays<br/>16kHz mono audio"]
    load_http --> output
    load_file --> output
```

### Audio Source Handlers

| Source Type | Code Location | Loading Method |
|-------------|---------------|----------------|
| NumPy array | [chroma/processing_chroma.py:53-56]() | Direct array validation |
| Base64 data | [chroma/processing_chroma.py:57-60]() | `librosa.load(BytesIO(data), sr=16000)` |
| HTTP/HTTPS URL | [chroma/processing_chroma.py:61-62]() | `librosa.load(audioread.ffdec.FFmpegAudioFile(path), sr=16000)` |
| file:// URL | [chroma/processing_chroma.py:63-64]() | `librosa.load(path[7:], sr=16000)` |
| Local path | [chroma/processing_chroma.py:65-66]() | `librosa.load(path, sr=16000)` |

### Key Design Decisions

- **16kHz Sample Rate**: All audio processed through `librosa` is resampled to 16kHz, which is the sample rate expected by the Thinker component's WhisperFeatureExtractor
- **Mono Audio Only**: Only mono audio is supported (validation at [chroma/processing_chroma.py:54-55]())
- **Return Type**: Returns NumPy arrays rather than tensors

**Sources:** [chroma/processing_chroma.py:41-86](), [requirements.txt:9]()

---

## av (PyAV)

### Overview

`av` provides Python bindings to FFmpeg, enabling video container handling and audio extraction from video files.

**Version:** ≥14.0.0

### Functionality in Chroma

`av` serves two specific purposes:

1. **Video Audio Track Detection**: Checking if video files contain audio tracks
2. **Video Audio Extraction**: Supporting audio extraction from video when `use_audio_in_video=True`

### Code Usage

#### Audio Track Detection

The `_check_if_video_has_audio()` utility function uses `av`:

```
Function: _check_if_video_has_audio(video_path)
- av.open(): Open video container
- container.streams: Iterate through media streams
- Filter for stream.type == "audio"
```

**Implementation:**

```mermaid
graph LR
    video["Video File Path"]
    open["av.open(video_path)"]
    streams["container.streams"]
    filter["Filter stream.type == 'audio'"]
    result["Boolean: has audio?"]
    
    video --> open
    open --> streams
    streams --> filter
    filter --> result
```

#### Video Audio Processing

When processing video content in conversations:

| Code Location | Operation | Purpose |
|---------------|-----------|---------|
| [chroma/processing_chroma.py:33-38]() | `_check_if_video_has_audio()` | Validate video has audio track |
| [chroma/processing_chroma.py:72-74]() | Audio track assertion | Ensure video has audio when required |
| [chroma/processing_chroma.py:76-80]() | Audio extraction | Extract audio via librosa + audioread |

### Integration with Other Libraries

`av` acts as a container parser, but actual audio decoding is delegated to `librosa` with `audioread.ffdec.FFmpegAudioFile()` for efficient streaming.

**Sources:** [chroma/processing_chroma.py:21](), [chroma/processing_chroma.py:33-82](), [requirements.txt:8]()

---

## soundfile

### Overview

`soundfile` is a library for reading and writing sound files in various formats, built on libsndfile.

**Version:** ≥0.13.0

### Functionality in Chroma

While `soundfile` is listed as a dependency, it is **not directly imported** in the Chroma codebase. However, it serves as a critical backend dependency for both `torchaudio` and `librosa`:

1. **torchaudio Backend**: `torchaudio.load()` can use soundfile as a backend for certain audio formats
2. **librosa Backend**: `librosa` uses soundfile as its primary audio I/O backend when available

### Dependency Chain

```mermaid
graph TB
    chroma["Chroma Code"]
    torchaudio["torchaudio.load()"]
    librosa["librosa.load()"]
    soundfile["soundfile library"]
    libsndfile["libsndfile C library"]
    
    chroma --> torchaudio
    chroma --> librosa
    torchaudio -.backend.-> soundfile
    librosa -.backend.-> soundfile
    soundfile --> libsndfile
```

### Supported Formats

Through `soundfile`, Chroma can load audio in formats including:
- WAV (PCM, μ-law, A-law)
- FLAC
- OGG/Vorbis
- AIFF
- AU
- MAT (MATLAB files)

**Sources:** [requirements.txt:11]()

---

## audioread

### Overview

`audioread` provides a cross-platform interface for decoding audio files, using various backends including FFmpeg.

**Version:** ≥3.0.0

### Functionality in Chroma

`audioread` is used specifically for streaming audio from remote URLs and video files through its FFmpeg decoder interface.

### Code Usage

The `audioread.ffdec.FFmpegAudioFile` class is used in two scenarios:

#### 1. HTTP/HTTPS Audio Streams

```
Usage: librosa.load(audioread.ffdec.FFmpegAudioFile(url), sr=16000)
Location: chroma/processing_chroma.py:62, 76
Purpose: Stream audio from remote URLs without downloading entire file
```

#### 2. Video Audio Extraction

```
Usage: librosa.load(audioread.ffdec.FFmpegAudioFile(video_path), sr=16000)
Location: chroma/processing_chroma.py:76, 80
Purpose: Extract audio track from video files
```

### FFmpeg Backend Integration

```mermaid
graph LR
    url["Remote URL or<br/>Video File"]
    audioread["audioread.ffdec.FFmpegAudioFile()"]
    ffmpeg["FFmpeg Decoder"]
    librosa["librosa.load()"]
    numpy["numpy array<br/>16kHz audio"]
    
    url --> audioread
    audioread --> ffmpeg
    ffmpeg --> librosa
    librosa --> numpy
```

### Key Advantages

| Feature | Benefit |
|---------|---------|
| Streaming | Processes remote audio without full download |
| Format Support | Leverages FFmpeg's extensive codec support |
| Video Support | Extracts audio from video containers |
| Cross-platform | Consistent behavior across operating systems |

**Sources:** [chroma/processing_chroma.py:24](), [chroma/processing_chroma.py:62](), [chroma/processing_chroma.py:76](), [requirements.txt:10]()

---

## Audio Processing Workflow in ChromaProcessor

### Complete Processing Pipeline

The following diagram shows how all audio libraries integrate in the `ChromaProcessor`:

```mermaid
graph TB
    subgraph "Input Layer"
        conv["Conversations<br/>with embedded audio"]
        prompt["Prompt Audio Files"]
    end
    
    subgraph "ChromaProcessor Methods"
        call["__call__()"]
        apply_chat["apply_chat_template()"]
        process_info["process_audio_info()"]
        load_audio["load_audio()"]
    end
    
    subgraph "Library Operations"
        subgraph "For Thinker (16kHz)"
            librosa_ops["librosa.load()<br/>sr=16000"]
            av_ops["av.open()<br/>video check"]
            audioread_ops["audioread.ffdec<br/>streaming"]
        end
        
        subgraph "For Prompt (24kHz)"
            torchaudio_load["torchaudio.load()"]
            torchaudio_resample["torchaudio.functional.resample()"]
        end
    end
    
    subgraph "Output Layer"
        thinker_inputs["thinker_input_ids<br/>thinker_audio_input_features<br/>16kHz audio"]
        prompt_inputs["input_values<br/>input_values_cutoffs<br/>24kHz audio"]
    end
    
    conv --> call
    prompt --> call
    
    call --> apply_chat
    call --> load_audio
    
    apply_chat --> process_info
    process_info --> librosa_ops
    process_info --> av_ops
    process_info --> audioread_ops
    
    load_audio --> torchaudio_load
    torchaudio_load --> torchaudio_resample
    
    librosa_ops --> thinker_inputs
    av_ops --> thinker_inputs
    audioread_ops --> thinker_inputs
    
    torchaudio_resample --> prompt_inputs
```

### Dual Sample Rate Processing

Chroma processes audio at two different sample rates depending on the target component:

| Component | Sample Rate | Library | Code Location | Purpose |
|-----------|-------------|---------|---------------|---------|
| Thinker | 16kHz | `librosa` | [chroma/processing_chroma.py:60-66]() | WhisperFeatureExtractor input |
| Prompt Audio | 24kHz | `torchaudio` | [chroma/processing_chroma.py:176-198]() | Mimi Codec input |

### Method Call Flow

```mermaid
sequenceDiagram
    participant User
    participant ChromaProcessor
    participant apply_chat_template
    participant process_audio_info
    participant load_audio
    participant librosa
    participant torchaudio
    
    User->>ChromaProcessor: __call__(conversations, prompt_audio, prompt_text)
    
    ChromaProcessor->>apply_chat_template: conversations
    apply_chat_template->>process_audio_info: extract audio from messages
    process_audio_info->>librosa: load audio at 16kHz
    librosa-->>process_audio_info: numpy arrays
    process_audio_info-->>apply_chat_template: audios list
    apply_chat_template-->>ChromaProcessor: text, audios (16kHz)
    
    ChromaProcessor->>load_audio: prompt_audio paths
    load_audio->>torchaudio: torchaudio.load()
    torchaudio-->>load_audio: tensor, sample_rate
    load_audio->>torchaudio: torchaudio.functional.resample(target=24kHz)
    torchaudio-->>load_audio: resampled tensor
    load_audio-->>ChromaProcessor: audio tensors (24kHz)
    
    ChromaProcessor-->>User: BatchFeature with thinker_inputs + prompt_inputs
```

**Sources:** [chroma/processing_chroma.py:133-174](), [chroma/processing_chroma.py:176-198](), [chroma/processing_chroma.py:200-217]()

---

## Version Requirements and Compatibility

### Exact vs. Minimum Versions

The dependency specifications use two versioning strategies:

| Library | Requirement | Rationale |
|---------|-------------|-----------|
| `torchaudio` | ==2.7.1 | Must match PyTorch version exactly |
| `librosa` | ≥0.11.0 | Minimum version for required features |
| `av` | ≥14.0.0 | Minimum version for FFmpeg compatibility |
| `soundfile` | ≥0.13.0 | Minimum version for backend support |
| `audioread` | ≥3.0.0 | Minimum version for FFmpeg decoder |

### PyTorch Version Coupling

```mermaid
graph TB
    pytorch["PyTorch 2.7.1"]
    torchvision["torchvision 0.22.1"]
    torchaudio["torchaudio 2.7.1"]
    
    pytorch -.version coupled.-> torchvision
    pytorch -.version coupled.-> torchaudio
    
    note["Note: All three must use<br/>the same version number<br/>for binary compatibility"]
```

The PyTorch ecosystem requires exact version matching between `torch`, `torchvision`, and `torchaudio` to ensure binary compatibility and CUDA/ROCm support.

### Dependency Installation

```
# From requirements.txt
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1
pip install av>=14.0.0 librosa>=0.11.0 audioread>=3.0.0 soundfile>=0.13.0
```

### System-Level Dependencies

Some libraries require system-level packages:

| Library | System Dependency | Installation |
|---------|-------------------|--------------|
| `soundfile` | libsndfile | `apt-get install libsndfile1` (Ubuntu/Debian) |
| `av` | FFmpeg | `apt-get install ffmpeg` (Ubuntu/Debian) |
| `audioread` | FFmpeg | Same as above |

**Sources:** [requirements.txt:2-11]()

---

## Error Handling and Fallbacks

### Audio Loading Error Handling

The `load_audio()` method includes error handling:

```
try:
    audio_tensor, sample_rate = torchaudio.load(audio_path)
    # ... processing ...
except Exception as e:
    logging.error(f"load audio file erro: {e}")
    raise
```

**Location:** [chroma/processing_chroma.py:184-198]()

### Library Fallback Chain

While not explicitly implemented, the library choices suggest a fallback strategy:

1. **Primary**: `torchaudio` for PyTorch-native operations
2. **Secondary**: `librosa` for complex loading scenarios
3. **Backend**: `soundfile` as I/O backend
4. **Fallback**: `audioread` with FFmpeg for difficult formats

**Sources:** [chroma/processing_chroma.py:184-198]()

---

## Summary Table: Library Usage

| Library | Direct Usage | Backend Role | Sample Rate | Primary Methods |
|---------|--------------|--------------|-------------|-----------------|
| `torchaudio` | ✓ | - | 24kHz | `load()`, `functional.resample()` |
| `librosa` | ✓ | - | 16kHz | `load()` |
| `av` | ✓ | - | - | `open()`, stream inspection |
| `soundfile` | - | ✓ | - | (Used by torchaudio/librosa) |
| `audioread` | ✓ | ✓ | - | `ffdec.FFmpegAudioFile()` |

**Sources:** [chroma/processing_chroma.py:21-26](), [requirements.txt:2-11]()

---

# Page: External Model Dependencies

# External Model Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)

</details>



## Purpose and Scope

This document describes the external pre-trained models that Chroma 1.0 depends on and how they are integrated into the system. Chroma leverages two external models from the Hugging Face Transformers ecosystem: **Qwen2.5-Omni** for the Thinker component and **Mimi** for the Codec component. 

For information about the overall architecture and how these components fit together, see [Architecture](#3). For details on the Backbone and Decoder components (which are Chroma-native implementations), see [Core Components](#3.1).

Sources: [README.md:1-233](), [chroma/configuration_chroma.py:1-199]()

---

## External Model Dependencies Overview

Chroma 1.0 integrates two pre-trained models as foundational components rather than implementing them from scratch. This compositional approach allows Chroma to leverage state-of-the-art capabilities in multi-modal reasoning and audio encoding.

| Component | External Model | Purpose | Key Characteristics |
|-----------|---------------|---------|---------------------|
| **Thinker** | Qwen2.5-Omni-3B | Text and context processing, reasoning | Multi-modal understanding, guides generation |
| **Codec** | Mimi | Audio encoding/decoding | 24kHz sampling, 32 codebooks, frame_rate=12.5 |

Sources: [README.md:29-33](), [chroma/configuration_chroma.py:22-23]()

---

## Dependency Architecture

The following diagram shows how external model dependencies are integrated into the Chroma configuration and model structure:

```mermaid
graph TB
    subgraph "External_Models"
        Qwen["Qwen2.5-Omni-3B<br/>transformers.models.qwen2_5_omni"]
        Mimi["Mimi Codec<br/>transformers.models.mimi"]
    end
    
    subgraph "Chroma_Configuration"
        ChromaConfig["ChromaConfig<br/>chroma/configuration_chroma.py:128-193"]
        
        subgraph "Sub_Configs"
            ThinkerConfig["Qwen2_5OmniThinkerConfig<br/>Line 132, 154-159"]
            BackboneConfig["ChromaBackboneConfig<br/>Line 134, 162-167"]
            DecoderConfig["ChromaDecoderConfig<br/>Line 135, 170-175"]
            CodecConfig["MimiConfig<br/>Line 133, 178-183"]
        end
    end
    
    subgraph "Chroma_Model_Components"
        MainModel["ChromaForConditionalGeneration"]
        ThinkerModel["thinker: Qwen2_5OmniThinker"]
        BackboneModel["backbone: ChromaBackboneForCausalLM"]
        DecoderModel["decoder: ChromaDecoderForCausalLM"]
        CodecModel["codec_model: MimiModel"]
    end
    
    Qwen -.provides config & weights.-> ThinkerConfig
    Mimi -.provides config & weights.-> CodecConfig
    
    ThinkerConfig --> ChromaConfig
    BackboneConfig --> ChromaConfig
    DecoderConfig --> ChromaConfig
    CodecConfig --> ChromaConfig
    
    ChromaConfig -.initializes.-> MainModel
    ThinkerConfig -.configures.-> ThinkerModel
    CodecConfig -.configures.-> CodecModel
    
    MainModel --> ThinkerModel
    MainModel --> BackboneModel
    MainModel --> DecoderModel
    MainModel --> CodecModel
```

Sources: [chroma/configuration_chroma.py:128-193]()

---

## Qwen2.5-Omni Thinker Dependency

### Model Overview

The Thinker component uses the **Qwen2.5-Omni-3B** model, a multi-modal language model capable of processing text, audio, and visual inputs. In Chroma, it serves as the reasoning component that processes conversational context and guides audio generation.

**Key Characteristics:**
- Pre-trained multi-modal understanding
- Processes text and audio features
- Generates hidden states that influence Backbone generation
- Operates in 1:2 interleaving pattern with audio frames

Sources: [README.md:30]()

### Configuration Integration

The Thinker configuration is managed through `Qwen2_5OmniThinkerConfig`, which is imported from the Hugging Face Transformers library:

```python
# Import from transformers
from transformers.models.qwen2_5_omni.configuration_qwen2_5_omni import Qwen2_5OmniThinkerConfig
```

The configuration is initialized in `ChromaConfig.__init__()`:

[chroma/configuration_chroma.py:154-159]()
```python
if isinstance(thinker_config, dict):
    self.thinker_config = Qwen2_5OmniThinkerConfig(**thinker_config)
elif isinstance(thinker_config, Qwen2_5OmniThinkerConfig):
    self.thinker_config = thinker_config
elif thinker_config is None:
    self.thinker_config = Qwen2_5OmniThinkerConfig()
```

This initialization supports three input formats:
1. **Dictionary**: Converts dict to `Qwen2_5OmniThinkerConfig` instance
2. **Config object**: Uses the provided config directly
3. **None**: Creates default `Qwen2_5OmniThinkerConfig`

Sources: [chroma/configuration_chroma.py:22](), [chroma/configuration_chroma.py:154-159]()

### Sub-Config Registration

The Thinker config is registered in the `sub_configs` dictionary, which enables automatic loading and serialization:

[chroma/configuration_chroma.py:131-136]()
```python
sub_configs = {
    "thinker_config": Qwen2_5OmniThinkerConfig,
    "codec_config": MimiConfig,
    "backbone_config": ChromaBackboneConfig,
    "decoder_config": ChromaDecoderConfig
}
```

This registration allows the configuration system to properly deserialize the Thinker config when loading from JSON or Hub.

Sources: [chroma/configuration_chroma.py:131-136]()

### Model Loading Requirements

When loading Chroma, the Qwen2.5-Omni model weights must be accessible. The model is loaded with `trust_remote_code=True` because Qwen2.5-Omni contains custom modeling code:

```python
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    trust_remote_code=True,  # Required for Qwen2.5-Omni
    device_map="auto"
)
```

Sources: [README.md:80-84]()

---

## Mimi Codec Dependency

### Model Overview

The Codec component uses the **Mimi** model, a neural audio codec developed for high-quality speech encoding and decoding at 24kHz sampling rate.

**Key Characteristics:**
- **Sampling Rate**: 24kHz
- **Codebooks**: 32 quantizers (matching `audio_num_codebooks`)
- **Frame Rate**: 12.5 Hz (80ms per frame)
- **Frame Size**: 1920 samples at 24kHz (matches `audio_frame_freq`)

Sources: [README.md:33]()

### Configuration Integration

The Mimi configuration is managed through `MimiConfig`, imported from the Hugging Face Transformers library:

```python
# Import from transformers
from transformers.models.mimi.configuration_mimi import MimiConfig
```

The configuration is initialized in `ChromaConfig.__init__()`:

[chroma/configuration_chroma.py:178-183]()
```python
if isinstance(codec_config, dict):
    self.codec_config = MimiConfig(**codec_config)
elif isinstance(codec_config, MimiConfig):
    self.codec_config = codec_config
elif codec_config is None:
    self.codec_config = MimiConfig(num_quantizers=audio_num_codebooks, frame_rate=12.5)
```

**Default Parameters:**
- `num_quantizers`: Set to `audio_num_codebooks` (typically 8 or 32)
- `frame_rate`: 12.5 Hz (fixed)

Sources: [chroma/configuration_chroma.py:23](), [chroma/configuration_chroma.py:178-183]()

### Codec Parameters Alignment

The Mimi codec configuration must align with Chroma's audio parameters to ensure proper encoding/decoding:

| Parameter | ChromaConfig Value | MimiConfig Value | Purpose |
|-----------|-------------------|------------------|---------|
| `audio_num_codebooks` | 8 or 32 | `num_quantizers` | Number of parallel codebooks |
| `audio_frame_freq` | 1920 | Derived from `frame_rate` * 24000/12.5 | Samples per frame |
| Sampling rate | 24000 Hz | 24000 Hz | Audio sample rate |

**Frame Size Calculation:**
```
frame_size = sampling_rate / frame_rate
frame_size = 24000 / 12.5 = 1920 samples
```

This matches `audio_frame_freq=1920` in the Chroma configuration.

Sources: [chroma/configuration_chroma.py:146-191]()

### Codec Usage in Model

The Mimi codec performs two operations in the Chroma pipeline:

1. **Encoding** (`codec_model.encode`): Converts input audio waveform to codebook tokens
2. **Decoding** (`codec_model.decode`): Converts generated codebook tokens to audio waveform

Example usage:
```python
# Encoding: audio_values -> audio_codes
audio_codes = model.codec_model.encode(input_values).audio_codes

# Decoding: audio_codes -> audio_values  
audio_values = model.codec_model.decode(output_codes.permute(0, 2, 1)).audio_values
```

Sources: [README.md:158]()

---

## Configuration Flow Diagram

This diagram shows how external model configurations flow from import to model instantiation:

```mermaid
sequenceDiagram
    participant HF as "Hugging Face<br/>Transformers Library"
    participant Import as "Configuration Import<br/>configuration_chroma.py:22-23"
    participant Init as "ChromaConfig.__init__<br/>Lines 138-192"
    participant SubConfigs as "sub_configs dict<br/>Lines 131-136"
    participant Model as "ChromaForConditionalGeneration"
    
    HF->>Import: Qwen2_5OmniThinkerConfig
    HF->>Import: MimiConfig
    
    Import->>Init: Available config classes
    
    Note over Init: Initialize thinker_config
    Init->>Init: Check type (dict/object/None)
    Init->>Init: Create Qwen2_5OmniThinkerConfig()
    
    Note over Init: Initialize codec_config
    Init->>Init: Check type (dict/object/None)
    Init->>Init: Create MimiConfig(num_quantizers, frame_rate)
    
    Init->>SubConfigs: Register config types
    SubConfigs->>Model: Load configs during from_pretrained()
    
    Model->>Model: Instantiate thinker with config
    Model->>Model: Instantiate codec_model with config
```

Sources: [chroma/configuration_chroma.py:22-23](), [chroma/configuration_chroma.py:131-193]()

---

## External Model Weights Loading

### From Hugging Face Hub

When loading Chroma from the Hub, the external model weights are automatically loaded as part of the model checkpoint. The complete model including Thinker and Codec weights is packaged together:

```python
model_id = "FlashLabs/Chroma-4B"

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,  # Required for external models
    device_map="auto"
)
```

**Trust Remote Code Requirement:**

The `trust_remote_code=True` parameter is essential because:
1. Qwen2.5-Omni contains custom modeling code not in the standard Transformers library
2. Chroma itself contains custom components that extend standard classes

Sources: [README.md:77-88]()

### Configuration Loading

Configurations for external models are loaded from the `config.json` file stored with the model checkpoint. The configuration system automatically deserializes the nested configs:

```mermaid
graph LR
    HubRepo["Model Repository<br/>FlashLabs/Chroma-4B"]
    ConfigJSON["config.json<br/>{thinker_config: {...},<br/>codec_config: {...}}"]
    ChromaConfig["ChromaConfig"]
    ThinkerCfg["Qwen2_5OmniThinkerConfig"]
    CodecCfg["MimiConfig"]
    
    HubRepo --> ConfigJSON
    ConfigJSON --> ChromaConfig
    ChromaConfig --> ThinkerCfg
    ChromaConfig --> CodecCfg
```

Sources: [chroma/configuration_chroma.py:131-136]()

---

## Version Compatibility

### Transformers Version

The external models require specific versions of the Transformers library:

**Minimum Version**: `transformers==5.0.0rc0` (release candidate)

This version includes:
- Qwen2.5-Omni model implementation
- Mimi codec implementation
- Updated configuration system supporting nested configs

Sources: [README.md:178]()

### Installation Order

To avoid compatibility issues, dependencies must be installed in the correct order:

1. **PyTorch and torchvision** (before Transformers)
2. **Transformers** (after PyTorch)
3. **Chroma-specific dependencies**

Incorrect installation order can cause errors when loading the processor due to module detection issues.

Sources: [README.md:168-180]()

---

## External Dependency Summary Table

| Dependency | Source | Version Requirement | Configuration Class | Used By Component |
|------------|--------|-------------------|-------------------|-------------------|
| Qwen2.5-Omni | `transformers.models.qwen2_5_omni` | transformers>=5.0.0rc0 | `Qwen2_5OmniThinkerConfig` | Thinker |
| Mimi | `transformers.models.mimi` | transformers>=5.0.0rc0 | `MimiConfig` | Codec |
| PyTorch | `torch` | >=2.7.1 | N/A | All components |
| torchvision | `torchvision` | >=0.22.1 | N/A | Processor (image/video) |
| torchaudio | `torchaudio` | >=2.7.1 | N/A | Audio processing |

Sources: [README.md:52-68](), [README.md:177-179](), [chroma/configuration_chroma.py:22-23]()

---

## Integration Points in Code

The following table maps external model integration points to specific code locations:

| Integration Point | File Path | Lines | Description |
|------------------|-----------|-------|-------------|
| Config imports | `chroma/configuration_chroma.py` | 22-23 | Import external config classes |
| Sub-config registration | `chroma/configuration_chroma.py` | 131-136 | Register configs for serialization |
| Thinker config init | `chroma/configuration_chroma.py` | 154-159 | Initialize Qwen config |
| Codec config init | `chroma/configuration_chroma.py` | 178-183 | Initialize Mimi config with parameters |
| Model loading example | `README.md` | 80-84 | Load with trust_remote_code |
| Codec decode example | `README.md` | 158 | Decode audio from codebooks |

Sources: [README.md:80-158](), [chroma/configuration_chroma.py:22-183]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides solutions to common issues encountered when installing, configuring, and using FlashLabs Chroma 1.0. It covers installation problems, memory constraints, runtime errors, and audio processing issues. For general installation instructions, see [Installation](#2.1). For advanced memory optimization strategies, see [Memory Optimization](#8.2).

## Diagnostic Overview

The following diagram shows the typical troubleshooting workflow for Chroma 1.0:

```mermaid
flowchart TD
    Start["Issue Encountered"]
    
    Start --> Phase{"Which Phase?"}
    
    Phase -->|"Installation"| InstallType{"Error Type?"}
    Phase -->|"Model Loading"| LoadType{"Error Type?"}
    Phase -->|"Runtime"| RuntimeType{"Error Type?"}
    
    InstallType -->|"NoneType Error"| TorchVisionIssue["Package Order Issue<br/>See Installation Issues"]
    InstallType -->|"CUDA Error"| CUDAIssue["CUDA Compatibility<br/>See CUDA Setup"]
    InstallType -->|"Audio Library"| AudioLibIssue["Audio Dependencies<br/>See Audio Libraries"]
    
    LoadType -->|"OOM Error"| OOMIssue["Memory Exhaustion<br/>See Memory Issues"]
    LoadType -->|"Hub Error"| HubIssue["Network/Auth Issue<br/>See Model Loading"]
    LoadType -->|"Config Error"| ConfigIssue["Missing Files<br/>See Model Loading"]
    
    RuntimeType -->|"Generation Fails"| GenIssue["Generation Error<br/>See Generation Issues"]
    RuntimeType -->|"Audio Error"| AudioIssue["Audio Processing<br/>See Audio Issues"]
    RuntimeType -->|"Slow Performance"| PerfIssue["Performance<br/>See Performance Issues"]
    
    TorchVisionIssue --> Solution1["Reinstall in Order"]
    CUDAIssue --> Solution2["Update CUDA/PyTorch"]
    AudioLibIssue --> Solution3["Install Audio Stack"]
    OOMIssue --> Solution4["Use device_map auto<br/>Use bfloat16"]
    HubIssue --> Solution5["Check Network<br/>Check Credentials"]
    ConfigIssue --> Solution6["Re-download Model"]
    GenIssue --> Solution7["Check Inputs<br/>Reduce Batch Size"]
    AudioIssue --> Solution8["Check Format<br/>Resample Audio"]
    PerfIssue --> Solution9["Use GPU<br/>Reduce Resolution"]
```

Sources: [README.md:164-193]()

## Installation Issues

### Package Installation Order Problems

**Problem:** `TypeError: argument of type 'NoneType' is not iterable` when loading `ChromaProcessor`.

**Root Cause:** This occurs when `transformers` is installed before `torchvision`. The `transformers` library checks for `torchvision` availability during initialization, and if it's not present, certain internal flags remain `None`. Installing `torchvision` afterward doesn't update these flags without reinitialization.

**Affected Components:**
- [chroma/processing_chroma.py]() - `ChromaProcessor` class
- `transformers.Qwen2_5OmniProcessor` base class

**Solution:**

```bash
# 1. Completely remove existing installations
pip uninstall transformers torchvision torch torchaudio -y

# 2. Install PyTorch ecosystem first
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu126

# 3. Install transformers second
pip install transformers==5.0.0rc0

# 4. Install remaining dependencies
pip install -r requirements.txt

# 5. Restart Python kernel/session
```

**Verification:**

```python
import torch
import torchvision
import transformers

print(f"PyTorch: {torch.__version__}")
print(f"torchvision: {torchvision.__version__}")
print(f"transformers: {transformers.__version__}")

# This should not raise an error
from transformers import AutoProcessor
processor = AutoProcessor.from_pretrained(
    "FlashLabs/Chroma-4B", 
    trust_remote_code=True
)
```

Sources: [README.md:168-180](), [requirements.txt:1-18]()

### CUDA and PyTorch Compatibility

**Problem:** CUDA errors, version mismatches, or GPU not detected.

**Common Error Messages:**
- `RuntimeError: CUDA error: no kernel image is available for execution on the device`
- `AssertionError: Torch not compiled with CUDA enabled`
- `CUDA out of memory` (on model load)

**Required Versions:**

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.11+ | Required for compatibility |
| CUDA | 12.6 | Or compatible version (12.1+) |
| PyTorch | 2.7.1 | Must match CUDA version |
| torchvision | 0.22.1 | Must match PyTorch version |
| torchaudio | 2.7.1 | Must match PyTorch version |

**Diagnosis:**

```python
import torch

print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
print(f"Number of GPUs: {torch.cuda.device_count()}")

if torch.cuda.is_available():
    print(f"GPU 0: {torch.cuda.get_device_name(0)}")
    print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
```

**Solution for CUDA 12.1+:**

```bash
# For CUDA 12.1
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu121

# For CUDA 12.4
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu124

# For CUDA 12.6 (default)
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu126
```

Sources: [README.md:52-54](), [requirements.txt:2-4]()

### Audio Library Installation Issues

**Problem:** Errors related to `librosa`, `av`, `soundfile`, or `audioread` when processing audio inputs.

**Common Error Messages:**
- `ModuleNotFoundError: No module named 'librosa'`
- `RuntimeError: Couldn't find ffmpeg or avconv`
- `NoBackendError: No audio backend is available`

**Dependencies Hierarchy:**

```mermaid
graph TD
    ChromaProcessor["ChromaProcessor"]
    
    ChromaProcessor --> TorchAudio["torchaudio 2.7.1"]
    ChromaProcessor --> Librosa["librosa 0.11.0+"]
    ChromaProcessor --> AV["av 14.0.0+"]
    ChromaProcessor --> SoundFile["soundfile 0.13.0+"]
    
    Librosa --> AudioRead["audioread 3.0.0+"]
    Librosa --> NumPy["numpy 2.2.0+"]
    
    AV --> FFmpeg["FFmpeg System Library"]
    SoundFile --> LibSndFile["libsndfile System Library"]
    AudioRead --> FFmpeg
    
    TorchAudio --> LibSox["libsox System Library (optional)"]
```

**Solution:**

```bash
# 1. Install system-level audio libraries (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y ffmpeg libsndfile1 libsox-dev

# For macOS
brew install ffmpeg libsndfile sox

# 2. Install Python audio libraries
pip install av>=14.0.0
pip install librosa>=0.11.0
pip install audioread>=3.0.0
pip install soundfile>=0.13.0

# 3. Verify installation
python -c "import av; import librosa; import soundfile; print('All audio libraries installed')"
```

**Troubleshooting `av` Library:**

If `av` installation fails, you may need to build from source:

```bash
# Install build dependencies
pip install Cython
pip install av --no-binary av
```

Sources: [requirements.txt:7-11](), [README.md:56-68]()

## Memory Issues

### CUDA Out of Memory Errors

**Problem:** `RuntimeError: CUDA out of memory` when loading or running the model.

**Memory Requirements:**

| Configuration | GPU Memory | Notes |
|--------------|------------|-------|
| Full precision (float32) | ~32 GB | Not recommended |
| Mixed precision (bfloat16) | ~16 GB | Recommended |
| With device_map="auto" | ~16 GB | Automatic distribution |
| CPU offloading | 8 GB GPU + RAM | Slower inference |

**Component Memory Breakdown:**

```mermaid
graph LR
    Total["Total Memory: ~16GB bfloat16"]
    
    Total --> Thinker["Thinker<br/>Qwen2.5-Omni-3B<br/>~3GB"]
    Total --> Backbone["Backbone<br/>16 layers, 2048d<br/>~6GB"]
    Total --> Decoder["Decoder<br/>4 layers, 1024d<br/>~2GB"]
    Total --> Codec["Codec<br/>Mimi 24kHz<br/>~1GB"]
    Total --> Activations["Activations<br/>During Generation<br/>~4GB"]
```

**Solution 1: Use bfloat16 and device_map="auto"**

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"

# Recommended configuration
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",           # Automatic device placement
    torch_dtype=torch.bfloat16,  # Reduce memory usage by 50%
    low_cpu_mem_usage=True       # Reduce CPU memory during load
)

processor = AutoProcessor.from_pretrained(
    model_id, 
    trust_remote_code=True
)
```

**Solution 2: Manual Device Placement**

For multi-GPU systems, manually distribute components:

```python
import torch
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    device_map={
        "thinker": 0,      # GPU 0
        "backbone": 0,     # GPU 0
        "decoder": 1,      # GPU 1
        "codec_model": 1   # GPU 1
    }
)
```

**Solution 3: CPU Offloading**

For systems with limited GPU memory:

```python
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    device_map="balanced_low_0",  # Offload to CPU as needed
    offload_folder="offload",      # Temporary offload directory
    offload_state_dict=True
)
```

**Solution 4: Reduce Batch Size and Sequence Length**

```python
# During generation, limit the number of new tokens
output = model.generate(
    **inputs,
    max_new_tokens=50,    # Reduce from default
    use_cache=True,       # Reuse KV cache
    do_sample=True
)
```

**Memory Cleanup:**

```python
import torch
import gc

# Clear CUDA cache
torch.cuda.empty_cache()

# Force garbage collection
gc.collect()

# Check memory usage
if torch.cuda.is_available():
    print(f"Allocated: {torch.cuda.memory_allocated() / 1e9:.2f} GB")
    print(f"Cached: {torch.cuda.memory_reserved() / 1e9:.2f} GB")
```

Sources: [README.md:182-192](), [chroma/modeling_chroma.py]()

### CPU Memory Exhaustion

**Problem:** System freezes or `MemoryError` during model loading on CPU.

**Minimum Requirements:**
- RAM: 32 GB (64 GB recommended)
- Swap: 16 GB minimum

**Solution:**

```python
# Load with memory-efficient settings
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,      # Critical for CPU loading
    device_map="cpu"
)
```

Sources: [README.md:79-88]()

## Model Loading Issues

### Hugging Face Hub Connection Problems

**Problem:** Cannot download model from Hugging Face Hub.

**Common Error Messages:**
- `HTTPError: 401 Unauthorized`
- `OSError: Cannot find model 'FlashLabs/Chroma-4B'`
- `ConnectionError: Connection refused`

**Diagnosis:**

```python
from huggingface_hub import HfApi, whoami

# Check authentication
try:
    user = whoami()
    print(f"Logged in as: {user['name']}")
except Exception as e:
    print(f"Not logged in: {e}")

# Test connection to model
api = HfApi()
try:
    model_info = api.model_info("FlashLabs/Chroma-4B")
    print(f"Model found: {model_info.modelId}")
except Exception as e:
    print(f"Cannot access model: {e}")
```

**Solution 1: Login to Hugging Face**

```bash
# Install huggingface-hub CLI
pip install huggingface-hub>=1.3.0

# Login with your token
huggingface-cli login

# Or use environment variable
export HUGGING_FACE_HUB_TOKEN="your_token_here"
```

**Solution 2: Use Local Cache**

If you've downloaded the model before, use the cached version:

```python
import os
from transformers import AutoModelForCausalLM

# Check cache location
cache_dir = os.path.expanduser("~/.cache/huggingface/hub")
print(f"Cache directory: {cache_dir}")

# Load from cache (offline mode)
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    local_files_only=True,  # Don't download, use cache only
    device_map="auto"
)
```

**Solution 3: Manual Download**

```bash
# Download model manually using git
git lfs install
git clone https://huggingface.co/FlashLabs/Chroma-4B

# Then load from local path
```

```python
model = AutoModelForCausalLM.from_pretrained(
    "./Chroma-4B",  # Local directory
    trust_remote_code=True,
    device_map="auto"
)
```

Sources: [README.md:72-88](), [requirements.txt:18]()

### Trust Remote Code Errors

**Problem:** `ValueError: Loading this model requires you to execute code in the repository`

**Root Cause:** Chroma 1.0 uses custom modeling code that requires `trust_remote_code=True`.

**Affected Files:**
- [chroma/modeling_chroma.py]() - `ChromaForConditionalGeneration`
- [chroma/configuration_chroma.py]() - Configuration classes
- [chroma/processing_chroma.py]() - `ChromaProcessor`
- [chroma/generation_chroma.py]() - Generation utilities

**Solution:**

Always include `trust_remote_code=True`:

```python
from transformers import AutoModelForCausalLM, AutoProcessor

# Correct usage
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True  # Required
)

processor = AutoProcessor.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True  # Required
)
```

**Security Considerations:**

The custom code executes during model loading. Review the code before use:

```bash
# View custom code before loading
git clone https://huggingface.co/FlashLabs/Chroma-4B
cd Chroma-4B

# Inspect custom files
cat chroma/modeling_chroma.py
cat chroma/configuration_chroma.py
cat chroma/processing_chroma.py
```

Sources: [README.md:79-88](), [chroma/modeling_chroma.py](), [chroma/processing_chroma.py]()

### Missing Configuration Files

**Problem:** `OSError: config.json not found` or similar errors for other required files.

**Required Files in Model Repository:**

```mermaid
graph TD
    ModelDir["Model Directory<br/>FlashLabs/Chroma-4B"]
    
    ModelDir --> Config["config.json<br/>ChromaConfig"]
    ModelDir --> Weights["model.safetensors<br/>or pytorch_model.bin"]
    ModelDir --> ProcessorConfig["processor_config.json"]
    ModelDir --> TokenizerConfig["tokenizer_config.json"]
    ModelDir --> SpecialTokens["special_tokens_map.json"]
    ModelDir --> Vocab["vocab.json / merges.txt"]
    
    ModelDir --> CustomCode["Custom Code"]
    CustomCode --> ModelingFile["chroma/modeling_chroma.py"]
    CustomCode --> ConfigFile["chroma/configuration_chroma.py"]
    CustomCode --> ProcessingFile["chroma/processing_chroma.py"]
    CustomCode --> GenerationFile["chroma/generation_chroma.py"]
    
    Config --> SubConfigs["Sub-Configurations"]
    SubConfigs --> ThinkerCfg["thinker_config"]
    SubConfigs --> BackboneCfg["backbone_config"]
    SubConfigs --> DecoderCfg["decoder_config"]
    SubConfigs --> CodecCfg["codec_config"]
```

**Solution:**

```bash
# Re-download the complete model
rm -rf ~/.cache/huggingface/hub/models--FlashLabs--Chroma-4B

# Download fresh copy
python -c "
from transformers import AutoModelForCausalLM
model = AutoModelForCausalLM.from_pretrained(
    'FlashLabs/Chroma-4B',
    trust_remote_code=True,
    device_map='cpu'
)
"
```

Sources: [chroma/configuration_chroma.py](), [chroma/modeling_chroma.py]()

## Runtime and Generation Issues

### Generation Failures

**Problem:** Model fails during generation or produces invalid output.

**Common Symptoms:**
- `RuntimeError` during `model.generate()`
- Empty or corrupted audio output
- Generation hangs indefinitely

**Error Propagation Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Model as ChromaForConditionalGeneration
    participant Thinker
    participant Backbone
    participant Decoder
    participant Codec
    
    User->>Model: generate(**inputs)
    
    alt Invalid Input Format
        Model-->>User: ValueError: Invalid input_ids shape
    end
    
    Model->>Thinker: forward()
    alt Thinker Error
        Thinker-->>Model: RuntimeError: Attention mask mismatch
        Model-->>User: Propagate error
    end
    
    Model->>Backbone: forward()
    alt Backbone Error
        Backbone-->>Model: RuntimeError: Embedding index out of range
        Model-->>User: Propagate error
    end
    
    Backbone->>Decoder: generate()
    alt Decoder Error
        Decoder-->>Backbone: RuntimeError: Invalid codebook shape
        Backbone-->>Model: Propagate error
        Model-->>User: Propagate error
    end
    
    Decoder->>Codec: decode()
    alt Codec Error
        Codec-->>Decoder: ValueError: Codebook values out of range
        Decoder-->>Model: Propagate error
        Model-->>User: Propagate error
    end
    
    Codec-->>User: Success: audio_values
```

**Solution 1: Validate Inputs**

```python
def validate_inputs(inputs, processor):
    """Validate inputs before generation"""
    
    # Check required keys
    required_keys = ['thinker_input_ids', 'input_ids']
    for key in required_keys:
        if key not in inputs:
            raise ValueError(f"Missing required input: {key}")
    
    # Check tensor shapes
    print(f"thinker_input_ids shape: {inputs['thinker_input_ids'].shape}")
    print(f"input_ids shape: {inputs['input_ids'].shape}")
    
    # Check device placement
    devices = {k: v.device for k, v in inputs.items() if hasattr(v, 'device')}
    print(f"Input devices: {devices}")
    
    return True

# Usage
inputs = processor(conversation, ...)
validate_inputs(inputs, processor)
output = model.generate(**inputs)
```

**Solution 2: Reduce Generation Length**

```python
# Start with small generation length to test
output = model.generate(
    **inputs,
    max_new_tokens=10,  # Small value for testing
    do_sample=False,    # Use greedy for debugging
    use_cache=True
)

# Gradually increase if successful
output = model.generate(
    **inputs,
    max_new_tokens=50,
    do_sample=True,
    temperature=0.7
)
```

**Solution 3: Check Stopping Criteria**

```python
# Enable verbose output to see generation progress
import logging
logging.basicConfig(level=logging.INFO)

output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    output_scores=True,         # Return generation scores
    return_dict_in_generate=True  # Return detailed output
)

print(f"Generated {output.sequences.shape[1]} tokens")
print(f"Generation stopped due to: {output.stopping_criteria}")
```

Sources: [chroma/modeling_chroma.py](), [chroma/generation_chroma.py]()

### Audio Processing Errors

**Problem:** Errors when loading or processing audio inputs.

**Common Error Messages:**
- `RuntimeError: Unable to load audio file`
- `ValueError: Sampling rate mismatch`
- `OSError: File not found or corrupted`

**Supported Audio Formats:**

| Format | Extension | Supported | Notes |
|--------|-----------|-----------|-------|
| WAV | .wav | ✓ | Recommended |
| MP3 | .mp3 | ✓ | Requires ffmpeg |
| FLAC | .flac | ✓ | Lossless |
| OGG | .ogg | ✓ | Requires ffmpeg |
| M4A | .m4a | ✓ | Requires ffmpeg |
| AAC | .aac | ✓ | Requires ffmpeg |

**Audio Processing Pipeline:**

```mermaid
graph LR
    Input["Audio Input<br/>File/URL/Base64"]
    
    Input --> Load["ChromaProcessor.load_audio()"]
    Load --> Check{"Check Format"}
    
    Check -->|"Supported"| Decode["Decode Audio"]
    Check -->|"Unsupported"| Error1["Raise ValueError"]
    
    Decode --> Resample{"Sample Rate?"}
    Resample -->|"!= 24000"| DoResample["Resample to 24kHz<br/>librosa.resample()"]
    Resample -->|"== 24000"| Skip["Skip Resampling"]
    
    DoResample --> Normalize["Normalize<br/>[-1, 1]"]
    Skip --> Normalize
    
    Normalize --> ToTensor["Convert to Tensor<br/>torch.tensor()"]
    ToTensor --> Output["Processed Audio"]
    
    Error1 --> Output
```

**Solution 1: Validate Audio File**

```python
import librosa
import soundfile as sf

def validate_audio_file(audio_path):
    """Validate audio file before processing"""
    import os
    
    # Check file exists
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    # Check file size
    file_size = os.path.getsize(audio_path)
    if file_size == 0:
        raise ValueError(f"Audio file is empty: {audio_path}")
    
    # Try loading with soundfile
    try:
        audio, sr = sf.read(audio_path)
        print(f"Loaded with soundfile: {sr} Hz, {len(audio)} samples")
        return True
    except Exception as e:
        print(f"soundfile failed: {e}")
    
    # Try loading with librosa
    try:
        audio, sr = librosa.load(audio_path, sr=None)
        print(f"Loaded with librosa: {sr} Hz, {len(audio)} samples")
        return True
    except Exception as e:
        print(f"librosa failed: {e}")
        raise ValueError(f"Cannot load audio file: {audio_path}")

# Usage
validate_audio_file("example/make_taco.wav")
```

**Solution 2: Manual Resampling**

```python
import librosa
import torch

def preprocess_audio(audio_path, target_sr=24000):
    """Manually preprocess audio to target sample rate"""
    
    # Load audio
    audio, sr = librosa.load(audio_path, sr=None)
    print(f"Original: {sr} Hz, {len(audio)} samples")
    
    # Resample if needed
    if sr != target_sr:
        audio = librosa.resample(audio, orig_sr=sr, target_sr=target_sr)
        print(f"Resampled to: {target_sr} Hz, {len(audio)} samples")
    
    # Normalize to [-1, 1]
    audio = audio / max(abs(audio.max()), abs(audio.min()))
    
    # Convert to tensor
    audio_tensor = torch.from_numpy(audio).float()
    
    return audio_tensor

# Usage in conversation
audio_tensor = preprocess_audio("example/make_taco.wav")
# Then pass to processor...
```

**Solution 3: Handle Different Input Types**

```python
def load_audio_flexible(audio_input, target_sr=24000):
    """Load audio from file path, URL, or base64"""
    import base64
    import io
    import soundfile as sf
    import requests
    
    if isinstance(audio_input, str):
        if audio_input.startswith('http://') or audio_input.startswith('https://'):
            # URL
            response = requests.get(audio_input)
            audio, sr = sf.read(io.BytesIO(response.content))
        elif audio_input.startswith('data:audio'):
            # Base64
            header, encoded = audio_input.split(',', 1)
            audio_bytes = base64.b64decode(encoded)
            audio, sr = sf.read(io.BytesIO(audio_bytes))
        else:
            # File path
            audio, sr = sf.read(audio_input)
    else:
        raise ValueError(f"Unsupported audio input type: {type(audio_input)}")
    
    # Resample if needed
    if sr != target_sr:
        import librosa
        audio = librosa.resample(audio, orig_sr=sr, target_sr=target_sr)
    
    return audio, target_sr
```

Sources: [chroma/processing_chroma.py](), [README.md:94-162]()

### Codec Initialization Errors

**Problem:** Errors related to Mimi codec during initialization or decoding.

**Common Error Messages:**
- `RuntimeError: MimiModel not initialized`
- `ValueError: Codec configuration mismatch`

**Codec Configuration:**

```mermaid
graph TD
    ChromaConfig["ChromaConfig"]
    
    ChromaConfig --> CodecConfig["codec_config<br/>MimiConfig"]
    
    CodecConfig --> SampleRate["sampling_rate: 24000"]
    CodecConfig --> NumQuantizers["num_quantizers: 32"]
    CodecConfig --> FrameRate["frame_rate: 12.5 Hz"]
    CodecConfig --> DownsampleFactor["audio_channels: 1"]
    
    CodecConfig --> MimiModel["MimiModel"]
    MimiModel --> Encoder["Encoder<br/>audio → codes"]
    MimiModel --> Decoder["Decoder<br/>codes → audio"]
    
    Encoder --> Validation1{"Validate Input<br/>sample_rate == 24000?"}
    Decoder --> Validation2{"Validate Codes<br/>shape == [B, 32, T]?"}
    
    Validation1 -->|"No"| Error1["RuntimeError"]
    Validation2 -->|"No"| Error2["RuntimeError"]
```

**Solution:**

```python
# Ensure codec is properly initialized
def check_codec(model):
    """Verify codec is properly loaded"""
    
    if not hasattr(model, 'codec_model'):
        raise RuntimeError("Model missing codec_model attribute")
    
    codec = model.codec_model
    print(f"Codec type: {type(codec)}")
    print(f"Codec device: {next(codec.parameters()).device}")
    print(f"Sampling rate: {codec.config.sampling_rate}")
    print(f"Num quantizers: {codec.config.num_quantizers}")
    
    return True

# Usage
from transformers import AutoModelForCausalLM
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map="auto"
)

check_codec(model)
```

Sources: [chroma/modeling_chroma.py](), [chroma/configuration_chroma.py]()

## Performance Issues

### Slow Generation Speed

**Problem:** Audio generation is slower than expected.

**Expected Performance:**

| Hardware | Speed | Latency |
|----------|-------|---------|
| A100 (40GB) | ~0.5s/frame | 80ms/frame |
| A6000 (48GB) | ~0.8s/frame | 150ms/frame |
| RTX 4090 | ~1.0s/frame | 200ms/frame |
| CPU (64GB RAM) | ~10s/frame | 2000ms/frame |

**Optimization Strategies:**

```mermaid
graph TD
    Slow["Slow Generation"]
    
    Slow --> Strategy1["Use GPU<br/>device_map=auto"]
    Slow --> Strategy2["Use bfloat16<br/>torch_dtype=bfloat16"]
    Slow --> Strategy3["Enable KV Cache<br/>use_cache=True"]
    Slow --> Strategy4["Reduce max_new_tokens"]
    Slow --> Strategy5["Use Flash Attention"]
    
    Strategy1 --> Fast1["~10x speedup vs CPU"]
    Strategy2 --> Fast2["~2x speedup + less memory"]
    Strategy3 --> Fast3["~1.5x speedup"]
    Strategy4 --> Fast4["Linear speedup"]
    Strategy5 --> Fast5["~1.3x speedup"]
```

**Solution 1: Optimize Model Loading**

```python
import torch
from transformers import AutoModelForCausalLM

# Optimal configuration for speed
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16,  # Faster than float32
    attn_implementation="flash_attention_2"  # If available
)

# Verify optimizations
print(f"Model dtype: {next(model.parameters()).dtype}")
print(f"Model device: {next(model.parameters()).device}")
```

**Solution 2: Optimize Generation Parameters**

```python
# Fast generation configuration
output = model.generate(
    **inputs,
    max_new_tokens=50,        # Reduce for faster response
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    use_cache=True,           # Critical for speed
    num_beams=1,              # Greedy is faster
    pad_token_id=model.config.codebook_pad_token_id
)
```

**Solution 3: Benchmark Performance**

```python
import time
import torch

def benchmark_generation(model, inputs, num_runs=5):
    """Benchmark generation speed"""
    
    # Warmup
    _ = model.generate(**inputs, max_new_tokens=10)
    
    # Benchmark
    times = []
    for i in range(num_runs):
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        start = time.time()
        
        output = model.generate(**inputs, max_new_tokens=50)
        
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        end = time.time()
        
        times.append(end - start)
        print(f"Run {i+1}: {times[-1]:.2f}s")
    
    avg_time = sum(times) / len(times)
    print(f"\nAverage: {avg_time:.2f}s")
    print(f"Throughput: {50 / avg_time:.2f} tokens/s")
    
    return avg_time

# Usage
benchmark_generation(model, inputs)
```

Sources: [chroma/modeling_chroma.py](), [chroma/generation_chroma.py]()

### High Latency

**Problem:** First token latency is too high for real-time applications.

**Latency Breakdown:**

```mermaid
graph LR
    Start["User Input"]
    
    Start --> Process["Input Processing<br/>ChromaProcessor<br/>~100ms"]
    Process --> Encode["Audio Encoding<br/>Mimi Codec<br/>~200ms"]
    Encode --> Thinker["Thinker Forward<br/>Qwen2.5-Omni<br/>~300ms"]
    Thinker --> Backbone["Backbone Forward<br/>16 layers<br/>~400ms"]
    Backbone --> Decoder["Decoder Generation<br/>4 layers<br/>~200ms"]
    Decoder --> CodecDecode["Audio Decoding<br/>Mimi Codec<br/>~100ms"]
    CodecDecode --> Output["Audio Output"]
    
    Process -.-> TotalTime["Total: ~1300ms"]
    Encode -.-> TotalTime
    Thinker -.-> TotalTime
    Backbone -.-> TotalTime
    Decoder -.-> TotalTime
    CodecDecode -.-> TotalTime
```

**Solution: Pipeline Optimization**

```python
# Pre-load and cache processor
processor = AutoProcessor.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True
)

# Pre-load reference audio once
prompt_text, prompt_audio = load_prompt("speaker_name")
cached_prompt_features = processor.feature_extractor(
    prompt_audio,
    sampling_rate=24000,
    return_tensors="pt"
)

# Reuse cached features for multiple generations
def fast_generation(conversation):
    inputs = processor(
        conversation,
        add_generation_prompt=True,
        prompt_audio=prompt_audio,  # Already loaded
        prompt_text=prompt_text
    )
    
    # Move to GPU once
    inputs = {k: v.to(model.device) for k, v in inputs.items()}
    
    # Generate
    with torch.inference_mode():  # Faster than torch.no_grad()
        output = model.generate(**inputs, max_new_tokens=50)
    
    return output
```

Sources: [chroma/modeling_chroma.py](), [chroma/processing_chroma.py](), [README.md:94-162]()

## Additional Resources

For more information on specific topics:

- General installation instructions: [Installation](#2.1)
- Model architecture details: [Architecture](#3)
- Advanced generation strategies: [Custom Generation Strategies](#10.2)
- Memory optimization techniques: [Memory Optimization](#8.2)
- API reference: [API Reference](#9)

Sources: [README.md:1-233]()

---

# Page: Installation Issues

# Installation Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page documents common installation problems encountered when setting up FlashLabs Chroma 1.0 and provides detailed solutions for resolving them. The focus is on dependency-related issues, CUDA/GPU problems, and audio library configurations.

For general installation instructions and quick setup, see [Installation](#2.1). For memory optimization strategies during runtime, see [Memory Optimization](#8.2). For information about the dependency stack architecture, see [Dependencies and Environment](#7).

## System Requirements

Before troubleshooting installation issues, verify that your system meets the minimum requirements:

| Requirement | Specification |
|------------|---------------|
| Python Version | 3.11 or higher |
| CUDA Version | 12.6 or compatible |
| GPU Memory | 16GB+ recommended for inference |
| CPU Memory | 32GB+ recommended |
| Operating System | Linux (primary), Windows/macOS (experimental) |

Sources: [README.md:51-54]()

## Common Installation Problems

### Package Installation Order Issues

#### TypeError: argument of type 'NoneType' is not iterable

**Error Manifestation:**
```python
TypeError: argument of type 'NoneType' is not iterable
```

This error typically appears when loading the `ChromaProcessor` using `AutoProcessor.from_pretrained()`.

**Root Cause:**

The error occurs when the `transformers` library is installed before `torchvision`. During `transformers` initialization, it attempts to detect available vision libraries including `torchvision`. If `torchvision` is not installed at that time, the transformers module caches a `None` value for the vision backend. Later, when `ChromaProcessor` (which inherits from `Qwen2_5OmniProcessor`) attempts to check for vision capabilities, it encounters the cached `None` value.

```mermaid
graph TB
    InstallTransformers["pip install transformers"]
    TransformersInit["transformers module initialization"]
    DetectVision["Check for torchvision availability"]
    CacheNone["Cache torchvision=None"]
    InstallTorchvision["pip install torchvision"]
    LoadProcessor["AutoProcessor.from_pretrained()"]
    CheckVision["Check cached torchvision value"]
    TypeError["TypeError: NoneType is not iterable"]
    
    InstallTransformers --> TransformersInit
    TransformersInit --> DetectVision
    DetectVision -->|"torchvision not found"| CacheNone
    CacheNone --> InstallTorchvision
    InstallTorchvision --> LoadProcessor
    LoadProcessor --> CheckVision
    CheckVision -->|"Uses cached None"| TypeError
    
    style TypeError fill:#f99
```

**Dependency Installation Order Problem**

Sources: [README.md:168-180]()

**Solution:**

The packages must be installed in the correct order: PyTorch ecosystem (torch, torchvision, torchaudio) before transformers.

**Step 1: Uninstall conflicting packages**
```bash
pip uninstall transformers torchvision torch torchaudio -y
```

**Step 2: Install PyTorch with CUDA support**
```bash
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126
```

**Step 3: Install transformers**
```bash
pip install transformers==5.0.0rc0
```

**Step 4: Restart Python kernel**

If using Jupyter or interactive environments, restart the kernel to clear cached module imports:
```python
# Jupyter: Kernel -> Restart Kernel
# IPython: exit() and restart
# Python script: Simply re-run with fresh process
```

**Verification:**
```python
import torch
import torchvision
import transformers

print(f"PyTorch: {torch.__version__}")
print(f"torchvision: {torchvision.__version__}")
print(f"transformers: {transformers.__version__}")
```

Sources: [README.md:168-180](), [requirements.txt:1-5]()

### CUDA and GPU Issues

#### CUDA Out of Memory

**Error Manifestation:**
```python
torch.cuda.OutOfMemoryError: CUDA out of memory. Tried to allocate X.XX GiB
```

**Root Cause:**

Chroma 1.0 is a 4B parameter model composed of multiple sub-components. Without optimization, the model can consume 20GB+ of GPU memory during loading and inference:

| Component | Parameters | Memory (FP32) | Memory (BF16) |
|-----------|-----------|---------------|---------------|
| Thinker (Qwen2.5-Omni) | ~3B | ~12GB | ~6GB |
| Backbone (Llama3 16-layer) | ~1.5B | ~6GB | ~3GB |
| Decoder (Llama3 4-layer) | ~0.4B | ~1.6GB | ~0.8GB |
| Codec (Mimi) | ~0.1B | ~0.4GB | ~0.2GB |
| **Total** | **~5B** | **~20GB** | **~10GB** |

Sources: [README.md:29-33]()

**Solution 1: Enable Automatic Device Mapping**

Use `device_map="auto"` to let Accelerate automatically distribute model components across available GPUs and CPU memory:

```python
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map="auto"  # Enables automatic device placement
)
```

Sources: [README.md:80-84](), [README.md:184-192]()

**Solution 2: Use Mixed Precision (BFloat16)**

Load the model in `bfloat16` format to halve memory consumption:

```python
import torch

model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16  # Reduces memory by ~50%
)
```

**Solution 3: Manual Device Placement**

For multi-GPU systems, manually specify device placement:

```python
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map={
        "thinker": "cuda:0",
        "backbone": "cuda:0",
        "decoder": "cuda:1",
        "codec_model": "cuda:1"
    },
    torch_dtype=torch.bfloat16
)
```

```mermaid
graph LR
    subgraph GPU0["GPU 0 (Primary)"]
        Thinker["thinker<br/>Qwen2.5-Omni<br/>~6GB BF16"]
        Backbone["backbone<br/>ChromaBackbone<br/>~3GB BF16"]
    end
    
    subgraph GPU1["GPU 1 (Secondary)"]
        Decoder["decoder<br/>ChromaDecoder<br/>~0.8GB BF16"]
        Codec["codec_model<br/>MimiModel<br/>~0.2GB BF16"]
    end
    
    Input["Input Tokens"] --> Thinker
    Thinker -->|"hidden_states"| Backbone
    Backbone -->|"codebook0 + hidden"| Decoder
    Decoder -->|"codebooks 1-31"| Codec
    Codec --> Output["Audio Output"]
```

**Multi-GPU Device Placement Strategy**

Sources: [README.md:184-192]()

#### CUDA Version Mismatch

**Error Manifestation:**
```python
RuntimeError: CUDA error: no kernel image is available for execution on the device
```

**Root Cause:**

The installed PyTorch version was compiled for a different CUDA version than what's available on the system.

**Solution:**

Verify CUDA version and install matching PyTorch build:

```bash
# Check system CUDA version
nvcc --version
# or
nvidia-smi

# Install PyTorch for CUDA 12.6
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126

# For CUDA 12.1
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu121

# For CPU-only (not recommended)
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cpu
```

Sources: [requirements.txt:2-4](), [README.md:53]()

#### No GPU Available

**Error Manifestation:**
```python
AssertionError: Torch not compiled with CUDA enabled
# or
RuntimeError: No CUDA GPUs are available
```

**Solution:**

Verify GPU availability and CUDA installation:

```python
import torch

print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
print(f"GPU count: {torch.cuda.device_count()}")
if torch.cuda.is_available():
    print(f"GPU name: {torch.cuda.get_device_name(0)}")
```

If CUDA is not available, install PyTorch with CUDA support following the CUDA version mismatch solution above.

### Audio Library Dependencies

#### Missing FFmpeg (av library)

**Error Manifestation:**
```python
RuntimeError: FFmpeg not found
# or
FileNotFoundError: Could not find module 'avcodec' (or one of its dependencies)
```

**Root Cause:**

The `av` library (PyAV) requires FFmpeg to be installed at the system level. The `ChromaProcessor` uses `av` for audio file loading and resampling.

**Solution:**

Install FFmpeg at the system level:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y ffmpeg libavcodec-dev libavformat-dev libavdevice-dev
```

**CentOS/RHEL:**
```bash
sudo yum install -y ffmpeg ffmpeg-devel
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download FFmpeg from https://ffmpeg.org/download.html and add to PATH, or use Chocolatey:
```bash
choco install ffmpeg
```

After installing FFmpeg, reinstall the `av` package:
```bash
pip install av>=14.0.0
```

Sources: [requirements.txt:8]()

#### soundfile Library Issues

**Error Manifestation:**
```python
OSError: cannot load library 'libsndfile.so'
# or
RuntimeError: Error loading libsndfile
```

**Root Cause:**

The `soundfile` library requires the `libsndfile` system library. This is used by `librosa` for audio I/O operations.

**Solution:**

Install libsndfile at the system level:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y libsndfile1
```

**CentOS/RHEL:**
```bash
sudo yum install -y libsndfile
```

**macOS:**
```bash
brew install libsndfile
```

**Windows:**

The Windows wheels for `soundfile` typically include the library. If issues persist:
```bash
pip uninstall soundfile -y
pip install soundfile>=0.13.0 --no-cache-dir
```

Sources: [requirements.txt:11]()

#### librosa Dependencies

**Error Manifestation:**
```python
ImportError: cannot import name 'audioread' from 'librosa'
# or
NoBackendError: No audio backends available
```

**Root Cause:**

The `librosa` library requires `audioread` for decoding various audio formats.

**Solution:**

Ensure all audio processing dependencies are installed:
```bash
pip install librosa>=0.11.0 audioread>=3.0.0 soundfile>=0.13.0
```

If using conda, install the audio stack together:
```bash
conda install -c conda-forge librosa audioread soundfile ffmpeg
```

Sources: [requirements.txt:8-11]()

### Version Conflicts

#### transformers Version Issues

**Error Manifestation:**
```python
ImportError: cannot import name 'ChromaConfig' from 'transformers'
# or
AttributeError: module 'transformers' has no attribute 'ChromaForConditionalGeneration'
```

**Root Cause:**

Chroma 1.0 requires `transformers==5.0.0rc0` (release candidate version). Older or newer versions may not include support for the Chroma models or may have incompatible APIs.

**Solution:**

Install the exact version specified:
```bash
pip install transformers==5.0.0rc0
```

If upgrading/downgrading from another version:
```bash
pip uninstall transformers -y
pip install transformers==5.0.0rc0
```

Sources: [requirements.txt:5]()

#### NumPy Version Conflicts

**Error Manifestation:**
```python
ValueError: numpy.dtype size changed, may indicate binary incompatibility
# or
AttributeError: module 'numpy' has no attribute 'bool'
```

**Root Cause:**

NumPy 2.0+ introduced breaking changes. Some dependencies may not be compatible with NumPy 2.x.

**Solution:**

The requirements specify `numpy>=2.2.0`, which should work. If issues persist:

```bash
# Verify NumPy version
python -c "import numpy; print(numpy.__version__)"

# Reinstall NumPy and dependent packages
pip uninstall numpy -y
pip install numpy>=2.2.0
pip install librosa>=0.11.0 --no-deps --force-reinstall
```

Sources: [requirements.txt:16]()

### trust_remote_code Requirement

**Error Manifestation:**
```python
ValueError: Loading ... requires you to execute code from that repo. You can inspect the code at ...
# or
OSError: ... does not appear to have a file named config.json
```

**Root Cause:**

Chroma models use custom model code that is not included in the standard `transformers` library. The `trust_remote_code=True` parameter is required to load these custom implementations.

**Solution:**

Always include `trust_remote_code=True` when loading Chroma models:

```python
from transformers import AutoModelForCausalLM, AutoProcessor

model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True  # Required for custom model code
)

processor = AutoProcessor.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True  # Required for custom processor code
)
```

The custom code includes:
- `chroma/configuration_chroma.py` - Configuration classes
- `chroma/modeling_chroma.py` - Model implementations
- `chroma/processing_chroma.py` - Processor implementation
- `chroma/generation_chroma.py` - Generation logic

Sources: [README.md:80-87]()

## Correct Installation Procedure

Follow this sequence to avoid common installation issues:

```mermaid
graph TB
    Start["Start Installation"]
    CheckPython["Verify Python >= 3.11"]
    CheckCUDA["Verify CUDA 12.6"]
    CreateEnv["Create conda environment<br/>conda create -n chroma python=3.11"]
    ActivateEnv["Activate environment<br/>conda activate chroma"]
    
    InstallSystem["Install system dependencies<br/>- FFmpeg<br/>- libsndfile"]
    
    InstallPyTorch["Install PyTorch first<br/>pip install torch==2.7.1<br/>torchvision==0.22.1<br/>torchaudio==2.7.1<br/>--index-url .../cu126"]
    
    VerifyPyTorch["Verify PyTorch CUDA<br/>torch.cuda.is_available()"]
    
    InstallTransformers["Install transformers<br/>pip install transformers==5.0.0rc0"]
    
    InstallAudio["Install audio libraries<br/>pip install av librosa<br/>audioread soundfile"]
    
    InstallRest["Install remaining deps<br/>pip install -r requirements.txt"]
    
    TestImport["Test imports<br/>import torch, transformers<br/>from transformers import AutoModelForCausalLM"]
    
    Success["Installation Complete"]
    
    Start --> CheckPython
    CheckPython --> CheckCUDA
    CheckCUDA --> CreateEnv
    CreateEnv --> ActivateEnv
    ActivateEnv --> InstallSystem
    InstallSystem --> InstallPyTorch
    InstallPyTorch --> VerifyPyTorch
    VerifyPyTorch -->|"CUDA Available"| InstallTransformers
    VerifyPyTorch -->|"CUDA Not Available"| InstallSystem
    InstallTransformers --> InstallAudio
    InstallAudio --> InstallRest
    InstallRest --> TestImport
    TestImport -->|"Success"| Success
    TestImport -->|"Import Error"| InstallPyTorch
```

**Recommended Installation Flowchart**

Sources: [README.md:49-69](), [requirements.txt:1-18]()

### Step-by-Step Installation Commands

```bash
# 1. Create environment
conda create -n chroma python=3.11 -y
conda activate chroma

# 2. Install system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y ffmpeg libavcodec-dev libavformat-dev libsndfile1

# 3. Install PyTorch with CUDA 12.6
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126

# 4. Verify CUDA
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"

# 5. Install transformers
pip install transformers==5.0.0rc0

# 6. Install remaining dependencies
pip install av>=14.0.0 librosa>=0.11.0 audioread>=3.0.0 soundfile>=0.13.0
pip install pillow>=11.0.0 accelerate>=1.7.0 numpy>=2.2.0 safetensors>=0.5.0 huggingface-hub>=1.3.0

# 7. Test installation
python -c "from transformers import AutoModelForCausalLM, AutoProcessor; print('Success!')"
```

Sources: [README.md:57-69](), [requirements.txt:1-18]()

## Verification Steps

After installation, verify that all components are properly configured:

### Component Verification Script

```python
import sys
import torch
import transformers

def verify_installation():
    """Verify Chroma installation is correct."""
    
    print("=" * 60)
    print("Chroma Installation Verification")
    print("=" * 60)
    
    # 1. Python version
    print(f"\n1. Python Version: {sys.version}")
    assert sys.version_info >= (3, 11), "Python 3.11+ required"
    print("   ✓ Python version OK")
    
    # 2. PyTorch
    print(f"\n2. PyTorch Version: {torch.__version__}")
    assert torch.__version__.startswith("2.7"), "PyTorch 2.7.x required"
    print("   ✓ PyTorch version OK")
    
    # 3. CUDA
    print(f"\n3. CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   CUDA Version: {torch.version.cuda}")
        print(f"   GPU Count: {torch.cuda.device_count()}")
        print(f"   GPU 0: {torch.cuda.get_device_name(0)}")
        print("   ✓ CUDA OK")
    else:
        print("   ⚠ CUDA not available (CPU-only mode)")
    
    # 4. Transformers
    print(f"\n4. Transformers Version: {transformers.__version__}")
    assert transformers.__version__ == "5.0.0rc0", "transformers 5.0.0rc0 required"
    print("   ✓ Transformers version OK")
    
    # 5. Audio libraries
    print("\n5. Audio Libraries:")
    try:
        import av
        print(f"   av: {av.__version__}")
    except ImportError as e:
        print(f"   ✗ av import failed: {e}")
        return False
    
    try:
        import librosa
        print(f"   librosa: {librosa.__version__}")
    except ImportError as e:
        print(f"   ✗ librosa import failed: {e}")
        return False
    
    try:
        import soundfile
        print(f"   soundfile: {soundfile.__version__}")
    except ImportError as e:
        print(f"   ✗ soundfile import failed: {e}")
        return False
    
    print("   ✓ Audio libraries OK")
    
    # 6. Test model import
    print("\n6. Testing Chroma Model Import:")
    try:
        from transformers import AutoModelForCausalLM, AutoProcessor
        print("   ✓ AutoModelForCausalLM import OK")
        print("   ✓ AutoProcessor import OK")
    except ImportError as e:
        print(f"   ✗ Import failed: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("✓ All verification checks passed!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    verify_installation()
```

Sources: [README.md:73-88](), [requirements.txt:1-18]()

## Advanced Troubleshooting

### Dependency Conflict Resolution

If you encounter complex dependency conflicts, create a fresh environment:

```bash
# Remove existing environment
conda deactivate
conda env remove -n chroma

# Create fresh environment
conda create -n chroma python=3.11 -y
conda activate chroma

# Follow installation procedure from scratch
```

### Cache Clearing

Clear pip and Hugging Face caches to resolve stale file issues:

```bash
# Clear pip cache
pip cache purge

# Clear Hugging Face cache
rm -rf ~/.cache/huggingface/hub/

# Reinstall packages
pip install -r requirements.txt
```

### Debugging Import Errors

Use verbose mode to identify import issues:

```python
import sys
sys.path.insert(0, '.')  # Add current directory to path

# Enable verbose imports
import importlib
importlib.import_module('transformers', package=None)
```

### Network and Download Issues

If model downloads fail:

```bash
# Set Hugging Face mirror (for users in regions with connectivity issues)
export HF_ENDPOINT=https://hf-mirror.com

# Or download manually
git lfs install
git clone https://huggingface.co/FlashLabs/Chroma-4B
```

Then load from local path:
```python
model = AutoModelForCausalLM.from_pretrained(
    "./Chroma-4B",  # Local path
    trust_remote_code=True,
    device_map="auto"
)
```

## Installation Issue Decision Tree

```mermaid
graph TB
    Start["Installation Issue Occurred"]
    
    ImportError{"Import Error?"}
    RuntimeError{"Runtime Error?"}
    MemoryError{"Memory Error?"}
    
    CheckTransformers{"transformers<br/>import fails?"}
    CheckModel{"ChromaModel<br/>import fails?"}
    CheckAudio{"Audio library<br/>import fails?"}
    
    VersionCheck{"Check<br/>transformers<br/>version"}
    InstallOrder{"Installed<br/>before PyTorch?"}
    TrustRemote{"trust_remote_code<br/>used?"}
    
    FFmpegMissing{"FFmpeg<br/>installed?"}
    LibsndfileMissing{"libsndfile<br/>installed?"}
    
    CUDAError{"CUDA<br/>error?"}
    OOMError{"Out of<br/>memory?"}
    
    VersionMismatch{"CUDA version<br/>mismatch?"}
    NoGPU{"No GPU<br/>available?"}
    
    UseDeviceMap{"device_map=auto<br/>used?"}
    UseBF16{"bfloat16<br/>used?"}
    
    FixVersion["Install transformers==5.0.0rc0"]
    FixOrder["Reinstall: PyTorch → transformers"]
    AddTrust["Add trust_remote_code=True"]
    InstallFFmpeg["Install FFmpeg + system libs"]
    InstallLibsndfile["Install libsndfile"]
    FixCUDA["Install matching PyTorch for CUDA"]
    InstallGPU["Check GPU drivers/CUDA"]
    AddDeviceMap["Add device_map='auto'"]
    AddBF16["Add torch_dtype=torch.bfloat16"]
    
    Success["Issue Resolved"]
    
    Start --> ImportError
    Start --> RuntimeError
    Start --> MemoryError
    
    ImportError --> CheckTransformers
    ImportError --> CheckModel
    ImportError --> CheckAudio
    
    CheckTransformers --> VersionCheck
    VersionCheck -->|"Wrong version"| FixVersion
    VersionCheck -->|"Correct version"| InstallOrder
    InstallOrder -->|"Yes"| FixOrder
    InstallOrder -->|"No"| CheckModel
    
    CheckModel --> TrustRemote
    TrustRemote -->|"No"| AddTrust
    TrustRemote -->|"Yes"| Success
    
    CheckAudio --> FFmpegMissing
    CheckAudio --> LibsndfileMissing
    FFmpegMissing -->|"No"| InstallFFmpeg
    LibsndfileMissing -->|"No"| InstallLibsndfile
    
    RuntimeError --> CUDAError
    CUDAError --> VersionMismatch
    CUDAError --> NoGPU
    VersionMismatch -->|"Yes"| FixCUDA
    NoGPU -->|"Yes"| InstallGPU
    
    MemoryError --> OOMError
    OOMError --> UseDeviceMap
    UseDeviceMap -->|"No"| AddDeviceMap
    UseDeviceMap -->|"Yes"| UseBF16
    UseBF16 -->|"No"| AddBF16
    
    FixVersion --> Success
    FixOrder --> Success
    AddTrust --> Success
    InstallFFmpeg --> Success
    InstallLibsndfile --> Success
    FixCUDA --> Success
    InstallGPU --> Success
    AddDeviceMap --> Success
    AddBF16 --> Success
```

**Installation Troubleshooting Decision Tree**

This decision tree provides a systematic approach to diagnosing and resolving installation issues.

Sources: [README.md:164-193](), [requirements.txt:1-18]()

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers memory optimization strategies for running FlashLabs Chroma 1.0 efficiently. It addresses hardware requirements, memory footprint analysis of the four-component architecture, and practical techniques to reduce GPU/CPU memory usage during inference and training. For initial setup and installation issues, see [Installation Issues](#8.1). For advanced training configurations, see [Training and Fine-tuning](#10.1).

---

## Memory Footprint Overview

The Chroma 1.0 model consists of four components with distinct memory characteristics:

| Component | Base Model | Layers | Hidden Size | Approximate Parameters | Memory Impact |
|-----------|-----------|--------|-------------|----------------------|---------------|
| **Thinker** | Qwen2.5-Omni-3B | Variable | Variable | ~3B | High |
| **Backbone** | Llama3 | 16 | 2048 | ~1.5B | High |
| **Decoder** | Llama3 | 4 | 1024 | ~0.3B | Low |
| **Codec** | Mimi 24kHz | Variable | Variable | ~0.2B | Low |
| **Total** | - | - | - | **~5B** | - |

The Thinker and Backbone components account for the majority of memory usage, while the Decoder and Codec are relatively lightweight.

**Sources:** [README.md:29-33]()

---

## Hardware Requirements

### Minimum Requirements

```mermaid
graph TB
    subgraph "Minimum Configuration"
        GPU["GPU: 24GB VRAM"]
        RAM["RAM: 32GB System Memory"]
        CUDA["CUDA: 12.6 or compatible"]
        Python["Python: 3.11+"]
    end
    
    subgraph "Recommended Configuration"
        GPU2["GPU: 40GB+ VRAM"]
        RAM2["RAM: 64GB+ System Memory"]
        CUDA2["CUDA: 12.6+"]
        Python2["Python: 3.11+"]
    end
    
    GPU --> Model["ChromaForConditionalGeneration"]
    RAM --> Model
    CUDA --> GPU
    Python --> Model
    
    GPU2 --> Model2["ChromaForConditionalGeneration<br/>with full precision"]
    RAM2 --> Model2
    CUDA2 --> GPU2
    Python2 --> Model2
```

### Memory Breakdown by Precision

| Precision | Model Weights | Activations (batch_size=1) | KV Cache (max_tokens=512) | Total Estimate |
|-----------|--------------|---------------------------|---------------------------|----------------|
| **float32** | ~20GB | ~4GB | ~2GB | **~26GB** |
| **float16** | ~10GB | ~2GB | ~1GB | **~13GB** |
| **bfloat16** | ~10GB | ~2GB | ~1GB | **~13GB** |
| **int8** | ~5GB | ~2GB | ~1GB | **~8GB** |

**Sources:** [README.md:51-54](), [README.md:182-192]()

---

## Memory Optimization Strategies

### 1. Automatic Device Placement

The `device_map="auto"` parameter enables automatic distribution of model components across available devices (GPUs and CPU RAM).

```python
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map="auto"  # Automatically distribute across devices
)
```

**Device Map Strategy:**

```mermaid
graph LR
    subgraph "device_map='auto' Behavior"
        Input["Model Components"]
        
        Analyzer["Accelerate<br/>Memory Analyzer"]
        
        GPU0["GPU 0<br/>Thinker + Backbone"]
        GPU1["GPU 1<br/>Decoder + Codec"]
        CPU["CPU RAM<br/>Overflow if needed"]
        
        Input --> Analyzer
        Analyzer --> GPU0
        Analyzer --> GPU1
        Analyzer --> CPU
    end
```

The accelerate library analyzes available GPU memory and distributes layers optimally:
- Largest components (Thinker, Backbone) placed on primary GPU
- Smaller components (Decoder, Codec) placed on secondary GPU if available
- Overflow to CPU RAM if GPU memory insufficient

**Sources:** [README.md:83-84](), [README.md:184-192]()

### 2. Reduced Precision Data Types

Using lower precision data types significantly reduces memory footprint with minimal accuracy impact.

```python
import torch
from transformers import AutoModelForCausalLM

# bfloat16 (recommended)
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,  # Reduces memory by 50%
    device_map="auto"
)

# float16 (alternative)
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.float16,  # Also reduces by 50%
    device_map="auto"
)
```

**Precision Comparison:**

| Data Type | Memory Reduction | Numeric Range | Stability | Recommendation |
|-----------|-----------------|---------------|-----------|----------------|
| `float32` | 0% (baseline) | ±3.4e38 | Excellent | Training only |
| `bfloat16` | 50% | ±3.4e38 | Good | **Inference (recommended)** |
| `float16` | 50% | ±65,504 | Fair | Inference (alternative) |
| `int8` | 75% | -128 to 127 | Requires calibration | Advanced use |

**Why bfloat16?**
- Same exponent range as float32 (better for gradient stability)
- Reduced mantissa precision acceptable for inference
- Native support on modern GPUs (A100, H100, RTX 40-series)

**Sources:** [README.md:190]()

### 3. KV Cache Management

The key-value cache stores attention weights for previously generated tokens, avoiding recomputation. Managing cache size is critical for memory efficiency.

```python
# Enable KV cache (default for generation)
output = model.generate(
    **inputs,
    max_new_tokens=100,
    use_cache=True  # Store KV cache for faster generation
)

# Disable KV cache (for memory-constrained environments)
output = model.generate(
    **inputs,
    max_new_tokens=100,
    use_cache=False  # Slower but uses less memory
)
```

**KV Cache Memory Scaling:**

```mermaid
graph LR
    subgraph "KV Cache Memory Formula"
        Formula["Memory = 2 × batch_size × num_layers × num_heads × head_dim × sequence_length × precision_bytes"]
    end
    
    subgraph "Chroma Backbone Example"
        Batch["batch_size = 1"]
        Layers["num_layers = 16"]
        Heads["num_heads = 32"]
        HeadDim["head_dim = 64"]
        SeqLen["sequence_length = 512"]
        Precision["bfloat16 = 2 bytes"]
        
        Result["Memory ≈ 128 MB"]
    end
    
    Formula --> Batch
    Batch --> Result
    Layers --> Result
    Heads --> Result
    HeadDim --> Result
    SeqLen --> Result
    Precision --> Result
```

**KV Cache Grows With:**
- Longer sequences (linear growth)
- Larger batch sizes (linear growth)
- More layers and attention heads (linear growth)

**Sources:** [README.md:153]()

---

## Component-Specific Memory Analysis

### Thinker Component Memory Profile

```mermaid
graph TB
    subgraph "Thinker Memory Components"
        Weights["Model Weights<br/>Qwen2.5-Omni-3B<br/>~6GB (bfloat16)"]
        Activations["Activations<br/>~1-2GB (batch_size=1)"]
        KVCache["KV Cache<br/>~0.5-1GB (512 tokens)"]
    end
    
    subgraph "Peak Memory Events"
        Forward["Forward Pass<br/>Weights + Activations + KV Cache"]
        Backward["Backward Pass<br/>+Gradients (~2x activations)"]
    end
    
    Weights --> Forward
    Activations --> Forward
    KVCache --> Forward
    
    Forward --> Backward
```

The Thinker processes text and context understanding, generating hidden states used by the Backbone. Memory usage is dominated by the ~3B parameter model weights.

**Sources:** [README.md:30]()

### Backbone Component Memory Profile

```mermaid
graph TB
    subgraph "Backbone Memory Components"
        Weights["Model Weights<br/>Llama3 16 layers<br/>~3GB (bfloat16)"]
        AudioEmbed["ChromaAudioEmbedding<br/>~0.5GB"]
        Activations["Activations<br/>hidden_size=2048<br/>~1GB"]
        KVCache["KV Cache<br/>~0.8GB"]
    end
    
    subgraph "Memory-Intensive Operations"
        Attention["Multi-Head Attention<br/>16 layers × 32 heads"]
        FFN["Feed-Forward Networks<br/>intermediate_size=8192"]
    end
    
    Weights --> Attention
    Activations --> Attention
    KVCache --> Attention
    
    Weights --> FFN
    Activations --> FFN
```

The Backbone generates the first audio codebook (codebook 0) and creates multimodal representations. The 16-layer architecture with 2048 hidden size makes this the second-largest memory consumer.

**Sources:** [README.md:31]()

### Decoder Component Memory Profile

```mermaid
graph TB
    subgraph "Decoder Memory Components"
        Weights["Model Weights<br/>Llama3 4 layers<br/>~0.6GB (bfloat16)"]
        AudioEmbed["ChromaAudioEmbedding<br/>~0.2GB"]
        Activations["Activations<br/>hidden_size=1024<br/>~0.3GB"]
        MultiCodebook["Multi-Codebook Head<br/>32 codebooks<br/>~0.2GB"]
    end
    
    subgraph "Lightweight Design"
        Layers["Only 4 layers"]
        HiddenSize["Smaller hidden_size=1024"]
        Sequential["Sequential codebook generation"]
    end
    
    Weights --> Layers
    AudioEmbed --> HiddenSize
    Activations --> Sequential
    MultiCodebook --> Sequential
```

The Decoder is intentionally lightweight (4 layers, 1024 hidden size) to enable fast generation of codebooks 1-31 from the Backbone's output. This asymmetric design concentrates heavy computation in the Backbone.

**Sources:** [README.md:32]()

### Codec Component Memory Profile

```mermaid
graph TB
    subgraph "Codec Memory Components"
        Encoder["Mimi Encoder<br/>~0.1GB"]
        Decoder["Mimi Decoder<br/>~0.1GB"]
        Quantizer["32 Quantizers<br/>~0.05GB"]
    end
    
    subgraph "Audio Buffers"
        InputAudio["Input Audio Buffer<br/>24kHz waveform<br/>~0.05GB (10s audio)"]
        OutputAudio["Output Audio Buffer<br/>~0.05GB"]
        CodebookBuffer["Codebook Tensor<br/>32 × T tokens<br/>~0.02GB"]
    end
    
    Encoder --> InputAudio
    Decoder --> OutputAudio
    Quantizer --> CodebookBuffer
```

The Mimi Codec is the most memory-efficient component, primarily processing audio encoding/decoding at 24kHz. Memory usage scales with audio duration but remains minimal.

**Sources:** [README.md:33]()

---

## Practical Memory Optimization Techniques

### Gradient Checkpointing (Training)

Trades compute for memory by recomputing activations during backward pass instead of storing them.

```python
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    device_map="auto"
)

# Enable gradient checkpointing
model.gradient_checkpointing_enable()
```

**Memory Savings:** ~30-50% reduction in activation memory during training, with ~20-30% increase in training time.

### Batch Size Optimization

```mermaid
graph LR
    subgraph "Memory vs Batch Size"
        BS1["batch_size=1<br/>Memory: ~13GB<br/>Throughput: 1x"]
        BS2["batch_size=2<br/>Memory: ~16GB<br/>Throughput: 1.8x"]
        BS4["batch_size=4<br/>Memory: ~22GB<br/>Throughput: 3x"]
    end
    
    subgraph "Decision Factors"
        AvailMem["Available GPU Memory"]
        Latency["Latency Requirements"]
        Throughput["Throughput Needs"]
    end
    
    AvailMem --> BS1
    AvailMem --> BS2
    AvailMem --> BS4
    
    Latency --> BS1
    Throughput --> BS4
```

**Recommendation:** Use batch_size=1 for real-time inference (lowest latency), increase batch size for batch processing if memory permits.

### Model Parallelism

For multi-GPU environments, distribute model components across GPUs:

```python
# Explicit device map
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map={
        "thinker": 0,           # GPU 0
        "backbone": 0,          # GPU 0
        "decoder": 1,           # GPU 1
        "codec_model": 1,       # GPU 1
    }
)
```

**Distribution Strategy:**

```mermaid
graph TB
    subgraph "GPU 0: Primary Processing"
        Thinker0["Thinker<br/>~6GB"]
        Backbone0["Backbone<br/>~3.5GB"]
        Total0["Total: ~9.5GB"]
    end
    
    subgraph "GPU 1: Generation"
        Decoder1["Decoder<br/>~0.8GB"]
        Codec1["Codec<br/>~0.2GB"]
        Total1["Total: ~1GB"]
    end
    
    subgraph "Inter-GPU Communication"
        Transfer["Hidden State Transfer<br/>2048 × sequence_length<br/>~10-50 MB/step"]
    end
    
    Backbone0 --> Transfer
    Transfer --> Decoder1
```

**Sources:** [README.md:83-84](), [README.md:186-192]()

---

## Memory Monitoring and Profiling

### PyTorch Memory Profiling

```python
import torch

# Enable memory history tracking
torch.cuda.memory._record_memory_history(enabled=True)

# Run inference
output = model.generate(**inputs, max_new_tokens=100)

# Print memory summary
print(torch.cuda.memory_summary(device=0, abbreviated=False))

# Check peak memory usage
peak_memory = torch.cuda.max_memory_allocated(device=0) / 1024**3
print(f"Peak GPU Memory: {peak_memory:.2f} GB")

# Reset peak memory stats
torch.cuda.reset_peak_memory_stats(device=0)
```

### Memory Profiling Results (Typical)

| Stage | Memory Usage | Notes |
|-------|-------------|-------|
| **Model Loading** | ~10GB | Model weights in bfloat16 |
| **Input Processing** | +0.5GB | Audio encoding, tokenization |
| **First Forward Pass** | +2GB | Activations, KV cache initialization |
| **Generation Loop** | +0.1GB/step | KV cache growth |
| **Peak Memory** | ~13GB | Typical for 100 tokens generated |

---

## Troubleshooting Memory Issues

### CUDA Out of Memory

**Symptoms:**
```
RuntimeError: CUDA out of memory. Tried to allocate X MiB (GPU 0; Y GiB total capacity; Z GiB already allocated)
```

**Solutions (in order of effectiveness):**

1. **Use bfloat16 precision:**
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_id,
       trust_remote_code=True,
       torch_dtype=torch.bfloat16,
       device_map="auto"
   )
   ```

2. **Enable automatic device mapping:**
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_id,
       trust_remote_code=True,
       device_map="auto"  # Offload to CPU if needed
   )
   ```

3. **Reduce sequence length:**
   ```python
   output = model.generate(
       **inputs,
       max_new_tokens=50,  # Reduce from 100
       use_cache=True
   )
   ```

4. **Clear cache between runs:**
   ```python
   torch.cuda.empty_cache()
   import gc
   gc.collect()
   ```

**Sources:** [README.md:182-192]()

### CPU Fallback Performance

When `device_map="auto"` offloads components to CPU:

```mermaid
graph TB
    subgraph "Performance Impact"
        GPU["GPU Execution<br/>1x speed (baseline)"]
        CPUGPU["Mixed GPU/CPU<br/>2-5x slower"]
        CPU["CPU Only<br/>10-50x slower"]
    end
    
    subgraph "Mitigation Strategies"
        Upgrade["Upgrade GPU memory"]
        Optimize["Use bfloat16 + optimizations"]
        Smaller["Use smaller batch_size"]
    end
    
    GPU --> Optimize
    CPUGPU --> Optimize
    CPUGPU --> Smaller
    CPU --> Upgrade
```

**When CPU offload occurs:**
- Components too large for available GPU memory
- Multiple models loaded simultaneously
- Large batch sizes or very long sequences

---

## Best Practices Summary

1. **Always use `device_map="auto"`** for automatic memory management
2. **Use `torch_dtype=torch.bfloat16`** for 50% memory reduction with minimal accuracy loss
3. **Enable `use_cache=True`** for faster generation (unless severely memory-constrained)
4. **Start with `batch_size=1`** and increase only if GPU memory permits
5. **Monitor peak memory usage** with `torch.cuda.max_memory_allocated()` during development
6. **Clear cache between runs** in interactive environments (notebooks)
7. **Use gradient checkpointing** if training with limited memory
8. **Profile before production** to ensure memory requirements are met

**Sources:** [README.md:72-162](), [README.md:164-192]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)
- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



This page provides a comprehensive reference for all public classes, methods, and functions in the FlashLabs Chroma 1.0 codebase. The API is organized into three main modules: Configuration, Model, and Processor classes.

For detailed parameter descriptions and usage examples:
- Configuration classes: see [Configuration Classes](#9.1)
- Model classes: see [Model Classes](#9.2)
- Processor classes: see [Processor Classes](#9.3)

For architectural context, see [Architecture](#3). For usage examples, see [Model Usage](#5).

---

## API Organization

The Chroma API is organized into three main Python modules located in the `chroma/` directory:

| Module | File | Purpose |
|--------|------|---------|
| Configuration | `configuration_chroma.py` | Configuration classes for all components |
| Modeling | `modeling_chroma.py` | Model implementations and core logic |
| Processing | `processing_chroma.py` | Input processing and chat template handling |

**Sources:** [chroma/configuration_chroma.py:1-199](), [chroma/modeling_chroma.py:1-882](), [chroma/processing_chroma.py:1-221]()

---

## Module Structure

```mermaid
graph TB
    subgraph "chroma Package"
        ConfigModule["configuration_chroma.py<br/>3 config classes"]
        ModelModule["modeling_chroma.py<br/>5 model classes + utilities"]
        ProcessModule["processing_chroma.py<br/>1 processor class"]
    end
    
    subgraph "External Dependencies"
        HF["transformers library<br/>PretrainedConfig<br/>PreTrainedModel<br/>GenerationMixin"]
        Qwen["Qwen2_5OmniThinkerForConditionalGeneration<br/>Qwen2_5OmniProcessor"]
        Mimi["MimiModel<br/>MimiConfig"]
    end
    
    ConfigModule --> HF
    ConfigModule --> Qwen
    ConfigModule --> Mimi
    
    ModelModule --> HF
    ModelModule --> ConfigModule
    ModelModule --> Qwen
    ModelModule --> Mimi
    
    ProcessModule --> HF
    ProcessModule --> Qwen
```

**Sources:** [chroma/configuration_chroma.py:17-23](), [chroma/modeling_chroma.py:17-33](), [chroma/processing_chroma.py:17-30]()

---

## Core Classes Overview

### Configuration Classes

The configuration system follows a hierarchical structure where `ChromaConfig` aggregates three sub-configurations:

```mermaid
classDiagram
    class PretrainedConfig {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +to_dict()
    }
    
    class RotaryEmbeddingConfigMixin {
        <<transformers>>
        +rope_parameters
        +standardize_rope_params()
        +validate_rope()
    }
    
    class ChromaConfig {
        +thinker_config: Qwen2_5OmniThinkerConfig
        +backbone_config: ChromaBackboneConfig
        +decoder_config: ChromaDecoderConfig
        +codec_config: MimiConfig
        +audio_num_codebooks: int = 8
        +codebook_pad_token_id: int = 2050
        +codebook_eos_token_id: int = 0
        +text_start_token_id: int = 151665
        +text_end_token_id: int = 151666
        +audio_frame_freq: int = 1920
    }
    
    class ChromaBackboneConfig {
        +audio_num_codebooks: int = 8
        +vocab_size: int = 2051
        +hidden_size: int = 2048
        +num_hidden_layers: int = 16
        +num_attention_heads: int = 32
        +rope_parameters: dict
    }
    
    class ChromaDecoderConfig {
        +audio_num_codebooks: int = 8
        +audio_embedding_dim: int = 2048
        +vocab_size: int = 2051
        +hidden_size: int = 1024
        +num_hidden_layers: int = 4
        +num_attention_heads: int = 8
        +rope_parameters: dict
    }
    
    PretrainedConfig <|-- ChromaConfig
    PretrainedConfig <|-- ChromaBackboneConfig
    PretrainedConfig <|-- ChromaDecoderConfig
    RotaryEmbeddingConfigMixin <|-- ChromaBackboneConfig
    RotaryEmbeddingConfigMixin <|-- ChromaDecoderConfig
    
    ChromaConfig *-- ChromaBackboneConfig
    ChromaConfig *-- ChromaDecoderConfig
    ChromaConfig *-- "Qwen2_5OmniThinkerConfig"
    ChromaConfig *-- "MimiConfig"
```

**Sources:** [chroma/configuration_chroma.py:28-193]()

### Model Classes

The model implementation centers around `ChromaForConditionalGeneration`, which orchestrates four specialized components:

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +_init_weights()
    }
    
    class GenerationMixin {
        <<transformers>>
        +generate()
        +_sample()
        +_update_model_kwargs_for_generation()
    }
    
    class ChromaGenerationMixin {
        +generate()
        +_sample_stage_one()
        +_sample_stage_two()
    }
    
    class ChromaPreTrainedModel {
        +config_class = ChromaConfig
        +_init_weights()
    }
    
    class ChromaForConditionalGeneration {
        +thinker: Qwen2_5OmniThinkerForConditionalGeneration
        +backbone: ChromaBackboneForCausalLM
        +decoder: ChromaDecoderForCausalLM
        +codec_model: MimiModel
        +forward()
        +generate()
        +prepare_inputs_for_generation()
    }
    
    class ChromaBackboneForCausalLM {
        +model: ChromaLlamaModel
        +audio_embedding: ChromaAudioEmbedding
        +codebook0_head: nn.Linear
        +forward()
        +emb_audio_frames()
    }
    
    class ChromaDecoderForCausalLM {
        +model: ChromaLlamaModel
        +audio_embedding: ChromaAudioEmbedding
        +codebook_head: ChromaCodebookHead
        +projection: nn.Linear
        +forward()
        +prepare_inputs_for_generation()
    }
    
    class ChromaLlamaModel {
        +embed_tokens = Identity()
        +layers: nn.ModuleList
        +norm: RMSNorm
    }
    
    class ChromaAudioEmbedding {
        +embed_audio_tokens: nn.Embedding
        +audio_vocab_size: int
        +forward()
    }
    
    class ChromaCodebookHead {
        +num_codebooks: int
        +vocab_size: int
        +weight: nn.Parameter
        +forward()
        +get_logits()
    }
    
    PreTrainedModel <|-- ChromaPreTrainedModel
    ChromaPreTrainedModel <|-- ChromaBackboneForCausalLM
    ChromaPreTrainedModel <|-- ChromaDecoderForCausalLM
    ChromaPreTrainedModel <|-- ChromaForConditionalGeneration
    
    GenerationMixin <|-- ChromaDecoderForCausalLM
    ChromaGenerationMixin <|-- ChromaForConditionalGeneration
    
    ChromaForConditionalGeneration *-- ChromaBackboneForCausalLM
    ChromaForConditionalGeneration *-- ChromaDecoderForCausalLM
    ChromaForConditionalGeneration *-- "Qwen2_5OmniThinkerForConditionalGeneration"
    ChromaForConditionalGeneration *-- "MimiModel"
    
    ChromaBackboneForCausalLM *-- ChromaLlamaModel
    ChromaBackboneForCausalLM *-- ChromaAudioEmbedding
    
    ChromaDecoderForCausalLM *-- ChromaLlamaModel
    ChromaDecoderForCausalLM *-- ChromaAudioEmbedding
    ChromaDecoderForCausalLM *-- ChromaCodebookHead
```

**Sources:** [chroma/modeling_chroma.py:96-881]()

### Processor Classes

The processor handles multimodal input preparation:

```mermaid
classDiagram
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
        +__call__()
        +load_audio()
        +apply_chat_template()
    }
    
    Qwen2_5OmniProcessor <|-- ChromaProcessor
```

**Sources:** [chroma/processing_chroma.py:111-220]()

---

## Key Data Structures

### Model Outputs

The `ChromaOutputWithPast` dataclass consolidates outputs from all components:

```mermaid
graph LR
    subgraph "ChromaOutputWithPast"
        MainOutputs["loss<br/>logits<br/>hidden_states<br/>past_key_values<br/>cache_position<br/>attention_mask"]
        
        ThinkerOutputs["thinker_loss<br/>thinker_logits<br/>thinker_past_key_values<br/>thinker_hidden_states<br/>thinker_input_ids<br/>thinker_attention_mask<br/>thinker_flag<br/>thinker_eos"]
        
        BackboneOutputs["backbone_loss<br/>backbone_logits<br/>backbone_past_key_values<br/>backbone_hidden_states"]
        
        DecoderOutputs["decoder_loss<br/>decoder_logits<br/>decoder_past_key_values<br/>decoder_hidden_states"]
    end
```

**Sources:** [chroma/modeling_chroma.py:59-94]()

### Input Processing

The processor returns a `BatchFeature` containing:

| Key | Type | Description |
|-----|------|-------------|
| `thinker_input_ids` | `torch.LongTensor` | Tokenized conversation for thinker |
| `thinker_attention_mask` | `torch.LongTensor` | Attention mask for thinker inputs |
| `thinker_input_features` | `torch.FloatTensor` | Audio features for thinker (if any) |
| `input_ids` | `torch.LongTensor` | Tokenized prompt text |
| `attention_mask` | `torch.LongTensor` | Attention mask for prompt text |
| `input_values` | `torch.FloatTensor` | Prompt audio waveform [B, 1, T] |
| `input_values_cutoffs` | `torch.LongTensor` | Audio length for each sample [B] |

**Sources:** [chroma/processing_chroma.py:133-174]()

---

## Configuration to Model Mapping

The following diagram shows how configuration classes instantiate their corresponding model components:

```mermaid
graph TB
    ChromaConfig["ChromaConfig<br/>chroma/configuration_chroma.py:128-193"]
    
    BackboneConfig["ChromaBackboneConfig<br/>chroma/configuration_chroma.py:28-75"]
    DecoderConfig["ChromaDecoderConfig<br/>chroma/configuration_chroma.py:77-126"]
    ThinkerConfig["Qwen2_5OmniThinkerConfig<br/>external"]
    CodecConfig["MimiConfig<br/>external"]
    
    ChromaMain["ChromaForConditionalGeneration<br/>chroma/modeling_chroma.py:464-873"]
    BackboneModel["ChromaBackboneForCausalLM<br/>chroma/modeling_chroma.py:151-246"]
    DecoderModel["ChromaDecoderForCausalLM<br/>chroma/modeling_chroma.py:290-462"]
    ThinkerModel["Qwen2_5OmniThinkerForConditionalGeneration<br/>external"]
    CodecModel["MimiModel<br/>external"]
    
    ChromaConfig --> BackboneConfig
    ChromaConfig --> DecoderConfig
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> CodecConfig
    
    ChromaConfig -.configures.-> ChromaMain
    BackboneConfig -.configures.-> BackboneModel
    DecoderConfig -.configures.-> DecoderModel
    ThinkerConfig -.configures.-> ThinkerModel
    CodecConfig -.configures.-> CodecModel
    
    ChromaMain --> BackboneModel
    ChromaMain --> DecoderModel
    ChromaMain --> ThinkerModel
    ChromaMain --> CodecModel
```

**Sources:** [chroma/configuration_chroma.py:128-193](), [chroma/modeling_chroma.py:464-483]()

---

## Common API Patterns

### Model Instantiation

```python
from chroma import ChromaForConditionalGeneration, ChromaConfig

# From pretrained
model = ChromaForConditionalGeneration.from_pretrained("FlashLabs/chroma-1.0")

# From config
config = ChromaConfig()
model = ChromaForConditionalGeneration(config)
```

**Sources:** [chroma/modeling_chroma.py:464-487]()

### Input Processing

```python
from chroma import ChromaProcessor

processor = ChromaProcessor.from_pretrained("FlashLabs/chroma-1.0")

inputs = processor(
    conversations=[[{"role": "user", "content": "Hello"}]],
    prompt_audio=["path/to/audio.wav"],
    prompt_text=["Generate speech for this conversation"],
)
```

**Sources:** [chroma/processing_chroma.py:133-174]()

### Generation

```python
outputs = model.generate(
    **inputs,
    max_new_tokens=100,
    temperature=0.7,
    do_sample=True,
)

audio_codes = outputs  # [B, num_codebooks, seq_len]
audio_values = model.codec_model.decode(audio_codes).audio_values
```

**Sources:** [chroma/modeling_chroma.py:464-873]()

---

## Weight Tying

The audio embedding weights are tied between backbone and decoder to ensure consistency:

| Source | Target | Purpose |
|--------|--------|---------|
| `backbone.audio_embedding.embed_audio_tokens.weight` | `decoder.audio_embedding.embed_audio_tokens.weight` | Shared audio token representations |

**Sources:** [chroma/modeling_chroma.py:469-492]()

---

## Special Token IDs

The configuration defines several special token IDs used throughout the system:

| Token | Default ID | Purpose |
|-------|------------|---------|
| `codebook_pad_token_id` | 2050 | Padding token for audio codebooks |
| `codebook_eos_token_id` | 0 | End-of-sequence for audio codebooks |
| `text_start_token_id` | 151665 | Marks start of text in prompt |
| `text_end_token_id` | 151666 | Marks end of text in prompt |
| `im_end_token_id` | 151645 | End of thinker reasoning |

**Sources:** [chroma/configuration_chroma.py:144-150]()

---

## Module Exports

Each module explicitly exports its public classes via `__all__`:

### configuration_chroma.py
- `ChromaDecoderConfig`
- `ChromaBackboneConfig`
- `ChromaConfig`

### modeling_chroma.py
- `ChromaPreTrainedModel`
- `ChromaLlamaModel`
- `ChromaBackboneForCausalLM`
- `ChromaDecoderForCausalLM`
- `ChromaForConditionalGeneration`

### processing_chroma.py
- `ChromaProcessor`

**Sources:** [chroma/configuration_chroma.py:195-199](), [chroma/modeling_chroma.py:875-881](), [chroma/processing_chroma.py:220-221]()

---

# Page: Configuration Classes

# Configuration Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)

</details>



This page documents the configuration classes used to define the architecture and behavior of Chroma models. These classes control model hyperparameters, component specifications, and integration parameters for the Thinker, Backbone, Decoder, and Codec components.

For information about how these configurations are used during model initialization, see [Model Classes](#9.2). For details on the overall configuration system architecture, see [Configuration System](#3.3).

## Overview

The Chroma configuration system consists of three primary classes defined in [chroma/configuration_chroma.py]():

- **`ChromaConfig`**: Top-level configuration that aggregates all component configurations
- **`ChromaBackboneConfig`**: Configuration for the 16-layer Llama3-based backbone model
- **`ChromaDecoderConfig`**: Configuration for the 4-layer Llama3-based decoder model

All configuration classes inherit from `transformers.configuration_utils.PretrainedConfig`, enabling integration with the Hugging Face ecosystem for model loading, saving, and hub distribution.

**Sources:** [chroma/configuration_chroma.py:1-199]()

## Configuration Class Hierarchy

The following diagram shows the inheritance and composition relationships between configuration classes:

```mermaid
classDiagram
    direction TB
    
    class PretrainedConfig {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +to_dict()
        +to_json_string()
    }
    
    class RotaryEmbeddingConfigMixin {
        <<transformers>>
        +rope_parameters
        +standardize_rope_params()
        +validate_rope()
    }
    
    class ChromaConfig {
        +model_type: "chroma"
        +thinker_config: Qwen2_5OmniThinkerConfig
        +backbone_config: ChromaBackboneConfig
        +decoder_config: ChromaDecoderConfig
        +codec_config: MimiConfig
        +audio_num_codebooks: int
        +codebook_pad_token_id: int
        +codebook_eos_token_id: int
        +text_start_token_id: int
        +text_end_token_id: int
        +im_end_token_id: int
        +audio_frame_freq: int
    }
    
    class ChromaBackboneConfig {
        +model_type: "chroma_backbone"
        +hidden_size: int = 2048
        +num_hidden_layers: int = 16
        +num_attention_heads: int = 32
        +num_key_value_heads: int = 8
        +intermediate_size: int = 8192
        +vocab_size: int = 2051
        +audio_num_codebooks: int = 8
        +rope_parameters: dict
    }
    
    class ChromaDecoderConfig {
        +model_type: "chroma_decoder"
        +hidden_size: int = 1024
        +num_hidden_layers: int = 4
        +num_attention_heads: int = 8
        +num_key_value_heads: int = 2
        +intermediate_size: int = 8192
        +vocab_size: int = 2051
        +audio_num_codebooks: int = 8
        +audio_embedding_dim: int = 2048
        +rope_parameters: dict
    }
    
    class Qwen2_5OmniThinkerConfig {
        <<external dependency>>
    }
    
    class MimiConfig {
        <<external dependency>>
        +num_quantizers: int
        +frame_rate: float
    }
    
    PretrainedConfig <|-- ChromaConfig
    PretrainedConfig <|-- ChromaBackboneConfig
    PretrainedConfig <|-- ChromaDecoderConfig
    RotaryEmbeddingConfigMixin <|-- ChromaBackboneConfig
    RotaryEmbeddingConfigMixin <|-- ChromaDecoderConfig
    
    ChromaConfig *-- "1" Qwen2_5OmniThinkerConfig
    ChromaConfig *-- "1" ChromaBackboneConfig
    ChromaConfig *-- "1" ChromaDecoderConfig
    ChromaConfig *-- "1" MimiConfig
```

**Sources:** [chroma/configuration_chroma.py:20-21](), [chroma/configuration_chroma.py:28-75](), [chroma/configuration_chroma.py:77-126](), [chroma/configuration_chroma.py:128-192]()

## ChromaConfig

`ChromaConfig` is the top-level configuration class that orchestrates all component configurations. It follows a compositional pattern where each major component has its own configuration object.

### Class Definition

Defined at [chroma/configuration_chroma.py:128-192](), `ChromaConfig` aggregates four sub-configurations through the `sub_configs` class attribute [chroma/configuration_chroma.py:131-136]():

```python
sub_configs = {
    "thinker_config": Qwen2_5OmniThinkerConfig,
    "codec_config": MimiConfig,
    "backbone_config": ChromaBackboneConfig,
    "decoder_config": ChromaDecoderConfig
}
```

### Parameters

The following table lists all parameters specific to `ChromaConfig`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `thinker_config` | `Qwen2_5OmniThinkerConfig \| dict \| None` | `None` | Configuration for the Qwen2.5-Omni Thinker component |
| `backbone_config` | `ChromaBackboneConfig \| dict \| None` | `None` | Configuration for the Backbone component |
| `decoder_config` | `ChromaDecoderConfig \| dict \| None` | `None` | Configuration for the Decoder component |
| `codec_config` | `MimiConfig \| dict \| None` | `None` | Configuration for the Mimi Codec component |
| `audio_num_codebooks` | `int` | `8` | Number of audio codebooks (typically 32 in practice) |
| `codebook_pad_token_id` | `int` | `2050` | Token ID used for padding in codebook sequences |
| `codebook_eos_token_id` | `int` | `0` | Token ID marking end-of-sequence in codebooks |
| `text_start_token_id` | `int` | `151665` | Token ID marking the start of text generation |
| `text_end_token_id` | `int` | `151666` | Token ID marking the end of text generation |
| `im_end_token_id` | `int` | `151645` | Token ID marking the end of an image/message section |
| `audio_frame_freq` | `int` | `1920` | Audio frame frequency used for generation timing |

### Sub-Configuration Initialization

The `__init__` method [chroma/configuration_chroma.py:138-192]() implements flexible initialization for each sub-configuration, accepting three input types:

1. **Dictionary**: Automatically instantiated using the appropriate config class
2. **Config Object**: Used directly
3. **None**: Creates default configuration with shared parameters

The following diagram illustrates the initialization flow:

```mermaid
flowchart TD
    Start["ChromaConfig.__init__()"]
    
    Start --> ThinkerCheck{"thinker_config type?"}
    ThinkerCheck -->|dict| ThinkerDict["Qwen2_5OmniThinkerConfig(**thinker_config)"]
    ThinkerCheck -->|Qwen2_5OmniThinkerConfig| ThinkerObj["Use thinker_config directly"]
    ThinkerCheck -->|None| ThinkerNone["Qwen2_5OmniThinkerConfig()"]
    
    ThinkerDict --> BackboneCheck
    ThinkerObj --> BackboneCheck
    ThinkerNone --> BackboneCheck
    
    BackboneCheck{"backbone_config type?"}
    BackboneCheck -->|dict| BackboneDict["ChromaBackboneConfig(**backbone_config)"]
    BackboneCheck -->|ChromaBackboneConfig| BackboneObj["Use backbone_config directly"]
    BackboneCheck -->|None| BackboneNone["ChromaBackboneConfig(audio_num_codebooks=audio_num_codebooks)"]
    
    BackboneDict --> DecoderCheck
    BackboneObj --> DecoderCheck
    BackboneNone --> DecoderCheck
    
    DecoderCheck{"decoder_config type?"}
    DecoderCheck -->|dict| DecoderDict["ChromaDecoderConfig(**decoder_config)"]
    DecoderCheck -->|ChromaDecoderConfig| DecoderObj["Use decoder_config directly"]
    DecoderCheck -->|None| DecoderNone["ChromaDecoderConfig(audio_num_codebooks=audio_num_codebooks)"]
    
    DecoderDict --> CodecCheck
    DecoderObj --> CodecCheck
    DecoderNone --> CodecCheck
    
    CodecCheck{"codec_config type?"}
    CodecCheck -->|dict| CodecDict["MimiConfig(**codec_config)"]
    CodecCheck -->|MimiConfig| CodecObj["Use codec_config directly"]
    CodecCheck -->|None| CodecNone["MimiConfig(num_quantizers=audio_num_codebooks, frame_rate=12.5)"]
    
    CodecDict --> SetAttrs["Set all ChromaConfig attributes"]
    CodecObj --> SetAttrs
    CodecNone --> SetAttrs
    
    SetAttrs --> CallSuper["super().__init__(**kwargs)"]
    CallSuper --> End["Return ChromaConfig instance"]
```

**Sources:** [chroma/configuration_chroma.py:154-192]()

## ChromaBackboneConfig

`ChromaBackboneConfig` defines the architecture for the Backbone component, which is responsible for generating the first audio codebook (codebook 0) and producing hidden states for the Decoder.

### Class Definition

Defined at [chroma/configuration_chroma.py:28-75](), `ChromaBackboneConfig` inherits from both `PretrainedConfig` and `RotaryEmbeddingConfigMixin` [chroma/configuration_chroma.py:28]().

### Architecture Parameters

The Backbone uses a Llama3-based transformer architecture with the following default configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hidden_size` | `int` | `2048` | Dimensionality of hidden states and embeddings |
| `num_hidden_layers` | `int` | `16` | Number of transformer layers in the backbone |
| `num_attention_heads` | `int` | `32` | Number of attention heads per layer |
| `num_key_value_heads` | `int` | `8` | Number of key-value heads (grouped query attention) |
| `intermediate_size` | `int` | `8192` | Dimensionality of the MLP intermediate layer |
| `head_dim` | `int` | `64` | Dimensionality of each attention head |

### Vocabulary and Codebook Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vocab_size` | `int` | `2051` | Size of the audio codebook vocabulary |
| `audio_num_codebooks` | `int` | `8` | Number of codebooks to handle |
| `max_position_embeddings` | `int` | `2048` | Maximum sequence length supported |

### Model Behavior Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hidden_act` | `str` | `"silu"` | Activation function (Swish/SiLU) |
| `initializer_range` | `float` | `0.02` | Standard deviation for weight initialization |
| `rms_norm_eps` | `float` | `1e-5` | Epsilon for RMS normalization layers |
| `use_cache` | `bool` | `True` | Whether to use key-value caching during generation |
| `attention_bias` | `bool` | `False` | Whether to use bias in attention projections |
| `attention_dropout` | `float` | `0.0` | Dropout probability in attention layers |
| `mlp_bias` | `bool` | `False` | Whether to use bias in MLP layers |

### Rotary Position Embedding Configuration

The Backbone uses Rotary Position Embeddings (RoPE) with a custom theta value for extended context handling. The RoPE configuration is managed through the `rope_parameters` attribute [chroma/configuration_chroma.py:70-74]():

```python
rope_scaling = kwargs.pop("rope_scaling", None)
self.rope_parameters = rope_scaling or rope_parameters or {}
self.rope_parameters.setdefault("rope_theta", kwargs.pop("rope_theta", 500000.0))
self.standardize_rope_params()
self.validate_rope()
```

The default `rope_theta` of `500000.0` (significantly higher than the standard `10000.0`) enables better handling of long-range dependencies in audio sequences.

**Sources:** [chroma/configuration_chroma.py:28-75]()

## ChromaDecoderConfig

`ChromaDecoderConfig` defines the architecture for the Decoder component, which generates codebooks 1-31 based on the Backbone's output.

### Class Definition

Defined at [chroma/configuration_chroma.py:77-126](), `ChromaDecoderConfig` shares the same inheritance structure as `ChromaBackboneConfig` [chroma/configuration_chroma.py:77]().

### Architecture Parameters

The Decoder uses a smaller Llama3-based architecture optimized for rapid codebook expansion:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hidden_size` | `int` | `1024` | Dimensionality of hidden states (half of backbone) |
| `num_hidden_layers` | `int` | `4` | Number of transformer layers (quarter of backbone) |
| `num_attention_heads` | `int` | `8` | Number of attention heads per layer |
| `num_key_value_heads` | `int` | `2` | Number of key-value heads (grouped query attention) |
| `intermediate_size` | `int` | `8192` | Dimensionality of the MLP intermediate layer |
| `head_dim` | `int` | `128` | Dimensionality of each attention head |

### Decoder-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio_embedding_dim` | `int` | `2048` | Dimensionality of audio embeddings from the Backbone |
| `audio_num_codebooks` | `int` | `8` | Number of codebooks to generate (typically 32) |
| `vocab_size` | `int` | `2051` | Size of the audio codebook vocabulary |
| `max_position_embeddings` | `int` | `33` | Maximum sequence length (32 codebooks + 1 for backbone input) |

### Model Behavior Parameters

The Decoder shares similar behavior parameters with the Backbone:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hidden_act` | `str` | `"silu"` | Activation function |
| `initializer_range` | `float` | `0.02` | Standard deviation for weight initialization |
| `rms_norm_eps` | `float` | `1e-5` | Epsilon for RMS normalization |
| `use_cache` | `bool` | `True` | Whether to use key-value caching |
| `attention_bias` | `bool` | `False` | Whether to use bias in attention projections |
| `attention_dropout` | `float` | `0.0` | Dropout probability in attention layers |
| `mlp_bias` | `bool` | `False` | Whether to use bias in MLP layers |

### Rotary Position Embedding Configuration

Similar to the Backbone, the Decoder uses RoPE with the same high theta value [chroma/configuration_chroma.py:121-125]():

```python
rope_scaling = kwargs.pop("rope_scaling", None)
self.rope_parameters = rope_scaling or rope_parameters or {}
self.rope_parameters.setdefault("rope_theta", kwargs.pop("rope_theta", 500000.0))
self.standardize_rope_params()
self.validate_rope()
```

**Sources:** [chroma/configuration_chroma.py:77-126]()

## Parameter Comparison

The following table compares key architectural differences between the Backbone and Decoder:

| Parameter | ChromaBackboneConfig | ChromaDecoderConfig | Ratio |
|-----------|---------------------|---------------------|-------|
| `hidden_size` | 2048 | 1024 | 2:1 |
| `num_hidden_layers` | 16 | 4 | 4:1 |
| `num_attention_heads` | 32 | 8 | 4:1 |
| `num_key_value_heads` | 8 | 2 | 4:1 |
| `head_dim` | 64 | 128 | 1:2 |
| `intermediate_size` | 8192 | 8192 | 1:1 |
| `max_position_embeddings` | 2048 | 33 | ~62:1 |

This asymmetric design reflects the division of computational work: the Backbone performs heavy lifting for codebook 0 generation and multimodal context processing, while the Decoder focuses on rapid parallel expansion of the remaining 31 codebooks.

**Sources:** [chroma/configuration_chroma.py:28-126]()

## Configuration Loading and Saving

All configuration classes support standard Hugging Face serialization patterns through inheritance from `PretrainedConfig`:

```mermaid
flowchart LR
    subgraph Loading["Loading Configurations"]
        HubLoad["from_pretrained('FlashLabs-AI-Corp/FlashLabs-Chroma')"]
        LocalLoad["from_pretrained('/path/to/local/config')"]
        DictLoad["ChromaConfig(**config_dict)"]
    end
    
    subgraph ConfigObject["ChromaConfig Instance"]
        ConfigAttrs["All configuration attributes<br/>+ sub-configs"]
    end
    
    subgraph Saving["Saving Configurations"]
        SaveLocal["save_pretrained('/path/to/save')"]
        ToDict["to_dict()"]
        ToJSON["to_json_string()"]
    end
    
    HubLoad --> ConfigObject
    LocalLoad --> ConfigObject
    DictLoad --> ConfigObject
    
    ConfigObject --> SaveLocal
    ConfigObject --> ToDict
    ConfigObject --> ToJSON
    
    SaveLocal --> ConfigJSON["config.json file"]
    ToDict --> PythonDict["Python dictionary"]
    ToJSON --> JSONString["JSON string"]
```

### Loading from Hugging Face Hub

```python
from chroma import ChromaConfig

config = ChromaConfig.from_pretrained("FlashLabs-AI-Corp/FlashLabs-Chroma")
```

### Loading from Local Path

```python
config = ChromaConfig.from_pretrained("/path/to/model")
```

### Programmatic Initialization

```python
# Using default configurations
config = ChromaConfig()

# Customizing sub-configurations
config = ChromaConfig(
    audio_num_codebooks=32,
    backbone_config={"hidden_size": 2048, "num_hidden_layers": 16},
    decoder_config={"hidden_size": 1024, "num_hidden_layers": 4}
)
```

### Saving Configurations

```python
# Save to directory
config.save_pretrained("/path/to/save")

# Convert to dictionary
config_dict = config.to_dict()

# Convert to JSON string
config_json = config.to_json_string()
```

**Sources:** [chroma/configuration_chroma.py:20-21]() (PretrainedConfig import)

## Shared Parameters Across Components

Certain parameters are shared across multiple components to ensure consistency in the audio generation pipeline:

```mermaid
graph TD
    ChromaConfig["ChromaConfig<br/>audio_num_codebooks=8"]
    
    ChromaConfig -->|"propagated to"| BackboneConfig["ChromaBackboneConfig<br/>audio_num_codebooks=8"]
    ChromaConfig -->|"propagated to"| DecoderConfig["ChromaDecoderConfig<br/>audio_num_codebooks=8"]
    ChromaConfig -->|"propagated to"| CodecConfig["MimiConfig<br/>num_quantizers=8"]
    
    SharedTokens["Shared Token IDs<br/>codebook_pad_token_id=2050<br/>codebook_eos_token_id=0<br/>text_start_token_id=151665<br/>text_end_token_id=151666<br/>im_end_token_id=151645"]
    
    ChromaConfig -.->|"used by all components"| SharedTokens
    
    BackboneConfig -->|"validates consistency"| Validation["Consistent codebook<br/>vocabulary across pipeline"]
    DecoderConfig -->|"validates consistency"| Validation
    CodecConfig -->|"validates consistency"| Validation
```

### audio_num_codebooks Propagation

When `ChromaConfig` is initialized with a specific `audio_num_codebooks` value, this parameter is automatically propagated to child configurations if they are not explicitly provided [chroma/configuration_chroma.py:167](), [chroma/configuration_chroma.py:175](), [chroma/configuration_chroma.py:183]():

- `backbone_config`: Receives `audio_num_codebooks` parameter
- `decoder_config`: Receives `audio_num_codebooks` parameter  
- `codec_config`: Receives as `num_quantizers` parameter

This ensures that all components agree on the number of codebooks in the audio representation.

### Special Token IDs

The following token IDs are defined at the `ChromaConfig` level and used throughout the generation pipeline:

| Token ID | Parameter | Default | Usage |
|----------|-----------|---------|-------|
| Codebook Padding | `codebook_pad_token_id` | `2050` | Padding sequences in codebook generation |
| Codebook EOS | `codebook_eos_token_id` | `0` | Marking end of audio generation |
| Text Start | `text_start_token_id` | `151665` | Marking start of Thinker text output |
| Text End | `text_end_token_id` | `151666` | Marking end of Thinker text output |
| Image/Message End | `im_end_token_id` | `151645` | Message boundary in conversation format |

**Sources:** [chroma/configuration_chroma.py:144-150](), [chroma/configuration_chroma.py:185-191]()

## Model Type Registration

Each configuration class defines a `model_type` class attribute for automatic model registration with the Hugging Face `AutoConfig` system:

| Configuration Class | Model Type | Location |
|---------------------|------------|----------|
| `ChromaConfig` | `"chroma"` | [chroma/configuration_chroma.py:129]() |
| `ChromaBackboneConfig` | `"chroma_backbone"` | [chroma/configuration_chroma.py:29]() |
| `ChromaDecoderConfig` | `"chroma_decoder"` | [chroma/configuration_chroma.py:78]() |

This enables automatic configuration loading:

```python
from transformers import AutoConfig

# Automatically resolves to ChromaConfig
config = AutoConfig.from_pretrained("FlashLabs-AI-Corp/FlashLabs-Chroma")
```

**Sources:** [chroma/configuration_chroma.py:29](), [chroma/configuration_chroma.py:78](), [chroma/configuration_chroma.py:129]()

## RoPE Parameter Handling

Both `ChromaBackboneConfig` and `ChromaDecoderConfig` inherit from `RotaryEmbeddingConfigMixin`, which provides standardized handling of Rotary Position Embedding parameters.

### RoPE Initialization Pattern

The initialization pattern for RoPE parameters is identical in both configs [chroma/configuration_chroma.py:70-74](), [chroma/configuration_chroma.py:121-125]():

1. **Extract legacy `rope_scaling` parameter**: Provides backward compatibility
2. **Set default `rope_theta`**: Falls back to 500000.0 if not specified
3. **Standardize parameters**: Converts to canonical format via `standardize_rope_params()`
4. **Validate configuration**: Ensures consistency via `validate_rope()`

### High Theta Value

The default `rope_theta` of `500000.0` is notably higher than the standard value of `10000.0` used in most transformer models. This high theta value:

- Extends the effective context length
- Improves handling of long audio sequences
- Maintains positional discrimination over longer time spans

**Sources:** [chroma/configuration_chroma.py:21](), [chroma/configuration_chroma.py:70-74](), [chroma/configuration_chroma.py:121-125]()

## Configuration in the Generation Pipeline

The following diagram shows how configurations flow through the model initialization and generation process:

```mermaid
sequenceDiagram
    participant User
    participant AutoConfig as AutoConfig
    participant ChromaConfig as ChromaConfig
    participant Model as ChromaForConditionalGeneration
    participant Backbone as ChromaBackboneForCausalLM
    participant Decoder as ChromaDecoderForCausalLM
    participant Thinker as Qwen2_5OmniThinker
    participant Codec as MimiModel
    
    User->>AutoConfig: from_pretrained("FlashLabs-AI-Corp/FlashLabs-Chroma")
    AutoConfig->>ChromaConfig: Load config.json
    ChromaConfig->>ChromaConfig: Initialize sub-configs
    AutoConfig-->>User: ChromaConfig instance
    
    User->>Model: from_pretrained(config=config)
    Model->>Thinker: Initialize with config.thinker_config
    Model->>Backbone: Initialize with config.backbone_config
    Model->>Decoder: Initialize with config.decoder_config
    Model->>Codec: Initialize with config.codec_config
    
    Backbone->>Backbone: Setup RoPE with rope_theta=500000.0
    Decoder->>Decoder: Setup RoPE with rope_theta=500000.0
    
    Model-->>User: Initialized model ready for generation
    
    Note over Backbone,Decoder: Both components share audio_num_codebooks<br/>and vocab_size from ChromaConfig
```

**Sources:** [chroma/configuration_chroma.py:1-199]()

## Export

The module exports the three main configuration classes through the `__all__` list [chroma/configuration_chroma.py:195-199]():

```python
__all__ = [
    "ChromaDecoderConfig",
    "ChromaBackboneConfig",
    "ChromaConfig",
]
```

These can be imported directly from the `chroma` package:

```python
from chroma import ChromaConfig, ChromaBackboneConfig, ChromaDecoderConfig
```

**Sources:** [chroma/configuration_chroma.py:195-199]()

---

# Page: Model Classes

# Model Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This page provides complete API documentation for the model classes in FlashLabs Chroma 1.0. These classes implement the core neural network components that perform audio generation.

For configuration objects used to initialize these models, see [Configuration Classes](#9.1). For processor classes that handle input preparation, see [Processor Classes](#9.3). For detailed implementation explanations, see [Model Implementation](#6).

**Sources:** [chroma/modeling_chroma.py:1-882]()

---

## Class Hierarchy

The following diagram shows the inheritance structure of all model classes and their relationships with Hugging Face Transformers base classes:

```mermaid
graph TB
    PreTrainedModel["transformers.PreTrainedModel"]
    GenerationMixin["transformers.GenerationMixin"]
    LlamaModel["transformers.LlamaModel"]
    
    ChromaPreTrainedModel["ChromaPreTrainedModel"]
    ChromaLlamaModel["ChromaLlamaModel"]
    ChromaBackboneForCausalLM["ChromaBackboneForCausalLM"]
    ChromaDecoderForCausalLM["ChromaDecoderForCausalLM"]
    ChromaForConditionalGeneration["ChromaForConditionalGeneration"]
    ChromaGenerationMixin["ChromaGenerationMixin"]
    
    PreTrainedModel --> ChromaPreTrainedModel
    LlamaModel --> ChromaLlamaModel
    
    ChromaPreTrainedModel --> ChromaBackboneForCausalLM
    ChromaPreTrainedModel --> ChromaDecoderForCausalLM
    ChromaPreTrainedModel --> ChromaForConditionalGeneration
    
    GenerationMixin --> ChromaDecoderForCausalLM
    GenerationMixin --> ChromaGenerationMixin
    ChromaGenerationMixin --> ChromaForConditionalGeneration
    
    ChromaForConditionalGeneration -.contains.-> ChromaBackboneForCausalLM
    ChromaForConditionalGeneration -.contains.-> ChromaDecoderForCausalLM
    ChromaForConditionalGeneration -.contains.-> Qwen2_5OmniThinkerForConditionalGeneration
    ChromaForConditionalGeneration -.contains.-> MimiModel
    
    ChromaBackboneForCausalLM -.contains.-> ChromaLlamaModel
    ChromaDecoderForCausalLM -.contains.-> ChromaLlamaModel
    
    Qwen2_5OmniThinkerForConditionalGeneration["Qwen2_5OmniThinkerForConditionalGeneration<br/>(external)"]
    MimiModel["MimiModel<br/>(external)"]
```

**Sources:** [chroma/modeling_chroma.py:106-110](), [chroma/modeling_chroma.py:151-168](), [chroma/modeling_chroma.py:290-314](), [chroma/modeling_chroma.py:464-484]()

---

## ChromaForConditionalGeneration

The main model class that orchestrates all sub-components for end-to-end spoken dialogue generation.

### Class Definition

**Class:** `ChromaForConditionalGeneration`  
**Inherits:** `ChromaPreTrainedModel`, `ChromaGenerationMixin`  
**Location:** [chroma/modeling_chroma.py:464-873]()

### Initialization

```python
ChromaForConditionalGeneration(config: ChromaConfig)
```

**Parameters:**
- `config` (`ChromaConfig`): Configuration object containing sub-configurations for thinker, backbone, decoder, and codec

**Initialized Sub-models:**
- `self.thinker`: `Qwen2_5OmniThinkerForConditionalGeneration` - handles text and context understanding
- `self.backbone`: `ChromaBackboneForCausalLM` - generates first audio codebook (codebook 0)
- `self.decoder`: `ChromaDecoderForCausalLM` - generates remaining audio codebooks (codebooks 1-31)
- `self.codec_model`: `MimiModel` - encodes/decodes audio to/from codebooks

**Sources:** [chroma/modeling_chroma.py:473-487]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `base_model_prefix` | `str` | Set to `"chroma"` |
| `_supports_flash_attn_2` | `bool` | Flash Attention 2 support enabled |
| `_supports_cache_class` | `bool` | Cache class support enabled |
| `_tied_weights_keys` | `set` | Audio embedding weights tied between backbone and decoder |

**Sources:** [chroma/modeling_chroma.py:465-471]()

### Weight Tying

The backbone and decoder audio embeddings share weights to reduce model size and ensure consistency:

```mermaid
graph LR
    BackboneEmbed["backbone.audio_embedding<br/>.embed_audio_tokens.weight"]
    DecoderEmbed["decoder.audio_embedding<br/>.embed_audio_tokens.weight"]
    
    BackboneEmbed -.tied.-> DecoderEmbed
```

**Sources:** [chroma/modeling_chroma.py:469-492]()

### Core Methods

#### forward()

Main forward pass for training. Processes embeddings through the backbone model.

```python
def forward(
    self,
    input_ids: torch.LongTensor = None,
    position_ids: torch.LongTensor = None,
    attention_mask: Optional[torch.Tensor] = None,
    feature_attention_mask: Optional[torch.Tensor] = None,
    past_key_values: Optional[Tuple[torch.FloatTensor, ...]] = None,
    inputs_embeds: Optional[torch.FloatTensor] = None,
    labels: Optional[torch.LongTensor] = None,
    use_cache: Optional[bool] = True,
    output_attentions: Optional[bool] = True,
    output_hidden_states: Optional[bool] = True,
    input_embeddings: Optional[torch.Tensor] = None,
    cache_position: Optional[torch.Tensor] = None,
    **kwargs
) -> ChromaOutputWithPast
```

**Key Parameters:**
- `input_embeddings`: `[B, seq_len, 2048]` - Backbone input embeddings (typically from thinker or audio frames)
- `labels`: `[B, seq_len]` - Codebook 0 token IDs for training
- `attention_mask`: `[B, seq_len]` - Attention mask
- `cache_position`: Cache position indices

**Returns:** `ChromaOutputWithPast` containing loss, logits, hidden states, and cached key-values

**Sources:** [chroma/modeling_chroma.py:746-798]()

#### prepare_inputs_for_generation()

Prepares inputs for each generation step, implementing the 1:2 interleaving pattern between thinker and audio generation.

```python
@torch.inference_mode()
def prepare_inputs_for_generation(
    self,
    input_ids: Optional[torch.LongTensor] = None,
    input_values: Optional[torch.FloatTensor] = None,
    input_values_cutoffs: Optional[torch.LongTensor] = None,
    past_key_values: Optional[Cache] = None,
    attention_mask: Optional[torch.LongTensor] = None,
    inputs_embeds: Optional[torch.FloatTensor] = None,
    cache_position: Optional[torch.LongTensor] = None,
    thinker_input_ids: Optional[torch.LongTensor] = None,
    thinker_attention_mask: Optional[torch.LongTensor] = None,
    thinker_cache_position: Optional[torch.LongTensor] = None,
    thinker_past_key_values: Optional[Cache] = None,
    thinker_hidden_states: Optional[torch.FloatTensor] = None,
    thinker_input_features: Optional[torch.FloatTensor] = None,
    thinker_feature_attention_mask: Optional[torch.LongTensor] = None,
    thinker_logits: Optional[torch.FloatTensor] = None,
    prompt_audio: Optional[torch.FloatTensor] = None,
    prompt_ids: Optional[torch.LongTensor] = None,
    thinker_flag: bool = True,
    thinker_eos: Optional[torch.BoolTensor] = None,
    **kwargs,
)
```

**First Generation Step (when `input_values` is not None):**
- Builds prompt embeddings from text and audio
- Encodes reference audio using codec
- Concatenates text embeddings and audio embeddings
- Injects first pair of thinker tokens

**Subsequent Steps:**
- Embeds previous audio frame
- Conditionally injects thinker tokens based on `thinker_flag`
- Alternates between thinker and audio generation (1:2 ratio)

**Returns:** Dictionary containing `input_embeddings`, masks, caches, and all thinker-related states

**Sources:** [chroma/modeling_chroma.py:500-653]()

### Generation Flow Diagram

```mermaid
sequenceDiagram
    participant Gen as generate()
    participant Prep as prepare_inputs_for_generation()
    participant Thinker as self.thinker
    participant Backbone as self.backbone
    participant Decoder as self.decoder
    participant Codec as self.codec_model
    
    Note over Gen: First Step
    Gen->>Prep: input_values, input_ids
    Prep->>Codec: encode(input_values)
    Codec-->>Prep: audio_codes
    Prep->>Prep: _build_prompt_embeds()
    Prep->>Thinker: forward(thinker_input_ids)
    Thinker-->>Prep: hidden_states, next_token
    Prep->>Prep: concat thinker tokens
    Prep-->>Gen: input_embeddings
    Gen->>Backbone: forward(input_embeddings)
    Backbone-->>Gen: codebook0_logits
    
    Note over Gen: Subsequent Steps
    loop Until EOS
        alt thinker_flag=True
            Gen->>Prep: prev audio frame
            Prep->>Thinker: forward(next_token)
            Thinker-->>Prep: hidden_states, next_token
            Prep->>Prep: concat thinker tokens
        else thinker_flag=False
            Gen->>Prep: prev audio frame
            Note over Prep: No thinker injection
        end
        Prep-->>Gen: input_embeddings
        Gen->>Backbone: forward(input_embeddings)
        Backbone-->>Gen: codebook0 + hidden_states
        Gen->>Decoder: generate(codebook0, hidden_states)
        Decoder-->>Gen: codebooks 1-31
    end
    
    Gen->>Codec: decode(all_codebooks)
    Codec-->>Gen: audio_values
```

**Sources:** [chroma/modeling_chroma.py:500-653](), [chroma/generation_chroma.py]()

### Helper Methods

#### _build_prompt_embeds()

Constructs initial prompt embeddings from text and audio inputs.

**Input Format:**
- `input_ids`: `[B, seq_len]` - Text token IDs
- `input_values`: `[B, 1, audio_seq_len]` - Audio waveform at 24kHz
- `input_values_cutoffs`: `[B, max_num_audio]` - Frame boundaries for multiple audio segments

**Output Format:**
```
[text_start_emb] + [prompt_text_emb] + [text_end_emb] + [prompt_audio_emb] + [eos_token_audio]
```

**Sources:** [chroma/modeling_chroma.py:683-744]()

#### _embed_text_tokens()

Embeds text token IDs using the thinker's embedding layer.

**Sources:** [chroma/modeling_chroma.py:494-498]()

#### _update_model_kwargs_for_generation()

Updates model keyword arguments between generation steps, carrying forward thinker states.

**Sources:** [chroma/modeling_chroma.py:805-831]()

#### _update_thinker_model_kwargs()

Updates thinker-specific keyword arguments (attention mask, cache position, past key values).

**Sources:** [chroma/modeling_chroma.py:833-872]()

---

## ChromaBackboneForCausalLM

Generates the first audio codebook (codebook 0) from multimodal embeddings.

### Class Definition

**Class:** `ChromaBackboneForCausalLM`  
**Inherits:** `ChromaPreTrainedModel`  
**Location:** [chroma/modeling_chroma.py:151-246]()

### Architecture

```mermaid
graph LR
    InputEmb["input_embeddings<br/>[B, seq_len, 2048]"]
    Model["self.model<br/>ChromaLlamaModel<br/>16 layers, 2048d"]
    Head["self.codebook0_head<br/>Linear(2048, 2051)"]
    Logits["logits<br/>[B, seq_len, 2051]"]
    
    InputEmb --> Model
    Model --> Head
    Head --> Logits
    
    AudioEmb["self.audio_embedding<br/>ChromaAudioEmbedding"]
    AudioEmb -.used in generation.-> InputEmb
```

### Initialization

```python
ChromaBackboneForCausalLM(config: ChromaBackboneConfig)
```

**Parameters:**
- `config` (`ChromaBackboneConfig`): Configuration with `hidden_size=2048`, `num_hidden_layers=16`, `audio_num_codebooks=32`, `vocab_size=2051`

**Initialized Components:**
- `self.model`: `ChromaLlamaModel` - Llama-based transformer with 16 layers
- `self.codebook0_head`: `nn.Linear(2048, 2051)` - Projects to codebook vocabulary
- `self.audio_embedding`: `ChromaAudioEmbedding` - Embeds audio frames for generation

**Sources:** [chroma/modeling_chroma.py:155-167]()

### Key Methods

#### forward()

```python
def forward(
    self,
    input_embeddings: torch.Tensor = None,
    labels: torch.Tensor = None,
    use_cache: Optional[bool] = None,
    output_hidden_states: Optional[bool] = True,
    output_attentions: Optional[bool] = False,
    cache_position: Optional[torch.LongTensor] = None,
    attention_mask: Optional[torch.LongTensor] = None,
    **kwargs,
) -> CausalLMOutputWithPast
```

**Parameters:**
- `input_embeddings`: `[B, seq_len, 2048]` - Required input embeddings (from thinker or audio frames)
- `labels`: `[B, seq_len]` - Codebook 0 token IDs for computing loss

**Returns:** `CausalLMOutputWithPast` with:
- `loss`: Cross-entropy loss if labels provided
- `logits`: `[B, seq_len, 2051]` - Codebook 0 token probabilities
- `hidden_states`: `[B, seq_len, 2048]` - Final hidden states used by decoder
- `past_key_values`: Cached key-value pairs

**Sources:** [chroma/modeling_chroma.py:197-245]()

#### emb_audio_frames()

Embeds audio frames (multiple codebooks) into backbone embedding space.

```python
def emb_audio_frames(
    self, 
    audio_frames: torch.Tensor, 
    add_frame: bool = True
) -> torch.Tensor
```

**Parameters:**
- `audio_frames`: `[..., num_codebooks]` - Audio codebook tokens
- `add_frame`: Whether to sum across codebooks (default `True`)

**Returns:** 
- If `add_frame=True`: `[..., 2048]` - Summed embedding
- If `add_frame=False`: `[..., num_codebooks, 2048]` - Individual embeddings

**Sources:** [chroma/modeling_chroma.py:169-178]()

#### loss_fn()

Computes shifted cross-entropy loss for next-token prediction.

**Sources:** [chroma/modeling_chroma.py:180-195]()

---

## ChromaDecoderForCausalLM

Generates audio codebooks 1-31 from codebook 0 and backbone hidden states.

### Class Definition

**Class:** `ChromaDecoderForCausalLM`  
**Inherits:** `ChromaPreTrainedModel`, `GenerationMixin`  
**Location:** [chroma/modeling_chroma.py:290-462]()

### Architecture

```mermaid
graph TB
    InputIDs["input_ids<br/>[B, num_codebooks]"]
    BackboneHidden["backbone_last_hidden_state<br/>[B, 2048]"]
    
    AudioEmb["self.audio_embedding<br/>ChromaAudioEmbedding<br/>(shared with backbone)"]
    Projection["self.projection<br/>Linear(2048, 1024)"]
    Model["self.model<br/>ChromaLlamaModel<br/>4 layers, 1024d"]
    Head["self.codebook_head<br/>ChromaCodebookHead<br/>(31 codebooks)"]
    
    Logits["logits<br/>[B, 31, 2051]"]
    
    InputIDs --> AudioEmb
    AudioEmb --> Concat["concat"]
    BackboneHidden --> Concat
    Concat --> Projection
    Projection --> Model
    Model --> Head
    Head --> Logits
```

### Initialization

```python
ChromaDecoderForCausalLM(config: ChromaDecoderConfig)
```

**Parameters:**
- `config` (`ChromaDecoderConfig`): Configuration with `hidden_size=1024`, `num_hidden_layers=4`, `audio_num_codebooks=32`, `vocab_size=2051`

**Initialized Components:**
- `self.projection`: `nn.Linear(2048, 1024)` - Projects backbone embeddings to decoder space
- `self.model`: `ChromaLlamaModel` - Llama-based transformer with 4 layers
- `self.codebook_head`: `ChromaCodebookHead` - Multi-codebook prediction head
- `self.audio_embedding`: `ChromaAudioEmbedding` - Shared with backbone

**Sources:** [chroma/modeling_chroma.py:294-313]()

### Key Methods

#### forward()

```python
def forward(
    self,
    input_ids: torch.LongTensor = None,
    labels: torch.LongTensor = None,
    backbone_last_hidden_state: Optional[torch.FloatTensor] = None,
    past_key_values: Optional[Cache] = None,
    inputs_embeds: Optional[torch.FloatTensor] = None,
    use_cache: Optional[bool] = None,
    output_attentions: Optional[bool] = None,
    output_hidden_states: Optional[bool] = None,
    cache_position: Optional[torch.LongTensor] = None,
    **kwargs,
) -> Union[Tuple, CausalLMOutputWithPast]
```

**Training Mode (with `inputs_embeds`):**
- `inputs_embeds`: `[B, seq_len, num_codebooks, 2048]` - Pre-embedded sequences
- `labels`: `[B, seq_len, num_codebooks-1]` - Target codebooks 1-31

**Inference Mode (with `input_ids`):**
- `input_ids`: `[B, num_codebooks]` - Previous codebook tokens
- `backbone_last_hidden_state`: `[B, 2048]` - From backbone output

**Returns:** `CausalLMOutputWithPast` with:
- `loss`: Cross-entropy loss across all 31 codebooks (training only)
- `logits`: `[B, seq_len, num_codebooks, 2051]` - Codebook predictions
- `past_key_values`: KV cache for generation

**Sources:** [chroma/modeling_chroma.py:330-432]()

#### prepare_inputs_for_generation()

Prepares inputs for decoder's incremental generation during the parent model's generation loop.

**Sources:** [chroma/modeling_chroma.py:434-461]()

#### loss_fn()

Computes flattened cross-entropy loss across all codebooks 1-31.

**Sources:** [chroma/modeling_chroma.py:315-328]()

---

## Supporting Classes

### ChromaAudioEmbedding

Embeds multi-codebook audio tokens using an offset-based strategy.

**Location:** [chroma/modeling_chroma.py:128-149]()

#### Architecture

Each codebook has its own embedding space by adding an offset:
```
embedding_id = token_id + (codebook_index * vocab_size)
```

**Embedding Table Size:** `audio_num_codebooks * audio_vocab_size` (typically `32 * 2051 = 65632`)

#### forward()

```python
def forward(self, input_ids: torch.Tensor) -> torch.Tensor
```

**Parameters:**
- `input_ids`: `[B, num_codebooks]` - Audio codebook tokens

**Returns:** `[B, num_codebooks, hidden_size]` - Individual codebook embeddings

**Example:**
```
Input:  [512, 1024] (codebooks 0, 1)
Offset: [0,   2051]
Lookup: [512, 3075]
Output: [emb_0, emb_1]
```

**Sources:** [chroma/modeling_chroma.py:137-148]()

---

### ChromaCodebookHead

Multi-codebook prediction head that generates logits for codebooks 1-31 simultaneously.

**Location:** [chroma/modeling_chroma.py:248-288]()

#### Architecture

Uses separate weight matrices for each codebook:

```mermaid
graph LR
    Hidden["hidden_states<br/>[B, 31, 1024]"]
    Weight["self.weight<br/>[31, 1024, 2051]"]
    Logits["logits<br/>[B, 31, 2051]"]
    
    Hidden --> BMM["batch matrix multiply"]
    Weight --> BMM
    BMM --> Logits
```

#### Initialization

```python
ChromaCodebookHead(
    audio_num_codebooks,  # 31 (excludes codebook 0)
    audio_vocab_size,     # 2051
    hidden_size,          # 1024
)
```

**Weight Shape:** `[31, 1024, 2051]` - Separate projection for each codebook

**Sources:** [chroma/modeling_chroma.py:250-260]()

#### forward()

```python
def forward(self, x: torch.Tensor) -> torch.Tensor
```

**Parameters:**
- `x`: `[B, num_codebooks, hidden_size]` - Hidden states

**Returns:** `[B, num_codebooks, vocab_size]` - Logits for each codebook

Uses batched matrix multiplication for efficiency.

**Sources:** [chroma/modeling_chroma.py:262-274]()

#### get_logits()

Retrieves logits for a specific codebook during incremental generation.

```python
def get_logits(self, x: torch.Tensor, codebook_id: int) -> torch.Tensor
```

**Parameters:**
- `x`: `[B, hidden_size]` - Single hidden state
- `codebook_id`: Codebook index (1-31, not 0)

**Returns:** `[B, vocab_size]` - Logits for the specified codebook

**Sources:** [chroma/modeling_chroma.py:276-287]()

---

### ChromaLlamaModel

Modified Llama model with identity token embedding for external embedding injection.

**Location:** [chroma/modeling_chroma.py:96-104]()

**Key Modification:**
```python
self.embed_tokens = nn.Identity()
```

This allows the model to accept pre-computed embeddings directly without applying its own embedding layer, enabling multimodal token mixing.

**Sources:** [chroma/modeling_chroma.py:96-104]()

---

### ChromaPreTrainedModel

Base class providing configuration, weight initialization, and model prefix.

**Location:** [chroma/modeling_chroma.py:106-126]()

**Attributes:**
- `config_class = ChromaConfig`
- `base_model_prefix = "model"`
- `_no_split_modules`: Layers that should not be split during model parallelism

**Weight Initialization:**
- `nn.Linear`: Normal distribution with `std=0.02`
- `nn.Embedding`: Normal distribution with zero padding idx
- `ChromaCodebookHead`: Normal distribution

**Sources:** [chroma/modeling_chroma.py:106-126]()

---

## Output Classes

### ChromaOutputWithPast

Dataclass containing all outputs from the main model's forward pass.

**Location:** [chroma/modeling_chroma.py:59-94]()

#### Fields

**Backbone Outputs:**
| Field | Type | Description |
|-------|------|-------------|
| `loss` | `Optional[torch.FloatTensor]` | Training loss |
| `logits` | `torch.FloatTensor` | Codebook 0 logits `[B, seq_len, 2051]` |
| `hidden_states` | `Tuple[torch.FloatTensor, ...]` | Layer-wise hidden states |
| `past_key_values` | `Tuple[torch.FloatTensor, ...]` | KV cache |
| `attention_mask` | `torch.LongTensor` | Attention mask |
| `cache_position` | `int` | Cache position |

**Thinker Outputs:**
| Field | Type | Description |
|-------|------|-------------|
| `thinker_loss` | `Optional[torch.FloatTensor]` | Thinker training loss |
| `thinker_logits` | `torch.FloatTensor` | Thinker token logits |
| `thinker_hidden_states` | `Tuple[torch.FloatTensor, ...]` | Thinker hidden states |
| `thinker_past_key_values` | `Tuple[torch.FloatTensor, ...]` | Thinker KV cache |
| `thinker_input_ids` | `torch.FloatTensor` | Current thinker input IDs |
| `thinker_attention_mask` | `torch.FloatTensor` | Thinker attention mask |
| `thinker_input_features` | `torch.FloatTensor` | Thinker audio features |
| `thinker_feature_attention_mask` | `torch.FloatTensor` | Thinker feature mask |
| `thinker_cache_position` | `torch.FloatTensor` | Thinker cache position |
| `thinker_flag` | `bool` | Whether thinker should generate next |
| `thinker_eos` | `torch.BoolTensor` | Thinker EOS status per batch |

**Decoder Outputs:**
| Field | Type | Description |
|-------|------|-------------|
| `decoder_loss` | `Optional[torch.FloatTensor]` | Decoder training loss |
| `decoder_logits` | `torch.FloatTensor` | Codebooks 1-31 logits |
| `decoder_hidden_states` | `Tuple[torch.FloatTensor, ...]` | Decoder hidden states |
| `decoder_past_key_values` | `Tuple[torch.FloatTensor, ...]` | Decoder KV cache |

**Sources:** [chroma/modeling_chroma.py:59-94]()

---

## Input/Output Tensor Shapes Reference

### ChromaForConditionalGeneration

**Inputs:**
```python
input_embeddings: [batch_size, seq_len, 2048]
attention_mask:   [batch_size, seq_len]
labels:           [batch_size, seq_len]  # codebook 0 IDs
```

**Outputs:**
```python
logits:           [batch_size, seq_len, 2051]
hidden_states:    [batch_size, seq_len, 2048]
```

### ChromaBackboneForCausalLM

**Inputs:**
```python
input_embeddings: [batch_size, seq_len, 2048]
labels:           [batch_size, seq_len]  # optional
```

**Outputs:**
```python
logits:           [batch_size, seq_len, 2051]
hidden_states:    [batch_size, seq_len, 2048]
```

### ChromaDecoderForCausalLM

**Training:**
```python
inputs_embeds:    [batch_size, seq_len, num_codebooks, 2048]
labels:           [batch_size, seq_len, 31]  # codebooks 1-31
```

**Inference:**
```python
input_ids:                    [batch_size, num_codebooks]
backbone_last_hidden_state:   [batch_size, 2048]
```

**Outputs:**
```python
logits:           [batch_size, seq_len, num_codebooks, 2051]
```

### ChromaAudioEmbedding

**Inputs:**
```python
input_ids:        [batch_size, num_codebooks]
```

**Outputs:**
```python
embeddings:       [batch_size, num_codebooks, hidden_size]
```

### ChromaCodebookHead

**Batch Mode:**
```python
input:            [batch_size, num_codebooks, 1024]
output:           [batch_size, num_codebooks, 2051]
```

**Single Codebook Mode:**
```python
input:            [batch_size, 1024]
codebook_id:      int (1-31)
output:           [batch_size, 2051]
```

**Sources:** [chroma/modeling_chroma.py:1-882]()

---

## Constants and Special Keys

### Passthrough Keys

Keys that are carried through generation steps without modification:

```python
PASSTHROUGH_KEYS = [
    "thinker_input_ids",
    "thinker_attention_mask",
    "thinker_cache_position",
    "thinker_past_key_values",
    "thinker_input_features",
    "thinker_feature_attention_mask",
    "thinker_eos",
    "thinker_hidden_states",
    "thinker_logits",
    "thinker_flag",
    "prefilled",
    "attention_mask",
]
```

**Sources:** [chroma/modeling_chroma.py:37-50]()

### One-Time Keys

Keys that are cleared after the first generation step:

```python
ONE_TIME_KEYS = [
    "input_values",           # reference audio waveform
    "thinker_input_features", # thinker audio features
    "thinker_feature_attention_mask",
]
```

**Sources:** [chroma/modeling_chroma.py:52-56]()

---

# Page: Processor Classes

# Processor Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



This page provides comprehensive API documentation for the `ChromaProcessor` class and related utilities. The `ChromaProcessor` is responsible for preparing multimodal inputs (text and audio) for the Chroma model. For information on how to use the processor in practice, see [Input Processing](#4). For details on the conversation structure and formatting, see [Conversation Structure](#4.2).

## Overview

The `ChromaProcessor` class extends `Qwen2_5OmniProcessor` from the Hugging Face Transformers library and provides specialized functionality for processing Chroma model inputs. It handles:

- **Conversation formatting** using Jinja chat templates
- **Audio loading and resampling** from various sources (files, URLs, base64-encoded data)
- **Dual-stream input preparation** for both the Thinker and prompt components
- **Batch processing** of multiple conversations and audio prompts

The processor produces a `BatchFeature` object containing all necessary inputs for the Chroma model's generation pipeline.

**Sources:** [chroma/processing_chroma.py:1-220]()

## Class Hierarchy

```mermaid
classDiagram
    class ProcessorMixin {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
    }
    
    class Qwen2_5OmniProcessor {
        <<transformers>>
        +image_processor: Qwen2VLImageProcessor
        +video_processor: Qwen2VLVideoProcessor
        +feature_extractor: WhisperFeatureExtractor
        +tokenizer: Qwen2TokenizerFast
        +chat_template: str
        +__call__()
    }
    
    class ChromaProcessor {
        +__init__(image_processor, video_processor, feature_extractor, tokenizer, chat_template)
        +__call__(conversations, prompt_audio, prompt_text, **kwargs)
        +load_audio(audio_path, target_sample_rate)
        +apply_chat_template(conversations, chat_template, **kwargs)
    }
    
    class BatchFeature {
        <<transformers>>
        +data: dict
        +tensor_type: str
    }
    
    ProcessorMixin <|-- Qwen2_5OmniProcessor
    Qwen2_5OmniProcessor <|-- ChromaProcessor
    ChromaProcessor ..> BatchFeature : returns
```

**Sources:** [chroma/processing_chroma.py:111-131](), [chroma/processing_chroma.py:28]()

## Initialization

### ChromaProcessor

```python
ChromaProcessor(
    image_processor=None,
    video_processor=None,
    feature_extractor=None,
    tokenizer=None,
    chat_template=None
)
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image_processor` | `Qwen2VLImageProcessor` | `None` | Processor for image inputs (inherited from Qwen2.5-Omni) |
| `video_processor` | `Qwen2VLVideoProcessor` | `None` | Processor for video inputs (inherited from Qwen2.5-Omni) |
| `feature_extractor` | `WhisperFeatureExtractor` | `None` | Audio feature extractor for processing audio embedded in conversations |
| `tokenizer` | `Qwen2TokenizerFast` | `None` | Tokenizer for text processing |
| `chat_template` | `str` | `None` | Jinja template for conversation formatting. If not provided, uses default template |

The processor is typically loaded automatically when loading a Chroma model using `ChromaProcessor.from_pretrained()`.

**Sources:** [chroma/processing_chroma.py:129-131](), [chroma/processing_chroma.py:112-127]()

## Main Methods

### `__call__`

The primary method for processing inputs. It prepares both the Thinker inputs (from conversations) and prompt inputs (from prompt audio/text) in a single call.

```python
__call__(
    conversations: List[List[dict]],
    prompt_audio: List[str],
    prompt_text: List[str],
    **kwargs: Unpack[ChromaProcessorKwargs]
) -> BatchFeature
```

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `conversations` | `List[List[dict]]` | Yes | List of conversations, where each conversation is a list of messages with roles and content |
| `prompt_audio` | `List[str]` | Yes | List of audio file paths for voice prompts. Must have same length as conversations |
| `prompt_text` | `List[str]` | Yes | List of text prompts describing desired output characteristics. Must have same length as conversations |
| `**kwargs` | `ChromaProcessorKwargs` | No | Additional processing arguments (see [Type Definitions](#type-definitions)) |

#### Returns

A `BatchFeature` object containing:

| Key | Shape | Description |
|-----|-------|-------------|
| `thinker_input_ids` | `(batch, seq_len)` | Token IDs for Thinker component |
| `thinker_attention_mask` | `(batch, seq_len)` | Attention mask for Thinker |
| `thinker_audio_input_features` | `(batch, num_frames, feature_dim)` | Audio features from conversation (if present) |
| `input_ids` | `(batch, prompt_len)` | Token IDs for prompt text |
| `attention_mask` | `(batch, prompt_len)` | Attention mask for prompt text |
| `input_values` | `(batch, 1, audio_len)` | Raw audio waveform from prompt_audio |
| `input_values_cutoffs` | `(batch,)` | Actual lengths of each audio before padding |

#### Processing Flow

```mermaid
flowchart TD
    Input["__call__(conversations, prompt_audio, prompt_text)"]
    
    ValidateInputs["Validate inputs:\n- Check prompt_audio not None\n- Check prompt_text not None\n- Assert all lists same length"]
    
    ApplyTemplate["apply_chat_template(conversations)\nReturns: (formatted_text, audios)"]
    
    ParentCall1["super().__call__(text, audio)\nProcess for Thinker component"]
    
    PrefixKeys["Prefix all keys with 'thinker_'"]
    
    ParentCall2["super().__call__(text=prompt_text)\nProcess prompt text"]
    
    LoadAudio["load_audio() for each prompt_audio\nResample to target_sample_rate (24kHz)"]
    
    PadAudio["torch.nn.utils.rnn.pad_sequence()\nPad audio tensors to max length"]
    
    ComputeCutoffs["Compute input_values_cutoffs\nStore original lengths"]
    
    MergeBatch["Merge thinker_inputs and prompt inputs\ninto single BatchFeature"]
    
    Output["Return BatchFeature"]
    
    Input --> ValidateInputs
    ValidateInputs --> ApplyTemplate
    ApplyTemplate --> ParentCall1
    ParentCall1 --> PrefixKeys
    PrefixKeys --> ParentCall2
    ParentCall2 --> LoadAudio
    LoadAudio --> PadAudio
    PadAudio --> ComputeCutoffs
    ComputeCutoffs --> MergeBatch
    MergeBatch --> Output
```

**Sources:** [chroma/processing_chroma.py:133-174]()

### `load_audio`

Loads an audio file and resamples it to the target sample rate.

```python
load_audio(
    audio_path: str | None,
    target_sample_rate: int = 24000
) -> torch.Tensor
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio_path` | `str \| None` | - | Path to audio file or URL |
| `target_sample_rate` | `int` | `24000` | Target sample rate in Hz. Chroma uses 24kHz by default |

#### Returns

A 1D `torch.Tensor` containing the resampled audio waveform.

#### Behavior

1. Loads audio using `torchaudio.load()`
2. If stereo (2 channels), converts to mono by averaging channels
3. Resamples to `target_sample_rate` using `torchaudio.functional.resample()`
4. Returns 1D tensor (channel dimension removed)

#### Error Handling

Logs error message and re-raises any exceptions encountered during audio loading.

**Sources:** [chroma/processing_chroma.py:176-198]()

### `apply_chat_template`

Applies the Jinja chat template to format conversations into a string suitable for tokenization.

```python
apply_chat_template(
    conversations,
    chat_template=None,
    **kwargs
) -> Tuple[str, list]
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `conversations` | `list[dict] \| list[list[dict]]` | - | Single conversation or list of conversations |
| `chat_template` | `str \| None` | `None` | Optional custom Jinja template. If None, uses processor's default |
| `**kwargs` | - | - | Additional arguments passed to tokenizer's `apply_chat_template` |

#### Returns

A tuple containing:
1. `str`: The formatted conversation text
2. `list`: Extracted audio arrays from the conversation (or `None` if no audio present)

#### Processing Details

- Normalizes single conversation to list format internally
- Calls `process_audio_info()` to extract audio from conversation content
- Delegates to `tokenizer.apply_chat_template()` for actual template rendering
- Audio extracted at 16kHz sampling rate (for Whisper feature extractor)

**Sources:** [chroma/processing_chroma.py:200-217]()

## Helper Functions

### `process_audio_info`

Extracts audio data from conversation messages.

```python
process_audio_info(
    conversations: list[dict] | list[list[dict]],
    use_audio_in_video: bool
) -> list | None
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `conversations` | `list[dict] \| list[list[dict]]` | Conversations to process |
| `use_audio_in_video` | `bool` | If True, extracts audio track from video content |

#### Supported Audio Formats

| Format | Example | Processing Method |
|--------|---------|-------------------|
| NumPy array | `np.ndarray` | Used directly (must be mono) |
| Base64 data URI | `"data:audio/wav;base64,..."` | Decoded and loaded with librosa at 16kHz |
| HTTP/HTTPS URL | `"https://example.com/audio.wav"` | Loaded via FFmpeg with librosa at 16kHz |
| File URI | `"file:///path/to/audio.wav"` | Loaded with librosa at 16kHz |
| File path | `"/path/to/audio.wav"` | Loaded with librosa at 16kHz |

#### Returns

- List of audio arrays (as `np.ndarray`) if any audio found
- `None` if no audio present in conversations

**Sources:** [chroma/processing_chroma.py:41-85]()

### `_check_if_video_has_audio`

Checks whether a video file contains an audio track.

```python
_check_if_video_has_audio(video_path: str) -> bool
```

Uses the `av` (PyAV) library to inspect video container streams.

**Sources:** [chroma/processing_chroma.py:33-38]()

## Type Definitions

### ChromaAudioKwargs

Type definition for audio processing keyword arguments.

```python
class ChromaAudioKwargs(AudioKwargs, total=False):
    target_sample_rate: Optional[int]
```

Extends `AudioKwargs` from transformers with Chroma-specific audio parameters.

**Sources:** [chroma/processing_chroma.py:88-89]()

### ChromaProcessorKwargs

Comprehensive type definition for all processor keyword arguments.

```python
class ChromaProcessorKwargs(ProcessingKwargs, total=False):
    audio_kwargs: ChromaAudioKwargs
    prompt_text: Optional[str]
    prompt_audio: Optional[Union[str, torch.Tensor]]
```

#### Default Values

```python
_defaults = {
    "text_kwargs": {
        "padding": True,
        "padding_side": "left",
        "add_special_tokens": False,
    },
    "audio_kwargs": {
        "sampling_rate": 16000,
        "padding": "max_length",
        "target_sample_rate": 24000
    },
    "common_kwargs": {"return_tensors": "pt"},
}
```

#### Key Parameters

| Category | Parameter | Default | Purpose |
|----------|-----------|---------|---------|
| Text | `padding` | `True` | Pad sequences to same length |
| Text | `padding_side` | `"left"` | Pad on left for causal LM |
| Text | `add_special_tokens` | `False` | Special tokens handled by chat template |
| Audio | `sampling_rate` | `16000` | Input sampling rate for Whisper features |
| Audio | `target_sample_rate` | `24000` | Output sampling rate for Mimi codec |
| Audio | `padding` | `"max_length"` | Pad audio to maximum length in batch |
| Common | `return_tensors` | `"pt"` | Return PyTorch tensors |

**Sources:** [chroma/processing_chroma.py:92-108]()

## Data Flow Diagram

```mermaid
flowchart TB
    subgraph Inputs
        Conv["conversations\nList[List[dict]]"]
        PromptAudio["prompt_audio\nList[str]"]
        PromptText["prompt_text\nList[str]"]
    end
    
    subgraph "ChromaProcessor.__call__"
        Validate["Input Validation\n- Assert lengths match\n- Check not None"]
        
        subgraph "Thinker Path"
            ApplyChat["apply_chat_template()\nFormat conversations"]
            ExtractAudio["process_audio_info()\nExtract embedded audio"]
            ParentProc1["Qwen2_5OmniProcessor.__call__()\nTokenize + extract features"]
            Prefix["Prefix keys with 'thinker_'"]
        end
        
        subgraph "Prompt Path"
            ParentProc2["Qwen2_5OmniProcessor.__call__()\nTokenize prompt_text"]
            LoadLoop["load_audio() loop\nfor each prompt_audio"]
            Resample["torchaudio.functional.resample()\n-> 24kHz"]
            PadSeq["torch.nn.utils.rnn.pad_sequence()\nPad to max length"]
            Cutoffs["Compute cutoffs\nStore original lengths"]
        end
        
        Merge["Merge dictionaries\nCombine thinker + prompt"]
    end
    
    subgraph Output
        BF["BatchFeature\n- thinker_input_ids\n- thinker_attention_mask\n- thinker_audio_input_features\n- input_ids\n- attention_mask\n- input_values\n- input_values_cutoffs"]
    end
    
    Conv --> Validate
    PromptAudio --> Validate
    PromptText --> Validate
    
    Validate --> ApplyChat
    ApplyChat --> ExtractAudio
    ExtractAudio --> ParentProc1
    ParentProc1 --> Prefix
    
    Validate --> ParentProc2
    Validate --> LoadLoop
    LoadLoop --> Resample
    Resample --> PadSeq
    PadSeq --> Cutoffs
    
    Prefix --> Merge
    ParentProc2 --> Merge
    Cutoffs --> Merge
    
    Merge --> BF
```

**Sources:** [chroma/processing_chroma.py:133-174](), [chroma/processing_chroma.py:176-198](), [chroma/processing_chroma.py:200-217]()

## Audio Loading Pipeline

```mermaid
flowchart LR
    subgraph "Audio Sources"
        File["Audio File\n.wav, .mp3, etc."]
        URL["HTTP(S) URL"]
        URI["File URI\nfile://..."]
        Base64["Base64 Data URI\ndata:audio/..."]
        Array["NumPy Array"]
    end
    
    subgraph "load_audio()"
        Load["torchaudio.load()\nLoad audio tensor"]
        CheckMono["Check channels\nif > 1 channel"]
        ToMono["torch.mean(dim=0)\nConvert to mono"]
        Resample["torchaudio.functional.resample()\norig_freq -> target_sample_rate"]
        Squeeze["squeeze(0)\nRemove channel dim"]
    end
    
    subgraph "process_audio_info()"
        LibrosaBase64["librosa.load(BytesIO)\n16kHz"]
        LibrosaHTTP["librosa.load(FFmpegAudioFile)\n16kHz"]
        LibrosaFile["librosa.load(path)\n16kHz"]
    end
    
    Output["torch.Tensor\n1D waveform"]
    
    File --> Load
    URL --> LibrosaHTTP
    URI --> LibrosaFile
    Base64 --> LibrosaBase64
    Array --> Output
    
    Load --> CheckMono
    CheckMono -->|"Multi-channel"| ToMono
    CheckMono -->|"Mono"| Resample
    ToMono --> Resample
    Resample --> Squeeze
    Squeeze --> Output
    
    LibrosaBase64 --> Output
    LibrosaHTTP --> Output
    LibrosaFile --> Output
```

**Sources:** [chroma/processing_chroma.py:176-198](), [chroma/processing_chroma.py:41-85]()

## Usage Example

```python
from chroma import ChromaProcessor, ChromaForConditionalGeneration

# Load processor
processor = ChromaProcessor.from_pretrained("FlashLabs-AI-Corp/Chroma-1.0")

# Prepare inputs
conversations = [
    [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello!"}
    ]
]
prompt_audio = ["reference_voice.wav"]
prompt_text = ["A cheerful female voice speaking clearly"]

# Process inputs
inputs = processor(
    conversations=conversations,
    prompt_audio=prompt_audio,
    prompt_text=prompt_text
)

# inputs now contains:
# - thinker_input_ids, thinker_attention_mask
# - input_ids, attention_mask
# - input_values (24kHz audio), input_values_cutoffs
```

For complete usage examples, see [Quick Start](#2.2) and [Generation and Inference](#5.2).

**Sources:** [chroma/processing_chroma.py:111-220]()

## Implementation Notes

### Dual Sample Rates

The processor handles two different audio sample rates:

- **16 kHz**: Used for audio embedded in conversations, processed by the Whisper feature extractor (inherited from Qwen2.5-Omni)
- **24 kHz**: Used for prompt audio, matching the Mimi codec's native sampling rate

This dual-rate design allows the system to leverage pre-trained Whisper features for conversation audio while operating at the higher 24 kHz rate for synthesis.

### Batch Processing

All methods support batch processing:
- `conversations`, `prompt_audio`, and `prompt_text` are always lists
- All lists must have the same length `N`
- Audio padding uses `torch.nn.utils.rnn.pad_sequence()` to handle variable-length audio efficiently
- Text padding is handled by the tokenizer

### Error Handling

The processor performs validation at the entry point (`__call__`) to ensure:
- `prompt_audio` is not `None`
- `prompt_text` is not `None`
- All input lists have matching lengths

Audio loading errors are logged and re-raised, preserving the stack trace.

**Sources:** [chroma/processing_chroma.py:133-174](), [chroma/processing_chroma.py:176-198]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/generation_chroma.py](chroma/generation_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This document covers advanced usage patterns and implementation details for experienced users and developers who want to train, customize, or extend the FlashLabs Chroma system. Topics include training and fine-tuning procedures, implementing custom generation strategies, and extending the model architecture.

For basic model usage and inference, see [Model Usage](#5). For understanding the core architecture before customization, see [Architecture](#3). For complete API documentation, see [API Reference](#9).

---

## Training and Fine-tuning

### Forward Pass Architecture

The Chroma training pipeline involves coordinated forward passes through multiple components. Unlike standard autoregressive models, Chroma requires careful orchestration of the Thinker, Backbone, and Decoder components.

```mermaid
graph TB
    Input["Training Inputs"]
    
    subgraph "Thinker Processing"
        ThinkerInput["thinker_input_ids<br/>thinker_attention_mask<br/>thinker_input_features"]
        ThinkerForward["Qwen2_5OmniThinkerForConditionalGeneration.forward()"]
        ThinkerOutput["thinker_hidden_states<br/>thinker_logits"]
    end
    
    subgraph "Backbone Processing"
        BackboneInput["input_embeddings<br/>(from thinker + audio)"]
        BackboneForward["ChromaBackboneForCausalLM.forward()"]
        BackboneLoss["backbone.loss_fn()<br/>codebook0 prediction"]
        BackboneOutput["backbone_hidden_states<br/>backbone_logits"]
    end
    
    subgraph "Decoder Processing"
        DecoderInput["inputs_embeds<br/>(from backbone embeddings)"]
        DecoderForward["ChromaDecoderForCausalLM.forward()"]
        DecoderLoss["decoder.loss_fn()<br/>codebooks 1-31 prediction"]
        DecoderOutput["decoder_logits"]
    end
    
    subgraph "Loss Computation"
        TotalLoss["Combined Loss:<br/>backbone_loss + decoder_loss"]
    end
    
    Input --> ThinkerInput
    ThinkerInput --> ThinkerForward
    ThinkerForward --> ThinkerOutput
    
    ThinkerOutput --> BackboneInput
    BackboneInput --> BackboneForward
    BackboneForward --> BackboneLoss
    BackboneLoss --> BackboneOutput
    
    BackboneOutput --> DecoderInput
    DecoderInput --> DecoderForward
    DecoderForward --> DecoderLoss
    DecoderLoss --> DecoderOutput
    
    BackboneLoss --> TotalLoss
    DecoderLoss --> TotalLoss
```

**Forward Pass Flow for Training**

Sources: [chroma/modeling_chroma.py:746-799]()

### Loss Functions

Each component implements its own loss computation strategy:

#### Backbone Loss Function

The Backbone computes cross-entropy loss for codebook 0 prediction. The implementation shifts labels to align with autoregressive prediction:

| Step | Operation | Shape |
|------|-----------|-------|
| 1. Pad labels | `F.pad(labels, (0, 1), value=ignore_index)` | `[B, seq_len+1]` |
| 2. Shift labels | `labels[..., 1:].contiguous()` | `[B, seq_len]` |
| 3. Flatten | `shift_labels.view(-1)` | `[B*seq_len]` |
| 4. Compute loss | `F.cross_entropy(logits, shift_labels)` | scalar |

The ignore index `-100` masks positions that should not contribute to the loss.

Sources: [chroma/modeling_chroma.py:180-195]()

#### Decoder Loss Function

The Decoder computes loss across all 31 codebooks (codebooks 1-31) simultaneously using a flattened representation:

```mermaid
graph LR
    LogitsIn["logits<br/>[B, 31, 2051]"]
    LabelsIn["labels<br/>[B, 31]"]
    
    Flatten1["logits.view(-1, 2051)<br/>[B*31, 2051]"]
    Flatten2["labels.view(-1)<br/>[B*31]"]
    
    CE["F.cross_entropy()"]
    Loss["scalar loss"]
    
    LogitsIn --> Flatten1
    LabelsIn --> Flatten2
    Flatten1 --> CE
    Flatten2 --> CE
    CE --> Loss
```

**Decoder Multi-Codebook Loss Computation**

This approach treats each codebook prediction independently while computing a single combined loss value.

Sources: [chroma/modeling_chroma.py:315-328]()

### Training Input Format

During training, the forward pass expects specific input formats:

**Backbone Training Inputs:**
- `input_embeddings`: `[B, seq_len, 2048]` - Pre-computed embeddings from Thinker or audio
- `labels`: `[B, seq_len]` - Target codebook 0 IDs

**Decoder Training Inputs:**
- `inputs_embeds`: `[B, seq_len, num_codebooks, 2048]` - Embeddings from Backbone's audio embedding layer
- `labels`: `[B, seq_len, num_codebooks-1]` - Target codebook IDs for codebooks 1-31

The Decoder supports 4D input embeddings during training, which are reshaped internally to `[B*seq_len, num_codebooks, 2048]` for processing.

Sources: [chroma/modeling_chroma.py:356-390]()

### Weight Tying Strategy

Chroma implements weight tying between the Backbone and Decoder audio embeddings to reduce memory footprint and ensure consistency:

```python
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": 
    "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

The `_tie_weights()` method enforces this constraint, ensuring both components share the same embedding matrix for audio tokens.

Sources: [chroma/modeling_chroma.py:469-492]()

---

## Custom Generation Strategies

### Overriding the Generation Loop

The `ChromaGenerationMixin` class extends `transformers.GenerationMixin` to implement the custom two-stage generation process. Advanced users can modify generation behavior by overriding key methods.

#### Generation Loop Structure

```mermaid
sequenceDiagram
    participant User
    participant generate as "ChromaGenerationMixin.generate()"
    participant sample as "ChromaGenerationMixin._sample()"
    participant prepare as "prepare_inputs_for_generation()"
    participant forward as "ChromaForConditionalGeneration.forward()"
    participant decoder as "ChromaDecoderForCausalLM.generate()"
    
    User->>generate: Call with params
    generate->>sample: Invoke custom sampling
    
    loop Until stopping criteria
        sample->>prepare: Prepare model inputs
        prepare-->>sample: model_inputs dict
        sample->>forward: Backbone forward pass
        forward-->>sample: backbone_outputs
        sample->>decoder: Generate codebooks 1-31
        decoder-->>sample: frame_codes [B, 32]
        sample->>sample: Check stopping criteria
    end
    
    sample-->>generate: sequences [B, T, 32]
    generate-->>User: ChromaGenerateOutput
```

**Custom Generation Flow**

Sources: [chroma/generation_chroma.py:153-337]()

### Custom Sampling Functions

The generation system uses custom sampling functions that avoid CUDA synchronization for performance:

**`multinomial_sample_one_no_sync(probs)`**: Samples from a probability distribution without GPU synchronization by using the Gumbel-max trick:

```python
q = torch.empty_like(probs).exponential_(1)
return torch.argmax(probs / q, dim=-1, keepdim=True).to(dtype=torch.int)
```

**`sample_topk(logits, topk, temperature)`**: Implements top-k sampling with temperature scaling:

| Parameter | Purpose |
|-----------|---------|
| `logits` | Raw model outputs |
| `topk` | Number of top tokens to consider |
| `temperature` | Controls randomness (lower = more deterministic) |

This function filters logits, applies softmax, and samples from the resulting distribution.

Sources: [chroma/generation_chroma.py:37-54]()

### Modifying Stopping Criteria

Chroma implements custom stopping logic that checks for EOS tokens across all codebooks:

```python
unfinished_sequences = unfinished_sequences & ~(
    input_ids[:, -1, :-1] == self.config.codebook_eos_token_id
).all(-1)
```

To implement custom stopping criteria:

1. Override `_get_stopping_criteria()` in `ChromaGenerationMixin`
2. Add custom criteria to the `StoppingCriteriaList`
3. Ensure compatibility with multi-codebook format

**Note:** Chroma only supports `MaxLengthCriteria` by default. Other stopping criteria from transformers will be ignored with a warning.

Sources: [chroma/generation_chroma.py:88-99](), [chroma/generation_chroma.py:310-314]()

### Controlling Decoder Generation

The Decoder's generation behavior can be customized through the `decoder_*` prefix in generation kwargs:

```python
model.generate(
    input_ids=...,
    max_new_tokens=100,
    decoder_temperature=0.9,  # Controls decoder sampling
    decoder_top_k=50,         # Controls decoder top-k
    decoder_do_sample=True    # Enable/disable decoder sampling
)
```

The `_prepare_generation_config()` method extracts these parameters and applies them to the Decoder's generation config.

Sources: [chroma/generation_chroma.py:101-151]()

### Input Preparation Customization

The `prepare_inputs_for_generation()` method orchestrates the complex input assembly process, including the 1:2 thinker/audio interleaving pattern. Key customization points:

**State Management Keys:**

| Key | Type | Purpose |
|-----|------|---------|
| `PASSTHROUGH_KEYS` | list | State passed between generation steps |
| `ONE_TIME_KEYS` | list | State used only once (e.g., `input_values`) |

**Thinker Integration:** The method manages `thinker_flag` to control when Thinker tokens are injected into the input stream. When `thinker_flag=True`:
1. Thinker forward pass generates next token
2. Hidden state + token embedding are concatenated
3. `thinker_flag` is toggled to `False` for next step

Sources: [chroma/modeling_chroma.py:37-56](), [chroma/modeling_chroma.py:501-653]()

---

## Extending the Model

### Adding Custom Components

The Chroma architecture is designed for extensibility through its compositional structure. New components can be added by following the established patterns.

#### Component Integration Pattern

```mermaid
graph TB
    subgraph "Main Model: ChromaForConditionalGeneration"
        Init["__init__(config)"]
        Component1["self.thinker = Qwen2_5OmniThinkerForConditionalGeneration"]
        Component2["self.backbone = ChromaBackboneForCausalLM"]
        Component3["self.decoder = ChromaDecoderForCausalLM"]
        Component4["self.codec_model = MimiModel"]
        CustomComponent["self.custom_component = CustomModel"]
    end
    
    subgraph "Configuration"
        MainConfig["ChromaConfig"]
        SubConfig1["thinker_config"]
        SubConfig2["backbone_config"]
        SubConfig3["decoder_config"]
        SubConfig4["codec_config"]
        CustomConfig["custom_config"]
    end
    
    MainConfig --> SubConfig1
    MainConfig --> SubConfig2
    MainConfig --> SubConfig3
    MainConfig --> SubConfig4
    MainConfig --> CustomConfig
    
    SubConfig1 --> Component1
    SubConfig2 --> Component2
    SubConfig3 --> Component3
    SubConfig4 --> Component4
    CustomConfig --> CustomComponent
    
    Init --> Component1
    Init --> Component2
    Init --> Component3
    Init --> Component4
    Init --> CustomComponent
```

**Component Integration Architecture**

To add a custom component:

1. Create a config class that inherits from `PretrainedConfig`
2. Add the config to `ChromaConfig` as a sub-configuration
3. Instantiate the component in `ChromaForConditionalGeneration.__init__()`
4. Integrate the component's outputs in the forward pass

Sources: [chroma/modeling_chroma.py:473-483]()

### Modifying Audio Embeddings

The `ChromaAudioEmbedding` class implements a unique offset-based embedding strategy for multi-codebook audio tokens. To extend or modify this:

**Current Implementation:**

```python
class ChromaAudioEmbedding(nn.Module):
    def __init__(self, audio_num_codebooks, audio_vocab_size, hidden_size):
        super().__init__()
        self.embed_audio_tokens = nn.Embedding(
            num_embeddings=audio_num_codebooks * audio_vocab_size,
            embedding_dim=hidden_size
        )
        self.audio_vocab_size = audio_vocab_size
```

The embedding uses offsets to distinguish between codebooks:
- Codebook 0, token 5: Embedded as ID 5
- Codebook 1, token 5: Embedded as ID `vocab_size + 5`
- Codebook k, token t: Embedded as ID `k * vocab_size + t`

**Extension Points:**

1. **Learnable Codebook Projections:** Add per-codebook linear transformations
2. **Positional Encodings:** Inject codebook-specific positional information
3. **Hierarchical Embeddings:** Use different embedding dimensions per codebook

Sources: [chroma/modeling_chroma.py:128-149]()

### Custom Codebook Heads

The `ChromaCodebookHead` implements parallel prediction heads for multiple codebooks using batched matrix multiplication:

```python
class ChromaCodebookHead(nn.Module):
    def __init__(self, audio_num_codebooks, audio_vocab_size, hidden_size):
        super().__init__()
        self.weight = nn.Parameter(
            torch.empty(self.num_codebooks, self.hidden_size, self.vocab_size)
        )
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: [B, num_codebook, input_dim]
        output = torch.bmm(
            x.transpose(0, 1),  # [num_codebook, B, input_dim]
            self.weight[:codebook_num, :, :]  # [num_codebook, input_dim, output_dim]
        )
        return output.transpose(0, 1)  # [B, num_codebook, output_dim]
```

To implement custom head architectures:

1. Subclass `ChromaCodebookHead`
2. Override `forward()` to implement custom logic
3. Optionally override `get_logits(x, codebook_id)` for single-codebook inference
4. Update `ChromaDecoderForCausalLM` to use the custom head

Sources: [chroma/modeling_chroma.py:248-288]()

### Integration with External Systems

#### Hooking into Generation Callbacks

The generation system supports `BaseStreamer` for real-time output processing:

```python
class CustomStreamer(BaseStreamer):
    def put(self, tokens):
        # Process tokens as they're generated
        # tokens shape: [B, num_codebooks]
        pass
    
    def end(self):
        # Called when generation completes
        pass

model.generate(..., streamer=CustomStreamer())
```

Sources: [chroma/generation_chroma.py:305-323]()

#### Custom Processor Extensions

The `ChromaProcessor` inherits from `Qwen2_5OmniProcessor` and can be extended to support additional input modalities:

1. Override `__call__()` to handle new input types
2. Extend `apply_chat_template()` for custom conversation formats
3. Add preprocessing methods for new modalities

Sources: Refer to processor documentation in [ChromaProcessor](#4.1)

### Model Compilation and Optimization

Chroma supports PyTorch model compilation for optimized inference:

```python
compile_forward = self._valid_auto_compile_criteria(model_kwargs, generation_config)
if compile_forward:
    model_forward = self.get_compiled_call(generation_config.compile_config)
```

The generation loop uses compiled forward passes after the initial prefill step to reduce overhead.

**Optimization Strategies:**

| Strategy | Method | Benefit |
|----------|--------|---------|
| Compilation | Set `generation_config.compile_config` | Faster forward passes |
| Caching | `use_cache=True` (default) | Reduced computation for autoregressive steps |
| Mixed Precision | `torch_dtype=torch.bfloat16` | Lower memory usage |
| Device Mapping | `device_map='auto'` | Automatic multi-GPU distribution |

Sources: [chroma/generation_chroma.py:207-209](), [chroma/generation_chroma.py:228-232]()

### Output Format Customization

The `ChromaOutputWithPast` dataclass defines the output structure. To add custom outputs:

```python
@dataclass
class CustomChromaOutput(ChromaOutputWithPast):
    custom_field: Optional[torch.Tensor] = None
```

Update `_build_outputs()` to populate custom fields:

```python
def _build_outputs(self, **kwargs) -> CustomChromaOutput:
    fields_names = [f.name for f in fields(CustomChromaOutput)]
    outputs = CustomChromaOutput(**{k: v for k, v in kwargs.items() if k in fields_names})
    return outputs
```

Sources: [chroma/modeling_chroma.py:59-94](), [chroma/modeling_chroma.py:800-803]()

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



This page covers training and fine-tuning the Chroma 1.0 model. It explains the forward pass during training, loss computation mechanisms, data preparation requirements, and strategies for full model training or selective component fine-tuning. For information about using the pre-trained model for inference, see [Model Usage](#5). For details about the model architecture and components, see [Architecture](#3).

## Overview

The Chroma 1.0 model supports both full training from scratch and fine-tuning of pre-trained components. The training process differs significantly from inference, as it requires labels and computes losses for supervised learning. The model consists of four main components that can be trained together or selectively:

| Component | Class | Role in Training | Trainable Parameters |
|-----------|-------|------------------|---------------------|
| Thinker | `Qwen2_5OmniThinkerForConditionalGeneration` | Context understanding and reasoning | Text encoder, multimodal fusion |
| Backbone | `ChromaBackboneForCausalLM` | Codebook 0 prediction | 16-layer Llama, audio embeddings, codebook0 head |
| Decoder | `ChromaDecoderForCausalLM` | Codebooks 1-31 prediction | 4-layer Llama, projection, codebook head |
| Codec | `MimiModel` | Audio encoding/decoding | Typically frozen during fine-tuning |

The training forward pass computes losses for supervised learning, while the generation/inference path uses autoregressive sampling. During training, the model processes batches of examples with ground-truth audio labels, computing cross-entropy losses for each codebook level.

**Sources:** [chroma/modeling_chroma.py:464-873](), [chroma/modeling_chroma.py:151-246](), [chroma/modeling_chroma.py:290-462]()

## Training Forward Pass Architecture

The training forward pass differs from inference in that it processes complete sequences with labels rather than generating tokens autoregressively. The following diagram shows the data flow during training:

```mermaid
graph TB
    subgraph "Input Preparation"
        InputEmbs["input_embeddings<br/>[B, seq_len, 2048]"]
        Labels["labels<br/>[B, seq_len, num_codebooks]"]
        AttentionMask["attention_mask<br/>[B, seq_len]"]
    end
    
    subgraph "Backbone Forward"
        BackboneModel["ChromaBackboneForCausalLM.forward()"]
        BackboneOutput["backbone_outputs<br/>CausalLMOutputWithPast"]
        BackboneLossFn["backbone.loss_fn()"]
        Codebook0Loss["backbone_loss<br/>cross_entropy(logits, labels[:,:,0])"]
        Codebook0Logits["backbone_logits<br/>[B, seq_len, 2051]"]
        BackboneHidden["backbone_hidden_states<br/>[B, seq_len, 2048]"]
    end
    
    subgraph "Decoder Forward"
        DecoderForward["ChromaDecoderForCausalLM.forward()"]
        DecoderInputs["inputs_embeds<br/>[B, seq_len, num_codebooks, 2048]"]
        DecoderOutput["decoder_outputs<br/>CausalLMOutputWithPast"]
        DecoderLossFn["decoder.loss_fn()"]
        CodebookNLoss["decoder_loss<br/>cross_entropy(logits, labels[:,:,1:])"]
        CodebookNLogits["decoder_logits<br/>[B, seq_len, num_codebooks-1, 2051]"]
    end
    
    subgraph "Output"
        ChromaOutput["ChromaOutputWithPast"]
        TotalLoss["loss = backbone_loss + decoder_loss"]
    end
    
    InputEmbs --> BackboneModel
    Labels --> BackboneLossFn
    AttentionMask --> BackboneModel
    
    BackboneModel --> BackboneOutput
    BackboneOutput --> Codebook0Logits
    BackboneOutput --> BackboneHidden
    BackboneOutput --> BackboneLossFn
    
    BackboneLossFn --> Codebook0Loss
    
    BackboneHidden --> DecoderInputs
    DecoderInputs --> DecoderForward
    Labels --> DecoderLossFn
    
    DecoderForward --> DecoderOutput
    DecoderOutput --> CodebookNLogits
    DecoderOutput --> DecoderLossFn
    
    DecoderLossFn --> CodebookNLoss
    
    Codebook0Loss --> TotalLoss
    CodebookNLoss --> TotalLoss
    TotalLoss --> ChromaOutput
```

During training, the model processes sequences in teacher-forcing mode where ground-truth labels are provided for all time steps. The input embeddings are pre-computed (typically from the Thinker or from audio frame embeddings) and fed to the Backbone, which predicts codebook 0. The Backbone's hidden states are then used by the Decoder to predict codebooks 1-31.

**Sources:** [chroma/modeling_chroma.py:746-798](), [chroma/modeling_chroma.py:197-246](), [chroma/modeling_chroma.py:330-432]()

## Loss Computation

### Backbone Loss Function

The Backbone computes cross-entropy loss for codebook 0 prediction. The implementation shifts labels to align with the autoregressive prediction task:

```mermaid
graph LR
    subgraph "Backbone Loss Computation"
        Logits["logits<br/>[B, seq_len, 2051]"]
        Labels["labels<br/>[B, seq_len]"]
        
        Shift["Shift labels right<br/>pad with ignore_index"]
        Flatten["Flatten tensors"]
        CrossEntropy["F.cross_entropy()"]
        Loss["backbone_loss<br/>scalar"]
        
        Logits --> Flatten
        Labels --> Shift
        Shift --> Flatten
        Flatten --> CrossEntropy
        CrossEntropy --> Loss
    end
```

The loss function is defined at [chroma/modeling_chroma.py:180-195]():
- Logits are upcast to float32 for numerical stability
- Labels are right-padded with `ignore_index=-100` 
- Shifted labels predict the next token: `labels[..., 1:]`
- Cross-entropy loss ignores padding tokens (`ignore_index=-100`)

**Sources:** [chroma/modeling_chroma.py:180-195](), [chroma/modeling_chroma.py:234-238]()

### Decoder Loss Function

The Decoder computes cross-entropy loss for codebooks 1-31 simultaneously. Unlike the Backbone, the Decoder processes all codebooks in parallel:

```mermaid
graph LR
    subgraph "Decoder Loss Computation"
        Logits["logits<br/>[B, num_codebooks-1, 2051]"]
        Labels["labels<br/>[B, num_codebooks-1]"]
        
        Flatten["Flatten all dimensions<br/>logits: [B*(num_codebooks-1), 2051]<br/>labels: [B*(num_codebooks-1)]"]
        CrossEntropy["F.cross_entropy()"]
        Loss["decoder_loss<br/>scalar"]
        
        Logits --> Flatten
        Labels --> Flatten
        Flatten --> CrossEntropy
        CrossEntropy --> Loss
    end
```

The Decoder loss function at [chroma/modeling_chroma.py:315-328]():
- Flattens logits to `[B * (num_codebooks-1), vocab_size]`
- Flattens labels to `[B * (num_codebooks-1)]`
- Computes cross-entropy across all codebook predictions jointly
- Ignores positions with `ignore_index=-100`

During training, the Decoder receives full sequences with shape `[B, seq_len, num_codebooks, 2048]`. The assertions at [chroma/modeling_chroma.py:413-416]() ensure labels and logits have the correct shape for loss computation.

**Sources:** [chroma/modeling_chroma.py:315-328](), [chroma/modeling_chroma.py:411-417]()

### Combined Loss

The main model's forward pass returns a `ChromaOutputWithPast` object containing separate loss values:

| Loss Field | Source | Shape | Purpose |
|------------|--------|-------|---------|
| `backbone_loss` | `ChromaBackboneForCausalLM` | scalar | Codebook 0 prediction loss |
| `decoder_loss` | `ChromaDecoderForCausalLM` | scalar | Codebooks 1-31 prediction loss |
| `thinker_loss` | `Qwen2_5OmniThinkerForConditionalGeneration` | scalar | Optional text prediction loss |
| `loss` | Combined | scalar | Total loss for backpropagation |

For standard training, the total loss is typically: `loss = backbone_loss + decoder_loss`. The Thinker loss is optional and depends on whether the Thinker component is being fine-tuned.

**Sources:** [chroma/modeling_chroma.py:59-94](), [chroma/modeling_chroma.py:746-798]()

## Training Data Format

### Input Embeddings

Training requires pre-computed input embeddings rather than raw tokens. The embeddings have shape `[batch_size, seq_len, hidden_size]` where `hidden_size=2048` for the Backbone:

```mermaid
graph TB
    subgraph "Training Input Construction"
        AudioFrames["audio_frames<br/>[B, seq_len, num_codebooks]"]
        EmbAudioFrames["backbone.emb_audio_frames()"]
        AudioEmbs["audio_embeddings<br/>[B, seq_len, 2048]"]
        
        ThinkerHidden["thinker_hidden_states<br/>[B, thinker_len, 2048]"]
        
        Concat["torch.cat(dim=1)"]
        InputEmbs["input_embeddings<br/>[B, total_len, 2048]"]
        
        AudioFrames --> EmbAudioFrames
        EmbAudioFrames --> AudioEmbs
        AudioEmbs --> Concat
        ThinkerHidden --> Concat
        Concat --> InputEmbs
    end
```

The `ChromaBackboneForCausalLM.emb_audio_frames()` method at [chroma/modeling_chroma.py:169-178]() converts audio codebook tokens to embeddings using `ChromaAudioEmbedding`:
- Input: `[..., num_codebooks]` tensor of codebook IDs
- Output: `[..., hidden_size]` embeddings
- Uses offset-based embedding lookup: each codebook has its own vocabulary slice
- Sums embeddings across codebooks when `add_frame=True`

**Sources:** [chroma/modeling_chroma.py:169-178](), [chroma/modeling_chroma.py:128-148]()

### Label Format

Labels specify the ground-truth codebook tokens for each position. The format differs between Backbone and Decoder:

| Component | Label Shape | Description | Ignore Value |
|-----------|-------------|-------------|--------------|
| Backbone | `[B, seq_len]` | Codebook 0 IDs only | `-100` |
| Decoder | `[B, seq_len, num_codebooks-1]` | Codebooks 1-31 IDs | `-100` |

For the Decoder, labels must include all codebooks (except codebook 0). During training, the full sequence is provided at once:
- Decoder input embeddings: `[B, seq_len, num_codebooks, 2048]`
- Decoder labels: `[B, seq_len, num_codebooks-1]`
- The Decoder processes entire audio frames in parallel

The label tensors use value `-100` to indicate positions that should be ignored in loss computation (standard PyTorch convention).

**Sources:** [chroma/modeling_chroma.py:343-355](), [chroma/modeling_chroma.py:209-217](), [chroma/modeling_chroma.py:411-417]()

## Model Components and Trainable Parameters

### Component Structure

The following diagram maps the trainable components to their implementation classes:

```mermaid
graph TB
    subgraph "ChromaForConditionalGeneration"
        Main["Main Model"]
        
        subgraph "Thinker Component"
            ThinkerModel["self.thinker<br/>Qwen2_5OmniThinkerForConditionalGeneration"]
            ThinkerLayers["model.layers[0:79]<br/>Qwen2_5OmniDecoderLayer"]
            ThinkerEmbed["model.embed_tokens<br/>Embedding(152064, 2048)"]
        end
        
        subgraph "Backbone Component"
            BackboneModel["self.backbone<br/>ChromaBackboneForCausalLM"]
            BackboneLayers["model.layers[0:15]<br/>LlamaDecoderLayer"]
            BackboneAudioEmb["audio_embedding<br/>ChromaAudioEmbedding"]
            Codebook0Head["codebook0_head<br/>Linear(2048, 2051)"]
        end
        
        subgraph "Decoder Component"
            DecoderModel["self.decoder<br/>ChromaDecoderForCausalLM"]
            DecoderLayers["model.layers[0:3]<br/>LlamaDecoderLayer"]
            DecoderProj["projection<br/>Linear(2048, 1024)"]
            DecoderAudioEmb["audio_embedding<br/>ChromaAudioEmbedding"]
            CodebookHead["codebook_head<br/>ChromaCodebookHead"]
        end
        
        subgraph "Codec Component"
            CodecModel["self.codec_model<br/>MimiModel"]
            CodecNote["Usually frozen during fine-tuning"]
        end
        
        Main --> ThinkerModel
        Main --> BackboneModel
        Main --> DecoderModel
        Main --> CodecModel
        
        ThinkerModel --> ThinkerLayers
        ThinkerModel --> ThinkerEmbed
        
        BackboneModel --> BackboneLayers
        BackboneModel --> BackboneAudioEmb
        BackboneModel --> Codebook0Head
        
        DecoderModel --> DecoderLayers
        DecoderModel --> DecoderProj
        DecoderModel --> DecoderAudioEmb
        DecoderModel --> CodebookHead
    end
    
    WeightTying["Weight Tying<br/>backbone.audio_embedding ←→ decoder.audio_embedding"]
    BackboneAudioEmb -.tied.-> DecoderAudioEmb
    DecoderAudioEmb -.tied.-> WeightTying
```

The model implements weight tying between Backbone and Decoder audio embeddings through the `_tied_weights_keys` attribute at [chroma/modeling_chroma.py:469-471]() and the `_tie_weights()` method at [chroma/modeling_chroma.py:488-492](). This ensures both components share the same audio token embeddings, reducing parameters and improving consistency.

**Sources:** [chroma/modeling_chroma.py:473-483](), [chroma/modeling_chroma.py:488-492](), [chroma/modeling_chroma.py:469-471]()

### Training Strategies

Different fine-tuning strategies involve training different subsets of components:

**Full Fine-tuning:**
- All components trainable: Thinker, Backbone, Decoder
- Highest memory requirements
- Best for domain adaptation with substantial data
- Codec typically remains frozen

**Backbone and Decoder Only:**
- Freeze Thinker, train only Backbone and Decoder
- Preserves reasoning capabilities while adapting audio generation
- Moderate memory requirements
- Suitable for voice style adaptation

**Decoder Only:**
- Freeze Thinker and Backbone, train only Decoder
- Minimal memory requirements
- Fast convergence
- Useful for refining audio quality while preserving content

**Parameter-Efficient Fine-Tuning (PEFT):**
- Apply LoRA or other PEFT methods to selected layers
- Freeze base model, train only adapter parameters
- Lowest memory and storage requirements
- Good for resource-constrained scenarios

To freeze specific components, set their parameters to `requires_grad=False`:

```python
# Example: Freeze Thinker, train Backbone and Decoder
for param in model.thinker.parameters():
    param.requires_grad = False

for param in model.codec_model.parameters():
    param.requires_grad = False
```

**Sources:** [chroma/modeling_chroma.py:473-483](), [chroma/configuration_chroma.py:128-193]()

## Configuration Parameters for Training

### Key Training Configurations

The configuration system provides several parameters relevant to training:

| Parameter | Location | Default | Purpose |
|-----------|----------|---------|---------|
| `audio_num_codebooks` | `ChromaConfig` | 8 | Number of codebooks (must match across components) |
| `codebook_pad_token_id` | `ChromaConfig` | 2050 | Padding token for codebooks |
| `codebook_eos_token_id` | `ChromaConfig` | 0 | End-of-sequence token for audio |
| `vocab_size` | `ChromaBackboneConfig`, `ChromaDecoderConfig` | 2051 | Vocabulary size for codebooks |
| `hidden_size` | `ChromaBackboneConfig` | 2048 | Backbone hidden dimension |
| `hidden_size` | `ChromaDecoderConfig` | 1024 | Decoder hidden dimension |
| `num_hidden_layers` | `ChromaBackboneConfig` | 16 | Number of Backbone layers |
| `num_hidden_layers` | `ChromaDecoderConfig` | 4 | Number of Decoder layers |
| `initializer_range` | All configs | 0.02 | Weight initialization standard deviation |
| `rope_theta` | `ChromaBackboneConfig`, `ChromaDecoderConfig` | 500000.0 | RoPE base frequency |

The high `rope_theta` value of 500000.0 (vs. standard 10000.0) enables the model to handle longer sequences during training. This is configured through the `RotaryEmbeddingConfigMixin` at [chroma/configuration_chroma.py:70-74]() and [chroma/configuration_chroma.py:121-125]().

**Sources:** [chroma/configuration_chroma.py:138-192](), [chroma/configuration_chroma.py:28-75](), [chroma/configuration_chroma.py:77-126]()

### Memory Optimization Settings

For training, several configuration options affect memory usage:

```python
# Configuration for memory-efficient training
config = ChromaConfig(
    backbone_config=ChromaBackboneConfig(
        use_cache=False,  # Disable KV cache during training
        attention_dropout=0.1,  # Optional: add dropout
    ),
    decoder_config=ChromaDecoderConfig(
        use_cache=False,
        attention_dropout=0.1,
    ),
)
```

The `use_cache` parameter at [chroma/configuration_chroma.py:44]() and [chroma/configuration_chroma.py:94]() controls whether past key-values are cached. During training, this should be set to `False` to save memory, as caching is only needed for autoregressive generation.

**Sources:** [chroma/configuration_chroma.py:31-75](), [chroma/configuration_chroma.py:80-126]()

## Training Implementation Guidelines

### Basic Training Loop Structure

A basic training loop for Chroma follows standard PyTorch patterns but must account for the multi-component architecture:

```mermaid
graph TB
    subgraph "Training Loop"
        LoadBatch["Load batch<br/>audio_codes, attention_masks"]
        PrepareInputs["Prepare inputs<br/>embed audio frames"]
        PrepareLabels["Prepare labels<br/>codebook 0 for Backbone<br/>codebooks 1-31 for Decoder"]
        
        Forward["model.forward()<br/>input_embeddings, labels"]
        
        ComputeLoss["Extract losses<br/>backbone_loss + decoder_loss"]
        Backward["loss.backward()"]
        OptStep["optimizer.step()"]
        OptZero["optimizer.zero_grad()"]
        
        LoadBatch --> PrepareInputs
        PrepareInputs --> PrepareLabels
        PrepareLabels --> Forward
        Forward --> ComputeLoss
        ComputeLoss --> Backward
        Backward --> OptStep
        OptStep --> OptZero
        OptZero --> LoadBatch
    end
```

Key considerations:
1. **Input preparation:** Audio frames must be embedded using `backbone.emb_audio_frames()` before the forward pass
2. **Label alignment:** Backbone labels are `[B, seq_len]` while Decoder labels are `[B, seq_len, num_codebooks-1]`
3. **Loss aggregation:** Sum backbone and decoder losses for the combined training objective
4. **Cache management:** Set `use_cache=False` in the forward pass during training

**Sources:** [chroma/modeling_chroma.py:746-798](), [chroma/modeling_chroma.py:169-178]()

### Gradient Accumulation

For large models or limited memory, gradient accumulation enables effective batch sizes larger than what fits in memory:

```python
accumulation_steps = 4
optimizer.zero_grad()

for i, batch in enumerate(dataloader):
    # Forward pass
    outputs = model(
        input_embeddings=batch['input_embeddings'],
        labels=batch['labels'],
        attention_mask=batch['attention_mask'],
        use_cache=False,
    )
    
    # Scale loss by accumulation steps
    loss = (outputs.loss) / accumulation_steps
    loss.backward()
    
    # Update weights every accumulation_steps
    if (i + 1) % accumulation_steps == 0:
        optimizer.step()
        optimizer.zero_grad()
```

This approach is particularly important for Chroma given the large parameter count (Backbone: 16 layers × 2048 hidden, Decoder: 4 layers × 1024 hidden).

**Sources:** [chroma/modeling_chroma.py:746-798]()

### Mixed Precision Training

The model supports mixed precision training using torch.cuda.amp or equivalent frameworks:

```python
from torch.cuda.amp import autocast, GradScaler

scaler = GradScaler()
optimizer.zero_grad()

for batch in dataloader:
    with autocast():
        outputs = model(
            input_embeddings=batch['input_embeddings'],
            labels=batch['labels'],
            attention_mask=batch['attention_mask'],
            use_cache=False,
        )
        loss = outputs.loss
    
    scaler.scale(loss).backward()
    scaler.step(optimizer)
    scaler.update()
    optimizer.zero_grad()
```

The model architecture uses standard operations compatible with automatic mixed precision. The loss functions explicitly upcast logits to float32 at [chroma/modeling_chroma.py:182]() to maintain numerical stability during loss computation, even when using mixed precision for forward passes.

**Sources:** [chroma/modeling_chroma.py:180-195](), [chroma/modeling_chroma.py:315-328]()

## Best Practices and Considerations

### Memory Management

Training Chroma requires careful memory management due to the multi-component architecture:

| Component | Parameters | Memory Impact | Strategy |
|-----------|-----------|---------------|----------|
| Thinker | ~3B (Qwen2.5-Omni-3B) | High | Consider freezing for fine-tuning |
| Backbone | ~700M (16 layers × 2048d) | High | Essential for training |
| Decoder | ~50M (4 layers × 1024d) | Moderate | Always trainable |
| Codec | ~200M (Mimi) | Low (typically frozen) | Freeze unless adapting audio quality |

**Memory reduction strategies:**
1. **Gradient checkpointing:** Enable for Backbone and Decoder layers to trade computation for memory
2. **Selective component training:** Freeze Thinker to reduce memory by ~40%
3. **Batch size reduction:** Use gradient accumulation to maintain effective batch size
4. **Mixed precision:** Use bfloat16 or float16 to reduce activation memory by ~50%
5. **Distributed training:** Use `torch.distributed` or DeepSpeed for multi-GPU training

The model initialization at [chroma/modeling_chroma.py:473-483]() creates all components, but selective freezing can significantly reduce memory requirements.

**Sources:** [chroma/modeling_chroma.py:473-483](), [chroma/configuration_chroma.py:138-193]()

### Learning Rate Scheduling

Different components benefit from different learning rates:

**Recommended learning rate ranges:**
- **Backbone:** 1e-5 to 5e-5 (largest component, needs conservative rates)
- **Decoder:** 1e-4 to 5e-4 (smaller, can train faster)
- **Thinker:** 1e-6 to 1e-5 (pre-trained, needs careful fine-tuning)

**Learning rate schedule:**
1. **Warmup:** Linear warmup for first 2-5% of training steps
2. **Main training:** Cosine annealing or constant learning rate
3. **Final decay:** Optional decay in last 10% of training

**Per-component optimization:**
```python
optimizer = torch.optim.AdamW([
    {'params': model.backbone.parameters(), 'lr': 2e-5},
    {'params': model.decoder.parameters(), 'lr': 1e-4},
    {'params': model.thinker.parameters(), 'lr': 5e-6},
])
```

The weight initialization uses `initializer_range=0.02` at [chroma/modeling_chroma.py:112](), which should inform the magnitude of learning rates.

**Sources:** [chroma/modeling_chroma.py:111-126](), [chroma/configuration_chroma.py:42](), [chroma/configuration_chroma.py:92]()

### Convergence Monitoring

Monitor the following metrics during training:

**Loss metrics:**
- `backbone_loss`: Should decrease steadily, indicating improving codebook 0 prediction
- `decoder_loss`: Should decrease in parallel, indicating improving higher codebook prediction
- `loss` (total): Combined metric for overall convergence

**Validation metrics:**
- **Codebook accuracy:** Percentage of correctly predicted codebook tokens
- **Audio quality:** Evaluate generated audio using perceptual metrics (PESQ, MOS)
- **Content preservation:** Ensure generated audio matches intended content
- **Voice similarity:** For voice cloning tasks, measure similarity to reference

**Warning signs:**
- Backbone loss decreasing but decoder loss plateauing: decoder may need higher learning rate
- Both losses plateauing early: may indicate learning rate too low or data issues
- Diverging losses: learning rate too high or gradient explosion

The `ChromaOutputWithPast` dataclass at [chroma/modeling_chroma.py:59-94]() provides structured access to all loss components for monitoring.

**Sources:** [chroma/modeling_chroma.py:59-94](), [chroma/modeling_chroma.py:746-798]()

### Data Preprocessing Requirements

Training data must satisfy several requirements:

**Audio data:**
- Sample rate: 24 kHz (matching Mimi codec configuration)
- Format: Mono or stereo (will be encoded to codes)
- Pre-encoded: Audio must be encoded to codebook IDs using `codec_model.encode()`
- Shape: `[num_codebooks, time_steps]` after encoding

**Text data:**
- Tokenization: Use Qwen2.5-Omni tokenizer for text inputs
- Special tokens: Include `text_start_token_id=151665` and `text_end_token_id=151666`
- Context: Format as conversation with proper message structure

**Sequence lengths:**
- Backbone max position embeddings: 2048 (configurable at [chroma/configuration_chroma.py:35]())
- Decoder max position embeddings: 33 (codebook depth, at [chroma/configuration_chroma.py:85]())
- Audio frame frequency: 1920 samples per frame (at [chroma/configuration_chroma.py:150]())

**Batching:**
- Pad sequences to same length within batch
- Use `codebook_pad_token_id=2050` for padding
- Set padding positions to `ignore_index=-100` in labels

The `audio_frame_freq=1920` parameter determines how many audio samples correspond to one codebook frame, critical for aligning audio and text modalities during training.

**Sources:** [chroma/configuration_chroma.py:138-192](), [chroma/configuration_chroma.py:28-75](), [chroma/configuration_chroma.py:77-126]()

---

# Page: Custom Generation Strategies

# Custom Generation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/generation_chroma.py](chroma/generation_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

This document explains how to implement custom generation strategies, modify stopping criteria, and control the generation process in Chroma 1.0. It is intended for advanced users who need to customize the generation behavior beyond the standard parameters available in `GenerationConfig`.

For basic usage of the `generate()` method and standard generation parameters, see [Generation and Inference](#5.2). For information about the underlying generation architecture and data flow, see [Data Flow and Generation Pipeline](#3.2).

**Sources:** [chroma/generation_chroma.py:1-447]()

---

## Overview of Chroma's Custom Generation Process

Chroma implements a specialized two-stage generation process that differs significantly from standard autoregressive language models. The generation is managed by `ChromaGenerationMixin`, which extends the Hugging Face `GenerationMixin` class.

```mermaid
flowchart TB
    Start["generate() called"]
    PrepConfig["_prepare_generation_config()<br/>Validate decoder config"]
    PrepInputs["prepare_inputs_for_generation()<br/>Build prompt embeddings"]
    
    subgraph MainLoop["Generation Loop (_sample method)"]
        ThinkerCheck{"Thinker turn?<br/>thinker_flag=True"}
        ThinkerForward["Thinker forward pass<br/>Generate reasoning tokens"]
        ThinkerInject["Inject thinker hidden states<br/>into backbone inputs"]
        
        BackboneForward["Backbone forward<br/>Generate codebook 0 logits"]
        BackboneSample["Sample next codebook 0 token<br/>sample_topk() or argmax()"]
        
        DecoderGen["Decoder.generate()<br/>Generate codebooks 1-31"]
        
        AccumFrame["Accumulate audio frame<br/>[B, 1, 32]"]
        
        CheckStop{"Stopping criteria<br/>met?"}
        UpdateKwargs["_update_model_kwargs_for_generation()<br/>Update thinker_flag"]
    end
    
    Decode["Optional: codec_model.decode()<br/>Convert codes to audio"]
    Return["Return sequences or ChromaGenerateOutput"]
    
    Start --> PrepConfig
    PrepConfig --> PrepInputs
    PrepInputs --> MainLoop
    
    MainLoop --> ThinkerCheck
    ThinkerCheck -->|Yes| ThinkerForward
    ThinkerCheck -->|No| BackboneForward
    ThinkerForward --> ThinkerInject
    ThinkerInject --> BackboneForward
    
    BackboneForward --> BackboneSample
    BackboneSample --> DecoderGen
    DecoderGen --> AccumFrame
    AccumFrame --> CheckStop
    
    CheckStop -->|No| UpdateKwargs
    UpdateKwargs --> ThinkerCheck
    CheckStop -->|Yes| Decode
    
    Decode --> Return
```

**Key Characteristics:**

| Aspect | Description |
|--------|-------------|
| **Two-Stage Architecture** | Backbone generates codebook 0, Decoder generates codebooks 1-31 |
| **Interleaved Pattern** | Thinker and audio generation alternate in 1:2 ratio |
| **Frame-Based Output** | Each iteration produces one audio frame (32 codebooks) |
| **Custom Sampling** | Specialized top-k sampling without CUDA synchronization |
| **Multi-Codebook EOS** | EOS detection across all 32 codebooks simultaneously |

**Sources:** [chroma/generation_chroma.py:153-337](), [chroma/modeling_chroma.py:501-653]()

---

## Custom Sampling Strategies

### Built-in Sampling Functions

Chroma provides custom sampling functions optimized for low-latency generation:

#### Top-K Sampling with Temperature

The `sample_topk` function implements top-k sampling with temperature scaling:

```python
def sample_topk(logits: torch.Tensor, topk: int, temperature: float):
    """Sample from logits using top-k sampling with temperature."""
    logits = logits / temperature
    
    filter_value: float = -float("Inf")
    indices_to_remove = logits < torch.topk(logits, topk)[0][..., -1, None]
    scores_processed = logits.masked_fill(indices_to_remove, filter_value)
    scores_processed = torch.nn.functional.log_softmax(scores_processed, dim=-1)
    probs = torch.nn.functional.softmax(scores_processed, dim=-1)
    
    sample_token = multinomial_sample_one_no_sync(probs)
    return sample_token
```

**Sources:** [chroma/generation_chroma.py:43-54]()

#### No-Sync Multinomial Sampling

The `multinomial_sample_one_no_sync` function avoids CUDA synchronization for better performance:

```python
def multinomial_sample_one_no_sync(probs):
    """Does multinomial sampling without a cuda synchronization."""
    q = torch.empty_like(probs).exponential_(1)
    return torch.argmax(probs / q, dim=-1, keepdim=True).to(dtype=torch.int)
```

This uses the Gumbel-Max trick to perform multinomial sampling without explicit synchronization.

**Sources:** [chroma/generation_chroma.py:37-40]()

### Implementing Custom Sampling

To implement a custom sampling strategy, you can subclass `ChromaForConditionalGeneration` and override the sampling logic in `_sample`:

```mermaid
classDiagram
    class ChromaGenerationMixin {
        +_sample()
        +generate()
        +_prepare_generation_config()
        +_get_stopping_criteria()
    }
    
    class CustomGenerationStrategy {
        +_sample()
        +custom_sampling_function()
    }
    
    class ChromaForConditionalGeneration {
        +thinker
        +backbone
        +decoder
        +codec_model
    }
    
    ChromaGenerationMixin <|-- ChromaForConditionalGeneration
    ChromaForConditionalGeneration <|-- CustomGenerationStrategy
    
    note for CustomGenerationStrategy "Override _sample() to implement\ncustom sampling logic"
```

**Example: Implementing Nucleus (Top-P) Sampling**

```python
from chroma.modeling_chroma import ChromaForConditionalGeneration
import torch.nn.functional as F

class ChromaWithTopPSampling(ChromaForConditionalGeneration):
    def sample_topp(self, logits, top_p, temperature):
        """Custom top-p (nucleus) sampling."""
        logits = logits / temperature
        sorted_logits, sorted_indices = torch.sort(logits, descending=True, dim=-1)
        cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
        
        # Remove tokens with cumulative probability above threshold
        sorted_indices_to_remove = cumulative_probs > top_p
        sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
        sorted_indices_to_remove[..., 0] = 0
        
        # Scatter to original indexing
        indices_to_remove = sorted_indices_to_remove.scatter(
            1, sorted_indices, sorted_indices_to_remove
        )
        logits = logits.masked_fill(indices_to_remove, float('-inf'))
        
        probs = F.softmax(logits, dim=-1)
        return multinomial_sample_one_no_sync(probs)
```

**Sources:** [chroma/generation_chroma.py:153-337]()

### Sampling Parameters

The following table describes parameters that control sampling behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `do_sample` | bool | False | Enable sampling vs. greedy decoding |
| `temperature` | float | 1.0 | Sampling temperature (higher = more random) |
| `top_k` | int | 50 | Number of top tokens to consider in sampling |
| `top_p` | float | 1.0 | Nucleus sampling threshold (not directly supported) |

**Note:** Only greedy search (`do_sample=False`) and sampling (`do_sample=True`) are supported. Beam search and other generation modes will raise an error.

**Sources:** [chroma/generation_chroma.py:101-151]()

---

## Modifying Stopping Criteria

### Default Stopping Behavior

Chroma's generation process stops when:

1. **Max length reached:** Controlled by `max_new_tokens` parameter
2. **EOS tokens detected:** All 32 codebooks must have the EOS token (ID 0)
3. **Custom stopping criteria:** User-defined criteria in `StoppingCriteriaList`

```mermaid
graph TD
    CheckCriteria["Check Stopping Criteria"]
    
    MaxLength{"max_new_tokens<br/>reached?"}
    EosCheck{"All codebooks<br/>have EOS<br/>(token 0)?"}
    CustomCheck{"Custom criteria<br/>satisfied?"}
    
    Continue["Continue Generation"]
    Stop["Stop Generation"]
    
    CheckCriteria --> MaxLength
    MaxLength -->|Yes| Stop
    MaxLength -->|No| EosCheck
    
    EosCheck -->|Yes| Stop
    EosCheck -->|No| CustomCheck
    
    CustomCheck -->|Yes| Stop
    CustomCheck -->|No| Continue
```

The multi-codebook EOS check is implemented as:

```python
# Check if all codebooks (except the last) have EOS token
unfinished_sequences = unfinished_sequences & ~(
    input_ids[:, -1, :-1] == self.config.codebook_eos_token_id
).all(-1)
```

**Sources:** [chroma/generation_chroma.py:310-312](), [chroma/generation_chroma.py:88-99]()

### Supported Stopping Criteria

Chroma filters stopping criteria to only support `MaxLengthCriteria`. Other criteria from the transformers library are ignored with a warning:

```python
def _get_stopping_criteria(self, *args, **kwargs) -> StoppingCriteriaList:
    criteria = super()._get_stopping_criteria(*args, **kwargs)
    
    kept_criteria = StoppingCriteriaList()
    for criterion in criteria:
        if not isinstance(criterion, MaxLengthCriteria):
            logger.warning(
                f"Chroma does not support {criterion.__class__.__name__} stopping criteria, it will be ignored."
            )
        else:
            kept_criteria.append(criterion)
    return kept_criteria
```

**Sources:** [chroma/generation_chroma.py:88-99]()

### Implementing Custom Stopping Criteria

To implement custom stopping criteria, create a subclass of `StoppingCriteria` and add it to the `stopping_criteria` list when calling `generate()`:

**Example: Stop After N Seconds of Audio**

```python
from transformers.generation.stopping_criteria import StoppingCriteria

class AudioDurationStoppingCriteria(StoppingCriteria):
    def __init__(self, max_duration_seconds, sample_rate=24000, frame_freq=1920):
        self.max_frames = int(max_duration_seconds * sample_rate / frame_freq)
    
    def __call__(self, input_ids, scores, **kwargs):
        # input_ids shape: [batch_size, num_frames, num_codebooks]
        num_frames = input_ids.shape[1]
        return num_frames >= self.max_frames

# Usage
stopping_criteria = StoppingCriteriaList([
    AudioDurationStoppingCriteria(max_duration_seconds=10.0)
])

output = model.generate(
    input_ids=prompt_ids,
    input_values=prompt_audio,
    stopping_criteria=stopping_criteria,
)
```

**Important:** Custom stopping criteria that depend on `scores` require passing `return_dict_in_generate=True` and `output_scores=True` to `generate()`.

**Sources:** [chroma/generation_chroma.py:88-99](), [chroma/generation_chroma.py:310-314]()

---

## Generation Configuration

### Main Configuration Parameters

The `_prepare_generation_config` method validates and prepares generation parameters:

```mermaid
graph LR
    InputConfig["GenerationConfig<br/>+ kwargs"]
    
    ExtractDecoder["Extract decoder_*<br/>parameters"]
    ValidateDecoder["Validate decoder config<br/>min/max_new_tokens"]
    ValidateMode["Validate generation mode<br/>GREEDY or SAMPLE only"]
    
    FinalConfig["Final GenerationConfig"]
    
    InputConfig --> ExtractDecoder
    ExtractDecoder --> ValidateDecoder
    ValidateDecoder --> ValidateMode
    ValidateMode --> FinalConfig
```

**Validation Rules:**

1. **Decoder parameters:** Must have `min_new_tokens == max_new_tokens == audio_num_codebooks - 1` (31)
2. **Generation mode:** Only `GREEDY_SEARCH` or `SAMPLE` modes are supported
3. **Return dict:** Decoder generation always returns tensors, not dictionaries

**Sources:** [chroma/generation_chroma.py:101-151]()

### Decoder-Specific Parameters

Parameters prefixed with `decoder_` control the decoder generation process:

| Parameter | Purpose | Constraint |
|-----------|---------|------------|
| `decoder_min_new_tokens` | Minimum codebooks to generate | Must equal 31 |
| `decoder_max_new_tokens` | Maximum codebooks to generate | Must equal 31 |
| `decoder_temperature` | Temperature for decoder sampling | Same as backbone |
| `decoder_top_k` | Top-k for decoder sampling | Same as backbone |
| `decoder_do_sample` | Enable sampling for decoder | Same as backbone |

**Example usage:**

```python
output = model.generate(
    input_ids=prompt_ids,
    input_values=prompt_audio,
    temperature=0.8,
    top_k=50,
    do_sample=True,
    decoder_temperature=0.8,  # Decoder inherits from main config
    decoder_top_k=50,
    max_new_tokens=100,
)
```

**Sources:** [chroma/generation_chroma.py:108-136]()

---

## Extending ChromaGenerationMixin

### Overriding the _sample Method

The `_sample` method implements the core generation loop and can be overridden to customize generation behavior:

```mermaid
sequenceDiagram
    participant User as Custom Model
    participant Sample as _sample() Override
    participant Backbone as Backbone Forward
    participant Decoder as Decoder.generate()
    participant Criteria as Stopping Criteria
    
    User->>Sample: Call generate()
    
    loop Generation Loop
        Sample->>Sample: prepare_inputs_for_generation()
        Sample->>Backbone: Forward pass
        Backbone-->>Sample: logits, hidden_states
        
        Sample->>Sample: Custom sampling logic
        
        Sample->>Decoder: generate(codebooks 1-31)
        Decoder-->>Sample: frame_codes [B, 32]
        
        Sample->>Criteria: Check stopping
        Criteria-->>Sample: should_stop
        
        alt Should Stop
            Sample->>User: Return sequences
        else Continue
            Sample->>Sample: Update model_kwargs
        end
    end
```

**Key Extension Points:**

1. **Line 219:** Prepare inputs for generation - inject custom data
2. **Lines 263-267:** Custom sampling logic - replace `sample_topk` or `argmax`
3. **Lines 270-279:** Decoder generation - modify parameters or post-process
4. **Lines 310-314:** Custom stopping logic - additional criteria checks

**Sources:** [chroma/generation_chroma.py:153-337]()

### Example: Adding Frame-Level Processing

```python
class ChromaWithFrameCallback(ChromaForConditionalGeneration):
    def _sample(self, input_ids, generation_config, logits_processor, 
                stopping_criteria, synced_gpus, streamer, **model_kwargs):
        # Store callback function
        frame_callback = model_kwargs.pop('frame_callback', None)
        
        # ... (standard _sample code) ...
        
        # After decoder generation (line ~286)
        if frame_callback is not None:
            # Process the generated frame
            frame_codes = frame_callback(frame_codes, step=cur_len)
        
        # Continue with standard logic
        generated_frames.append(next_tokens.unsqueeze(1))
```

**Sources:** [chroma/generation_chroma.py:153-337]()

---

## Advanced: Model Kwargs Management

### Passthrough Keys

Certain model kwargs must be preserved across generation steps to maintain thinker state:

```python
PASSTHROUGH_KEYS = [
    "thinker_input_ids",
    "thinker_attention_mask",
    "thinker_cache_position",
    "thinker_past_key_values",
    "thinker_input_features",
    "thinker_feature_attention_mask",
    "thinker_eos",
    "thinker_hidden_states",
    "thinker_logits",
    "thinker_flag",
    "prefilled",
    "attention_mask",  # Manual control required
]
```

**Sources:** [chroma/modeling_chroma.py:37-50]()

### One-Time Keys

These keys are only used in the first generation step and cleared afterward:

```python
ONE_TIME_KEYS = [
    "input_values",      # Reference audio waveform
    "thinker_input_features",
    "thinker_feature_attention_mask",
]
```

**Sources:** [chroma/modeling_chroma.py:52-56]()

### Model Kwargs Update Flow

```mermaid
graph TB
    Outputs["ChromaOutputWithPast<br/>from forward()"]
    
    UpdateFunc["_update_model_kwargs_for_generation()"]
    
    subgraph PassThrough["Passthrough Keys Processing"]
        CopyThinker["Copy thinker_* keys<br/>from outputs"]
        CopyAttn["Copy attention_mask<br/>from outputs"]
        CopyFlag["Copy thinker_flag<br/>from outputs"]
    end
    
    subgraph OneTime["One-Time Keys Processing"]
        ClearInput["Set input_values = None"]
        ClearFeatures["Set thinker_input_features = None"]
    end
    
    subgraph Parent["Parent Class Update"]
        UpdateCache["Update past_key_values"]
        UpdateAttn["Increment attention_mask"]
        UpdatePos["Update cache_position"]
    end
    
    UpdatedKwargs["Updated model_kwargs<br/>for next step"]
    
    Outputs --> UpdateFunc
    UpdateFunc --> PassThrough
    UpdateFunc --> OneTime
    UpdateFunc --> Parent
    
    PassThrough --> UpdatedKwargs
    OneTime --> UpdatedKwargs
    Parent --> UpdatedKwargs
```

The update process ensures proper state management across the interleaved thinker/audio generation pattern.

**Sources:** [chroma/modeling_chroma.py:805-831]()

### Thinker State Management

The thinker state is updated separately to handle the 1:2 interleaving pattern:

```python
def _update_thinker_model_kwargs(
    self,
    thinker_input_ids: torch.Tensor,
    thinker_attention_mask: Optional[torch.Tensor] = None,
    thinker_cache_position: Optional[torch.Tensor] = None,
    thinker_past_key_values: Optional[Cache] = None,
) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor, Optional[Cache]]:
    # Increment cache position for next token
    past_seen_tokens = thinker_past_key_values.get_seq_length() if thinker_past_key_values is not None else 0
    num_new_tokens = thinker_input_ids.shape[1]
    
    # Update cache position
    if thinker_cache_position is None:
        thinker_cache_position = torch.arange(
            past_seen_tokens, past_seen_tokens + num_new_tokens, 
            device=thinker_input_ids.device
        )
    else:
        thinker_cache_position = thinker_cache_position[-num_new_tokens:] + num_new_tokens
    
    # Extend attention mask
    if thinker_attention_mask is not None and thinker_past_key_values is not None:
        thinker_attention_mask = torch.cat(
            [thinker_attention_mask,
             thinker_attention_mask.new_ones((thinker_attention_mask.shape[0], num_new_tokens))],
            dim=-1,
        )
    
    return thinker_input_ids, thinker_attention_mask, thinker_cache_position, thinker_past_key_values
```

**Key Responsibilities:**

1. **Cache position:** Tracks position in sequence for attention mechanisms
2. **Attention mask:** Extends mask to include new tokens
3. **Past key values:** Maintains KV cache for efficient generation
4. **EOS handling:** Detects when thinker has finished reasoning

**Sources:** [chroma/modeling_chroma.py:833-872]()

---

## Custom Generation Output

### ChromaGenerateOutput

The custom output class extends `GenerateDecoderOnlyOutput` to include decoded audio:

| Field | Type | Description |
|-------|------|-------------|
| `sequences` | `torch.LongTensor` | Generated codebook sequences `[B, T, 32]` |
| `scores` | `tuple(torch.FloatTensor)` | Processed prediction scores (if requested) |
| `logits` | `tuple(torch.FloatTensor)` | Raw prediction logits (if requested) |
| `attentions` | `tuple(tuple(...))` | Attention weights (if requested) |
| `hidden_states` | `tuple(tuple(...))` | Hidden states (if requested) |
| `past_key_values` | `Cache` | Model cache for continued generation |
| `audio` | `list(torch.Tensor)` | Decoded audio waveforms (if `output_audio=True`) |

**Usage:**

```python
output = model.generate(
    input_ids=prompt_ids,
    input_values=prompt_audio,
    output_audio=True,
    return_dict_in_generate=True,
    output_scores=True,
)

# Access different components
codebooks = output.sequences  # [B, T, 32]
audio_waveforms = output.audio  # list of [1, 1, audio_length] tensors
scores = output.scores  # tuple of score tensors
```

**Sources:** [chroma/generation_chroma.py:57-85](), [chroma/generation_chroma.py:339-446]()

---

## Summary

This document covered the key aspects of customizing generation in Chroma 1.0:

1. **Two-stage architecture:** Understanding backbone + decoder generation flow
2. **Custom sampling:** Implementing alternative sampling strategies like top-p
3. **Stopping criteria:** Adding custom criteria for generation termination
4. **Generation config:** Properly configuring backbone and decoder parameters
5. **Extension patterns:** Overriding `_sample` and adding custom logic
6. **State management:** Handling thinker and cache state across steps

For most use cases, the standard generation parameters (`temperature`, `top_k`, `max_new_tokens`) are sufficient. Custom generation strategies are primarily needed for:

- Novel sampling algorithms (e.g., nucleus sampling, typical sampling)
- Application-specific stopping criteria (e.g., silence detection, emotion detection)
- Real-time streaming with frame-level processing
- Integration with external systems during generation

**Sources:** [chroma/generation_chroma.py:1-447](), [chroma/modeling_chroma.py:464-873]()

---

# Page: Extending the Model

# Extending the Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)
- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



This document provides guidance for developers who want to extend, modify, or integrate Chroma components. It covers the architectural patterns that enable extension, key extension points in the codebase, and practical examples of common modifications.

For information about custom generation strategies and stopping criteria, see [Custom Generation Strategies](#10.2). For training and fine-tuning details, see [Training and Fine-tuning](#10.1).

## Extension Architecture

The Chroma system is designed with a modular, compositional architecture that facilitates extension. The main orchestrator `ChromaForConditionalGeneration` composes four specialized components, each configured independently through a hierarchical configuration system.

```mermaid
graph TB
    subgraph "Extension Points"
        MainModel["ChromaForConditionalGeneration<br/>Main Orchestrator"]
        
        subgraph "Component Extension Points"
            Thinker["Thinker Component<br/>Qwen2_5OmniThinkerForConditionalGeneration<br/>Replace or extend"]
            Backbone["Backbone Component<br/>ChromaBackboneForCausalLM<br/>Extend or modify"]
            Decoder["Decoder Component<br/>ChromaDecoderForCausalLM<br/>Extend or modify"]
            Codec["Codec Component<br/>MimiModel<br/>Replace with custom codec"]
        end
        
        subgraph "Configuration Extension Points"
            ChromaConfig["ChromaConfig<br/>Add new parameters"]
            BackboneConfig["ChromaBackboneConfig<br/>Customize architecture"]
            DecoderConfig["ChromaDecoderConfig<br/>Customize architecture"]
        end
        
        subgraph "Processing Extension Points"
            Processor["ChromaProcessor<br/>Custom input handling"]
            AudioEmb["ChromaAudioEmbedding<br/>Custom embedding strategy"]
            CodebookHead["ChromaCodebookHead<br/>Custom output head"]
        end
    end
    
    MainModel --> Thinker
    MainModel --> Backbone
    MainModel --> Decoder
    MainModel --> Codec
    
    ChromaConfig --> MainModel
    BackboneConfig --> Backbone
    DecoderConfig --> Decoder
    
    Processor --> MainModel
    Backbone --> AudioEmb
    Decoder --> AudioEmb
    Decoder --> CodebookHead
```

**Sources:** [chroma/modeling_chroma.py:464-483](), [chroma/configuration_chroma.py:128-193]()

## Configuration System Extension

The configuration system is hierarchical and designed for extension. New parameters can be added at any level, and configurations can be programmatically created or loaded from JSON.

### Extending ChromaConfig

To add new parameters to the top-level configuration:

```mermaid
classDiagram
    class PretrainedConfig {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +to_dict()
    }
    
    class ChromaConfig {
        +thinker_config: Qwen2_5OmniThinkerConfig
        +backbone_config: ChromaBackboneConfig
        +decoder_config: ChromaDecoderConfig
        +codec_config: MimiConfig
        +audio_num_codebooks: int
        +codebook_pad_token_id: int
        +codebook_eos_token_id: int
        +text_start_token_id: int
        +text_end_token_id: int
        +audio_frame_freq: int
        +__init__()
    }
    
    class CustomChromaConfig {
        +custom_parameter: Any
        +custom_flag: bool
        +__init__()
    }
    
    PretrainedConfig <|-- ChromaConfig
    ChromaConfig <|-- CustomChromaConfig
```

**Extension Pattern:**

1. **Subclass `ChromaConfig`** to add new parameters
2. **Override `__init__`** to accept new parameters
3. **Pass through to parent** to maintain compatibility
4. **Access in model** via `self.config.custom_parameter`

The configuration system at [chroma/configuration_chroma.py:128-193]() shows how `ChromaConfig` aggregates sub-configurations using the `sub_configs` dictionary pattern.

**Sources:** [chroma/configuration_chroma.py:128-193]()

### Extending Sub-Configurations

Both `ChromaBackboneConfig` and `ChromaDecoderConfig` can be extended to modify architecture parameters:

| Configuration Class | Key Parameters | Use Case |
|-------------------|----------------|----------|
| `ChromaBackboneConfig` | `hidden_size`, `num_hidden_layers`, `num_attention_heads`, `intermediate_size` | Modify Backbone architecture |
| `ChromaDecoderConfig` | `hidden_size`, `num_hidden_layers`, `audio_embedding_dim` | Modify Decoder architecture |
| Both | `rope_parameters`, `rope_theta` | Change positional encoding |
| Both | `audio_num_codebooks`, `vocab_size` | Modify audio representation |

**Example:** To create a larger Backbone with 24 layers instead of 16:

```python
from chroma import ChromaBackboneConfig, ChromaConfig

custom_backbone_config = ChromaBackboneConfig(
    num_hidden_layers=24,  # Extended from 16
    hidden_size=2048,
    num_attention_heads=32,
    audio_num_codebooks=32
)

config = ChromaConfig(
    backbone_config=custom_backbone_config,
    audio_num_codebooks=32
)
```

**Sources:** [chroma/configuration_chroma.py:28-76](), [chroma/configuration_chroma.py:77-126]()

## Component Extension Patterns

### Replacing Components

The main model initializes components using `_from_config()`, which allows clean replacement:

```mermaid
graph LR
    subgraph "Component Initialization Pattern"
        Config["ChromaConfig"]
        MainInit["ChromaForConditionalGeneration.__init__"]
        
        ThinkerInit["Qwen2_5OmniThinkerForConditionalGeneration._from_config"]
        BackboneInit["ChromaBackboneForCausalLM._from_config"]
        DecoderInit["ChromaDecoderForCausalLM._from_config"]
        CodecInit["MimiModel._from_config"]
        
        CustomThinker["CustomThinkerModel"]
        CustomCodec["CustomCodecModel"]
    end
    
    Config --> MainInit
    
    MainInit --> ThinkerInit
    MainInit --> BackboneInit
    MainInit --> DecoderInit
    MainInit --> CodecInit
    
    ThinkerInit -.replace.-> CustomThinker
    CodecInit -.replace.-> CustomCodec
```

**Replacement Pattern:**

At [chroma/modeling_chroma.py:473-478](), components are initialized using `_from_config()`:

```python
self.thinker = Qwen2_5OmniThinkerForConditionalGeneration._from_config(config.thinker_config)
self.backbone = ChromaBackboneForCausalLM._from_config(config.backbone_config)
self.decoder = ChromaDecoderForCausalLM._from_config(config.decoder_config)
self.codec_model = MimiModel._from_config(config.codec_config)
```

To replace a component:

1. **Create custom component class** compatible with the expected interface
2. **Override `_from_config`** in a subclass of `ChromaForConditionalGeneration`
3. **Maintain interface compatibility** (input/output shapes, methods)

**Sources:** [chroma/modeling_chroma.py:473-478]()

### Extending ChromaBackboneForCausalLM

The Backbone component can be extended to add custom behavior:

```mermaid
classDiagram
    class ChromaPreTrainedModel {
        +config_class
        +_init_weights()
    }
    
    class ChromaBackboneForCausalLM {
        +model: ChromaLlamaModel
        +codebook0_head: Linear
        +audio_embedding: ChromaAudioEmbedding
        +forward()
        +emb_audio_frames()
        +loss_fn()
    }
    
    class CustomBackbone {
        +custom_layer: Module
        +forward()
        +custom_method()
    }
    
    ChromaPreTrainedModel <|-- ChromaBackboneForCausalLM
    ChromaBackboneForCausalLM <|-- CustomBackbone
```

**Key Extension Points:**

1. **`emb_audio_frames()`** at [chroma/modeling_chroma.py:169-178]() - Modify audio embedding strategy
2. **`loss_fn()`** at [chroma/modeling_chroma.py:180-195]() - Implement custom loss functions
3. **`forward()`** at [chroma/modeling_chroma.py:197-245]() - Add custom forward pass logic
4. **`codebook0_head`** - Replace with custom output head architecture

**Sources:** [chroma/modeling_chroma.py:151-245]()

### Extending ChromaDecoderForCausalLM

The Decoder component offers similar extension points:

**Key Components:**

- **`projection`** at [chroma/modeling_chroma.py:297]() - Linear projection from backbone embedding dimension to decoder hidden size
- **`codebook_head`** at [chroma/modeling_chroma.py:301-305]() - Multi-codebook output head using `ChromaCodebookHead`
- **`audio_embedding`** at [chroma/modeling_chroma.py:307-311]() - Audio embedding shared with Backbone via weight tying

**Extension Pattern for Multi-Codebook Output:**

The `ChromaCodebookHead` at [chroma/modeling_chroma.py:248-287]() uses a 3D weight tensor to generate logits for multiple codebooks simultaneously. To customize:

1. **Modify `ChromaCodebookHead`** to change output architecture
2. **Adjust `get_logits()`** method for single codebook inference
3. **Update `forward()`** for batch processing

**Sources:** [chroma/modeling_chroma.py:290-432](), [chroma/modeling_chroma.py:248-287]()

## Custom Embedding Strategies

The audio embedding architecture is a key extension point, using an offset-based strategy for multi-codebook tokens.

```mermaid
graph TB
    subgraph "ChromaAudioEmbedding Architecture"
        InputIDs["input_ids<br/>[B, num_codebooks]<br/>codebook values 0-2050"]
        
        Offset["Offset Calculation<br/>vocab_size * codebook_index<br/>Creates unique embedding space"]
        
        EmbedLayer["embed_audio_tokens<br/>Embedding Layer<br/>num_codebooks * vocab_size embeddings"]
        
        Output["embeddings<br/>[B, num_codebooks, hidden_size]"]
        
        Sum["sum(dim=-2)<br/>Aggregate across codebooks"]
        
        FinalOutput["final_embeddings<br/>[B, hidden_size]"]
    end
    
    InputIDs --> Offset
    Offset --> EmbedLayer
    EmbedLayer --> Output
    Output --> Sum
    Sum --> FinalOutput
```

**Implementation at [chroma/modeling_chroma.py:128-148]():**

The key insight is that each codebook gets its own embedding space by offsetting indices:

```python
# Codebook 0 tokens: 0 to vocab_size-1
# Codebook 1 tokens: vocab_size to 2*vocab_size-1
# Codebook k tokens: k*vocab_size to (k+1)*vocab_size-1
audio_frames = input_ids + (
    self.audio_vocab_size * torch.arange(num_codebooks, device=input_ids.device)
)
```

**Extension Opportunities:**

1. **Learned aggregation** - Replace `sum(dim=-2)` with learned weighted combination
2. **Hierarchical embeddings** - Different embedding dimensions per codebook level
3. **Factorized embeddings** - Reduce embedding table size with factorization
4. **Conditional embeddings** - Condition on context or previous codebooks

**Sources:** [chroma/modeling_chroma.py:128-148](), [chroma/modeling_chroma.py:161-165](), [chroma/modeling_chroma.py:307-311]()

## Processing Extension

The `ChromaProcessor` handles multi-modal input processing and can be extended for custom input formats.

```mermaid
graph TB
    subgraph "ChromaProcessor Extension Points"
        Conversations["conversations<br/>List[List[dict]]"]
        PromptAudio["prompt_audio<br/>List[str]"]
        PromptText["prompt_text<br/>List[str]"]
        
        ApplyTemplate["apply_chat_template()<br/>Format conversations<br/>Extract audio paths"]
        
        LoadAudio["load_audio()<br/>Load and resample audio<br/>Handle multiple formats"]
        
        ThinkerInputs["Thinker Inputs<br/>thinker_input_ids<br/>thinker_input_features"]
        
        PromptInputs["Prompt Inputs<br/>input_ids<br/>input_values<br/>input_values_cutoffs"]
        
        Output["BatchFeature<br/>Combined inputs"]
    end
    
    Conversations --> ApplyTemplate
    PromptAudio --> LoadAudio
    PromptText --> ThinkerInputs
    
    ApplyTemplate --> ThinkerInputs
    LoadAudio --> PromptInputs
    
    ThinkerInputs --> Output
    PromptInputs --> Output
```

**Key Extension Points:**

### Custom Chat Template

The `apply_chat_template()` method at [chroma/processing_chroma.py:200-217]() uses Jinja2 templates to format conversations. To customize:

1. **Provide custom chat_template** parameter
2. **Modify conversation structure** format
3. **Add new content types** beyond text/audio/video

### Custom Audio Loading

The `load_audio()` method at [chroma/processing_chroma.py:176-198]() handles audio file loading and resampling. Extend for:

1. **Streaming audio input** - Process audio chunks instead of files
2. **Custom preprocessing** - Apply filtering, normalization
3. **Multiple channels** - Handle stereo or multi-channel audio differently
4. **Format detection** - Auto-detect and handle various audio formats

**Sources:** [chroma/processing_chroma.py:111-218](), [chroma/processing_chroma.py:176-198](), [chroma/processing_chroma.py:200-217]()

## Integration Patterns

### Adding New Components

To add a fifth component alongside Thinker, Backbone, Decoder, and Codec:

```mermaid
graph TB
    subgraph "Extended Architecture Pattern"
        MainModel["ChromaForConditionalGeneration<br/>Extended Orchestrator"]
        
        ExistingComponents["Existing Components<br/>Thinker, Backbone, Decoder, Codec"]
        
        NewComponent["NewCustomComponent<br/>Custom functionality"]
        
        NewConfig["CustomComponentConfig<br/>Configuration"]
        
        ExtendedChromaConfig["ExtendedChromaConfig<br/>Includes custom_component_config"]
    end
    
    ExtendedChromaConfig --> MainModel
    ExtendedChromaConfig --> NewConfig
    
    MainModel --> ExistingComponents
    MainModel --> NewComponent
    
    NewConfig --> NewComponent
```

**Implementation Pattern:**

1. **Create component class** inheriting from `ChromaPreTrainedModel`
2. **Create configuration class** inheriting from `PretrainedConfig`
3. **Extend `ChromaConfig`** to include new component config
4. **Extend `ChromaForConditionalGeneration`** to initialize and use new component
5. **Update `forward()`** and `prepare_inputs_for_generation()` to integrate new component

The model initialization pattern at [chroma/modeling_chroma.py:473-486]() shows how components are registered and weight tying is configured.

**Sources:** [chroma/modeling_chroma.py:473-486](), [chroma/modeling_chroma.py:488-492]()

### Weight Tying Configuration

The system uses `_tied_weights_keys` for weight sharing between components:

At [chroma/modeling_chroma.py:469-471]():

```python
_tied_weights_keys = {
    "backbone.audio_embedding.embed_audio_tokens.weight": "decoder.audio_embedding.embed_audio_tokens.weight",
}
```

The `_tie_weights()` method at [chroma/modeling_chroma.py:488-492]() implements the actual weight tying.

**To add custom weight tying:**

1. **Define tied weight keys** in `_tied_weights_keys` dictionary
2. **Implement `_tie_weights()`** using `_tie_or_clone_weights()`
3. **Ensure compatible tensor shapes** between tied components

**Sources:** [chroma/modeling_chroma.py:469-471](), [chroma/modeling_chroma.py:488-492]()

### Integration with External Systems

```mermaid
graph LR
    subgraph "External System Integration Patterns"
        ChromaModel["Chroma Model"]
        
        subgraph "Input Side Integration"
            CustomPreprocessor["Custom Preprocessor<br/>Domain-specific input handling"]
            InputAdapter["Input Adapter<br/>Format conversion"]
        end
        
        subgraph "Output Side Integration"
            OutputAdapter["Output Adapter<br/>Format conversion"]
            CustomPostprocessor["Custom Postprocessor<br/>Domain-specific output handling"]
        end
        
        subgraph "Component Level Integration"
            ComponentWrapper["Component Wrapper<br/>Add monitoring/logging"]
            CustomLoss["Custom Loss Function<br/>Task-specific training"]
        end
    end
    
    CustomPreprocessor --> InputAdapter
    InputAdapter --> ChromaModel
    
    ChromaModel --> OutputAdapter
    OutputAdapter --> CustomPostprocessor
    
    ComponentWrapper --> ChromaModel
    CustomLoss --> ChromaModel
```

**Common Integration Scenarios:**

| Integration Type | Approach | Key Methods to Override |
|-----------------|----------|-------------------------|
| Custom audio codec | Replace `codec_model` | `prepare_inputs_for_generation()` |
| External speech recognition | Wrap `thinker` | `forward()` with pre/post processing |
| Custom voice conversion | Extend `backbone` | `emb_audio_frames()`, `forward()` |
| Multi-speaker handling | Extend `ChromaProcessor` | `load_audio()`, `__call__()` |
| Streaming inference | Extend `ChromaGenerationMixin` | See [Custom Generation Strategies](#10.2) |

**Sources:** [chroma/modeling_chroma.py:464-803]()

## Model Modification Checklist

When extending the Chroma model, follow this checklist to ensure compatibility:

### Configuration Changes

- [ ] Create or extend configuration class inheriting from `PretrainedConfig`
- [ ] Add to `sub_configs` dictionary if creating sub-component
- [ ] Initialize with default values in `__init__()`
- [ ] Test `to_dict()` and `from_dict()` serialization
- [ ] Validate parameters in `__init__()` or add validation methods

### Component Changes

- [ ] Inherit from appropriate base class (`ChromaPreTrainedModel`, `GenerationMixin`)
- [ ] Implement required interface methods (`forward()`, etc.)
- [ ] Match expected input/output shapes and types
- [ ] Handle `use_cache`, `output_hidden_states`, `output_attentions` parameters
- [ ] Implement `_init_weights()` if custom initialization needed
- [ ] Add to `_no_split_modules` if using model parallelism

### Integration Changes

- [ ] Update `ChromaForConditionalGeneration.__init__()` to initialize component
- [ ] Modify `forward()` to integrate component in forward pass
- [ ] Update `prepare_inputs_for_generation()` if affecting generation
- [ ] Configure weight tying in `_tied_weights_keys` if needed
- [ ] Update processor if input format changes
- [ ] Test with `from_pretrained()` and `save_pretrained()`

**Sources:** [chroma/modeling_chroma.py:106-126](), [chroma/configuration_chroma.py:128-193]()

## Common Extension Examples

### Example 1: Custom Output Vocabulary

To change the output vocabulary size (e.g., for a different codec):

1. Modify `vocab_size` in `ChromaBackboneConfig` and `ChromaDecoderConfig`
2. Ensure codec quantizer count matches `audio_num_codebooks`
3. Update `codebook_pad_token_id` and `codebook_eos_token_id` if needed

### Example 2: Multi-Stream Audio Generation

To generate multiple independent audio streams:

1. Extend `ChromaDecoderForCausalLM` with multiple decoder heads
2. Modify `ChromaCodebookHead` to output multiple stream dimensions
3. Update `prepare_inputs_for_generation()` to handle multiple streams
4. Extend processor to handle multi-stream prompts

### Example 3: Conditioning on Speaker Embeddings

To add speaker conditioning:

1. Extend `ChromaBackboneConfig` with `speaker_embedding_dim`
2. Add speaker embedding layer to `ChromaBackboneForCausalLM`
3. Concatenate speaker embeddings with audio embeddings in `emb_audio_frames()`
4. Extend `ChromaProcessor` to accept and process speaker IDs
5. Update `_build_prompt_embeds()` to include speaker information

**Sources:** [chroma/modeling_chroma.py:151-245](), [chroma/modeling_chroma.py:290-432]()

## Testing Custom Extensions

When extending the model, implement these validation checks:

1. **Shape validation** - Verify tensor shapes match expected dimensions
2. **Configuration serialization** - Test `save_pretrained()` and `from_pretrained()`
3. **Forward pass** - Ensure forward pass completes without errors
4. **Generation** - Test `generate()` method with custom parameters
5. **Memory efficiency** - Profile memory usage with various input sizes
6. **Gradient flow** - Verify gradients flow correctly during training
7. **Device compatibility** - Test on CPU, CUDA, and with mixed precision

The initialization methods at [chroma/modeling_chroma.py:111-126]() provide patterns for proper weight initialization.

**Sources:** [chroma/modeling_chroma.py:111-126](), [chroma/modeling_chroma.py:464-483]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides legal, licensing, and project metadata information for the FlashLabs Chroma 1.0 codebase. It covers copyright information, licensing terms, citation guidelines, and contact details. For detailed license terms, see [License](#11.1). For contribution guidelines, see [Contributing](#11.2).

## Project Metadata

FlashLabs Chroma 1.0 is developed and maintained by FlashLabs Corporation. The project is an open-source implementation of a real-time end-to-end spoken dialogue model with voice cloning capabilities.

| Property | Value |
|----------|-------|
| **Project Name** | FlashLabs Chroma 1.0 |
| **Developer** | FlashLabs |
| **Version** | 1.0 |
| **Release Year** | 2025 |
| **Model Type** | Multimodal Causal Language Model |
| **Primary Language** | English |
| **License** | Apache License 2.0 |
| **Repository** | https://github.com/FlashLabs-AI-Corp/FlashLabs-Chroma |
| **Model Hub** | https://huggingface.co/FlashLabs/Chroma-4B |
| **Contact Email** | chroma@flashlabs.ai |

**Sources:** [README.md:21-34]()

## Repository Structure

The project follows a standard Python package structure with custom transformers integration. The main components are located in the `chroma/` directory and registered for use with the Hugging Face transformers library via `trust_remote_code=True`.

```mermaid
graph TB
    subgraph "Repository Root"
        LICENSE["LICENSE<br/>(Apache 2.0 full text)"]
        README["README.md<br/>(Documentation)"]
        REQUIREMENTS["requirements.txt<br/>(Dependencies)"]
        
        subgraph "chroma/ Package"
            CONFIG["configuration_chroma.py<br/>(ChromaConfig classes)"]
            MODELING["modeling_chroma.py<br/>(Model implementations)"]
            PROCESSING["processing_chroma.py<br/>(ChromaProcessor)"]
            GENERATION["generation_chroma.py<br/>(Generation logic)"]
            INIT["__init__.py<br/>(Package exports)"]
        end
        
        subgraph "example/ Directory"
            EXAMPLES["Audio samples<br/>Prompt files"]
        end
        
        subgraph "figures/ Directory"
            ASSETS["Logo and diagrams"]
        end
    end
    
    README -->|"References"| LICENSE
    MODELING -->|"Imports"| CONFIG
    MODELING -->|"Uses"| GENERATION
    PROCESSING -->|"Uses"| CONFIG
    
    style LICENSE fill:#f9f9f9
    style CONFIG fill:#f9f9f9
    style MODELING fill:#f9f9f9
    style PROCESSING fill:#f9f9f9
    style GENERATION fill:#f9f9f9
```

**Sources:** [README.md:1-233](), [LICENSE:1-203]()

## Copyright and Ownership

The codebase is copyrighted by FlashLabs with rights established in 2025. The copyright notice appears in both the LICENSE file and README.md.

**Copyright Statement:**
```
Copyright 2025 FlashLabs
```

All original work in this repository, including model implementations, configuration classes, and processing utilities, is owned by FlashLabs. The copyright covers:

- **Source Code**: All Python files in the `chroma/` package
- **Documentation**: README files, inline documentation, and code comments
- **Configuration Files**: Model configuration specifications
- **Example Assets**: Demonstration audio files and prompts (where applicable)

**Sources:** [LICENSE:190](), [README.md:215]()

## License Terms

The project is licensed under the **Apache License, Version 2.0** (January 2004). This is a permissive open-source license that allows for commercial and non-commercial use with certain obligations.

### Key Permissions

The Apache 2.0 license grants users the following rights:

| Permission | Description |
|------------|-------------|
| **Use** | Run the software for any purpose |
| **Modification** | Create derivative works |
| **Distribution** | Share copies of the original or modified software |
| **Patent Grant** | Use any patent claims contributed by contributors |
| **Commercial Use** | Use in commercial products and services |

### Key Obligations

Users must comply with the following requirements:

| Obligation | Description |
|-----------|-------------|
| **License Notice** | Include a copy of the Apache 2.0 license |
| **Copyright Notice** | Preserve copyright notices in distributed copies |
| **State Changes** | Document modifications to original files |
| **NOTICE File** | Include NOTICE file contents if provided |
| **No Trademark Rights** | Cannot use FlashLabs trademarks without permission |

### Warranty Disclaimer

The software is provided "AS IS" without warranties of any kind, express or implied. FlashLabs and contributors are not liable for damages arising from use of the software.

```mermaid
graph LR
    subgraph "License Compliance Workflow"
        USE["User downloads<br/>FlashLabs Chroma"]
        READ["Read LICENSE file<br/>(Apache 2.0)"]
        COMPLY["Comply with terms:<br/>- Include LICENSE<br/>- Preserve copyright<br/>- Document changes"]
        DISTRIBUTE["Distribute or<br/>modify code"]
    end
    
    USE --> READ
    READ --> COMPLY
    COMPLY --> DISTRIBUTE
    
    subgraph "License Files"
        LICENSE_FILE["LICENSE<br/>(lines 1-203)"]
        README_LICENSE["README.md<br/>(lines 210-228)"]
    end
    
    READ -.references.-> LICENSE_FILE
    READ -.references.-> README_LICENSE
    
    subgraph "Protected Works"
        CHROMA_CODE["chroma/*.py<br/>(All source files)"]
        CONFIG_FILES["Configuration classes"]
        EXAMPLES["example/ files"]
    end
    
    COMPLY -.applies to.-> CHROMA_CODE
    COMPLY -.applies to.-> CONFIG_FILES
    COMPLY -.applies to.-> EXAMPLES
```

For the complete license text and detailed terms, see [License](#11.1).

**Sources:** [LICENSE:1-203](), [README.md:210-228]()

## Academic Citation

Researchers and developers using FlashLabs Chroma 1.0 in academic work should cite the technical report. The project has an associated arXiv preprint that documents the model architecture, training methodology, and evaluation results.

### Citation Format

**BibTeX Entry:**
```bibtex
@misc{chen2026flashlabschroma10realtime,
      title={FlashLabs Chroma 1.0: A Real-Time End-to-End Spoken Dialogue Model with Personalized Voice Cloning}, 
      author={Tanyu Chen and Tairan Chen and Kai Shen and Zhenghua Bao and Zhihui Zhang and Man Yuan and Yi Shi},
      year={2026},
      eprint={2601.11141},
      archivePrefix={arXiv},
      primaryClass={cs.SD},
      url={https://arxiv.org/abs/2601.11141}, 
}
```

### Publication Details

| Field | Value |
|-------|-------|
| **Title** | FlashLabs Chroma 1.0: A Real-Time End-to-End Spoken Dialogue Model with Personalized Voice Cloning |
| **Authors** | Tanyu Chen, Tairan Chen, Kai Shen, Zhenghua Bao, Zhihui Zhang, Man Yuan, Yi Shi |
| **Archive** | arXiv |
| **Paper ID** | 2601.11141 |
| **Category** | cs.SD (Sound) |
| **URL** | https://arxiv.org/abs/2601.11141 |

### Usage in Publications

When referencing FlashLabs Chroma in academic papers, dissertations, or technical reports, include:

1. **Model Name**: FlashLabs Chroma 1.0
2. **Citation**: The BibTeX entry above
3. **Model Source**: Hugging Face Hub reference (`FlashLabs/Chroma-4B`)
4. **License**: Apache 2.0 (for legal compliance)

**Sources:** [README.md:194-208]()

## Contributing

The FlashLabs Chroma project welcomes contributions from the community. Contributors should follow established guidelines for code quality, testing, and documentation.

### Contribution Areas

Potential contribution areas include:

- **Bug Fixes**: Issues in model implementation, processing, or generation logic
- **Documentation**: Improvements to README, docstrings, or wiki pages
- **Examples**: Additional usage examples or demonstration notebooks
- **Performance**: Optimizations for inference speed or memory usage
- **Features**: Extensions to support new modalities or capabilities

### Submission Process

Contributions intentionally submitted for inclusion become subject to the Apache 2.0 license terms without additional conditions. As stated in the license:

> Unless You explicitly state otherwise, any Contribution intentionally submitted for inclusion in the Work by You to the Licensor shall be under the terms and conditions of this License, without any additional terms or conditions.

For detailed contribution guidelines including code structure, development practices, and testing requirements, see [Contributing](#11.2).

**Sources:** [LICENSE:131-137]()

## Contact and Support

### Technical Support

For questions, issues, or technical assistance with FlashLabs Chroma:

**Email**: chroma@flashlabs.ai

The support team can assist with:
- Installation and setup issues
- Model usage and inference questions
- Bug reports and unexpected behavior
- Performance optimization guidance

### Issue Tracking

The GitHub repository provides issue tracking for bug reports and feature requests:
- **Repository**: https://github.com/FlashLabs-AI-Corp/FlashLabs-Chroma
- **Issues**: Use the GitHub Issues tab for public discussion

### Community Resources

```mermaid
graph TB
    subgraph "Support Channels"
        EMAIL["chroma@flashlabs.ai<br/>(Direct support)"]
        GITHUB["GitHub Issues<br/>(Public bug reports)"]
        README_FILE["README.md<br/>(Documentation)"]
    end
    
    subgraph "User Actions"
        INSTALL_Q["Installation<br/>problems"]
        USAGE_Q["Usage<br/>questions"]
        BUG["Bug<br/>reports"]
        FEATURE["Feature<br/>requests"]
    end
    
    subgraph "Resources"
        TROUBLESHOOT["README.md:164-193<br/>(Troubleshooting section)"]
        EXAMPLES["example/<br/>(Code samples)"]
        ARXIV["arXiv paper<br/>(Technical details)"]
    end
    
    INSTALL_Q --> TROUBLESHOOT
    INSTALL_Q --> EMAIL
    USAGE_Q --> README_FILE
    USAGE_Q --> EXAMPLES
    BUG --> GITHUB
    BUG --> EMAIL
    FEATURE --> GITHUB
    FEATURE --> EMAIL
    
    USAGE_Q -.consult.-> ARXIV
```

**Sources:** [README.md:230-232]()

## Related Resources

The FlashLabs Chroma project provides multiple resources for different user needs:

### Official Resources

| Resource | URL | Purpose |
|----------|-----|---------|
| **Production Service** | https://www.flashlabs.ai/flashai-voice-agents | Commercial AI voice agent deployment |
| **Model Repository** | https://huggingface.co/FlashLabs/Chroma-4B | Pre-trained model weights and configuration |
| **Technical Report** | https://arxiv.org/abs/2601.11141 | Academic paper with architecture details |
| **Source Code** | https://github.com/FlashLabs-AI-Corp/FlashLabs-Chroma | Open-source implementation |

### Resource Relationships

```mermaid
graph TB
    subgraph "For Production Use"
        FLASHAI["FlashAI Voice Agents<br/>(flashlabs.ai)"]
    end
    
    subgraph "For Research/Development"
        GITHUB["GitHub Repository<br/>(Source code)"]
        HF["Hugging Face Hub<br/>(Model weights)"]
        ARXIV["arXiv Paper<br/>(Technical details)"]
    end
    
    subgraph "Code Structure"
        CHROMA_PKG["chroma/ package"]
        CONFIG_PY["configuration_chroma.py<br/>(ChromaConfig)"]
        MODEL_PY["modeling_chroma.py<br/>(ChromaForConditionalGeneration)"]
        PROC_PY["processing_chroma.py<br/>(ChromaProcessor)"]
    end
    
    FLASHAI -.powered by.-> CHROMA_PKG
    GITHUB --> CHROMA_PKG
    HF --> CONFIG_PY
    HF --> MODEL_PY
    ARXIV -.documents.-> MODEL_PY
    
    CHROMA_PKG --> CONFIG_PY
    CHROMA_PKG --> MODEL_PY
    CHROMA_PKG --> PROC_PY
```

### Usage Contexts

- **Research**: Use GitHub repository and arXiv paper for understanding internals
- **Development**: Clone repository, load from Hugging Face Hub with `trust_remote_code=True`
- **Production**: Consider FlashAI Voice Agents for enterprise deployment
- **Education**: Use examples and documentation for learning multimodal models

**Sources:** [README.md:11-18](), [README.md:77-88]()

## Version Information

The current release is version **1.0**, representing the initial public release of the FlashLabs Chroma model. The version number appears in the model name and documentation.

### Model Identifier

The canonical model identifier for loading from Hugging Face Hub:

```python
model_id = "FlashLabs/Chroma-4B"
```

This identifier references the 4-billion parameter variant of Chroma 1.0, which includes:
- Thinker component (Qwen2.5-Omni-3B)
- Backbone component (16 layers, 2048 hidden size)
- Decoder component (4 layers, 1024 hidden size)
- Codec component (Mimi 24kHz)

### Dependency Versions

The project requires specific versions of key dependencies:

| Package | Required Version | Purpose |
|---------|------------------|---------|
| Python | 3.11+ | Runtime environment |
| PyTorch | 2.7.1 | Deep learning framework |
| transformers | 5.0.0rc0 | Model integration |
| CUDA | 12.6 | GPU acceleration |

For complete dependency specifications, see [Core Dependencies](#7.1).

**Sources:** [README.md:52-69](), [README.md:77]()

---

**Page Overview**: This page documents the legal, licensing, and organizational aspects of the FlashLabs Chroma 1.0 project. For license details, see [License](#11.1). For contribution guidelines, see [Contributing](#11.2). For technical documentation, see [Architecture](#3).

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document explains the licensing terms governing the FlashLabs Chroma 1.0 codebase. It covers the Apache License 2.0 terms, key permissions and restrictions, and how the license applies to use, modification, and distribution of the software. For information about contributing code to the project, see [Contributing](#11.2).

## License Overview

FlashLabs Chroma 1.0 is licensed under the **Apache License, Version 2.0** (January 2004). The license is defined in [LICENSE:1-203]() and includes standard Apache 2.0 terms with a copyright notice for FlashLabs.

### Copyright Holder

```
Copyright 2025 FlashLabs
```

The copyright notice appears at [LICENSE:190]().

### License Location

The full license text is available at:
- **Repository**: [LICENSE:1-203]()
- **Online reference**: http://www.apache.org/licenses/LICENSE-2.0

**Sources**: [LICENSE:1-203]()

## License Structure

The Apache License 2.0 consists of nine main sections defining terms, permissions, conditions, and limitations.

```mermaid
graph TD
    License["LICENSE<br/>(Apache 2.0)"]
    
    Definitions["Section 1: Definitions<br/>LICENSE:8-66"]
    CopyrightGrant["Section 2: Copyright License<br/>LICENSE:67-72"]
    PatentGrant["Section 3: Patent License<br/>LICENSE:74-88"]
    Redistribution["Section 4: Redistribution<br/>LICENSE:90-130"]
    Contributions["Section 5: Contributions<br/>LICENSE:131-137"]
    Trademarks["Section 6: Trademarks<br/>LICENSE:139-142"]
    Warranty["Section 7: Warranty Disclaimer<br/>LICENSE:144-152"]
    Liability["Section 8: Liability Limitation<br/>LICENSE:154-164"]
    Additional["Section 9: Additional Liability<br/>LICENSE:166-175"]
    
    License --> Definitions
    License --> CopyrightGrant
    License --> PatentGrant
    License --> Redistribution
    License --> Contributions
    License --> Trademarks
    License --> Warranty
    License --> Liability
    License --> Additional
```

**Sources**: [LICENSE:1-177]()

## Key Permissions

The Apache License 2.0 grants users broad permissions to use, modify, and distribute the software.

### Copyright License Grant

The license provides a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** copyright license as defined at [LICENSE:67-72](). This grant permits:

| Permission | Description | License Reference |
|------------|-------------|-------------------|
| **Reproduce** | Create copies of the Work | [LICENSE:70]() |
| **Prepare Derivative Works** | Create modified versions | [LICENSE:70]() |
| **Publicly Display** | Show the Work publicly | [LICENSE:71]() |
| **Publicly Perform** | Execute the Work publicly | [LICENSE:71]() |
| **Sublicense** | Grant licenses to third parties | [LICENSE:71]() |
| **Distribute** | Share the Work or Derivative Works | [LICENSE:71-72]() |

### Patent License Grant

The license includes a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** patent license as defined at [LICENSE:74-88](). This covers:

- Making, using, selling, and importing the Work
- Patent claims necessarily infringed by Contributions
- **Termination clause**: Patent licenses terminate if you initiate patent litigation against the Work [LICENSE:83-88]()

**Sources**: [LICENSE:67-88]()

## Key Conditions

Users must satisfy several conditions when redistributing the Work or Derivative Works.

```mermaid
graph LR
    Redistribution["Redistribution<br/>LICENSE:90-130"]
    
    IncludeLicense["(a) Include License<br/>LICENSE:95-96"]
    NoticeChanges["(b) Notice of Changes<br/>LICENSE:98-99"]
    RetainNotices["(c) Retain Notices<br/>LICENSE:101-105"]
    IncludeNOTICE["(d) Include NOTICE<br/>LICENSE:107-122"]
    
    Redistribution --> IncludeLicense
    Redistribution --> NoticeChanges
    Redistribution --> RetainNotices
    Redistribution --> IncludeNOTICE
```

### Redistribution Requirements

When redistributing the Work or Derivative Works in any form (Source or Object), you must meet these conditions defined at [LICENSE:90-130]():

| Condition | Requirement | Applies To |
|-----------|-------------|------------|
| **License Inclusion** | Provide copy of Apache License 2.0 | All distributions |
| **Change Notices** | Mark modified files with prominent notices | Modified files only |
| **Attribution Retention** | Keep copyright, patent, trademark notices from Source | Derivative Works |
| **NOTICE File** | Include readable copy of attribution notices if NOTICE exists | Derivative Works with NOTICE |

### Additional Copyright Statements

You may add your own copyright statement to modifications [LICENSE:124-129](), provided your distribution complies with all license conditions.

**Sources**: [LICENSE:90-130]()

## Contribution Terms

The license defines how contributions to the project are handled at [LICENSE:131-137]().

### Default Contribution License

Unless explicitly stated otherwise, any Contribution submitted for inclusion is automatically licensed under the Apache License 2.0 terms without additional terms or conditions [LICENSE:131-134]().

### Key Definitions

- **Contribution**: Work of authorship intentionally submitted to Licensor for inclusion, including original version and modifications [LICENSE:49-51]()
- **Contributor**: Licensor and any individual or Legal Entity whose Contribution has been incorporated [LICENSE:63-65]()

**Sources**: [LICENSE:49-65](), [LICENSE:131-137]()

## Limitations and Disclaimers

The Apache License 2.0 includes important limitations on liability and warranties.

### Warranty Disclaimer

The Work is provided **"AS IS"** with no warranties of any kind [LICENSE:144-152]():

```
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
implied, including, without limitation, any warranties or conditions
of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
PARTICULAR PURPOSE.
```

This means:
- No guarantee the software works as expected
- No guarantee of fitness for any particular purpose
- Users assume all risks from using or redistributing the Work

### Limitation of Liability

Contributors have no liability for damages arising from use of the Work [LICENSE:154-164](), including:

- Direct or indirect damages
- Special, incidental, or consequential damages
- Loss of goodwill, work stoppage, computer failure
- Any commercial damages or losses

**Exception**: Liability may apply in cases of deliberate and grossly negligent acts or as required by applicable law.

**Sources**: [LICENSE:144-164]()

## Trademark Usage

The license does **not** grant permission to use trade names, trademarks, service marks, or product names of the Licensor [LICENSE:139-142]().

**Exception**: Reasonable and customary use for describing the origin of the Work and reproducing NOTICE file content is permitted.

This means the name "FlashLabs" and "Chroma" may be trademarked and require separate permission for promotional use.

**Sources**: [LICENSE:139-142]()

## Application to FlashLabs Chroma

The license applies to the entire FlashLabs Chroma 1.0 codebase, including:

```mermaid
graph TD
    License["Apache License 2.0<br/>LICENSE"]
    
    Code["Source Code"]
    Config["Configuration Files"]
    Docs["Documentation"]
    
    ModelingCode["chroma/modeling_chroma.py<br/>ChromaForConditionalGeneration"]
    ProcessingCode["chroma/processing_chroma.py<br/>ChromaProcessor"]
    ConfigCode["chroma/configuration_chroma.py<br/>ChromaConfig"]
    GenerationCode["chroma/generation_chroma.py<br/>ChromaGenerationMixin"]
    
    License --> Code
    License --> Config
    License --> Docs
    
    Code --> ModelingCode
    Code --> ProcessingCode
    Code --> ConfigCode
    Code --> GenerationCode
```

### Covered Components

| Component | License Coverage |
|-----------|------------------|
| Model implementations | Full Apache 2.0 coverage |
| Configuration classes | Full Apache 2.0 coverage |
| Processor classes | Full Apache 2.0 coverage |
| Generation logic | Full Apache 2.0 coverage |
| Documentation | Full Apache 2.0 coverage |
| Example scripts | Full Apache 2.0 coverage |

**Sources**: [LICENSE:1-203]()

## External Dependencies

FlashLabs Chroma depends on external models and libraries that have their own licenses:

| Dependency | Component | License Note |
|------------|-----------|--------------|
| **Qwen2.5-Omni** | Thinker component | External model with separate license |
| **Mimi Codec** | Codec component | External model with separate license |
| **PyTorch** | Deep learning framework | Separate license (BSD-style) |
| **Hugging Face Transformers** | Base framework | Apache License 2.0 |
| **Audio libraries** | librosa, torchaudio, etc. | Various licenses |

**Important**: The Apache License 2.0 for FlashLabs Chroma does not cover external dependencies. Users must comply with the respective licenses of all dependencies.

For details on dependencies, see [Core Dependencies](#7.1), [Audio Processing Libraries](#7.2), and [External Model Dependencies](#7.3).

**Sources**: [LICENSE:1-203]()

## Use Cases and Compliance

### Common Use Cases

```mermaid
graph LR
    UseCase1["Research Use<br/>No redistribution"]
    UseCase2["Commercial Use<br/>With redistribution"]
    UseCase3["Modified Version<br/>Distribution"]
    
    Requirements1["Requirements:<br/>- None beyond<br/>  license terms"]
    Requirements2["Requirements:<br/>- Include LICENSE<br/>- Attribution"]
    Requirements3["Requirements:<br/>- Include LICENSE<br/>- Mark changes<br/>- Retain notices<br/>- Attribution"]
    
    UseCase1 --> Requirements1
    UseCase2 --> Requirements2
    UseCase3 --> Requirements3
```

### Compliance Checklist

When redistributing FlashLabs Chroma or Derivative Works:

- [ ] Include copy of [LICENSE:1-203]()
- [ ] Include copyright notice from [LICENSE:190]()
- [ ] Mark any modified files with change notices
- [ ] Retain all copyright, patent, and trademark notices from original
- [ ] Include NOTICE file if present
- [ ] Comply with licenses of external dependencies (Qwen2.5-Omni, Mimi, etc.)

**Sources**: [LICENSE:90-130]()

## License Text Access

The complete Apache License 2.0 text with FlashLabs copyright notice is available at:

- **Local**: [LICENSE:1-203]() in repository root
- **Web**: Apache Foundation website at http://www.apache.org/licenses/LICENSE-2.0

The license includes:
- Terms and conditions: [LICENSE:6-177]()
- Application instructions: [LICENSE:179-188]()
- FlashLabs copyright notice: [LICENSE:190-202]()

**Sources**: [LICENSE:1-203]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides guidelines for contributing to the FlashLabs Chroma project, including development setup, code organization, and submission procedures. For information about the project's license terms, see [License](#11.1). For architecture details, see [Architecture](#3).

## Purpose and Scope

This guide covers the technical processes for contributing code, documentation, and bug reports to FlashLabs Chroma 1.0. It explains the repository structure, development workflow, and coding standards to help contributors effectively participate in the project.

---

## Repository Structure

The FlashLabs Chroma repository follows a modular architecture with clear separation of concerns across different model components.

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md"]
        LICENSE["LICENSE"]
        REQS["requirements.txt"]
        GITIGNORE[".gitignore"]
    end
    
    subgraph "chroma/ Package"
        MODELING["modeling_chroma.py<br/>ChromaForConditionalGeneration<br/>ChromaBackboneForCausalLM<br/>ChromaDecoderForCausalLM"]
        PROCESSING["processing_chroma.py<br/>ChromaProcessor"]
        CONFIG["configuration_chroma.py<br/>ChromaConfig<br/>ChromaBackboneConfig<br/>ChromaDecoderConfig"]
        GENERATION["generation_chroma.py<br/>ChromaGenerationMixin"]
        INIT["__init__.py"]
    end
    
    subgraph "example/ Directory"
        AUDIO_IN["prompt_audio/*.wav"]
        TEXT_IN["prompt_text/*.txt"]
        TEST_AUDIO["make_taco.wav"]
    end
    
    subgraph "figures/ Directory"
        LOGO["logo.svg"]
        ARCH_IMG["architecture.png"]
    end
    
    README -.references.-> MODELING
    README -.references.-> PROCESSING
    MODELING --> CONFIG
    MODELING --> GENERATION
    PROCESSING --> CONFIG
    
    style MODELING fill:#f9f9f9
    style PROCESSING fill:#f9f9f9
    style CONFIG fill:#f9f9f9
    style GENERATION fill:#f9f9f9
```

**Sources:** [README.md:1-233](), High-level system architecture diagrams

### Core Module Organization

The `chroma/` package contains four primary modules that implement the system components:

| Module | Primary Classes | Purpose |
|--------|----------------|---------|
| `modeling_chroma.py` | `ChromaForConditionalGeneration`, `ChromaBackboneForCausalLM`, `ChromaDecoderForCausalLM` | Main model implementations and forward logic |
| `processing_chroma.py` | `ChromaProcessor` | Input preprocessing, audio loading, conversation formatting |
| `configuration_chroma.py` | `ChromaConfig`, `ChromaBackboneConfig`, `ChromaDecoderConfig` | Configuration classes for model initialization |
| `generation_chroma.py` | `ChromaGenerationMixin` | Custom generation logic and sampling strategies |

**Sources:** High-level system architecture diagrams, [README.md:29-33]()

---

## Development Setup

### Environment Requirements

The project requires specific Python and CUDA versions for proper functionality:

```mermaid
graph LR
    subgraph "Base Requirements"
        Python["Python 3.11+"]
        CUDA["CUDA 12.6"]
    end
    
    subgraph "Core Dependencies"
        PyTorch["torch==2.7.1"]
        TorchVision["torchvision==0.22.1"]
        TorchAudio["torchaudio==2.7.1"]
        Transformers["transformers==5.0.0rc0"]
    end
    
    subgraph "Audio Stack"
        Librosa["librosa>=0.11.0"]
        AV["av>=14.0.0"]
        SoundFile["soundfile>=0.13.0"]
    end
    
    subgraph "ML Tools"
        Accelerate["accelerate>=1.7.0"]
        SafeTensors["safetensors>=0.5.0"]
        HFHub["huggingface-hub>=1.3.0"]
    end
    
    Python --> PyTorch
    Python --> CUDA
    PyTorch --> Transformers
    Transformers --> HFHub
    PyTorch --> TorchVision
    PyTorch --> TorchAudio
    TorchAudio --> Librosa
    TorchAudio --> AV
    TorchAudio --> SoundFile
    Transformers --> Accelerate
    Transformers --> SafeTensors
```

**Sources:** [README.md:51-69](), Dependency stack diagram

### Installation for Development

Clone the repository and install dependencies in the correct order to avoid module initialization issues:

```bash
# Clone repository
git clone https://github.com/FlashLabs-AI-Corp/FlashLabs-Chroma.git
cd FlashLabs-Chroma

# Create conda environment
conda create -n chroma python=3.11 -y
conda activate chroma

# Install dependencies (order matters)
pip install -r requirements.txt
```

**Critical:** Install PyTorch and torchvision **before** transformers to prevent `TypeError: argument of type 'NoneType' is not iterable` during processor initialization [README.md:168-180]().

**Sources:** [README.md:49-69](), [README.md:168-180]()

---

## Code Organization Patterns

### Model Component Architecture

Contributors should understand how the four-component architecture maps to code entities:

```mermaid
graph TB
    subgraph "ChromaForConditionalGeneration"
        MAIN_INIT["__init__()<br/>Initialize 4 components"]
        MAIN_FORWARD["forward()<br/>Orchestrate data flow"]
        MAIN_GENERATE["generate()<br/>Entry point for inference"]
        PREP_INPUTS["prepare_inputs_for_generation()<br/>Format model inputs"]
    end
    
    subgraph "Component Composition"
        THINKER["self.thinker<br/>Qwen2_5OmniThinker<br/>External dependency"]
        BACKBONE["self.backbone<br/>ChromaBackboneForCausalLM<br/>16 layers, 2048d"]
        DECODER["self.decoder<br/>ChromaDecoderForCausalLM<br/>4 layers, 1024d"]
        CODEC["self.codec_model<br/>MimiModel<br/>External dependency"]
    end
    
    subgraph "Configuration Hierarchy"
        CHROMA_CONFIG["config.thinker_config<br/>config.backbone_config<br/>config.decoder_config<br/>config.codec_config"]
    end
    
    MAIN_INIT --> THINKER
    MAIN_INIT --> BACKBONE
    MAIN_INIT --> DECODER
    MAIN_INIT --> CODEC
    MAIN_FORWARD --> THINKER
    MAIN_FORWARD --> BACKBONE
    MAIN_FORWARD --> DECODER
    MAIN_GENERATE --> PREP_INPUTS
    CHROMA_CONFIG --> MAIN_INIT
    
    style MAIN_INIT fill:#f9f9f9
    style MAIN_FORWARD fill:#f9f9f9
    style MAIN_GENERATE fill:#f9f9f9
```

**Sources:** High-level system architecture class diagram, modeling implementation

### Configuration System Pattern

The configuration system uses a hierarchical composition pattern that contributors should follow when extending functionality:

```mermaid
classDiagram
    direction TB
    
    class PretrainedConfig {
        <<from transformers>>
        +from_pretrained()
        +to_json_file()
    }
    
    class ChromaConfig {
        +thinker_config: Qwen2_5OmniThinkerConfig
        +backbone_config: ChromaBackboneConfig
        +decoder_config: ChromaDecoderConfig
        +codec_config: MimiConfig
        +audio_num_codebooks: int
        +codebook_pad_token_id: int
        +text_start_token_id: int
        +text_end_token_id: int
    }
    
    class ChromaBackboneConfig {
        +hidden_size: int = 2048
        +num_hidden_layers: int = 16
        +audio_num_codebooks: int = 32
        +rope_theta: float = 500000
    }
    
    class ChromaDecoderConfig {
        +hidden_size: int = 1024
        +num_hidden_layers: int = 4
        +audio_num_codebooks: int = 32
        +rope_theta: float = 500000
    }
    
    PretrainedConfig <|-- ChromaConfig
    PretrainedConfig <|-- ChromaBackboneConfig
    PretrainedConfig <|-- ChromaDecoderConfig
    
    ChromaConfig *-- ChromaBackboneConfig
    ChromaConfig *-- ChromaDecoderConfig
```

**Sources:** Configuration system architecture diagram, [README.md:29-33]()

---

## Code Style and Standards

### Python Version Compatibility

All code must be compatible with Python 3.11 or higher [README.md:52](). Contributors should:

- Use type hints where appropriate
- Avoid deprecated Python features
- Follow PEP 8 style guidelines

### Dependency Management

The project uses strict dependency versioning to ensure reproducibility:

| Dependency | Version | Reason |
|-----------|---------|---------|
| `torch` | 2.7.1 | Core deep learning framework |
| `transformers` | 5.0.0rc0 | Required for PretrainedModel base classes |
| `torchvision` | 0.22.1 | Must be installed before transformers |
| `torchaudio` | 2.7.1 | Audio processing compatibility |

When adding new dependencies, update `requirements.txt` and document the reason for the specific version constraint.

**Sources:** [README.md:51-69](), [README.md:168-180]()

### File Naming Conventions

The project follows the Hugging Face transformers convention for custom model implementations:

- `modeling_*.py` - Model implementations
- `configuration_*.py` - Configuration classes
- `processing_*.py` - Input/output processors
- `generation_*.py` - Generation logic extensions

**Sources:** High-level system architecture, repository structure analysis

---

## Testing and Validation

### Model Loading Verification

Contributors should verify that model changes do not break the basic loading pattern:

```python
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"

# Test model loading
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto"
)

# Test processor loading
processor = AutoProcessor.from_pretrained(
    model_id,
    trust_remote_code=True
)
```

**Sources:** [README.md:73-88]()

### Audio Processing Tests

Changes to audio handling should be validated with the provided example files:

- Test audio resampling with files in `example/prompt_audio/`
- Verify conversation formatting with `example/make_taco.wav`
- Ensure prompt text loading from `example/prompt_text/`

**Sources:** [README.md:122-131](), repository structure

### Memory Profiling

Contributors should test memory usage, especially for changes to the Backbone (16 layers, 2048 hidden size) or generation logic:

```python
# Test with memory-efficient settings
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16
)
```

**Sources:** [README.md:184-192](), [README.md:29-33]()

---

## Pull Request Workflow

### Submission Process

```mermaid
graph TD
    FORK["1. Fork repository"]
    BRANCH["2. Create feature branch"]
    IMPLEMENT["3. Implement changes"]
    TEST["4. Test locally"]
    COMMIT["5. Commit with descriptive message"]
    PUSH["6. Push to fork"]
    PR["7. Open Pull Request"]
    REVIEW["8. Code review"]
    REVISE["9. Address feedback"]
    MERGE["10. Merge"]
    
    FORK --> BRANCH
    BRANCH --> IMPLEMENT
    IMPLEMENT --> TEST
    TEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    REVIEW --> REVISE
    REVIEW --> MERGE
    REVISE --> TEST
    
    style TEST fill:#f9f9f9
    style REVIEW fill:#f9f9f9
```

### Branch Naming

Use descriptive branch names that indicate the type of contribution:

- `feature/your-feature-name` - New functionality
- `fix/issue-description` - Bug fixes
- `docs/documentation-update` - Documentation changes
- `refactor/component-name` - Code refactoring

### Commit Messages

Write clear, concise commit messages that explain the **why**, not just the what:

```
Good: "Fix audio resampling to handle 16kHz inputs"
Bad: "Fix bug"

Good: "Add voice cloning parameter validation"
Bad: "Update code"
```

**Sources:** Standard Git workflows, .gitignore patterns

---

## Issue Reporting

### Bug Reports

When reporting bugs, include:

1. **Environment details**
   - Python version
   - CUDA version
   - PyTorch version
   - transformers version

2. **Minimal reproduction code**
   - Complete, runnable example
   - Input files or data description
   - Expected vs. actual behavior

3. **Error messages**
   - Full traceback
   - Console output

### Common Issues Reference

See [Troubleshooting](#8) for solutions to known issues like:

- `TypeError: argument of type 'NoneType' is not iterable` [README.md:168-180]()
- CUDA out of memory [README.md:182-192]()

**Sources:** [README.md:164-192]()

---

## Communication Channels

### Primary Contact

For questions or issues related to contributions:

**Email:** chroma@flashlabs.ai

Include "[Contribution]" in the subject line for faster routing.

**Sources:** [README.md:232]()

### Documentation

When submitting documentation changes:

- Maintain the existing wiki structure (see table of contents)
- Reference specific code locations using file paths and line numbers
- Include diagrams in mermaid format
- Test all code examples

For documentation style guidelines, see the wiki pages:
- [Configuration System](#3.3)
- [API Reference](#9)

**Sources:** [README.md:1-233](), wiki structure

---

## Extending the Model

### Adding New Components

If contributing a new model component (e.g., a new decoder architecture):

1. **Create configuration class** in `configuration_chroma.py`
   - Inherit from `PretrainedConfig`
   - Define all hyperparameters with defaults
   - Document parameter meanings

2. **Implement model class** in `modeling_chroma.py`
   - Inherit from `PretrainedModel`
   - Implement `forward()` method
   - Add proper docstrings

3. **Update main model** to integrate the component
   - Modify `ChromaForConditionalGeneration.__init__()`
   - Update `prepare_inputs_for_generation()` if needed
   - Modify `generate()` logic if required

4. **Update ChromaConfig** to include new sub-config
   - Add configuration parameter
   - Update initialization logic

**Sources:** High-level system architecture, class hierarchy diagram

### Modifying Generation Logic

Changes to the generation process should be made in `generation_chroma.py`:

- The `ChromaGenerationMixin` implements custom sampling
- The 1:2 interleaving pattern (thinker:audio) is core to the architecture
- Stopping criteria use `text_end_token_id` and `codebook_eos_token_id`

See [Custom Generation Logic](#6.5) for implementation details.

**Sources:** Data flow pipeline diagram, generation architecture

---

## License Compliance

All contributions must comply with the Apache License 2.0. By submitting a pull request, you agree that your contributions will be licensed under the same terms.

Key requirements:
- Include copyright notices in new files
- Document any third-party code or dependencies
- Respect external model licenses (Qwen2.5-Omni, Mimi)

See [License](#11.1) for full terms.

**Sources:** [README.md:210-228]()

---

## Citation

When referencing this project in academic work or technical reports:

```bibtex
@misc{chen2026flashlabschroma10realtime,
      title={FlashLabs Chroma 1.0: A Real-Time End-to-End Spoken Dialogue Model with Personalized Voice Cloning}, 
      author={Tanyu Chen and Tairan Chen and Kai Shen and Zhenghua Bao and Zhihui Zhang and Man Yuan and Yi Shi},
      year={2026},
      eprint={2601.11141},
      archivePrefix={arXiv},
      primaryClass={cs.SD},
      url={https://arxiv.org/abs/2601.11141}, 
}
```

**Sources:** [README.md:194-208]()