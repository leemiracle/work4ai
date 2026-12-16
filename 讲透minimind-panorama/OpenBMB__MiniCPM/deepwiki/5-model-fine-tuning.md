<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 5 Model Fine-tuning · fetched 2026-11-26 -->

# Model Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/README.md](finetune/README.md)
- [finetune/README_en.md](finetune/README_en.md)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/lora_finetune.ipynb](finetune/lora_finetune.ipynb)
- [finetune/lora_finetune.sh](finetune/lora_finetune.sh)

</details>



This document covers the fine-tuning capabilities and infrastructure for MiniCPM models, including supervised fine-tuning (SFT), parameter-efficient methods like LoRA, and quantized fine-tuning approaches. The fine-tuning system supports both full parameter updates and efficient adaptation techniques across different hardware configurations.

For information about inference deployment, see [Inference and Deployment](#4). For quantization techniques, see [Model Quantization](#6).

## Fine-tuning System Architecture

The MiniCPM fine-tuning system is built around a modular architecture that supports multiple training paradigms and hardware configurations.

```mermaid
graph TB
    subgraph "Data Processing"
        DataLoader["SupervisedDataset"]
        ChatFormat["ChatML Format"]
        TokenProcessor["preprocessing()"]
    end
    
    subgraph "Model Loading"
        ModelLoader["load_model_and_tokenizer()"]
        AutoModel["AutoModelForCausalLM"]
        AutoTokenizer["AutoTokenizer"]
    end
    
    subgraph "Training Methods"
        SFT["Full Parameter SFT"]
        LoRA["LoRA Fine-tuning"]
        QLoRA["QLoRA (4-bit)"]
    end
    
    subgraph "Training Infrastructure"
        HFTrainer["transformers.Trainer"]
        DeepSpeed["DeepSpeed ZeRO"]
        PEFT["peft.LoraConfig"]
        BitsAndBytes["BitsAndBytesConfig"]
    end
    
    DataLoader --> TokenProcessor
    ChatFormat --> DataLoader
    
    ModelLoader --> AutoModel
    ModelLoader --> AutoTokenizer
    
    AutoModel --> SFT
    AutoModel --> LoRA
    AutoModel --> QLoRA
    
    SFT --> HFTrainer
    LoRA --> PEFT
    QLoRA --> BitsAndBytes
    
    HFTrainer --> DeepSpeed
    PEFT --> HFTrainer
    BitsAndBytes --> PEFT
```

Sources: [finetune/finetune.py:49-133](), [finetune/finetune.py:138-201](), [finetune/README_en.md:1-90]()

## Core Components

### Dataset Processing

The `SupervisedDataset` class handles the conversion of multi-turn conversations into training-ready format with proper masking for different roles. It loads data from JSON files and applies role-based logic to determine which tokens contribute to the loss.

```mermaid
graph LR
    subgraph "Data Flow"
        RawData["Raw JSON Data"]
        MessageFormat["messages: [role, content]"]
        TokenIds["input_ids + label_ids"]
        AttentionMask["attention_mask"]
        TensorFormat["torch.LongTensor"]
    end
    
    subgraph "Processing Logic in SupervisedDataset.preprocessing"
        ChatTemplate["tokenizer.apply_chat_template()"]
        RoleMasking["Role-based Loss Masking"]
        Truncation["Sequence Truncation"]
        Padding["Padding to model_max_length"]
    end
    
    RawData --> MessageFormat
    MessageFormat --> ChatTemplate
    ChatTemplate --> RoleMasking
    RoleMasking --> TokenIds
    TokenIds --> Truncation
    Truncation --> Padding
    Padding --> AttentionMask
    AttentionMask --> TensorFormat
```

The dataset implementation supports different chat templates for MiniCPM versions, with special handling for MiniCPM 3.0 and 4.0 identified by `eos_token_id == 73440` [finetune/finetune.py:89-111]().

Sources: [finetune/finetune.py:49-133]()

### Model and Tokenizer Loading

The `load_model_and_tokenizer()` function provides a unified interface for loading models with different precision and quantization settings. It configures the `BitsAndBytesConfig` for 4-bit loading and initializes LoRA adapters via `PEFT` [finetune/finetune.py:138-201]().

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_path` | Path to model directory | Required |
| `max_length` | Maximum sequence length | 4096 |
| `use_lora` | Enable LoRA fine-tuning | True |
| `qlora` | Enable QLoRA quantization | False |
| `bf16` | Use bfloat16 precision | False |
| `fp16` | Use float16 precision | False |

Sources: [finetune/finetune.py:138-201]()

## Training Methods

### Full Parameter Fine-tuning (SFT)
Supervised fine-tuning updates all model parameters. The system supports distributed training via DeepSpeed integration, specifically utilizing ZeRO-2 or ZeRO-3 configurations [finetune/lora_finetune.sh:17](). For details, see [Full Parameter Fine-tuning (SFT)](#5.1).

### LoRA Fine-tuning
Low-Rank Adaptation (LoRA) targets specific modules based on the model architecture [finetune/finetune.py:186-193]():
- **MiniCPM3**: `["q_a_proj", "kv_a_proj_with_mqa", "q_b_proj", "kv_b_proj"]`
- **Other models**: `["q_proj", "v_proj"]`

For details, see [LoRA Fine-tuning](#5.2).

### MLX Fine-tuning
Fine-tuning on Apple Silicon is supported through the MLX framework, providing efficient LoRA implementations for macOS. For details, see [MLX Fine-tuning](#5.3).

### LLaMA-Factory Integration
MiniCPM is integrated with the LLaMA-Factory framework, enabling advanced methods like DPO, KTO, and ORPO. For details, see [LLaMA-Factory Integration](#5.4).

### Additional Frameworks
MiniCPM models can be fine-tuned using `ms-swift`, `unsloth`, `xtuner`, and `TRL+PEFT`. For details, see [Additional Fine-tuning Frameworks](#5.6).

### MiniCPM-SALA Fine-tuning
Specialized hybrid attention models like MiniCPM-SALA require specific configurations for million-token context modeling. For details, see [MiniCPM-SALA Fine-tuning](#5.7).

## Data Format and Processing

### Multi-turn Conversation Format
The fine-tuning system uses a standardized multi-turn conversation format compatible with ChatML conventions [finetune/README_en.md:31-66]():

```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi there! How can I help you today?"}
  ]
}
```

### Loss Masking Strategy
The system applies different loss masks in `SupervisedDataset.preprocessing`:
- **User/System messages**: Masked using `self.ignore_index = -100` [finetune/finetune.py:65]().
- **Assistant messages**: Unmasked, allowing the model to learn from these tokens [finetune/finetune.py:104-110]().

Sources: [finetune/finetune.py:78-132](), [finetune/README_en.md:31-34]()

## Hardware Requirements and Memory Usage

The fine-tuning system provides memory usage estimates for different training configurations on MiniCPM-2B:

| Method | Hardware | Memory Usage |
|--------|----------|--------------|
| SFT Full Parameters | 4 GPUs (Distributed) | 30,245 MiB per GPU |
| LoRA | 1 GPU | 10,619 MiB |
| QLoRA + CPU Offload | 1 GPU | 5,500 MiB |

### Minimum Requirements
- **Python**: >=3.10 [finetune/README_en.md:11]()
- **Memory**: 16GB RAM [finetune/lora_finetune.ipynb:16]()
- **GPU**: 12GB VRAM (minimum for LoRA) [finetune/lora_finetune.ipynb:14]()
- **Architecture**: Ampere recommended [finetune/lora_finetune.ipynb:15]().

Sources: [finetune/README_en.md:21-29](), [finetune/README.md:19-27](), [finetune/lora_finetune.ipynb:13-16]()

---

