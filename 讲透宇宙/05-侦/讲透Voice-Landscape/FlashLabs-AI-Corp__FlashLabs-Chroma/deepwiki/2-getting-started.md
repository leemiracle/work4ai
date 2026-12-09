<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · page 2 Getting Started · fetched 2026-12-09 -->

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

