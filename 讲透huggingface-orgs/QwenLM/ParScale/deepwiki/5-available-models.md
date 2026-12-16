<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/ParScale · page 5 Available Models · fetched 2026-11-18 -->

# Available Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document catalogs all available pre-trained ParScale models and provides guidance on selecting the appropriate model for your use case. ParScale models implement the parallel scaling approach, where multiple ($P$) computational streams operate concurrently during both training and inference. For more information about the underlying system architecture, see [System Architecture](#3).

## Model Overview

ParScale provides a variety of models that differ along several dimensions:

- **Size**: Parameter count ranges from 0.7B to 4.7B
- **Parallelism level ($P$)**: Values of 1, 2, 4, or 8 parallel streams
- **Training data**: Models trained on different datasets
- **Specialization**: Base models and instruction-tuned conversational models
- **Architecture**: Models built from scratch vs. models based on Qwen-2.5-3B

```mermaid
graph TD
    subgraph "ParScale Model Taxonomy"
        direction LR
        ParScaleModels["ParScale Models"] --> BaseModels["Base Models (1T tokens)"]
        ParScaleModels --> InstructModels["Instruct Models (1T tokens + SmolTalk-1M)"]
        ParScaleModels --> QwenModels["Qwen-based Models"]
        ParScaleModels --> ScalingLawCheckpoints["Scaling Law Checkpoints"]
        
        QwenModels --> FrozenQwen["Frozen Qwen-2.5-3B backbone"]
        QwenModels --> FullQwenPython["Full fine-tuning on Stack-V2-Python"]
        QwenModels --> FullQwenPile["Full fine-tuning on Pile"]
        
        ScalingLawCheckpoints --> SLCSizes["6 Model Sizes (0.7B-4.7B)"]
        ScalingLawCheckpoints --> SLCParallelism["4 P values (1, 2, 4, 8)"]
        ScalingLawCheckpoints --> SLCDatasets["2 Datasets (Python, Pile)"]
    end
```

Sources: [README.md:96-159]()

## Base and Instruct Models

The primary 1.8B parameter models are available in both base and instruction-tuned versions. The base models are trained on 1T tokens, while the instruct models are post-trained on SmolTalk-1M to enable conversational capabilities.

