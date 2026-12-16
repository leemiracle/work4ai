<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM-V · page 2 Getting Started · fetched 2026-11-26 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/gif_cases/ticket.gif](assets/gif_cases/ticket.gif)
- [assets/worldmap_ck.jpg](assets/worldmap_ck.jpg)
- [chat.py](chat.py)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)
- [requirements.txt](requirements.txt)

</details>



This document provides quick-start instructions for performing inference with MiniCPM-V and MiniCPM-o models. It covers environment setup, basic single-GPU inference patterns, and multi-GPU inference for users with limited VRAM. For training and fine-tuning, see [Training and Fine-tuning](#3). For production deployment and API serving, see [Deployment and APIs](#4).

---

## Quick Start Overview

The typical inference workflow consists of three steps:

```mermaid
graph LR
    A["Install Dependencies"] --> B["Load Model"]
    B --> C["Run Inference"]
    
    C --> D["model.chat()"]
    C --> E["Multi-turn Context"]
    C --> F["Multi-modal Input"]
```

**Inference Entry Points**

```mermaid
graph TB
    subgraph "Code Entry Points"
        AUTO["AutoModel.from_pretrained()"]
        CHAT["MiniCPMVChat class<br/>chat.py"]
        TRANS["transformers.AutoModel"]
    end
    
    subgraph "Model Classes"
        V26["MiniCPMV2_6<br/>chat.py:186-257"]
        V25["MiniCPMV2_5<br/>chat.py:163-184"]
        VCHAT["MiniCPMVChat<br/>chat.py:259-275"]
    end
    
    subgraph "Inference Methods"
        CHATM["model.chat()<br/>Image + Text → Text"]
        CTX["context parameter<br/>Multi-turn tracking"]
    end
    
    AUTO --> V26
    AUTO --> V25
    CHAT --> VCHAT
    TRANS --> AUTO
    
    VCHAT --> V26
    VCHAT --> V25
    
    V26 --> CHATM
    V25 --> CHATM
    
    CHATM --> CTX
```

Sources: [chat.py:139-275](), [README.md:120-130]()

---

## Installation and Dependencies

### Core Requirements

Install the essential packages for inference. The repository provides a standard `requirements.txt` [requirements.txt:1-36]() for environment setup.

```bash
pip install torch==2.1.2 torchvision==0.16.2
pip install transformers==4.40.0
pip install Pillow==10.1.0
pip install accelerate==0.30.1
pip install timm==0.9.10
```

For specific model versions, additional dependencies may be required:

| Model | Additional Packages | Notes |
|-------|-------------------|-------|
| MiniCPM-V 4.5 | `decord` (video) | Video understanding support [requirements.txt:35]() |
| MiniCPM-o 4.5 | `decord`, audio packages | Omni-modal (audio + video) [README.md:34]() |
| All models | `flash_attn` (optional) | Faster attention, requires CUDA [requirements.txt:28]() |

**Complete Dependency Installation**

```bash
# Clone repository
git clone https://github.com/OpenBMB/MiniCPM-V.git
cd MiniCPM-V

# Install from requirements.txt
pip install -r requirements.txt

# Optional: Flash Attention 2 for performance
pip install flash_attn==2.3.4  # Requires CUDA toolkit
```

**Dependency Resolution Diagram**

```mermaid
graph TD
    BASE["Base Dependencies<br/>requirements.txt:1-31"]
    
    TORCH["torch==2.1.2<br/>requirements.txt:20"]
    TRANS["transformers==4.40.0<br/>requirements.txt:24"]
    ACC["accelerate==0.30.1<br/>requirements.txt:30"]
    PIL["Pillow==10.1.0<br/>requirements.txt:14"]
    TIMM["timm==0.9.10<br/>requirements.txt:19"]
    
    OPT["Optional Dependencies"]
    FLASH["flash_attn<br/>requirements.txt:28"]
    DECORD["decord<br/>requirements.txt:35"]
    
    BASE --> TORCH
    BASE --> TRANS
    BASE --> ACC
    BASE --> PIL
    BASE --> TIMM
    
    OPT --> FLASH
    OPT --> DECORD
    
    FLASH -.->|"Faster inference"| TRANS
    DECORD -.->|"Video support"| BASE
```

Sources: [requirements.txt:1-36](), [README.md:120-130]()

---

## Basic Inference

### Loading Models

Models are loaded using the Transformers `AutoModel` API. The repository provides wrapper classes in [chat.py:139-275]() for convenient access to different versions like `MiniCPMV2_6` [chat.py:186-187]() and `MiniCPMV2_5` [chat.py:163-164]().

**Model Loading Pattern**

```mermaid
graph LR
    subgraph "Model Identifiers"
        HF["HuggingFace Hub<br/>openbmb/MiniCPM-V-4_6<br/>openbmb/MiniCPM-o-4_5<br/>openbmb/MiniCPM-V-2_6"]
        LOCAL["Local Path<br/>/path/to/model"]
    end
    
    subgraph "Loading Code"
        FROM["AutoModel.from_pretrained()<br/>trust_remote_code=True<br/>torch_dtype=torch.bfloat16"]
        WRAPPER["MiniCPMVChat(model_path)<br/>chat.py:259-275"]
    end
    
    subgraph "Model Instance"
        INST["model.eval().cuda()<br/>Ready for inference"]
    end
    
    HF --> FROM
    LOCAL --> FROM
    HF --> WRAPPER
    LOCAL --> WRAPPER
    
    FROM --> INST
    WRAPPER --> INST
```

**Loading MiniCPM-V 2.6 (8B)**

```python
import torch
from transformers import AutoModel, AutoTokenizer

model_path = 'openbmb/MiniCPM-V-2_6'

# Load model and tokenizer
model = AutoModel.from_pretrained(
    model_path, 
    trust_remote_code=True,
    torch_dtype=torch.bfloat16
)
model = model.eval().cuda() # chat.py:143

tokenizer = AutoTokenizer.from_pretrained(
    model_path, 
    trust_remote_code=True
)
```

For details, see [Basic Inference](#2.2).

### Running Chat Inference

The `model.chat()` method is the primary inference interface. It accepts images and conversation history in a structured format [chat.py:153-160]().

**Chat Method Signature**

```mermaid
graph TB
    CHAT["model.chat()"]
    
    subgraph "Input Parameters"
        IMG["image: PIL.Image or None<br/>Single image input"]
        MSGS["msgs: List[Dict]<br/>Conversation format"]
        TOK["tokenizer: AutoTokenizer"]
        SAMP["sampling: bool = True<br/>temperature: float = 0.7"]
    end
    
    subgraph "Message Format"
        MSG1["{'role': 'user',<br/>'content': 'text or [mixed]'}"]
        MSG2["{'role': 'assistant',<br/>'content': 'response'}"]
    end
    
    OUTPUT["Returns: str<br/>Model response text"]
    
    IMG --> CHAT
    MSGS --> CHAT
    TOK --> CHAT
    SAMP --> CHAT
    
    MSG1 --> MSGS
    MSG2 --> MSGS
    
    CHAT --> OUTPUT
```

**Single Image Example**

```python
from PIL import Image

# Load image
image = Image.open('example.jpg').convert('RGB')

# Prepare conversation
msgs = [{'role': 'user', 'content': 'Describe this image in detail.'}]

# Generate response
response = model.chat(
    image=image,
    msgs=msgs,
    tokenizer=tokenizer,
    sampling=True,
    temperature=0.7
)
```

Sources: [chat.py:145-161](), [chat.py:169-184](), [README.md:850-950]()

---

## Multi-GPU Inference

For systems with multiple GPUs but limited per-GPU VRAM, the model can be distributed using `accelerate` [chat.py:190-219]().

### Device Mapping Strategy

The `MiniCPMV2_6` class supports a `multi_gpus` flag [chat.py:187]() which triggers `load_checkpoint_and_dispatch` [chat.py:214-219]().

**Device Placement Constraints**

```mermaid
graph TD
    subgraph "Must Be Co-located"
        SAME["Same Device Requirements"]
        EMB["llm.model.embed_tokens"]
        HEAD["llm.lm_head"]
        VIS["vpm (vision encoder)"]
        RES["resampler"]
    end
    
    subgraph "Distributable"
        LAYERS["llm.model.layers.0-27"]
    end
    
    subgraph "Atomic Modules"
        ATOMIC["no_split_module_classes<br/>chat.py:210"]
        SIGLIP["SiglipVisionTransformer"]
        QWEN["Qwen2DecoderLayer"]
    end
    
    SAME --> EMB
    SAME --> HEAD
    SAME --> VIS
    SAME --> RES
    
    LAYERS -.->|"Split across GPUs"| SAME
```

**Multi-GPU Usage**

```python
from chat import MiniCPMV2_6

# Enable multi-GPU mode
model = MiniCPMV2_6(
    model_path='openbmb/MiniCPM-V-2_6',
    multi_gpus=True # chat.py:190
)
```

For details, see [Multi-GPU Inference](#2.3).

Sources: [chat.py:186-221](), [README_zh.md:68]()

---

