<!-- source: DeepWiki mcp.deepwiki.com · repo databrickslabs/dolly · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_dolly.py](train_dolly.py)

</details>



## Purpose and Scope

The Dolly repository provides a system for fine-tuning large language models (LLMs) for instruction following. It enables users to create instruction-tuned models based on EleutherAI's Pythia models, trained on the databricks-dolly-15k dataset. The system handles the entire pipeline from training configuration to inference, with optimizations for various GPU hardware configurations.

This document provides a high-level overview of the Dolly system architecture, its components, and how they interact. For detailed information about specific aspects, refer to their respective documentation pages:
- For model architecture details, see [Model Architecture](#1.1)
- For training system details, see [Training System](#2)
- For hardware-specific configurations, see [Hardware Configurations](#3)
- For inference and generation, see [Inference System](#4)

Sources: [README.md:1-24](), [train_dolly.py:1-29]()

## System Architecture

Dolly is structured as a modular system that handles the fine-tuning of Pythia models on instruction-following data. Below is a high-level overview of the architecture:

### High-Level System Architecture

```mermaid
graph TD
    subgraph "Core Components"
        A["train_dolly.py"] --> B["training.trainer"]
        A --> C["training.generate"]
        A --> D["training.consts"]
        B --> E["transformers"]
        C --> E
        B --> F["databricks-dolly-15k Dataset"]
    end
    
    subgraph "Configuration"
        G["GPU Configs"] --> G1["a100_config.json"]
        G --> G2["a10_config.json"]
        G --> G3["v100_config.json"]
        A --> G
    end
    
    subgraph "Model Usage"
        C --> H["Generation Pipeline"]
        H --> I["Example Applications"]
    end
    
    subgraph "External Components"
        J["DeepSpeed"] <--> A
        K["Pythia Base Models"] --> A
    end
    
    F --> B
```

The architecture consists of four main parts:
1. **Core Components**: Main training script and modules that handle training and generation
2. **Configuration**: Hardware-specific configurations for different GPU types
3. **Model Usage**: Components for using the trained model for inference
4. **External Components**: Dependencies such as DeepSpeed and base Pythia models

Sources: [train_dolly.py:57-76](), [train_dolly.py:155-171](), [README.md:51-69]()

## Training Process Overview

The Dolly training process takes a Pythia base model and fine-tunes it using the databricks-dolly-15k dataset. Below is a diagram of the training process flow:

```mermaid
flowchart TD
    A["train_dolly.py"] --> B["Load Configuration"]
    B --> C["Set Training Parameters"]
    C --> D["Launch DeepSpeed Training"]
    D --> E["training.trainer Module"]
    E --> F["Load Pythia Model"]
    E --> G["Load Dolly-15k Dataset"]
    F & G --> H["Preprocess Dataset"]
    H --> I["Format with Instruction Templates"]
    I --> J["Train Model"]
    J --> K["Save Model Checkpoints"]
    K --> L["Save Final Model"]
    L --> M["Load Model for Testing"]
    M --> N["Generate Sample Responses"]
```

The process starts with loading the appropriate configuration based on the available GPU hardware, sets training parameters, and launches the DeepSpeed training process. It then loads the model and dataset, preprocesses the data, and performs the actual training. After training, the model is saved and can be tested by generating sample responses.

Sources: [train_dolly.py:66-147](), [train_dolly.py:155-171](), [train_dolly.py:175-201]()

## Hardware Support and Configuration

Dolly is designed to work with different GPU hardware types, with optimized configurations for each. The system selects the appropriate configuration based on the GPU type:

### Hardware Configuration Selection

```mermaid
flowchart TD
    A["Hardware Selection"] --> B{"GPU Type"}
    B -->|"A100 GPUs"| C["a100_config.json"]
    B -->|"A10 GPUs"| D["a10_config.json"]
    B -->|"V100 GPUs"| E["v100_config.json"]
    
    C --> F["BF16 Precision"]
    C --> G["batch_size=6"]
    
    D --> H["8-bit Quantization"]
    D --> I["CPU Offloading"]
    D --> J["batch_size=4"]
    
    E --> K["FP16 Precision"]
    E --> I
    E --> L["batch_size=3"]
    
    F & H & K --> M["DeepSpeed Configuration"]
    I --> N["Reduced Memory Usage"]
    G & J & L --> O["Training Parameters"]
    
    M & N & O --> P["train_dolly.py"]
```

The system supports three GPU types:
1. **A100 GPUs**: Uses BF16 precision and larger batch sizes
2. **A10 GPUs**: Uses 8-bit quantization and CPU offloading to reduce memory usage
3. **V100 GPUs**: Uses FP16 precision and CPU offloading

The appropriate configuration is selected based on the GPU type specified in the `gpu_family` parameter.

Sources: [train_dolly.py:122-144](), [README.md:94-140]()

## Data Flow and Prompt Formatting

The data flow in Dolly involves loading the training dataset, formatting it with instruction templates, and using it for training:

```mermaid
flowchart LR
    subgraph "Data Sources"
        A["databricks-dolly-15k"]
        B["EleutherAI Pythia Models"]
    end
    
    subgraph "Prompt Formatting"
        C["training.consts"]
        C --> D["PROMPT_NO_INPUT_FORMAT"]
        C --> E["PROMPT_WITH_INPUT_FORMAT"]
        C --> F["PROMPT_FOR_GENERATION_FORMAT"]
    end
    
    subgraph "Training Process"
        G["Data Preprocessing"]
        H["Tokenization"]
        I["Model Training"]
    end
    
    subgraph "Generation Process"
        J["InstructionTextGenerationPipeline"]
        K["Response Extraction"]
    end
    
    A --> G
    B --> H
    G --> D & E
    D & E --> H
    H --> I
    I --> J
    F --> J
    J --> K
```

The system uses three prompt formats:
1. Format for instructions without input
2. Format for instructions with input
3. Format for generation

These formats are used to structure the training data and generate responses during inference.

Sources: [train_dolly.py:70](), [train_dolly.py:175-201]()

## Model Instruction Tuning Architecture

The Dolly system fine-tunes base models from the EleutherAI Pythia family using the databricks-dolly-15k dataset:

```mermaid
flowchart LR
    subgraph "Base Models"
        A["EleutherAI Pythia LLM Family"]
        A --> A1["pythia-2.8b"]
        A --> A2["pythia-6.9b"]
        A --> A3["pythia-12b"]
    end
    
    subgraph "Instruction Tuning"
        B["databricks-dolly-15k Dataset"]
        C["Instruction Format Templates"]
        D["Training Process"]
    end
    
    subgraph "Dolly Models"
        E["dolly-v2 Family"]
        E --> E1["dolly-v2-3b"]
        E --> E2["dolly-v2-7b"]
        E --> E3["dolly-v2-12b"]
    end
    
    subgraph "Applications"
        F["Text Generation"]
        G["LangChain Integration"]
        H["Custom Applications"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F & G & H
```

The instruction tuning process starts with a base Pythia model, which is fine-tuned using the databricks-dolly-15k dataset with instruction format templates. The result is a dolly-v2 model that can be used for various applications.

Sources: [README.md:14-19](), [train_dolly.py:5-9]()

## Usage Examples

### Training a Model

The main entry point for training is the `train_dolly.py` script, which can be run with DeepSpeed:

```
deepspeed --module training.trainer \
    --input-model EleutherAI/pythia-12b \
    --deepspeed config/a100_config.json \
    --epochs 2 \
    --local-output-dir /local_disk0/dolly_training \
    --dbfs-output-dir /dbfs/dolly_training \
    --per-device-train-batch-size 6 \
    --per-device-eval-batch-size 6 \
    --logging-steps 10 \
    --save-steps 200 \
    --save-total-limit 20 \
    --eval-steps 50 \
    --warmup-steps 50 \
    --test-size 200 \
    --lr 5e-6 \
    --bf16 true
```

Sources: [train_dolly.py:155-171]()

### Generating Responses

After training, you can use the model to generate responses:

```python
from training.generate import generate_response, load_model_tokenizer_for_generate

model, tokenizer = load_model_tokenizer_for_generate("/dbfs/dolly_training/model")

response = generate_response(
    "Explain to me the difference between nuclear fission and fusion.",
    model=model,
    tokenizer=tokenizer,
    torch_dtype="bfloat16"
)
print(response)
```

Sources: [train_dolly.py:175-201](), [README.md:56-67]()

## Supported Models and Hardware Requirements

| Model Size | Required GPU | Recommended Configuration | Batch Size |
|------------|--------------|---------------------------|------------|
| 12B        | A100 (80GB)  | a100_config.json          | 6          |
| 6.9B       | A100/A10     | a100_config.json/a10_config.json | 6/4        |
| 2.8B       | A100/A10/V100| Any config                | 6/4/3      |

Sources: [README.md:94-140](), [train_dolly.py:127-134]()

This overview provides a high-level understanding of the Dolly system architecture and its components. For more detailed information about specific aspects of the system, refer to the linked documentation pages.

---

