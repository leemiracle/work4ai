<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Intern-S1 · page 3 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document provides a comprehensive guide to installing and running Intern-S1 models for basic inference tasks using the Transformers library. It covers model loading, input preparation, and generation for text, image, and video inputs.

For advanced deployment options and serving configurations, see [Deployment Options](#4). For specialized features like tool calling and thinking mode, see [Advanced Features](#5). For customizing models through fine-tuning, see [Fine-tuning Guide](#6).

## Prerequisites

Before getting started with Intern-S1, ensure you have the following requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥3.8 | Runtime environment |
| transformers | ≥4.53.0 | Model loading and inference |
| torch | Latest | Deep learning framework |
| decord | Latest | Video processing (for video inputs) |

**Hardware Requirements**

| Model | Memory | Recommended GPU |
|-------|--------|-----------------|
| Intern-S1-mini | ~16GB | Single A100/H100/H800/H200 |
| Intern-S1 | ~480GB | 8x A100 or 4x H800/H100 or 2x H200 |

Sources: [README.md:149](), [README.md:247-252]()

## Model Loading Process

The following diagram illustrates the core components and workflow for loading and using Intern-S1 models:

### Model Initialization Flow

```mermaid
flowchart TD
    subgraph "Model Selection"
        S1["internlm/Intern-S1<br/>235B MoE + 6B Vision"] 
        S1M["internlm/Intern-S1-mini<br/>8B LM + 0.3B Vision"]
        FP8["internlm/Intern-S1-FP8<br/>Memory Optimized"]
    end
    
    subgraph "Transformers Loading"
        AP["AutoProcessor.from_pretrained()"]
        AM["AutoModelForCausalLM.from_pretrained()"]
        TC["trust_remote_code=True"]
        DM["device_map='auto'"]
        DT["torch_dtype='auto'"]
    end
    
    subgraph "Core Objects"
        PROC["processor"]
        MODEL["model"]
    end
    
    S1 --> AP
    S1M --> AP
    FP8 --> AP
    
    AP --> TC
    AM --> TC
    AM --> DM
    AM --> DT
    
    AP --> PROC
    AM --> MODEL
    
    PROC --> "Ready for Inference"
    MODEL --> "Ready for Inference"
```

Sources: [README.md:157-159](), [README.md:183-185](), [README.md:212-214]()

## Basic Inference Pipeline

The inference process follows a standardized pattern regardless of input modality:

### Inference Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Messages as "messages[]"
    participant Processor as "processor"
    participant Model as "model"
    participant Output
    
    User->>Messages: "Create message structure"
    Note right of Messages: role, content, type
    
    Messages->>Processor: "apply_chat_template()"
    Note right of Processor: add_generation_prompt=True<br/>tokenize=True<br/>return_dict=True
    
    Processor->>Model: "generate()"
    Note right of Model: max_new_tokens=32768<br/>sampling parameters
    
    Model->>Processor: "decode()"
    Note right of Processor: skip_special_tokens=True
    
    Processor->>Output: "decoded_output"
    Output->>User: "Final response"
```

Sources: [README.md:169-174](), [README.md:196-201](), [README.md:228-240]()

## Text Input Example

The simplest inference case involves text-only input:

```python
from transformers import AutoProcessor, AutoModelForCausalLM
import torch

model_name = "internlm/Intern-S1-mini"  # or "internlm/Intern-S1"
processor = AutoProcessor.from_pretrained(model_name, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_name, device_map="auto", torch_dtype="auto", trust_remote_code=True)

messages = [
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "Explain quantum entanglement in simple terms."},
        ],
    }
]

inputs = processor.apply_chat_template(
    messages, 
    add_generation_prompt=True, 
    tokenize=True, 
    return_dict=True, 
    return_tensors="pt"
).to(model.device, dtype=torch.bfloat16)