### Base Models (1T tokens)

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-1.8B-P1 | Baseline model with $P=1$ | [ParScale/ParScale-1.8B-P1](https://huggingface.co/ParScale/ParScale-1.8B-P1) |
| ParScale-1.8B-P2 | ParScale model with $P=2$ | [ParScale/ParScale-1.8B-P2](https://huggingface.co/ParScale/ParScale-1.8B-P2) |
| ParScale-1.8B-P4 | ParScale model with $P=4$ | [ParScale/ParScale-1.8B-P4](https://huggingface.co/ParScale/ParScale-1.8B-P4) |
| ParScale-1.8B-P8 | ParScale model with $P=8$ | [ParScale/ParScale-1.8B-P8](https://huggingface.co/ParScale/ParScale-1.8B-P8) |

### Instruct Models (1T tokens + SmolTalk-1M)

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-1.8B-P1-Inst | Instruction-tuned baseline with $P=1$ | [ParScale/ParScale-1.8B-P1-Inst](https://huggingface.co/ParScale/ParScale-1.8B-P1-Inst) |
| ParScale-1.8B-P2-Inst | Instruction-tuned model with $P=2$ | [ParScale/ParScale-1.8B-P2-Inst](https://huggingface.co/ParScale/ParScale-1.8B-P2-Inst) |
| ParScale-1.8B-P4-Inst | Instruction-tuned model with $P=4$ | [ParScale/ParScale-1.8B-P4-Inst](https://huggingface.co/ParScale/ParScale-1.8B-P4-Inst) |
| ParScale-1.8B-P8-Inst | Instruction-tuned model with $P=8$ | [ParScale/ParScale-1.8B-P8-Inst](https://huggingface.co/ParScale/ParScale-1.8B-P8-Inst) |

Sources: [README.md:100-120]()

## Qwen-Based Models

ParScale also provides models based on the Qwen-2.5-3B architecture. These models demonstrate the ability to apply ParScale to existing LLMs through continual pretraining.

### Frozen Qwen-2.5-3B backbone

These models keep the parameters of Qwen-2.5-3B frozen and only fine-tune the newly introduced parallel components on Stack-V2-Python. This enables dynamic ParScale capabilities where you can switch the $P$ value during inference.

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-Qwen-3B-P2-Python | ParScale with $P=2$ (frozen backbone) | [ParScale/ParScale-Qwen-3B-P2-Python](https://huggingface.co/ParScale/ParScale-Qwen-3B-P2-Python) |
| ParScale-Qwen-3B-P4-Python | ParScale with $P=4$ (frozen backbone) | [ParScale/ParScale-Qwen-3B-P4-Python](https://huggingface.co/ParScale/ParScale-Qwen-3B-P4-Python) |
| ParScale-Qwen-3B-P8-Python | ParScale with $P=8$ (frozen backbone) | [ParScale/ParScale-Qwen-3B-P8-Python](https://huggingface.co/ParScale/ParScale-Qwen-3B-P8-Python) |

### Full Fine-Tuning on Stack-V2-Python

Models with Qwen-2.5-3B initialization, with full fine-tuning on Stack-V2-Python:

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-QwenInit-3B-P1-Python | Baseline with $P=1$ | [ParScale/ParScale-QwenInit-3B-P1-Python](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P1-Python) |
| ParScale-QwenInit-3B-P2-Python | ParScale with $P=2$ | [ParScale/ParScale-QwenInit-3B-P2-Python](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P2-Python) |
| ParScale-QwenInit-3B-P4-Python | ParScale with $P=4$ | [ParScale/ParScale-QwenInit-3B-P4-Python](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P4-Python) |
| ParScale-QwenInit-3B-P8-Python | ParScale with $P=8$ | [ParScale/ParScale-QwenInit-3B-P8-Python](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P8-Python) |

### Full Fine-Tuning on Pile

Models with Qwen-2.5-3B initialization, with full fine-tuning on Pile:

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-QwenInit-3B-P1-Pile | Baseline with $P=1$ | [ParScale/ParScale-QwenInit-3B-P1-Pile](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P1-Pile) |
| ParScale-QwenInit-3B-P2-Pile | ParScale with $P=2$ | [ParScale/ParScale-QwenInit-3B-P2-Pile](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P2-Pile) |
| ParScale-QwenInit-3B-P4-Pile | ParScale with $P=4$ | [ParScale/ParScale-QwenInit-3B-P4-Pile](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P4-Pile) |
| ParScale-QwenInit-3B-P8-Pile | ParScale with $P=8$ | [ParScale/ParScale-QwenInit-3B-P8-Pile](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P8-Pile) |

Sources: [README.md:123-149]()

## Scaling Law Checkpoints

ParScale provides a comprehensive set of 48 checkpoints (6 sizes × 4 $P$ values × 2 datasets) used to fit the parallel scaling law. These are available at:

```
https://huggingface.co/ParScale/ParScale-{size}-{P}-{dataset}
```

Where:
- `{size}`: Model size from {0.7B, 0.9B, 1.3B, 1.8B, 3B, 4.7B}
- `{P}`: Number of parallel streams from {P1, P2, P4, P8}
- `{dataset}`: Training dataset from {Python, Pile}

```mermaid
graph TD
    subgraph "Scaling Law Checkpoint Organization"
        direction LR
        Checkpoints["48 Scaling Law Checkpoints"]
        
        Checkpoints --> Sizes["Model Sizes"]
        Sizes --> Size1["0.7B"]
        Sizes --> Size2["0.9B"]
        Sizes --> Size3["1.3B"]
        Sizes --> Size4["1.8B"]
        Sizes --> Size5["3B"]
        Sizes --> Size6["4.7B"]
        
        Checkpoints --> PValues["Parallelism Values"]
        PValues --> P1["P=1"]
        PValues --> P2["P=2"]
        PValues --> P4["P=4"]
        PValues --> P8["P=8"]
        
        Checkpoints --> Datasets["Training Datasets"]
        Datasets --> Python["Stack-V2-Python"]
        Datasets --> Pile["Pile"]
    end
```

Sources: [README.md:152-159]()

## Model Selection Guide

### Recommended Models

The README marks certain models with ✨ as recommended choices:

1. **For general use**:
   - Base models: ParScale-1.8B-P1, ParScale-1.8B-P2, ParScale-1.8B-P4, ParScale-1.8B-P8
   - Instruct models: ParScale-1.8B-P1-Inst, ParScale-1.8B-P2-Inst, ParScale-1.8B-P4-Inst, ParScale-1.8B-P8-Inst

2. **For coding tasks**:
   - Qwen-based models: ParScale-Qwen-3B-P2-Python, ParScale-Qwen-3B-P4-Python, ParScale-Qwen-3B-P8-Python

### Selection Criteria

When selecting a ParScale model, consider:

1. **Performance needs**: Higher $P$ values provide better performance, especially for reasoning-intensive tasks (coding, math)
2. **Compute constraints**: Higher $P$ values require more parallel computation
3. **Memory constraints**: Higher $P$ values use more memory, but still less than equivalent parameter-scaled models
4. **Latency requirements**: Higher $P$ values increase latency, but still less than equivalent parameter-scaled models

```mermaid
flowchart TD
    Start["Model Selection Process"] --> Task["Define Task Requirements"]
    Task --> TaskType{"Task Type?"}
    TaskType -- "General" --> GeneralModels["Consider 1.8B models"]
    TaskType -- "Coding/Python" --> CodingModels["Consider Qwen-based Python models"]
    
    GeneralModels --> Conversational{"Need Conversational?"}
    Conversational -- "Yes" --> InstructModels["Choose *-Inst models"]
    Conversational -- "No" --> BaseModels["Choose base models"]
    
    CodingModels --> FrozenChoice{"Want dynamic P?"}
    FrozenChoice -- "Yes" --> FrozenQwen["Choose models with frozen backbone"]
    FrozenChoice -- "No" --> FullFinetuned["Choose fully fine-tuned models"]
    
    BaseModels --> PValue["Choose P value based on computational capacity and performance needs"]
    InstructModels --> PValue
    FrozenQwen --> PValue
    FullFinetuned --> PValue
    
    PValue --> Final["Final model selection"]
```

Sources: [README.md:96-149]()

## Usage Example

You can use ParScale models with the Hugging Face Transformers library:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Replace with your chosen model
name = "ParScale/ParScale-1.8B-P8"

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained(name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(name)

# Encode input
inputs = tokenizer.encode("Hello, how are you today?", return_tensors="pt").to("cuda")

# Generate text
outputs = model.generate(inputs, max_new_tokens=128)[0]
print(tokenizer.decode(outputs))
```

ParScale models use the specialized `Qwen2ParScaleForCausalLM` class defined in `modeling_qwen2_parscale.py`, which implements the parallel processing approach. This class handles the application of $P$ diverse transformations to the input, parallel execution of forward passes, and dynamic aggregation of outputs.

Sources: [README.md:161-171]()

---

