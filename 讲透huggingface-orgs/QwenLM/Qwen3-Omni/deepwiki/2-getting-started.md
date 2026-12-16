<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Omni · page 2 Getting Started · fetched 2026-11-18 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-omni-3-cu124](docker/Dockerfile-omni-3-cu124)

</details>



This page provides an overview of how to get started with Qwen3-Omni, covering the essential concepts, model variants, and usage patterns needed to begin working with the system. For detailed installation instructions, see [Installation & Setup](#2.1). For immediate hands-on examples, see [Quick Start Guide](#2.2).

For information about the overall system architecture and design principles, see [Core System Architecture](#3). For production deployment considerations, see [Deployment & Infrastructure](#6).

## Overview of Qwen3-Omni System

Qwen3-Omni is a natively end-to-end multilingual omni-modal foundation model that processes multiple input modalities (text, images, audio, video) and generates both text and speech outputs. The system is built around a novel MoE-based Thinker-Talker architecture that enables real-time multimodal interactions.

### Getting Started Workflow

```mermaid
graph TD
    A["Start: Choose Use Case"] --> B["Select Model Variant"]
    B --> C["Choose Backend"]
    C --> D["Install Dependencies"]
    D --> E["Download Model"]
    E --> F["Initialize System"]
    F --> G["Process Inputs"]
    G --> H["Generate Outputs"]
    
    B --> B1["Qwen3-Omni-30B-A3B-Instruct<br/>Full multimodal + audio output"]
    B --> B2["Qwen3-Omni-30B-A3B-Thinking<br/>Text output + reasoning"]
    B --> B3["Qwen3-Omni-30B-A3B-Captioner<br/>Audio captioning specialist"]
    
    C --> C1["Transformers Backend<br/>Complete features"]
    C --> C2["vLLM Backend<br/>High throughput"]
    C --> C3["DashScope API<br/>Cloud service"]
    
    F --> F1["Qwen3OmniMoeForConditionalGeneration"]
    F --> F2["Qwen3OmniMoeProcessor"]
    F --> F3["process_mm_info"]
```

Sources: [README.md:199-875]()

## Model Variants and Selection

Qwen3-Omni provides three specialized model variants, each optimized for different use cases:

| Model Variant | Primary Use Case | Key Features | Code Identifier |
|---------------|------------------|--------------|-----------------|
| **Instruct** | Interactive multimodal applications | Thinker + Talker components, audio output | `Qwen/Qwen3-Omni-30B-A3B-Instruct` |
| **Thinking** | Complex reasoning tasks | Chain-of-thought reasoning, text-only output | `Qwen/Qwen3-Omni-30B-A3B-Thinking` |
| **Captioner** | Audio description tasks | Specialized for detailed audio captioning | `Qwen/Qwen3-Omni-30B-A3B-Captioner` |

### Core System Components

```mermaid
graph LR
    subgraph "Input Processing"
        A["process_mm_info"]
        B["Qwen3OmniMoeProcessor"]
    end
    
    subgraph "Model Execution"
        C["Qwen3OmniMoeForConditionalGeneration"]
        D["Thinker Component"]
        E["Talker Component"]
    end
    
    subgraph "Output Generation"
        F["Text Output"]
        G["Audio Output"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> G
    
    A -.->|"conversation parameter"| A1["List of message dicts"]
    B -.->|"apply_chat_template"| B1["Formatted prompt text"]
    C -.->|"generate method"| C1["text_ids, audio tensors"]
```

Sources: [README.md:207-211](), [README.md:260-320]()

## Backend Options

Qwen3-Omni supports three primary backend options, each with different capabilities and performance characteristics:

### Backend Comparison

| Backend | Installation Complexity | Performance | Audio Output | Batch Processing |
|---------|------------------------|-------------|--------------|------------------|
| **Transformers** | Medium | Slower | ✅ Full support | ✅ Limited |
| **vLLM** | Higher | Faster | ⚠️ Coming soon | ✅ Optimized |
| **DashScope API** | Minimal | Cloud-optimized | ✅ Full support | ✅ Scalable |

### Backend Selection Flow

```mermaid
graph TD
    A["Need Audio Output?"] --> A1["Yes"]
    A --> A2["No"]
    
    A1 --> B1["Local Deployment?"]
    A2 --> B2["High Throughput?"]
    
    B1 --> B1Y["Yes: Use Transformers Backend<br/>Qwen3OmniMoeForConditionalGeneration"]
    B1 --> B1N["No: Use DashScope API<br/>Cloud-based inference"]
    
    B2 --> B2Y["Yes: Use vLLM Backend<br/>LLM class from vllm"]
    B2 --> B2N["No: Use Transformers Backend<br/>Qwen3OmniMoeForConditionalGeneration"]
```

Sources: [README.md:229-253](), [README.md:484-503](), [README.md:741-750]()

## Basic Usage Patterns

### Essential Imports and Initialization

The core Qwen3-Omni workflow requires importing key classes and utilities:

```python
# Core model classes
from transformers import Qwen3OmniMoeForConditionalGeneration, Qwen3OmniMoeProcessor

# Multimodal input processing
from qwen_omni_utils import process_mm_info

# Audio output handling  
import soundfile as sf
```

### Conversation Format

All interactions use a standardized conversation format with typed content:

```python
conversation = [
    {
        "role": "user",
        "content": [
            {"type": "image", "image": "path/to/image.jpg"},
            {"type": "audio", "audio": "path/to/audio.wav"},
            {"type": "text", "text": "Your question here"}
        ]
    }
]
```

### Model Loading Patterns

Different model variants require specific loading approaches:

```python
# For Instruct model with full capabilities
model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-Omni-30B-A3B-Instruct",
    dtype="auto",
    device_map="auto",
    attn_implementation="flash_attention_2"
)

# Disable talker to save memory (text-only output)
model.disable_talker()  # Saves ~10GB GPU memory
```

Sources: [README.md:256-320](), [README.md:430-451]()

## Web Interface Access

Qwen3-Omni provides multiple interface options for immediate testing:

### Local Web Demos

| Demo Type | Script | Model Support | Primary Use |
|-----------|--------|---------------|-------------|
| **Full Demo** | `web_demo.py` | All variants | Complete multimodal interaction |
| **Captioner Demo** | `web_demo_captioner.py` | Captioner model | Audio captioning tasks |

### Docker Deployment

The system includes a pre-configured Docker image with all dependencies:

```bash
# Pull and run official Docker image
docker run --gpus all --name qwen3-omni \
    -v /path/to/workspace:/data/shared/Qwen3-Omni \
    -p 8901:80 \
    qwenllm/qwen3-omni:3-cu124
```

Sources: [README.md:847-875](), [README.md:884-919](), [docker/Dockerfile-omni-3-cu124:1-93]()

## Memory Requirements

Understanding GPU memory requirements is crucial for deployment planning:

| Model Variant | Precision | 15s Video | 30s Video | 60s Video | 120s Video |
|---------------|-----------|-----------|-----------|-----------|------------|
| **Instruct** | BF16 | 78.85 GB | 88.52 GB | 107.74 GB | 144.81 GB |
| **Thinking** | BF16 | 68.74 GB | 77.79 GB | 95.76 GB | 131.65 GB |

The Instruct model includes both `thinker` and `talker` components, while the Thinking model includes only the `thinker` component, resulting in lower memory usage.

Sources: [README.md:754-760]()

## Next Steps

After understanding these foundational concepts:

1. **Installation**: Follow detailed setup instructions in [Installation & Setup](#2.1)
2. **Quick Start**: Try hands-on examples in [Quick Start Guide](#2.2)
3. **Architecture**: Learn about system internals in [Core System Architecture](#3)
4. **Examples**: Explore practical applications in [Use Cases & Examples](#5)
5. **Deployment**: Plan production deployment using [Deployment & Infrastructure](#6)

For immediate experimentation without local setup, visit the online demos at Hugging Face Spaces or ModelScope Studio, or try the real-time interaction at Qwen Chat.

Sources: [README.md:825-831]()

---