generate_ids = model.generate(**inputs, max_new_tokens=32768)
decoded_output = processor.decode(
    generate_ids[0, inputs["input_ids"].shape[1]:], 
    skip_special_tokens=True
)
print(decoded_output)
```

Sources: [README.md:153-174]()

## Multimodal Input Examples

### Image Input

For image-based queries, include an image URL in the content array:

```python
messages = [
    {
        "role": "user", 
        "content": [
            {"type": "image", "url": "http://images.cocodataset.org/val2017/000000039769.jpg"},
            {"type": "text", "text": "Please describe the image explicitly."},
        ],
    }
]
```

Sources: [README.md:187-194]()

### Video Input

Video processing requires the `decord` library:

```bash
pip install decord
```

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video",
                "url": "https://huggingface.co/datasets/hf-internal-testing/fixtures_videos/resolve/main/tennis.mp4",
            },
            {"type": "text", "text": "What type of shot is the man performing?"},
        ],
    }
]

inputs = processor.apply_chat_template(
    messages,
    return_tensors="pt",
    add_generation_prompt=True,
    video_load_backend="decord",
    tokenize=True,
    return_dict=True,
).to(model.device, dtype=torch.float16)
```

Sources: [README.md:206](), [README.md:216-236]()

## Recommended Sampling Parameters

### Input Processing and Generation Configuration

```mermaid
graph LR
    subgraph "Input Configuration"
        CT["apply_chat_template()"]
        AGP["add_generation_prompt=True"]
        TOK["tokenize=True"]
        RD["return_dict=True"]
        RT["return_tensors='pt'"]
    end
    
    subgraph "Generation Parameters"
        subgraph "Intern-S1"
            TP1["top_p=1.0"]
            TK1["top_k=50"] 
            MP1["min_p=0.0"]
            T1["temperature=0.7"]
        end
        
        subgraph "Intern-S1-mini"
            TP2["top_p=1.0"]
            TK2["top_k=50"]
            MP2["min_p=0.0"] 
            T2["temperature=0.8"]
        end
        
        MNT["max_new_tokens=32768"]
    end
    
    CT --> AGP
    AGP --> TOK
    TOK --> RD
    RD --> RT
    
    RT --> TP1
    RT --> TP2
    TP1 --> MNT
    TP2 --> MNT
```

### Parameter Details

**For Intern-S1:**
- `top_p = 1.0`
- `top_k = 50`
- `min_p = 0.0`
- `temperature = 0.7`

**For Intern-S1-mini:**
- `top_p = 1.0` 
- `top_k = 50`
- `min_p = 0.0`
- `temperature = 0.8`

Sources: [README.md:127-143]()

## Message Structure

All inputs follow a consistent message format:

| Field | Type | Description |
|-------|------|-------------|
| `role` | string | "user", "assistant", or "system" |
| `content` | array | List of content objects |
| `content[].type` | string | "text", "image", or "video" |
| `content[].text` | string | Text content (for type="text") |
| `content[].url` | string | Media URL (for type="image"/"video") |

Sources: [README.md:161-167](), [README.md:188-194](), [README.md:217-226]()

## Error Handling and Common Issues

### Version Compatibility
Ensure `transformers >= 4.53.0` to avoid compatibility issues with model loading and tokenization.

### Memory Management
For large models, use appropriate GPU memory management:
- Set `device_map="auto"` for automatic device placement
- Use `torch_dtype="auto"` for optimal precision
- Consider FP8 variants for memory-constrained environments

### Trust Remote Code
Always include `trust_remote_code=True` when loading Intern-S1 models, as they contain custom modeling code.

Sources: [README.md:149](), [README.md:158]()

## Next Steps

After successfully running basic inference:

1. **Deployment**: For production use cases, see [Deployment Options](#4) for serving with lmdeploy, vllm, sglang, or ollama
2. **Advanced Features**: Explore [Tool Calling](#5.1) and [Thinking Mode](#5.2) for enhanced capabilities  
3. **Customization**: Learn [Fine-tuning](#6) to adapt models for specific domains
4. **Development**: Set up the [Development Environment](#7) for contributing or advanced usage

Sources: [README.md:254-288](), [README.md:290-511]()

---

